"""Overlay pedestrian routes, observed video zones, blind zones, and rigid control zones
onto exact nadir top-down MassMotion 11.0 basemaps for the three Paper B benchmark scenes.

Exports 600-DPI PNG (with pHYs metadata), editable SVG, and TrueType-embedded PDF.
"""
from pathlib import Path
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch, Patch, Polygon
import numpy as np

THIS_DIR = Path(__file__).resolve().parent
FIGURES_DIR = THIS_DIR.parent
ROOT_DIR = FIGURES_DIR.parent.parent

sys.path.insert(0, str(FIGURES_DIR))
from experiment_style import FONT, INK, LINE, MARKER, apply_style, figure_size

# Academic palette: strictly zero red and zero purple
PALETTE = {
    "blind_fill": (0.27, 0.36, 0.45, 0.16),
    "blind_hatch": "#4a5f73",
    "blind_edge": "#3a4f63",
    "obs_fill": (0.055, 0.525, 0.465, 0.28),
    "obs_edge": "#0a695d",
    "ctrl_fill": (0.820, 0.520, 0.055, 0.30),
    "ctrl_edge": "#945900",
    "route_primary": "#0d4269",
    "route_divert": "#1e6b38",
    "node_origin": "#0d4269",
    "node_view": "#0e7469",
    "node_exit": "#1f2d38",
}

HALO_ROUTE = [pe.Stroke(linewidth=2.3, foreground="white", alpha=0.92), pe.Normal()]
HALO_DASH = [pe.Stroke(linewidth=2.1, foreground="white", alpha=0.90), pe.Normal()]


def prepare_basemap(png_path, white_blend=0.32, clamp_warm=False):
    """Load MassMotion RGB basemap, softly lift contrast for cartographic legibility,
    and clamp any warm brownish facade tint so zero red/purple hue exists anywhere.
    """
    img = plt.imread(str(png_path))[..., :3].astype(float)
    if clamp_warm:
        # Neutralize any warm brick/brown pixels (where R exceeds G) into warm sandstone/slate
        excess_r = np.maximum(0.0, img[..., 0] - (img[..., 1] * 1.06 + 0.02))
        img[..., 0] = img[..., 0] - 0.75 * excess_r
        img[..., 1] = np.clip(img[..., 1] + 0.15 * excess_r, 0.0, 1.0)
        # Also prevent any purple (both R and B > G)
        excess_rb = np.maximum(0.0, np.minimum(img[..., 0], img[..., 2]) - img[..., 1])
        img[..., 0] = img[..., 0] - 0.65 * excess_rb
    img = (1.0 - white_blend) * img + white_blend * 1.0
    return np.clip(img, 0.0, 1.0)


def make_projector(meta_scene, u_center, v_center):
    """Exact pinhole projection from 3D world (u, v, y) onto the reference target plane."""
    y_ref = meta_scene["target"][1]
    dist = meta_scene["distance_m"]

    def proj(u, v, y=None):
        if y is None:
            return u, v
        scale = dist / (dist - (y - y_ref))
        return u_center + (u - u_center) * scale, v_center + (v - v_center) * scale

    return proj


def rect_pts(u0, u1, v0, v1, proj, y):
    corners = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    return np.array([proj(u, v, y) for u, v in corners])


def add_blind_poly(ax, pts, zorder=2.5):
    ax.add_patch(Polygon(pts, closed=True, facecolor=PALETTE["blind_fill"],
                         edgecolor="none", zorder=zorder))
    ax.add_patch(Polygon(pts, closed=True, facecolor="none",
                         edgecolor=PALETTE["blind_hatch"], hatch="////",
                         linewidth=0.0, zorder=zorder + 0.05))
    ax.add_patch(Polygon(pts, closed=True, facecolor="none",
                         edgecolor=PALETTE["blind_edge"], linestyle=(0, (3.2, 2.0)),
                         linewidth=0.85, zorder=zorder + 0.1))


def add_obs_poly(ax, pts, zorder=4.2):
    ax.add_patch(Polygon(pts, closed=True, facecolor=PALETTE["obs_fill"],
                         edgecolor="white", linewidth=1.7, zorder=zorder))
    ax.add_patch(Polygon(pts, closed=True, facecolor="none",
                         edgecolor=PALETTE["obs_edge"], linewidth=1.15, zorder=zorder + 0.1))


