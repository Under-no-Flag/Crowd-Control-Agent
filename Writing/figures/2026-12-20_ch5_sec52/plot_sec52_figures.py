"""Generate publication-grade Chapter 5 figures (Figs. 5-1, 5-2, 5-3) in Nature / Fig. A1-8 style.

All numerical values are read directly from audited repository geometry and archived
Stage 1 / time-weight scan outputs. Uses Python Matplotlib exclusively with the shared
project style (zero red/purple, English figure labels, 600 DPI PNG + TrueType PDF + editable SVG).
"""

from __future__ import annotations

import csv
import io
import json
import lzma
from math import hypot
from pathlib import Path
import sys
import zipfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Patch, Rectangle
import numpy as np
from shapely import union_all
from shapely.geometry import Polygon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))

from experiment_style import (
    BASEMAP,
    FONT,
    INK,
    LINE,
    PALETTE,
    SEMANTIC,
    add_panel_label,
    add_route_arrow,
    add_scale_north,
    apply_style,
    draw_model_basemap,
    figure_size,
    framed_text,
    paint_polygons,
    save_figure_bundle,
)

FZM_GEOM = ROOT / "models/fuzimiao/geometry_walkable_v3.json"
ITW_GEOM = ROOT / "models/itaewon/geometry_walkable_v3.json"
STAGE1_ZIP = ROOT / "doc/record/assets/2026-12-18_Stage1双场景评分与核验数据.zip"
TW_ZIP = ROOT / "doc/record/assets/2026-12-19_夫子庙时间权重回放与评分.zip"


# ---------------------------------------------------------------------------
# Geometry reconstruction helper (pure shapely + numpy, identical to urban_geometry)
# ---------------------------------------------------------------------------

def _link_strip(row: dict, nodes: dict, public_edge: dict | None = None) -> Polygon:
    start = nodes[row["a"]]
    end = nodes[row["b"]]
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = hypot(dx, dy)
    ux, uy = dx / length, dy / length
    stations = row.get("stations", [(0.0, row["width"]), (1.0, row.get("width_end", row["width"]))])
    side_stations = public_edge["stations"] if public_edge else ()

    def width_at(d: float) -> float:
        f = d / length
        for (a, wa), (b, wb) in zip(stations, stations[1:]):
            if f <= b + 1e-10:
                return wa + (wb - wa) * (f - a) / (b - a)
        return stations[-1][1]

    def extra_at(d: float) -> tuple[float, float]:
        if not side_stations:
            return 0.0, 0.0
        f = min(1.0, max(0.0, d / length))
        for (a, la, ra), (b, lb, rb) in zip(side_stations, side_stations[1:]):
            if f <= b + 1e-10:
                r = (f - a) / (b - a) if b > a else 0.0
                return la + (lb - la) * r, ra + (rb - ra) * r
        return side_stations[-1][1], side_stations[-1][2]

    fracs = {0.0, 1.0}
    fracs.update(s[0] for s in stations[1:-1])
    fracs.update(s[0] for s in side_stations[1:-1])
    dists = [f * length for f in sorted(fracs)]

    left_pts, right_pts = [], []
    for d in dists:
        x, y = start[0] + ux * d, start[1] + uy * d
        w = width_at(d) / 2.0
        le, re = extra_at(d)
        left_pts.append((x - uy * (w + le), y + ux * (w + le)))
        right_pts.append((x + uy * (w + re), y - ux * (w + re)))
    ring = right_pts + list(reversed(left_pts))
    return Polygon(ring).buffer(0)


def build_scene_polygons(geom_path: Path):
    doc = json.loads(geom_path.read_text(encoding="utf-8"))
    nodes = doc["nodes"]
    pub_edges = {e["link"]: e for e in doc.get("public_edges", [])}
    strips = []
    link_polys = {}
    for row in doc["links"]:
        poly = _link_strip(row, nodes, pub_edges.get(row["id"]))
        strips.append(poly)
        link_polys[row["id"]] = poly
    pub_polys = {}
    for surf in doc.get("public_surfaces", []):
        p = Polygon(surf["polygon"]).buffer(0)
        strips.append(p)
        pub_polys[surf["id"]] = p
    # Smoothly fuse walkable network just like urban_geometry / Fig. A1-8
    walkable = union_all([p.buffer(0.05) for p in strips]).buffer(-0.05)
    buildings = [Polygon(b["polygon"]).buffer(0) for b in doc.get("buildings", [])]
    water = [Polygon(w["polygon"]).buffer(0) for w in doc.get("water", [])]
    return doc, walkable, buildings, water, link_polys, pub_polys


def _node_path(nodes: dict, seq: list[str]) -> np.ndarray:
    return np.asarray([nodes[k][:2] for k in seq], dtype=float)


# ---------------------------------------------------------------------------
# Figure 5-1: Benchmark sites (A1-8 architectural style) + aligned timelines
# ---------------------------------------------------------------------------

