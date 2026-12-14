"""Calibrate and audit the public observation operator on native development histories."""

from collections import defaultdict
from copy import deepcopy
from itertools import product
from numbers import Real

import numpy as np

from ..observations.urban_compatibility import available_values, compatible_pool
from .dual_track_bank import audit_identifiability_and_band


STOCK = "north_blind_stock_people"
FIELDS = ("occupancy_people", "forward_crossings_people", "reverse_crossings_people")


def public_samples(packet, issue, *, noise=0.0, dropout=None, seed=0):
    """Replay the causal noisy camera samples before minute aggregation."""
    if packet["issue_time"] != issue:
        raise ValueError("The native packet and the public issue time disagree")
    rng = np.random.default_rng(seed)
    seen = set()
    correlated = defaultdict(float)
    samples = []
    for row in sorted(packet["observations"], key=lambda r: (r["observed_at"], r["camera"])):
        camera, observed, available = (row[k] for k in ("camera", "observed_at", "available_at"))
        reading = camera, observed
        if not 0 < observed <= available or not np.isfinite(available) or reading in seen:
            raise ValueError("Invalid or duplicated raw observation")
        seen.add(reading)
        if available > issue or camera == dropout:
            continue
        if noise:
            correlated[camera] = 0.65 * correlated[camera] + np.sqrt(1 - 0.65**2) * rng.normal()
        sample = {"camera": camera, "observed_at": observed, "available_at": available}
        for field in FIELDS:
            value = row.get(field)
            if value is None:
                continue
            if not np.isfinite(value) or value < 0:
                raise ValueError("Public counts must be finite and nonnegative")
            if noise and value:
                centered_poisson = (rng.poisson(value) - value) / np.sqrt(value)
                multiplier = 1 + noise * (correlated[camera] + centered_poisson) / np.sqrt(2)
                value = max(0, round(value * multiplier))
            sample[field] = value
        samples.append(sample)
    return samples


def summarize(packet, issue, *, noise=0.0, dropout=None, seed=0):
    """Form minute summaries using only the readings released at the issue time."""
    buckets = defaultdict(list)
    for row in public_samples(packet, issue, noise=noise, dropout=dropout, seed=seed):
        camera, group = row["camera"], (row["observed_at"] - 1) // 60
        for field in FIELDS:
            if field in row:
                buckets[camera, group, field].append(row[field])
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
    # A generic forecast can specify ranges directly by latent feature name.
    if set(forecast) <= set(prior):
        for name, entry in forecast.items():
            low, high = entry["range"]
            prior[name] = [max(prior[name][0], low), min(prior[name][1], high)]
        if any(low >= high for low, high in prior.values()):
            raise ValueError("The public forecast has no nondegenerate physical support")
        return prior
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


def _scale_vector(features, scales):
    scales = scales or {}
    if set(scales) - set(features):
        raise ValueError("Unknown feature scale")
    vector = np.array([scales.get(name, 1.0) for name in features], dtype=float)
    if not np.all(np.isfinite(vector)) or np.any(vector <= 0):
        raise ValueError("Feature scales must be finite and positive")
    return vector


def _validate_disc_shrinkage(value):
    if (not isinstance(value, Real) or isinstance(value, (bool, np.bool_))
            or not 0.0 <= value <= 1.0):
        raise ValueError("disc_shrinkage must be between 0.0 and 1.0")


