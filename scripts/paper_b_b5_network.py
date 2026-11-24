"""Directed queue and region balances, and transport kernels for a one-second clock."""
import math
from collections import Counter


def gate_step(queue, arrivals, inbound, outbound, control, receiving):
    values = (queue, arrivals, inbound, outbound, control, receiving)
    if any(v < -1e-9 or not math.isfinite(v) for v in values):
        raise ValueError("Invalid B5 operand")
    waiting = queue + arrivals + inbound - outbound
    if waiting < -1e-8:
        raise ValueError("More people diverted than were available")
    admitted = min(max(0, waiting), control, receiving)
    return admitted, max(0, waiting - admitted)


def region_step(stocks, physical_crossings):
    result = dict(stocks)
    for (origin, target), value in physical_crossings.items():
        if value < 0 or origin == target:
            raise ValueError("Invalid crossing")
        if origin != "outside":
            result[origin] -= value
        if target != "outside":
            result[target] += value
    if any(v < 0 for v in result.values()):
        raise ValueError("Negative regional population")
    return result


def delay_kernel(samples):
    """Discrete product-limit estimates. People still walking at the last frame are right censored."""
    risk = len(samples)
    survival = 1.0
    reached = Counter(t for t, observed in samples if observed)
    censored = Counter(t for t, observed in samples if not observed)
    mass = {}
    for t in sorted(reached.keys() | censored.keys()):
        if t < 0:
            raise ValueError("Travel time must be nonnegative")
        if reached[t]:
            mass[t] = survival * reached[t] / risk
            survival -= mass[t]
        risk -= reached[t] + censored[t]
    return mass


def limits(case, cfg, panel, action, t, edge, side):
    offset = t - cfg["cutoff_s"]
    if case == "hall":
        posted = cfg["admission_capacity_per_s"][action if offset >= 0 else "baseline"][side]
        lo, hi = panel["receiving_probe_offsets_s"]
        limited = cfg["seed"] == panel["receiving_probe_history"] and lo <= offset < hi
        return posted, panel["receiving_probe_rates"][side] if limited else cfg["grid_columns"]*cfg["grid_rows"]
    mode = action if 0 <= offset < cfg["control_s"] and edge == cfg["study_channel"] else "two_way"
    blocked = mode == "closed" or (mode, side) in (("up_only", 1), ("down_only", 0))
    posted = 0 if blocked else panel["metered_slots_per_edge_s"] if mode == "metered" else 2*cfg["initial_per_level"]
    return posted, panel["receiving_slots_per_edge_s"]