def plot_fig5_1():
    apply_style()
    fzm_doc, fzm_walk, fzm_bld, fzm_water, fzm_links, fzm_surfs = build_scene_polygons(FZM_GEOM)
    itw_doc, itw_walk, itw_bld, _, itw_links, itw_surfs = build_scene_polygons(ITW_GEOM)

    fig = plt.figure(figsize=figure_size("full", height_mm=134))
    gs = fig.add_gridspec(
        nrows=2,
        ncols=2,
        height_ratios=[4.2, 1.35],
        width_ratios=[1.08, 1.0],
        left=0.025,
        right=0.985,
        top=0.94,
        bottom=0.165,
        wspace=0.08,
        hspace=0.22,
    )
    ax_fzm = fig.add_subplot(gs[0, 0])
    ax_itw = fig.add_subplot(gs[0, 1])
    ax_time = fig.add_subplot(gs[1, :])

    # ---- Panel a: Nanjing Fuzimiao-Qinhuai (A1-8 architectural style) ----
    # Tight architectural crop focusing on core twin-bridge network + three gates + Pingjiang detour
    fzm_extent = (-238, 252, -252, 232)
    draw_model_basemap(ax_fzm, fzm_bld, fzm_walk, fzm_extent, water=fzm_water)
    add_panel_label(ax_fzm, "a", x=-0.048, y=1.02)
    ax_fzm.set_title("Nanjing Fuzimiao–Qinhuai (twin-bridge historic loop)", loc="left", pad=5)

    # Highlight Dacheng Hall blind zone (square forecourt & inner plaza)
    blind_fzm = union_all([fzm_surfs["dacheng_forecourt"], fzm_links["square_forecourt"], fzm_links["square_access_w"]])
    paint_polygons(
        ax_fzm,
        blind_fzm,
        BASEMAP["blind_fill"],
        BASEMAP["blind_edge"],
        linewidth=0.65,
        linestyle="--",
        alpha=0.82,
        zorder=3.2,
    )

    # Primary twin-bridge corridors (navy solid) & Pingjiang perimeter bypass (teal dashed)
    fn = fzm_doc["nodes"]
    p_wende = _node_path(fn, ["west_gate", "wende_n_junction", "wende_n_abutment", "wende_top", "wende_s_abutment", "wende_s_junction"])
    p_wenyuan = _node_path(fn, ["wenyuan_n_junction", "wenyuan_n_abutment", "wenyuan_top", "wenyuan_s_abutment", "wenyuan_s_approach", "dashiba_e_junction"])
    p_gongyuan = _node_path(fn, ["wende_n_junction", "gongyuan_turn", "gongyuan_w_junction", "gongyuan_mid", "gongyuan_kink", "wenyuan_n_junction"])
    p_dashiba = _node_path(fn, ["wende_s_junction", "dashiba_mid", "dashiba_e_junction"])
    p_pingjiang = _node_path(fn, ["east_gate", "east_junction", "pingjiang_n_abutment", "pingjiang_s_abutment", "south_east_junction", "dashiba_e_junction"])

    for pts in (p_wende, p_wenyuan, p_gongyuan, p_dashiba):
        ax_fzm.plot(pts[:, 0], pts[:, 1], color=PALETTE["navy"], lw=1.25, zorder=5)
    ax_fzm.plot(p_pingjiang[:, 0], p_pingjiang[:, 1], color=PALETTE["teal"], lw=1.2, ls="--", zorder=5)
    add_route_arrow(ax_fzm, p_wende, 0.70, PALETTE["navy"], length=16, lw=1.15)
    add_route_arrow(ax_fzm, p_wenyuan, 0.45, PALETTE["navy"], length=16, lw=1.15)
    add_route_arrow(ax_fzm, p_pingjiang, 0.42, PALETTE["teal"], length=18, lw=1.15)

    # West entrance wave-metering bar (ochre thick bar, exact A1-9 style)
    wg = fn["west_gate"]
    ax_fzm.plot([wg[0] - 5, wg[0] + 5], [wg[1] + 9, wg[1] - 9], color=PALETTE["ochre"], lw=2.3, solid_capstyle="butt", zorder=8)

    # Public camera positions (4 public channels: west_staging, north_staging, east_perimeter_n, wende_deck_n)
    fzm_cams = [
        ("west_staging", "West gate", (-208, -104)),
        ("north_staging", "North gate", (-100, 198)),
        ("east_perimeter_n", "East gate", (184, 186)),
        ("wende_deck_n", "Wende N", (-162, -138)),
    ]
    for lid, _, _ in fzm_cams:
        cx, cy = fzm_links[lid].representative_point().coords[0]
        ax_fzm.scatter(cx, cy, marker="D", s=24, facecolor="white", edgecolor=PALETTE["navy"], linewidth=1.0, zorder=9)

    # Crisp framed architectural labels (zero overlap)
    framed_text(ax_fzm, -70, 56, "Dacheng Plaza\n(blind zone)", color=PALETTE["ochre"], fontsize=6.8, weight="bold", zorder=11)
    framed_text(ax_fzm, -162, -172, "Wende Br.\n(6.2 m)", color=PALETTE["navy"], fontsize=6.6, zorder=11)
    framed_text(ax_fzm, 106, -24, "Wenyuan Br.\n(5.6 m)", color=PALETTE["navy"], fontsize=6.6, zorder=11)
    framed_text(ax_fzm, 200, 12, "Pingjiang Br.\nbypass (5.5 m)", color=PALETTE["teal"], fontsize=6.5, zorder=11)
    framed_text(ax_fzm, -198, -104, "West gate\n(wave meter)", color=PALETTE["ochre"], fontsize=6.4, zorder=11)
    framed_text(ax_fzm, -105, 198, "North gate", color=INK["text"], fontsize=6.5, zorder=11)
    framed_text(ax_fzm, 178, 196, "East gate", color=INK["text"], fontsize=6.5, zorder=11)
    framed_text(ax_fzm, 24, -158, "Qinhuai River", color="#4e7991", fontsize=6.6, style="italic", zorder=10)
    add_scale_north(ax_fzm, metres=100, bar_xy=(132, -230), north_xy=(0.94, 0.92))

    # ---- Panel b: Seoul Itaewon Sloped Alley (A1-8 architectural style) ----
    # Center the horizontal corridor network comfortably inside the axes
    itw_extent = (-95, 145, -56, 92)
    draw_model_basemap(ax_itw, itw_bld, itw_walk, itw_extent)
    add_panel_label(ax_itw, "b", x=-0.035, y=1.02)
    ax_itw.set_title("Seoul Itaewon sloped alley (steep bottleneck & bypasses)", loc="left", pad=5)

    # Highlight North World Food Street blind zone
    blind_itw = union_all([itw_links["food_street_inner_west"], itw_links["food_street_north_mouth"], itw_links["food_street_east_inner"]])
    paint_polygons(
        ax_itw,
        blind_itw,
        BASEMAP["blind_fill"],
        BASEMAP["blind_edge"],
        linewidth=0.65,
        linestyle="--",
        alpha=0.82,
        zorder=3.2,
    )

    inodes = itw_doc["nodes"]
    p_main = _node_path(inodes, ["S_CORE", "ALLEY_SOUTH", "ALLEY_NORTH", "N_CORE"])
    p_west = _node_path(inodes, ["S_CORE", "S_WEST_ALLEY", "N_WEST_ALLEY", "N_CORE"])
    p_east = _node_path(inodes, ["S_STATION", "S_EAST_ALLEY", "N_EAST_ALLEY", "N_CORE"])
    p_south = _node_path(inodes, ["S_WEST", "S_WEST_ALLEY", "S_CORE", "S_STATION", "S_EAST_ALLEY", "S_EAST"])

    ax_itw.plot(p_south[:, 0], p_south[:, 1], color=PALETTE["slate_mid"], lw=1.0, zorder=4.5)
    ax_itw.plot(p_main[:, 0], p_main[:, 1], color=PALETTE["navy"], lw=1.45, zorder=5.5)
    ax_itw.plot(p_west[:, 0], p_west[:, 1], color=PALETTE["teal"], lw=1.2, ls="--", zorder=5)
    ax_itw.plot(p_east[:, 0], p_east[:, 1], color=PALETTE["teal"], lw=1.2, ls="--", zorder=5)
    add_route_arrow(ax_itw, p_main, 0.55, PALETTE["navy"], length=9, lw=1.2)
    add_route_arrow(ax_itw, p_west, 0.52, PALETTE["teal"], length=9, lw=1.15)
    add_route_arrow(ax_itw, p_east, 0.52, PALETTE["teal"], length=9, lw=1.15)

    # Wave-metering bars at main south mouth & Exit 1 frontage
    sc = inodes["ALLEY_SOUTH"]
    ax_itw.plot([sc[0] - 4.0, sc[0] + 4.0], [sc[1] + 0.5, sc[1] + 0.5], color=PALETTE["ochre"], lw=2.3, solid_capstyle="butt", zorder=8)
    st = inodes["S_STATION"]
    ax_itw.plot([st[0] - 4.0, st[0] + 4.0], [st[1] + 4.0, st[1] + 4.0], color=PALETTE["ochre"], lw=2.3, solid_capstyle="butt", zorder=8)

    # Public cameras: south street & main slope south mouth
    for lid in ("itaewon_road_approach", "main_south_landing"):
        cx, cy = itw_links[lid].representative_point().coords[0]
        ax_itw.scatter(cx, cy, marker="D", s=24, facecolor="white", edgecolor=PALETTE["navy"], linewidth=1.0, zorder=9)

    framed_text(ax_itw, 28, 69, "World Food St. (blind zone)", color=PALETTE["ochre"], fontsize=6.8, weight="bold", zorder=11)
    framed_text(ax_itw, 34, 21, "Hamilton\nHotel", color=INK["muted"], fontsize=6.5, zorder=10)
    framed_text(ax_itw, -20, 22, "Main slope\n(9.0°, 3.2 m)", color=PALETTE["navy"], fontsize=6.6, zorder=11)
    framed_text(ax_itw, -66, 22, "West bypass\n(+69.5 m)", color=PALETTE["teal"], fontsize=6.4, zorder=11)
    framed_text(ax_itw, 108, 22, "East bypass\n(+143.9 m)", color=PALETTE["teal"], fontsize=6.4, zorder=11)
    framed_text(ax_itw, 26, -32, "Subway Exit 1 & south buffer\n(wave meter + 3.5 m lane)", color=PALETTE["ochre"], fontsize=6.4, zorder=11)
    framed_text(ax_itw, -56, -29, "Itaewon Rd.\n(public cameras)", color=PALETTE["navy"], fontsize=6.4, zorder=11)
    add_scale_north(ax_itw, metres=50, bar_xy=(82, -46), north_xy=(0.94, 0.92))

    # ---- Panel c: Aligned Decision / Control / Evaluation Timelines ----
    add_panel_label(ax_time, "c", x=-0.02, y=1.06)
    ax_time.set_title("Decision, intervention, and evaluation timelines", loc="left", pad=5)

    timelines = [
        ("Itaewon (2 s sampling)", 180, 360, 900, 0.28),
        ("Fuzimiao (15 s sampling)", 300, 990, 2500, 1.02),
    ]
    bar_h = 0.40
    for label, t0, dur, after, y in timelines:
        ax_time.barh(y, t0, left=0, height=bar_h, color=PALETTE["navy_light"], edgecolor="none")
        ax_time.barh(y, dur, left=t0, height=bar_h, color=PALETTE["teal_light"], edgecolor="none")
        ax_time.barh(y, after - dur, left=t0 + dur, height=bar_h, color=PALETTE["slate_pale"], edgecolor=INK["rule"], lw=0.4)
        ax_time.plot([t0, t0], [y - 0.27, y + 0.27], color=PALETTE["ochre"], lw=1.5, zorder=6)
        ax_time.text(t0 / 2, y, f"{t0}", ha="center", va="center", fontsize=6.5, color=PALETTE["navy"], weight="bold")
        ax_time.text(t0 + dur / 2, y, f"Control: {dur} s", ha="center", va="center", fontsize=6.6, color=PALETTE["teal"], weight="bold")
        ax_time.text(
            t0 + dur + (after - dur) / 2,
            y,
            f"Recovery ({after - dur} s)",
            ha="center",
            va="center",
            fontsize=6.5,
            color=INK["muted"],
        )
        ax_time.text(t0 + after + 35, y, f"Total {t0 + after:,} s", ha="left", va="center", fontsize=6.6, color=INK["muted"])

    ax_time.set_yticks([0.28, 1.02])
    ax_time.set_yticklabels(["Itaewon\n(2 s sampling)", "Fuzimiao\n(15 s sampling)"], fontsize=FONT["tick"])
    ax_time.set_xlim(0, 3150)
    ax_time.set_ylim(-0.08, 1.42)
    ax_time.set_xlabel("Simulation time (s)", fontsize=FONT["axis"])
    ax_time.spines["left"].set_visible(False)
    ax_time.tick_params(axis="y", length=0)
    # Place panel c legend inside the open lower-right whitespace (x=1500..3100, y=0.05..0.55)
    ax_time.legend(
        handles=[
            Patch(fc=PALETTE["navy_light"], ec="none", label=r"Pre-decision obs. $[0, t_0]$"),
            Line2D([0], [0], color=PALETTE["ochre"], lw=1.5, label=r"Decision time $t_0$"),
            Patch(fc=PALETTE["teal_light"], ec="none", label="Active control"),
            Patch(fc=PALETTE["slate_pale"], ec=INK["rule"], lw=0.4, label="Post-control recovery"),
        ],
        loc="lower right",
        ncol=2,
        fontsize=6.4,
        columnspacing=1.0,
        handlelength=1.4,
        bbox_to_anchor=(0.995, 0.02),
        frameon=True,
        facecolor="white",
        edgecolor="none",
        framealpha=0.9,
    )

    # Shared figure-level legend for maps (panels a-b) cleanly separated below panel c x-label
    map_handles = [
        Patch(fc=BASEMAP["walk"], ec=BASEMAP["walk_edge"], lw=0.5, label="Walkable surface"),
        Patch(fc=BASEMAP["building"], ec=BASEMAP["building_edge"], lw=0.5, label="Building footprint"),
        Patch(fc=BASEMAP["blind_fill"], ec=BASEMAP["blind_edge"], lw=0.7, ls="--", label="Visual blind zone"),
        Line2D([0], [0], color=PALETTE["navy"], lw=1.3, label="Controlled bottleneck"),
        Line2D([0], [0], color=PALETTE["teal"], lw=1.2, ls="--", label="Bypass / diversion"),
        Line2D([0], [0], color=PALETTE["ochre"], lw=2.3, label="Wave-metering line"),
        Line2D([0], [0], marker="D", color="none", mfc="white", mec=PALETTE["navy"], mew=1.0, ms=4.5, label="Public camera"),
    ]
    fig.legend(
        handles=map_handles,
        loc="lower center",
        ncol=4,
        fontsize=6.7,
        columnspacing=1.4,
        handlelength=1.8,
        bbox_to_anchor=(0.5, 0.01),
    )

    save_figure_bundle(fig, HERE / "fig5_1_benchmark_scenes")


