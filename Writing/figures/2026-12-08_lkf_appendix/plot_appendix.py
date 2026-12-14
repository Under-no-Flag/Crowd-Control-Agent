"""Render the Lan Kwai Fong appendix figures from frozen geometry and sampled runs.

The context map uses the saved local-grid aerial crop and its source metadata.
The CSV contains 1 s samples and both endpoints from the passed MassMotion
11.0.12.0 v3 connectivity checks smoke_00, smoke_01, and smoke_02. Database
digests and the simulation seed are included in the CSV. Planned routes are
recomputed from the registered network and measures when drawing the figure.
"""

import csv
from collections import defaultdict
from itertools import pairwise
import json
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.lines import Line2D
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import Patch
import numpy as np
from PIL import Image
from pyproj import Transformer
from shapely import union_all
from shapely.geometry import LineString, Point, Polygon, shape
from shapely.plotting import patch_from_polygon

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCENES = ROOT / "config/experiments/scenes"
sys.path[:0] = [str(HERE.parent), str(ROOT / "src")]

from experiment_style import FONT, INK, LINE, apply_style, figure_size
from crowd_control_agent.simulation.lkf_control_geometry import compile_layout
from crowd_control_agent.simulation.lkf_scene import blocked_directions, validate_network
from crowd_control_agent.evaluation.lkf_replay import flow_lines
from crowd_control_agent.simulation.urban_geometry import polygons

EXTENT = (-75, 178, -90, 149)
CORE = "#225c7d"
QUEUE = "#8a5b1e"
BYPASS = "#337461"
WALK = "#e5eaed"
BUILDING = "#eae6df"
AREA_COLOR = {"A": "#78abc4", "B": "#eccb8d", "C": "#cce1d9"}
ZONE_INK = {"A": CORE, "B": QUEUE, "C": BYPASS}
PORTALS = {
    "queen_east": ("P1", "Queen’s Rd C, east (MTR D2)"),
    "queen_nw": ("P2", "Queen’s Rd C, northwest"),
    "stanley_west": ("P3", "Stanley St, west"),
    "wellington_west": ("P4", "Wellington St, west"),
}
PLACES = (
    ("A1", "D’Aguilar St slope", "route_diag_s3", (-54, 16)),
    ("A2", "Lan Kwai Fong bend", "floor_lkf_turn", (24, -1)),
    ("A3", "Wyndham St receiving end", "route_wyndham_n2", (85, 45)),
    ("B1", "Wellington St approach", "wellington_w", (-8, 70)),
    ("B2", "D’Aguilar St north approach", "diag_n2", (44, 91)),
    ("C1", "Queen’s Rd Central", "route_queen_mid", (126, 96)),
    ("C2", "Wyndham St downhill bypass", "route_wyndham_m", (66, -34)),
)
CONTEXT_LABELS = (
    ("Stanley St", (53, 107), -43),
    ("Queen’s Rd Central", (134, 104), -49),
    ("Wellington St", (54, 23), -52),
    ("Wo On Lane", (-26, 86), -53),
    ("Wing Wah Lane", (-41, 57), -30),
    ("D’Aguilar St", (-53, -37), 58),
    ("Lan Kwai Fong", (-2, -26), 39),
    ("Wyndham St", (68, -11), 57),
)
SMOKE_PANELS = (
    ("(d) Native check: direct core route", "core_direct"),
    ("(e) Native check: core loop", "lkf_loop_egress"),
    ("(f) Native check: perimeter diversion", "perimeter_diversion"),
)


def read(path):
    return json.loads(path.read_text())


def paint(ax, geometry, color, edge="none", **kw):
    for polygon in polygons(geometry):
        if polygon.area > .005:
            ax.add_patch(patch_from_polygon(polygon, facecolor=color, edgecolor=edge, **kw))


def line(ax, points, **kw):
    ax.plot(*np.asarray(points)[:, :2].T, **kw)


def setup_map(ax, extent=EXTENT):
    ax.set(xlim=extent[:2], ylim=extent[2:], aspect="equal")
    ax.set_axis_off()


