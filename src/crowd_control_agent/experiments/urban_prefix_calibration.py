"""Collect Mode B's native development prefixes and audit observation compatibility."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path, PurePosixPath, PureWindowsPath
import shutil
import sys
from tempfile import TemporaryDirectory, mkdtemp
import time

from ..config.experiment import identifier
from ..evaluation import urban_prefix_calibration as calibration
from ..observations import urban_compatibility
from ..orchestration.dispatch.center import Center
from ..orchestration.dispatch.config import load_config as load_dispatch_config
from ..orchestration import urban_wine
from ..orchestration.native_capacity import MAX_WORKERS, THREADS
from ..provenance import digest, exclusive, freeze, read, sha, write
from ..simulation import massmotion, resident_placement, urban_gate1
from .urban_acceptance import candidate
from .urban_bank import repository_commit, require
from .urban_gate2_reversal import forecast_support, public_packet
from .urban_native_controls import branch_job
from . import versioned_native_inputs


# Known pre-dispatch prefix drivers (legacy and versioned, LF and CRLF). Only
# collection orchestration changed; all other source and job hashes still bind.
PRE_DISPATCH_DRIVER_HASHES = frozenset({
    "268cfa7aca05a7fa4c7e1c750bbcc557f700f155f76a7ce747a860b76e703b13",
    "e79d74eec1dabd168ee3ddcf4284a7d52e369d5bdf680bcda4c84ed89111d0e8",
    "da49d5d90922aedf03662bbe5552555db9ee8a06c99d185b3662cee083efab78",
    "041d011e4f125c144c603c903117f35a62e16852b973f3a61f91ad75d078cbfb",
})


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


def verify_prefix(branch, job, issue, cameras):
    receipt = urban_gate1.verify_trial(branch)
    require(digest(read(branch/"gate1_job.json")) == digest(job), f"Changed native prefix job at {branch}")
    if "resident_plan" in job:
        require(read(branch/"resident_start.json").get("quality_passed") is True,
                f"Invalid native initial resident placement at {branch}")
    require(receipt["success"] is True and receipt["sqlite_quick_check"] == "ok" and receipt["max_mass_residual"] == 0
            and not receipt["pending_at_initial_frame"] and not receipt["exit_errors"]
            and receipt["desired_arrivals"] == len(job["roster"]), f"Incomplete native prefix at {branch}")
    expected_threads = job.get("simulation_threads", THREADS)
    require(expected_threads in (1, THREADS), "Unexpected prefix thread count")
    process = read(branch/"gate1_process.json")
    if expected_threads == 1:
        recorded_limit = process.get("host_slot_limit", urban_wine.DEFAULT_WINE_WORKERS)
        require(type(recorded_limit) is int and 1 <= recorded_limit <= urban_wine.MAX_WINE_WORKERS,
                f"Invalid Wine slot limit at {branch}")
        expected_max_workers = recorded_limit
    else:
        expected_max_workers = MAX_WORKERS
    if "dispatch_task_id" in process:
        # The dispatch agent records a process count, not a local PID list.
        other_processes = process.get("runtime", {}).get("resources_before", {}).get("native_processes")
    else:
        pids = process.get("other_console_pids_at_start")
        other_processes = len(pids) if isinstance(pids, list) else None
    log_text = (branch/"UrbanODLog.txt").read_text(encoding="utf8")
    thread_logged = (f"Threading initialized with a maximum of {expected_threads} thread" in log_text
                     or (expected_threads == 1 and "Threading disabled." in log_text))
    require(type(process.get("threads")) is int and process["threads"] == receipt["simulation_threads"] == expected_threads
            and type(process.get("exit_code")) is int and process["exit_code"] == 0
            and type(other_processes) is int and 0 <= other_processes < expected_max_workers
            and thread_logged,
            f"Native prefix process is outside the resource protocol at {branch}")
    released = public_packet(branch/"observations.json", issue, cameras)
    require(len(released) == receipt["public_observation_rows"] and {camera for camera, _ in released} == cameras,
            f"Missing or unreleased public data at {branch}")
    return receipt


def measurements(out, jobs, scene, protocol):
    records, manifests = [], {}
    issue = protocol["issue_s"]
    cameras = {sensor["id"] for sensor in scene["observations"]["public_sensors"]}
    for branch, job, state in jobs:
        verify_prefix(branch, job, issue, cameras)
        records.append({"history": job["history_id"], "seed": job["seed"], "state": state,
                        "packet": read(branch/"observations.json")})
        manifests[branch.relative_to(out).as_posix()] = sha(branch/"gate1_launch.json")
    return records, manifests


def _publish_dispatched_prefix(branch, job, record, required_outputs, issue, cameras):
    """Validate staged evidence before publishing a launch seal at the branch."""
    collected = Path(record["collection"]["output"])
    runtime = read(collected/"runtime.json")
    task = record["task"]
    require(digest(task["job"]) == digest(job)
            and runtime["task_id"] == record["task_id"] and runtime["node_id"] == record["node"]
            and runtime["runtime_group"] == task["runtime_group"]
            and runtime["engine_sha256"] == task["engine_sha256"]
            and runtime["resources_requested"] == task["resources"], f"Changed dispatched runtime at {branch}")
    remote = record["remote"]
    process = {"threads": runtime["resources_requested"]["threads"], "exit_code": remote["exit_code"],
               "started_unix_ns": int(runtime["started"] * 1_000_000_000),
               "finished_unix_ns": int(remote["finished"] * 1_000_000_000),
               "dispatch_node": record["node"], "runtime_group": task["runtime_group"],
               "dispatch_task_id": record["task_id"], "runtime": runtime}
    with exclusive(branch):
        if (branch/"gate1_launch.json").exists():
            return verify_prefix(branch, job, issue, cameras)
        with TemporaryDirectory(dir=branch.parent, prefix=".p-") as tmp:
            staged = Path(tmp)
            for name in required_outputs:
                source = collected/name
                require(source.is_file() and source.stat().st_size > 0, f"Missing collected dispatch output: {source}")
                shutil.copyfile(source, staged/name)
            write(staged/"gate1_job.json", job)
            write(staged/"gate1_process.json", process)
            write(staged/"gate1_files.json", {name: sha(staged/name)
                                             for name in (*urban_gate1.PRODUCTS, "gate1_receipt.json")})
            evidence = ["gate1_job.json", "gate1_files.json", "gate1_process.json", "UrbanODLog.txt"]
            if (collected/"console.log").is_file():
                shutil.copyfile(collected/"console.log", staged/"gate1.log")
                evidence.append("gate1.log")
            raw = read(staged/"gate1_receipt.json")
            require(raw["history_id"] == job["history_id"] and raw["seed"] == job["seed"]
                    and raw["public_observation_sha256"] == sha(staged/"observations.json"),
                    f"Native receipt does not match the dispatched prefix at {branch}")
            if "resident_plan" in job:
                # As for a local launch, the coordinator independently audits
                # the SDK's database, events and trajectories.
                write(staged/"resident_start.json", resident_placement.audit(staged, job, raw))
                evidence.append("resident_start.json")
            write(staged/"gate1_launch.json", {name: sha(staged/name) for name in evidence})
            receipt = verify_prefix(staged, job, issue, cameras)
            published = [*dict.fromkeys((*required_outputs, *evidence)), "gate1_launch.json"]
            # Keep unfinished evidence out of the new branch, especially any
            # SQLite sidecars left by an interrupted local prefix.
            prior = [branch/name for name in dict.fromkeys((*published, "gate1.log"))
                     if (branch/name).is_file()] + list(branch.glob("people.mmdb-*"))
            if prior:
                archive = Path(mkdtemp(dir=branch, prefix="prior-"))
                for path in prior:
                    path.replace(archive/path.name)
            for name in published:
                (staged/name).replace(branch/name)
            return receipt


def _collect_via_dispatch(out, jobs, contract, preset, dispatch_config, issue, cameras):
    from .native_dual_track_bank import (
        DEFAULT_DISPATCH_RESOURCES, DISPATCH_REQUIRED_OUTPUTS,
        MAX_TRANSIENT_DISPATCH_RETRIES, TRANSIENT_DISPATCH_ERRORS,
    )

    cfg = load_dispatch_config(dispatch_config)
    local_engines = [Path(node["engine"]) for node in cfg["nodes"] if node["transport"] == "local"]
    for node in cfg["nodes"]:
        if node["transport"] == "local":
            node["enabled"] = False
    pending = {}
    for index, (branch, job, _) in enumerate(jobs):
        if (branch/"gate1_launch.json").exists():
            verify_prefix(branch, job, issue, cameras)
        else:
            pending[branch.relative_to(out).as_posix()] = (index, branch, job)
    if not pending:
        return
    registration = digest(contract)
    # Keep these tasks out of the shared queue: another center process with
    # local nodes enabled must never be able to pick up a prefix job.
    cfg["state_dir"] = str(Path(cfg["state_dir"])/("prefix-" + registration[:16]))
    center = Center(cfg)
    remotes = [node for node in center.nodes.values() if node["enabled"]]
    for node in remotes:
        windows = node["platform"] == "windows"
        root = (PureWindowsPath if windows else PurePosixPath)(node["work_root"])
        db = root/"jobs"/("0"*64)/"output"/"people.mmdb"
        require(len(str(db)) + (0 if windows else len("Z:")) < 185,
                f"Remote prefix people.mmdb path must be < 185 characters on {node['id']}")
    groups = sorted(node["runtime_group"] for node in remotes)
    require(bool(groups), "Prefix dispatch requires at least one enabled remote node")
    engine_sha = preset.get("engine_sha256")
    if engine_sha is None:
        engine = next((path for path in (*local_engines, massmotion.CONSOLE) if path.is_file()), None)
        require(engine is not None, "Set preset.engine_sha256 or configure a local node engine for SHA-256 pinning")
        engine_sha = sha(engine)

    binding = {"registration_sha256": registration, "center_id": cfg["center_id"], "center_root": str(center.root)}
    state_path = out/"dispatch_state.json"
    state = read(state_path) if state_path.exists() else {**binding, "branches": {}}
    require(all(state.get(k) == v for k, v in binding.items()),
            "Prefix dispatch state belongs to a different registration or center")
    spec_root = out/"dispatch_specs"
    outputs = list(DISPATCH_REQUIRED_OUTPUTS)

    def submit(key, spec, attempts):
        number = len(attempts)
        spec_path = spec_root/key/f"task-{number}.json"
        freeze(spec_path, {**spec, "label": spec["cohort"] + f"-r{number}"})
        record = center.submit(spec_path)  # Content-addressed even if interrupted before saving state.
        attempts.append({"task_id": record["task_id"]})
        write(state_path, state)

    for key, (index, _, job) in pending.items():
        spec_dir = spec_root/key
        job_file = spec_dir/"job.json"
        freeze(job_file, job)
        source = Path(job["source_dir"])
        base_worker = source/"urban_gate1_sdk.py"
        worker = resident_placement.WORKER if "resident_plan" in job else base_worker
        require(sha(worker) == job["worker_sha256"] and
                sha(base_worker) == job.get("base_worker_sha256", job["worker_sha256"])
                and sha(job["model"]) == job["model_sha256"] and sha(job["geometry"]) == job["geometry_sha256"]
                and all(sha(source/name) == checksum for name, checksum in job["actuator_sources"].items()),
                f"Changed registered native input for {key}")
        files = [{"source": job["model"], "target": "model/controls.mm"},
                 {"source": job["geometry"], "target": "model/geometry.json"}]
        files.extend({"source": str(source/name), "target": "code/" + name} for name in (
            "urban_gate1_sdk.py", "urban_gate2_native.py", "urban_gate2_diversion.py", "urban_gate2_fifo.py"))
        cohort = f"{preset['id']}-prefix-{digest([registration, key])[:24]}"
        spec = {"version": 1, "label": cohort, "cohort": cohort, "runtime_group": groups[index % len(groups)],
                "resources": DEFAULT_DISPATCH_RESOURCES, "job_file": str(job_file), "worker": str(worker),
                "files": files, "input_paths": {"/model": "model/controls.mm", "/geometry": "model/geometry.json",
                                               "/source_dir": "code"},
                "output_paths": {"/folder": "."}, "thread_pointer": "/simulation_threads",
                "environment_key": urban_gate1.ENVIRONMENT_KEY, "bootstrap_project": "model/controls.mm",
                "engine_sha256": engine_sha, "required_outputs": outputs,
                "receipt": {"path": "gate1_receipt.json", "success_pointer": "/success", "expected": True}}
        attempts = state["branches"].setdefault(key, [])
        if not attempts:
            submit(key, spec, attempts)
        require(read(spec_dir/"task-0.json")["runtime_group"] in groups,
                f"No enabled remote node for prefix {key}'s runtime group")

    while pending:
        for key, (_, branch, job) in list(pending.items()):
            attempts = state["branches"][key]
            item = attempts[-1]
            task_id = item["task_id"]
            record = read(center.root/"tasks"/(task_id + ".json"))
            node = record.get("node")
            require(node is None or (node in center.nodes and center.nodes[node]["transport"] == "ssh"),
                    f"Prefix dispatch task cannot run on a local or unknown node: {task_id}")
            if record["state"] == "SUCCEEDED" and record.get("acknowledged"):
                receipt = _publish_dispatched_prefix(branch, job, record, outputs, issue, cameras)
                item["launch_sha256"] = sha(branch/"gate1_launch.json")
                write(state_path, state)
                print(job["history_id"], job["pilot_id"], job["seed"], "released camera rows",
                      receipt["public_observation_rows"], f"on {node}", file=sys.stderr, flush=True)
                del pending[key]
                continue
            if record["state"] == "CANCELLED" or (record["state"] == "FAILED" and record.get("acknowledged")):
                error = record.get("error") or record["state"]
                item["error"] = error
                write(state_path, state)
                if error not in TRANSIENT_DISPATCH_ERRORS or len(attempts) > MAX_TRANSIENT_DISPATCH_RETRIES:
                    raise RuntimeError(f"Dispatched prefix {key} failed: {error}")
                print(f"[dispatch] retrying prefix {key} ({len(attempts)}/{MAX_TRANSIENT_DISPATCH_RETRIES}): {error}",
                      file=sys.stderr, flush=True)
                submit(key, read(spec_root/key/"task-0.json"), attempts)
        if pending:
            center.tick()
            time.sleep(cfg["poll_seconds"])


def _registered_contract(path, expected, driver_path):
    saved = read(path)
    if saved != expected and saved.get("sources", {}).get(driver_path) in PRE_DISPATCH_DRIVER_HASHES:
        # Do not mutate the old release; retain the original source/commit as
        # provenance only when every registered input and plan still matches.
        expected = {**expected, "base_commit": saved.get("base_commit"),
                    "sources": {**expected["sources"], driver_path: saved["sources"][driver_path]}}
    require(saved == expected, "Register this version of the development panel")
    return saved


def design_inputs(root, preset):
    if preset.get("histories_file"):
        scene, protocol, splits = versioned_native_inputs.read_design(root, preset)
        histories = sorted(splits["calibration"], key=lambda h: h["id"])
        binding = versioned_native_inputs.prefix_binding(
            scene, protocol, histories, preset["initial_resident_method"])
        return scene, protocol, splits, {"versioned_design": binding}
    parent = read(root/preset["acceptance_preset"])
    scene, protocol, splits, _, identity = candidate(root, parent, root/parent["candidate_archive"])
    return scene, protocol, splits, identity


def command(args, preset):
    wine = sys.platform == "linux"
    threads, max_workers = (1, urban_wine.DEFAULT_WINE_WORKERS) if wine else (THREADS, MAX_WORKERS)
    worker_ceiling = urban_wine.MAX_WINE_WORKERS if wine else MAX_WORKERS
    preset = versioned_native_inputs.archive_override(args, preset)
    dispatch_config = getattr(args, "dispatch_config", None)
    stages = ("plan", "register", "collect", "evaluate", "verify")
    require(args.stage in stages and args.bank_dir is None
            and not any(getattr(args, key) for key in ("initializer", "policy", "assessment"))
            and args.workers in ((None, *range(1, worker_ceiling + 1)) if args.stage == "collect" else (None,)),
            "Use the registered prefix calibration with plan, register, collect, evaluate or verify")
    require(dispatch_config is None or args.stage == "collect", "Prefix dispatch applies only to collect")
    root = args.workspace.resolve()
    versioned = bool(preset.get("histories_file"))
    out = ((args.out or root/("v21" if versioned else "artifacts/unified")).resolve()
           / identifier(preset["id"])).resolve()
    require(not versioned or not out.is_relative_to((root/"native_banks").resolve()),
            "Versioned calibration outputs cannot use the frozen native_banks tree")
    scene, protocol, splits, identity = design_inputs(root, preset)
    archive = root/preset["native_archive"]
    model = archive/"model/controls.mm"
    histories = sorted(splits["calibration"], key=lambda h: h["id"])
    bounds = protocol["feature_bounds"]
    stocks = preset["stock_levels_people"]
    remaining = preset["remaining_dwell_s"]
    low, high = bounds[calibration.STOCK]
    require(len(stocks) == 2 and all(type(s) is int for s in stocks) and low <= stocks[0] < stocks[1] <= high
            and bounds["north_residual_dwell_s"][0] <= remaining <= bounds["north_residual_dwell_s"][1],
            "Use two registered blind-stock levels and a supported remaining dwell")
    branches = []
    for history, stock, order in product(histories, stocks, (0, 1)):
        state = state_at_forecast(history, stock, remaining)
        require(not forecast_support(state, history), f"The registered future forecast is inconsistent for {history['id']}")
        seed = history["search_seeds"][order]
        branch = out/"native"/history["id"]/f"stock-{stock}"/str(seed)
        branches.append((branch, history, state, seed))
    manifest = out/"release.json"
    summary = {"release": str(manifest), "development_histories": len(histories), "native_prefix_jobs": len(branches),
               "native_threads": threads, "formal_benchmark_allowed": False}
    if versioned:
        require(preset["initial_resident_method"] in (resident_placement.METHOD, "native_default"),
                "Unrecognized versioned prefix resident method")
        summary.update(planned_people_mmdb_max_chars=(urban_wine.check_paths if wine else versioned_native_inputs.check_mmdb_paths)(
            b for b, *_ in branches), prefix_binding=identity["versioned_design"],
            native_control_archive_present=model.is_file() and (archive/"release.json").is_file())
        if args.stage == "plan" and not summary["native_control_archive_present"]:
            return summary
    registered = read(archive/"release.json")
    model_hash = sha(model)
    require(model_hash == read(model.parent/"build_files.json")[model.name] and registered["native_threads"] in (threads, THREADS),
            "The verification model or native thread enrollment changed")
    if versioned:
        versioned_native_inputs.verify_control_layout(root, scene, registered)
    scene = {**scene, "model": str(model), "model_sha256": model_hash, "simulation_threads": threads}
    placement = (resident_placement.policy(model)
                 if versioned and preset["initial_resident_method"] == resident_placement.METHOD else None)
    jobs = []
    for branch, history, state, seed in branches:
        job = prefix_job(root, branch, scene, protocol, history, state, seed, registered["layout"])
        if placement is not None:
            job = resident_placement.prepare_job(job, placement)
        jobs.append((branch, job, state))
    sources = [Path(__file__).resolve(), Path(urban_gate1.__file__).resolve(),
               Path(urban_gate1.__file__).with_name("urban_gate1_sdk.py").resolve()]
    if wine:
        sources.append(Path(urban_wine.__file__).resolve())
    if versioned:
        sources.append(Path(versioned_native_inputs.__file__).resolve())
        if placement is not None:
            sources.extend((Path(resident_placement.__file__).resolve(), resident_placement.WORKER))
    contract = {"candidate_identity": identity, "model_sha256": model_hash, "model_release_sha256": sha(archive/"release.json"),
                "base_commit": repository_commit(root), "stage": "development_calibration", "split": "calibration",
                "sources": {path.relative_to(root).as_posix(): sha(path) for path in sources},
                "simulation_engine": scene["engine_version"], "simulation_threads": threads, "max_workers": max_workers,
                "issue_time_s": protocol["issue_s"], "stock_levels_people": stocks, "remaining_dwell_s": remaining,
                "feature_bounds": bounds, "formal_benchmark_allowed": False,
                "plans": {branch.relative_to(out).as_posix(): digest(job) for branch, job, _ in jobs}}
    if args.stage == "plan":
        return {**summary, "native_prefix_jobs_validated": len(jobs)} if versioned else summary
    with exclusive(out):
        driver_path = sources[0].relative_to(root).as_posix()
        if args.stage == "register":
            if manifest.exists():
                _registered_contract(manifest, contract, driver_path)
            else:
                freeze(manifest, contract)
            return summary
        require(manifest.is_file(), "Register this version of the development panel")
        contract = _registered_contract(manifest, contract, driver_path)
        if args.stage == "collect":
            issue = protocol["issue_s"]
            cameras = {sensor["id"] for sensor in scene["observations"]["public_sensors"]}
            if dispatch_config is not None:
                _collect_via_dispatch(out, jobs, contract, preset, dispatch_config, issue, cameras)
                return {**summary, "collected": len(jobs)}

            def run(item):
                branch, job, _ = item
                if not versioned or not (branch/"gate1_launch.json").is_file():
                    if wine:
                        worker = resident_placement.WORKER if placement else Path(urban_gate1.__file__).with_name("urban_gate1_sdk.py")
                        urban_wine.run_branch(branch, job, worker)
                    elif placement is not None:
                        resident_placement.run_prepared(branch, job)
                    else:
                        urban_gate1.run_trial(branch, job)
                receipt = verify_prefix(branch, job, issue, cameras)
                print(job["history_id"], job["pilot_id"], job["seed"], "released camera rows",
                      receipt["public_observation_rows"], file=sys.stderr, flush=True)

            if wine:
                chosen = args.workers or max_workers
                if chosen > urban_wine.DEFAULT_WINE_WORKERS:
                    urban_wine.run_pool(chosen, run, jobs, slot_limit=chosen)
                else:
                    urban_wine.run_pool(chosen, run, jobs)
            else:
                with ThreadPoolExecutor(max_workers=args.workers or max_workers) as pool:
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
