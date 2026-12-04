"""Paired MassMotion scene maps for Paper B; route arrows denote permitted movements."""

from pathlib import Path
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import to_rgb
from matplotlib.legend_handler import HandlerBase
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Patch, Polygon
import numpy as np

THIS_DIR = Path(__file__).resolve().parent
FIGURES_DIR = THIS_DIR.parent
ROOT_DIR = FIGURES_DIR.parent.parent

sys.path.insert(0, str(FIGURES_DIR))
from experiment_style import FONT, INK, LINE, WIDTH_MM, apply_style

# Academic cartographic palette: strictly zero red and zero purple
PALETTE = {
    "blind_fill": (0.89, 0.92, 0.98, 0.19),
    "blind_hatch": "#435473",
    "blind_edge": "#4c6073",
    "obs_fill": (0.04, 0.80, 0.80, 0.43),
    "obs_edge": "#006674",
    "ctrl_fill": (1.0, 0.67, 0.10, 0.60),
    "ctrl_fill_light": (0.835, 0.530, 0.055, 0.14),
    "ctrl_edge": "#a35100",
    "route_primary": "#0c436b",
    "route_divert": "#1c6e3d",
    "node_origin": "#0c436b",
    "node_view": "#0d7468",
    "node_exit": "#26333f",
    "grid_line": "#2d5d7b",
}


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
    ax.add_patch(
        Polygon(
            pts,
            closed=True,
            facecolor=PALETTE["blind_fill"],
            edgecolor="none",
            zorder=zorder,
        )
    )
    ax.add_patch(
        Polygon(
            pts,
            closed=True,
            facecolor="none",
            edgecolor=PALETTE["blind_hatch"],
            hatch="//",
            linewidth=0.0,
            zorder=zorder + 0.05,
        )
    )
    ax.add_patch(
        Polygon(
            pts,
            closed=True,
            facecolor="none",
            edgecolor=PALETTE["blind_edge"],
            linestyle=(0, (3.2, 2.0)),
            linewidth=0.45,
            zorder=zorder + 0.1,
        )
    )


def add_obs_poly(ax, pts, zorder=4.2):
    ax.add_patch(
        Polygon(
            pts,
            closed=True,
            facecolor=PALETTE["obs_fill"],
            edgecolor="white",
            linewidth=1.7,
            zorder=zorder,
        )
    )
    ax.add_patch(
        Polygon(
            pts,
            closed=True,
            facecolor="none",
            edgecolor=PALETTE["obs_edge"],
            linewidth=0.85,
            zorder=zorder + 0.1,
        )
    )


def add_ctrl_poly(ax, pts, zorder=4.8, light=False):
    fc = PALETTE["ctrl_fill_light"] if light else PALETTE["ctrl_fill"]
    ax.add_patch(
        Polygon(
            pts,
            closed=True,
            facecolor=fc,
            edgecolor="white",
            linewidth=1.0,
            zorder=zorder,
        )
    )
    ax.add_patch(
        Polygon(
            pts,
            closed=True,
            facecolor="none",
            edgecolor=PALETTE["ctrl_edge"],
            linewidth=0.7,
            zorder=zorder + 0.1,
        )
    )


def smooth_polyline(pts, corner_r=2.5, samples_per_corner=14):
    """Replace sharp polygonal kinks with smooth quadratic Bezier fillets while keeping
    straight corridors exact and never overshooting channel walls.
    """
    pts = np.asarray(pts, dtype=float)
    if len(pts) <= 2 or corner_r <= 0:
        return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        p_prev, p_curr, p_next = pts[i - 1], pts[i], pts[i + 1]
        v_in = p_curr - p_prev
        v_out = p_next - p_curr
        l_in = np.hypot(v_in[0], v_in[1])
        l_out = np.hypot(v_out[0], v_out[1])
        if l_in < 1e-6 or l_out < 1e-6:
            out.append(p_curr)
            continue
        r = min(corner_r, 0.42 * l_in, 0.42 * l_out)
        p_a = p_curr - (r / l_in) * v_in
        p_b = p_curr + (r / l_out) * v_out
        ts = np.linspace(0.0, 1.0, samples_per_corner)
        bez = (
            ((1.0 - ts)[:, None] ** 2) * p_a
            + (2.0 * (1.0 - ts) * ts)[:, None] * p_curr
            + (ts[:, None] ** 2) * p_b
        )
        out.extend(bez)
    out.append(pts[-1])
    return np.asarray(out, dtype=float)


