"""Event-level paired uncertainty and a bound that remains nonzero after observed ties."""
import math
from collections import defaultdict
from random import Random
from statistics import mean


def binary_kl(x,p):
    if x==p:
        return 0.
    if p==0 or p==1:
        return math.inf
    return (x*math.log(x/p) if x else 0.)+((1-x)*math.log((1-x)/(1-p)) if x<1 else 0.)


def one_sided(count,n,tail,upper):
    """Invert the independent Bernoulli Chernoff bound for their average mean."""
    x=count/n
    near=x
    far=1. if upper else 0.
    for _ in range(64):
        mid=(near+far)/2
        if binary_kl(x,mid)*n<=-math.log(tail):
            near=mid
        else:
            far=mid
    return far


def disagreement_bound(actions,alpha=.05):
    n=len(actions)
    discord=sum(l!=r for l,r in actions)
    counts=[sum(x[i] is not None for x in actions) for i in (0,1)]
    upper=one_sided(discord,n,alpha/3,True)
    lower=[one_sided(k,n,alpha/3,False) for k in counts]
    width=min(1.,upper/max(lower)) if max(lower)>0 else 1.
    observed=discord/max(counts) if max(counts) else None
    return dict(disagreements=discord,n=n,counts=counts,discord_upper=upper,coverage_lower=lower,
                descriptive_abs_bound=min(1.,observed) if observed is not None else None,
                absolute_risk_difference_upper=width,confidence=1-alpha)


def quantify(left,right,strata,draws=4000,seed=263900):
    assert set(left)==set(right)==set(strata)
    groups=defaultdict(list)
    for h,label in strata.items():
        groups[label].append(h)
    assert len({len(v) for v in groups.values()})==1
    def score(sample):
        output=[]
        for policy in (left,right):
            selected=[policy[h]["harm"] for h in sample if policy[h]["action"] is not None]
            output.append(mean(selected) if selected else None)
        return output[0]-output[1] if None not in output else None
    risk=score(list(left))
    rng=Random(seed)
    values=[]
    for _ in range(draws):
        sample=[h for group in groups.values() for h in rng.choices(group,k=len(group))]
        value=score(sample)
        if value is not None:
            values.append(value)
    values.sort()
    ci=[values[math.ceil(len(values)*q)-1] for q in (.025,.975)] if values else None
    return dict(delta=risk,percentiles=ci,draws=draws,undefined=draws-len(values),
                structural=disagreement_bound([(left[h]["action"],right[h]["action"]) for h in strata]))
