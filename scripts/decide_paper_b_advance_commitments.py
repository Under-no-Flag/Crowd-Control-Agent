"""Compare open-loop policies with identical public packets and metered native work outcomes."""
import argparse
import csv
from pathlib import Path
from random import Random
from statistics import mean

from calibrate_paper_b_transfer_coverage import quality
from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from experiment_paper_b_native_action_budget import certificate
from paper_b_pilot import ROOT, dump


def select(method, worlds, actions, read_cell, budget, minima, seed):
    seen={}
    initial=[(w,actions[0]) for w in worlds]+[(worlds[1],a) for a in actions[1:]]
    remaining=[(w,a) for a in actions[1:] for w in (worlds[0],worlds[-1])]
    rng=Random(seed)

    def buy(w,a):
        if (w,a) not in seen:
            if len(seen)>=budget:
                raise ValueError("Decision exceeded its native-cell allowance")
            seen[w,a]=read_cell(w,a)
        return seen[w,a]

    if method in ("maintain","rule"):
        action=actions[0]
        if method=="rule" and minima[0]!=minima[1]:
            action=actions[1] if minima[0]>minima[1] else actions[2]
        state="direct"
    elif method=="point":
        options=[a for a in actions if max(buy(worlds[1],a)["g"])<=0]
        action=min(options,key=lambda a:seen[worlds[1],a]["J"]) if options else None
        state="point_feasible" if options else "point_infeasible"
    elif method=="mean":
        state,action="undecided",None
        if budget>=len(worlds)*len(actions):
            for w in worlds:
                for a in actions:
                    buy(w,a)
            options=[a for a in actions if all(mean(seen[w,a]["g"][i] for w in worlds)<=0 for i in (0,1))]
            action=min(options,key=lambda a:mean(seen[w,a]["J"] for w in worlds)) if options else None
            state="mean_feasible" if options else "mean_infeasible"
    else:
        if method not in ("stratified","random","boundary"):
            raise ValueError(method)
        for w,a in initial:
            buy(w,a)
        state,action=certificate(worlds,actions,seen)
        while state=="undecided" and len(seen)<budget:
            pool=[k for k in remaining if k not in seen]
            def priority(k):
                w,a=k
                failed=any(max(v["g"])>0 for (_,act),v in seen.items() if act==a)
                projected=[i+j-l for i,j,l in zip(seen[worlds[1],a]["g"],seen[w,actions[0]]["g"],
                                                 seen[worlds[1],actions[0]]["g"])]
                return failed,abs(max(projected))
            k=rng.choice(pool) if method=="random" else min(pool,key=priority) if method=="boundary" else pool[0]
            buy(*k)
            state,action=certificate(worlds,actions,seen)
    return dict(action=action,state=state,queries=list(seen),cost_s=sum(i["elapsed"] for i in seen.values()))


def signatures(out):
    return dict(code=sha(Path(__file__)),certificate=sha(ROOT/"scripts/experiment_paper_b_native_action_budget.py"),
                design=sha(out/"design_seal.json"),work=sha(out/"work_seal.json"),registration=sha(out/"registration.json"),
                decisions=sha(out/"decisions.json"),public={p.name:sha(p) for p in sorted((out/"public").glob("*.json"))})


def verify(out):
    assert load(out/"decision_seal.json")==signatures(out)


def predict(out):
    if (out/"decision_seal.json").exists() or (out/"decisions.json").exists():
        raise FileExistsError("A decision file already exists")
    reg=load(out/"registration.json")
    design=load(out/"design_seal.json")
    work=Path(design["database_root"])/"work"
    stored=load(out/"work_seal.json")
    calfile=ROOT/reg["public_calibration"]
    assert sha(calfile)==design["calibration"]
    cal=load(calfile)
    actions=reg["actions"]
    def read(w,a):
        branch=work/str(w)/a
        assert sha(branch/"frames.csv")==stored[str(w)][a]
        with (branch/"frames.csv").open() as f:
            rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader(f)][1:]
        assert len(rows)==reg["window_s"] and load(branch/"process.json")["exit_code"]==0
        return dict(g=[max(r["q_"+s] for r in rows)-reg["queue_limit"] for s in ("a","b")],
                    J=sum(r["approaching"]+r["q_a"]+r["q_b"]+r["walking"] for r in rows),
                    elapsed=load(branch/"process.json")["elapsed_s"])
    packets=sorted((out/"public").glob("*.json"))
    assert len(packets)==6
    predictions=[]
    for i,p in enumerate(packets):
        item=load(p)
        assert item["available_at"]<=item["issue_time"]==reg["cutoff_s"]
        residual=quality(item["local_features"],cal)
        for arm in ("masked","published"):
            minima=item["confirmed_minimum_rates"] if arm=="published" else [0,0]
            if arm=="published":
                lo,hi=minima[0],item["total_scheduled_rate"]-minima[1]
                worlds=[lo,(lo+hi)//2,hi]
            else:
                worlds=[2,6,10]
            assert len(set(worlds))==3 and set(worlds).issubset(reg["work_a_rates"])
            for b in reg["budget"]:
                for m in reg["methods"]:
                    choice=select(m,worlds,actions,read,b,minima,i+261260)
                    predictions.append(dict(history=p.stem,arm=arm,method=m,budget=b,quality=residual,
                         work_worlds=worlds,quality_gated=choice["action"] if residual<=1 else None,**choice))
    dump(out/"decisions.json",predictions)
    dump(out/"decision_seal.json",signatures(out))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    predict(p.parse_args().out.resolve())
