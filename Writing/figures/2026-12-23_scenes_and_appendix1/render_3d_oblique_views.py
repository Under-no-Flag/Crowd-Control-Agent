"""Headless Blender 5.2 LTS renderer for all 4 Paper B 3D oblique scene views.

Produces clean, sunlit, MassMotion-style tilted orthographic 3D architectural views
for:
  1. Nanjing Fuzimiao-Qinhuai (from existing fuzimiao.blend, read-only)
  2. Seoul Itaewon Sloped Alley (built from geometry_walkable_v3.json + compile_scene)
  3. Hong Kong Lan Kwai Fong (built from geometry_walkable_v3.json + compile_scene)
  4. Shanghai Bund Waterfront (from authoritative v2.041 Bund .blend, read-only)

For every rendered view, exports exact camera projection metadata (`*_oblique_cam.json`)
mapping 3D world coordinates `(x, y, z)` to image pixels `(px, py)` with zero perspective
drift, allowing Python/Matplotlib to overlay crisp editable vector routes, risk zones,
cameras, blind zones, and rigid control elements.

Run via:
  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P render_3d_oblique_views.py
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Euler, Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ASSETS = HERE / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

FZM_BLEND = ROOT / "Writing/figures/2026-12-21_paper_b_roadmap/source/fuzimiao.blend"
BUND_BLEND = Path(
    "/Users/weibingyu/3D建模/南京东路外滩建模/外滩地图重建_v2/"
    "00_当前_v2.041_七号端部直角修正/外滩与南京东路_v2.041_七号端部直角修正.blend"
)


def configure_cycles_gpu(scene, res_x=1800, res_y=1350, samples=48):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.refresh_devices()
    metal_ok = False
    for dev in prefs.devices:
        if dev.type == "METAL":
            dev.use = True
            metal_ok = True
        else:
            dev.use = False
    if metal_ok:
        prefs.compute_device_type = "METAL"
        scene.cycles.device = "GPU"
    else:
        scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 1
    scene.cycles.transparent_max_bounces = 4
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False
    try:
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.look = "None"
        scene.view_settings.exposure = 0.0
    except TypeError:
        pass


def make_ortho_oblique_camera(
    scene,
    name: str,
    target: tuple[float, float, float],
    azimuth_deg: float,
    tilt_from_nadir_deg: float,
    ortho_scale: float,
    distance: float = 1200.0,
):
    """Create a tilted orthographic camera looking at `target`.

    azimuth_deg: compass direction FROM target TO camera (0 = South looking North,
                 +30 = SSW looking NNE, -30 = SSE looking NNW, 90 = West looking East,
                 -90 = East looking West, 180 = North looking South).
    tilt_from_nadir_deg: 0 = pure top-down plan, 35-45 = clean architectural oblique.
    """
    cam_data = bpy.data.cameras.new(name)
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = ortho_scale
    cam_data.clip_start = 1.0
    cam_data.clip_end = 5000.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam_obj)

    az = math.radians(azimuth_deg)
    tilt = math.radians(tilt_from_nadir_deg)
    # Offset vector from target toward camera:
    # az=0 -> (0, -sin(tilt), cos(tilt)) i.e. South of target looking North
    # az=+90 -> (-sin(tilt), 0, cos(tilt)) i.e. West of target looking East
    # az=-90 -> (+sin(tilt), 0, cos(tilt)) i.e. East of target looking West
    offset = Vector((
        -math.sin(az) * math.sin(tilt),
        -math.cos(az) * math.sin(tilt),
        math.cos(tilt),
    )) * distance
    tgt = Vector(target)
    cam_obj.location = tgt + offset
    direction = (tgt - cam_obj.location).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj
    bpy.context.view_layer.update()
    return cam_obj


def export_camera_projection(scene, cam_obj, out_json: Path, extra: dict | None = None):
    """Fit exact affine 2x4 world->pixel matrix for an orthographic camera and verify error."""
    w = scene.render.resolution_x
    h = scene.render.resolution_y

    # Sample 4 non-coplanar world points to recover exact linear projection (exact for ORTHO!)
    base = [
        Vector((0.0, 0.0, 0.0)),
        Vector((100.0, 0.0, 0.0)),
        Vector((0.0, 100.0, 0.0)),
        Vector((0.0, 0.0, 10.0)),
    ]
    A = []
    pxs = []
    pys = []
    for pt in base:
        ndc = world_to_camera_view(scene, cam_obj, pt)
        A.append([pt.x, pt.y, pt.z, 1.0])
        pxs.append(ndc.x * w)
        pys.append((1.0 - ndc.y) * h)
    # Solve 4x4 linear system via pure mathutils
    M_a = Matrix(A)
    M_inv = M_a.inverted()
    row_x = list(M_inv @ Vector(pxs))
    row_y = list(M_inv @ Vector(pys))

    # Verify against a random 3D point
    test_pt = Vector((37.5, -62.3, 4.2))
    ndc_t = world_to_camera_view(scene, cam_obj, test_pt)
    tx_true, ty_true = ndc_t.x * w, (1.0 - ndc_t.y) * h
    tx_est = row_x[0] * test_pt.x + row_x[1] * test_pt.y + row_x[2] * test_pt.z + row_x[3]
    ty_est = row_y[0] * test_pt.x + row_y[1] * test_pt.y + row_y[2] * test_pt.z + row_y[3]
    err = math.hypot(tx_true - tx_est, ty_true - ty_est)
    if err > 1e-3:
        raise RuntimeError(f"Camera projection error too large: {err}")

    payload = {
        "width_px": w,
        "height_px": h,
        "proj_row_x": row_x,
        "proj_row_y": row_y,
        "verify_err_px": err,
        "cam_location": list(cam_obj.location),
        "ortho_scale": float(cam_obj.data.ortho_scale),
        **(extra or {}),
    }
    out_json.write_text(json.dumps(payload, indent=2))
    print(f"  saved camera projection {out_json.name} (err={err:.2e} px)")


def make_principled_mat(name: str, rgba: tuple[float, float, float, float], roughness=0.78):
    mat = bpy.data.materials.new(name)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.15
    return mat


def setup_clean_architectural_lighting(scene, sun_az_deg=135.0, sun_el_deg=52.0):
    """Balanced daylight matching fuzimiao.blend & bund.blend (zero blown highlights)."""
    world = bpy.data.worlds.new("ArchWorld")
    scene.world = world
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.86, 0.89, 0.93, 1.0)
    bg.inputs["Strength"].default_value = 0.55

    sun_data = bpy.data.lights.new("KeySun", type="SUN")
    sun_data.energy = 1.65
    sun_data.angle = math.radians(10.0)
    sun_data.color = (1.0, 0.975, 0.935)
    sun_obj = bpy.data.objects.new("KeySun", sun_data)
    scene.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = Euler(
        (math.radians(90.0 - sun_el_deg), 0.0, math.radians(sun_az_deg)), "XYZ"
    )
    try:
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.exposure = -0.55
    except TypeError:
        pass


def add_mesh_object(scene, name: str, verts, faces, mat):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    ob.data.materials.append(mat)
    scene.collection.objects.link(ob)
    return ob


def add_extruded_building(scene, name: str, poly_xy, z_base: float, height: float, mat_wall, mat_roof):
    if len(poly_xy) < 3:
        return None
    pts = list(poly_xy)
    if pts[0] == pts[-1]:
        pts = pts[:-1]
    if len(pts) < 3:
        return None
    bm = bmesh.new()
    bottom = [bm.verts.new((float(x), float(y), z_base)) for x, y in pts]
    try:
        f_bot = bm.faces.new(bottom)
    except ValueError:
        bm.free()
        return None
    bm.normal_update()
    if f_bot.normal.z > 0:
        f_bot.normal_flip()
    ret = bmesh.ops.extrude_face_region(bm, geom=[f_bot])
    extruded_verts = [e for e in ret["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=Vector((0.0, 0.0, height)), verts=extruded_verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.material_index = 1 if f.normal.z > 0.7 else 0

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_wall)
    mesh.materials.append(mat_roof)
    ob = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(ob)
    return ob


def build_json_scene_and_render(
    scene_key: str,
    geom_path: Path,
    target: tuple[float, float, float],
    azimuth_deg: float,
    tilt_deg: float,
    ortho_scale: float,
    res_x: int = 1800,
    res_y: int = 1350,
    max_bldg_h: float = 16.0,
    highlight_bldg_id: str | None = None,
    highlight_h: float = 22.0,
):
    print(f"=== Rendering 3D oblique view: {scene_key} ===")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    configure_cycles_gpu(scene, res_x=res_x, res_y=res_y, samples=48)
    setup_clean_architectural_lighting(scene, sun_az_deg=130.0, sun_el_deg=54.0)

    geom = json.loads(geom_path.read_text())
    compiled = json.loads((ASSETS / f"{scene_key}_compiled_mesh.json").read_text())

    # Architectural materials harmonized directly with fuzimiao.blend and bund.blend:
    # warm stone ground, cool slate-blue walkable network, beige facades, slate roofs!
    mat_ground = make_principled_mat("GroundBase", (0.775, 0.745, 0.695, 1.0), roughness=0.92)
    mat_walk = make_principled_mat("WalkSurface", (0.610, 0.675, 0.725, 1.0), roughness=0.82)
    mat_slope = make_principled_mat("SlopeSurface", (0.515, 0.600, 0.670, 1.0), roughness=0.78)
    mat_wall = make_principled_mat("BldgWall", (0.770, 0.742, 0.695, 1.0), roughness=0.84)
    mat_roof = make_principled_mat("BldgRoof", (0.375, 0.405, 0.440, 1.0), roughness=0.86)
    mat_hi_wall = make_principled_mat("HiWall", (0.695, 0.668, 0.625, 1.0), roughness=0.82)
    mat_hi_roof = make_principled_mat("HiRoof", (0.295, 0.330, 0.370, 1.0), roughness=0.84)

    # Large clean matte base ground plane slightly below lowest walkable z
    zs_all = [c[2] for c in geom["nodes"].values()]
    z_floor_min = min(zs_all) - 0.35
    add_mesh_object(
        scene,
        "BaseGround",
        [(-800, -800, z_floor_min), (800, -800, z_floor_min), (800, 800, z_floor_min), (-800, 800, z_floor_min)],
        [(0, 1, 2, 3)],
        mat_ground,
    )

    # Walkable pieces (exact 3D slopes & intersections!)
    # Lift walkable polygons slightly (+0.08 m) to avoid any z-fighting with base plane
    # Also build a tiny vertical skirt/curb under elevated links so slopes read crisply in 3D!
    for part in compiled["pieces"]:
        role = part.get("role")
        if role not in ("floor", "route"):
            continue
        verts = [(float(v[0]), float(v[1]), float(v[2]) + 0.08) for v in part["vertices"]]
        faces = [tuple(f) for f in part["faces"]]
        is_slope = (max(v[2] for v in verts) - min(v[2] for v in verts)) > 0.6
        add_mesh_object(scene, part["id"], verts, faces, mat_slope if is_slope else mat_walk)

    # Compute local ground elevation near each building centroid from nearest node
    node_pts = [(c[0], c[1], c[2]) for c in geom["nodes"].values()]

    def nearest_z(poly_xy):
        cx = sum(p[0] for p in poly_xy) / len(poly_xy)
        cy = sum(p[1] for p in poly_xy) / len(poly_xy)
        # Inverse-distance weighted z of 3 nearest nodes
        dists = sorted(((math.hypot(cx - nx, cy - ny), nz) for nx, ny, nz in node_pts))[:3]
        if dists[0][0] < 1e-3:
            return dists[0][1]
        ws = [1.0 / (d + 2.0) for d, _ in dists]
        return sum(w * z for w, (_, z) in zip(ws, dists)) / sum(ws)

    for idx, b in enumerate(geom.get("buildings", [])):
        poly = b.get("polygon", [])
        if len(poly) < 3:
            continue
        bid = b.get("id", f"bldg_{idx}")
        h_raw = float(b.get("height", 12.0))
        if highlight_bldg_id and bid == highlight_bldg_id:
            h_disp = min(h_raw, highlight_h)
            mw, mr = mat_hi_wall, mat_hi_roof
        else:
            # Cap super-tall flanking facades gently so narrow alleys remain unobstructed
            h_disp = min(h_raw, max_bldg_h)
            mw, mr = mat_wall, mat_roof
        zb = nearest_z(poly) - 0.25
        add_extruded_building(scene, bid, poly, zb, h_disp, mw, mr)

    cam_obj = make_ortho_oblique_camera(
        scene,
        f"{scene_key}_oblique_cam",
        target=target,
        azimuth_deg=azimuth_deg,
        tilt_from_nadir_deg=tilt_deg,
        ortho_scale=ortho_scale,
    )
    out_png = ASSETS / f"{scene_key}_oblique_3d.png"
    scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    export_camera_projection(
        scene,
        cam_obj,
        ASSETS / f"{scene_key}_oblique_cam.json",
        extra={"scene": scene_key, "image": out_png.name, "azimuth_deg": azimuth_deg, "tilt_deg": tilt_deg},
    )


def render_fuzimiao_from_blend():
    print("=== Rendering 3D oblique view: fzm (from fuzimiao.blend) ===")
    bpy.ops.wm.open_mainfile(filepath=str(FZM_BLEND))
    scene = bpy.context.scene
    configure_cycles_gpu(scene, res_x=1800, res_y=1350, samples=48)

    # Hide illustrative pedestrians & helper markers so vector overlays stay super clean
    for coll_name in ("14 | Illustrative pedestrians", "04 Portal references"):
        c = bpy.data.collections.get(coll_name)
        if c:
            c.hide_render = True
            c.hide_viewport = True

    # Keep existing gentle fuzimiao lighting, slightly pull exposure so paving separates from white background
    try:
        scene.view_settings.exposure = -0.45
    except TypeError:
        pass

    # Frame ALL 44 Fuzimiao nodes (West/North/East/South gates + 3 bridges + plaza) cleanly
    cam_obj = make_ortho_oblique_camera(
        scene,
        "FzmPaperOblique",
        target=(12.0, 2.0, 0.0),
        azimuth_deg=-14.0,
        tilt_from_nadir_deg=35.0,
        ortho_scale=685.0,
    )
    out_png = ASSETS / "fzm_oblique_3d.png"
    scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    export_camera_projection(
        scene,
        cam_obj,
        ASSETS / "fzm_oblique_cam.json",
        extra={"scene": "fzm", "image": out_png.name, "azimuth_deg": -14.0, "tilt_deg": 36.0},
    )


def render_bund_from_blend():
    print("=== Rendering 3D oblique view: bund (from v2.041 Bund .blend) ===")
    bpy.ops.wm.open_mainfile(filepath=str(BUND_BLEND))
    scene = bpy.context.scene
    configure_cycles_gpu(scene, res_x=1800, res_y=1350, samples=40)

    # Hide diagnostic/camera check collections if any have visible mesh helpers
    for c in bpy.data.collections:
        if "隐藏核对线" in c.name or "检查副本" in c.name:
            c.hide_render = True

    # Clean sunlit world sky (ensure bright architectural backdrop, not dark)
    if scene.world is None:
        scene.world = bpy.data.worlds.new("BundArchWorld")
    if scene.world.node_tree:
        for n in scene.world.node_tree.nodes:
            if n.type == "BACKGROUND":
                n.inputs["Color"].default_value = (0.94, 0.955, 0.97, 1.0)
                n.inputs["Strength"].default_value = 0.95
    if not any(o.type == "LIGHT" and not o.hide_render for o in bpy.data.objects):
        sun_data = bpy.data.lights.new("BundSun", type="SUN")
        sun_data.energy = 2.6
        sun_data.angle = math.radians(10.0)
        sun_obj = bpy.data.objects.new("BundSun", sun_data)
        scene.collection.objects.link(sun_obj)
        sun_obj.rotation_euler = Euler((math.radians(38.0), 0.0, math.radians(-55.0)), "XYZ")

    # Iconic view from East (Huangpu River side) looking West across:
    # Foreground: Huangpu River & Upper F-K viewing deck (X~60..140, Y~-460..+95)
    # Midground: Stairs 4, 5, 6, Ramp 7, Stairs 8, 9, Chen Yi Plaza, Golden Bull Plaza
    # Background: Zhongshan East Rd crosswalks, Peace Hotel & Nanjing East Rd (X~-150..0)
    cam_obj = make_ortho_oblique_camera(
        scene,
        "BundPaperOblique",
        target=(5.0, -170.0, 2.0),
        azimuth_deg=-90.0,  # East looking West (North=right, South=left, River in lower foreground)
        tilt_from_nadir_deg=41.0,
        ortho_scale=590.0,
        distance=1600.0,
    )
    out_png = ASSETS / "bund_oblique_3d.png"
    scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    export_camera_projection(
        scene,
        cam_obj,
        ASSETS / "bund_oblique_cam.json",
        extra={"scene": "bund", "image": out_png.name, "azimuth_deg": -90.0, "tilt_deg": 41.0},
    )


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else ["fzm", "itw", "lkf", "bund"]
    wanted = set(argv)
    if "fzm" in wanted:
        render_fuzimiao_from_blend()
    if "itw" in wanted:
        build_json_scene_and_render(
            "itw",
            ROOT / "models/itaewon/geometry_walkable_v3.json",
            target=(18.0, 14.0, 2.5),
            azimuth_deg=18.0,
            tilt_deg=35.0,
            ortho_scale=232.0,
            max_bldg_h=12.0,
            highlight_bldg_id="hamilton_hotel",
            highlight_h=20.0,
        )
    if "lkf" in wanted:
        build_json_scene_and_render(
            "lkf",
            ROOT / "models/lkf/geometry_walkable_v3.json",
            target=(34.0, 14.0, 9.0),
            azimuth_deg=-146.0,
            tilt_deg=35.0,
            ortho_scale=295.0,
            max_bldg_h=11.0,
        )
    if "bund" in wanted:
        render_bund_from_blend()
    print(f"Rendered requested 3D oblique views: {sorted(wanted)}")
