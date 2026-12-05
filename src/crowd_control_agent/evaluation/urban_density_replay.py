"""Replay density at fully supported facility cells in saved urban trajectories."""

import csv
from dataclasses import asdict
import gzip
from itertools import groupby
from math import ceil, floor, hypot

from shapely import union_all
from shapely.geometry import Polygon, box

from ..provenance import read, sha
from .open_scene_metrics import Redline, sustained


def _footprint(piece):
    geometry = piece["geometry"]
    vertices = geometry["vertices"]
    return union_all([Polygon([vertices[i][:2] for i in triangle]) for triangle in geometry["faces"]])


def _throat(footprint, geometry, chainage):
    link = next(link for link in geometry["links"] if link["id"] == "main_slope")
    start, finish = (geometry["nodes"][link[key]][:2] for key in ("a", "b"))
    x, y = start
    dx, dy = finish[0] - x, finish[1] - y
    distance = hypot(dx, dy)
    if not 0 <= chainage[0] < chainage[1] <= distance:
        raise ValueError("Invalid registered main-slope throat")
    dx, dy = dx / distance, dy / distance
    w = max(footprint.bounds[2] - footprint.bounds[0], footprint.bounds[3] - footprint.bounds[1]) + 1
    corners = [(x + along * dx - lateral * dy, y + along * dy + lateral * dx)
               for along, lateral in [(chainage[0], w), (chainage[1], w), (chainage[1], -w), (chainage[0], -w)]]
    return footprint.intersection(Polygon(corners))


def _cells(area):
    minx, miny, maxx, maxy = area.bounds
    return [(x, y) for x in range(floor(minx), ceil(maxx)) for y in range(floor(miny), ceil(maxy))
            if area.covers(box(x, y, x + 1, y + 1))]


def replay_gate1_density(branch, scene, geometry_path):
    from ..simulation.urban_gate1 import verify_trial

    receipt = verify_trial(branch)
    job = read(branch / "gate1_job.json")
    if sha(geometry_path) != job["geometry_sha256"] or job["model_sha256"] != scene["model_sha256"]:
        raise ValueError(f"Density replay assets disagree with the sealed native trial: {branch}")
    zone = scene["zones"]["A"]
    if zone["grid_cell_size_m"] != 1:
        raise ValueError("The provisional replay requires the registered 1 m grid")
    geometry = read(geometry_path)
    names = {"route_" + name for name in zone["geometry_refs"]} | {"floor_ALLEY_NORTH", "floor_N_CORE"}
    candidates = {p["id"]: _footprint(p) for p in job["pieces"] if p["id"] in names}
    if set(candidates) != names:
        raise ValueError("Missing registered A-class facility footprint")
    candidates["route_main_slope"] = _throat(candidates["route_main_slope"], geometry,
                                           zone["main_slope_throat_chainage_m"])
    cell_map = {name: _cells(area) for name, area in candidates.items()}
    start, end = job["issue_frame"], job["duration_frames"]
    counts = {(name, x, y): [0] * (end - start) for name, cells in cell_map.items() for x, y in cells}
    last_frame = 0
    with (branch / "ledger.csv").open(newline="") as ledger_file, \
            gzip.open(branch / "trajectories.csv.gz", "rt", newline="") as trajectory_file:
        ledger = csv.DictReader(ledger_file)
        inspected = groupby(csv.DictReader(trajectory_file), lambda row: int(row["frame"]))
        frame, people = next(inspected, (None, []))
        for row in ledger:
            last_frame += 1
            n = sum(int(row[key]) for key in ("A", "B", "C"))
            if int(row["frame"]) != last_frame or frame is not None and frame < last_frame:
                raise ValueError("Native density ledger is out of sequence")
            seen = set()
            if frame == last_frame:
                for person in people:
                    agent = person["agent_id"]
                    if agent in seen:
                        raise ValueError("Duplicate native agent position in evaluation frame")
                    seen.add(agent)
                    if start < frame <= end and person["object"] in candidates:
                        # The archived x_m/y_m columns are horizontal and z_m is elevation.
                        x, y = floor(float(person["x_m"])), floor(float(person["y_m"]))
                        cell = counts.get((person["object"], x, y))
                        if cell is not None:
                            cell[frame - start - 1] += 1
                frame, people = next(inspected, (None, []))
            if len(seen) != n:
                raise ValueError("Native trajectories do not cover the ledger's in-domain population")
    if last_frame != end or frame is not None:
        raise ValueError("Native density replay does not cover the registered evaluation window")

    facilities = []
    for name in sorted(candidates):
        cells = cell_map[name]
        rule = Redline(name, "people/m²", zone["slope_density_people_m2"], zone["density_duration_s"])
        readings = [counts[name, x, y] for x, y in cells]
        events = [asdict(scored.worst) | {"cell_xy_m": coord} for coord, values in zip(cells, readings, strict=True)
                  if (scored := sustained(rule, values, job["fps"])).worst]
        facilities.append({"facility": name, "walkable_area_m2": candidates[name].area,
                           "fully_supported_grid_cells": len(cells),
                           "grid_area_fraction": len(cells) / candidates[name].area,
                           "threshold_people_m2": rule.limit, "threshold_duration_s": rule.duration_s,
                           "peak_people_m2_in_retained_cells": max(map(max, readings), default=None),
                           "valid_event_cells": len(events),
                           "worst_event": max(events, key=lambda row: row["pct"], default=None)})
    return {"probe": branch.name, "seed": job["seed"], "simulation_threads": job["simulation_threads"],
            "post_issue_window_s": [start / job["fps"], end / job["fps"]],
            "native_database_sha256": receipt["native_database_sha256"],
            "trajectories_sha256": read(branch / "gate1_files.json")["trajectories.csv.gz"],
            "density_scope": "provisional threshold on fully walkable planar cells; partial cells excluded",
            "facilities": facilities}
