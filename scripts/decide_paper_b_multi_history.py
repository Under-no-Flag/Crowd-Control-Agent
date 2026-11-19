"""Filter actual signed histories and meter every requested (history, future, action) cell."""
import argparse
import csv
from functools import lru_cache
from pathlib import Path
from random import Random
from statistics import mean

from check_paper_b_baseline_t07 import sha
from experiment_paper_b_baselines import load
from experiment_paper_b_native_action_budget import certificate
from paper_b_pilot import ROOT,dump


def order_templates(observed,templates,widths,arm):
    distances={k:max(abs(x-y)/w for x,y,w in zip(observed,t["features"],widths,strict=True)) for k,t in templates.items()}
    ordered=sorted(templates,key=lambda k:(distances[k],k))
    pool=[k for k in ordered if distances[k]<=1]
    if arm=="all_coarse":
        pool=ordered
    elif arm=="single_strict":
        pool=[k for k in pool if k=="original"]
    elif arm=="nearest_strict":
        pool=pool[:1]
    elif arm!="all_strict":
        raise ValueError(arm)
    return distances,pool


def choose(method,pool,splits,actions,booked,cap,read,seed):
    seen={}
    def buy(world,action):
        key=world,action
        if key not in seen:
            if len(seen)>=cap:
                raise ValueError("Unfunded native result requested")
            seen[key]=read(world,action)
        return seen[key]
    if method in ("maintain","rule"):
        action=actions[0]
        if method=="rule" and booked[0]!=booked[1]:
            action=actions[1 if booked[0]>booked[1] else 2]
        state="direct"
    elif not pool:
        state,action="no_compatible_history",None
    elif method=="point":
        w=pool[0],splits[1]
        feasible=[a for a in actions if max(buy(w,a)["g"])<=0]
        action=min(feasible,key=lambda a:seen[w,a]["J"]) if feasible else None
        state="point_feasible" if feasible else "point_infeasible"
    else:
        worlds=[(h,s) for s in (splits[1],splits[0],splits[2]) for h in pool]
        central=worlds[0]
        if method=="mean":
            state,action="undecided",None
            if cap>=len(worlds)*len(actions):
                for w in worlds:
                    for a in actions:
                        buy(w,a)
                feasible=[a for a in actions if all(mean(seen[w,a]["g"][i] for w in worlds)<=0 for i in (0,1))]
                action=min(feasible,key=lambda a:sum(seen[w,a]["J"] for w in worlds)) if feasible else None
                state="mean_feasible" if feasible else "mean_infeasible"
        else:
            if method not in ("random","stratified","live_first","boundary"):
                raise ValueError(method)
            rng=Random(seed)
            initial=[(w,actions[0]) for w in worlds]+[(central,a) for a in actions[1:]]
            for w,a in initial[:cap]:
                buy(w,a)
            state,action=certificate(worlds,actions,seen)
            while state=="undecided" and len(seen)<cap:
                remaining=[(w,a) for a in actions[1:] for w in worlds if (w,a) not in seen]
                def priority(cell):
                    w,a=cell
                    failed=any(max(v["g"])>0 for (_,other),v in seen.items() if a==other)
                    if method=="live_first":
                        return (failed,)
                    margins=[x+y-z for x,y,z in zip(seen[central,a]["g"],seen[w,actions[0]]["g"],seen[central,actions[0]]["g"])]
                    return failed,abs(max(margins))
                if method=="random":
                    key=rng.choice(remaining)
                elif method=="stratified":
                    key=remaining[0]
                else:
                    key=min(remaining,key=priority)
                buy(*key)
                state,action=certificate(worlds,actions,seen)
    return dict(state=state,action=action,queries=[[h,s,a] for (h,s),a in seen],
                elapsed=sum(v["elapsed"] for v in seen.values()))


def seal(out):
    return dict(algorithm=sha(Path(__file__)),certificate=sha(ROOT/"scripts/experiment_paper_b_native_action_budget.py"),
         decisions=sha(out/"decisions.json"),admissions=sha(out/"admissions.json"),thresholds=sha(out/"thresholds.json"),
         design=sha(out/"design_seal.json"),registration=sha(out/"registration.json"),
         public={p.name:sha(p) for p in sorted((out/"public").glob("*.json"))},
         work={p.name:sha(p) for p in sorted((out/"templates").glob("*.json"))})


def verify(out):
    assert load(out/"decisions_seal.json")==seal(out)


def outcome_reader(templates,parent_cfg):
    @lru_cache(None)
    def read(world,action):
        history,split=world
        t=templates[history]
        b=Path(t["path"])/str(split)/action
        assert sha(b/"frames.csv")==t["cells"][str(split)][action]
        with (b/"frames.csv").open() as f:
            rows=list(csv.DictReader(f))[1:]
        assert len(rows)==parent_cfg["window_s"]
        return dict(J=sum(sum(int(r[k]) for k in ("approaching","walking","q_a","q_b")) for r in rows),
                    g=[max(int(r[k]) for r in rows)-parent_cfg["queue_limit"] for k in ("q_a","q_b")],
                    elapsed=load(b/"process.json")["elapsed_s"])
    return read


def predict(out):
    if (out/"decisions.json").exists():
        raise FileExistsError(out/"decisions.json")
    reg=load(out/"registration.json")
    parent=ROOT/reg["parent"]
    parent_cfg=load(parent/"registration.json")
    assert sha(ROOT/reg["calibration"])==load(out/"design_seal.json")["widths"]
    widths=load(ROOT/reg["calibration"])["widths"]
    templates={f.stem:load(f) for f in (out/"templates").glob("*.json")}
    assert set(templates)=={"original","slow","fast"}
    deposits=load(ROOT/"artifacts/paper_b_baselines/transfer_actions_20261118_v1/coverage/operating_decisions.json")
    cuts=[r for r in deposits if r["method"]=="stratified" and r["budget"]==4]
    dump(out/"thresholds.json",dict(grid=[r["cutoff"] for r in cuts],target=next(r["cutoff"] for r in cuts if r["chosen"])))
    read=outcome_reader(templates,parent_cfg)
    admissions=[]
    decisions=[]
    packets=sorted((out/"public").glob("*.json"))
    assert len(packets)==reg["tasks"]
    for i,f in enumerate(packets):
        p=load(f)
        assert p["available_at"]<=p["issue"]==81
        lo,hi=p["booked"][0],p["total"]-p["booked"][1]
        splits=[lo,(lo+hi)//2,hi]
        for arm in reg["arms"]:
            distances,pool=order_templates(p["features"],templates,widths,arm)
            admissions.append(dict(history=f.stem,arm=arm,distances=distances,work_histories=pool,splits=splits))
            quality=distances["original"] if arm=="single_strict" else min(distances.values())
            for method in reg["methods"]:
                for budget in reg["budget"]:
                    d=choose(method,pool,splits,parent_cfg["actions"],p["booked"],budget,read,261351+i)
                    decisions.append(dict(history=f.stem,arm=arm,method=method,budget=budget,quality=quality,**d))
    dump(out/"admissions.json",admissions)
    dump(out/"decisions.json",decisions)
    dump(out/"decisions_seal.json",seal(out))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    predict(p.parse_args().out.resolve())
