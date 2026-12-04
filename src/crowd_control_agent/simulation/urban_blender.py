"""Build an editable metre-scale Blender scene from compiled urban geometry."""
import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Quaternion, Vector

COLORS = {
    "floor": (.57, .56, .51), "street": (.59, .59, .54), "alley": (.72, .63, .51),
    "ramp": (.72, .63, .51), "bridge": (.77, .69, .54), "plaza": (.68, .63, .52),
    "buffer": (.64, .67, .56), "water": (.22, .48, .52),
}
BUILDINGS = {
    "lan_kwai_fong": [(.55, .64, .66), (.65, .67, .63), (.65, .56, .48), (.70, .67, .60)],
    "itaewon_2022": [(.66, .64, .56), (.57, .64, .66), (.62, .52, .46), (.72, .68, .61)],
    "fuzimiao_qinhuai": [(.64, .60, .54), (.74, .69, .60), (.70, .66, .58), (.57, .57, .52)],
}


def material(name, color):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = .86
    return mat


def add_mesh(collection, row, mat, roof=None):
    name = row["id"]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(row["geometry"]["vertices"], [], row["geometry"]["faces"])
    if mesh.validate():
        raise ValueError(f"Blender repaired input mesh {name}")
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj["display_name"] = row["label"]
    obj["role"] = row["role"]
    if row.get("zone"):
        obj["zone"] = row["zone"]
    mesh.materials.append(mat)
    if roof:
        mesh.materials.append(roof)
        for face in mesh.polygons:
            if face.normal.z > .98:
                face.material_index = 1
    uv = mesh.uv_layers.new(name="metres")
    for face in mesh.polygons:
        axis = max(range(3), key=lambda i: abs(face.normal[i]))
        u, v = [i for i in range(3) if i != axis]
        for li in face.loop_indices:
            vertex = mesh.vertices[mesh.loops[li].vertex_index].co
            uv.data[li].uv = (vertex[u], vertex[v])
    return obj


def camera(scene, name, focus, offset, scale):
    data = bpy.data.cameras.new(name)
    data.type = "ORTHO"
    data.ortho_scale = scale
    data.clip_end = 5000
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = Vector(focus) + Vector(offset)
    obj.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
    return obj


