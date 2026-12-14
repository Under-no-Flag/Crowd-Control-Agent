"""Bund v2.041 R4 navmesh & corridor geometry build and zero-stall verification."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path

from ...evaluation.waterfront import audit
from ...orchestration import fuzimiao_wine
from ...provenance import digest, exclusive, freeze, read, sha
from ...simulation.waterfront import crossing, demand, geometry
from . import runner as backend

HERE = Path(__file__).resolve()
ENGINE_SHA256 = "50708cda0dd6266c9166e1f75a70ca7df94daf5f34f6a9d1f5d4acb329d5f6ef"


def _build_r4(root, out, preset, stage):
    sources = [root / "config/geometry" / f for f in ("bund_behavior_layout.json", "bund_v2041_surfaces.json")]
    files = sources + [backend.SIM / f for f in ("geometry.py", "model_sdk.py", "demand.py")]
    inputs = {p.relative_to(root).as_posix(): sha(p) for p in files}
    network, polys = geometry.compile_network(*map(read, sources), revision=4)
    targets = demand.targets(polys, revision=4)
    model = out / "bund_v2041_r4.mm"
    config = dict(
        revision=4, inputs=inputs, preset=preset, targets=targets,
        surface_resolutions=network["surface_resolutions"],
        network_digest=digest(network),
    )
    descriptor = dict(
        id=preset["id"], revision=4, track=backend.probe.TRACK,
        model=str(model), surfaces=network["area"],
        connectors=len(network["edges"]), targets=len(targets),
        surface_resolutions=network["surface_resolutions"],
        formal_benchmark_allowed=False, included_in_main_denominator=False,
    )
    if stage == "plan":
        return descriptor
    freeze(out / "compile_plan.json", config)
    if stage == "run":
        if backend.WINE:
            raise ValueError("Build bund_v2041_r4.mm on Windows native MassMotion 11.0")
        freeze(out / "network.json", network)
        with backend.reserve_workers(1, 8):
            result = backend.massmotion.run_native_job(
                out,
                dict(mode="make", network=str(out / "network.json"), seed=preset["seed"], targets=targets),
                ["bund.mm"],
                backend.SIM / "model_sdk.py",
                backend.KEY,
            )
        built = out / "bund.mm"
        if not model.exists():
            model.write_bytes(built.read_bytes())
        elif sha(model) != sha(built):
            raise ValueError("Existing bund_v2041_r4.mm disagrees with freshly built bund.mm")
        return {**descriptor, **result, "model_sha256": sha(model)}
    if read(out / "make_files.json") != {k: sha(out / k) for k in ("bund.mm", "make_receipt.json")}:
        raise ValueError("R4 model build seal mismatch")
    return {**descriptor, "model_sha256": sha(out / "bund.mm")}


def _repro_r4(args, root, out, preset):
    sources = [root / "config/geometry" / f for f in ("bund_behavior_layout.json", "bund_v2041_surfaces.json")]
    net, polys = geometry.compile_network(*map(read, sources), revision=4)
    if "model" in preset:
        model = (root / preset["model"]).resolve()
        if sha(model) != preset["model_sha256"]:
            raise ValueError("Frozen Bund R4 model SHA mismatch")
        targets = demand.targets(polys, revision=4)
    else:
        base = out.parent / preset["geometry_preset"]
        model = base / "bund.mm"
        config = read(base / "compile_plan.json")
        net = read(base / "network.json")
        if digest(net) != config["network_digest"] or sha(model) != read(base / "make_files.json")["bund.mm"]:
            raise ValueError("R4 geometry archive changed")
        targets = config["targets"]
    engine = Path(os.environ["MM_CONSOLE"]) if backend.WINE else backend.massmotion.CONSOLE
    if sha(engine) != preset["engine_sha256"]:
        raise ValueError("Unexpected MassMotion engine")
    worlds = preset["worlds"]
    actions = tuple(preset["actions"])
    seed = int(preset["seed"])
    initial = crossing.residents(polys, seed)
    routes, lag = crossing.screen(net, polys, targets, initial, worlds)
    orders = {a: crossing.orders(routes, a) for a in actions}
    threads, default_workers = (1, 24) if backend.WINE else (8, 2)
    template = dict(
        mode="gate1", model=backend.native_path(model), model_sha256=sha(model),
        sdk_dir=backend.native_path(backend.SIM), fps=5, prefix=30,
        duration=int(preset.get("duration_s", 1200)), simulation_threads=threads,
        seed=seed, channels=demand.CHANNEL, targets=targets, edges=net["edges"],
    )
    rows = [crossing.roster(initial, w) for w in worlds]
    jobs = {
        f"w{i}/{act}": dict(template, action=act, rows=rr, orders=orders[act])
        for i, rr in enumerate(rows)
        for act in actions
    }
    if preset.get("include_smoke", True):
        jobs["checks/open"] = dict(
            template, action="open", prefix=0, duration=240, orders={}, rows=demand.smoke(targets)
        )
    longest = max(len(backend.native_path(out / k / "people.mmdb")) for k in jobs)
    if longest >= 185:
        raise ValueError(f"R4 database path too long: {longest}")
    summary = dict(
        id=preset["id"], revision=4, track=backend.probe.TRACK,
        formal_benchmark_allowed=False, included_in_main_denominator=False,
        model_sha256=sha(model), seed=seed, worlds=len(worlds), actions=list(actions),
        branches=len(jobs), threads=threads, workers=default_workers,
        longest_path=longest, approach_m=lag,
    )
    if args.stage == "plan":
        return summary
    plan = dict(preset=preset, summary=summary, routes=digest(routes), jobs={k: digest(j) for k, j in jobs.items()})
    freeze(out / "routes.json", routes)
    freeze(out / "probe_plan.json", plan)
    if args.stage == "run":
        def branch(key):
            native = fuzimiao_wine.run_native if backend.WINE else backend.massmotion.run_native_job
            native(out / key, jobs[key], backend.PRODUCTS, backend.SIM / "native_sdk.py", backend.KEY)
        workers = min(len(jobs), args.workers or default_workers)
        if backend.WINE:
            if workers > fuzimiao_wine.DEFAULT_WINE_WORKERS:
                fuzimiao_wine.run_pool(workers, branch, jobs, slot_limit=workers)
            else:
                fuzimiao_wine.run_pool(workers, branch, jobs)
        else:
            with backend.reserve_workers(workers, 8), ThreadPoolExecutor(max_workers=workers) as pool:
                list(pool.map(branch, jobs))
    # Always audit every completed branch for zero stalls, zero failures, zero anomalies
    audited = {}
    stalled_branches = []
    for key, job in jobs.items():
        res, _, _ = audit.verify(out / key, job, backend.PRODUCTS)
        clean = res["failed"] == 0 and res["alive"] == 0 and res["outside"] == 0 and not any(res["anomalies"].values())
        if not clean:
            stalled_branches.append(key)
        audited[key] = {
            "people": res["people"],
            "exits": res["exits"],
            "alive": res["alive"],
            "outside": res["outside"],
            "failed": res["failed"],
            "anomalies": res["anomalies"],
            "last_exit_s": res["last_exit_s"],
            "travel_s": res["travel_s"],
            "runtime_s": res["runtime_s"],
            "clean": clean,
        }
    report = {
        **summary,
        "all_clean": len(stalled_branches) == 0,
        "stalled_branches": stalled_branches,
        "branches_audit": audited,
        "retain_transient_native": bool(preset.get("retain_transient_native", True)),
    }
    freeze(out / "r4_audit.json", report)
    if args.stage == "run" and preset.get("retain_transient_native") is False:
        for key in jobs:
            db = out / key / "people.mmdb"
            if db.is_file():
                db.unlink()
    return report


def command(args, root, out, preset):
    if (
        args.preset != preset["id"]
        or args.reference
        or args.dispatch_config
        or not out.is_relative_to((root / "native_banks").resolve())
        or preset.get("formal_benchmark_allowed") is not False
        or preset.get("included_in_main_denominator") is not False
    ):
        raise ValueError("Isolated non-formal Bund R4 output under native_banks/ required")
    with exclusive(out):
        if preset["stage"] == "geometry":
            return _build_r4(root, out, preset, args.stage)
        if preset["stage"] == "repro_smoke":
            return _repro_r4(args, root, out, preset)
        raise ValueError(f"Unsupported Bund R4 stage: {preset['stage']}")
