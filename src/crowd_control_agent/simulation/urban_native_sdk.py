"""Build and smoke-test urban pedestrian networks with MassMotionConsole 11.0."""
from collections import Counter, defaultdict
from contextlib import closing
import json
from math import hypot
import os
from pathlib import Path
import sqlite3
import sys
import traceback
import xml.etree.ElementTree as ET

import massmotion_11_0 as mm

sys.path.insert(0, os.environ["CROWD_CONTROL_URBAN_SCRIPTS"])
from reference_camera_sdk import add_camera_bookmarks, patch_camera_fovs
from reference_network_sdk import patch_connector_goals

COLORS = {"street": (.59, .59, .54), "alley": (.72, .63, .51), "ramp": (.72, .63, .51),
          "bridge": (.77, .69, .54), "plaza": (.68, .63, .52), "buffer": (.64, .67, .56),
          "floor": (.57, .56, .51), "building": (.55, .61, .63), "water": (.22, .48, .52)}
SEED = 71423


def native_point(p):
    return p[0], p[2], p[1]


def mesh(geometry):
    vertices = [mm.Vec3d(*native_point(p)) for p in geometry["vertices"]]
    return mm.MeshGeometry.create([mm.Tri3d(vertices[a], vertices[c], vertices[b])
                                   for a, b, c in geometry["faces"]])


def make_project(data, workspace):
    project = mm.Project.create()
    project.set_start_time_in_seconds(0)
    project.set_duration_in_seconds(450)
    project.set_frame_rate(5)
    project.set_random_seed(SEED)
    project.set_working_directory(str(workspace))
    profile = project.create_profile("Pedestrians")
    terminals, connections = {}, []
    for row in data["pieces"]:
        role, name = row["role"], row["id"]
        if role in {"test_portal", "route_marker"}:
            continue
        if role == "route":
            obj = getattr(project, "create_" + row["native_kind"])(name, mesh(row["native_geometry"]))
            obj.set_direction(mm.ConnectionObjectDirection.TWO_WAY)
            obj.set_gated(False)
            connections.append({"name": name, "explicit_goal_lines": [
                [native_point(vertex) for vertex in side] for side in row["goals"]
            ]})
        elif role == "floor":
            obj = project.create_floor(name, mesh(row["geometry"]))
        elif role == "portal":
            obj = project.create_portal(name, mesh(row["geometry"]))
            obj.set_visible(False)
            terminals[row["node"]] = obj
        else:
            obj = project.create_visual(name, mesh(row["geometry"]))
        obj.set_color(mm.Color(*COLORS.get(row.get("kind", role), (.33, .56, .51))))

    if len(terminals) < 2:
        raise ValueError("The native project needs at least two boundary portals")
    a, b = list(terminals.values())[:2]
    new_journey(project, "Example_Walk", profile, a, b, population=2)
    x0, y0, x1, y1 = data["bounds_xy_m"]
    x, y = (x0+x1)/2, (y0+y1)/2
    span = max(x1-x0, y1-y0)
    z = min(p[2] for row in data["pieces"] if row["role"] == "floor" for p in row["geometry"]["vertices"])
    target = [x, z, y]
    cameras = [
        {"name": "Oblique", "eye": [x-.68*span, z+.87*span, y-.94*span], "target": target, "vertical_fov_deg": 48},
        {"name": "NorthUp", "eye": [x, z+1.5*span, y-.1], "target": target, "up": [0, 0, 1], "vertical_fov_deg": 45},
    ]
    add_camera_bookmarks(mm, project, cameras)
    revision = data.get("revision") or "geometry"
    model = workspace / (data["id"] + "_" + revision + ".mm")
    project.save(str(model))
    project.close()
    patch_connector_goals(model, {"revision": {"added_objects": [row["name"] for row in connections]},
                                  "connections": connections})
    patch_camera_fovs(model, cameras)
    tree = ET.parse(model)
    tree.find(".//AttrSettingsFileName/Data").set("v", model.name)
    tree.find(".//AttrSettingsWorkingPath/Data").set("v", ".")
    tree.write(model, encoding="utf-8", xml_declaration=True)
    return model


def new_journey(project, name, profile, origin, destination, population=1):
    journey = project.create_journey(name)
    journey.set_origins([origin.get_id()])
    journey.set_assigned_destinations([destination.get_id()])
    journey.set_profile(profile.get_id())
    journey.set_population_evenly_over_interval(1, 2, population)
    return journey


