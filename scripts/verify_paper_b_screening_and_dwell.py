"""Recheck active population archives, action certificates and primary paired effects."""
import argparse
import csv
from itertools import product
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import sha
from decide_paper_b_screen_region_factorial import verify_decisions
from experiment_paper_b_baselines import load
from run_paper_b_l3_dwell_action_cross import context as dwell_context,verify_seal
from run_paper_b_screen_region_factorial import context,immutable
from score_paper_b_calendar_bridge import branch_score


def screening():
    cfg,work,_,reg,out,_=context()
    verify_decisions(out)
    official=load(out/"verification.json")
    assert all(sha(out/f)==v for f,v in official["files"].items())
    work_cells={}
    for f in (work/"templates").glob("*.json"):
        meta=load(f)
        d=Path(meta["path"])
        model=load(d/"effective_config.json")
        for w,options in meta["cells"].items():
            for a,value in options.items():
                assert sha(d/w/a/"frames.csv")==value
                work_cells[f.stem,int(w),a]=branch_score(d/w/a,model,w,a)
    assert len(work_cells)==63
    decisions=load(out/"policies.json")
    claims={(r["event"],r["arm"],r["region"]):r for r in load(out/"claims.json")}
    for row in decisions:
        if row["arm"] in ("maintain","rule"):
            continue
        p=load(out/"public"/(row["event"]+".json"))
        lo,hi=p["booked"][0],p["total"]-p["booked"][1]
        worlds=list(product(row["pool"],[lo,(lo+hi)//2,hi]))
        subsets=[0,1] if row["region"]=="both" else [0]
        safe=lambda h,w,a:all(work_cells[h,w,a]["peaks"][i]<=reg["queue_limit"] for i in subsets)
        feasible=[a for a in reg["actions"] if all(safe(h,w,a) for h,w in worlds)] if worlds else []
        full=claims[row["event"],row["arm"],row["region"]]
        assert full["full_cells"]==len(worlds)*len(reg["actions"])
        for a,verdict in full["judgments"].items():
            assert verdict==("unknown" if not worlds else "permit" if a in feasible else "reject")
        if not worlds:
            assert row["state"]=="no_compatible_history"
        if row["state"]=="no_common":
            assert worlds and not feasible
        if row["action"] is not None:
            assert row["action"] in feasible
            best={(h,w):min(work_cells[h,w,a]["J"] for a in reg["actions"] if safe(h,w,a)) for h,w in worlds}
            oracle=min(feasible,key=lambda a:max(work_cells[h,w,a]["J"]-best[h,w] for h,w in worlds))
            assert row["action"]==oracle
        assert len(set(map(tuple,row["queries"])))==len(row["queries"])<=row["cap"]
        assert row["spent"]==row["history_seconds"]+(reg["cutoff_s"]+reg["window_s"])*len(row["queries"])<=row["limit"]
    native=load(out/"inventory.json")
    table={}
    for r in native:
        file=Path(r["db"])
        assert sha(file)==r["database_sha256"] and sha(file.parent/"frames.csv")==r["frames_sha"]
        if r["phase"]!="reference":
            continue
        with (file.parent/"frames.csv").open(newline="") as f:
            series=list(csv.DictReader(f))[1:]
        for t in sorted({140,len(series)}):
            seg=series[:t]
            wait=sum(int(v["requests_a"])+int(v["requests_b"])-int(v["completed_a"])-int(v["completed_b"]) for v in seg)
            exceeds=any(max(int(v["q_a"]),int(v["q_b"]))>reg["queue_limit"] for v in seg)
            table[r["event"],r["world"],r["action"],t]=wait,exceeds
    events=load(out/"events.json")
    results=load(out/"paired_contrasts.json")
    opts={(r["event"],r["arm"],r["region"]):r["action"] or reg["actions"][0] for r in decisions}
    for label,arm1,z1,arm2,z2 in (("A","joint","both","coarse","both"),("B","joint","both","joint","target")):
        for group,t in (("primary",140),("lower_short",140),("lower_long",240)):
            effects=[]
            for e in events:
                if group!="primary" and e["level"]:
                    continue
                for world in ("low","high"):
                    h=e["id"]
                    base,_=table[h,world,reg["actions"][0],t]
                    def bad(arm,region):
                        wait,exceeds=table[h,world,opts[h,arm,region],t]
                        return int(exceeds or wait-base>reg["material_person_s"])
                    effects.append(bad(arm1,z1)-bad(arm2,z2))
            record=next(r for r in results if r["group"]==group and r["pair"]==label)
            assert mean(effects)==record["delta"] and effects.count(-1)==record["prevented"] and effects.count(1)==record["introduced"]
    immutable(out/"readback.json",dict(databases=len(native),work_cells=len(work_cells),window_records=len(table),
              primary_comparisons_verified=6,verification=sha(out/"verification.json"),code=sha(Path(__file__))))


def dwell():
    cfg,_,_,out,_,seeds=dwell_context()
    verify_seal(out)
    signed=load(out/"verification.json")
    assert all(sha(out/f)==v for f,v in signed["files"].items())
    values={}
    for r in load(out/"cells.json"):
        b=out/"native"/r["seed"]/r["state"]/"reference"/r["action"]
        assert sha(b/"behavior.mmdb")==r["db_sha256"]
        cut=load(b.parents[1]/"effective_config.json")["cutoff_s"]
        with (b/"frames.csv").open(newline="") as f:
            entries=[row for row in csv.DictReader(f) if cut<int(row["second"])<=cut+cfg["horizon"]]
        assert len(entries)==cfg["horizon"]
        loss=sum(sum(int(v[k]) for k in ("up_requests","down_requests"))-sum(int(v[k]) for k in ("up_arrivals","down_arrivals")) for v in entries)
        assert loss==r["burden"]
        values[r["seed"],r["state"],r["action"]]=loss
    for r in load(out/"paired_interactions.json"):
        seed,a=r["seed"],r["action"]
        effect=[values[seed,s,a]-values[seed,s,"two_way"] for s in ("ready","remaining_dwell")]
        assert effect[1]-effect[0]==r["interaction"]
    immutable(out/"readback.json",dict(databases=len(values),checked_interactions=2*len(seeds),verification=sha(out/"verification.json"),
              code=sha(Path(__file__))))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study",choices=["screening","dwell"])
    (screening if parser.parse_args().study=="screening" else dwell)()
