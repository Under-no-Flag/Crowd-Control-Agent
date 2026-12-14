"""Isolated Track B regime corner-probe runner, validator, and evaluator."""

from concurrent.futures import ThreadPoolExecutor
import copy
from itertools import combinations
from math import isfinite
from numbers import Real
from pathlib import Path
import re
import shutil
import sys
import threading
import time

from ..config.experiment import identifier
from ..evaluation import dual_track_bank as bank, urban_heldout_truth as scoring
from ..evaluation.open_scene_metric_replay import _spillback_thresholds
from ..evaluation.urban_oracle_v2 import build_facility_exceedance_summary, classify_panel_v2
from ..orchestration.dispatch.center import Center
from ..orchestration.dispatch.config import load_config as load_dispatch_config
from ..orchestration.native_capacity import MAX_WORKERS, THREADS
from ..provenance import digest, exclusive, freeze, read, sha, write
from ..simulation import resident_placement, urban_gate1
from . import calibration_v2_probe, native_dual_track_bank as nbank, urban_acceptance, urban_native_controls


BENCHMARK = "paper_b_track_b_regime_probe"
STAGES = ("plan", "run", "evaluate")
TRACK = "macro_prescreened_stress"
TARGET_REGIMES = ("0", "I", "II", "III", "IV-a", "IV-b")
LEGACY_TARGET_REGIMES = ("I", "III", "IV-a")
DEFAULT_DISPATCH_RESOURCES = {
    "threads": THREADS,
    "min_cpu_cores": 2,
    "memory_mb": 768,
    "disk_mb": 512,
    "timeout_s": 1800,
}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _number(value):
    return type(value) in (int, float) and isfinite(value)


def validate_preset(preset, *, adapter=None):
    required = {
        "id",
        "benchmark",
        "scene_config",
        "capacity_config",
        "protocol",
        "acceptance_preset",
        "native_archive",
        "candidates",
    }
    defaults = {
        "engine_sha256": None,
        "dispatch_resources": dict(DEFAULT_DISPATCH_RESOURCES),
        "initial_resident_method": resident_placement.METHOD,
        "formal_benchmark_allowed": False,
    }
    if adapter == "lkf_v3":
        required = (required - {"acceptance_preset", "native_archive"}) | {"layout_config"}
        defaults["initial_resident_method"] = "lkf_frontages"
    if adapter == "fzm_v3":
        required -= {"acceptance_preset", "native_archive"}
        defaults["initial_resident_method"] = "exterior_only"
    if not isinstance(preset, dict) or not required <= preset.keys() <= required | defaults.keys():
        raise ValueError("Missing or unknown Track B preset fields")
    p = {**defaults, **preset}
    identifier(p["id"])
    if p["benchmark"] != BENCHMARK or p["formal_benchmark_allowed"] is not False:
        raise ValueError("Invalid Track B benchmark or formal benchmark flag")
    for key in required - {"id", "benchmark", "candidates"}:
        if not isinstance(p[key], str) or not p[key].strip():
            raise ValueError(f"Invalid {key}")
    engine = p["engine_sha256"]
    if engine is not None and (not isinstance(engine, str) or re.fullmatch(r"[0-9a-f]{64}", engine) is None):
        raise ValueError("Invalid engine_sha256")
    resources = p["dispatch_resources"]
    if (
        not isinstance(resources, dict)
        or resources.keys() != DEFAULT_DISPATCH_RESOURCES.keys()
        or type(resources["threads"]) is not int
        or resources["threads"] != THREADS
        or type(resources["timeout_s"]) is not int
        or resources["timeout_s"] <= 0
        or any(
            type(resources[k]) not in (int, float) or not isfinite(resources[k]) or resources[k] < 1
            for k in ("min_cpu_cores", "memory_mb", "disk_mb")
        )
    ):
        raise ValueError("Invalid dispatch_resources")
    methods = ("lkf_frontages",) if adapter == "lkf_v3" else (resident_placement.METHOD, "native_default")
    if adapter == "fzm_v3":
        methods = ("exterior_only",)
    if p["initial_resident_method"] not in methods:
        raise ValueError("Unknown resident placement policy")
    candidates = p["candidates"]
    if not isinstance(candidates, list) or not candidates:
        raise ValueError("Expected nonempty candidates")
    candidate_ids = set()
    for candidate in candidates:
        if not isinstance(candidate, dict) or not {"id", "seed", "demand", "corner_states"} <= candidate.keys():
            raise ValueError("Missing candidate fields")
        name = identifier(candidate["id"])
        if name in candidate_ids:
            raise ValueError("Duplicate candidate id")
        candidate_ids.add(name)
        regimes = TARGET_REGIMES if adapter in ("lkf_v3", "fzm_v3") else LEGACY_TARGET_REGIMES
        if "target_regime" in candidate and candidate["target_regime"] not in regimes:
            raise ValueError(f"Unsupported target_regime: {candidate['target_regime']}")
        if type(candidate["seed"]) is not int or not 1 <= candidate["seed"] <= 2**31 - 1:
            raise ValueError("Invalid candidate seed")
        if not isinstance(candidate["demand"], dict):
            raise ValueError("Invalid candidate demand")
        corners = candidate["corner_states"]
        if not isinstance(corners, list) or not corners:
            raise ValueError("Expected nonempty corner_states")
        corner_ids = set()
        for corner in corners:
            if not isinstance(corner, dict) or not {"id", "state"} <= corner.keys():
                raise ValueError("Missing corner state fields")
            corner_id = identifier(corner["id"])
            if corner_id in corner_ids or not isinstance(corner["state"], dict):
                raise ValueError("Invalid or duplicate corner state")
            corner_ids.add(corner_id)
            if "extra_od_flows" in corner:
                if adapter == "lkf_v3":
                    raise ValueError("Register LKF demand in the declared phase curves")
                flows = corner["extra_od_flows"]
                if not isinstance(flows, list) or not all(
                    isinstance(item, dict)
                    and {"route", "origin", "destination", "rate_people_min"} <= item.keys()
                    and item["origin"] not in urban_gate1.ACTIVITY_NODES
                    and _number(item["rate_people_min"])
                    and item["rate_people_min"] >= 0
                    and (item.get("activity") is None or item["activity"] in urban_gate1.ACTIVITY_NODES)
                    for item in flows
                ):
                    raise ValueError(f"Invalid extra_od_flows in {name}/{corner_id}")
    return p