def fit_multivariate(records, issue, bounds, *, scale_features=None, ridge=1e-4,
                     identifiability_thresholds=None, disc_shrinkage=0.0):
    """Fit an affine observation operator in physical feature coordinates.

    Per-record scales override common scales. The base response uses common
    scales; project it for a specific history when its scales differ.
    Discrepancy shrinkage attenuates off-diagonal covariance without changing its trace.
    """
    _validate_disc_shrinkage(disc_shrinkage)
    features = dict(sorted(bounds.items()))
    histories = sorted({r["history"] for r in records})
    if len(histories) < 3 or not features or not np.isfinite(ridge) or ridge < 0:
        raise ValueError("Multivariate calibration requires three histories, features and nonnegative ridge")
    common_scales = _scale_vector(features, scale_features)
    rows = [summarize(r["packet"], issue) for r in records]
    operator = [(row["channel"], issue) for row in rows[0]]
    if not operator or any(list(available_values(packet, issue)) != operator for packet in rows):
        raise ValueError("Native calibration runs must share the frozen public sensor schedule")

    physical, innovations = [], []
    for record, packet in zip(records, rows, strict=True):
        scales = {**(scale_features or {}), **record.get("feature_scales", {})}
        physical.append(np.array([record["state"][name] for name in features], dtype=float)
                        * _scale_vector(features, scales))
        perturbed = summarize(record["packet"], issue, noise=.15, seed=record["seed"])
        innovations.append(np.array([row["value"] for row in perturbed])
                           - np.array([row["value"] for row in packet]))
    X = np.asarray(physical)
    Y = np.array([[row["value"] for row in packet] for packet in rows])
    if not np.all(np.isfinite(X)):
        raise ValueError("Physical regressors must be finite")
    mu, sd = X.mean(axis=0), X.std(axis=0)
    varying = sd > 1e-12
    design = np.column_stack((np.ones(len(X)), (X[:, varying] - mu[varying]) / sd[varying]))
    penalty = np.diag([0.0] + [ridge] * int(varying.sum()))
    coef = np.linalg.solve(design.T @ design + penalty, design.T @ Y)
    dimensions = Y.shape[1]
    response_physical = np.zeros((dimensions, len(features)))
    response_physical[:, varying] = coef[1:].T / sd[varying]
    offset = coef[0] - response_physical @ mu
    resid = Y - (offset + X @ response_physical.T)

    by_history, groups = defaultdict(list), defaultdict(list)
    for record, state, residual in zip(records, X, resid, strict=True):
        by_history[record["history"]].append(residual)
        groups[record["history"], tuple(state)].append(residual)
    disc = covariance([np.mean(by_history[h], axis=0) for h in histories], dimensions)
    if disc_shrinkage > 0.0:
        disc = (1.0 - disc_shrinkage) * disc + disc_shrinkage * np.diag(np.diag(disc))
    sim_res = np.asarray([sample - np.mean(group, axis=0)
                          for group in groups.values() for sample in group])
    residual_df = len(sim_res) - len(groups)
    sim = sim_res.T @ sim_res / residual_df if residual_df > 0 else np.zeros((dimensions, dimensions))
    obs = covariance(innovations, dimensions) + .5**2 * np.eye(dimensions)
    obs, disc, sim = ((matrix + matrix.T) / 2 for matrix in (obs, disc, sim))
    identifiability = audit_identifiability_and_band(
        response_physical, list(features), obs_trace=float(np.trace(obs)),
        disc_trace=float(np.trace(disc)), sim_trace=float(np.trace(sim)),
        **(identifiability_thresholds or {}))
    return {"feature_bounds": features,
            "observables": [{"channel": key, "observed_at": second} for key, second in operator],
            "offset": offset.tolist(), "response": (response_physical * common_scales).tolist(),
            "response_physical": response_physical.tolist(),
            "covariance": {"observation": obs.tolist(), "discrepancy": disc.tolist(), "simulation": sim.tolist()},
            "varying_features": [name for name, keep in zip(features, varying, strict=True) if keep],
            "history_ids": histories, "ridge": float(ridge), "disc_shrinkage": float(disc_shrinkage),
            "identifiability": identifiability}


def project_operator_for_history(base_calibration, forecast=None, *, feature_scales=None):
    """Express the physical operator in a history's native latent coordinates."""
    calibration = deepcopy(base_calibration)
    features = calibration["feature_bounds"]
    if feature_scales is not None:
        scales = _scale_vector(features, feature_scales)
        response = np.asarray(calibration["response"], dtype=float)
        physical = np.asarray(calibration["response_physical"])
        for j, name in enumerate(features):
            if name in feature_scales:
                response[:, j] = physical[:, j] * scales[j]
        calibration["response"] = response.tolist()
    if forecast is not None:
        calibration["feature_bounds"] = forecast_domain(features, forecast)
    return calibration


def audit_multivariate(records, issue, bounds, forecasts, *, feature_scales_by_history=None,
                       ridge=1e-4, noises=(0.0, 0.15, 0.25), disc_shrinkage=0.0):
    """Audit each forecast history using an operator fitted without that history."""
    _validate_disc_shrinkage(disc_shrinkage)
    noises = tuple(noises)
    if not noises:
        raise ValueError("At least one audit noise level is required")
    representative_noise = .15 if .15 in noises else noises[0]
    scales_by_history = feature_scales_by_history or {}
    records = [{**r, "feature_scales": {**scales_by_history.get(r["history"], {}),
                                       **r.get("feature_scales", {})}} for r in records]
    cases, representative = [], {}
    cameras = sorted({r["camera"] for record in records for r in record["packet"]["observations"]})
    for history in sorted(forecasts):
        other = [r for r in records if r["history"] != history]
        test = [r for r in records if r["history"] == history]
        if not test:
            raise ValueError("Forecast history has no calibration records")
        base = fit_multivariate(other, issue, bounds, ridge=ridge, disc_shrinkage=disc_shrinkage)
        for record in test:
            calibration = project_operator_for_history(base, forecasts[history],
                                                       feature_scales=record["feature_scales"])
            for noise, dropout in product(noises, (None, *cameras)):
                seed = record["seed"]
                rows = summarize(record["packet"], issue, noise=noise, dropout=dropout, seed=seed)
                pool = compatible_pool(rows, issue, calibration, seed=seed)
                cases.append({"history": history, "seed": seed, "stock": record["state"].get(STOCK),
                              "noise": noise, "dropout": dropout, "pool_size": len(pool["worlds"]),
                              "lambda_star": pool["lambda_star"], "status": pool["status"],
                              "native_state_inside_accepted_region":
                                  contains_state(rows, issue, calibration, pool, record["state"]),
                              "identifiability": base["identifiability"]})
                if noise == representative_noise and dropout is None and history not in representative:
                    representative[history] = {"released_summaries": rows, "calibration": calibration, **pool}
    return cases, representative
