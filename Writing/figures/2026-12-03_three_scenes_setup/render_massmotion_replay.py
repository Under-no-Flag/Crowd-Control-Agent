"""Render archived MassMotion surfaces and agent frames via Blender's offscreen renderer.

blender -b -P render_massmotion_replay.py -- EXPORT_DIRECTORY ClassicMale.mma
EXPORT_DIRECTORY holds the SDK-exported *_figure.mm and *_frame.json files.
"""

from pathlib import Path
from xml.etree import ElementTree as ET
import json
import math
import sys
import tarfile

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
CLOTHES = ("197ca6", "078466", "de9227", "2c599d", "478142", "c86f2e", "438da3")
BODY_MATERIALS = ("234457", "bc956b", "433b31")


def linear(rgb):
    srgb = np.clip(rgb, 0, 1)
    return tuple(
        np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
    ) + (1.0,)


def material(rgb, *, surface=False):
    key = ("surface_" if surface else "cloth_") + "".join(
        f"{round(c * 255):02x}" for c in rgb
    )
    mat = bpy.data.materials.get(key)
    if not mat:
        mat = bpy.data.materials.new(key)
        mat.diffuse_color = (
            tuple(0.055 + 0.945 * np.clip(rgb, 0, 1)) + (1.0,)
            if surface
            else linear(rgb)
        )
    return mat


def hexmat(color):
    return material(np.array(list(bytes.fromhex(color))) / 255)


def mm_axes(points):
    xyz = np.asarray(points)
    return xyz[..., [0, 2, 1]] * (1, -1, 1)


def mesh(name, vertices, triangles):
    data = bpy.data.meshes.new(name)
    data.from_pydata(mm_axes(vertices).tolist(), [], triangles.tolist())
    data.validate()
    data.update()
    return data


def placed_object(name, data):
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def import_surfaces(path):
    root = ET.parse(path)
    for obj in root.iter():
        geometry = obj.find("Body/Geometry")
        if geometry is None or obj.find("ObjectSubType") is None:
            continue
        if obj.find("ObjectSubType").get("v") in {
            "CordonActor",
            "PortalActor",
            "WaitSpaceActor",
        }:
            continue
        visibility = obj.find("Attributes/AttrVisible/Data")
        if visibility is not None and visibility.get("v") == "0":
            continue
        color = obj.find("Attributes/AttrObjectColor/Data")
        rgb = (
            np.fromstring(color.get("v")[1:-1], sep=",")[:3]
            if color is not None
            else np.array([0.69, 0.72, 0.70])
        )
        for geom in geometry:
            if geom.find("Vertices") is None or geom.find("Faces") is None:
                continue
            vertices = np.fromstring(
                geom.find("Vertices").get("v")[1:-1], sep=","
            ).reshape(-1, 3)
            faces = np.fromstring(
                geom.find("Faces").get("v")[1:-1], sep=",", dtype=int
            ).reshape(-1, 3)
            if len(faces):
                data = mesh(obj.tag, vertices, faces)
                data.materials.append(material(rgb, surface=True))
                placed_object(obj.tag, data)


def add_people(avatar, people):
    """Instance MassMotion's installed avatar meshes on the recorded positions and headings."""
    cache = {}
    with tarfile.open(avatar) as library:
        spec = ET.fromstring(library.extractfile("manifest.xml").read()).find(
            ".//LowPoly"
        )

        def poses(name):
            value = spec.find(name).get("v")
            return value.strip("[]").split(",")

        walk = poses("WalkFrames")
        idle = poses("IdleFrames")
        stride = float(spec.find("WalkCycleDistance").get("v"))
        idle_period = float(spec.find("IdleCycleTime").get("v"))
        for agent_id, x, y, z, heading, speed, t in people:
            cycle, period = (walk, stride) if speed > 0.08 else (idle, idle_period)
            pose = cycle[int((t / period) % 1 * len(cycle))]
            shirt = agent_id % len(CLOTHES)
            key = (pose, shirt)
            if key not in cache:
                records = np.frombuffer(
                    library.extractfile(pose).read(), dtype="<f8"
                ).reshape(-1, 2, 3, 3)
                triangles = records[:, 0]
                vertices, indices = np.unique(
                    triangles.reshape(-1, 3), axis=0, return_inverse=True
                )
                data = mesh(pose, vertices, indices.reshape(-1, 3))
                for col in (CLOTHES[shirt], *BODY_MATERIALS):
                    data.materials.append(hexmat(col))
                level = triangles[:, :, 1].mean(axis=1)
                slots = np.select(
                    [level < 0.85, level > 1.64, level > 1.48], [1, 3, 2], default=0
                )
                data.polygons.foreach_set("material_index", slots.astype(np.int32))
                cache[key] = data
            person = placed_object(f"Agent {agent_id}", cache[key])
            person.location = mm_axes([x, y, z])
            person.rotation_euler.z = heading


