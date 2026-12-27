"""Print panels for the load envelope, RKHS geometry and sequential acquisition."""

import csv
import io
import json
from zipfile import ZipFile

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from scipy.spatial import ConvexHull

INK = "#182f41"
BLUE = "#215883"
TEAL = "#008778"
AMBER = "#cf681e"
GREY = "#53697b"
PALE = "#d5e1e6"
NAVY = "#173f64"
style = {
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "DejaVu Sans"],
    "font.size": 7,
    "mathtext.fontset": "dejavusans",
    "axes.linewidth": 0.55,
    "axes.labelpad": 2,
    "xtick.labelsize": 6.3,
    "ytick.labelsize": 6.3,
    "xtick.major.size": 2.3,
    "ytick.major.size": 2.3,
    "xtick.major.width": 0.55,
    "ytick.major.width": 0.55,
    "xtick.major.pad": 1.6,
    "ytick.major.pad": 1.6,
    "text.color": INK,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "axes.edgecolor": GREY,
    "axes.spines.right": False,
    "axes.spines.top": False,
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
    "legend.frameon": False,
    "legend.fontsize": 6.6,
}


def sheet(height):
    return plt.figure(figsize=(183 / 25.4, height / 25.4), facecolor="white")


def title(f, x, y, letter, text):
    f.text(x, y, letter, weight="bold", size=9.3, va="baseline")
    f.text(x + 0.028, y, text, weight="bold", size=8, va="baseline")


def plot3(f, rect, elev, azim, aspect=(1, 1, 0.83), zoom=1.0):
    a = f.add_axes(rect, projection="3d", proj_type="ortho", computed_zorder=False)
    a.view_init(elev=elev, azim=azim)
    a.set_box_aspect(aspect, zoom=zoom)
    a.tick_params(pad=-2, labelsize=6)
    for axis in [a.xaxis, a.yaxis, a.zaxis]:
        axis.pane.set_facecolor("#f0f5f7")
        axis.pane.set_edgecolor(PALE)
        axis._axinfo["grid"].update(color="#d5e0e7", linewidth=0.34)
        axis.line.set_linewidth(0.5)
        axis.labelpad = -3
        axis.label.set_size(6.8)
    return a


def export(f, folder, key, pdf):
    pdf.savefig(f, dpi=600)
    for suffix in ["pdf", "svg", "png"]:
        f.savefig(folder / (key + "." + suffix), dpi=600)
    f.savefig(folder / (key + "_preview.png"), dpi=200)
    plt.close(f)


def keyline(f, y, items, x=0.5):
    handles = [
        Line2D(
            [],
            [],
            ls="",
            marker=m,
            ms=5 if m != "*" else 8,
            color=c,
            markerfacecolor=c if m != "o" else "white",
            markeredgewidth=0.85,
            label=label,
        )
        for m, c, label in items
    ]
    f.legend(
        handles=handles,
        loc="center",
        bbox_to_anchor=(x, y),
        ncol=len(items),
        columnspacing=1.4,
        handlelength=1.1,
        handletextpad=0.45,
    )


