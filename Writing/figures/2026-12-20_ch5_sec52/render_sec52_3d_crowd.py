"""Render 3D MassMotion crowd-simulation snapshots inside fuzimiao.blend (Blender 5.2 LTS Metal GPU).

Combines:
  1. Exact architectural 3D geometry from fuzimiao.blend (zero roof occlusion over Qinhuai River)
  2. Real MassMotion 11.0 60-second cumulative density heat ribbon on bridge decks (Nature 2025 ramp)
  3. Stylized 3D human figures placed at exact MassMotion (x, y, z) agent coordinates, colored by
     local crowding/speed (navy = free-flow, amber = slowed, crimson = congested)
  4. Crisp 3D physical control barriers on blocked bridge entrances for active interventions (u2, u4)

Run via:
  /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P render_sec52_3d_crowd.py -- all
"""

from __future__ import annotations

from collections import defaultdict
import csv
import gzip
import io
import json
import math
from pathlib import Path
import sys
import zipfile

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FZM_BLEND = ROOT / "Writing/figures/2026-12-21_paper_b_roadmap/source/fuzimiao.blend"
HEATMAP_ZIP = ROOT / "doc/record/assets/2026-12-21_夫子庙v09配对热力图/heatmap.zip"
OUT_DIR = HERE / "3d_crowd_shots"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def configure_cycles_gpu(scene, res_x=1360, res_y=860, samples=48):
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
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False
    try:
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.look = "None"
        scene.view_settings.exposure = -0.35
    except TypeError:
        pass


