"""Reconstruct uncertainty on the earlier 12-event panel without pooling generations."""
import argparse
from pathlib import Path

from analyze_paper_b_t10_risk import quantify
from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from paper_b_pilot import dump
from run_paper_b_t10_coverage import verify
from score_paper_b_t10_coverage import consequences


def prior(out):
    _,old,reg,_=verify(out)
    signed=load(old/"decisions.json")
    truth=load(old/"reference_cells.json")
    assert sha(old/"reference_cells.json")==load(old/"audit.json")["outputs"]["reference_cells.json"]
    hinfo=load(old/"private_design.json")
    strata={r["id"]:(r["envelope"],sum(r["rates"])) for r in hinfo}
    base=load(old/"thresholds.json")["target"]
    selections=[]
    for rival in ("stratified","live_first"):
        selections.append((rival,"frozen",base,base))
        matches=[r for r in load(old/"matched.json") if r["arm"]=="all_strict" and r["rival"]==rival]
        # Prefer the greatest empirical common count. Choice depends only on coverage.
        if matches:
            point=max(matches,key=lambda r:r["n"])
            selections.append((rival,"largest_observed_common",point["l"],point["r"]))
    output=[]
    for rival,name,l,r in selections:
        def events(m,c):
            return {x["history"]:consequences(x,c,truth[x["history"]],reg) for x in signed
                if (x["arm"],x["budget"],x["method"])==("all_strict",14,m)}
        output.append(dict(rival=rival,operating=name,left_cut=l,right_cut=r,
                           **quantify(events("boundary",l),events(rival,r),strata)))
    dump(out/"prior_uncertainty.json",output)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    prior(p.parse_args().out.resolve())