def run(input_path, output, qa_skill):
    data = json.loads(input_path.read_bytes())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "METERS"
    scene["title"] = data["title"]
    scene["projected_crs"] = "EPSG:" + str(data["epsg"])
    scene["origin_projected_m"] = list(data["origin_projected_m"])
    scene["coordinates"] = data["axes"]
    mats = {key: material(key, color) for key, color in COLORS.items()}
    massing = [material("Wall " + str(i+1), color) for i, color in enumerate(BUILDINGS[data["id"]])]
    roof = material("Roof", (.29, .33, .36) if data["id"] == "fuzimiao_qinhuai" else (.43, .46, .46))
    portal = material("Portal", (.14, .57, .48))
    groups = {}
    for role, title in {"walk": "01 Walk surfaces", "building": "02 Buildings", "water": "03 Water",
                        "portal": "04 Portal references"}.items():
        coll = bpy.data.collections.new(title)
        scene.collection.children.link(coll)
        groups[role] = coll

    walk, qa_meshes = [], []
    for row in data["pieces"]:
        role = row["role"]
        if role in {"test_portal", "route_marker"}:
            continue
        if role in {"floor", "route"}:
            obj = add_mesh(groups["walk"], row, mats[row.get("kind", "floor")])
            walk.append(obj)
        elif role == "building":
            index = sum(ord(c) for c in row["id"]) % len(massing)
            obj = add_mesh(groups[role], row, massing[index], roof)
        elif role == "portal":
            obj = add_mesh(groups[role], row, portal)
            obj.hide_render = True
            obj.hide_set(True)
        else:
            obj = add_mesh(groups[role], row, mats[role])
        if role != "portal":
            qa_meshes.append(obj)

    bounds = [v.co for obj in qa_meshes for v in obj.data.vertices]
    lo = Vector([min(v[i] for v in bounds) for i in range(3)])
    hi = Vector([max(v[i] for v in bounds) for i in range(3)])
    center = (lo+hi)/2
    span = max(hi.x-lo.x, hi.y-lo.y)
    view = camera(scene, "Oblique", center, (-.74*span, -.96*span, 1.17*span), 1.36*span)
    plan_scale = 1.08*max(hi.x-lo.x, (hi.y-lo.y)*4/3)
    plan = camera(scene, "North-up plan", (center.x, center.y, 0), (0, 0, span*2), plan_scale)
    plan.rotation_euler = (0, 0, 0)
    reverse = camera(scene, "Reverse oblique", center, (.84*span, .95*span, .98*span), 1.36*span)
    scene.camera = view

    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x, scene.render.resolution_y = 1440, 1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.studio_light = "paint.sl"
    shading.color_type = "MATERIAL"
    shading.show_shadows = False
    shading.show_cavity = True
    shading.cavity_type = "BOTH"
    shading.curvature_ridge_factor = 1.12
    shading.curvature_valley_factor = .85
    shading.show_object_outline = False
    shading.background_type = "WORLD"
    scene.world = bpy.data.worlds.new("Neutral")
    scene.world.color = (.86, .89, .89)
    scene.view_settings.view_transform = "Standard"

    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.region_3d.view_rotation = Quaternion(view.rotation_euler.to_quaternion())
                space.region_3d.view_location = center
                space.region_3d.view_distance = span*1.42
                space.region_3d.view_perspective = "ORTHO"
                space.shading.color_type = "MATERIAL"

    output.mkdir(exist_ok=True, parents=True)
    bpy.context.preferences.filepaths.save_version = 0
    model = output / (data["id"] + ".blend")
    bpy.ops.wm.save_as_mainfile(filepath=str(model))
    bpy.ops.export_scene.fbx(filepath=str(output / (data["id"] + ".fbx")), object_types={"MESH"},
                            apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                            axis_forward="Y", axis_up="Z", use_visible=True)
    for obj in bpy.context.selected_objects:
        obj.select_set(False)
    for obj in walk:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = walk[0]
    bpy.ops.wm.obj_export(filepath=str(output / (data["id"] + "_walk_zup_m.obj")),
                          export_selected_objects=True, export_materials=False,
                          forward_axis="Y", up_axis="Z", export_triangulated_mesh=True)

    sys.path.insert(0, str(qa_skill / "scripts"))
    import qa_check
    stats = qa_check.run(objects=[obj.name for obj in qa_meshes], profile="game", uv=False)
    stats["scope"] = "Open walk surfaces and independently placed closed context volumes"
    stats["scene_separation"] = [msg for msg in stats["errors"] if msg.startswith("floating/detached part")]
    stats["errors"] = [msg for msg in stats["errors"] if msg not in stats["scene_separation"]]
    for name, record in stats["objects"].items():
        if record["islands"] != 1:
            stats["errors"].append(f"{name}: {record['islands']} disconnected islands")
        if bpy.data.objects[name]["role"] in {"water", "building"} and record["boundary_edges"]:
            stats["errors"].append(f"{name}: open context solid")
    stats["pass"] = not stats["errors"]
    (output / "blender_qa.json").write_text(json.dumps(stats, indent=2, default=str), encoding="utf-8")
    if not stats["pass"]:
        raise ValueError("Blender asset QA errors. Inspect blender_qa.json.")
    for render_view, name in [(view, "preview"), (plan, "plan"), (reverse, "reverse")]:
        scene.camera = render_view
        scene.render.filepath = str(output / (name + ".png"))
        bpy.ops.render.render(write_still=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("qa_skill", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    run(args.input.resolve(), args.output.resolve(), args.qa_skill.resolve())


if __name__ == "__main__":
    main()
