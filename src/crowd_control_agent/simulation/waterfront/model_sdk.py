"""Executed in the installed MassMotion 11 SDK by the unified runner."""
import ast
import json
import os
from pathlib import Path
import traceback
import xml.etree.ElementTree as ET
import massmotion_11_0 as mm


def geometry(row):
    v = [mm.Vec3d(*p) for p in row["vertices"]]
    return mm.MeshGeometry.create([mm.Tri3d(v[i], v[j], v[k]) for i, j, k in row["faces"]])


def assemble(job, path):
    network = json.loads(Path(job["network"]).read_bytes())
    p = mm.Project.create()
    try:
        p.set_frame_rate(5)
        p.set_duration_in_seconds(1831)
        p.set_random_seed(job["seed"])
        for r in network["floors"]:
            p.create_floor(r["name"], geometry(r))
        for r in network["connections"]:
            ob = getattr(p, "create_"+r["kind"])(r["name"], geometry(r))
            ob.set_direction(mm.ConnectionObjectDirection.TWO_WAY)
            ob.set_gated(True)
        profile = p.create_profile("WT_Visitor")
        profile.set_speed_distribution(mm.Distribution.create_normal(1.05, 1.65, 1.32, .13))
        for key, spot in job["targets"].items():
            x, h, z = spot["xyz"]
            if "half_xz" in spot:
                dx, dz = spot["half_xz"]
            else:
                dx = dz = spot["radius"]
            points = [mm.Vec2d(x+sx, z+sz) for sx, sz in [(-dx,-dz), (dx,-dz), (dx,dz), (-dx,dz)]]
            p.create_portal(key, mm.MeshGeometry.create_flat_polygon(h, points)).set_visible(False)
        p.save(str(path))
    finally:
        p.close()
    # The SDK guesses the ends of irregular stair meshes at save time. Restore
    # the surveyed goal lines (including the 10 mm marker lift on four stairs).
    tree = ET.parse(str(path))
    objects = tree.getroot().find("Objects")
    res_map = {"50cm": ("SurfaceMapResolution50cm", "0"),
               "20cm": ("SurfaceMapResolution20cm", "1"),
               "10cm": ("SurfaceMapResolution10cm", "2")}
    custom_res = network.get("surface_resolutions") or {}
    for floor in network["floors"]:
        data = objects.find(floor["name"]+"/Attributes/AttrSurfaceMapResolution/Data")
        enum_str, enum_val = res_map[custom_res.get(floor["name"], "50cm")]
        data.find("EnumString").set("v", enum_str)
        data.find("EnumValue").set("v", enum_val)
    for row in network["connections"]:
        obj = objects.find(row["name"])
        gate = obj.find("Attributes/AttrCEActorGateDefaultState/Data")
        gate.find("EnumString").set("v", "CommandOpen")
        gate.find("EnumValue").set("v", "0")
        body = obj.find("Body")
        coords = ast.literal_eval(body.find("Geometry/Geometry0/Vertices").get("v"))
        vertices = list(zip(*[iter(coords)]*3))
        points = sum(row["explicit_goal_lines"], [])
        def error(i, point):
            return sum((a-b)**2 for a, b in zip(vertices[i], point))
        indices = [min(range(len(vertices)), key=lambda i: error(i, point)) for point in points]
        if len(set(indices)) != 4 or max(map(error, indices, points)) > .00012:
            raise ValueError("Bad connector " + row["name"])
        body.find("Attributes/AttrCEActorGoalPointPositions/Data").set("v", str(sum(points, [])))
        body.find("Attributes/AttrCEActorGoalVertexIndices/Data").set("v", str(indices))
    tree.write(str(path), encoding="UTF-8", xml_declaration=True)
    p = mm.Project.open(str(path))
    try:
        return dict(success=True, floors=len(p.get_floors()), stairs=len(p.get_stairs()),
                    ramps=len(p.get_ramps()), portals=len(p.get_portals()))
    finally:
        p.close()


folder = Path(os.environ["WATERFRONT_JOB"]).parent
try:
    result = assemble(json.loads((folder/"make_job.json").read_bytes()), folder/"bund.mm")
except Exception:
    result = dict(success=False, traceback=traceback.format_exc())
(folder/"make_receipt.json").write_text(json.dumps(result), encoding="utf-8")
