"""Render the Itaewon appendix maps. Use --extract to refresh observed model tracks."""

import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch, Patch, Rectangle
import matplotlib.patheffects as pe
import numpy as np
from PIL import Image
from shapely import union_all
from shapely.geometry import LineString, Polygon
from shapely.plotting import patch_from_polygon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(ROOT / "src"))
from experiment_style import FONT, INK, LINE, apply_style, figure_size
from crowd_control_agent.simulation.urban_geometry import compile_scene
from crowd_control_agent.simulation.urban_control_geometry import compile_layout, footprint

MODEL = ROOT / "models/itaewon/geometry_walkable_v3.json"
TRIALS = ROOT / "artifacts/paper_b_itaewon_acceptance_20261204_v2/paper_b_itaewon_acceptance/gate_1"
SAMPLE = HERE / "route_samples.csv"
FIELDS = ("case", "flow", "destination", "roster_index", "frame", "x_m", "y_m")
COLORS = ("#116274", "#906128")
ZONE_INK = {"A": "#234f6a", "B": "#81521d", "C": "#345f50"}
ZONE_FILL = {"A": "#7299ad", "B": "#e6bd7c", "C": "#a0c4b7"}
ZONE_NAMES = {"A": "核心保护区", "B": "蓄客缓冲区", "C": "通行与绕行接驳区"}
PANELS = (
    ("(a) 梨泰院路横穿", "u0", (("Q1", "向东"), ("Q2", "向西"))),
    ("(b) 世界美食街游逛", "u0", (("Q5", "向东"), ("Q6", "向西"))),
    ("(c) 地铁出站后到访北街", "u0", (("Q3a", "访问西段"), ("Q3b", "访问东段"))),
    ("(d) 北街驻留后返程", "u0", (("Q4a", "西段出发"), ("Q4b", "东段出发"))),
    ("(e) 经西侧公共巷绕行", "west_detour", (("Q3a", "访问西段"),)),
    ("(f) 经东侧公共街绕行", "east_detour", (("Q3a", "访问西段"),)),
)


def extract_samples():
    """Select the lowest completed roster index per flow and destination within each trial."""
    rows = []
    for case in ("u0", "west_detour", "east_detour"):
        folder = TRIALS / case
        manifest = json.loads((folder / "gate1_files.json").read_text(encoding="utf-8"))
        for name in ("trajectories.csv.gz", "events.csv", "gate1_receipt.json"):
            with (folder / name).open("rb") as source:
                if hashlib.file_digest(source, "sha256").hexdigest() != manifest[name]:
                    raise ValueError(f"Source checksum mismatch: {case}/{name}")
        receipt = json.loads((folder / "gate1_receipt.json").read_text(encoding="utf-8"))
        with (folder / "events.csv").open(encoding="utf-8", newline="") as stream:
            finished = {int(r["roster_index"]) for r in csv.DictReader(stream) if r["event"] == "exit"}
        if len(finished) != receipt["departed"]:
            raise ValueError(f"Completed trip count mismatch: {case}")
        job = json.loads((folder / "gate1_job.json").read_text(encoding="utf-8"))
        selected = {}
        for agent in sorted(job["roster"], key=lambda r: r["roster_index"]):
            flow, destination = agent["route"], agent["destination"]
            if agent["roster_index"] in finished and (case == "u0" or flow == "Q3a"):
                selected.setdefault((flow, destination), agent["roster_index"])
        by_index = {idx: pair for pair, idx in selected.items()}
        paths = {idx: [] for idx in by_index}
        with gzip.open(folder / "trajectories.csv.gz", "rt", encoding="utf-8", newline="") as stream:
            for r in csv.DictReader(stream):
                idx = int(r["roster_index"])
                if idx in paths:
                    paths[idx].append((int(r["frame"]), r["x_m"], r["y_m"]))
        for idx, points in sorted(paths.items()):
            if not points:
                raise ValueError(f"Missing trajectory: {case}/{idx}")
            for i, (frame, x, y) in enumerate(points):
                if i == 0 or i == len(points) - 1 or frame % receipt["fps"] == 0:
                    rows.append((case, *by_index[idx], idx, frame, x, y))
    with SAMPLE.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(rows)


def save_figure(fig, stem):
    for ext in ("pdf", "svg", "png"):
        fig.savefig(HERE / f"{stem}.{ext}", dpi=600)
    plt.close(fig)