def route_shape(points, color, transform, *, phase=(0, 1), terminal=True, end_gap=0):
    """Build a vector ribbon in typographic points, with an integrated terminal head."""
    steps = np.diff(points, axis=0)
    lengths = np.linalg.norm(steps, axis=1)
    directions = steps / lengths[:, None]
    tangents = np.vstack((directions[0], directions[:-1] + directions[1:], directions[-1]))
    distance = np.r_[0, np.cumsum(lengths)]
    end = distance[-1] - end_gap
    neck = end - min(3.2, 0.32 * end) if terminal else end
    samples = np.unique(np.r_[np.linspace(0, neck, 49), distance[distance < neck]])
    centers = np.column_stack([np.interp(samples, distance, axis) for axis in points.T])
    normals = np.column_stack(
        [-np.interp(samples, distance, tangents[:, 1]),
         np.interp(samples, distance, tangents[:, 0])]
    )
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    progress = phase[0] + (phase[1] - phase[0]) * (samples / end)
    half_width = 0.42 + 0.2 * progress
    left = centers + half_width[:, None] * normals
    right = centers - half_width[:, None] * normals
    outline = [*left, *right[::-1]]
    # Overlap adjacent fills so PDF and SVG viewers cannot reveal hairline seams.
    strip_ends = np.minimum(samples[1:] + 0.35, neck)
    left_ends = np.column_stack([np.interp(strip_ends, samples, axis) for axis in left.T])
    right_ends = np.column_stack([np.interp(strip_ends, samples, axis) for axis in right.T])
    strips = np.stack((left[:-1], left_ends, right_ends, right[:-1]), axis=1).tolist()
    strip_progress = ((progress[:-1] + progress[1:]) / 2).tolist()
    if terminal:
        tip = [np.interp(end, distance, axis) for axis in points.T]
        wing = 1.34 * normals[-1]
        head = [centers[-1] + wing, tip, centers[-1] - wing]
        outline[len(left):len(left)] = head
        tab = np.array([normals[-1, 1], -normals[-1, 0]]) * min(0.35, neck / 2)
        strips.insert(0, [left[-1] - tab, *head, right[-1] - tab])
        strip_progress.insert(0, phase[1])
    dark = np.array(to_rgb(color))
    tint = 0.43 * (1 - np.asarray(strip_progress)[:, None])
    colors = dark + tint * (1 - dark)
    halo = Polygon(
        outline, facecolor="white", edgecolor="white", linewidth=0.65,
        joinstyle="round", transform=transform, zorder=6.8,
    )
    ribbon = PolyCollection(
        strips, facecolors=colors, edgecolors="none", antialiaseds=False,
        transform=transform, zorder=7,
    )
    return halo, ribbon


def route(ax, name, points, proj, *, changed=False, radius=1.4,
          phase=(0, 1), terminal=True, end_gap=0):
    pts = smooth_polyline([proj(*p) for p in points], corner_r=radius)
    # Work in points so line width and arrowhead size are independent of map scale.
    to_points = ax.transData + ax.figure.dpi_scale_trans.inverted()
    pts = 72 * to_points.transform(pts)
    pts = pts[np.r_[True, np.linalg.norm(np.diff(pts, axis=0), axis=1) > 1e-7]]
    from_points = matplotlib.transforms.Affine2D().scale(1 / 72) + to_points.inverted()
    color = PALETTE["route_divert" if changed else "route_primary"]
    halo, ribbon = route_shape(
        pts, color, from_points + ax.transData,
        phase=phase, terminal=terminal, end_gap=end_gap,
    )
    gid = f"{ax.get_gid()}-{name}"
    halo.set_gid(f"{gid}-outline")
    ribbon.set_gid(gid)
    ax.add_patch(halo)
    ax.add_collection(ribbon, autolim=False)


