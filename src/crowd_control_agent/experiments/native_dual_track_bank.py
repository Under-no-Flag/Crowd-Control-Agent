"""Native v2 bank: prospective enrollment, paired execution and independent labels."""
from concurrent.futures import ThreadPoolExecutor
import copy
from math import isfinite
from pathlib import Path
from random import Random
from statistics import mean
import re
import shutil
import sys
import threading
import time

from ..config.experiment import identifier
from ..evaluation import dual_track_bank as bank
from ..evaluation import urban_prefix_calibration as calibration, urban_heldout_truth as scoring
from ..evaluation.open_scene_metric_replay import _spillback_thresholds
from ..evaluation.urban_oracle_v2 import classify_history_v2, build_facility_exceedance_summary
from ..observations.urban_compatibility import compatible_pool
from ..orchestration.dispatch.center import Center
from ..orchestration.dispatch.config import load_config as load_dispatch_config
from ..orchestration import urban_wine
from ..orchestration.native_capacity import MAX_WORKERS, THREADS
from ..provenance import digest, exclusive, freeze, read, sha, write
from ..simulation import resident_placement, urban_gate1
from . import urban_acceptance, urban_native_controls, calibration_v2_probe, versioned_native_inputs
from .urban_bank import require

BENCHMARK = "paper_b_native_dual_track_bank_v2"
STAGES = ("plan", "register", "run", "evaluate", "verify")
TRACK_A, TRACK_B = bank.TRACKS
REQUIRED = {"id", "benchmark", "scene_config", "capacity_config", "protocol",
            "acceptance_preset", "native_archive", "prefix_archive",
            "identifiability_thresholds", "action_band_thresholds"}
DEFAULT_DISPATCH_RESOURCES = {"threads": THREADS, "min_cpu_cores": 2, "memory_mb": 768, "disk_mb": 512, "timeout_s": 1800}
DEFAULTS = {"disc_shrinkage": 0.0, "feature_scales_rule": {},
            "active_splits": list(bank.SPLITS), "active_tracks": [TRACK_A],
            "certification_orders": 5, "pool_size_override": None, "engine_sha256": None,
            "dispatch_resources": dict(DEFAULT_DISPATCH_RESOURCES),
            "initial_resident_method": resident_placement.METHOD,
            "formal_benchmark_allowed": False}
OPTIONAL = {"histories_file", "active_histories"}
QUALITY = (*bank.QUALITY, "safety_complete", "cost_complete", "actuation_audited")
DISPATCH_REQUIRED_OUTPUTS = ["people.mmdb", "ledger.csv", "events.csv",
                             "trajectories.csv.gz", "observations.json", "gate1_receipt.json", "UrbanODLog.txt"]
TRANSIENT_DISPATCH_ERRORS = frozenset({
    "CPU busy",
    "Host MassMotion processes occupy capacity",
    "Host MassMotion slots occupied",
    "available RAM insufficient",
    "free disk insufficient",
    "Disk reserve breached",
    "RAM reserve breached",
    "Task timeout exceeded",
})
MAX_TRANSIENT_DISPATCH_RETRIES = 5


def _number(value):
    return type(value) in (int, float) and isfinite(value)


def validate_preset(preset):
    require(isinstance(preset, dict) and REQUIRED <= preset.keys() <= REQUIRED | DEFAULTS.keys() | OPTIONAL,
            "Missing or unknown native bank preset fields")
    p = {**DEFAULTS, **preset}
    identifier(p["id"])
    require(p["benchmark"] == BENCHMARK, "Incorrect native bank benchmark")
    for k in ("scene_config", "capacity_config", "protocol", "acceptance_preset", "native_archive", "prefix_archive"):
        require(isinstance(p[k], str) and bool(p[k].strip()), f"Invalid {k}")
    source = p.get("histories_file")
    require(source is None or isinstance(source, str) and bool(source.strip()), "Invalid histories_file")
    active = p.get("active_histories")
    require(active is None or isinstance(active, list) and bool(active)
            and all(isinstance(x, str) and identifier(x) == x for x in active)
            and len(active) == len(set(active)), "Invalid active_histories")
    # Absent optional fields must not change the legacy effective preset digest.
    p = {k: v for k, v in p.items() if k not in OPTIONAL or v is not None}
    require(_number(p["disc_shrinkage"]) and 0 <= p["disc_shrinkage"] <= 1,
            "disc_shrinkage must be in [0, 1]")
    for k, allowed in (("active_splits", bank.SPLITS), ("active_tracks", bank.TRACKS)):
        v = p[k]
        require(isinstance(v, list) and bool(v) and all(x in allowed for x in v)
                and len(v) == len(set(v)), f"Invalid {k}")
    require(type(p["certification_orders"]) is int and 1 <= p["certification_orders"] <= 5,
            "certification_orders must be 1..5")
    require(p["pool_size_override"] is None or (type(p["pool_size_override"]) is int and p["pool_size_override"] > 0),
            "pool_size_override must be None or a positive integer")
    require(p["engine_sha256"] is None or (isinstance(p["engine_sha256"], str)
            and re.fullmatch(r"[0-9a-f]{64}", p["engine_sha256"]) is not None),
            "engine_sha256 must be None or a 64-char hex digest")
    res = p["dispatch_resources"]
    require(isinstance(res, dict) and set(res) == set(DEFAULT_DISPATCH_RESOURCES)
            and type(res["threads"]) is int and res["threads"] == THREADS
            and type(res["timeout_s"]) is int and res["timeout_s"] > 0
            and all(_number(res[k]) and res[k] >= 1 for k in ("min_cpu_cores", "memory_mb", "disk_mb")),
            "Invalid dispatch_resources")
    require(p["initial_resident_method"] in (resident_placement.METHOD, "native_default"),
            "Unknown resident placement policy")
    require(type(p["formal_benchmark_allowed"]) is bool and
            all(isinstance(p[k], dict) for k in ("feature_scales_rule", "identifiability_thresholds", "action_band_thresholds")),
            "Invalid native bank settings")
    require(set(p["identifiability_thresholds"]) <= {"min_rank", "max_zero_dims", "max_disc_share", "rtol"}
            and set(p["action_band_thresholds"]) <= {"min_safe_rate"}, "Unknown audit threshold")
    require(all(type(v) is int and v >= 0 if k in ("min_rank", "max_zero_dims")
                else _number(v) and 0 <= v <= 1
                for k, v in {**p["identifiability_thresholds"], **p["action_band_thresholds"]}.items()),
            "Invalid audit threshold values")
    return p


