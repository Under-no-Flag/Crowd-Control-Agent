"""Hong Kong Lan Kwai Fong Track A: 5D continuous latent space, prefix calibration, and bank."""

from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from copy import deepcopy
from math import ceil, floor
from pathlib import Path
from random import Random

from ...evaluation import lkf_replay
from ...methods.assessment.paper_b_v2.adapters.lkf import FEATURES, LKFSceneAdapter
from ...orchestration import lkf_wine
from ...orchestration.native_capacity import MAX_WORKERS, THREADS, reserve_workers
from ...orchestration.wine_throughput import win
from ...provenance import digest, exclusive, freeze, read, sha
from ...simulation import lkf_control_geometry, lkf_scene, massmotion
from .. import lkf_track_b as lkf_b
from . import common
from . import phase3_core as core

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
            line=lines[s["ref"][6:]]["line"] if s["ref"].startswith("route_") else None,
        )
        for group in ("public_sensors", "verification_only_sensors")
        for s in scene["observations"][group]
    ]
    resident_nodes = {p["key"]: p["node"] for p in layout["extra_parts"] if p["role"] == "resident"}
    external = sorted(lkf_scene.EXTERNAL)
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
        lines=lines,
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
                population_track_a(
                    scene, layout, h, state, int(h["search_seeds"][0]), limits, prefix_only=True
                )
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
            model_path, model_sha = lkf_b._model(
                root, out, design_stub, run=(args.stage in ("collect", "run"))
            )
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
                            root,
                            scene,
                            layout,
                            lines,
                            network,
                            model_path,
                            model_sha,
                            h,
                            state,
                            seed,
                            limits,
                            u0,
                            wine=wine,
                            threads=threads,
                            prefix_only=True,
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
            result = {**summary, **audit, "route_crossings": True}
            freeze(out / "prefix_calibration.json", result)
            if args.stage in ("collect", "run") and protocol.get("retain_transient_native") is False:
                for folder, *_ in items:
                    db = folder / "people.mmdb"
                    if db.is_file():
                        db.unlink()
            return result

    adapter = LKFSceneAdapter(root, scene_id=TRACK_A)
    common.require(raw_layout == adapter.raw_layout, "Changed LKF layout")
    return core.command(
        args,
        preset,
        root,
        out,
        scene,
        protocol,
        enrolled,
        {},
        layout,
        workers,
        threads,
        adapter=adapter,
        driver=driver(),
    )


TRACK_A = "lkf_mode_b_v3_track_a_v1"


def hidden_truth_state(history, protocol, *, mode="drawn_in_forecast"):
    common.require(mode in ("nominal", "drawn_in_forecast"), "Unknown truth state mode")
    forecast = history["demand"]["future_forecast"]
    domain = common.forecast_domain_filtered(protocol["feature_bounds"], forecast)
    rng = Random(
        int(
            digest(
                dict(
                    namespace=protocol["draw_namespace"],
                    role="hidden_truth_state",
                    history_id=history["id"],
                    history_seed=history["history_seed"],
                )
            ),
            16,
        )
    )
    state = {}
    for name in FEATURES:
        lo, hi = domain[name]
        if mode == "nominal":
            value = forecast[name]["point"]
        elif name == "core_stock_people":
            value = rng.randint(ceil(lo), floor(hi))
        else:
            value = round(rng.uniform(lo, hi), 6)
        state[name] = int(round(value)) if name == "core_stock_people" else float(value)
        common.require(lo <= state[name] <= hi, f"Invalid truth feature {name}")
    return state


def build_lkf_benchmark_task(pool_doc, history, scene, protocol, adapter, *, noise, budget):
    demand = {
        k: history["demand"][k] for k in ("initial_core_people", "initial_alley_people", "preissue", "future")
    }
    return core.build_benchmark_task(
        pool_doc,
        history,
        scene,
        protocol,
        adapter,
        noise=noise,
        budget=budget,
        metadata={"track": "A", "demand": demand},
    )