class RouteLegend(HandlerBase):
    def create_artists(self, legend, handle, xdescent, ydescent, width, height,
                       fontsize, transform):
        y = height / 2 - ydescent
        ends = np.array([[-xdescent, y], [width - xdescent, y]])
        return route_shape(ends, handle.get_color(), transform)


def label(ax, x, y, text, color=None, ha="center", target=None):
    leader = (
        None if target is None else dict(arrowstyle="-", lw=0.55, color=INK["muted"])
    )
    ax.annotate(
        text,
        xy=target if target is not None else (x, y),
        xytext=(x, y),
        ha=ha,
        va="center",
        color=color or INK["text"],
        fontsize=FONT["body"],
        bbox=dict(
            boxstyle="round,pad=0.14,rounding_size=0.12",
            fc="white",
            ec="#84959f",
            lw=0.35,
            alpha=0.97,
        ),
        arrowprops=leader,
        zorder=10,
    )


def marker(ax, xy, symbol, key):
    ax.plot(
        *xy,
        marker=symbol,
        ls="none",
        ms=2.6,
        mfc=PALETTE[key],
        mec="white",
        mew=0.35,
        zorder=8.5,
    )


def scale_bar(ax, length):
    width = length / abs(np.diff(ax.get_xlim())[0])
    right = 0.965
    y = 0.073
    ax.plot(
        [right - width, right],
        [y, y],
        color=INK["text"],
        lw=1.0,
        marker="|",
        ms=3,
        transform=ax.transAxes,
        zorder=10,
    )
    ax.text(
        right - width / 2,
        y + 0.02,
        f"{length} m",
        ha="center",
        va="bottom",
        fontsize=FONT["note"],
        transform=ax.transAxes,
        zorder=10,
        bbox=dict(pad=0.2, fc="white", ec="none", alpha=0.9),
    )


def station(ax, meta, controlled):
    proj = make_projector(meta, 0, 0)
    for lo, hi in ((8, 15), (-15, -8), (-5, 5)):
        add_blind_poly(ax, rect_pts(-32, 32, lo, hi, proj, 0))
    for side in (-1, 1):
        x = 20 * side
        for end in (-1, 1):
            add_blind_poly(
                ax, rect_pts(x - 2.1, x + 2.1, 4.15 * end, 8.85 * end, proj, 0)
            )
        add_blind_poly(ax, rect_pts(44 * side, 50 * side, -7, 7, proj, 5))
        add_obs_poly(ax, rect_pts(50 * side, 56 * side, -7, 7, proj, 5))
        direction = "west" if side == -1 else "east"
        # The two platform feeders meet the shared exit route at the same point.
        join = (26 * side, -0.95, 0)
        for platform in (-1, 1):
            route(
                ax,
                f"{direction}-platform-{platform:+d}",
                [(20.5 * side, 14.8 * platform, 0), (x, -0.95, 0), join],
                proj,
                phase=(0, 0.44),
                terminal=False,
            )
        route(
            ax,
            direction + "-exit",
            [
                join,
                (31.15 * side, -0.95, 0),
                (44.85 * side, -0.95, 5),
                (63 * side, -0.95, 5),
                (67.6 * side, 0, 5),
            ],
            proj,
            phase=(0.44, 1),
            end_gap=1.65,
        )
        marker(ax, proj(67.6 * side, 0, 5), "s", "node_exit")
        for car in (-24, -8, 8, 24):
            for door in (-3.5, 3.5):
                marker(ax, proj(car + door, 14.8 * side, 0), "o", "node_origin")

    label(ax, -57, -15, "West exit")
    label(ax, 57, -15, "East exit")
    label(ax, 0, -1, "Hall")
    if controlled:
        add_ctrl_poly(ax, rect_pts(-60.85, -56.15, 0.44, 1.46, proj, 5))
        route(
            ax,
            "west-reserve-lane",
            [(-50, -0.95, 5), (-54, 0.95, 5), (-62, 0.95, 5), (-63.6, -0.83, 5)],
            proj,
            changed=True,
            phase=(0.7, 0.96),
            terminal=False,
            radius=0.75,
        )
        label(
            ax,
            -51,
            17,
            "Reserve lane",
            PALETTE["route_divert"],
            target=proj(-58.5, 1.45, 5),
        )
    else:
        label(ax, -49, 18, "Observed hall", PALETTE["obs_edge"], target=proj(-53, 6, 5))
    scale_bar(ax, 20)


