"""Extend preselected matched histories while maintaining a provable population floor."""
import argparse
from pathlib import Path

from check_paper_b_baseline_t07 import sha
from decide_paper_b_t10_coverage import verify_decisions
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump
from run_paper_b_t10_coverage import native,settings,verify


REG=ROOT/"config/paper_b_t10_clearance.json"


def inputs(out):
    spec=load(REG)
    assert out.resolve()==(ROOT/spec["panel"]).resolve()
    _,_,reg,root=verify(out)
    verify_decisions(out)
    cases={}
    for event in load(out/"events.json"):
        if event["split"]!="evaluation" or event["level"]!=spec["level"] or event["replicate"] not in spec["replicates"]:
            continue
        cfg=settings(event,reg,False)
        floor=cfg["grid_columns"]*cfg["grid_rows"]-2*sum(cfg["history_rates_per_side"])-max(
            sum(v) for v in cfg["world_requests_per_s"].values())*cfg["internal_request_window_s"]
        assert floor>cfg["minimum_active_exclusive"]==5000
        cases[event["id"]]=dict(cfg,evaluation_s=max(spec["windows"]))
    assert len(cases)==6
    seal=dict(protocol=sha(REG),code=sha(Path(__file__)),decisions=sha(out/"evaluation_seal.json"),events=list(cases))
    return spec,root,cases,seal


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=("freeze","run"))
    p.add_argument("out",type=Path)
    a=p.parse_args()
    out=a.out.resolve()
    spec,root,cases,seal=inputs(out)
    target=out/"clearance_seal.json"
    if a.phase=="freeze":
        if target.exists() or (out/"reference.json").exists():
            raise FileExistsError("The window selection must precede primary scoring")
        dump(target,seal)
    else:
        assert load(target)==seal
        for event,cfg in cases.items():
            d=root/"clearance"/event
            assert native(d,cfg)==load(out/"public/evaluation"/(event+".json"))["history"]
            print("clearance",event,flush=True)
