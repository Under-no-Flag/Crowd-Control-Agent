"""Nanjing Fuzimiao Track A: 5D continuous latent space, prefix calibration, and native bank."""

from __future__ import annotations

from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import csv
import gzip
from math import ceil, floor, dist, isfinite, sqrt
from pathlib import Path
from random import Random
import shutil
import sys

import numpy as np
from shapely.geometry import Point

from ...evaluation import fuzimiao_replay as fzm_replay
from ...evaluation import monotone_certification as mcert
from ...evaluation import urban_prefix_calibration as upc
from ...evaluation.urban_oracle_v2 import classify_panel_v2
from ...observations.urban_compatibility import compatible_pool
from ...orchestration.native_capacity import MAX_WORKERS, THREADS, reserve_workers
from ...orchestration.wine_throughput import win
from ...provenance import digest, exclusive, freeze, read, sha
from ...simulation import fuzimiao as fzm, massmotion
from ...simulation.lkf_gate2_native import DIRECTIONS, Policy
from ...simulation.lkf_scene import _arrivals, random_stream
from ...simulation.urban_control_geometry import footprint
from ...simulation.urban_geometry import compile_scene
from ..lkf_track_b import PRODUCTS
from . import common

HERE = Path(__file__).resolve()
PACKAGE = HERE.parents[2]
SIM = PACKAGE / "simulation"
WORKER = HERE.with_name("fuzimiao_sdk.py")
KEY = "CROWD_CONTROL_FZM_TA"

FEATURES = (
    "square_blind_stock_people",
    "square_residual_dwell_s",
    "crossing_people_min",
    "south_share",
    "perimeter_secondary_multiplier",
)
RESIDENT_ORIGIN = "RES_SQUARE"
RESIDENT_NODE = "square_inner"
# Legal under all u0..u5 (explicitly excludes north_outer which u5 blocks as entry-only).
RESIDENT_DESTINATIONS = (
    ("south_outer", 0.30),
    ("wuyi_outer", 0.15),
    ("west_outer", 0.55),
)


def hidden_truth_state(history: dict, protocol: dict, *, mode: str = "drawn_in_forecast") -> dict[str, float]:
    forecast = history["demand"]["future_forecast"]
    if mode == "nominal":
        return {k: float(forecast[k]["point"]) for k in FEATURES}
    common.require(mode == "drawn_in_forecast", "Unknown truth state mode")
    domain = common.forecast_domain_filtered(protocol["feature_bounds"], forecast)
    rng = Random(int(digest({"namespace": protocol["draw_namespace"], "role": "hidden_truth_state",
                             "history_id": history["id"], "history_seed": int(history["history_seed"])}), 16))
    state = {}
    for k in FEATURES:
        lo, hi = domain[k]
        state[k] = (float(rng.randint(ceil(lo), floor(hi))) if k == FEATURES[0]
                    else round(rng.uniform(lo, hi), 6))
        common.require(lo <= state[k] <= hi, f"Out-of-domain truth for {k}")
    return state


def _pick_resident_dest(rng) -> str:
    u = rng.random()
    acc = 0.0
    for dest, prob in RESIDENT_DESTINATIONS:
        acc += prob
        if u <= acc:
            return dest
    return RESIDENT_DESTINATIONS[-1][0]


_SQUARE_POLY_CACHE: dict[tuple[int, float], tuple] = {}


def _square_polygon(geometry: dict, wall_clearance_m: float):
    key = (id(geometry), wall_clearance_m)
    cached = _SQUARE_POLY_CACHE.get(key)
    if cached is not None:
        return cached
    parts = compile_scene(geometry)[0]["pieces"]
    sq = next(p for p in parts if p["role"] == "floor" and p["id"] == f"floor_{RESIDENT_NODE}")
    poly = footprint(sq["geometry"]).buffer(-wall_clearance_m)
    common.require(not poly.is_empty and poly.area >= 100.0, "Invalid floor_square_inner usable area")
    z_elev = float(geometry["nodes"][RESIDENT_NODE][2])
    out = (poly, z_elev)
    _SQUARE_POLY_CACHE[key] = out
    return out


def place_square_residents(
    geometry: dict,
    seed: int,
    count: int,
    *,
    spacing_m: float = 0.70,
    wall_clearance_m: float = 0.35,
) -> list[list[float]]:
    """Deterministically place non-overlapping t=0 residents inside floor_square_inner."""
    if count <= 0:
        return []
    poly, z_elev = _square_polygon(geometry, wall_clearance_m)
    minx, miny, maxx, maxy = poly.bounds
    rng = random_stream(seed, "fzm-ta-square-slots")
    placed: list[list[float]] = []
    max_attempts = max(20000, count * 200)
    for _ in range(max_attempts):
        if len(placed) >= count:
            break
        x = minx + rng.random() * (maxx - minx)
        y = miny + rng.random() * (maxy - miny)
        pt = Point(x, y)
        if not poly.contains(pt):
            continue
        if all(dist((x, y), (q[0], q[1])) >= spacing_m for q in placed):
            placed.append([round(x, 4), round(y, 4), z_elev])
    common.require(len(placed) == count, f"Could only place {len(placed)}/{count} square_inner residents")
    return placed


