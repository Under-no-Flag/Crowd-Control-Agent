"""Estimate measurement noise from paired perturbations of complete development prefixes."""

from collections import defaultdict
from itertools import product

import numpy as np

from ..observations.urban_compatibility import compatible_pool
from .urban_compatibility_projection import project_operator, project_readings
from .urban_prefix_calibration import STOCK, contains_state, fit, forecast_domain, summarize


def paired_errors(records, issue, settings):
    levels = settings["training_noise_levels"]
    repeats = settings["perturbation_repeats"]
    if (settings["decision_noise_information"] != "unknown_equal_mixture" or len(set(levels)) != len(levels)
            or not levels or min(levels) < 0 or repeats < 2):
        raise ValueError("Invalid paired measurement calibration design")
    blocks = defaultdict(list)
    for record in records:
        packet = record["packet"]
        clear = np.array([r["value"] for r in summarize(packet, issue)])
        errors = []
        for k, noise in enumerate(levels):
            if not noise:
                errors.append(np.zeros((repeats, len(clear))))
                continue
            replicates = []
            for repeat in range(repeats):
                seed = np.random.SeedSequence([settings["measurement_seed"], record["seed"],
                                               record["state"][STOCK], k, repeat])
                noisy = summarize(packet, issue, noise=noise, seed=seed)
                replicates.append(np.array([r["value"] for r in noisy]) - clear)
            errors.append(replicates)
        blocks[record["history"]].append(np.asarray(errors))
    return blocks


def models(records, blocks, issue, bounds):
    base = fit(records, issue, bounds)
    histories = sorted({r["history"] for r in records})
    samples = np.concatenate([blocks[h] for h in histories], axis=0)
    flattened = samples.reshape(-1, samples.shape[-1])
    # The same half-count resolution variance as the original minute-level fit.
    observation = np.cov(flattened, rowvar=False) + .25 * np.eye(flattened.shape[1])
    adjusted = {**base, "covariance": {**base["covariance"], "observation": observation.tolist()}}
    prior, matrix = project_operator(base)
    revised, _ = project_operator(adjusted)
    # Per-level RMS describes the injected measurement error before the resolution floor.
    projected_errors = samples @ matrix.T
    return base, matrix, {"original": prior, "calibrated": revised}, np.sqrt(
        np.mean(projected_errors**2, axis=(0, 2))).tolist()


def summarize_metrics(pairs):
    result = {}
    for name in ("original", "calibrated"):
        rows = [p[name] for p in pairs]
        result[name] = {"covered_full": sum(r["pass"] for r in rows),
                        "empty": sum(r["size"] == 0 for r in rows),
                        "full": sum(r["full"] for r in rows)}
    common = [p for p in pairs if all(p[k]["width"] is not None for k in result)]
    for name in result:
        result[name]["mean_stock_span_common_people"] = (
            float(np.mean([p[name]["width"] for p in common])) if common else None)
    return {"cases": len(pairs), "common_nonempty": len(common), **result,
            "gained": sum(not p["original"]["pass"] and p["calibrated"]["pass"] for p in pairs),
            "lost": sum(p["original"]["pass"] and not p["calibrated"]["pass"] for p in pairs)}


def compare(records, operators, forecasts, issue, settings):
    pairs, biases = [], defaultdict(list)
    for r in records:
        history = r["history"]
        base, matrix, fitted = operators[history]
        ops = {name: {**op, "feature_bounds": forecast_domain(op["feature_bounds"], forecasts[history])}
               for name, op in fitted.items()}
        op = ops["original"]
        cameras = sorted({row["camera"] for row in r["packet"]["observations"]})
        stock = r["state"][STOCK]
        seed = stock + r["seed"]
        for noise, dropout in product(settings["training_noise_levels"], (None, *cameras)):
            minute = summarize(r["packet"], issue, noise=noise, dropout=dropout, seed=seed)
            rows = project_readings(minute, base, op, matrix, issue)
            if noise == 0 and dropout is None:
                if len(rows) != len(op["observables"]):
                    raise ValueError("Missing clean calibration channels")
                prediction = np.array(op["offset"]) + np.array(op["response"]) @ [
                    r["state"][k] for k in op["feature_bounds"]]
                biases[history, stock].append(np.array([v["value"] for v in rows]) - prediction)
            pair = {"history": history, "noise": noise, "dropout": dropout, "stock": stock, "seed": r["seed"]}
            for name, operator in ops.items():
                pool = compatible_pool(rows, issue, operator, seed=seed, **settings["assessment"])
                values = [w["state"][STOCK] for w in pool["worlds"]]
                full = len(values) == settings["assessment"]["size"]
                passed = full and contains_state(rows, issue, operator, pool, r["state"])
                pair[name] = {"size": len(values), "full": full, "pass": passed, "status": pool["status"],
                              "width": max(values) - min(values) if values else None}
            pairs.append(pair)
    strata = []
    for noise in settings["training_noise_levels"]:
        subset = [p for p in pairs if p["noise"] == noise]
        strata.append({"noise": noise, **summarize_metrics(subset),
                       "by_offline_camera": [{"dropout": mask, **summarize_metrics([p for p in subset if p["dropout"] == mask])}
                                             for mask in dict.fromkeys(p["dropout"] for p in subset)]})
    bias = [{"history": h, "stock": s, "mean_residual_people": np.mean(rows, axis=0).tolist()}
            for (h, s), rows in sorted(biases.items())]
    return {"overall": summarize_metrics(pairs), "noise_strata": strata, "paired_cases": pairs,
            "zero_noise_channels": [r["channel"] for r in op["observables"]], "zero_noise_by_history_and_stock": bias}
