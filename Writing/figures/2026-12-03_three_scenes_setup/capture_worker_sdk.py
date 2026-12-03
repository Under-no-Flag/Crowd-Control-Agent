"""MassMotionConsole 11.0 SDK worker to capture nadir top-down basemaps of the three scenes.

Opens original models read-only. For FIGURE_SCENE, saves a separate presentation
model and exports a database frame. Invoking the original mode captures nadir images.
"""

import json
import math
import os
from pathlib import Path
import traceback

import massmotion_11_0 as mm


def capture_one(
    model_path,
    out_png,
    width_px,
    height_px,
    eye,
    target,
    up,
    fov_deg,
    bg_rgb=(0.965, 0.972, 0.978),
):
    project = mm.Project.open(str(model_path))
    for ob in list(project.get_portals()) + list(project.get_cordons()):
        ob.set_visible(False)
    for ob in list(project.get_visuals()):
        if ob.get_name().startswith(("FN_", "FD_", "FM_", "FC_")):
            ob.set_visible(False)
    for run in list(project.get_simulation_runs()):
        run.set_visible(False)

    view = mm.View.create_from(project)
    view.set_resolution(width_px, height_px)
    view.set_background_color(mm.Color(*bg_rgb))
    view.hide_time()
    for b in list(project.get_bookmarks()):
        b.set_geometry_show_geometry_edges(False)
        b.set_geometry_show_selection_highlights(False)

    cam = mm.Viewpoint(mm.Vec3d(*eye), mm.Vec3d(*target), mm.Vec3d(*up))
    cam.set_vertical_fov(fov_deg)
    view.set_viewpoint(cam)
    view.refresh()
    view.capture_image(str(out_png))
    project.close()


def style_copy(project, scene):
    for obj in list(project.get_portals()) + list(project.get_cordons()):
        obj.set_visible(False)
    for obj in project.get_visuals():
        name = obj.get_name()
        if name.startswith(("FN_", "FD_", "FM_", "FC_")):
            obj.set_visible(False)
        if scene == "gorge" and name.startswith(
            ("GorgeGround", "Waterfall", "FoamAtFalls", "UpperStream", "LowerPool")
        ):
            obj.set_visible(False)
    if scene == "gorge":
        # Presentation-only surfaces below the pedestrian network. A continuous
        # bank and stream replace the faceted terrain and striped waterfall.
        sections = []
        for z in range(-32, 53, 2):
            center = 1.6 * math.sin(z / 13)
            water = -2.9 + 0.012 * z
            bank = 3.7 + 4 * max(0, min(1, (z - 11) / 14))
            sections.append(
                [
                    (x, y, z)
                    for x, y in (
                        (-65, bank),
                        (center - 16, bank),
                        (center - 8, water + 0.25),
                        (center - 7.7, water),
                        (center + 7.7, water),
                        (center + 8, water + 0.25),
                        (center + 16, bank),
                        (52, bank),
                    )
                ]
            )
        bank_faces, water_faces = [], []
        for lower, upper in zip(sections, sections[1:]):
            for i in range(7):
                a, b, c, d = lower[i], upper[i], upper[i + 1], lower[i + 1]
                group = water_faces if i == 3 else bank_faces
                group.extend(((a, b, c), (a, c, d)))
        for name, faces, color in (
            ("FigureBanks", bank_faces, (0.69, 0.78, 0.60)),
            ("FigureStream", water_faces, (0.38, 0.66, 0.73)),
        ):
            geo = mm.MeshGeometry.create(
                [mm.Tri3d(*(mm.Vec3d(*p) for p in face)) for face in faces]
            )
            project.create_visual(name, geo).set_color(mm.Color(*color))
    for obj in project.get_floors():
        name = obj.get_name()
        color = None
        if scene == "station":
            color = (0.81, 0.74, 0.61) if "Hall" in name else (0.66, 0.75, 0.79)
        elif scene == "gorge":
            color = (0.83, 0.70, 0.51)
        elif name in ("MainPlatform", "LowerPromenade"):
            color = (0.87, 0.79, 0.64) if name == "MainPlatform" else (0.67, 0.76, 0.74)
        if color:
            obj.set_color(mm.Color(*color))


def export_replay(job, key):
    """Save a presentation copy and one frame of the archived native replay."""
    import hashlib

    cfg = job["scenes"][key]
    out = Path(job["out_dir"])
    model = Path(cfg["model"])
    database = Path(cfg["database"])
    project = mm.Project.open(str(model))
    style_copy(project, key)
    for other in project.get_simulation_runs():
        other.set_visible(False)
    run = project.create_simulation_run("FigureReplay")
    run.connect(str(database))
    run.set_enabled(True)
    run.set_visible(True)
    copy = out / (key + "_figure.mm")
    project.save(str(copy))
    db = mm.Database.open(str(database))
    try:
        hz = db.get_frame_rate()
        frame = min(round(cfg["second"] * hz), db.get_last_frame())
        people = []
        for agent in db.get_frame_data(frame):
            pos = agent.get_position()
            people.append(
                [
                    int(agent.get_agent_id()),
                    pos.get_x(),
                    pos.get_y(),
                    pos.get_z(),
                    agent.get_heading(),
                    agent.get_speed(),
                    agent.get_animation_time(),
                ]
            )
        if not people:
            raise ValueError("Empty frame in " + str(database))
    finally:
        db.close()

    def digest(path):
        h = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1048576), b""):
                h.update(block)
        return h.hexdigest()

    record = dict(
        frame=frame,
        second=frame / hz,
        population=len(people),
        people=people,
        fields=["id", "x", "y", "z", "heading_rad", "speed_m_s", "animation_time"],
        model_sha256=digest(model),
        database_sha256=digest(database),
        surface_sha256=digest(copy),
    )
    (out / (key + "_frame.json")).write_text(json.dumps(record), encoding="utf8")


def main():
    job_path = Path(os.environ["TOPDOWN_CAPTURE_JOB"]).resolve()
    cfg = json.loads(job_path.read_text(encoding="utf8"))
    out_dir = Path(cfg["out_dir"]).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    if os.environ.get("FIGURE_SCENE"):
        key = os.environ["FIGURE_SCENE"]
        try:
            export_replay(cfg, key)
        except Exception:
            (out_dir / (key + "_error.txt")).write_text(
                traceback.format_exc(), encoding="utf8"
            )
            os._exit(1)
        os._exit(0)
    meta = {"scenes": {}, "success": False}
    try:
        for key, item in cfg["scenes"].items():
            half_v = 0.5 * item["v_span"]
            dist = item["distance_m"]
            fov_deg = 2.0 * math.degrees(math.atan(half_v / dist))
            tx, ty, tz = item["target"]
            eye = [tx, ty + dist, tz]
            out_png = out_dir / f"basemap_{key}.png"
            capture_one(
                Path(item["model"]).resolve(),
                out_png,
                item["width_px"],
                item["height_px"],
                eye,
                item["target"],
                item["up"],
                fov_deg,
            )
            meta["scenes"][key] = {
                **item,
                "eye": eye,
                "fov_deg": fov_deg,
                "image": out_png.name,
            }
        meta["success"] = True
    except Exception:
        meta["error"] = traceback.format_exc()
    (out_dir / "basemaps_meta.json").write_text(
        json.dumps(meta, indent=2), encoding="utf8"
    )
    os._exit(0 if meta["success"] else 1)


if __name__ == "__main__":
    main()