def population_track_a(
    scene: dict,
    geometry: dict,
    history: dict,
    state: dict,
    seed: int,
    *,
    prefix_only: bool = False,
) -> dict:
    """Build causal 5D continuous Fuzimiao Track A roster + initial blind residents."""
    common.require(set(state) == set(FEATURES), f"Expected Fuzimiao Track A 5D features, got {set(state)}")
    common.require(all(type(v) in (int, float) and isfinite(v) for v in state.values()), "Nonfinite state")
    stock = int(round(state["square_blind_stock_people"]))
    dwell_s = float(state["square_residual_dwell_s"])
    crossing = float(state["crossing_people_min"])
    south_share = float(state["south_share"])
    perim_mult = float(state["perimeter_secondary_multiplier"])
    common.require(0 <= stock <= 200 and dwell_s > 0 and 0 < south_share < 1 and 0 < crossing <= 500 and perim_mult > 0,
                   "Fuzimiao Track A state outside physical support")

    fps = int(scene["fps"])
    issue = int(scene["issue_s"])
    issue_frame = issue * fps
    pre = history["demand"]["preissue"]
    forecast = history["demand"]["future_forecast"]
    fc_cross = float(forecast["crossing_people_min"]["point"])
    fc_share = float(forecast["south_share"]["point"])

    # 1. Blind-zone initial residents at frame=0 on floor_square_inner
    slots = place_square_residents(geometry, seed, stock)
    raw_rows = []
    resident_holds = []
    for idx, xyz in enumerate(slots):
        rng = random_stream(seed, "fzm-ta-res", idx)
        dest = _pick_resident_dest(rng)
        hold_s = dwell_s * (0.70 + 0.60 * rng.random())
        raw_rows.append(dict(
            arrival_frame=0,
            initial=True,
            route=RESIDENT_ORIGIN,
            origin=RESIDENT_ORIGIN,
            position=xyz,
            destination=dest,
            activity=None,
            dwell_frames=issue_frame,
            _res_idx=idx,
        ))
        resident_holds.append(issue_frame + round(hold_s * fps))

    # 2. Pre-issue continuous warm-up flows (strictly t < issue_s, independent of square_residual_dwell_s)
    # Couples crossing, south_share, perimeter_secondary_multiplier, and square_blind_stock_people
    # to the 4 public cameras (west_staging, wende_deck_n, north_staging, east_perimeter_n).
    south_ratio = (crossing * south_share) / max(1.0, fc_cross * fc_share)
    north_ratio = (crossing * (1.0 - south_share)) / max(1.0, fc_cross * (1.0 - fc_share))
    pre_routes = (
        (
            "pre_west_south", "west_outer", "south_outer", None, 0,
            0, issue - 5,
            max(1.0, float(pre["west_south_people_min"]) * (0.55 + 0.45 * south_ratio)
                + float(pre.get("stock_west_slope", 0.08)) * stock),
        ),
        (
            # Starts t=0..90s so northbound walkers cross wende_deck_n at t=236..296s before issue_s=300s
            "pre_south_west", "south_outer", "west_outer", None, 0,
            0, 90,
            max(1.0, float(pre["south_west_people_min"]) * (0.45 + 0.55 * north_ratio)),
        ),
        (
            "pre_north_square", "north_outer", "west_outer", "square_inner", 25,
            0, issue - 5,
            max(1.0, float(pre["north_people_min"]) * perim_mult
                + float(pre.get("stock_north_slope", 0.04)) * stock),
        ),
        (
            "pre_east_west", "east_outer", "west_outer", None, 0,
            0, issue - 5,
            max(1.0, float(pre["east_people_min"]) * perim_mult),
        ),
    )
    for rid, orig, dest, act, dw, t0, t1, rate in pre_routes:
        rng = random_stream(seed, "fzm-ta-pre", rid)
        for frame in _arrivals(rng, t0, t1, rate, fps):
            if frame < issue_frame:
                raw_rows.append(dict(
                    arrival_frame=frame,
                    initial=False,
                    route=rid,
                    origin=orig,
                    destination=dest,
                    activity=act,
                    dwell_frames=dw * fps,
                ))

    # 3. Post-issue controlled-window arrivals (omitted in fast prefix-only calibration runs)
    if not prefix_only:
        rates_map = {
            "south": crossing * south_share,
            "north": crossing * (1.0 - south_share),
        }
        for r in scene["routes"]:
            if r["start_s"] < 0:
                continue  # Track A uses explicit continuous pre-issue block above
            rng = random_stream(seed, "fzm-ta-fut", r["id"])
            if r["rate"] in rates_map:
                rate = rates_map[r["rate"]]
            else:
                rate = float(r["rate"]) * perim_mult
            arrivals = list(_arrivals(rng, issue + r["start_s"], issue + r["stop_s"], rate, fps))
            if r["rate"] in rates_map:
                common.require(len(arrivals) >= 2, f"Missing sustained river arrivals on {r['id']}")
            for frame in arrivals:
                raw_rows.append(dict(
                    arrival_frame=frame,
                    initial=False,
                    route=r["id"],
                    origin=r["origin"],
                    destination=r["destination"],
                    activity=r["activity"],
                    dwell_frames=int(r["dwell_s"]) * fps,
                ))

    raw_rows.sort(key=lambda row: (row["arrival_frame"], not row["initial"], row["route"]))
    roster = []
    releases = {}
    for index, row in enumerate(raw_rows):
        res_idx = row.pop("_res_idx", None)
        row["roster_index"] = index
        if res_idx is not None:
            releases[str(index)] = resident_holds[res_idx]
        roster.append(row)
    return {"roster": roster, "resident_release_frames": releases}


