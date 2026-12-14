"""Deterministic designs and CRN blocks shared by the Paper B baselines."""

from dataclasses import dataclass
from math import floor, fsum, inf

from .contracts import BASELINE, finite


def normalize_features(features, bounds):
    """Use registered physical bounds, never fit a scaler to test outcomes."""
    if set(features) != set(bounds):
        raise ValueError("Feature names differ from the registered bounds")
    result = []
    for name, (lo, hi) in bounds.items():
        x = features[name]
        if not finite(x) or not lo - 1e-9 <= x <= hi + 1e-9:
            raise ValueError(f"Feature {name!r} outside its registered bounds")
        result.append(min(1.0, max(0.0, (x - lo) / (hi - lo))))
    return tuple(result)


def squared_distance(a, b):
    return fsum((x - y)**2 for x, y in zip(a, b, strict=True))


def maximin_worlds(task, count):
    """Greedy farthest-point subset; start at MAP, tie-break by pool order."""
    if type(count) is not int or count < 0:
        raise ValueError("Nonnegative subset size required")
    if not count:
        return ()
    x = [normalize_features(w.features, task.observation.feature_bounds) for w in task.pool]
    i = min(range(len(x)), key=lambda j: task.pool[j].distance)
    nearest, selected = dict.fromkeys(range(len(x)), float("inf")), []
    while nearest and len(selected) < count:
        selected.append(task.pool[i])
        del nearest[i]
        for j in nearest:
            nearest[j] = min(nearest[j], squared_distance(x[i], x[j]))
        if nearest:
            i = max(nearest, key=nearest.get)
    return tuple(selected)


def maximin_latin_hypercube_worlds(task, count):
    """Finite-pool LHS: cover marginal strata first, then maximize separation.

    A compatible pool can lack a feasible exact Latin design (even entire
    marginal bins). Use deterministic multistart greedy selection followed by
    single-point exchanges, not an assertion that exact optimization succeeded.
    """
    if type(count) is not int or count < 0:
        raise ValueError("Nonnegative subset size required")
    n = len(task.pool)
    if count >= n:
        return task.pool
    if count == 0:
        return ()
    if count == 1:
        return (task.centre,)
    x = [normalize_features(w.features, task.observation.feature_bounds) for w in task.pool]
    bins = [tuple((d, min(count - 1, int(count*v))) for d, v in enumerate(row)) for row in x]
    distances = [[squared_distance(a, b) for b in x] for a in x]
    best, best_score = (), None
    starts = min(n, 12)
    for i in (j * n // starts for j in range(starts)):
        selected, rest, used = [i], set(range(n)) - {i}, set(bins[i])
        nearest = distances[i].copy()
        while len(selected) < count:
            j = max(rest, key=lambda j: (sum(b not in used for b in bins[j]), nearest[j], -j))
            selected.append(j)
            rest.remove(j)
            used.update(bins[j])
            for r in rest:
                nearest[r] = min(nearest[r], distances[j][r])
        separation = min(distances[i][j] for p, i in enumerate(selected) for j in selected[p+1:])
        score = len(used), separation
        if best_score is None or score > best_score:
            best, best_score = selected, score
    # Improve the best design without ever sacrificing coverage for distance.
    for _ in range(count):
        replacement = None
        rest = sorted(set(range(n)) - set(best))
        for pos in range(count):
            kept = best[:pos] + best[pos+1:]
            used = {b for i in kept for b in bins[i]}
            separation = min((distances[i][j] for p, i in enumerate(kept) for j in kept[p+1:]), default=inf)
            for j in rest:
                score = (len(used) + sum(b not in used for b in bins[j]),
                         min(separation, min(distances[j][i] for i in kept)))
                if score > best_score:
                    replacement, best_score = (pos, j), score
        if replacement is None:
            break
        pos, j = replacement
        best[pos] = j
    return tuple(task.pool[i] for i in best)


@dataclass(frozen=True)
class OnlineSplit:
    search: tuple[int, ...]
    confirmation: tuple[int, ...]
    search_budget: int
    confirmation_budget: int


def split_online(task, *, reserve_fraction=.25, confirmation_reps=1, k=2, baseline_fallback=False):
    """Reserve a full independent intervention block, or do search only."""
    if (not finite(reserve_fraction) or not 0 < reserve_fraction < 1
            or type(confirmation_reps) is not int or confirmation_reps < 1
            or type(k) is not int or k < 1):
        raise ValueError("Invalid online confirmation settings")
    primary_cost = 2 * min(k, len(task.pool))
    block_cost = (2 + baseline_fallback) * min(k, len(task.pool))
    # Retain enough search budget for at least one paired purchase.
    n = min(confirmation_reps, max(0, len(task.search_seeds) - 1),
            max(0, task.budget - 2) // block_cost)
    if not n and baseline_fallback:
        # At very small budgets a primary block can still fit, even if a
        # fully disjoint fallback cannot also be escrowed.
        n = min(confirmation_reps, max(0, len(task.search_seeds) - 1),
                max(0, task.budget - 2) // primary_cost)
        block_cost = primary_cost
    if not n:
        return OnlineSplit(task.search_seeds, (), task.budget, 0)
    reserve = min(task.budget - 2, max(n * block_cost, floor(task.budget * reserve_fraction)))
    return OnlineSplit(task.search_seeds[:-n], task.search_seeds[-n:], task.budget - reserve, reserve)


def crn_keys(world, action, seed):
    if action == BASELINE:
        return ((world, BASELINE, seed),)
    return ((world, BASELINE, seed), (world, action, seed))


def buy_block(ledger, keys, *, ceiling=None):
    """Buy a preflighted whole block; return None if it cannot be paid in full."""
    keys = tuple(dict.fromkeys(keys))
    if not ledger.can_afford(keys, ceiling=ceiling):
        return None
    return {key: ledger.query(*key) for key in keys}

