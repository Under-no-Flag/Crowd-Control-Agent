"""Shanghai Bund v2.041 R4 Track A: 5D latent space, 6-stair OOD, and 5.2 (c, T) phase grid."""

from __future__ import annotations

import csv
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from functools import lru_cache
from math import ceil, floor
from pathlib import Path
from random import Random

import numpy as np
import shapely as sh

from ...analysis.facility_exceedance import facility_record
from ...evaluation.waterfront import audit, measures
from ...evaluation.waterfront import crossing as replay
from ...methods.assessment.paper_b_v2.adapters.bund import (
    FEATURES,
    PUBLIC_CAMERAS,
    TRACK_A,
    BundSceneAdapter,
)
from ...orchestration import fuzimiao_wine
from ...orchestration.native_capacity import MAX_WORKERS, THREADS, reserve_workers
from ...provenance import digest, exclusive, freeze, read, sha
from ...simulation.waterfront import crossing, demand, geometry, population, rules
from ..waterfront import runner as backend
from . import common
from . import phase3_core as core

OOD_CLOSED_STAIRS = ("Stair05", "Stair06", "Stair08")
FPS = 5


def _load_r4_network(root: Path, preset: dict):
    sources = [root / "config/geometry" / f for f in ("bund_behavior_layout.json", "bund_v2041_surfaces.json")]
    net, polys = geometry.compile_network(*map(read, sources), revision=4)
    model = (root / preset["model"]).resolve()
    common.require(model.is_file() and sha(model) == preset["model_sha256"], "Frozen Bund R4 model SHA mismatch")
    targets = demand.targets(polys, revision=4)
    return net, polys, targets, model


def _verify_ood_connectivity(net: dict, closed_stair: str) -> dict:
    """Verify closing one stair preserves full connectivity across Bund upper/lower corridors."""
    common.require(closed_stair in net["edges"], f"Unknown Bund OOD stair: {closed_stair}")
    # Build undirected adjacency over floors excluding closed_stair
    adj: dict[str, set[str]] = {}
    for name, edge in net["edges"].items():
        if name == closed_stair:
            continue
        a, b = edge["ends"]
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    seen = set()
    stack = ["NJ_Ground"]
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        stack.extend(adj.get(cur, ()) - seen)
    required = {"NJ_Ground", "RiverRoad", "LowerPromenade", "MainPlatform", "Landing09", "PromenadeSouth"}
    common.require(required <= seen, f"Closing {closed_stair} disconnects Bund core floors: {required - seen}")
    return {"closed_stair": closed_stair, "connected_core_floors": len(required), "all_connected": True}


def _phase_2d_cells(preset: dict) -> list[dict]:
    c_vals = list(preset["axes"]["eastbound_people"])
    t_vals = list(preset["axes"]["crossing_window_s"])
    west_fixed = int(preset["fixed"]["westbound_people"])
    cells = []
    for ci, c_val in enumerate(c_vals):
        for ti, t_val in enumerate(t_vals):
            cells.append({
                "id": f"c{ci:02d}_t{ti:02d}",
                "eastbound_people": int(c_val),
                "westbound_people": west_fixed,
                "crossing_window_s": int(t_val),
                "world": [int(c_val), west_fixed, 0, int(t_val)],
            })
    return cells