def gorge(ax, meta, controlled):
    proj = make_projector(meta, -7.5, 8.75)
    for bounds in ((-54, -35, -10, 12, 4), (17, 34, -5, 12, 4), (-43, 32, 24, 28, 8)):
        add_blind_poly(ax, rect_pts(*bounds[:4], proj, bounds[4]))
    for x in (26.6, -39.4):
        add_blind_poly(ax, rect_pts(x - 1.6, x + 1.6, 11.05, 24.95, proj, 6))
    for x in (-12.5, -7.5, -2.5, 2.5, 7.5):
        add_obs_poly(ax, rect_pts(x, x + 5, -1, 1, proj, 4))
    for x in (-25, 17):
        add_obs_poly(ax, rect_pts(x, x + 5, -2, 2, proj, 4))
    if controlled:
        add_ctrl_poly(ax, rect_pts(-19.9, 17.9, -1, 1, proj, 4), zorder=3.5, light=True)
    for x in (22.5, 26.5, 30.5):
        for z in (-2, 1.5, 5, 8.5):
            marker(ax, proj(x, z, 4), "D", "node_view")
    marker(ax, proj(-48, 1, 4), "o", "node_origin")
    marker(ax, proj(-51, 6, 4), "s", "node_exit")
    route(
        ax,
        "outbound",
        [(-48, 1, 4), (-34, 0.65, 4), (18, 0.65, 4), (26.5, 5, 4)],
        proj,
        phase=(0, 0.65),
        end_gap=1.7,
    )
    if controlled:
        route(
            ax,
            "ridge-return",
            [
                (26.5, 5, 4),
                (26.6, 11.05, 4),
                (26.6, 24.95, 8),
                (26.6, 26, 8),
                (-39.4, 26, 8),
                (-39.4, 24.95, 8),
                (-39.4, 11.05, 4),
                (-39.4, 9, 4),
                (-51, 6, 4),
            ],
            proj,
            changed=True,
            phase=(0.3, 1),
            end_gap=1.65,
        )
    else:
        route(
            ax,
            "bridge-return",
            [(26.5, 5, 4), (20, -0.65, 4), (-33, -0.65, 4), (-43, 3, 4), (-51, 6, 4)],
            proj,
            phase=(0.25, 1),
            end_gap=1.65,
        )
    label(
        ax,
        -6,
        29,
        "Return via ridge trail" if controlled else "Elevated return trail",
        PALETTE["route_divert"] if controlled else None,
    )
    label(ax, 26, -9, "Viewing deck")
    label(ax, -42, -5.5, "Entry plaza")
    scale_bar(ax, 10)