def add_ctrl_poly(ax, pts, zorder=4.8):
    ax.add_patch(Polygon(pts, closed=True, facecolor=PALETTE["ctrl_fill"],
                         edgecolor="white", linewidth=1.7, zorder=zorder))
    ax.add_patch(Polygon(pts, closed=True, facecolor="none",
                         edgecolor=PALETTE["ctrl_edge"], linewidth=1.25, zorder=zorder + 0.1))


def draw_route(ax, pts_3d, proj, color, dashed=False, arrow_at=(0.55,), zorder=7.0):
    pts = np.array([proj(u, v, y) for u, v, y in pts_3d], dtype=float)
    lw = LINE["data"] + 0.2
    ls = (0, (3.6, 2.1)) if dashed else "solid"
    halo = HALO_DASH if dashed else HALO_ROUTE
    ax.plot(pts[:, 0], pts[:, 1], color=color, lw=lw, linestyle=ls,
            solid_capstyle="round", path_effects=halo, zorder=zorder)

    seg_lens = np.hypot(np.diff(pts[:, 0]), np.diff(pts[:, 1]))
    total = seg_lens.sum()
    if total <= 0:
        return
    cum = np.concatenate([[0.0], np.cumsum(seg_lens)])
    for frac in arrow_at:
        d = frac * total
        idx = min(len(seg_lens) - 1, max(0, int(np.searchsorted(cum, d) - 1)))
        seg_l = seg_lens[idx]
        if seg_l < 1e-6:
            continue
        t = (d - cum[idx]) / seg_l
        p_mid = pts[idx] + t * (pts[idx + 1] - pts[idx])
        unit = (pts[idx + 1] - pts[idx]) / seg_l
        span = min(2.2, 0.38 * seg_l)
        arr = FancyArrowPatch(
            p_mid - unit * span, p_mid + unit * span,
            arrowstyle="-|>,head_length=3.8,head_width=2.3",
            color=color, lw=lw, zorder=zorder + 0.3
        )
        arr.set_path_effects([pe.Stroke(linewidth=2.2, foreground="white", alpha=0.92), pe.Normal()])
        ax.add_patch(arr)


def callout(ax, text, xy, xytext, color=None, zorder=10):
    color = color or INK["text"]
    ax.annotate(
        text, xy=xy, xytext=xytext,
        ha="center", va="center", fontsize=FONT["note"], color=color,
        bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor=INK["rule"],
                  linewidth=0.45, alpha=0.93),
        arrowprops=dict(arrowstyle="-", color=INK["text"], lw=0.6, shrinkA=1, shrinkB=1),
        zorder=zorder
    )


def style_axes(ax, xlim, ylim, title, xlabel, ylabel):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal", adjustable="box")
    ax.set_title(title, fontsize=FONT["panel"], fontweight="normal", loc="left", pad=5)
    ax.set_xlabel(xlabel, fontsize=FONT["axis"])
    ax.set_ylabel(ylabel, fontsize=FONT["axis"])
    for spine in ("top", "right", "bottom", "left"):
        ax.spines[spine].set_visible(True)
        ax.spines[spine].set_color(INK["axis"])
        ax.spines[spine].set_linewidth(0.65)