def enroll_native_dual_track(splits, protocol, active_splits=bank.SPLITS, active_tracks=(TRACK_A,)):
    """Enroll every selected history using only issue-time forecasts."""
    strata = protocol["load_strata"]
    require(isinstance(strata, list) and bool(strata), "Require physical load strata")
    names = set()
    for s in strata:
        require(set(s) == {"name", "feature", "min_inclusive", "max_exclusive"}, "Invalid stratum fields")
        name = identifier(s["name"])
        identifier(s["feature"])
        lo, hi = s["min_inclusive"], s["max_exclusive"]
        require(name not in names and (lo is None or _number(lo)) and (hi is None or _number(hi))
                and (lo is None or hi is None or lo < hi), "Invalid stratum bounds")
        names.add(name)
    streams = protocol["random_streams"]
    require(set(streams) == set(bank.STREAMS) and all(type(n) is int and n > 0 for n in streams.values()),
            "Invalid random streams")
    require(isinstance(protocol["draw_namespace"], str) and bool(protocol["draw_namespace"]), "Invalid draw namespace")
    require(all(s in splits for s in bank.SPLITS), "Missing calibration or validation split")
    seen, families, prefixes, used = set(), {}, {}, set()
    rows = []
    for split in bank.SPLITS:
        for h in sorted(splits[split], key=lambda r: r["id"]):
            name = identifier(h["id"])
            prefix = digest(h["demand"]["preissue"])
            family = h.get("family", prefix)
            require(isinstance(family, str) and bool(family) and h["split"] == split and name not in seen,
                    "Invalid or duplicated split history")
            require(families.setdefault(family, split) == split and prefixes.setdefault(prefix, split) == split,
                    "History family or preissue fingerprint crosses splits")
            seen.add(name)
            if split not in active_splits or TRACK_A not in active_tracks:
                continue
            forecast = h["demand"]["future_forecast"]
            matched = []
            for s in strata:
                point = forecast[s["feature"]]["point"]
                lo, hi = s["min_inclusive"], s["max_exclusive"]
                require(_number(point), "Nonfinite issue-time forecast point")
                if (lo is None or point >= lo) and (hi is None or point < hi):
                    matched.append(s["name"])
            require(len(matched) == 1, f"History {name} must belong to exactly one physical load stratum")
            # Native random seeds must be positive signed 32-bit integers.
            seeds = {role: [1 + int(digest({"namespace": protocol["draw_namespace"], "track": TRACK_A,
                     "split": split, "record": name, "role": role, "index": i})[:15], 16) % (2**31-1)
                     for i in range(streams[role])] for role in bank.STREAMS}
            flat = [s for values in seeds.values() for s in values]
            require(len(set(flat)) == len(flat) and used.isdisjoint(flat), "Random stream overlap")
            used.update(flat)
            rows.append({"id": name, "split": split, "family": family, "preissue_fingerprint": prefix,
                         "track": TRACK_A, "source_stratum": matched[0], "streams": seeds})
    stress = protocol["track_b"]
    targets = stress["targets"]
    require(isinstance(targets, list) and all(isinstance(t, str) and t for t in targets)
            and len(set(targets)) == len(targets) and stress["included_in_main_denominator"] is False,
            "Invalid Track B targets")
    quotas = stress.get("target_quotas", {})
    require(isinstance(quotas, dict) and set(quotas) <= set(targets)
            and all(type(n) is int and n >= 0 for n in quotas.values()), "Invalid Track B quotas")
    return {"track_a": rows, "track_b": {"track": TRACK_B, "active": TRACK_B in active_tracks,
            "included_in_main_denominator": False, "targets": targets, "target_quotas": quotas}}


def _scales(forecast, rules, bounds):
    result = {}
    for name, rule in rules.items():
        require(name in bounds, "Unknown scaled feature")
        if rule == "sum_south_lateral_point":
            field = "south_lateral_people_min"  # compatibility name for this registered rule
        else:
            require(isinstance(rule, dict) and set(rule) == {"sum_forecast_points"}
                    and isinstance(rule["sum_forecast_points"], str), "Unknown feature scale rule")
            field = rule["sum_forecast_points"]
        points = [row["point"] for row in forecast[field].values()]
        require(bool(points) and all(_number(p) and p >= 0 for p in points) and sum(points) > 0,
                "Invalid forecast scale")
        result[name] = sum(points)
    return result


