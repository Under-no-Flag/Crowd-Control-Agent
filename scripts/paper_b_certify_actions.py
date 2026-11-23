"""Finite-world microscopic audit of queue constraints, paired loss and minimax regret."""
from math import sqrt
from statistics import mean, stdev


def estimate(values, z):
    n = len(values)
    if n < 2:
        raise ValueError("A stochastic bound needs at least two distinct paired orders")
    mu, se = mean(values), stdev(values) / sqrt(n)
    return dict(mean=mu, se=se, lower=mu-z*se, upper=mu+z*se)


def certify(worlds, actions, scenarios, search, confirmation_query, seeds, cap, *, z, tolerance,
            interval=False, physics_rejected=None, posterior_order=True):
    """Confirmation budget counts every unique native (world, action, order) once."""
    base = actions[0]
    if len(seeds) < 2 or len(seeds) != len(set(seeds)):
        raise ValueError("Distinct confirmation orders required")
    rejected = dict(physics_rejected or {})
    rejected.update(search["rejected"])
    seen, cells = {}, {w: {} for w in worlds}
    posterior = search["posterior"]

    def group(w, a):
        required = [(w,b,s) for b in dict.fromkeys((base,a)) for s in seeds if (w,b,s) not in seen]
        if len(seen) + len(required) > cap:
            return False
        for key in required:
            seen[key] = confirmation_query(*key)
        for b in dict.fromkeys((base,a)):
            if b in cells[w]:
                continue
            obs = [seen[w,b,s] for s in seeds]
            cells[w][b] = dict(
                n=len(obs), g=[estimate(region,z) for region in zip(*(c["g"] for c in obs), strict=True)],
                J=estimate([c["J"] for c in obs], z),
                dJ=estimate([seen[w,b,s]["J"]-seen[w,base,s]["J"] for s in seeds], z))
        return True

    # Seek short measured counterexamples. For surviving actions, visit every world before clearance.
    def priority(a):
        if not posterior_order or a in rejected:
            return (a in rejected, 0, 0, actions.index(a))
        return (False, max(max(posterior[w][a]["g_ucb"]) for w in worlds),
                max(posterior[w][a]["dJ_ucb"] for w in worlds), actions.index(a))
    ordered = sorted(actions, key=priority)
    for a in ordered:
        if a in rejected:
            continue
        visits = sorted(worlds, key=lambda w: -max(posterior[w][a]["g_ucb"])) if posterior_order else worlds
        for w in visits:
            if not group(w, a):
                break
            c = cells[w][a]
            if any(g["lower"] > 0 for g in c["g"]) or c["dJ"]["lower"] > tolerance:
                rejected[a] = dict(world=w, reason="confirmation_counterexample")
                break

    # Other locally feasible competitors still matter to B15 even after a global veto.
    for w in worlds:
        for a in ordered:
            if a not in cells[w]:
                group(w,a)
    safe = {w: {} for w in worlds}
    for w in worlds:
        for a,c in cells[w].items():
            safe[w][a] = max(g["upper"] for g in c["g"]) <= 0 and c["dJ"]["upper"] <= tolerance
    menu = [a for a in actions if a not in rejected and all(safe[w].get(a,False) for w in worlds)]
    if interval:
        menu = [a for a in menu if a == base or
                max(cells[w][a]["J"]["upper"] for w in worlds) -
                min(cells[w][base]["J"]["lower"] for w in worlds) <= tolerance]

    # A B15 ranking uses the same-world best queue-feasible competitor (including a globally vetoed one).
    complete = all(len(cells[w]) == len(actions) for w in worlds)
    regrets = {}
    # A comparator whose interval straddles a queue limit may yet be locally
    # feasible. Its unresolved status matters only if it could improve the local optimum.
    def local_optimum(responses):
        certified = [c["J"]["mean"] for c in responses if all(g["upper"] <= 0 for g in c["g"])]
        possible = [c["J"]["mean"] for c in responses if all(g["lower"] <= 0 for g in c["g"])]
        if certified and min(certified) == min(possible):
            return min(certified)
        return None

    local_best = {w:local_optimum(cells[w].values()) for w in worlds}
    if menu and complete and all(v is not None for v in local_best.values()):
        for a in menu:
            regrets[a] = max(cells[w][a]["J"]["mean"] - local_best[w] for w in worlds)
    choice = min(menu,key=regrets.get) if regrets else (menu[0] if len(menu) == 1 else None)
    if interval and menu:
        choice = min(menu,key=lambda a:max(cells[w][a]["J"]["mean"] for w in worlds))
    conditions = []
    if choice is None:
        # A future measurement can identify a demand pair, but cannot distinguish latent dwell at that pair.
        by_rate = {}
        for w in worlds:
            by_rate.setdefault(tuple(scenarios[w]["rates"]), []).append(w)
        for a in actions[1:]:
            for rates, compatible in by_rate.items():
                if len(compatible) == len(worlds) or not all(safe[w].get(a,False) for w in compatible):
                    continue
                if interval and max(cells[w][a]["J"]["upper"] for w in compatible) - min(
                        cells[w][base]["J"]["lower"] for w in compatible) > tolerance:
                    continue
                conditions.append(dict(action=a, worlds=compatible, exact_confirmed_rates_per_s=list(rates),
                    verification="Verify both direction-specific planned rates before issue; otherwise execute baseline."))
    physically_inadequate = any(len(cells[w]) == len(actions) and
        all(any(g["lower"] > 0 for g in c["g"]) for c in cells[w].values()) for w in worlds)
    if choice is not None:
        status = "ranked" if len(menu)>1 else "direct"
    elif physically_inadequate:
        status = "capacity_alert"
        conditions = []
    elif conditions:
        status = "conditional"
    elif all(a in rejected for a in actions):
        status = "no_common"
    else:
        status = "unresolved"
    margin = ([-max(cells[w][choice]["g"][j]["upper"] for w in worlds)
               for j in range(len(cells[worlds[0]][choice]["g"]))] if choice is not None else None)
    output = dict(status=status, action=choice, menu=menu, conditions=conditions,
                  worst_queue_spare_people=margin, regrets=regrets, complete_local_comparisons=complete,
                  ranking="worst_absolute_cost" if interval else "paired_minimax_regret",
                  resolved_local_best=local_best, world_status=safe, rejected=rejected, evaluated_worlds=list(worlds))
    trace = [dict(world=w,action=a,replicate=s,**c) for (w,a,s),c in seen.items()]
    return output, dict(used=len(seen), cells=cells, trace=trace)
