"""Re-evaluate the six earlier cases and tabulate the prospectively sealed twelve separately."""
import argparse
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import sha
from decide_paper_b_multi_history import choose,order_templates,outcome_reader
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump


def compare(out):
    spec=load(out/"registration.json")
    parent=ROOT/spec["parent"]
    reg=load(parent/"registration.json")
    audit=load(parent/"audit.json")
    assert sha(parent/"reference_cells.json")==audit["outputs"]["reference_cells.json"]
    truth=load(parent/"reference_cells.json")
    templates={p.stem:load(p) for p in (out/"templates").glob("*.json")}
    widths=load(ROOT/spec["calibration"])["widths"]
    read=outcome_reader(templates,reg)
    previous=[]
    for i,p in enumerate(sorted((parent/"public").glob("*.json"))):
        item=load(p)
        lo,hi=item["confirmed_minimum_rates"][0],item["total_scheduled_rate"]-item["confirmed_minimum_rates"][1]
        for arm in spec["arms"]:
            distances,pool=order_templates(item["local_features"],templates,widths,arm)
            for b in spec["budget"]:
                r=choose("boundary",pool,[lo,(lo+hi)//2,hi],reg["actions"],item["confirmed_minimum_rates"],b,read,i+261351)
                action=r["action"] or reg["actions"][0]
                cells=truth[p.stem]
                delta=[w[action]["J"]-w["baseline"]["J"] for w in cells.values()]
                violation=[max(w[action]["peaks"])>reg["queue_limit"] for w in cells.values()]
                previous.append(dict(history=p.stem,arm=arm,budget=b,pool=pool,state=r["state"],action=r["action"],delta=mean(delta),
                                     violation=mean(violation),harm=mean(y or d>reg["material_person_s"] for y,d in zip(violation,delta))))
    dump(out/"retrospective.json",previous)
    summary=[]
    for arm in spec["arms"]:
        for b in spec["budget"]:
            s=[r for r in previous if r["arm"]==arm and r["budget"]==b]
            summary.append(dict(arm=arm,budget=b,admit=sum(bool(r["pool"]) for r in s),
                       direct=sum(r["action"] is not None for r in s),violation=mean(r["violation"] for r in s),
                       delta=mean(r["delta"] for r in s)))
    dump(out/"retrospective_summary.json",summary)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    compare(p.parse_args().out.resolve())