def load_figure(root, spec, folder):
    f = sheet(175)
    title(f, 0.018, 0.968, "a", "Bottleneck switching")
    f.text(0.046, 0.936, r"$z=\max(-x,\,y^\prime)$", size=8.5)
    a = plot3(f, [-0.004, 0.604, 0.444, 0.328], 24, -66, zoom=1.06)
    x, y = np.meshgrid(np.linspace(-1, 1, 33), np.linspace(-1, 1, 33))
    z = np.maximum(-x, y)
    c = np.where((x + y) >= 0, "#62c3b4", "#689bc7")
    a.plot_surface(
        x,
        y,
        z,
        facecolors=mpl.colors.to_rgba_array(c.ravel()).reshape(*c.shape, 4),
        shade=False,
        linewidth=0.15,
        antialiased=False,
    )
    a.plot_wireframe(x, y, z, rstride=2, cstride=2, color="white", lw=0.32, alpha=0.85)
    t = np.linspace(-1, 1)
    a.plot(t, -t, -t, color=INK, lw=1.2, zorder=5)
    a.set(
        xlabel="Relief   x",
        ylabel="Other load   y′",
        zlabel="Net change   z",
        xticks=[-1, 0, 1],
        yticks=[-1, 0, 1],
        zticks=[-1, 0, 1],
    )
    f.text(0.044, 0.565, "Original bottleneck", color=BLUE, weight="bold")
    f.text(0.242, 0.565, "New bottleneck", color=TEAL, weight="bold")
    f.text(
        0.044, 0.536, "The two planes meet where the loads tie.", size=6.6, color=GREY
    )
    with (folder / "transfer.csv").open() as stream:
        data = list(csv.DictReader(stream))
    for site, name, ltr, y0 in [
        ("fzm", "Fuzimiao", "b", 0.794),
        ("itw", "Itaewon", "c", 0.554),
    ]:
        rows = [r for r in data if r["scene"] == site]
        x, z, s, w = np.array(
            [[float(r[k]) for k in ("x", "z", "switched", "worse")] for r in rows]
        ).T
        title(
            f, 0.469, y0 + 0.174, ltr, f"{name}    ·    {len(rows):,} macro predictions"
        )
        a = f.add_axes([0.535, y0, 0.443, 0.131])
        if site == "itw":
            a.set_xscale("asinh", linear_width=0.4)
            a.set_yscale("asinh", linear_width=0.4)
            ticks = [-100, -10, -1, 0, 1, 10, 100]
            a.set_xticks(ticks[1:], ticks[1:])
            a.minorticks_off()
            a.set_yticks(ticks[:-1], ticks[:-1])
            a.set(xlim=(-35, 150), ylim=(-150, 37))
        else:
            a.set(xlim=(-0.06, 2.15), ylim=(-1.65, 2.36), yticks=[-1, 0, 1, 2])
        a.axhline(0, ls=(0, (3, 2)), color=GREY, lw=0.55)
        a.axvline(0, lw=0.45, color=PALE)
        for mask, col, size, alpha, m in [
            (s == 0, BLUE, 4, 0.47, "o"),
            ((s == 1) & (w == 0), TEAL, 4, 0.35, "o"),
            (w == 1, AMBER, 9, 0.85, "^"),
        ]:
            a.scatter(
                x[mask], z[mask], s=size, c=col, marker=m, alpha=alpha, linewidths=0
            )
        a.set_ylabel("Net change   z")
        a.set_xlabel(
            "Original bottleneck relief   x"
            + ("   (asinh axes)" if site == "itw" else "")
        )
        a.text(
            0.0,
            1.145,
            f"{int(s.sum()):,} switches",
            transform=a.transAxes,
            va="top",
            color=TEAL,
            weight="bold",
            bbox=dict(fc="white", ec="none", pad=1, alpha=0.9),
        )
        a.text(
            1,
            1.145,
            f"▲  {int(w.sum())} local gains with net loss",
            transform=a.transAxes,
            va="top",
            ha="right",
            color="#a94a0e",
            size=6.4,
            bbox=dict(fc="white", ec="none", pad=1, alpha=0.86),
        )
    title(f, 0.018, 0.466, "d", "MassMotion replay    ·    Fuzimiao v09, scenario 5")
    f.text(0.98, 0.466, "60 s means   /   390 × 210 m", ha="right", color=GREY)
    with (root / spec["flows"]).open(encoding="utf-8-sig") as fp:
        counts = {
            (r["branch"], r["bridge"], float(r["end_s"])): int(r["crossings_last_60s"])
            for r in csv.DictReader(fp)
        }
    with ZipFile(root / spec["maps"]) as archive:
        for j, (bridge, end, label) in enumerate(
            [("wende", 610, "Wende Bridge"), ("wenyuan", 771, "Wenyuan Bridge")]
        ):
            x0 = 0.115 + j * 0.44
            f.text(
                x0 + 0.207,
                0.434,
                f"{label}     {end - 60}–{end} s",
                ha="center",
                weight="bold",
            )
            for i, u in enumerate(["u0", "u4"]):
                y0 = 0.254 - 0.18 * i
                a = f.add_axes([x0, y0, 0.416, 0.166])
                a.imshow(
                    plt.imread(
                        io.BytesIO(archive.read(f"w5_{u}_{end}.png")), format="png"
                    )
                )
                a.set_axis_off()
                count = counts["w5_" + u, bridge, end]
                a.text(
                    0.22 if j == 0 else 0.78,
                    0.495,
                    f"{count} crossings",
                    va="center",
                    ha="left" if j == 0 else "right",
                    color=INK,
                    size=6.6,
                    weight="bold",
                    transform=a.transAxes,
                    bbox=dict(fc="white", ec="none", pad=1, alpha=0.90),
                )
                if j == 0:
                    f.text(
                        0.062,
                        y0 + 0.083,
                        ["Status quo\n$u_0$", "Southbound\nWende  $u_4$"][i],
                        ha="center",
                        va="center",
                        weight="bold",
                    )
    cmap = LinearSegmentedColormap.from_list(
        "density",
        list(
            zip(
                [0, 0.075, 0.17, 0.26, 0.35, 0.43, 0.52, 0.60, 0.70, 0.81, 1],
                [
                    "#1d2e88",
                    "#2052d3",
                    "#148bef",
                    "#05c7e6",
                    "#12d4a0",
                    "#7add59",
                    "#f0e43b",
                    "#ff9926",
                    "#f33b1c",
                    "#db0b19",
                    "#8e0017",
                ],
            )
        ),
        N=1024,
    )
    f.text(0.116, 0.034, "Mean density  (people/m²)", va="center")
    f.colorbar(
        mpl.cm.ScalarMappable(mpl.colors.Normalize(0, 0.25), cmap),
        orientation="horizontal",
        cax=f.add_axes([0.408, 0.033, 0.522, 0.013]),
        ticks=np.linspace(0, 0.25, 6),
    )
    return f