def _design(root, preset, *, out=None, planning=False):
    threads = 1 if sys.platform == "linux" else THREADS
    parent = read(root/preset["acceptance_preset"])
    versioned = bool(preset.get("histories_file"))
    scene, capacity, protocol = (read(root/preset[k]) for k in ("scene_config", "capacity_config", "protocol"))
    if versioned:
        previous_scene, previous_protocol, splits = versioned_native_inputs.read_design(root, preset)
        prefix_binding = versioned_native_inputs.prefix_binding(
            scene, protocol, sorted(splits["calibration"], key=lambda h: h["id"]), preset["initial_resident_method"])
        identity = {"versioned_design": prefix_binding, "histories_sha256": sha(root/preset["histories_file"])}
        require(preset["active_tracks"] == [TRACK_A], "Versioned natural histories cannot enter the Track B probe bank")
    else:
        previous_scene, previous_protocol, splits, _, identity = urban_acceptance.candidate(
            root, parent, root/parent["candidate_archive"])
    require(protocol["schema"] == 2 and scene["geometry_sha256"] == previous_scene["geometry_sha256"]
            and protocol["issue_s"] == previous_protocol["issue_s"] and capacity["scene_id"] == scene["id"],
            "Native bank geometry, scene or issue time mismatch")
    require(isinstance(scene["geometry_sha256"], str) and len(scene["geometry_sha256"]) == 64
            and all(c in "0123456789abcdef" for c in scene["geometry_sha256"]), "Invalid geometry digest")
    if "geometry" in scene:
        require(sha(root/scene["geometry"]) == scene["geometry_sha256"], "Changed v2 geometry")
    actions = [identifier(a["id"]) for a in scene["actions"]]
    require(len(actions) == len(set(actions)) == 6 and actions[0] == "u0"
            and all(_number(a["activation_hurdle"]) and a["activation_hurdle"] >= 0 for a in scene["actions"]),
            "Require six distinct actions with baseline first")
    duration = scene["control_assumptions"]["control_duration_s"]
    require(_number(duration) and duration > 0, "Invalid control duration")
    storage = capacity["queue_storage"]
    require({"spillback_min_duration_s", "spillback_min_people"} <= storage.keys(),
            "Require explicit v2 spillback thresholds")
    _spillback_thresholds(storage)
    pool_size = preset["pool_size_override"] if preset["pool_size_override"] is not None else protocol["pool_size"]
    dim = len(protocol["feature_bounds"])
    require(type(pool_size) is int and pool_size > 0
            and (preset["pool_size_override"] is None or pool_size > 2 * dim)
            and _number(protocol["tau_cond"]) and 0 < protocol["tau_cond"] <= 1
            and _number(protocol.get("pool_noise_fraction", 0)) and 0 <= protocol.get("pool_noise_fraction", 0) <= 1
            and type(protocol.get("retain_transient_native", True)) is bool, "Invalid pool protocol")
    protocol = {**protocol, "pool_size": pool_size}
    enrolled = enroll_native_dual_track(splits, protocol, preset["active_splits"], preset["active_tracks"])
    if versioned:
        enrolled["track_b"]["formal_benchmark_allowed"] = False
    if preset.get("active_histories") is not None:
        active = set(preset["active_histories"])
        require(active <= {row["id"] for row in enrolled["track_a"]}, "Unknown or inactive Track A history")
        enrolled["track_a"] = [r for r in enrolled["track_a"] if r["id"] in active]
    expected = protocol.get("track_a", {}).get("expected_split_counts")
    if expected is not None:
        require(set(expected) == set(bank.SPLITS) and
                all(type(expected[s]) is int and expected[s] == len(splits[s]) for s in bank.SPLITS),
                "Frozen population differs from registered split counts")
    require(protocol["random_streams"]["search"] >= 3 and
            protocol["random_streams"]["label_certification"] >= preset["certification_orders"],
            "Insufficient search or certification seeds")
    by_id = {h["id"]: h for split in bank.SPLITS for h in splits[split]}
    archive = root/preset["native_archive"]
    model = archive/"model/controls.mm"
    if sys.platform == "linux":
        scene = {**scene, "simulation_threads": threads}
    design = {"preset": preset, **enrolled, "scene": scene, "capacity": capacity, "protocol": protocol}
    if out is not None:
        longest = _longest_mmdb(out, design, by_id)
    if versioned and planning:
        prefix_path = root / preset["prefix_archive"]
        if prefix_path.suffix != ".json":
            prefix_path /= "release.json"
        controls_present = model.is_file() and (archive/"release.json").is_file()
        if controls_present:
            release = read(archive/"release.json")
            require(sha(model) == read(model.parent/"build_files.json")[model.name]
                    and release["native_threads"] in (threads, THREADS) and release["layout"]["id"] == capacity["control_layout_id"],
                    "Changed native control model or layout")
            versioned_native_inputs.verify_control_layout(root, scene, release)
        # No fallback fit: the v2.1 operator must be estimated from its own prefixes.
        return {**design, "identifiability": {"identifiability_pass": None},
                "planned_native_prefixes": sum(by_id[r["id"]].get("public_packet") is None for r in enrolled["track_a"]),
                "planned_people_mmdb_max_chars": longest,
                "prefix_binding": prefix_binding,
                "prefix_evidence_present": (prefix_path.is_file() and
                                            (prefix_path.parent/"development_compatibility.json").is_file()),
                "native_control_archive_present": controls_present}
    histories = calibration_v2_probe.calibration_histories(splits)
    if versioned:
        records, prefix_protocol, prefix_release = calibration_v2_probe._archive_prefix(
            root, preset, histories, expected_binding=prefix_binding)
    else:
        records, prefix_protocol, prefix_release = calibration_v2_probe._archive_prefix(root, preset, histories)
    require(prefix_protocol["issue_s"] == protocol["issue_s"] and bool(records)
            and all(r["history"] in histories for r in records), "Invalid calibration-only prefix records")
    bounds, rules = protocol["feature_bounds"], preset["feature_scales_rule"]
    scaled = [{**r, "feature_scales": {**r.get("feature_scales", {}),
                **_scales(histories[r["history"]]["demand"]["future_forecast"], rules, bounds)}} for r in records]
    fit = calibration.fit_multivariate(scaled, protocol["issue_s"], bounds,
            disc_shrinkage=preset["disc_shrinkage"], identifiability_thresholds=preset["identifiability_thresholds"])
    require(fit["identifiability"]["identifiability_pass"] is True, "Pre-registration identifiability gate failed")
    controls = read(archive/"release.json")
    layout = controls["layout"]
    require(sha(model) == read(model.parent/"build_files.json")[model.name] and controls["native_threads"] in (threads, THREADS)
            and layout["id"] == capacity["control_layout_id"], "Changed native control model or layout")
    if versioned:
        versioned_native_inputs.verify_control_layout(root, scene, controls)
        require(read(prefix_release)["model_sha256"] == sha(model)
                and read(prefix_release)["model_release_sha256"] == sha(archive/"release.json"),
                "Prefix calibration and bank must use the same native control model and release")
    scene = {**scene, "model": str(model), "model_sha256": sha(model), "simulation_threads": threads}
    placement = resident_placement.policy(model) if preset["initial_resident_method"] == resident_placement.METHOD else None
    settings = {**calibration_v2_probe._scoring_settings(root, preset, parent, scene, protocol, controls),
                "facility_exceedance_summary": True}
    for row in enrolled["track_a"]:
        h = by_id[row["id"]]
        row["history"] = {k: h[k] for k in ("id", "history_seed", "demand")}
        forecast = h["demand"]["future_forecast"]
        operator = calibration.project_operator_for_history(fit, forecast, feature_scales=_scales(forecast, rules, bounds))
        search = row["streams"]["search"]
        packet = h.get("public_packet")
        rng = Random(search[0])
        # A recipe without an issued packet needs a separate synthetic prefix,
        # never an action outcome or a calibration packet from another history.
        row["pool_spec"] = {"operator": operator, "size": protocol["pool_size"], "seed": search[2],
                            "noise_seed": search[1], "noise": protocol.get("pool_noise_fraction", 0),
                            "packet": packet, "prefix_seed": search[0],
                            "prefix_state": None if packet is not None else
                            {k: rng.uniform(*interval) for k, interval in operator["feature_bounds"].items()}}
        row["verification"] = {}
    package = Path(__file__).resolve().parents[1]
    sources = {k: sha(root/preset[k]) for k in ("scene_config", "capacity_config", "protocol", "acceptance_preset")}
    if versioned:
        sources["histories_file"] = sha(root/preset["histories_file"])
    sources.update({"native_release": sha(archive/"release.json"), "native_model": sha(model),
                    "prefix_release": sha(prefix_release), "prefix_records": digest(records), "preset": digest(preset)})
    from ..provenance.legacy_urban import legacy_sources
    sources.update(legacy_sources(package,
                   ("simulation", "analysis", "evaluation", "observations", "experiments", "orchestration")))
    return {"schema": 2, "preset": preset, "candidate_identity": identity, "operator": fit,
            "identifiability": fit["identifiability"], **enrolled, "scene": scene, "capacity": capacity,
            "protocol": protocol, "layout": layout, "resident_placement": placement, "scoring": settings,
            "sources": sources, "formal_benchmark_allowed": False}


def _summary(reg):
    rows, protocol, preset = reg["track_a"], reg["protocol"], reg["preset"]
    orders, size = preset["certification_orders"], protocol["pool_size"]
    return {"split_counts": {s: sum(r["split"] == s for r in rows) for s in bank.SPLITS},
            "stratum_counts": {s["name"]: sum(r["source_stratum"] == s["name"] for r in rows)
                               for s in protocol["load_strata"]},
            "track_a_histories": len(rows), "pool_size": size, "certification_orders": orders,
            "planned_native_branches": len(rows)*orders*size*len(reg["scene"]["actions"]),
            "planned_native_prefixes": (reg["planned_native_prefixes"] if "planned_native_prefixes" in reg
                                        else sum(r["pool_spec"]["packet"] is None for r in rows)),
            "threads_per_branch": reg["scene"].get("simulation_threads", THREADS),
            "max_workers": 24 if reg["scene"].get("simulation_threads") == 1 else MAX_WORKERS,
            "identifiability_pass": reg["identifiability"]["identifiability_pass"],
            "identifiability": reg["identifiability"], "track_b_targets": reg["track_b"]["targets"],
            "formal_benchmark_allowed": False}


def _group_folder(out, preset, history_id, order, member):
    folder = "n" if preset.get("histories_file") else "temporary_native"
    return out/folder/history_id/f"o{order}"/f"w{member}"


def _longest_mmdb(out, reg, histories):
    preset, size = reg["preset"], reg["protocol"]["pool_size"]
    arm = max((a["id"] for a in reg["scene"]["actions"]), key=len)
    paths = []
    for row in reg["track_a"]:
        hid = row["id"]
        if histories[hid].get("public_packet") is None:
            paths.append(out/"prefixes"/hid)
        for order, seed in enumerate(row["streams"]["label_certification"][:preset["certification_orders"]]):
            group = _group_folder(out, preset, hid, order, size-1)
            paths.append(scoring.native_path(group, hid, seed, arm))
    if sys.platform == "linux":
        return urban_wine.check_paths(paths)
    return versioned_native_inputs.check_mmdb_paths(paths)


def _wine_slot_limit(process):
    limit = process.get("host_slot_limit", urban_wine.DEFAULT_WINE_WORKERS)
    require(type(limit) is int and 1 <= limit <= urban_wine.MAX_WINE_WORKERS, "Invalid Wine host_slot_limit")
    return limit


