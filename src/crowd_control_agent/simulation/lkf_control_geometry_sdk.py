"""MassMotionConsole author/readback of the derived LKF project (no simulation)."""

import ast
import json
import os
from pathlib import Path
import sys
import traceback
import xml.etree.ElementTree as ET


def patch_goals(path, routes):
    """Store exact authored goal lines in the 11.0 native XML object format."""
    tree = ET.parse(path)
    objects = tree.getroot().find("Objects")
    for row in routes:
        body = objects.find(row["id"] + "/Body")
        pts = [(x, z, y) for line in row["goals"] for x, y, z in line]
        raw = ast.literal_eval(body.find("Geometry/Geometry0/Vertices").get("v"))
        vertices = [raw[i:i+3] for i in range(0, len(raw), 3)]
        def squared(actual, expected):
            return sum((x-y)**2 for x, y in zip(actual, expected))
        indexes = [min(range(len(vertices)), key=lambda i: squared(vertices[i], pt)) for pt in pts]
        if len(set(indexes)) != 4 or any(squared(vertices[i], p) > 1e-6 for i, p in zip(indexes, pts)):
            raise ValueError("Collapsed or displaced native LKF goal: " + row["id"])
        attrs = body.find("Attributes")
        attrs.find("AttrCEActorGoalPointPositions/Data").set(
            "v", "[" + ",".join("%.9f" % c for p in pts for c in p) + "]")
        attrs.find("AttrCEActorGoalVertexIndices/Data").set("v", str(indexes))
    tree.write(path, encoding="utf-8", xml_declaration=True)


def build(job, folder):
    import massmotion_11_0 as mm
    from urban_gate1_sdk import checksum, mesh
    from lkf_gate2_native import polarity

    if checksum(job["model"]) != job["base_sha256"]:
        raise ValueError("Frozen LKF base model changed")
    target = folder / "controls.mm"
    if Path(job["model"]).resolve() == target.resolve():
        raise ValueError("Refusing to overwrite the frozen model")
    parts = job["layout"]["extra_parts"]
    project = mm.Project.open(job["model"])
    try:
        for row in parts:
            name, role = row["id"], row["role"]
            if role == "resident":
                continue  # A placement footprint on an existing floor, not a new surface.
            if role == "floor":
                project.create_floor(name, mesh(row["geometry"]))
            elif role == "route":
                obj = getattr(project, "create_" + row["native_kind"])(name, mesh(row["geometry"]))
                obj.set_direction(mm.ConnectionObjectDirection.TWO_WAY)
                obj.set_gated(True)
            elif role in {"visit", "waypoint"}:
                obj = project.create_portal(name, mesh(row["geometry"]))
                obj.set_visible(False)
            else:
                raise ValueError("Unknown LKF control object " + name)
        project.set_working_directory(str(folder))
        project.save(str(target))
    finally:
        project.close()
    patch_goals(target, [p for p in parts if p["role"] == "route"])

    project = mm.Project.open(str(target))
    try:
        expected = {p["id"] for p in job["layout"]["base_parts"] + parts if p["role"] != "resident"}
        native = {"floor": {x.get_name() for x in project.get_floors()},
                  "route": {x.get_name() for x in [*project.get_links(), *project.get_ramps()]},
                  "portal": {x.get_name() for x in project.get_portals()}}
        loaded = set().union(*native.values())
        if loaded != expected:
            raise ValueError("LKF derived object readback mismatch: " + str(sorted(loaded ^ expected)))
        routes = {x.get_name()[6:]: x for x in [*project.get_links(), *project.get_ramps()]}
        directions = {key: polarity(routes[key], line) for key, line in job["layout"]["endpoints"].items()}
        if not all(routes[p["id"][6:]].is_gated() for p in parts if p["role"] == "route"):
            raise ValueError("Derived reserve connectors lost gates")
        for row in parts:
            if row["role"] in ("floor", "waypoint", "visit"):
                obj = (project.get_floor if row["role"] == "floor" else project.get_portal)(row["id"])
                if not obj.get_geometry().get_faces():
                    raise ValueError("Readback has empty LKF geometry: " + row["id"])
    finally:
        project.close()
    return {"success": True, "objects": sorted(loaded), "native_polarities": directions,
            "model_sha256": checksum(target)}


if __name__ == "__main__":
    path = Path(os.environ["CROWD_CONTROL_LKF_GEOMETRY"])
    try:
        job = json.loads(path.read_bytes())
        # MassMotionConsole executes the worker as a string, without a script directory.
        sys.path.insert(0, job["source_dir"])
        receipt = build(job, path.parent)
    except Exception:
        receipt = {"success": False, "traceback": traceback.format_exc()}
    (path.parent / "build_receipt.json").write_text(json.dumps(receipt), encoding="utf-8")
    if not receipt["success"]:
        raise RuntimeError(receipt["traceback"])

