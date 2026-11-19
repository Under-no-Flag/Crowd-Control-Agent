"""Paired event-cluster sampling for selective risk, with separate coverage denominators."""
import argparse
import itertools
import math
from pathlib import Path
from random import Random

from experiment_paper_b_baselines import load
from paper_b_pilot import ROOT,dump


def ratios(clusters,counts):
    totals=[sum(clusters[k][j]*n for k,n in counts.items()) for j in range(4)]
    tasks,direct,harm,loss=totals
    return dict(coverage=direct/tasks,risk=harm/direct if direct else None,all_loss=loss/tasks)


def paired(left,right,draws=2000,seed=261181):
    if not left or left.keys()!=right.keys() or any(left[k][0]!=right[k][0] or left[k][0]<=0 for k in left):
        raise ValueError("Methods must score the same nonempty clusters and tasks")
    keys=list(left)
    def compare(counts):
        a,b=ratios(left,counts),ratios(right,counts)
        return dict(left=a,right=b,delta_risk=None if a["risk"] is None or b["risk"] is None else a["risk"]-b["risk"],
                    delta_coverage=a["coverage"]-b["coverage"],delta_all_loss=a["all_loss"]-b["all_loss"])
    original=compare(dict.fromkeys(keys,1))
    rng=Random(seed)
    exact=len(keys)**len(keys)<=draws
    choices=itertools.product(keys,repeat=len(keys)) if exact else (rng.choices(keys,k=len(keys)) for _ in range(draws))
    valid=[]
    missing=0
    for sample in choices:
        x=compare({k:sample.count(k) for k in keys})["delta_risk"]
        if x is None:
            missing+=1
        else:
            valid.append(x)
    def rounded_quantile(p):
        values=sorted(valid)
        return values[max(0,math.ceil(p*len(values))-1)]
    return dict(**original,event_clusters=len(keys),resamples=len(valid)+missing,undefined_resamples=missing,
                exact_empirical_resamples=exact,resampled_range=[min(valid),max(valid)] if valid else None,
                empirical_percentiles=[rounded_quantile(.025),rounded_quantile(.975)] if valid else None)


def run(parent,out):
    out.mkdir(parents=True,exist_ok=False)
    design=load(parent/"evaluation_design.json")
    clusters={r["id"]:r["seed"] for r in design["histories"]}
    cfg=load(parent/"registration.json")
    spec=load(ROOT/cfg["source"]/"registration.json")
    table=load(parent/"new_evaluator_cells.json")
    gates=load(parent/"coverage/operating_decisions.json")
    rows=[]
    for budget in cfg["world_budgets"]:
        methods={}
        for m in ("boundary","stratified","maintain"):
            g,=[r for r in gates if r["method"]==m and r["chosen"] and r["budget"]==budget]
            sums={k:[0,0,0,0] for k in clusters.values()}
            for h,a in g["actions"].items():
                world=table[h]
                active=a or spec["default_action"]
                harms=loss=0
                for v in world.values():
                    delta=v[active]["J"]-v[spec["default_action"]]["J"]
                    harms+=int(v[active]["peak"]>spec["max_queue_per_side_people"] or delta>spec["material_loss_person_s"])
                    loss+=delta
                s=sums[clusters[h]]
                s[0]+=1
                s[1]+=int(a is not None)
                s[2]+=harms/len(world) if a is not None else 0
                s[3]+=loss/len(world)
            methods[m]=sums
        for rival in ("stratified","maintain"):
            rows.append(dict(budget=budget,left_method="boundary",right_method=rival,
                             **paired(methods["boundary"],methods[rival])))
    dump(out/"event_bootstrap_check.json",dict(rows=rows,
       interpretation="Two initialization-seed clusters. Empirical resamples test the estimator only; no inferential confidence interval or formal sample size. Undefined ratios remain NA."))
    # Exact for independent, identically distributed Bernoulli recommendation outcomes
    # with zero harms. This is a precision reference, not a model of paired selective risk.
    dump(out/"precision_reference.json",dict(one_sided_alpha=.05,zero_harm_independent_recommendations=[
          dict(upper_risk=p,required=math.ceil(math.log(.05)/math.log1p(-p))) for p in (.10,.05,.025)],
          caveat="Single risk, one independent binary outcome per recommendation. The formal paired endpoint has two selective denominators and clustered worlds; these numbers do not determine its required H."))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("parent",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    run(a.parent.resolve(),a.output.resolve())
