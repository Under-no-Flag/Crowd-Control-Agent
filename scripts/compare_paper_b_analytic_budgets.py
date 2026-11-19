"""Query-cost experiment with a common structural certificate on exact two-queue tasks."""
import argparse
import csv
from random import Random
from pathlib import Path

from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump


def certify(pool,actions,seen):
    # Each signed queue-capacity margin moves by at most one person per unit of split.
    upper={a:max(min(values[a][j]+abs(w-k) for k,values in seen.items())
                 for j in (0,1) for w in pool) for a in actions}
    failed={a for a in actions if any(max(v[a])>0 for v in seen.values())}
    for a in actions:
        if upper[a]<=0:
            return "direct",a
    if len(failed)==len(actions):
        return "no_common",None
    return "undecided",None


def audit(out):
    dest=out/"analytic_budget_check"
    dest.mkdir(exist_ok=False)
    study=dict(scales=[1,3,5],loads=[2,4,7],order_seeds=list(range(20)),unit="one call evaluates three actions",
               total_decisions="a certificate of at least one common action or proof of no common action",
               stopping="first logically conclusive prefix; all schedulers use the same 1-Lipschitz certificate")
    dump(dest/"registration.json",study)
    bank=ROOT/load(out/"registration.json")["scene_bank"]
    controls=load(bank/"L0/load_4/public/observation_bundle.json")["controls"]
    results=[]
    for scale in study["scales"]:
        for original in study["loads"]:
            n=scale*original
            pool=list(range(n+1))
            caps={a:[scale*v for v in c] for a,c in controls.items()}
            def cell(w):
                return {a:(w-sa,n-w-sb) for a,(sa,sb) in caps.items()}
            # Independent closed-form evaluator, aware of this toy model's exact equations.
            oracle=[a for a,(l,r) in caps.items() if min(l,r)>=n]
            for method in ("stratified","boundary","random","endpoints"):
                for seed in study["order_seeds"] if method=="random" else [0]:
                    rng=Random(seed)
                    seen={}
                    remaining=list(pool)
                    while remaining:
                        if method=="random":
                            w=rng.choice(remaining)
                        elif method=="endpoints" and len(seen)<2:
                            w=pool[0] if not seen else pool[-1]
                        elif not seen:
                            w=pool[len(pool)//2]
                        else:
                            def priority(w):
                                closest=min(seen,key=lambda k:abs(k-w))
                                distance=abs(closest-w)
                                if method!="boundary" or len(seen)<2 or len(seen)%3==0:
                                    return 0,distance
                                residual=min(abs(max(g)) for g in seen[closest].values())
                                return -residual,distance
                            w=max(remaining,key=priority)
                        remaining.remove(w)
                        seen[w]=cell(w)
                        state,action=certify(pool,caps,seen)
                        if state!="undecided":
                            assert (action in oracle if state=="direct" else not oracle)
                            results.append(dict(scale=scale,load=n,method=method,seed=seed,worlds=len(pool),
                                      calls=len(seen),action_cells=3*len(seen),decision=state,action=action))
                            break
                    else:
                        raise AssertionError("Full information failed to resolve analytical feasibility")
    with (dest/"query_costs.csv").open("x",newline="") as f:
        wr=csv.DictWriter(f,fieldnames=list(results[0]))
        wr.writeheader()
        wr.writerows(results)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    audit(p.parse_args().out.resolve())
