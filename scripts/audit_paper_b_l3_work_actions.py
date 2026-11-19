"""Enumerate every reachable working-set choice independently of the four held-out outcomes."""
from itertools import permutations
from pathlib import Path

from run_paper_b_bund_direction import sha
from run_paper_b_l3_shared_service import paths,unchanged
from score_paper_b_l3_shared_service import MODELS,service_choice,verify_fixed,work_inputs


if __name__=="__main__":
    verify_fixed()
    cfg,out,_=paths()
    _,costs,_=work_inputs(cfg)
    worlds=cfg["work_histories"]
    rows=[]
    for size in range(len(worlds)+1):
        for ordered in permutations(worlds,size):
            for i in (1,2):
                for budget in cfg["budgets"]:
                    for method in MODELS:
                        if method=="point" and not ordered:
                            continue
                        rule=service_choice(ordered,method,budget,lambda w,t:costs[w,i,t],cfg["material_person_s"])
                        rows.append(dict(start=i,working=list(ordered),budget=budget,method=method,
                                         action=rule["action"],status=rule["status"]))
    deltas=[costs[w,i,"early"]-costs[w,i,"original"] for w in worlds for i in (1,2)]
    unchanged(out/"work_action_support.json",dict(rows=rows,dev_pairs=len(deltas),minimum=min(deltas),maximum=max(deltas),
              material=cfg["material_person_s"],early_choices=sum(r["action"]=="early" for r in rows),
              reachable_actions=sorted({r["action"] for r in rows}),code=sha(Path(__file__))))