def draw_station(ax, meta):
    """Panel (a): Double-ended rail transit hub on MassMotion nadir basemap.

    Camera up = [0, 0, -1]: X runs [-74, +74] left-to-right; Z runs -24.8 (top) to +24.8 (bottom).
    """
    img = prepare_basemap(THIS_DIR / meta["image"], white_blend=0.14, clamp_warm=True)
    extent = [-74.0, 74.0, 24.8, -24.8]
    ax.imshow(img, origin="upper", extent=extent, zorder=1, interpolation="bilinear")
    style_axes(
        ax, xlim=(-74.0, 74.0), ylim=(24.8, -24.8),
        title="(a) Double-ended rail transit hub (MassMotion top-down view: lower platforms 0 m & upper halls +5.0 m)",
        xlabel="Longitudinal coordinate X (m, West to East)",
        ylabel="Transverse Z (m)"
    )
    proj = make_projector(meta, 0.0, 0.0)

    # Lower-level blind zones (y = 0 m): North/South platforms, 4 cross-passages, central concourse
    add_blind_poly(ax, rect_pts(-32, 32, 8, 15, proj, 0.0))
    add_blind_poly(ax, rect_pts(-32, 32, -15, -8, proj, 0.0))
    add_blind_poly(ax, rect_pts(-32, 32, -5, 5, proj, 0.0))
    for sign in (-1, 1):
        for px in (-20, 20):
            add_blind_poly(ax, rect_pts(px - 2.1, px + 2.1, 4.15 * sign, 8.85 * sign, proj, 0.0))

    # Upper-level zones (+5.0 m) & Stairs (avg y = 2.5 m)
    for s in (-1, 1):
        # Unobserved stair-top hall strip |X| in [44, 50]
        add_blind_poly(ax, rect_pts(44 * s, 50 * s, -7, 7, proj, 5.0))
        # Observed video counting ROI |X| in [50, 56], Z in [-7, 7] (84 m^2)
        add_obs_poly(ax, rect_pts(50 * s, 56 * s, -7, 7, proj, 5.0))
        # Stair bottleneck & u4 inflow metering |X| in [31.15, 44.85], Z in [-2.5, 2.5]
        add_ctrl_poly(ax, rect_pts(31.15 * s, 44.85 * s, -2.5, 2.5, proj, 2.5))
        # Reserve gate lane control (Z = +0.95 -> lower gate lane in this view)
        add_ctrl_poly(ax, rect_pts(56.15 * s, 60.85 * s, 0.35, 1.85, proj, 5.0))
        # Street exit portal marker
        ex, ez = proj(67.6 * s, 0.0, 5.0)
        ax.plot(ex, ez, marker="s", ms=MARKER["size"] + 0.9,
                mfc=PALETTE["node_exit"], mec="white", mew=0.65, zorder=8.5)

    # Alighting door origins (y = 0 m)
    for sign in (-1, 1):
        for cx in (-24, -8, 8, 24):
            for dx in (-3.5, 3.5):
                ox, oz = proj(cx + dx, 14.8 * sign, 0.0)
                ax.plot(ox, oz, marker="o", ms=MARKER["size"] + 0.2,
                        mfc=PALETTE["node_origin"], mec="white", mew=0.5, zorder=8)

    # Primary pedestrian routes (MainLane is at Z = -0.95 -> upper lane)
    draw_route(ax, [(-20, -13.5, 0), (-20, -1.2, 0), (-31.2, -0.8, 0), (-50, -0.95, 5), (-67.0, -0.95, 5)],
               proj, PALETTE["route_primary"], arrow_at=(0.24, 0.62, 0.88))
    draw_route(ax, [(-20, 13.5, 0), (-20, 1.2, 0), (-31.2, 0.5, 0)],
               proj, PALETTE["route_primary"], arrow_at=(0.48,))
    draw_route(ax, [(20, -13.5, 0), (20, -1.2, 0), (31.2, -0.8, 0), (50, -0.95, 5), (67.0, -0.95, 5)],
               proj, PALETTE["route_primary"], arrow_at=(0.24, 0.62, 0.88))
    draw_route(ax, [(20, 13.5, 0), (20, 1.2, 0), (31.2, 0.5, 0)],
               proj, PALETTE["route_primary"], arrow_at=(0.48,))
    draw_route(ax, [(-8, -13.5, 0), (-8, -6.5, 0), (-20, -6.5, 0)],
               proj, PALETTE["route_primary"], arrow_at=(0.55,))
    draw_route(ax, [(8, 13.5, 0), (8, 6.5, 0), (20, 6.5, 0)],
               proj, PALETTE["route_primary"], arrow_at=(0.55,))

    # Controlled reserve-gate diversion routes (ReserveLane at Z = +0.95 -> lower lane)
    for s in (-1, 1):
        draw_route(ax, [(51.5 * s, 0.1, 5), (55.5 * s, 1.05, 5), (61.5 * s, 1.05, 5), (67.0 * s, 0.3, 5)],
                   proj, PALETTE["route_divert"], dashed=True, arrow_at=(0.56,))

    # Labels in clean white corners (remember top is Z = -24.8, bottom is Z = +24.8)
    ax.text(0, -21.8, "Train carriages & alighting doors (blind zone, 0 m)",
            ha="center", va="center", fontsize=FONT["note"], color=INK["text"],
            bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.86), zorder=9)
    ax.text(0, 0.0, "Central concourse & 4 passages\n(blind zone: stock & OD split $\\alpha_{\\mathrm{W}}$)",
            ha="center", va="center", fontsize=FONT["note"], color=INK["text"],
            bbox=dict(boxstyle="round,pad=0.16", facecolor="white", edgecolor=INK["rule"], lw=0.4, alpha=0.92), zorder=9)

    callout(ax, "West cam ROI\n(84 m$^2$, lag 2 s)", xy=proj(-53, -7, 5), xytext=(-52.5, -16.2),
            color=PALETTE["obs_edge"])
    callout(ax, "East cam ROI\n(84 m$^2$, lag 2 s)", xy=proj(53, -7, 5), xytext=(52.5, -16.2),
            color=PALETTE["obs_edge"])
    callout(ax, "Stair & $u_4$ metering\n(cap. 170 ped/min)", xy=proj(-38, 2.5, 2.5), xytext=(-47.5, 16.8),
            color=PALETTE["ctrl_edge"])
    callout(ax, "$u_1$–$u_3, u_5$: Reserve\ngate control (+5.0 m)", xy=proj(58.5, 1.6, 5), xytext=(51.5, 16.8),
            color=PALETTE["ctrl_edge"])
    ax.text(-64.6, 4.3, "West\nexit", ha="center", va="center", fontsize=FONT["note"], color=INK["text"])
    ax.text(64.6, 4.3, "East\nexit", ha="center", va="center", fontsize=FONT["note"], color=INK["text"])


