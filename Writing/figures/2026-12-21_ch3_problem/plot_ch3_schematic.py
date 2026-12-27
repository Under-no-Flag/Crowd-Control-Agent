"""Generate Figure 3-1: Problem formulation & causal decision chain schematic.

Method & Conceptual Schematic Standard (Type M1/M2):
- Clean hairline rectangles, NO colored solid header strips, NO left accent bars, NO icons.
- Zero red and zero purple (CONCEPT_PALETTE: navy, teal, terracotta-ochre, slate only).
- 100% pure black #000000 regular text; bold (8.5 pt) reserved strictly for row letters a, b, c.
- Zero (Eq. x) / (Sec. x) clutter inside the figure; equation references stay in the caption.
- Strictly method-agnostic problem formulation (no downstream algorithm terms).
- Exports 600 DPI PNG + TrueType PDF + editable SVG.
"""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from experiment_style import CONCEPT_PALETTE, apply_style, figure_size, save_figure_bundle  # noqa: E402


def _draw_academic_node(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    body: str,
    *,
    edge_c: str,
    header_fc: str,
    body_fc: str = "#ffffff",
    header_h: float = 0.23,
    title_fs: float = 6.1,
    body_fs: float = 5.4,
    linespacing: float = 1.32,
) -> None:
    ax.add_patch(
        Rectangle(
            (x, y),
            w,
            h,
            facecolor=body_fc,
            edgecolor=edge_c,
            linewidth=0.60,
            zorder=2,
        )
    )
    ax.add_patch(
        Rectangle(
            (x, y + h - header_h),
            w,
            header_h,
            facecolor=header_fc,
            edgecolor=edge_c,
            linewidth=0.50,
            zorder=3,
        )
    )
    ax.text(
        x + w / 2.0,
        y + h - header_h / 2.0,
        title,
        ha="center",
        va="center",
        fontsize=title_fs,
        fontweight="normal",
        color="#000000",
        zorder=4,
    )
    ax.text(
        x + w / 2.0,
        y + (h - header_h) / 2.0,
        body,
        ha="center",
        va="center",
        fontsize=body_fs,
        fontweight="normal",
        color="#000000",
        linespacing=linespacing,
        zorder=4,
    )


def _draw_exit_node(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    sub: str,
    *,
    fc: str,
    ec: str,
) -> None:
    ax.add_patch(
        Rectangle(
            (x, y),
            w,
            h,
            facecolor=fc,
            edgecolor=ec,
            linewidth=0.60,
            zorder=3,
        )
    )
    ax.text(
        x + w / 2.0,
        y + h * 0.67,
        title,
        ha="center",
        va="center",
        fontsize=5.95,
        fontweight="normal",
        color="#000000",
        zorder=4,
    )
    ax.text(
        x + w / 2.0,
        y + h * 0.29,
        sub,
        ha="center",
        va="center",
        fontsize=5.25,
        fontweight="normal",
        color="#000000",
        zorder=4,
    )


def _draw_arrow(
    ax,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    color: str,
    ls: str = "-",
    lw: float = 0.80,
) -> None:
    ax.add_patch(
        FancyArrowPatch(
            (x0, y0),
            (x1, y1),
            arrowstyle="-|>,head_length=3.6,head_width=2.1",
            color=color,
            linewidth=lw,
            linestyle=ls,
            shrinkA=0,
            shrinkB=0,
            zorder=5,
        )
    )