def framed_text(ax, x, y, label, *, color=INK["text"], stroke="white", **kw):
    ax.text(x, y, label, color=color, ha="center", va="center", fontsize=FONT["note"],
            path_effects=[pe.withStroke(linewidth=2, foreground=stroke)], **kw)


def scale_north(ax, metres=25, color=INK["text"], *, north=True):
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    x = x1 - (x1-x0)*.05 - metres
    y = y0 + (y1-y0)*.08
    ax.plot([x, x+metres], [y, y], color=color, lw=1.15, solid_capstyle="butt", zorder=15)
    framed_text(ax, x+metres/2, y+(y1-y0)*.045, f"{metres} m", color=color,
                stroke=INK["text"] if color=="white" else "white", zorder=15)
    if north:
        ax.annotate("N", (.94, .94), (.94, .82), xycoords="axes fraction", textcoords="axes fraction",
                    ha="center", va="center", fontsize=FONT["note"], color=color, zorder=16,
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=.9, shrinkA=1, shrinkB=4))


def save(fig, name):
    for extension in ("png", "pdf", "svg"):
        fig.savefig(HERE / f"lkf_{name}.{extension}", dpi=600)
    plt.close(fig)


def model_base(ax, buildings, ground, extent=EXTENT):
    setup_map(ax, extent)
    paint(ax, buildings, BUILDING, "#d4d0c8", linewidth=.25)
    paint(ax, ground, WALK, "#d1d9dd", linewidth=.35)


def osm_background(ax, model):
    osm = read(ROOT / "models/lkf/osm-source.json")["elements"]
    tr = Transformer.from_crs(4326, model["epsg"], always_xy=True)
    x0, y0 = model["origin_projected_m"]
    points = {}
    for n in (r for r in osm if r["type"] == "node"):
        x, y = tr.transform(n["lon"], n["lat"])
        points[n["id"]] = (x-x0, y-y0)
    ways = [r for r in osm if r["type"] == "way" and all(n in points for n in r["nodes"])]
    for way in ways:
        tags = way.get("tags", {})
        coords = [points[n] for n in way["nodes"]]
        if tags.get("building") and len(coords) >= 4 and coords[0] == coords[-1]:
            paint(ax, Polygon(coords), BUILDING, "#d1cbc1", linewidth=.3)
    for way in ways:
        tags = way.get("tags", {})
        if "highway" in tags and len(way["nodes"]) > 1:
            width = 2.7 if tags["highway"] not in {"footway", "path", "steps"} else .75
            line(ax, [points[n] for n in way["nodes"]], color="#dfe3e4", lw=width, zorder=1)


