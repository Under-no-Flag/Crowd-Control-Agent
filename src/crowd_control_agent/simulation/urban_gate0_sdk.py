"""MassMotionConsole worker for observation-free geometry probes."""
from collections import defaultdict
from contextlib import closing
import hashlib
import json
from math import hypot
import os
from pathlib import Path
import sqlite3
import traceback

import massmotion_11_0 as mm


def _sha(path):
    result = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            result.update(block)
    return result.hexdigest()


def _mesh(geometry):
    points = [mm.Vec3d(x, z, y) for x, y, z in geometry["vertices"]]
    return mm.MeshGeometry.create([mm.Tri3d(points[a], points[c], points[b])
                                   for a, b, c in geometry["faces"]])


def _masks(pieces):
    for part in pieces:
        if part["role"] != "route":
            continue
        vertices = part["geometry"]["vertices"]
        xs, ys, _ = zip(*vertices)
        yield (part["id"][6:], (min(xs), min(ys), max(xs), max(ys)),
               [[vertices[i] for i in face] for face in part["geometry"]["faces"]])


def _inside(x, y, triangle):
    return all((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]) >= -1e-5
               for a, b in zip(triangle, triangle[1:] + triangle[:1]))


def _configure(project, pieces, check):
    expected = {kind: {part["id"] for part in pieces if part["role"] == kind}
                for kind in ("floor", "route", "portal")}
    connections = {obj.get_name().split("route_", 1)[-1]: obj
                   for obj in [*project.get_links(), *project.get_ramps()]}
    actual = {"floor": {obj.get_name() for obj in project.get_floors()},
              "route": {obj.get_name() for obj in connections.values()},
              "portal": {obj.get_name() for obj in project.get_portals()}}
    if actual != expected:
        raise ValueError("Frozen project does not match compiled native floor, connection and portal IDs")

    for journey in project.get_journeys():
        journey.set_enabled(False)
    for edge in check.get("closed", []):
        connections[edge].set_enabled(False)
    applied = None
    if "direction" in check:
        direction = check["direction"]
        ramp = connections[direction["route"]]
        box = ramp.get_box_goal_line().get_midpoint().get_y()
        ball = ramp.get_ball_goal_line().get_midpoint().get_y()
        if abs(box - ball) < 1e-3:
            raise ValueError("The one-way probe requires identifiable upper and lower goal lines")
        box_to_ball = (box < ball) == (direction["travel"] == "uphill")
        applied = "BOX_TO_BALL" if box_to_ball else "BALL_TO_BOX"
        ramp.set_direction(getattr(mm.ConnectionObjectDirection, applied))

    start, end = check["nodes"]
    portals = {}
    for part in pieces:
        if part.get("node") not in check["nodes"]:
            continue
        name, node = part["id"], part["node"]
        if part["role"] == "portal":
            portal = project.get_portal(name)
        else:
            portal = project.create_portal(name, _mesh(part["geometry"]))
        portals[node] = (portal, part["geometry"])
    journey = project.create_journey("Gate0Probe")
    journey.set_origins([portals[start][0].get_id()])
    journey.set_assigned_destinations([portals[end][0].get_id()])
    journey.set_profile(project.get_profile("Pedestrians").get_id())
    journey.set_population_evenly_over_interval(1, 2, 1)
    return portals[end][1], applied, {key: len(value) for key, value in actual.items()}


def _probe(project, job, check, database, masks):
    destination, applied, objects = _configure(project, job["pieces"], check)
    dest_x, dest_y, _ = zip(*destination["vertices"])
    center_x, center_y = (min(dest_x) + max(dest_x)) / 2, (min(dest_y) + max(dest_y)) / 2
    duration = max(120, int(check["length_m"] * 1.55 + 65))
    project.set_duration_in_seconds(duration)
    project.set_frame_rate(5)
    project.set_working_directory(job["folder"])
    options = mm.SimulationOptions()
    options.set_thread_count(job["simulation_threads"])
    options.set_random_seed(job["seed"])
    simulation = mm.Simulation.create(project, "Gate0", str(database), options)
    try:
        issues = [issue.get_summary() + " " + issue.get_description() for issue in simulation.get_issues()]
        if not simulation.is_valid():
            raise ValueError("Invalid simulation: " + str(issues))
        visits, positions = defaultdict(set), {}
        spawned, completed = set(), set()
        while not simulation.is_done():
            frame = simulation.step()
            spawned.update(int(agent.get_id()) for agent in frame.get_created_agents())
            for agent in simulation.get_all_agents():
                point = agent.get_position()
                x, y = point.get_x(), point.get_z()
                identifier = int(agent.get_id())
                positions[identifier] = (x, y)
                for name, (x0, y0, x1, y1), triangles in masks:
                    if x0 < x < x1 and y0 < y < y1 and any(_inside(x, y, tri) for tri in triangles):
                        visits[name].add(identifier)
            completed.update(int(agent.get_id()) for agent in frame.get_deleted_agents()
                             if agent.has_exited_with_success())
    finally:
        del simulation

    with closing(sqlite3.connect(str(database))) as connection:
        integrity = connection.execute("pragma quick_check").fetchone()[0]
    hits = set(visits)
    denied = set(check.get("closed", []) + check.get("forbidden", []))
    violations = {route: len(visits[route]) for route in sorted(denied)}
    missing = sorted(set(check.get("must_use", [])) - hits)
    arrivals = 0
    for agent in completed:
        x, y = positions[agent]
        if hypot(x-center_x, y-center_y) <= 2:
            arrivals += 1
    passed = (len(spawned) == arrivals == 1 and len(completed) == 1 and integrity == "ok"
              and not missing and not any(violations.values()))
    return {"id": check["id"], "pass": passed, "origin": check["nodes"][0],
            "destination": check["nodes"][1], "closed": check.get("closed", []),
            "direction": check.get("direction"), "native_direction": applied,
            "observed_routes": sorted(hits), "required_routes_missing": missing,
            "closed_or_forbidden_entries": violations, "spawned": len(spawned),
            "arrived": arrivals, "issues": issues, "duration_s": duration, "seed": job["seed"],
            "simulation_threads": job["simulation_threads"], "objects": objects,
            "sqlite_quick_check": integrity, "database": database.name, "database_sha256": _sha(database)}


def run():
    job = json.loads(Path(os.environ["CROWD_CONTROL_URBAN_GATE0"]).read_bytes())
    folder = Path(job["folder"])
    receipt = {key: job[key] for key in ("model_sha256", "geometry_sha256", "engine_version",
                                        "engine_sha256", "simulation_threads", "worker_sha256", "seed")}
    receipt.update(success=False, checks=[], console_log="gate0.log")
    try:
        for key in ("model", "geometry"):
            if _sha(job[key]) != job[key + "_sha256"]:
                raise ValueError("Frozen input changed before native execution: " + key)
        masks = list(_masks(job["pieces"]))
        for check in job["checks"]:
            project = mm.Project.open(job["model"])
            try:
                database = folder / (check["id"] + ".mmdb")
                outcome = _probe(project, job, check, database, masks)
            finally:
                project.close()
            receipt["checks"].append(outcome)
            print("Gate 0: {} {}".format(check["id"], "passed" if outcome["pass"] else "failed"), flush=True)
        receipt["success"] = bool(receipt["checks"]) and all(row["pass"] for row in receipt["checks"])
    except Exception:
        receipt["traceback"] = traceback.format_exc()
    (folder / "gate0_receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    if not receipt["success"]:
        raise RuntimeError("Gate 0 failed; see gate0_receipt.json")


run()