def render_routes(geometry, compiled):
    polygons = [np.asarray(part["geometry"]["vertices"])[face, :2]
                for part in compiled["pieces"] if part["role"] in ("floor", "route")
                for face in part["geometry"]["faces"]]
    hotel = next(b["polygon"] for b in geometry["buildings"] if b["id"] == "hamilton_hotel")
    tracks = {}
    with SAMPLE.open(encoding="utf-8", newline="") as stream:
        for r in csv.DictReader(stream):
            key = r["case"], r["flow"], r["destination"]
            tracks.setdefault(key, []).append((float(r["x_m"]), float(r["y_m"])))

    fig, axes = plt.subplots(3, 2, figsize=figure_size("full", height_mm=117))
    fig.subplots_adjust(left=.025, right=.975, top=.94, bottom=.073, hspace=.50, wspace=.08)
    for ax, (title, case, flow_labels) in zip(axes.flat, PANELS, strict=True):
        ax.add_collection(PolyCollection(polygons, facecolors="#dfe6e8", edgecolors="none"))
        ax.fill(*np.asarray(hotel).T, color="#f2f0ec", zorder=0)
        handles = []
        for j, (flow, label) in enumerate(flow_labels):
            color = COLORS[j]
            style = "-" if j == 0 else (0, (4, 1.8))
            handles.append(Line2D([], [], color=color, ls=style, lw=LINE["data"], label=f"{flow} {label}"))
            samples = [v for (c, f, _), v in tracks.items() if (c, f) == (case, flow)]
            if not samples:
                raise ValueError(f"Missing plotted flow: {case}/{flow}")
            for points in samples:
                xy = np.asarray(points)
                ax.plot(*xy.T, color=color, ls=style, lw=LINE["data"])
                ax.plot(*xy[0], "o", ms=3, mec=color, mfc="white", mew=.8)
                # Orient the arrow using displacement along the observed walking path.
                distance = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
                at = distance[-1] * (.42 if j == 0 else .62)
                ends = np.column_stack([np.interp([at, at+6], distance, axis) for axis in xy.T])
                ax.annotate("", xy=ends[1], xytext=ends[0],
                            arrowprops=dict(arrowstyle="-|>", color=color, lw=.85,
                                            mutation_scale=8, shrinkA=0, shrinkB=0))
        ax.set(xlim=(-97, 140), ylim=(-24, 60), aspect="equal")
        ax.set_axis_off()
        ax.set_title(title, loc="left", fontsize=FONT["axis"], pad=3)
        ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(.5, .04),
                  ncol=2, handlelength=1.8, handletextpad=.45, columnspacing=1.4,
                  borderaxespad=0, fontsize=FONT["note"])
    axes[0, 0].text(31, 17, "汉密尔顿酒店", ha="center", va="center",
                    fontsize=FONT["note"], color=INK["muted"])
    save_figure(fig, "itaewon_routes")


def zone_legend():
    return [Patch(facecolor=ZONE_FILL[z], edgecolor=ZONE_INK[z], lw=.7, label=f"{z}  {name}")
            for z, name in ZONE_NAMES.items()]