def _prepare(ctx):
    design = dict(
        scene=ctx.scene,
        layout=ctx.layout,
        wine=sys.platform == "linux",
        sources={
            f"simulation/{k}.py": sha(SDK_DIR / f"{k}.py")
            for k in ("lkf_control_geometry_sdk", "lkf_gate2_native", "urban_gate1_sdk")
        },
    )
    # Reuse P1's verified model so separately authored UUIDs cannot change
    # the model hash between calibration, validation, truth and cache stages.
    model_archive = ctx.path("prefix_archive")
    with exclusive(model_archive):
        ctx.geometry["model"] = lkf_b._model(
            ctx.root, model_archive, design, run=not (model_archive / "m/build_files.json").exists()
        )
    evidence = dict(
        model_sha256=ctx.geometry["model"][1],
        layout_sha256=sha(ctx.path("layout_config")),
        worker_sha256=sha(WORKER),
    )
    freeze(ctx.out / "model_binding.json", evidence)
    if ctx.preset["stage_mode"] == "track_a_bank":
        path = ctx.path("prefix_archive") / "prefix_calibration.json"
        cal = read(path)
        common.require(
            cal["threads"] == ctx.threads and cal["identifiability_passed"] is True,
            "Incompatible LKF prefix operator",
        )
        ctx.geometry["operator"] = cal["calibration"]
        # The first P1 archive measured occupancy only. Keep its observation
        # operator paired with its original sensor channels on bank replay.
        ctx.geometry["route_crossings"] = cal.get("route_crossings", False)
        evidence["route_crossings"] = ctx.geometry["route_crossings"]
        evidence["prefix_calibration_sha256"] = sha(path)
    return evidence


def _operator(ctx, h):
    op = ctx.geometry["operator"]
    return dict(
        op,
        feature_bounds=common.forecast_domain_filtered(op["feature_bounds"], h["demand"]["future_forecast"]),
    )


def _job(ctx, hid, state, seed, aid, *, prefix_only=False):
    adapter = ctx.adapter
    action = next(a for a in ctx.scene["actions"] if a["id"] == aid)
    state = dict(state, core_stock_people=round(state["core_stock_people"]))
    return build_job(
        ctx.root,
        ctx.scene,
        ctx.layout,
        adapter.lines,
        adapter.network,
        *ctx.geometry["model"],
        ctx.histories[hid],
        state,
        seed,
        adapter.stop_limits,
        action,
        wine=sys.platform == "linux",
        threads=ctx.threads,
        prefix_only=prefix_only,
    )


def _run(folder, job):
    run = lkf_wine.run_native if sys.platform == "linux" else massmotion.run_native_job
    run(folder, job, PRODUCTS, WORKER, KEY)


def _prefix(ctx, h):
    state = hidden_truth_state(h, ctx.protocol, mode=ctx.preset["truth_state_mode"])
    folder = ctx.out / "obs" / h["id"]
    job = _job(ctx, h["id"], state, h["history_seed"], "u0", prefix_only=True)
    if not ctx.geometry["route_crossings"]:
        for sensor in job["sensors"]:
            sensor["line"] = None
    _run(folder, job)
    return verify_prefix_branch(folder, job, ctx.scene)


def _replay(item):
    _, result, receipt = lkf_b._replay_task(item)
    score = {k: result[k] for k in ("margin", "J", "effective")}
    audit = {k: result[k] for k in ("peak_zone_people", "zone_person_s", "terminal_unserved")}
    return score, receipt, result["facility_summaries"], audit


def _item(ctx, folder, job):
    return None, folder, job, ctx.layout, ctx.adapter.capacity, ctx.scene, False, sys.platform == "linux"


def _batch(ctx, jobs):
    _run_jobs(jobs, wine=sys.platform == "linux", workers=ctx.workers)
    with ProcessPoolExecutor(max_workers=min(len(jobs), ctx.workers)) as pool:
        return list(pool.map(_replay, (_item(ctx, *pair) for pair in jobs)))


def run_native(ctx, folder, job):
    return _run(folder, job)


def replay_task(ctx, folder, job, _):
    return _replay, (_item(ctx, folder, job),)


def _cell(ctx, folder, job):
    _run(folder, job)
    return _replay(_item(ctx, folder, job))


def expected_facilities(ctx):
    area = ctx.scene["zones"]["A"]
    return sorted(
        [
            (name, m)
            for group in ("routes", "slope_turn_floors", "flat_merge_floors")
            for name in area[group]
            for m in ("density_people_m2", "low_speed_m_s")
        ]
        + [(name, "rolling_flow_people_min_m") for name in area["routes"]]
        + [(name, "spillback_people") for name in ctx.adapter.layout["queues"]]
    )


def verify_receipt(receipt, seed, aid, threads, roster, platform):
    native = receipt["receipt"]
    core.verify_process(receipt, seed, threads, platform)
    common.require(
        native["action"] == aid
        and native["population_sha256"] == roster
        and native["pending_at_initial_frame"] == native["max_mass_residual"] == native["exit_errors"] == 0
        and native["native_database_sha256"] == receipt["products"]["people.mmdb"]
        and native["public_observation_sha256"] == receipt["products"]["observations.json"],
        "Invalid LKF native receipt",
    )


def driver():
    return core.SceneDriver(
        "lkf",
        build_lkf_benchmark_task,
        hidden_truth_state,
        verify_receipt,
        expected_facilities,
        _job,
        _batch,
        _cell,
        lambda n: core.executor(lkf_wine, n),
        _prepare,
        _prefix,
        _operator,
        run_native=run_native,
        replay_task=replay_task,
    )