def validate_cli_args(args, out_root=None, *, worker_limit=MAX_WORKERS):
    workers = getattr(args, "workers", None)
    if (
        args.stage not in STAGES
        or not (workers is None or type(workers) is int and 1 <= workers <= worker_limit)
        or any(
            getattr(args, k, None) is not None
            for k in ("config", "initializer", "assessment", "policy", "bank_dir", "frozen_workspace")
        )
    ):
        limit = "two" if worker_limit == MAX_WORKERS else str(worker_limit)
        raise ValueError(f"Use Track B stages without overrides and at most {limit} workers")
    if getattr(args, "dispatch_config", None) is not None and args.stage != "run":
        raise ValueError("--dispatch-config applies only to the run stage")
    out = getattr(args, "out", None)
    if args.stage in ("run", "evaluate") and out is None:
        raise ValueError("Supply --out outside artifacts/")
    artifacts = (Path(args.workspace) / "artifacts").resolve()
    if any(target is not None and Path(target).resolve().is_relative_to(artifacts) for target in (out, out_root)):
        raise ValueError("Keep Track B outputs outside artifacts/")


def check_state_bounds(state, feature_bounds):
    if not isinstance(state, dict) or not isinstance(feature_bounds, dict) or state.keys() != feature_bounds.keys():
        raise ValueError("State dimensions must match feature_bounds")
    for key, value in state.items():
        try:
            lo, hi = feature_bounds[key]
            valid = (
                all(isinstance(v, Real) and not isinstance(v, bool) and isfinite(v) for v in (value, lo, hi))
                and lo <= hi
                and lo - 1e-9 <= value <= hi + 1e-9
            )
        except (TypeError, ValueError, OverflowError):
            valid = False
        if not valid:
            raise ValueError(f"State outside feature bounds: {key}")


def verify_sealed_record(path, expected_binding, expected_actions, *, wine=False):
    try:
        box = read(path)
        data = {k: v for k, v in box.items() if k != "content_sha256"}
        if box["content_sha256"] != digest(data) or data["binding"] != expected_binding:
            raise ValueError("Changed or misbound sealed record")
        quality = data["quality"]
        if not isinstance(quality, dict) or not quality or any(type(v) is not bool for v in quality.values()):
            raise ValueError("Invalid quality flags")
        actions = set(expected_actions)
        for key in ("scores", "receipts", "facility_summaries"):
            if not isinstance(data[key], dict) or set(data[key]) != actions:
                raise ValueError(f"Incomplete {key} action coverage")
        for rows in data["facility_summaries"].values():
            if not isinstance(rows, list) or not rows or len({(r["facility"], r["metric"]) for r in rows}) != len(rows):
                raise ValueError("Missing or duplicated facility evidence")
            build_facility_exceedance_summary(rows)
        for row in data["receipts"].values():
            native, process = row["receipt"], row["process"]
            wine_limit = process.get("host_slot_limit", 24) if wine else MAX_WORKERS
            if (
                native["success"] is not True
                or native["sqlite_quick_check"] != "ok"
                or type(native["simulation_threads"]) is not int
                or type(process["threads"]) is not int
                or native["simulation_threads"] != (1 if wine else THREADS)
                or process["threads"] != (1 if wine else THREADS)
                or native["max_mass_residual"] != 0
                or native["exit_errors"] != 0
                or process["exit_code"] != 0
                or not isinstance(process["other_console_pids_at_start"], list)
                or (wine and (type(wine_limit) is not int or not 1 <= wine_limit <= 48))
                or len(process["other_console_pids_at_start"]) >= wine_limit
                or (wine and (process["affinity"]["samples"] < 1 or
                    process["affinity"]["last_mask"] != [process["affinity"]["cpu"]]))
            ):
                raise ValueError("Invalid compact branch receipt")
    except (AttributeError, KeyError, TypeError, OverflowError) as exc:
        raise ValueError("Malformed sealed record") from exc
    return data


