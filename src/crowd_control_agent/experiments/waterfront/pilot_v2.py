"""Bund R4 Track B development pilot. No Track A history or label inputs."""
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
from math import floor
import os
from pathlib import Path
from random import Random
import sys
from types import SimpleNamespace

import numpy as np

from ...analysis import waterfront_v2_diagnostics as diagnostics
from ...evaluation.waterfront import audit_v2, timing
from ...provenance import digest, exclusive, freeze, read, sha
from ...simulation.waterfront import crossing, demand, geometry, paths, population, rules_v2
from ..track_a import bund as b

FPS = b.FPS
PRODUCTS = ("people.mmdb", "samples.bin", "frames.csv", "events.csv")
KEY = "WATERFRONT_JOB"
UPPER_GOALS = ("WT_b4", "WT_park", "WT_bend", "WT_mid")
LOWER_GOALS = ("WT_square", "WT_river", "WT_a5", "WT_square")
UNITS = dict(u0=0, east40=2, west40=2, sym30=2, u1=1, u2=2, u3b=3, split_ns60=2)
PHASE = "phase_v1_full_menu_audit"


def population_v2(polys, targets, cell, preissue, seed, protocol):
    prefix = protocol["issue_s"]
    cut = prefix * FPS
    controls = protocol.get("controls_s", 600)
    stock = round(cell["upper_blind_stock_people"])
    dwell = float(cell["upper_residual_dwell_s"])
    slots, strips = b._slots(polys[geometry.UP], polys[geometry.LOW])
    rng_up = Random(seed)
    rows = []

    def add(group, surface, x, z, goal, at, release=0):
        rows.append(dict(group=group, origin=group, floor=surface, xyz=[x, geometry.LEVEL[surface], z],
                         goal=goal, via=[], at=at, release=release, kind="upper" if release else "boundary"))

    for group, x, z, goal in rng_up.sample(slots, stock):
        release = cut + round(dwell * (0.70 + 0.60 * rng_up.random()) * FPS)
        if release <= cut:
            raise ValueError("Resident released before or at issue")
        add(group, geometry.UP, x, z, goal, 0, release)

    def lower(group, goal, count, start, seconds):
        positions = strips[group]
        for i in range(count):
            x, z = positions[i % len(positions)]
            add(group, geometry.LOW, x, z, goal, start + (2*i+1)*seconds*FPS // (2*count))

    def lateral(start, seconds, multiplier):
        count = round(preissue["promenade_rate_people_min"] * multiplier * seconds / 60)
        lower("north", "WT_river", (count+1)//2, start, seconds)
        lower("south", "WT_north", count//2, start, seconds)

    for name in ("east", "west"):
        n = round(preissue[name + "_crossing_rate_people_min"] * prefix / 60)
        for row in crossing.boundary(name, n, 0, prefix):
            row["at"] -= population.CUT
            rows.append(row)
    apron = round(preissue["stock_apron_slope"] * stock * prefix / 60)
    lower("apron", "WT_b5", (apron+1)//2, 0, prefix)
    lower("foot", "WT_park", apron//2, 0, prefix)
    lateral(0, prefix, 1.0)
    boundary = len(rows)

    win = int(cell["crossing_window_s"])
    off = int(cell.get("peak_offset_s", 0))
    share = float(cell.get("eastbound_upper_share", 0.5))
    if not 0 <= share <= 1 or not 0 < win <= controls - abs(off):
        raise ValueError("Invalid crossing window or destination share")
    for name, delay in (("east", max(0, -off)), ("west", max(0, off))):
        n = round(cell[name + "bound_people"])
        for j, row in enumerate(crossing.boundary(name, n, 0, win)):
            row["at"] += cut + delay * FPS - population.CUT
            if name == "east":
                upper = floor(j * share)
                if floor((j+1) * share) > upper:
                    row["goal"] = UPPER_GOALS[upper % len(UPPER_GOALS)]
                else:
                    row["goal"] = LOWER_GOALS[(j-upper) % len(LOWER_GOALS)]
            rows.append(row)
    lateral(cut, controls, float(cell["promenade_lateral_multiplier"]))
    if (any(r["goal"] not in targets for r in rows)
            or any(not 0 <= r["at"] < cut for r in rows[:boundary])
            or any(not cut <= r["at"] < cut + controls * FPS for r in rows[boundary:])):
        raise ValueError("Invalid pilot target or birth frame")
    return rows


def _split_orders(net, polys, targets, initial, routes):
    sample = crossing.roster(initial, (88, 88, 0, 300))
    graph = paths.graph_for(net, polys, targets, sample)
    # Wait-permitted routing. At second zero every permitted direction is green.
    for edges in graph.values():
        for node, (_, ch, side) in list(edges.items()):
            if ch and not rules_v2.admission("split_ns60", ch, side, 0):
                del edges[node]
    orders = {}
    for key, row in routes.items():
        origin, goal = key.split(">")
        route = paths.shortest(graph, origin, goal, "open")
        if not route:
            raise ValueError("Unreachable split leg " + key)
        row["actions"]["split_ns60"] = dict(wait_permitted=route)
        for ch, side, _ in route["crossings"]:
            if ch in ("N", "S"):
                target = ("WT_a" if side else "WT_b") + ch
                if target not in targets:
                    raise ValueError(target)
                if target not in (origin, goal):
                    orders.setdefault(key, []).append(target)
    return orders


def prepare(root, cfg):
    phase_key = cfg.get("active_phase", PHASE)
    if phase_key != PHASE:
        raise ValueError("Only Phase V1 is supported")
    phase = cfg[phase_key]
    cells = {c["id"]: c for c in phase["cells"]}
    actions, seeds = list(phase["actions"]), list(cfg["seeds"])
    protocol = read(root / cfg["protocol_draft"])
    if (tuple(actions) != rules_v2.ACTIONS_V2 or len(cells) != len(phase["cells"])
            or not seeds or any(type(seed) is not int for seed in seeds) or len(set(seeds)) != len(seeds)
            or any(not hid.replace("_", "").isalnum() for hid in cells)
            or (protocol["issue_s"], protocol["controls_s"], protocol["follow_up_s"]) != (180, 600, 1500)):
        raise ValueError("Invalid pilot matrix or clock")
    if any(c.get("downstream_egress_multiplier", 1.0) != 1.0 for c in cells.values()):
        raise NotImplementedError("downstream_egress_multiplier != 1.0 reserved for Phase V2")
    net, polys, targets, model = b._load_r4_network(root, cfg)
    adapter = b.BundSceneAdapter(workspace=root, scene_id=b.TRACK_A)
    adapter.capacity["resource_units"] = UNITS.copy()
    initial = []
    worlds = []
    for cell in cells.values():
        sample = population_v2(polys, targets, cell, cfg["preissue_fixed"], seeds[0], protocol)
        initial.extend(r for r in sample if r["group"] not in crossing.STRIPS)
        worlds.append((cell["eastbound_people"], cell["westbound_people"], 0,
                       cell["crossing_window_s"] + abs(cell.get("peak_offset_s", 0))))
    routes, lag = crossing.screen(net, polys, targets, initial, worlds)
    orders = {a: crossing.orders(routes, a) for a in actions if a not in ("sym30", "split_ns60")}
    orders["sym30"] = {}
    orders["split_ns60"] = _split_orders(net, polys, targets, initial, routes)
    geo = dict(net=net, polys=polys, targets=targets, model=model, orders=orders)
    ctx = SimpleNamespace(geometry=geo, preset=cfg, actions=actions, seeds=seeds, histories=cells,
                          threads=1 if sys.platform == "linux" else b.THREADS, protocol=protocol, adapter=adapter)
    return ctx, dict(lag_m=lag, paths=routes, network_sha256=digest(net), targets_sha256=digest(targets))


def _match(seen, key, value, label):
    if seen.setdefault(key, value) != value:
        raise ValueError(f"Different pre-issue {label} for {key}")


def jobs(ctx):
    geo = ctx.geometry
    prefix = ctx.protocol["issue_s"]
    ground, rosters = {}, {}
    for seed in ctx.seeds:
        for hid, cell in ctx.histories.items():
            rows = population_v2(geo["polys"], geo["targets"], cell, ctx.preset["preissue_fixed"],
                                 seed, ctx.protocol)
            before = [r for r in rows if r["at"] < prefix * FPS]
            g = digest([r for r in before if r["kind"] != "upper"])
            full = digest(before)
            _match(ground, seed, g, "ground roster")
            _match(rosters, (seed, cell["upper_blind_stock_people"]), full, "full roster")
            job = dict(mode="gate1", model=b.backend.native_path(geo["model"]),
                       model_sha256=ctx.preset["model_sha256"], sdk_dir=b.backend.native_path(b.backend.SIM),
                       fps=FPS, prefix=prefix, duration=ctx.protocol["follow_up_s"], simulation_threads=ctx.threads,
                       seed=seed, channels=demand.CHANNEL, targets=geo["targets"], edges=geo["net"]["edges"],
                       rows=rows, population_sha256=digest(rows), preissue_ground_digest=g,
                       prefix_roster_digest=full, downstream_egress_multiplier=cell["downstream_egress_multiplier"])
            for aid in ctx.actions:
                yield f"{hid}/{seed}/{aid}", dict(job, action={"id": aid}, orders=geo["orders"][aid])



def _effective_v2(aid, stats, events, anomalies, cfg):
    if aid == "split_ns60":
        counts = stats["control_counts"]
        return bool(counts["S0"] and counts["N1"])
    return b._effective(aid, stats, events, anomalies, cfg)


def channel_diagnostics(events):
    # The registered diagnostic starts with zero inventory at issue. Keep the
    # signed entry frames (including earlier passages) intact in passages.csv.
    return diagnostics.compute_channel_retention_diagnostics(r for r in events if r[3] >= 0)


def _replay_v2(out, key, job, cfg):
    folder = out / "t" / key
    job = b._native_job(job)
    aid = job["action"]
    result, events, raw = audit_v2.verify_v2(folder, job, PRODUCTS)
    # verify_v2 reconciles every ledger row. Preserve its maximum residual
    # in the compact receipt after the transient database is removed.
    frames = np.loadtxt(folder / "frames.csv", skiprows=1, delimiter=",", dtype=int)
    residual = int(np.abs(frames[:, 1] - frames[:, 3:6].sum(axis=1)).max())
    integrity_ok = (
        result["failed"] == residual == 0
        and not b._forbidden_anomalies(result["anomalies"])
        and result["alive"] >= 0
        and result["outside"] >= 0
        and result["exits"] + result["alive"] + result["outside"] == len(job["rows"])
        and result["born"] + result["outside"] == len(job["rows"])
        and (result["alive"] > 0 or not result["anomalies"].get("partial"))
    )
    b.common.require(integrity_ok, f"Invalid Bund branch {folder}")
    clean = (
        integrity_ok
        and result["alive"] == 0
        and result["outside"] == 0
        and not any(result["anomalies"].values())
    )
    stats = b._measure_branch(folder, job, events, raw, cfg)
    rows = b._facility_rows(job, events, stats, cfg)
    b.common.require(len(rows) == 31, "Missing Bund facilities")
    score = dict(
        margin=int(any(r["exceedance"] for r in rows)),
        J=result["travel_s"] + cfg["primary_terminal_s"] * (result["alive"] + result["outside"]),
        effective=_effective_v2(aid, stats, events, result["anomalies"], cfg),
    )
    b.core.signed_archive_outcome(
        b.core.BranchOutcome(**score, facility_summaries=rows), {"spillback_people": cfg["persistence_s"]}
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
    b.verify_receipt(
        receipt, job["seed"], aid, job["simulation_threads"], job["population_sha256"], sys.platform
    )
    packet = b.extract_public_packet(folder, job)
    record = b.core.plain(dict(
        receipt=receipt, score=score, facilities=rows, packet_sha256=digest(packet),
        preissue_ground_digest=job["preissue_ground_digest"], prefix_roster_digest=job["prefix_roster_digest"],
        passages_sha256=stats["passages_sha256"], channel_diagnostics=channel_diagnostics(events),
        stats=dict(clean=clean, queues=stats["queues"], surface=stats["surface"],
                   control_counts=stats["control_counts"]),
        flows={ch: b.audit.roll(events, FPS, job["duration"], ch) for ch in "NS"}))
    path = out / "scores" / key / "result.json"
    freeze(path, record)
    freeze(path.with_suffix(".sha256"), sha(path))
    return key


def summarize(ctx, data, root):
    # Only scores and facility rows enter the frozen panel. Native platform
    # and thread evidence are verified separately against the execution record.
    view = SimpleNamespace(preset=dict(ctx.preset, actions=ctx.actions), histories=ctx.histories,
                           adapter=ctx.adapter)
    return timing.summarize(view, data, root)


def _flatten(mapping, prefix=""):
    for key, value in mapping.items():
        if isinstance(value, dict):
            yield from _flatten(value, prefix + key + "_")
        else:
            yield prefix + key, value


def export_tables(out, ctx, summary, data):
    cells, branches, channels = [], [], []
    for hid, cell in ctx.histories.items():
        result = summary["cells"][hid]
        pooled = result["pooled"]
        feasible = result["feasible"]
        row = dict(cell, feasible="|".join(feasible),
                   min_cost_feasible=min(feasible, key=lambda a: pooled[a]["cost"], default=""))
        for aid in ctx.actions:
            values = pooled[aid]
            for field in ("grade", "hard", "events", "reasons", "cost", "delta"):
                v = values[field]
                row[aid + "_" + field] = "|".join(v) if isinstance(v, list) else v
            row[aid + "_feasible_seeds"] = sum(x[aid]["feasible"] for x in result["by_seed"].values())
            for seed in ctx.seeds:
                rec = data[f"{hid}/{seed}/{aid}"]
                view = result["by_seed"][str(seed)][aid]
                common = dict(cell=hid, seed=seed, action=aid)
                branches.append(dict(common, effective=rec["score"]["effective"], grade=view["grade"],
                                     feasible=view["feasible"], cost_s=view["cost"], saved_s=-view["delta"],
                                     hard="|".join(view["hard"]), events="|".join(view["events"]),
                                     reasons="|".join(view["reasons"]), packet_sha256=rec["packet_sha256"],
                                     prefix_sha256=rec["receipt"]["receipt"]["prefix_sha256"]))
                for ch in "NS":
                    channels.append(dict(common, channel=ch, **dict(_flatten(rec["channel_diagnostics"][ch]))))
        cells.append(row)
    for name, rows in (("cells", cells), ("branches", branches), ("channel_diagnostics", channels)):
        with (out / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


def _sources(root):
    files = [Path(m.__file__).resolve() for m in (
        b, b.backend, b.backend.massmotion, b.fuzimiao_wine, b.measures, b.replay, b.audit,
        audit_v2, timing, timing.report, diagnostics, paths, crossing, geometry, demand, rules_v2)]
    files.extend([Path(__file__).resolve(), b.backend.SIM / "rules.py", b.backend.SIM / "native_sdk_v2.py"])
    return {p.relative_to(root).as_posix(): sha(p) for p in files}


def _execution(ctx, screen, work, workers, *, platform=sys.platform):
    first = next(iter(work.values()))
    if platform not in ("linux", "win32") or first["simulation_threads"] != (1 if platform == "linux" else b.THREADS):
        raise ValueError("Invalid native platform or thread count")
    return b.core.plain(dict(
        preset=ctx.preset, protocol=ctx.protocol, capacity=ctx.adapter.capacity, screen=screen,
        workers=workers, threads=first["simulation_threads"], inputs=ctx.histories, platform=platform,
        model=first["model"], sdk_dir=first["sdk_dir"],
        sources=_sources(ctx.adapter.workspace), jobs={k: digest(b._native_job(j)) for k, j in work.items()}))


def _run(folder, job):
    native = b.fuzimiao_wine.run_native if sys.platform == "linux" else b.backend.massmotion.run_native_job
    native(folder, b._native_job(job), PRODUCTS, b.backend.SIM / "native_sdk_v2.py", KEY)


def _sealed(path):
    actual = sha(path)
    if read(path.with_suffix(".sha256")) != actual:
        raise ValueError("Changed sealed artifact " + str(path))
    return actual


def run(out, ctx, screen, work, workers):
    linux = sys.platform == "linux"
    if workers not in ((24, 48) if linux else range(1, b.MAX_WORKERS + 1)):
        raise ValueError("Unsupported native worker count")
    engine = os.environ["MM_CONSOLE"] if linux else b.backend.massmotion.CONSOLE
    if sha(engine) != ctx.preset["engine_sha256"]:
        raise ValueError("Unexpected MassMotion engine")
    record = _execution(ctx, screen, work, workers)
    freeze(out / "execution.json", record)
    with b.driver().native_executor(workers) as pool:
        pending = []
        for key, job in work.items():
            path = out / "scores" / key / "result.json"
            if path.with_suffix(".sha256").exists():
                _sealed(path)
                if read(path)["receipt"]["job_sha256"] != record["jobs"][key]:
                    raise ValueError("Changed archived job " + key)
                continue
            pending.append(pool.submit(_run, out / "t" / key, job))
        for future in as_completed(pending):
            future.result()


def _check_evidence(folder, rec):
    for name in ("frames.csv", "events.csv"):
        if sha(folder / name) != rec["receipt"]["products"][name]:
            raise ValueError("Changed native ledger " + str(folder / name))
    path = folder / "passages.csv"
    if sha(path) != rec["passages_sha256"] or digest(read(folder / "observations.json")) != rec["packet_sha256"]:
        raise ValueError("Changed passages or camera packet " + str(folder))
    with path.open(newline="") as stream:
        rows = csv.reader(stream)
        next(rows)
        events = [(int(i), ch, int(side), int(t), int(end)) for i, ch, side, t, end in rows]
    if channel_diagnostics(events) != rec["channel_diagnostics"]:
        raise ValueError("Channel diagnostics mismatch " + str(folder))


def _check_prefixes(prefixes, ctx, key, job, rec):
    seed = str(job["seed"])
    stock = ctx.histories[key.split("/")[0]]["upper_blind_stock_people"]
    for field in ("preissue_ground_digest", "prefix_roster_digest"):
        if job[field] != rec[field]:
            raise ValueError("Roster digest mismatch " + key)
    _match(prefixes["ground"], seed, rec["preissue_ground_digest"], "ground roster")
    _match(prefixes["rosters"], f"{seed}/{stock}", rec["prefix_roster_digest"], "full roster")
    _match(prefixes["packets"], f"{seed}/{stock}", rec["packet_sha256"], "camera packet")
    _match(prefixes["trajectories"], f"{seed}/{stock}", rec["receipt"]["receipt"]["prefix_sha256"],
           "trajectory")


def evaluate(stage, out, ctx, work, screen):
    root = ctx.adapter.workspace
    alignment = timing.report.validate_freeze_alignment(root)
    execution = read(out / "execution.json")
    if stage in ("verify", "report"):
        # Rebuild the original native payload on a different verification host.
        # Only the host paths and thread setting come from the sealed execution.
        work = {k: dict(j, model=execution["model"], sdk_dir=execution["sdk_dir"],
                        simulation_threads=execution["threads"]) for k, j in work.items()}
    elif execution["platform"] != sys.platform:
        raise ValueError("Replay on the original native platform")
    expected = _execution(ctx, screen, work, execution["workers"], platform=execution["platform"])
    if digest(execution) != digest(expected):
        raise ValueError("Changed execution configuration, platform, source or jobs")
    release = out / "release.json"
    if stage == "evaluate" and not release.exists():
        with ProcessPoolExecutor(max_workers=16 if sys.platform == "linux" else 2) as pool:
            pending = [pool.submit(_replay_v2, out, key, job, ctx.adapter.capacity)
                       for key, job in work.items() if not (out / "scores" / key / "result.sha256").exists()]
            for future in as_completed(pending):
                print(future.result(), "replayed", file=sys.stderr, flush=True)
    data, seals = {}, {}
    prefixes = dict(ground={}, rosters={}, packets={}, trajectories={})
    for key, job in work.items():
        path = out / "scores" / key / "result.json"
        seals[key] = _sealed(path)
        rec = data[key] = read(path)
        receipt = rec["receipt"]
        if receipt["job_sha256"] != execution["jobs"][key]:
            raise ValueError("Changed native job " + key)
        b.verify_receipt(receipt, job["seed"], job["action"]["id"], execution["threads"],
                         job["population_sha256"], execution["platform"])
        _check_prefixes(prefixes, ctx, key, job, rec)
        _check_evidence(out / "t" / key, rec)
    summary = summarize(ctx, data, root)
    archive = dict(execution_sha256=sha(out / "execution.json"), alignment=alignment, prefixes=prefixes,
                   scores=seals, summary=summary, evaluation_sha256=sha(Path(__file__)))
    if stage == "evaluate":
        freeze(release, archive)
        freeze(out / "release.sha256", sha(release))
    seal = _sealed(release)
    if digest(read(release)) != digest(archive):
        raise ValueError("Release mismatch")
    if stage in ("evaluate", "report"):
        export_tables(out, ctx, summary, data)
    if stage == "evaluate" and not ctx.preset["retain_transient_native"]:
        for key in work:
            for name in ("people.mmdb", "samples.bin"):
                (out / "t" / key / name).unlink(missing_ok=True)
    return dict(branches=len(work), release=seal, packets=len(prefixes["packets"]),
                trajectories=len(prefixes["trajectories"]),
                feasible={k: row["feasible"] for k, row in summary["cells"].items()})


def command(args, cfg):
    if (args.stage not in ("plan", "run", "evaluate", "verify", "report") or not args.out
            or any(getattr(args, k, None) is not None for k in ("config", "initializer", "assessment", "policy",
                                                               "dispatch_config", "reference", "frozen_workspace"))
            or cfg["id"] != args.preset or cfg["track"] != "B" or cfg["formal_benchmark_allowed"]
            or cfg["included_in_main_denominator"]):
        raise ValueError("Expected isolated Track B pilot with --out")
    root, out = args.workspace.resolve(), args.out.resolve()
    ctx, screen = prepare(root, cfg)
    work = dict(jobs(ctx))
    length = max(len(b.backend.native_path(out / "t" / k / "people.mmdb")) for k in work)
    if (length >= 185 and args.stage in ("plan", "run")) or len(work) != cfg[PHASE]["total_branches_planned"]:
        raise ValueError("Invalid branch count or native database path too long")
    info = dict(cells=len(ctx.histories), actions=len(ctx.actions), seeds=len(ctx.seeds),
                branches=len(work), max_native_path=length, lag_m=screen["lag_m"])
    if args.stage == "plan":
        return info
    with exclusive(out):
        if args.stage == "run":
            default = 24 if sys.platform == "linux" else b.MAX_WORKERS
            run(out, ctx, screen, work, default if args.workers is None else args.workers)
            return info
        return evaluate(args.stage, out, ctx, work, screen)