def compile_scene_and_layout(root: Path, scene: dict):
    for k in ("geometry", "model"):
        common.require(sha(root / scene[k]) == scene[k + "_sha256"], f"Frozen Qinhuai {k} changed")
    geometry = read(root / scene["geometry"])
    network = fzm.RiverNetwork(geometry)
    audit = network.audit(scene)
    layout = fzm.compile_layout(scene, geometry, network)
    return geometry, network, layout, audit


def build_job(
    root: Path,
    scene: dict,
    geometry: dict,
    layout: dict,
    history: dict,
    state: dict,
    seed: int,
    action: dict,
    *,
    wine: bool,
    threads: int,
    prefix_only: bool = False,
    formal_benchmark_allowed: bool = False,
    included_in_main_denominator: bool = True,
) -> dict:
    path = win if wine else str
    pop = population_track_a(scene, geometry, history, state, seed, prefix_only=prefix_only)
    issue, fps = int(scene["issue_s"]), int(scene["fps"])
    frames = issue * fps if prefix_only else (issue + int(scene["after_issue_s"])) * fps
    inventory = sorted({
        k
        for a in scene["actions"]
        for m in a["mechanisms"]
        for k in m.get("allowed", m.get("gated_approaches", []))
    })
    return dict(
        mode="gate1",
        source_dir=path(SIM),
        model=path(root / scene["model"]),
        model_sha256=scene["model_sha256"],
        geometry=path(root / scene["geometry"]),
        geometry_sha256=scene["geometry_sha256"],
        simulation_threads=threads,
        seed=seed,
        fps=fps,
        issue_frame=issue * fps,
        gate_inventory=inventory,
        stop_frame=(issue + int(scene["control_duration_s"])) * fps,
        frames=frames,
        action=action,
        population=pop,
        population_sha256=digest(pop),
        resident_nodes={RESIDENT_ORIGIN: RESIDENT_NODE},
        routing=layout["routing"][action["id"]],
        sample_s=scene["observations"]["sample_s"],
        lags=scene["observations"]["base_latency_s"],
        included_in_main_denominator=included_in_main_denominator,
        formal_benchmark_allowed=formal_benchmark_allowed,
        **{k: layout[k] for k in ("endpoints", "portals", "sensors", "external_nodes")},
    )


def verify_prefix_branch(folder: Path, job: dict, scene: dict) -> dict:
    """Verify a short prefix-only Qinhuai Track A run and return its public observation packet."""
    files = read(folder / "gate1_files.json")
    common.require(
        digest(read(folder / "gate1_job.json")) == digest(job)
        and set(files) == {*PRODUCTS, "gate1_receipt.json"}
        and all(sha(folder / k) == v for k, v in files.items()),
        f"Changed prefix products at {folder}",
    )
    native = read(folder / "gate1_receipt.json")
    common.require(
        native["success"] is True
        and native["sqlite_quick_check"] == "ok"
        and native["max_mass_residual"] == 0
        and native["exit_errors"] == 0
        and native["route_audit_errors"] == 0
        and native["pending_at_initial_frame"] == 0
        and native["simulation_threads"] == job["simulation_threads"] and native["seed"] == job["seed"]
        and native["population_sha256"] == job["population_sha256"],
        f"Failed prefix native audit at {folder}",
    )
    obs = read(folder / "observations.json")
    public = set(scene["observations"]["public"])
    common.require(
        obs["issue_time"] == scene["issue_s"]
        and {r["camera"] for r in obs["observations"]} == public
        and all(0 < r["observed_at"] <= r["available_at"] <= obs["issue_time"] for r in obs["observations"]),
        f"Invalid public observation packet at {folder}",
    )
    return obs


