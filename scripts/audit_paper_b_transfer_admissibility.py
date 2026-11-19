"""Compare action-set claims with held-out physical feasibility and service consequences."""
import argparse
from pathlib import Path
from statistics import mean

from experiment_paper_b_baselines import digest,load,native_cell
from paper_b_pilot import ROOT,dump


def claim(out):
    cfg=load(out/"registration.json")
    archive=ROOT/cfg["source"]
    spec=load(archive/"registration.json")
    results=[]
    frozen=load(out/"predictions.json")
    for r in frozen:
        if r["budget"]!=cfg["primary_budget"] or r["method"]!="stratified":
            continue
        regions=[0] if r["arm"]=="target_only" else [0,1]
        for action in spec["action_order"]:
            margins=[]
            for rate in r["admitted"]:
                d=archive/cfg["priors"][rate]
                run=load(d/"effective_config.json")
                for world in cfg["worlds"]:
                    cell=native_cell(d/world/action,run,action,spec)
                    margins.append(max(cell["g"][i] for i in regions))
            maximum=max(margins) if margins else None
            results.append(dict(history=r["history"],arm=r["arm"],action=action,
                                accepted=maximum<=0 if maximum is not None else None,maximum_signed_margin=maximum))
    path=out/"action_claims.json"
    if path.exists():
        raise FileExistsError(path)
    dump(path,results)
    dump(out/"action_claims_seal.json",dict(claims=digest(path),code=digest(Path(__file__)),parent=digest(out/"seal.json")))


def evaluate(out):
    path=out/"action_claims.json"
    assert load(out/"action_claims_seal.json")==dict(claims=digest(path),code=digest(Path(__file__)),parent=digest(out/"seal.json"))
    truth=load(out/"new_evaluator_cells.json")
    spec=load(ROOT/load(out/"registration.json")["source"]/"registration.json")
    cells=[]
    for r in load(path):
        for w,alternatives in truth[r["history"]].items():
            actual=alternatives[r["action"]]
            feasible=actual["peak"]<=spec["max_queue_per_side_people"]
            allowed=[a["J"] for a in alternatives.values() if a["peak"]<=spec["max_queue_per_side_people"]]
            loss=actual["J"]-alternatives[spec["default_action"]]["J"]
            cells.append(dict(**r,world=w,feasible=feasible,delta_J=loss,
                              harm=not feasible or loss>spec["material_loss_person_s"],
                              regret_among_feasible=actual["J"]-min(allowed) if feasible else None))
    dump(out/"action_claims_evaluated.json",cells)
    summary=[]
    for arm in sorted({c["arm"] for c in cells}):
        rows=[c for c in cells if c["arm"]==arm]
        accepted=[c for c in rows if c["accepted"] is True]
        rejected=[c for c in rows if c["accepted"] is False]
        summary.append(dict(arm=arm,action_world_rows=len(rows),accepted=len(accepted),
                            infeasible_accepted=sum(not c["feasible"] for c in accepted),harmful_accepted=sum(c["harm"] for c in accepted),
                            feasible_rejected=sum(c["feasible"] for c in rejected),rejected=len(rejected),
                            average_delta_J_accepted=mean(c["delta_J"] for c in accepted) if accepted else None))
    dump(out/"action_claims_summary.json",summary)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["claim","evaluate"])
    p.add_argument("out",type=Path)
    args=p.parse_args()
    {"claim":claim,"evaluate":evaluate}[args.phase](args.out.resolve())