def context_map(model, layout, *, imagery):
    fig = plt.figure(figsize=figure_size("full", height_mm=116))
    ax = fig.add_axes((.035, .105, .60, .86))
    key = fig.add_axes((.655, .115, .33, .82))
    setup_map(ax)
    key.set_axis_off()

    if imagery:
        source = read(HERE / "lkf_ortho_source.json")
        west, south, east, north = source["bounds_local_m"]
        extent = (west, east, south, north)
        assert EXTENT == extent and source["output_epsg"] == model["epsg"]
        with Image.open(HERE / "lkf_ortho_source.jpg") as im:
            assert list(im.size) == source["image_pixels"]
            ax.imshow(np.array(im), extent=extent, interpolation="none")
        logo = OffsetImage(np.asarray(Image.open(HERE / "landsd_logo.png")), zoom=.21)
        ax.add_artist(AnnotationBbox(logo, (.035, .035), xycoords="axes fraction",
                                     box_alignment=(0, 0), frameon=True,
                                     bboxprops=dict(facecolor="white", edgecolor="none"),
                                     pad=.18, zorder=20))
        fig.text(.055, .049, "Aerial Photograph from Lands Department · CSDI Portal",
                 fontsize=FONT["note"])
        fig.text(.055, .017, "© Government of the Hong Kong Special Administrative Region",
                 fontsize=FONT["note"])
    else:
        osm_background(ax, model)
        for label, (x, y), angle in CONTEXT_LABELS:
            framed_text(ax, x, y, label, color="#5e6567", rotation=angle, zorder=2)
        fig.text(.055, .031, "Base map © OpenStreetMap contributors (ODbL)", fontsize=FONT["note"])

    markers = {"A": "^", "B": "s", "C": "o"}
    for ident, _, name, callout in PLACES:
        color = ZONE_INK[ident[0]]
        area = layout["queues"][name]["clip"] if ident.startswith("B") else layout["masks"][name]
        point = shape(area).representative_point().coords[0]
        ax.scatter(*point, marker=markers[ident[0]], s=28, color=color,
                   edgecolor="white", linewidth=.65, zorder=6)
        ax.annotate(ident, point, callout, ha="center", va="center", fontsize=FONT["note"],
                    color=color, zorder=7, bbox=dict(fc="white", ec="none", pad=1),
                    arrowprops=dict(arrowstyle="-", color=color, lw=.65))
    for node, (code, _) in PORTALS.items():
        x, y, _ = model["nodes"][node]
        ax.scatter(x, y, marker="D", s=15, fc="white", ec=INK["text"], lw=.75, zorder=8)
        framed_text(ax, x+7, y-8, code, zorder=9)
    scale_north(ax, color="white" if imagery else INK["text"])
    if imagery:
        key.text(0, .99, "Site and model boundary portals", va="top", weight="bold", fontsize=FONT["heading"])
    else:
        key.text(0, .99, "Streets and access points", va="top", weight="bold", fontsize=FONT["heading"])
    y = .885
    for zone, name in (("A", "Core protection"), ("B", "Managed queues"), ("C", "Walking and diversion")):
        key.text(0, y, name, color=ZONE_INK[zone], weight="bold")
        for code, label, _, _ in PLACES:
            if code.startswith(zone):
                y -= .054
                key.text(.02, y, code, color=ZONE_INK[zone])
                key.text(.17, y, label)
        y -= .069
    key.text(0, y, "Model portals", weight="bold")
    for code, label in PORTALS.values():
        y -= .054
        key.text(.02, y, code)
        key.text(.17, y, label)
    save(fig, "aerial_zones" if imagery else "street_map_zones")


def add_arrow(ax, points, fraction, color, length=10):
    points = np.asarray(points)[:, :2]
    distance = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    first = max(0, distance[-1]*fraction-length/2)
    last = min(distance[-1], first+length)
    start, stop = np.column_stack([np.interp([first,last], distance, axis) for axis in points.T])
    ax.annotate("", stop, start, zorder=7,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.15,
                                mutation_scale=9, shrinkA=0, shrinkB=0))


def route_points(model, network, walkable, origin, destination, directions=()):
    _, edges, nodes = network.path(origin, destination, directions)
    lookup = {r["id"]: r for r in model["links"]}
    result = [model["nodes"][origin]]
    for edge, (start, end) in zip(edges, pairwise((origin, *nodes)), strict=True):
        route = lookup[edge]
        via = route.get("via", [])
        result.extend(via if start == route["a"] else reversed(via))
        result.append(model["nodes"][end])
    points = np.asarray(result)[:, :2]
    if not walkable.covers(LineString(points)):
        raise ValueError(f"Planned route leaves the model walking surface: {origin} to {destination}")
    return points


def plot_trip(ax, points, color, *, linestyle="-", both=False, closed_trip=False, arrows=(.36,.69)):
    line(ax, points, color=color, lw=1.15, linestyle=linestyle, zorder=4)
    start, end = points[0], points[-1]
    if both:
        ax.scatter(*end, s=14, fc="white", ec=color, lw=.8, zorder=5)
        add_arrow(ax, points, .31, color)
        add_arrow(ax, points[::-1], .31, color)
    else:
        if not closed_trip:
            ax.scatter(*end, s=14, marker="s", fc=color, ec="white", lw=.45, zorder=5)
        for fraction in arrows:
            add_arrow(ax, points, fraction, color)
    ax.scatter(*start, s=14, fc="white", ec=color, lw=.8, zorder=5)