def ellipsoid(kernel, radius, low=-1, high=1):
    # Factor with the z coordinate first, so horizontal slices have constant z.
    L = np.linalg.cholesky(np.asarray(kernel)[::-1, ::-1])
    t, p = np.meshgrid(
        np.linspace(np.arcsin(low), np.arcsin(high), 41), np.linspace(0, 2 * np.pi, 65)
    )
    unit = np.array([np.sin(t), np.cos(t) * np.cos(p), np.cos(t) * np.sin(p)])
    return (radius * (L @ unit.reshape(3, -1))).reshape(unit.shape)[::-1]


def geometry_figure(trace):
    g = trace["geometry"]
    f = sheet(151)
    title(f, 0.018, 0.964, "a", "Joint residual set after 6 queries")
    title(f, 0.515, 0.964, "b", "Local recovery after query 7")
    f.text(0.046, 0.929, "Scenario 17    /    three actions", color=GREY)
    f.text(0.543, 0.929, "Action $u_5$    /    three scenarios", color=GREY)
    a = plot3(f, [-0.002, 0.539, 0.474, 0.390], 23, -64, zoom=1.02)
    pts = np.array(g["points"])
    hull = ConvexHull(pts)
    faces = hull.simplices
    normal = hull.equations[:, :3]
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    lit = np.clip(normal @ [-0.35, -0.4, 0.84], -0.8, 1)
    colors = mpl.colormaps["Blues"](0.54 - 0.31 * lit)
    solid = Poly3DCollection(
        pts[faces], facecolors=colors, edgecolors="#24638b50", lw=0.17, zorder=3
    )
    a.add_collection3d(solid)
    a.plot_wireframe(
        *ellipsoid(g["joint"], g["radius"]),
        rstride=4,
        cstride=4,
        lw=0.36,
        color=GREY,
        alpha=0.46,
        zorder=4,
    )
    ticks = [-0.15, 0, 0.15]
    a.set(
        xlabel=r"$f(17,u_2)$",
        ylabel=r"$f(17,u_4)$",
        zlabel=r"$f(17,u_5)$",
        xticks=ticks,
        yticks=ticks,
        zticks=ticks,
    )
    a.set(xlim=(-0.17, 0.17), ylim=(-0.17, 0.17), zlim=(-0.17, 0.17))
    b = plot3(f, [0.484, 0.539, 0.474, 0.390], 23, -63, zoom=1.04)
    top = g["ranges"]["7"]["u5"][1]
    cut = g["lower"] / top
    b.plot_wireframe(
        *ellipsoid(g["individual"], g["recovered"]),
        rstride=3,
        cstride=4,
        lw=0.39,
        color="#51829c",
        alpha=0.53,
        zorder=1,
    )
    b.plot_surface(
        *ellipsoid(g["individual"], g["radius"]),
        color="#5083b5",
        linewidth=0,
        alpha=0.8,
        zorder=2,
    )
    X, Y = np.meshgrid([-0.84, 0.84], [-0.84, 0.84])
    b.plot_surface(
        X,
        Y,
        np.full_like(X, g["lower"]),
        color=AMBER,
        alpha=0.16,
        edgecolor=AMBER,
        lw=0.45,
        shade=False,
        zorder=3,
    )
    cap = ellipsoid(g["individual"], g["recovered"], cut)
    b.plot_surface(*cap, color="#14b399", lw=0.09, edgecolor="#0d836b", zorder=5)
    b.plot(*cap[:, :, 0], color=TEAL, lw=1, zorder=6)
    ticks = [-0.8, 0, 0.8]
    b.set(
        xlabel=r"$f(0,u_5)$",
        ylabel=r"$f(4,u_5)$",
        zlabel=r"$f(17,u_5)$",
        xticks=ticks,
        yticks=ticks,
        zticks=ticks,
        xlim=(-0.85, 0.85),
        ylim=(-0.85, 0.85),
        zlim=(-0.85, 0.9),
    )
    for x, c, s in (
        (0.046, BLUE, "Solid   ·   six sample constraints"),
        (0.046, GREY, "Mesh   ·   initial RKHS ball"),
        (0.543, TEAL, "Green cap   ·   feasible above the sample lower bound"),
        (0.543, GREY, "Blue   ·   original ball      Mesh   ·   expanded ball"),
    ):
        f.text(
            x,
            0.466 if c == GREY else 0.493,
            s,
            size=6.9,
            color=c,
            weight="normal" if c == GREY else "bold",
        )
    title(f, 0.018, 0.418, "c", "Hard-channel residual at scenario 17")
    title(f, 0.538, 0.418, "d", "Radius by action")
    a = f.add_axes([0.066, 0.127, 0.413, 0.206])
    a.axvspan(g["lower"], g["upper"], fc="#fbe6d3")
    a.axvline(g["lower"], ls="--", lw=0.77, color=AMBER)
    a.axvline(0, color=GREY, lw=0.5)
    for n, col, dy in [("6", BLUE, 0.14), ("7", TEAL, -0.14)]:
        for j, arm in enumerate(g["ranges"][n]):
            low, high = g["ranges"][n][arm]
            a.plot([low, high], [j + dy] * 2, c=col, lw=1.8, marker="|", ms=4, mew=0.7)
    x0 = g["ranges"]["6"]["u5"][1]
    a.annotate(
        "",
        (g["lower"], 5),
        (x0, 5),
        arrowprops=dict(arrowstyle="<->", color=AMBER, lw=0.8),
    )
    a.text(
        (g["lower"] + x0) / 2,
        4.29,
        f"Gap  {g['lower'] - x0:.3f}",
        color="#ad510f",
        ha="center",
        size=6.7,
    )
    a.set(
        xlim=(-0.21, 0.9),
        ylim=(-0.45, 5.65),
        yticks=range(6),
        yticklabels=[f"$u_{i}$" for i in range(6)],
        xlabel="Admissible residual",
        xticks=np.arange(-0.2, 0.9, 0.2),
    )
    a.text(0.77, 5.95, "New sample", ha="center", size=6.7, color="#ad510f")
    b = f.add_axes([0.601, 0.127, 0.37, 0.206])
    steps = trace["steps"]
    n = [s["n"] for s in steps]
    b.axvline(7, color=AMBER, ls="--", lw=0.8)
    b.step(n, [s["radii"]["u5"] for s in steps], where="post", lw=1.5, color=TEAL)
    b.plot(7, g["recovered"], "o", ms=4.4, color=TEAL)
    if any(
        abs(s["radii"][u] - g["radius"]) > 1e-7
        for s in steps
        for u in ("u0", "u1", "u2", "u3", "u4")
    ):
        raise ValueError("Other arm radii changed")
    b.axhline(g["radius"], color=BLUE, lw=1.1, ls="--")
    b.text(
        8, 0.68, f"$u_5$   {g['recovered']:.4f} at query 7", color=TEAL, weight="bold"
    )
    b.text(9, 0.23, f"$u_0$–$u_4$   {g['radius']:.4f}", color=BLUE, weight="bold")
    b.set(
        xlabel="Search simulations used",
        ylabel="RKHS radius",
        ylim=(0, 0.95),
        xlim=(2, 28),
        xticks=[2, 7, 12, 16, 20, 24, 28],
        yticks=[0, 0.2, 0.4, 0.6, 0.8],
    )
    f.legend(
        handles=[
            Line2D([], [], color=c, lw=2, label=label)
            for c, label in [(BLUE, "6 queries"), (TEAL, "7 queries")]
        ],
        loc="center",
        bbox_to_anchor=(0.205, 0.366),
        ncol=2,
    )
    f.text(
        0.018,
        0.027,
        "Fuzimiao v09    /    Hard-constraint residuals in transformed units",
        color=GREY,
        size=6.7,
    )
    f.text(
        0.979,
        0.027,
        "A5o    ·    28 search + 4 confirmation runs",
        ha="right",
        color=GREY,
        size=6.7,
    )
    return f


