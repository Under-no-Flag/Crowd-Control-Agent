"""Replay development observations and explain failures against the archived decision rule."""

from collections import Counter
from itertools import product
from math import isclose, sqrt

import numpy as np

from ..observations.urban_compatibility import available_values, compatible_pool
from .urban_compatibility_projection import project_operator, project_readings
from .urban_prefix_calibration import STOCK, fit, forecast_domain, summarize


CASE_FIELDS = ("history", "stock", "seed", "noise", "dropout")


def case_diagnosis(rows, issue, op, state, pool, cap):
    bounds = op["feature_bounds"]
    point = np.asarray([state[k] for k in bounds])
    constraints = np.asarray(op.get("constraint_matrix", [])).reshape(-1, len(point))
    inside = (all(low <= state[k] <= high for k, (low, high) in bounds.items())
              and np.all(constraints @ point <= np.asarray(op.get("constraint_upper", [])) + 1e-7))
    result = {"reference_in_physical_domain": bool(inside), "reference_distance": None,
              "accepted_radius": pool.get("radius"), "reference_covered": False}
    if pool["status"] == "no_released_observation":
        return {**result, "reason": "no_released_observation"}
    visible = available_values(rows, issue)
    keys = [(obs["channel"], obs["observed_at"]) for obs in op["observables"]]
    indices = [i for i, key in enumerate(keys) if key in visible]
    predicted = np.asarray(op["offset"]) + np.asarray(op["response"]) @ point
    residual = [visible[keys[i]] - predicted[i] for i in indices]
    sigma = sum(np.asarray(v) for v in op["covariance"].values())
    distance = float(np.linalg.norm(np.linalg.solve(np.linalg.cholesky(sigma[np.ix_(indices, indices)]), residual)))
    result.update(reference_distance=distance, minimum_lambda_lower=sqrt(pool["lower_bound_squared"]) / pool["threshold"],
                  lambda_star=pool["lambda_star"], visible_dimensions=len(indices))
    if pool["status"] == "severe_mismatch":
        certified = result["minimum_lambda_lower"] > cap + 1e-8
        reason = "certified_minimum_above_cap" if certified else "unresolved_at_cap"
    elif not inside:
        reason = "reference_outside_physical_domain"
    elif distance > pool["radius"] + 1e-7:
        reason = "reference_residual_above_radius"
    else:
        result["reference_covered"] = bool(pool["worlds"])
        reason = "sample_shortfall" if pool["sample_shortfall"] else "covered"
    return {**result, "reason": reason}


def replay(records, archive, issue, bounds, forecasts):
    cap = 1.5
    target_size = 96
    traces = {(r["history"], r["state"][STOCK], r["seed"]): r for r in records}
    if len(traces) != len(records):
        raise ValueError("Duplicate native prefix")
    cameras = sorted({obs["camera"] for r in records for obs in r["packet"]["observations"]})
    expected = {(*key, noise, camera) for key, noise, camera in product(traces, (0, .15, .25), (None, *cameras))}
    case_keys = [tuple(c[k] for k in CASE_FIELDS) for c in archive["audit"]]
    if len(case_keys) != len(expected) or set(case_keys) != expected:
        raise ValueError("Archived audit does not match the full development panel")
    operators = {}
    for history, forecast in forecasts.items():
        training = fit([r for r in records if r["history"] != history], issue, bounds)
        op, matrix = project_operator(training)
        op["feature_bounds"] = forecast_domain(op["feature_bounds"], forecast)
        if op != archive["pools"][history]["calibration"]:
            raise ValueError(f"Leave-one-history-out operator differs for {history}")
        operators[history] = training, op, matrix

    results = {}
    for case, key in zip(archive["audit"], case_keys, strict=True):
        history, stock, seed, noise, dropout = key
        training, op, matrix = operators[history]
        record = traces[history, stock, seed]
        summaries = summarize(record["packet"], issue, noise=noise, dropout=dropout, seed=seed + stock)
        rows = project_readings(summaries, training, op, matrix, issue)
        pool = compatible_pool(rows, issue, op, seed=seed + stock, size=target_size, lambda_max=cap)
        diagnostic = case_diagnosis(rows, issue, op, record["state"], pool, cap)
        lam, old = pool["lambda_star"], case["lambda_star"]
        same_lambda = lam == old or (lam is not None and old is not None and isclose(lam, old, abs_tol=1e-9))
        if (not same_lambda or pool["status"] != case["status"] or len(pool["worlds"]) != case["pool_size"]
                or diagnostic["reference_covered"] != case["native_state_inside_accepted_region"]):
            raise ValueError(f"Replay differs from the archived outcome for {key}")
        results[key] = {**dict(zip(CASE_FIELDS, key)), **diagnostic, "pool_size": len(pool["worlds"])}
    failures = []
    for key, row in results.items():
        if row["reason"] != "covered":
            history, stock, seed, _, dropout = key
            failures.append({**row, "matched_zero_noise_reason": results[history, stock, seed, 0, dropout]["reason"]})
    return {"histories": len(operators), "native_prefixes": len(records), "replayed": len(results),
            "full_pools": sum(r["pool_size"] == target_size for r in results.values()),
            "reason_counts": dict(Counter(r["reason"] for r in results.values())),
            "lambda_max": cap, "target_pool_size": target_size, "failures": failures}