def settings():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.view_settings.view_transform = "Standard"
    scene.render.film_transparent = False
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "MATERIAL"
    shading.show_shadows = False
    shading.show_cavity = False
    shading.show_specular_highlight = False
    shading.background_type = "WORLD"
    world = bpy.data.worlds.new("Paper background")
    world.color = linear((0.965, 0.97, 0.965))[:3]
    scene.world = world
    camera = placed_object("Figure camera", bpy.data.cameras.new("Figure camera"))
    scene.camera = camera
    return camera


def render(camera, eye, target, up, fov, size, destination):
    eye, target, up = (Vector(mm_axes(p)) for p in (eye, target, up))
    forward = (target - eye).normalized()
    right = forward.cross(up).normalized()
    vertical = right.cross(forward).normalized()
    camera.matrix_world = (
        Matrix.Translation(eye)
        @ Matrix([right, vertical, -forward]).transposed().to_4x4()
    )
    camera.data.sensor_fit = "VERTICAL"
    camera.data.sensor_height = 32
    camera.data.lens = 16 / math.tan(math.radians(fov) / 2)
    distance = (target - eye).length
    camera.data.clip_start = 0.35 * distance
    camera.data.clip_end = 2.5 * distance
    scene = bpy.context.scene
    scene.render.resolution_percentage = 100
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = str(destination)
    bpy.ops.render.render(write_still=True)


def main():
    src, avatar = map(Path, sys.argv[sys.argv.index("--") + 1 :][:2])
    cfg = json.loads((HERE / "capture_replay_job.json").read_text())
    summary = {}
    for key, scene in cfg["scenes"].items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        import_surfaces(src / f"{key}_figure.mm")
        camera = settings()
        bpy.context.scene.display.shading.light = "FLAT"
        bpy.context.scene.display.shading.show_object_outline = True
        bpy.context.scene.display.shading.object_outline_color = (0.32, 0.35, 0.34)
        target = np.array(scene["target"])
        distance = scene["distance_m"]
        render(
            camera,
            target + [0, distance, 0],
            target,
            scene["up"],
            math.degrees(2 * math.atan(scene["v_span"] / (2 * distance))),
            (scene["width_px"], scene["height_px"]),
            HERE / f"{key}_plan.png",
        )
        record = json.loads((src / f"{key}_frame.json").read_text())
        assert len(record["people"]) == record["population"] > 0
        add_people(avatar, record["people"])
        bpy.context.scene.display.shading.light = "STUDIO"
        bpy.context.scene.display.shading.show_object_outline = False
        bpy.context.scene.view_settings.exposure = 0.55
        view = scene["oblique_camera"]
        eye = np.array(view["eye"])
        target = np.array(view["target"])
        fov = view["vertical_fov_deg"]
        offset = eye - target
        distance = np.linalg.norm(offset)
        bpy.context.scene.display.shading.show_shadows = True
        bpy.context.scene.display.shading.shadow_intensity = 0.18
        render(
            camera,
            eye,
            target,
            (0, 1, 0),
            fov,
            cfg["panel_size_px"],
            HERE / f"oblique_{key}.png",
        )
        summary[key] = {
            k: v for k, v in record.items() if k not in ("people", "fields")
        }
        summary[key]["oblique_camera"] = {
            **view,
            "tilt_from_nadir_deg": math.degrees(math.acos(offset[1] / distance)),
            "width_at_target_m": (
                2 * distance * math.tan(math.radians(fov) / 2)
                * scene["width_px"] / scene["height_px"]
            ),
        }
    (HERE / "replay_frames.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
