"""Compare exact early certificates under a native action-cell budget on a frozen finite library."""
import argparse
import csv
import random
from pathlib import Path
from statistics import mean

from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump


def certificate(worlds,actions,seen):
    possible=[a for a in actions if all(max(v["g"])<=0 for (w,act),v in seen.items() if act==a)]
    if not possible:
        return "no_common",None
    if len(possible)==1 and all((w,possible[0]) in seen for w in worlds):
        return "common",possible[0]
    if len(seen)<len(worlds)*len(actions):
        return "undecided",None
    best={w:min(seen[w,a]["J"] for a in actions if max(seen[w,a]["g"])<=0) for w in worlds}
    return "common",min(possible,key=lambda a:max(seen[w,a]["J"]-best[w] for w in worlds))


def query(branch,cfg):
    with (branch/"frames.csv").open() as f:
        rows=[{k:int(v) for k,v in x.items()} for x in csv.DictReader(f)][1:]
    assert len(rows)==cfg["evaluation_s"] and load(branch/"process.json")["exit_code"]==0
    margins=[max(r["q_"+s] for r in rows)-cfg["queue_limit_per_direction_people"] for s in ("a","b")]
    loss=sum(r["requests_a"]+r["requests_b"]-r["completed_a"]-r["completed_b"] for r in rows)
    loss+=cfg["delayed_feedback"]["switch_cost_person_s"]*int(branch.name!="baseline")
    return dict(J=loss,g=margins,cost=load(branch/"process.json")["elapsed_s"])


def predict(out):
    cfg=load(ROOT/"config/paper_b_native_action_budget.json")
    store=ROOT/cfg["source"]
    out.mkdir(parents=True,exist_ok=False)
    dump(out/"registration.json",cfg)
    worlds,actions=cfg["worlds"],cfg["actions"]
    center=worlds[1]
    u0=actions[0]
    initial=[(w,u0) for w in worlds]+[(center,a) for a in actions[1:]]
    remaining=[(w,a) for a in actions[1:] for w in (worlds[0],worlds[-1])]
    decisions=[]
    for h in cfg["tasks"]:
        protocol=load(store/h/"effective_config.json")
        for method in ("stratified","random","boundary"):
            for seed in range(cfg["random_orders"] if method=="random" else 1):
                rng=random.Random(seed)
                seen={}
                order=[]
                for cap in cfg["budgets"]:
                    while len(seen)<cap:
                        if len(seen)>=len(initial) and certificate(worlds,actions,seen)[0]!="undecided":
                            break
                        if len(seen)<len(initial):
                            cell=initial[len(seen)]
                        else:
                            pool=[k for k in remaining if k not in seen]
                            def priority(k):
                                w,a=k
                                failed=any(max(v["g"])>0 for (_,act),v in seen.items() if a==act)
                                projection=[i+j-l for i,j,l in zip(seen[center,a]["g"],seen[w,u0]["g"],seen[center,u0]["g"])]
                                return failed,abs(max(projection))
                            cell=rng.choice(pool) if method=="random" else min(pool,key=priority) if method=="boundary" else pool[0]
                        seen[cell]=query(store/h/cell[0]/cell[1],protocol)
                        order.append(cell)
                    state,action=certificate(worlds,actions,seen)
                    decisions.append(dict(history=h,method=method,seed=seed,max_budget=cap,cells=len(seen),queried=list(order),
                                          state=state,action=action,charged_native_s=sum(v["cost"] for v in seen.values())))
    dump(out/"predictions.json",decisions)
    dump(out/"seal.json",dict(code=sha(Path(__file__)),predictions=sha(out/"predictions.json"),registration=sha(out/"registration.json")))


def score(out):
    assert load(out/"seal.json")==dict(code=sha(Path(__file__)),predictions=sha(out/"predictions.json"),registration=sha(out/"registration.json"))
    cfg=load(out/"registration.json")
    truth=load(ROOT/cfg["source"]/"fixed_cells.json")
    alias={"fixed_a":"assist_a","fixed_b":"assist_b","baseline":"baseline"}
    oracle={}
    for h in cfg["tasks"]:
        table={(v["world"],v["action"]):v for v in truth if v["history"]==h}
        feasible=[a for a in alias if all(table[w,alias[a]]["feasible"] for w in cfg["worlds"])]
        if feasible:
            best={w:min(v["loss"] for (world,_),v in table.items() if world==w and v["feasible"]) for w in cfg["worlds"]}
            oracle[h]=min(feasible,key=lambda a:max(table[w,alias[a]]["loss"]-best[w] for w in cfg["worlds"]))
        else:
            oracle[h]=None
    results=[]
    for r in load(out/"predictions.json"):
        assert len({tuple(k) for k in r["queried"]})==r["cells"]<=r["max_budget"]
        if r["state"]!="undecided":
            assert r["action"]==oracle[r["history"]]
        if r["max_budget"]==len(cfg["worlds"])*len(cfg["actions"]):
            assert r["state"]!="undecided"
        results.append(r)
    summary=[]
    for cap in cfg["budgets"]:
        for method in ("stratified","random","boundary"):
            cases=[r for r in results if r["max_budget"]==cap and r["method"]==method]
            summary.append(dict(budget=cap,method=method,certified_fraction=mean(r["state"]!="undecided" for r in cases),
                                mean_cells=mean(r["cells"] for r in cases),mean_native_s=mean(r["charged_native_s"] for r in cases)))
    dump(out/"scores.json",dict(oracle=oracle,summary=summary,unit="two development histories; random orders nested within each history"))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("phase",choices=["predict","score"])
    p.add_argument("output",type=Path)
    a=p.parse_args()
    (predict if a.phase=="predict" else score)(a.output.resolve())
