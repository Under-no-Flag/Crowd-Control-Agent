"""Re-evaluate archived development observations using whole-prefix summaries."""

from collections import Counter
from pathlib import Path

from ..config.experiment import identifier
from ..evaluation import urban_compatibility_projection as projection
from ..provenance import digest, exclusive, freeze, read, sha
from .urban_acceptance import candidate
from .urban_bank import require
from .urban_prefix_calibration import design_inputs, measurements, state_at_forecast


def archived_records(root, preset, source):
    prefix = source.parent
    base = read(source)
    if preset.get("histories_file"):
        scene, protocol, splits, identity = design_inputs(root, preset)
    else:
        parent = read(root/preset["acceptance_preset"])
        scene, protocol, splits, _, identity = candidate(root, parent, root/parent["candidate_archive"])
    require(source.name == "release.json" and base["candidate_identity"] == identity and base["split"] == "calibration"
            and base["stage"] == "development_calibration" and base["formal_benchmark_allowed"] is False,
            "A compatible complete development prefix release is required")
    original = prefix/"development_compatibility.json"
    reference = read(original)
    histories = {row["id"]: row for row in splits["calibration"]}
    if preset.get("histories_file"):
        expected = {f"native/{h['id']}/stock-{stock}/{seed}" for h in histories.values()
                    for stock in base["stock_levels_people"] for seed in h["search_seeds"][:2]}
        require(len(base["stock_levels_people"]) == 2 and set(base["plans"]) == expected
                and set(reference["native_launches"]) == expected, "Incomplete versioned calibration prefixes")
    jobs = []
    for name, expected in base["plans"].items():
        branch = (prefix/name).resolve()
        require(branch.is_relative_to(prefix), f"Invalid registered branch path {name}")
        job = read(branch/"gate1_job.json")
        history = histories[job["history_id"]]
        require(digest(job) == expected and sha(branch/"gate1_launch.json") == reference["native_launches"][name]
                and job["seed"] in history["search_seeds"][:2] and job["model_sha256"] == base["model_sha256"],
                f"The native calibration provenance changed at {branch}")
        stock = sum(p["initial"] for p in job["roster"])
        jobs.append((branch, job, state_at_forecast(history, stock, base["remaining_dwell_s"])))
    issue = protocol["issue_s"]
    records, _ = measurements(prefix, jobs, scene, protocol)
    return records, scene, protocol, splits, base


def command(args, preset):
    require(args.stage in ("evaluate", "verify") and args.config is None and args.workers is None and args.bank_dir is None
            and not any(getattr(args, key) for key in ("initializer", "policy", "assessment")),
            "Use evaluate or verify with the archived development prefix release")
    root = args.workspace.resolve()
    out = (args.out or root/"artifacts/unified").resolve() / identifier(preset["id"])
    source = args.reference.resolve()
    records, _, protocol, splits, _ = archived_records(root, preset, source)
    issue = protocol["issue_s"]
    original = source.parent/"development_compatibility.json"
    reference = read(original)
    forecasts = {row["id"]: row["demand"]["future_forecast"] for row in splits["calibration"]}
    if "archived_projection" in preset:
        from ..evaluation import urban_compatibility_diagnosis as diagnosis
        from ..evaluation import urban_prefix_calibration
        from ..observations import urban_compatibility

        archive_path = root/preset["archived_projection"]
        archived = read(archive_path)
        require(sha(archive_path) == preset["projection_sha256"] and archived["development_only"] is True
                and archived["prefix_release_sha256"] == sha(source) and archived["original_evaluation_sha256"] == sha(original),
                "The archived projection does not match the development release")
        summary = diagnosis.replay(records, archived, issue, protocol["feature_bounds"], forecasts)
        result = {"development_only": True, "formal_benchmark_allowed": False,
                  "projection_sha256": sha(archive_path), "prefix_release_sha256": sha(source),
                  "analysis_sources": {m.__name__: sha(Path(m.__file__)) for m in
                                       (diagnosis, projection, urban_prefix_calibration, urban_compatibility)}, **summary}
        output = out/"compatibility_diagnosis.json"
        with exclusive(out):
            if args.stage == "evaluate":
                freeze(output, result)
            require(read(output) == result, "Changed development compatibility diagnosis")
        return {"report": str(output), "sha256": sha(output), "replayed": summary["replayed"],
                "reason_counts": summary["reason_counts"], "formal_benchmark_allowed": False}
    cases, pools, operator = projection.audit_projection(records, reference["audit"], issue, protocol["feature_bounds"], forecasts)
    result = {"prefix_release_sha256": sha(source), "original_evaluation_sha256": sha(original),
              "analysis_sha256": sha(Path(projection.__file__)), "development_only": True,
              "formal_benchmark_allowed": False, "audit": cases, "operator": operator, "pools": pools}
    metrics = []
    for fraction in (0, .15, .25):
        subset = [row for row in cases if row["noise"] == fraction]
        metrics.append({"noise_fraction": fraction, "cases": len(subset),
                        "pool_counts": dict(Counter(str(row["pool_size"]) for row in subset)),
                        "prior_empty_pools": sum(row["previous_pool_size"] == 0 for row in subset),
                        "state_coverage": sum(row["native_state_inside_accepted_region"] for row in subset),
                        "maximum_lambda_star": max(row["lambda_star"] for row in subset)})
    output = out/"compatibility_projection.json"
    with exclusive(out):
        if args.stage == "evaluate":
            freeze(output, result)
        require(read(output) == result, "Changed whole-prefix compatibility results")
    return {"report": str(output), "sha256": sha(output), "native_prefixes": len(records), "metrics": metrics,
            "formal_benchmark_allowed": False}