def active_figure(trace, scores):
    f = sheet(161)
    steps = {s["n"]: s for s in trace["steps"]}
    xkey, ykey = "square_blind_stock_people", "crossing_people_min"
    X, Y = np.array(
        [[trace["features"][str(w)][v] for w in range(32)] for v in [xkey, ykey]]
    )
    title(f, 0.018, 0.964, "a", "Query value over the remaining scenarios")
    f.text(0.978, 0.964, "Fuzimiao v14    /    A5o", ha="right", color=GREY)
    keyline(
        f,
        0.925,
        [
            ("o", GREY, "No candidate"),
            ("o", TEAL, "Best score per scenario, scaled to the step maximum"),
            ("*", AMBER, "Next query"),
        ],
    )
    title(f, 0.018, 0.541, "b", "Leading rule in the two observable coordinates")
    keyline(
        f,
        0.506,
        [
            ("o", GREY, "Outside"),
            ("s", TEAL, "Covered"),
            ("o", INK, "Tested for this action"),
            ("D", AMBER, "Proposed checks"),
        ],
    )
    for j, n in enumerate([8, 14, 17]):
        x0 = j * 0.322
        s = steps[n]
        ranks = [r for r in scores if int(r["n"]) == n]
        best = next(r for r in ranks if int(r["chosen"]))
        pos = int(best["world"])
        peak = float(best["gain"])
        if peak != max(float(r["gain"]) for r in ranks):
            raise ValueError("Query is not a maximizer")
        g = np.zeros(len(X))
        for r in ranks:
            i = int(r["world"])
            g[i] = max(g[i], float(r["gain"]) / peak)
        f.text(
            x0 + 0.177,
            0.883,
            f"{n} simulations   ·   {len(ranks)} pairs",
            ha="center",
            weight="bold",
            size=7.4,
        )
        a = plot3(
            f, [x0 + 0.007, 0.618, 0.324, 0.253], 24, -61, aspect=(1, 1, 0.7), zoom=1.12
        )
        for i in g.argsort():
            if not g[i]:
                a.scatter(
                    X[i], Y[i], 0, facecolors="white", edgecolors=GREY, s=9, lw=0.5
                )
                continue
            col = TEAL if i != pos else AMBER
            a.plot(
                [X[i]] * 2,
                [Y[i]] * 2,
                [0, g[i]],
                color=col,
                lw=0.72 if i != pos else 1.4,
                alpha=0.74,
            )
            a.scatter(
                X[i],
                Y[i],
                g[i],
                facecolors="white",
                edgecolors=col,
                s=9,
                lw=0.85,
                depthshade=False,
            )
        a.scatter(
            X[pos],
            Y[pos],
            1,
            marker="*",
            s=77,
            color=AMBER,
            edgecolors="white",
            lw=0.45,
            zorder=8,
        )
        a.set(
            xlim=(43, 134),
            ylim=(91, 135),
            zlim=(0, 1.08),
            xticks=[50, 90, 130],
            yticks=[95, 110, 130],
            zticks=[0, 0.5, 1],
            xlabel="Stock",
            ylabel="Inflow",
        )
        a.xaxis.labelpad = -6
        a.yaxis.labelpad = -5
        a.tick_params(pad=-3.5)
        f.text(
            x0 + 0.177,
            0.579,
            f"Next   w{pos}, {best['action']}     /     score {peak:.2f}",
            ha="center",
            color="#a54e0f",
            weight="bold",
            size=6.8,
        )
        a = f.add_axes([x0 + 0.076, 0.273, 0.256, 0.167])
        a.set(
            xlim=(43, 134),
            ylim=(91, 135),
            xticks=[50, 70, 90, 110, 130],
            yticks=[95, 105, 115, 125, 135],
        )
        left, right = s["box"].get(xkey, (43, 134))
        bottom, top = s["box"].get(ykey, (91, 135))
        a.axhspan(bottom, top, (left - 43) / 91, (right - 43) / 91, fc="#daf1e9")
        if xkey in s["box"]:
            a.add_patch(
                Rectangle(
                    (left, bottom),
                    right - left,
                    top - bottom,
                    ec=TEAL,
                    fc="none",
                    lw=0.8,
                )
            )
        else:
            a.hlines([bottom, top], 43, 134, color=TEAL, lw=0.8)
        a.set_xlabel("Blind-area stock (people)")
        if j == 0:
            a.set_ylabel("Inflow (people/min)")
        inside = np.isin(np.arange(len(X)), s["worlds"])
        if not np.array_equal(
            inside, (X >= left) & (X <= right) & (Y >= bottom) & (Y <= top)
        ):
            raise ValueError("Box does not reproduce membership")
        a.scatter(
            X[~inside], Y[~inside], s=11, edgecolors=GREY, lw=0.6, facecolors="white"
        )
        a.scatter(
            X[inside], Y[inside], s=13, c=TEAL, lw=0.35, edgecolors="white", marker="s"
        )
        checked = [w for w, u in s["measured"] if u == s["action"]]
        a.scatter(
            X[checked],
            Y[checked],
            s=38,
            facecolors="none",
            edgecolors=INK,
            lw=0.8,
            zorder=6,
        )
        ids = s["witnesses"]
        a.scatter(
            X[ids],
            Y[ids],
            s=19,
            c=AMBER,
            marker="D",
            edgecolors="white",
            lw=0.35,
            zorder=5,
        )
        a.set_title(
            f"{s['action']}    ·    {s['grade']}    ·    {s['covered']}/32 covered",
            pad=5,
            size=7.2,
            color=BLUE,
            weight="bold",
        )
    title(f, 0.018, 0.188, "c", "Candidate coverage through search")
    a = f.add_axes([0.074, 0.077, 0.574, 0.087])

    for s in steps.values():
        n = s["n"]
        if s["action"]:
            c = {"u2": TEAL, "u4": BLUE, "u5": AMBER}[s["action"]]
            a.vlines(n, 0, s["covered"], color=c, lw=1)
            a.scatter(n, s["covered"], s=14, c=c, zorder=4)
        else:
            a.scatter(n, 0, s=8, facecolors="white", edgecolors=GREY, lw=0.6, zorder=4)
    for n, label, col in [(10, "u4", BLUE), (16, "u5", AMBER), (24, "u2", TEAL)]:
        a.text(n, 22, label, weight="bold", color=col, ha="center")
    a.set(
        xlim=(1, 29),
        ylim=(-2, 29),
        xticks=[2, 8, 14, 17, 22, 28],
        yticks=[0, 10, 20],
        xlabel="Search simulations used",
        ylabel="Scenarios",
    )
    last = steps[28]
    if (
        last["box"] != steps[17]["box"]
        or last["witnesses"] != [13, 8]
        or last["worlds"] != trace["decision"]["box"]["covered_world_ids"]
    ):
        raise ValueError("Final proposal changed")
    f.text(0.69, 0.146, "Independent confirmation", weight="bold", size=7.2)
    f.text(0.69, 0.108, "w13 and w8   ·   4 simulations", size=6.9)
    f.text(
        0.69,
        0.071,
        "Rule passed   ·   19/32 covered",
        color=TEAL,
        weight="bold",
        size=6.9,
    )
    f.text(0.69, 0.034, "Held-out reading outside the rule", size=6.9, color=GREY)
    return f


