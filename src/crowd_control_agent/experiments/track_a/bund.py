"""Shanghai Bund v2.041 R4 Track A: 5D latent space, 6-stair OOD, and 5.2 (c, T) phase grid."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import sys

from ...evaluation.waterfront import audit
from ...orchestration import fuzimiao_wine
from ...orchestration.native_capacity import MAX_WORKERS, THREADS, reserve_workers
from ...provenance import digest, exclusive, freeze, read, sha
from ...simulation.waterfront import crossing, demand, geometry
from ..waterfront import runner as backend
from . import common

FEATURES = (
    "upper_blind_stock_people",
    "upper_residual_dwell_s",
    "eastbound_people",
    "westbound_people",
    "promenade_lateral_multiplier",
)
OOD_CLOSED_STAIRS = ("Stair05", "Stair06", "Stair08")
PUBLIC_CAMERAS = ("NJ_Crossing_North", "NJ_Crossing_South", "ChenYi_Apron", "Stair05_Foot")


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

    if mode == "prefix_calibration":
        stock_levels = list(preset["stock_levels_people"])
        n_seeds = int(preset.get("seeds_per_level", 2))
        cal_histories = enrolled["splits"]["calibration"]
        planned_paths = [
            out / "p" / h["id"] / f"s{si}_o{oi}" / "people.mmdb"
            for h in cal_histories
            for si in range(len(stock_levels))
            for oi in range(n_seeds)
        ]
        longest = common.check_mmdb_paths(planned_paths)
        summary = {
            "id": preset["id"],
            "adapter": "bund_v2041_r4",
            "stage_mode": mode,
            "model_sha256": preset["model_sha256"],
            "calibration_histories": len(cal_histories),
            "total_prefixes": len(planned_paths),
            "public_cameras": list(PUBLIC_CAMERAS),
            "longest_mmdb_path": longest,
            "stratum_counts": enrolled["stratum_counts"],
            "retain_transient_native": protocol["retain_transient_native"],
        }
        if args.stage == "plan":
            return summary
        raise NotImplementedError("Complete Bund R4 193-branch VDI zero-stall verification (wctp2_r4) before launching Bund Track A prefix calibration.")

    if mode == "track_a_bank":
        n_pool = int(preset.get("pool_size_override") or protocol["pool_size"])
        n_orders = int(preset.get("certification_orders", 3))
        actions = tuple(preset.get("actions", crossing.MENU))
        selected = enrolled["enrolled"]
        planned_paths = [
            out / "b" / r["id"] / f"o{o}" / f"w{w}" / a / "people.mmdb"
            for r in selected
            for o in range(n_orders)
            for w in range(n_pool)
            for a in actions
        ]
        longest = common.check_mmdb_paths(planned_paths)
        summary = {
            "id": preset["id"],
            "adapter": "bund_v2041_r4",
            "stage_mode": mode,
            "model_sha256": preset["model_sha256"],
            "histories": len(selected),
            "pool_size": n_pool,
            "orders": n_orders,
            "actions": list(actions),
            "total_branches": len(planned_paths),
            "longest_mmdb_path": longest,
            "retain_transient_native": protocol["retain_transient_native"],
            "stratum_counts": enrolled["stratum_counts"],
        }
        if args.stage == "plan":
            return summary
        raise NotImplementedError("Run bund_ta_p1 prefix calibration first.")

    raise ValueError(f"Unsupported Bund R4 Track A stage_mode: {mode}")
