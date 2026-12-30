"""Shared visual constants and journal-grade Matplotlib primitives.

Preserves backward compatibility with existing scripts (``STYLE_PATH``, ``FONT``,
``LINE``, ``MARKER``, ``INK``, ``WIDTH_MM``, ``NATURE_2025``, ``FILL_PALETTE``,
``PALETTE``, ``SEMANTIC``, ``CONCEPT_PALETTE``, ``BASEMAP``, ``apply_style``,
``figure_size``, ``save_figure_bundle``) while enforcing the unified v2 editorial
journal specification:
- harmonious desaturated print tones (steel blue, muted sage-slate, terracotta,
  warm ochre, neutral slate) — banning heavy black-navy + vivid emerald pairs;
- medium-to-light Tier-2 area fills (CR >= 6.5:1 against #000000) so 100% of
  labels inside bars, stacked segments, timelines, and heatmaps stay pure black;
- zero white marker halos on line plots and zero white borders on vector arrows;
- 1:1 physical journal widths (89 / 140 / 183 mm) with Arial + custom Arial math.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Polygon as MplPolygon
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np

STYLE_PATH = Path(__file__).with_name("experiment.mplstyle")
FONT = {"heading": 8.5, "panel": 7.0, "panel_letter": 8.5, "axis": 7.0, "body": 6.8, "tick": 6.5, "note": 6.1}
LINE = {"data": 1.25, "interval": 1.05, "cap": 0.65, "zero": 0.55, "axis": 0.50, "grid": 0.35}
MARKER = {"size": 3.4, "edge": 0.0, "hollow_edge": 0.85}
INK = {
    "text": "#000000",
    "muted": "#4e555b",
    "axis": "#000000",
    "zero": "#5c646b",
    "grid": "#e8ebee",
    "band": "#f3f5f6",
    "rule": "#cfd5da",
}
WIDTH_MM = {"single": 89, "medium": 140, "full": 183}

# Tier-1 Stroke & Marker Palette (harmonious desaturated editorial journal hues;
# marks only — NEVER prose text, NEVER white halos on line markers).
JOURNAL_STROKE = {
    "blue": "#2c5e8a",         # primary / hero / active control (steel blue)
    "sage": "#4d7c6f",         # secondary / alternative / mitigation (muted sage-slate)
    "terracotta": "#b84a3e",   # alert / risk / degradation (muted brick-terracotta)
    "ochre": "#c4882e",        # warning / secondary competitor (warm editorial ochre)
    "ochre_dark": "#8c611e",   # high-contrast ochre stroke for thin lines/markers
    "rust": "#cc7043",         # auxiliary warm baseline
    "charcoal": "#4e555b",     # neutral / status quo / reference baseline
    "steel": "#6b8cae",        # auxiliary cool series
    "mauve": "#8b6d88",        # muted dusty mauve (only when >5 data series)
}

# Tier-2 Area-Fill Palette: medium-to-light desaturated editorial fills.
# Every fill guarantees WCAG 2.1 contrast >= 6.5:1 against pure black (#000000),
# eliminating white text inside bars, stacked segments, timelines, and heatmaps.
JOURNAL_FILL = {
    "blue": "#6c94bc",          # primary bar / Direct C1 (CR vs black = 6.6:1)
    "blue_soft": "#9bb9d6",     # secondary blue (CR = 10.3:1)
    "blue_light": "#bfd5e8",    # Conditional C1 / light blue (CR = 13.9:1)
    "blue_tint": "#eaf0f6",     # whisper steel-blue highlight / rule shading
    "sage": "#96b5a3",          # Feasible C2 / muted sage (CR = 9.4:1; zero vivid green)
    "sage_tint": "#e7f0eb",     # ultra-soft sage wash (use sparingly; prefer sand_tint/blue_tint)
    "sand": "#e5c687",          # warm sand-ochre / infeasible no-deg (CR = 12.8:1)
    "sand_tint": "#f4ece0",     # whisper warm-sand highlight / control-phase band
    "rose": "#d88d84",          # muted terracotta-rose / degradation (CR = 8.1:1)
    "rose_soft": "#e7b7b0",     # soft dusty rose (CR = 11.8:1)
    "rose_tint": "#f4e4e1",     # restrained blush blind-zone fill
    "slate": "#b0b8bf",         # neutral mid fill (CR = 10.5:1)
    "slate_light": "#e2e6ea",   # status quo / recovery / neutral bar (CR = 16.7:1)
    "slate_pale": "#f3f5f6",    # whisper grey cell / stress band
    "bar_edge": "#3a4045",      # optional hairline edge when needed (prefer edgecolor='none')
}

# Luminous mid-high-lightness overlay strokes for shaded grey 3D renders
# (background L ~ 0.10-0.40), avoiding dark muddiness without white casings.
JOURNAL_3D_OVERLAY = {
    "blue": "#4a9ae8",
    "sage": "#6ec0a3",
    "ochre": "#e6b84d",
    "terracotta": "#d97268",
}

# Backward-compatible aliases mapped to the unified v2 editorial palette.
NATURE_2025 = {
    "navy": JOURNAL_STROKE["blue"],
    "emerald": JOURNAL_STROKE["sage"],
    "crimson": JOURNAL_STROKE["terracotta"],
    "amber": JOURNAL_STROKE["ochre"],
    "amber_text": JOURNAL_STROKE["ochre_dark"],
    "vermilion": JOURNAL_STROKE["rust"],
    "charcoal": JOURNAL_STROKE["charcoal"],
    "sky": JOURNAL_STROKE["steel"],
    "magenta": JOURNAL_STROKE["mauve"],
}

FILL_PALETTE = {
    "navy": JOURNAL_FILL["blue"],
    "navy_soft": JOURNAL_FILL["blue_soft"],
    "navy_light": JOURNAL_FILL["blue_light"],
    "navy_tint": JOURNAL_FILL["blue_tint"],
    "teal": JOURNAL_FILL["sage"],
    "teal_tint": JOURNAL_FILL["sage_tint"],
    "crimson": JOURNAL_FILL["rose"],
    "crimson_soft": JOURNAL_FILL["rose_soft"],
    "crimson_tint": JOURNAL_FILL["rose_tint"],
    "amber": JOURNAL_FILL["sand"],
    "amber_tint": JOURNAL_FILL["sand_tint"],
    "slate": JOURNAL_FILL["slate"],
    "slate_light": JOURNAL_FILL["slate_light"],
    "slate_pale": JOURNAL_FILL["slate_pale"],
    "bar_edge": JOURNAL_FILL["bar_edge"],
}

# Purely symbolic Method & Conceptual Schematic palette (strictly zero-red, zero-purple).
CONCEPT_PALETTE = {
    "navy": "#2c5e8a",          # primary / tight envelope / isolated hierarchical set
    "navy_fill": "#c7d9ea",     # soft steel-blue fill (black text CR > 13:1)
    "navy_pale": "#edf3f8",     # whisper blue tint
    "teal": "#4d7c6f",          # invertible branch / two-sided consistent observations
    "teal_fill": "#d7e5de",     # soft muted-sage fill (no vivid mint)
    "ochre": "#bd7438",         # warm terracotta-ochre (one-sided spike / global relaxation)
    "ochre_fill": "#f4e8d8",    # soft warm-sand fill
    "amber": "#c4882e",         # secondary sand-ochre mark accent
    "charcoal": "#4e555b",      # secondary reference line / dashed baseline
    "slate": "#707880",         # fast outer band / identity slope line
    "slate_fill": "#e9edf0",    # pale cool-grey outer band fill
    "guide": "#8e969e",         # dotted symbolic guide lines
}

# Backward-compatible semantic palette mapped to the unified v2 editorial palette.
PALETTE = {
    "navy": JOURNAL_STROKE["blue"],
    "navy_mid": JOURNAL_STROKE["steel"],
    "navy_light": JOURNAL_FILL["blue_light"],
    "navy_pale": JOURNAL_FILL["blue_tint"],
    "teal": JOURNAL_STROKE["sage"],
    "teal_mid": JOURNAL_FILL["sage"],
    "teal_light": "#cddfd5",
    "teal_pale": JOURNAL_FILL["sage_tint"],
    "ochre": JOURNAL_STROKE["terracotta"],
    "ochre_mid": JOURNAL_STROKE["rust"],
    "ochre_light": JOURNAL_FILL["rose_soft"],
    "ochre_pale": JOURNAL_FILL["rose_tint"],
    "amber": JOURNAL_STROKE["ochre"],
    "amber_text": JOURNAL_STROKE["ochre_dark"],
    "slate": JOURNAL_STROKE["charcoal"],
    "slate_mid": "#7d858c",
    "slate_light": JOURNAL_FILL["slate_light"],
    "slate_pale": JOURNAL_FILL["slate_pale"],
}

SEMANTIC = {
    "primary": PALETTE["navy"],
    "c1": PALETTE["navy"],
    "c2": PALETTE["teal"],
    "mitigation": PALETTE["teal"],
    "bypass": PALETTE["teal"],
    "risk": PALETTE["ochre"],
    "hard_fail": PALETTE["ochre"],
    "queue": PALETTE["ochre"],
    "warn": PALETTE["amber"],
    "cost_fail": PALETTE["slate_light"],
    "neutral": PALETTE["slate"],
    "status_quo": "#6b7278",
    "muted": "#858d94",
}

# Clean architectural basemap harmonized with the v2 editorial palette.
BASEMAP = {
    "walk": "#eef1f3",
    "walk_edge": "#cfd6dc",
    "walk_plan": "#dce6ef",
    "walk_plan_edge": "#4e7294",
    "building": "#efece6",
    "building_edge": "#d6d1c8",
    "building_obstacle": "#bcc3c9",
    "building_obstacle_edge": "#556068",
    "water": "#dae7f0",
    "water_edge": "#b2c8d8",
    "zone_a": "#89acc9",
    "zone_b": "#f0d8a8",
    "zone_c": "#c6dbd0",
    "visible_fill": "#f2dfb8",
    "visible_edge": "#a67c30",
    "blind_fill": "#f4e4e1",
    "blind_edge": "#b84a3e",
    "sensor": "#d49a3a",
    "sensor_edge": "#1a1a1a",
}


def apply_style():
    """Apply the project Matplotlib style before constructing a figure."""
    plt.style.use(STYLE_PATH)


def figure_size(width="full", height_mm=130):
    """Physical figure dimensions in inches before any manuscript resizing."""
    w_mm = WIDTH_MM[width] if isinstance(width, str) else float(width)
    return w_mm / 25.4, float(height_mm) / 25.4


def diverging_cmap(name="journal_steel_terracotta"):
    """Zero-centered light-capped diverging colormap so cell numbers stay pure black."""
    return LinearSegmentedColormap.from_list(
        name,
        [JOURNAL_FILL["blue"], JOURNAL_FILL["blue_light"], "#ffffff", JOURNAL_FILL["rose_soft"], JOURNAL_FILL["rose"]],
    )


def sequential_cmap(name="journal_steel_seq"):
    """Monotonic light-capped sequential colormap (CR >= 6.5:1 vs #000000 throughout)."""
    return LinearSegmentedColormap.from_list(
        name,
        ["#f7f9fb", "#dde7f1", "#b8cfe3", "#8fb2d3", JOURNAL_FILL["blue"]],
    )


def sequential_rose_cmap(name="journal_rose_seq"):
    """Muted editorial pale-to-medium rose sequential colormap (all-black cell text)."""
    return LinearSegmentedColormap.from_list(
        name,
        ["#f7f4f4", "#ecdada", "#e3bcb8", JOURNAL_FILL["rose"]],
    )


def nature_time_cmap(name="nature_2025_time"):
    """Exact time-progression colormap from s41586-024-08514-6.pdf Fig. 2c/f."""
    return LinearSegmentedColormap.from_list(
        name,
        ["#008066", "#3b9d66", "#76ba66", "#b1d866", "#edf666", "#ffc103", "#fc8200"],
    )


def nature_density_cmap(name="nature_2025_density"):
    """Exact density heat colormap from s41586-024-08514-6.pdf Fig. 1f."""
    return LinearSegmentedColormap.from_list(
        name,
        ["#ffffff", "#fcc1a8", "#fc8565", "#f24734", "#c4161c", "#67000d"],
    )


def nature_speed_cmap(name="nature_2025_speed"):
    """Exact speed colormap from s41586-024-08514-6.pdf Fig. 2b."""
    return LinearSegmentedColormap.from_list(
        name,
        ["#5e4fa2", "#3288bd", "#66c2a5", "#e6f598", "#fee08b", "#f46d43", "#bd2549"],
    )


def relative_luminance(hex_color: str) -> float:
    """Compute WCAG 2.1 relative luminance in [0, 1] for a hex RGB string."""
    h = hex_color.lstrip("#")
    rgb = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast_ratio(hex_a: str, hex_b: str) -> float:
    """Return WCAG 2.1 contrast ratio (>= 1.0) between two hex colors."""
    la, lb = relative_luminance(hex_a), relative_luminance(hex_b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def contrast_text_color(hex_fill: str, *, min_white_ratio: float = 4.5) -> str:
    """Choose pure white ONLY if WCAG contrast >= min_white_ratio; otherwise pure black.

    Prevents washed-out white-on-medium-green/teal labels in stacked bars and heatmaps.
    """
    return "#ffffff" if contrast_ratio("#ffffff", hex_fill) >= min_white_ratio else "#000000"


def style_image_plate(ax, *, edgecolor: str = "#000000", lw: float = 0.50):
    """Apply a crisp pure-black hairline border to a 3D / simulation / photo plate."""
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(True)
        sp.set_edgecolor(edgecolor)
        sp.set_linewidth(lw)
    return ax


def style_closed_box(ax, *, lw: float = 0.50, tick_dir: str = "out"):
    """Enable all four pure-black hairline spines for coupled physical/simulation panels."""
    for sp in ax.spines.values():
        sp.set_visible(True)
        sp.set_edgecolor("#000000")
        sp.set_linewidth(lw)
    ax.tick_params(direction=tick_dir, width=lw, color="#000000", colors="#000000")
    return ax


def add_plate_header(ax, text: str, *, pad: float = 3.0, fontsize: float = 6.8):
    """Place a plain pure-black regular header on the white margin above a plate (zero background)."""
    return ax.set_title(
        text,
        loc="left",
        pad=pad,
        fontsize=fontsize,
        fontweight="normal",
        color="#000000",
    )


def add_corner_tag(
    ax,
    text: str,
    *,
    loc: str = "top_left",
    fontsize: float = 6.6,
    color: str = "#000000",
    pad_xy: tuple[float, float] = (0.03, 0.08),
    zorder: int = 12,
):
    """Place plain regular text inside an open corner of an axis (bbox=None)."""
    xpad, ypad = pad_xy
    pos_map = {
        "top_left": (xpad, 1.0 - ypad, "left", "top"),
        "top_right": (1.0 - xpad, 1.0 - ypad, "right", "top"),
        "bottom_left": (xpad, ypad, "left", "bottom"),
        "bottom_right": (1.0 - xpad, ypad, "right", "bottom"),
    }
    x, y, ha, va = pos_map[loc]
    return ax.text(
        x,
        y,
        text,
        transform=ax.transAxes,
        ha=ha,
        va=va,
        fontsize=fontsize,
        fontweight="normal",
        color=color,
        zorder=zorder,
    )


def add_pill_badge(
    ax,
    text: str,
    *,
    loc: str = "bottom_left",
    dark: bool = True,
    fontsize: float = 5.9,
    weight: str = "normal",
    pad_xy: tuple[float, float] = (0.025, 0.045),
    zorder: int = 18,
):
    """Add a clean translucent corner pill badge onto a simulation/photo plate (RAIBO2 Fig. 4 style)."""
    xpad, ypad = pad_xy
    pos_map = {
        "bottom_left": (xpad, ypad, "left", "bottom"),
        "bottom_right": (1.0 - xpad, ypad, "right", "bottom"),
        "top_left": (xpad, 1.0 - ypad, "left", "top"),
        "top_right": (1.0 - xpad, 1.0 - ypad, "right", "top"),
        "bottom_center": (0.5, ypad, "center", "bottom"),
        "top_center": (0.5, 1.0 - ypad, "center", "top"),
    }
    x, y, ha, va = pos_map[loc]
    fc = (0.08, 0.11, 0.14, 0.78) if dark else (1.0, 1.0, 1.0, 0.88)
    tc = "#ffffff" if dark else "#000000"
    ec = "none" if dark else "#cbd2d6"
    return ax.text(
        x,
        y,
        text,
        transform=ax.transAxes,
        ha=ha,
        va=va,
        fontsize=fontsize,
        fontweight=weight,
        color=tc,
        zorder=zorder,
        bbox=dict(boxstyle="round,pad=0.22,rounding_size=0.14", facecolor=fc, edgecolor=ec, linewidth=0.4),
    )


def add_delta_bracket(
    ax,
    x1: float,
    x2: float,
    y: float,
    text: str,
    *,
    tick_h: float = 0.0,
    color: str = "#000000",
    fontsize: float = 6.2,
    weight: str = "normal",
    va_pad: float = 0.0,
    zorder: int = 12,
):
    """Draw a WalkON/Nature-style comparison bracket with direct delta callout above paired bars."""
    ax.plot([x1, x1, x2, x2], [y - tick_h, y, y, y - tick_h], color=color, lw=0.6, zorder=zorder)
    ax.text(
        0.5 * (x1 + x2),
        y + va_pad,
        text,
        ha="center",
        va="bottom",
        fontsize=fontsize,
        fontweight=weight,
        color=color,
        zorder=zorder,
    )


def add_panel_label(ax, letter: str, *, x: float = -0.08, y: float = 1.06, **kw):
    """Add a Nature-style lowercase bold panel letter at the upper-left corner."""
    defaults = dict(
        transform=ax.transAxes,
        fontsize=FONT["panel_letter"],
        fontweight="bold",
        color=INK["text"],
        ha="left",
        va="bottom",
    )
    defaults.update(kw)
    return ax.text(x, y, letter, **defaults)


def framed_text(ax, x: float, y: float, label: str, *, color=None, stroke="white", fontsize=None, **kw):
    """Render legible map/data text with a crisp white halo (Figure A1-8 convention)."""
    col = INK["text"] if color is None else color
    fs = FONT["note"] if fontsize is None else fontsize
    defaults = dict(
        ha="center",
        va="center",
        color=col,
        fontsize=fs,
        path_effects=[pe.withStroke(linewidth=2.0, foreground=stroke)],
    )
    defaults.update(kw)
    return ax.text(x, y, label, **defaults)


def _iter_rings(items) -> Iterable[np.ndarray]:
    """Yield 2D coordinate arrays from plain polygon rings or shapely geometries."""
    if items is None:
        return
    if hasattr(items, "geom_type"):
        gtype = items.geom_type
        if gtype == "Polygon":
            yield np.asarray(items.exterior.coords)[:, :2]
        elif gtype in ("MultiPolygon", "GeometryCollection"):
            for sub in items.geoms:
                yield from _iter_rings(sub)
        return
    for item in items:
        if hasattr(item, "geom_type"):
            yield from _iter_rings(item)
        else:
            arr = np.asarray(item, dtype=float)
            if arr.ndim == 2 and len(arr) >= 3:
                yield arr[:, :2]


def paint_polygons(ax, polygons_or_geom, facecolor, edgecolor="none", linewidth=0.25, **kw):
    """Paint polygon patches cleanly onto an Axes, preserving interior holes."""
    if polygons_or_geom is None:
        return
    try:
        from shapely.plotting import patch_from_polygon as _shapely_patch
    except Exception:
        _shapely_patch = None

    def _emit(item):
        if item is None:
            return
        if hasattr(item, "geom_type"):
            gtype = item.geom_type
            if gtype == "Polygon":
                if getattr(item, "is_empty", False) or item.area <= 1e-6:
                    return
                if _shapely_patch is not None:
                    ax.add_patch(
                        _shapely_patch(
                            item,
                            facecolor=facecolor,
                            edgecolor=edgecolor,
                            linewidth=linewidth,
                            **kw,
                        )
                    )
                else:
                    ring = np.asarray(item.exterior.coords)[:, :2]
                    ax.add_patch(
                        MplPolygon(
                            ring,
                            closed=True,
                            facecolor=facecolor,
                            edgecolor=edgecolor,
                            linewidth=linewidth,
                            **kw,
                        )
                    )
            elif gtype in ("MultiPolygon", "GeometryCollection"):
                for sub in item.geoms:
                    _emit(sub)
            return
        arr = np.asarray(item, dtype=float)
        if arr.ndim == 2 and len(arr) >= 3:
            ax.add_patch(
                MplPolygon(
                    arr[:, :2],
                    closed=True,
                    facecolor=facecolor,
                    edgecolor=edgecolor,
                    linewidth=linewidth,
                    **kw,
                )
            )

    if hasattr(polygons_or_geom, "geom_type"):
        _emit(polygons_or_geom)
    else:
        for obj in polygons_or_geom:
            _emit(obj)


def draw_model_basemap(ax, buildings, walkable, extent, *, water=None):
    """Draw a Figure A1-8 architectural scene basemap (buildings + walkable surfaces)."""
    ax.set(xlim=extent[:2], ylim=extent[2:], aspect="equal")
    ax.set_axis_off()
    if water is not None:
        paint_polygons(ax, water, BASEMAP["water"], BASEMAP["water_edge"], linewidth=0.30, zorder=0.5)
    paint_polygons(ax, buildings, BASEMAP["building"], BASEMAP["building_edge"], linewidth=0.25, zorder=1.0)
    paint_polygons(ax, walkable, BASEMAP["walk"], BASEMAP["walk_edge"], linewidth=0.35, zorder=2.0)


def add_scale_north(ax, metres=25, color=None, *, north=True, bar_xy=None, north_xy=(0.94, 0.94)):
    """Add Figure A1-8 minimalist scale bar and north arrow."""
    col = INK["text"] if color is None else color
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    dx, dy = x1 - x0, y1 - y0
    if bar_xy is None:
        bx = x1 - dx * 0.04 - metres
        by = y0 + dy * 0.07
    else:
        bx, by = bar_xy
    ax.plot([bx, bx + metres], [by, by], color=col, lw=1.15, solid_capstyle="butt", zorder=15)
    framed_text(
        ax,
        bx + metres / 2.0,
        by + dy * 0.042,
        f"{int(metres)} m",
        color=col,
        stroke=INK["text"] if col == "white" else "white",
        zorder=15,
    )
    if north:
        nx, ny = north_xy
        ax.annotate(
            "N",
            (nx, ny),
            (nx, ny - 0.11),
            xycoords="axes fraction",
            textcoords="axes fraction",
            ha="center",
            va="center",
            fontsize=FONT["note"],
            color=col,
            zorder=16,
            arrowprops=dict(arrowstyle="-|>", color=col, lw=0.9, shrinkA=1, shrinkB=4),
        )


def add_route_arrow(ax, points, fraction=0.5, color=None, length=10.0, lw=1.15, mutation_scale=8.5, zorder=7):
    """Place a clean Figure A1-8 directional arrowhead along a polyline."""
    col = PALETTE["navy"] if color is None else color
    pts = np.asarray(points, dtype=float)[:, :2]
    if len(pts) < 2:
        return
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    dist = np.r_[0.0, np.cumsum(seg)]
    if dist[-1] <= 0:
        return
    start_d = max(0.0, dist[-1] * fraction - length / 2.0)
    stop_d = min(dist[-1], start_d + length)
    if stop_d <= start_d:
        return
    start = [np.interp(start_d, dist, pts[:, 0]), np.interp(start_d, dist, pts[:, 1])]
    stop = [np.interp(stop_d, dist, pts[:, 0]), np.interp(stop_d, dist, pts[:, 1])]
    ax.annotate(
        "",
        stop,
        start,
        zorder=zorder,
        arrowprops=dict(arrowstyle="-|>", color=col, lw=lw, mutation_scale=mutation_scale, shrinkA=0, shrinkB=0),
    )


def save_figure_bundle(fig, stem: Path | str, *, dpi: int = 600, bbox_inches="tight", pad_inches=0.04):
    """Save synchronized editable SVG, TrueType PDF, and 600 DPI PNG outputs."""
    stem_path = Path(stem)
    stem_path.parent.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf", "svg"):
        fig.savefig(
            stem_path.with_suffix(f".{ext}"),
            dpi=dpi,
            facecolor="white",
            bbox_inches=bbox_inches,
            pad_inches=pad_inches,
        )
    plt.close(fig)