def render(root, spec, folder):
    traces = json.loads((folder / "traces.json").read_text())
    with (folder / (spec["active"] + "-scores.csv")).open() as file:
        scores = list(csv.DictReader(file))
    with mpl.rc_context(style), PdfPages(folder / "P0.pdf") as pdf:
        export(load_figure(root, spec, folder), folder, "01_transfer", pdf)
        export(feature_figure(folder), folder, "01b_features", pdf)
        export(geometry_figure(traces[spec["slice"]]), folder, "02_rkhs", pdf)
        export(active_figure(traces[spec["active"]], scores), folder, "03_active", pdf)


def feature_figure(folder):
    f = sheet(159)
    with (folder / "transfer.csv").open() as fp:
        data = list(csv.DictReader(fp))
    colors = ["#386597", "#298c99", "#c36522", "#7166a3", "#698030"]
    cmap = LinearSegmentedColormap.from_list(
        "inner", ["#c05c19", "#f1c69c", "#fafaf9", "#9ecac9", "#14667a"]
    )
    norm = mpl.colors.Normalize(-1, 1)
    for j, (site, name) in enumerate([("fzm", "Fuzimiao"), ("itw", "Itaewon")]):
        rows = [r for r in data if r["scene"] == site]
        arms = list(dict.fromkeys(r["action"] for r in rows))
        keys = list(dict.fromkeys((r["history"], r["world"]) for r in rows))
        if [(r["history"], r["world"], r["action"]) for r in rows] != [
            (h, w, u) for h, w in keys for u in arms
        ]:
            raise ValueError("Arm order changed")
        phi = np.tanh(
            np.array([[float(r[k]) for k in ("x", "y", "z")] for r in rows]) / 0.25
        ).reshape(-1, 5, 3) / np.sqrt(3)
        matrix = (phi @ phi.transpose(0, 2, 1)).mean(axis=0)
        np.savetxt(
            folder / f"{site}_inner.csv",
            matrix,
            delimiter=",",
            header=",".join(arms),
            comments="",
        )
        x0 = 0.49 * j
        title(f, x0 + 0.018, 0.964, "ab"[j], f"{name}    ·    {len(keys)} scenarios")
        a = plot3(f, [x0 + 0.007, 0.508, 0.453, 0.407], 21, -59, zoom=1.02)
        for k, arm in enumerate(arms):
            a.scatter(
                *phi[:, k, :].T,
                color=colors[k],
                s=4,
                alpha=0.38,
                depthshade=False,
                linewidths=0,
            )
        a.set(
            xticks=[-0.5, 0, 0.5],
            yticks=[-0.5, 0, 0.5],
            zticks=[-0.5, 0, 0.5],
            xlim=(-0.6, 0.6),
            ylim=(-0.6, 0.6),
            zlim=(-0.6, 0.6),
            xlabel=r"Relief   $\phi_1$",
            ylabel=r"Spillover   $\phi_2$",
            zlabel=r"Net change   $\phi_3$",
        )
        keyline(f, 0.923, [("s", c, u) for c, u in zip(colors, arms)], x0 + 0.24)
        title(f, 0.018 + x0, 0.458, "cd"[j], "Mean within-scenario inner product")
        b = f.add_axes([x0 + 0.094, 0.123, 0.304, 0.304])
        b.imshow(matrix, cmap=cmap, norm=norm)
        b.set(xticks=range(5), xticklabels=arms, yticks=range(5), yticklabels=arms)
        b.tick_params(length=0, pad=4)
        for spine in b.spines.values():
            spine.set_visible(False)
        for (k, col), value in np.ndenumerate(matrix):
            b.text(
                col,
                k,
                f"{value:.3f}".replace("-", "−"),
                ha="center",
                va="center",
                color="white" if value > 0.69 else INK,
                size=6.3,
            )
    f.colorbar(
        mpl.cm.ScalarMappable(norm, cmap),
        cax=f.add_axes([0.232, 0.055, 0.524, 0.016]),
        orientation="horizontal",
        ticks=[-1, -0.5, 0, 0.5, 1],
    )
    return f