def build_plan_summary(preset):
    candidates = [
        {
            "id": c["id"],
            **({"target_regime": c["target_regime"]} if "target_regime" in c else {}),
            "seed": c["seed"],
            "worlds": len(c["corner_states"]),
            "branches": len(c["corner_states"]) * 6,
        }
        for c in preset["candidates"]
    ]
    worlds = sum(c["worlds"] for c in candidates)
    return {
        "preset_id": preset["id"],
        "benchmark": BENCHMARK,
        "track": TRACK,
        "included_in_main_denominator": False,
        "formal_benchmark_allowed": False,
        "candidates": candidates,
        "total_candidates": len(candidates),
        "total_worlds": worlds,
        "total_branches": worlds * 6,
        "threads_per_branch": THREADS,
        "max_workers": MAX_WORKERS,
    }


def _design(root, preset, *, out=None):
    requested = read(root / preset["scene_config"])
    if requested.get("adapter") == "fzm_v3":
        from .fuzimiao_track_b import design
        return design(root, out or root / "native_banks" / preset["id"], preset)
    if requested.get("adapter") == "lkf_v3":
        from .lkf_track_b import design
        from ..provenance.legacy_urban import bind_registered_lkf
        folder = out or root / "native_banks" / preset["id"]
        return bind_registered_lkf(design(root, folder, preset), folder, Path(__file__))
    parent = read(root / preset["acceptance_preset"])
    previous_scene, previous_protocol, _, _, identity = urban_acceptance.candidate(
        root, parent, root / parent["candidate_archive"]
    )
    scene, capacity, protocol = (
        read(root / preset[k]) for k in ("scene_config", "capacity_config", "protocol")
    )
    _require(
        protocol["schema"] == 2
        and scene["geometry_sha256"] == previous_scene["geometry_sha256"]
        and protocol["issue_s"] == previous_protocol["issue_s"]
        and capacity["scene_id"] == scene["id"],
        "Probe geometry, scene, or issue time mismatch",
    )
    _require(
        isinstance(scene["geometry_sha256"], str)
        and len(scene["geometry_sha256"]) == 64
        and all(c in "0123456789abcdef" for c in scene["geometry_sha256"]),
        "Invalid geometry digest",
    )
    if "geometry" in scene:
        _require(sha(root / scene["geometry"]) == scene["geometry_sha256"], "Changed v2 geometry")
    actions = [identifier(a["id"]) for a in scene["actions"]]
    _require(
        len(actions) == len(set(actions)) == 6
        and actions[0] == "u0"
        and all(_number(a["activation_hurdle"]) and a["activation_hurdle"] >= 0 for a in scene["actions"]),
        "Require six distinct actions with baseline first",
    )
    duration = scene["control_assumptions"]["control_duration_s"]
    _require(_number(duration) and duration > 0, "Invalid control duration")
    storage = capacity["queue_storage"]
    _require({"spillback_min_duration_s", "spillback_min_people"} <= storage.keys(), "Require v2 spillback thresholds")
    _spillback_thresholds(storage)

    archive = root / preset["native_archive"]
    controls = read(archive / "release.json")
    layout, model = controls["layout"], archive / "model/controls.mm"
    _require(
        sha(model) == read(model.parent / "build_files.json")[model.name]
        and controls["native_threads"] == THREADS
        and layout["id"] == capacity["control_layout_id"],
        "Changed native control model or layout",
    )
    scene = {**scene, "model": str(model), "model_sha256": sha(model), "simulation_threads": THREADS}
    placement = (
        resident_placement.policy(model)
        if preset["initial_resident_method"] == resident_placement.METHOD
        else None
    )
    settings = {
        **calibration_v2_probe._scoring_settings(root, preset, parent, scene, protocol, controls),
        "facility_exceedance_summary": True,
    }
    bounds = protocol["feature_bounds"]
    candidates = []
    for cand in preset["candidates"]:
        _require(
            {"network_variant", "preissue", "future_forecast"} <= cand["demand"].keys(),
            f"Candidate {cand['id']} demand missing required keys",
        )
        corners = []
        for corner in cand["corner_states"]:
            check_state_bounds(corner["state"], bounds)
            corners.append(
                {
                    "id": corner["id"],
                    "state": {k: float(v) for k, v in corner["state"].items()},
                    **({"extra_od_flows": copy.deepcopy(corner["extra_od_flows"])} if "extra_od_flows" in corner else {}),
                }
            )
        candidates.append(
            {
                "id": cand["id"],
                "target_regime": cand.get("target_regime"),
                "seed": cand["seed"],
                "history": {"id": cand["id"], "history_seed": cand["seed"], "demand": cand["demand"]},
                "corner_states": corners,
            }
        )
    package = Path(__file__).resolve().parents[1]
    sources = {k: sha(root / preset[k]) for k in ("scene_config", "capacity_config", "protocol", "acceptance_preset")}
    sources.update({"native_release": sha(archive / "release.json"), "native_model": sha(model), "preset": digest(preset)})
    from ..provenance.legacy_urban import legacy_sources
    sources.update(legacy_sources(package,
                   ("simulation", "analysis", "evaluation", "observations", "experiments", "orchestration")))
    return {
        "schema": 2,
        "benchmark": BENCHMARK,
        "track": TRACK,
        "included_in_main_denominator": False,
        "formal_benchmark_allowed": False,
        "preset": preset,
        "candidate_identity": identity,
        "candidates": candidates,
        "scene": scene,
        "capacity": capacity,
        "protocol": protocol,
        "layout": layout,
        "resident_placement": placement,
        "scoring": settings,
        "sources": sources,
    }