def _run_branch(folder, job, placement):
    if not (folder/"gate1_launch.json").is_file():
        if sys.platform == "linux":
            worker = resident_placement.WORKER if placement is not None else Path(urban_gate1.__file__).with_name("urban_gate1_sdk.py")
            urban_wine.run_branch(folder, job, worker)
        elif placement is None:
            urban_gate1.run_trial(folder, job)
        else:
            resident_placement.run_prepared(folder, job)
    require(digest(read(folder/"gate1_job.json")) == digest(job), "Changed registered native job")
    receipt = urban_gate1.verify_trial(folder)
    process = read(folder/"gate1_process.json")
    limit = _wine_slot_limit(process) if job["simulation_threads"] == 1 else MAX_WORKERS
    require(receipt["success"] and receipt["history_id"] == job["history_id"]
            and receipt["seed"] == job["seed"] and receipt["simulation_threads"] == process["threads"] == job["simulation_threads"]
            and receipt["roster_sha256"] == job["roster_sha256"]
            and receipt["sqlite_quick_check"] == "ok" and receipt["max_mass_residual"] == receipt["exit_errors"] == 0
            and process["exit_code"] == 0 and len(process["other_console_pids_at_start"]) < limit,
            "Invalid native receipt or resource record")
    return {"receipt": receipt, "process": process, "launch": sha(folder/"gate1_launch.json"),
            "products": sha(folder/"gate1_files.json"),
            "resident_start": read(folder/"resident_start.json") if "resident_plan" in job else None}


def _pool(root, out, reg, row):
    """Freeze the actual pool once its independently registered public prefix exists."""
    path = out/"pools"/(row["id"]+".json")
    spec = row["pool_spec"]
    if path.exists():
        return _read_pool(path, row)
    packet = spec["packet"]
    prefix_receipt = None
    if packet is None:
        folder = out/"prefixes"/row["id"]
        job = urban_native_controls.branch_job(root, folder, reg["scene"], reg["protocol"], row["history"],
                    {"id": "prefix", **spec["prefix_state"]}, spec["prefix_seed"], reg["layout"], reg["scene"]["actions"][0])
        job["duration_frames"] = job["issue_frame"]
        job["roster"] = [p for p in job["roster"] if p["arrival_frame"] < job["issue_frame"]]
        job["roster_sha256"] = digest(job["roster"])
        job["collection_role"] = "bank_public_prefix"
        placement = reg["resident_placement"]
        if placement is not None:
            job = resident_placement.prepare_job(job, placement)
        prefix_receipt = _run_branch(folder, job, placement)
        packet = read(folder/"observations.json")
    issue = reg["protocol"]["issue_s"]
    readings = calibration.summarize(packet, issue, noise=spec["noise"], seed=spec["noise_seed"])
    start = prefix_receipt["resident_start"] if prefix_receipt is not None else None
    if start is not None and start["quality_passed"] is not True:
        pool = {"status": "initialization_failed", "worlds": [], "sample_shortfall": spec["size"]}
    else:
        pool = compatible_pool(readings, issue, spec["operator"], seed=spec["seed"], size=spec["size"])
    data = {"spec_sha256": digest(spec), "packet_sha256": digest(packet),
            "prefix_receipt": prefix_receipt, "pool": pool}
    freeze(path, {"data": data, "sha256": digest(data)})
    return _read_pool(path, row)


def _read_pool(path, row):
    box = read(path)
    data = box["data"]
    require(box["sha256"] == digest(data) and data["spec_sha256"] == digest(row["pool_spec"]),
            "Changed or misbound compatibility pool")
    spec = row["pool_spec"]
    if spec["packet"] is not None:
        require(data["packet_sha256"] == digest(spec["packet"]) and data["prefix_receipt"] is None,
                "Changed registered issued packet")
    else:
        folder = path.parent.parent/"prefixes"/row["id"]
        proof = data["prefix_receipt"]
        require(proof["launch"] == sha(folder/"gate1_launch.json")
                and proof["products"] == sha(folder/"gate1_files.json")
                and data["packet_sha256"] == digest(read(folder/"observations.json")),
                "Changed native pre-cutoff evidence")
    return data["pool"]


def _score_path(out, row, order, member):
    return out/"scores"/row["id"]/f"o{order}"/f"w{member}.json"


def _binding(registration_digest, row, order, member, world):
    return {"registration_sha256": registration_digest, "history_id": row["id"], "order": order, "member": member,
            "seed": row["streams"]["label_certification"][order], "world_sha256": digest(world)}


def _read_score(path, binding, actions, *, expected_threads=THREADS, expected_max_workers=None):
    box = read(path)
    data = {k: v for k, v in box.items() if k != "content_sha256"}
    require(box["content_sha256"] == digest(data) and data["binding"] == binding
            and set(data["quality"]) == set(QUALITY) and all(type(v) is bool for v in data["quality"].values())
            and set(data["scores"]) == set(data["receipts"]) == set(data["facility_summaries"]) == set(actions),
            "Changed or misbound native score")
    for rows in data["facility_summaries"].values():
        require(bool(rows) and len({(r["facility"], r["metric"]) for r in rows}) == len(rows),
                "Missing or duplicated facility evidence")
        build_facility_exceedance_summary(rows)
    for receipt in data["receipts"].values():
        native, process = receipt["receipt"], receipt["process"]
        limit = (expected_max_workers if expected_max_workers is not None
                 else (_wine_slot_limit(process) if expected_threads == 1 else MAX_WORKERS))
        require(native["history_id"] == binding["history_id"] and native["seed"] == binding["seed"]
                and native["success"] is True and native["sqlite_quick_check"] == "ok"
                and native["simulation_threads"] == process["threads"] == expected_threads
                and native["max_mass_residual"] == native["exit_errors"] == process["exit_code"] == 0
                and len(process["other_console_pids_at_start"]) < limit, "Invalid compact branch receipt")
    return data


def _collect_world(root, out, reg, row, order, member, world, workers, registration_digest, *, pending=None):
    path = _score_path(out, row, order, member)
    binding = _binding(registration_digest, row, order, member, world)
    scene, protocol, layout = (reg[k] for k in ("scene", "protocol", "layout"))
    actions = [a["id"] for a in scene["actions"]]
    folder = _group_folder(out, reg["preset"], row["id"], order, member)
    marker = folder/"owner.json"

    def verify_and_clean():
        data = _read_score(path, binding, actions, expected_threads=scene.get("simulation_threads", THREADS))
        if protocol.get("retain_transient_native") is False and folder.exists():
            target = folder.resolve()
            require(target == _group_folder(out.resolve(), reg["preset"], row["id"], order, member)
                    and not folder.is_symlink() and not folder.is_junction()
                    and marker.is_file() and read(marker) == binding, "Unsafe native cleanup target")
            if not any(target.rglob("interrupted_*")):
                shutil.rmtree(target)
        return data

    if path.exists():
        return verify_and_clean()
    require(not folder.exists() or marker.is_file() and read(marker) == binding, "Unowned native work folder")
    freeze(marker, binding)
    history, seed = row["history"], binding["seed"]
    placement = reg["resident_placement"]

    def run(action):
        branch = folder/"native"/row["id"]/str(seed)/action["id"]
        job = urban_native_controls.branch_job(root, branch, scene, protocol, history,
                  {"id": f"w{member}", **world["state"]}, seed, layout, action)
        require(job["simulation_threads"] == scene.get("simulation_threads", THREADS) and
                job["control_duration_s"] == scene["control_assumptions"]["control_duration_s"],
                "Native job changed threads or duration")
        if placement is not None:
            job = resident_placement.prepare_job(job, placement)
        return action["id"], _run_branch(branch, job, placement)

    def finish(receipts):
        inputs = (scene, protocol, None, layout, reg["capacity"],
                  {row["id"]: {"state": world["state"]}}, {"scoring": reg["scoring"]})
        _score_and_seal_world(path, binding, folder, inputs, history, seed, actions, receipts, placement, reg["sources"])
        return verify_and_clean()

    if pending is None:
        with ThreadPoolExecutor(max_workers=workers) as executor:
            return finish(dict(executor.map(run, scene["actions"])))

    # One shared executor across worlds. Only the last action seals its group.
    lock, receipts = threading.Lock(), {}

    def complete(action):
        arm, receipt = run(action)
        with lock:
            receipts[arm] = receipt
            last = len(receipts) == len(actions)
        if last:
            finish(receipts)

    pending.extend((complete, action) for action in scene["actions"])


