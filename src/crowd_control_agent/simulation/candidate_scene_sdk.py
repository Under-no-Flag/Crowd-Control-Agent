"""Author and verify the candidate in the MassMotion 11.0 embedded SDK."""
from collections import Counter
import csv
import json
import os
from pathlib import Path
import shutil
import sys
import traceback
import xml.etree.ElementTree as ET

import massmotion_11_0 as mm

JOB = json.loads(Path(os.environ["CROWD_CONTROL_CANDIDATE_JOB"]).read_bytes())
OUT = Path(JOB["folder"])
MODEL = Path(JOB["model"])
CONFIG = JOB["config"]
HEIGHT = JOB["geometry"]["rise_m"]
CHAINAGE = JOB["geometry"]["horizontal_m"]
RAMP = "HamiltonWestAlley"
sys.path.insert(0, JOB["scripts"])

from build_paper_b_station_sdk import flat, mesh, prism
from reference_camera_sdk import add_camera_bookmarks, camera_viewpoint, patch_camera_fovs
from reference_network_sdk import patch_connector_goals


def paint(obj, color):
    obj.set_color(mm.Color(*color))
    return obj


def visual(project, name, triangles, color):
    return paint(project.create_visual(name, mesh(triangles)), color)


def alley_surface(project):
    sections = CONFIG["alley_width_stations_m"]
    sections = [(-1.0, sections[0][1]), *sections, (CHAINAGE + 1.0, sections[-1][1])]
    lines = []
    for z, width in sections:
        height = HEIGHT * min(max(z, 0), CHAINAGE) / CHAINAGE + 0.12
        lines.append([(-width / 2, height, z), (width / 2, height, z)])
    triangles = []
    for (a, b), (d, c) in zip(lines, lines[1:]):
        triangles.extend([(a, d, c), (a, c, b)])
    ramp = paint(project.create_ramp(RAMP, mesh(triangles)), (.72, .62, .47))
    ramp.set_direction(mm.ConnectionObjectDirection.TWO_WAY)
    ramp.set_gated(False)
    return {"name": RAMP, "explicit_goal_lines": [lines[0], lines[-1][::-1]]}


def context_volumes(project):
    # Schematic massing for orientation. The native floors and ramp define accessibility.
    boxes = [
        ("HamiltonHotelEast", (2.65, 35.0, 0.25, 39.70, -0.15, 12.5), (.70, .67, .60)),
        ("WestSideLowRiseSouth", (-24, -2.65, .25, 13.0, -.15, 6.2), (.55, .60, .62)),
        ("WestSideLowRiseMid", (-23, -2.65, 13.12, 27.5, 1.2, 8.0), (.58, .63, .65)),
        ("WestSideLowRiseNorth", (-21, -2.65, 27.62, 39.70, 3.5, 9.0), (.60, .65, .65)),
        ("WorldFoodStreetFrontages", (-39, 39, CHAINAGE + 6.2, CHAINAGE + 12, HEIGHT - .2, HEIGHT + 4.6),
         (.64, .65, .59)),
        ("ItaewonStationExit1SurfaceMarker", (20, 24, -5.4, -4.5, .02, 1.2), (.16, .40, .46)),
        ("AlleyWestRetainingWall", (-2.63, -2.53, .15, 39.85, -.2, 6.55), (.48, .52, .53)),
    ]
    for name, dims, color in boxes:
        visual(project, name, prism(*dims), color)


def save_geometry(project):
    project.save(str(MODEL))
    project.close()


