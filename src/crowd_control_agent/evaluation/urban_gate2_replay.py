"""Measure safety and service from sealed MassMotion trajectories and admission events."""

import csv
from dataclasses import asdict, dataclass
from functools import cached_property
from math import ceil, floor

import numpy as np
from shapely import STRtree, distance, intersects_xy, points, prepare, union_all
from shapely.geometry import box

from ..provenance import read
from ..simulation.urban_control_geometry import STATION_SOURCE, footprint
from .open_scene_metrics import Redline, sustained


def validate_boundary_snap_m(boundary_snap_m):
    if not 0.0 <= boundary_snap_m <= 0.25:
        raise ValueError("grid_boundary_snap_m must be between 0 and 0.25 m")
    return boundary_snap_m


@dataclass
class Grid:
    name: str
    surfaces: tuple[str, ...]
    area: np.ndarray
    centers: tuple[tuple[int, int], ...]
    origin: tuple[int, int]
    cells: np.ndarray
    limit: float
    footprint: object
    neighbors: tuple[str, ...]
    neighboring_footprint: object
    cell_geometries: tuple

    @cached_property
    def _cell_tree(self):
        return STRtree(self.cell_geometries)

    def lookup(self, x, y):
        # Measure recorded centre positions. The sub-millimetre tolerance accounts for CSV rounding at edges.
        xx, yy = np.floor(x).astype(int), np.floor(y).astype(int)
        ids = np.full(x.size, -1, dtype=int)
        lo_x, lo_y = self.origin
        for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
            i, j = xx + dx - lo_x, yy + dy - lo_y
            valid = ((ids < 0) & (i >= 0) & (i < self.cells.shape[0]) & (j >= 0) & (j < self.cells.shape[1])
                     & (x >= xx + dx - .001) & (x <= xx + dx + 1.001)
                     & (y >= yy + dy - .001) & (y <= yy + dy + 1.001))
            ids[valid] = self.cells[i[valid], j[valid]]
        return ids

    def map_points(self, x, y, own, *, boundary_snap_m=0.10):
        """Map local samples to cells, returning cell IDs, transition and missing masks."""
        boundary_snap_m = validate_boundary_snap_m(boundary_snap_m)
        inside = intersects_xy(self.footprint, x, y)
        cell = np.full(x.size, -1, dtype=int)
        cell[inside] = self.lookup(x[inside], y[inside])
        leaves = own & ~inside
        transition = np.zeros(x.size, dtype=bool)
        transition[leaves] = intersects_xy(self.neighboring_footprint, x[leaves], y[leaves])
        missing = (inside & (cell < 0)) | (leaves & ~transition)

        # Only exceptional samples need exact geometry distances; preserve the
        # regular lookup and the precedence of adjacent-surface transitions.
        candidates = np.flatnonzero(missing)
        if candidates.size and self.cell_geometries:
            locations = points(x[candidates], y[candidates])
            close = inside[candidates] | (distance(locations, self.footprint) <= boundary_snap_m)
            candidates, locations = candidates[close], locations[close]
            if candidates.size:
                (sample, nearest), distances = self._cell_tree.query_nearest(
                    locations, all_matches=True, return_distance=True)
                # Inside-footprint lookup failures additionally require a cell
                # within tolerance. Outside samples already passed the footprint test.
                keep = ~inside[candidates[sample]] | (distances <= boundary_snap_m)
                best = np.full(candidates.size, len(self.area), dtype=int)
                np.minimum.at(best, sample[keep], nearest[keep])
                snapped = best < len(self.area)
                cell[candidates[snapped]] = best[snapped]
                missing[candidates[snapped]] = False
        return cell, transition, missing