def render_context():
    # Image coordinates are visual landmarks on each provided view (width normalized to 1000).
    # B markers locate the street frontage only. Its experimental polygons are shown in Fig. A1-4.
    landmarks = [
        ("A", "西侧辅巷", (237, 293), (232, 284), (154, 260)),
        ("A", "主坡巷", (423, 286), (427, 277), (359, 292)),
        ("A", "北街 T 口", (414, 202), (415, 204), (364, 149)),
        ("A", "东侧辅街", (738, 277), (727, 267), (804, 279)),
        ("B", "主巷南口", (430, 381), (431, 346), (376, 453)),
        ("B", "地铁站口", (502, 376), (504, 344), (560, 432)),
        ("C", "北街通行段", (591, 193), (590, 183), (633, 137)),
        ("C", "南街人行带", (311, 387), (312, 361), (209, 427)),
    ]
    for original, satellite in (("itaewon_satellite.jpg", True), ("itaewon_street_map.png", False)):
        with Image.open(HERE / original) as im:
            rgb = np.array(im.convert("RGB"))
        height = 1000 * rgb.shape[0] / rgb.shape[1]
        fig = plt.figure(figsize=figure_size("full", height_mm=120))
        ax = fig.add_axes([0, .075, 1, .925])
        ax.imshow(rgb, extent=(0, 1000, height, 0), interpolation="none", origin="upper")
        ax.set(xlim=(0, 1000), ylim=(height, 0), aspect="equal")
        ax.set_axis_off()
        for zone, label, map_point, satellite_point, text_point in landmarks:
            point = satellite_point if satellite else map_point
            color = ZONE_INK[zone]
            ax.annotate("", xy=point, xytext=text_point, arrowprops=dict(
                arrowstyle="-", lw=2.6, color="white", shrinkA=0, shrinkB=0))
            ax.annotate(f"{zone}  {label}", xy=point, xytext=text_point,
                        ha="center", va="center", color=color, fontsize=FONT["axis"],
                        bbox=dict(boxstyle="square,pad=.24", fc="white", ec=color, lw=.65),
                        arrowprops=dict(arrowstyle="-", lw=1.05, color=color, shrinkB=0))
            ax.plot(*point, marker={"A": "^", "B": "s", "C": "o"}[zone], ms=4.2,
                    mfc=color, mec="white", mew=.7, zorder=5)
        fig.legend(handles=zone_legend(), ncol=3, loc="lower center", bbox_to_anchor=(.5, .01),
                   handlelength=1.2, columnspacing=2.8, borderaxespad=0)
        save_figure(fig, Path(original).stem + "_zones")


def render_model_zones(geometry, compiled):
    config = ROOT / "config/experiments/scenes"
    scene = json.loads((config / "itaewon_mode_b.json").read_text(encoding="utf-8"))
    layout = compile_layout(geometry, json.loads((config / "itaewon_gate2_layout.json").read_text(encoding="utf-8")))
    parts = {p["id"]: footprint(p["geometry"]) for p in compiled["pieces"] + layout["extra_pieces"]
             if p["role"] in ("route", "floor")}
    a_ids = {"route_" + ref for ref in scene["zones"]["A"]["geometry_refs"]} | {"floor_N_CORE", "floor_ALLEY_NORTH"}
    pools, lines = {}, {}
    for name, row in layout["queue_areas"].items():
        floor = parts[row["floor"]]
        pools[name] = floor.intersection(Polygon(row["polygon"]))
        lines[name] = floor.intersection(LineString(row["spillback_line"]))
        if abs(pools[name].area - row["walkable_area_m2"]) > 5e-5:
            raise ValueError(f"Queue area mismatch: {name}")
    reserve = parts["floor_BORROWED_LANE"]
    b_ids = {"route_" + ref for ref in scene["zones"]["B"]["geometry_refs"]} | {"floor_S_STATION"}
    b = union_all([parts[k] for k in sorted(b_ids & parts.keys())] + list(pools.values()) + [reserve])
    a = union_all([parts[k] for k in sorted(a_ids)])
    walkable = union_all(list(parts.values()))
    zones = {"C": walkable.difference(a.union(b)), "B": b.difference(a), "A": a}
    if abs(sum(shape.area for shape in zones.values()) - walkable.area) > 1e-4:
        raise ValueError("Zone areas must cover the walkable footprint exactly once")

    fig = plt.figure(figsize=figure_size("full", height_mm=83))
    overview = fig.add_axes([.013, .23, .61, .62])
    closeup = fig.add_axes([.66, .23, .33, .62])
    for ax in (overview, closeup):
        for zone, shape in zones.items():
            ax.add_patch(patch_from_polygon(shape, fc=ZONE_FILL[zone], ec=ZONE_INK[zone], lw=.48))
        for shape in pools.values():
            ax.add_patch(patch_from_polygon(shape, fc="#f4d5a3", ec=ZONE_INK["B"], lw=.9, hatch="////"))
        ax.add_patch(patch_from_polygon(reserve, fc="white", ec=ZONE_INK["B"], ls="--", lw=.85))
        for line in lines.values():
            ax.plot(*line.xy, c="#222b31", lw=1.7, solid_capstyle="butt")
        ax.set_aspect("equal")
        ax.set_axis_off()
    overview.set(xlim=(-100, 141), ylim=(-50, 73))
    closeup.set(xlim=(-14, 49), ylim=(-37, 10))
    overview.set_title("(a) 街区步行面", fontsize=FONT["axis"], pad=4)
    closeup.set_title("(b) 南口与站口缓冲区", fontsize=FONT["axis"], pad=4)
    overview.add_patch(Rectangle((-14, -37), 63, 47, fc="none", ec=INK["muted"], ls=":", lw=.8))

    def label(ax, name, point, place, color):
        ax.annotate(name, xy=point, xytext=place, ha="center", va="center", color=color,
                    fontsize=FONT["note"], bbox=dict(fc="white", ec="none", pad=.45, alpha=.95),
                    arrowprops=dict(arrowstyle="-", color=color, lw=.65, shrinkA=1, shrinkB=0))

    for kind, name, pos, txt in [
        ("A", "西侧辅巷", (-55, 15), (-76, 23)), ("A", "主坡巷", (-1.3, 20), (18, 24)),
        ("A", "北街 T 口", (-8, 45), (-22, 64)), ("A", "东侧辅街", (93, 17), (113, 26)),
        ("C", "北街通行", (58, 46), (56, 64)), ("C", "南街通行", (68, -7), (90, -27)),
    ]:
        label(overview, f"{kind} {name}", pos, txt, ZONE_INK[kind])
    overview.text(17, -43, "B 区见右图", ha="center", va="center", fontsize=FONT["note"], color=ZONE_INK["B"])
    for key, name, xy in [("main_south_landing", "南口", (5, 6)),
                           ("station_exit_1_release", "站口", (40, -33))]:
        shape = pools[key]
        label(closeup, f"B {name}\n{shape.area:.2f} m²", shape.representative_point().coords[0], xy, ZONE_INK["B"])
    label(closeup, "临时借道", (9, -19.8), (2, -31), ZONE_INK["B"])
    overview.plot([-95, -75], [-42, -42], color=INK["text"], lw=1.3)
    overview.text(-85, -39, "20 m", fontsize=FONT["note"], ha="center")
    closeup.plot([-11, -6], [-34, -34], color=INK["text"], lw=1.3)
    closeup.text(-8.5, -32.6, "5 m", fontsize=FONT["note"], ha="center")
    fig.legend(handles=zone_legend(), loc="lower center", bbox_to_anchor=(.5, .125), ncol=3,
               handlelength=1.2, columnspacing=2.8, borderaxespad=0)
    special = [Patch(fc="#f4d5a3", ec=ZONE_INK["B"], hatch="////", label="计入名义蓄客量的面积"),
               Line2D([], [], color="#222b31", lw=1.7, label="回溢保护线"),
               Patch(fc="white", ec=ZONE_INK["B"], ls="--", label="仅组合措施开放的借道面")]
    fig.legend(handles=special, loc="lower center", bbox_to_anchor=(.5, .015), ncol=3,
               handlelength=1.5, columnspacing=2.2, borderaxespad=0)
    save_figure(fig, "itaewon_model_zones")


