"""Paired R4 crossing timings. Development probes, isolated from the Track A bank."""
from concurrent.futures import as_completed
import os
from pathlib import Path
import sys
from types import SimpleNamespace

from ...provenance import digest, exclusive, freeze, read, sha
from ..track_a import bund as b


def design(cfg):
    cells = {}
    for e, w in cfg["direction_pairs"]:
        for seconds in cfg["windows_s"]:
            if any(type(x) is not int or x <= 0 for x in (e, w, seconds)):
                raise ValueError("Positive integer directional flows and windows required")
            hid = f"e{e}w{w}t{seconds}"
            if hid in cells:
                raise ValueError("Repeated timing cell")
            # Unit ratios in population_track_a keep pre-issue crossings invariant.
            forecast = dict(eastbound_people=dict(point=e), westbound_people=dict(point=w))
            demand = dict(preissue=cfg["preissue"], crossing_window_s=seconds, future_forecast=forecast)
            state = dict(zip(b.FEATURES, (cfg["stock_people"], cfg["dwell_s"], e, w, 1.0), strict=True))
            cells[hid] = dict(demand=demand, state=state)
    return cells


def prepare(root, cfg):
    net, polys, targets, model = b._load_r4_network(root, cfg)
    adapter = b.BundSceneAdapter(workspace=root, scene_id=b.TRACK_A)
    units = adapter.capacity["resource_units"]
    units["sym30"] = units["east40"]
    cells = design(cfg)
    geo = dict(net=net, polys=polys, targets=targets, model=model, orders={a: {} for a in cfg["actions"]})
    ctx = SimpleNamespace(geometry=geo, preset=cfg, threads=1, histories=cells,
                          protocol=adapter.track_a_protocol, adapter=adapter)
    first = next(iter(cells.values()))
    sample = b.population_track_a(polys, targets, first, first["state"], cfg["seeds"][0], ctx.protocol)
    initial = [r for r in sample if r["group"] not in b.crossing.STRIPS]
    worlds = [(e, w, 0, t) for e, w in cfg["direction_pairs"] for t in cfg["windows_s"]]
    routes, lag = b.crossing.screen(net, polys, targets, initial, worlds)
    paths = {k: r for k, r in routes.items() if k.split(">")[0] in b.crossing.STRIPS}
    return ctx, dict(lag_m=lag, paths=paths, network_sha256=digest(net), targets_sha256=digest(targets))


def jobs(ctx):
    prefixes = {}
    for seed in ctx.preset["seeds"]:
        for hid, cell in ctx.histories.items():
            job = b._job(ctx, hid, cell["state"], seed, "u0")
            prefix = digest([r for r in job["rows"] if r["at"] < job["prefix"] * job["fps"]])
            if prefixes.setdefault(seed, prefix) != prefix:
                raise ValueError("Pre-issue roster changed")
            for aid in ctx.preset["actions"]:
                yield f"{hid}/{seed}/{aid}", dict(job, action={"id": aid})


def command(args, cfg):
    if (args.stage not in ("plan", "run", "evaluate", "verify") or not args.out
            or any(getattr(args, k) is not None for k in ("config", "initializer", "assessment", "policy",
                                                        "dispatch_config", "reference", "frozen_workspace"))
            or cfg["id"] != args.preset or cfg["track"] != "B" or cfg["formal_benchmark_allowed"]
            or cfg["included_in_main_denominator"] or cfg["retain_transient_native"]
            or cfg["actions"] != ["u0", "east40", "west40", "sym30"]
            or not cfg["seeds"] or len(set(cfg["seeds"])) != len(cfg["seeds"])):
        raise ValueError("Expected separate, paired Track B timing probe with --out")
    root, out = args.workspace.resolve(), args.out.resolve()
    workers = args.workers if args.workers is not None else 24
    ctx, screen = prepare(root, cfg)
    work = dict(jobs(ctx))
    max_path = max(len(b.backend.native_path(out / "t" / k / "people.mmdb")) for k in work)
    if max_path >= 185:
        raise ValueError("Native database path too long")
    info = dict(cells=len(ctx.histories), branches=len(work), max_native_path=max_path, lag_m=screen["lag_m"])
    if args.stage == "plan":
        return info
    with exclusive(out):
        if args.stage in ("evaluate", "verify"):
            from ...evaluation.waterfront.timing import evaluate
            return evaluate(args.stage, out, ctx, work)
        if sys.platform != "linux" or workers not in (24, 48) or sha(os.environ["MM_CONSOLE"]) != cfg["engine_sha256"]:
            raise ValueError("Registered VDI engine and 24 or 48 single-thread slots required")
        files = [Path(__file__), Path(b.__file__), b.backend.SIM / "rules.py", b.backend.SIM / "native_sdk.py",
                 Path(b.fuzimiao_wine.__file__), Path(b.crossing.__file__)]
        record = dict(preset=cfg, protocol=ctx.protocol, capacity=ctx.adapter.capacity, screen=screen,
                      workers=workers, threads=1, inputs=ctx.histories, platform=sys.platform,
                      sources={str(p.relative_to(root)): sha(p) for p in files},
                      jobs={k: digest(b._native_job(j)) for k, j in work.items()})
        freeze(out / "execution.json", b.core.plain(record))
        with b.driver().native_executor(workers) as pool:
            pending = []
            for key, job in work.items():
                seal = out / "scores" / key / "result.json"
                if seal.exists():
                    if read(seal)["receipt"]["job_sha256"] != record["jobs"][key]:
                        raise ValueError("Changed archived job")
                    continue
                pending.append(pool.submit(b._run, out / "t" / key, job))
            for f in as_completed(pending):
                f.result()
        return info