def analysis_grid(name, surfaces, area, limit, minimum_support, neighbors, neighboring_area):
    """Keep all clipped area by merging edge slivers with an adjacent cell."""
    x0, y0, x1, y1 = area.bounds
    bounds = floor(x0), floor(y0), ceil(x1), ceil(y1)
    lo_x, lo_y, hi_x, hi_y = bounds
    sections = {}
    for i in range(lo_x, hi_x):
        for j in range(lo_y, hi_y):
            part = area.intersection(box(i, j, i + 1, j + 1))
            if part.area > 1e-7:
                sections[i, j] = part
    labels = {key: key for key in sections}
    groups = {key: [key] for key in labels}
    areas = {key: part.area for key, part in sections.items()}
    for key in sorted(sections, key=lambda pos: sections[pos].area):
        group = labels[key]
        if areas[group] >= minimum_support:
            continue
        shared = {}
        for i, j in groups[group]:
            for neighbor in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)):
                target = labels.get(neighbor)
                if target is None or target == group:
                    continue
                edge = sections[i, j].intersection(sections[neighbor]).length
                if edge > 1e-6:
                    shared[target] = shared.get(target, 0.0) + edge
        if shared:
            target = max(shared, key=lambda item: (shared[item], areas[item], item))
            for section in groups.pop(group):
                groups[target].append(section)
                labels[section] = target
            areas[target] += areas.pop(group)
    cells = np.full((hi_x - lo_x, hi_y - lo_y), -1, dtype=int)
    anchors = tuple(sorted(groups))
    for index, key in enumerate(anchors):
        for i, j in groups[key]:
            cells[i - lo_x, j - lo_y] = index
    support = area.buffer(.001)
    adjacent = neighboring_area.buffer(.001)
    prepare(support)
    prepare(adjacent)
    return Grid(name, surfaces, np.array([areas[key] for key in anchors]), anchors, (lo_x, lo_y), cells, limit,
                support, neighbors, adjacent,
                tuple(union_all([sections[section] for section in groups[key]]) for key in anchors))


def registered_grids(job, scene, settings):
    zone = scene["zones"]["A"]
    if zone["grid_cell_size_m"] != 1.0:
        raise ValueError("The registered hazard replay requires a 1 m grid")
    north = ("route_main_north_landing", "route_food_street_north_mouth", "floor_ALLEY_NORTH", "floor_N_CORE")
    regions = [(key, ("route_" + key,), zone["slope_density_people_m2"])
               for key in ("main_slope", "western_bypass", "eastern_bypass")]
    regions.append(("north_t_junction", north, settings["flat_density_people_m2"]))
    expected = {"route_" + name for name in zone["geometry_refs"]} | set(north[-2:])
    if {surface for _, surfaces, _ in regions for surface in surfaces} != expected:
        raise ValueError("The replay must cover the registered A-zone surfaces")
    parts = {p["id"]: footprint(p["geometry"]) for p in job["pieces"] if p["role"] in {"floor", "route"}}
    from ..orchestration import urban_wine
    topology = {"route_" + edge["id"]: ("floor_" + edge["a"], "floor_" + edge["b"])
                for edge in read(urban_wine.host_path(job["geometry"]))["links"]}
    result = []
    for name, surfaces, limit in regions:
        own = set(surfaces)
        related = {floor for link in own for floor in topology.get(link, ())}
        related.update(link for link, ends in topology.items() if own.intersection(ends))
        adjacent = tuple(sorted(related - own))
        result.append(analysis_grid(name, surfaces, union_all([parts[key] for key in surfaces]), limit,
                                    settings["minimum_grid_support_m2"], adjacent,
                                    union_all([parts[key] for key in adjacent])))
    return result


def persistent(mask, length):
    """Mark all frames of each run at least as long as the required duration."""
    if length < 1:
        raise ValueError("A persistence test needs at least one frame")
    edges = np.diff(np.pad(mask, ((0, 0), (1, 1))).astype(np.int8), axis=1)
    rows, starts = np.nonzero(edges == 1)
    _, ends = np.nonzero(edges == -1)
    result = np.zeros_like(mask)
    keep = ends - starts >= length
    for row, a, b in zip(rows[keep], starts[keep], ends[keep], strict=True):
        result[row, a:b] = True
    return result


