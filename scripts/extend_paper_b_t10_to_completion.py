"""Follow the entire six-event time-window panel beyond its administrative 420s cutoff."""
import argparse
import math
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from paper_b_pilot import dump
from run_paper_b_t10_clearance import inputs
from run_paper_b_t10_coverage import native
from score_paper_b_advance_commitments import check_replays
from score_paper_b_calendar_bridge import branch_score
from score_paper_b_t10_clearance import frames


def freeze(out):
    _,root,cases,parent=inputs(out)
    assert load(out/"clearance_seal.json")==parent
    target=out/"completion_extension.json"
    if target.exists():
        raise FileExistsError(target)
    proof={h:sha(root/"clearance"/h/"replay_verification.json") for h in cases}
    dump(target,dict(code=sha(Path(__file__)),registration=sha(out/"clearance_seal.json"),
        horizon=900,source_replays=proof,events=list(cases),reason="After reading the 420s records, 35/36 paths were censored. Follow every originally selected path, including the already cleared one, without modifying actions or demand. One additional fixed cap, no further adaptive tuning. Distinguish physical completion of all issued requests from queue clearance, retain remaining censoring.",floor=5080))


def verify_extension(out):
    _,root,cases,parent=inputs(out)
    seal=load(out/"completion_extension.json")
    assert seal["code"]==sha(Path(__file__)) and seal["events"]==list(cases)
    assert seal["registration"]==sha(out/"clearance_seal.json") and load(out/"clearance_seal.json")==parent
    assert all(sha(root/"clearance"/h/"replay_verification.json")==v for h,v in seal["source_replays"].items())
    return root,cases,seal


def score(out):
    root,cases,seal=verify_extension(out)
    results=[]
    for event,short_cfg in cases.items():
        long=root/"completion"/event
        short=root/"clearance"/event
        cfg=dict(short_cfg,evaluation_s=seal["horizon"])
        assert load(long/"effective_config.json")==cfg and check_replays(long)==check_replays(short)
        assert (out/"completion_extension.json").stat().st_mtime_ns<=(long/"effective_config.json").stat().st_mtime_ns
        for w in cfg["world_requests_per_s"]:
            arrivals_end=max(cfg["external_arrival_window_s"],cfg["remaining_dwell_s"][w]+cfg["internal_request_window_s"])
            for a,capacities in cfg["admission_capacity_per_s"].items():
                source=frames(short/w/a/"frames.csv")
                r=frames(long/w/a/"frames.csv")
                assert len(source)==421 and r[:421]==source and len(r)==901
                b=long/w/a
                v=branch_score(b,cfg,w,a)
                pending=[x["requests_a"]+x["requests_b"]-x["completed_a"]-x["completed_b"] for x in r]
                done=next((t for t in range(arrivals_end,len(r)) if pending[t]==0),None)
                assert done is None or not any(pending[done:])
                end=source[-1]
                assert end["approaching"]==0 and 420>=arrivals_end
                # No new admissions demand can reach the queues after 420; their drain follows the posted slots exactly.
                qtime=420+max(math.ceil(end["q_"+side]/cap) for side,cap in zip(("a","b"),capacities))
                assert qtime<len(r) and all(x["q_a"]+x["q_b"]==0 for x in r[qtime:])
                if qtime>420:
                    assert r[qtime-1]["q_a"]+r[qtime-1]["q_b"]>0
                results.append(dict(event=event,world=w,action=a,clearance_second=done,pending_end=pending[-1],
                    last_queue_occupied=max((t for t,x in enumerate(r) if x["q_a"]+x["q_b"]),default=None),
                    crossing_after_420=any(t is not None and t>420 for t in v["first_violation_s"]),
                    violation=max(v["peaks"])>cfg["queue_limit_per_direction_people"],J=v["J"],minimum=v["minimum_population"],
                    prefix_rows=len(source),database=str(b/"result.mmdb"),sha256=v["database_sha256"]))
    dump(out/"completion_cells.json",results)
    resolved=[r["clearance_second"] for r in results if r["clearance_second"] is not None]
    dump(out/"completion_audit.json",dict(cells=sha(out/"completion_cells.json"),protocol=sha(out/"completion_extension.json"),
        count=len(results),minimum=min(r["minimum"] for r in results),complete=len(resolved),
        first=min(resolved) if resolved else None,last=max(resolved) if resolved else None))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=("freeze","run","score"))
    p.add_argument("out",type=Path)
    p.add_argument("--shard",type=int,choices=(0,1,2),default=0)
    args=p.parse_args()
    out=args.out.resolve()
    if args.phase=="freeze":
        freeze(out)
    elif args.phase=="score":
        score(out)
    else:
        root,cases,seal=verify_extension(out)
        for j,(event,cfg) in enumerate(cases.items()):
            if j%3==args.shard:
                d=root/"completion"/event
                assert native(d,dict(cfg,evaluation_s=seal["horizon"]))==load(out/"public/evaluation"/(event+".json"))["history"]
                print("completed extension",event,flush=True)