def _score_path(out, cand_id, member):
    return out / "scores" / cand_id / "o0" / f"w{member}.json"


def _corner_world_payload(corner):
    """Build world state payload combining continuous features and optional OD extensions."""
    payload = dict(corner["state"])
    if "extra_od_flows" in corner:
        payload["extra_od_flows"] = corner["extra_od_flows"]
    return payload


def _binding(probe_digest, cand, member, corner):
    world_key = (
        {"state": corner["state"], "extra_od_flows": corner["extra_od_flows"]}
        if "extra_od_flows" in corner
        else corner["state"]
    )
    return {
        "probe_sha256": probe_digest,
        "candidate_id": cand["id"],
        "order": 0,
        "member": member,
        "seed": cand["seed"],
        "corner_id": corner["id"],
        "world_sha256": digest(world_key),
    }


def _collect_world_local(root, out, design, cand, member, workers, probe_digest):
    corner = cand["corner_states"][member]
    path = _score_path(out, cand["id"], member)
    binding = _binding(probe_digest, cand, member, corner)
    scene, protocol, layout = design["scene"], design["protocol"], design["layout"]
    actions = [a["id"] for a in scene["actions"]]
    folder = out / "temporary_native" / cand["id"] / "o0" / f"w{member}"
    marker = folder / "owner.json"
    if not path.exists():
        _require(not folder.exists() or marker.is_file() and read(marker) == binding, "Unowned native work folder")
        freeze(marker, binding)
        history, seed = cand["history"], cand["seed"]
        placement = design["resident_placement"]
        state_payload = _corner_world_payload(corner)

        def run(action):
            branch = folder / "native" / cand["id"] / str(seed) / action["id"]
            job = urban_native_controls.branch_job(
                root,
                branch,
                scene,
                protocol,
                history,
                {"id": f"w{member}", **state_payload},
                seed,
                layout,
                action,
            )
            _require(
                job["simulation_threads"] == THREADS
                and job["control_duration_s"] == scene["control_assumptions"]["control_duration_s"],
                "Native job changed threads or duration",
            )
            if placement is not None:
                job = resident_placement.prepare_job(job, placement)
            return action["id"], nbank._run_branch(branch, job, placement)

        with ThreadPoolExecutor(max_workers=workers) as executor:
            receipts = dict(executor.map(run, scene["actions"]))
        inputs = (
            scene,
            protocol,
            None,
            layout,
            design["capacity"],
            {cand["id"]: {"state": state_payload}},
            {"scoring": design["scoring"]},
        )
        nbank._score_and_seal_world(
            path,
            binding,
            folder,
            inputs,
            history,
            seed,
            actions,
            receipts,
            placement,
            design["sources"],
        )
    data = verify_sealed_record(path, binding, actions)
    if protocol.get("retain_transient_native") is False and folder.exists():
        target = folder.resolve()
        _require(
            target == (out / "temporary_native" / cand["id"] / "o0" / f"w{member}").resolve()
            and not folder.is_symlink()
            and not folder.is_junction()
            and marker.is_file()
            and read(marker) == binding,
            "Unsafe native cleanup target",
        )
        if not any(target.rglob("interrupted_*")):
            shutil.rmtree(target)
    return data


def _collect_local(root, out, design, workers, probe_digest):
    count = 0
    for cand in design["candidates"]:
        for member in range(len(cand["corner_states"])):
            _collect_world_local(root, out, design, cand, member, workers, probe_digest)
            count += 1
    return count