def timing(folder, job, receipt):
    cut, end = job["issue_frame"], job["duration_frames"]
    roster = job["roster"]
    if [r["roster_index"] for r in roster] != list(range(len(roster))):
        raise ValueError("The sealed roster is missing indexed trips")
    classes = [0 if row["origin"] == STATION_SOURCE else 2 if row["initial"] else 1 for row in roster]
    due = [row["arrival_frame"] + 1 for row in roster]
    waiting = np.zeros((3, end + 1), dtype=int)
    for group, frame in zip(classes, due, strict=True):
        waiting[group, frame] += 1
    born, completed = set(), set()
    with (folder/"events.csv").open(newline="", encoding="utf8") as source:
        for event in csv.DictReader(source):
            kind = event["event"]
            if kind not in {"initial", "enter", "exit"}:
                continue
            frame, person = int(event["frame"]), int(event["roster_index"])
            if not (0 <= person < len(roster) and due[person] <= frame <= end):
                raise ValueError("An archived event lies outside the registered trip")
            if kind in {"initial", "enter"}:
                if person in born or event["from"] != roster[person]["origin"]:
                    raise ValueError("The arrival ledger contains a duplicate or moved trip")
                born.add(person)
                waiting[classes[person], frame] -= 1
            else:
                if person not in born or person in completed:
                    raise ValueError("Missing or duplicated completed trip")
                completed.add(person)
    waiting = waiting.cumsum(axis=1)
    domain = np.zeros(end + 1, dtype=int)
    last = 0
    with (folder/"ledger.csv").open(newline="", encoding="utf8") as source:
        for last, row in enumerate(csv.DictReader(source), 1):
            if last > end:
                raise ValueError("Ledger exceeds the registered horizon")
            domain[last] = sum(int(row[key]) for key in ("A", "B", "C"))
            if (int(row["frame"]) != last or int(row["removed_error"]) or int(row["residual"])
                    or waiting[:, last].sum() != int(row["outside"])
                    or int(row["desired"]) != domain[last] + int(row["departed"]) + int(row["outside"])):
                raise ValueError("The frame ledger does not conserve the enrolled population")
    if last != end or len(completed) != receipt["departed"] or len(born) != receipt["born"]:
        raise ValueError("The sealed ledger does not reach the registered horizon")
    return domain[cut + 1:], waiting[:, cut + 1:], int(waiting[2, cut]), completed


def _length(xyz, person, frame, last_xyz, last_frame, distance, cut):
    order = np.lexsort((frame, person))
    xyz, person, frame = xyz[order], person[order], frame[order]
    starts = np.r_[True, person[1:] != person[:-1]]
    ends = np.r_[starts[1:], True]
    from_xyz = np.vstack((xyz[:1], xyz[:-1]))
    from_xyz[starts] = last_xyz[person[starts]]
    from_frame = np.r_[-1, frame[:-1]]
    from_frame[starts] = last_frame[person[starts]]
    paired = (from_frame == frame - 1) & (frame > cut)
    distance += np.bincount(person[paired], weights=np.linalg.norm(xyz[paired] - from_xyz[paired], axis=1),
                            minlength=distance.size)
    last_xyz[person[ends]] = xyz[ends]
    last_frame[person[ends]] = frame[ends]


def _queue_codes(surface, x, y, flow, zone, layout, settings):
    codes = np.where(zone == "B", 5, 0).astype(np.uint8)
    for key, code in (("station_exit_1_release", 1), ("main_south_landing", 3)):
        queue = layout["queue_areas"][key]
        xs, ys = zip(*queue["polygon"], strict=True)
        approach = (surface == queue["floor"]) & (x >= min(xs)) & (x <= max(xs)) & (y <= max(ys))
        if key == "main_south_landing":
            approach &= np.isin(flow, settings["south_approach_flows"])
        codes[approach] = code
        codes[approach & (y < queue["spillback_y_m"])] = code + 1
    return codes


def _peak(values, fps, cut):
    nonzero = np.flatnonzero(values)
    return {"peak_people": int(values.max()), "duration_s": float(nonzero.size / fps),
            "person_s": float(values.sum() / fps),
            "first_s": float((nonzero[0] + cut) / fps) if nonzero.size else None}


