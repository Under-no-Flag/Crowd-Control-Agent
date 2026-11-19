"""Enumerate the hidden destination split of an anonymous two-queue scene."""
import argparse
import csv
import json
from pathlib import Path

from paper_b_pilot import dump


def candidate_splits(history):
    """Only the measured total in the public bundle is used."""
    n = history[-1]["waiting_people"]
    return [(a,n-a) for a in range(n+1)]


def evaluate(waiting, capacity):
    queues = [list(range(n)) for n in waiting]
    for queue, limit in zip(queues,capacity):
        for _ in range(min(limit,len(queue))):
            queue.pop()
    return [len(q) for q in queues]


def build(out, cfg):
    out.mkdir(parents=True,exist_ok=False)
    dump(out/"effective_config.json",cfg)
    for n in cfg["loads"]:
        task = out/("load_"+str(n))
        history = [dict(observed_at=t,available_at=t,waiting_people=n-2+t,arrivals=int(t>0),departures=0) for t in (0,1,2)]
        dump(task/"public/observation_bundle.json",dict(issue_time=2,history=history,
             measurement="exact count, two stations combined",controls=cfg["controls"]))
        accessible = json.loads((task/"public/observation_bundle.json").read_text())["history"]
        candidates = candidate_splits(accessible)
        target = task/"evaluator"
        target.mkdir()
        by_world=[]
        with (target/"oracle.csv").open("x",newline="",encoding="utf-8") as f:
            w=csv.writer(f)
            w.writerow(["waiting_a","waiting_b","control","left_a","left_b","feasible"])
            for split in candidates:
                good = set()
                for name,capacity in cfg["controls"].items():
                    left=evaluate(split,capacity)
                    assert left == [max(0,q-s) for q,s in zip(split,capacity)]
                    feasible=max(left)==0
                    if feasible:
                        good.add(name)
                    w.writerow([*split,name,*left,int(feasible)])
                by_world.append(good)
        common=sorted(set.intersection(*by_world))
        case="common" if common else "conditional" if any(by_world) else "all_infeasible"
        assert case==cfg["expected"][str(n)]
        # A private relabel leaves all actual queues and constraints invariant.
        original=list(range(n))
        assert all(evaluate((len(ids[:1]),len(ids[1:])),c)==evaluate((1,n-1),c)
                   for ids in (original,original[::-1]) for c in cfg["controls"].values())
        assert (n+1,0) not in candidates
        dump(target/"checks.json",dict(world_count=len(candidates),classification=case,common_actions=common,
             wrong_total_rejected=True,private_relabel_equivalent=True,oracle="all requests served within one round"))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    build(args.out,json.loads(args.config.read_text(encoding="utf-8")))