def _collect_via_dispatch(
    root,
    out,
    design,
    dispatch_config_path,
    probe_digest,
    *,
    local_workers=None,
    center=None,
    sleep_fn=time.sleep,
):
    hybrid_local = int(local_workers) if local_workers is not None else 0
    if hybrid_local:
        _require(1 <= hybrid_local <= MAX_WORKERS, "local_workers must be between 1 and MAX_WORKERS")
    cfg = copy.deepcopy(load_dispatch_config(dispatch_config_path) if center is None else center.config)
    if center is None:
        if hybrid_local:
            for node in cfg["nodes"]:
                if node.get("transport") == "local":
                    node["enabled"] = False
        center = Center(cfg)
    by_rg = {}
    for node in center.nodes.values():
        if node.get("enabled") and not (hybrid_local and node.get("transport") == "local"):
            by_rg.setdefault(node["runtime_group"], []).append(node["id"])
    _require(bool(by_rg) or hybrid_local > 0, "Dispatch config has no enabled nodes")
    engine_sha = design["preset"].get("engine_sha256")
    if engine_sha is None:
        local_engine = next(
            (
                Path(n["engine"])
                for n in center.nodes.values()
                if n.get("transport") == "local" and Path(n["engine"]).is_file()
            ),
            None,
        )
        _require(local_engine is not None, "Set preset.engine_sha256 or configure a local node engine")
        engine_sha = sha(local_engine)

    scene, protocol, layout = design["scene"], design["protocol"], design["layout"]
    actions = [a["id"] for a in scene["actions"]]
    placement = design["resident_placement"]
    worker = (
        resident_placement.WORKER
        if placement is not None
        else Path(urban_gate1.__file__).with_name("urban_gate1_sdk.py")
    )
    sim_dir = Path(urban_gate1.__file__).resolve().parent
    helper_files = [
        sim_dir / name
        for name in (
            "urban_gate1_sdk.py",
            "urban_gate2_native.py",
            "urban_gate2_diversion.py",
            "urban_gate2_fifo.py",
            "resident_placement_sdk.py",
        )
        if (sim_dir / name).is_file()
    ]
    resources = design["preset"]["dispatch_resources"]
    cand_by_id = {c["id"]: c for c in design["candidates"]}

    state_path = out / "dispatch_state.json"
    saved = (
        read(state_path)
        if state_path.is_file()
        else {"probe_sha256": probe_digest, "active": {}, "failed": []}
    )
    _require(saved["probe_sha256"] == probe_digest, "Dispatch state belongs to a different probe plan")
    active = dict(saved["active"])

    all_groups = [
        (cand["id"], member)
        for cand in design["candidates"]
        for member in range(len(cand["corner_states"]))
    ]
    total_worlds = len(all_groups)
    already_scored = sum(1 for cid, m in all_groups if _score_path(out, cid, m).is_file())
    pending = [
        g
        for g in all_groups
        if not _score_path(out, g[0], g[1]).is_file() and f"{g[0]}-o0-w{g[1]:03d}" not in active
    ]
    scored_count = already_scored
    started_at = time.monotonic()
    spec_root = out / "dispatch_specs"
    model_path = (root / scene["model"]).resolve()
    geom_path = (root / scene["geometry"]).resolve()
    work_lock = threading.Lock()
    stop_event = threading.Event()
    local_in_flight = [None]
    local_error = [None]

    def save_state_locked():
        write(
            state_path,
            {
                "probe_sha256": probe_digest,
                "active": active,
                "local_in_flight": local_in_flight[0],
                "failed": saved["failed"],
                "scored": scored_count,
                "total": total_worlds,
            },
        )

    def log_progress_locked(tag, key, extra):
        elapsed_h = max(1e-6, (time.monotonic() - started_at) / 3600.0)
        done_now = scored_count - already_scored
        rate_w = done_now / elapsed_h if done_now else 0.0
        eta_h = (total_worlds - scored_count) / rate_w if rate_w > 0 else float("inf")
        print(
            f"[{tag}] scored {scored_count}/{total_worlds} worlds "
            f"({scored_count * len(actions)}/{total_worlds * len(actions)} branches) "
            f"| {key} {extra} | {rate_w * len(actions):.1f} br/h | ETA {eta_h:.2f}h",
            file=sys.stderr,
            flush=True,
        )

    def _local_loop():
        nonlocal scored_count
        try:
            while not stop_event.is_set():
                with work_lock:
                    if not pending:
                        local_in_flight[0] = None
                        save_state_locked()
                        return
                    cid, member = pending.pop(0)
                    key = f"{cid}-o0-w{member:03d}"
                    local_in_flight[0] = key
                    save_state_locked()
                _collect_world_local(root, out, design, cand_by_id[cid], member, hybrid_local, probe_digest)
                with work_lock:
                    local_in_flight[0] = None
                    scored_count += 1
                    save_state_locked()
                    log_progress_locked(f"local-{hybrid_local}w", key, "on local-windows (native)")
        except Exception as exc:
            local_error[0] = exc
            stop_event.set()

    local_thread = None
    if hybrid_local > 0:
        local_thread = threading.Thread(target=_local_loop, name="probe-local-native-worker", daemon=True)
        local_thread.start()

    try:
        while True:
            if local_error[0] is not None:
                raise local_error[0]
            with work_lock:
                has_pending = bool(pending)
                has_active = bool(active)
                local_busy = local_thread is not None and local_thread.is_alive()
            if not has_pending and not has_active and not local_busy:
                break

            if by_rg:
                with work_lock:
                    active_by_rg = {
                        rg: sum(1 for item in active.values() if item["runtime_group"] == rg)
                        for rg in by_rg
                    }
                for rg, nodes in by_rg.items():
                    target_window = len(nodes)
                    while active_by_rg[rg] < target_window:
                        with work_lock:
                            if not pending:
                                break
                            cid, member = pending.pop() if hybrid_local else pending.pop(0)
                        key = f"{cid}-o0-w{member:03d}"
                        cand = cand_by_id[cid]
                        corner = cand["corner_states"][member]
                        seed = cand["seed"]
                        state_payload = _corner_world_payload(corner)
                        cohort_id = f"{design['preset']['id']}-{key}"
                        spec_dir = spec_root / key
                        spec_dir.mkdir(parents=True, exist_ok=True)
                        task_ids = {}
                        for action in scene["actions"]:
                            arm = action["id"]
                            job_dir = spec_dir / arm
                            job = urban_native_controls.branch_job(
                                root,
                                job_dir,
                                scene,
                                protocol,
                                cand["history"],
                                {"id": f"w{member}", **state_payload},
                                seed,
                                layout,
                                action,
                            )
                            _require(
                                job["simulation_threads"] == THREADS
                                and job["control_duration_s"] == scene["control_assumptions"]["control_duration_s"],
                                "Native job changed threads or duration",
                            )
                            if placement is not None:
                                job = resident_placement.prepare_job(job, placement)
                            job_file = spec_dir / f"job_{arm}.json"
                            write(job_file, job)
                            bundle_files = [
                                {"source": str(model_path), "target": "model/controls.mm"},
                                {"source": str(geom_path), "target": "model/geometry.json"},
                                *[{"source": str(p), "target": "code/" + p.name} for p in helper_files],
                            ]
                            task_spec = {
                                "version": 1,
                                "label": f"{cohort_id}-{arm}",
                                "cohort": cohort_id,
                                "runtime_group": rg,
                                "resources": resources,
                                "job_file": str(job_file),
                                "worker": str(worker.resolve()),
                                "files": bundle_files,
                                "input_paths": {
                                    "/model": "model/controls.mm",
                                    "/geometry": "model/geometry.json",
                                    "/source_dir": "code",
                                },
                                "output_paths": {"/folder": "."},
                                "thread_pointer": "/simulation_threads",
                                "environment_key": "CROWD_CONTROL_URBAN_GATE1",
                                "bootstrap_project": "model/controls.mm",
                                "engine_sha256": engine_sha,
                                "required_outputs": nbank.DISPATCH_REQUIRED_OUTPUTS,
                                "receipt": {"path": "gate1_receipt.json", "success_pointer": "/success", "expected": True},
                            }
                            spec_file = spec_dir / f"task_{arm}.json"
                            write(spec_file, task_spec)
                            rec = center.submit(spec_file)
                            task_ids[arm] = rec["task_id"]
                        with work_lock:
                            active[key] = {
                                "candidate_id": cid,
                                "member": member,
                                "runtime_group": rg,
                                "cohort": cohort_id,
                                "task_ids": task_ids,
                            }
                            active_by_rg[rg] += 1
                            save_state_locked()

            if active:
                center.tick()

            progressed = False
            for key in list(active):
                item = active[key]
                records = {arm: read(center.root / "tasks" / (tid + ".json")) for arm, tid in item["task_ids"].items()}
                bad = {arm: r for arm, r in records.items() if r["state"] in ("FAILED", "CANCELLED")}
                if bad:
                    retries = item.setdefault("retries", {})
                    unrecoverable = {}
                    for arm, rec in bad.items():
                        err = rec.get("error") or rec["state"]
                        attempt = retries.get(arm, 0) + 1
                        if err in nbank.TRANSIENT_DISPATCH_ERRORS and attempt <= nbank.MAX_TRANSIENT_DISPATCH_RETRIES:
                            spec_file = spec_root / key / f"task_{arm}.json"
                            if spec_file.is_file():
                                spec = read(spec_file)
                                spec["label"] = f"{item['cohort']}-{arm}-r{attempt}"
                                retry_spec = spec_root / key / f"task_{arm}_r{attempt}.json"
                                write(retry_spec, spec)
                                new_rec = center.submit(retry_spec)
                                nbank._purge_dispatch_artifacts(center, [item["task_ids"][arm]])
                                item["task_ids"][arm] = new_rec["task_id"]
                                retries[arm] = attempt
                                progressed = True
                                print(
                                    f"[dispatch] retrying {key}/{arm} (attempt {attempt}/{nbank.MAX_TRANSIENT_DISPATCH_RETRIES}) "
                                    f"after transient error: {err}",
                                    file=sys.stderr,
                                    flush=True,
                                )
                                continue
                        unrecoverable[arm] = err
                    if unrecoverable:
                        with work_lock:
                            saved["failed"].append({"cohort": key, "errors": unrecoverable})
                            save_state_locked()
                        raise RuntimeError(f"Dispatched cohort {key} failed: {unrecoverable}")
                    with work_lock:
                        save_state_locked()
                    continue

                if all(r["state"] == "SUCCEEDED" and r.get("acknowledged") for r in records.values()):
                    nodes_used = {r["node"] for r in records.values()}
                    rgs_used = {r["task"]["runtime_group"] for r in records.values()}
                    _require(
                        len(nodes_used) == 1 and len(rgs_used) == 1,
                        f"Paired cohort {key} split across nodes or runtime groups: {nodes_used} / {rgs_used}",
                    )
                    node_id, rg_used = next(iter(nodes_used)), next(iter(rgs_used))
                    cid, member = item["candidate_id"], item["member"]
                    cand = cand_by_id[cid]
                    corner = cand["corner_states"][member]
                    binding = _binding(probe_digest, cand, member, corner)
                    seed = cand["seed"]
                    folder = out / "temporary_native" / cid / "o0" / f"w{member}"
                    if folder.exists():
                        shutil.rmtree(folder)
                    freeze(folder / "owner.json", binding)
                    receipts = {}
                    spec_dir = spec_root / key
                    for action in scene["actions"]:
                        arm = action["id"]
                        branch = folder / "native" / cid / str(seed) / arm
                        job = read(spec_dir / f"job_{arm}.json")
                        job["folder"] = str(branch)
                        receipts[arm] = nbank._materialize_dispatched_branch(
                            branch,
                            job,
                            records[arm]["collection"]["output"],
                            records[arm],
                            placement,
                        )
                    inputs = (
                        scene,
                        protocol,
                        None,
                        layout,
                        design["capacity"],
                        {cid: {"state": _corner_world_payload(corner)}},
                        {"scoring": design["scoring"]},
                    )
                    path = _score_path(out, cid, member)
                    nbank._score_and_seal_world(
                        path,
                        binding,
                        folder,
                        inputs,
                        cand["history"],
                        seed,
                        actions,
                        receipts,
                        placement,
                        design["sources"],
                        dispatch_provenance={"node": node_id, "runtime_group": rg_used, "task_ids": item["task_ids"]},
                    )
                    verify_sealed_record(path, binding, actions)
                    if folder.exists():
                        shutil.rmtree(folder)
                    if spec_dir.exists():
                        shutil.rmtree(spec_dir)
                    nbank._purge_dispatch_artifacts(center, list(item["task_ids"].values()))
                    with work_lock:
                        del active[key]
                        scored_count += 1
                        progressed = True
                        save_state_locked()
                        log_progress_locked("dispatch", key, f"on {node_id} ({rg_used})")

            with work_lock:
                still_working = bool(pending) or bool(active) or (local_thread is not None and local_thread.is_alive())
            if still_working and not progressed:
                sleep_fn(min(float(cfg.get("poll_seconds", 10)), 10.0))
    finally:
        stop_event.set()
        if local_thread is not None:
            local_thread.join(timeout=30)
    if local_error[0] is not None:
        raise local_error[0]
    return scored_count