def draw_gorge(ax, meta):
    """Panel (b): Narrow-bridge scenic loop on MassMotion nadir basemap.

    Camera up = [0, 0, +1]: X runs +44.0 (left, FallsDeck) to -59.0 (right, EntryPlaza);
    Z runs -17.0 (bottom) to +34.5 (top, Waterfall & Ridge Return Trail).
    """
    img = prepare_basemap(THIS_DIR / meta["image"], white_blend=0.38, clamp_warm=True)
    extent = [44.0, -59.0, -17.0, 34.5]
    ax.imshow(img, origin="upper", extent=extent, zorder=1, interpolation="bilinear")
    style_axes(
        ax, xlim=(44.0, -59.0), ylim=(-17.0, 34.5),
        title="(b) Narrow-bridge scenic loop (MassMotion top-down view: bridge & deck +4.0 m, ridge return +8.0 m)",
        xlabel="Longitudinal coordinate X (m, Viewing deck +X to Entrance plaza -X)",
        ylabel="Transverse Z (m)"
    )
    proj = make_projector(meta, -7.5, 8.75)

    # Blind zones: EntryPlaza [-54,-35]x[-10,12], FallsDeck [22,34]x[-5,12] & [17,22] outside mouth,
    # RidgeTrail [-43,32]x[24,28] (y=8m), and both stairs (avg y=6m)
    add_blind_poly(ax, rect_pts(-54, -35, -10, 12, proj, 4.0))
    add_blind_poly(ax, rect_pts(17, 34, -5, 12, proj, 4.0))
    add_blind_poly(ax, rect_pts(-43, 32, 24, 28, proj, 8.0))
    for sx in (26.6, -39.4):
        add_blind_poly(ax, rect_pts(sx - 1.6, sx + 1.6, 11.05, 24.95, proj, 6.0))

    # Control zones: EntryGate [-35.9, -30.1]x[-1.6, 1.6], TimberBridge [-19.9, 17.9]x[-1.35, 1.35]
    add_ctrl_poly(ax, rect_pts(-35.9, -30.1, -1.75, 1.75, proj, 4.0))
    g0, g1 = proj(-33.0, -2.4, 4.0), proj(-33.0, 2.4, 4.0)
    ax.plot([g0[0], g1[0]], [g0[1], g1[1]], color=PALETTE["ctrl_edge"], lw=1.7, zorder=5.6)
    add_ctrl_poly(ax, rect_pts(-19.9, 17.9, -1.35, 1.35, proj, 4.0), zorder=3.8)

    # 7 Observed camera zones: West mouth [-25,-20]x[-2,2], 5 bridge cells, East mouth [17,22]x[-2,2]
    add_obs_poly(ax, rect_pts(-25, -20, -2.0, 2.0, proj, 4.0), zorder=4.6)
    for c_edge in (-12.5, -7.5, -2.5, 2.5, 7.5):
        add_obs_poly(ax, rect_pts(c_edge, c_edge + 5.0, -1.0, 1.0, proj, 4.0), zorder=4.6)
    add_obs_poly(ax, rect_pts(17, 22, -2.0, 2.0, proj, 4.0), zorder=4.6)

    # Origin, Exit, and 12 Viewing Photo Spots
    ox, oz = proj(-48.0, 0.2, 4.0)
    ex, ez = proj(-51.0, 6.8, 4.0)
    ax.plot(ox, oz, marker="o", ms=MARKER["size"] + 0.9,
            mfc=PALETTE["node_origin"], mec="white", mew=0.65, zorder=8.5)
    ax.plot(ex, ez, marker="s", ms=MARKER["size"] + 0.9,
            mfc=PALETTE["node_exit"], mec="white", mew=0.65, zorder=8.5)
    for vz in (-2.0, 1.5, 5.0, 8.5):
        for vx in (23.0, 26.8, 30.6):
            px, pz = proj(vx, vz, 4.0)
            ax.plot(px, pz, marker="D", ms=MARKER["size"] + 0.1,
                    mfc=PALETTE["node_view"], mec="white", mew=0.45, zorder=7.5)

    # Pedestrian routes:
    # 1) Primary inbound (EntryPlaza right -> FallsDeck left) & two-way bridge return
    draw_route(ax, [(-47.5, 0.4, 4), (-33.0, 0.45, 4), (-19.5, 0.45, 4), (18.5, 0.45, 4), (26.5, 2.5, 4)],
               proj, PALETTE["route_primary"], arrow_at=(0.22, 0.58, 0.88))
    draw_route(ax, [(22.5, -0.55, 4), (-19.5, -0.55, 4), (-34.5, -0.55, 4), (-44.0, 3.8, 4), (-50.5, 6.6, 4)],
               proj, PALETTE["route_primary"], arrow_at=(0.35, 0.78))
    # 2) Controlled one-way loop return via Elevated Ridge Trail (+8.0 m, left -> top -> right)
    draw_route(ax, [(26.6, 7.5, 4), (26.6, 26.0, 8), (-39.4, 26.0, 8), (-39.4, 9.2, 4), (-50.4, 6.8, 4)],
               proj, PALETTE["route_divert"], dashed=True, arrow_at=(0.16, 0.52, 0.84))

    # Crisp pill annotations placed in open terrain/water bands (remember left is +44, right is -59)
    ax.text(-4.0, 31.2, "Elevated ridge return trail (+8.0 m, blind zone; activated under $u_1, u_5$ loop)",
            ha="center", va="center", fontsize=FONT["note"], color=PALETTE["route_divert"],
            bbox=dict(boxstyle="round,pad=0.16", facecolor="white", edgecolor=INK["rule"], lw=0.4, alpha=0.93), zorder=9)
    callout(ax, "Viewing deck blind zone\n(12 spots, unknown $\\tau_{\\mathrm{rem}}$)",
            xy=proj(27.5, -5.0, 4), xytext=(28.5, -12.4), color=INK["text"])
    callout(ax, "Return stair\nbottleneck", xy=proj(26.6, 14.0, 6), xytext=(13.5, 18.2), color=INK["text"])
    callout(ax, "$u_1, u_5$: Bridge one-way\n(38 m $\\times$ 2 m)",
            xy=proj(-6.0, 1.35, 4), xytext=(-14.5, 9.8), color=PALETTE["ctrl_edge"])
    callout(ax, "7 observed camera zones\n(5 bridge cells + 2 bridgeheads)",
            xy=proj(-2.5, -1.0, 4), xytext=(-5.0, -12.4), color=PALETTE["obs_edge"])
    callout(ax, "$u_2$–$u_5$: Entry metering\n(rate $c$, duration $T$)",
            xy=proj(-33.0, 1.75, 4), xytext=(-24.5, 18.2), color=PALETTE["ctrl_edge"])
    callout(ax, "Entrance plaza blind\n($Q_{\\max}=95$ ped)",
            xy=proj(-44.0, -9.5, 4), xytext=(-43.5, -13.2), color=INK["text"])
    ax.text(-48.5, -2.3, "Inflow", ha="center", va="top", fontsize=FONT["note"], color=PALETTE["node_origin"],
            bbox=dict(boxstyle="round,pad=0.10", facecolor="white", edgecolor="none", alpha=0.86), zorder=9)
    ax.text(-51.5, 9.0, "Exit", ha="center", va="bottom", fontsize=FONT["note"], color=INK["text"],
            bbox=dict(boxstyle="round,pad=0.10", facecolor="white", edgecolor="none", alpha=0.86), zorder=9)


