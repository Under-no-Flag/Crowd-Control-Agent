"""Collect Mode B's native development prefixes and audit observation compatibility."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path
import sys

from ..config.experiment import identifier
from ..evaluation import urban_prefix_calibration as calibration
from ..observations import urban_compatibility
from ..orchestration.native_capacity import MAX_WORKERS, THREADS
from ..provenance import digest, exclusive, freeze, read, sha
from ..simulation import urban_gate1
from .urban_acceptance import candidate
from .urban_bank import repository_commit, require
from .urban_gate2_reversal import forecast_support, public_packet
from .urban_native_controls import branch_job


def state_at_forecast(history, stock, remaining):
    forecast = history["demand"]["future_forecast"]
    return {"north_blind_stock_people": stock, "north_residual_dwell_s": remaining,
            "station_pulse_people": forecast["station_pulse_people"]["point"],
            "station_share_to_north_west": forecast["station_share_to_north_west"]["point"],
            "south_horizontal_rate_multiplier": 1.0}


def prefix_job(root, branch, scene, protocol, history, state, seed, layout):
    action = next(a for a in scene["actions"] if a["id"] == "u0")
    job = branch_job(root, branch, scene, protocol, history, {"id": branch.parent.name, **state}, seed, layout, action)
    job["duration_frames"] = job["issue_frame"]
    job["roster"] = [person for person in job["roster"] if person["arrival_frame"] < job["issue_frame"]]
    job["roster_sha256"] = digest(job["roster"])
    job["collection_role"] = "calibration_prefix"
    return job


def measurements(out, jobs, scene, protocol):
    records, manifests = [], {}
    issue = protocol["issue_s"]
    cameras = {sensor["id"] for sensor in scene["observations"]["public_sensors"]}
    for branch, job, state in jobs:
        receipt = urban_gate1.verify_trial(branch)
        require(digest(read(branch/"gate1_job.json")) == digest(job), f"Changed native prefix job at {branch}")
        require(receipt["success"] and receipt["sqlite_quick_check"] == "ok" and receipt["max_mass_residual"] == 0
                and not receipt["pending_at_initial_frame"] and not receipt["exit_errors"]
                and receipt["desired_arrivals"] == len(job["roster"]), f"Incomplete native prefix at {branch}")
        process = read(branch/"gate1_process.json")
        require(process["threads"] == receipt["simulation_threads"] == THREADS and process["exit_code"] == 0
                and len(process["other_console_pids_at_start"]) < MAX_WORKERS and
                f"Threading initialized with a maximum of {THREADS} thread" in (branch/"UrbanODLog.txt").read_text(encoding="utf8"),
                f"Native prefix process is outside the resource protocol at {branch}")
        packet = branch/"observations.json"
        released = public_packet(packet, issue, cameras)
        require(len(released) == receipt["public_observation_rows"] and {camera for camera, _ in released} == cameras,
                f"Missing or unreleased public data at {branch}")
        records.append({"history": job["history_id"], "seed": job["seed"], "state": state, "packet": read(packet)})
        manifests[branch.relative_to(out).as_posix()] = sha(branch/"gate1_launch.json")
    return records, manifests


def command(args, preset):
    stages = ("plan", "register", "collect", "evaluate", "verify")
    require(args.stage in stages and args.config is None and args.bank_dir is None
            and not any(getattr(args, key) for key in ("initializer", "policy", "assessment"))
            and args.workers in ((None, 1, MAX_WORKERS) if args.stage == "collect" else (None,)),
            "Use the registered prefix calibration with plan, register, collect, evaluate or verify")
    root = args.workspace.resolve()
    out = (args.out or root/"artifacts/unified").resolve() / identifier(preset["id"])
    parent = read(root/preset["acceptance_preset"])
    scene, protocol, splits, _, identity = candidate(root, parent, root/parent["candidate_archive"])
    archive = root/preset["native_archive"]
    registered = read(archive/"release.json")
    model = archive/"model/controls.mm"
    model_hash = sha(model)
    require(model_hash == read(model.parent/"build_files.json")[model.name] and registered["native_threads"] == THREADS,
            "The verification model or native thread enrollment changed")
    scene = {**scene, "model": str(model), "model_sha256": model_hash, "simulation_threads": THREADS}
    histories = sorted(splits["calibration"], key=lambda h: h["id"])
    bounds = protocol["feature_bounds"]
    stocks = preset["stock_levels_people"]
    remaining = preset["remaining_dwell_s"]
    low, high = bounds[calibration.STOCK]
    require(len(stocks) == 2 and all(type(s) is int for s in stocks) and low <= stocks[0] < stocks[1] <= high
            and bounds["north_residual_dwell_s"][0] <= remaining <= bounds["north_residual_dwell_s"][1],
            "Use two registered blind-stock levels and a supported remaining dwell")
    jobs = []
    for history, stock, order in product(histories, stocks, (0, 1)):
        state = state_at_forecast(history, stock, remaining)
        require(not forecast_support(state, history), f"The registered future forecast is inconsistent for {history['id']}")
        seed = history["search_seeds"][order]
        branch = out/"native"/history["id"]/f"stock-{stock}"/str(seed)
        job = prefix_job(root, branch, scene, protocol, history, state, seed, registered["layout"])
        jobs.append((branch, job, state))
    sources = [Path(__file__).resolve(), Path(urban_gate1.__file__).resolve(),
               Path(urban_gate1.__file__).with_name("urban_gate1_sdk.py").resolve()]
    contract = {"candidate_identity": identity, "model_sha256": model_hash, "model_release_sha256": sha(archive/"release.json"),
                "base_commit": repository_commit(root), "stage": "development_calibration", "split": "calibration",
                "sources": {path.relative_to(root).as_posix(): sha(path) for path in sources},
                "simulation_engine": scene["engine_version"], "simulation_threads": THREADS, "max_workers": MAX_WORKERS,
                "issue_time_s": protocol["issue_s"], "stock_levels_people": stocks, "remaining_dwell_s": remaining,
                "feature_bounds": bounds, "formal_benchmark_allowed": False,
                "plans": {branch.relative_to(out).as_posix(): digest(job) for branch, job, _ in jobs}}
    manifest = out/"release.json"
    summary = {"release": str(manifest), "development_histories": len(histories), "native_prefix_jobs": len(jobs),
               "native_threads": THREADS, "formal_benchmark_allowed": False}
    if args.stage == "plan":
        return summary
    with exclusive(out):
        if args.stage == "register":
            freeze(manifest, contract)
            return summary
        require(manifest.is_file() and read(manifest) == contract, "Register this version of the development panel")
        if args.stage == "collect":
            def run(item):
                branch, job, _ = item
                receipt = urban_gate1.run_trial(branch, job)
                print(job["history_id"], job["pilot_id"], job["seed"], "released camera rows",
                      receipt["public_observation_rows"], file=sys.stderr, flush=True)

            with ThreadPoolExecutor(max_workers=args.workers or MAX_WORKERS) as pool:
                list(pool.map(run, jobs))
            return {**summary, "collected": len(jobs)}
        require(args.reference.resolve() == manifest, "Use the prefix campaign's release.json as the reference")
        records, evidence = measurements(out, jobs, scene, protocol)
        forecasts = {h["id"]: h["demand"]["future_forecast"] for h in histories}
        cases, pools = calibration.audit(records, protocol["issue_s"], bounds, forecasts)
        fit = calibration.fit(records, protocol["issue_s"], bounds)
        analysis_sources = {Path(path).relative_to(root).as_posix(): sha(Path(path))
                            for path in (calibration.__file__, urban_compatibility.__file__)}
        files = {"development_compatibility.json": {"audit": cases, "operator": fit, "native_launches": evidence,
                                                    "analysis_sources": analysis_sources},
                 "development_pools.json": pools}
        for name, contents in files.items():
            if args.stage == "evaluate":
                freeze(out/name, contents)
            require(read(out/name) == contents, f"Changed compatibility evidence: {name}")
        pool_counts = Counter(row["pool_size"] for row in cases)
        return {**summary, "robustness_cases": len(cases), "pool_counts": dict(pool_counts),
                "state_coverage": sum(r["native_state_inside_accepted_region"] for r in cases),
                "sealed_results": {name: sha(out/name) for name in files}}
