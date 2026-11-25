"""Compare frozen B5 forecasts, independently observed queue events, regional counts and native outcomes."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from audit_paper_b_b5_archives import coordinates, regions
from paper_b_b5_network import gate_step, limits
from predict_paper_b_b5_network import read_events
from run_paper_b_b5_network import LEGACY, OUT, cells, key, load, locations, save, sha


def frame_records(path):
    with path.open(newline="") as stream:
        return [{k:int(v) for k,v in row.items()} for row in csv.DictReader(stream)]


def gate_audit(cell, live, forecasts, experiment=LEGACY):
    case, _, _, _, action=cell; folder,branch=locations(cell, experiment); cfg=load(folder/"effective_config.json")
    panel=experiment.spec[case]
    cut=cfg["cutoff_s"]; horizon=cfg["evaluation_s"] if case=="hall" else panel["horizon_s"]
    end=cut+horizon
    home, moved, diverted, assigned, observed_admit = [Counter() for _ in range(5)]
    state={}; routes={}; reached=[]; control_diverts=0; transfer_net=Counter(); release=Counter(); requests=[]
    def require_state(aid, phase, side, edge):
        if state.get(aid)!=(phase,side,edge):
            raise ValueError(f"Invalid individual transition {aid}: {state.get(aid)} vs {phase,side,edge}")
    for t,aid,kind,side,origin,target in read_events(branch):
        if t>end:
            continue
        if kind in ("request","start","internal","external"):
            requests.append((t,aid,kind,side,origin))
        if kind in ("request","internal","external"):
            if aid in state:
                raise ValueError("Repeated first trip")
            state[aid]=("dwell" if kind=="request" else "approach",side,target)
            release[t,side]+=1
        elif kind=="start":
            require_state(aid,"dwell",side,origin); state[aid]=("approach",side,origin)
        elif kind=="tail":
            if origin==target:
                require_state(aid,"approach",side,origin); home[t,target,side]+=1
            else:
                require_state(aid,"transfer",side,target); moved[t,target,side]+=1
                start=routes[aid][0]
                if not t>start:
                    raise ValueError("A transfer between distinct approaches did not walk")
                if cut<=start<end:
                    reached.append(t-start)
                transfer_net[t]-=1
            state[aid]=("queue",side,target)
        elif kind=="divert":
            require_state(aid,"queue",side,origin)
            if origin==target or aid in routes or limits(case,cfg,panel,action,t,origin,side)[0]!=0:
                raise ValueError("Invalid origin or double counted diversion")
            routes[aid]=(t,side,origin,target); state[aid]=("transfer",side,target)
            diverted[t,origin,side]+=1; assigned[t,target,side]+=1; transfer_net[t]+=1
            control_diverts+=int(cut<=t<end)
        elif kind=="admit":
            require_state(aid,"queue",side,target); state[aid]=("served",side,target)
            observed_admit[t,target,side]+=1
        elif kind=="exit":
            require_state(aid,"served",side,target); state[aid]=("exited",side,target)
        else:
            raise ValueError("Unknown B5 event")
    if sum(transfer_net.values())!=sum(p[0]=="transfer" for p in state.values()):
        raise ValueError("Transfer inventory mismatch")
    matrix={(r["second"],r["edge"],r["side"]):r for r in frame_records(branch/"b5_gates.csv")}
    edges=[(s,s) for s in range(2)] if case=="hall" else [(ch,s) for ch in cfg["channels"] for s in range(2)]
    prev=dict.fromkeys(edges,0); pass_count=supply_bound=control_bound=instant_error=0
    by_edge_peak=dict.fromkeys(edges,0); native_q=[]; inflight=peak_transfer=queue_residual=0
    bypass_person_seconds=synchronous_mismatches=0
    posted_admits=[0,0]; maximum_admits=[0,0]
    for t in range(end+1):
        inflight+=transfer_net[t]
        if inflight<0:
            raise ValueError("Negative bypass inventory")
        if t>=cut:
            peak_transfer=max(peak_transfer,inflight)
        if cut<t<=end:
            bypass_person_seconds+=inflight
        vector=[]
        for e in edges:
            c,s=e; ix=t,c,s
            available=prev[e]+home[ix]+moved[ix]
            if cut<t<=end:
                vector.append(available); by_edge_peak[e]=max(by_edge_peak[e],available)
                if case=="hall" and available!=live[t][("q_a","q_b")[s]]:
                    raise ValueError("Hall native queue does not match physical tail and admissions")
            if ix not in matrix:
                if t not in (0,end):
                    raise ValueError("Missing native service step")
                continue
            row=matrix[ix]; posted,receiving=limits(case,cfg,panel,action,t,c,s)
            if (row["control"], row["receiving"])!=(posted,receiving):
                raise ValueError("Native directional capacities differ from the registered intervention")
            served,after=gate_step(prev[e],home[ix]+moved[ix],0,diverted[ix],posted,receiving)
            if (served,after)!=(observed_admit[ix],row["queue"]) or served!=row["admitted"]:
                raise ValueError("B5 conservation or minimum-service inconsistency")
            if cut<=t<end:
                synchronous_gap=abs(prev[e]+home[ix]+assigned[ix]-diverted[ix]-served-row["queue"])
                instant_error=max(instant_error,synchronous_gap)
                synchronous_mismatches+=int(synchronous_gap!=0)
                supply_bound+=int(receiving<min(available-diverted[ix],posted))
                control_bound+=int(posted<min(available-diverted[ix],receiving))
                queue_residual=max(queue_residual,abs(after-row["queue"])); pass_count+=1
                if case=="bund" and c==cfg["study_channel"] and t<cut+cfg["control_s"]:
                    posted_admits[s]+=served; maximum_admits[s]=max(maximum_admits[s],served)
            prev[e]=row["queue"]
        if vector:
            native_q.append(vector)
    native=np.asarray(native_q)
    errors={}
    for model, prediction in forecasts.items():
        predicted=np.asarray(prediction["queue_before_service"])
        if prediction["edges"]!=[list(e) for e in edges] or predicted.shape!=native.shape:
            raise ValueError("Forecast axis mismatch")
        delta=predicted.max(axis=0)-native.max(axis=0)
        errors[model]=dict(peak_errors=delta.tolist(),trajectory_mse=float(np.mean((predicted-native)**2)),
                           predicted_peaks=predicted.max(axis=0).tolist())
    return dict(queue_checks=pass_count,queue_residual=queue_residual,peaks=list(by_edge_peak.values()),
        errors=errors,receiving_binds=supply_bound,control_binds=control_bound,diverted=control_diverts,
        reached_delays=reached,transfer_peak=peak_transfer,transfer_end=inflight,same_second_oracle_error=instant_error,
        bypass_person_seconds=bypass_person_seconds,synchronous_mismatches=synchronous_mismatches,released=sum(release.values()),
        study_gate_admitted=posted_admits,maximum_admitted_per_step=maximum_admits,
        request_identity=hashlib.sha256(json.dumps(sorted(requests),separators=(',',':')).encode()).hexdigest())


def one(cell, predictions, experiment=LEGACY):
    case=cell[0]; folder,branch=locations(cell, experiment); cfg=load(folder/"effective_config.json"); cut=cfg["cutoff_s"]
    panel=experiment.spec[case]
    horizon=cfg["evaluation_s"] if case=="hall" else panel["horizon_s"]
    live={r["second"]:r for r in frame_records(branch/"frames.csv")}
    receipt=load(experiment.output/"receipts/evaluation"/(key(cell)+".json"))
    if any(sha(branch/n)!=v for n,v in receipt["outputs"].items()):
        raise ValueError("Native output differs from receipt")
    gate=gate_audit(cell,live,predictions[key(cell)],experiment)
    coords=coordinates(cell,"evaluation",experiment); region=regions(cell,coords,live,experiment)
    obs={n:v for n,v in coords.items() if n not in ("rows","database")}
    if obs['absent'] or obs['position_misses'] or obs['floor_misses'] or region['stock_error'] or region['balance_error'] or region.get('crossing_id_mismatch',0):
        raise ValueError(f"Independent archive disagrees: {cell} {obs} {region}")
    window=[live[t] for t in range(cut+1,cut+horizon+1)]
    if case=="hall":
        outstanding=[r["requests_a"]+r["requests_b"]-r["completed_a"]-r["completed_b"] for r in window]
        peak=max(gate["peaks"])
        individual=load(branch/"cohort_ids.json")
        cohort=dict(members=[v[0] for v in individual["agents"]],bookings=individual['booked_source_sha256'])
    else:
        outstanding=[r["unfinished_first_trips"] for r in window]
        if [r[0] for r in coords["rows"]]!=list(range(cut+panel["sample_step_s"],cut+horizon+1,panel["sample_step_s"])):
            raise ValueError("Unaligned native grid measurements")
        peak=max(max(r[1:3]) for r in coords["rows"]); cohort=None
        native=load(branch/"run_report.json")
        if native['observed_gate_violations']!=region['forbidden_entries']:
            raise ValueError("Inconsistent prohibited physical entries")
    cost=sum(outstanding)+10*outstanding[-1]+(20 if case=="bund" and cell[-1]!="two_way" else 0)
    print("scored",key(cell),flush=True)
    return dict(gate=gate,region=region,coordinates=obs,minimum=receipt["minimum"],J=cost,peak=peak,cohort=cohort,
                floor_grid=coords["rows"] if case=="bund" else [])


def summarize(rows, experiment=LEGACY):
    result={}
    for case in ("hall","bund"):
        panel=experiment.spec[case]
        dataset={c:rows[key(c)] for c in cells("evaluation", experiment) if c[0]==case}
        for paired in {c[:4] for c in dataset}:
            if len({r['gate']['request_identity'] for c,r in dataset.items() if c[:4]==paired})!=1:
                raise ValueError('The applied measures did not see the same visitor IDs and demand times')
        gates=[r["gate"] for r in dataset.values()]; regions_=[r["region"] for r in dataset.values()]
        stats={}
        for model in gates[0]["errors"]:
            d=np.asarray([g["errors"][model]["peak_errors"] for g in gates]); p=dict(
                peak_rmse=float(np.sqrt(np.mean(d*d))),peak_bias=float(np.mean(d)),peak_mae=float(np.mean(abs(d))),
                trajectory_rmse=float(np.sqrt(np.mean([g["errors"][model]["trajectory_mse"] for g in gates]))))
            if case=="hall":
                lim=panel["queue_limit"]; preds=np.asarray([g["errors"][model]["predicted_peaks"] for g in gates])>lim
                truth=np.asarray([g["peaks"] for g in gates])>lim
                p.update(false_alarms=int((preds&~truth).sum()),misses=int((~preds&truth).sum()),actual_positive=int(truth.sum()),tests=int(truth.size))
            stats[model]=p
        delay=[d for g in gates for d in g["reached_delays"]]
        common={}; menus={}
        incumbent="baseline" if case=="hall" else "two_way"
        for limit in ([panel["queue_limit"]] if case=="hall" else panel["cell_limits"]):
            opts={};counts=Counter()
            for c,r in dataset.items():
                b=dataset[c[:-1]+(incumbent,)]
                good=bool(r["peak"]<=limit and r["J"]-b["J"]<=panel["service_band_person_s"])
                opts.setdefault((c[1],c[3]),[])
                if good:
                    opts[c[1],c[3]].append(c[-1]); counts[c[-1]]+=1
            common[str(limit)]={h:sorted(set.intersection(*(set(v) for (hist,_),v in opts.items() if hist==h))) for h in sorted({c[1] for c in dataset})}
            menus[str(limit)]=dict(counts={a:counts[a] for a in panel["evaluation_actions"]},worlds={"/".join(k):v for k,v in opts.items()},
                spatial_pass=sum(r["peak"]<=limit for r in dataset.values()))
        if case=="hall":
            for group in {c[:3] for c in dataset}:
                pair=[r['cohort'] for c,r in dataset.items() if c[:3]==group]
                if any(r!=pair[0] for r in pair):
                    raise ValueError("Paired anonymous scenarios use different booked or hidden visitors")
        result[case]=dict(branches=len(dataset),minimum=min(r["minimum"] for r in dataset.values()),
            queue_checks=sum(g["queue_checks"] for g in gates),queue_max_error=max(g["queue_residual"] for g in gates),
            regional_checks=sum(r["checks"] for r in regions_),regional_max_error=max(r["balance_error"] for r in regions_),
            tail_points=sum(r["coordinates"]["tail_checks"] for r in dataset.values()),
            receiving_binds=sum(g["receiving_binds"] for g in gates),control_binds=sum(g["control_binds"] for g in gates),
            models=stats,common=common,menus=menus,diverted=sum(g["diverted"] for g in gates),reached=len(delay),
            delays_s=[min(delay),float(np.median(delay)),max(delay)] if delay else [],
            branch_max_transfer=max(g["transfer_peak"] for g in gates),branch_max_synchronous_error=max(g["same_second_oracle_error"] for g in gates),
            bypass_person_seconds=sum(g["bypass_person_seconds"] for g in gates),synchronous_mismatches=sum(g["synchronous_mismatches"] for g in gates),
            regional_crossings=sum(r.get("crossings",0) for r in regions_),forbidden_entries=sum(r.get("forbidden_entries",0) for r in regions_),
            max_unaccounted_two_floor_change=max(r.get("two_floor_drift",0) for r in regions_))
        if case=="bund":
            loose,paired=defaultdict(set),defaultdict(set)
            for c,r in dataset.items():
                for sec,low,high,n_low,n_high in r["floor_grid"]:
                    for side,n,peak in ((0,n_low,low),(1,n_high,high)):
                        loose[side,n].add(peak)
                        paired[c[1],c[3],sec,side,n].add(peak)
            def ambiguity(groups):
                spread=[v for v in groups.values() if len(v)>1]
                return dict(same_count_different_peaks=len(spread),max_spread=max((max(v)-min(v) for v in spread),default=0),
                            straddles={str(limit):sum(min(v)<=limit<max(v) for v in spread) for limit in panel["cell_limits"]})
            result[case]["same_floor_count"]=dict(all=ambiguity(loose),same_history_world_second=ambiguity(paired))
            action_checks={}
            for action in panel["evaluation_actions"]:
                chosen=[r for c,r in dataset.items() if c[-1]==action]
                entries=[sum(r['region']['control_entries'][s] for r in chosen) for s in (0,1)]
                maximum=[max(r['gate']['maximum_admitted_per_step'][s] for r in chosen) for s in (0,1)]
                action_checks[action]=dict(branches=len(chosen),native_entries=entries,max_issued_per_second=maximum,
                    diversions=sum(r['gate']['diverted'] for r in chosen),actual_neighbor_arrivals=sum(len(r['gate']['reached_delays']) for r in chosen))
            result[case]['action_checks']=action_checks
    return result


def score():
    pred=load(OUT/"prediction_seal.json"); seal=load(OUT/"evaluation_seal.json")
    if (pred["predictions"]!=sha(OUT/"predictions.json") or pred["registration"]!=seal["registration"] or
            pred["equations"]!=sha(Path(__file__).with_name("paper_b_b5_network.py")) or pred["source"]!=sha(Path(__file__).with_name("predict_paper_b_b5_network.py"))):
        raise ValueError("Frozen forecasts changed before scoring")
    tasks=list(cells("evaluation")); predictions=load(OUT/"predictions.json")
    for c in tasks:
        path=OUT/"receipts/evaluation"/(key(c)+".json")
        if sha(path)!=seal["files"][key(c)] or path.stat().st_mtime_ns<=(OUT/"prediction_seal.json").stat().st_mtime_ns:
            raise ValueError("Hold-out evidence timing or hash mismatch")
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows=dict(zip([key(c) for c in tasks],pool.map(lambda c:one(c,predictions),tasks),strict=True))
    summary=summarize(rows)
    for r in rows.values():
        r.pop('cohort')
    save(OUT/"results.json",dict(summary=summary,cases=rows,prediction_seal=sha(OUT/"prediction_seal.json"),evaluation_seal=sha(OUT/"evaluation_seal.json"),
        scoring_sources={p.name:sha(p) for p in (Path(__file__),Path(__file__).with_name("audit_paper_b_b5_archives.py"),Path(__file__).with_name("read_paper_b_b5_native_sdk.py"))}))
    print('Published paired B5 results',flush=True)