def plot_fig3_1() -> None:
    apply_style()
    cp = CONCEPT_PALETTE
    fig = plt.figure(figsize=figure_size("full", height_mm=100))
    ax = fig.add_axes([0.008, 0.008, 0.984, 0.984])
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 5.46)
    ax.axis("off")

    # ---- Row a: Observation-consistent system & single-scenario evaluation ----
    ax.add_patch(
        Rectangle(
            (0.08, 3.58), 9.84, 1.80,
            facecolor="#f7f9fb", edgecolor=cp["navy_fill"], linewidth=0.55, zorder=0,
        )
    )
    ax.text(0.22, 5.21, "a", fontsize=8.5, fontweight="bold", color="#000000", ha="left", va="center", zorder=4)
    ax.text(
        0.42, 5.21,
        "Observation-consistent system & single-scenario evaluation",
        fontsize=6.8, fontweight="normal", color="#000000", ha="left", va="center", zorder=4,
    )

    y1, h1, w1 = 3.74, 1.28, 2.12
    _draw_academic_node(
        ax, 0.22, y1, w1, h1,
        "Causal observation set",
        "Information set $\\mathcal{I}_h$\n$t_{\\mathrm{obs}} \\leq t_{\\mathrm{av}} \\leq t_0$\nLocal counts, directional\nflows & blind zones",
        edge_c=cp["navy"], header_fc=cp["navy_pale"], header_h=0.24,
    )
    _draw_academic_node(
        ax, 2.70, y1, w1, h1,
        "Consistent scenario set",
        "Finite set $\\mathcal{W} = \\{1, \\dots, N\\}$\nLatent state $x_i \\in \\mathbb{R}^d$:\nblind stock, dwell,\ninflow & route splits",
        edge_c=cp["navy"], header_fc=cp["navy_pale"], header_h=0.24,
    )
    _draw_academic_node(
        ax, 5.18, y1, w1, h1,
        "CRN paired microsimulation",
        "$Y(i, u, \\xi)$ vs. $Y(i, u_0, \\xi)$\nQueue conservation $Q_{b,k+1}$\n& detour transfer\nConservative aggregation",
        edge_c=cp["slate"], header_fc="#f2f4f5", header_h=0.24,
    )
    _draw_academic_node(
        ax, 7.66, y1, w1, h1,
        "Safety grades & cost",
        "Hard $\\mathcal{J}_H$ vs. soft $\\mathcal{J}_S$\nZero hard & no new\nexceedance vs. $u_0$\nGrades $C_1, C_2$ & cost $J_{i,u}$",
        edge_c=cp["teal"], header_fc="#edf7f3", header_h=0.24,
    )
    _draw_arrow(ax, 2.34, y1 + h1 / 2.0, 2.70, y1 + h1 / 2.0, color=cp["navy"])
    _draw_arrow(ax, 4.82, y1 + h1 / 2.0, 5.18, y1 + h1 / 2.0, color=cp["slate"])
    _draw_arrow(ax, 7.30, y1 + h1 / 2.0, 7.66, y1 + h1 / 2.0, color=cp["teal"])

    # ---- Inter-row connector a -> b ----
    _draw_arrow(ax, 5.00, 3.58, 5.00, 3.28, color=cp["ochre"])
    ax.text(
        5.14, 3.43,
        "Per-scenario grade $g_i(u)$ and generalized cost $J_{i,u}$ across $i \\in \\mathcal{W}$",
        ha="left", va="center", fontsize=5.35, fontweight="normal", color="#000000", zorder=6,
    )

    # ---- Row b: Cross-scenario divergence under non-identifiability ----
    ax.add_patch(
        Rectangle(
            (0.08, 2.02), 9.84, 1.26,
            facecolor="#fbf6f0", edgecolor="#e5ccb0", linewidth=0.55, zorder=0,
        )
    )
    ax.text(0.22, 3.11, "b", fontsize=8.5, fontweight="bold", color="#000000", ha="left", va="center", zorder=4)
    ax.text(
        0.42, 3.11,
        "Cross-scenario divergence under partial-observation non-identifiability",
        fontsize=6.8, fontweight="normal", color="#000000", ha="left", va="center", zorder=4,
    )

    y2, h2 = 2.14, 0.80
    _draw_academic_node(
        ax, 0.22, y2, 4.58, h2,
        "Feasibility & act-vs-hold flip",
        "Feasible set $\\mathcal{A}_i = \\{u \\in \\mathcal{U}_+ \\mid g_i(u) \\in \\{C_1, C_2\\}\\}$ varies across $i \\in \\mathcal{W}$\nAction optimal in one state triggers hard exceedance or spillback in another",
        edge_c=cp["ochre"], header_fc="#fbf5ee", header_h=0.22, body_fs=5.20, linespacing=1.35,
    )
    _draw_academic_node(
        ax, 5.20, y2, 4.58, h2,
        "Same-grade cost ranking reversal",
        "Under common grade $g_i(u) = g_i(v) = g_{i'}(u) = g_{i'}(v) \\in \\{C_1, C_2\\}$:\n$(J_{i,u} - J_{i,v})(J_{i',u} - J_{i',v}) < 0$ reverses preference across $i, i' \\in \\mathcal{W}$",
        edge_c=cp["ochre"], header_fc="#fbf5ee", header_h=0.22, body_fs=5.20, linespacing=1.35,
    )
    _draw_arrow(ax, 4.80, y2 + h2 / 2.0, 5.20, y2 + h2 / 2.0, color=cp["ochre"], ls="--")

    # ---- Inter-row connector b -> c ----
    _draw_arrow(ax, 5.00, 2.02, 5.00, 1.72, color=cp["teal"])
    ax.text(
        5.14, 1.87,
        "Motivates low-dimensional verifiable conditional rules under simulation budget $B$",
        ha="left", va="center", fontsize=5.35, fontweight="normal", color="#000000", zorder=6,
    )

    # ---- Row c: Verifiable rules, structural ceiling & budget-B problem ----
    ax.add_patch(
        Rectangle(
            (0.08, 0.08), 9.84, 1.64,
            facecolor="#f5faf8", edgecolor="#c6e0d6", linewidth=0.55, zorder=0,
        )
    )
    ax.text(0.22, 1.55, "c", fontsize=8.5, fontweight="bold", color="#000000", ha="left", va="center", zorder=4)
    ax.text(
        0.42, 1.55,
        "Verifiable decision rules, structural ceiling & budget-constrained problem",
        fontsize=6.8, fontweight="normal", color="#000000", ha="left", va="center", zorder=4,
    )

    y3, h3 = 0.20, 1.18
    _draw_academic_node(
        ax, 0.22, y3, 2.98, h3,
        "Budget-B online decision problem",
        "Oracle cap: $\\leq B$ distinct $(i, u, \\xi)$\nPre-activation reading $z_i = \\zeta(x_i) \\in \\mathbb{R}^p$\nOut-of-sample evaluation on\nindependent replications\nMax recall under zero hard exceedance",
        edge_c=cp["navy"], header_fc=cp["navy_pale"], header_h=0.23, body_fs=5.20, linespacing=1.28,
    )

    ex_x, ex_w, ex_h = 3.68, 2.60, 0.34
    _draw_exit_node(
        ax, ex_x, 1.04, ex_w, ex_h,
        "Direct activation",
        "$\\Omega = \\mathbb{R}^p$: execute $u \\in \\mathcal{U}_+$",
        fc=cp["navy_pale"], ec=cp["navy"],
    )
    _draw_exit_node(
        ax, ex_x, 0.62, ex_w, ex_h,
        "Conditional rule $\\pi_{u, \\Omega}(z)$",
        "Axis-aligned box $z \\in \\Omega$, $|S(\\Omega)| \\geq m$",
        fc="#edf7f3", ec=cp["teal"],
    )
    _draw_exit_node(
        ax, ex_x, 0.20, ex_w, ex_h,
        "Cautious hold",
        "$\\Omega = \\varnothing$ or $z \\notin \\Omega$: retain $u_0$",
        fc="#f2f4f5", ec=cp["slate"],
    )

    branch_x = 3.44
    ax.plot([3.20, branch_x], [0.79, 0.79], color=cp["navy"], lw=0.80, zorder=5)
    ax.plot([branch_x, branch_x], [0.37, 1.21], color=cp["navy"], lw=0.80, zorder=5)
    _draw_arrow(ax, branch_x, 1.21, ex_x, 1.21, color=cp["navy"])
    _draw_arrow(ax, branch_x, 0.79, ex_x, 0.79, color=cp["teal"])
    _draw_arrow(ax, branch_x, 0.37, ex_x, 0.37, color=cp["slate"])

    _draw_academic_node(
        ax, 7.00, y3, 2.78, h3,
        "Rule expressiveness ceiling",
        "Structural coverage chain on $\\mathcal{W}$:\n$0 \\leq K^\\star \\leq K_{\\mathrm{box}} \\leq K_{\\mathrm{one}} \\leq K_{\\mathrm{read}} \\leq O$\nDecomposes reading aliasing,\nsingle-action, axis-aligned box\n& minimum-support losses",
        edge_c=cp["slate"], header_fc="#f2f4f5", header_h=0.23, body_fs=5.15, linespacing=1.28,
    )
    _draw_arrow(ax, ex_x + ex_w, 0.79, 7.00, 0.79, color=cp["slate"], ls="--")
    ax.text(
        6.64, 0.85,
        "upper-\nbounded by",
        ha="center", va="bottom", fontsize=5.0, fontweight="normal", color="#000000", linespacing=1.18, zorder=6,
    )

    save_figure_bundle(fig, HERE / "fig3_1_problem_formulation")


if __name__ == "__main__":
    plot_fig3_1()
    print("Generated Fig. 3-1 in:", HERE)