def bund(ax, meta, controlled, layout):
    proj = make_projector(meta, 132, 35)
    floors = {f["name"]: f for f in layout["network"]["floors"]}
    platform = floors["MainPlatform"]["polygon"]
    polygons = (
        platform["coordinates"]
        if platform["type"] == "MultiPolygon"
        else [platform["coordinates"]]
    )
    for polygon in polygons:
        pts = np.asarray(polygon[0])
        if pts[:, 1].max() >= -20 and pts[:, 1].min() <= 285:
            add_blind_poly(ax, [proj(z, x, 3.108) for x, z in pts], zorder=2.2)
    add_blind_poly(ax, rect_pts(22, 104, 27, 44, proj, 0.13))
    add_blind_poly(ax, rect_pts(-8, 24, -30, -3, proj, -1.04))
    # Show a sample of 5 m safety cells wholly inside the upper viewing platform.
    for z in range(125, 151, 5):
        ax.plot(
            *np.array([proj(z, x, 3.108) for x in (60, 70)]).T,
            color=PALETTE["grid_line"],
            lw=0.35,
            zorder=3,
        )
    for x in (60, 65, 70):
        ax.plot(
            *np.array([proj(z, x, 3.108) for z in (125, 150)]).T,
            color=PALETTE["grid_line"],
            lw=0.35,
            zorder=3,
        )

    def map_order(xyz):
        x, y, z = xyz
        return (z, x, y)

    def portal(name):
        return map_order(layout["portals"]["BC_Channel" + name]["position"])

    conns = {c["name"]: c for c in layout["network"]["connections"]}
    ramp = [conns[f"BC_Ramp07_{i}"] for i in (1, 2, 3)]
    for name in ("Stair05", "Stair06", "Stair08", *(c["name"] for c in ramp)):
        c = conns[name]
        pts = [proj(z, x, 1.6) for x, z in c["polygon"]["coordinates"][0]]
        if controlled and (name == "Stair06" or name.startswith("BC_Ramp07_")):
            add_ctrl_poly(ax, pts)
        elif name.startswith("Stair"):
            add_blind_poly(ax, pts, zorder=3.5)
    for end in ("07Low", "07High"):
        ax.add_patch(
            Circle(
                proj(*portal(end)),
                12,
                facecolor=PALETTE["obs_fill"],
                edgecolor=PALETTE["obs_edge"],
                lw=0.7,
                zorder=5,
            )
        )

    # Midpoints of the four authored goal lines follow the actual three ramp segments.
    ramp_edges = [ramp[0]["explicit_goal_lines"][0]] + [
        c["explicit_goal_lines"][1] for c in ramp
    ]
    center = [map_order(np.mean(edge, axis=0)) for edge in ramp_edges]
    if controlled:
        route(ax, "ch7-ascent", center, proj, radius=0)
        high, low = portal("06High"), portal("06Low")
        route(
            ax,
            "ch6-descent",
            [
                (210, 70, 3.108),
                (145, 65, 3.108),
                (75, 60, 3.108),
                (54, 56, 3.108),
                high,
                low,
                (80, 41, 0.13),
            ],
            proj,
            changed=True,
            radius=1.0,
        )
    else:
        # A double-ended ribbon encodes both directions within the narrow ramp.
        mid = tuple(np.mean(center[1:3], axis=0))
        route(ax, "ch7-ascent", [mid, *center[2:]], proj, radius=0)
        route(ax, "ch7-descent", [mid, *center[1::-1]], proj, radius=0)
    label(ax, 20, 90, "Huangpu R.")
    label(ax, 144, 90, "Upper platform", target=proj(139, 67, 3.108))
    label(ax, 155, -5, "Lower promenade", target=proj(120, 36, 0.13))
    label(
        ax,
        179,
        38,
        "Up via Ch. 7" if controlled else "Ch. 7 ramp",
        PALETTE["route_primary"] if controlled else None,
        target=proj(*center[2]),
    )
    label(
        ax,
        61,
        15,
        "Down via Ch. 6" if controlled else "Ch. 6 stair",
        PALETTE["route_divert"] if controlled else None,
        target=proj(64, 45.55, 1.6),
    )
    if not controlled:
        label(ax, 27, -20, "Nanjing E. Rd", target=proj(13, -21, -1.04))
        for name, text_x, text_y in (("Stair05", 20, 66), ("Stair08", 250, 35)):
            ends = conns[name]["explicit_goal_lines"]
            midpoint = map_order(np.mean(ends, axis=(0, 1)))
            label(ax, text_x, text_y, f"Ch. {int(name[-2:])}", target=proj(*midpoint))
    scale_bar(ax, 50)