def _score_and_seal_world(path, binding, folder, inputs, history, seed, actions, receipts, placement, sources,
                          dispatch_provenance=None):
    group = scoring._score_group(folder, inputs, history, seed, sources)
    quality = dict.fromkeys(QUALITY, True)
    quality["paired_inputs"] = group["paired_preissue"] is True
    scores, facilities = {}, {}
    for arm in actions:
        fact = group["actions"][arm]
        safe, cost, effect = fact["space_safe"], fact["J_person_s"], fact["physical_effect"]
        require(group["native_sources"][arm] == {k: receipts[arm][k] for k in ("launch", "products")},
                "Scoring evidence differs from verified branch receipts")
        safety = fact["safety"]
        expected = False if safety["worst"] is not None else True if safety["complete"] else None
        require(safe is expected, "Native safety finding disagrees with capacity evidence")
        facilities[arm] = calibration_v2_probe.facility_summary(fact)
        quality["initialization_complete"] &= fact["initial_residents_unplaced_at_issue"] == 0
        quality["accounting_valid"] &= fact["max_mass_residual"] == 0
        quality["safety_complete"] &= type(safe) is bool
        quality["cost_complete"] &= _number(cost) and cost >= 0
        quality["actuation_audited"] &= type(effect) is bool and bool(fact["control_checks"])
        start = receipts[arm]["resident_start"]
        if start is not None:
            quality["initialization_complete"] &= start["quality_passed"] is True
            require(start["missing_at_issue"] == fact["initial_residents_unplaced_at_issue"],
                    "Resident start and paired measurement disagree")
        scores[arm] = {"margin": int(not safe) if type(safe) is bool else None,
                       "J": cost if _number(cost) else None, "effective": effect}
    if placement is not None:
        for key in ("plan_sha256", "first_frame_positions_sha256", "cutoff_ids_sha256"):
            quality["paired_inputs"] &= len({r["resident_start"][key] for r in receipts.values()}) == 1
    data = {"binding": binding, "quality": quality, "scores": scores,
            "facility_summaries": facilities, "receipts": receipts}
    if dispatch_provenance is not None:
        data["dispatch_provenance"] = dispatch_provenance
    freeze(path, {**data, "content_sha256": digest(data)})
    return data


def evaluate_track_a(reg, panels):
    """Classify all complete quality-passed histories, retaining the fixed denominator."""
    actions = [a["id"] for a in reg["scene"]["actions"]]
    hurdles = {a["id"]: a["activation_hurdle"] for a in reg["scene"]["actions"]}
    size, orders = reg["protocol"]["pool_size"], reg["preset"]["certification_orders"]
    results, bands = [], {a: [] for a in actions[1:]}
    for row in reg["track_a"]:
        ident = row["id"]
        evidence = panels.get(ident, {})
        cells = evidence.get("rows", {})
        result = {**{k: row[k] for k in ("id", "split", "source_stratum")},
                  "regime": None, "seed_boundary": None}
        if evidence.get("pool_failed"):
            results.append({**result, "status": "quality_rejected", "failed_quality": ["prefix_compatible"]})
            continue
        expected = {(o, w) for o in range(orders) for w in range(size)}
        require(set(cells) <= expected, "Unexpected native score coordinates")
        if set(cells) != expected:
            results.append({**result, "status": "incomplete"})
            continue
        failed = sorted({k for cell in cells.values() for k, v in cell["quality"].items() if not v})
        if failed:
            results.append({**result, "status": "quality_rejected", "failed_quality": failed})
            continue
        seeds = row["streams"]["label_certification"][:orders]
        panel = {w: {a: {seed: cells[o, w]["scores"][a] for o, seed in enumerate(seeds)}
                    for a in actions} for w in range(size)}
        label = classify_history_v2(panel, actions, hurdles, evidence["centre"], row["verification"], seeds,
                    reg["protocol"]["tau_cond"], expected_worlds=size, expected_seeds=orders)
        results.append({**result, "status": "certified", **label})
        if row["split"] == "calibration":
            for cell in cells.values():
                base = cell["scores"][actions[0]]
                for arm in bands:
                    fact = cell["scores"][arm]
                    safe = fact["margin"] <= 0
                    bands[arm].append((safe, safe and base["margin"] > 0 and fact["effective"]))
    def counts(rows):
        passed = [r for r in rows if r["status"] == "certified"]
        return {"denominator": len(rows), "admitted_count": len(passed), "quality_passed": len(passed),
                "quality_rejected": sum(r["status"] == "quality_rejected" for r in rows),
                "incomplete": sum(r["status"] == "incomplete" for r in rows),
                "regime_counts": {k: sum(r["regime"] == k for r in passed) for k in bank.REGIMES},
                "seed_boundary_count": sum(r["seed_boundary"] for r in passed)}

    return {**counts(results), "track": TRACK_A,
            "by_split": {s: counts([r for r in results if r["split"] == s]) for s in bank.SPLITS},
            "by_input_stratum": {s["name"]: counts([r for r in results if r["source_stratum"] == s["name"]])
                                 for s in reg["protocol"]["load_strata"]},
            "admitted_ids": [r["id"] for r in results if r["status"] == "certified"], "records": results,
            "final_evaluation_used": False,
            "calibration_action_rates": {arm: {"safe_rate": mean(v[0] for v in rows),
                "rescue_rate": mean(v[1] for v in rows)} for arm, rows in bands.items() if rows}}


def _collect(root, out, reg, workers):
    count = 0
    registration_digest = digest(reg)
    pending = None
    pools = {}
    if sys.platform == "linux":
        pending = []

        def prepare(row):
            pools[row["id"]] = _pool(root, out, reg, row)

        if workers > urban_wine.DEFAULT_WINE_WORKERS:
            urban_wine.run_pool(workers, prepare, reg["track_a"], slot_limit=workers)
        else:
            urban_wine.run_pool(workers, prepare, reg["track_a"])
    for row in reg["track_a"]:
        pool = pools[row["id"]] if pending is not None else _pool(root, out, reg, row)
        if len(pool["worlds"]) != reg["protocol"]["pool_size"]:
            continue
        for order in range(reg["preset"]["certification_orders"]):
            for member, world in enumerate(pool["worlds"]):
                args = (root, out, reg, row, order, member, world, workers, registration_digest)
                if pending is None:
                    _collect_world(*args)
                else:
                    _collect_world(*args, pending=pending)
                count += 1
    if pending:
        if workers > urban_wine.DEFAULT_WINE_WORKERS:
            urban_wine.run_pool(workers, lambda item: item[0](item[1]), pending, slot_limit=workers)
        else:
            urban_wine.run_pool(workers, lambda item: item[0](item[1]), pending)
    return count


