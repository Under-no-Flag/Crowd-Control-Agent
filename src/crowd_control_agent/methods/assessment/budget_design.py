"""Public, observation-only hypothesis construction for the conditional three-site benchmark."""
from itertools import product
from math import dist
from statistics import mean


def public_axes(root, config):
    from crowd_control_agent.provenance import read

    sites = read(root/"config/experiments/protocols/trc_conditional.json")["sites"]
    revision = read(root/"config/experiments/protocols/trc_confirmatory.json")["revisions"]
    balanced = read(root/"config/experiments/protocols/trc_balanced.json")
    axes = {site: spec["bands"] for site, spec in sites.items()}
    for site, groups in revision.items():
        for band, values in groups.items():
            axes[site][int(band)].update(values.get("axes", {}))
    axes["station"][0]["west_percent"] = sum(balanced["station_light_west_percent"], [])
    axes["bund_waterfront"][0]["dwell_max_s"] = balanced["bund_light_dwell_max_s"]
    return axes


def assumed_past(site, packet, cut, calibration, levels, dense, coaches):
    counts = {(t, sensor): n for t, available, sensor, n in packet if available <= cut}
    if len(counts) != len(packet):
        raise ValueError("Expected unique, available-at-issue camera observations")
    if site == "gorge":
        # A warm visit is born once per second, starting at cut - warm_arrivals.
        admissions = [(t, n) for (t, sensor), n in counts.items() if sensor == "plaza_admitted"]
        if not admissions:
            raise ValueError("Missing public plaza counter")
        warm = min(range(1, 31), key=lambda k: sum((max(0, t-cut+k)-n)**2 for t, n in admissions))
        if coaches:
            return {"initial_viewers": 44, "warm_arrivals": warm}, None
        # Estimate which past-load regime is plausible from public development admission
        # profiles. The middle operating point interpolates the two outer commissioning sets.
        centres = [mean(r["warm_arrivals"] for r in calibration if r["level"] == k)
                   for k in (levels[0], levels[2])]
        band = 1 if dense else min(range(3), key=lambda i: abs(warm-[centres[0], mean(centres), centres[1]][i]))
        return {"initial_viewers": levels[band], "warm_arrivals": warm}, band
    parameter = "precut_hall_arrivals_per_s" if site == "station" else "arrival_probability"
    if dense:
        return {parameter: levels[1]}, 1
    def discrepancy(sample):
        pairs = [(counts[t, sensor], n) for t, _, sensor, n in sample["packet"] if (t, sensor) in counts]
        if len(pairs) != len(counts):
            raise ValueError("Calibration cameras or observation clocks differ")
        return mean((observed-predicted)**2 for observed, predicted in pairs)
    nearest = min(calibration, key=discrepancy)
    band = levels.index(nearest["level"])
    return {parameter: levels[band]}, band


def hypothesis_grid(axes, prior):
    states = [dict(zip(axes, v, strict=True)) for v in product(*axes.values())]
    def vector(state):
        values = []
        for key in sorted(prior):
            raw = state[key]
            if key == "arrival":
                values.append(float(raw == "convoy"))
            else:
                lo, hi = prior[key]
                for x in raw if isinstance(raw, list) else [raw]:
                    values.append((x-lo)/(hi-lo))
        return values
    features = {i: vector(state) for i, state in enumerate(states)}
    centre = list(map(mean, zip(*features.values(), strict=True)))
    first = min(features, key=lambda i: dist(features[i], centre))
    order = [first]
    while len(order) < len(states):
        order.append(max((i for i in features if i not in order),
                         key=lambda i: min(dist(features[i], features[j]) for j in order)))
    return states, {i: features[i] for i in order}