def command(args, preset: dict) -> dict:
    root = args.workspace.resolve()
    out = ((args.out or root / "native_banks") / preset["id"]).resolve()
    net, polys, targets, model = _load_r4_network(root, preset)
    wine = sys.platform == "linux"
    threads = 1 if wine else THREADS
    workers = args.workers or (24 if wine else MAX_WORKERS)
    mode = preset["stage_mode"]

    if mode == "phase_2d":
        cells = _phase_2d_cells(preset)
        actions = tuple(preset["actions"])
        planned_paths = [out / "g" / c["id"] / a / "people.mmdb" for c in cells for a in actions]
        longest = common.check_mmdb_paths(planned_paths)
        summary = {
            "id": preset["id"],
            "adapter": "bund_v2041_r4",
            "stage_mode": mode,
            "model_sha256": preset["model_sha256"],
            "grid_shape": [len(preset["axes"]["eastbound_people"]), len(preset["axes"]["crossing_window_s"])],
            "cells": len(cells),
            "actions": list(actions),
            "total_branches": len(planned_paths),
            "longest_mmdb_path": longest,
            "retain_transient_native": bool(preset.get("retain_transient_native", False)),
            "formal_benchmark_allowed": False,
            "included_in_main_denominator": False,
        }
        if args.stage == "plan":
            return summary
        seed = int(preset["seed"])
        initial = crossing.residents(polys, seed)
        worlds = [c["world"] for c in cells]
        routes, lag = crossing.screen(net, polys, targets, initial, worlds)
        orders = {a: crossing.orders(routes, a) for a in actions}
        template = dict(
            mode="gate1",
            model=backend.native_path(model),
            model_sha256=preset["model_sha256"],
            sdk_dir=backend.native_path(backend.SIM),
            fps=5,
            prefix=30,
            duration=int(preset.get("duration_s", 1200)),
            simulation_threads=threads,
            seed=seed,
            channels=demand.CHANNEL,
            targets=targets,
            edges=net["edges"],
        )
        jobs = {
            f"g/{c['id']}/{a}": dict(template, action=a, rows=crossing.roster(initial, c["world"]), orders=orders[a])
            for c in cells
            for a in actions
        }
        with exclusive(out):
            freeze(out / "phase_2d_plan.json", {**summary, "approach_m": lag, "routes": digest(routes)})
            if args.stage == "run":
                def branch(key):
                    native = fuzimiao_wine.run_native if wine else backend.massmotion.run_native_job
                    native(out / key, jobs[key], backend.PRODUCTS, backend.SIM / "native_sdk.py", backend.KEY)

                w = min(len(jobs), workers)
                if wine:
                    if w > fuzimiao_wine.DEFAULT_WINE_WORKERS:
                        fuzimiao_wine.run_pool(w, branch, jobs, slot_limit=w)
                    else:
                        fuzimiao_wine.run_pool(w, branch, jobs)
                else:
                    with reserve_workers(w, THREADS), ThreadPoolExecutor(max_workers=w) as pool:
                        list(pool.map(branch, jobs))
            audited = {}
            stalled = []
            for key, job in jobs.items():
                res, _, _ = audit.verify(out / key, job, backend.PRODUCTS)
                clean = res["failed"] == 0 and res["alive"] == 0 and res["outside"] == 0 and not any(res["anomalies"].values())
                if not clean:
                    stalled.append(key)
                audited[key] = {"exits": res["exits"], "failed": res["failed"], "travel_s": res["travel_s"], "clean": clean}
            report = {**summary, "all_clean": len(stalled) == 0, "stalled_branches": stalled, "branches_audit": audited}
            freeze(out / "phase_2d_audit.json", report)
            if args.stage == "run" and preset.get("retain_transient_native") is False:
                for key in jobs:
                    db = out / key / "people.mmdb"
                    if db.is_file():
                        db.unlink()
            return report

    # Track A prefix_calibration / track_a_bank / ood_6stair planning & validation
    protocol = read(root / preset["protocol"])
    document = read(root / preset["histories_file"])
    active_splits = tuple(preset.get("active_splits", ("calibration", "validation")))
    enrolled = common.validate_and_enroll(document, protocol, active_splits=active_splits)

    if mode == "ood_6stair":
        ood_histories = enrolled["splits"]["ood"]
        ood_checks = [_verify_ood_connectivity(net, h["demand"]["closed_stair"]) for h in ood_histories]
        n_pool = int(preset.get("pool_size_override") or protocol["pool_size"])
        n_orders = int(preset.get("certification_orders", 3))
        actions = tuple(preset.get("actions", crossing.MENU))
        planned_paths = [
            out / "o" / h["id"] / f"o{o}" / f"w{w}" / a / "people.mmdb"
            for h in ood_histories
            for o in range(n_orders)
            for w in range(n_pool)
            for a in actions
        ]
        longest = common.check_mmdb_paths(planned_paths)
        return {
            "id": preset["id"],
            "adapter": "bund_v2041_r4",
            "stage_mode": mode,
            "model_sha256": preset["model_sha256"],
            "ood_histories": len(ood_histories),
            "closed_stairs_verified": sorted({c["closed_stair"] for c in ood_checks}),
            "all_detours_connected": all(c["all_connected"] for c in ood_checks),
            "pool_size": n_pool,
            "orders": n_orders,
            "actions": list(actions),
            "total_branches": len(planned_paths),
            "longest_mmdb_path": longest,
            "retain_transient_native": protocol["retain_transient_native"],
        }

    adapter = BundSceneAdapter(root, scene_id=TRACK_A)
    scene = read(root / preset["scene_config"])
    geo = dict(net=net, polys=polys, targets=targets, model=model)
    workers = args.workers if args.workers is not None else (48 if wine else MAX_WORKERS)
    common.require(
        set(protocol["feature_bounds"]) == set(FEATURES)
        and protocol["special"]["fk_upper_grid"]["cell_m"] == 5
        and protocol["issue_s"] == 180
        and protocol["sample_period_s"] == 10,
        "Changed Bund R4 observation or grid protocol",
    )
    if mode == "prefix_calibration":
        core.load_frozen_method_suite(
            root, preset["freeze_config"], expected_freeze_sha256=preset["expected_freeze_sha256"]
        )
        common.require(
            scene == adapter.scene
            and protocol == adapter.track_a_protocol
            and read(root / preset["capacity_config"]) == adapter.capacity,
            "Bund calibration configuration mismatch",
        )
        histories = {h["id"]: h for h in enrolled["splits"]["calibration"]}
        ctx = core.Stage(
            root, out, preset, scene, protocol, histories, geo, {}, workers, threads, adapter, driver()
        )
        return prefix_calibration(args, ctx)
    return core.command(
        args,
        preset,
        root,
        out,
        scene,
        protocol,
        enrolled,
        geo,
        {},
        workers,
        threads,
        adapter=adapter,
        driver=driver(),
    )


