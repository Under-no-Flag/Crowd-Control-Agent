"""Factorial supplementary T12 test of work-template omission and missing public summaries."""
import argparse
from itertools import product
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import sha
from decide_paper_b_multi_history import choose,outcome_reader,verify
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump


def freeze(out):
    verify(out)
    sealfile=out/"degradation_seal.json"
    if sealfile.exists() or (out/"audit.json").exists():
        raise FileExistsError("Freeze the supplementary table before scoring")
    spec=load(out/"registration.json")
    reg=load(ROOT/spec["parent"]/"registration.json")
    bank={p.stem:load(p) for p in (out/"templates").glob("*.json")}
    read=outcome_reader(bank,reg)
    widths=load(ROOT/spec["calibration"])["widths"]
    signed={(r["history"],r["method"]):r for r in load(out/"decisions.json") if r["arm"]=="all_strict" and r["budget"]==spec["primary_budget"]}
    masks={"all":[0,1,2],"occupancy_only":[0],"crossings_only":[1,2]}
    decisions=[]
    for i,p in enumerate(sorted((out/"public").glob("*.json"))):
        h=p.stem
        packet=load(p)
        lo,hi=packet["booked"][0],packet["total"]-packet["booked"][1]
        for omitted,(mask,columns) in product(["none",*sorted(bank)],masks.items()):
            distances={k:max(abs(packet["features"][j]-v["features"][j])/widths[j] for j in columns)
                       for k,v in bank.items() if k!=omitted}
            passing=sorted((k for k in distances if distances[k]<=1),key=lambda k:(distances[k],k))
            r=choose("live_first",passing,[lo,(lo+hi)//2,hi],reg["actions"],packet["booked"],
                     spec["primary_budget"],read,261351+i)
            if omitted=="none" and mask=="all":
                original=signed[h,"live_first"]
                assert (r["action"],r["state"],r["queries"])==(original["action"],original["state"],original["queries"])
            decisions.append(dict(history=h,omitted=omitted,mask=mask,admitted=passing,action=r["action"],state=r["state"]))
    dump(out/"degradation_decisions.json",decisions)
    dump(sealfile,dict(design="4 template sets crossed with 3 feature masks. Earlier-failure-aware stratified ordering, same primary cap, unchanged booking register, default and scoring. No truth-family label for template removal.",
         parent=sha(out/"decisions_seal.json"),decisions=sha(out/"degradation_decisions.json"),code=sha(Path(__file__))))


def score(out):
    seal=load(out/"degradation_seal.json")
    assert seal["parent"]==sha(out/"decisions_seal.json") and seal["code"]==sha(Path(__file__)) and seal["decisions"]==sha(out/"degradation_decisions.json")
    reg=load(ROOT/load(out/"registration.json")["parent"]/"registration.json")
    raw=load(out/"degradation_decisions.json")
    truth=load(out/"reference_cells.json")
    scores=[]
    for omit,mask in sorted({(r["omitted"],r["mask"]) for r in raw}):
        cases=[r for r in raw if (r["omitted"],r["mask"])==(omit,mask)]
        direct=[]
        losses=[]
        violations=[]
        for r in cases:
            t=list(truth[r["history"]].values())
            a=r["action"] or "baseline"
            d=[v[a]["J"]-v["baseline"]["J"] for v in t]
            v=[max(vv[a]["peaks"])>reg["queue_limit"] for vv in t]
            if r["action"]:
                direct.append(mean(bad or diff>reg["material_person_s"] for bad,diff in zip(v,d)))
            losses.append(mean(d))
            violations.append(mean(v))
        scores.append(dict(omitted=omit,mask=mask,direct=len(direct),risk=mean(direct) if direct else None,
                    empty=sum(not r["admitted"] for r in cases),mean_templates=mean(len(r["admitted"]) for r in cases),
                    all_delta=mean(losses),all_violation=mean(violations)))
    dump(out/"degradation_scores.json",scores)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["freeze","score"])
    p.add_argument("out",type=Path)
    a=p.parse_args()
    {"freeze":freeze,"score":score}[a.phase](a.out.resolve())