def draw_bund(ax, meta):
    """Panel (c): Shanghai Bund 3D waterfront network on MassMotion nadir basemap.

    Camera up = [1, 0, 0]: Horizontal u = Z in [-22, 286] (North -> South);
    Vertical v = X in [-42, 112] (City/Nanjing E. Rd -> Huangpu River).
    """
    layout = json.loads((ROOT_DIR / "config/geometry/bund_behavior_layout.json").read_text(encoding="utf8"))
    img = prepare_basemap(THIS_DIR / meta["image"], white_blend=0.38, clamp_warm=True)
    extent = [-22.0, 286.0, -42.0, 112.0]
    ax.imshow(img, origin="upper", extent=extent, zorder=1, interpolation="bilinear")
    style_axes(
        ax, xlim=(-22.0, 286.0), ylim=(-42.0, 112.0),
        title="(c) Shanghai Bund 3D waterfront network (MassMotion top-down view: street -1.0 m to platform +3.1 m)",
        xlabel="Waterfront longitudinal coordinate Z (m, North to South)",
        ylabel="Cross-section X (m)"
    )
    proj = make_projector(meta, 132.0, 35.0)

    # Exact scalloped MainPlatform blind-zone polygon + Lower Promenade & Street approach blind zones
    mp = next(f for f in layout["network"]["floors"] if f["name"] == "MainPlatform")["polygon"]
    mp_polys = mp["coordinates"] if mp["type"] == "MultiPolygon" else [mp["coordinates"]]
    for poly in mp_polys:
        pts_xz = np.asarray(poly[0], dtype=float)
        if pts_xz[:, 1].max() < -20 or pts_xz[:, 1].min() > 285:
            continue
        pts_proj = np.array([proj(p[1], p[0], 3.11) for p in pts_xz])
        add_blind_poly(ax, pts_proj, zorder=2.2)
    add_blind_poly(ax, rect_pts(22, 104, 27, 44, proj, 0.13))
    add_blind_poly(ax, rect_pts(-8, 24, -30, -3, proj, -1.04))

    # Connections from exact model polygons: Ch. 5, Ch. 6, Ch. 7 Ramp, Ch. 8
    for conn in layout["network"]["connections"]:
        cname = conn["name"]
        if not any(k in cname for k in ("Stair05", "Stair06", "Ramp07", "Stair08")):
            continue
        pts_xz = np.asarray(conn["polygon"]["coordinates"][0], dtype=float)
        pts_proj = np.array([proj(p[1], p[0], 1.6) for p in pts_xz])
        if "Ramp07" in cname or "Stair06" in cname:
            add_ctrl_poly(ax, pts_proj, zorder=4.6)
        else:
            add_blind_poly(ax, pts_proj, zorder=3.6)

    # Observed video zones: r = 12 m around BC_Channel07Low & BC_Channel07High
    for pname in ("BC_Channel07Low", "BC_Channel07High"):
        px, py, pz = layout["portals"][pname]["position"]
        cz, cx = proj(pz, px, py)
        ax.add_patch(Circle((cz, cx), radius=12.0, facecolor=PALETTE["obs_fill"],
                            edgecolor="white", lw=1.7, zorder=4.8))
        ax.add_patch(Circle((cz, cx), radius=12.0, facecolor="none",
                            edgecolor=PALETTE["obs_edge"], lw=1.2, zorder=4.9))

    # Control gate bars at Ch. 7 lower/upper throats and Ch. 6 stair throats
    for gz, gx, gy in ((119.1, 48.2, 0.13), (208.0, 59.2, 3.11), (72.7, 45.5, 0.13), (55.5, 45.6, 3.11)):
        p0, p1 = proj(gz, gx - 4.2, gy), proj(gz, gx + 4.2, gy)
        ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=PALETTE["ctrl_edge"], lw=1.8, zorder=5.6)

    # Origins, Viewing Spots, and Exits
    origins = [(13.0, -21.0, -1.04), (101.0, 36.0, 0.13), (144.0, 65.0, 3.11), (218.5, 71.0, 3.11)]
    views = [(38.9, 62.9, 3.11), (145.0, 74.0, 3.11), (251.0, 82.0, 3.11)]
    exits = [(6.0, 35.0, 0.13), (100.0, 38.0, 0.13), (170.0, 44.0, 0.13), (268.0, 88.0, 3.11)]

    for oz, ox, oy in origins:
        pz, px = proj(oz, ox, oy)
        ax.plot(pz, px, marker="o", ms=MARKER["size"] + 0.9,
                mfc=PALETTE["node_origin"], mec="white", mew=0.65, zorder=8.5)
    for vz, vx, vy in views:
        pz, px = proj(vz, vx, vy)
        ax.plot(pz, px, marker="D", ms=MARKER["size"] + 0.5,
                mfc=PALETTE["node_view"], mec="white", mew=0.55, zorder=8.5)
    for ez, ex, ey in exits:
        pz, px = proj(ez, ex, ey)
        ax.plot(pz, px, marker="s", ms=MARKER["size"] + 0.9,
                mfc=PALETTE["node_exit"], mec="white", mew=0.65, zorder=8.5)

    # Primary pedestrian routes (u0)
    draw_route(ax, [(13, -21, -1.0), (16, 18, 0.1), (29, 34, 0.1), (41, 52, 3.1), (39, 62, 3.1)],
               proj, PALETTE["route_primary"], arrow_at=(0.35, 0.78))
    draw_route(ax, [(101, 36, 0.1), (119, 48.2, 0.1), (163, 53.5, 1.6), (208, 59.2, 3.1), (250, 81, 3.1)],
               proj, PALETTE["route_primary"], arrow_at=(0.35, 0.78))
    draw_route(ax, [(218, 71, 3.1), (208, 61, 3.1), (150, 73, 3.1)],
               proj, PALETTE["route_primary"], arrow_at=(0.55,))
    draw_route(ax, [(145, 73, 3.1), (206, 58, 3.1), (155, 52, 1.6), (119, 47, 0.1), (170, 44, 0.1)],
               proj, PALETTE["route_primary"], arrow_at=(0.28, 0.82))

    # Controlled cross-channel rerouting / loop (Ch. 7 -> Ch. 6)
    draw_route(ax, [(145, 72, 3.1), (96, 66, 3.1), (56, 46.5, 3.1), (72.5, 44.5, 0.1), (99, 38, 0.1)],
               proj, PALETTE["route_divert"], dashed=True, arrow_at=(0.32, 0.76))
    draw_route(ax, [(115, 44, 0.1), (88, 36, 0.1), (72.5, 45.5, 0.1), (56, 47.5, 3.1), (42, 62, 3.1)],
               proj, PALETTE["route_divert"], dashed=True, arrow_at=(0.38, 0.82))

    # High-contrast annotations cleanly positioned in river, road, and building bands
    ax.text(32, 101.0, "Huangpu River", ha="center", va="center", fontsize=FONT["note"],
            color=INK["text"], bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.82), zorder=9)
    ax.text(178, 101.0, "Upper viewing platform (+3.1 m, 5 m $\\times$ 5 m grid & blind dwell)",
            ha="center", va="center", fontsize=FONT["note"], color=INK["text"],
            bbox=dict(boxstyle="round,pad=0.16", facecolor="white", edgecolor=INK["rule"], lw=0.4, alpha=0.92), zorder=9)
    ax.text(158, 12.5, "Zhongshan E. 1st Rd", ha="center", va="center", fontsize=FONT["note"],
            color=INK["text"], bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.82), zorder=9)

    callout(ax, "Ch. 5 stair\n(blind)", xy=proj(34, 46, 1.6), xytext=(-1, 86),
            color=PALETTE["blind_edge"])
    callout(ax, "$u_5$: Ch. 6 stair\n(down-only / reopen)", xy=proj(64, 43, 1.6), xytext=(64, 11),
            color=PALETTE["ctrl_edge"])
    callout(ax, "Nanjing E. Rd\ninflow (-1.0 m)", xy=proj(13, -21, -1.0), xytext=(54, -27),
            color=PALETTE["node_origin"])
    callout(ax, "Ch. 7 lower ROI\n($r=12$ m, lag 2 s)", xy=proj(119.1, 48.2, 0.13), xytext=(121, -27),
            color=PALETTE["obs_edge"])
    callout(ax, "$u_1$–$u_4$: Ch. 7 ramp\n(metering / one-way)", xy=proj(163, 53.5, 1.6), xytext=(187, -27),
            color=PALETTE["ctrl_edge"])
    callout(ax, "Ch. 7 upper ROI\n($r=12$ m, lag 2 s)", xy=proj(208.0, 59.2, 3.11), xytext=(252, -25),
            color=PALETTE["obs_edge"])
    callout(ax, "Ch. 8 stair\n(blind)", xy=proj(254, 64, 1.6), xytext=(261, 25),
            color=PALETTE["blind_edge"])


