"""Finite-pool, budgeted decision rules. Each query buys all actions in one world."""
from random import Random


def assess(pool, actions, observed, regions):
    feasible = {w:[a for a in actions if max(observed[w][a]["g"][j] for j in regions)<=0]
                for w in observed}
    possible = [a for a in actions if all(a in opts for opts in feasible.values())]
    if len(observed)<len(pool):
        return {"state":"undecided" if possible else "no_common_witnessed","action":None}
    if not possible:
        if all(feasible.values()):
            state="conditional"
        elif any(feasible.values()):
            state="some_worlds_infeasible"
        else:
            state="all_infeasible"
        return {"state":state,"action":None}
    best = {w:min(observed[w][a]["J"] for a in opts) for w,opts in feasible.items()}
    def regret(action):
        return max(observed[w][action]["J"]-best[w] for w in observed)
    return {"state":"common","action":min(possible,key=regret)}


def choose_world(pool, seen, regions, mode, rng):
    # Pool order is a declared one-dimensional uncertainty axis, never an outcome rank.
    unseen=[i for i,w in enumerate(pool) if w not in seen]
    if mode=="random":
        return pool[rng.choice(unseen)]
    if not seen:
        return pool[(len(pool)-1)//2]
    known=[i for i,w in enumerate(pool) if w in seen]
    def distance(i):
        return min(abs(i-k) for k in known)
    if mode=="stratified" or len(seen)<2 or len(seen)%3==0:
        return pool[max(unseen,key=distance)]
    def priority(i):
        nearest=min(known,key=lambda k:abs(i-k))
        margin=min(abs(max(cell["g"][j] for j in regions)) for cell in seen[pool[nearest]].values())
        return -margin,distance(i)
    return pool[max(unseen,key=priority)]


def decide(pool, actions, query, method, regions, budget, rule_action, seed=261118):
    seen={}
    rng=Random(seed)
    if method in ("maintain","rule"):
        result={"state":"direct","action":actions[0] if method=="maintain" else rule_action}
    elif method=="point":
        w=pool[(len(pool)-1)//2]
        seen[w]=query(w)
        result=assess([w],actions,seen,regions)
        result["state"]="point_choice" if result["action"] else "point_infeasible"
    elif method=="mean":
        if budget<len(pool):
            raise ValueError("Mean comparator needs full pool in this pilot")
        seen={w:query(w) for w in pool}
        admissible=[a for a in actions if all(sum(seen[w][a]["g"][j] for w in pool)<=0 for j in regions)]
        a=min(admissible,key=lambda a:sum(seen[w][a]["J"] for w in pool)) if admissible else None
        result={"state":"mean_choice" if a else "mean_infeasible","action":a}
    else:
        if method not in ("random","stratified","boundary"):
            raise ValueError(method)
        for _ in range(min(budget,len(pool))):
            w=choose_world(pool,seen,regions,method,rng)
            seen[w]=query(w)
        result=assess(pool,actions,seen,regions)
    return dict(result,queries=list(seen),branch_queries=len(actions)*len(seen),world_budget=budget)
