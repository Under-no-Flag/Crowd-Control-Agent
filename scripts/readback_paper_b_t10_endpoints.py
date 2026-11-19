"""Rebuild primary operating-point counts directly from frame CSVs, without the main score table."""
import argparse
import csv
from fractions import Fraction
from pathlib import Path
from statistics import mean

from decide_paper_b_t10_coverage import passes,verify_decisions
from experiment_paper_b_baselines import load
from paper_b_pilot import dump
from run_paper_b_t10_coverage import verify


def readback(out):
    _,_,reg,root=verify(out)
    verify_decisions(out)
    table={}
    for p in (root/"reference").glob("*/*/*/frames.csv"):
        with p.open(newline="") as f:
            rows=list(csv.DictReader(f))[1:]
        assert len(rows)==140
        pending=sum(int(r["requests_a"])+int(r["requests_b"])-int(r["completed_a"])-int(r["completed_b"]) for r in rows)
        exceeds=any(max(int(r["q_a"]),int(r["q_b"]))>reg["queue_limit"] for r in rows)
        table[p.parents[2].name,p.parents[1].name,p.parent.name]=pending,exceeds
    assert len(table)==216
    budget=14
    decisions=[r for r in load(out/"evaluation_decisions.json") if r["budget"]==budget]
    op=load(out/"operating.json")
    output=[]
    for m in sorted({r["method"] for r in decisions}):
        cuts={"original":op["original"],"natural":"natural"}
        if m in ("boundary","stratified","live_first") and op["selected_cuts"] is not None:
            cuts["calibrated_reachable"]=op["selected_cuts"]["boundary" if m=="live_first" else m]
        for label,cut in cuts.items():
            cost=[]
            harm=[]
            violations=service_harm=0
            for r in decisions:
                if r["method"]!=m:
                    continue
                event=r["event"]
                a=r["action"] if passes(r["quality"],cut) else None
                for w in ("low","high"):
                    loss,unsafe=table[event,w,a or "baseline"]
                    change=loss-table[event,w,"baseline"][0]
                    cost.append(change)
                    violations+=unsafe
                    service_harm+=change>reg["material_person_s"]
                    if a is not None:
                        harm.append(unsafe or change>reg["material_person_s"])
            assert len(cost)==72 and len(harm)%2==0
            output.append(dict(label=label,method=m,cut=cut,direct=len(harm)//2,direct_harm_count=sum(harm),
                       direct_worlds=len(harm),violation_worlds=violations,service_harm_worlds=service_harm,
                       delta=float(mean(map(Fraction,cost)))))
    dump(out/"frame_readback.json",output)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    readback(parser.parse_args().out.resolve())