def _evaluate(out, design, probe_digest):
    actions = [a["id"] for a in design["scene"]["actions"]]
    hurdles = {a["id"]: a["activation_hurdle"] for a in design["scene"]["actions"]}
    tau_cond = design["protocol"]["tau_cond"]
    base, interventions = actions[0], actions[1:]

    candidate_reports = []
    for cand in design["candidates"]:
        corners = cand["corner_states"]
        panel = {}
        corner_details = []
        eligible_by_world = {}
        facility_exceedances_by_arm = {}
        max_metric_ratios = {}

        for member, corner in enumerate(corners):
            path = _score_path(out, cand["id"], member)
            _require(path.is_file(), f"Missing sealed probe score: {path}")
            binding = _binding(probe_digest, cand, member, corner)
            data = verify_sealed_record(path, binding, actions, wine=design.get("wine", False))
            scores = data["scores"]
            panel[member] = scores

            u0_safe = scores[base]["margin"] <= 0
            u0_j = scores[base]["J"]
            elig_set = {
                arm
                for arm in interventions
                if scores[arm]["margin"] <= 0
                and scores[arm]["effective"] is True
                and (not u0_safe or u0_j - scores[arm]["J"] > hurdles[arm])
            }
            eligible_by_world[member] = elig_set

            for arm in actions:
                for row in data["facility_summaries"][arm]:
                    fkey = f"{row['facility']}::{row['metric']}"
                    if row["exceedance"]:
                        arm_counts = facility_exceedances_by_arm.setdefault(fkey, dict.fromkeys(actions, 0))
                        arm_counts[arm] += 1
                    if row["metric"] != "low_speed_m_s" and row["threshold"] > 0:
                        ratio = float(row["value"]) / float(row["threshold"])
                        entry = max_metric_ratios.setdefault(
                            fkey,
                            {"overall_max_ratio": 0.0, "by_arm": dict.fromkeys(actions, 0.0)},
                        )
                        if ratio > entry["overall_max_ratio"]:
                            entry["overall_max_ratio"] = ratio
                        if ratio > entry["by_arm"][arm]:
                            entry["by_arm"][arm] = ratio

            corner_details.append(
                {
                    "member": member,
                    "corner_id": corner["id"],
                    "state": corner["state"],
                    "dispatch_node": (data.get("dispatch_provenance") or {}).get("node", "local-windows"),
                    "eligible_interventions": sorted(elig_set),
                    "actions": {
                        arm: {
                            "safe": scores[arm]["margin"] <= 0,
                            "margin": scores[arm]["margin"],
                            "J": scores[arm]["J"],
                            "dJ": scores[arm]["J"] - u0_j,
                            "effective": scores[arm]["effective"],
                        }
                        for arm in actions
                    },
                }
            )

        cls = classify_panel_v2(
            panel,
            actions,
            hurdles,
            centre=0,
            verification={},
            tau_cond=tau_cond,
            expected_worlds=len(corners),
        )
        pairwise_reversals = []
        for a, b in combinations(interventions, 2):
            diffs = [
                (m, panel[m][a]["J"] - panel[m][b]["J"])
                for m in range(len(corners))
                if a in eligible_by_world[m] and b in eligible_by_world[m]
            ]
            if diffs:
                min_m, min_d = min(diffs, key=lambda x: x[1])
                max_m, max_d = max(diffs, key=lambda x: x[1])
                if min_d < 0 < max_d:
                    pairwise_reversals.append(
                        {
                            "pair": [a, b],
                            "co_eligible_worlds": len(diffs),
                            "a_better_world": corners[min_m]["id"],
                            "b_better_world": corners[max_m]["id"],
                            "min_J_a_minus_b": min_d,
                            "max_J_a_minus_b": max_d,
                        }
                    )

        u0_safe_count = sum(1 for m in range(len(corners)) if panel[m][base]["margin"] <= 0)
        all_unsafe_count = sum(
            1 for m in range(len(corners)) if all(panel[m][arm]["margin"] > 0 for arm in actions)
        )
        per_action_safe = {
            arm: sum(1 for m in range(len(corners)) if panel[m][arm]["margin"] <= 0)
            for arm in actions
        }
        per_action_eligible = {
            arm: sum(1 for m in range(len(corners)) if arm in eligible_by_world[m])
            for arm in interventions
        }

        candidate_reports.append(
            {
                "id": cand["id"],
                "target_regime": cand["target_regime"],
                "observed_regime": cls["regime"],
                "classification": cls,
                "corners": len(corners),
                "u0_safe_count": u0_safe_count,
                "all_unsafe_count": all_unsafe_count,
                "per_action_safe_count": per_action_safe,
                "per_action_eligible_count": per_action_eligible,
                "pairwise_cost_reversals": pairwise_reversals,
                "facility_exceedances_by_arm": facility_exceedances_by_arm,
                "max_metric_ratios": max_metric_ratios,
                "corner_details": corner_details,
            }
        )

    return {
        "preset_id": design["preset"]["id"],
        "benchmark": BENCHMARK,
        "track": TRACK,
        "included_in_main_denominator": False,
        "formal_benchmark_allowed": False,
        "probe_sha256": probe_digest,
        "candidates": candidate_reports,
    }