def _audit_static_navmesh_pins(folder: Path, unfinished: list[int], frames: int, fps: int) -> list[dict]:
    """Keep only the last minute of samples for the unfinished roster indices."""
    width = 60 * fps
    tails = {rid: [] for rid in sorted(unfinished)}
    with gzip.open(folder / "trajectories.csv.gz", "rt", newline="") as stream:
        rows = csv.reader(stream)
        next(rows, None)
        for row in rows:
            frame = int(row[0])
            if frames - width < frame <= frames:
                rid = int(row[1])
                if rid in tails:
                    tails[rid].append((frame, float(row[2]), float(row[3]), row[6], row[7]))

    pins = []
    for rid, tail in tails.items():
        error = f"Unfinished trips at {folder}: roster_index {rid}"
        common.require(
            len(tail) == width and all(r[0] == t for t, r in enumerate(tail, frames - width + 1)),
            f"{error} lacks a complete terminal minute",
        )
        _, xs, ys, objects, activities = zip(*tail)
        obj = objects[-1]
        common.require(
            len(set(objects)) == 1 and obj.startswith(("route_", "floor_")),
            f"{error} did not stay on a single route or floor",
        )
        common.require(set(activities) == {"travel"}, f"{error} was not in travel throughout the terminal minute")
        common.require(
            all(all(map(isfinite, axis)) and max(axis) - min(axis) <= 1e-3 for axis in (xs, ys)),
            f"{error} is not stationary",
        )
        pins.append(dict(roster_index=rid, object=obj, xy=[xs[-1], ys[-1]], stationary_tail_frames=len(tail)))
    return pins


