"""Score frozen day-level recommendations on separate, fully paired native reference runs."""
import argparse
import csv
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import sha
from audit_paper_b_transfer_admissibility import evaluate
from compare_paper_b_clustered_endpoints import paired
from experiment_paper_b_baselines import load
from experiment_paper_b_calendar_bridge import PRIOR, code_hashes
from experiment_paper_b_transfer_actions import seal_check
from paper_b_pilot import dump


def branch_score(branch, cfg, world, action):
    native=load(branch/"native.json")
    assert native["success"] and not native["issues"] and load(branch/"process.json")["exit_code"]==0
    with (branch/"frames.csv").open(newline="") as f:
        rows=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(f)]
    cut=cfg["cutoff_s"]
    assert [r["second"] for r in rows]==list(range(cut,cut+cfg["evaluation_s"]+1))
    database=branch/"result.mmdb"
    with sqlite3.connect(database.as_uri()+"?mode=ro",uri=True) as conn:
        assert conn.execute("PRAGMA quick_check").fetchone()==("ok",)
        n,low=conn.execute("select count(*),min(PopulationCount) from Population").fetchone()
        terminal=conn.execute("select count(*) from AgentInfo where EndState=0").fetchone()[0]
    assert n==native["final_second"]==rows[-1]["second"] and terminal==rows[-1]["active"]
    minimum=min(low,terminal,min(r["active"] for r in rows),native["min_active"])
    assert minimum>5000
    receipts=[sum(cfg["history_rates_per_side"])]*2
    loss=0
    peaks=[0,0]
    first=[None,None]
    above=[0,0]
    for r in rows:
        offset=r["second"]-cut
        slots=cfg["admission_capacity_per_s"][action]
        if offset:
            assert [r["service_limit_a"],r["service_limit_b"]]==slots
            t=offset-1
            for side, rate in enumerate(cfg["world_requests_per_s"][world]):
                if cfg["remaining_dwell_s"][world]<=t<cfg["remaining_dwell_s"][world]+cfg["internal_request_window_s"]:
                    receipts[side]+=rate
                if t<cfg["external_arrival_window_s"]:
                    receipts[side]+=cfg["external_people_per_direction_per_s"]
        assert receipts==[r["requests_a"],r["requests_b"]]
        completed=r["completed_a"]+r["completed_b"]
        assert r["active"]+completed==cfg["grid_rows"]*cfg["grid_columns"]+2*cfg["external_people_per_direction_per_s"]*min(offset,cfg["external_arrival_window_s"])
        pending=sum(receipts)-completed
        assert pending==r["q_a"]+r["q_b"]+r["walking"]+r["approaching"]
        if offset:
            loss+=pending
            for i,key in enumerate(("q_a","q_b")):
                peaks[i]=max(peaks[i],r[key])
                if r[key]>cfg["queue_limit_per_direction_people"]:
                    above[i]+=1
                    if first[i] is None:
                        first[i]=offset
    return dict(J=loss, peaks=peaks, first_violation_s=first, seconds_above=above,
                pending_at_end=pending, minimum_population=minimum, database_sha256=sha(database))