def hidden_truth_state(history, protocol, *, mode="drawn_in_forecast") -> dict[str, float]:
    common.require(mode in ("drawn_in_forecast", "nominal"), "Invalid Bund truth mode")
    forecast = history["demand"]["future_forecast"]
    domain = common.forecast_domain_filtered(protocol["feature_bounds"], forecast)
    rng = Random(
        int(
            digest(
                dict(
                    namespace=protocol["draw_namespace"],
                    role="hidden_truth_state",
                    history_id=history["id"],
                    history_seed=int(history["history_seed"]),
                )
            ),
            16,
        )
    )
    state = {}
    for name in FEATURES:
        lo, hi = domain[name]
        if mode == "nominal":
            value = float(forecast[name]["point"])
        elif name.endswith("_people"):
            value = float(rng.randint(ceil(lo), floor(hi)))
        else:
            value = round(rng.uniform(lo, hi), 6)
        common.require(lo <= value <= hi, f"Invalid Bund truth feature {name}")
        state[name] = value
    return state


@lru_cache(maxsize=4)
def _slots(upper, lower):
    """One-metre lattice around the frozen R4 groups, with disjoint upper slots."""
    used, slots = set(), []
    for group, floor_name, x, z, _, _ in population.GROUPS:
        if floor_name != geometry.UP:
            continue
        for i in range(x - 10, x + 11):
            for j in range(z - 10, z + 11):
                if (i, j) not in used and -78.3 <= j < 472.2 and upper.covers(sh.Point(i, j).buffer(0.95)):
                    used.add((i, j))
                    slots.append((group, i, j, "WT_north" if group in ("up4", "up5") else "WT_river"))
    strips = {}
    for name, x, z in (("apron", 34, 1), ("foot", 40, 20), ("north", 32, -61), ("south", 42, 111)):
        strips[name] = [
            (i, j)
            for i in range(x - 3, x + 4)
            for j in range(z - 2, z + 3)
            if lower.covers(sh.Point(i, j).buffer(0.95))
        ]
        common.require(len(strips[name]) >= 8, f"Insufficient lower approach space {name}")
    return slots, strips


