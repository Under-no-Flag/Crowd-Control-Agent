"""Freeze an inherited grid of public abstention cutoffs and evaluate its common support."""
import argparse
from collections import Counter
from itertools import permutations
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import sha
from decide_paper_b_advance_commitments import verify
from experiment_paper_b_baselines import load
from experiment_paper_b_native_action_budget import certificate
from paper_b_pilot import ROOT, dump


def freeze(out):
    verify(out)
    gridfile=ROOT/"artifacts/paper_b_baselines/transfer_actions_20261118_v1/coverage/operating_decisions.json"
    calibration=[r for r in load(gridfile) if r["method"]=="stratified" and r["budget"]==4]
    spec=load(out/"registration.json")
    decisions=[r for r in load(out/"decisions.json") if r["arm"]=="published" and r["budget"]==spec["primary_budget"]]
    policies=[]
    for method in spec["methods"]:
        for prior in calibration:
            cut=prior["cutoff"]
            eligible={r["history"]:r["action"] if cut=="natural" or (cut!="none" and r["quality"]<=cut) else None
                      for r in decisions if r["method"]==method}
            policies.append(dict(method=method,cutoff=cut,former_operating=prior["chosen"],actions=eligible))
    file=out/"coverage_grid.json"
    if file.exists():
        raise FileExistsError(file)
    dump(file,policies)
    dump(out/"coverage_seal.json",dict(grid=sha(file),source=sha(gridfile),decisions=sha(out/"decision_seal.json"),
                                      code=sha(Path(__file__))))


def score(out):
    seal=load(out/"coverage_seal.json")
    assert (seal["grid"],seal["decisions"],seal["code"])==(sha(out/"coverage_grid.json"),sha(out/"decision_seal.json"),sha(Path(__file__)))
    reg=load(out/"registration.json")
    reference=load(out/"reference_cells.json")
    curve=[]
    for g in load(out/"coverage_grid.json"):
        directs=[]
        all_loss=[]
        all_violation=[]
        for h,action in g["actions"].items():
            a=action or "baseline"
            t=list(reference[h].values())
            d=[w[a]["J"]-w["baseline"]["J"] for w in t]
            v=[max(w[a]["peaks"])>reg["queue_limit"] for w in t]
            if action:
                directs.append(mean(any((x,y>reg["material_person_s"])) for x,y in zip(v,d)))
            all_loss.append(mean(d))
            all_violation.append(mean(v))
        curve.append(dict(**g,direct=len(directs),conditional_harm=mean(directs) if directs else None,
                          all_loss=mean(all_loss),all_violation=mean(all_violation)))
    compared=[]
    for left in curve:
        if left["method"]!="boundary" or not left["direct"]:
            continue
        for right in curve:
            if right["method"]=="stratified" and right["direct"]==left["direct"]:
                compared.append(dict(n=left["direct"],left_threshold=left["cutoff"],right_threshold=right["cutoff"],
                                     harm_difference=left["conditional_harm"]-right["conditional_harm"],
                                     loss_difference=left["all_loss"]-right["all_loss"]))
    # Uniform draws over every continuation order, conditional on the five common initial purchases.
    bank=load(out/"work_cells.json")
    decisions=load(out/"decisions.json")
    random_results=[]
    for r in decisions:
        if r["method"]!="random" or r["budget"]!=reg["primary_budget"]:
            continue
        ws=r["work_worlds"]
        acts=reg["actions"]
        history=r["history"]
        start=[(w,acts[0]) for w in ws]+[(ws[1],a) for a in acts[1:]]
        remaining=[(w,a) for a in acts[1:] for w in (ws[0],ws[2])]
        counts=Counter()
        for perm in permutations(remaining):
            seen={}
            for w,a in [*start,*perm][:reg["primary_budget"]]:
                v=bank[str(w)][a]
                seen[w,a]=dict(g=[q-reg["queue_limit"] for q in v["peaks"]],J=v["J"])
                if len(seen)>=len(start) and certificate(ws,acts,seen)[0]!="undecided":
                    break
            state,action=certificate(ws,acts,seen)
            counts[state,action,len(seen)]+=1
        random_results.append(dict(history=history,arm=r["arm"],orders=24,
                direct_probability=sum(n for (_,a,_),n in counts.items() if a is not None)/24,
                mean_cells=sum(k[2]*n for k,n in counts.items())/24))
    dump(out/"coverage_curve.json",curve)
    dump(out/"matched_coverage.json",compared)
    dump(out/"random_order_sensitivity.json",random_results)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=["freeze","score"])
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    {"freeze":freeze,"score":score}[args.phase](args.out.resolve())