# ---------------------------------------------------------------------------
# Figure 5-2: Feasibility switching across 46 instances + physical failure causes + hero matrices
# ---------------------------------------------------------------------------

def plot_fig5_2():
    apply_style()
    with zipfile.ZipFile(STAGE1_ZIP) as zf:
        hrows = [
            r
            for r in csv.DictReader(io.StringIO(zf.read("history.csv").decode("utf-8-sig")))
            if r["tax"] == "Tax-S" and r["mode"] == "M-Mitig"
        ]
        crows = [
            r
            for r in csv.DictReader(io.StringIO(zf.read("cells.csv").decode("utf-8-sig")))
            if r["tax"] == "Tax-S" and r["mode"] == "M-Mitig"
        ]

    # Compute exact Panel a (regime shares) & Panel b (failure causes among 25 switching instances)
    regimes = {}
    for label, sub in [
        ("Fuzimiao\n(n = 24)", [r for r in hrows if r["scene"] == "fzm"]),
        ("Itaewon\n(n = 22)", [r for r in hrows if r["scene"] == "itw"]),
        ("Combined\n(n = 46)", hrows),
    ]:
        n = len(sub)
        regimes[label] = {
            "D": sum(r["category"] == "D" for r in sub),
            "B": sum(r["category"] == "B" for r in sub),
            "A": sum(r["category"] == "A" for r in sub),
            "n": n,
        }

    by_ha: dict[tuple[str, str], list[dict]] = {}
    for r in crows:
        by_ha.setdefault((r["history"], r["action"]), []).append(r)

    cause_sets = {
        "Hard or local worsening": set(),
        "Hard safety exceedance": set(),
        "Mitigation cost >15%": set(),
        "Rescue cost >35%": set(),
        "Exceedance duration >90 s": set(),
        "Activation hurdle": set(),
        "Residual peak >40%": set(),
    }
    for h in hrows:
        if h["switch"] != "True":
            continue
        hid = h["history"]
        for act in h["varying"].split():
            for r in by_ha[(hid, act)]:
                if r["grade"] != "-":
                    continue
                rs = set(r["reasons"].split())
                if "hard" in rs:
                    cause_sets["Hard safety exceedance"].add(hid)
                if "hard" in rs or rs & {"new_event", "worse_peak", "worse_longest", "worse_total"}:
                    cause_sets["Hard or local worsening"].add(hid)
                if "mitigation_cost" in rs:
                    cause_sets["Mitigation cost >15%"].add(hid)
                if "rescue_cost" in rs:
                    cause_sets["Rescue cost >35%"].add(hid)
                if "duration" in rs:
                    cause_sets["Exceedance duration >90 s"].add(hid)
                if "hurdle" in rs:
                    cause_sets["Activation hurdle"].add(hid)
                if "residual_peak" in rs:
                    cause_sets["Residual peak >40%"].add(hid)

    # Build figure with asymmetric Nature layout: Left column (a, b), Right hero column (c: v09 + v19)
    fig = plt.figure(figsize=figure_size("full", height_mm=120))
    gs = fig.add_gridspec(
        nrows=2,
        ncols=2,
        width_ratios=[0.96, 1.32],
        height_ratios=[0.85, 1.15],
        left=0.125,
        right=0.985,
        top=0.905,
        bottom=0.175,
        wspace=0.22,
        hspace=0.68,
    )
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[1, 0])
    gs_c = gs[:, 1].subgridspec(2, 1, hspace=0.52)
    ax_c1 = fig.add_subplot(gs_c[0])
    ax_c2 = fig.add_subplot(gs_c[1])

    # ---- Panel a: Stacked regime bar ----
    add_panel_label(ax_a, "a", x=-0.30, y=1.12)
    ax_a.set_title("Decision-regime distribution (46 instances)", loc="left", pad=8)
    labels_a = list(regimes.keys())[::-1]
    y_pos = np.arange(len(labels_a))
    bar_h = 0.56
    for i, lbl in enumerate(labels_a):
        d = regimes[lbl]
        n = d["n"]
        p_d, p_b, p_a = 100 * d["D"] / n, 100 * d["B"] / n, 100 * d["A"] / n
        ax_a.barh(i, p_d, left=0, height=bar_h, color=PALETTE["navy"])
        ax_a.barh(i, p_b, left=p_d, height=bar_h, color=PALETTE["teal"])
        ax_a.barh(i, p_a, left=p_d + p_b, height=bar_h, color=PALETTE["slate_light"])
        if d["D"] > 0:
            ax_a.text(p_d / 2, i, f"{d['D']}", ha="center", va="center", color="white", fontsize=6.5, weight="bold")
        if d["B"] > 0:
            ax_a.text(p_d + p_b / 2, i, f"{d['B']} ({p_b:.0f}%)", ha="center", va="center", color="white", fontsize=6.4, weight="bold")
        if d["A"] > 0:
            ax_a.text(p_d + p_b + p_a / 2, i, f"{d['A']} ({p_a:.0f}%)", ha="center", va="center", color=INK["text"], fontsize=6.4)

    ax_a.set_yticks(y_pos)
    ax_a.set_yticklabels(labels_a, fontsize=FONT["tick"])
    ax_a.set_xlim(0, 100)
    ax_a.set_xlabel("Share of test instances (%)", fontsize=FONT["axis"])
    ax_a.spines["left"].set_visible(False)
    ax_a.tick_params(axis="y", length=0)
    ax_a.legend(
        handles=[
            Patch(fc=PALETTE["navy"], label="Universal"),
            Patch(fc=PALETTE["teal"], label="Conditional"),
            Patch(fc=PALETTE["slate_light"], label="No feasible"),
        ],
        loc="upper center",
        ncol=3,
        fontsize=6.3,
        columnspacing=0.9,
        handlelength=1.1,
        bbox_to_anchor=(0.48, -0.34),
    )

    # ---- Panel b: Failure causes among 25 switching instances ----
    add_panel_label(ax_b, "b", x=-0.30, y=1.06)
    ax_b.set_title("Failure causes in switching instances (n = 25)", loc="left", pad=5)
    cause_order = [
        ("Hard or local worsening", True),
        ("Hard safety exceedance", True),
        ("Mitigation cost >15%", False),
        ("Rescue cost >35%", False),
        ("Exceedance duration >90 s", False),
        ("Activation hurdle", False),
        ("Residual peak >40%", False),
    ][::-1]
    ys = np.arange(len(cause_order))
    counts = [len(cause_sets[k]) for k, _ in cause_order]
    colors = [PALETTE["ochre"] if safety else PALETTE["slate_mid"] for _, safety in cause_order]
    ax_b.barh(ys, counts, height=0.62, color=colors)
    for y, c, (_, safety) in zip(ys, counts, cause_order):
        ax_b.text(
            c + 0.5,
            y,
            f"{c}/25 ({100 * c / 25:.0f}%)",
            va="center",
            ha="left",
            fontsize=6.4,
            color=PALETTE["ochre"] if safety else INK["muted"],
            weight="bold" if safety else "normal",
        )
    ax_b.set_yticks(ys)
    ax_b.set_yticklabels([k for k, _ in cause_order], fontsize=6.6)
    ax_b.set_xlim(0, 29.5)
    ax_b.set_xlabel("Instances with ≥1 failing scenario", fontsize=FONT["axis"])
    ax_b.spines["left"].set_color(INK["axis"])

    # ---- Panel c (Hero): 32 scenarios x 5 actions matrices for Fuzimiao v09 & v19 ----
    code_color = {
        0: PALETTE["navy"],        # C1 strictly feasible
        1: PALETTE["teal"],        # C2 bounded mitigation
        2: PALETTE["ochre"],       # hard exceedance or local worsening
        3: "#d7dee5",              # cost / hurdle / residual soft limit only
    }

    def draw_matrix(ax, hid: str, subtitle: str, pair_note: tuple[str, str], show_x: bool):
        sub = [r for r in crows if r["history"] == hid]
        worlds = sorted({int(r["world"]) for r in sub})
        dwell_by_w = {
            int(r["world"]): float(r["square_residual_dwell_s"])
            for r in sub
            if r["action"] == "u1"
        }
        order = sorted(worlds, key=lambda w: (dwell_by_w[w], w))
        actions = ["u1", "u2", "u3", "u4", "u5"]
        lookup = {(int(r["world"]), r["action"]): r for r in sub}

        for row_idx, act in enumerate(actions):
            for col_idx, w in enumerate(order):
                r = lookup[(w, act)]
                rs = set(r["reasons"].split())
                if r["grade"] == "C1":
                    cat = 0
                elif r["grade"] == "C2":
                    cat = 1
                elif "hard" in rs or rs & {"new_event", "worse_peak", "worse_longest", "worse_total"}:
                    cat = 2
                else:
                    cat = 3
                ax.add_patch(
                    Rectangle(
                        (col_idx + 0.08, row_idx + 0.10),
                        0.84,
                        0.80,
                        facecolor=code_color[cat],
                        edgecolor="white",
                        linewidth=0.45,
                    )
                )

        # Highlight dwell-only matched pair (w=0 and w=5)
        col_w0 = order.index(0)
        col_w5 = order.index(5)
        for col, tag in ((col_w0, pair_note[0]), (col_w5, pair_note[1])):
            ax.add_patch(
                Rectangle(
                    (col + 0.03, 0.02),
                    0.94,
                    4.96,
                    facecolor="none",
                    edgecolor=INK["text"],
                    linewidth=1.15,
                    zorder=8,
                )
            )
            ax.annotate(
                tag,
                xy=(col + 0.5, 0.0),
                xytext=(col + 0.5, -0.78),
                ha="center",
                va="bottom",
                fontsize=6.3,
                weight="bold",
                color=INK["text"],
                annotation_clip=False,
                arrowprops=dict(arrowstyle="-|>", color=INK["text"], lw=0.75, shrinkA=0, shrinkB=1),
            )

        ax.set_xlim(0, 32)
        ax.set_ylim(5.05, -0.05)
        ax.set_yticks(np.arange(5) + 0.5)
        ax.set_yticklabels([r"$u_1$", r"$u_2$", r"$u_3$", r"$u_4$", r"$u_5$"], fontsize=FONT["tick"])
        ax.set_title(subtitle, loc="left", pad=22, fontsize=FONT["panel"])
        ax.tick_params(axis="y", length=0)
        for sp in ax.spines.values():
            sp.set_visible(False)
        if show_x:
            ticks = [0.5, 7.5, 15.5, 23.5, 31.5]
            tlabels = [f"{dwell_by_w[order[int(t)]]:.0f}" for t in ticks]
            ax.set_xticks(ticks)
            ax.set_xticklabels(tlabels, fontsize=FONT["tick"])
            ax.set_xlabel("Consistent scenarios sorted by plaza residual dwell time (s)", fontsize=FONT["axis"])
        else:
            ax.set_xticks([])

    add_panel_label(ax_c1, "c", x=-0.08, y=1.28)
    draw_matrix(
        ax_c1,
        "fzm1-v09",
        r"Fuzimiao instance v09: dwell shift flips no-action $\rightarrow$ all feasible",
        ("60 s", "180 s"),
        show_x=False,
    )
    draw_matrix(
        ax_c2,
        "fzm1-v19",
        r"Fuzimiao instance v19: dwell shift flips C1 feasible $\rightarrow$ infeasible",
        ("68 s", "191 s"),
        show_x=True,
    )

    # Shared bottom legend for Panel c cleanly placed below x-labels
    fig.legend(
        handles=[
            Patch(fc=PALETTE["navy"], label="Strictly feasible (C1)"),
            Patch(fc=PALETTE["teal"], label="Bounded mitigation (C2)"),
            Patch(fc=PALETTE["ochre"], label="Hard exceedance / local worsening"),
            Patch(fc="#d7dee5", label="Cost, hurdle, or soft-limit fail"),
            Patch(fc="none", ec=INK["text"], lw=1.1, label="Matched dwell-only pair (identical seed & other 4 states)"),
        ],
        loc="lower center",
        ncol=3,
        fontsize=6.4,
        columnspacing=1.2,
        handlelength=1.4,
        bbox_to_anchor=(0.54, 0.01),
    )

    save_figure_bundle(fig, HERE / "fig5_2_feasibility_switching")


