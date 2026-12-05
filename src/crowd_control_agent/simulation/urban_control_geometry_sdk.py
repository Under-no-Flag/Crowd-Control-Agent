"""Build the derived native model and read back its control objects."""

import json
import os
from pathlib import Path
import sys
import traceback

import massmotion_11_0 as mm


def build(job, folder):
    sys.path.insert(0, job["source_dir"])
    sys.path.insert(0, job["scripts"])
    from urban_gate1_sdk import checksum, mesh
    from reference_network_sdk import patch_connector_goals

    if checksum(job["model"]) != job["base_sha256"]:
        raise ValueError("Changed frozen base model")
    target = folder / "controls.mm"
    names, patches = [], []
    project = mm.Project.open(job["model"])
    try:
        for row in job["layout"]["extra_pieces"]:
            name, role = row["id"], row["role"]
            geometry = mesh(row["geometry"])
            if role == "floor":
                created = project.create_floor(name, geometry)
                created.set_color(mm.Color(.52, .67, .62))
            elif role in ("portal", "control_waypoint"):
                portal = project.create_portal(name, geometry)
                if role == "control_waypoint":
                    portal.set_visible(False)
            else:
                created = project.create_link(name, geometry)
                created.set_gated(True)
                created.set_direction(mm.ConnectionObjectDirection.TWO_WAY)
                patches.append({"name": name, "explicit_goal_lines": [[(x,z,y) for x,y,z in end]
                                                                         for end in row["goals"]]})
            names.append(name)
        project.set_working_directory(str(folder))
        project.save(str(target))
    finally:
        project.close()
    patch_connector_goals(target, {"connections": patches,
                                   "revision":{"added_objects":[row["name"] for row in patches]}})
    project = mm.Project.open(str(target))
    try:
        loaded = {obj.get_name() for obj in project.get_objects()}
        if not set(names) <= loaded or not all(project.get_link(row["name"]).is_gated() for row in patches):
            raise ValueError("Native rebuild lost an authored control object")
    finally:
        project.close()
    return {"success": True, "objects": sorted(names), "model_sha256": checksum(target)}


if __name__ == "__main__":
    path = Path(os.environ["CROWD_CONTROL_URBAN_GEOMETRY"])
    try:
        outcome = build(json.loads(path.read_bytes()), path.parent)
    except Exception:
        outcome = {"success": False, "traceback": traceback.format_exc()}
    (path.parent / "build_receipt.json").write_text(json.dumps(outcome), encoding="utf-8")
    if not outcome["success"]:
        raise RuntimeError(outcome["traceback"])
