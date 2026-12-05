"""Test whole-prefix camera summaries without changing the tolerance or physical domain."""

from collections import defaultdict

import numpy as np

from ..observations.urban_compatibility import available_values, compatible_pool
from .urban_prefix_calibration import FIELDS, STOCK, contains_state, fit, forecast_domain, summarize


def project_operator(calibration):
    groups = defaultdict(list)
    for i, row in enumerate(calibration["observables"]):
        camera, _, field = row["channel"].split("/")
        groups[camera, field].append(i)
    matrix = np.zeros((len(groups), len(calibration["observables"])))
    channels = []
    for i, ((camera, field), indices) in enumerate(sorted(groups.items())):
        matrix[i, indices] = 1 / len(indices) if field == FIELDS[0] else 1
        channels.append({"channel": f"{camera}/{field}",
                         "observed_at": max(calibration["observables"][j]["observed_at"] for j in indices)})
    offset, response = matrix @ calibration["offset"], matrix @ calibration["response"]
    covariance = {name: (matrix @ np.array(values) @ matrix.T).tolist() for name, values in calibration["covariance"].items()}
    return {**calibration, "observables": channels, "offset": offset.tolist(),
            "response": response.tolist(), "covariance": covariance}, matrix


def project_readings(rows, operator, projected, matrix, issue):
    """Project only complete, causally released constituent readings.

    A missing/late constituent masks the derived observable; it is neither
    zero-filled nor made available by rewriting its release timestamp.
    """
    if not np.isfinite(issue):
        raise ValueError("Invalid projection issue time")
    values = available_values(rows, issue)
    matrix = np.asarray(matrix, dtype=float)
    keys = [(obs["channel"], obs["observed_at"]) for obs in operator["observables"]]
    if (len(set(keys)) != len(keys) or matrix.shape != (len(projected["observables"]), len(keys))
            or np.any(~np.isfinite(matrix))):
        raise ValueError("Invalid projection operator or weights")
    readings = []
    for obs, weights in zip(projected["observables"], matrix, strict=True):
        coordinates = [(keys[i], weight) for i, weight in enumerate(weights) if weight]
        if not coordinates or obs["observed_at"] != max(key[1] for key, _ in coordinates):
            raise ValueError("Projected timestamp must match its latest constituent")
        if all(key in values for key, _ in coordinates):
            readings.append({**obs, "available_at": issue,
                             "value": float(sum(values[key] * weight for key, weight in coordinates))})
    return readings


def audit_projection(records, cases, issue, bounds, forecasts):
    projected, pools = [], {}
    fits = {history: fit([r for r in records if r["history"] != history], issue, bounds) for history in forecasts}
    operators = {history: project_operator(operator) for history, operator in fits.items()}
    traces = {(r["history"], r["state"][STOCK], r["seed"]): r for r in records}
    for case in cases:
        history = case["history"]
        key = history, case["stock"], case["seed"]
        record = traces[key]
        projected_op, matrix = operators[history]
        op = {**projected_op, "feature_bounds": forecast_domain(projected_op["feature_bounds"], forecasts[history])}
        seed = case["seed"] + case["stock"]
        summaries = summarize(record["packet"], issue, noise=case["noise"], dropout=case["dropout"], seed=seed)
        released = project_readings(summaries, fits[history], op, matrix, issue)
        pool = compatible_pool(released, issue, op, seed=seed)
        covered = contains_state(released, issue, op, pool, record["state"])
        projected.append({**case, "previous_pool_size": case["pool_size"], "previous_lambda_star": case["lambda_star"],
                          "pool_size": len(pool["worlds"]), "lambda_star": pool["lambda_star"], "status": pool["status"],
                          "native_state_inside_accepted_region": covered})
        if case["noise"] == .15 and case["dropout"] is None and history not in pools:
            pools[history] = {"calibration": op, "released_summaries": released, **pool}
    return projected, pools, project_operator(fit(records, issue, bounds))[0]