def _draw_flow_arrow(ax, p0, p1, color="#15803d", dashed=False, lw=1.6, ms=7.0, zorder=4):
    ls = (0, (4.5, 3.2)) if dashed else "-"
    arr = FancyArrowPatch(
        p0, p1,
        arrowstyle="-|>,head_length=3.4,head_width=2.1",
        color=color, linewidth=lw, linestyle=ls,
        mutation_scale=ms / 2.6, shrinkA=0, shrinkB=0, zorder=zorder,
    )
    if not dashed:
        arr.set_path_effects([pe.withStroke(linewidth=lw + 1.4, foreground="white")])
    ax.add_patch(arr)
    return arr


def _draw_forbidden_arrow(ax, p0, p1, color="#dc2626", lw=1.6, ms=7.0, zorder=4):
    _draw_flow_arrow(ax, p0, p1, color=color, dashed=False, lw=lw, ms=ms, zorder=zorder)
    mx, my = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5
    badge = Circle((mx, my), radius=10.5, facecolor=color, edgecolor="white", linewidth=1.2, zorder=zorder + 4)
    ax.add_patch(badge)
    ax.plot([mx - 5.8, mx + 5.8], [my, my], color="white", lw=2.0, solid_capstyle="butt", zorder=zorder + 5)


def _draw_gate_bar(ax, p0, p1, color="#b45309", lw=2.6, zorder=5):
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color="white", lw=lw + 2.0, solid_capstyle="butt", zorder=zorder)
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=color, lw=lw, solid_capstyle="butt", zorder=zorder + 1)


