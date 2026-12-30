"""Four-city spatial comparison for section 5.1.1, using only public scene geometry.

Each row links the architectural view, the metric walkable surface and an
unscaled diagram of a particular movement restriction. No outcome data.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import shapely as sh
from matplotlib.collections import PolyCollection
from matplotlib.patches import Polygon, Rectangle, PathPatch
from matplotlib.path import Path as MplPath
from shapely import affinity

from crowd_control_agent.evaluation.paper_b_reporting import (
    load_contract,
    scene_spec,
    validate_freeze_alignment,
)
from crowd_control_agent.simulation.waterfront.geometry import compile_network

ROOT = Path(__file__).resolve().parents[3]
FIG = ROOT / "Writing/figures"
ASSETS = FIG / "2026-12-23_scenes_and_appendix1/assets"
sys.path.insert(0, str(FIG))
from experiment_style import (  # noqa: E402
    BASEMAP,
    JOURNAL_3D_OVERLAY,
    JOURNAL_FILL,
    JOURNAL_STROKE,
    apply_style,
    figure_size,
    save_figure_bundle,
)

NAVY = JOURNAL_STROKE["blue"]
GREEN = JOURNAL_STROKE["sage"]
OBLIQUE_MAIN = JOURNAL_3D_OVERLAY["blue"]
OBLIQUE_ALT = JOURNAL_3D_OVERLAY["sage"]
GOLD = JOURNAL_STROKE["ochre"]
RED = JOURNAL_STROKE["terracotta"]
DARK, GREY = JOURNAL_STROKE["charcoal"], "#8d969e"
SAT_LINE = JOURNAL_3D_OVERLAY["ochre"]
WALK_FILL, WALK_EDGE = BASEMAP["walk_plan"], BASEMAP["walk_plan_edge"]
BLIND_FILL, BLIND_EDGE = BASEMAP["blind_fill"], BASEMAP["blind_edge"]
VIS_FILL, VIS_EDGE = BASEMAP["visible_fill"], BASEMAP["visible_edge"]
OBS_FILL, OBS_EDGE = BASEMAP["building_obstacle"], BASEMAP["building_obstacle_edge"]
CITIES = ("fzm", "itw", "lkf", "bund")
NAMES = (
    "Fuzimiao, Nanjing",
    "Itaewon, Seoul",
    "Lan Kwai Fong, Hong Kong",
    "The Bund, Shanghai",
)
DESIGN = (
    "Twin-bridge loop",
    "Steep alley and parallel bypasses",
    "Hillside circulation loop",
    "Two-level waterfront",
)
WIDTH, HEIGHT = 183 * 72 / 25.4, 215 * 72 / 25.4
COLS = [(3, 151), (163, 201), (374, WIDTH - 377)]
H = 103
# (clockwise plan bearing in degrees, centre in rotated coordinates, view width in m, scale bar)
VIEWS = [
    (36, -45, -8, 607, 100),
    (0, 22, 13, 246, 50),
    (35, 43, 9, 391, 50),
    (90, -174, -20, 604, 100),
]


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def axes(fig, x, top, w, h):
    height = fig.get_figheight() * 72
    a = fig.add_axes([x / WIDTH, 1 - (top + h) / height, w / WIDTH, h / height])
    a.set(xlim=(0, w), ylim=(0, h))
    a.set_axis_off()
    return a


def label(ax, x, y, s, **kwargs):
    kw = dict(
        ha="center", va="center", fontsize=7, color="black", zorder=30, linespacing=1.06
    )
    kw.update(kwargs)
    return ax.text(x, y, s, **kw)


def line(a, points, color=DARK, lw=0.55, z=4, **kw):
    return a.plot(
        *np.array(points).T,
        color=color,
        lw=lw,
        solid_capstyle="round",
        solid_joinstyle="round",
        zorder=z,
        **kw,
    )[0]


def arrow(a, p, q, col, u=0.5, scale=1):
    """Draw a clean, single-layer directional arrowhead with zero white border."""
    x, y = np.asarray(p), np.asarray(q)
    d = (y - x) / np.linalg.norm(y - x) * scale
    n = np.array([-d[1], d[0]])
    c = (1 - u) * x + u * y
    a.add_patch(
        Polygon(
            [c + 3.4 * d, c - 2.4 * d + 2.15 * n, c - 1.55 * d, c - 2.4 * d - 2.15 * n],
            fc=col,
            ec="none",
            lw=0.0,
            zorder=12,
        )
    )


def rings(a, geom, trans, face, edge, width, z, **kw):
    for p in sh.get_parts(geom):
        if not isinstance(p, sh.Polygon) or p.is_empty:
            continue
        p = sh.orient_polygons(p)
        path = MplPath.make_compound_path(
            *[
                MplPath(trans(np.array(r.coords)), closed=True)
                for r in [p.exterior, *p.interiors]
            ]
        )
        a.add_patch(
            PathPatch(
                path, fc=face, ec=edge, lw=width, joinstyle="round", zorder=z, **kw
            )
        )


def projected_faces(pieces):
    polys = []
    for piece in pieces:
        v = np.array(piece["vertices"])
        for f in piece["faces"]:
            p = sh.Polygon(v[f, :2]).buffer(0)
            if p.area > 0.001:
                polys.append(p)
    return sh.union_all(polys).buffer(0.012).buffer(-0.012).simplify(0.05)


def city_geometry(i):
    k = CITIES[i]
    geom = read(
        ROOT
        / "models"
        / ("fuzimiao", "itaewon", "lkf")[i]
        / "geometry_walkable_v3.json"
    )
    nodes = geom["nodes"]
    pieces = read(ASSETS / (k + "_compiled_mesh.json"))["pieces"]
    if i == 1:
        extra = read(ASSETS / "itw_control_layout.json")["extra_pieces"]
        pieces.extend(
            p["geometry"]
            for p in extra
            if p["id"] in ("floor_STATION_QUEUE_SOURCE", "route_station_exit_1_release")
        )
    walk = projected_faces(pieces)
    paths, sensors = [], []
    links = {frozenset([r["a"], r["b"]]) for r in geom["links"]}

    def path(names, color=NAVY):
        chain = names.split()
        assert all(frozenset(pair) in links for pair in zip(chain, chain[1:])), chain
        paths.append((np.array([nodes[n] for n in chain]), color))

    def sensor(first, second):
        sensors.append((np.array(nodes[first][:2]) + nodes[second][:2]) * 0.5)

    if i == 0:
        path(
            "west_outer west_gate wende_n_junction gongyuan_turn gongyuan_w_junction gongyuan_mid gongyuan_kink wenyuan_n_junction"
        )
        path(
            "wende_n_junction wende_n_abutment wende_top wende_s_abutment wende_s_junction dashiba_mid dashiba_e_junction wenyuan_s_approach wenyuan_s_abutment wenyuan_top wenyuan_n_abutment wenyuan_n_junction"
        )
        path(
            "wenyuan_n_junction east_gate east_junction pingjiang_n_abutment pingjiang_s_abutment south_east_junction dashiba_e_junction",
            GREEN,
        )
        blind = sh.Polygon(geom["public_surfaces"][0]["polygon"])
        sensor("west_outer", "west_gate")
        sensor("east_junction", "east_perimeter_bend")
        sensor("north_gate", "north_outer")
        sensor("wende_n_abutment", "wende_top")
    elif i == 1:
        path("N_CORE ALLEY_NORTH ALLEY_SOUTH S_CORE S_STATION")
        path("S_CORE S_WEST_ALLEY N_WEST_ALLEY N_WEST_HOLD N_CORE", GREEN)
        path("S_STATION S_EAST_ALLEY N_EAST_ALLEY N_CORE", GREEN)
        blind = walk.intersection(sh.box(-100, 37, 150, 65))
        sensor("S_CORE", "ALLEY_SOUTH")
        sensor("S_CORE", "S_STATION")
    else:
        path(
            "queen_east queen_wyndham queen_diag stanley_diag wellington_diag diag_woon diag_lkf_lower lkf_turn diag_lkf_upper diag_wyndham"
        )
        path("wellington_west wellington_diag")
        path(
            "diag_wyndham wyndham_low_turn wellington_wyndham wyndham_onlan queen_wyndham",
            GREEN,
        )
        blind = walk.intersection(
            sh.Polygon([(-38, -42), (16, -8), (15, 20), (-15, 28), (-58, -10)])
        )
        sensors = [
            nodes[n][:2] for n in ("queen_east", "queen_wyndham", "wellington_west")
        ]
    return geom, walk, blind, np.array(sensors), paths


def bund_layers(platform, version):
    from crowd_control_agent.evaluation.waterfront.measures import UPPER_FK_ZONES
    from crowd_control_agent.experiments.track_a import bund
    from crowd_control_agent.simulation.waterfront import rules

    if version == "r4_v3":
        from crowd_control_agent.experiments.waterfront.real_v3 import UPPER_BAYS
        from crowd_control_agent.simulation.waterfront import rules_v3

        bays = UPPER_BAYS
        action, admit = "u2", rules_v3.admission
    else:
        bays = {key: (lo, hi, False) for key, lo, hi in UPPER_FK_ZONES}
        action, admit = "u1", rules.admission
    zones = {}
    visible = set()
    for key, (lo, hi, seen) in bays.items():
        if seen:
            visible.add(key)
        poly = platform.intersection(sh.box(-1000, lo, 1000, hi))
        zones[key] = affinity.scale(poly, 1, -1, origin=(0, 0))
    windows = []
    for axis, pos, center, width, depth, _ in bund._WINDOWS:
        x, z, dx, dz = (
            (pos, center, depth, width) if axis == 0 else (center, pos, width, depth)
        )
        windows.append(sh.box(x - dx, -z - dz, x + dx, -z + dz))
    directions = {}
    for n in range(4, 10):
        up, down = [admit(action, str(n), side, 0) for side in (0, 1)]
        assert up or down
        directions[n] = int(up) - int(down)
    return dict(
        zones=zones,
        visible=visible,
        windows=windows,
        directions=directions,
        action=action,
    )


def bund_footprints():
    """Local metric footprints supplied with the scene, independent of the run mesh."""
    from shapely.geometry import shape

    data = read(
        FIG
        / "2026-12-27_four_scene_networks_bund_plan2/assets/bund_zhongshan_footprints.json"
    )
    blocks = {item["id"]: shape(item["geometry"]) for item in data["buildings"]}
    corner = sh.union_all([blocks[n] for n in ("31000001238858", "31000001294496")])
    return sh.union_all(list(blocks.values())), corner


def waterfront(version=None):
    if version not in (None, "v4_protocol", "r4_v3"):
        raise ValueError(version)
    net, polys = compile_network(
        *[
            read(ROOT / "config/geometry" / (name + ".json"))
            for name in ("bund_behavior_layout", "bund_v2041_surfaces")
        ],
        revision=4,
    )

    # Z in MassMotion points south. The drawing and the Blender camera use north-positive y.
    def world(p):
        return np.asarray(p)[:, [0, 2, 1]] * [1, -1, 1]

    def connector(name):
        return world(net["edges"][name]["centers"])

    floors = [
        polys[n]
        for n in (
            "NJ_Ground",
            "LowerPromenade",
            "MainPlatform",
            "Landing09",
            "RiverRoad",
            "BC_Ramp07Mid1",
            "BC_Ramp07Mid2",
        )
    ]
    layers = bund_layers(polys["MainPlatform"], version) if version else {}
    if version == "r4_v3":
        floors.append(polys["PromenadeSouth"])
    paths = []
    for n in (4, 5, 6, 8, 9):
        controlled = layers["directions"][n] if version else n == 5
        paths.append((connector(f"Stair{n:02d}"), NAVY if controlled else GREEN))
    ramp = np.vstack([connector(f"BC_Ramp07_{j}") for j in range(1, 4)])
    paths.append((ramp, NAVY))
    cross = [connector("BC_CrossNanjing" + name) for name in ("North", "South")]
    for p in cross:
        paths.append((p, NAVY))
    paths.append((connector("BC_ChenYiWestStair"), NAVY))
    for r in net["connections"]:
        if r["name"].startswith(
            ("Stair0", "BC_Ramp07", "JN_", "BC_CrossNanjing", "BC_ChenYi")
        ):
            floors.append(sh.MultiPoint(np.array(r["vertices"])[:, [0, 2]]).convex_hull)
    crop = sh.box(-180, -120, 190, 473)
    walk = affinity.scale(sh.union_all(floors).intersection(crop), 1, -1, origin=(0, 0))
    if version:
        blind = sh.union_all(
            [p for k, p in layers["zones"].items() if k not in layers["visible"]]
        )
        sensors = [p.centroid.coords[0] for p in layers["windows"]]
        ground = sh.union_all([p for p in floors if p is not polys["MainPlatform"]])
        layers["ground"] = affinity.scale(ground, 1, -1, origin=(0, 0))
        if version == "r4_v3":
            blocks, corner = bund_footprints()
            layers.update(blocks=blocks, corner=corner)
            layers["ground"] = layers["ground"].difference(blocks)
            walk = walk.difference(blocks)
            assert walk.intersection(blocks).area < 1e-5
        return layers, walk, blind, np.array(sensors), paths
    blind = affinity.scale(
        polys["MainPlatform"].intersection(sh.box(0, -80, 180, 450)),
        1,
        -1,
        origin=(0, 0),
    )
    sensors = [p.mean(axis=0)[:2] for p in cross] + [
        [31, 0],
        connector("Stair05")[0, :2],
    ]
    return {}, walk, blind, np.array(sensors), paths


def deck_overlay(ax, g, transform):
    if g.get("visible"):
        for k in sorted(g["visible"]):
            rings(ax, g["zones"][k], transform, VIS_FILL, VIS_EDGE, 0.55, 4)
        return
    zones = list(g.get("zones", {}).values())
    for p, q in zip(zones, zones[1:]):
        for part in sh.get_parts(p.intersection(q)):
            if part.length > 0:
                line(ax, transform(np.asarray(part.coords)), RED, 0.48, 5.5)


def oblique(ax, i, data, *, full_frame=False):
    k = CITIES[i]
    cam = read(ASSETS / (k + "_oblique_cam.json"))
    matrix = np.array([cam["proj_row_x"], cam["proj_row_y"]])
    rgb = plt.imread(ASSETS / cam["image"])
    w, h = cam["width_px"], cam["height_px"]
    assert rgb.shape[:2] == (h, w)
    x0, x1, cy = [(32, 1728, 694), (0, 1800, 668), (8, 1792, 682), (0, 1800, 695)][i]
    if full_frame:
        cy = h / 2
    frame_h = COLS[0][1] * 0.75 if full_frame else H
    bottom = (H - frame_h) / 2
    m = COLS[0][1] / (x1 - x0)

    def project(xyz):
        p = xyz @ matrix[:, :3].T + matrix[:, 3]
        return (p - [x0, cy]) * [m, -m] + [0, H / 2]

    ax.imshow(
        rgb,
        extent=(-x0 * m, (w - x0) * m, H / 2 + (cy - h) * m, H / 2 + cy * m),
        origin="upper",
        aspect="auto",
        interpolation="antialiased",
    )
    ax.set(xlim=(0, COLS[0][1]), ylim=(bottom, bottom + frame_h))
    # Retain the visible deck footprint. The other site overlays use corridor axes.
    if i == 3:

        def deck(points):
            return project(np.column_stack((points, np.full(len(points), 3.108))))

        deck_overlay(ax, data[0], deck)
        rings(
            ax,
            data[2],
            deck,
            BLIND_FILL,
            BLIND_EDGE,
            0.60,
            3,
            alpha=0.72,
            linestyle=(0, (2.2, 1.2)),
        )
    for idx, (pts, col) in enumerate(data[-1]):
        xy = project(pts)
        ocol = OBLIQUE_MAIN if col == NAVY else OBLIQUE_ALT
        line(ax, xy, ocol, 1.55, 6)
        if (i, idx) == (0, 1):
            arrow(ax, xy[0], xy[4], ocol, 0.54, scale=1.08)
            arrow(ax, xy[7], xy[-1], ocol, 0.55, scale=1.08)
        elif (i, idx) == (1, 0):
            arrow(ax, xy[1], xy[2], ocol, 0.5, scale=1.08)
        elif (i, idx) == (2, 0):
            arrow(ax, xy[4], xy[5], ocol, 0.5, scale=1.08)
        elif (i, idx) == (2, 2):
            arrow(ax, xy[1], xy[2], ocol, 0.56, scale=1.08)
        elif (
            i == 3
            and "zones" in data[0]
            and not data[0].get("visible")
            and idx in (1, 5)
        ):
            middle = xy.mean(axis=0)
            x, y = middle
            line(ax, [middle, (x, y - 9)], "black", 0.45, 9)
            label(
                ax,
                x,
                y - 13,
                "Stair 5" if idx == 1 else "Ramp 7",
            )
            if idx == 5:
                arrow(ax, xy[0], xy[-1], ocol, 0.56, scale=1.08)
        elif (i, idx) == (3, 5):
            arrow(ax, xy[0], xy[-1], ocol, 0.56, scale=1.08)
    ax.add_patch(
        Rectangle(
            (0, bottom),
            COLS[0][1],
            frame_h,
            fc="none",
            ec="black",
            lw=0.50,
            clip_on=False,
            zorder=25,
        )
    )


def plan(ax, i, data):
    g, walk, blind, sensors, paths = data
    ang, cx, cy, span, bar = VIEWS[i]
    a = np.radians(ang)
    m = COLS[1][1] / span
    rot = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])

    def xy(p):
        return (np.asarray(p)[..., :2] @ rot - [cx, cy]) * m + [COLS[1][1] / 2, H / 2]

    for p in g.get("water", []):
        rings(
            ax,
            sh.Polygon(p["polygon"]),
            xy,
            BASEMAP["water"],
            BASEMAP["water_edge"],
            0.3,
            1,
        )
    if g.get("buildings"):
        ax.add_collection(
            PolyCollection(
                [xy(p["polygon"]) for p in g["buildings"]],
                fc=BASEMAP["building"],
                ec=BASEMAP["building_edge"],
                lw=0.23,
                zorder=2,
            )
        )
    rings(ax, walk, xy, WALK_FILL, WALK_EDGE, 0.42, 3)
    if "blocks" in g:
        rings(ax, g["blocks"], xy, "#ece9e3", "#a2a6a2", 0.30, 3.1)
        rings(ax, g["corner"], xy, OBS_FILL, OBS_EDGE, 0.48, 3.2, hatch="////")
    deck_overlay(ax, g, xy)
    rings(ax, blind, xy, BLIND_FILL, BLIND_EDGE, 0.68, 5, linestyle=(0, (2.2, 1.2)))
    if i == 3:
        for pts, col in paths:
            line(ax, xy(pts), col, 1.00, 6)
    for x, y in xy(sensors):
        if 0 < x < 201 and 0 < y < H:
            ax.scatter(
                x,
                y,
                marker="D",
                s=13 if i != 3 else 4.2,
                fc=GOLD,
                ec="#1a1a1a",
                lw=0.45,
                zorder=15,
            )
    # North and distance are drawn in the rotated plane, at the map scale.
    nx, ny = (76, 93) if "zones" in g else (11, 86)
    d = rot[1]
    q = np.array([nx, ny])
    line(ax, [q - 5 * d, q + 5 * d], "black", 0.75, 14)
    arrow(ax, q - 5 * d, q + 5 * d, "black", 0.84, 0.95)
    label(ax, *(q + 11 * d), "N")
    bx = (166 if i == 0 else 194) - bar * m
    by = 88 if i == 0 else 7
    if "zones" in g:
        bx, by = 65, 74
    line(ax, [(bx, by), (bx + bar * m, by)], "black", 1, 15)
    for x in (bx, bx + bar * m):
        line(ax, [(x, by), (x, by + 2.5)], "black", 0.6, 15)
    label(ax, bx + bar * m / 2, by + 7, f"{bar} m")
    return xy


def bund_detail(ax, xy, g):
    # Show the four ground-level windows without superimposing the elevated deck.
    box = sh.box(-15, -34, 56, 15)

    def zoom(p):
        scale = 2 * COLS[1][1] / VIEWS[3][3]
        return np.asarray(p) @ np.array([[0, -scale], [scale, 0]]) + [39, 90]

    rings(ax, g["ground"].intersection(box), zoom, WALK_FILL, WALK_EDGE, 0.42, 11)
    rings(ax, box, zoom, "none", DARK, 0.48, 13)
    rings(ax, box, xy, "none", DARK, 0.55, 17)
    leader = [zoom([[-15, 15]])[0], (111, 100), xy((-15, -34))]
    if "blocks" in g:
        leader = [zoom([[56, 15]])[0], (70, 55), xy((-15, -34))]
    line(
        ax,
        leader,
        DARK,
        0.45,
        9,
        ls=(0, (2, 2)),
    )
    for idx, (p, (x, y)) in enumerate(
        zip(g["windows"], [(55, 92), (10, 92), (55, 69), (10, 60)])
    ):
        rings(ax, p, zoom, VIS_FILL, VIS_EDGE, 0.42, 14)
        dest = zoom(p.centroid.coords[0])
        line(ax, [(x + (-5 if x > 40 else 5), y), dest], DARK, 0.42, 15)
        ax.scatter(*dest, marker="D", s=12, fc=GOLD, ec="#1a1a1a", lw=0.45, zorder=16)
        label(ax, x, y, f"C{idx + 1}")
    for key, p in g["zones"].items():
        dest = xy(p.representative_point().coords[0])
        x, y = dest[0], min(12, dest[1] - 9)
        if key == "K":
            x, y = 19, 5
        line(ax, [(x, y + 4), dest], DARK, 0.45, 8)
        ax.scatter(*dest, s=3.4, fc="#1a1a1a", ec="none", lw=0.0, zorder=9)
        label(ax, x, y, key)


def annotate_plan(ax, i, xy, g):
    def mark(obj, x, y, title, anchor="center"):
        dest = xy(g["nodes"][obj] if isinstance(obj, str) else obj)
        edge = 5 if dest[1] > y else -5
        line(ax, [(x, y + edge), dest], DARK, 0.42, 8)
        ax.scatter(*dest, s=3.2, fc="#1a1a1a", ec="none", lw=0.0, zorder=9)
        label(ax, x, y, title, ha=anchor)

    if i == 0:
        mark("square_inner", 54, 83, "Dacheng Plaza")
        mark("wende_s_abutment", 25, 33, "Wende")
        mark("wenyuan_top", 116, 34, "Wenyuan")
        mark("pingjiang_s_abutment", 165, 33, "Pingjiang")
        label(ax, 89, 44, "Qinhuai R.")
        label(ax, 71, 96, "To north gate")
    elif i == 1:
        mark("N_CORE", 92, 94, "World Food St.")
        mark((-1.35, 20), 107, 62, "Main alley")
        mark((25, -24), 124, 9, "Exit 1")
        label(ax, 48, 15, "Itaewon Rd.")
    elif i == 2:
        mark("lkf_turn", 23, 32, "LKF bend")
        mark("diag_woon", 48, 82, "D’Aguilar St.")
        mark("wyndham_low_turn", 37, 8, "Wyndham St.")
        mark("queen_diag", 180, 71, "Queen’s Rd.")
    elif "zones" in g:
        bund_detail(ax, xy, g)
        if "blocks" in g:
            mark((50, -162), 95, 65, "Ramp 7")
        else:
            mark((32, 0), 94, 64, "Chen Yi Sq.")
        mark((105, -393), 16, 45, "Jinniu")
    else:
        mark((50, -162), 81, 67, "Ramp 7")
        mark((105, -393), 32, 56, "Jinniu Sq.")
        mark((46, -39), 108, 23, "Stair 5")
        mark((32, 0), 164, 24, "Chen Yi Sq.")
        mark((0, -6), 91, 85, "Crossings")
        label(ax, 70, 13, "Upper deck")


def graph(a, i, g):
    """Hand-laid junctions, compressed parallel links and split deck elevations."""

    def draw(points, c=NAVY, arrows=(), lw=1.35):
        line(a, points, c, lw, 6)
        for j in arrows:
            arrow(a, points[j], points[j + 1], c, scale=1.08)

    def dots(points):
        a.scatter(*np.asarray(points).T, s=11.5, fc="white", ec=DARK, lw=0.72, zorder=14)

    def txt(x, y, s):
        label(a, x, y, s)

    if i == 0:
        top, bot = 73, 29
        a.add_patch(Rectangle((3, 44), 133, 14, fc=BASEMAP["water"], ec="none"))
        draw([(3, top), (131, top)], DARK, lw=0.8)
        draw([(3, bot), (131, bot)], DARK, lw=0.8)
        draw([(23, top), (23, bot)], arrows=[0])
        draw([(69, bot), (69, top)], arrows=[0])
        draw([(115, top), (115, bot)], GREEN)
        dots([(x, y) for x in (23, 69, 115) for y in (top, bot)])
        for x, name, s in [
            (23, "Wende", "6.2 m"),
            (69, "Wenyuan", "5.6 m"),
            (115, "Pingjiang", "5.5 m"),
        ]:
            txt(x, 85, name)
            txt(x, 17, s)
    elif i == 1:
        # Three parallel accesses between the low street and the high street.
        hi, lo = 76, 27
        for y in (hi, lo):
            a.add_patch(
                Polygon(
                    [(5, y - 4), (131, y - 4), (139, y + 4), (13, y + 4)],
                    fc="#e5ebef",
                    ec="#c7d2da",
                    lw=0.4,
                )
            )
            draw([(9, y), (135, y)], DARK, lw=0.8)
        for x in [19, 66, 113]:
            c = NAVY if x == 66 else GREEN
            draw([(x + 9, hi), (x, lo)], c, [0] if x == 66 else [])
            dots([(x + 9, hi), (x, lo)])
        for x, s, d in [
            (19, "West", "+69.5 m"),
            (66, "Main", "3.2 m wide"),
            (113, "East", "+143.9 m"),
        ]:
            txt(x + 9, 89, s)
            txt(x, 14, d)
        txt(87, 51, "9.0°")
    elif i == 2:
        points = [
            (119, 70),
            (77, 70),
            (48, 70),
            (48, 48),
            (24, 48),
            (24, 30),
            (77, 30),
            (119, 30),
        ]
        draw([(119, 10), (119, 90)], DARK, lw=0.85)
        draw([(77, 90), (77, 30)], DARK, lw=0.85)
        draw(points[:6], arrows=[1, 3])
        draw(points[5:], GREEN, arrows=[0, 1])
        dots(points)
        txt(39, 83, "D’Aguilar St.")
        txt(60, 16, "Wyndham St.")
        txt(62, 49, "Uphill")
        txt(98, 50, "Return")
    else:
        xs = [11, 33, 55, 77, 99, 121]
        # North to the right as on the adjacent plan. Offset the two deck axes.
        for h, c in [
            (70, "#eceff2" if g.get("visible") else BLIND_FILL),
            (28, WALK_FILL),
        ]:
            a.add_patch(
                Polygon(
                    [(2, h - 5), (130, h - 5), (139, h + 5), (11, h + 5)],
                    fc=c,
                    ec="none",
                )
            )
        draw([(4, 28), (137, 28)], DARK, lw=0.9)
        draw([(4, 70), (137, 70)], DARK, lw=0.9)
        for n, x in zip(range(9, 3, -1), xs):
            ends = [(x, 28), (x + 7, 70)]
            direction = g.get("directions", {5: -1, 7: 1}).get(n, 0)
            if direction < 0:
                ends.reverse()
            draw(ends, NAVY if direction else GREEN, [0] if direction else [])
            dots(ends)
            txt(x + 7, 80, str(n))
        txt(71, 94, "Upper deck  (3.11 m)")
        txt(68, 14, "Promenade  (0.13 m)")


def imagery(ax, i, data):
    """Show georeferenced imagery, turning the river bank north-right to match its plan."""
    meta = read(ASSETS / (CITIES[i] + "_satellite_meta.json"))
    pixels = plt.imread(ASSETS / meta["image"])
    xmin, ymin, xmax, ymax = meta["bounds_local_m"]
    if i == 3:
        pixels = np.rot90(pixels, -1)
        xmin, ymin, xmax, ymax = ymin, -xmax, ymax, -xmin
    width, height = ax.get_xlim()[1], ax.get_ylim()[1]
    # Use a uniform metric scale in both axes, with a small crop at the edges.
    scale = max(width / (xmax - xmin), height / (ymax - ymin))
    cx, cy = [(3, -22), (20, 12), (48, 15), (-180, -15)][i]
    cx = np.clip(cx, xmin + width / 2 / scale, xmax - width / 2 / scale)
    cy = np.clip(cy, ymin + height / 2 / scale, ymax - height / 2 / scale)

    def project(p):
        return (np.asarray(p) - [cx, cy]) * scale + [width / 2, height / 2]

    ext = project([[xmin, ymin], [xmax, ymax]])
    ax.imshow(pixels, extent=ext.T.ravel(), aspect="auto", interpolation="antialiased")
    ax.set(xlim=(0, width), ylim=(0, height))
    if i == 3:

        def rotate(p):
            return project(p[:, [1, 0]] * [1, -1])

        rings(ax, data[0]["corner"], rotate, "none", "#1a1a1a", 1.25, 3, alpha=0.55)
        rings(ax, data[0]["corner"], rotate, "none", "white", 0.72, 4)
        deck = sh.union_all(list(data[0]["zones"].values()))
        rings(ax, deck, rotate, "none", "#1a1a1a", 1.25, 3, alpha=0.55)
        rings(ax, deck, rotate, "none", SAT_LINE, 0.80, 4)
    else:
        for points, _ in data[-1]:
            line(ax, project(points[:, :2]), "#1a1a1a", 1.35, 3, alpha=0.50)
            line(ax, project(points[:, :2]), SAT_LINE, 0.85, 4)
    d = np.array([1, 0] if i == 3 else [0, 1])
    q = np.array([9, height - 8] if i == 3 else [7, height - 14])
    ax.add_patch(
        Rectangle(
            (1.4, height - (14 if i == 3 else 22)),
            22 if i == 3 else 11,
            12.6 if i == 3 else 20.6,
            fc="white",
            ec="none",
            alpha=0.88,
            zorder=9,
        )
    )
    line(ax, [q - 5 * d, q + 4 * d], "black", 0.7, 10)
    arrow(ax, q - 5 * d, q + 4 * d, "black", 0.80, 0.83)
    label(ax, *(q + 9 * d), "N")
    ax.add_patch(
        Rectangle(
            (0, 0),
            width,
            height,
            fc="none",
            ec="black",
            lw=0.50,
            clip_on=False,
            zorder=20,
        )
    )


def pilot_key(a):
    for x, col, s in [(1, NAVY, "Main"), (45, GREEN, "Alternative")]:
        line(a, [(x, 8), (x + 11, 8)], col, 1.35)
        label(a, x + 15, 8, s, ha="left")
    for x, fc, ec, s in [
        (108, WALK_FILL, WALK_EDGE, "Walkable area"),
        (178, OBS_FILL, OBS_EDGE, "Building obstacle"),
        (259, VIS_FILL, VIS_EDGE, "Visible zone"),
        (326, BLIND_FILL, BLIND_EDGE, "Blind zone"),
    ]:
        a.add_patch(
            Rectangle(
                (x, 4.5),
                11,
                7,
                fc=fc,
                ec=ec,
                lw=0.55,
                ls=(0, (2.2, 1.2)) if ec == BLIND_EDGE else "-",
                hatch="////" if x == 178 else None,
            )
        )
        label(a, x + 15, 8, s, ha="left")
    a.scatter(388, 8, marker="D", s=13, fc=GOLD, ec="#1a1a1a", lw=0.45)
    label(a, 395, 8, "Observation", ha="left")
    line(a, [(447, 8), (461, 8)], NAVY, 1.35)
    arrow(a, (447, 8), (461, 8), NAVY)
    label(a, 465, 8, "One-way flow", ha="left")


def key(a):
    for x, col, s in [(5, NAVY, "Main link"), (75, GREEN, "Alternative link")]:
        line(a, [(x, 8), (x + 14, 8)], col, 1.35)
        label(a, x + 19, 8, s, ha="left")
    a.add_patch(Rectangle((162, 4.5), 13, 7, fc=WALK_FILL, ec=WALK_EDGE, lw=0.45))
    label(a, 180, 8, "Walkable area", ha="left")
    a.add_patch(
        Rectangle(
            (250, 4.5),
            13,
            7,
            fc=BLIND_FILL,
            ec=BLIND_EDGE,
            lw=0.68,
            ls=(0, (2.2, 1.2)),
        )
    )
    label(a, 268, 8, "Blind zone", ha="left")
    a.scatter(331, 8, marker="D", s=13, fc=GOLD, ec="#1a1a1a", lw=0.45)
    label(a, 339, 8, "Observation site", ha="left")
    line(a, [(414, 8), (430, 8)], NAVY, 1.35)
    arrow(a, (414, 8), (430, 8), NAVY)
    label(a, 435, 8, "One-way flow", ha="left")


def timeline(fig, specs, top):
    a = axes(fig, 3, top, WIDTH - 6, 74)
    label(a, 0, 68, "e", fontsize=8.5, fontweight="bold", ha="left")
    label(a, 12, 68, "Simulation time (s)", ha="left")
    colors = [
        JOURNAL_FILL["blue_light"],
        JOURNAL_FILL["sand"],
        JOURNAL_FILL["slate_light"],
    ]
    for x, t, c in zip([175, 280, 378], ["Observation", "Control", "Recovery"], colors):
        a.add_patch(Rectangle((x, 65), 13, 6, fc=c, ec="none"))
        label(a, x + 18, 68, t, ha="left")
    line(a, [(454, 64), (454, 72)], RED, 1.15)
    label(a, 460, 68, "Decision", ha="left")
    for j, sp in enumerate(specs):
        y = 51 - j * 12.5
        name = ("Fuzimiao", "Itaewon", "Lan Kwai Fong", "The Bund")[j]
        label(a, 0, y, f"{name} ({sp['sample_period_s']} s)", ha="left")
        durations = [
            sp["issue_s"],
            sp["control_duration_s"],
            sp["eval_after_issue_s"] - sp["control_duration_s"],
        ]
        scale = 0.137
        x = 95
        for z, (d, c) in enumerate(zip(durations, colors)):
            dx = scale * d
            a.add_patch(Rectangle((x, y - 4.4), dx, 8.8, fc=c, ec="white", lw=0.4))
            label(a, x + dx / 2, y, f"{d:,}", fontsize=6.4)
            x += dx
            if z == 0:
                line(a, [(x, y - 5.2), (x, y + 5.2)], RED, 1.1)
        label(a, x + 5, y, f"{sum(durations):,}", ha="left", fontsize=6.4)


def draw(output, preview=None, *, bund_version=None, bund_only=False, satellite=False):
    validate_freeze_alignment(ROOT)
    contract = load_contract(ROOT)
    specs = [scene_spec(k, contract) for k in CITIES]
    pilot = bund_version == "r4_v3"
    if satellite and not pilot:
        raise ValueError("Select the intermittent observation scenario for this layout")
    if pilot:
        probe = read(ROOT / "config/experiments/presets/bund_r4_real_v3_l1c.json")
        assert not probe["formal_benchmark_allowed"]
        assert probe["issue_s"] == specs[-1]["issue_s"]
        assert probe["controls_s"] == specs[-1]["control_duration_s"]
        assert (
            probe["controls_s"] + probe["follow_up_s"]
            == specs[-1]["eval_after_issue_s"]
        )
        specs[-1] = {**specs[-1], "role": "pilot", "actions": probe["actions"]}
    if bund_version == "v4_protocol":
        source = read(
            ROOT / "config/experiments/protocols/paper_b_v4_bund_addendum.json"
        )
        assert source["scene_id"] == specs[-1]["scene_id"]
    apply_style()
    mpl.rcParams.update(
        {
            "font.size": 6.8,
            "axes.linewidth": 0.50,
            "svg.hashsalt": "paper-b-networks",
        }
    )
    if bund_only and not bund_version:
        raise ValueError("Select a version for the Bund detail")
    if pilot:
        mpl.rcParams["hatch.linewidth"] = 0.40
    cols = [(3, 96), (105, 96), (207, 176), (390, WIDTH - 393)] if satellite else COLS
    height = 156 if bund_only else HEIGHT - 10
    row_h, pitch = (92, 109) if satellite else (103, 120)
    if satellite:
        height -= 11 * (1 if bund_only else 4)
        height += 13
    fig = plt.figure(figsize=figure_size("full", height * 25.4 / 72))
    page = axes(fig, 0, 0, WIDTH, height)
    for (x, w), title in zip(
        cols,
        (["Satellite / aerial view"] if satellite else [])
        + [
            "3D site model",
            "Walkable area and local observations",
            "Example flow restrictions",
        ],
    ):
        label(page, x + w / 2, height - 7, title, fontsize=7.2)
        line(page, [(x, height - 15), (x + w, height - 15)], "black", 0.45)
    for i, spec in enumerate(specs):
        if bund_only and i != 3:
            continue
        data = city_geometry(i) if i < 3 else waterfront(bund_version)
        u = data[0].get("action", ("u1", "u1a", "u1", "u1")[i])
        assert u in spec["actions"]
        top = 32 if bund_only else 32 + pitch * i
        y = height - top + 8
        label(page, 3, y, "abcd"[i], ha="left", fontsize=8.5, fontweight="bold")
        label(page, 15, y, NAMES[i], ha="left", fontsize=7.2)
        subtitle = DESIGN[i]
        if i == 3 and pilot:
            subtitle = "Upper deck: visible (V) and blind (B) zones"
        elif i == 3 and bund_version:
            subtitle = "Upper deck, blind zones F–K"
        label(page, cols[-2][0], y, subtitle, ha="left")
        role = {
            "development_primary": "Internal benchmark",
            "prospective_blind_holdout": "External validation",
            "pilot": "Pilot study",
        }
        label(page, cols[-1][0], y, role[spec["role"]], ha="left")
        label(page, WIDTH - 4, y, "Plan " + u[1:], ha="right")
        if satellite:
            sat = axes(fig, 3, top + 10, 96, 72)
            imagery(sat, i, data)
            left = axes(fig, 105, top + 10, 96, 72)
            middle = axes(fig, 207, top + 1, 176, 90)
            right = axes(fig, 390, top, WIDTH - 393, row_h)
            middle.set(xlim=(0, COLS[1][1]), ylim=(0, H))
            right.set(xlim=(0, COLS[2][1]), ylim=(0, H))
        else:
            left, middle, right = [axes(fig, x, top, w, H) for x, w in COLS]
        oblique(left, i, data, full_frame=satellite)
        xy = plan(middle, i, data)
        annotate_plan(middle, i, xy, data[0])
        graph(right, i, data[0])
    legend_top = 32 + (0 if bund_only else 3 * pitch) + row_h + 5
    (pilot_key if pilot else key)(axes(fig, 3, legend_top, WIDTH - 6, 16))
    if not bund_only:
        line(
            page,
            [(3, height - legend_top - 20), (WIDTH - 3, height - legend_top - 20)],
            "black",
            0.45,
        )
        timeline(fig, specs, legend_top + 24)
    if satellite:
        credit = (
            "Imagery © Mapbox. Building footprints from Tianditu."
            if bund_only
            else "Imagery © Maxar / Mapbox / OpenStreetMap (a), Maxar / Mapbox (b), Lands Dept CSDI, HKSAR Gov. (c), Mapbox (d). Buildings © Tianditu (d)."
        )
        label(page, 3, 6, credit, ha="left")
    if preview:
        fig.savefig(preview, dpi=210)
        plt.close(fig)
    else:
        stem = "fig5_1_four_scene_networks"
        if pilot:
            stem = (
                "fig5_1d_bund_plan2" if bund_only else "fig5_1_four_scenes_plan2"
            ) + ("_satellite" if satellite else "")
        elif bund_version:
            stem = (
                "fig5_1d_bund_v4" if bund_only else "fig5_1_four_scene_networks_bund_v4"
            )
        save_figure_bundle(fig, Path(output) / stem, bbox_inches=None, pad_inches=0)