def route_test(project, data, workspace, check, index, street_mesh):
    for journey in project.get_journeys():
        journey.set_enabled(False)
    profile = project.get_profile("Pedestrians")
    portals = {row["node"]: project.get_portal(row["id"]) if row["role"] == "portal" else None
               for row in data["pieces"] if row["role"] in {"portal", "test_portal"}}
    waypoints = check["nodes"]
    for row in data["pieces"]:
        if row["role"] == "test_portal" and row["node"] in waypoints:
            portals[row["node"]] = project.create_portal(row["id"], mesh(row["geometry"]))
    connections = {obj.get_name(): obj for obj in [*project.get_links(), *project.get_ramps()]}
    for street in check.get("closed", []):
        connections["route_" + street].set_enabled(False)
    for leg, (start, end) in enumerate(zip(waypoints, waypoints[1:])):
        new_journey(project, f"SmokeLeg{leg}", profile, portals[start], portals[end])
    duration = max(120, min(1600, int(check.get("length_m", 100)*1.55 + 65)))
    project.set_duration_in_seconds(duration)
    project.set_working_directory(str(workspace))
    database = workspace / f"smoke_{index:02d}.mmdb"
    if database.exists():
        database.unlink()
    options = mm.SimulationOptions()
    options.set_random_seed(SEED)
    options.set_thread_count(8)
    sim = mm.Simulation.create(project, f"Smoke{index}", str(database), options)
    issues = [issue.get_summary() + " " + issue.get_description() for issue in sim.get_issues()]
    if not sim.is_valid():
        raise ValueError(f"{check['id']}: {issues}")
    ways, visited, completed, destinations = defaultdict(set), set(), set(), {}
    terminals = {row["node"]: center(row["geometry"]) for row in data["pieces"]
                 if row["role"] in {"portal", "test_portal"} and row["node"] in waypoints}
    while not sim.is_done():
        tick = sim.step()
        for agent in sim.get_all_agents():
            p = agent.get_position()
            x, y = p.get_x(), p.get_z()
            ident = int(agent.get_id())
            visited.add(ident)
            destinations[ident] = min(terminals, key=lambda n: hypot(x-terminals[n][0], y-terminals[n][1]))
            for identifier, bbox, triangles in street_mesh:
                if bbox[0] < x < bbox[2] and bbox[1] < y < bbox[3]:
                    if any(inside(x, y, tri) for tri in triangles):
                        ways[ident].add(identifier)
        for agent in tick.get_deleted_agents():
            if agent.has_exited_with_success():
                ident = int(agent.get_id())
                completed.add(ident)
    del sim
    with closing(sqlite3.connect(str(database))) as connection:
        sqlite_result = connection.execute("pragma quick_check").fetchone()[0]
    hits = sorted(set().union(*ways.values()))
    expected_count = len(waypoints)-1
    expected_dst = Counter(waypoints[1:])
    actual_dst = Counter(destinations.get(agent) for agent in completed)
    missing = sorted(set(check.get("must_use", [])) - set(hits))
    closed_hit = sorted(set(hits) & set(check.get("closed", [])))
    passed = (len(visited) == len(completed) == expected_count and sqlite_result == "ok"
              and actual_dst == expected_dst and not missing and not closed_hit)
    return {"id": check["id"], "pass": passed, "closed": check.get("closed", []),
            "planned_path": check.get("path", []), "observed_routes": hits, "spawned": len(visited),
            "arrived": len(completed), "expected": expected_count, "sqlite_check": sqlite_result,
            "issues": issues, "endpoints": dict(actual_dst), "expected_endpoints": dict(expected_dst),
            "required_routes_missing": missing, "closed_routes_used": closed_hit,
            "duration_s": duration, "database": database.name}


def center(geometry):
    x, y, _ = zip(*geometry["vertices"])
    return (min(x)+max(x))/2, (min(y)+max(y))/2


def inside(x, y, tri):
    return all((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]) >= -1e-5
               for a, b in zip(tri, tri[1:]+tri[:1]))


def read_routes(pieces):
    for row in pieces:
        if row["role"] not in {"route", "route_marker"}:
            continue
        g = row["geometry"]
        xs, ys, _ = zip(*g["vertices"])
        tri = [[g["vertices"][i] for i in face] for face in g["faces"]]
        yield row["id"][6:], (min(xs), min(ys), max(xs), max(ys)), tri


def run():
    workspace = Path(os.environ["CROWD_CONTROL_URBAN_MODEL"]).resolve()
    receipt = workspace / "massmotion_qa.json"
    result = {"success": False, "seed": SEED, "engine": "MassMotionConsole 11.0",
              "checks": []}
    data = json.loads((workspace / "meshes.json").read_bytes())
    try:
        model = make_project(data, workspace)
        project = mm.Project.open(str(model))
        result["model"] = model.name
        result["objects"] = {"floors": len(project.get_floors()), "links": len(project.get_links()),
                             "ramps": len(project.get_ramps()), "portals": len(project.get_portals()),
                             "journeys": len(project.get_journeys()), "visuals": len(project.get_visuals())}
        project.close()
        reference = list(read_routes(data["pieces"]))
        checks = data["checks"]
        if not checks:
            portals = [p["node"] for p in data["pieces"] if p["role"] == "portal"]
            checks = [{"id": "BoundaryToBoundary", "nodes": portals[:2]}]
        for i, check in enumerate(checks):
            project = mm.Project.open(str(model))
            try:
                result["checks"].append(route_test(project, data, workspace, check, i, reference))
            finally:
                project.close()
        result["success"] = bool(result["checks"]) and all(row["pass"] for row in result["checks"])
    except Exception:
        result["traceback"] = traceback.format_exc()
    receipt.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    if not result["success"]:
        raise RuntimeError(receipt.read_text(encoding="utf-8"))


run()