def main():
    capture = json.loads((THIS_DIR / "capture_replay_job.json").read_text())
    meta = capture["scenes"]
    layout = json.loads(
        (ROOT_DIR / "config/geometry/bund_behavior_layout.json").read_text()
    )
    apply_style()
    plt.rcParams.update({"hatch.linewidth": 0.28, "svg.image_inline": True})
    # The axis limits fix orientation and physical scale of both maps in each pair.
    scenes = [
        (
            "station",
            "(a)  Double-ended rail transit hub",
            "Regular gates open",
            "West reserve gate open",
        ),
        (
            "gorge",
            "(b)  Narrow-bridge scenic loop",
            "Two-way bridge",
            "One-way loop",
        ),
        (
            "bund",
            "(c)  Shanghai Bund waterfront",
            "Two-way ramp at Ch. 7",
            "Ch. 7 up / Ch. 6 down",
        ),
    ]
    width = WIDTH_MM["full"]
    margin, gutter = 3.0, 3.0
    view_w = cell = (width - 2 * margin - 2 * gutter) / 3
    pixel_w, pixel_h = capture["panel_size_px"]
    heights = [cell * pixel_h / pixel_w] * len(scenes)
    height = 9 + sum(heights) + 3 * 15 + 14
    fig = plt.figure(figsize=(width / 25.4, height / 25.4))

    def heading(x, y, text, **style):
        fig.text(x / width, 1 - y / height, text, va="center", **style)

    columns = (
        (margin, view_w, "MassMotion oblique view"),
        (margin + view_w + gutter, cell, "Baseline"),
        (margin + view_w + 2 * gutter + cell, cell, "With control"),
    )
    for x, col_w, title in columns:
        heading(x, 4, title, fontsize=FONT["axis"])
        fig.add_artist(
            Line2D(
                [x / width, (x + col_w) / width],
                [1 - 7 / height] * 2,
                transform=fig.transFigure,
                color=INK["axis"],
                lw=LINE["axis"],
            )
        )
    top = 9
    for (key, name, left, right), h in zip(scenes, heights):
        img = plt.imread(THIS_DIR / f"{key}_plan.png")
        extent = capture["scenes"][key]["extent"]
        xlim, ylim = extent[:2], extent[2:]
        heading(margin, top + 2, name, fontsize=FONT["heading"], weight="bold")
        lower = 1 - (top + 10 + h) / height
        perspective = fig.add_axes([margin / width, lower, view_w / width, h / height])
        perspective.set_gid(key + "-oblique")
        oblique = plt.imread(THIS_DIR / f"oblique_{key}.png")
        perspective.imshow(oblique)
        perspective.set_axis_off()
        for i, caption in enumerate((left, right)):
            x = columns[i + 1][0]
            heading(x, top + 7, caption, fontsize=FONT["panel"])
            ax = fig.add_axes([x / width, lower, cell / width, h / height])
            ax.set_facecolor(img[0, 0, :3])
            ax.set_gid(key + ("-control" if i else "-baseline"))
            ax.imshow(img, origin="upper", extent=extent, zorder=1)
            ax.set(xlim=xlim, ylim=ylim, aspect="equal", xticks=[], yticks=[])
            ax.apply_aspect()
            for spine in ax.spines.values():
                spine.set_visible(True)
                spine.set(color=INK["rule"], linewidth=0.5)
            if key == "bund":
                bund(ax, meta[key], bool(i), layout)
            else:
                {"station": station, "gorge": gorge}[key](ax, meta[key], bool(i))
        top += h + 15

    handles = [
        Line2D([], [], color=PALETTE["route_primary"], label="Baseline route"),
        Line2D(
            [],
            [],
            color=PALETTE["route_divert"],
            label="Added or redirected route",
        ),
        Patch(
            facecolor=PALETTE["ctrl_fill"],
            edgecolor=PALETTE["ctrl_edge"],
            label="Active control",
        ),
        Patch(
            facecolor=PALETTE["obs_fill"],
            edgecolor=PALETTE["obs_edge"],
            label="Observed zone",
        ),
        Patch(
            facecolor=PALETTE["blind_fill"],
            edgecolor=PALETTE["blind_hatch"],
            hatch="//",
            label="Blind zone",
        ),
    ]
    for symbol, key, name in (
        ("o", "node_origin", "Origin / alighting"),
        ("D", "node_view", "Viewing spot"),
        ("s", "node_exit", "Exit"),
    ):
        handles.append(
            Line2D(
                [], [], marker=symbol, ms=2.6, ls="none", color=PALETTE[key], label=name
            )
        )
    fig.legend(
        handles=handles,
        ncol=4,
        loc="lower center",
        bbox_to_anchor=(0.5, 0.004),
        handlelength=1.7,
        columnspacing=1.25,
        handletextpad=0.45,
        fontsize=FONT["body"],
        handler_map={handle: RouteLegend() for handle in handles[:2]},
    )
    for ext in ("svg", "pdf", "png"):
        fig.savefig(THIS_DIR / f"three_scenes_setup.{ext}")
    plt.close(fig)


if __name__ == "__main__":
    main()