def replay_track_a_branch(folder: Path, job: dict, cap: dict) -> tuple[dict, dict, list, dict]:
    """Independent replay of a full Fuzimiao Track A branch (supports initial blind residents)."""
    files = read(folder / "gate1_files.json")
    common.require(
        digest(read(folder / "gate1_job.json")) == digest(job)
        and set(files) == {*PRODUCTS, "gate1_receipt.json"}
        and all(sha(folder / k) == v for k, v in files.items()),
        f"Changed branch products at {folder}",
    )
    native = read(folder / "gate1_receipt.json")
    process = read(folder / "gate1_process.json")
    common.require(
        native["native_database_sha256"] == files["people.mmdb"]
        and native["public_observation_sha256"] == files["observations.json"]
        and native["success"] is True
        and native["action"] == job["action"]["id"]
        and all(native[k] == job[k] for k in ("seed", "simulation_threads", "population_sha256",
                                             "formal_benchmark_allowed", "included_in_main_denominator"))
        and process["threads"] == job["simulation_threads"]
        and not any(native[k] for k in ("max_mass_residual", "exit_errors", "route_audit_errors", "pending_at_initial_frame")),
        f"Native receipt mismatch at {folder}",
    )
    common.require(native["pending_outside"] == 0, f"Unfinished trips at {folder}: pending outside")
    ledger = fzm_replay.ledger_check(folder, job, native)

    # Event verification accepting initial=True residents (initial -> dwell_end -> exit)
    start, stop = job["issue_frame"], job["stop_frame"]
    policy = Policy(job["action"], start, stop, job["fps"])
    gates = native["actuation"]
    one_way_closed = {
        (e, d)
        for e, allowed_dir in policy.one_way.items()
        for d in DIRECTIONS
        if d != allowed_dir
    }
    common.require(
        all(not gates[k] for k in ("state_errors", "forbidden_entries", "unauthorized_wave_entries", "wave_red_phase_entries")),
        f"Native gate actuation violation at {folder}",
    )
    roster = job["population"]["roster"]
    releases = job["population"]["resident_release_frames"]
    by_id, completed, visits = {}, {}, set()
    deck = {edge: k for k, edge in fzm.BRIDGES.items()}
    entries, bridges, routes = Counter(), Counter(), Counter()
    crossings = {k: np.zeros((2, job["frames"]), dtype=int) for k in fzm.BRIDGES}
    dwell_starts, dwell_frames, active = {}, Counter(), {}
    with (folder / "events.csv").open() as stream:
        for r in csv.DictReader(stream):
            i, step = int(r["roster_index"]), int(r["frame"])
            origin, dest, kind = r["from"], r["to"], r["event"]
            person = roster[i]
            if kind == "initial":
                common.require(person["initial"] and i not in by_id and step == 1, "Invalid initial resident birth")
                by_id[i] = step
                dwell_starts[i] = step
            elif kind == "enter":
                common.require(not person["initial"] and i not in by_id and origin == person["origin"] and step > person["arrival_frame"],
                               "Unexpected or premature admission")
                by_id[i] = step
            elif kind == "exit":
                common.require(i in by_id and i not in completed and dest == person["destination"], "Wrong exit")
                completed[i] = step
            elif kind == "activity_arrival":
                common.require(dest == person["activity"] and i not in visits, "Wrong visit")
                visits.add(i)
            elif kind == "dwell_start":
                common.require(i in visits and i not in dwell_starts, "Unscheduled dwell start")
                dwell_starts[i] = step
            elif kind == "dwell_end":
                s0 = dwell_starts.pop(i)
                duration = step - s0
                if person["initial"]:
                    common.require(step == releases[str(i)], "Initial resident release frame mismatch")
                else:
                    common.require(duration == person["dwell_frames"], "Changed visit duration")
                dwell_frames[person["route"]] += duration
            elif kind == "transition" and dest.startswith("route_"):
                edge = dest[6:]
                a, b = job["endpoints"][edge]["nodes"]
                direction = "a_to_b" if origin == "floor_" + a else "b_to_a"
                entries[edge + ":" + direction] += 1
                if start < step <= stop:
                    common.require((edge, direction) not in one_way_closed, "Forbidden one-way entry")
                    common.require(policy.open(edge, direction, step - 1, permit=True), "Forbidden wave-red entry")
                if edge in deck:
                    active[i] = edge, origin, step, direction
            elif kind == "transition" and origin[6:] in deck:
                edge, entry, frame, direction = active.pop(i)
                common.require(edge == origin[6:] and entry != dest, "Incomplete deck crossing")
                k = deck[edge]
                crossings[k][DIRECTIONS.index(direction), frame - 1] += 1
                bridges[k + ":" + direction] += 1
                routes[person["route"] + ":" + k] += 1
    common.require(
        entries == gates["route_entries"] and not dwell_starts and len(by_id) == len(roster) == native["born"],
        "Event accounting failure",
    )
    outside_end = int(ledger[-1, 5])
    live_end = int(ledger[-1, 6])
    pending = outside_end + live_end
    unfinished = sorted(set(by_id) - set(completed))
    common.require(
        len(unfinished) == live_end and set(active) <= set(unfinished),
        f"Unfinished trips at {folder}: inconsistent live agents or deck crossings",
    )
    common.require(
        cap["terminal_unserved_people"] == 0 and outside_end == 0 and live_end == pending
        and pending <= min(3, max(1, int(0.005 * len(roster)))),
        f"Unfinished trips at {folder}: outside={outside_end}, live={live_end}, invalid terminal counts or cap",
    )
    if pending > 0:
        pins = _audit_static_navmesh_pins(folder, unfinished, job["frames"], job["fps"])

    width = cap["flow_window_s"] * job["fps"]
    rows, rolling = [], {}
    for k, counts in crossings.items():
        windows = np.cumsum(counts, axis=1)
        windows[:, width:] -= windows[:, :-width].copy()
        windows[:, : width - 1] = 0
        rolling[k] = windows.sum(axis=0)
        rows.append(fzm_replay.row(k, "rolling_flow", rolling[k], cap["rolling_people"][k], job))

    spatial_rows, person_s, exposure = fzm_replay.spatial(folder, job, ledger, cap, rolling)
    buffers = cap.get("buffer_facilities", [])
    if buffers:
        for r in spatial_rows:
            if r["facility"] in buffers:
                r["diagnostic_only"] = True
        exposure = {k: v for k, v in exposure.items() if k not in buffers}
    rows.extend(spatial_rows)
    rows.append(fzm_replay.row("boundary", "outside_pending_people", ledger[:, 5], cap["outside_pending_people"], job))
    elapsed_trip_s = (
        sum(completed.get(i, job["frames"]) for i in range(len(roster)))
        - sum(x["arrival_frame"] for x in roster)
        - sum(dwell_frames.values())
    ) / job["fps"]
    cost = elapsed_trip_s + sum(exposure.values()) + cap["terminal_weight_s"] * pending
    rows = [r for r in rows if not r.get("diagnostic_only")]
    audit = dict(
        crossings=dict(bridges),
        by_route=dict(routes),
        trip_person_s=elapsed_trip_s,
        excess_exposure_person_s=exposure,
        total_cost_person_s=cost,
        terminal_unserved=pending,
        zone_person_s=person_s,
        controlled_wait_person_s=float(ledger[:, 8].sum()) / job["fps"],
        outside_person_s=float(ledger[:, 5].sum()) / job["fps"],
        reroute_entries=sum(native["active_diverted_entries"].values()),
    )
    if pending > 0:
        audit["static_navmesh_pins"] = pins
    score = dict(
        margin=int(any(r["exceedance"] for r in rows)),
        J=cost / native["born"],
        effective=job["action"]["id"] == "u0" or audit["reroute_entries"] > 0,
    )
    receipt = dict(receipt=native, process=process, products=files, job_sha256=digest(job))
    return score, receipt, rows, audit


def _replay_worker(item):
    wi, aid, s_val, folder, job, cap = item
    score, receipt, f_rows, audit = replay_track_a_branch(folder, job, cap)
    return wi, aid, s_val, score, receipt, f_rows, audit


def _run_jobs(jobs: list[tuple[Path, dict]], *, wine: bool, workers: int) -> None:
    def _one(item):
        folder, job = item
        if wine:
            from ...orchestration.fuzimiao_wine import run_native
            return run_native(folder, job, PRODUCTS, WORKER, KEY)
        return massmotion.run_native_job(folder, job, PRODUCTS, WORKER, KEY)

    if wine:
        from ...orchestration.fuzimiao_wine import DEFAULT_WINE_WORKERS, run_pool
        if workers > DEFAULT_WINE_WORKERS:
            run_pool(workers, _one, jobs, slot_limit=workers)
        else:
            run_pool(workers, _one, jobs)
    else:
        with reserve_workers(workers, THREADS), ThreadPoolExecutor(max_workers=workers) as pool:
            list(pool.map(_one, jobs))