def _grid_result(grid, count, mobile, speed_sum, fps, cut, zone, settings, *, facility_context=None):
    density = count / grid.area[:, None]
    exposed = persistent(density > grid.limit, zone["density_duration_s"] * fps)
    slow = ((mobile >= settings["minimum_lock_walkers"]) & (speed_sum < zone["low_speed_m_s"] * mobile))
    locked = persistent(slow, zone["low_speed_duration_s"] * fps)
    event = None
    if exposed.any():
        cell, _ = np.unravel_index(np.argmax(np.where(exposed, density, 0)), density.shape)
        event = asdict(sustained(Redline(grid.name, "people/m2", grid.limit, zone["density_duration_s"]),
                                 density[cell], fps).worst)
        event.update(cell_lower_left=list(grid.centers[cell]), start_s=event["start_s"] + cut / fps)
    lock_event = None
    if locked.any():
        lowest = np.divide(speed_sum, mobile, out=np.full_like(speed_sum, np.inf), where=mobile != 0)
        cell, _ = np.unravel_index(np.argmin(np.where(locked, lowest, np.inf)), locked.shape)
        values = np.where(mobile[cell] < settings["minimum_lock_walkers"], zone["low_speed_m_s"], lowest[cell])
        lock_event = asdict(sustained(Redline(grid.name, "m/s", zone["low_speed_m_s"], zone["low_speed_duration_s"],
                                             below=True), values, fps).worst)
        lock_event.update(cell_lower_left=list(grid.centers[cell]), start_s=lock_event["start_s"] + cut / fps)
    result = {"cells": len(grid.area), "area_m2": round(float(grid.area.sum()), 6),
            "minimum_support_m2": round(float(grid.area.min()), 6), "density_limit_people_m2": grid.limit,
            "peak_people_m2": float(density.max()), "density_event": event,
            "density_exposed_person_s": float(count[exposed].sum() / fps),
            "mobile_exposed_person_s": float(mobile[exposed].sum() / fps),
            "low_speed_lock_event": lock_event, "low_speed_lock_cell_s": float(locked.sum() / fps),
            "low_speed_lock_person_s": float(mobile[locked].sum() / fps)}
    if facility_context is not None:
        from ..analysis.facility_exceedance import facility_record

        speed = np.divide(speed_sum, mobile, out=np.full_like(speed_sum, zone["low_speed_m_s"]),
                          where=mobile >= settings["minimum_lock_walkers"])
        result["facility_summary"] = [
            facility_record(grid.name, "density_people_m2", density, grid.limit, exposed, **facility_context),
            facility_record(grid.name, "low_speed_m_s", speed, zone["low_speed_m_s"], locked,
                            below=True, **facility_context)]
    return result