def _materialize_dispatched_branch(branch, job, collected_output, task_record, placement):
    """Materialize a verified dispatch output directory into the local scoring layout."""
    branch.mkdir(parents=True, exist_ok=True)
    collected = Path(collected_output)
    for name in DISPATCH_REQUIRED_OUTPUTS:
        src = collected / name
        require(src.is_file() and src.stat().st_size > 0, f"Missing collected dispatch output: {src}")
        shutil.copy2(src, branch / name)
    if (collected / "console.log").is_file():
        shutil.copy2(collected / "console.log", branch / "gate1.log")
    write(branch / "gate1_job.json", job)
    raw_receipt = read(branch / "gate1_receipt.json")
    runtime = read(collected / "runtime.json") if (collected / "runtime.json").is_file() else {}
    remote = task_record.get("remote") or {}
    started_s = runtime.get("started") or task_record.get("assigned") or task_record.get("submitted") or 0.0
    finished_s = remote.get("finished") or (task_record.get("collection") or {}).get("collected") or started_s
    started_ns = int(float(started_s) * 1_000_000_000)
    finished_ns = max(started_ns, int(float(finished_s) * 1_000_000_000))
    process = {"threads": THREADS, "exit_code": 0, "other_console_pids_at_start": [],
               "started_unix_ns": started_ns, "finished_unix_ns": finished_ns,
               "dispatch_node": task_record["node"], "runtime_group": task_record["task"]["runtime_group"],
               "dispatch_task_id": task_record["task_id"], "runtime": runtime}
    write(branch / "gate1_process.json", process)
    resident_start = None
    if "resident_plan" in job:
        resident_start = resident_placement.audit(branch, job, raw_receipt)
        write(branch / "resident_start.json", resident_start)
    products = {name: sha(branch / name) for name in (*urban_gate1.PRODUCTS, "gate1_receipt.json")}
    write(branch / "gate1_files.json", products)
    launch = {
        "gate1_job.json": sha(branch / "gate1_job.json"),
        "gate1_files.json": sha(branch / "gate1_files.json"),
        "gate1_process.json": sha(branch / "gate1_process.json"),
        "UrbanODLog.txt": sha(branch / "UrbanODLog.txt"),
    }
    if (branch / "gate1.log").is_file():
        launch["gate1.log"] = sha(branch / "gate1.log")
    if resident_start is not None:
        launch["resident_start.json"] = sha(branch / "resident_start.json")
    write(branch / "gate1_launch.json", launch)
    receipt = urban_gate1.verify_trial(branch)
    require(receipt["success"] and receipt["history_id"] == job["history_id"]
            and receipt["seed"] == job["seed"] and receipt["simulation_threads"] == THREADS
            and receipt["roster_sha256"] == job["roster_sha256"]
            and receipt["sqlite_quick_check"] == "ok" and receipt["max_mass_residual"] == receipt["exit_errors"] == 0,
            "Invalid dispatched native receipt")
    return {"receipt": receipt, "process": process, "launch": sha(branch / "gate1_launch.json"),
            "products": sha(branch / "gate1_files.json"), "resident_start": resident_start}


def _purge_dispatch_artifacts(center, task_ids):
    """Remove bulky ZIP bundles and extracted databases after compact scores are verified."""
    for tid in task_ids:
        bundle = center.root / "bundles" / (tid + ".zip")
        if bundle.is_file():
            bundle.unlink()
        res_dir = center.root / "results" / tid
        if res_dir.is_dir():
            shutil.rmtree(res_dir)


