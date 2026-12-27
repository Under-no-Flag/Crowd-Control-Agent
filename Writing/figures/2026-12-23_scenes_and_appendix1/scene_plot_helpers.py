"""Shared 3D-to-2D projection and Nature 2025 cartographic primitives for Paper B scenes.

Used by both main-text Figure 5-1 (`plot_fig5_1_four_scenes.py`) and the 12 symmetric
Appendix 1 figures (`plot_appendix1_figures.py`).
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, Polygon as MplPolygon
from PIL import Image
from shapely.geometry import MultiPolygon, Polygon as ShPolygon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ASSETS = HERE / "assets"
sys.path.insert(0, str(HERE.parent))

from experiment_style import NATURE_2025  # noqa: E402

# Unified Nature 2025 cartographic semantics
CART = {
    "route_main": NATURE_2025["navy"],        # #093964 primary / core movement
    "route_detour": NATURE_2025["emerald"],   # #38B082 detour / bypass / secondary
    "route_forbid": NATURE_2025["crimson"],   # #E82056 forbidden direction / hard spillback
    "gate_bar": NATURE_2025["vermilion"],     # #F1572C wave-metering / signal gate
    "reserve_fill": "#fde3a7",                # soft amber reserve / borrowed lane
    "reserve_edge": NATURE_2025["amber_text"],
    "blind_fill": (0.910, 0.125, 0.337, 0.20),
    "blind_edge": NATURE_2025["crimson"],
    "zone_a_fill": (0.035, 0.224, 0.392, 0.36),
    "zone_a_edge": NATURE_2025["navy"],
    "zone_b_fill": (0.996, 0.784, 0.306, 0.48),
    "zone_b_edge": NATURE_2025["amber_text"],
    "zone_c_fill": (0.220, 0.690, 0.510, 0.30),
    "zone_c_edge": NATURE_2025["emerald"],
    "sensor_pub": NATURE_2025["navy"],
    "sensor_ver": NATURE_2025["vermilion"],
    "domain_box": NATURE_2025["amber"],
}


def load_satellite(key: str):
    meta = json.loads((ASSETS / f"{key}_satellite_meta.json").read_text())
    rgb = np.asarray(Image.open(ASSETS / meta["image"]).convert("RGB"))
    return rgb, meta


def load_oblique(key: str):
    cam = json.loads((ASSETS / f"{key}_oblique_cam.json").read_text())
    rgb = np.asarray(Image.open(ASSETS / cam["image"]).convert("RGB"))
    rx = np.asarray(cam["proj_row_x"], dtype=float)
    ry = np.asarray(cam["proj_row_y"], dtype=float)

    def proj(pts):
        """Project Nx3 (or single 3-tuple) world (x, y, z) to pixel (px, py)."""
        arr = np.asarray(pts, dtype=float)
        single = arr.ndim == 1
        arr = np.atleast_2d(arr)
        if arr.shape[1] == 2:
            arr = np.column_stack([arr, np.zeros(len(arr))])
        ones = np.ones((len(arr), 1))
        h = np.hstack([arr, ones])
        px = h @ rx
        py = h @ ry
        out = np.column_stack([px, py])
        return out[0] if single else out

    return rgb, cam, proj


def soften_rgb(rgb: np.ndarray, lift: float = 0.26, desat: float = 0.18) -> np.ndarray:
    """Gently brighten/desaturate 3D render so overlaid crisp vector arrows dominate."""
    f = rgb.astype(np.float32) / 255.0
    if desat > 0:
        gray = (0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2])[..., None]
        f = f * (1.0 - desat) + gray * desat
    if lift > 0:
        f = f * (1.0 - lift) + lift
    return np.clip(f * 255.0, 0, 255).astype(np.uint8)


def show_oblique_base(ax, rgb: np.ndarray, cam: dict, *, lift: float = 0.0, desat: float = 0.0, crop=None):
    """Display 3D oblique render in exact pixel coordinates (origin upper-left)."""
    img = soften_rgb(rgb, lift=lift, desat=desat) if (lift > 0 or desat > 0) else rgb
    w, h = cam["width_px"], cam["height_px"]
    ax.imshow(img, extent=(0, w, h, 0), interpolation="bilinear", origin="upper", zorder=0)
    if crop is not None:
        x0, x1, y0, y1 = crop
        ax.set_xlim(x0, x1)
        ax.set_ylim(y1, y0)
    else:
        ax.set_xlim(0, w)
        ax.set_ylim(h, 0)
    ax.set_aspect("equal")
    ax.set_axis_off()
    for sp in ax.spines.values():
        sp.set_visible(False)


def show_satellite_base(ax, rgb: np.ndarray, meta: dict, *, extent_override=None):
    """Display north-up satellite image in local metric (x, y) coordinates."""
    x0, y0, x1, y1 = meta["bounds_local_m"]
    ax.imshow(rgb, extent=(x0, x1, y0, y1), interpolation="bilinear", origin="upper", zorder=0)
    if extent_override is not None:
        ex0, ey0, ex1, ey1 = extent_override
        ax.set_xlim(ex0, ex1)
        ax.set_ylim(ey0, ey1)
    else:
        ax.set_xlim(x0, x1)
        ax.set_ylim(y0, y1)
    ax.set_aspect("equal")
    ax.set_axis_off()


def add_frame_border(ax, color="#000000", lw=0.45):
    """Crisp Nature hairline bounding box around map/image sub-plates."""
    for sp in ax.spines.values():
        sp.set_visible(True)
        sp.set_color(color)
        sp.set_linewidth(lw)
    ax.set_xticks([])
    ax.set_yticks([])


def draw_3d_shapely(ax, geom, proj, z_func, *, facecolor, edgecolor="none", lw=0.6, ls="-", hatch=None, zorder=3):
    """Project a Shapely Polygon / MultiPolygon onto the 3D oblique canvas."""
    polys = [geom] if isinstance(geom, ShPolygon) else (list(geom.geoms) if isinstance(geom, MultiPolygon) else [])
    for p in polys:
        if p.is_empty or p.area < 0.05:
            continue
        coords = np.asarray(p.exterior.coords)
        zs = np.array([z_func(c[0], c[1]) for c in coords]) if callable(z_func) else np.full(len(coords), float(z_func))
        pts_px = proj(np.column_stack([coords[:, 0], coords[:, 1], zs]))
        ax.add_patch(
            MplPolygon(
                pts_px,
                closed=True,
                facecolor=facecolor,
                edgecolor=edgecolor,
                linewidth=lw,
                linestyle=ls,
                hatch=hatch,
                zorder=zorder,
            )
        )


def draw_3d_route(
    ax,
    pts_xyz,
    proj,
    *,
    color: str,
    lw: float = 1.5,
    ls="-",
    arrow_fracs=(0.55,),
    bidirectional: bool = False,
    rev_frac: float = 0.32,
    head_scale: float = 5.2,
    halo: bool = True,
    zorder: int = 8,
    mark_start: bool = False,
    mark_end: bool = False,
):
    """Draw a 3D polyline projected onto oblique pixels with crisp directional arrowheads."""
    pts_px = proj(pts_xyz)
    if len(pts_px) < 2:
        return pts_px
    line_kw = dict(color=color, lw=lw, ls=ls, solid_capstyle="round", solid_joinstyle="round", zorder=zorder)
    if halo:
        line_kw["path_effects"] = [pe.withStroke(linewidth=lw + 0.85, foreground="white", alpha=0.88)]
    ax.plot(pts_px[:, 0], pts_px[:, 1], **line_kw)

    # Arc-length parameterized sleek arrowheads along projected curve
    seg = np.hypot(np.diff(pts_px[:, 0]), np.diff(pts_px[:, 1]))
    s = np.r_[0.0, np.cumsum(seg)]
    total = s[-1]
    if total > 4.0:
        step = min(14.0, total * 0.14)
        ms = head_scale * 0.72
        arr_lw = lw * 0.45
        arr_style = "-|>,head_length=0.52,head_width=0.22"
        for frac in arrow_fracs:
            at = np.clip(total * frac, step * 0.6, total - step * 0.6)
            p0 = np.array([np.interp(at - step * 0.5, s, pts_px[:, 0]), np.interp(at - step * 0.5, s, pts_px[:, 1])])
            p1 = np.array([np.interp(at + step * 0.5, s, pts_px[:, 0]), np.interp(at + step * 0.5, s, pts_px[:, 1])])
            arr = FancyArrowPatch(
                p0,
                p1,
                arrowstyle=arr_style,
                color=color,
                lw=arr_lw,
                mutation_scale=ms,
                shrinkA=0,
                shrinkB=0,
                zorder=zorder + 1,
            )
            if halo:
                arr.set_path_effects([pe.withStroke(linewidth=arr_lw + 0.65, foreground="white", alpha=0.88)])
            ax.add_patch(arr)
        if bidirectional:
            at_b = np.clip(total * rev_frac, step * 0.6, total - step * 0.6)
            p0 = np.array([np.interp(at_b + step * 0.5, s, pts_px[:, 0]), np.interp(at_b + step * 0.5, s, pts_px[:, 1])])
            p1 = np.array([np.interp(at_b - step * 0.5, s, pts_px[:, 0]), np.interp(at_b - step * 0.5, s, pts_px[:, 1])])
            arr = FancyArrowPatch(
                p0,
                p1,
                arrowstyle=arr_style,
                color=color,
                lw=arr_lw,
                mutation_scale=ms,
                shrinkA=0,
                shrinkB=0,
                zorder=zorder + 1,
            )
            if halo:
                arr.set_path_effects([pe.withStroke(linewidth=arr_lw + 0.65, foreground="white", alpha=0.88)])
            ax.add_patch(arr)

    if mark_start:
        ax.scatter(pts_px[0, 0], pts_px[0, 1], s=18, fc="white", ec=color, lw=0.95, zorder=zorder + 2)
    if mark_end:
        ax.scatter(pts_px[-1, 0], pts_px[-1, 1], s=18, marker="s", fc=color, ec="white", lw=0.55, zorder=zorder + 2)
    return pts_px


def draw_3d_forbidden(ax, p0_xyz, p1_xyz, proj, *, lw=1.35, radius_px=15.0, zorder=10):
    """Draw crimson blocked-direction bar with compact no-entry badge."""
    pts = draw_3d_route(
        ax,
        [p0_xyz, p1_xyz],
        proj,
        color=CART["route_forbid"],
        lw=lw,
        ls=(0, (2.2, 1.5)),
        arrow_fracs=(0.75,),
        head_scale=7.0,
        zorder=zorder,
    )
    mid = 0.5 * (pts[0] + pts[-1])
    badge = Circle(mid, radius=radius_px, fc=CART["route_forbid"], ec="white", lw=0.85, zorder=zorder + 3)
    ax.add_patch(badge)
    d = radius_px * 0.55
    ax.plot([mid[0] - d, mid[0] + d], [mid[1], mid[1]], color="white", lw=1.25, solid_capstyle="butt", zorder=zorder + 4)


def draw_3d_gate_bar(ax, p0_xyz, p1_xyz, proj, *, color=None, lw=2.3, zorder=11):
    """Draw a high-visibility rigid wave-metering / signal control gate line."""
    col = color or CART["gate_bar"]
    pts = proj([p0_xyz, p1_xyz])
    ax.plot(pts[:, 0], pts[:, 1], color="white", lw=lw + 1.8, solid_capstyle="butt", zorder=zorder)
    ax.plot(pts[:, 0], pts[:, 1], color=col, lw=lw, solid_capstyle="butt", zorder=zorder + 1)


def draw_3d_sensor(ax, pt_xyz, proj, *, kind="public", size=24, zorder=12):
    """Draw public camera (white-filled navy diamond) or verification sensor (vermilion square)."""
    p = proj(pt_xyz)
    if kind == "public":
        ax.scatter(p[0], p[1], marker="D", s=size, fc="white", ec=CART["sensor_pub"], lw=0.95, zorder=zorder)
    else:
        ax.scatter(p[0], p[1], marker="s", s=size * 0.9, fc=CART["sensor_ver"], ec="white", lw=0.75, zorder=zorder)
    return p


def draw_halo_label(ax, x, y, text, *, color="#000000", fontsize=5.8, weight="normal", ha="center", va="center", stroke=1.35, stroke_color="white", zorder=15, **kw):
    """Crisp sans-serif direct label with subtle white halo (zero ugly boxed stickers)."""
    return ax.text(
        x,
        y,
        text,
        color=color,
        fontsize=fontsize,
        fontweight=weight,
        ha=ha,
        va=va,
        zorder=zorder,
        path_effects=[pe.withStroke(linewidth=stroke, foreground=stroke_color, alpha=0.90)],
        **kw,
    )


def draw_callout(ax, target_px, text_px, text, *, color="#000000", fontsize=5.0, weight="normal", ha="center", va="center", dot: bool = True, zorder=16):
    """Clean Nature-style hairline leader line + optional anchor dot + halo text."""
    ax.annotate(
        "",
        xy=target_px,
        xytext=text_px,
        arrowprops=dict(arrowstyle="-", color="white", lw=1.25, alpha=0.88, shrinkA=1, shrinkB=1),
        zorder=zorder - 2,
    )
    ax.annotate(
        "",
        xy=target_px,
        xytext=text_px,
        arrowprops=dict(arrowstyle="-", color=color, lw=0.55, shrinkA=1, shrinkB=1),
        zorder=zorder - 1,
    )
    if dot:
        ax.scatter(target_px[0], target_px[1], s=4.5, fc=color, ec="white", lw=0.35, zorder=zorder - 0.5)
    return draw_halo_label(ax, text_px[0], text_px[1], text, color=color, fontsize=fontsize, weight=weight, ha=ha, va=va, stroke=1.35, zorder=zorder)


def draw_sat_scale_north(ax, length_m: float, *, color="white", corner="br", fontsize=4.8):
    """Draw exact metric scale bar and sleek north arrow on a north-up satellite axis."""
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    w, h = x1 - x0, y1 - y0
    stroke = "#111111" if color == "white" else "white"
    if corner == "br":
        sx1 = x1 - w * 0.05
        sx0 = sx1 - length_m
        sy = y0 + h * 0.065
    else:
        sx0 = x0 + w * 0.05
        sx1 = sx0 + length_m
        sy = y0 + h * 0.065
    ax.plot([sx0, sx1], [sy, sy], color=stroke, lw=1.9, solid_capstyle="butt", zorder=18)
    ax.plot([sx0, sx1], [sy, sy], color=color, lw=1.0, solid_capstyle="butt", zorder=19)
    draw_halo_label(
        ax,
        0.5 * (sx0 + sx1),
        sy + h * 0.045,
        f"{int(length_m)} m",
        color=color,
        fontsize=fontsize,
        stroke=1.35,
        stroke_color=stroke,
        zorder=20,
    )
    # Compact sleek north arrow at upper right
    nx = x1 - w * 0.075
    ny0 = y1 - h * 0.165
    ny1 = y1 - h * 0.085
    ax.annotate(
        "",
        xy=(nx, ny1),
        xytext=(nx, ny0),
        arrowprops=dict(
            arrowstyle="-|>,head_length=0.48,head_width=0.20",
            mutation_scale=4.6,
            color=color,
            lw=0.70,
            shrinkA=0,
            shrinkB=0,
        ),
        zorder=20,
    )
    draw_halo_label(ax, nx, ny1 + h * 0.040, "N", color=color, fontsize=fontsize, weight="normal", stroke=1.35, stroke_color=stroke, zorder=20)


def draw_oblique_north(ax, proj, *, corner_frac=(0.915, 0.875), arrow_len_frac=0.062, color="#000000", fontsize=4.8):
    """Draw projected ground-plane sleek North arrow matching the 3D oblique camera orientation."""
    p0 = proj((0.0, 0.0, 0.0))
    pN = proj((0.0, 50.0, 0.0))
    vec = pN - p0
    norm = math.hypot(vec[0], vec[1])
    if norm < 1e-6:
        return
    ux, uy = vec[0] / norm, vec[1] / norm  # pixel-space unit vector pointing geographic North
    x0, x1 = ax.get_xlim()
    y1, y0 = ax.get_ylim()  # note inverted y (y1 > y0)
    cx = x0 + (x1 - x0) * corner_frac[0]
    cy = y0 + (y1 - y0) * (1.0 - corner_frac[1])
    L = min(abs(x1 - x0), abs(y1 - y0)) * arrow_len_frac
    tail = (cx - ux * L * 0.5, cy - uy * L * 0.5)
    head = (cx + ux * L * 0.5, cy + uy * L * 0.5)
    ax.annotate(
        "",
        xy=head,
        xytext=tail,
        arrowprops=dict(
            arrowstyle="-|>,head_length=0.48,head_width=0.20",
            mutation_scale=4.6,
            color=color,
            lw=0.70,
            shrinkA=0,
            shrinkB=0,
        ),
        zorder=20,
    )
    lbl_pos = (head[0] + ux * L * 0.42, head[1] + uy * L * 0.42)
    draw_halo_label(ax, lbl_pos[0], lbl_pos[1], "N", color=color, fontsize=fontsize, weight="normal", stroke=1.35, zorder=20)


def save_bundle(fig, out_stem: Path, dpi: int = 600):
    out_stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_stem.with_suffix(".png"), dpi=dpi, bbox_inches="tight", pad_inches=0.02)
    fig.savefig(out_stem.with_suffix(".pdf"), bbox_inches="tight", pad_inches=0.02)
    fig.savefig(out_stem.with_suffix(".svg"), bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)
    print(f"Saved {out_stem.name}.{{png,pdf,svg}}")
