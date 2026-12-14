"""Hong Kong Lan Kwai Fong Track A: 5D continuous latent space, prefix calibration, and bank."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path
import sys

from ...evaluation import lkf_replay
from ...evaluation import monotone_certification as mcert
from ...evaluation import urban_prefix_calibration as upc
from ...evaluation.urban_oracle_v2 import classify_panel_v2
from ...observations.urban_compatibility import compatible_pool
from ...orchestration.native_capacity import MAX_WORKERS, THREADS, reserve_workers
from ...orchestration.wine_throughput import win
from ...provenance import digest, exclusive, freeze, read, sha
from ...simulation import lkf_control_geometry, lkf_scene, massmotion
from .. import lkf_track_b as lkf_b
from . import common

PACKAGE = Path(__file__).resolve().parents[2]
SDK_DIR = PACKAGE / "simulation"
WORKER = SDK_DIR / "lkf_gate1_sdk.py"
KEY = "CROWD_CONTROL_LKF_GATE1"
PRODUCTS = lkf_b.PRODUCTS


def _modulated_demand(history: dict, state: dict) -> dict:
    """Apply continuous pre-issue observability coupling for 4/5 latent dims (dwell stays strictly blind)."""
    demand = deepcopy(history["demand"])
    fc = demand["future_forecast"]
    stock = float(state["core_stock_people"])
    surge = float(state["entry_surge_multiplier"])
    share = float(state["uphill_lkf_share"])
    queen = float(state["queen_lateral_multiplier"])
    fc_surge = float(fc["entry_surge_multiplier"]["point"])
    fc_share = float(fc["uphill_lkf_share"]["point"])
    fc_queen = float(fc["queen_lateral_multiplier"]["point"])
    surge_ratio = surge
    up_ratio = share / 0.55
    ret_ratio = (1.0 - share) / 0.45
    queen_ratio = queen / max(0.25, fc_queen)
    stock_slope = float(demand.get("stock_preissue_slope", 0.14))

    pre = {}
    for route, segs in demand["preissue"].items():
        if route == "E1":
            scale = 0.25 + 0.75 * surge_ratio * up_ratio
            add = stock_slope * stock
        elif route == "W1":
            scale = 0.20 + 0.80 * surge_ratio * up_ratio
            add = 0.0
        elif route in ("N1", "S1"):
            scale = 0.20 + 0.80 * surge_ratio * ret_ratio
            add = 0.0
        elif route in ("Q_EN", "Q_NE"):
            scale = 0.25 + 0.75 * queen_ratio
            add = 0.0
        else:
            scale, add = 1.0, 0.0
        pre[route] = [[t0, t1, round(max(0.5, r * scale + add), 4)] for t0, t1, r in segs]

    return {
        "initial_core_people": int(demand["initial_core_people"]),
        "initial_alley_people": int(demand["initial_alley_people"]),
        "preissue": pre,
        "future": demand["future"],
    }


def population_track_a(
    scene: dict,
    layout: dict,
    history: dict,
    state: dict,
    seed: int,
    limits: dict,
    *,
    prefix_only: bool = False,
) -> dict:
    """Build causal 5D continuous LKF Track A roster + interior core residents."""
    mod_demand = _modulated_demand(history, state)
    pop = lkf_scene.build_roster(scene, layout, mod_demand, state, seed, limits)
    if prefix_only:
        issue_frame = int(scene["issue_s"]) * int(scene["fps"])
        roster = [r for r in pop["roster"] if r["arrival_frame"] < issue_frame]
        for idx, row in enumerate(roster):
            row["roster_index"] = idx
        releases = {
            str(r["roster_index"]): pop["resident_release_frames"][str(r["roster_index"])]
            for r in roster
            if r["initial"] and str(r["roster_index"]) in pop["resident_release_frames"]
        }
        return {"roster": roster, "resident_release_frames": releases}
    return pop


def build_job(
    root: Path,
    scene: dict,
    layout: dict,
    lines: dict,
    network,
    model_path: Path,
    model_sha: str,
    history: dict,
    state: dict,
    seed: int,
    limits: dict,
    action: dict,
    *,
    wine: bool,
    threads: int,
    prefix_only: bool = False,
) -> dict:
    path_fn = win if wine else str
    pop = population_track_a(scene, layout, history, state, seed, limits, prefix_only=prefix_only)
    fps = int(scene["fps"])
    issue = int(scene["issue_s"])
    frames = issue * fps if prefix_only else (issue + int(scene["evaluation_window"]["after_issue_s"])) * fps
    portals = lkf_b._portals(layout)
    sensors = [
        dict(
            id=s["id"],
            ref=s["ref"],
            public=(group == "public_sensors"),
            line=lines.get(s["ref"]),
        )
        for group in ("public_sensors", "verification_only_sensors")
        for s in scene["observations"][group]
    ]
    resident_nodes = {p["key"]: p["node"] for p in layout["extra_parts"] if p["role"] == "resident"}
    external = sorted(p["node"] for p in layout["base_parts"] if p["role"] == "portal")
    return dict(
        mode="gate1",
        source_dir=path_fn(SDK_DIR),
        model=path_fn(model_path),
        model_sha256=model_sha,
        geometry=path_fn(root / scene["geometry"]),
        geometry_sha256=scene["geometry_sha256"],
        simulation_threads=threads,
        seed=seed,
        fps=fps,
        issue_frame=issue * fps,
        stop_frame=(issue + int(scene["control_assumptions"]["control_duration_s"])) * fps,
        frames=frames,
        action=action,
        population=pop,
        population_sha256=digest(pop),
        resident_nodes=resident_nodes,
        external_nodes=external,
        endpoints=layout["endpoints"],
        portals=portals,
        sensors=sensors,
        routing=lkf_b.routing_tables(network, action, portals),
        sample_s=scene["observations"]["sample_s"],
        lags=scene["observations"]["base_latency_s"],
    )


def verify_prefix_branch(folder: Path, job: dict, scene: dict) -> dict:
    files = read(folder / "gate1_files.json")
    common.require(
        digest(read(folder / "gate1_job.json")) == digest(job)
        and set(files) == {*PRODUCTS, "gate1_receipt.json"}
        and all(sha(folder / k) == v for k, v in files.items()),
        f"Changed LKF prefix products at {folder}",
    )
    native = read(folder / "gate1_receipt.json")
    common.require(
        native["success"] is True
        and native["sqlite_quick_check"] == "ok"
        and native["max_mass_residual"] == 0
        and native["exit_errors"] == 0
        and native["route_audit_errors"] == 0
        and native["pending_at_initial_frame"] == 0
        and native["population_sha256"] == job["population_sha256"],
        f"Failed LKF prefix native audit at {folder}",
    )
    obs = read(folder / "observations.json")
    public = {s["id"] for s in scene["observations"]["public_sensors"]}
    common.require(
        obs["issue_time"] == scene["issue_s"]
        and {r["camera"] for r in obs["observations"]} == public
        and all(0 < r["observed_at"] <= r["available_at"] <= obs["issue_time"] for r in obs["observations"]),
        f"Invalid LKF public observation packet at {folder}",
    )
    return obs


def _run_jobs(jobs: list[tuple[Path, dict]], *, wine: bool, workers: int) -> None:
    def _one(item):
        folder, job = item
        if wine:
            from ...orchestration.lkf_wine import run_native
            return run_native(folder, job, PRODUCTS, WORKER, KEY)
        return massmotion.run_native_job(folder, job, PRODUCTS, WORKER, KEY)

    if wine:
        from ...orchestration.lkf_wine import DEFAULT_WINE_WORKERS, run_pool
        if workers > DEFAULT_WINE_WORKERS:
            run_pool(workers, _one, jobs, slot_limit=workers)
        else:
            run_pool(workers, _one, jobs)
    else:
        with reserve_workers(workers, THREADS), ThreadPoolExecutor(max_workers=workers) as pool:
            list(pool.map(_one, jobs))


def command(args, preset: dict) -> dict:
    root = args.workspace.resolve()
    out = ((args.out or root / "native_banks") / preset["id"]).resolve()
    scene = read(root / preset["scene_config"])
    raw_layout = read(root / preset["layout_config"])
    protocol = read(root / preset["protocol"])
    document = read(root / preset["histories_file"])
    active_splits = tuple(preset.get("active_splits", ("calibration", "validation")))
    enrolled = common.validate_and_enroll(document, protocol, active_splits=active_splits)

    common.require(
        sha(root / scene["model"]) == scene["model_sha256"]
        and sha(root / scene["geometry"]) == scene["geometry_sha256"],
        "Frozen LKF asset SHA mismatch",
    )
    geo = read(root / scene["geometry"])
    layout = lkf_control_geometry.compile_layout(geo, raw_layout)
    lines = lkf_replay.flow_lines(scene, layout)
    network, routes = lkf_scene.validate_network(scene, geo, layout)
    limits = lkf_scene.stop_limits(scene, routes)
    wine = sys.platform == "linux"
    threads = 1 if wine else THREADS
    workers = args.workers or (24 if wine else MAX_WORKERS)
    mode = preset["stage_mode"]

    if mode == "prefix_calibration":
        stock_levels = list(preset["stock_levels_people"])
        dwell_s = float(preset["remaining_dwell_s"])
        n_seeds = int(preset.get("seeds_per_level", 2))
        cal_histories = enrolled["splits"]["calibration"]
        planned_paths = [
            out / "p" / h["id"] / f"s{si}_o{oi}" / "people.mmdb"
            for h in cal_histories
            for si in range(len(stock_levels))
            for oi in range(n_seeds)
        ]
        longest = common.check_mmdb_paths(planned_paths)
        # Dry-verify all 40 populations build cleanly within limits
        for h in cal_histories:
            fc = h["demand"]["future_forecast"]
            for stock in stock_levels:
                state = {
                    "core_stock_people": int(stock),
                    "core_residual_dwell_s": dwell_s,
                    "entry_surge_multiplier": float(fc["entry_surge_multiplier"]["point"]),
                    "uphill_lkf_share": float(fc["uphill_lkf_share"]["point"]),
                    "queen_lateral_multiplier": float(fc["queen_lateral_multiplier"]["point"]),
                }
                population_track_a(scene, layout, h, state, int(h["search_seeds"][0]), limits, prefix_only=True)
        summary = {
            "id": preset["id"],
            "adapter": "lkf_v3",
            "stage_mode": mode,
            "calibration_histories": len(cal_histories),
            "total_prefixes": len(planned_paths),
            "longest_mmdb_path": longest,
            "threads": threads,
            "workers": workers,
            "stratum_counts": enrolled["stratum_counts"],
            "route_audit_ok": len(routes) == len(scene["routes"]),
        }
        if args.stage == "plan":
            return summary
        with exclusive(out):
            # Build derived controls.mm once for this prefix bank
            design_stub = {
                "scene": scene,
                "layout": layout,
                "wine": wine,
                "sources": {
                    f"simulation/{k}.py": sha(SDK_DIR / f"{k}.py")
                    for k in ("lkf_control_geometry_sdk", "lkf_gate2_native", "urban_gate1_sdk")
                },
            }
            model_path, model_sha = lkf_b._model(root, out, design_stub, run=(args.stage in ("collect", "run")))
            u0 = next(a for a in scene["actions"] if a["id"] == "u0")
            items = []
            for h in cal_histories:
                fc = h["demand"]["future_forecast"]
                for si, stock in enumerate(stock_levels):
                    for oi in range(n_seeds):
                        seed = int(h["search_seeds"][oi])
                        state = {
                            "core_stock_people": int(stock),
                            "core_residual_dwell_s": dwell_s,
                            "entry_surge_multiplier": float(fc["entry_surge_multiplier"]["point"]),
                            "uphill_lkf_share": float(fc["uphill_lkf_share"]["point"]),
                            "queen_lateral_multiplier": float(fc["queen_lateral_multiplier"]["point"]),
                        }
                        folder = out / "p" / h["id"] / f"s{si}_o{oi}"
                        job = build_job(
                            root, scene, layout, lines, network, model_path, model_sha,
                            h, state, seed, limits, u0,
                            wine=wine, threads=threads, prefix_only=True,
                        )
                        items.append((folder, job, h["id"], seed, state))
            if args.stage in ("collect", "run"):
                _run_jobs([(folder, job) for folder, job, *_ in items], wine=wine, workers=workers)
            records = []
            for folder, job, hid, seed, state in items:
                packet = verify_prefix_branch(folder, job, scene)
                records.append({"history": hid, "seed": seed, "state": state, "packet": packet})
            forecasts = {h["id"]: h["demand"]["future_forecast"] for h in cal_histories}
            audit = common.fit_and_audit_prefixes(
                records,
                issue_s=int(scene["issue_s"]),
                bounds=protocol["feature_bounds"],
                forecasts=forecasts,
                stock_feature="core_stock_people",
                ridge=float(preset.get("ridge", 1e-4)),
                disc_shrinkage=float(preset.get("disc_shrinkage", 0.25)),
                identifiability_thresholds=preset.get("identifiability_thresholds"),
                pool_size=int(protocol["pool_size"]),
            )
            result = {**summary, **audit}
            freeze(out / "prefix_calibration.json", result)
            if args.stage in ("collect", "run") and protocol.get("retain_transient_native") is False:
                for folder, *_ in items:
                    db = folder / "people.mmdb"
                    if db.is_file():
                        db.unlink()
            return result

    if mode == "track_a_bank":
        n_pool = int(preset.get("pool_size_override") or protocol["pool_size"])
        n_orders = int(preset.get("certification_orders", 3))
        pruning = bool(preset.get("lossless_monotone_pruning", True))
        selected = enrolled["enrolled"]
        if preset.get("active_histories"):
            keep = set(preset["active_histories"])
            selected = [r for r in selected if r["id"] in keep]
        planned_paths = [
            out / "b" / r["id"] / f"o{o}" / f"w{w}" / a["id"] / "people.mmdb"
            for r in selected
            for o in range(n_orders)
            for w in range(n_pool)
            for a in scene["actions"]
        ]
        longest = common.check_mmdb_paths(planned_paths)
        summary = {
            "id": preset["id"],
            "adapter": "lkf_v3",
            "stage_mode": mode,
            "histories": len(selected),
            "pool_size": n_pool,
            "orders": n_orders,
            "actions": len(scene["actions"]),
            "total_branches": len(planned_paths),
            "longest_mmdb_path": longest,
            "lossless_monotone_pruning": pruning,
            "retain_transient_native": protocol["retain_transient_native"],
            "stratum_counts": enrolled["stratum_counts"],
        }
        if args.stage == "plan":
            return summary

        prefix_cal_path = root / preset["prefix_archive"] / "prefix_calibration.json"
        common.require(prefix_cal_path.is_file(), f"Missing calibrated LKF prefix operator: {prefix_cal_path}")
        cal_doc = read(prefix_cal_path)
        common.require(cal_doc.get("identifiability_passed") is True, "LKF prefix calibration failed Gate 4 identifiability")
        capacity = read(root / preset["capacity_config"])
        by_id = {h["id"]: h for split_rows in enrolled["splits"].values() for h in split_rows}
        action_map = {a["id"]: a for a in scene["actions"]}
        action_ids = [a["id"] for a in scene["actions"]]
        hurdles = {a["id"]: float(a["activation_hurdle"]) for a in scene["actions"]}
        u0 = action_map["u0"]
        issue_s = int(scene["issue_s"])
        noise_frac = float(protocol.get("pool_noise_fraction", 0.15))

        with exclusive(out):
            design_stub = {
                "scene": scene,
                "layout": layout,
                "wine": wine,
                "sources": {
                    f"simulation/{k}.py": sha(SDK_DIR / f"{k}.py")
                    for k in ("lkf_control_geometry_sdk", "lkf_gate2_native", "urban_gate1_sdk")
                },
            }
            model_path, model_sha = lkf_b._model(root, out, design_stub, run=(args.stage == "run"))
            replay_design = {"scene": scene, "capacity": capacity, "layout": layout, "lines": lines}
            history_reports = {}
            for rec in selected:
                hid = rec["id"]
                h = by_id[hid]
                fc = h["demand"]["future_forecast"]
                nom_state = {
                    "core_stock_people": int(round(fc["core_stock_people"]["point"])),
                    "core_residual_dwell_s": float(fc["core_residual_dwell_s"]["point"]),
                    "entry_surge_multiplier": float(fc["entry_surge_multiplier"]["point"]),
                    "uphill_lkf_share": float(fc["uphill_lkf_share"]["point"]),
                    "queen_lateral_multiplier": float(fc["queen_lateral_multiplier"]["point"]),
                }
                p_folder = out / "obs" / hid
                p_job = build_job(
                    root, scene, layout, lines, network, model_path, model_sha,
                    h, nom_state, int(h["history_seed"]), limits, u0,
                    wine=wine, threads=threads, prefix_only=True,
                )
                if args.stage == "run":
                    _run_jobs([(p_folder, p_job)], wine=wine, workers=1)
                packet = verify_prefix_branch(p_folder, p_job, scene)
                rows_obs = upc.summarize(packet, issue_s, noise=noise_frac, seed=int(h["history_seed"]))
                hist_cal = dict(cal_doc["calibration"])
                hist_cal["feature_bounds"] = common.forecast_domain_filtered(hist_cal["feature_bounds"], fc)
                pool = compatible_pool(rows_obs, issue_s, hist_cal, size=n_pool, seed=int(h["history_seed"]))
                worlds = [
                    {**(w["state"] if isinstance(w, dict) and "state" in w else w),
                     "core_stock_people": int(round((w["state"] if isinstance(w, dict) and "state" in w else w)["core_stock_people"]))}
                    for w in pool["worlds"]
                ]
                common.require(len(worlds) == n_pool, f"{hid}: compatible_pool returned {len(worlds)}/{n_pool} worlds")
                world_ids = list(range(n_pool))
                seeds = [int(s) for s in h["label_certification_seeds"][:n_orders]]

                observed: dict[tuple[int, str], dict[int, dict]] = {}
                for oi, seed in enumerate(seeds):
                    if oi == 0 or not pruning:
                        cells = [(wi, aid, seed) for wi in world_ids for aid in action_ids]
                    else:
                        cells = mcert.pending_cells_for_order(world_ids, action_ids, observed, seed)
                    batch = []
                    for wi, aid, s_val in cells:
                        folder = out / "b" / hid / f"o{oi}" / f"w{wi}" / aid
                        job = build_job(
                            root, scene, layout, lines, network, model_path, model_sha,
                            h, worlds[wi], s_val, limits, action_map[aid],
                            wine=wine, threads=threads, prefix_only=False,
                        )
                        batch.append((wi, aid, s_val, folder, job))
                    if args.stage == "run" and batch:
                        _run_jobs([(folder, job) for _, _, _, folder, job in batch], wine=wine, workers=workers)
                    by_world: dict[int, dict] = {}
                    replay_items = [
                        ((wi, aid, s_val), folder, job, layout, capacity, scene, False, wine)
                        for wi, aid, s_val, folder, job in batch
                    ]
                    if replay_items:
                        max_rep = min(workers, len(replay_items))
                        with ProcessPoolExecutor(max_workers=max_rep) as rep_pool:
                            for (wi, aid, s_val), replayed, compact in rep_pool.map(lkf_b._replay_task, replay_items):
                                score = {k: replayed[k] for k in ("margin", "J", "effective")}
                                observed.setdefault((wi, aid), {})[s_val] = score
                                entry = by_world.setdefault(wi, {"scores": {}, "facility_summaries": {}, "zone_metrics": {}, "receipts": {}})
                                entry["scores"][aid] = score
                                entry["facility_summaries"][aid] = replayed["facility_summaries"]
                                entry["zone_metrics"][aid] = {
                                    k: replayed[k] for k in ("peak_zone_people", "zone_person_s", "terminal_unserved")
                                }
                                entry["receipts"][aid] = compact
                    for wi, payload in by_world.items():
                        freeze(out / "scores" / hid / f"o{oi}" / f"w{wi}.json", {
                            "history_id": hid,
                            "split": rec["split"],
                            "source_stratum": rec["source_stratum"],
                            "order_index": oi,
                            "seed": seed,
                            "world_index": wi,
                            "state": worlds[wi],
                            **payload,
                        })
                    if args.stage == "run" and protocol.get("retain_transient_native") is False:
                        for _, _, _, folder, _ in batch:
                            db = folder / "people.mmdb"
                            if db.is_file():
                                db.unlink()

                pooled, prune_ledger = mcert.aggregate_pruned_panel(world_ids, action_ids, seeds, observed)
                cls = classify_panel_v2(pooled, action_ids, hurdles, 0, {}, protocol["tau_cond"], expected_worlds=n_pool)
                history_reports[hid] = {
                    "split": rec["split"],
                    "source_stratum": rec["source_stratum"],
                    "regime": cls["regime"],
                    "classification": cls,
                    "pruning_ledger": prune_ledger,
                }
                freeze(out / "history_summary" / f"{hid}.json", history_reports[hid])
                if args.stage == "run" and protocol.get("retain_transient_native") is False:
                    pdb = p_folder / "people.mmdb"
                    if pdb.is_file():
                        pdb.unlink()

            report = {**summary, "histories_evaluated": len(history_reports), "results": history_reports}
            freeze(out / "track_a_evaluation.json", report)
            return report

    raise ValueError(f"Unsupported LKF Track A stage_mode: {mode}")
