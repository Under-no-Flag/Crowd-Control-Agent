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
from matplotlib.patches import Patch, Rectangle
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extract", action="store_true", help="Refresh route_samples.csv from the archived trajectories")
    if parser.parse_args().extract:
        extract_samples()
    apply_style()
    families = font_manager.FontProperties(family=["Microsoft YaHei", "Noto Sans CJK SC", "Noto Sans SC"])
    cjk_font = font_manager.findfont(families, fallback_to_default=False)
    plt.rcParams["font.family"] = font_manager.FontProperties(fname=cjk_font).get_name()
    geometry = json.loads(MODEL.read_text(encoding="utf-8"))
    compiled, _ = compile_scene(geometry)
    render_routes(geometry, compiled)
    render_context()
    render_model_zones(geometry, compiled)