def population_track_a(polys, targets, history, state, seed, protocol, *, prefix_only=False):
    prefix = protocol["issue_s"]
    cut = prefix * FPS
    spec = history["demand"]
    rates, forecast = spec["preissue"], spec["future_forecast"]
    win = spec["crossing_window_s"]
    stock, dwell, east, west, multiplier = (state[k] for k in FEATURES)
    stock = round(stock)
    rng = Random(seed)
    slots, strips = _slots(polys[geometry.UP], polys[geometry.LOW])
    rows = []

    def add(group, floor_name, x, z, goal, at, release, kind):
        rows.append(
            dict(
                group=group,
                origin=group,
                floor=floor_name,
                xyz=[x, geometry.LEVEL[floor_name], z],
                goal=goal,
                via=[],
                at=at,
                release=release,
                kind=kind,
            )
        )

    for group, x, z, goal in rng.sample(slots, stock):
        release = cut + round(dwell * (0.70 + 0.60 * rng.random()) * FPS)
        common.require(release > cut, "Noncausal resident release")
        add(group, geometry.UP, x, z, goal, 0, release, "upper")

    def crossings(name, count, start, seconds):
        for row in crossing.boundary(name, round(count), 0, seconds):
            row["at"] += start - population.CUT
            rows.append(row)

    def lower_flow(group, goal, count, start, seconds):
        positions = strips[group]
        for i in range(count):
            x, z = positions[i % len(positions)]
            at = start + (2 * i + 1) * seconds * FPS // (2 * count)
            add(group, geometry.LOW, x, z, goal, at, 0, "boundary")

    def lateral(start, seconds):
        count = round(rates["promenade_rate_people_min"] * multiplier * seconds / 60)
        lower_flow("north", "WT_river", (count + 1) // 2, start, seconds)
        lower_flow("south", "WT_north", count // 2, start, seconds)

    for name, count in (("east", east), ("west", west)):
        ratio = count / forecast[name + "bound_people"]["point"]
        crossings(name, rates[name + "_crossing_rate_people_min"] * ratio * prefix / 60, 0, prefix)
    apron = round(rates["stock_apron_slope"] * stock * prefix / 60)
    lower_flow("apron", "WT_b5", (apron + 1) // 2, 0, prefix)
    lower_flow("foot", "WT_park", apron // 2, 0, prefix)
    lateral(0, prefix)
    if not prefix_only:
        crossings("east", east, cut, win)
        crossings("west", west, cut, win)
        lateral(cut, win)
    common.require(all(r["goal"] in targets for r in rows), "Unregistered Bund target")
    return rows


def build_bund_benchmark_task(pool_doc, history, scene, protocol, adapter, *, noise, budget):
    demand_spec = history["demand"]
    return core.build_benchmark_task(
        pool_doc,
        history,
        scene,
        protocol,
        adapter,
        noise=noise,
        budget=budget,
        metadata=dict(
            track="A",
            crossing_window_s=demand_spec["crossing_window_s"],
            promenade_rate_people_min=demand_spec["preissue"]["promenade_rate_people_min"],
        ),
    )


def _prepare(ctx):
    geo = ctx.geometry
    evidence = dict(
        model_sha256=sha(geo["model"]),
        network_sha256=digest(geo["net"]),
        targets_sha256=digest(geo["targets"]),
        worker_sha256=sha(backend.SIM / "native_sdk.py"),
        rules_sha256=sha(backend.SIM / "rules.py"),
    )
    freeze(ctx.out / "model_binding.json", evidence)
    mode = ctx.preset["stage_mode"]
    if mode != "prefix_calibration":
        # Include every origin/goal pair, including the new lower promenade sources.
        h = next(iter(ctx.histories.values()))
        state = {k: hi for k, (_, hi) in ctx.protocol["feature_bounds"].items()}
        sample = population_track_a(geo["polys"], geo["targets"], h, state, 0, ctx.protocol)
        initial = [r for r in sample if r["group"] not in crossing.STRIPS]
        worlds = [(0, 0, 0, r["demand"]["crossing_window_s"]) for r in ctx.histories.values()]
        routes, _ = crossing.screen(geo["net"], geo["polys"], geo["targets"], initial, worlds)
        geo["orders"] = {a: crossing.orders(routes, a) for a in ctx.adapter.actions}
    if mode == "track_a_bank":
        path = ctx.path("prefix_archive") / "prefix_calibration.json"
        cal = read(path)
        common.require(
            read(path.with_suffix(".json.sha256")) == sha(path)
            and cal["identifiability_passed"] is True
            and cal["platform"] == sys.platform
            and cal["threads"] == ctx.threads
            and cal["model_binding_sha256"] == sha(ctx.out / "model_binding.json")
            and all(cal[k] == v for k, v in ctx.prov.items() if k.endswith("_sha256")),
            "Incompatible Bund prefix calibration",
        )
        geo["operator"] = cal["calibration"]
        evidence["prefix_calibration_sha256"] = sha(path)
    return evidence


def _operator(ctx, history):
    op = ctx.geometry["operator"]
    return dict(
        op,
        feature_bounds=common.forecast_domain_filtered(
            op["feature_bounds"], history["demand"]["future_forecast"]
        ),
    )


def _job(ctx, hid, state, seed, aid, *, prefix_only=False):
    geo = ctx.geometry
    rows = population_track_a(
        geo["polys"], geo["targets"], ctx.histories[hid], state, seed, ctx.protocol, prefix_only=prefix_only
    )
    return dict(
        mode="gate1",
        model=backend.native_path(geo["model"]),
        model_sha256=ctx.preset["model_sha256"],
        sdk_dir=backend.native_path(backend.SIM),
        fps=FPS,
        prefix=ctx.protocol["issue_s"],
        duration=0 if prefix_only else ctx.adapter.capacity["follow_up_s"],
        simulation_threads=ctx.threads,
        seed=seed,
        channels=demand.CHANNEL,
        targets=geo["targets"],
        edges=geo["net"]["edges"],
        action={"id": aid},
        rows=rows,
        population_sha256=digest(rows),
        orders={} if prefix_only else geo["orders"][aid],
    )


def _native_job(job):
    return dict(job, action=job["action"]["id"]) if isinstance(job["action"], dict) else job


def _run(folder, job):
    native = fuzimiao_wine.run_native if sys.platform == "linux" else backend.massmotion.run_native_job
    native(folder, _native_job(job), backend.PRODUCTS, backend.SIM / "native_sdk.py", backend.KEY)


# (axis, counting line, transverse centre, transverse half-width, half-depth,
# maximum elevation). The north and south crossing windows follow the two
# midpoints. Both lower cameras exclude the elevated viewing deck.
_WINDOWS = ((0, -2, -1, 4, 9, 0), (0, -2, 10, 4, 9, 0), (0, 31, 0, 9, 6, 1), (1, 24, 45, 7, 5, 1))


def extract_public_packet(folder, job, protocol=None):
    """Count line crossings between consecutive one-second samples by roster ID."""
    fps, issue = job["fps"], job["prefix"]
    period = (protocol or {}).get("sample_period_s", 10)
    cut = issue * fps
    receipt = read(folder / "gate1_receipt.json")
    common.require(receipt["success"] and not receipt["issues"], "Bund prefix engine failure")
    frames = np.loadtxt(folder / "frames.csv", delimiter=",", skiprows=1, dtype=int, ndmin=2, max_rows=cut)
    common.require(
        len(frames) == cut
        and np.array_equal(frames[:, 0], np.arange(cut))
        and np.all(frames[:, 1] == frames[:, 3:6].sum(axis=1))
        and np.all(frames[:, 2] == frames[:, 3] + frames[:, 5]),
        "Broken Bund prefix ledger",
    )
    with (folder / "events.csv").open(encoding="utf8") as stream:
        events = [r for r in csv.DictReader(stream) if int(r["frame"]) < cut]
    common.require(
        not any(e["event"] == "failed" for e in events)
        and sum(e["event"] == "in" for e in events) == frames[-1, 2]
        and sum(e["event"] == "out" for e in events) == frames[-1, 3],
        "Invalid Bund prefix events",
    )
    data = np.fromfile(folder / "samples.bin", dtype=measures.SAMPLES)
    data = data[data["frame"] < cut]
    counts = frames[fps - 1 :: fps, 5]
    common.require(
        np.array_equal(data["frame"], np.repeat(np.arange(fps - 1, cut, fps), counts)),
        "Missing Bund prefix samples",
    )
    observations = []
    flows = np.zeros((4, 2), dtype=int)
    prev = data[:0]
    offset = 0
    for second, n in enumerate(counts, 1):
        cur = data[offset : offset + n]
        offset += n
        _, before, after = np.intersect1d(prev["idx"], cur["idx"], return_indices=True)
        for i, (axis, line, center, width, depth, height) in enumerate(_WINDOWS):
            along, across = ("x", "z") if axis == 0 else ("z", "x")
            visible = (
                (np.abs(cur[across] - center) <= width)
                & (cur["y"] < height)
                & (np.abs(cur[along] - line) <= depth)
            )
            valid = visible[after] & (prev["y"][before] < height)
            old, new = prev[along][before] < line, cur[along][after] < line
            flows[i, 0] += np.count_nonzero(valid & old & ~new)
            flows[i, 1] += np.count_nonzero(valid & ~old & new)
            if second % period == 0:
                lag = min((second // period + i) % 3, issue - second)
                observations.append(
                    dict(
                        camera=PUBLIC_CAMERAS[i],
                        observed_at=second,
                        available_at=second + lag,
                        occupancy_people=int(visible.sum()),
                        forward_crossings_people=int(flows[i, 0]),
                        reverse_crossings_people=int(flows[i, 1]),
                    )
                )
                flows[i] = 0
        prev = cur
    packet = dict(issue_time=issue, observations=observations)
    freeze(folder / "observations.json", packet)
    return packet


def _observe(ctx, folder, job):
    _run(folder, job)
    native = read(folder / "gate1_receipt.json")
    seal = read(folder / "gate1_files.json")
    proc = read(folder / "gate1_process.json")
    core.verify_process(
        dict(receipt=dict(native, seed=job["seed"]), process=proc), job["seed"], ctx.threads, sys.platform
    )
    common.require(
        digest(read(folder / "gate1_job.json")) == digest(_native_job(job))
        and seal == {k: sha(folder / k) for k in (*backend.PRODUCTS, "gate1_receipt.json")}
        and seal["people.mmdb"] == native["native_database_sha256"]
        and native["failed"] == 0
        and native["gate_checks"] == 16 * job["prefix"] * FPS,
        "Invalid Bund prefix receipt",
    )
    return extract_public_packet(folder, job, ctx.protocol)


def _prefix(ctx, h):
    state = hidden_truth_state(h, ctx.protocol, mode=ctx.preset["truth_state_mode"])
    job = _job(ctx, h["id"], state, h["history_seed"], "u0", prefix_only=True)
    return _observe(ctx, ctx.scratch / "obs" / h["id"], job)


def prefix_calibration(args, ctx):
    p = ctx.preset
    common.require(
        type(ctx.workers) is int and 1 <= ctx.workers <= (48 if sys.platform == "linux" else MAX_WORKERS),
        "Invalid Bund prefix worker count",
    )
    items = []
    for hid, h in ctx.histories.items():
        for si, stock in enumerate(p["stock_levels_people"]):
            state = hidden_truth_state(h, ctx.protocol, mode="nominal")
            state.update(upper_blind_stock_people=stock, upper_residual_dwell_s=p["remaining_dwell_s"])
            for oi in range(p["seeds_per_level"]):
                items.append((ctx.scratch / "p" / hid / f"s{si}_o{oi}", hid, h["search_seeds"][oi], state))
    summary = dict(
        id=p["id"],
        adapter=p["adapter"],
        stage_mode=p["stage_mode"],
        threads=ctx.threads,
        workers=ctx.workers,
        calibration_histories=len(ctx.histories),
        total_prefixes=len(items),
        model_sha256=p["model_sha256"],
        public_cameras=list(PUBLIC_CAMERAS),
        retain_transient_native=ctx.protocol["retain_transient_native"],
        longest_mmdb_path=common.check_mmdb_paths(row[0] / "people.mmdb" for row in items),
    )
    if args.stage == "plan":
        return {**summary, **ctx.prov}
    common.require(args.stage == "run", "Use plan or run for Bund calibration")
    with exclusive(ctx.out):
        ctx.driver.prepare(ctx)
        summary.update(ctx.prov)
        path = ctx.out / "prefix_calibration.json"
        registration = digest(dict(preset=p, summary=summary))
        if path.exists():
            report = read(path)
            common.require(report["registration"] == registration, "Changed prefix registration")
        else:

            def record(item):
                folder, hid, seed, state = item
                job = _job(ctx, hid, state, seed, "u0", prefix_only=True)
                return dict(history=hid, seed=seed, state=state, packet=_observe(ctx, folder, job))

            with ctx.driver.native_executor(min(ctx.workers, len(items))) as pool:
                records = list(pool.map(record, items))
            fit = common.fit_and_audit_prefixes(
                records,
                issue_s=ctx.protocol["issue_s"],
                bounds=ctx.protocol["feature_bounds"],
                forecasts={hid: h["demand"]["future_forecast"] for hid, h in ctx.histories.items()},
                stock_feature=FEATURES[0],
                ridge=p["ridge"],
                disc_shrinkage=p["disc_shrinkage"],
                identifiability_thresholds=p["identifiability_thresholds"],
                pool_size=ctx.pool_size,
            )
            report = dict(summary, **fit, registration=registration, records_sha256=digest(records))
            freeze(path, report)
        freeze(ctx.out / "prefix_calibration.json.sha256", sha(path))
        if not ctx.protocol["retain_transient_native"]:
            for folder, *_ in items:
                (folder / "people.mmdb").unlink(missing_ok=True)
        return report


def _measure_branch(folder, job, events, raw, cfg):
    cfg = dict(cfg, episode_timing=True)
    stats = measures._measure_branch(folder, job, events, raw, cfg)
    surfaces = replay.spatial(folder, job, raw, cfg, stats["platform"])
    entries, floors, _ = raw
    cut = job["prefix"] * job["fps"]
    samples = np.memmap(folder / "samples.bin", dtype=measures.SAMPLES, mode="r")
    samples = samples[samples["frame"] >= cut]
    upper = (
        measures.lookup(samples, floors, entries, {geometry.UP: 1}, cut + job["duration"] * job["fps"] + 2)
        == 1
    )
    surfaces[geometry.UP] = measures.fk_grid_metrics(
        samples, upper, (samples["frame"] - cut) // job["fps"], dict(cfg, platform_cell_m=5.0)
    )
    stats["surface"] = surfaces
    return stats


def _facility_rows(job, events, stats, cfg):
    rows = []
    fps = job["fps"]
    for ch in replay.CHANNELS:
        frames = [t for _, link, _, t, _ in events if link == ch and t >= 0]
        cumulative = np.r_[0, np.bincount(frames, minlength=job["duration"] * fps).cumsum()]
        flow = cumulative[60 * fps :] - cumulative[: -60 * fps]
        limit = cfg["service_reference_60s"][ch]
        rows.append(
            facility_record(
                ch,
                "rolling_flow",
                flow,
                limit,
                flow > limit,
                first_sample_s=60,
                fps=fps,
                control_start_s=0,
                control_duration_s=cfg["controls_s"],
            )
        )

    def episode(name, metric, value, limit, seconds, first, total):
        exceeded = seconds >= cfg["persistence_s"]
        phase = "none" if first is None else "during_control" if first < cfg["controls_s"] else "post_control"
        rows.append(
            dict(
                facility=name,
                metric=metric,
                value=value,
                threshold=limit,
                exceedance=bool(exceeded),
                max_continuous_s=seconds,
                cumulative_s=total,
                first_exceed_s=first,
                phase=phase,
                grid_complete=True,
            )
        )

    for name in cfg["grid_surfaces"]:
        grid = stats["surface"][name]
        duration = grid["sustained"]
        episode(
            name,
            "density_duration_s",
            duration,
            cfg["persistence_s"],
            duration,
            grid.get("first_s"),
            grid.get("qualified_s", grid.get("bad_cell_seconds", 0)),
        )
    for name, q in sorted(stats["queues"].items()):
        episode(
            name,
            "spillback_people",
            q["peak_tail"],
            cfg["queue_tail_m"],
            q["spill_s"],
            q["first_s"],
            q["cumulative_s"],
        )
    return rows


def _effective(aid, stats, events, anomalies, cfg):
    """Single-arm evidence of use. Never query or charge an unpurchased u0 branch."""
    if aid == "u0":
        return True
    if anomalies.get("closed") or cfg["resource_units"][aid] > cfg["resource_budget"]:
        return False
    counts = stats["control_counts"]
    if aid in ("east40", "west40", "sym30"):
        # Actual passage during the extra green of the second 60 s half-cycle.
        return any(
            ch in ("N", "S")
            and counts[ch + str(side)]
            and 0 <= t < cfg["controls_s"] * FPS
            and rules.admission(aid, ch, side, t / FPS)
            and not rules.admission("u0", ch, side, t / FPS)
            for _, ch, side, t, _ in events
        )
    if aid == "u1":
        return bool(counts["51"] or counts["70"])
    if aid == "u3b" and not (counts["S0"] and counts["N1"]):
        return False
    return any(counts[k] for k in ("41", "51", "60", "70", "81"))


def expected_facilities(ctx):
    return sorted(
        [(ch, "rolling_flow") for ch in replay.CHANNELS]
        + [(name, "density_duration_s") for name in ctx.adapter.capacity["grid_surfaces"]]
        + [(ch + side, "spillback_people") for ch in replay.CHANNELS for side in "01"]
    )


def _forbidden_anomalies(anomalies):
    # A control change can turn walkers back, and the horizon can cut a crossing short.
    return {k: v for k, v in (anomalies or {}).items() if k not in ("reversals", "partial") and v}


def verify_receipt(receipt, seed, aid, threads, roster, platform):
    core.verify_process(receipt, seed, threads, platform)
    native = receipt["receipt"]
    common.require(
        native["action"] == aid
        and native["population_sha256"] == roster
        and native["native_database_sha256"] == receipt["products"]["people.mmdb"]
        and not native["issues"]
        and not _forbidden_anomalies(native.get("anomalies"))
        and native["failed"] == native["max_mass_residual"] == 0
        and native["remaining"] >= 0
        and native["outside"] >= 0
        and native["born"] == native["exits"] + native["remaining"]
        and (native["remaining"] > 0 or not (native.get("anomalies") or {}).get("partial")),
        "Invalid Bund native receipt",
    )


def replay_track_a_branch(folder, job, cfg):
    job = _native_job(job)
    aid = job["action"]
    result, events, raw = audit.verify(folder, job, backend.PRODUCTS)
    # audit.verify reconciles every ledger row. Preserve its maximum residual
    # in the compact receipt after the transient database is removed.
    frames = np.loadtxt(folder / "frames.csv", skiprows=1, delimiter=",", dtype=int)
    residual = int(np.abs(frames[:, 1] - frames[:, 3:6].sum(axis=1)).max())
    integrity_ok = (
        result["failed"] == residual == 0
        and not _forbidden_anomalies(result["anomalies"])
        and result["alive"] >= 0
        and result["outside"] >= 0
        and result["exits"] + result["alive"] + result["outside"] == len(job["rows"])
        and result["born"] + result["outside"] == len(job["rows"])
        and (result["alive"] > 0 or not result["anomalies"].get("partial"))
    )
    common.require(integrity_ok, f"Invalid Bund branch {folder}")
    clean = (
        integrity_ok
        and result["alive"] == 0
        and result["outside"] == 0
        and not any(result["anomalies"].values())
    )
    stats = _measure_branch(folder, job, events, raw, cfg)
    rows = _facility_rows(job, events, stats, cfg)
    common.require(len(rows) == 31, "Missing Bund facilities")
    score = dict(
        margin=int(any(r["exceedance"] for r in rows)),
        J=result["travel_s"] + cfg["primary_terminal_s"] * (result["alive"] + result["outside"]),
        effective=_effective(aid, stats, events, result["anomalies"], cfg),
    )
    core.signed_archive_outcome(
        core.BranchOutcome(**score, facility_summaries=rows), {"spillback_people": cfg["persistence_s"]}
    )
    # The SDK receipt omits seed and action. Bind the reconciled job and
    # verified products explicitly, retaining the original receipt hash.
    native = read(folder / "gate1_receipt.json")
    native.pop("snapshots")
    native.pop("states")
    native.update(
        seed=job["seed"],
        action=aid,
        population_sha256=digest(job["rows"]),
        max_mass_residual=residual,
        anomalies=result["anomalies"],
    )
    receipt = dict(
        receipt=native,
        process=read(folder / "gate1_process.json"),
        products=read(folder / "gate1_files.json"),
        job_sha256=digest(job),
    )
    verify_receipt(
        receipt, job["seed"], aid, job["simulation_threads"], job["population_sha256"], sys.platform
    )
    return (
        score,
        receipt,
        rows,
        dict(
            clean=clean,
            alive=result["alive"],
            outside=result["outside"],
            anomalies=result["anomalies"],
            max_mass_residual=residual,
            surface=stats["surface"],
            control_counts=stats["control_counts"],
            queues=stats["queues"],
        ),
    )


def run_native(ctx, folder, job):
    return _run(folder, job)


def replay_task(ctx, folder, job, _):
    return replay_track_a_branch, (folder, job, ctx.adapter.capacity)


def _cell(ctx, folder, job):
    _run(folder, job)
    return replay_track_a_branch(folder, job, ctx.adapter.capacity)


def _batch(ctx, jobs):
    workers = min(len(jobs), ctx.workers)
    with ctx.driver.native_executor(workers) as pool:
        list(pool.map(lambda pair: _run(*pair), jobs))
    with ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context("spawn")) as pool:
        futures = [pool.submit(replay_track_a_branch, folder, job, ctx.adapter.capacity) for folder, job in jobs]
        return [future.result() for future in futures]


def driver():
    return core.SceneDriver(
        "bund",
        build_bund_benchmark_task,
        hidden_truth_state,
        verify_receipt,
        expected_facilities,
        _job,
        _batch,
        _cell,
        lambda n: core.executor(fuzimiao_wine, n),
        _prepare,
        _prefix,
        _operator,
        run_native=run_native,
        replay_task=replay_task,
    )