def _prefix_jobs(root: Path, out: Path, preset: dict, scene: dict, geometry: dict, layout: dict, splits: dict, *, wine: bool, threads: int):
    stock_levels = list(preset["stock_levels_people"])
    dwell_s = float(preset["remaining_dwell_s"])
    n_seeds = int(preset.get("seeds_per_level", 2))
    u0 = next(a for a in scene["actions"] if a["id"] == "u0")
    cal_histories = splits["calibration"]
    items = []
    for h in cal_histories:
        fc = h["demand"]["future_forecast"]
        for si, stock in enumerate(stock_levels):
            for oi in range(n_seeds):
                seed = int(h["search_seeds"][oi])
                state = {
                    "square_blind_stock_people": float(stock),
                    "square_residual_dwell_s": dwell_s,
                    "crossing_people_min": float(fc["crossing_people_min"]["point"]),
                    "south_share": float(fc["south_share"]["point"]),
                    "perimeter_secondary_multiplier": float(fc["perimeter_secondary_multiplier"]["point"]),
                }
                folder = out / "prefixes" / h["id"] / f"s{si}_o{oi}"
                job = build_job(
                    root, scene, geometry, layout, h, state, seed, u0,
                    wine=wine, threads=threads, prefix_only=True,
                    formal_benchmark_allowed=False, included_in_main_denominator=False,
                )
                items.append((folder, job, h["id"], seed, state))
    return items


def classify_bank_panel(pooled, task, adapter):
    action_ids, hurdles = task.actions, task.hurdles
    verification = {}
    for aid in action_ids[1:]:
        eligible = [wi for wi, row in pooled.items() if row[aid]["margin"] <= 0
                    and row[aid]["effective"] and (row["u0"]["margin"] > 0
                    or row["u0"]["J"] - row[aid]["J"] > hurdles[aid])]
        rule = adapter.build_verification_rule(task, aid, eligible)
        if rule:
            verification[aid] = rule["covered_world_ids"]
    return classify_panel_v2(pooled, action_ids, hurdles, task.centre.world_id, verification,
                            task.tau_cond, expected_worlds=len(task.pool))


