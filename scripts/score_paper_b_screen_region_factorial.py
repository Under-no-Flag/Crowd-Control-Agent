"""Independent all-region evaluation of the sealed Paper B factorial decisions."""
import csv
from collections import Counter,defaultdict
from pathlib import Path
from statistics import mean

import numpy as np

from check_paper_b_baseline_t07 import sha
from decide_paper_b_screen_region_factorial import verify_decisions
from experiment_paper_b_baselines import load
from probe_paper_b_history_transfer import features
from run_paper_b_screen_region_factorial import context,configuration,immutable,register
from score_paper_b_advance_commitments import check_replays
from score_paper_b_calendar_bridge import branch_score


def read_truth(events,cfg,reg,out,root):
    inventory=[]
    cells=[]
    for event in events:
        h=event["id"]
        packet=load(out/"public"/(h+".json"))
        probe=root/"public"/h
        ref=root/"reference"/h
        assert check_replays(probe)==check_replays(ref)
        assert check_replays(ref)[1]==packet["history"] and features(probe/"public_positions.csv.gz")==packet["features"]
        assert (out/"decision_seal.json").stat().st_mtime_ns<=(ref/"effective_config.json").stat().st_mtime_ns
        for phase,directory in (("public",probe),("reference",ref)):
            effective=configuration(event,phase,cfg,reg)
            assert effective==load(directory/"effective_config.json")
            for world in effective["world_requests_per_s"]:
                for action in effective["admission_capacity_per_s"]:
                    branch=directory/world/action
                    z=branch_score(branch,effective,world,action)
                    inventory.append(dict(event=h,world=world,action=action,phase=phase,db=str(branch/"result.mmdb"),
                                     database_sha256=z["database_sha256"],minimum=z["minimum_population"],frames_sha=sha(branch/"frames.csv")))
                    if phase=="public":
                        continue
                    with (branch/"frames.csv").open(newline="") as stream:
                        rows=list(csv.DictReader(stream))[1:]
                    windows=sorted({cfg["windows"]["primary"],effective["evaluation_s"]})
                    for t in windows:
                        segment=rows[:t]
                        assert len(segment)==t
                        wait=[sum(int(r[k]) for k in ("walking","approaching","q_a","q_b")) for r in segment]
                        peaks=[max(int(r[k]) for r in segment) for k in ("q_a","q_b")]
                        if t==effective["evaluation_s"]:
                            assert (sum(wait),peaks,wait[-1])==(z["J"],z["peaks"],z["pending_at_end"])
                        cells.append(dict(event=h,world=world,action=action,window=t,J=sum(wait),peaks=peaks,remaining=wait[-1]))
    assert len(inventory)==len({r["db"] for r in inventory})==len(events)*7
    index={(r["event"],r["world"],r["action"],r["window"]):r for r in cells}
    for r in cells:
        base=index[r["event"],r["world"],reg["actions"][0],r["window"]]
        r["loss"]=r["J"]-base["J"]
        r["a"],r["b"]=[n>reg["queue_limit"] for n in r["peaks"]]
        r["violation"]=r["a"] or r["b"]
        r["service"]=r["loss"]>reg["material_person_s"]
        r["harm"]=r["violation"] or r["service"]
    immutable(out/"inventory.json",inventory)
    immutable(out/"reference_cells.json",cells)
    return index


def strata_bootstrap(events,values):
    strata=defaultdict(list)
    for event in events:
        strata[event["level"],event["envelope"]].append(values[event["id"]])
    rng=np.random.default_rng(19121988)
    sums=np.zeros(4000)
    for group in strata.values():
        sums+=rng.choice(group,size=(4000,len(group)),replace=True).sum(axis=1)
    return [float(v) for v in np.quantile(sums/len(events),[.025,.975])]