def render_routes(model, scene, layout, buildings, ground):
    network, audited = validate_network(scene, model, layout)
    # Allow submillimetre footprint seams while keeping buildings excluded.
    walkable = ground.buffer(.0001).difference(buildings)
    fig, panels = plt.subplots(2, 3, figsize=figure_size("full", height_mm=146))
    fig.subplots_adjust(left=.025, right=.975, top=.94, bottom=.11, hspace=.43, wspace=.16)
    for ax in panels.flat:
        model_base(ax, buildings, ground)
    for ax, title, first, last in (
        (panels[0,0], "(a) Queen’s Rd C through trips", "queen_east", "queen_nw"),
        (panels[0,1], "(b) Stanley–Wellington through trips", "stanley_west", "wellington_west"),
    ):
        ax.set_title(title)
        route = route_points(model, network, walkable, first, last)
        reverse = route_points(model, network, walkable, last, first)
        if not np.array_equal(route, reverse[::-1]):
            raise ValueError(f"Two-way routes need separate plotted paths: {first} and {last}")
        plot_trip(ax, route, CORE, both=True)
        for name in (first, last):
            x, y, _ = model["nodes"][name]
            framed_text(ax, x-2, y-13, PORTALS[name][0], zorder=8)

    ax = panels[0,2]
    ax.set_title("(c) N1 access and egress")
    row = next(route for route in scene["routes"] if route["id"] == "N1")
    for aid, color, linestyle in (("u0", CORE, "-"), ("u1", QUEUE, (0,(4,2)))):
        action = next(action for action in scene["actions"] if action["id"] == aid)
        dirs = tuple(sorted(blocked_directions(action).items()))
        access = route_points(model, network, walkable, row["origin"], row["activity"], dirs)
        egress = route_points(model, network, walkable, row["activity"], row["destination"], dirs)
        plot_trip(ax, np.concatenate([access, egress[1:]]), color, linestyle=linestyle,
                  arrows=(.36,.72) if aid=="u0" else (.24,.83))
    x, y, _ = model["nodes"][row["activity"]]
    ax.scatter(x, y, s=19, marker="^", fc="white", ec=INK["text"], lw=.8, zorder=9)
    delta = sum(leg["length_m"] for leg in audited["N1"]["arms"]["u1"]) - sum(
        leg["length_m"] for leg in audited["N1"]["arms"]["u0"])
    ax.text(.04, -.045, f"Loop detour: +{delta:.1f} m", transform=ax.transAxes,
            va="top", fontsize=FONT["note"])
    scale_north(ax)

    with (HERE / "lkf_native_route_samples.csv").open(newline="") as handle:
        native = defaultdict(list)
        for row in csv.DictReader(handle):
            native[row["trial"]].append((int(row["frame"]), float(row["x_m"]), float(row["y_m"])))
    for ax, (title, trial) in zip(panels[1], SMOKE_PANELS, strict=True):
        ax.set_title(title)
        table = np.asarray(native[trial])
        assert len(table)>10 and np.all(np.diff(table[:,0])>0), trial
        assert max(ground.distance(Point(p)) for p in table[:,1:]) < 2, trial
        plot_trip(ax, table[:,1:], BYPASS, arrows=(.36,.72))
    fig.legend(handles=[
        Line2D([], [], color=CORE, label="Planned / free-flow route"),
        Line2D([], [], color=QUEUE, ls="--", label="Planned / one-way loop"),
        Line2D([], [], color=BYPASS, label="Native single-agent trace"),
        Line2D([], [], marker="o", ls="", mfc="white", mec=INK["text"], label="Start"),
        Line2D([], [], marker="s", ls="", color=INK["text"], label="End"),
        Line2D([], [], marker="^", ls="", mfc="white", mec=INK["text"], label="Activity"),
    ], loc="lower center", bbox_to_anchor=(.5,.018), ncol=3)
    save(fig, "routes")


