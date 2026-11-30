"""Exogenous boundary arrivals and finite sightseeing episodes, shared across controls."""
import math
import random


WORLDS = ("balanced_ordinary", "shifted_ordinary", "balanced_long", "shifted_long")
CONTROLS = ("two_way", "metered", "up_only", "down_only", "closed")
SENSORS = {"lower_landing": "BC_Channel07Low", "upper_landing": "BC_Channel07High"}


def visits(cfg, world, seed):
    if world not in WORLDS:
        raise ValueError("Unknown Bund world " + world)
    demand, _ = world.split("_")
    history = random.Random(cfg["history_seed"])
    future = random.Random(seed)
    rows = []
    for second in range(cfg["arrivals_until_s"]):
        before = second < cfg["issue_s"]
        rng = history if before else future
        lower = cfg["balanced_lower_fraction"]
        if not before and demand == "shifted":
            half = (cfg["arrivals_until_s"] - cfg["issue_s"]) // 2
            lower = cfg["shifted_lower_fractions"][int(second >= cfg["issue_s"] + half)]
        for _ in range(cfg["arrival_slots_per_s"]):
            probability = cfg["arrival_probability"] if before else cfg.get("future_arrival_probability", cfg["arrival_probability"])
            if rng.random() >= probability:
                continue
            # Draw before choosing the itinerary, so a change of OD mix cannot shift later arrivals.
            street, side, u, v, see, spot, end, duration, residual = [rng.random() for _ in range(9)]
            origin = "street" if street < cfg["street_fraction"] else ("lower" if side < lower else "upper")
            area = cfg["origins"][origin]
            corridor = None
            if origin != "street" and "south_od" in cfg:
                south = cfg["south_od"]
                fraction = south["fraction"]
                if u < fraction:
                    corridor = south
                    area = south["origins"][origin]
                    u /= fraction
                else:
                    u = (u - fraction) / (1 - fraction)
            x = area["x"][0] + u * (area["x"][1] - area["x"][0])
            z = area["z"][0] + v * (area["z"][1] - area["z"][0])
            scenic = cfg["view_zones"][int(spot * len(cfg["view_zones"]))] if see < cfg["view_probability"] else None
            destinations = cfg["local_exits"]["lower" if origin == "upper" or scenic else "upper"]
            if corridor:
                scenic = corridor["view"] if scenic else None
                destinations = corridor["exits"]["lower" if origin == "upper" or scenic else "upper"]
            rows.append(dict(at=second, origin=origin, floor=area["floor"], xyz=[x, area["y"], z],
                             view=scenic, final=destinations[int(end * len(destinations))],
                             duration_u=duration, residual_u=residual))
    return rows


def remaining(bounds, age, quantile):
    """Conditional integer residual given that the visit is still in progress at age."""
    lo, hi = max(bounds[0], age + 1), bounds[1]
    if not 0 <= quantile < 1 or lo > hi or age < 0:
        raise ValueError("Age outside the support of an ongoing visit")
    return lo + int(quantile * (hi - lo + 1)) - age


def gate_access(cfg, control, t):
    start = cfg.get("control_at_s",cfg["issue_s"])
    if not start <= t < start + cfg["control_s"] or control == "two_way":
        return True, True
    if control == "metered":
        opened = (t - start) % cfg["meter_cycle_s"] < cfg["meter_open_s"]
        return opened, opened
    return control == "up_only", control == "down_only"


def in_zone(position, floor, portal, radius):
    x, _, z = position
    px, _, pz = portal["position"]
    return floor == portal["floor"] and math.hypot(x - px, z - pz) <= radius