def command(args, preset: dict) -> dict:
    root = args.workspace.resolve()
    out = ((args.out or root / "native_banks") / preset["id"]).resolve()
    scene = read(root / preset["scene_config"])
    protocol = read(root / preset["protocol"])
    document = read(root / preset["histories_file"])
    active_splits = tuple(preset.get("active_splits", ("calibration", "validation")))
    enrolled = common.validate_and_enroll(document, protocol, active_splits=active_splits)
    geometry, _, layout, route_audit = compile_scene_and_layout(root, scene)
    wine = sys.platform == "linux"
    threads = 1 if wine else THREADS
    workers = args.workers or (24 if wine else MAX_WORKERS)
    mode = preset["stage_mode"]

    if mode == "prefix_calibration":
        items = _prefix_jobs(root, out, preset, scene, geometry, layout, enrolled["splits"], wine=wine, threads=threads)
        longest = common.check_mmdb_paths(folder / "people.mmdb" for folder, *_ in items)
        summary = {
            "id": preset["id"],
            "adapter": "fzm_v3",
            "stage_mode": mode,
            "calibration_histories": len(enrolled["splits"]["calibration"]),
            "total_prefixes": len(items),
            "longest_mmdb_path": longest,
            "threads": threads,
            "workers": workers,
            "stratum_counts": enrolled["stratum_counts"],
            "route_audit_ok": len(route_audit) == len(scene["routes"]),
        }
        if args.stage == "plan":
            return summary
        with exclusive(out):
            if args.stage in ("collect", "run"):
                _run_jobs([(folder, job) for folder, job, *_ in items], wine=wine, workers=workers)
            records = []
            for folder, job, hid, seed, state in items:
                packet = verify_prefix_branch(folder, job, scene)
                records.append({"history": hid, "seed": seed, "state": state, "packet": packet})
            forecasts = {h["id"]: h["demand"]["future_forecast"] for h in enrolled["splits"]["calibration"]}
            audit = common.fit_and_audit_prefixes(
                records,
                issue_s=int(scene["issue_s"]),
                bounds=protocol["feature_bounds"],
                forecasts=forecasts,
                stock_feature="square_blind_stock_people",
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

    from . import fuzimiao_phase3 as phase3

    if mode == "track_a_bank":
        stream = preset.get("seed_stream", "label_certification")
        truth_mode = preset.get("truth_state_mode", "nominal")
        formal = preset.get("formal_benchmark_allowed", False)
        common.require(stream in ("search", "label_certification") and type(formal) is bool
                       and truth_mode in ("nominal", "drawn_in_forecast"), "Invalid bank configuration")
        # Plan or execute Track A compatible-pool bank with optional lossless monotone pruning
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
        common.require(0 < n_orders <= protocol["random_streams"][stream], "Invalid order count")
        longest = common.check_mmdb_paths(planned_paths + [
            out / "obs" / r["id"] / "people.mmdb" for r in selected])
        summary = {
            "id": preset["id"],
            "adapter": "fzm_v3",
            "stage_mode": mode,
            **phase3.provenance(root, preset, threads),
            "seed_stream": stream, "truth_state_mode": truth_mode,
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
        common.require(prefix_cal_path.is_file(), f"Missing calibrated prefix operator: {prefix_cal_path}")
        cal_doc = read(prefix_cal_path)
        if truth_mode == "drawn_in_forecast":
            common.require(cal_doc["threads"] == threads, "Prefix calibration platform mismatch")
        common.require(cal_doc.get("identifiability_passed") is True, "Prefix calibration failed Gate 4 identifiability")
        cap = read(root / preset["capacity_config"])
        by_id = {h["id"]: h for split_rows in enrolled["splits"].values() for h in split_rows}
        action_map = {a["id"]: a for a in scene["actions"]}
        action_ids = [a["id"] for a in scene["actions"]]
        u0 = action_map["u0"]
        issue_s = int(scene["issue_s"])
        noise_frac = float(protocol.get("pool_noise_fraction", 0.15))

        with exclusive(out):
            adapter = phase3.FuzimiaoSceneAdapter(root, scene_id=scene["id"])
            summary["prefix_calibration_sha256"] = sha(prefix_cal_path)
            legacy = out / "track_a_evaluation.json"
            if legacy.exists() and not (out / "bank_registration.json").exists():
                archived = read(legacy)
                common.require(truth_mode == "nominal" and stream == "label_certification" and not formal
                               and all(archived[k] == summary[k] for k in (
                                   "id", "pool_size", "orders", "actions", "lossless_monotone_pruning"))
                               and set(archived["results"]) == {r["id"] for r in selected},
                               "Incompatible legacy archive")
                return archived
            registration = digest(summary)
            freeze(out / "bank_registration.json", summary)
            prefix_jobs = {}
            for rec in selected:
                hid = rec["id"]
                if (out / "pools" / f"{hid}.json").is_file():
                    continue
                h = by_id[hid]
                prefix_jobs[hid] = build_job(
                    root, scene, geometry, layout, h, hidden_truth_state(h, protocol, mode=truth_mode),
                    int(h["history_seed"]), u0, wine=wine, threads=threads, prefix_only=True,
                    formal_benchmark_allowed=False, included_in_main_denominator=False,
                )
            if args.stage == "run" and prefix_jobs:
                pending_prefixes = [(out / "obs" / hid, job) for hid, job in prefix_jobs.items()]
                _run_jobs(pending_prefixes, wine=wine, workers=min(workers, len(pending_prefixes)))

            history_reports = {}
            calibration_rows = []
            for rec in selected:
                hid = rec["id"]
                h = by_id[hid]
                fc = h["demand"]["future_forecast"]
                nom_state = hidden_truth_state(h, protocol, mode="nominal")
                state = hidden_truth_state(h, protocol, mode=truth_mode)
                seed = int(h["history_seed"])
                pool_path = out / "pools" / f"{hid}.json"
                p_folder = out / "obs" / hid
                prior = read(pool_path) if pool_path.is_file() else None
                if prior:
                    common.require(prior.get("registration", registration if truth_mode == "nominal" else None)
                                   == registration, "Stale pool")
                    packet = prior["packet"]
                else:
                    packet = verify_prefix_branch(p_folder, prefix_jobs.pop(hid), scene)
                hist_cal = dict(cal_doc["calibration"])
                hist_cal["feature_bounds"] = common.forecast_domain_filtered(hist_cal["feature_bounds"], fc)
                pool_doc = dict(history_id=hid, split=rec["split"], source_stratum=rec["source_stratum"],
                                nominal_state=nom_state, packet=packet, calibration=hist_cal,
                                truth_state_sha256=digest(state), registration=registration)
                coverage = {"truth_state_sha256": digest(state)}
                for suffix, tag, noise in (("", "noisy", noise_frac), ("_clean", "clean", 0.)):
                    rows = upc.summarize(packet, issue_s, noise=noise, seed=seed)
                    pool = (prior or {}).get("pool"+suffix) or compatible_pool(
                        rows, issue_s, hist_cal, size=n_pool, seed=seed)
                    common.require(len(pool["worlds"]) == n_pool, f"{hid}: incomplete {tag} pool")
                    pool_doc["released_samples"+suffix] = upc.public_samples(packet, issue_s, noise=noise, seed=seed)
                    pool_doc["released_summaries"+suffix] = rows
                    pool_doc["pool"+suffix] = pool
                    coverage["contains_truth_"+tag] = upc.contains_state(rows, issue_s, hist_cal, pool, state)
                    coverage["min_mahalanobis_"+tag] = sqrt(max(0, pool["minimum_squared"]))
                if not prior or "registration" in prior:
                    freeze(pool_path, pool_doc)
                if rec["split"] == "validation":
                    freeze(out / "truth_coverage" / pool_path.name, coverage)
                worlds = pool_doc["pool"]["worlds"]
                world_ids = list(range(n_pool))
                seeds = [int(s) for s in h[stream + "_seeds"][:n_orders]]

                # 2. Execute orders 0..M-1 (idempotent resume + 48-core parallel replay)
                observed: dict[tuple[int, str], dict[int, dict]] = {}
                for oi, seed in enumerate(seeds):
                    if oi == 0 or not pruning:
                        cells = [(wi, aid, seed) for wi in world_ids for aid in action_ids]
                    else:
                        cells = mcert.pending_cells_for_order(world_ids, action_ids, observed, seed)
                    # Reuse already-sealed world scores cleanly on resume
                    pending_cells = []
                    for wi, aid, s_val in cells:
                        sp = out / "scores" / hid / f"o{oi}" / f"w{wi}.json"
                        if sp.is_file():
                            cached = read(sp)
                            common.require(cached["seed"] == s_val and cached["state"] == worlds[wi]["state"]
                                           and (not formal or cached.get("registration") == registration),
                                           "Stale bank score")
                            if aid in cached.get("scores", {}):
                                observed.setdefault((wi, aid), {})[s_val] = cached["scores"][aid]
                                continue
                        pending_cells.append((wi, aid, s_val))

                    batch = []
                    for wi, aid, s_val in pending_cells:
                        folder = out / "b" / hid / f"o{oi}" / f"w{wi}" / aid
                        w_state = worlds[wi]["state"] if isinstance(worlds[wi], dict) and "state" in worlds[wi] else worlds[wi]
                        job = build_job(
                            root, scene, geometry, layout, h, w_state, s_val, action_map[aid],
                            wine=wine, threads=threads, prefix_only=False,
                            formal_benchmark_allowed=bool(preset.get("formal_benchmark_allowed", False)),
                            included_in_main_denominator=(rec["split"] != "ood"),
                        )
                        batch.append((wi, aid, s_val, folder, job))
                    if args.stage == "run" and batch:
                        _run_jobs([(folder, job) for _, _, _, folder, job in batch], wine=wine, workers=workers)
                    # Parallel independent replay + per-world score sealing
                    by_world: dict[int, dict] = {}
                    if batch:
                        rep_inputs = [(wi, aid, s_val, folder, job, cap) for wi, aid, s_val, folder, job in batch]
                        max_rep = min(workers, len(rep_inputs))
                        with ProcessPoolExecutor(max_workers=max_rep) as rep_pool:
                            for wi, aid, s_val, score, receipt, f_rows, audit in rep_pool.map(_replay_worker, rep_inputs):
                                observed.setdefault((wi, aid), {})[s_val] = score
                                entry = by_world.setdefault(
                                    wi, {"scores": {}, "facility_summaries": {}, "zone_metrics": {}, "receipts": {}}
                                )
                                phase3.add_signed(entry, aid, score, f_rows, adapter)
                                entry["scores"][aid] = score
                                entry["facility_summaries"][aid] = f_rows
                                entry["zone_metrics"][aid] = audit
                                entry["receipts"][aid] = receipt
                    for wi, payload in by_world.items():
                        w_state = worlds[wi]["state"] if isinstance(worlds[wi], dict) and "state" in worlds[wi] else worlds[wi]
                        freeze(out / "scores" / hid / f"o{oi}" / f"w{wi}.json", {
                            "history_id": hid,
                            "split": rec["split"],
                            "source_stratum": rec["source_stratum"],
                            "order_index": oi,
                            "seed": seed,
                            "world_index": wi, "registration": registration,
                            "platform": sys.platform, "simulation_threads": threads,
                            "state": w_state,
                            **payload,
                        })
                    if args.stage == "run" and protocol.get("retain_transient_native") is False:
                        for _, _, _, folder, _ in batch:
                            if folder.is_dir():
                                shutil.rmtree(folder, ignore_errors=True)
                    print(f"=== TRACK_A_ORDER_DONE {hid} o{oi} sealed={len(by_world)} ===", file=sys.stderr, flush=True)

                pooled, prune_ledger = mcert.aggregate_pruned_panel(world_ids, action_ids, seeds, observed)
                task = phase3.build_fuzimiao_benchmark_task(
                    pool_doc, h, scene, protocol, adapter, noise=noise_frac, budget=0)
                cls = classify_bank_panel(pooled, task, adapter)
                if rec["split"] == "calibration":
                    calibration_rows.extend(pooled.values())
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
            if calibration_rows:
                report["action_band_audit"] = phase3.action_band(calibration_rows, action_ids)
            phase3.seal_archive(out, "track_a_evaluation.json", report, ("pools", "scores", "truth_coverage"))
            return report

    return phase3.command(args, preset, root, out, scene, protocol, enrolled, geometry, layout, workers, threads)