def gate_segment(layout, edge):
    # The native gate acts on the entering goal line at the A-side landing.
    part = next(p for p in layout["base_parts"] + layout["extra_parts"] if p["id"] == "route_" + edge)
    return [p[:2] for p in part["goals"][0]]


def render_measures(model, scene, layout, buildings, ground):
    fig, panels = plt.subplots(2, 3, figsize=figure_size("full", height_mm=146))
    fig.subplots_adjust(left=.03, right=.975, top=.92, bottom=.11, hspace=.49, wspace=.16)
    titles = (
        "(a) $u_0$ Free two-way",
        "(b) $u_1$ One-way loop",
        "(c) $u_2$ Standard waves",
        "(d) $u_3$ Loop + standard waves",
        "(e) $u_4$ Loop + waves + reserve",
        "(f) $u_5$ Loop + stricter waves",
    )
    by_id = {r["id"]: r for r in model["links"]}
    for ax, action, title in zip(panels.flat,scene["actions"],titles,strict=True):
        model_base(ax, buildings, ground)
        ax.set_title(title)
        for name, direction in blocked_directions(action).items():
            row = by_id[name]
            path = [model["nodes"][row["a"]], *row.get("via",[]), model["nodes"][row["b"]]]
            if direction == "b_to_a":
                path.reverse()
            color = CORE if name.startswith(("diag_s", "lkf_")) else BYPASS
            if name.startswith(("wingwah", "woon")):
                color = INK["muted"]
            line(ax, path, color=color, lw=.9, zorder=4)
            add_arrow(ax,path,.53,color,length=min(9, .5*LineString([v[:2] for v in path]).length))
        wave = next((m for m in action["mechanisms"] if m["kind"]=="wave_meter"),None)
        reserve = next((m for m in action["mechanisms"] if m["kind"]=="physical_reserve"),None)
        if reserve:
            for key in ("floor_lkf_reserve","route_lkf_res_in","route_lkf_res_out"):
                paint(ax, shape(layout["masks"][key]), AREA_COLOR["B"], QUEUE,
                      hatch="////", linewidth=.55, zorder=5)
        if wave:
            gates = list(wave["gated_approaches"])
            if reserve:
                gates.append(wave["reserve_approach"])
            for gate in gates:
                points = gate_segment(layout,gate)
                line(ax,points,color=QUEUE,lw=2,solid_capstyle="butt",zorder=8)
            if reserve:
                ax.annotate("96 m² reserve", (58,66), (117,136), fontsize=FONT["note"],
                            ha="center", color=QUEUE, zorder=10,
                            arrowprops=dict(arrowstyle="-",color=QUEUE,lw=.65))
            ax.text(.5,-.03,f"{wave['open_s']} s open / {wave['cycle_s']} s cycle  ·  "
                    f"{wave['aggregate_people_per_cycle']} people/cycle",
                    ha="center", va="top", transform=ax.transAxes, fontsize=FONT["note"])
        elif action["id"]=="u0":
            ax.text(.5,-.03,"All base connections open",ha="center",va="top",
                    transform=ax.transAxes,fontsize=FONT["note"])
    scale_north(panels[0,0])
    fig.legend(handles=[
        Line2D([], [], color=CORE, marker=">", label="Core uphill"),
        Line2D([], [], color=BYPASS, marker=">", label="Wyndham downhill"),
        Line2D([], [], color=INK["muted"], marker=">", label="Alley exit only"),
        Line2D([], [], color=QUEUE, lw=2, label="Metered entry"),
        Patch(facecolor=AREA_COLOR["B"],edgecolor=QUEUE,hatch="////",label="Temporary reserve"),
    ], loc="lower center", bbox_to_anchor=(.5,.015), ncol=3)
    save(fig,"measures")