def main():
    meta_all = json.loads((THIS_DIR / "basemaps_meta.json").read_text(encoding="utf8"))["scenes"]

    apply_style()
    fig = plt.figure(figsize=figure_size("full", height_mm=236))
    gs = fig.add_gridspec(
        3, 1,
        height_ratios=[1.00, 1.45, 1.48],
        left=0.082, right=0.985, top=0.968, bottom=0.092, hspace=0.33
    )

    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[1, 0])
    ax_c = fig.add_subplot(gs[2, 0])

    draw_station(ax_a, meta_all["station"])
    draw_gorge(ax_b, meta_all["gorge"])
    draw_bund(ax_c, meta_all["bund"])

    legend_handles = [
        Patch(facecolor=PALETTE["obs_fill"], edgecolor=PALETTE["obs_edge"], lw=1.15,
              label="Observed video zone"),
        Patch(facecolor=PALETTE["blind_fill"], edgecolor=PALETTE["blind_edge"],
              hatch="////", linestyle="--", lw=0.85, label="Blind zone (latent states)"),
        Patch(facecolor=PALETTE["ctrl_fill"], edgecolor=PALETTE["ctrl_edge"], lw=1.25,
              label="Rigid control / gated zone"),
        Line2D([0], [0], color=PALETTE["route_primary"], lw=LINE["data"] + 0.25,
               label="Primary route ($u_0$)"),
        Line2D([0], [0], color=PALETTE["route_divert"], lw=LINE["data"] + 0.2, linestyle=(0, (3.6, 2.1)),
               label="Diversion / loop route"),
        Line2D([0], [0], marker="o", linestyle="None", markersize=MARKER["size"] + 1.3,
               markerfacecolor=PALETTE["node_origin"], markeredgecolor="white", label="Origin / alighting"),
        Line2D([0], [0], marker="D", linestyle="None", markersize=MARKER["size"] + 0.9,
               markerfacecolor=PALETTE["node_view"], markeredgecolor="white", label="Viewing dwell spot"),
        Line2D([0], [0], marker="s", linestyle="None", markersize=MARKER["size"] + 1.3,
               markerfacecolor=PALETTE["node_exit"], markeredgecolor="white", label="Exit portal"),
    ]
    fig.legend(
        handles=legend_handles, loc="lower center", bbox_to_anchor=(0.50, 0.006),
        ncol=4, frameon=False, fontsize=FONT["body"],
        handlelength=1.85, columnspacing=0.95, handletextpad=0.42
    )

    out_base = THIS_DIR / "three_scenes_setup"
    fig.savefig(out_base.with_suffix(".png"), dpi=600, facecolor="white")
    fig.savefig(out_base.with_suffix(".svg"), facecolor="white")
    fig.savefig(out_base.with_suffix(".pdf"), facecolor="white")
    plt.close(fig)
    print(f"Exported MassMotion-basemap figure: {out_base}.png (600 DPI), .svg, .pdf")


if __name__ == "__main__":
    main()