def build():
    project = mm.Project.create()
    project.set_start_time_in_seconds(0)
    project.set_duration_in_seconds(CONFIG["duration_s"])
    project.set_frame_rate(CONFIG["fps"])
    project.set_random_seed(CONFIG["seed"])
    project.set_working_directory(str(OUT))
    span = CONFIG["street_span_m"] / 2
    south = CONFIG["south_street_depth_m"]
    north = CONFIG["north_street_depth_m"]
    paint(project.create_floor("ItaewonRoSouth", flat(-span, span, -south, 0)), (.44, .52, .56))
    paint(project.create_floor("WorldFoodStreetNorth", flat(-span, span, CHAINAGE, CHAINAGE + north, HEIGHT)),
          (.57, .63, .53))
    connection = alley_surface(project)
    profile = project.create_profile("CandidatePedestrians")
    ports = {}
    for name, (x, z, level) in CONFIG["portals"].items():
        y = 0 if level == "south" else HEIGHT
        area = flat(x - 1.4, x + 1.4, z - 1.25, z + 1.25, y)
        portal = project.create_portal(name, area)
        portal.set_visible(False)
        ports[name] = portal.get_id()
    for name, origin, destination, population in CONFIG["journeys"]:
        journey = project.create_journey(name)
        journey.set_origins([ports[origin]])
        journey.set_assigned_destinations([ports[destination]])
        journey.set_profile(profile.get_id())
        journey.set_population_evenly_over_interval(
            CONFIG["candidate_arrival_start_s"], CONFIG["candidate_arrival_span_s"], population)
    context_volumes(project)
    add_camera_bookmarks(mm, project, CONFIG["cameras"])
    for bookmark in project.get_bookmarks():
        bookmark.set_apply_geometry_appearance(True)
        bookmark.set_geometry_show_geometry_edges(False)
        bookmark.set_geometry_show_selection_highlights(False)
        bookmark.set_apply_decoration_appearance(True)
        bookmark.set_decoration_direction_arrow(False)
        bookmark.set_decoration_goal_line(False)
        bookmark.set_decoration_gate(False)
    save_geometry(project)
    patch_connector_goals(MODEL, {"revision": {"added_objects": [RAMP]}, "connections": [connection]})
    patch_camera_fovs(MODEL, CONFIG["cameras"])
    tree = ET.parse(str(MODEL))
    tree.find(".//AttrSettingsFileName/Data").set("v", MODEL.name)
    tree.find(".//AttrSettingsWorkingPath/Data").set("v", ".")
    tree.write(str(MODEL), encoding="UTF-8", xml_declaration=True)
    return {"model": MODEL.name, "geometry": JOB["geometry"]}


def save_receipt(result):
    path = OUT / (JOB["mode"] + "_receipt.json")
    path.write_text(json.dumps(result, indent=2), encoding="utf-8")


def inspect():
    model = OUT / "playback.mm" if (OUT / "playback.mm").is_file() else MODEL
    project = mm.Project.open(str(model))
    assert project.get_ramp(RAMP).get_direction() == mm.ConnectionObjectDirection.TWO_WAY
    for name, *_ in CONFIG["journeys"]:
        assert project.has_object(name), name
    counts = {"floors": len(project.get_floors()), "ramps": len(project.get_ramps()),
              "portals": len(project.get_portals()), "journeys": len(project.get_journeys())}
    view = mm.View.create_from(project)
    view.set_resolution(1680, 1050)
    view.set_background_color(mm.Color(.89, .92, .93))
    view.hide_time()
    if model.name == "playback.mm":
        replay = project.get_simulation_run("CandidateRun")
        replay.connect(str(OUT / "itaewon_2022.mmdb"))
        replay.set_enabled(True)
        replay.set_visible(True)
        view.set_animated_avatars_enabled(True)
        view.set_draw_animated_avatar(True)
        view.set_playback_time(52)
    images = []
    for camera in CONFIG["cameras"]:
        view.apply_bookmark(project.get_bookmark("RW_camera_" + camera["name"]))
        view.set_viewpoint(camera_viewpoint(mm, camera))
        view.refresh()
        image = OUT / (camera["name"] + ".png")
        view.capture_image(str(image))
        if not image.is_file() or not image.stat().st_size:
            raise RuntimeError("The native view failed to save " + image.name)
        images.append(image.name)
    rendered = len({(OUT / name).read_bytes() for name in images}) == len(images)
    if not rendered:
        graphics = OUT / "unavailable_offscreen_view"
        graphics.mkdir(exist_ok=True)
        for name in images:
            shutil.move(str(OUT / name), str(graphics / name))
    save_receipt({"success": True, "project": model.name, "objects": counts,
                  "offscreen_render": "captured" if rendered else "identical_frames",
                  "images": images if rendered else []})
    # Version 11.0.12 can crash destroying an offscreen Qt view after capture.
    os._exit(0)