def make_mat(name: str, rgba: tuple[float, float, float, float], roughness: float = 0.55, emission: float = 0.0, alpha: float = 1.0):
    mat = bpy.data.materials.new(name)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    if "Alpha" in bsdf.inputs and alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
    if emission > 0.0 and "Emission Color" in bsdf.inputs and "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = rgba
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def create_pedestrian_mesh(name: str = "PedFigureMesh"):
    """Architectural-scale 3D human figure (1.72 m tall, crisp silhouette at oblique angle)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=10,
        radius1=0.30,
        radius2=0.38,
        depth=1.28,
        matrix=Matrix.Translation((0.0, 0.0, 0.74)),
    )
    bmesh.ops.create_uvsphere(
        bm,
        u_segments=10,
        v_segments=6,
        radius=0.26,
        matrix=Matrix.Translation((0.0, 0.0, 1.66)),
    )
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    return mesh


def local_density_scores(agents: list[dict], radius_m: float = 2.2) -> list[float]:
    area = math.pi * radius_m * radius_m
    r2 = radius_m * radius_m
    xs = [a["x"] for a in agents]
    ys = [a["y"] for a in agents]
    n = len(agents)
    dens = []
    for i in range(n):
        xi, yi = xs[i], ys[i]
        cnt = 0
        for j in range(n):
            dx = xs[j] - xi
            dy = ys[j] - yi
            if dx * dx + dy * dy <= r2:
                cnt += 1
        dens.append(cnt / area)
    return dens


def build_crowd_collection(scene, agents: list[dict], mats: dict):
    coll = bpy.data.collections.get("SimCrowd")
    if coll is not None:
        for obj in list(coll.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
    else:
        coll = bpy.data.collections.new("SimCrowd")
        scene.collection.children.link(coll)

    dens = local_density_scores(agents, radius_m=2.2)
    tiers = {"free": [], "slow": [], "congested": []}
    for a, d in zip(agents, dens):
        spd = a["speed"]
        is_dwell = a.get("activity") == "voluntary_dwell"
        # Tight, physically meaningful thresholds matching real MassMotion bridge crowding:
        if (not is_dwell and spd < 0.72) or d >= 0.48:
            tiers["congested"].append(a)
        elif (not is_dwell and spd < 1.15) or d >= 0.28:
            tiers["slow"].append(a)
        else:
            tiers["free"].append(a)

    proto_mesh = create_pedestrian_mesh()
    proto_verts = [v.co.copy() for v in proto_mesh.vertices]
    proto_polys = [list(p.vertices) for p in proto_mesh.polygons]
    bpy.data.meshes.remove(proto_mesh)

    for tier_name, group in tiers.items():
        if not group:
            continue
        verts, faces = [], []
        v_offset = 0
        for a in group:
            tx, ty, tz = a["x"], a["y"], a["z"]
            for v in proto_verts:
                verts.append((v.x + tx, v.y + ty, v.z + tz))
            for poly in proto_polys:
                faces.append([idx + v_offset for idx in poly])
            v_offset += len(proto_verts)
        mesh = bpy.data.meshes.new(f"Crowd_{tier_name}")
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        for p in mesh.polygons:
            p.use_smooth = True
        mesh.materials.append(mats[tier_name])
        ob = bpy.data.objects.new(f"Crowd_{tier_name}", mesh)
        coll.objects.link(ob)

    return {k: len(v) for k, v in tiers.items()}


def _on_bridge_narrow(x: float, y: float) -> tuple[bool, float]:
    """Return (is_inside_bridge_deck_margin, z_offset) so heat tiles never overhang railings."""
    # Wende deck axis: from (-128.37, -119.56) to (-113.35, -141.02), half-width ~ 2.4 m (keep strictly inside balustrades)
    ax0, ay0, ax1, ay1 = -128.371, -119.555, -113.352, -141.023
    dx, dy = ax1 - ax0, ay1 - ay0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    rx, ry = x - ax0, y - ay0
    s = rx * ux + ry * uy
    perp = abs(-rx * uy + ry * ux)
    if -2.5 <= s <= L + 2.5:
        if perp > 2.45:
            return False, 0.08
        frac = 1.0 - abs((s / L) - 0.5) * 2.0
        return True, 0.45 * max(0.0, frac) + 0.09

    # Wenyuan deck axis: from (79.0, 36.0) to (92.0, 15.0)
    bx0, by0, bx1, by1 = 79.0, 36.0, 92.0, 15.0
    dx, dy = bx1 - bx0, by1 - by0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    rx, ry = x - bx0, y - by0
    s = rx * ux + ry * uy
    perp = abs(-rx * uy + ry * ux)
    if -2.5 <= s <= L + 2.5:
        if perp > 2.35:
            return False, 0.08
        frac = 1.0 - abs((s / L) - 0.5) * 2.0
        return True, 0.80 * max(0.0, frac) + 0.09

    return True, 0.08


def build_heat_overlay(scene, cell_dens: dict[tuple[float, float], float], heat_mats: list, vmax: float = 0.28):
    """Paint 60-second MassMotion cumulative density heat tiles directly onto walkways (clipped inside railings)."""
    coll = bpy.data.collections.get("SimHeat")
    if coll is not None:
        for obj in list(coll.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
    else:
        coll = bpy.data.collections.new("SimHeat")
        scene.collection.children.link(coll)

    bins = defaultdict(list)
    n_bins = len(heat_mats)
    for (cx, cy), val in cell_dens.items():
        if val < 0.04:
            continue
        ok, z = _on_bridge_narrow(cx, cy)
        if not ok:
            continue
        frac = min(0.999, max(0.0, (val - 0.04) / (vmax - 0.04)))
        b = int(frac * n_bins)
        bins[b].append((cx, cy, z))

    half = 0.88  # compact tile strictly within 2 m cell and bridge parapet
    for b, pts in bins.items():
        verts, faces = [], []
        vo = 0
        for cx, cy, z in pts:
            verts.extend([
                (cx - half, cy - half, z),
                (cx + half, cy - half, z),
                (cx + half, cy + half, z),
                (cx - half, cy + half, z),
            ])
            faces.append([vo, vo + 1, vo + 2, vo + 3])
            vo += 4
        mesh = bpy.data.meshes.new(f"HeatBin_{b}")
        mesh.from_pydata(verts, [], faces)
        mesh.update()
        mesh.materials.append(heat_mats[b])
        ob = bpy.data.objects.new(f"HeatBin_{b}", mesh)
        coll.objects.link(ob)


def add_control_barriers(scene, barriers: list[tuple[tuple[float, float, float], tuple[float, float, float]]], mat):
    coll = bpy.data.collections.get("SimBarriers")
    if coll is not None:
        for obj in list(coll.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
    else:
        coll = bpy.data.collections.new("SimBarriers")
        scene.collection.children.link(coll)

    for idx, (p0, p1) in enumerate(barriers):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        length = math.hypot(dx, dy)
        if length < 0.1:
            continue
        mx, my, mz = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1]), 0.5 * (p0[2] + p1[2]) + 1.05
        angle = math.atan2(dy, dx)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(length, 0.75, 2.1), verts=bm.verts)
        mesh = bpy.data.meshes.new(f"Barrier_{idx}")
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(mat)
        ob = bpy.data.objects.new(f"Barrier_{idx}", mesh)
        ob.location = (mx, my, mz)
        ob.rotation_euler = (0.0, 0.0, angle)
        coll.objects.link(ob)


def set_camera(scene, name: str, eye: tuple[float, float, float], target: tuple[float, float, float], lens_mm: float = 52.0):
    cam_obj = bpy.data.objects.get(name)
    if cam_obj is None:
        cam_data = bpy.data.cameras.new(name)
        cam_obj = bpy.data.objects.new(name, cam_data)
        scene.collection.objects.link(cam_obj)
    cam_obj.data.type = "PERSP"
    cam_obj.data.lens = lens_mm
    cam_obj.data.clip_start = 1.0
    cam_obj.data.clip_end = 5000.0
    cam_obj.location = Vector(eye)
    direction = (Vector(target) - Vector(eye)).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj
    bpy.context.view_layer.update()
    return cam_obj


def load_v09_agents(branch: str, time_s: int) -> list[dict]:
    with zipfile.ZipFile(HEATMAP_ZIP) as zf:
        rows = csv.DictReader(io.StringIO(zf.read(f"{branch}/points_5s.csv").decode("utf-8")))
        return [
            dict(
                x=float(r["x_m"]),
                y=float(r["y_m"]),
                z=float(r["z_m"]),
                speed=float(r["speed_m_s"]),
                obj=r["object"],
                activity=r["activity"],
            )
            for r in rows
            if int(round(float(r["time_s"]))) == time_s
        ]


def load_v09_heat(branch: str, t0: int, t1: int) -> dict[tuple[float, float], float]:
    acc = defaultdict(float)
    n_sec = max(1, t1 - t0)
    with zipfile.ZipFile(HEATMAP_ZIP) as zf:
        rows = csv.DictReader(io.StringIO(zf.read(f"{branch}/grid_1s.csv").decode("utf-8")))
        for r in rows:
            t = int(float(r["end_s"]))
            if t0 < t <= t1:
                acc[(float(r["x_center_m"]), float(r["y_center_m"]))] += float(r["mean_people_m2"])
    return {k: v / n_sec for k, v in acc.items()}


def load_csv_gz_agents_and_heat(csv_gz: Path, time_s: int, t0: int, t1: int):
    agents = []
    acc = defaultdict(int)
    n_samples = 0
    seen_t = set()
    with gzip.open(csv_gz, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t = int(round(float(r["time_s"])))
            x, y, z = float(r["x_m"]), float(r["y_m"]), float(r["z_m"])
            if t == time_s:
                agents.append(
                    dict(x=x, y=y, z=z, speed=float(r["speed_m_s"]), obj=r["object"], activity=r.get("activity", ""))
                )
            if t0 <= t <= t1:
                seen_t.add(t)
                gx = math.floor(x / 2.0) * 2.0 + 1.0
                gy = math.floor(y / 2.0) * 2.0 + 1.0
                acc[(gx, gy)] += 1
    n_samples = max(1, len(seen_t))
    # 2m x 2m cell area = 4 m^2
    heat = {k: v / (n_samples * 4.0) for k, v in acc.items()}
    return agents, heat


def render_shots(mode: str = "all"):
    bpy.ops.wm.open_mainfile(filepath=str(FZM_BLEND))
    scene = bpy.context.scene
    configure_cycles_gpu(scene, res_x=1360, res_y=860, samples=48)

    for coll_name in ("14 | Illustrative pedestrians", "04 Portal references"):
        c = bpy.data.collections.get(coll_name)
        if c:
            c.hide_render = True
            c.hide_viewport = True

    mats = {
        "free": make_mat("PedFree", (0.04, 0.14, 0.34, 1.0), roughness=0.45),
        "slow": make_mat("PedSlow", (0.94, 0.56, 0.04, 1.0), roughness=0.40, emission=0.08),
        "congested": make_mat("PedCongested", (0.80, 0.03, 0.14, 1.0), roughness=0.38, emission=0.14),
        "barrier": make_mat("GateBarrier", (0.86, 0.06, 0.18, 1.0), roughness=0.35, emission=0.15),
    }
    # Nature 2025 sequential density ramp (pale peach -> warm coral -> vivid crimson -> deep maroon)
    heat_stops = [
        (0.98, 0.84, 0.68, 1.0, 0.42),
        (0.96, 0.62, 0.36, 1.0, 0.58),
        (0.90, 0.32, 0.18, 1.0, 0.72),
        (0.76, 0.08, 0.14, 1.0, 0.84),
        (0.50, 0.02, 0.09, 1.0, 0.90),
    ]
    heat_mats = [
        make_mat(f"HeatMat_{i}", rgba[:4], roughness=0.75, emission=0.04 * i, alpha=rgba[4])
        for i, rgba in enumerate(heat_stops)
    ]

    # UNOBSTRUCTED cameras positioned OVER THE OPEN QINHUAI RIVER!
    # 1. Wende Bridge + Dacheng Hall Plaza: camera over open river East-Southeast looking WNW
    cam_wende = dict(eye=(-42.0, -148.0, 62.0), target=(-120.0, -108.0, 0.5), lens_mm=46.0)
    # 2. Wenyuan Bridge: camera over open river West-Southwest looking ENE
    cam_wenyuan = dict(eye=(16.0, -18.0, 58.0), target=(85.0, 26.0, 0.8), lens_mm=48.0)

    # Physical gate barriers (subtle 3D crimson ribbon across blocked direction)
    # Wende south mouth ~ (-113.4, -141.0), bridge width ~ 6m perpendicular to NW-SE axis
    barrier_wende_s = [((-117.0, -143.5, 0.0), (-110.2, -138.8, 0.0))]
    # Wende north mouth ~ (-128.4, -119.6)
    barrier_wende_n = [((-131.8, -122.0, 0.0), (-125.0, -117.2, 0.0))]
    # Wenyuan south approach ~ (92.0, 14.5)
    barrier_wenyuan_s = [((88.5, 12.0, 0.0), (95.5, 16.5, 0.0))]

    if mode in ("v09", "all"):
        v09_jobs = [
            ("shot_v09_w0_u0_t580", "w0_u0", 580, (550, 610), cam_wende, []),
            ("shot_v09_w5_u0_t580", "w5_u0", 580, (550, 610), cam_wende, []),
            ("shot_v09_w5_u4_wende_t580", "w5_u4", 580, (550, 610), cam_wende, barrier_wende_s),
            ("shot_v09_w5_u0_wenyuan_t740", "w5_u0", 740, (711, 771), cam_wenyuan, []),
            ("shot_v09_w5_u4_wenyuan_t740", "w5_u4", 740, (711, 771), cam_wenyuan, []),
        ]
        for shot_name, branch, t_s, (ht0, ht1), cam, barriers in v09_jobs:
            agents = load_v09_agents(branch, t_s)
            heat = load_v09_heat(branch, ht0, ht1)
            counts = build_crowd_collection(scene, agents, mats)
            build_heat_overlay(scene, heat, heat_mats, vmax=0.26)
            add_control_barriers(scene, barriers, mats["barrier"])
            set_camera(scene, "Sec52Cam", **cam)
            out_png = OUT_DIR / f"{shot_name}.png"
            scene.render.filepath = str(out_png)
            bpy.ops.render.render(write_still=True)
            print(f"Rendered {out_png.name}: total={len(agents)}, tiers={counts}, heat_cells={len(heat)}")

    if mode in ("v23", "all"):
        v23_dir = OUT_DIR / "v23_traj"
        # Peak Wende Bridge exceedance window in v23 long dwell (220.7 s): 560-620 s (t = 590 s)
        # Under u2 (Wende N + Wenyuan S), plaza exits route via Wenyuan -> Wende stays at 74/60s (E=0.57 s/ped).
        # Under u4 (Wende S only), plaza exits pile onto Wende -> Wende surges to 86/60s (E=8.16 s/ped)!
        t_peak = 590
        for aid, cam, barriers in (
            ("u2", cam_wende, barrier_wende_n),
            ("u4", cam_wende, barrier_wende_s),
        ):
            gz = v23_dir / f"v23_w5_{aid}_5s.csv.gz"
            if not gz.exists():
                continue
            agents, heat = load_csv_gz_agents_and_heat(gz, t_peak, 560, 620)
            counts = build_crowd_collection(scene, agents, mats)
            build_heat_overlay(scene, heat, heat_mats, vmax=0.34)
            add_control_barriers(scene, barriers, mats["barrier"])
            set_camera(scene, "Sec52Cam", **cam)
            out_png = OUT_DIR / f"shot_v23_w5_{aid}_wende.png"
            scene.render.filepath = str(out_png)
            bpy.ops.render.render(write_still=True)
            print(f"Rendered {out_png.name} (t={t_peak}s): total={len(agents)}, tiers={counts}")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else ["all"]
    render_shots(argv[0])
