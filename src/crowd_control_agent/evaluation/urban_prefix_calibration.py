"""Calibrate and audit the public observation operator on native development histories."""

from collections import defaultdict
from itertools import product

import numpy as np

from ..observations.urban_compatibility import available_values, compatible_pool


STOCK = "north_blind_stock_people"
FIELDS = ("occupancy_people", "forward_crossings_people", "reverse_crossings_people")


def summarize(packet, issue, *, noise=0.0, dropout=None, seed=0):
    """Form minute summaries using only the readings released at the issue time."""
    if packet["issue_time"] != issue:
        raise ValueError("The native packet and the public issue time disagree")
    rng = np.random.default_rng(seed)
    seen = set()
    buckets = defaultdict(list)
    correlated = defaultdict(float)
    for row in sorted(packet["observations"], key=lambda r: (r["observed_at"], r["camera"])):
        camera, observed, available = (row[k] for k in ("camera", "observed_at", "available_at"))
        reading = camera, observed
        if not 0 < observed <= available or reading in seen:
            raise ValueError("Invalid or duplicated raw observation")
        seen.add(reading)
        if available > issue or camera == dropout:
            continue
        if noise:
            correlated[camera] = 0.65 * correlated[camera] + np.sqrt(1 - 0.65**2) * rng.normal()
        group = (observed - 1) // 60
        for field in FIELDS:
            value = row[field]
            if not np.isfinite(value) or value < 0:
                raise ValueError("Public counts must be finite and nonnegative")
            if noise and value:
                centered_poisson = (rng.poisson(value) - value) / np.sqrt(value)
                multiplier = 1 + noise * (correlated[camera] + centered_poisson) / np.sqrt(2)
                value = max(0, round(value * multiplier))
            buckets[camera, group, field].append(value)
    return [{"channel": f"{camera}/{minute}/{field}", "observed_at": issue, "available_at": issue,
             "value": float(np.mean(values) if field == FIELDS[0] else sum(values))}
            for (camera, minute, field), values in sorted(buckets.items())]


def covariance(rows, dimensions):
    values = np.asarray(rows, dtype=float).reshape(-1, dimensions)
    if len(values) < 2:
        raise ValueError("The covariance fit requires replicated native prefixes")
    return np.atleast_2d(np.cov(values, rowvar=False, ddof=1))


def fit(records, issue, bounds):
    """Estimate the visible response to blind stock while blocking on history."""
    features = dict(sorted(bounds.items()))
    rows = [summarize(r["packet"], issue) for r in records]
    operator = [(row["channel"], issue) for row in rows[0]]
    if any(list(available_values(packet, issue)) != operator for packet in rows):
        raise ValueError("Native calibration runs must share the frozen public sensor schedule")
    groups = defaultdict(list)
    innovations = []
    for record, packet in zip(records, rows, strict=True):
        key = record["history"], record["state"][STOCK]
        values = np.array([row["value"] for row in packet])
        perturbed = np.array([row["value"] for row in summarize(record["packet"], issue, noise=.15,
                                                              seed=record["seed"])])
        groups[key].append(values)
        innovations.append(perturbed - values)
    centers = {key: np.mean(values, axis=0) for key, values in groups.items()}
    histories = sorted({history for history, _ in centers})
    stocks = sorted({stock for _, stock in centers})
    if (len(histories) < 3 or len(stocks) != 2 or set(centers) != set(product(histories, stocks))
            or any(len(values) < 2 for values in groups.values())):
        raise ValueError("The blocked stock calibration needs two paired levels and at least three histories")
    slope = np.mean([(centers[history, stocks[1]] - centers[history, stocks[0]]) / (stocks[1] - stocks[0])
                     for history in histories], axis=0)
    intercepts = [np.mean([centers[history, x] - slope * x for x in stocks], axis=0) for history in histories]
    residuals = [sample - centers[key] for key, values in groups.items() for sample in values]
    # Each pair has repeated micro-orders. Correct the shrinkage from subtracting its sample mean.
    residual_df = len(residuals) - len(groups)
    dimensions = len(operator)
    sim = np.asarray(residuals).T @ np.asarray(residuals) / residual_df
    obs = covariance(innovations, dimensions)
    disc = covariance(intercepts, dimensions)
    # A half-count resolution term keeps an identically zero channel from making the covariance singular.
    obs += np.diag(np.full(dimensions, .5**2))
    response = np.zeros((dimensions, len(features)))
    response[:, list(features).index(STOCK)] = slope
    return {"feature_bounds": features,
            "observables": [{"channel": key, "observed_at": second} for key, second in operator],
            "offset": np.mean(intercepts, axis=0).tolist(), "response": response.tolist(),
            "covariance": {"observation": obs.tolist(), "discrepancy": disc.tolist(), "simulation": sim.tolist()},
            "history_ids": histories, "calibrated_stock_levels": stocks}


