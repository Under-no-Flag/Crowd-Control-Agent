"""Generate Main-Text Figure 5-1: Four Open Urban Scenes (Satellite + 3D Oblique + Timelines).

Follows the exact Nature 2025 house spec (`Helvetica Neue`, `stixsans`, pure `#000000`
hairlines, `PALETTE_NATURE_2025`) with mathematically exact 3D-to-2D camera projection
onto tilted Blender 3D architectural renders.

Outputs:
  - ./fig5_1_four_scenes.{png,pdf,svg}
  - ../2026-12-20_ch5_sec52/fig5_1_benchmark_scenes.{png,pdf,svg} (backward-compatible sync)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Polygon as MplPolygon, Rectangle
import numpy as np
from shapely import union_all
from shapely.geometry import Polygon as ShPolygon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ASSETS = HERE / "assets"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

from experiment_style import FONT, NATURE_2025, apply_style, figure_size  # noqa: E402
from scene_plot_helpers import (  # noqa: E402
    CART,
    add_frame_border,
    draw_3d_gate_bar,
    draw_3d_route,
    draw_3d_sensor,
    draw_3d_shapely,
    draw_callout,
    draw_halo_label,
    draw_oblique_north,
    draw_sat_scale_north,
    load_oblique,
    load_satellite,
    save_bundle,
    show_oblique_base,
    show_satellite_base,
)


def _node_pts(geom: dict, names: list[str], z_lift: float = 0.25) -> np.ndarray:
    nodes = geom["nodes"]
    return np.array([[nodes[n][0], nodes[n][1], nodes[n][2] + z_lift] for n in names], dtype=float)


def _mesh_union_2d(mesh_json_path: Path, filter_ids=None):
    data = json.loads(mesh_json_path.read_text())
    polys = []
    for p in data["pieces"]:
        if filter_ids is not None and p["id"] not in filter_ids:
            continue
        vs = np.asarray(p["vertices"])
        for f in p["faces"]:
            pts = vs[f, :2]
            if len(pts) >= 3:
                poly = ShPolygon(pts)
                if not poly.is_valid:
                    poly = poly.buffer(0)
                if not poly.is_empty and poly.area > 0.05:
                    polys.append(poly)
    return union_all(polys) if polys else None


def _draw_sat_domain_box(ax, geom_2d, *, color=None, lw=1.05):
    col = color or CART["domain_box"]
    if geom_2d is None:
        return
    hull = geom_2d.convex_hull if hasattr(geom_2d, "convex_hull") else geom_2d
    coords = np.asarray(hull.exterior.coords)
    ax.plot(coords[:, 0], coords[:, 1], color="#000000", lw=lw + 0.9, ls=(0, (3.2, 2.0)), zorder=8, alpha=0.65)
    ax.plot(coords[:, 0], coords[:, 1], color=col, lw=lw, ls=(0, (3.2, 2.0)), zorder=9)


def _draw_fzm_panel(ax_sat, ax_3d):
    geom = json.loads((ROOT / "models/fuzimiao/geometry_walkable_v3.json").read_text())
    sat_rgb, sat_meta = load_satellite("fzm")
    ob_rgb, ob_cam, proj = load_oblique("fzm")

    # Left: Satellite context (uniform #ffffff normal labels)
    show_satellite_base(ax_sat, sat_rgb, sat_meta, extent_override=(-234, -184, 210, 135))
    add_frame_border(ax_sat)
    core_nodes = ["west_outer", "north_weststreet_mid", "east_gate", "pingjiang_n_abutment",
                  "pingjiang_s_abutment", "dashiba_e_junction", "wende_s_junction", "west_outer"]
    dom_xy = np.array([geom["nodes"][n][:2] for n in core_nodes])
    ax_sat.plot(dom_xy[:, 0], dom_xy[:, 1], color="#000000", lw=1.6, ls=(0, (3.0, 2.0)), zorder=8, alpha=0.62)
    ax_sat.plot(dom_xy[:, 0], dom_xy[:, 1], color=CART["domain_box"], lw=0.95, ls=(0, (3.0, 2.0)), zorder=9)
    for n, lbl, text_xy in [
        ("wende_top", "Wende Br.", (-42, -108)),
        ("wenyuan_top", "Wenyuan Br.", (45, 8)),
    ]:
        xy = geom["nodes"][n][:2]
        ax_sat.scatter(xy[0], xy[1], s=11, fc=CART["domain_box"], ec="#111111", lw=0.55, zorder=11)
        ax_sat.plot([xy[0], text_xy[0]], [xy[1], text_xy[1]], color="#ffffff", lw=0.55, alpha=0.85, zorder=10)
        draw_halo_label(ax_sat, text_xy[0], text_xy[1], lbl, color="#ffffff", fontsize=4.7, stroke=1.35, stroke_color="#111111", zorder=12)
    draw_halo_label(ax_sat, -125, -12, "Dacheng\nPlaza", color="#ffffff", fontsize=4.7, stroke=1.35, stroke_color="#111111", zorder=12)
    draw_halo_label(ax_sat, 48, -70, "Qinhuai R.", color="#ffffff", fontsize=4.7, stroke=1.35, stroke_color="#111111", zorder=12)
    draw_sat_scale_north(ax_sat, 100, color="white", corner="br", fontsize=4.8)

    # Right: 3D oblique tilted view (uniform #000000 normal labels, sleek arrows)
    show_oblique_base(ax_3d, ob_rgb, ob_cam, lift=0.20, desat=0.10, crop=(80, 1720, 45, 1275))
    add_frame_border(ax_3d)

    plaza_poly = ShPolygon(geom["public_surfaces"][0]["polygon"])
    draw_3d_shapely(
        ax_3d, plaza_poly, proj, 0.18,
        facecolor=CART["blind_fill"], edgecolor=CART["blind_edge"], lw=0.80, ls=(0, (2.6, 1.6)), zorder=4
    )

    wende_loop = _node_pts(geom, ["west_outer", "west_gate", "wende_n_junction", "wende_n_abutment", "wende_top", "wende_s_abutment", "wende_s_junction"])
    draw_3d_route(ax_3d, wende_loop, proj, color=CART["route_main"], lw=1.05, arrow_fracs=(0.74,), bidirectional=True, rev_frac=0.42, head_scale=5.2)
    core_north = _node_pts(geom, ["wende_n_junction", "gongyuan_w_junction", "gongyuan_mid", "wenyuan_n_junction", "wenyuan_top", "dashiba_e_junction", "dashiba_mid", "wende_s_junction"])
    draw_3d_route(ax_3d, core_north, proj, color=CART["route_main"], lw=1.05, arrow_fracs=(0.25, 0.56), head_scale=5.0)
    north_in = _node_pts(geom, ["north_gate", "north_bend", "north_weststreet_mid", "gongyuan_w_junction"])
    draw_3d_route(ax_3d, north_in, proj, color=CART["route_main"], lw=0.95, arrow_fracs=(0.55,), head_scale=5.0)

    bypass = _node_pts(geom, ["wenyuan_n_junction", "east_gate", "east_junction", "pingjiang_n_abutment", "pingjiang_s_abutment", "south_east_junction", "dashiba_e_junction"])
    draw_3d_route(ax_3d, bypass, proj, color=CART["route_detour"], lw=1.00, ls=(0, (3.2, 2.0)), arrow_fracs=(0.50,), head_scale=5.0)

    wg = geom["nodes"]["west_gate"]
    draw_3d_gate_bar(ax_3d, [wg[0] - 5, wg[1] + 9, 0.3], [wg[0] + 5, wg[1] - 9, 0.3], proj, lw=1.65)

    for n in ("west_outer", "north_bend", "east_outer", "wende_n_abutment"):
        draw_3d_sensor(ax_3d, _node_pts(geom, [n], z_lift=0.4)[0], proj, kind="public", size=11.5)

    # Zero-collision monochrome callouts (exact pixel coordinates inside crop 80..1720, 45..1275)
    draw_callout(ax_3d, (520, 650), (315, 355), "Blind zone\n(Dacheng Plaza)", fontsize=4.9)
    draw_callout(ax_3d, proj(wg), (215, 620), "West gate\n(meter)", fontsize=4.9)
    draw_callout(ax_3d, proj(geom["nodes"]["wende_top"]), (300, 1135), "Wende Br.\n(6.2 m)", fontsize=4.9)
    draw_callout(ax_3d, proj(geom["nodes"]["wenyuan_top"]), (1060, 1075), "Wenyuan Br.\n(5.6 m)", fontsize=4.9)
    draw_callout(ax_3d, (1415, 585), (1530, 885), "Pingjiang Br.\nbypass", fontsize=4.9)
    draw_oblique_north(ax_3d, proj, corner_frac=(0.915, 0.875), arrow_len_frac=0.062, fontsize=4.8)


def _draw_itw_panel(ax_sat, ax_3d):
    geom = json.loads((ROOT / "models/itaewon/geometry_walkable_v3.json").read_text())
    lay = json.loads((ASSETS / "itw_control_layout.json").read_text())
    sat_rgb, sat_meta = load_satellite("itw")
    ob_rgb, ob_cam, proj = load_oblique("itw")

    # Left: Satellite context (expanded vertical extent to match paired 3D height)
    show_satellite_base(ax_sat, sat_rgb, sat_meta, extent_override=(-106, -84, 148, 122))
    add_frame_border(ax_sat)
    dom_xy = np.array([[-88, -16], [134, -16], [134, 54], [-88, 54], [-88, -16]])
    ax_sat.plot(dom_xy[:, 0], dom_xy[:, 1], color="#000000", lw=1.6, ls=(0, (3.0, 2.0)), zorder=8, alpha=0.62)
    ax_sat.plot(dom_xy[:, 0], dom_xy[:, 1], color=CART["domain_box"], lw=0.95, ls=(0, (3.0, 2.0)), zorder=9)
    draw_halo_label(ax_sat, 52, 19, "Hamilton\nHotel", color="#ffffff", fontsize=4.7, stroke=1.35, stroke_color="#111111", zorder=12)
    draw_halo_label(ax_sat, -24, 19, "Alley", color="#ffffff", fontsize=4.7, stroke=1.35, stroke_color="#111111", zorder=12)
    draw_halo_label(ax_sat, 12, -42, "Itaewon Rd. / Exit 1", color="#ffffff", fontsize=4.7, stroke=1.35, stroke_color="#111111", zorder=12)
    draw_halo_label(ax_sat, 18, 80, "World Food St.", color="#ffffff", fontsize=4.7, stroke=1.35, stroke_color="#111111", zorder=12)
    draw_sat_scale_north(ax_sat, 50, color="white", corner="br", fontsize=4.8)

    # Right: 3D oblique tilted view
    show_oblique_base(ax_3d, ob_rgb, ob_cam, lift=0.20, desat=0.10, crop=(20, 1795, 70, 1340))
    add_frame_border(ax_3d)

    blind_poly = ShPolygon([(-62, 39.5), (92, 43.0), (92, 50.0), (-62, 46.5)])
    draw_3d_shapely(
        ax_3d, blind_poly, proj, 6.55,
        facecolor=CART["blind_fill"], edgecolor=CART["blind_edge"], lw=0.80, ls=(0, (2.6, 1.6)), zorder=4
    )

    for ep in lay.get("extra_pieces", []):
        if ep["id"] == "floor_BORROWED_LANE":
            vs = np.asarray(ep["geometry"]["vertices"])
            for f in ep["geometry"]["faces"]:
                pts = proj(vs[f] + np.array([0, 0, 0.22]))
                ax_3d.add_patch(
                    MplPolygon(pts, closed=True, fc=CART["reserve_fill"], ec=CART["reserve_edge"], lw=0.70, ls="--", alpha=0.82, zorder=5)
                )

    main_slope = _node_pts(geom, ["S_STATION", "S_CORE", "ALLEY_SOUTH", "ALLEY_NORTH", "N_CORE"])
    draw_3d_route(ax_3d, main_slope, proj, color=CART["route_main"], lw=1.05, arrow_fracs=(0.74,), bidirectional=True, rev_frac=0.44, head_scale=5.2)
    south_lat = _node_pts(geom, ["S_WEST", "S_WEST_ALLEY", "S_CORE", "S_STATION", "S_EAST_ALLEY", "S_EAST"])
    draw_3d_route(ax_3d, south_lat, proj, color=CART["route_main"], lw=0.95, arrow_fracs=(0.16, 0.86), head_scale=5.0)

    west_bp = _node_pts(geom, ["S_CORE", "S_WEST_ALLEY", "N_WEST_ALLEY", "N_WEST_HOLD", "N_CORE"])
    east_bp = _node_pts(geom, ["S_STATION", "S_EAST_ALLEY", "N_EAST_ALLEY", "N_CORE"])
    draw_3d_route(ax_3d, west_bp, proj, color=CART["route_detour"], lw=1.00, ls=(0, (3.2, 2.0)), arrow_fracs=(0.48,), head_scale=5.0)
    draw_3d_route(ax_3d, east_bp, proj, color=CART["route_detour"], lw=1.00, ls=(0, (3.2, 2.0)), arrow_fracs=(0.48,), head_scale=5.0)

    draw_3d_gate_bar(ax_3d, [-4.0, -2.5, 0.3], [4.5, -2.5, 0.3], proj, lw=1.65)
    draw_3d_gate_bar(ax_3d, [16.5, -10.0, 0.3], [27.0, -10.0, 0.3], proj, lw=1.65)

    for pt in ([0.3, -4.5, 0.4], [-22.0, -10.2, 0.4]):
        draw_3d_sensor(ax_3d, pt, proj, kind="public", size=11.5)

    # Zero-collision monochrome callouts (exact pixel coordinates inside crop 20..1795, 70..1340)
    draw_callout(ax_3d, (680, 392), (575, 165), "Blind zone (World Food St.)", fontsize=4.9)
    draw_callout(ax_3d, (742, 668), (1050, 560), "Main slope\n(9.0°, 3.2 m)", fontsize=4.9)
    draw_callout(ax_3d, (365, 835), (315, 1210), "West bypass\n(+69.5 m)", fontsize=4.9)
    draw_callout(ax_3d, (940, 845), (990, 1190), "Exit 1 meter &\n3.5 m temp. lane", fontsize=4.9)
    draw_callout(ax_3d, (1445, 500), (1495, 965), "East bypass\n(+143.9 m)", fontsize=4.9)
    draw_oblique_north(ax_3d, proj, corner_frac=(0.915, 0.875), arrow_len_frac=0.062, fontsize=4.8)


def _draw_lkf_panel(ax_sat, ax_3d):
    geom = json.loads((ROOT / "models/lkf/geometry_walkable_v3.json").read_text())
    lay = json.loads((ASSETS / "lkf_control_layout.json").read_text())
    sat_rgb, sat_meta = load_satellite("lkf")
    ob_rgb, ob_cam, proj = load_oblique("lkf")

    # Left: Aerial orthophoto context (uniform #ffffff normal labels)
    show_satellite_base(ax_sat, sat_rgb, sat_meta, extent_override=(-75, -88, 178, 138))
    add_frame_border(ax_sat)
    dom_nodes = ["queen_nw", "queen_east", "wyndham_onlan", "wyndham_low_turn", "diag_wyndham",
                 "diag_curve", "wingwah_end", "woon_end", "stanley_west", "queen_nw"]
    dom_xy = np.array([geom["nodes"][n][:2] for n in dom_nodes])
    ax_sat.plot(dom_xy[:, 0], dom_xy[:, 1], color="#000000", lw=1.6, ls=(0, (3.0, 2.0)), zorder=8, alpha=0.62)
    ax_sat.plot(dom_xy[:, 0], dom_xy[:, 1], color=CART["domain_box"], lw=0.95, ls=(0, (3.0, 2.0)), zorder=9)
    draw_halo_label(ax_sat, 130, 96, "Queen's Rd C", color="#ffffff", fontsize=4.7, rotation=-43, stroke=1.35, stroke_color="#111111", zorder=12)
    draw_halo_label(ax_sat, -14, 18, "D'Aguilar\nSt.", color="#ffffff", fontsize=4.7, stroke=1.35, stroke_color="#111111", zorder=12)
    draw_halo_label(ax_sat, 18, -20, "LKF", color="#ffffff", fontsize=4.7, stroke=1.35, stroke_color="#111111", zorder=12)
    draw_halo_label(ax_sat, 96, -34, "Wyndham St.", color="#ffffff", fontsize=4.7, rotation=52, stroke=1.35, stroke_color="#111111", zorder=12)
    draw_sat_scale_north(ax_sat, 50, color="white", corner="br", fontsize=4.8)

    # Right: 3D oblique uphill corridor view
    show_oblique_base(ax_3d, ob_rgb, ob_cam, lift=0.20, desat=0.10, crop=(80, 1790, 40, 1325))
    add_frame_border(ax_3d)

    blind_poly = ShPolygon([(-38, -42), (16, -8), (15, 20), (-15, 28), (-58, -10)])
    nodes_list = list(geom["nodes"].values())

    def z_interp(x, y):
        ds = sorted(((np.hypot(x - c[0], y - c[1]), c[2]) for c in nodes_list))[:3]
        ws = [1.0 / (d + 2.0) for d, _ in ds]
        return sum(w * z for w, (_, z) in zip(ws, ds)) / sum(ws) + 0.25

    draw_3d_shapely(
        ax_3d, blind_poly, proj, z_interp,
        facecolor=CART["blind_fill"], edgecolor=CART["blind_edge"], lw=0.80, ls=(0, (2.6, 1.6)), zorder=4
    )

    res_q = lay.get("queues", {}).get("lkf_reserve")
    if res_q and "clip" in res_q:
        from shapely.geometry import shape as sh_shape
        draw_3d_shapely(
            ax_3d, sh_shape(res_q["clip"]), proj, z_interp,
            facecolor=CART["reserve_fill"], edgecolor=CART["reserve_edge"], lw=0.75, ls="--", zorder=5
        )

    uphill = _node_pts(geom, ["queen_east", "queen_wyndham", "queen_diag", "stanley_diag", "wellington_diag", "diag_woon", "diag_lkf_lower", "lkf_turn", "diag_lkf_upper"])
    draw_3d_route(ax_3d, uphill, proj, color=CART["route_main"], lw=1.05, arrow_fracs=(0.30, 0.72), head_scale=5.2)
    well_in = _node_pts(geom, ["wellington_west", "wellington_diag"])
    draw_3d_route(ax_3d, well_in, proj, color=CART["route_main"], lw=0.95, arrow_fracs=(0.55,), head_scale=5.0)

    downhill = _node_pts(geom, ["diag_lkf_upper", "diag_wyndham", "wyndham_low_turn", "wellington_wyndham", "wyndham_onlan", "queen_wyndham", "queen_east"])
    draw_3d_route(ax_3d, downhill, proj, color=CART["route_detour"], lw=1.00, ls=(0, (3.2, 2.0)), arrow_fracs=(0.36, 0.70), head_scale=5.0)

    draw_3d_gate_bar(ax_3d, [13.5, 67.5, 2.2], [22.0, 58.0, 2.2], proj, lw=1.65)
    draw_3d_gate_bar(ax_3d, [41.0, 72.5, 1.4], [52.0, 62.5, 1.4], proj, lw=1.65)

    for n in ("queen_east", "queen_wyndham", "wellington_west"):
        draw_3d_sensor(ax_3d, _node_pts(geom, [n], z_lift=0.5)[0], proj, kind="public", size=11.5)

    # Zero-collision monochrome callouts moved into open left/right margins
    draw_callout(ax_3d, (692, 630), (340, 585), "Wyndham St.\none-way return", fontsize=4.9)
    draw_callout(ax_3d, (1235, 315), (1500, 430), "D'Aguilar uphill\n(1:8.9 slope)", fontsize=4.9)
    draw_callout(ax_3d, (1135, 515), (1505, 675), "Blind zone\n(LKF bend)", fontsize=4.9)
    draw_callout(ax_3d, (995, 965), (1430, 1150), "Wave gates &\n96 m² reserve", fontsize=4.9)
    draw_oblique_north(ax_3d, proj, corner_frac=(0.915, 0.875), arrow_len_frac=0.062, fontsize=4.8)


def _draw_bund_panel(ax_sat, ax_3d):
    sat_rgb, sat_meta = load_satellite("bund")
    ob_rgb, ob_cam, proj = load_oblique("bund")

    # Left: Mapbox zoom-19 satellite mosaic (uniform #ffffff normal labels)
    show_satellite_base(ax_sat, sat_rgb, sat_meta, extent_override=(-305, -482, 305, 118))
    add_frame_border(ax_sat)
    dom_xy = np.array([[-175, 105], [155, 105], [175, -455], [40, -455], [-25, -45], [-175, -45], [-175, 105]])
    ax_sat.plot(dom_xy[:, 0], dom_xy[:, 1], color="#000000", lw=1.6, ls=(0, (3.0, 2.0)), zorder=8, alpha=0.62)
    ax_sat.plot(dom_xy[:, 0], dom_xy[:, 1], color=CART["domain_box"], lw=0.95, ls=(0, (3.0, 2.0)), zorder=9)
    draw_halo_label(ax_sat, -92, 48, "Peace\nHotel", color="#ffffff", fontsize=4.7, stroke=1.35, stroke_color="#111111", zorder=12)
    draw_halo_label(ax_sat, -102, -88, "Nanjing E. Rd", color="#ffffff", fontsize=4.7, rotation=-10, stroke=1.35, stroke_color="#111111", zorder=12)
    draw_halo_label(ax_sat, 106, -205, "Upper deck\n(F–K)", color="#ffffff", fontsize=4.7, stroke=1.35, stroke_color="#111111", zorder=12)
    draw_halo_label(ax_sat, 232, -155, "Huangpu R.", color="#ffffff", fontsize=4.7, rotation=82, stroke=1.35, stroke_color="#111111", zorder=12)
    draw_sat_scale_north(ax_sat, 100, color="white", corner="br", fontsize=4.8)

    # Right: 3D oblique Bund architectural render
    show_oblique_base(ax_3d, ob_rgb, ob_cam, lift=0.20, desat=0.10, crop=(20, 1790, 20, 1345))
    add_frame_border(ax_3d)

    fk_poly = ShPolygon([
        (55, 78), (82, 78), (74, -65), (82, -210), (105, -280),
        (160, -450), (132, -455), (72, -260), (54, -205), (48, -65), (55, 78)
    ])
    draw_3d_shapely(
        ax_3d, fk_poly, proj, 3.25,
        facecolor=CART["blind_fill"], edgecolor=CART["blind_edge"], lw=0.80, ls=(0, (2.6, 1.6)), zorder=4
    )

    cross_main = np.array([[-145, -18, -0.8], [-15, -3, -0.8], [32, -2, 0.3], [46, -34, 1.8], [62, -34, 3.3]])
    draw_3d_route(ax_3d, cross_main, proj, color=CART["route_main"], lw=1.05, arrow_fracs=(0.46,), bidirectional=True, rev_frac=0.22, head_scale=5.2)
    ramp7_route = np.array([[36, -65, 0.3], [49, -125, 0.6], [54, -165, 1.8], [60, -208, 3.3], [74, -208, 3.3]])
    draw_3d_route(ax_3d, ramp7_route, proj, color=CART["route_main"], lw=1.00, arrow_fracs=(0.52,), head_scale=5.0)

    divert_s = np.array([[34, -15, 0.3], [42, -120, 0.3], [52, -250, 0.3], [112, -415, 1.2], [126, -432, 2.2], [140, -432, 3.3]])
    draw_3d_route(ax_3d, divert_s, proj, color=CART["route_detour"], lw=1.00, ls=(0, (3.2, 2.0)), arrow_fracs=(0.38, 0.76), head_scale=5.0)
    divert_n = np.array([[64, 55, 3.3], [52, 79, 1.8], [38, 79, 0.3], [32, 10, 0.3]])
    draw_3d_route(ax_3d, divert_n, proj, color=CART["route_detour"], lw=0.95, ls=(0, (3.2, 2.0)), arrow_fracs=(0.52,), head_scale=5.0)

    draw_3d_gate_bar(ax_3d, [-6, 12, -0.8], [-6, -18, -0.8], proj, lw=1.65)
    draw_3d_gate_bar(ax_3d, [10, 12, -0.8], [10, -18, -0.8], proj, lw=1.65)

    for pt in ([-2, 1, -0.7], [-2, -10, -0.7], [31, 0, 0.4], [45, -24, 0.4]):
        draw_3d_sensor(ax_3d, pt, proj, kind="public", size=11.5)

    # Zero-collision monochrome callouts in open upper-left blocks and lower river water
    draw_callout(ax_3d, (1390, 650), (990, 255), "Zhongshan/Nanjing\nsignal crossing", fontsize=4.9)
    draw_callout(ax_3d, (895, 780), (650, 485), "Stairs 4–8 &\nRamp 7", fontsize=4.9)
    draw_callout(ax_3d, (120, 942), (265, 655), "Golden Bull\n& Stair 9", fontsize=4.9)
    draw_callout(ax_3d, (830, 888), (985, 1145), "Blind zone: upper deck F–K (+3.1 m)", fontsize=4.9)
    draw_oblique_north(ax_3d, proj, corner_frac=(0.915, 0.875), arrow_len_frac=0.062, fontsize=4.8)


def _draw_timeline_panel(ax):
    rows = [
        ("Shanghai Bund (10 s)", 180, 600, 900),
        ("Lan Kwai Fong (5 s)", 180, 540, 600),
        ("Seoul Itaewon (2 s)", 180, 360, 540),
        ("Nanjing Fuzimiao (15 s)", 300, 990, 1510),
    ]
    bar_h = 0.52
    c_pre = "#d6e4f0"
    c_ctrl = "#cde6dc"
    c_rec = "#eef1f3"
    c_edge = "#b8c0c4"
    for idx, (label, t0, ctrl, rec) in enumerate(rows):
        total = t0 + ctrl + rec
        ax.barh(idx, t0, left=0, height=bar_h, color=c_pre, edgecolor="none", zorder=2)
        ax.barh(idx, ctrl, left=t0, height=bar_h, color=c_ctrl, edgecolor="none", zorder=2)
        ax.barh(idx, rec, left=t0 + ctrl, height=bar_h, color=c_rec, edgecolor="none", zorder=2)
        ax.add_patch(Rectangle((0, idx - bar_h / 2), total, bar_h, fc="none", ec=c_edge, lw=0.45, zorder=3))
        ax.plot([t0, t0], [idx - bar_h * 0.64, idx + bar_h * 0.64], color=NATURE_2025["crimson"], lw=1.25, zorder=5)
        # 100% pure black normal-weight text inside and beside all bars
        ax.text(t0 * 0.5, idx, f"{t0}", ha="center", va="center", fontsize=5.3, color="#000000", fontweight="normal", zorder=6)
        ax.text(t0 + ctrl * 0.5, idx, f"Control {ctrl} s", ha="center", va="center", fontsize=5.4, color="#000000", fontweight="normal", zorder=6)
        ax.text(t0 + ctrl + rec * 0.5, idx, f"Recovery {rec} s", ha="center", va="center", fontsize=5.3, color="#000000", fontweight="normal", zorder=6)
        ax.text(total + 32, idx, f"{total:,} s", ha="left", va="center", fontsize=5.3, color="#000000", fontweight="normal", zorder=6)

    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], fontsize=6.0, color="#000000")
    ax.set_xlim(0, 3120)
    ax.set_ylim(-0.62, 3.62)
    ax.set_xlabel("Simulation time (s)", fontsize=6.5, labelpad=2, color="#000000")
    ax.tick_params(axis="x", labelsize=6.0, colors="#000000")
    ax.tick_params(axis="y", length=0, pad=4, colors="#000000")
    ax.spines["left"].set_visible(False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    tl_handles = [
        Patch(fc=c_pre, ec="none", label="Pre-decision obs. $[0, t_0]$"),
        Line2D([], [], color=NATURE_2025["crimson"], lw=1.25, label="Decision $t_0$"),
        Patch(fc=c_ctrl, ec="none", label="Active control"),
        Patch(fc=c_rec, ec=c_edge, lw=0.45, label="Post-control recovery"),
    ]
    ax.legend(
        handles=tl_handles,
        loc="lower right",
        bbox_to_anchor=(1.0, 0.02),
        ncol=2,
        fontsize=5.4,
        handlelength=1.1,
        handletextpad=0.35,
        columnspacing=0.9,
        labelspacing=0.25,
        frameon=False,
    )


def main():
    apply_style()
    fig = plt.figure(figsize=figure_size("full", height_mm=164))

    # Outer layout: 2 rows of 2 scenes + clean timeline e + bottom legend with generous clearance
    outer = GridSpec(
        3,
        2,
        figure=fig,
        height_ratios=[1.0, 1.0, 0.56],
        left=0.015,
        right=0.988,
        top=0.962,
        bottom=0.095,
        hspace=0.25,
        wspace=0.048,
    )

    scene_specs = [
        (0, 0, "a", "Nanjing Fuzimiao–Qinhuai (internal · twin-bridge loop)", _draw_fzm_panel),
        (0, 1, "b", "Seoul Itaewon (internal · steep narrow alley & bypasses)", _draw_itw_panel),
        (1, 0, "c", "Hong Kong Lan Kwai Fong (external · sloped one-way ring)", _draw_lkf_panel),
        (1, 1, "d", "Shanghai Bund (external · multi-level promenade & stairs)", _draw_bund_panel),
    ]

    for r, c, letter, title, drawer in scene_specs:
        sub = outer[r, c].subgridspec(1, 2, width_ratios=[0.46, 0.54], wspace=0.025)
        ax_sat = fig.add_subplot(sub[0, 0])
        ax_3d = fig.add_subplot(sub[0, 1])
        drawer(ax_sat, ax_3d)
        pos_l = ax_sat.get_position()
        pos_r = ax_3d.get_position()
        y_hdr = max(pos_l.y1, pos_r.y1) + 0.007
        fig.text(pos_l.x0, y_hdr, letter, fontsize=FONT["panel_letter"], fontweight="bold", ha="left", va="bottom", color="#000000")
        fig.text(pos_l.x0 + 0.018, y_hdr + 0.001, title, fontsize=6.6, fontweight="normal", ha="left", va="bottom", color="#000000")

    ax_tl = fig.add_subplot(outer[2, :])
    p = ax_tl.get_position()
    ax_tl.set_position([p.x0 + 0.145, p.y0 + 0.004, p.width - 0.165, p.height * 0.88])
    _draw_timeline_panel(ax_tl)
    pt = ax_tl.get_position()
    fig.text(0.015, pt.y1 + 0.008, "e", fontsize=FONT["panel_letter"], fontweight="bold", ha="left", va="bottom", color="#000000")
    fig.text(0.033, pt.y1 + 0.009, "Observation, active-control, and post-control recovery timelines", fontsize=6.6, ha="left", va="bottom", color="#000000")

    handles = [
        Line2D([], [], color=CART["domain_box"], lw=1.25, ls=(0, (3.0, 2.0)), label="Simulation domain"),
        Line2D([], [], color=CART["route_main"], lw=1.45, label="Primary crowd route"),
        Line2D([], [], color=CART["route_detour"], lw=1.35, ls=(0, (3.2, 2.0)), label="Control detour / bypass"),
        Patch(fc=CART["blind_fill"], ec=CART["blind_edge"], lw=0.75, ls=(0, (2.6, 1.6)), label="Visual blind zone"),
        Line2D([], [], marker="D", ls="none", ms=4.2, mfc="white", mec=CART["sensor_pub"], mew=0.9, label="Public camera"),
        Line2D([], [], color=CART["gate_bar"], lw=2.2, label="Metering / signal gate"),
        Patch(fc=CART["reserve_fill"], ec=CART["reserve_edge"], lw=0.75, ls="--", label="Temp. lane / reserve"),
    ]
    fig.legend(
        handles=handles,
        loc="lower center",
        bbox_to_anchor=(0.50, 0.006),
        ncol=7,
        fontsize=5.5,
        handlelength=1.4,
        handletextpad=0.35,
        columnspacing=0.92,
        frameon=False,
    )

    save_bundle(fig, HERE / "fig5_1_four_scenes")
    # Sync backward-compatible path referenced by existing Sec 5.1.1 / Sec 5.2 scripts
    for ext in ("png", "pdf", "svg"):
        src = (HERE / "fig5_1_four_scenes").with_suffix(f".{ext}")
        dst = (ROOT / "Writing/figures/2026-12-20_ch5_sec52/fig5_1_benchmark_scenes").with_suffix(f".{ext}")
        dst.write_bytes(src.read_bytes())


if __name__ == "__main__":
    main()
