"""Classify complete Mode B oracle panels from independent native safety and cost rows."""

from itertools import combinations
from math import isfinite
from statistics import mean

from .urban_oracle_v2 import (
    build_facility_exceedance_summary,
    classify_history_v2,
    classify_panel_v2,
    score_decision_dual,
    summarize_dual_evaluation,
    validate_facility_exceedance_summary,
)


def _classify(worlds, actions, hurdles, centre, verification):
    base = actions[0]
    candidates = actions[1:]
    safe = {w: {a for a, row in arms.items() if row["margin"] <= 0} for w, arms in worlds.items()}
    eligible = {}
    for w, arms in worlds.items():
        eligible[w] = {a for a in candidates if a in safe[w] and arms[a]["effective"]
                       and (base not in safe[w] or arms[base]["J"] - arms[a]["J"] > hurdles[a])}
    universal = set.intersection(*eligible.values())
    if all(not a for a in safe.values()):
        return {"regime": "IV"}
    if all(base in a for a in safe.values()) and not any(eligible.values()):
        return {"regime": "0"}
    ordered = [a for a in candidates if a in universal]
    reversals = []
    for a, b in combinations(ordered, 2):
        differences = [arms[a]["J"] - arms[b]["J"] for arms in worlds.values()]
        if min(differences) < 0 < max(differences):
            reversals.append([a, b])
    if reversals:
        best = {w: min(arms[a]["J"] for a in safe[w]) for w, arms in worlds.items()}
        worst_regret = {a: max(arms[a]["J"] - best[w] for w, arms in worlds.items()) for a in ordered}
        average = {a: mean(arms[a]["J"] for arms in worlds.values()) for a in ordered}
        return {"regime": "III", "reversals": reversals, "minimax_regret": min(ordered, key=worst_regret.get),
                "equal_weight_mean": min(ordered, key=average.get)}
    if universal:
        return {"regime": "I", "uniformly_eligible": ordered}

    possible = {}
    for action in candidates:
        subset = verification.get(action, ())
        if action not in eligible[centre] or not subset or any(action not in eligible[w] for w in subset):
            continue
        coverage = len(subset) / len(worlds)
        counterexamples = [w for w in worlds if action not in safe[w]]
        if not .25 <= coverage <= .85 or not counterexamples:
            continue
        fraction = len(counterexamples) / len(worlds)
        scarcity = ("dense" if fraction > .35 else "medium" if fraction > .15
                    else "high" if fraction >= .05 else "below_registered_range")
        possible[action] = {"coverage": coverage, "unsafe_fraction": fraction, "scarcity": scarcity}
    return {"regime": "II", "verified_actions": possible} if possible else {"regime": None}


def classify_history(panel, actions, hurdles, centre, verification, seeds):
    """Require native data for every cell, and disclose agreement across all five orders.

    ``verification`` lists the worlds that would pass each action's observable
    field check, derived independently of the oracle outcome. Safety is an
    any-seed rule. The cost is averaged only after preserving all five margins.
    """
    actions = tuple(actions)
    seeds = set(seeds)
    if (len(seeds) != 5 or len(panel) != 96 or centre not in panel or len(actions) != 6
            or set(actions) != set(hurdles) or len(set(actions)) != 6):
        raise ValueError("Incomplete Mode B history, policy menu or reference orders")
    if any(a not in actions[1:] or len(set(worlds)) != len(worlds) or not set(worlds) <= set(panel)
           for a, worlds in verification.items()):
        raise ValueError("Invalid independent field-verification sets")

    aggregate, by_order = {}, {seed: {} for seed in sorted(seeds)}
    for world, arms in panel.items():
        if set(arms) != set(actions):
            raise ValueError(f"Missing native action in {world}")
        aggregate[world] = {}
        for order in by_order.values():
            order[world] = {}
        for action, replicates in arms.items():
            if len(replicates) != 5 or set(replicates) != seeds or any(
                not isfinite(r["margin"]) or not isfinite(r["J"]) or r["J"] < 0
                or type(r["effective"]) is not bool for r in replicates.values()
            ):
                raise ValueError(f"Invalid native orders in {world}/{action}")
            for order, row in replicates.items():
                by_order[order][world][action] = row
            aggregate[world][action] = {"margin": max(r["margin"] for r in replicates.values()),
                                        "J": mean(r["J"] for r in replicates.values()),
                                        "effective": all(r["effective"] for r in replicates.values())}
    result = _classify(aggregate, actions, hurdles, centre, verification)
    separate = {str(seed): _classify(orders, actions, hurdles, centre, verification)["regime"]
                for seed, orders in by_order.items()}
    return {**result, "regime_by_order": separate,
            "regime_stable": result["regime"] is not None and all(v == result["regime"] for v in separate.values())}
