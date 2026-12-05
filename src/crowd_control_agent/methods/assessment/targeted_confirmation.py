"""Independent, budgeted confirmation after a calibrated full-pool safety screen."""

from math import isfinite, sqrt
from statistics import mean, stdev


def upper(values, z):
    return mean(values) + z * stdev(values) / sqrt(len(values))


def confirm_panel(panel, actions, hurdles, query, seeds, *, cap, calibrated, z=2.0, k=2):
    """Check independently the riskiest cells of a screened action, or the incumbent.

    Bounds in ``panel`` are full-pool predictive bounds frozen before confirmation.
    Independent runs can veto them but cannot supply evidence about untested worlds.
    Costs and hurdles use the same units. Non-positive spatial margins are safe.
    """
    worlds = tuple(panel)
    actions = tuple(actions)
    seeds = tuple(seeds)
    if (not worlds or not actions or len(set(actions)) != len(actions)
            or len(seeds) < 2 or len(set(seeds)) != len(seeds) or k not in (2, 3)
            or cap < 0 or not isfinite(z) or z < 0 or set(hurdles) != set(actions)):
        raise ValueError("Invalid targeted confirmation settings")
    base = actions[0]
    if hurdles[base] != 0 or any(not isfinite(v) or v <= 0 for a, v in hurdles.items() if a != base):
        raise ValueError("Invalid activation hurdles")
    spatial = "spatial_upper"
    gain = "delta_upper"
    for arms in panel.values():
        if set(arms) != set(actions) or any(not all(isfinite(row[field]) for field in (spatial, gain, "delta_lower"))
                                             or row["delta_lower"] > row[gain] for row in arms.values()):
            raise ValueError("Incomplete or invalid full-pool prediction bounds")
    if not calibrated:
        return {"action": None, "status": "unresolved_uncalibrated_screen", "used": 0, "checks": []}

    ledger, checks = {}, []

    def buy(keys):
        needed = [key for key in keys if key not in ledger]
        if len(ledger) + len(needed) > cap:
            return False
        for key in needed:
            row = query(*key)
            if not isfinite(row["J"]) or not isfinite(row["spatial"]):
                raise ValueError("Invalid independent native outcome")
            ledger[key] = row
        return True

    def confirm(world, action):
        arms = (base, action) if action != base else (base,)
        if not buy((world, arm, seed) for seed in seeds for arm in arms):
            return None
        measured = [ledger[world, action, seed] for seed in seeds]
        spatial_upper = upper([row["spatial"] for row in measured], z)
        cost_upper = upper([row["J"] - ledger[world, base, seed]["J"]
                            for seed, row in zip(seeds, measured, strict=True)], z)
        physical = all(row["spatial"] <= 0 for row in measured)
        permitted = physical and spatial_upper <= 0
        if action != base:
            permitted &= cost_upper < -hurdles[action] and all(row.get("effective") is True for row in measured)
        checks.append({"world": world, "action": action, "spatial_upper": spatial_upper,
                       "delta_upper": cost_upper, "passed": permitted})
        return permitted

    def visit(action, rank):
        selected = sorted(worlds, key=rank, reverse=True)[:k]
        if len(selected) < k:
            return False
        return all(confirm(world, action) is True for world in selected)

    alternatives = [a for a in actions[1:] if all(panel[w][a][spatial] <= 0
                                                 and panel[w][a][gain] < -hurdles[a] for w in worlds)]
    # Bound worst regret relative to potentially feasible alternatives in each world.
    def regret(a):
        return max(panel[w][a][gain] - min(0.0, *(panel[w][b]["delta_lower"] for b in actions[1:]))
                   for w in worlds)

    for a in sorted(alternatives, key=regret):
        if visit(a, lambda w: (panel[w][a][spatial], panel[w][a][gain])):
            return {"action": a, "status": "targeted_confirmation_passed", "used": len(ledger), "checks": checks}
    if (all(panel[w][base][spatial] <= 0 for w in worlds)
            and visit(base, lambda w: panel[w][base][spatial])):
        no_improvement = all(panel[w][a]["delta_lower"] >= -hurdles[a] for a in actions[1:] for w in worlds)
        return {"action": base, "status": "baseline_safe_optimal" if no_improvement else "baseline_safe",
                "used": len(ledger), "checks": checks}
    # Alert only when the calibrated lower screen rejects every physical action.
    # Independently test the most reassuring cells of that lower screen.
    physical_floor = {(w, a): panel[w][a].get("spatial_lower") for w in worlds for a in actions}
    if all(v is not None and isfinite(v) and 0 < v <= panel[w][a][spatial]
           for (w, a), v in physical_floor.items()):
        selected = sorted(physical_floor, key=physical_floor.get)[:k]
        if len(selected) == k:
            for world, action in selected:
                arms = (base, action) if action != base else (base,)
                if not buy((world, arm, seed) for seed in seeds for arm in arms):
                    break
                measured = [ledger[world, action, seed]["spatial"] for seed in seeds]
                lower = -upper([-value for value in measured], z)
                checked = lower > 0 and all(value > 0 for value in measured)
                checks.append({"world": world, "action": action, "spatial_lower": lower, "passed": checked})
                if not checked:
                    break
            else:
                return {"action": "capacity_alert", "status": "overload_confirmed",
                        "used": len(ledger), "checks": checks}
    return {"action": None, "status": "unresolved", "used": len(ledger), "checks": checks}
