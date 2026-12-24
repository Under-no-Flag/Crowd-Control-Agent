"""Isolated Track B Bund R4 probe with intermittent platform observations."""
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
import csv
from functools import lru_cache
from math import floor, isfinite
import os
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import mkdtemp
from types import SimpleNamespace

import numpy as np
import shapely as sh

from ...analysis import waterfront_v2_diagnostics as diagnostics
from ...evaluation.waterfront import audit_v3, timing
from ...orchestration import native_capacity
from ...provenance import digest, exclusive, freeze, read, sha, write
from ...simulation.waterfront import crossing, demand, geometry, paths, population, rules_v3
from ..track_a import bund as b

FPS = 5
PRODUCTS = ("people.mmdb", "samples.bin", "frames.csv", "events.csv")
KEY = "WATERFRONT_JOB"
UPPER_GOALS = ("WT_bend", "WT_park", "WT_mid", "WT_gallery")
LOWER_GOALS = ("WT_square", "WT_river", "WT_a5", "WT_square")
UNITS = dict(u0=0, u1=1, u2=2, u3=2, u4=3, u5=3)
# West, north, south. Scaling west preserves the north:south split.
EXIT_SHARES = {
    "V1": (.45, .55, .00), "B1": (.45, .55, .00),
    "V2": (.55, .25, .20), "B2": (.50, .15, .35),
    "V3": (.30, .00, .70), "B3": (.20, .00, .80),
}
GUIDE_6 = {"up_B2>WT_west", "up_V3>WT_west", "up_B3>WT_west"}
UPPER_BAYS = {
    "V1": (-100.0, -50.0, True),
    "B1": (-50.0, 15.0, False),
    "V2": (15.0, 75.0, True),
    "B2": (75.0, 155.0, False),
    "V3": (155.0, 215.0, True),
    "B3": (215.0, 300.0, False),
}


@lru_cache(maxsize=2)
def _upper_bay_slots(upper_poly):
    inner = upper_poly.buffer(-0.75)
    sh.prepare(inner)
    xmin, _, xmax, _ = inner.bounds
    slots = {}
    for bay, (lo, hi, _) in UPPER_BAYS.items():
        x, z = np.mgrid[floor(xmin):floor(xmax)+1, int(lo):int(hi)]
        ok = sh.intersects_xy(inner, x, z)
        slots[bay] = tuple(zip(x[ok].tolist(), z[ok].tolist()))
        minimum = {"B1": 800, "B2": 900, "B3": 1200}.get(bay, 500)
        if len(slots[bay]) < minimum:
            raise ValueError(f"{bay} has only {len(slots[bay])} interior slots")
    return slots