def command(args, preset):
    if preset.get("adapter") == "bund_v2041":
        from .waterfront.runner import command as waterfront_command
        return waterfront_command(args, preset)
    root = args.workspace.resolve()
    scene_path = preset.get("scene_config") if isinstance(preset, dict) else None
    adapter = (read(root / scene_path).get("adapter") if isinstance(scene_path, str)
               and (root / scene_path).is_file() else None)
    limit = 48 if adapter in ("fzm_v3", "lkf_v3") and sys.platform == "linux" else MAX_WORKERS
    validate_cli_args(args, worker_limit=limit)
    if adapter not in (None, "lkf_v3", "fzm_v3"):
        raise ValueError(f"Unknown Track B scene adapter: {adapter}")
    preset = validate_preset(preset, adapter=adapter)
    summary = build_plan_summary(preset)
    if adapter == "fzm_v3":
        from .fuzimiao_track_b import command as fzm_command
        out = ((args.out or root/"native_banks").resolve() / preset["id"]).resolve()
        validate_cli_args(args, out_root=out, worker_limit=limit)
        return fzm_command(args, root, out, preset, summary)
    if adapter == "lkf_v3":
        from .lkf_track_b import command as lkf_command
        out = ((args.out or root/"native_banks").resolve() / preset["id"]).resolve()
        validate_cli_args(args, out_root=out, worker_limit=limit)
        return lkf_command(args, root, out, preset, summary)
    if args.stage == "plan":
        return summary
    out = (args.out.resolve() / preset["id"]).resolve()
    validate_cli_args(args, out_root=out)
    design = _design(root, preset)
    plan_payload = {k: v for k, v in design.items() if k != "sources"}
    probe_digest = digest(plan_payload)
    plan_path = out / "probe_plan.json"
    with exclusive(out):
        if args.stage == "run":
            if plan_path.exists():
                _require(digest(read(plan_path)) == probe_digest, "Changed Track B probe plan")
            else:
                freeze(plan_path, plan_payload)
            dispatch_cfg = getattr(args, "dispatch_config", None)
            if dispatch_cfg is not None:
                count = _collect_via_dispatch(
                    root,
                    out,
                    design,
                    dispatch_cfg,
                    probe_digest,
                    local_workers=args.workers,
                )
            else:
                count = _collect_local(root, out, design, args.workers or MAX_WORKERS, probe_digest)
            return {
                **summary,
                "probe_sha256": probe_digest,
                "scored_world_groups": count,
                "sealed_native_branches": count * len(design["scene"]["actions"]),
            }
        _require(plan_path.is_file() and digest(read(plan_path)) == probe_digest, "Missing or changed probe_plan.json")
        report = _evaluate(out, design, probe_digest)
        freeze(out / "probe_evaluation.json", report)
        return report