def update_routes(simulation, history, first, last):
    for agent in simulation.get_all_agents():
        position = agent.get_position()
        ident = int(agent.get_id())
        xz = (position.get_x(), position.get_z())
        first.setdefault(ident, xz)
        last[ident] = xz
        if 0 < xz[1] < CHAINAGE and abs(xz[0]) < 3:
            history.add(ident)


def export_trajectories(database):
    archive = mm.Database.open(str(database))
    try:
        frame_rate = archive.get_frame_rate()
        end_frame = archive.get_last_frame()
        if frame_rate != CONFIG["fps"] or end_frame < CONFIG["duration_s"] * frame_rate - 1:
            raise ValueError("The database does not cover the configured simulation clock")
        with (OUT / "trajectories.csv").open("w", newline="", encoding="utf-8") as output:
            writer = csv.writer(output)
            writer.writerow(["frame", "id", "x_m", "y_m", "z_m"])
            for frame in range(end_frame + 1):
                for agent in archive.get_frame_data(frame):
                    p = agent.get_position()
                    writer.writerow([frame, agent.get_agent_id(), p.get_x(), p.get_y(), p.get_z()])
        return {"fps": frame_rate, "last_frame": end_frame}
    finally:
        archive.close()


def run():
    project = mm.Project.open(str(MODEL))
    project.set_working_directory(str(OUT))
    database = OUT / "itaewon_2022.mmdb"
    options = mm.SimulationOptions()
    options.set_random_seed(CONFIG["seed"])
    options.set_thread_count(JOB["simulation_threads"])
    simulation = mm.Simulation.create(project, "CandidateRun", str(database), options)
    issues = [issue.get_summary() + " " + issue.get_description() for issue in simulation.get_issues()]
    if not simulation.is_valid():
        raise ValueError(issues)
    completed, used_ramp = set(), set()
    origin, destination = {}, {}
    while not simulation.is_done():
        tick = simulation.step()
        update_routes(simulation, used_ramp, origin, destination)
        for agent in tick.get_deleted_agents():
            if agent.has_exited_with_success():
                completed.add(int(agent.get_id()))
    del simulation
    ports = CONFIG["portals"]

    def nearest(point):
        return min(ports, key=lambda name: (point[0] - ports[name][0]) ** 2 + (point[1] - ports[name][1]) ** 2)

    actual = Counter((nearest(origin[i]), nearest(destination[i]), i in used_ramp) for i in completed)
    expected = {(a, b, ports[a][2] != ports[b][2]): count for _, a, b, count in CONFIG["journeys"]}
    if actual != expected or len(origin) != sum(expected.values()):
        unfinished = {agent: (nearest(origin[agent]), destination[agent]) for agent in set(origin) - completed}
        raise ValueError("Journey check failed: expected {!r}, got {!r}; spawned {}; unfinished {!r}".format(
            expected, actual, len(origin), unfinished))
    replay = project.get_simulation_run("CandidateRun")
    replay.connect(str(database))
    replay.set_enabled(True)
    replay.set_visible(True)
    playback = OUT / "playback.mm"
    project.save(str(playback))
    project.close()
    tree = ET.parse(str(playback))
    bookmark = tree.find("./Objects/RW_camera_StreetNetwork")
    tree.find("./Settings/Attributes/AttrSettingsDefaultBookmark/Data").set("v", bookmark.find("GlobalID").get("v"))
    bookmark.find("./Attributes/AttrBookmarkApplySimulationTime/Data").set("v", "1")
    bookmark.find("./Attributes/AttrBookmarkSimulationTime/Data").set("v", "52")
    tree.write(str(playback), encoding="UTF-8", xml_declaration=True)
    return {"spawned": len(origin), "completed": len(completed), "used_ramp": len(used_ramp),
            "routes": {name: actual[(a, b, ports[a][2] != ports[b][2])] for name, a, b, _ in CONFIG["journeys"]},
            "issues": issues, "database": export_trajectories(database)}


if JOB["mode"] == "inspect":
    try:
        inspect()
    except Exception:
        save_receipt({"success": False, "error": traceback.format_exc()})
        os._exit(1)
else:
    try:
        result = {"build": build, "run": run}[JOB["mode"]]()
        save_receipt({"success": True, **result})
    except Exception:
        save_receipt({"success": False, "error": traceback.format_exc()})