def _draw_note(ax, xy, text, color="#26333f", ha="center", va="center", zorder=6):
    ax.text(
        xy[0], xy[1], text, ha=ha, va=va, color=color, fontsize=FONT["note"] - 0.3,
        bbox=dict(boxstyle="round,pad=0.18", fc="white", ec=color, lw=0.6, alpha=0.94),
        zorder=zorder,
    )


def render_measures():
    with Image.open(HERE / "itaewon_street_map.png") as im:
        rgb = np.array(im.convert("RGB"))
    height = 1000 * rgb.shape[0] / rgb.shape[1]

    # Street geometry in normalized 1000-wide image coordinates
    # Main slope alley: north ~(414, 202), south ~(430, 381)
    # West alley: north ~(218, 214), south ~(255, 385)
    # East street: north ~(731, 180), south ~(744, 355)
    # Metro Exit 1: ~(502, 376)
    def offset_pts(p0, p1, dx):
        return (p0[0] + dx, p0[1]), (p1[0] + dx, p1[1])

    main_n, main_s = (416, 214), (428, 368)
    west_n, west_s = (221, 224), (252, 374)
    east_n, east_s = (732, 192), (743, 344)

    measures = [
        ("(a) $u_0$ 常规双向", "u0"),
        ("(b) $u_{1a}$ 主巷只下", "u1a"),
        ("(c) $u_{1b}$ 主巷只上", "u1b"),
        ("(d) $u_2$ 南口分批上坡", "u2"),
        ("(e) $u_3$ 主巷只下 + 南街借道 + 站口波次", "u3"),
        ("(f) $u_4$ 主巷只上 + 站口波次", "u4"),
    ]

    fig, axes = plt.subplots(3, 2, figsize=figure_size("full", height_mm=138))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.95, bottom=0.085, hspace=0.22, wspace=0.05)

    for ax, (title, code) in zip(axes.flat, measures, strict=True):
        ax.imshow(rgb, extent=(0, 1000, height, 0), interpolation="bilinear", origin="upper", alpha=0.86)
        ax.set(xlim=(130, 860), ylim=(445, 145), aspect="equal")
        ax.set_axis_off()
        ax.set_title(title, loc="left", fontsize=FONT["axis"], pad=3)

        if code == "u0":
            # All three north-south corridors bidirectional green
            for p_n, p_s in ((main_n, main_s), (west_n, west_s), (east_n, east_s)):
                u0, u1 = offset_pts(p_s, p_n, -7)
                d0, d1 = offset_pts(p_n, p_s, +7)
                _draw_flow_arrow(ax, u0, u1)
                _draw_flow_arrow(ax, d0, d1)
            # Subtle minimal landmarks in panel (a) only
            for xy, lbl in [
                ((360, 290), "主坡巷"),
                ((180, 300), "西辅巷"),
                ((805, 270), "东辅街"),
                ((505, 415), "1号口"),
            ]:
                ax.text(xy[0], xy[1], lbl, ha="center", va="center", fontsize=FONT["note"] - 0.5,
                        color=INK["text"], bbox=dict(boxstyle="square,pad=0.14", fc="white", ec="#94a3b8", lw=0.45, alpha=0.9),
                        zorder=6)

        elif code == "u1a":
            # Main alley: down allowed (green), up forbidden (red + badge)
            u0, u1 = offset_pts(main_s, main_n, -8)
            d0, d1 = offset_pts(main_n, main_s, +8)
            _draw_forbidden_arrow(ax, u0, u1)
            _draw_flow_arrow(ax, d0, d1)
            # Side alleys: up allowed (detour)
            _draw_flow_arrow(ax, west_s, west_n)
            _draw_flow_arrow(ax, east_s, east_n)

        elif code == "u1b":
            # Main alley: up allowed (green), down forbidden (red + badge)
            u0, u1 = offset_pts(main_s, main_n, -8)
            d0, d1 = offset_pts(main_n, main_s, +8)
            _draw_flow_arrow(ax, u0, u1)
            _draw_forbidden_arrow(ax, d0, d1)
            # Side alleys: down allowed (detour)
            _draw_flow_arrow(ax, west_n, west_s)
            _draw_flow_arrow(ax, east_n, east_s)

        elif code == "u2":
            # Main alley bidirectional; south landing batched release
            u0, u1 = offset_pts(main_s, main_n, -7)
            d0, d1 = offset_pts(main_n, main_s, +7)
            _draw_flow_arrow(ax, u0, u1, dashed=True)
            _draw_flow_arrow(ax, d0, d1)
            _draw_gate_bar(ax, (411, 372), (446, 370))
            _draw_note(ax, (345, 412), "南口分批 15/30 s", color="#b45309")
            # Side alleys bidirectional
            for p_n, p_s in ((west_n, west_s), (east_n, east_s)):
                _draw_flow_arrow(ax, *offset_pts(p_s, p_n, -6))
                _draw_flow_arrow(ax, *offset_pts(p_n, p_s, +6))

        elif code == "u3":
            # Main alley down-only; station exit wave release; south street borrowed lane; side alleys up
            u0, u1 = offset_pts(main_s, main_n, -8)
            d0, d1 = offset_pts(main_n, main_s, +8)
            _draw_forbidden_arrow(ax, u0, u1)
            _draw_flow_arrow(ax, d0, d1)
            _draw_flow_arrow(ax, west_s, west_n)
            _draw_flow_arrow(ax, east_s, east_n)
            # Station exit 1 wave gate + pulsed arrow
            _draw_gate_bar(ax, (488, 374), (518, 372))
            _draw_flow_arrow(ax, (504, 405), (502, 355), dashed=True)
            _draw_note(ax, (602, 412), "站口波次 24/30 s", color="#b45309")
            # Borrowed lane strip (westbound from station exit to main alley south)
            lane = Rectangle((432, 378), 64, 15, angle=-4.0, fc="#dcfce7", ec="#15803d", ls="--", lw=1.1, alpha=0.82, zorder=3)
            ax.add_patch(lane)
            _draw_flow_arrow(ax, (494, 382), (436, 387), lw=1.5, ms=6.5)
            _draw_note(ax, (354, 412), "南街借道 3.5 m", color="#15803d")

        elif code == "u4":
            # Main alley up-only; station exit wave release; side alleys down
            u0, u1 = offset_pts(main_s, main_n, -8)
            d0, d1 = offset_pts(main_n, main_s, +8)
            _draw_flow_arrow(ax, u0, u1)
            _draw_forbidden_arrow(ax, d0, d1)
            _draw_flow_arrow(ax, west_n, west_s)
            _draw_flow_arrow(ax, east_n, east_s)
            # Station exit 1 wave gate + pulsed arrow
            _draw_gate_bar(ax, (488, 374), (518, 372))
            _draw_flow_arrow(ax, (504, 405), (502, 355), dashed=True)
            _draw_note(ax, (602, 412), "站口波次 24/30 s", color="#b45309")

    legend_handles = [
        Line2D([], [], color="#15803d", lw=1.8, marker=">", markersize=5.5, label="允许通行"),
        Line2D([], [], color="#dc2626", lw=1.8, marker="o", markerfacecolor="#dc2626", markeredgecolor="white", markersize=6.5, label="禁止通行（含禁行标识）"),
        Line2D([], [], color="#b45309", lw=2.2, ls="-", label="分批 / 波次放行断面"),
        Line2D([], [], color="#15803d", lw=1.6, ls="--", label="脉冲波次放行流向"),
        Patch(facecolor="#dcfce7", edgecolor="#15803d", linestyle="--", lw=1.0, label="南街临时借道 (3.5 m)"),
    ]
    fig.legend(handles=legend_handles, loc="lower center", bbox_to_anchor=(0.5, 0.015),
               ncol=5, handlelength=1.8, columnspacing=1.5, fontsize=FONT["note"], borderaxespad=0)
    save_figure(fig, "itaewon_measures")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extract", action="store_true", help="Refresh route_samples.csv from the archived trajectories")
    parser.add_argument("--measures-only", action="store_true", help="Render only the 6-measure schematic figure")
    args = parser.parse_args()
    if args.extract:
        extract_samples()
    apply_style()
    families = font_manager.FontProperties(family=["Microsoft YaHei", "Noto Sans CJK SC", "Noto Sans SC"])
    cjk_font = font_manager.findfont(families, fallback_to_default=False)
    plt.rcParams["font.family"] = font_manager.FontProperties(fname=cjk_font).get_name()
    if args.measures_only:
        render_measures()
        raise SystemExit(0)
    geometry = json.loads(MODEL.read_text(encoding="utf-8"))
    compiled, _ = compile_scene(geometry)
    render_routes(geometry, compiled)
    render_context()
    render_model_zones(geometry, compiled)
    render_measures()