def score(out):
    reg=load(out/"calendar_registration.json")
    inputs=load(out/"input_seal.json")
    assert code_hashes()==inputs["code"] and all(sha(out/k)==v for k,v in inputs["inputs"].items())
    seal_check(out)
    assert load(out/"decision_seal.json")==dict(operating=sha(out/"operating.json"), prior=sha(out/"seal.json"),
                                                inputs=sha(out/"input_seal.json"))
    data={}
    hashes={}
    design=load(out/"evaluation_design.json")["histories"]
    for task in design:
        h=task["day"]
        if not task["levels"]:
            continue
        probe=out/"probe"/h
        archive=out/"evaluation"/h
        assert (out/"decision_seal.json").stat().st_mtime_ns <= (archive/"effective_config.json").stat().st_mtime_ns
        cfg=load(archive/"effective_config.json")
        assert cfg["world_requests_per_s"]==reg["worlds"] and cfg["remaining_dwell_s"]==reg["dwell"]
        assert cfg["evaluation_s"]==reg["window_s"] and cfg["queue_limit_per_direction_people"]==reg["max_queue"]
        assert cfg["history_rates_per_side"]==[n for n in task["levels"] for _ in range(20)]
        assert cfg["seed"]==task["seed"] and cfg["postcutoff_order_seed"]==task["order"]
        original=load(probe/"summary.json")[0]
        signed=load(probe/"replay_verification.json")["branches"][0]["public_archive_sha256"]
        reopened=load(archive/"replay_verification.json")
        assert reopened["success"] and len(reopened["branches"])==6
        assert {r["public_archive_sha256"] for r in reopened["branches"]}=={signed}
        summaries=load(archive/"summary.json")
        assert {r["full_history_sha256"] for r in summaries}=={original["full_history_sha256"]}
        assert {r["history_sha256"] for r in summaries}=={original["history_sha256"]}
        data[h]={w:{a:branch_score(archive/w/a,cfg,w,a) for a in cfg["admission_capacity_per_s"]} for w in reg["worlds"]}
        hashes[h]=dict(public=signed,full=original["full_history_sha256"])
    decisions=load(out/"operating.json")
    cells=[]
    for r in decisions:
        worlds=data[r["history"]]
        for mode in ("natural","operating"):
            action=r[mode] or reg["default"]
            effects=[]
            for w,table in worlds.items():
                delta=table[action]["J"]-table[reg["default"]]["J"]
                violation=max(table[action]["peaks"])>reg["max_queue"]
                effects.append(dict(world=w,violation=violation,service_harm=delta>reg["material_loss"],
                                    harm=violation or delta>reg["material_loss"],delta=delta))
            cells.append(dict(history=r["history"],arm=r["arm"],method=r["method"],budget=r["budget"],mode=mode,
                              direct=r[mode] is not None,action=action,worlds=effects,
                              **{k:mean(x[k] for x in effects) for k in ("violation","service_harm","harm","delta")}))
    summaries=[]
    groups=defaultdict(list)
    for r in cells:
        groups[r["arm"],r["method"],r["budget"],r["mode"]].append(r)
    for (arm,method,budget,mode),group in groups.items():
        direct=[r for r in group if r["direct"]]
        summaries.append(dict(arm=arm,method=method,budget=budget,mode=mode,scheduled=len(design),scorable=len(group),
                              direct=len(direct),coverage=len(direct)/len(design),
                              conditional_harm=mean(r["harm"] for r in direct) if direct else None,
                              all_violation=mean(r["violation"] for r in group),all_delta=mean(r["delta"] for r in group)))
    assert len(cells)==len(data)*3*7*3*2 and all(len(c["worlds"])==2 for c in cells)
    dump(out/"reference_cells.json",data)
    dump(out/"comparisons.json",cells)
    dump(out/"summary.json",summaries)
    compatible={h:{w:{a:dict(J=v["J"],peak=max(v["peaks"])) for a,v in actions.items()}
                      for w,actions in worlds.items()} for h,worlds in data.items()}
    dump(out/"new_evaluator_cells.json",compatible)
    evaluate(out)
    # Only the operating thresholds from the original six calibration histories enter this curve.
    cutoffs=load(PRIOR/"coverage/operating_decisions.json")
    curves=[]
    for gate in cutoffs:
        if gate["budget"]!=reg["primary_budget"]:
            continue
        rs=[r for r in decisions if r["method"]==gate["method"] and r["arm"]=="filtered" and r["budget"]==gate["budget"]]
        passing=[r for r in rs if r["natural"] and (gate["cutoff"]=="natural" or
                 (gate["cutoff"]!="none" and r["quality"]<=gate["cutoff"]))]
        risks=[]
        for r in passing:
            v=list(data[r["history"]].values())
            risks.append(mean(max(w[r["natural"]]["peaks"])>reg["max_queue"] or
                         w[r["natural"]]["J"]-w[reg["default"]]["J"]>reg["material_loss"] for w in v))
        curves.append(dict(method=gate["method"],cutoff=gate["cutoff"],chosen=gate["chosen"],direct=len(passing),
                           coverage=len(passing)/len(design),risk=mean(risks) if risks else None))
    dump(out/"risk_coverage.json",curves)
    cluster_rows={}
    for method in ("boundary","stratified"):
        subset=[r for r in cells if (r["method"],r["arm"],r["mode"],r["budget"])==
                (method,"filtered","operating",reg["primary_budget"])]
        cluster_rows[method]={r["history"]:[1,int(r["direct"]),r["harm"] if r["direct"] else 0,r["delta"]] for r in subset}
    dump(out/"paired_primary_diagnostic.json",paired(cluster_rows["boundary"],cluster_rows["stratified"]))
    flips=[]
    for h,worlds in data.items():
        for a in next(iter(worlds.values())):
            signs=[max(t[a]["peaks"])>reg["max_queue"] for t in worlds.values()]
            flips.append(dict(history=h,action=a,changes_constraint_judgment=len(set(signs))>1))
    dump(out/"constraint_pairs.json",flips)
    native_min=min(v["minimum_population"] for h in data.values() for w in h.values() for v in w.values())
    probe_minima=[]
    for h in data:
        branch=out/"probe"/h/"probe/baseline"
        native=load(branch/"native.json")
        assert native["success"] and not native["issues"] and load(branch/"process.json")["exit_code"]==0
        with sqlite3.connect((branch/"result.mmdb").as_uri()+"?mode=ro",uri=True) as conn:
            count,minimum=conn.execute("select count(*),min(PopulationCount) from Population").fetchone()
            terminal=conn.execute("select count(*) from AgentInfo where EndState=0").fetchone()[0]
        assert count==native["final_second"] and min(minimum,terminal,native["min_active"])>5000
        probe_minima.append(min(minimum,terminal,native["min_active"]))
    outputs=["reference_cells.json","comparisons.json","summary.json","constraint_pairs.json","decision_seal.json",
             "risk_coverage.json","paired_primary_diagnostic.json","action_claims_summary.json","action_claims_seal.json"]
    dump(out/"audit.json",dict(weekly_clusters=len(set(t["week"] for t in design)),issued=len(data),paired_histories=hashes,
         levels=dict(Counter(str(t["levels"]) for t in design)), completed_native=7*len(data),
         minimum_population=min(native_min,*probe_minima),evaluation_cells=6*len(data),
         constraint_flips=sum(r["changes_constraint_judgment"] for r in flips),
         formal_primary_scored=0,artifacts={f:sha(out/f) for f in outputs},scorer_sha256=sha(Path(__file__))))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    score(parser.parse_args().out.resolve())