def _collect_via_dispatch(root, out, reg, dispatch_config_path, *, local_workers=None, center=None, sleep_fn=time.sleep):
    """Run paired 6-action cohorts across remote dispatch nodes, optionally paired with local native workers."""
    hybrid_local = int(local_workers) if local_workers is not None else 0
    if hybrid_local:
        require(1 <= hybrid_local <= MAX_WORKERS, "local_workers must be between 1 and MAX_WORKERS")
    cfg = copy.deepcopy(load_dispatch_config(dispatch_config_path) if center is None else center.config)
    if center is None:
        if hybrid_local:
            # Hybrid mode drives local MassMotion directly with `hybrid_local` workers (<= MAX_WORKERS).
            # Disable local dispatch nodes so Center never launches a competing local MassMotion process.
            for node in cfg["nodes"]:
                if node.get("transport") == "local":
                    node["enabled"] = False
        center = Center(cfg)
    by_rg = {}
    for node in center.nodes.values():
        if node.get("enabled") and not (hybrid_local and node.get("transport") == "local"):
            by_rg.setdefault(node["runtime_group"], []).append(node["id"])
    require(bool(by_rg) or hybrid_local > 0, "Dispatch config has no enabled nodes")
    engine_sha = reg["preset"].get("engine_sha256")
    if engine_sha is None:
        local_engine = next((Path(n["engine"]) for n in center.nodes.values()
                             if n.get("transport") == "local" and Path(n["engine"]).is_file()), None)
        require(local_engine is not None, "Set preset.engine_sha256 or configure a local node engine")
        engine_sha = sha(local_engine)

    registration_digest = digest(reg)
    scene, protocol, layout = (reg[k] for k in ("scene", "protocol", "layout"))
    actions = [a["id"] for a in scene["actions"]]
    placement = reg["resident_placement"]
    worker = resident_placement.WORKER if placement is not None else Path(urban_gate1.__file__).with_name("urban_gate1_sdk.py")
    sim_dir = Path(urban_gate1.__file__).resolve().parent
    helper_files = [sim_dir / name for name in (
        "urban_gate1_sdk.py", "urban_gate2_native.py", "urban_gate2_diversion.py",
        "urban_gate2_fifo.py", "resident_placement_sdk.py")
        if (sim_dir / name).is_file()]
    resources = reg["preset"]["dispatch_resources"]

    # Ensure all compatibility pools exist first (prefixes are short and fast locally).
    pools_by_id = {}
    for row in reg["track_a"]:
        pool = _pool(root, out, reg, row)
        if len(pool["worlds"]) == protocol["pool_size"]:
            pools_by_id[row["id"]] = pool

    row_by_id = {r["id"]: r for r in reg["track_a"]}
    state_path = out / "dispatch_state.json"
    saved = read(state_path) if state_path.is_file() else {"registration_sha256": registration_digest, "active": {}, "failed": []}
    require(saved["registration_sha256"] == registration_digest, "Dispatch state belongs to a different registration")
    active = dict(saved["active"])

    all_groups = []
    for row in reg["track_a"]:
        if row["id"] not in pools_by_id:
            continue
        worlds = pools_by_id[row["id"]]["worlds"]
        for order in range(reg["preset"]["certification_orders"]):
            for member in range(len(worlds)):
                all_groups.append((row["id"], order, member))
    total_worlds = len(all_groups)
    already_scored = sum(1 for hid, o, m in all_groups if _score_path(out, row_by_id[hid], o, m).is_file())
    pending = [g for g in all_groups if not _score_path(out, row_by_id[g[0]], g[1], g[2]).is_file()
               and f"{g[0]}-o{g[1]}-w{g[2]:03d}" not in active]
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
        write(state_path, {"registration_sha256": registration_digest, "active": active,
                           "local_in_flight": local_in_flight[0],
                           "failed": saved["failed"], "scored": scored_count, "total": total_worlds})

    def log_progress_locked(tag, key, extra):
        elapsed_h = max(1e-6, (time.monotonic() - started_at) / 3600.0)
        done_now = scored_count - already_scored
        rate_w = done_now / elapsed_h if done_now else 0.0
        eta_h = (total_worlds - scored_count) / rate_w if rate_w > 0 else float("inf")
        print(f"[{tag}] scored {scored_count}/{total_worlds} worlds ({scored_count*len(actions)}/{total_worlds*len(actions)} branches) "
              f"| {key} {extra} | {rate_w*len(actions):.1f} br/h | ETA {eta_h:.1f}h",
              file=sys.stderr, flush=True)

    def _local_loop():
        nonlocal scored_count
        try:
            while not stop_event.is_set():
                with work_lock:
                    if not pending:
                        local_in_flight[0] = None
                        save_state_locked()
                        return
                    hid, order, member = pending.pop(0)
                    key = f"{hid}-o{order}-w{member:03d}"
                    local_in_flight[0] = key
                    save_state_locked()
                row = row_by_id[hid]
                world = pools_by_id[hid]["worlds"][member]
                _collect_world(root, out, reg, row, order, member, world, hybrid_local, registration_digest)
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
        local_thread = threading.Thread(target=_local_loop, name="local-native-worker", daemon=True)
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

            # 1. Feed idle remote runtime groups with a 1-cohort-per-node active window.
            if by_rg:
                with work_lock:
                    active_by_rg = {rg: sum(1 for item in active.values() if item["runtime_group"] == rg) for rg in by_rg}
                for rg, nodes in by_rg.items():
                    target_window = len(nodes)
                    while active_by_rg[rg] < target_window:
                        with work_lock:
                            if not pending:
                                break
                            # Remote nodes pop from the back while local pops from the front for seamless dynamic balancing.
                            hid, order, member = pending.pop() if hybrid_local else pending.pop(0)
                        key = f"{hid}-o{order}-w{member:03d}"
                        row = row_by_id[hid]
                        world = pools_by_id[hid]["worlds"][member]
                        seed = row["streams"]["label_certification"][order]
                        cohort_id = f"{reg['preset']['id']}-{key}"
                        spec_dir = spec_root / key
                        spec_dir.mkdir(parents=True, exist_ok=True)
                        task_ids = {}
                        for action in scene["actions"]:
                            arm = action["id"]
                            job_dir = spec_dir / arm
                            job = urban_native_controls.branch_job(root, job_dir, scene, protocol, row["history"],
                                      {"id": f"w{member}", **world["state"]}, seed, layout, action)
                            require(job["simulation_threads"] == THREADS
                                    and job["control_duration_s"] == scene["control_assumptions"]["control_duration_s"],
                                    "Native job changed threads or duration")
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
                                "input_paths": {"/model": "model/controls.mm", "/geometry": "model/geometry.json", "/source_dir": "code"},
                                "output_paths": {"/folder": "."},
                                "thread_pointer": "/simulation_threads",
                                "environment_key": "CROWD_CONTROL_URBAN_GATE1",
                                "bootstrap_project": "model/controls.mm",
                                "engine_sha256": engine_sha,
                                "required_outputs": DISPATCH_REQUIRED_OUTPUTS,
                                "receipt": {"path": "gate1_receipt.json", "success_pointer": "/success", "expected": True},
                            }
                            spec_file = spec_dir / f"task_{arm}.json"
                            write(spec_file, task_spec)
                            rec = center.submit(spec_file)
                            task_ids[arm] = rec["task_id"]
                        with work_lock:
                            active[key] = {"history_id": hid, "order": order, "member": member,
                                           "runtime_group": rg, "cohort": cohort_id, "task_ids": task_ids}
                            active_by_rg[rg] += 1
                            save_state_locked()

            # 2. Tick dispatch center (reconciles/collects/dispatches remote nodes concurrently).
            if active:
                center.tick()

            # 3. Inspect active cohorts for completion or failure.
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
                        if err in TRANSIENT_DISPATCH_ERRORS and attempt <= MAX_TRANSIENT_DISPATCH_RETRIES:
                            spec_file = spec_root / key / f"task_{arm}.json"
                            if spec_file.is_file():
                                spec = read(spec_file)
                                spec["label"] = f"{item['cohort']}-{arm}-r{attempt}"
                                retry_spec = spec_root / key / f"task_{arm}_r{attempt}.json"
                                write(retry_spec, spec)
                                new_rec = center.submit(retry_spec)
                                _purge_dispatch_artifacts(center, [item["task_ids"][arm]])
                                item["task_ids"][arm] = new_rec["task_id"]
                                retries[arm] = attempt
                                progressed = True
                                print(f"[dispatch] retrying {key}/{arm} (attempt {attempt}/{MAX_TRANSIENT_DISPATCH_RETRIES}) "
                                      f"after transient error: {err}", file=sys.stderr, flush=True)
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
                    require(len(nodes_used) == 1 and len(rgs_used) == 1,
                            f"Paired cohort {key} split across nodes or runtime groups: {nodes_used} / {rgs_used}")
                    node_id, rg_used = next(iter(nodes_used)), next(iter(rgs_used))
                    hid, order, member = item["history_id"], item["order"], item["member"]
                    row = row_by_id[hid]
                    world = pools_by_id[hid]["worlds"][member]
                    binding = _binding(registration_digest, row, order, member, world)
                    seed = binding["seed"]
                    folder = _group_folder(out, reg["preset"], hid, order, member)
                    if folder.exists():
                        shutil.rmtree(folder)
                    freeze(folder / "owner.json", binding)
                    receipts = {}
                    spec_dir = spec_root / key
                    for action in scene["actions"]:
                        arm = action["id"]
                        branch = folder / "native" / hid / str(seed) / arm
                        job = read(spec_dir / f"job_{arm}.json")
                        job["folder"] = str(branch)
                        receipts[arm] = _materialize_dispatched_branch(
                            branch, job, records[arm]["collection"]["output"], records[arm], placement
                        )
                    inputs = (scene, protocol, None, layout, reg["capacity"],
                              {hid: {"state": world["state"]}}, {"scoring": reg["scoring"]})
                    path = _score_path(out, row, order, member)
                    _score_and_seal_world(
                        path, binding, folder, inputs, row["history"], seed, actions, receipts, placement, reg["sources"],
                        dispatch_provenance={"node": node_id, "runtime_group": rg_used, "task_ids": item["task_ids"]},
                    )
                    _read_score(path, binding, actions)
                    # Purge bulky transient files + dispatch ZIP/results immediately after verified score seal.
                    if folder.exists():
                        shutil.rmtree(folder)
                    if spec_dir.exists():
                        shutil.rmtree(spec_dir)
                    _purge_dispatch_artifacts(center, list(item["task_ids"].values()))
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


