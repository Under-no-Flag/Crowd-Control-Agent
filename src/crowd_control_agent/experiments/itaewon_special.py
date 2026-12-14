"""Itaewon v2.1 special experiments: Section 5.2 2D phase diagram and Section 5.4 west-bypass OOD."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from heapq import heappop, heappush
from itertools import product
from math import dist, isfinite
from pathlib import Path
from random import Random
import re
import shutil
import sys
import threading

from ..config.experiment import identifier
from ..evaluation import urban_heldout_truth as scoring, urban_prefix_calibration as calibration
from ..evaluation.open_scene_metric_replay import _spillback_thresholds
from ..observations.urban_compatibility import compatible_pool
from ..orchestration import urban_wine
from ..orchestration.native_capacity import MAX_WORKERS, THREADS
from ..provenance import digest, exclusive, freeze, read, sha
from ..simulation import resident_placement, urban_gate1
from . import calibration_v2_probe, native_dual_track_bank as nbank, urban_native_controls, versioned_native_inputs
from .urban_bank import require

BENCHMARK = "paper_b_itaewon_special_v2_1"
MODES = ("phase_diagram_2d", "ood_west_closure")
STAGES = ("plan", "diagnose", "register", "run", "evaluate")
REQUIRED = {
    "id",
    "benchmark",
    "mode",
    "scene_config",
    "capacity_config",
    "protocol",
    "acceptance_preset",
    "native_archive",
    "histories_file",
}
DEFAULTS = {
    "prefix_archive": None,
    "engine_sha256": None,
    "disc_shrinkage": 0.25,
    "feature_scales_rule": {"south_horizontal_rate_multiplier": "sum_south_lateral_point"},
    "identifiability_thresholds": {"min_rank": 3, "max_zero_dims": 1, "max_disc_share": 0.8},
    "initial_resident_method": resident_placement.METHOD,
    "formal_benchmark_allowed": False,
    "included_in_main_denominator": False,
    # phase_diagram_2d options
    "anchor_history_id": "itw21-c05",
    "actions": ["u0", "u1a", "u1b"],
    "phase_seed": 621900101,
    # ood_west_closure options
    "active_histories": None,
    "pool_size_override": None,
    "certification_orders": 3,
    "smoke_centre_only": False,
}


def _number(value):
    return type(value) in (int, float) and isfinite(value)


def validate_preset(preset):
    require(
        isinstance(preset, dict) and REQUIRED <= preset.keys() <= REQUIRED | DEFAULTS.keys(),
        "Missing or unknown Itaewon special preset fields",
    )
    p = {**DEFAULTS, **preset}
    identifier(p["id"])
    require(p["benchmark"] == BENCHMARK, "Incorrect Itaewon special benchmark")
    require(p["mode"] in MODES, f"Unknown Itaewon special mode: {p['mode']}")
    require(
        p["formal_benchmark_allowed"] is False and p["included_in_main_denominator"] is False,
        "Itaewon special presets must remain outside the formal Track A main denominator",
    )
    for k in ("scene_config", "capacity_config", "protocol", "acceptance_preset", "native_archive", "histories_file"):
        require(isinstance(p[k], str) and bool(p[k].strip()), f"Invalid {k}")
    if p["prefix_archive"] is not None:
        require(isinstance(p["prefix_archive"], str) and bool(p["prefix_archive"].strip()), "Invalid prefix_archive")
    if p["engine_sha256"] is not None:
        require(
            isinstance(p["engine_sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", p["engine_sha256"]) is not None,
            "Invalid engine_sha256",
        )
    require(p["initial_resident_method"] in (resident_placement.METHOD, "native_default"), "Unknown resident method")
    if p["mode"] == "phase_diagram_2d":
        identifier(p["anchor_history_id"])
        actions = p["actions"]
        require(
            isinstance(actions, list) and len(actions) >= 2 and len(actions) == len(set(actions))
            and all(isinstance(a, str) and identifier(a) == a for a in actions),
            "Invalid phase diagram actions",
        )
        require(type(p["phase_seed"]) is int and 1 <= p["phase_seed"] <= 2**31 - 1, "Invalid phase_seed")
    else:
        require(type(p["certification_orders"]) is int and 1 <= p["certification_orders"] <= 5,
                "certification_orders must be 1..5")
        require(p["pool_size_override"] is None or (type(p["pool_size_override"]) is int and p["pool_size_override"] >= 1),
                "Invalid pool_size_override")
        require(type(p["smoke_centre_only"]) is bool, "smoke_centre_only must be boolean")
        if p["active_histories"] is not None:
            active = p["active_histories"]
            require(
                isinstance(active, list) and bool(active)
                and all(isinstance(x, str) and identifier(x) == x for x in active)
                and len(active) == len(set(active)),
                "Invalid active_histories",
            )
    return p


def _shortest_path(geometry, start, end, closed=()):
    closed_set = set(closed)
    visited, queue = set(), [(0.0, start, ())]
    while queue:
        length, node, path = heappop(queue)
        if node in visited:
            continue
        visited.add(node)
        if node == end:
            return length, path
        for link in geometry["links"]:
            if link["id"] in closed_set or node not in (link["a"], link["b"]):
                continue
            other = link["b"] if node == link["a"] else link["a"]
            edge_length = dist(geometry["nodes"][node], geometry["nodes"][other])
            heappush(queue, (length + edge_length, other, path + (link["id"],)))
    raise ValueError(f"Unreachable OD {start}->{end} with closed links {sorted(closed_set)}")


def _audit_west_bypass_closure(geometry, ood_spec):
    closed_link = ood_spec["closed_link"]
    alternate = ood_spec["remaining_alternate_link"]
    activity = urban_gate1.ACTIVITY_NODES["north_west_food_street"]
    normal_m, normal_path = _shortest_path(geometry, "S_STATION", activity, closed=(closed_link,))
    detour_m, detour_path = _shortest_path(geometry, "S_STATION", activity, closed=(closed_link, "main_slope"))
    rev_detour_m, rev_detour_path = _shortest_path(geometry, activity, "S_STATION", closed=(closed_link, "main_slope"))
    require("main_slope" in normal_path and closed_link not in normal_path,
            "OOD normal path failed main_slope check")
    require(alternate in detour_path and closed_link not in detour_path
            and alternate in rev_detour_path and closed_link not in rev_detour_path,
            "OOD closure did not preserve eastern_bypass rerouting")
    return {
        "closed_link": closed_link,
        "remaining_alternate_link": alternate,
        "apply_at_issue": bool(ood_spec["apply_at_issue"]),
        "normal_station_to_nw_m": round(normal_m, 2),
        "detour_station_to_nw_m": round(detour_m, 2),
        "detour_delta_m": round(detour_m - normal_m, 2),
        "reverse_detour_m": round(rev_detour_m, 2),
        "detour_uses_alternate": alternate in detour_path and alternate in rev_detour_path,
    }


def _phase_points(protocol):
    spec = protocol["special"]["phase_diagram"]
    axes = spec["axes"]
    fixed = spec["fixed_features"]
    bounds = protocol["feature_bounds"]
    require(len(axes) == 2 and set(axes).isdisjoint(fixed) and set(axes) | set(fixed) == set(bounds),
            "Invalid phase_diagram axes/fixed_features partition")
    axis_names = list(axes.keys())
    axis_vals = [axes[name] for name in axis_names]
    for name, values in zip(axis_names, axis_vals, strict=True):
        lo, hi = bounds[name]
        require(len(values) >= 2 and values == sorted(set(values))
                and all(lo <= v <= hi for v in values), f"Invalid phase axis {name}")
    points = []
    for i, v0 in enumerate(axis_vals[0]):
        for j, v1 in enumerate(axis_vals[1]):
            state = {**fixed, axis_names[0]: v0, axis_names[1]: v1}
            points.append({"id": f"g{i:02d}_{j:02d}", "i": i, "j": j, "state": state})
    return spec, axis_names, points


def _check_paths(paths):
    if sys.platform == "linux":
        return urban_wine.check_paths(paths)
    return versioned_native_inputs.check_mmdb_paths(paths)


def _ood_world_folder(out, hid, order, member):
    return out / "n" / hid / f"o{order}" / f"w{member}"


def _phase_point_folder(out, pid):
    return out / "n" / pid


def _design(root, preset, out, *, planning=False):
    threads = 1 if sys.platform == "linux" else THREADS
    scene, protocol, splits = versioned_native_inputs.read_design(root, preset)
    capacity = read(root / preset["capacity_config"])
    require(capacity["scene_id"] == scene["id"], "Capacity scene mismatch")
    _spillback_thresholds(capacity["queue_storage"])
    archive = root / preset["native_archive"]
    model = archive / "model/controls.mm"
    controls_present = model.is_file() and (archive / "release.json").is_file()
    controls = None
    if controls_present:
        controls = read(archive / "release.json")
        require(
            sha(model) == read(model.parent / "build_files.json")[model.name]
            and controls["native_threads"] in (threads, THREADS)
            and controls["layout"]["id"] == capacity["control_layout_id"],
            "Changed native control model or layout",
        )
        versioned_native_inputs.verify_control_layout(root, scene, controls)
    elif not planning:
        raise ValueError(f"Missing native control archive: {archive}")

    scene_eff = (
        {**scene, "model": str(model), "model_sha256": sha(model), "simulation_threads": threads}
        if controls_present
        else {**scene, "simulation_threads": threads}
    )
    placement = (
        resident_placement.policy(model)
        if controls_present and preset["initial_resident_method"] == resident_placement.METHOD
        else None
    )
    geometry = read(root / scene["geometry"])

    if preset["mode"] == "phase_diagram_2d":
        cal_by_id = {h["id"]: h for h in splits["calibration"]}
        require(preset["anchor_history_id"] in cal_by_id,
                "Phase diagram anchor_history_id must belong to the calibration split")
        anchor = cal_by_id[preset["anchor_history_id"]]
        spec, axis_names, points = _phase_points(protocol)
        valid_actions = {a["id"] for a in scene["actions"]}
        require(set(spec["action_pair"]) <= set(preset["actions"]) <= valid_actions,
                "Phase diagram actions must cover action_pair within registered scene actions")
        all_seeds = {
            s
            for rows in splits.values()
            for h in rows
            for s in (h["history_seed"], *h["search_seeds"], *h["certification_seeds"], *h["evaluation_seeds"])
        }
        require(preset["phase_seed"] not in all_seeds, "phase_seed overlaps a registered history seed")
        longest_arm = max(preset["actions"], key=len)
        paths = [
            _phase_point_folder(out, pt["id"]) / "native" / anchor["id"] / str(preset["phase_seed"]) / longest_arm
            for pt in points
        ]
        longest = _check_paths(paths)
        return {
            "schema": 2,
            "benchmark": BENCHMARK,
            "mode": preset["mode"],
            "preset": preset,
            "scene": scene_eff,
            "capacity": capacity,
            "protocol": protocol,
            "layout": controls["layout"] if controls else None,
            "resident_placement": placement,
            "anchor_history": {k: anchor[k] for k in ("id", "split", "history_seed", "demand")},
            "axis_names": axis_names,
            "action_pair": list(spec["action_pair"]),
            "actions": list(preset["actions"]),
            "points": points,
            "planned_native_branches": len(points) * len(preset["actions"]),
            "planned_people_mmdb_max_chars": longest,
            "native_control_archive_present": controls_present,
            "formal_benchmark_allowed": False,
            "included_in_main_denominator": False,
        }

    # mode == "ood_west_closure"
    ood_spec = protocol["special"]["ood"]
    require(
        ood_spec["closed_link"] == "western_bypass"
        and ood_spec["remaining_alternate_link"] == "eastern_bypass"
        and ood_spec["training_overlap_allowed"] is False,
        "Invalid Itaewon OOD protocol spec",
    )
    topology_audit = _audit_west_bypass_closure(geometry, ood_spec)
    ood_rows = sorted(splits["ood"], key=lambda h: h["id"])
    cal_families = {h["family"] for h in splits["calibration"]} | {h["family"] for h in splits["validation"]}
    require(all(h["family"] not in cal_families for h in ood_rows), "OOD family overlaps Track A")
    if preset["active_histories"] is not None:
        wanted = set(preset["active_histories"])
        require(wanted <= {h["id"] for h in ood_rows}, "Unknown OOD history in active_histories")
        ood_rows = [h for h in ood_rows if h["id"] in wanted]
    pool_size = (
        1 if preset["smoke_centre_only"]
        else (preset["pool_size_override"] if preset["pool_size_override"] is not None else protocol["pool_size"])
    )
    orders = preset["certification_orders"]
    longest_arm = max((a["id"] for a in scene["actions"]), key=len)
    paths = []
    enrolled = []
    for h in ood_rows:
        hid = h["id"]
        streams = {
            role: [
                1 + int(digest({"namespace": protocol["draw_namespace"], "track": "ood_west_closure",
                                "split": "ood", "record": hid, "role": role, "index": i})[:15], 16) % (2**31 - 1)
                for i in range(protocol["random_streams"][role])
            ]
            for role in ("search", "label_certification", "final_evaluation")
        }
        if not preset["smoke_centre_only"]:
            paths.append(out / "prefixes" / hid)
        for o in range(orders):
            seed = streams["label_certification"][o]
            grp = _ood_world_folder(out, hid, o, pool_size - 1)
            paths.append(scoring.native_path(grp, hid, seed, longest_arm))
        enrolled.append({
            "id": hid,
            "split": "ood",
            "family": h["family"],
            "network_variant": h["demand"]["network_variant"],
            "streams": streams,
            "history": {k: h[k] for k in ("id", "history_seed", "demand")},
        })
    longest = _check_paths(paths)
    prefix_present = False
    if preset["prefix_archive"]:
        pp = root / preset["prefix_archive"]
        if pp.suffix != ".json":
            pp /= "release.json"
        prefix_present = pp.is_file() and (pp.parent / "development_compatibility.json").is_file()
    return {
        "schema": 2,
        "benchmark": BENCHMARK,
        "mode": preset["mode"],
        "preset": preset,
        "scene": scene_eff,
        "capacity": capacity,
        "protocol": {**protocol, "pool_size": pool_size},
        "layout": controls["layout"] if controls else None,
        "resident_placement": placement,
        "closed_links": [ood_spec["closed_link"]],
        "topology_audit": topology_audit,
        "ood_histories": enrolled,
        "pool_size": pool_size,
        "certification_orders": orders,
        "planned_native_branches": len(enrolled) * orders * pool_size * len(scene["actions"]),
        "planned_people_mmdb_max_chars": longest,
        "native_control_archive_present": controls_present,
        "prefix_evidence_present": prefix_present,
        "formal_benchmark_allowed": False,
        "included_in_main_denominator": False,
    }


def _summary(design):
    base = {
        "preset_id": design["preset"]["id"],
        "benchmark": BENCHMARK,
        "mode": design["mode"],
        "planned_native_branches": design["planned_native_branches"],
        "planned_people_mmdb_max_chars": design["planned_people_mmdb_max_chars"],
        "threads_per_branch": design["scene"].get("simulation_threads", THREADS),
        "max_workers": urban_wine.DEFAULT_WINE_WORKERS if sys.platform == "linux" else MAX_WORKERS,
        "native_control_archive_present": design["native_control_archive_present"],
        "formal_benchmark_allowed": False,
        "included_in_main_denominator": False,
    }
    if design["mode"] == "phase_diagram_2d":
        base.update(
            anchor_history_id=design["anchor_history"]["id"],
            axis_names=design["axis_names"],
            grid_points=len(design["points"]),
            actions=design["actions"],
            action_pair=design["action_pair"],
        )
    else:
        base.update(
            ood_histories=len(design["ood_histories"]),
            history_ids=[r["id"] for r in design["ood_histories"]],
            pool_size=design["pool_size"],
            certification_orders=design["certification_orders"],
            closed_links=design["closed_links"],
            topology_audit=design["topology_audit"],
            smoke_centre_only=design["preset"]["smoke_centre_only"],
            prefix_evidence_present=design["prefix_evidence_present"],
        )
    return base


def _macro_phase_preview(root, design):
    """Zero-native macro screening preview of the 2D phase diagram."""
    from ..methods.assessment.paper_b_v2.adapters.itaewon import FEATURES, V21, ItaewonSceneAdapter
    from ..methods.assessment.paper_b_v2.contracts import BenchmarkTask, ObservationPacket, WorldState

    adapter = ItaewonSceneAdapter(root, scene_id=V21)
    h = design["anchor_history"]
    demand = h["demand"]
    bounds = {k: tuple(v) for k, v in design["protocol"]["feature_bounds"].items()}
    worlds = tuple(
        WorldState(
            idx,
            {k: float(pt["state"][k]) for k in FEATURES},
            tuple(float(pt["state"][k]) for k in FEATURES),
            0.0,
        )
        for idx, pt in enumerate(design["points"])
    )
    task = BenchmarkTask(
        scene_id=V21,
        history_id=h["id"],
        actions=tuple(a["id"] for a in design["scene"]["actions"]),
        hurdles={a["id"]: float(a["activation_hurdle"]) for a in design["scene"]["actions"]},
        epsilon_loss=0.0,
        tau_cond=float(design["protocol"]["tau_cond"]),
        observation=ObservationPacket(design["protocol"]["issue_s"], (), FEATURES, bounds),
        pool=worlds,
        search_seeds=(design["preset"]["phase_seed"],),
        certification_seeds=(design["preset"]["phase_seed"] + 1,),
        budget=0,
        metadata={"macro_demand": demand["future_forecast"], "macro_preissue": demand["preissue"]},
    )
    a1, a2 = design["action_pair"]
    cells = []
    counts = {"u0_safe": 0, f"{a1}_wins": 0, f"{a2}_wins": 0, "both_unsafe": 0, "tie": 0}
    for pt, w in zip(design["points"], worlds, strict=True):
        out = {arm: adapter.predict_macro(task, w, arm) for arm in design["actions"]}
        u0_safe = out["u0"].margin <= 0.0 if "u0" in out else False
        s1, s2 = out[a1].margin <= 0.0, out[a2].margin <= 0.0
        if u0_safe:
            counts["u0_safe"] += 1
        if s1 and not s2:
            winner = a1
            counts[f"{a1}_wins"] += 1
        elif s2 and not s1:
            winner = a2
            counts[f"{a2}_wins"] += 1
        elif s1 and s2:
            if out[a1].J < out[a2].J:
                winner = a1
                counts[f"{a1}_wins"] += 1
            elif out[a2].J < out[a1].J:
                winner = a2
                counts[f"{a2}_wins"] += 1
            else:
                winner = "tie"
                counts["tie"] += 1
        else:
            winner = "none_safe"
            counts["both_unsafe"] += 1
        cells.append({
            "id": pt["id"],
            "i": pt["i"],
            "j": pt["j"],
            "state": pt["state"],
            "macro_winner": winner,
            "macro_margins": {arm: round(out[arm].margin, 5) for arm in design["actions"]},
            "macro_J": {arm: round(out[arm].J, 2) for arm in design["actions"]},
        })
    return {
        "native_runs": 0,
        "summary_counts": counts,
        "has_both_winners": counts[f"{a1}_wins"] > 0 and counts[f"{a2}_wins"] > 0,
        "grid_points": len(cells),
    }


def _centre_state(history, bounds):
    forecast = history["demand"]["future_forecast"]
    return {
        "north_blind_stock_people": round(0.5 * sum(bounds["north_blind_stock_people"]), 2),
        "north_residual_dwell_s": round(0.5 * sum(bounds["north_residual_dwell_s"]), 2),
        "station_pulse_people": float(forecast["station_pulse_people"]["point"]),
        "station_share_to_north_west": float(forecast["station_share_to_north_west"]["point"]),
        "south_horizontal_rate_multiplier": 1.0,
    }


def _run_ood(root, out, design, workers):
    """Execute OOD west-bypass-closed native branches and seal compact scores."""
    scene, protocol, layout = design["scene"], design["protocol"], design["layout"]
    actions = [a["id"] for a in scene["actions"]]
    placement = design["resident_placement"]
    closed_links = tuple(design["closed_links"])
    bounds = protocol["feature_bounds"]
    reg_digest = digest(design)
    parent = read(root / design["preset"]["acceptance_preset"])
    controls = read(root / design["preset"]["native_archive"] / "release.json")
    scoring_settings = {
        **calibration_v2_probe._scoring_settings(root, design["preset"], parent, scene, protocol, controls),
        "facility_exceedance_summary": True,
    }
    count = 0
    for row in design["ood_histories"]:
        hid = row["id"]
        if design["preset"]["smoke_centre_only"]:
            worlds = [{"state": _centre_state(row["history"], bounds), "distance": 0.0}]
        else:
            raise ValueError("Full OOD pool generation requires registered prefix operator evaluation in Phase 4")
        for order in range(design["certification_orders"]):
            seed = row["streams"]["label_certification"][order]
            for member, world in enumerate(worlds):
                score_path = out / "scores" / hid / f"o{order}" / f"w{member}.json"
                binding = {
                    "registration_sha256": reg_digest,
                    "history_id": hid,
                    "order": order,
                    "member": member,
                    "seed": seed,
                    "closed_links": list(closed_links),
                    "world_sha256": digest(world),
                }
                if score_path.is_file():
                    count += 1
                    continue
                folder = _ood_world_folder(out, hid, order, member)
                marker = folder / "owner.json"
                freeze(marker, binding)

                def run_action(action):
                    branch = folder / "native" / hid / str(seed) / action["id"]
                    job = urban_native_controls.branch_job(
                        root, branch, scene, protocol, row["history"],
                        {"id": f"w{member}", **world["state"]}, seed, layout, action,
                    )
                    job["closed_links"] = list(closed_links)
                    if placement is not None:
                        job = resident_placement.prepare_job(job, placement)
                    return action["id"], nbank._run_branch(branch, job, placement)

                if sys.platform == "linux":
                    receipts = {}
                    lock = threading.Lock()

                    def wine_task(action):
                        arm, rec = run_action(action)
                        with lock:
                            receipts[arm] = rec

                    if workers > urban_wine.DEFAULT_WINE_WORKERS:
                        urban_wine.run_pool(workers, wine_task, scene["actions"], slot_limit=workers)
                    else:
                        urban_wine.run_pool(workers, wine_task, scene["actions"])
                else:
                    with ThreadPoolExecutor(max_workers=workers) as ex:
                        receipts = dict(ex.map(run_action, scene["actions"]))

                for arm, rec in receipts.items():
                    require(rec["receipt"]["closed_entries"].get(closed_links[0], 0) == 0,
                            f"Closed link {closed_links[0]} crossed in {hid}/{arm}")

                inputs = (scene, protocol, None, layout, design["capacity"],
                          {hid: {"state": world["state"]}}, {"scoring": scoring_settings})
                group = scoring._score_group(folder, inputs, row["history"], seed, {"ood": reg_digest},
                                             expected_closed_links=closed_links)
                data = {"binding": binding, "group": group, "receipts": receipts}
                freeze(score_path, {**data, "content_sha256": digest(data)})
                if protocol.get("retain_transient_native") is False and folder.exists():
                    shutil.rmtree(folder)
                count += 1
    return count


def command(args, preset):
    preset = versioned_native_inputs.archive_override(args, preset)
    default_workers = urban_wine.DEFAULT_WINE_WORKERS if sys.platform == "linux" else MAX_WORKERS
    worker_ceiling = urban_wine.MAX_WINE_WORKERS if sys.platform == "linux" else MAX_WORKERS
    require(
        args.stage in STAGES
        and (args.workers is None or (type(args.workers) is int and 1 <= args.workers <= worker_ceiling))
        and all(getattr(args, k, None) is None for k in ("initializer", "assessment", "policy", "bank_dir", "frozen_workspace")),
        "Use Itaewon special stages without overrides within the host worker limit",
    )
    preset = validate_preset(preset)
    root = args.workspace.resolve()
    require(args.stage in ("plan", "diagnose") or args.out is not None, "Supply --out outside artifacts/")
    out = ((args.out or root / "v21").resolve() / preset["id"]).resolve()
    require(not out.is_relative_to((root / "artifacts").resolve()), "Keep Itaewon special outputs outside artifacts/")
    require(not out.is_relative_to((root / "native_banks").resolve()),
            "Keep versioned Itaewon special outputs outside frozen native_banks/")
    design = _design(root, preset, out, planning=args.stage in ("plan", "diagnose"))
    summary = _summary(design)
    if args.stage == "plan":
        return summary
    if args.stage == "diagnose":
        require(args.workers is None, "diagnose does not use native workers")
        if design["mode"] == "phase_diagram_2d":
            return {**summary, "macro_preview": _macro_phase_preview(root, design)}
        return {**summary, "ood_preflight_pass": bool(design["topology_audit"]["detour_uses_alternate"])}
    registration = out / "registration.json"
    with exclusive(out):
        if args.stage == "register":
            freeze(registration, design)
            return {**summary, "registration": str(registration)}
        require(registration.is_file() and digest(read(registration)) == digest(design),
                "Register the exact Itaewon special design before run/evaluate")
        if args.stage == "run":
            workers = args.workers or default_workers
            if design["mode"] == "ood_west_closure":
                count = _run_ood(root, out, design, workers)
                return {**summary, "scored_world_groups": count}
            raise ValueError("phase_diagram_2d native collection is scheduled in Phase 4")
        scores = sorted((out / "scores").rglob("w*.json")) if (out / "scores").is_dir() else []
        return {**summary, "sealed_score_files": len(scores)}
