"""Freeze the measurement model before collecting fresh, pre-decision histories."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ..config.experiment import identifier
from ..evaluation import prefix_noise_calibration as analysis
from ..evaluation import urban_compatibility_projection, urban_prefix_calibration
from ..observations import urban_compatibility
from ..orchestration.native_capacity import MAX_WORKERS, THREADS
from ..provenance import digest, exclusive, freeze, read, sha
from ..simulation import urban_gate1
from .urban_bank import require
from .urban_compatibility_projection import archived_records
from .urban_prefix_calibration import measurements, prefix_job, state_at_forecast


def command(args, preset):
    require(args.stage in ("plan", "register", "collect", "evaluate", "verify") and args.config is None
            and args.bank_dir is None and not any(getattr(args, k) for k in ("initializer", "assessment", "policy"))
            and args.workers in ((None, 1, MAX_WORKERS) if args.stage == "collect" else (None,)),
            "Use the registered prefix measurement calibration workflow")
    root = args.workspace.resolve()
    out = (args.out or root/"artifacts/unified").resolve()/identifier(preset["id"])
    release = out/"release.json"
    if args.stage in ("evaluate", "verify"):
        require(args.reference.resolve() == release, "Use the prospectively registered release")
    source = root/preset["calibration_release"]
    records, scene, protocol, splits, training = archived_records(root, preset, source)
    issue, bounds = protocol["issue_s"], protocol["feature_bounds"]
    native = root/preset["native_archive"]
    native_release = read(native/"release.json")
    model = native/"model/controls.mm"
    require(sha(model) == training["model_sha256"] and sha(native/"release.json") == training["model_release_sha256"],
            "Changed native prefix model")
    scene = {**scene, "model": str(model), "model_sha256": training["model_sha256"], "simulation_threads": THREADS}
    registered = {seed for split in splits.values() for h in split for key in
                  ("search_seeds", "certification_seeds", "evaluation_seeds") for seed in h[key]}
    registered.update(h["history_seed"] for split in splits.values() for h in split)
    forecasts, fresh_forecasts, jobs, histories = {}, {}, [], []
    baseline_rosters = {read(source.parent/name/"gate1_job.json")["roster_sha256"] for name in training["plans"]}
    fresh_rosters = set()
    for index, template in enumerate(sorted(splits["calibration"], key=lambda h: h["id"])):
        hseed = preset["fresh_history_seed_base"] + 10 * index
        streams = set(range(hseed, hseed + 4))
        require(registered.isdisjoint(streams) and max(streams) < 2**31, "Overlapping prefix random streams")
        registered.update(streams)
        history = {**template, "id": f"dev-prefix-{index+1:02}", "history_seed": hseed}
        forecast = template["demand"]["future_forecast"]
        forecasts[template["id"]] = fresh_forecasts[history["id"]] = forecast
        histories.append({"history": history["id"], "recipe_source": template["id"],
                          "history_seed": hseed, "simulation_seed": hseed + 3})
        for stock in training["stock_levels_people"]:
            state = state_at_forecast(history, stock, training["remaining_dwell_s"])
            branch = out/"native"/history["id"]/f"stock-{stock}"
            job = prefix_job(root, branch, scene, protocol, history, state, hseed + 3, native_release["layout"])
            require(job["roster_sha256"] not in baseline_rosters | fresh_rosters, "Repeated pre-decision roster")
            fresh_rosters.add(job["roster_sha256"])
            jobs.append((branch, job, state))
    summary = {"new_histories": len(histories), "new_native_prefixes": len(jobs), "training_prefixes": len(records)}
    if args.stage == "plan":
        return summary
    blocks = analysis.paired_errors(records, issue, preset)
    base, matrix, fitted, rms = analysis.models(records, blocks, issue, bounds)
    contract = {"effective_preset": preset, "training_release_sha256": sha(source),
                "input_loader_sha256": sha(Path(__file__).with_name("urban_compatibility_projection.py")),
                "prefix_collector_sha256": sha(Path(__file__).with_name("urban_prefix_calibration.py")),
                "training_results_sha256": sha(source.parent/"development_compatibility.json"),
                "sources": {m.__name__: sha(Path(m.__file__)) for m in
                            (analysis, urban_compatibility_projection, urban_prefix_calibration, urban_compatibility)},
                "workflow_sha256": sha(Path(__file__)), "registered_operators": fitted, "measurement_rms_by_level": rms,
                "histories": histories, "native_jobs": {b.relative_to(out).as_posix(): digest(j) for b, j, _ in jobs},
                "decision_time_s": issue, "native_threads": THREADS, "max_workers": MAX_WORKERS,
                "formal_benchmark_allowed": False}
    with exclusive(out):
        if args.stage == "register":
            require(release.exists() or not (out/"native").exists(), "Register before collecting any fresh observations")
            freeze(release, contract)
            return {**summary, "release_sha256": sha(release)}
        require(read(release) == contract, "Model and collection design must match registration")
        if args.stage == "collect":
            with ThreadPoolExecutor(max_workers=args.workers or MAX_WORKERS) as pool:
                list(pool.map(lambda entry: urban_gate1.run_trial(entry[0], entry[1]), jobs))
            return {**summary, "sealed": len(jobs)}
        fresh_records, launches = measurements(out, jobs, scene, protocol)
        operators = {}
        for history in forecasts:
            other = [r for r in records if r["history"] != history]
            old, transform, pair, _ = analysis.models(other, blocks, issue, bounds)
            operators[history] = old, transform, pair
        development = analysis.compare(records, operators, forecasts, issue, preset)
        fresh = analysis.compare(fresh_records, {h: (base, matrix, fitted) for h in fresh_forecasts},
                                 fresh_forecasts, issue, preset)
        result = {**summary, "release_sha256": sha(release), "native_launches": launches,
                  "development_leave_one_history_out": development, "fresh_same_recipe_histories": fresh,
                  "formal_benchmark_allowed": False}
        path = out/"measurement_calibration.json"
        if args.stage == "evaluate":
            freeze(path, result)
        require(read(path) == result, "Changed paired measurement calibration evidence")
        return {"report": str(path), "sha256": sha(path), "development": development["overall"], "fresh": fresh["overall"]}