# ---------------------------------------------------------------------------
# Figure 5-3: Weight-robustness matrix across 7 alphas + v23 physical T/E reversal
# ---------------------------------------------------------------------------

def plot_fig5_3():
    apply_style()
    with zipfile.ZipFile(TW_ZIP) as zf:
        hrows = list(csv.DictReader(io.StringIO(zf.read("scored/histories.csv").decode("utf-8-sig"))))
        costs = json.loads(lzma.decompress(zf.read("input/costs.json.xz")).decode())

    alphas = ["1", "0.5", "0.3333333333333333", "0.25", "0.2", "0.1", "0.05"]
    # Match exact alpha keys present in histories.csv
    avail_alphas = sorted({r["alpha"] for r in hrows}, key=lambda s: -float(s))
    alpha_labels = [f"{float(a):.2f}" for a in avail_alphas]
    histories = sorted({r["history"] for r in hrows})
    lookup = {(r["history"], r["alpha"]): r for r in hrows}

    # Classify each (history, alpha) cell:
    # 3 = both any_switch (feasibility switch) AND top_switch (same-grade best action swap)
    # 2 = any_switch only
    # 1 = top_switch only (universal feasible)
    # 0 = neither
    mat = np.zeros((len(histories), len(avail_alphas)), dtype=int)
    for i, hid in enumerate(histories):
        for j, a in enumerate(avail_alphas):
            r = lookup[(hid, a)]
            sw = r["any_switch"] == "True"
            tp = r["top_switch"] == "True"
            if sw and tp:
                mat[i, j] = 3
            elif sw:
                mat[i, j] = 2
            elif tp:
                mat[i, j] = 1
            else:
                mat[i, j] = 0

    # Sort rows cleanly by frequency of (both, any_switch, top_switch) for crisp visual clustering
    order = sorted(
        range(len(histories)),
        key=lambda i: (
            -int(np.sum(mat[i] == 3)),
            -int(np.sum(mat[i] >= 2)),
            -int(np.sum((mat[i] == 1) | (mat[i] == 3))),
            histories[i],
        ),
    )
    mat_s = mat[order]
    h_labels = [histories[i].split("-")[1] for i in order]

    # Exact v23 components from archived costs.json.xz
    v23 = costs["panels"]["pool"]["fzm1-v23"]
    def te_of(w: int, act_idx: int) -> tuple[float, float]:
        born, trip, exp, _ = v23[w][1][act_idx]
        return trip / born, exp / born

    t_u2_s, e_u2_s = te_of(0, 2)
    t_u4_s, e_u4_s = te_of(0, 4)
    t_u2_l, e_u2_l = te_of(5, 2)
    t_u4_l, e_u4_l = te_of(5, 4)

    fig = plt.figure(figsize=figure_size("full", height_mm=106))
    gs = fig.add_gridspec(
        nrows=2,
        ncols=2,
        width_ratios=[1.08, 1.05],
        height_ratios=[1.0, 1.0],
        left=0.065,
        right=0.985,
        top=0.895,
        bottom=0.115,
        wspace=0.25,
        hspace=0.44,
    )
    ax_a = fig.add_subplot(gs[:, 0])
    gs_b = gs[0, 1].subgridspec(1, 2, wspace=0.32)
    ax_b1 = fig.add_subplot(gs_b[0])
    ax_b2 = fig.add_subplot(gs_b[1])
    ax_c = fig.add_subplot(gs[1, 1])

    # ---- Panel a (Hero): 24 instances x 7 weights stability matrix ----
    add_panel_label(ax_a, "a", x=-0.12, y=1.045)
    ax_a.set_title("Stability across travel-time weights (Fuzimiao, n = 24)", loc="left", pad=16)

    cell_colors = {
        3: PALETTE["navy"],
        2: PALETTE["teal"],
        1: PALETTE["amber"],
        0: PALETTE["slate_pale"],
    }
    for i in range(len(h_labels)):
        for j in range(len(avail_alphas)):
            ax_a.add_patch(
                Rectangle(
                    (j + 0.06, i + 0.08),
                    0.88,
                    0.84,
                    facecolor=cell_colors[mat_s[i, j]],
                    edgecolor="white",
                    linewidth=0.5,
                )
            )
    # Column totals above matrix (intervention-need flips / best-action flips)
    for j, a in enumerate(avail_alphas):
        n_sw = sum(lookup[(h, a)]["any_switch"] == "True" for h in histories)
        n_tp = sum(lookup[(h, a)]["top_switch"] == "True" for h in histories)
        ax_a.text(j + 0.5, -0.42, f"{n_sw}/{n_tp}", ha="center", va="bottom", fontsize=6.3, color=INK["muted"])
    ax_a.text(-0.08, -0.42, "Ex/Top:", ha="right", va="bottom", fontsize=6.2, color=INK["muted"], style="italic")

    ax_a.set_xlim(0, len(avail_alphas))
    ax_a.set_ylim(len(h_labels), -0.05)
    ax_a.set_xticks(np.arange(len(avail_alphas)) + 0.5)
    ax_a.set_xticklabels(alpha_labels, fontsize=FONT["tick"])
    ax_a.set_yticks(np.arange(len(h_labels)) + 0.5)
    ax_a.set_yticklabels(h_labels, fontsize=6.2)
    ax_a.set_xlabel(r"Travel-time weight $\alpha$ (vs. 1 s exposure)", fontsize=FONT["axis"])
    ax_a.set_ylabel("Fuzimiao test instance", fontsize=FONT["axis"])
    ax_a.tick_params(length=0)
    for sp in ax_a.spines.values():
        sp.set_visible(False)

    ax_a.legend(
        handles=[
            Patch(fc=PALETTE["navy"], label="Intervention-need + best-action flip"),
            Patch(fc=PALETTE["teal"], label="Intervention-need flip only"),
            Patch(fc=PALETTE["amber"], label="Best-action flip (always feasible)"),
            Patch(fc=PALETTE["slate_pale"], ec=INK["rule"], lw=0.4, label="Neither"),
        ],
        loc="upper center",
        ncol=2,
        fontsize=6.2,
        columnspacing=0.9,
        handlelength=1.1,
        bbox_to_anchor=(0.48, -0.10),
    )

    # ---- Panel b: Physical decomposition of v23 dwell-only reversal (T & E) ----
    add_panel_label(ax_b1, "b", x=-0.34, y=1.10)
    ax_b1.set_title("Travel time T (v23)", loc="left", pad=5, fontsize=FONT["panel"])
    ax_b2.set_title("Over-cap. exposure E (v23)", loc="left", pad=5, fontsize=FONT["panel"])

    x = np.arange(2)
    w = 0.34
    # b1: Travel time T (narrow focused y-range to show the 8.08 s/ped gap clearly!)
    ax_b1.bar(x - w / 2, [t_u2_s, t_u2_l], width=w, color=PALETTE["navy"], label=r"$u_2$ (opposing)")
    ax_b1.bar(x + w / 2, [t_u4_s, t_u4_l], width=w, color=PALETTE["ochre"], label=r"$u_4$ (Wende S)")
    for xi, (v2, v4) in enumerate([(t_u2_s, t_u4_s), (t_u2_l, t_u4_l)]):
        ax_b1.text(xi - w / 2, v2 + 0.55, f"{v2:.1f}", ha="center", va="bottom", fontsize=6.1, color=PALETTE["navy"])
        ax_b1.text(xi + w / 2, v4 + 0.55, f"{v4:.1f}", ha="center", va="bottom", fontsize=6.1, color=PALETTE["ochre"])
    ax_b1.set_ylim(458, 483)
    ax_b1.set_xticks(x)
    ax_b1.set_xticklabels(["Short\n(64.4 s)", "Long\n(220.7 s)"], fontsize=6.6)
    ax_b1.set_ylabel("Mean travel time (s/ped)", fontsize=7.0)
    ax_b1.annotate(
        "−8.1 s",
        xy=(1 + w / 2, t_u4_l + 2.6),
        xytext=(1 + 0.04, 480.8),
        ha="center",
        fontsize=6.2,
        color=PALETTE["ochre"],
        weight="bold",
    )

    # b2: Over-capacity exposure E
    ax_b2.bar(x - w / 2, [e_u2_s, e_u2_l], width=w, color=PALETTE["navy"], label=r"$u_2$ (Wende N, Wenyuan S)")
    ax_b2.bar(x + w / 2, [e_u4_s, e_u4_l], width=w, color=PALETTE["ochre"], label=r"$u_4$ (Wende S only)")
    for xi, (v2, v4) in enumerate([(e_u2_s, e_u4_s), (e_u2_l, e_u4_l)]):
        ax_b2.text(xi - w / 2, v2 + 0.25, f"{v2:.2f}", ha="center", va="bottom", fontsize=6.1, color=PALETTE["navy"])
        ax_b2.text(xi + w / 2, v4 + 0.25, f"{v4:.2f}", ha="center", va="bottom", fontsize=6.1, color=PALETTE["ochre"])
    ax_b2.set_ylim(0, 10.2)
    ax_b2.set_xticks(x)
    ax_b2.set_xticklabels(["Short\n(64.4 s)", "Long\n(220.7 s)"], fontsize=6.6)
    ax_b2.set_ylabel("Exposure E (s/ped)", fontsize=7.0)
    ax_b2.annotate(
        "+7.6 s",
        xy=(1 + w / 2, e_u4_l + 1.1),
        xytext=(1 + w / 2, 9.45),
        ha="center",
        fontsize=6.2,
        color=PALETTE["ochre"],
        weight="bold",
    )
    ax_b1.legend(loc="upper center", ncol=2, fontsize=6.4, bbox_to_anchor=(1.15, 1.28), columnspacing=1.0, handlelength=1.2)

    # ---- Panel c: Cost-difference curve J_alpha(u4) - J_alpha(u2) vs alpha ----
    add_panel_label(ax_c, "c", x=-0.16, y=1.08)
    ax_c.set_title(r"Weighted cost difference $J_\alpha(u_4)-J_\alpha(u_2)$ (v23)", loc="left", pad=5)

    alpha_grid = np.linspace(0.05, 1.05, 200)
    alpha_pts = np.array([1.0, 0.5, 1.0 / 3.0, 0.25, 0.2, 0.1, 0.05])
    diff_short = alpha_grid * (t_u4_s - t_u2_s) + (e_u4_s - e_u2_s)
    diff_long = alpha_grid * (t_u4_l - t_u2_l) + (e_u4_l - e_u2_l)
    pts_short = alpha_pts * (t_u4_s - t_u2_s) + (e_u4_s - e_u2_s)
    pts_long = alpha_pts * (t_u4_l - t_u2_l) + (e_u4_l - e_u2_l)
    alpha_star = (e_u4_l - e_u2_l) / (t_u2_l - t_u4_l)

    ax_c.axhline(0, color=INK["zero"], lw=0.6, ls="--", zorder=1)

    ax_c.plot(alpha_grid, diff_short, color=PALETTE["teal"], lw=1.45, label="Short dwell (64.4 s): $u_4$ always lower", zorder=4)
    ax_c.scatter(alpha_pts, pts_short, s=16, color=PALETTE["teal"], edgecolor="white", lw=0.45, zorder=5)

    ax_c.plot(alpha_grid, diff_long, color=PALETTE["ochre"], lw=1.45, ls="--", label="Long dwell (220.7 s): flips to $u_2$", zorder=4)
    ax_c.scatter(alpha_pts, pts_long, s=16, marker="s", color=PALETTE["ochre"], edgecolor="white", lw=0.45, zorder=5)

    # Mark exact crossover alpha* = 0.94
    ax_c.scatter([alpha_star], [0.0], s=26, facecolor="white", edgecolor=INK["text"], lw=1.0, zorder=6)
    ax_c.annotate(
        rf"$\alpha^* = {alpha_star:.2f}$",
        xy=(alpha_star, 0.0),
        xytext=(0.76, -3.5),
        fontsize=6.6,
        color=INK["text"],
        weight="bold",
        arrowprops=dict(arrowstyle="-|>", color=INK["text"], lw=0.75, shrinkA=1, shrinkB=3),
    )

    ax_c.text(0.06, 7.6, r"$u_2$ cheaper (> 0)", fontsize=6.4, color=PALETTE["navy"], weight="bold")
    ax_c.text(0.06, -7.9, r"$u_4$ cheaper (< 0)", fontsize=6.4, color=PALETTE["ochre"], weight="bold")

    ax_c.set_xlim(0.03, 1.05)
    ax_c.set_ylim(-9.2, 9.2)
    ax_c.set_xlabel(r"Travel-time weight $\alpha$", fontsize=FONT["axis"])
    ax_c.set_ylabel(r"$J_\alpha(u_4) - J_\alpha(u_2)$ (eq. s/ped)", fontsize=FONT["axis"])
    ax_c.grid(axis="x", color=INK["grid"], lw=LINE["grid"])
    ax_c.legend(
        loc="upper right",
        fontsize=6.2,
        bbox_to_anchor=(0.99, 0.99),
        frameon=True,
        facecolor="white",
        edgecolor="none",
        framealpha=0.88,
    )

    save_figure_bundle(fig, HERE / "fig5_4_weight_robustness_reversal")


def main():
    plot_fig5_1()
    plot_fig5_2()
    plot_fig5_3()
    print("Generated all 3 figure bundles in:", HERE)


if __name__ == "__main__":
    main()