def replay_branch(folder, job, receipt, scene, settings, grids):
    # Chunked reads keep the native runs and the offline replay within local memory limits.
    import pandas as pd

    boundary_snap_m = validate_boundary_snap_m(settings.get("grid_boundary_snap_m", 0.10))
    fps, cut, end = (job[k] for k in ("fps", "issue_frame", "duration_frames"))
    horizon = end - cut
    roster_size = len(job["roster"])
    domain, outside, initial_at_issue, completed = timing(folder, job, receipt)
    grid_counts = [(np.zeros((len(g.area), horizon), dtype=int), np.zeros((len(g.area), horizon), dtype=int),
                    np.zeros((len(g.area), horizon))) for g in grids]
    missing = dict.fromkeys((g.name for g in grids), 0)
    transitions = missing.copy()
    delay = 0.0
    transfer = dict.fromkeys(settings["transfer_links"], 0.0)
    queue_state = np.zeros((roster_size, horizon), dtype=np.uint8)
    controlled = np.zeros(queue_state.shape, dtype=bool)
    occupancy = np.zeros(horizon, dtype=int)
    last_frame = np.full(roster_size, -1, dtype=int)
    last_xyz = np.zeros((roster_size, 3))
    distance = np.zeros(roster_size)
    zone_a = scene["zones"]["A"]
    names = ["frame", "roster_index", "flow", "x_m", "y_m", "z_m", "speed_m_s", "object", "zone", "activity"]
    dtypes = {key: "float64" for key in ("x_m", "y_m", "z_m", "speed_m_s")}
    dtypes.update(frame="int32", roster_index="int32")
    speed_reference = settings["walking_reference_m_s"]
    queue_threshold = zone_a["low_speed_m_s"]

    # Match the recount's float() parsing at the exact snapping-distance cutoff.
    for chunk in pd.read_csv(folder/"trajectories.csv.gz", usecols=names, dtype=dtypes,
                             float_precision="round_trip", chunksize=250_000):
        chunk = chunk[chunk["frame"] >= cut]
        if chunk.empty:
            continue
        xyz = chunk[["x_m", "y_m", "z_m"]].to_numpy()
        people = chunk["roster_index"].to_numpy()
        ticks = chunk["frame"].to_numpy()
        if (not np.isfinite(xyz).all() or ticks.max() > end or people.min() < 0 or people.max() >= roster_size):
            raise ValueError("Invalid native trajectory sample")
        _length(xyz, people, ticks, last_xyz, last_frame, distance, cut)
        mask = ticks > cut
        samples = chunk[mask]
        frame, person = ticks[mask] - cut - 1, people[mask]
        x, y, _ = xyz[mask].T
        surface, flow, zone, activity, speed = (samples[k].to_numpy() for k in
                                               ("object", "flow", "zone", "activity", "speed_m_s"))
        if not np.isfinite(speed).all() or (speed < 0).any():
            raise ValueError("Invalid native travel speed")
        mobile = activity != "voluntary_dwell"
        stopped = activity == "controlled_queue"
        if (queue_state[person, frame] != 0).any():
            raise ValueError("Duplicate person and frame in the queue trajectory")
        occupancy += np.bincount(frame, minlength=horizon)
        codes = _queue_codes(surface, x, y, flow, zone, job["control_layout"], settings)
        queue_state[person, frame] = np.where(mobile & ((speed < queue_threshold) | stopped), codes, 0)
        controlled[person, frame] = stopped
        slow_factor = np.maximum(0, 1 - speed / speed_reference)
        delay += slow_factor[mobile & ~stopped & (zone != "B")].sum() / fps
        for link in transfer:
            transfer[link] += float(slow_factor[mobile & (surface == link)].sum() / fps)

        for g, (count, walking, speed_sum) in zip(grids, grid_counts, strict=True):
            own = np.isin(surface, g.surfaces)
            local = np.flatnonzero(own | np.isin(surface, g.neighbors))
            cell, transition, unmapped = g.map_points(x[local], y[local], own[local],
                                                     boundary_snap_m=boundary_snap_m)
            transitions[g.name] += int(transition.sum())
            missing[g.name] += int(unmapped.sum())
            present = cell >= 0
            here = local[present]
            idx = cell[present] * horizon + frame[here]
            selected_mobile = mobile[here]
            count += np.bincount(idx, minlength=count.size).reshape(count.shape)
            walking += np.bincount(idx[selected_mobile], minlength=count.size).reshape(count.shape)
            speed_sum += np.bincount(idx[selected_mobile], weights=speed[here][selected_mobile],
                                     minlength=count.size).reshape(count.shape)

    if not np.array_equal(occupancy, domain):
        raise ValueError("Native trajectory rows do not reconcile with the in-domain ledger")
    risks = {g.name: _grid_result(g, *counts, fps, cut, zone_a, settings,
                                 facility_context=({"first_sample_s": (cut+1)/fps, "fps": fps,
                                                    "control_start_s": cut/fps,
                                                    "control_duration_s": job["control_duration_s"],
                                                    "grid_complete": missing[g.name] == 0}
                                                   if settings.get("facility_exceedance_summary") else None))
             for g, counts in zip(grids, grid_counts, strict=True)}
    queues = (persistent(queue_state > 0, settings["queue_confirmation_s"] * fps) | controlled)
    spill = {"station_upstream_outside_domain": _peak(outside[0], fps, cut),
             "station_queue_beyond_boundary": _peak(np.sum(queues & (queue_state == 2), axis=0), fps, cut),
             "south_queue_beyond_boundary": _peak(np.sum(queues & (queue_state == 4), axis=0), fps, cut)}
    a_exceeded = any(r["density_event"] or r["low_speed_lock_cell_s"] for r in risks.values())
    b_exceeded = any(b["peak_people"] for b in spill.values())
    return {"A": risks, "B": spill, "A_unmapped_person_frames": missing,
            "A_transition_frames_on_adjacent_surfaces": transitions,
            "A_exceeded": a_exceeded, "B_exceeded": b_exceeded,
            "safe": False if a_exceeded or b_exceeded else (None if any(missing.values()) else True),
            "initial_residents_unplaced_at_issue": initial_at_issue,
            "initial_placement_wait_person_s": float(outside[2].sum() / fps),
            "B_wait_person_s": float((queues.sum() + outside[:2].sum()) / fps),
            "other_upstream_wait_person_s": float(outside[1].sum() / fps),
            "congestion_slowdown_person_s": float(delay),
            "congestion_exposure_person_s": sum(r["mobile_exposed_person_s"] for r in risks.values()),
            "C_link_slowdown_person_s": transfer, "distance_m_by_roster": distance.tolist(),
            "completed_roster_ids": sorted(completed), "unserved_at_end": roster_size - len(completed)}