def _evaluation(out, reg, reference):
    panels, manifest = {}, {}
    registration_digest = digest(reg)
    actions = [a["id"] for a in reg["scene"]["actions"]]
    for row in reg["track_a"]:
        pool_path = out/"pools"/(row["id"]+".json")
        if not pool_path.is_file():
            continue
        pool = _read_pool(pool_path, row)
        manifest[pool_path.relative_to(out).as_posix()] = sha(pool_path)
        worlds = pool["worlds"]
        if len(worlds) != reg["protocol"]["pool_size"]:
            panels[row["id"]] = {"pool_failed": True}
            continue
        rows = {}
        for order in range(reg["preset"]["certification_orders"]):
            for member, world in enumerate(worlds):
                path = _score_path(out, row, order, member)
                if path.is_file():
                    rows[order, member] = _read_score(path, _binding(registration_digest, row, order, member, world), actions,
                                                       expected_threads=reg["scene"].get("simulation_threads", THREADS))
                    manifest[path.relative_to(out).as_posix()] = sha(path)
        panels[row["id"]] = {"rows": rows, "centre": min(range(len(worlds)), key=lambda i: worlds[i]["distance"])}
    main = evaluate_track_a(reg, panels)
    fit = reg["operator"]
    cov = fit["covariance"]
    audit = bank.audit_identifiability_and_band(fit["response_physical"], list(fit["feature_bounds"]),
            obs_trace=sum(r[i] for i, r in enumerate(cov["observation"])),
            disc_trace=sum(r[i] for i, r in enumerate(cov["discrepancy"])),
            sim_trace=sum(r[i] for i, r in enumerate(cov["simulation"])),
            action_summaries=main["calibration_action_rates"] or None,
            **reg["preset"]["identifiability_thresholds"], **reg["preset"]["action_band_thresholds"])
    stress = dict(reg["track_b"])
    if reference is not None:
        require(stress["active"] and reference["registration_sha256"] == registration_digest, "Unregistered Track B evidence")
        registry = reference["registry"]
        candidates = [r for r in registry["records"] if r["track"] == TRACK_B]
        for k, source in (("id", "id"), ("family", "family"), ("prefix_ref", "preissue_fingerprint")):
            require({r[k] for r in candidates}.isdisjoint(r[source] for r in reg["track_a"]),
                    "Track B overlaps main enrollment")
        contract = registry["protocol"]["oracle_contract"]
        require(contract["actions"] == actions
                and contract["hurdles"] == {a["id"]: a["activation_hurdle"] for a in reg["scene"]["actions"]}
                and contract["world_count"] == reg["protocol"]["pool_size"]
                and contract["tau_cond"] == reg["protocol"]["tau_cond"]
                and all(r["split"] in reg["preset"]["active_splits"] for r in candidates),
                "Track B evidence differs from registered oracle or splits")
        # JSON object keys are strings, whereas the oracle's world indices
        # are integers. Recover the registered index without changing evidence.
        macro = {}
        for ident, entry in reference["macro_panels"].items():
            panel = {int(w): facts for w, facts in entry["panel"].items()}
            require(len(panel) == len(entry["panel"]) and set(panel) == set(range(contract["world_count"])),
                    "Invalid Track B macro world indices")
            macro[ident] = {**entry, "panel": panel}
        screen = bank.prescreen_macro_candidates(registry, macro, stress["targets"])
        require(screen["prescreen_log"] == reference["prescreen_log"], "Track B prescreen mismatch")
        stress.update(bank.register_track_b_funnel(registry, reference["prescreen_log"], reference["track_b"]))
        stress["target_hits"] = screen["target_hits"]
        stress["target_quotas_met"] = all(screen["target_hits"][t] >= n for t, n in stress["target_quotas"].items())
        stress["reference_sha256"] = digest(reference)
    return {"track_a": main, "track_b": stress, "identifiability": audit, "score_sha256": manifest,
            "formal_benchmark_allowed": False}


def command(args, preset):
    preset = versioned_native_inputs.archive_override(args, preset)
    default_workers = urban_wine.DEFAULT_WINE_WORKERS if sys.platform == "linux" else MAX_WORKERS
    worker_ceiling = urban_wine.MAX_WINE_WORKERS if sys.platform == "linux" else MAX_WORKERS
    versioned = bool(preset.get("histories_file"))
    require((args.stage in STAGES or versioned and args.stage == "diagnose")
            and (args.workers is None or type(args.workers) is int and 1 <= args.workers <= worker_ceiling)
            and all(getattr(args, k, None) is None for k in
                    ("initializer", "assessment", "policy", "bank_dir", "frozen_workspace")),
            "Use native bank stages without overrides within the host worker limit")
    preset = validate_preset(preset)
    root = args.workspace.resolve()
    if args.stage == "diagnose":
        from .itaewon_macro_precheck import diagnose

        require(args.workers is None, "The macro pre-check does not use native workers")
        return diagnose(root, preset)
    require(args.stage == "plan" or args.out is not None, "Supply --out outside artifacts/")
    out = ((args.out or root/("v21" if versioned else "native_banks")).resolve()/preset["id"]).resolve()
    require(not out.is_relative_to((root/"artifacts").resolve()), "Keep native bank outputs outside artifacts/")
    require(not versioned or not out.is_relative_to((root/"native_banks").resolve()),
            "Versioned natural bank outputs cannot use the frozen native_banks tree")
    try:
        # The versioned layout has the new path gate; legacy paths and plan
        # semantics remain unchanged for replay of frozen registrations.
        reg = _design(root, preset, out=out if versioned else None, planning=args.stage == "plan")
    except (KeyError, TypeError) as exc:
        raise ValueError(f"Invalid native bank input: {exc}") from exc
    summary = _summary(reg)
    if args.stage == "plan":
        return {**summary, **{k: reg[k] for k in ("planned_people_mmdb_max_chars", "prefix_binding",
                                                  "prefix_evidence_present", "native_control_archive_present")
                              if k in reg}}
    registration = out/"registration.json"
    require(args.stage == "register" or registration.is_file(), "Register before native collection or evaluation")
    with exclusive(out):
        if args.stage == "register":
            freeze(registration, reg)
            return {**summary, "registration": str(registration)}
        require(digest(read(registration)) == digest(reg), "Changed native bank registration")
        if args.stage == "run":
            dispatch_cfg = getattr(args, "dispatch_config", None)
            if dispatch_cfg is not None:
                count = _collect_via_dispatch(root, out, reg, dispatch_cfg, local_workers=args.workers)
            else:
                count = _collect(root, out, reg, args.workers or default_workers)
            return {**summary, "scored_world_groups": count, "sealed_native_branches": count*len(reg["scene"]["actions"])}
        reference_path = out/"track_b_reference.json"
        supplied = getattr(args, "reference", None)
        reference = read(supplied) if supplied is not None else read(reference_path) if reference_path.exists() else None
        report = _evaluation(out, reg, reference)
        report_path, release_path = out/"bank_evaluation.json", out/"release.json"
        if report["track_a"]["incomplete"]:
            require(args.stage == "evaluate", "Cannot verify incomplete bank")
            return {**summary, **report, "sealed": False}
        if args.stage == "evaluate":
            if reference is not None:
                freeze(reference_path, reference)
            freeze(report_path, report)
        require(digest(read(report_path)) == digest(report), "Changed bank evaluation")
        release = {"registration_sha256": sha(registration), "evaluation_sha256": sha(report_path),
                   "score_sha256": report["score_sha256"], "formal_benchmark_allowed": False}
        if args.stage == "evaluate":
            freeze(release_path, release)
        require(read(release_path) == release, "Changed bank release")
        verified = args.stage == "verify"
        full = (verified and not preset.get("active_histories") and preset["certification_orders"] == 5
                and set(preset["active_splits"]) == set(bank.SPLITS)
                and report["track_a"]["denominator"] > 0
                and report["track_a"]["quality_passed"] == report["track_a"]["denominator"]
                and report["identifiability"]["identifiability_pass"] and report["identifiability"]["action_band_pass"] is True)
        return {**summary, **report, "verified": verified, "release": str(release_path),
                "full_native_verification_pass": bool(full),
                "formal_benchmark_allowed": bool(full and preset["formal_benchmark_allowed"])}