def render_model_zones(scene, layout, buildings, ground):
    masks = {name: shape(value) for name,value in layout["masks"].items()}
    queues = union_all([shape(value["clip"]) for name,value in layout["queues"].items() if name!="lkf_reserve"])
    reserve = union_all([masks[k] for k in ("floor_lkf_reserve","route_lkf_res_in","route_lkf_res_out")])
    facilities = scene["zones"]["A"]
    a_keys = ["route_"+x for x in facilities["routes"]] + [
        "floor_"+x for k in ("slope_turn_floors","flat_merge_floors") for x in facilities[k]]
    zone_a = union_all([masks[k] for k in a_keys]).difference(queues)
    zone_c = ground.difference(zone_a.union(queues))
    assert abs(ground.area - (zone_a.area+queues.area+zone_c.area)) < .01
    fig, (whole, focus) = plt.subplots(1,2,figsize=figure_size("full",height_mm=106),
                                       gridspec_kw={"width_ratios":[1.05,1]})
    fig.subplots_adjust(left=.035,right=.96,top=.91,bottom=.15,wspace=.18)
    for ax, title, extent in ((whole,"(a) Functional zones",EXTENT),
                               (focus,"(b) Queue controls and receiving corridor",(-29,92,42,116))):
        model_base(ax, buildings, ground, extent)
        ax.set_title(title)
        for area, zone in ((zone_c,"C"),(zone_a,"A"),(queues,"B")):
            paint(ax,area,AREA_COLOR[zone],ZONE_INK[zone],linewidth=.35)
        paint(ax,reserve,AREA_COLOR["B"],QUEUE,hatch="////",linewidth=.5,zorder=5)
        for name, row in layout["queues"].items():
            diagnostic=dict(color=INK["text"],lw=1.1,solid_capstyle="butt",zorder=7)
            if name=="lkf_reserve":
                diagnostic["linestyle"]="--"
            line(ax,row["tail_line"],**diagnostic)
        for key in ("wellington_w","diag_n2","lkf_res_out"):
            line(ax,gate_segment(layout,key),color=QUEUE,lw=1.6,zorder=9)
    for name, point, label_pos in (
        ("West buffer", (5,86), (-10,58)),
        ("North buffer", (51,72), (66,100)),
        ("Reserve ($u_4$)", (53,65), (53,48)),
    ):
        focus.annotate(name,point,label_pos,ha="center",va="center",
                       fontsize=FONT["note"],bbox=dict(fc="white",ec="none",pad=1.35),zorder=11,
                       arrowprops=dict(arrowstyle="-",color=INK["muted"],lw=.55))
    scale_north(whole)
    scale_north(focus,10,north=False)
    fig.legend(handles=[
        *(Patch(facecolor=AREA_COLOR[z],edgecolor=ZONE_INK[z],label=label)
          for z,label in (("A","A  Core protection"),("B","B  Managed queues"),("C","C  Walking network"))),
        Line2D([],[],color=INK["text"],label="Spillback line"),
        Line2D([],[],color=QUEUE,lw=1.6,label="Metered entry"),
        Patch(facecolor=AREA_COLOR["B"],edgecolor=QUEUE,hatch="////",label="Reserve ($u_4$ only)"),
    ],loc="lower center",bbox_to_anchor=(.5,.017),ncol=3)
    save(fig,"model_zones")


def main():
    apply_style()
    model = read(ROOT / "models/lkf/geometry_walkable_v3.json")
    scene = read(SCENES / "lkf_mode_b_v3.json")
    layout = compile_layout(model, read(SCENES/"lkf_gate2_layout_v3.json"))
    flow_lines(scene,layout)
    ground = union_all([shape(mask) for key,mask in layout["masks"].items() if "lkf_res" not in key])
    buildings = union_all([Polygon(row["polygon"]) for row in model["buildings"]])
    context_map(model,layout,imagery=False)
    render_measures(model,scene,layout,buildings,ground)
    render_model_zones(scene,layout,buildings,ground)
    render_routes(model,scene,layout,buildings,ground)
    context_map(model,layout,imagery=True)


if __name__ == "__main__":
    main()