def forecast_domain(bounds, forecast):
    """Restrict future coordinates to the forecasts published before each decision."""
    prior = dict(bounds)
    for name in ("station_pulse_people", "station_share_to_north_west"):
        low, high = forecast[name]["range"]
        prior[name] = [max(prior[name][0], low), min(prior[name][1], high)]
    name = "south_horizontal_rate_multiplier"
    for flow in forecast["south_lateral_people_min"].values():
        low, high = (value / flow["point"] for value in flow["range"])
        prior[name] = [max(prior[name][0], low), min(prior[name][1], high)]
    if any(low >= high for low, high in prior.values()):
        raise ValueError("The public forecast has no nondegenerate physical support")
    return prior


def contains_state(rows, issue, calibration, pool, state):
    features = calibration["feature_bounds"]
    if not pool["worlds"] or any(not low <= state[name] <= high for name, (low, high) in features.items()):
        return False
    visible = available_values(rows, issue)
    keys = [(r["channel"], r["observed_at"]) for r in calibration["observables"]]
    indices = [i for i, key in enumerate(keys) if key in visible]
    predicted = np.array(calibration["offset"]) + np.array(calibration["response"]) @ [state[k] for k in features]
    residual = np.array([visible[keys[i]] - predicted[i] for i in indices])
    sigma = sum(np.array(matrix) for matrix in calibration["covariance"].values())
    distance = np.linalg.norm(np.linalg.solve(np.linalg.cholesky(sigma[np.ix_(indices, indices)]), residual))
    return bool(distance <= pool["radius"] + 1e-7)


def audit(records, issue, bounds, forecasts):
    """Screen each development history using calibration fitted on the other histories."""
    cases, representative = [], {}
    cameras = sorted({r["camera"] for record in records for r in record["packet"]["observations"]})
    for history in sorted(forecasts):
        other = [record for record in records if record["history"] != history]
        test = [record for record in records if record["history"] == history]
        calibration = fit(other, issue, bounds)
        calibration["feature_bounds"] = forecast_domain(calibration["feature_bounds"], forecasts[history])
        for record in test:
            for noise, dropout in product((0.0, .15, .25), (None, *cameras)):
                seed = record["seed"] + record["state"][STOCK]
                rows = summarize(record["packet"], issue, noise=noise, dropout=dropout, seed=seed)
                pool = compatible_pool(rows, issue, calibration, seed=seed)
                worlds = pool["worlds"]
                covered = contains_state(rows, issue, calibration, pool, record["state"])
                cases.append({"history": history, "seed": record["seed"], "stock": record["state"][STOCK],
                              "noise": noise, "dropout": dropout, "pool_size": len(worlds),
                              "lambda_star": pool["lambda_star"], "status": pool["status"],
                              "native_state_inside_accepted_region": covered})
                if noise == .15 and dropout is None and history not in representative:
                    representative[history] = {"released_summaries": rows, "calibration": calibration, **pool}
    return cases, representative
