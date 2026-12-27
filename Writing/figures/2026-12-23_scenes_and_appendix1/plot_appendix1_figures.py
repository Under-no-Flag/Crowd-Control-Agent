"""Generate all 12 symmetric Appendix 1 figures (4 scenes x 3 plates) in Nature 2025 style.

Each scene produces:
  1. `figA1_{idx}_{key}_context_zones.{png,pdf,svg}`:
     Left = North-up Satellite/Aerial context with portals & real street landmarks;
     Right = 3D Oblique architectural render with projected A/B/C risk zones,
             blind zone boundary, spillback lines, and public/verification sensors.
  2. `figA1_{idx}_{key}_routes.{png,pdf,svg}`:
     Multi-panel 3D Oblique pedestrian OD routes, native MassMotion tracks (where available),
     voluntary dwell zones, and control-induced legal detours.
  3. `figA1_{idx}_{key}_measures.{png,pdf,svg}`:
     2x3 small-multiples 3D Oblique spatial diagram of all 6 frozen rigid control measures.

Run all 12:
  python3 plot_appendix1_figures.py
Run subset:
  python3 plot_appendix1_figures.py --scenes fzm itw
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Patch, Polygon as MplPolygon
import numpy as np
from shapely import union_all
from shapely.geometry import LineString, Polygon as ShPolygon, shape as sh_shape

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ASSETS = HERE / "assets"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

from experiment_style import FONT, INK, LINE, NATURE_2025, PALETTE, apply_style, figure_size
from scene_plot_helpers import (
    CART,
    add_frame_border,
    draw_3d_forbidden,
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


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _node_pts(geom: dict, names: list[str], z_lift: float = 0.25) -> np.ndarray:
    nodes = geom["nodes"]
    return np.array([[nodes[n][0], nodes[n][1], nodes[n][2] + z_lift] for n in names], dtype=float)


def _z_interpolator(geom: dict, lift: float = 0.22):
    pts = list(geom["nodes"].values())

    def zf(x, y):
        ds = sorted(((np.hypot(x - c[0], y - c[1]), c[2]) for c in pts))[:3]
        ws = [1.0 / (d + 2.0) for d, _ in ds]
        return sum(w * z for w, (_, z) in zip(ws, ds)) / sum(ws) + lift

    return zf


def _draw_mesh_zones(ax, mesh_data: dict, proj, zone_map_fn, z_lift: float = 0.16):
    """Project compiled 3D walkable triangles/polygons colored by A/B/C risk zone."""
    z_style = {
        "A": (CART["zone_a_fill"], CART["zone_a_edge"]),
        "B": (CART["zone_b_fill"], CART["zone_b_edge"]),
        "C": (CART["zone_c_fill"], CART["zone_c_edge"]),
    }
    for part in mesh_data["pieces"]:
        zone = zone_map_fn(part)
        if zone not in z_style:
            continue
        fc, ec = z_style[zone]
        vs = np.asarray(part["vertices"], dtype=float)
        vs_lifted = vs + np.array([0.0, 0.0, z_lift])
        pts_px = proj(vs_lifted)
        for face in part["faces"]:
            ax.add_patch(
                MplPolygon(pts_px[face], closed=True, facecolor=fc, edgecolor=ec, lw=0.22, zorder=3)
            )


def _offset_seg(p0, p1, shift_m: float):
    """Offset a 3D line segment laterally in XY by `shift_m` meters (for parallel allowed/forbidden lanes)."""
    a, b = np.asarray(p0, dtype=float), np.asarray(p1, dtype=float)
    d = b[:2] - a[:2]
    L = np.hypot(d[0], d[1])
    if L < 1e-6:
        return a, b
    nx, ny = -d[1] / L, d[0] / L
    off = np.array([nx * shift_m, ny * shift_m, 0.0])
    return a + off, b + off


def _add_dual_headers(fig, ax_l, ax_r, title_l: str, title_r: str):
    pl, pr = ax_l.get_position(), ax_r.get_position()
    y = max(pl.y1, pr.y1) + 0.012
    fig.text(pl.x0, y, "a", fontsize=FONT["panel_letter"], fontweight="bold", ha="left", va="bottom")
    fig.text(pl.x0 + 0.018, y + 0.001, title_l, fontsize=6.8, ha="left", va="bottom")
    fig.text(pr.x0, y, "b", fontsize=FONT["panel_letter"], fontweight="bold", ha="left", va="bottom")
    fig.text(pr.x0 + 0.018, y + 0.001, title_r, fontsize=6.8, ha="left", va="bottom")


def _zone_sensor_legend_handles(include_reserve: bool = False):
    hs = [
        Patch(fc=CART["zone_a_fill"], ec=CART["zone_a_edge"], lw=0.6, label="Zone A: core protection"),
        Patch(fc=CART["zone_b_fill"], ec=CART["zone_b_edge"], lw=0.6, label="Zone B: managed queue buffer"),
        Patch(fc=CART["zone_c_fill"], ec=CART["zone_c_edge"], lw=0.6, label="Zone C: circulation & bypass"),
        Patch(fc=CART["blind_fill"], ec=CART["blind_edge"], lw=0.75, ls=(0, (2.6, 1.6)), label="Core visual blind zone"),
        Line2D([], [], color="#000000", lw=1.4, label="Spillback protection line"),
        Line2D([], [], marker="D", ls="none", ms=4.3, mfc="white", mec=CART["sensor_pub"], mew=0.9, label="Public camera"),
        Line2D([], [], marker="s", ls="none", ms=4.0, mfc=CART["sensor_ver"], mec="white", mew=0.6, label="Verification sensor"),
    ]
    if include_reserve:
        hs.append(Patch(fc=CART["reserve_fill"], ec=CART["reserve_edge"], lw=0.7, ls="--", label="Temp. lane / reserve"))
    return hs


def _measure_legend_handles(include_reserve: bool = False):
    hs = [
        Line2D([], [], color=CART["route_main"], lw=1.45, label="Permitted primary / one-way flow"),
        Line2D([], [], color=CART["route_detour"], lw=1.35, ls=(0, (3.2, 2.0)), label="Natural detour / secondary flow"),
        Line2D([], [], color=CART["route_forbid"], lw=1.3, ls=(0, (2.2, 1.5)), marker="o", ms=4.5, mfc=CART["route_forbid"], mec="white", label="Prohibited entry direction"),
        Line2D([], [], color=CART["gate_bar"], lw=2.2, label="Wave-metering / signal gate"),
    ]
    if include_reserve:
        hs.append(Patch(fc=CART["reserve_fill"], ec=CART["reserve_edge"], lw=0.7, ls="--", label="Temporary lane / reserve"))
    return hs


# ===========================================================================
# SCENE 1: NANJING FUZIMIAO - QINHUAI (A1.1)
# ===========================================================================
def render_fzm_all():
    geom = json.loads((ROOT / "models/fuzimiao/geometry_walkable_v3.json").read_text())
    mesh = json.loads((ASSETS / "fzm_compiled_mesh.json").read_text())
    sat_rgb, sat_meta = load_satellite("fzm")
    ob_rgb, ob_cam, proj = load_oblique("fzm")
    crop_fzm = (75, 1730, 35, 1285)
    link_zones = {l["id"]: l.get("zone", "C") for l in geom["links"]}

    def fzm_zone(part):
        pid = part["id"]
        if pid.startswith("route_"):
            return link_zones.get(pid[6:], "C")
        if "dacheng" in pid or "square" in pid or "wende" in pid or "wenyuan" in pid:
            return "A"
        if "staging" in pid or "gate" in pid or "apron" in pid:
            return "B"
        return part.get("zone") or "C"

    # --- Fig A1-1: Context & Risk Zones ---
    apply_style()
    fig = plt.figure(figsize=figure_size("full", height_mm=98))
    gs = GridSpec(1, 2, figure=fig, width_ratios=[0.46, 0.54], left=0.015, right=0.985, top=0.90, bottom=0.13, wspace=0.04)
    ax_s, ax_3 = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])

    show_satellite_base(ax_s, sat_rgb, sat_meta, extent_override=(-232, -184, 220, 135))
    add_frame_border(ax_s)
    dom = np.array([geom["nodes"][n][:2] for n in ("west_outer", "north_weststreet_mid", "east_gate", "pingjiang_n_abutment", "pingjiang_s_abutment", "dashiba_e_junction", "wende_s_junction", "west_outer")])
    ax_s.plot(dom[:, 0], dom[:, 1], color="#000000", lw=1.7, ls=(0, (3.0, 2.0)), zorder=8, alpha=0.65)
    ax_s.plot(dom[:, 0], dom[:, 1], color=CART["domain_box"], lw=1.0, ls=(0, (3.0, 2.0)), zorder=9)
    for pid, node, lbl, off in [
        ("P1", "west_outer", "P1 West gate", (36, 18)),
        ("P2", "north_weststreet_mid", "P2 To North gate", (52, 12)),
        ("P3", "east_gate", "P3 East gate", (-38, -22)),
        ("P4", "wende_s_junction", "P4 South bank", (46, 10)),
    ]:
        xy = list(geom["nodes"][node][:2])
        xy[1] = min(xy[1], 128.0)  # keep P3 inside satellite top border
        ax_s.scatter(xy[0], xy[1], marker="D", s=16, fc="white", ec="#000000", lw=0.75, zorder=11)
        draw_halo_label(ax_s, xy[0] + off[0], xy[1] + off[1], lbl, color="white", fontsize=4.8, stroke=1.7, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, -112, -25, "Dacheng Plaza", color="white", fontsize=4.9, weight="bold", stroke=1.7, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, -10, -82, "Inner Qinhuai River", color="#d9f0fa", fontsize=4.8, style="italic", stroke=1.6, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, -120, -135, "Wende Br.", color=CART["domain_box"], fontsize=4.8, weight="bold", stroke=1.7, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, 84, 34, "Wenyuan Br.", color=CART["domain_box"], fontsize=4.8, weight="bold", stroke=1.7, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, 178, 86, "Pingjiang\nBr.", color="white", fontsize=4.7, stroke=1.7, stroke_color="#000000", zorder=12)
    draw_sat_scale_north(ax_s, 100, color="white", corner="br", fontsize=4.9)
    fig.text(0.015, 0.088, sat_meta["attribution"], fontsize=4.9, color=INK["muted"])

    show_oblique_base(ax_3, ob_rgb, ob_cam, lift=0.14, desat=0.10, crop=crop_fzm)
    add_frame_border(ax_3)
    _draw_mesh_zones(ax_3, mesh, proj, fzm_zone)
    plaza = ShPolygon(geom["public_surfaces"][0]["polygon"])
    draw_3d_shapely(ax_3, plaza, proj, 0.25, facecolor=CART["blind_fill"], edgecolor=CART["blind_edge"], lw=0.9, ls=(0, (2.6, 1.6)), zorder=5)
    # West staging spillback boundary line
    wg = geom["nodes"]["west_gate"]
    p_sp = proj([[wg[0] - 8, wg[1] + 10, 0.3], [wg[0] + 6, wg[1] - 10, 0.3]])
    ax_3.plot(p_sp[:, 0], p_sp[:, 1], color="#000000", lw=1.6, zorder=10)
    # Public & verification sensors
    for n in ("west_outer", "north_gate", "east_outer", "wende_n_abutment"):
        draw_3d_sensor(ax_3, _node_pts(geom, [n], 0.4)[0], proj, kind="public", size=20)
    for n in ("wenyuan_n_abutment", "pingjiang_n_abutment", "dashiba_mid", "square_inner"):
        draw_3d_sensor(ax_3, _node_pts(geom, [n], 0.4)[0], proj, kind="verify", size=19)

    draw_callout(ax_3, proj([-118, -38, 0.4]), proj([-120, 92, 0.4]), "Blind zone (A)\nDacheng Plaza", color=CART["blind_edge"], fontsize=4.9, weight="bold")
    draw_callout(ax_3, proj(geom["nodes"]["west_outer"]), proj([-225, -245, 0.4]), "West staging (B)", color=CART["zone_b_edge"], fontsize=4.8, weight="bold")
    draw_callout(ax_3, proj(geom["nodes"]["north_gate"]), proj([-50, 252, 0.4]), "North staging (B)", color=CART["zone_b_edge"], fontsize=4.8, weight="bold")
    draw_callout(ax_3, proj(geom["nodes"]["east_gate"]), proj([195, 220, 0.4]), "East staging (B)", color=CART["zone_b_edge"], fontsize=4.8, weight="bold")
    draw_callout(ax_3, proj(geom["nodes"]["wende_top"]), proj([-150, -210, 0.4]), "Wende Br. (A, 6.2 m)", color=CART["zone_a_edge"], fontsize=4.8)
    draw_callout(ax_3, proj(geom["nodes"]["wenyuan_top"]), proj([65, -90, 0.4]), "Wenyuan Br. (A, 5.6 m)", color=CART["zone_a_edge"], fontsize=4.8)
    draw_callout(ax_3, proj([188, 95, 0.4]), proj([210, -25, 0.4]), "Pingjiang Br. (C)", color=CART["zone_c_edge"], fontsize=4.8, weight="bold")
    draw_oblique_north(ax_3, proj, corner_frac=(0.91, 0.87), arrow_len_frac=0.085, fontsize=4.9)

    _add_dual_headers(fig, ax_s, ax_3, "Nanjing Fuzimiao–Qinhuai satellite context", "3D oblique model: risk zones (A/B/C), blind zone & sensors")
    fig.legend(handles=_zone_sensor_legend_handles(False), loc="lower center", bbox_to_anchor=(0.5, 0.008), ncol=4, fontsize=5.5, handlelength=1.35, columnspacing=1.1, frameon=False)
    save_bundle(fig, HERE / "figA1_1_fzm_context_zones")

    # --- Fig A1-2: Routes & Control Detours (2x2) ---
    apply_style()
    fig, axes = plt.subplots(2, 2, figsize=figure_size("full", height_mm=132))
    fig.subplots_adjust(left=0.015, right=0.985, top=0.935, bottom=0.075, hspace=0.16, wspace=0.04)
    route_specs = [
        ("a", "Cross-river core bidirectional flows (Wende & Wenyuan Br.)", [
            (["west_outer", "west_gate", "wende_n_junction", "wende_top", "wende_s_junction", "dashiba_w_kink", "dashiba_west", "laiyan_turn", "pipa_laiyan", "south_outer"], CART["route_main"], "-", True, "South/North via Wende"),
            (["east_outer", "east_perimeter_bend", "east_junction", "east_gate", "wenyuan_n_junction", "wenyuan_top", "dashiba_e_junction", "dashiba_mid", "wende_s_junction"], CART["route_detour"], (0, (3.2, 1.8)), False, "East-river via Wenyuan"),
        ]),
        ("b", "Perimeter gate inflows & Dacheng Plaza voluntary dwell", [
            (["north_gate", "north_apron", "north_shift_w", "north_bend", "north_weststreet_mid", "north_weststreet_low", "gongyuan_w_junction", "square_east", "square_inner", "wende_n_junction", "wende_top", "wende_s_junction", "dashiba_mid", "pipa_mid", "pipa_wuyi", "wuyi_outer"], CART["route_main"], "-", False, "North-square-Wuyi (14 s dwell)"),
            (["east_outer", "east_perimeter_bend", "east_junction", "east_gate", "wenyuan_n_junction", "gongyuan_kink", "gongyuan_mid", "gongyuan_w_junction", "square_east", "square_inner", "wende_n_junction", "west_gate", "west_outer"], CART["route_detour"], (0, (3.2, 1.8)), False, "East-West plaza (18 s dwell)"),
        ]),
        ("c", "South-bank Wuyi Ln. & Pipa St. return flows", [
            (["wuyi_outer", "pipa_wuyi", "pipa_mid", "dashiba_mid", "wende_s_junction", "wende_top", "wende_n_junction", "west_gate", "west_outer"], CART["route_main"], "-", False, "Wuyi return via Wende"),
            (["pipa_e_junction", "pipa_xiaoshiba", "dashiba_e_junction", "wenyuan_s_approach", "wenyuan_top", "wenyuan_n_junction", "gongyuan_kink", "gongyuan_mid", "gongyuan_w_junction", "wende_n_junction", "west_gate", "west_outer"], CART["route_detour"], (0, (3.2, 1.8)), False, "South visit via Wenyuan"),
        ]),
        ("d", "Control-induced detours (twin-bridge loop & Pingjiang bypass)", [
            (["wende_n_junction", "gongyuan_w_junction", "gongyuan_mid", "wenyuan_n_junction", "wenyuan_top", "dashiba_e_junction", "dashiba_mid", "wende_s_junction", "wende_top", "wende_n_junction"], CART["route_main"], "-", False, "Core twin-bridge loop (478.1 m)"),
            (["pipa_e_junction", "south_east_junction", "pingjiang_s_abutment", "pingjiang_n_abutment", "east_junction", "east_gate", "wenyuan_n_junction", "gongyuan_kink", "gongyuan_mid", "gongyuan_w_junction", "square_inner"], CART["route_detour"], (0, (3.2, 1.8)), False, "Pingjiang outer detour (961.9 m)"),
        ]),
    ]
    for ax, (ltr, title, trips) in zip(axes.flat, route_specs):
        show_oblique_base(ax, ob_rgb, ob_cam, lift=0.22, desat=0.18, crop=crop_fzm)
        add_frame_border(ax)
        if ltr == "b":
            draw_3d_shapely(ax, plaza, proj, 0.25, facecolor=CART["blind_fill"], edgecolor=CART["blind_edge"], lw=0.75, ls="--", zorder=4)
            draw_halo_label(ax, *proj([-118, -32, 0.5]), "Activity dwell\n(blind zone)", color=CART["blind_edge"], fontsize=4.7, weight="bold")
        handles = []
        for nodes_seq, col, ls, bidir, lbl in trips:
            pts = _node_pts(geom, nodes_seq, 0.35)
            draw_3d_route(ax, pts, proj, color=col, lw=1.35, ls=ls, arrow_fracs=(0.32, 0.72), bidirectional=bidir, head_scale=6.2, mark_start=True, mark_end=not bidir)
            handles.append(Line2D([], [], color=col, ls=ls, lw=1.35, label=lbl))
        ax.legend(handles=handles, loc="lower right", fontsize=5.0, frameon=True, facecolor="white", framealpha=0.90, edgecolor="none", borderpad=0.25, handlelength=1.4)
        pos = ax.get_position()
        fig.text(pos.x0, pos.y1 + 0.008, ltr, fontsize=FONT["panel_letter"], fontweight="bold", ha="left", va="bottom")
        fig.text(pos.x0 + 0.018, pos.y1 + 0.009, title, fontsize=6.4, ha="left", va="bottom")
        draw_oblique_north(ax, proj, corner_frac=(0.92, 0.88), arrow_len_frac=0.08, fontsize=4.6)
    save_bundle(fig, HERE / "figA1_2_fzm_routes")

    # --- Fig A1-3: 6 Candidate Measures (2x3) ---
    apply_style()
    fig, axes = plt.subplots(2, 3, figsize=figure_size("full", height_mm=106))
    fig.subplots_adjust(left=0.012, right=0.988, top=0.925, bottom=0.095, hspace=0.22, wspace=0.03)
    wd_n, wd_s = geom["nodes"]["wende_n_junction"], geom["nodes"]["wende_s_junction"]
    wy_n, wy_s = geom["nodes"]["wenyuan_n_junction"], geom["nodes"]["dashiba_e_junction"]
    ng_o, ng_i = geom["nodes"]["north_gate"], geom["nodes"]["north_bend"]
    eg_o, eg_i = geom["nodes"]["east_junction"], geom["nodes"]["wenyuan_n_junction"]
    wg_o, wg_i = geom["nodes"]["west_outer"], geom["nodes"]["wende_n_junction"]
    pj_s, pj_n = geom["nodes"]["south_east_junction"], geom["nodes"]["east_junction"]

    fzm_measures = [
        ("a", "$u_0$ Two-way baseline", "u0", "All bridges & gates free"),
        ("b", "$u_1$ Wende S, Wenyuan N", "u1", "Counter-clockwise river loop"),
        ("c", "$u_2$ Wende N, Wenyuan S", "u2", "Clockwise river loop"),
        ("d", "$u_3$ Dual bridges S-only", "u3", "Both core bridges southbound"),
        ("e", "$u_4$ Wende S-only", "u4", "Wenyuan stays two-way"),
        ("f", "$u_5$ S-only + E/N in + W meter", "u5", "West: 36/60 s, 45 ped/cyc (1.25/s)"),
    ]
    for ax, (ltr, title, code, subnote) in zip(axes.flat, fzm_measures):
        show_oblique_base(ax, ob_rgb, ob_cam, lift=0.24, desat=0.22, crop=(95, 1690, 55, 1255))
        add_frame_border(ax)
        if code == "u0":
            draw_3d_route(ax, [wd_n, wd_s], proj, color=CART["route_main"], lw=1.35, arrow_fracs=(0.72,), bidirectional=True, head_scale=5.8)
            draw_3d_route(ax, [wy_n, wy_s], proj, color=CART["route_main"], lw=1.35, arrow_fracs=(0.72,), bidirectional=True, head_scale=5.8)
            draw_3d_route(ax, [pj_s, pj_n], proj, color=CART["route_detour"], lw=1.1, ls=(0, (3, 1.8)), arrow_fracs=(0.68,), bidirectional=True, head_scale=5.2)
        elif code == "u1":
            draw_3d_route(ax, list(_offset_seg(wd_n, wd_s, 6.5)), proj, color=CART["route_main"], lw=1.45, arrow_fracs=(0.55,), head_scale=6.0)
            draw_3d_forbidden(ax, *_offset_seg(wd_s, wd_n, 6.5), proj, lw=1.0, radius_px=13.0)
            draw_3d_route(ax, list(_offset_seg(wy_s, wy_n, 6.5)), proj, color=CART["route_main"], lw=1.45, arrow_fracs=(0.55,), head_scale=6.0)
            draw_3d_forbidden(ax, *_offset_seg(wy_n, wy_s, 6.5), proj, lw=1.0, radius_px=13.0)
        elif code == "u2":
            draw_3d_route(ax, list(_offset_seg(wd_s, wd_n, 6.5)), proj, color=CART["route_main"], lw=1.45, arrow_fracs=(0.55,), head_scale=6.0)
            draw_3d_forbidden(ax, *_offset_seg(wd_n, wd_s, 6.5), proj, lw=1.0, radius_px=13.0)
            draw_3d_route(ax, list(_offset_seg(wy_n, wy_s, 6.5)), proj, color=CART["route_main"], lw=1.45, arrow_fracs=(0.55,), head_scale=6.0)
            draw_3d_forbidden(ax, *_offset_seg(wy_s, wy_n, 6.5), proj, lw=1.0, radius_px=13.0)
        elif code == "u3":
            draw_3d_route(ax, list(_offset_seg(wd_n, wd_s, 6.5)), proj, color=CART["route_main"], lw=1.45, arrow_fracs=(0.55,), head_scale=6.0)
            draw_3d_route(ax, list(_offset_seg(wy_n, wy_s, 6.5)), proj, color=CART["route_main"], lw=1.45, arrow_fracs=(0.55,), head_scale=6.0)
            draw_3d_route(ax, [pj_s, pj_n], proj, color=CART["route_detour"], lw=1.30, ls=(0, (3, 1.8)), arrow_fracs=(0.55,), head_scale=5.8)
            draw_3d_forbidden(ax, *_offset_seg(wd_s, wd_n, 6.5), proj, lw=1.0, radius_px=12.0)
            draw_3d_forbidden(ax, *_offset_seg(wy_s, wy_n, 6.5), proj, lw=1.0, radius_px=12.0)
        elif code == "u4":
            draw_3d_route(ax, list(_offset_seg(wd_n, wd_s, 6.5)), proj, color=CART["route_main"], lw=1.45, arrow_fracs=(0.55,), head_scale=6.0)
            draw_3d_forbidden(ax, *_offset_seg(wd_s, wd_n, 6.5), proj, lw=1.0, radius_px=13.0)
            draw_3d_route(ax, [wy_n, wy_s], proj, color=CART["route_main"], lw=1.35, arrow_fracs=(0.72,), bidirectional=True, head_scale=5.8)
        elif code == "u5":
            draw_3d_route(ax, [wd_n, wd_s], proj, color=CART["route_main"], lw=1.40, arrow_fracs=(0.55,), head_scale=5.8)
            draw_3d_route(ax, [wy_n, wy_s], proj, color=CART["route_main"], lw=1.40, arrow_fracs=(0.55,), head_scale=5.8)
            draw_3d_route(ax, [ng_o, ng_i], proj, color=CART["route_main"], lw=1.25, arrow_fracs=(0.55,), head_scale=5.4)
            draw_3d_route(ax, [eg_o, eg_i], proj, color=CART["route_main"], lw=1.25, arrow_fracs=(0.55,), head_scale=5.4)
            draw_3d_route(ax, [pj_s, pj_n], proj, color=CART["route_detour"], lw=1.25, ls=(0, (3, 1.8)), arrow_fracs=(0.55,), head_scale=5.4)
            draw_3d_route(ax, [wg_o, wg_i], proj, color=CART["gate_bar"], lw=1.25, ls=(0, (2.5, 1.8)), arrow_fracs=(0.55,), head_scale=5.2)
            draw_3d_gate_bar(ax, [wg[0] - 6, wg[1] + 10, 0.3], [wg[0] + 6, wg[1] - 10, 0.3], proj, lw=2.1)
        pos = ax.get_position()
        fig.text(pos.x0, pos.y1 + 0.008, ltr, fontsize=FONT["panel_letter"], fontweight="bold", ha="left", va="bottom")
        fig.text(pos.x0 + 0.015, pos.y1 + 0.009, title, fontsize=6.1, ha="left", va="bottom")
        fig.text(0.5 * (pos.x0 + pos.x1), pos.y0 - 0.018, subnote, fontsize=5.1, color=INK["muted"], ha="center", va="top")

    fig.legend(handles=_measure_legend_handles(False), loc="lower center", bbox_to_anchor=(0.5, 0.006), ncol=4, fontsize=5.4, handlelength=1.4, columnspacing=1.1, frameon=False)
    save_bundle(fig, HERE / "figA1_3_fzm_measures")


# ===========================================================================
# SCENE 2: SEOUL ITAEWON SLOPED ALLEY (A1.2)
# ===========================================================================
def render_itw_all():
    geom = json.loads((ROOT / "models/itaewon/geometry_walkable_v3.json").read_text())
    mesh = json.loads((ASSETS / "itw_compiled_mesh.json").read_text())
    lay = json.loads((ASSETS / "itw_control_layout.json").read_text())
    sat_rgb, sat_meta = load_satellite("itw")
    ob_rgb, ob_cam, proj = load_oblique("itw")
    crop_itw = (15, 1795, 70, 1340)
    z_fn = _z_interpolator(geom, lift=0.25)
    link_zones = {l["id"]: l.get("zone", "C") for l in geom["links"]}

    def itw_zone(part):
        pid = part["id"]
        if pid.startswith("route_"):
            return link_zones.get(pid[6:], "C")
        if pid in ("floor_N_CORE", "floor_ALLEY_NORTH"):
            return "A"
        if pid in ("floor_S_STATION", "floor_S_CORE"):
            return "B"
        return "C"

    # --- Fig A1-4: Context & Risk Zones ---
    apply_style()
    fig = plt.figure(figsize=figure_size("full", height_mm=96))
    gs = GridSpec(1, 2, figure=fig, width_ratios=[0.46, 0.54], left=0.015, right=0.985, top=0.90, bottom=0.14, wspace=0.04)
    ax_s, ax_3 = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])

    show_satellite_base(ax_s, sat_rgb, sat_meta, extent_override=(-108, -56, 148, 86))
    add_frame_border(ax_s)
    dom = np.array([[-88, -16], [134, -16], [134, 54], [-88, 54], [-88, -16]])
    ax_s.plot(dom[:, 0], dom[:, 1], color="#000000", lw=1.7, ls=(0, (3.0, 2.0)), zorder=8, alpha=0.65)
    ax_s.plot(dom[:, 0], dom[:, 1], color=CART["domain_box"], lw=1.0, ls=(0, (3.0, 2.0)), zorder=9)
    for code, node, off in [
        ("P1 SW", "S_WEST", (8, -22)), ("P2 SE", "S_EAST", (-12, -22)),
        ("P3 Exit 1", "S_STATION", (12, -22)), ("P4 NW", "N_WEST", (8, 18)), ("P5 NE", "N_EAST", (-10, 18)),
    ]:
        xy = geom["nodes"][node][:2]
        ax_s.scatter(xy[0], xy[1], marker="D", s=16, fc="white", ec="#000000", lw=0.75, zorder=11)
        draw_halo_label(ax_s, xy[0] + off[0], xy[1] + off[1], code, color="white", fontsize=4.8, stroke=1.7, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, 48, 18, "Hamilton Hotel", color="white", fontsize=4.9, weight="bold", stroke=1.7, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, -22, 18, "Main\nslope", color=CART["domain_box"], fontsize=4.8, weight="bold", stroke=1.7, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, 18, 72, "World Food St.", color="white", fontsize=4.8, stroke=1.7, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, 15, -44, "Itaewon Rd.", color="white", fontsize=4.8, stroke=1.7, stroke_color="#000000", zorder=12)
    draw_sat_scale_north(ax_s, 50, color="white", corner="br", fontsize=4.9)
    fig.text(0.015, 0.095, sat_meta["attribution"], fontsize=4.9, color=INK["muted"])

    show_oblique_base(ax_3, ob_rgb, ob_cam, lift=0.14, desat=0.10, crop=crop_itw)
    add_frame_border(ax_3)
    _draw_mesh_zones(ax_3, mesh, proj, itw_zone)
    # Borrowed lane & queue spillback lines from frozen layout
    for ep in lay.get("extra_pieces", []):
        if ep["id"] == "floor_BORROWED_LANE":
            vs = np.asarray(ep["geometry"]["vertices"])
            for f in ep["geometry"]["faces"]:
                pts = proj(vs[f] + np.array([0, 0, 0.25]))
                ax_3.add_patch(MplPolygon(pts, closed=True, fc=CART["reserve_fill"], ec=CART["reserve_edge"], lw=0.8, ls="--", alpha=0.88, zorder=5))
    for qname, row in lay.get("queue_areas", {}).items():
        sp_pts = np.asarray(row["spillback_line"])
        sp_3d = np.column_stack([sp_pts[:, 0], sp_pts[:, 1], np.full(len(sp_pts), 0.30)])
        p_px = proj(sp_3d)
        ax_3.plot(p_px[:, 0], p_px[:, 1], color="#000000", lw=1.6, zorder=10)
    blind_poly = ShPolygon([(-62, 39.5), (92, 43.0), (92, 50.0), (-62, 46.5)])
    draw_3d_shapely(ax_3, blind_poly, proj, 6.65, facecolor=CART["blind_fill"], edgecolor=CART["blind_edge"], lw=0.9, ls=(0, (2.6, 1.6)), zorder=6)
    for pt in ([0.3, -4.5, 0.4], [-22.0, -10.2, 0.4]):
        draw_3d_sensor(ax_3, pt, proj, kind="public", size=20)
    for pt in ([-15.0, 44.2, 6.6], [21.8, -11.0, 0.4]):
        draw_3d_sensor(ax_3, pt, proj, kind="verify", size=19)

    draw_halo_label(ax_3, *proj([20, 62, 6.5]), "Blind zone: World Food St.", color=CART["blind_edge"], fontsize=4.9, weight="bold")
    draw_halo_label(ax_3, *proj([34, 18, 21.0]), "Hamilton\nHotel", color="white", fontsize=4.8, stroke=1.7, stroke_color="#26323d")
    draw_callout(ax_3, proj([-1.5, 20, 3.2]), proj([-30, 14, 14.0]), "Main slope (A)\n9.0°, 3.2 m", color=CART["zone_a_edge"], fontsize=4.8, weight="bold")
    draw_callout(ax_3, proj([-55, 16, 3.2]), proj([-70, -34, 0.5]), "West bypass (A)\n3.7 m", color=CART["zone_a_edge"], fontsize=4.7)
    draw_callout(ax_3, proj([94, 16, 3.2]), proj([96, -34, 0.5]), "East bypass (A)\n4.8 m", color=CART["zone_a_edge"], fontsize=4.7)
    draw_callout(ax_3, proj([16, -12, 0.3]), proj([18, -44, 0.5]), "Queue buffers (B) &\n3.5 m borrowed lane", color=CART["zone_b_edge"], fontsize=4.8, weight="bold")
    draw_oblique_north(ax_3, proj, corner_frac=(0.91, 0.87), arrow_len_frac=0.085, fontsize=4.9)

    _add_dual_headers(fig, ax_s, ax_3, "Seoul Itaewon satellite context & portals", "3D oblique model: risk zones (A/B/C), blind zone & sensors")
    fig.legend(handles=_zone_sensor_legend_handles(True), loc="lower center", bbox_to_anchor=(0.5, 0.008), ncol=4, fontsize=5.35, handlelength=1.35, columnspacing=0.95, frameon=False)
    save_bundle(fig, HERE / "figA1_4_itw_context_zones")

    # --- Fig A1-5: Native MassMotion Routes on 3D Oblique Terrain (2x3) ---
    tracks = {}
    with (ROOT / "Writing/figures/2026-12-05_itaewon_appendix/route_samples.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            tracks.setdefault((r["case"], r["flow"], r["destination"]), []).append((float(r["x_m"]), float(r["y_m"])))

    apply_style()
    fig, axes = plt.subplots(2, 3, figsize=figure_size("full", height_mm=104))
    fig.subplots_adjust(left=0.012, right=0.988, top=0.925, bottom=0.055, hspace=0.22, wspace=0.03)
    itw_panels = [
        ("a", "Itaewon Rd. lateral flows", "u0", [("Q1", "Q1 eastbound"), ("Q2", "Q2 westbound")]),
        ("b", "World Food St. circulation", "u0", [("Q5", "Q5 eastbound"), ("Q6", "Q6 westbound")]),
        ("c", "Exit 1 uphill visits to N St.", "u0", [("Q3a", "Q3a to W Food St."), ("Q3b", "Q3b to E Food St.")]),
        ("d", "North resident releases", "u0", [("Q4a", "Q4a from W"), ("Q4b", "Q4b from E")]),
        ("e", "West bypass detour (+69.5 m)", "west_detour", [("Q3a", "Q3a via W bypass")]),
        ("f", "East bypass detour (+143.9 m)", "east_detour", [("Q3a", "Q3a via E bypass")]),
    ]
    cols = (CART["route_main"], CART["route_detour"])
    styles = ("-", (0, (3.2, 1.8)))
    for ax, (ltr, title, case, flows) in zip(axes.flat, itw_panels):
        show_oblique_base(ax, ob_rgb, ob_cam, lift=0.24, desat=0.22, crop=(20, 1790, 115, 1290))
        add_frame_border(ax)
        handles = []
        for j, (fl, lbl) in enumerate(flows):
            handles.append(Line2D([], [], color=cols[j], ls=styles[j], lw=1.35, label=lbl))
            for (c, f, _), pts2 in tracks.items():
                if (c, f) == (case, fl):
                    pts3 = np.array([[x, y, z_fn(x, y)] for x, y in pts2])
                    draw_3d_route(ax, pts3, proj, color=cols[j], lw=1.35, ls=styles[j], arrow_fracs=(0.45 if j == 0 else 0.65,), head_scale=5.8, mark_start=True, mark_end=True)
        ax.legend(handles=handles, loc="lower left", fontsize=4.9, frameon=True, facecolor="white", framealpha=0.88, edgecolor="none", borderpad=0.2, handlelength=1.3)
        pos = ax.get_position()
        fig.text(pos.x0, pos.y1 + 0.008, ltr, fontsize=FONT["panel_letter"], fontweight="bold", ha="left", va="bottom")
        fig.text(pos.x0 + 0.015, pos.y1 + 0.009, title, fontsize=6.1, ha="left", va="bottom")
    save_bundle(fig, HERE / "figA1_5_itw_routes")

    # --- Fig A1-6: 6 Candidate Measures on 3D Oblique (2x3, frozen v2.1 params!) ---
    apply_style()
    fig, axes = plt.subplots(2, 3, figsize=figure_size("full", height_mm=106))
    fig.subplots_adjust(left=0.012, right=0.988, top=0.925, bottom=0.095, hspace=0.22, wspace=0.03)
    mn, ms = geom["nodes"]["ALLEY_NORTH"], geom["nodes"]["ALLEY_SOUTH"]
    wn, ws = geom["nodes"]["N_WEST_ALLEY"], geom["nodes"]["S_WEST_ALLEY"]
    en, es = geom["nodes"]["N_EAST_ALLEY"], geom["nodes"]["S_EAST_ALLEY"]
    itw_measures = [
        ("a", "$u_0$ Two-way baseline", "u0", "All 3 N–S corridors bidirectional"),
        ("b", "$u_{1a}$ Main slope downhill", "u1a", "Main N$\\rightarrow$S; uphill via bypasses"),
        ("c", "$u_{1b}$ Main slope uphill", "u1b", "Main S$\\rightarrow$N; downhill via bypasses"),
        ("d", "$u_2$ South landing meter", "u2", "South mouth: 24/30 s, 2.0 ped/s"),
        ("e", "$u_3$ Down + lane + Exit 1", "u3", "3.5 m lane; Exit 1: 25/30 s, 2.4/s"),
        ("f", "$u_4$ Up + Exit 1 meter", "u4", "Main S$\\rightarrow$N; Exit 1: 25/30 s, 2.4/s"),
    ]
    for ax, (ltr, title, code, subnote) in zip(axes.flat, itw_measures):
        show_oblique_base(ax, ob_rgb, ob_cam, lift=0.24, desat=0.22, crop=(20, 1790, 115, 1290))
        add_frame_border(ax)
        if code == "u0":
            for a_pt, b_pt in ((ms, mn), (ws, wn), (es, en)):
                draw_3d_route(ax, [a_pt, b_pt], proj, color=CART["route_main"], lw=1.35, arrow_fracs=(0.72,), bidirectional=True, head_scale=5.8)
        elif code == "u1a":
            draw_3d_route(ax, list(_offset_seg(mn, ms, 3.2)), proj, color=CART["route_main"], lw=1.45, arrow_fracs=(0.55,), head_scale=6.0)
            draw_3d_forbidden(ax, *_offset_seg(ms, mn, 3.2), proj, lw=1.0, radius_px=13.0)
            draw_3d_route(ax, [ws, wn], proj, color=CART["route_detour"], lw=1.3, ls=(0, (3, 1.8)), arrow_fracs=(0.55,), head_scale=5.6)
            draw_3d_route(ax, [es, en], proj, color=CART["route_detour"], lw=1.3, ls=(0, (3, 1.8)), arrow_fracs=(0.55,), head_scale=5.6)
        elif code == "u1b":
            draw_3d_route(ax, list(_offset_seg(ms, mn, 3.2)), proj, color=CART["route_main"], lw=1.45, arrow_fracs=(0.55,), head_scale=6.0)
            draw_3d_forbidden(ax, *_offset_seg(mn, ms, 3.2), proj, lw=1.0, radius_px=13.0)
            draw_3d_route(ax, [wn, ws], proj, color=CART["route_detour"], lw=1.3, ls=(0, (3, 1.8)), arrow_fracs=(0.55,), head_scale=5.6)
            draw_3d_route(ax, [en, es], proj, color=CART["route_detour"], lw=1.3, ls=(0, (3, 1.8)), arrow_fracs=(0.55,), head_scale=5.6)
        elif code == "u2":
            draw_3d_route(ax, [ms, mn], proj, color=CART["route_main"], lw=1.35, arrow_fracs=(0.72,), bidirectional=True, head_scale=5.8)
            draw_3d_route(ax, [ws, wn], proj, color=CART["route_main"], lw=1.15, arrow_fracs=(0.72,), bidirectional=True, head_scale=5.2)
            draw_3d_route(ax, [es, en], proj, color=CART["route_main"], lw=1.15, arrow_fracs=(0.72,), bidirectional=True, head_scale=5.2)
            draw_3d_gate_bar(ax, [-4.5, -2.5, 0.3], [4.5, -2.5, 0.3], proj, lw=2.2)
        elif code == "u3":
            for ep in lay.get("extra_pieces", []):
                if ep["id"] == "floor_BORROWED_LANE":
                    vs = np.asarray(ep["geometry"]["vertices"])
                    for f in ep["geometry"]["faces"]:
                        ax.add_patch(MplPolygon(proj(vs[f] + np.array([0, 0, 0.25])), closed=True, fc=CART["reserve_fill"], ec=CART["reserve_edge"], lw=0.8, ls="--", alpha=0.88, zorder=5))
            draw_3d_route(ax, list(_offset_seg(mn, ms, 3.2)), proj, color=CART["route_main"], lw=1.45, arrow_fracs=(0.55,), head_scale=6.0)
            draw_3d_forbidden(ax, *_offset_seg(ms, mn, 3.2), proj, lw=1.0, radius_px=13.0)
            draw_3d_route(ax, [ws, wn], proj, color=CART["route_detour"], lw=1.3, ls=(0, (3, 1.8)), arrow_fracs=(0.55,), head_scale=5.6)
            draw_3d_route(ax, [es, en], proj, color=CART["route_detour"], lw=1.3, ls=(0, (3, 1.8)), arrow_fracs=(0.55,), head_scale=5.6)
            draw_3d_gate_bar(ax, [16.5, -10.5, 0.3], [27.5, -10.5, 0.3], proj, lw=2.2)
        elif code == "u4":
            draw_3d_route(ax, list(_offset_seg(ms, mn, 3.2)), proj, color=CART["route_main"], lw=1.45, arrow_fracs=(0.55,), head_scale=6.0)
            draw_3d_forbidden(ax, *_offset_seg(mn, ms, 3.2), proj, lw=1.0, radius_px=13.0)
            draw_3d_route(ax, [wn, ws], proj, color=CART["route_detour"], lw=1.3, ls=(0, (3, 1.8)), arrow_fracs=(0.55,), head_scale=5.6)
            draw_3d_route(ax, [en, es], proj, color=CART["route_detour"], lw=1.3, ls=(0, (3, 1.8)), arrow_fracs=(0.55,), head_scale=5.6)
            draw_3d_gate_bar(ax, [16.5, -10.5, 0.3], [27.5, -10.5, 0.3], proj, lw=2.2)
        pos = ax.get_position()
        fig.text(pos.x0, pos.y1 + 0.008, ltr, fontsize=FONT["panel_letter"], fontweight="bold", ha="left", va="bottom")
        fig.text(pos.x0 + 0.015, pos.y1 + 0.009, title, fontsize=6.1, ha="left", va="bottom")
        fig.text(0.5 * (pos.x0 + pos.x1), pos.y0 - 0.018, subnote, fontsize=5.1, color=INK["muted"], ha="center", va="top")

    fig.legend(handles=_measure_legend_handles(True), loc="lower center", bbox_to_anchor=(0.5, 0.006), ncol=5, fontsize=5.2, handlelength=1.3, columnspacing=0.85, frameon=False)
    save_bundle(fig, HERE / "figA1_6_itw_measures")


# ===========================================================================
# SCENE 3: HONG KONG LAN KWAI FONG (A1.3)
# ===========================================================================
def render_lkf_all():
    geom = json.loads((ROOT / "models/lkf/geometry_walkable_v3.json").read_text())
    mesh = json.loads((ASSETS / "lkf_compiled_mesh.json").read_text())
    lay = json.loads((ASSETS / "lkf_control_layout.json").read_text())
    sat_rgb, sat_meta = load_satellite("lkf")
    ob_rgb, ob_cam, proj = load_oblique("lkf")
    crop_lkf = (70, 1790, 30, 1335)
    z_fn = _z_interpolator(geom, lift=0.25)
    link_zones = {l["id"]: l.get("zone", "C") for l in geom["links"]}

    def lkf_zone(part):
        pid = part["id"]
        if pid.startswith("route_"):
            return link_zones.get(pid[6:], "C")
        if any(k in pid for k in ("lkf", "diag_s", "wyndham_n2", "diag_curve")):
            return "A"
        if any(k in pid for k in ("wellington_w", "diag_n2", "queen_diag")):
            return "B"
        return "C"

    # --- Fig A1-7: Context & Risk Zones ---
    apply_style()
    fig = plt.figure(figsize=figure_size("full", height_mm=98))
    gs = GridSpec(1, 2, figure=fig, width_ratios=[0.46, 0.54], left=0.015, right=0.985, top=0.90, bottom=0.14, wspace=0.04)
    ax_s, ax_3 = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])

    show_satellite_base(ax_s, sat_rgb, sat_meta, extent_override=(-75, -86, 178, 146))
    add_frame_border(ax_s)
    dom_nodes = ["queen_nw", "queen_east", "wyndham_onlan", "wyndham_low_turn", "diag_wyndham",
                 "diag_curve", "wingwah_end", "woon_end", "stanley_west", "queen_nw"]
    dom = np.array([geom["nodes"][n][:2] for n in dom_nodes])
    ax_s.plot(dom[:, 0], dom[:, 1], color="#000000", lw=1.7, ls=(0, (3.0, 2.0)), zorder=8, alpha=0.65)
    ax_s.plot(dom[:, 0], dom[:, 1], color=CART["domain_box"], lw=1.0, ls=(0, (3.0, 2.0)), zorder=9)
    for code, node, off in [
        ("P1 MTR D2", "queen_east", (-22, -16)), ("P2 QRC NW", "queen_nw", (18, 6)),
        ("P3 Stanley W", "stanley_west", (-18, 13)), ("P4 Wellington W", "wellington_west", (-16, -15)),
    ]:
        xy = geom["nodes"][node][:2]
        ax_s.scatter(xy[0], xy[1], marker="D", s=16, fc="white", ec="#000000", lw=0.75, zorder=11)
        draw_halo_label(ax_s, xy[0] + off[0], xy[1] + off[1], code, color="white", fontsize=4.7, stroke=1.7, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, 118, 92, "Queen's Rd C", color="white", fontsize=4.7, rotation=-45, stroke=1.7, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, -34, -8, "D'Aguilar St.", color="white", fontsize=4.7, stroke=1.7, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, 14, -18, "LKF bend", color=CART["domain_box"], fontsize=4.9, weight="bold", stroke=1.7, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, 72, -16, "Wyndham St.", color="white", fontsize=4.6, rotation=54, stroke=1.6, stroke_color="#000000", zorder=12)
    draw_sat_scale_north(ax_s, 50, color="white", corner="br", fontsize=4.9)
    fig.text(0.015, 0.095, sat_meta["attribution"], fontsize=4.9, color=INK["muted"])

    show_oblique_base(ax_3, ob_rgb, ob_cam, lift=0.14, desat=0.10, crop=crop_lkf)
    add_frame_border(ax_3)
    _draw_mesh_zones(ax_3, mesh, proj, lkf_zone)
    res_q = lay.get("queues", {}).get("lkf_reserve")
    if res_q and "clip" in res_q:
        draw_3d_shapely(ax_3, sh_shape(res_q["clip"]), proj, z_fn, facecolor=CART["reserve_fill"], edgecolor=CART["reserve_edge"], lw=0.8, ls="--", zorder=5)
    for qk, qrow in lay.get("queues", {}).items():
        if "spillback_line" in qrow:
            sp = np.asarray(qrow["spillback_line"])
            sp3 = np.column_stack([sp[:, 0], sp[:, 1], [z_fn(p[0], p[1]) for p in sp]])
            p_px = proj(sp3)
            ax_3.plot(p_px[:, 0], p_px[:, 1], color="#000000", lw=1.6, zorder=10)
    blind_poly = ShPolygon([(-38, -42), (16, -8), (15, 20), (-15, 28), (-58, -10)])
    draw_3d_shapely(ax_3, blind_poly, proj, z_fn, facecolor=CART["blind_fill"], edgecolor=CART["blind_edge"], lw=0.9, ls=(0, (2.6, 1.6)), zorder=6)
    for n in ("queen_east", "queen_wyndham", "wellington_west"):
        draw_3d_sensor(ax_3, _node_pts(geom, [n], 0.5)[0], proj, kind="public", size=20)
    for n in ("diag_lkf_lower", "wyndham_onlan", "stanley_diag"):
        draw_3d_sensor(ax_3, _node_pts(geom, [n], 0.5)[0], proj, kind="verify", size=19)

    draw_halo_label(ax_3, *proj([-16, -24, 15.0]), "Blind zone (A)\nLKF core bend", color=CART["blind_edge"], fontsize=4.8, weight="bold")
    draw_callout(ax_3, proj(geom["nodes"]["diag_curve"]), proj([-82, -14, 14.0]), "D'Aguilar slope (A)\n1:8.9 uphill", color=CART["zone_a_edge"], fontsize=4.7, weight="bold")
    draw_callout(ax_3, proj(geom["nodes"]["wyndham_low_turn"]), proj([86, -42, 10.0]), "Wyndham bypass (C)\n& north receiver (A)", color=CART["zone_c_edge"], fontsize=4.7, weight="bold")
    draw_callout(ax_3, proj([32, 65, 2.0]), proj([-28, 102, 2.5]), "Managed queues (B)\n& 96 m² reserve", color=CART["zone_b_edge"], fontsize=4.7, weight="bold")
    draw_oblique_north(ax_3, proj, corner_frac=(0.91, 0.87), arrow_len_frac=0.085, fontsize=4.9)

    _add_dual_headers(fig, ax_s, ax_3, "Hong Kong Lan Kwai Fong aerial orthophoto & portals", "3D oblique model: risk zones (A/B/C), blind zone & sensors")
    fig.legend(handles=_zone_sensor_legend_handles(True), loc="lower center", bbox_to_anchor=(0.5, 0.008), ncol=4, fontsize=5.35, handlelength=1.35, columnspacing=0.95, frameon=False)
    save_bundle(fig, HERE / "figA1_7_lkf_context_zones")

    # --- Fig A1-8: Native MassMotion & Planned OD Routes (2x2) ---
    native_lkf = {}
    with (ROOT / "Writing/figures/2026-12-08_lkf_appendix/lkf_native_route_samples.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            native_lkf.setdefault(r["trial"], []).append((float(r["x_m"]), float(r["y_m"]), float(r["z_m"]) + 0.35))

    apply_style()
    fig, axes = plt.subplots(2, 2, figsize=figure_size("full", height_mm=132))
    fig.subplots_adjust(left=0.015, right=0.985, top=0.935, bottom=0.075, hspace=0.16, wspace=0.04)
    lkf_route_panels = [
        ("a", "Perimeter bidirectional throughflows", "planned", [
            (["queen_east", "queen_wyndham", "queen_diag", "queen_nw"], CART["route_main"], "-", True, "Queen's Rd C bidirectional"),
            (["stanley_west", "stanley_diag", "wellington_diag", "wellington_west"], CART["route_detour"], (0, (3.2, 1.8)), True, "Stanley–Wellington lateral"),
        ]),
        ("b", "Core uphill visits (E1, W1, S1, N1) & reverse R1", "planned", [
            (["queen_east", "queen_wyndham", "queen_diag", "stanley_diag", "wellington_diag", "diag_woon", "diag_lkf_lower", "lkf_turn"], CART["route_main"], "-", False, "E1/N1 uphill entry to LKF"),
            (["wellington_west", "wellington_diag", "diag_woon", "diag_lkf_lower", "lkf_turn", "diag_lkf_upper"], CART["route_detour"], (0, (3.2, 1.8)), False, "W1/S1 entry & R1 reverse"),
        ]),
        ("c", "Native MassMotion tracks: direct core vs. one-way loop", "native", [
            ("core_direct", CART["route_main"], "-", "Direct core two-way"),
            ("lkf_loop_egress", CART["route_detour"], (0, (3.2, 1.8)), "One-way loop (+80–165 m)"),
        ]),
        ("d", "Native MassMotion track: perimeter diversion & resident exit", "native_mix", [
            ("perimeter_diversion", CART["route_detour"], (0, (3.2, 1.8)), "Perimeter diversion"),
            (["diag_lkf_upper", "diag_wyndham", "wyndham_low_turn", "wellington_wyndham", "wyndham_onlan", "queen_wyndham", "queen_east"], CART["route_main"], "-", "Resident downhill egress"),
        ]),
    ]
    for ax, (ltr, title, mode, items) in zip(axes.flat, lkf_route_panels):
        show_oblique_base(ax, ob_rgb, ob_cam, lift=0.22, desat=0.18, crop=crop_lkf)
        add_frame_border(ax)
        handles = []
        for item in items:
            if mode == "planned":
                seq, col, ls, bidir, lbl = item
                draw_3d_route(ax, _node_pts(geom, seq, 0.35), proj, color=col, lw=1.35, ls=ls, arrow_fracs=(0.35, 0.72), bidirectional=bidir, head_scale=6.2, mark_start=True, mark_end=not bidir)
                handles.append(Line2D([], [], color=col, ls=ls, lw=1.35, label=lbl))
            elif mode == "native":
                ck, col, ls, lbl = item
                pts3 = native_lkf.get(ck, [])
                if pts3:
                    draw_3d_route(ax, np.asarray(pts3), proj, color=col, lw=1.35, ls=ls, arrow_fracs=(0.35, 0.72), head_scale=6.2, mark_start=True, mark_end=True)
                handles.append(Line2D([], [], color=col, ls=ls, lw=1.35, label=lbl))
            else:
                src, col, ls, lbl = item
                if isinstance(src, str):
                    pts3 = np.asarray(native_lkf.get(src, []))
                else:
                    pts3 = _node_pts(geom, src, 0.35)
                if len(pts3):
                    draw_3d_route(ax, pts3, proj, color=col, lw=1.35, ls=ls, arrow_fracs=(0.38, 0.72), head_scale=6.2, mark_start=True, mark_end=True)
                handles.append(Line2D([], [], color=col, ls=ls, lw=1.35, label=lbl))
        ax.legend(handles=handles, loc="lower right", fontsize=5.0, frameon=True, facecolor="white", framealpha=0.90, edgecolor="none", borderpad=0.25, handlelength=1.4)
        pos = ax.get_position()
        fig.text(pos.x0, pos.y1 + 0.008, ltr, fontsize=FONT["panel_letter"], fontweight="bold", ha="left", va="bottom")
        fig.text(pos.x0 + 0.018, pos.y1 + 0.009, title, fontsize=6.4, ha="left", va="bottom")
        draw_oblique_north(ax, proj, corner_frac=(0.92, 0.88), arrow_len_frac=0.08, fontsize=4.6)
    save_bundle(fig, HERE / "figA1_8_lkf_routes")

    # --- Fig A1-9: 6 Candidate Measures on 3D Oblique (2x3) ---
    apply_style()
    fig, axes = plt.subplots(2, 3, figsize=figure_size("full", height_mm=106))
    fig.subplots_adjust(left=0.012, right=0.988, top=0.925, bottom=0.095, hspace=0.22, wspace=0.03)
    up_chain = _node_pts(geom, ["wellington_diag", "diag_woon", "diag_lkf_lower", "diag_curve", "diag_lkf_upper"], 0.35)
    lkf_chain = _node_pts(geom, ["diag_lkf_lower", "lkf_turn", "diag_lkf_upper"], 0.35)
    dn_chain = _node_pts(geom, ["diag_lkf_upper", "diag_wyndham", "wyndham_low_turn", "wellington_wyndham", "wyndham_onlan", "queen_wyndham"], 0.35)
    ww_out = _node_pts(geom, ["wingwah_end", "wingwah_turn", "diag_lkf_lower"], 0.35)
    wo_out = _node_pts(geom, ["woon_end", "diag_woon"], 0.35)

    lkf_measures = [
        ("a", "$u_0$ Two-way baseline", "u0", "All base links open bidirectional"),
        ("b", "$u_1$ Core one-way loop", "u1", "D'Aguilar/LKF up, Wyndham down"),
        ("c", "$u_2$ Standard waves", "u2", "45/60 s, 180 ped/cycle (core 2-way)"),
        ("d", "$u_3$ Loop + standard waves", "u3", "One-way loop + 45/60 s (180/cyc)"),
        ("e", "$u_4$ Loop + waves + reserve", "u4", "+ 96 m² north reserve corridor"),
        ("f", "$u_5$ Loop + stricter waves", "u5", "One-way loop + 30/60 s (105/cyc)"),
    ]
    for ax, (ltr, title, code, subnote) in zip(axes.flat, lkf_measures):
        show_oblique_base(ax, ob_rgb, ob_cam, lift=0.24, desat=0.22, crop=(90, 1770, 35, 1320))
        add_frame_border(ax)
        if code in ("u0", "u2"):
            draw_3d_route(ax, up_chain, proj, color=CART["route_main"], lw=1.25, arrow_fracs=(0.72,), bidirectional=True, head_scale=5.4)
            draw_3d_route(ax, dn_chain, proj, color=CART["route_main"], lw=1.25, arrow_fracs=(0.72,), bidirectional=True, head_scale=5.4)
        if code in ("u1", "u3", "u4", "u5"):
            draw_3d_route(ax, up_chain, proj, color=CART["route_main"], lw=1.38, arrow_fracs=(0.35, 0.75), head_scale=5.8)
            draw_3d_route(ax, lkf_chain, proj, color=CART["route_main"], lw=1.30, arrow_fracs=(0.55,), head_scale=5.4)
            draw_3d_route(ax, dn_chain, proj, color=CART["route_detour"], lw=1.35, ls=(0, (3.2, 1.8)), arrow_fracs=(0.35, 0.72), head_scale=5.8)
            draw_3d_route(ax, ww_out, proj, color=PALETTE["slate"], lw=1.0, arrow_fracs=(0.6,), head_scale=4.8)
            draw_3d_route(ax, wo_out, proj, color=PALETTE["slate"], lw=1.0, arrow_fracs=(0.6,), head_scale=4.8)
        if code in ("u2", "u3", "u4", "u5"):
            draw_3d_gate_bar(ax, [13.5, 67.5, 2.2], [22.0, 58.0, 2.2], proj, lw=2.2)
            draw_3d_gate_bar(ax, [41.0, 72.5, 1.4], [52.0, 62.5, 1.4], proj, lw=2.2)
        if code == "u4" and res_q and "clip" in res_q:
            draw_3d_shapely(ax, sh_shape(res_q["clip"]), proj, z_fn, facecolor=CART["reserve_fill"], edgecolor=CART["reserve_edge"], lw=0.9, ls="--", zorder=7)
        pos = ax.get_position()
        fig.text(pos.x0, pos.y1 + 0.008, ltr, fontsize=FONT["panel_letter"], fontweight="bold", ha="left", va="bottom")
        fig.text(pos.x0 + 0.015, pos.y1 + 0.009, title, fontsize=6.1, ha="left", va="bottom")
        fig.text(0.5 * (pos.x0 + pos.x1), pos.y0 - 0.018, subnote, fontsize=5.1, color=INK["muted"], ha="center", va="top")

    fig.legend(handles=_measure_legend_handles(True), loc="lower center", bbox_to_anchor=(0.5, 0.006), ncol=5, fontsize=5.2, handlelength=1.3, columnspacing=0.85, frameon=False)
    save_bundle(fig, HERE / "figA1_9_lkf_measures")


# ===========================================================================
# SCENE 4: SHANGHAI BUND WATERFRONT (A1.4)
# ===========================================================================
def render_bund_all():
    sat_rgb, sat_meta = load_satellite("bund")
    ob_rgb, ob_cam, proj = load_oblique("bund")
    crop_bund = (10, 1790, 25, 1340)

    # Multi-level zone polygons in Bund Blender XYZ (X=x_mm, Y=-z_mm, Z=y_mm)
    fk_upper = ShPolygon([
        (55, 78), (82, 78), (74, -65), (82, -210), (105, -280),
        (160, -450), (132, -455), (72, -260), (54, -205), (48, -65), (55, 78)
    ])
    lower_prom_c = ShPolygon([
        (22, 85), (48, 85), (45, -65), (50, -210), (65, -270),
        (115, -445), (88, -445), (34, -260), (26, -110), (18, -20), (22, 85)
    ])
    buf_crossing_w = ShPolygon([(-42, 16), (-6, 16), (-6, -24), (-42, -24)])
    buf_chenyi = ShPolygon([(10, 18), (42, 18), (42, -32), (10, -32)])
    buf_jinniu = ShPolygon([(68, -280), (124, -440), (96, -445), (52, -295)])
    stair_boxes = [
        ("4", ShPolygon([(46, 84), (58, 84), (58, 74), (46, 74)]), 1.6),
        ("5", ShPolygon([(41, -28), (51, -28), (51, -41), (41, -41)]), 1.6),
        ("6", ShPolygon([(41, -55), (50, -55), (50, -73), (41, -73)]), 1.6),
        ("7", ShPolygon([(46, -118), (61, -118), (61, -208), (46, -208)]), 1.6),
        ("8", ShPolygon([(59, -246), (70, -246), (70, -262), (59, -262)]), 1.6),
        ("9", ShPolygon([(118, -422), (130, -422), (130, -438), (118, -438)]), 1.6),
    ]

    # --- Fig A1-10: Context & Risk Zones ---
    apply_style()
    fig = plt.figure(figsize=figure_size("full", height_mm=98))
    gs = GridSpec(1, 2, figure=fig, width_ratios=[0.46, 0.54], left=0.015, right=0.985, top=0.90, bottom=0.14, wspace=0.04)
    ax_s, ax_3 = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])

    show_satellite_base(ax_s, sat_rgb, sat_meta, extent_override=(-300, -485, 305, 125))
    add_frame_border(ax_s)
    dom = np.array([[-175, 105], [155, 105], [175, -455], [40, -455], [-25, -45], [-175, -45], [-175, 105]])
    ax_s.plot(dom[:, 0], dom[:, 1], color="#000000", lw=1.7, ls=(0, (3.0, 2.0)), zorder=8, alpha=0.65)
    ax_s.plot(dom[:, 0], dom[:, 1], color=CART["domain_box"], lw=1.0, ls=(0, (3.0, 2.0)), zorder=9)
    for code, xy, off in [
        ("P1 Nanjing W", (-175, -18), (-15, -34)),
        ("P2 North Prom.", (48, 95), (-45, 18)),
        ("P3 South Prom.", (128, -450), (-65, -15)),
    ]:
        ax_s.scatter(xy[0], xy[1], marker="D", s=16, fc="white", ec="#000000", lw=0.75, zorder=11)
        draw_halo_label(ax_s, xy[0] + off[0], xy[1] + off[1], code, color="white", fontsize=4.7, stroke=1.7, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, -78, 42, "Peace Hotel", color="white", fontsize=4.8, weight="bold", stroke=1.7, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, 14, -2, "Chen Yi\nPlaza", color="white", fontsize=4.6, stroke=1.6, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, 72, -355, "Golden Bull\nPlaza", color="white", fontsize=4.6, stroke=1.6, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, 122, -190, "Upper deck\nF–K", color=CART["domain_box"], fontsize=4.8, weight="bold", stroke=1.7, stroke_color="#000000", zorder=12)
    draw_halo_label(ax_s, 232, -140, "Huangpu River", color="#d9f0fa", fontsize=4.8, rotation=82, style="italic", stroke=1.6, stroke_color="#000000", zorder=12)
    draw_sat_scale_north(ax_s, 100, color="white", corner="br", fontsize=4.9)
    fig.text(0.015, 0.095, sat_meta["attribution"], fontsize=4.9, color=INK["muted"])

    show_oblique_base(ax_3, ob_rgb, ob_cam, lift=0.10, desat=0.08, crop=crop_bund)
    add_frame_border(ax_3)
    draw_3d_shapely(ax_3, lower_prom_c, proj, 0.25, facecolor=CART["zone_c_fill"], edgecolor=CART["zone_c_edge"], lw=0.5, zorder=3)
    draw_3d_shapely(ax_3, buf_crossing_w, proj, -0.95, facecolor=CART["zone_b_fill"], edgecolor=CART["zone_b_edge"], lw=0.6, zorder=4)
    draw_3d_shapely(ax_3, buf_chenyi, proj, 0.28, facecolor=CART["zone_b_fill"], edgecolor=CART["zone_b_edge"], lw=0.6, zorder=4)
    draw_3d_shapely(ax_3, buf_jinniu, proj, 1.25, facecolor=CART["zone_b_fill"], edgecolor=CART["zone_b_edge"], lw=0.6, zorder=4)
    draw_3d_shapely(ax_3, fk_upper, proj, 3.25, facecolor=CART["zone_a_fill"], edgecolor=CART["zone_a_edge"], lw=0.65, zorder=5)
    draw_3d_shapely(ax_3, fk_upper, proj, 3.30, facecolor=CART["blind_fill"], edgecolor=CART["blind_edge"], lw=0.9, ls=(0, (2.6, 1.6)), zorder=6)
    for sid, spoly, sz in stair_boxes:
        draw_3d_shapely(ax_3, spoly, proj, sz, facecolor=CART["zone_a_fill"], edgecolor=CART["zone_a_edge"], lw=0.7, zorder=7)
    # 25 m crossing queue spillback protection lines
    for lx in (-31.0, 26.0):
        sp = proj([[lx, 15, -0.8], [lx, -23, -0.8]])
        ax_3.plot(sp[:, 0], sp[:, 1], color="#000000", lw=1.5, zorder=10)
    # 4 Public cameras & verification sensors
    for pt in ([-2, 1, -0.7], [-2, -10, -0.7], [31, 0, 0.4], [45, -24, 0.4]):
        draw_3d_sensor(ax_3, pt, proj, kind="public", size=19)
    for pt in ([70, -100, 3.3], [98, -280, 3.3]):
        draw_3d_sensor(ax_3, pt, proj, kind="verify", size=18)

    draw_halo_label(ax_3, *proj([125, -200, 3.6]), "Upper deck F–K (A, blind zone, +3.1 m)", color=CART["blind_edge"], fontsize=4.8, weight="bold")
    draw_halo_label(ax_3, *proj([-72, 46, 36.0]), "Peace\nHotel", color="white", fontsize=4.6, stroke=1.7, stroke_color="#26323d")
    draw_callout(ax_3, proj([-20, -4, -0.8]), proj([-120, -135, 1.0]), "Nanjing/Zhongshan\ncrossing buffer (B)", color=CART["zone_b_edge"], fontsize=4.7, weight="bold")
    draw_callout(ax_3, proj([52, -165, 1.8]), proj([-18, -235, 2.0]), "Stairs 4–8 & Ramp 7 (A)", color=CART["zone_a_edge"], fontsize=4.7, weight="bold")
    draw_callout(ax_3, proj([105, -395, 1.5]), proj([12, -395, 2.0]), "Golden Bull (B)\n& Stair 9 (A)", color=CART["zone_b_edge"], fontsize=4.7, weight="bold")
    draw_oblique_north(ax_3, proj, corner_frac=(0.91, 0.87), arrow_len_frac=0.085, fontsize=4.9)

    _add_dual_headers(fig, ax_s, ax_3, "Shanghai Bund Mapbox satellite context & portals", "3D oblique model: multi-level zones (A/B/C), blind deck & sensors")
    fig.legend(handles=_zone_sensor_legend_handles(False), loc="lower center", bbox_to_anchor=(0.5, 0.008), ncol=4, fontsize=5.5, handlelength=1.35, columnspacing=1.1, frameon=False)
    save_bundle(fig, HERE / "figA1_10_bund_context_zones")

    # --- Fig A1-11: Multi-Level Bund Routes (2x2) ---
    apply_style()
    fig, axes = plt.subplots(2, 2, figsize=figure_size("full", height_mm=132))
    fig.subplots_adjust(left=0.015, right=0.985, top=0.935, bottom=0.075, hspace=0.16, wspace=0.04)
    bund_route_panels = [
        ("a", "Eastbound Nanjing E. Rd crossing & upper-deck ascent", [
            ([[-165, -20, -0.8], [-10, -8, -0.8], [32, -8, 0.3], [46, -34, 1.8], [66, -34, 3.3], [70, -110, 3.3]], CART["route_main"], "-", "Eastbound via S crossing & Ch. 5/6"),
            ([[-165, -8, -0.8], [-10, 2, -0.8], [34, -20, 0.3], [48, -125, 0.5], [54, -165, 1.8], [62, -208, 3.3], [78, -208, 3.3]], CART["route_detour"], (0, (3.2, 1.8)), "Eastbound via Ramp 7 ascent"),
        ]),
        ("b", "Westbound egress crossing from Bund & upper deck", [
            ([[72, 25, 3.3], [52, 79, 1.8], [34, 79, 0.3], [28, 6, 0.3], [-10, 4, -0.8], [-165, -8, -0.8]], CART["route_main"], "-", "Upper descent (Ch. 4/5) & N crossing"),
            ([[82, -245, 3.3], [64, -254, 1.8], [46, -254, 0.3], [32, -100, 0.3], [28, -8, 0.3], [-10, -8, -0.8], [-165, -20, -0.8]], CART["route_detour"], (0, (3.2, 1.8)), "South descent (Ch. 8) to W exit"),
        ]),
        ("c", "Lower promenade lateral flows & upper-deck F–K releases", [
            ([[35, 90, 0.3], [34, -30, 0.3], [42, -180, 0.3], [88, -360, 1.2], [116, -455, 0.3]], CART["route_main"], "-", "Lower promenade N–S background"),
            ([[138, -430, 3.3], [124, -430, 1.8], [105, -405, 1.2], [65, -260, 0.3], [34, -120, 0.3]], CART["route_detour"], (0, (3.2, 1.8)), "F–K blind-zone resident release"),
        ]),
        ("d", "Control-induced cross-level split & Stair 9 diversion", [
            ([[-145, -18, -0.8], [-2, -10, -0.8], [32, -12, 0.3], [46, -64, 1.8], [66, -64, 3.3]], CART["route_main"], "-", "S crossing E-only + Ch. 6/7 up"),
            ([[74, -34, 3.3], [46, -34, 1.8], [28, 4, 0.3], [-2, 4, -0.8], [-145, -6, -0.8]], CART["route_detour"], (0, (3.2, 1.8)), "Ch. 4/5/8 down + N crossing W-only"),
        ]),
    ]
    for ax, (ltr, title, trips) in zip(axes.flat, bund_route_panels):
        show_oblique_base(ax, ob_rgb, ob_cam, lift=0.20, desat=0.16, crop=crop_bund)
        add_frame_border(ax)
        if ltr == "c":
            draw_3d_shapely(ax, fk_upper, proj, 3.3, facecolor=CART["blind_fill"], edgecolor=CART["blind_edge"], lw=0.75, ls="--", zorder=4)
        handles = []
        for pts, col, ls, lbl in trips:
            draw_3d_route(ax, np.asarray(pts, dtype=float), proj, color=col, lw=1.35, ls=ls, arrow_fracs=(0.35, 0.72), head_scale=6.2, mark_start=True, mark_end=True)
            handles.append(Line2D([], [], color=col, ls=ls, lw=1.35, label=lbl))
        ax.legend(handles=handles, loc="lower left", fontsize=5.0, frameon=True, facecolor="white", framealpha=0.88, edgecolor="none", borderpad=0.25, handlelength=1.4)
        pos = ax.get_position()
        fig.text(pos.x0, pos.y1 + 0.008, ltr, fontsize=FONT["panel_letter"], fontweight="bold", ha="left", va="bottom")
        fig.text(pos.x0 + 0.018, pos.y1 + 0.009, title, fontsize=6.4, ha="left", va="bottom")
        draw_oblique_north(ax, proj, corner_frac=(0.92, 0.88), arrow_len_frac=0.08, fontsize=4.6)
    save_bundle(fig, HERE / "figA1_11_bund_routes")

    # --- Fig A1-12: 6 Frozen Bund Measures on 3D Oblique (2x3) ---
    apply_style()
    fig, axes = plt.subplots(2, 3, figsize=figure_size("full", height_mm=106))
    fig.subplots_adjust(left=0.012, right=0.988, top=0.925, bottom=0.095, hspace=0.22, wspace=0.03)
    ch4 = ([38, 79, 0.3], [64, 79, 3.3])
    ch5 = ([34, -34, 0.3], [64, -34, 3.3])
    ch6 = ([34, -64, 0.3], [64, -64, 3.3])
    ch7 = ([44, -125, 0.4], [66, -208, 3.3])
    ch8 = ([48, -254, 0.3], [78, -254, 3.3])
    ch9 = ([108, -430, 1.2], [140, -430, 3.3])
    cross_n = ([-30, 4, -0.8], [22, 4, 0.2])
    cross_s = ([-30, -10, -0.8], [22, -10, 0.2])

    bund_measures = [
        ("a", "$u_0$ Symmetric baseline", "u0", "Crossings 60/120 s; stairs 2-way"),
        ("b", "east40 East priority", "east40", "Crossing 40/60 s E, 20/60 s W"),
        ("c", "west40 West priority", "west40", "Crossing 20/60 s E, 40/60 s W"),
        ("d", "$u_1$ Core stair split", "u1", "Ch. 5 down-only, Ramp 7 up-only"),
        ("e", "$u_2$ Full stair organization", "u2", "4/5/8 down; 6/7 alt. 60 s up"),
        ("f", "$u_{3b}$ Stairs + split crossing", "u3b", "S cross E-only, N cross W-only"),
    ]
    for ax, (ltr, title, code, subnote) in zip(axes.flat, bund_measures):
        show_oblique_base(ax, ob_rgb, ob_cam, lift=0.22, desat=0.20, crop=(10, 1790, 90, 1290))
        add_frame_border(ax)
        if code == "u0":
            draw_3d_route(ax, list(cross_n), proj, color=CART["route_main"], lw=1.25, arrow_fracs=(0.70,), bidirectional=True, head_scale=5.2)
            draw_3d_route(ax, list(cross_s), proj, color=CART["route_main"], lw=1.25, arrow_fracs=(0.70,), bidirectional=True, head_scale=5.2)
            for ch in (ch4, ch5, ch6, ch7, ch8, ch9):
                draw_3d_route(ax, list(ch), proj, color=CART["route_main"], lw=1.15, arrow_fracs=(0.72,), bidirectional=True, head_scale=4.8)
            for lbl, pt in [("Ch.4", [78, 79, 3.5]), ("5", [82, -32, 3.5]), ("6", [82, -66, 3.5]), ("7", [84, -165, 3.5]), ("8", [95, -254, 3.5]), ("9", [156, -430, 3.5])]:
                draw_halo_label(ax, *proj(pt), lbl, color="#000000", fontsize=4.6, weight="bold", stroke=1.6)
        elif code == "east40":
            draw_3d_route(ax, list(cross_n), proj, color=CART["route_main"], lw=1.55, arrow_fracs=(0.60,), head_scale=6.2)
            draw_3d_route(ax, list(cross_s), proj, color=CART["route_main"], lw=1.55, arrow_fracs=(0.60,), head_scale=6.2)
            draw_3d_gate_bar(ax, [-6, 14, -0.8], [-6, -20, -0.8], proj, lw=2.2)
            for ch in (ch5, ch6, ch7, ch8):
                draw_3d_route(ax, list(ch), proj, color=CART["route_detour"], lw=1.0, ls=(0, (3, 1.8)), arrow_fracs=(0.72,), bidirectional=True, head_scale=4.4)
        elif code == "west40":
            draw_3d_route(ax, list(reversed(cross_n)), proj, color=CART["route_main"], lw=1.55, arrow_fracs=(0.60,), head_scale=6.2)
            draw_3d_route(ax, list(reversed(cross_s)), proj, color=CART["route_main"], lw=1.55, arrow_fracs=(0.60,), head_scale=6.2)
            draw_3d_gate_bar(ax, [10, 14, -0.8], [10, -20, -0.8], proj, lw=2.2)
            for ch in (ch5, ch6, ch7, ch8):
                draw_3d_route(ax, list(ch), proj, color=CART["route_detour"], lw=1.0, ls=(0, (3, 1.8)), arrow_fracs=(0.72,), bidirectional=True, head_scale=4.4)
        elif code == "u1":
            draw_3d_route(ax, list(cross_n), proj, color=CART["route_main"], lw=1.1, arrow_fracs=(0.70,), bidirectional=True, head_scale=4.8)
            draw_3d_route(ax, list(_offset_seg(ch5[1], ch5[0], 4.5)), proj, color=CART["route_detour"], lw=1.45, arrow_fracs=(0.55,), head_scale=5.8)
            draw_3d_route(ax, list(_offset_seg(ch7[0], ch7[1], 4.5)), proj, color=CART["route_main"], lw=1.45, arrow_fracs=(0.55,), head_scale=5.8)
            draw_3d_forbidden(ax, *_offset_seg(ch5[0], ch5[1], 4.5), proj, lw=0.95, radius_px=11.0)
            draw_3d_forbidden(ax, *_offset_seg(ch7[1], ch7[0], 4.5), proj, lw=0.95, radius_px=11.0)
        elif code in ("u2", "u3b"):
            for ch in (ch4, ch5, ch8):
                draw_3d_route(ax, list(reversed(ch)), proj, color=CART["route_detour"], lw=1.35, ls=(0, (3, 1.8)), arrow_fracs=(0.58,), head_scale=5.4)
            for ch in (ch6, ch7):
                draw_3d_route(ax, list(ch), proj, color=CART["route_main"], lw=1.38, arrow_fracs=(0.58,), head_scale=5.4)
            draw_3d_gate_bar(ax, [38, -56, 0.5], [38, -72, 0.5], proj, lw=1.9)
            draw_3d_gate_bar(ax, [46, -118, 0.5], [56, -124, 0.5], proj, lw=1.9)
            draw_3d_route(ax, list(ch9), proj, color=CART["route_main"], lw=1.1, arrow_fracs=(0.72,), bidirectional=True, head_scale=4.8)
            if code == "u3b":
                draw_3d_route(ax, list(cross_s), proj, color=CART["route_main"], lw=1.45, arrow_fracs=(0.60,), head_scale=5.8)
                draw_3d_route(ax, list(reversed(cross_n)), proj, color=CART["route_detour"], lw=1.45, arrow_fracs=(0.60,), head_scale=5.8)
                draw_3d_gate_bar(ax, [-6, 14, -0.8], [-6, -20, -0.8], proj, lw=2.1)
                draw_3d_gate_bar(ax, [10, 14, -0.8], [10, -20, -0.8], proj, lw=2.1)
            else:
                draw_3d_route(ax, list(cross_n), proj, color=CART["route_main"], lw=1.1, arrow_fracs=(0.70,), bidirectional=True, head_scale=4.8)
        pos = ax.get_position()
        fig.text(pos.x0, pos.y1 + 0.008, ltr, fontsize=FONT["panel_letter"], fontweight="bold", ha="left", va="bottom")
        fig.text(pos.x0 + 0.015, pos.y1 + 0.009, title, fontsize=6.1, ha="left", va="bottom")
        fig.text(0.5 * (pos.x0 + pos.x1), pos.y0 - 0.018, subnote, fontsize=5.1, color=INK["muted"], ha="center", va="top")

    fig.legend(handles=_measure_legend_handles(False), loc="lower center", bbox_to_anchor=(0.5, 0.006), ncol=4, fontsize=5.4, handlelength=1.4, columnspacing=1.1, frameon=False)
    save_bundle(fig, HERE / "figA1_12_bund_measures")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenes", nargs="*", default=["fzm", "itw", "lkf", "bund"])
    args = ap.parse_args()
    wanted = set(args.scenes)
    if "fzm" in wanted:
        render_fzm_all()
    if "itw" in wanted:
        render_itw_all()
    if "lkf" in wanted:
        render_lkf_all()
    if "bund" in wanted:
        render_bund_all()
    print(f"Finished Appendix 1 figures for: {sorted(wanted)}")


if __name__ == "__main__":
    main()
