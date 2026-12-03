"""MassMotionConsole 11.0 SDK worker to capture nadir top-down basemaps of the three scenes.

Read-only: opens existing .mm models without modifying them, runs zero simulations,
captures high-resolution orthographic-like nadir plan views, and exits cleanly.
"""
import json
import math
import os
from pathlib import Path
import traceback

import massmotion_11_0 as mm


def capture_one(model_path, out_png, width_px, height_px, eye, target, up, fov_deg, bg_rgb=(0.965, 0.972, 0.978)):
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


def main():
    job_path = Path(os.environ["TOPDOWN_CAPTURE_JOB"]).resolve()
    cfg = json.loads(job_path.read_text(encoding="utf8"))
    out_dir = Path(cfg["out_dir"]).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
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
    (out_dir / "basemaps_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf8")
    os._exit(0 if meta["success"] else 1)


if __name__ == "__main__":
    main()