def population_v3(polys, targets, cell, preissue, seed, protocol):
    prefix, controls = protocol["issue_s"], protocol["controls_s"]
    cut = prefix * FPS
    lower = cell.get("lower_to_upper_people", 0)
    if type(lower) is not int or lower < 0:
        raise ValueError("lower_to_upper_people must be a nonnegative integer")
    rows = []

    def lateral(count, start, seconds):
        for group, x, z, goal, n in (
            ("north", 32, -61, "WT_river", (count+1)//2),
            ("south", 42, 111, "WT_north", count//2),
        ):
            for i in range(n):
                rows.append(dict(group=group, origin=group, kind="boundary", floor=geometry.LOW,
                                 xyz=[x, geometry.LEVEL[geometry.LOW], z], goal=goal, via=[],
                                 at=start + (2*i+1)*seconds*FPS//(2*n), release=0))

    for name in crossing.STRIPS:
        n = round(preissue[name + "_crossing_rate_people_min"] * prefix / 60)
        for row in crossing.boundary(name, n, 0, prefix):
            row["at"] -= population.CUT
            rows.append(row)
    lateral(round(preissue["promenade_rate_people_min"] * prefix / 60), 0, prefix)

    slots = _upper_bay_slots(polys[geometry.UP])
    dwell = float(cell["upper_residual_dwell_s"])
    scale = float(cell.get("west_exit_scale", 1.0))
    if not isfinite(scale):
        raise ValueError("Invalid west exit scale")
    for visible, field, offset in ((True, "visible_upper_stock", 11), (False, "blind_upper_stock", 29)):
        rng = Random(seed + offset)
        for bay, (_, _, observed) in UPPER_BAYS.items():
            if visible != observed:
                continue
            west, north, south = EXIT_SHARES[bay]
            west = min(.90, max(.05, west * scale))
            north_cut = west + (1 - west) * north / (north + south)
            for x, z in rng.sample(slots[bay], cell[field][bay]):
                release = cut + round(dwell * (.40 + 1.20 * rng.random()) * FPS)
                if release <= cut:
                    raise ValueError("Viewer released before or at issue")
                choice = rng.random()
                goal = ("WT_west" if choice < west else
                        "WT_north" if choice < north_cut else "WT_south")
                rows.append(dict(group="up_"+bay, origin="up_"+bay, kind="upper", floor=geometry.UP,
                                 xyz=[x, geometry.LEVEL[geometry.UP], z], goal=goal,
                                 via=[], at=0, release=release))
    boundary = len(rows)
    win = int(cell["crossing_window_s"])
    share = float(cell.get("eastbound_upper_share", .72))
    if not 0 <= share <= 1 or not 0 < win <= controls:
        raise ValueError("Invalid crossing window or upper share")
    for name, n in (("east", round(cell["eastbound_people"])),
                    ("west", round(cell.get("westbound_extra_people", 0)))):
        for j, row in enumerate(crossing.boundary(name, n, 0, win)):
            row["at"] += cut - population.CUT
            if name == "east":
                upper = floor(j * share)
                row["goal"] = (UPPER_GOALS[upper % 4] if floor((j+1)*share) > upper
                               else LOWER_GOALS[(j-upper) % 4])
            rows.append(row)
    n = round(lower)
    for group, x, z, count, goals in (
        ("lo_up_n", 36, -19, (n + 1) // 2, ("WT_park", "WT_mid", "WT_bend", "WT_park")),
        ("lo_up_s", 42, 111, n // 2, ("WT_park", "WT_mid", "WT_gallery", "WT_park")),
    ):
        for i in range(count):
            rows.append(dict(group=group, origin=group, kind="boundary", floor=geometry.LOW,
                             xyz=[x, geometry.LEVEL[geometry.LOW], z], goal=goals[i % len(goals)],
                             via=[], at=cut + (2*i+1)*win*FPS//(2*count), release=0))
    lateral(round(cell["promenade_lateral_people"]), cut, controls)
    if (any(r["goal"] not in targets for r in rows)
            or any(not 0 <= r["at"] < cut for r in rows[:boundary])
            or any(not cut <= r["at"] < cut + controls * FPS for r in rows[boundary:])):
        raise ValueError("Invalid probe birth frame or goal")
    return rows


GUIDE_CHANNELS = ("3", "4", "5", "6", "7", "8", "9")


def _portal_boxes(polys, targets, names, sizes):
    boxes = sorted(((dx, dz) for dx in sizes for dz in sizes),
                   key=lambda pair: pair[0] * pair[1], reverse=True)
    portals = {}
    for key, target in names:
        spot = targets[target]
        floor = spot["floor"]
        x, _, z = spot["xyz"]
        for dx, dz in boxes:
            if polys[floor].covers(sh.box(x - dx, z - dz, x + dx, z + dz)):
                portals[key] = dict(floor=floor, xyz=spot["xyz"], half_xz=[dx, dz])
                break
        else:
            raise ValueError(f"No safe portal for {target} on {floor}")
    return portals


def _guide_portals(polys, targets):
    names = (("WG_" + side + ch, "WT_" + side + ch) for ch in GUIDE_CHANNELS for side in ("a", "b"))
    return _portal_boxes(polys, targets, names, (4.0, 3.5, 3.0, 2.5, 2.0, 1.5, 1.15))


def _wide_exit_portals(polys, targets):
    keys = ("WT_north", "WT_south", "WT_west", "WT_bend", "WT_park", "WT_mid",
            "WT_gallery", "WT_square", "WT_river")
    return _portal_boxes(polys, targets, ((k, k) for k in keys), (5.0, 4.0, 3.0, 2.0, 1.15))


def _via_stair06(allowed, targets, origin, goal):
    # A lower-floor goal alone lets southern viewers descend via Stair08.
    if targets["WT_b6"]["floor"] != geometry.UP or targets["WT_a6"]["floor"] != geometry.LOW:
        raise ValueError("Invalid Stair06 targets")
    distance, crossings = 0.0, []
    for start, end in ((origin, "WT_b6"), ("WT_b6", "WT_a6"), ("WT_a6", goal)):
        leg = paths.shortest(allowed, start, end, "open", deny="5")
        if not leg:
            raise ValueError(f"Unreachable Stair06 leg {start}>{end}")
        crossings.extend((ch, side, round(distance + m, 2)) for ch, side, m in leg["crossings"])
        distance += leg["m"]
    if not crossings or crossings[0][:2] != ("6", 1):
        raise ValueError(f"Missing Stair06 descent for {origin}>{goal}")
    return dict(m=round(distance, 2), crossings=tuple(crossings))


def _screen(net, polys, targets, samples):
    graph = paths.graph_for(net, polys, targets, samples)
    pairs = sorted({(r["group"], r["goal"]) for r in samples})
    routes = {a+">"+g: dict(actions={}) for a, g in pairs}
    orders = {}
    for aid in rules_v3.ACTIONS_V3:
        def ever_open(ch, side):
            return any(rules_v3.admission(aid, ch, side, t) for t in range(0, 120, 5))

        allowed = {u: {v: edge for v, edge in edges.items()
                       if not edge[1] or ever_open(edge[1], edge[2])}
                   for u, edges in graph.items()}
        orders[aid] = {}
        for origin, goal in pairs:
            key = origin + ">" + goal
            guided = aid in ("u2", "u3", "u4", "u5") and key in GUIDE_6
            route = (_via_stair06(allowed, targets, origin, goal) if guided
                     else paths.shortest(allowed, origin, goal, "open"))
            if not route:
                raise ValueError(f"Unreachable {aid} {key}")
            if aid == "u0":
                routes[key]["open"] = route
            routes[key]["actions"][aid] = dict(wait_permitted=route)
            if aid == "u0":
                continue
            blocked_open = any(not ever_open(ch, s) for ch, s, _ in routes[key]["open"]["crossings"])
            # Northern B1 walkers can approach closed Stair04 even when the centroid uses Stair05.
            near_closed_down = aid in ("u2", "u4") and origin == "up_B1" and goal == "WT_west"
            if not (blocked_open or guided or near_closed_down):
                continue
            for ch, side, _ in route["crossings"]:
                if ch not in GUIDE_CHANNELS:
                    continue
                turns = orders[aid].setdefault(key, [])
                ends = "ab" if side == 0 else "ba"
                if ch == "3" and side == 1:
                    # WG_a3 would force a U-turn on LowerPromenade after descent.
                    ends = "b"
                for end in ends:
                    turn = "WG_" + end + ch
                    if not turns or turns[-1] != turn:
                        turns.append(turn)
    lag = {}
    for name in crossing.STRIPS:
        legs = [v["open"]["crossings"][0][2] for k, v in routes.items() if k.startswith(name+">")]
        lag[name] = max(legs) + 6
    return routes, orders, lag


def prepare(root, cfg):
    cells = {c["id"]: c for c in cfg["cells"]}
    actions, seeds = cfg["actions"], cfg["seeds"]
    protocol = {k: cfg[k] for k in ("dt_s", "fps", "issue_s", "controls_s", "follow_up_s")}
    threads = 1 if sys.platform == "linux" else int(cfg.get("simulation_threads", 4))
    if (tuple(actions) != rules_v3.ACTIONS_V3 or not cells or len(cells) != len(cfg["cells"])
            or not seeds or any(type(seed) is not int for seed in seeds) or len(set(seeds)) != len(seeds)
            or any(not hid.replace("_", "").isalnum() for hid in cells)
            or tuple(protocol.values()) != (.2, FPS, 180, 600, 900) or not 1 <= threads <= 8):
        raise ValueError("Invalid probe matrix, clock or threads")
    net, polys, targets, model = b._load_r4_network(root, cfg)
    adapter = b.BundSceneAdapter(workspace=root, scene_id=b.TRACK_A)
    adapter.capacity.update(resource_units=UNITS.copy(), follow_up_s=900, comparison_s=[600, 900],
                            model_sha256=cfg["model_sha256"], network_sha256=digest(net),
                            targets_sha256=digest(targets))
    rosters = {(hid, seed): population_v3(polys, targets, cell, cell.get("preissue", cfg["preissue_fixed"]),
                                          seed, protocol)
               for hid, cell in cells.items() for seed in seeds}
    samples = [r for rows in rosters.values() for r in rows]
    routes, orders, lag = _screen(net, polys, targets, samples)
    if any(c["crossing_window_s"] + max(lag.values())/1.25 + 30 > 600 for c in cells.values()):
        raise ValueError("Insufficient time for crossing approach")
    geo = dict(net=net, polys=polys, targets=targets, model=model, orders=orders,
               guide_portals=_guide_portals(polys, targets), exit_portals=_wide_exit_portals(polys, targets))
    ctx = SimpleNamespace(geometry=geo, preset=cfg, actions=actions, seeds=seeds, histories=cells,
                          threads=threads, protocol=protocol, adapter=adapter, rosters=rosters)
    return ctx, dict(lag_m=lag, paths=routes, network_sha256=digest(net), targets_sha256=digest(targets),
                     bay_slots={k: len(v) for k, v in _upper_bay_slots(polys[geometry.UP]).items()})


def jobs(ctx):
    geo = ctx.geometry
    prefix = ctx.protocol["issue_s"]
    for (hid, seed), rows in ctx.rosters.items():
        before = [r for r in rows if r["at"] < prefix * FPS]
        job = dict(mode="gate1", model=b.backend.native_path(geo["model"]),
                   model_sha256=ctx.preset["model_sha256"], sdk_dir=b.backend.native_path(b.backend.SIM),
                   fps=FPS, prefix=prefix, duration=ctx.protocol["follow_up_s"], simulation_threads=ctx.threads,
                   seed=seed, channels=demand.CHANNEL, targets=geo["targets"], edges=geo["net"]["edges"],
                   guide_portals=geo["guide_portals"], exit_portals=geo["exit_portals"],
                   rows=rows, population_sha256=digest(rows), prefix_roster_digest=digest(before),
                   preissue_ground_digest=digest([r for r in before if r["kind"] != "upper"]))
        for aid in ctx.actions:
            yield f"{hid}/{seed}/{aid}", dict(job, action={"id": aid}, orders=geo["orders"][aid])



def extract_public_packet_v3(folder, job, protocol=None):
    """Count line crossings between consecutive one-second samples by roster ID."""
    fps, issue = job["fps"], job["prefix"]
    period = (protocol or {}).get("sample_period_s", 10)
    cut = issue * fps
    receipt = read(folder / "gate1_receipt.json")
    b.common.require(receipt["success"] and not receipt["issues"], "Bund prefix engine failure")
    frames = np.loadtxt(folder / "frames.csv", delimiter=",", skiprows=1, dtype=int, ndmin=2, max_rows=cut)
    b.common.require(
        len(frames) == cut
        and np.array_equal(frames[:, 0], np.arange(cut))
        and np.all(frames[:, 1] == frames[:, 3:6].sum(axis=1))
        and np.all(frames[:, 2] == frames[:, 3] + frames[:, 5]),
        "Broken Bund prefix ledger",
    )
    with (folder / "events.csv").open(encoding="utf8") as stream:
        events = [r for r in csv.DictReader(stream) if int(r["frame"]) < cut]
    b.common.require(
        not any(e["event"] == "failed" for e in events)
        and sum(e["event"] == "in" for e in events) == frames[-1, 2]
        and sum(e["event"] == "out" for e in events) == frames[-1, 3],
        "Invalid Bund prefix events",
    )
    data = np.fromfile(folder / "samples.bin", dtype=b.measures.SAMPLES)
    data = data[data["frame"] < cut]
    counts = frames[fps - 1 :: fps, 5]
    b.common.require(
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
        for i, (axis, line, center, width, depth, height) in enumerate(b._WINDOWS):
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
                        camera=b.PUBLIC_CAMERAS[i],
                        observed_at=second,
                        available_at=second + lag,
                        occupancy_people=int(visible.sum()),
                        forward_crossings_people=int(flows[i, 0]),
                        reverse_crossings_people=int(flows[i, 1]),
                    )
                )
                flows[i] = 0
        if second % period == 0:
            for bay, (lo, hi, visible) in UPPER_BAYS.items():
                if visible:
                    inside = (cur["y"] >= 2.0) & (cur["z"] >= lo) & (cur["z"] < hi)
                    observations.append(dict(camera="Upper_" + bay, observed_at=second,
                                             available_at=second, occupancy_people=int(inside.sum())))
        prev = cur
    packet = dict(issue_time=issue, observations=observations)
    freeze(folder / "observations.json", packet)
    return packet


def _effective_v3(aid, stats, events, anomalies, cfg):
    if aid == "u0":
        return True
    if anomalies.get("closed") or cfg["resource_units"][aid] > cfg["resource_budget"]:
        return False
    counts = stats["control_counts"]
    end = cfg["controls_s"] * FPS
    if aid in ("u2", "u3", "u4", "u5"):
        active = ("51", "61", "40", "70") if aid in ("u2", "u4") else ("41", "51", "61", "70")
        vertical = any(counts.get(k) for k in active)
        if aid in ("u4", "u5"):
            return vertical and any(counts.get(k) for k in ("N0", "N1", "S0", "S1"))
        if vertical:
            return True
    return any(ch in ("N", "S") and 0 <= t < end
               and rules_v3.admission(aid, ch, side, t/FPS)
               and not rules_v3.admission("u0", ch, side, t/FPS)
               for _, ch, side, t, _ in events)


def channel_diagnostics(events):
    return diagnostics.compute_channel_retention_diagnostics(
        (r for r in events if r[3] >= 0), fps=FPS, horizon_s=900)


def _verify_receipt(receipt, seed, aid, threads, roster, platform):
    native, proc = receipt["receipt"], receipt["process"]
    if platform == "linux":
        b.verify_receipt(receipt, seed, aid, threads, roster, platform)
    else:
        b.common.require(
            platform == "win32" and native["success"] and native["seed"] == seed
            and proc["exit_code"] == 0 and 1 <= threads <= 8
            and native["simulation_threads"] == proc["threads"] == threads
            and native["action"] == aid and native["population_sha256"] == roster
            and native["native_database_sha256"] == receipt["products"]["people.mmdb"]
            and not native["issues"] and not b._forbidden_anomalies(native["anomalies"])
            and native["failed"] == native["max_mass_residual"] == 0
            and native["remaining"] >= 0 and native["outside"] >= 0
            and native["born"] == native["exits"] + native["remaining"]
            and (native["remaining"] or not native["anomalies"].get("partial")),
            "Invalid Windows probe receipt")
    b.common.require(native["gate_checks"] == 18 * (180 + 900) * FPS
                     and len(native["gate_ends"]) == 18, "Gate coverage")


def _run_local_v3(folder, job, workers=1):
    job = b._native_job(job)
    threads = job["simulation_threads"]
    if workers != 1 or not 1 <= threads <= 8 or len(str(folder / "people.mmdb")) >= 185:
        raise ValueError("Invalid local probe capacity or path")
    folder.mkdir(parents=True, exist_ok=True)
    jobfile, proc = folder / "gate1_job.json", folder / "gate1_process.json"
    receipt, seal = folder / "gate1_receipt.json", folder / "gate1_files.json"
    products = (*PRODUCTS, receipt.name)
    if seal.exists():
        if (digest(read(jobfile)) != digest(job) or read(seal) != {n: sha(folder/n) for n in products}
                or read(proc)["threads"] != threads or read(proc)["exit_code"] != 0
                or read(proc)["host_slot_limit"] != workers):
            raise ValueError(f"Changed native archive {folder}")
        return read(receipt)
    prior = [folder/n for n in (*products, jobfile.name, proc.name, "gate1.log") if (folder/n).exists()]
    prior.extend(folder.glob("*.mmdb-*"))
    if prior:
        interrupted = Path(mkdtemp(dir=folder, prefix="interrupted_gate1_"))
        for p in prior:
            p.replace(interrupted/p.name)
    write(jobfile, job)
    engine = b.backend.massmotion
    args = [str(engine.CONSOLE), "--project", str(engine.INSTALL/"Examples/Journey_Simple.mm"),
            "--scriptfile", str(b.backend.SIM/"native_sdk_v3.py"), "--threads", str(threads)]
    with (folder/"gate1.log").open("wb") as log:
        code = native_capacity.launch_console(
            args, env={**os.environ, KEY: str(jobfile)}, stdout=log, stderr=subprocess.STDOUT,
            on_exit=lambda record: write(proc, dict(record, threads=threads, host_slot_limit=workers)))
    result = read(receipt) if receipt.exists() else {}
    if (code or not result.get("success") or result["simulation_threads"] != threads
            or result["native_database_sha256"] != sha(folder/"people.mmdb")):
        raise RuntimeError(f"Native failure {folder} ({code}) {result.get('traceback')}")
    write(seal, {n: sha(folder/n) for n in products})
    return result


def _breakdown(rec):
    stats = rec["stats"]
    native = rec["receipt"]["receipt"]
    row = dict(runtime_s=stats["runtime_s"], remaining=native["remaining"], outside=native["outside"],
               peak_tail_m=max(q["peak_tail"] for q in stats["queues"].values()))
    for name, grid in sorted(stats["surface"].items()):
        row[name+"_sustained_s"] = grid["sustained"]
    for name, q in sorted(stats["queues"].items()):
        row[name+"_peak_tail_m"] = q["peak_tail"]
    for ch, flow in sorted(rec["flows"].items()):
        row[ch+"_peak_60s"] = flow["peak"]
    for ch in "NS":
        d = rec["channel_diagnostics"][ch]
        row[ch+"_peak_density_p_m2"] = d["density_summary"]["peak_density_p_m2"]
        row[ch+"_in600"] = d["occupancy_1hz_summary"]["at_600s"]
        row[ch+"_entries_600s"] = sum(stats["control_counts"][ch+s] for s in "01")
    row.update(stats["cy_counts"])
    return row



def _replay_v3(out, key, job, cfg):
    folder = out / "t" / key
    job = b._native_job(job)
    aid = job["action"]
    result, events, raw = audit_v3.verify_v3(folder, job, PRODUCTS)
    # verify_v3 reconciles every ledger row. Preserve its maximum residual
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
    cy_counts = {"CY"+str(d): sum(ch == "CY" and side == d and 0 <= t < cfg["controls_s"]*FPS
                                  for _, ch, side, t, _ in events) for d in (0, 1)}
    stats["control_counts"].update(cy_counts)
    rows = b._facility_rows(job, events, stats, cfg)
    b.common.require(len(rows) == 31, "Missing Bund facilities")
    score = dict(
        margin=int(any(r["exceedance"] for r in rows)),
        J=result["travel_s"] + cfg["primary_terminal_s"] * (result["alive"] + result["outside"]),
        effective=_effective_v3(aid, stats, events, result["anomalies"], cfg),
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
    _verify_receipt(
        receipt, job["seed"], aid, job["simulation_threads"], job["population_sha256"], sys.platform
    )
    packet = extract_public_packet_v3(folder, job)
    record = b.core.plain(dict(
        receipt=receipt, score=score, facilities=rows, packet_sha256=digest(packet),
        preissue_ground_digest=job["preissue_ground_digest"], prefix_roster_digest=job["prefix_roster_digest"],
        passages_sha256=stats["passages_sha256"], channel_diagnostics=channel_diagnostics(events),
        stats=dict(clean=clean, runtime_s=result["runtime_s"], cy_counts=cy_counts, queues=stats["queues"], surface=stats["surface"],
                   control_counts=stats["control_counts"]),
        flows={ch: b.audit.roll(events, FPS, job["duration"], ch) for ch in (*b.replay.CHANNELS, "CY")}))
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
    cells, branches, channels, facilities = [], [], [], []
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
                facilities.append(dict(common, **_breakdown(rec)))
                branches.append(dict(common, effective=rec["score"]["effective"], grade=view["grade"],
                                     feasible=view["feasible"], cost_s=view["cost"], saved_s=-view["delta"],
                                     hard="|".join(view["hard"]), events="|".join(view["events"]),
                                     reasons="|".join(view["reasons"]), packet_sha256=rec["packet_sha256"],
                                     prefix_sha256=rec["receipt"]["receipt"]["prefix_sha256"]))
                for ch in "NS":
                    channels.append(dict(common, channel=ch, **dict(_flatten(rec["channel_diagnostics"][ch]))))
        cells.append(row)
    for name, rows in (("cells", cells), ("branches", branches), ("channel_diagnostics", channels),
                       ("facility_breakdown", facilities)):
        with (out / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(dict.fromkeys(k for row in rows for k in row)))
            writer.writeheader()
            writer.writerows(rows)


def _sources(root):
    files = [Path(m.__file__).resolve() for m in (
        b, b.backend, b.backend.massmotion, b.fuzimiao_wine, b.measures, b.replay, b.audit,
        audit_v3, timing, timing.report, diagnostics, native_capacity, population, paths, crossing, geometry, demand, rules_v3)]
    files.extend([Path(__file__).resolve(), b.backend.SIM / "rules.py", b.backend.SIM / "native_sdk_v3.py"])
    return {p.relative_to(root).as_posix(): sha(p) for p in files}


def _execution(ctx, screen, work, workers, *, platform=sys.platform):
    first = next(iter(work.values()))
    if platform not in ("linux", "win32") or first["simulation_threads"] != (1 if platform == "linux" else ctx.preset.get("simulation_threads", 4)):
        raise ValueError("Invalid native platform or thread count")
    return b.core.plain(dict(
        preset=ctx.preset, protocol=ctx.protocol, capacity=ctx.adapter.capacity, screen=screen,
        workers=workers, threads=first["simulation_threads"], inputs=ctx.histories, platform=platform,
        model=first["model"], sdk_dir=first["sdk_dir"],
        sources=_sources(ctx.adapter.workspace), jobs={k: digest(b._native_job(j)) for k, j in work.items()}))


def _run(folder, job, workers):
    if sys.platform == "linux":
        b.fuzimiao_wine.run_native(folder, b._native_job(job), PRODUCTS, b.backend.SIM/"native_sdk_v3.py", KEY)
    else:
        _run_local_v3(folder, job, workers)


def _sealed(path):
    actual = sha(path)
    if read(path.with_suffix(".sha256")) != actual:
        raise ValueError("Changed sealed artifact " + str(path))
    return actual


def run(out, ctx, screen, work, workers):
    linux = sys.platform == "linux"
    if workers not in ((24, 48) if linux else (1,)):
        raise ValueError("Unsupported native worker count")
    engine = os.environ["MM_CONSOLE"] if linux else b.backend.massmotion.CONSOLE
    if sha(engine) != ctx.preset["engine_sha256"]:
        raise ValueError("Unexpected MassMotion engine")
    record = _execution(ctx, screen, work, workers)
    freeze(out / "execution.json", record)
    executor = (b.fuzimiao_wine.wine_executor(workers, slot_limit=workers) if linux
                else ThreadPoolExecutor(max_workers=workers))
    with executor as pool:
        pending = []
        for key, job in work.items():
            path = out / "scores" / key / "result.json"
            if path.with_suffix(".sha256").exists():
                _sealed(path)
                if read(path)["receipt"]["job_sha256"] != record["jobs"][key]:
                    raise ValueError("Changed archived job " + key)
                continue
            pending.append(pool.submit(_run, out / "t" / key, job, workers))
        for future in as_completed(pending):
            future.result()


def _check_evidence(folder, rec):
    for name in ("frames.csv", "events.csv"):
        if sha(folder / name) != rec["receipt"]["products"][name]:
            raise ValueError("Changed native ledger " + str(folder / name))
    path = folder / "passages.csv"
    packet = read(folder / "observations.json")
    if sha(path) != rec["passages_sha256"] or digest(packet) != rec["packet_sha256"]:
        raise ValueError("Changed passages or camera packet " + str(folder))
    with path.open(newline="") as stream:
        rows = csv.reader(stream)
        next(rows)
        events = [(int(i), ch, int(side), int(t), int(end)) for i, ch, side, t, end in rows]
    if channel_diagnostics(events) != rec["channel_diagnostics"]:
        raise ValueError("Channel diagnostics mismatch " + str(folder))
    return packet


def _camera_means(packet):
    """Mean upper occupancy and two-direction crossing totals over the 180 s prefix."""
    samples = {}
    for row in packet["observations"]:
        if not 0 < row["observed_at"] <= row["available_at"] <= packet["issue_time"]:
            raise ValueError("Camera observation outside prefix")
        samples.setdefault(row["camera"], []).append(row)
    result = {}
    for name in ("Upper_V1", "Upper_V2", "Upper_V3"):
        rows = samples[name]
        result[name] = sum(r["occupancy_people"] for r in rows) / len(rows)
    for i, name in enumerate(b.PUBLIC_CAMERAS, 1):
        result[f"C{i}"] = sum(r["forward_crossings_people"] + r["reverse_crossings_people"]
                             for r in samples[name])
    return result


def _match(seen, key, value, label):
    if seen.setdefault(key, value) != value:
        raise ValueError(f"Different pre-issue {label} for {key}")


def _check_prefixes(prefixes, ctx, key, job, rec):
    hid, seed, _ = key.split("/")
    cell = ctx.histories[hid]
    history = digest(cell.get("preissue", ctx.preset["preissue_fixed"]))
    pair = hid + "/" + seed
    for field in ("preissue_ground_digest", "prefix_roster_digest"):
        if job[field] != rec[field]:
            raise ValueError("Roster digest mismatch " + key)
    _match(prefixes["ground"], history, rec["preissue_ground_digest"], "ground roster")
    _match(prefixes["rosters"], pair, rec["prefix_roster_digest"], "full roster")
    _match(prefixes["packets"], pair, rec["packet_sha256"], "camera packet")
    _match(prefixes["trajectories"], pair, rec["receipt"]["receipt"]["prefix_sha256"],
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
            pending = [pool.submit(_replay_v3, out, key, job, ctx.adapter.capacity)
                       for key, job in work.items() if not (out / "scores" / key / "result.sha256").exists()]
            for future in as_completed(pending):
                print(future.result(), "replayed", file=sys.stderr, flush=True)
    data, seals, camera_means = {}, {}, {}
    prefixes = dict(ground={}, rosters={}, packets={}, trajectories={})
    for key, job in work.items():
        path = out / "scores" / key / "result.json"
        seals[key] = _sealed(path)
        rec = data[key] = read(path)
        receipt = rec["receipt"]
        if receipt["job_sha256"] != execution["jobs"][key]:
            raise ValueError("Changed native job " + key)
        _verify_receipt(receipt, job["seed"], job["action"]["id"], execution["threads"],
                         job["population_sha256"], execution["platform"])
        folder = out / "t" / key
        if (receipt["process"]["host_slot_limit"] != execution["workers"]
                or read(folder/"gate1_process.json") != receipt["process"]
                or digest(read(folder/"gate1_job.json")) != receipt["job_sha256"]
                or read(folder/"gate1_files.json") != receipt["products"]
                or sha(folder/"gate1_receipt.json") != receipt["products"]["gate1_receipt.json"]):
            raise ValueError("Changed process or receipt " + key)
        _check_prefixes(prefixes, ctx, key, job, rec)
        packet = _check_evidence(folder, rec)
        pair = key.rsplit("/", 1)[0]
        if pair not in camera_means:
            camera_means[pair] = _camera_means(packet)
    summary = summarize(ctx, data, root)
    archive = dict(execution_sha256=sha(out / "execution.json"), alignment=alignment, prefixes=prefixes,
                   camera_means=camera_means, scores=seals, summary=summary, evaluation_sha256=sha(Path(__file__)))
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
        raise ValueError("Expected isolated Track B probe with --out")
    root, out = args.workspace.resolve(), args.out.resolve()
    ctx, screen = prepare(root, cfg)
    work = dict(jobs(ctx))
    length = max(len(b.backend.native_path(out / "t" / k / "people.mmdb")) for k in work)
    if (length >= 185 and args.stage in ("plan", "run")) or len(work) != cfg["total_branches_planned"]:
        raise ValueError("Invalid branch count or native database path too long")
    workers = args.workers if args.workers is not None else (
        24 if sys.platform == "linux" else cfg.get("default_workers", 1))
    if workers not in ((24, 48) if sys.platform == "linux" else (1,)):
        raise ValueError("Unsupported probe worker count")
    detours = {a: [k for k, r in screen["paths"].items()
                   if k.startswith("east>") and k.split(">")[1] in UPPER_GOALS
                   and not any(ch in ("4", "5", "6", "7", "8") and side == 0
                               for ch, side, _ in r["actions"][a]["wait_permitted"]["crossings"])]
               for a in ctx.actions}
    info = dict(workers=workers, simulation_threads=ctx.threads, bay_slots=screen["bay_slots"],
                od_pairs=len(screen["paths"]), upper_routes_outside_04_08=detours,
                cells=len(ctx.histories), actions=len(ctx.actions), seeds=len(ctx.seeds),
                branches=len(work), max_native_path=length, lag_m=screen["lag_m"])
    if args.stage == "plan":
        return info
    with exclusive(out):
        if args.stage == "run":
            run(out, ctx, screen, work, workers)
            return info
        return evaluate(args.stage, out, ctx, work, screen)