def evaluate(cfg,reg,out,events,table):
    policies=load(out/"policies.json")
    claims=load(out/"claims.json")
    worlds=("low","high")
    base=reg["actions"][0]
    scores=[]
    for d in policies:
        h=d["event"]
        actual=d["action"] or base
        for t in cfg["windows"].values():
            if (h,worlds[0],actual,t) not in table:
                continue
            rows=[table[h,w,actual,t] for w in worlds]
            scores.append(dict(event=h,arm=d["arm"],region=d["region"],window=t,direct=d["action"] is not None,
                         action=actual,state=d["state"],queries=len(d["queries"]),spent=d["spent"],serial=d["serial_native_s"],
                         harmful_worlds=[r["harm"] for r in rows],
                         **{k:mean(r[k] for r in rows) for k in ("a","b","violation","service","harm","loss")}))
    # The matched-size comparator averages all subsets inside each event, never as new events.
    labels=defaultdict(list)
    for row in scores:
        arm="matched_size" if row["arm"].startswith("size_") else row["arm"]
        labels[arm,row["region"],row["window"],row["event"]].append(row)
    weighted={}
    for key,rows in labels.items():
        weighted[key]={k:mean(r[k] for r in rows) for k in ("direct","a","b","violation","service","harm","loss","spent","queries","serial")}
        weighted[key]["direct_harm"]=mean(r["direct"]*r["harm"] for r in rows)
    main=[]
    contrast=[]
    subgroups=[("primary",events,140),("lower_short",[e for e in events if not e["level"]],140),
               ("lower_long",[e for e in events if not e["level"]],240)]
    for group,members,t in subgroups:
        ids=[e["id"] for e in members]
        for arm,region in sorted({(a,z) for a,z,_,_ in labels}):
            rows=[weighted[arm,region,t,h] for h in ids]
            coverage=mean(r["direct"] for r in rows)
            main.append(dict(group=group,arm=arm,region=region,histories=len(ids),
                         risk=mean(r["direct_harm"] for r in rows)/coverage if coverage else None,
                         **{k:mean(r[k] for r in rows) for k in rows[0] if k!="direct_harm"}))
        pairs=[("A",("joint","both"),("coarse","both")),("B",("joint","both"),("joint","target")),
               ("matched_count",("joint","both"),("matched_size","both")),("history_point",("joint","both"),("nearest","both")),
               ("B_coarse",("coarse","both"),("coarse","target"))]
        for name,left,right in pairs:
            l=[weighted[*left,t,h] for h in ids]
            r=[weighted[*right,t,h] for h in ids]
            diffs={h:x["harm"]-y["harm"] for h,x,y in zip(ids,l,r,strict=True)}
            record=dict(group=group,pair=name,delta=mean(diffs.values()),interval=strata_bootstrap(members,diffs),
                        **{k:mean(x[k]-y[k] for x,y in zip(l,r,strict=True)) for k in ("loss","direct","violation","service")})
            if name!="matched_count":
                aligned=[(labels[*left,t,h][0],labels[*right,t,h][0]) for h in ids]
                outcome_pairs=[(p,q) for x,y in aligned for p,q in zip(x["harmful_worlds"],y["harmful_worlds"],strict=True)]
                record.update(changed=sum(x["action"]!=y["action"] for x,y in aligned),
                              prevented=sum(q and not p for p,q in outcome_pairs),
                              introduced=sum(p and not q for p,q in outcome_pairs),
                              surfaced=sum(x["direct"] and not y["direct"] for x,y in aligned),
                              withheld=sum(y["direct"] and not x["direct"] for x,y in aligned))
                assert abs(record["delta"]-(record["introduced"]-record["prevented"])/(len(ids)*2))<1e-10
            contrast.append(record)
        interaction={h:weighted["joint","both",t,h]["harm"]-weighted["joint","target",t,h]["harm"]
                       -weighted["coarse","both",t,h]["harm"]+weighted["coarse","target",t,h]["harm"] for h in ids}
        contrast.append(dict(group=group,pair="interaction",delta=mean(interaction.values()),interval=strata_bootstrap(members,interaction)))
    immutable(out/"policy_scores.json",scores)
    immutable(out/"operating_results.json",main)
    immutable(out/"paired_contrasts.json",contrast)
    score_claims(cfg,reg,out,claims,table,subgroups)


def score_claims(cfg,reg,out,claims,table,subgroups):
    judgments={(d["event"],d["arm"],d["region"]):d["judgments"] for d in claims}
    results=[]
    withdrawn=[]
    for group,events,t in subgroups:
        for arm in ("coarse","joint","nearest"):
            for region in ("target","both"):
                counts=Counter()
                for e in events:
                    h=e["id"]
                    for a in reg["actions"]:
                        label=judgments[h,arm,region][a]
                        for w in ("low","high"):
                            r=table[h,w,a,t]
                            counts[label+"_"+("unsafe" if r["violation"] else "feasible")]+=1
                            if label=="permit":
                                counts["permit_service_harm"]+=int(r["service"])
                unsafe=sum(counts[label+"_unsafe"] for label in ("permit","reject","unknown"))
                safe=sum(counts[label+"_feasible"] for label in ("permit","reject","unknown"))
                assert unsafe+safe==len(events)*len(reg["actions"])*2
                results.append(dict(group=group,arm=arm,region=region,counts=dict(counts),
                       actually_unsafe=unsafe,actually_feasible=safe,
                       false_permit_rate=counts["permit_unsafe"]/unsafe if unsafe else None,
                       false_reject_rate=counts["reject_feasible"]/safe if safe else None))
            counts=Counter()
            for e in events:
                h=e["id"]
                for a in reg["actions"]:
                    target=judgments[h,arm,"target"][a]
                    both=judgments[h,arm,"both"][a]
                    assert target=="permit" or both!="permit"
                    if (target,both)!=("permit","reject"):
                        continue
                    counts["withdrawn_event_actions"]+=1
                    for w in ("low","high"):
                        r=table[h,w,a,t]
                        key="both_areas" if r["a"] and r["b"] else "target_only" if r["a"] else "other_only" if r["b"] else "neither"
                        counts[key]+=1
            withdrawn.append(dict(group=group,arm=arm,counts=dict(counts)))
    immutable(out/"claim_errors.json",results)
    immutable(out/"withdrawn_permissions.json",withdrawn)


if __name__=="__main__":
    cfg,work,library,reg,out,root=context()
    events=register()
    verify_decisions(out)
    cells=read_truth(events,cfg,reg,out,root)
    evaluate(cfg,reg,out,events,cells)
    files=["decision_seal.json","inventory.json","reference_cells.json","policy_scores.json","operating_results.json",
           "paired_contrasts.json","claim_errors.json","withdrawn_permissions.json"]
    inventory=load(out/"inventory.json")
    immutable(out/"verification.json",dict(scorer=sha(Path(__file__)),files={f:sha(out/f) for f in files},
              histories=len(events),native_references=sum(r["phase"]=="reference" for r in inventory),
              native_probes=sum(r["phase"]=="public" for r in inventory),reference_windows=len(cells),
              minimum=min(r["minimum"] for r in inventory)))
