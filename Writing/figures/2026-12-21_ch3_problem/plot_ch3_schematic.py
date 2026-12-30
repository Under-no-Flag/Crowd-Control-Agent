"""Generate Figure 3-1: Problem geometry & decision-divergence triptych (Type M2).

Purely symbolic three-panel mechanism schematic for Chapter 3 (Problem Formulation),
strictly complementary to Chapter 4's closed-loop system overview (Fig. 4-1),
RKHS geometry (Fig. 4-2), and 2D sweep-line operator (Fig. 4-3):

- Panel a: Partial-observation ambiguity — identical causal history I_h maps to an
  observation-consistent ellipsoid W spanning unobserved internal states x_hid;
  a hidden safety manifold cuts across W so MAP misses the exceedance tail, and
  scenarios sharing trigger coordinate z can still diverge in safety.
- Panel b: Feasibility flip & same-grade rank reversal — shared-x stacked slice
  along unobserved state x_hid showing (top) safety exceedance flipping u_1 and
  u_2 across the zero redline and (bottom) generalized cost J_{i,u} crossing
  strictly inside the common C1-feasible domain (same-grade ranking reversal).
- Panel c: Three-state rule geometry & structural coverage ceiling — miniature
  domain icons for Direct / Conditional / Hold rules paired with the monotone
  structural ceiling decay chain O >= K_read >= K_one >= K_box >= K* and the
  minimum-support threshold m.

Method & Conceptual Schematic Standard (Type M2):
- Zero-red, zero-purple CONCEPT_PALETTE only.
- 100% pure #000000 regular text; bold (8.5 pt) reserved strictly for a, b, c.
- Zero (Eq. x) clutter, zero experimental numbers, zero pill boxes, zero white halos.
- Exports editable SVG, TrueType PDF, and 600 DPI PNG at 183 mm full double-column width.
"""

from __future__ import annotations

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec, GridSpecFromSubplotSpec
from matplotlib.lines import Line2D
from matplotlib.patches import Ellipse, Rectangle
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from experiment_style import (  # noqa: E402
    CONCEPT_PALETTE,
    apply_style,
    figure_size,
    save_figure_bundle,
)


def _style_open_axes(ax) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#000000")
    ax.spines["bottom"].set_color("#000000")
    ax.spines["left"].set_linewidth(0.50)
    ax.spines["bottom"].set_linewidth(0.50)
    ax.tick_params(colors="#000000", width=0.50, length=2.3, labelsize=6.0)
    ax.grid(False)


# ---------------------------------------------------------------------------
# Panel a: Partial-observation ambiguity & consistent set W
# ---------------------------------------------------------------------------
def _draw_panel_a(ax, cp: dict[str, str]) -> None:
    _style_open_axes(ax)

    # Smooth hidden safety boundary x_hid = boundary(z) cutting across W
    zs = np.linspace(0.02, 1.00, 300)

    def safety_boundary(z: np.ndarray | float) -> np.ndarray | float:
        return 0.61 - 0.19 * (z - 0.50) - 0.15 * (z - 0.45) ** 2

    yb = safety_boundary(zs)

    # Whisper regime washes below (safe) and above (exceedance) the boundary
    ax.fill_between(zs, 0.02, yb, color="#f2f5f8", alpha=0.90, lw=0, zorder=0)
    ax.fill_between(zs, yb, 0.98, color=cp["ochre_fill"], alpha=0.50, lw=0, zorder=0)
    ax.plot(zs, yb, color=cp["ochre"], lw=1.10, ls="--", zorder=3)

    # Tilted observation-consistent ellipsoid W(I_h) in (z, x_hid) space
    cx, cy = 0.50, 0.50
    theta_deg = 26.0
    theta = np.deg2rad(theta_deg)
    rx, ry = 0.34, 0.22
    ax.add_patch(
        Ellipse(
            (cx, cy),
            width=2.0 * rx,
            height=2.0 * ry,
            angle=theta_deg,
            facecolor=cp["navy_fill"],
            edgecolor=cp["navy"],
            linewidth=1.10,
            alpha=0.55,
            zorder=2,
        )
    )
    ax.add_patch(
        Ellipse(
            (cx, cy),
            width=2.0 * rx,
            height=2.0 * ry,
            angle=theta_deg,
            facecolor="none",
            edgecolor=cp["navy"],
            linewidth=1.05,
            zorder=4,
        )
    )

    # Deterministic scenarios inside W(I_h) — curated to keep clean whitespace around i, i^dagger, MAP
    local_pts = [
        (-0.64, -0.22),
        (-0.46, 0.30),
        (-0.32, -0.52),
        (-0.14, 0.50),
        (0.08, -0.62),
        (0.38, -0.34),
        (0.44, 0.32),
        (0.62, -0.08),
        (0.68, 0.18),
        (-0.72, 0.08),
    ]
    pts = []
    for lu, lv in local_pts:
        assert lu**2 + lv**2 < 0.88
        dx = rx * lu * np.cos(theta) - ry * lv * np.sin(theta)
        dy = rx * lu * np.sin(theta) + ry * lv * np.cos(theta)
        pts.append((cx + dx, cy + dy))

    # Two explicitly aligned scenarios i (safe) and i^dagger (exceedance) at same z_0
    z0 = 0.55
    x_i = (z0, 0.43)       # strictly below boundary (~0.60) -> safe
    x_ibad = (z0, 0.68)    # strictly above boundary (~0.60), comfortably inside ellipse -> exceedance
    for px, py in (x_i, x_ibad):
        du = ((px - cx) * np.cos(theta) + (py - cy) * np.sin(theta)) / rx
        dv = (-(px - cx) * np.sin(theta) + (py - cy) * np.cos(theta)) / ry
        assert du**2 + dv**2 < 0.85
    assert x_i[1] < float(safety_boundary(z0)) < x_ibad[1]

    all_pts = pts + [x_i, x_ibad]
    safe_pts = [(x, y) for x, y in all_pts if y < float(safety_boundary(x))]
    bad_pts = [(x, y) for x, y in all_pts if y >= float(safety_boundary(x))]

    ax.scatter(
        [p[0] for p in safe_pts],
        [p[1] for p in safe_pts],
        s=15,
        color=cp["navy"],
        edgecolors=cp["navy"],
        linewidths=0.0,
        zorder=5,
    )
    ax.scatter(
        [p[0] for p in bad_pts],
        [p[1] for p in bad_pts],
        s=18,
        marker="x",
        color=cp["ochre"],
        linewidths=1.05,
        zorder=5,
    )

    # Highlight MAP point estimate (inside safe region -> false optimism)
    map_pt = (0.41, 0.46)
    assert map_pt[1] < float(safety_boundary(map_pt[0]))
    ax.scatter(
        [map_pt[0]],
        [map_pt[1]],
        s=28,
        marker="D",
        facecolors="#ffffff",
        edgecolors=cp["charcoal"],
        linewidths=0.95,
        zorder=6,
    )
    ax.annotate(
        r"$\hat{x}_{\mathrm{MAP}}$",
        xy=(map_pt[0] - 0.018, map_pt[1] - 0.022),
        xytext=(0.24, 0.23),
        fontsize=5.8,
        color="#000000",
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.48, shrinkA=1.5, shrinkB=2.5),
        zorder=7,
    )

    # Vertical dotted guide linking aliased pair (i, i^dagger) sharing trigger coordinate z_0
    ax.plot([z0, z0], [0.02, x_ibad[1]], color=cp["guide"], lw=0.65, ls=":", zorder=3)
    ax.scatter(
        [x_i[0]], [x_i[1]],
        s=36, facecolors="none", edgecolors="#000000", linewidths=0.75, zorder=6,
    )
    ax.scatter(
        [x_ibad[0]], [x_ibad[1]],
        s=36, facecolors="none", edgecolors="#000000", linewidths=0.75, zorder=6,
    )
    ax.text(x_i[0] + 0.036, x_i[1] - 0.005, r"$i$", fontsize=5.8, color="#000000", ha="left", va="center", zorder=7)
    ax.text(x_ibad[0] - 0.038, x_ibad[1] + 0.006, r"$i^\dagger$", fontsize=5.8, color="#000000", ha="right", va="center", zorder=7)

    # Clean pure-black symbolic annotations (zero pill boxes, zero colored/grey text)
    ax.text(0.08, 0.89, "Exceedance", fontsize=5.7, color="#000000", ha="left", va="center", zorder=6)
    ax.text(0.08, 0.10, "Safe", fontsize=5.7, color="#000000", ha="left", va="center", zorder=6)
    ax.annotate(
        r"$\mathcal{W}(\mathcal{I}_h)$",
        xy=(0.27, 0.56),
        xytext=(0.15, 0.74),
        fontsize=6.0,
        color="#000000",
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.48, shrinkA=1.5, shrinkB=2.0),
        zorder=7,
    )
    ax.annotate(
        r"Same $z_0$, opposite safety",
        xy=(z0 + 0.020, 0.675),
        xytext=(0.76, 0.89),
        fontsize=5.3,
        color="#000000",
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.45, shrinkA=1.5, shrinkB=2.5),
        zorder=7,
    )

    ax.set_xlim(0.02, 1.00)
    ax.set_ylim(0.02, 0.98)
    ax.set_xticks([z0])
    ax.set_xticklabels([r"$z_0$"], fontsize=6.0, color="#000000")
    ax.set_yticks([])
    ax.set_xlabel(r"Trigger variable $z = \zeta(x)$", fontsize=6.8, fontweight="normal", color="#000000")
    ax.set_ylabel(r"Unobserved state $x_{\mathrm{hid}}$", fontsize=6.8, fontweight="normal", color="#000000")
    ax.set_title("Consistent set & hidden risk", fontsize=7.0, fontweight="normal", color="#000000", loc="left", pad=8)

    # Single-row frameless legend neatly centered below Panel a
    handles = [
        Line2D([], [], marker="o", ls="none", ms=3.4, mfc=cp["navy"], mec=cp["navy"], mew=0.0, label="Feasible"),
        Line2D([], [], marker="x", ls="none", ms=3.8, color=cp["ochre"], mew=1.0, label="Exceedance"),
        Line2D([], [], marker="D", ls="none", ms=3.4, mfc="#ffffff", mec=cp["charcoal"], mew=0.85, label="MAP"),
    ]
    ax.legend(
        handles=handles,
        loc="upper center",
        bbox_to_anchor=(0.48, -0.20),
        ncol=3,
        frameon=False,
        fontsize=5.4,
        handletextpad=0.28,
        columnspacing=0.65,
    )


# ---------------------------------------------------------------------------
# Panel b: Feasibility flip (top) & same-grade cost rank reversal (bottom)
# ---------------------------------------------------------------------------
def _draw_panel_b(fig, gs_slot, cp: dict[str, str]):
    sub = GridSpecFromSubplotSpec(2, 1, subplot_spec=gs_slot, height_ratios=[1.02, 1.0], hspace=0.18)
    ax_top = fig.add_subplot(sub[0, 0])
    ax_bot = fig.add_subplot(sub[1, 0], sharex=ax_top)
    _style_open_axes(ax_top)
    _style_open_axes(ax_bot)

    s = np.linspace(0.0, 1.0, 320)

    # Safety deviation W_u(s): <= 0 is safe (C1), > 0 is hard exceedance.
    w_u0 = 0.24 + 0.28 * s**1.20
    w_u1 = -0.28 + 0.10 * s + 1.45 * np.maximum(0.0, s - 0.52) ** 1.40   # flips at s ~ 0.72
    w_u2 = -0.20 + 0.06 * s + 1.35 * np.maximum(0.0, s - 0.64) ** 1.40   # flips at s ~ 0.84

    s_flip1 = float(s[np.argmax(w_u1 > 0.0)])
    s_flip2 = float(s[np.argmax(w_u2 > 0.0)])

    # Generalized cost J_{i,u}(s): well-separated crossover strictly between i and i'
    j_u1 = 0.26 + 0.34 * s + 0.66 * s**2
    j_u2 = 0.48 + 0.05 * s + 0.05 * s**2

    s_i = 0.14
    s_ip = 0.57
    s_cross = float(s[np.argmin(np.abs(j_u1 - j_u2))])
    assert 0.0 < s_i < s_cross - 0.12
    assert s_cross + 0.12 < s_ip < s_flip1 - 0.08
    assert s_flip1 < s_flip2 < 0.88
    assert float(np.interp(s_i, s, w_u1)) < 0.0 and float(np.interp(s_i, s, w_u2)) < 0.0
    assert float(np.interp(s_ip, s, w_u1)) < 0.0 and float(np.interp(s_ip, s, w_u2)) < 0.0
    assert float(np.interp(s_i, s, j_u1)) + 0.10 < float(np.interp(s_i, s, j_u2))
    assert float(np.interp(s_ip, s, j_u1)) > float(np.interp(s_ip, s, j_u2)) + 0.10

    # --- Top subpanel: Safety deviation & feasibility flip ---
    ax_top.axhspan(-0.42, 0.0, color="#f2f5f8", alpha=0.92, lw=0, zorder=0)
    ax_top.axvspan(s_flip2, 1.00, color=cp["ochre_fill"], alpha=0.52, lw=0, zorder=0)
    ax_top.axhline(0.0, color=cp["ochre"], lw=0.80, ls="--", zorder=2)

    for xv in (s_i, s_ip, s_flip1):
        ax_top.axvline(xv, color=cp["guide"], lw=0.50, ls=":", zorder=1)
        ax_bot.axvline(xv, color=cp["guide"], lw=0.50, ls=":", zorder=1)

    ax_top.plot(s, w_u0, color=cp["charcoal"], lw=0.95, ls="--", zorder=3)
    ax_top.plot(s, w_u1, color=cp["navy"], lw=1.30, zorder=4)
    ax_top.plot(s, w_u2, color=cp["teal"], lw=1.30, zorder=4)

    # Mark exact feasibility flip points on W = 0
    ax_top.scatter(
        [s_flip1, s_flip2], [0.0, 0.0],
        s=18, facecolors="#ffffff", edgecolors=[cp["navy"], cp["teal"]], linewidths=0.90, zorder=6,
    )

    # Direct curve-end labels (pure black, zero boxes)
    ax_top.text(1.018, w_u0[-1] + 0.01, r"$u_0$", fontsize=5.7, color="#000000", ha="left", va="center")
    ax_top.text(1.018, w_u1[-1] - 0.01, r"$u_1$", fontsize=5.7, color="#000000", ha="left", va="center")
    ax_top.text(1.018, w_u2[-1] - 0.01, r"$u_2$", fontsize=5.7, color="#000000", ha="left", va="center")

    # Place Feasibility flip cleanly inside white space below u_0 (crosses ZERO curves!)
    ax_top.annotate(
        "Feasibility flip",
        xy=(s_flip1 - 0.018, 0.018),
        xytext=(0.35, 0.145),
        fontsize=5.4,
        color="#000000",
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.45, shrinkA=1.5, shrinkB=2.5),
        zorder=7,
    )
    ax_top.text(0.5 * (s_flip2 + 1.00), -0.33, "Hold", fontsize=5.3, color="#000000", ha="center", va="center")

    ax_top.set_xlim(0.0, 1.00)
    ax_top.set_ylim(-0.42, 0.62)
    ax_top.set_yticks([0.0])
    ax_top.set_yticklabels(["0"], fontsize=6.0, color="#000000")
    ax_top.set_ylabel("Exceedance", fontsize=6.4, fontweight="normal", color="#000000", labelpad=4)
    ax_top.tick_params(labelbottom=False)
    ax_top.set_title("Feasibility flip & rank reversal", fontsize=7.0, fontweight="normal", color="#000000", loc="left", pad=8)

    # --- Bottom subpanel: Same-grade cost ranking reversal (Eq. 3.9) ---
    ax_bot.axvspan(0.0, s_flip1, color="#f2f5f8", alpha=0.85, lw=0, zorder=0)

    m1_ok = s <= s_flip1
    m2_ok = s <= s_flip2
    ax_bot.plot(s[m1_ok], j_u1[m1_ok], color=cp["navy"], lw=1.30, zorder=4)
    ax_bot.plot(s[~m1_ok], j_u1[~m1_ok], color=cp["navy"], lw=0.85, ls=":", alpha=0.75, zorder=3)
    ax_bot.plot(s[m2_ok], j_u2[m2_ok], color=cp["teal"], lw=1.30, zorder=4)
    ax_bot.plot(s[~m2_ok], j_u2[~m2_ok], color=cp["teal"], lw=0.85, ls=":", alpha=0.75, zorder=3)

    # Mark paired costs at i, crossover, and i' (well-separated!)
    j1_i, j2_i = float(np.interp(s_i, s, j_u1)), float(np.interp(s_i, s, j_u2))
    j1_ip, j2_ip = float(np.interp(s_ip, s, j_u1)), float(np.interp(s_ip, s, j_u2))
    j_cr = float(np.interp(s_cross, s, j_u1))

    ax_bot.scatter([s_i, s_ip], [j1_i, j1_ip], s=14, color=cp["navy"], edgecolors=cp["navy"], linewidths=0.0, zorder=6)
    ax_bot.scatter([s_i, s_ip], [j2_i, j2_ip], s=14, color=cp["teal"], edgecolors=cp["teal"], linewidths=0.0, zorder=6)
    ax_bot.scatter([s_cross], [j_cr], s=22, facecolors="#ffffff", edgecolors="#000000", linewidths=0.85, zorder=7)

    # Direct curve-end labels
    ax_bot.text(1.018, j_u1[-1], r"$J_{u_1}$", fontsize=5.7, color="#000000", ha="left", va="center")
    ax_bot.text(1.018, j_u2[-1], r"$J_{u_2}$", fontsize=5.7, color="#000000", ha="left", va="center")

    ax_bot.annotate(
        "Rank reversal",
        xy=(s_cross - 0.008, j_cr + 0.032),
        xytext=(0.24, 0.96),
        fontsize=5.4,
        color="#000000",
        ha="center",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.45, shrinkA=1.5, shrinkB=2.5),
        zorder=7,
    )
    ax_bot.text(0.5 * s_flip1, 0.23, r"Common $C_1$", fontsize=5.3, color="#000000", ha="center", va="center")

    ax_bot.set_ylim(0.14, 1.32)
    ax_bot.set_yticks([])
    ax_bot.set_xticks([s_i, s_ip, s_flip1])
    ax_bot.set_xticklabels([r"$i$", r"$i'$", r"$s_{\mathrm{flip}}$"], fontsize=6.0, color="#000000")
    ax_bot.set_xlabel(r"Consistent scenario along $x_{\mathrm{hid}}$", fontsize=6.8, fontweight="normal", color="#000000")
    ax_bot.set_ylabel(r"Cost $J_{i,u}$", fontsize=6.4, fontweight="normal", color="#000000", labelpad=4)
    return ax_top


# ---------------------------------------------------------------------------
# Panel c: Three-state rule geometry (top) & structural ceiling chain (bottom)
# ---------------------------------------------------------------------------
def _draw_panel_c(fig, gs_slot, cp: dict[str, str]):
    sub = GridSpecFromSubplotSpec(2, 1, subplot_spec=gs_slot, height_ratios=[0.46, 1.0], hspace=0.26)
    ax_top = fig.add_subplot(sub[0, 0])
    ax_bot = fig.add_subplot(sub[1, 0])

    # --- Top strip: Three-state decision rule geometry in trigger space ---
    ax_top.set_xlim(0.0, 3.0)
    ax_top.set_ylim(0.0, 1.0)
    ax_top.axis("off")

    specs = [
        (0.14, "Direct", r"$\Omega = \mathbb{R}^p$", cp["navy_fill"], cp["navy"], "full"),
        (1.16, "Conditional", r"$z \in \Omega_{\mathrm{box}}$", cp["teal_fill"], cp["teal"], "box"),
        (2.18, "Hold", r"$\Omega = \varnothing$", cp["slate_fill"], cp["charcoal"], "empty"),
    ]
    bw, bh = 0.68, 0.56
    by = 0.20
    for x0, title, expr, fc, ec, mode in specs:
        ax_top.add_patch(
            Rectangle(
                (x0, by), bw, bh,
                facecolor=fc if mode == "full" else ("#ffffff" if mode == "box" else cp["slate_fill"]),
                edgecolor="#000000",
                linewidth=0.55,
                zorder=2,
            )
        )
        if mode == "full":
            ax_top.text(x0 + bw / 2.0, by + bh / 2.0, r"$u$", fontsize=6.2, color="#000000", ha="center", va="center", zorder=4)
        elif mode == "box":
            ax_top.add_patch(
                Rectangle(
                    (x0 + 0.16, by + 0.14), 0.36, 0.30,
                    facecolor=fc, edgecolor=ec, linewidth=0.95, zorder=3,
                )
            )
            ax_top.text(x0 + bw / 2.0, by + 0.14 + 0.15, r"$u$", fontsize=5.8, color="#000000", ha="center", va="center", zorder=4)
        else:
            ax_top.text(x0 + bw / 2.0, by + bh / 2.0, r"$u_0$", fontsize=6.0, color="#000000", ha="center", va="center", zorder=4)

        ax_top.text(x0 + bw / 2.0, by + bh + 0.13, title, fontsize=5.8, color="#000000", ha="center", va="center")
        ax_top.text(x0 + bw / 2.0, 0.05, expr, fontsize=5.4, color="#000000", ha="center", va="center")

    ax_top.set_title("Three-state rules & ceiling", fontsize=7.0, fontweight="normal", color="#000000", loc="left", pad=8)

    # --- Bottom plot: Monotone structural coverage ceiling chain (Eq. 3.13) ---
    _style_open_axes(ax_bot)

    n_pool = 1.00
    m_thr = 0.28
    vals = [0.88, 0.78, 0.66, 0.50, 0.50]   # O, K_read, K_one, K_box, K*
    assert vals[0] > vals[1] > vals[2] > vals[3] == vals[4] >= m_thr

    xs = np.arange(len(vals), dtype=float)
    bar_w = 0.56
    fills = [
        cp["slate_fill"],
        cp["navy_pale"],
        cp["navy_fill"],
        cp["teal_fill"],
        cp["teal_fill"],
    ]
    edges = [
        cp["charcoal"],
        cp["navy"],
        cp["navy"],
        cp["teal"],
        cp["navy"],
    ]

    ax_bot.axhspan(0.0, m_thr, color=cp["ochre_fill"], alpha=0.45, lw=0, zorder=0)
    ax_bot.axhline(m_thr, color=cp["ochre"], lw=0.85, ls="--", zorder=2)

    for idx, (x, val, fc, ec) in enumerate(zip(xs, vals, fills, edges)):
        ax_bot.add_patch(
            Rectangle(
                (x - bar_w / 2.0, 0.0),
                bar_w,
                val,
                facecolor=fc,
                edgecolor=ec,
                linewidth=0.80 if idx < 4 else 1.15,
                zorder=3,
            )
        )

    loss_labels = ["Aliasing", "1 action", "Box"]
    for idx in range(3):
        x_r = xs[idx] + bar_w / 2.0
        ax_bot.plot([x_r, xs[idx + 1]], [vals[idx], vals[idx]], color=cp["guide"], lw=0.55, ls=":", zorder=4)
        ax_bot.annotate(
            "",
            xy=(xs[idx + 1], vals[idx + 1] + 0.01),
            xytext=(xs[idx + 1], vals[idx]),
            arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.55, mutation_scale=5.5, shrinkA=0, shrinkB=0),
            zorder=5,
        )
        ax_bot.text(
            xs[idx + 1],
            vals[idx] + 0.035,
            loss_labels[idx],
            fontsize=5.2,
            color="#000000",
            ha="center",
            va="bottom",
            zorder=6,
        )

    # Equal-retention connector K_box -> K* when K_box >= m, and clean centered note inside [0, m]
    ax_bot.plot([xs[3] + bar_w / 2.0, xs[4] - bar_w / 2.0], [vals[3], vals[4]], color="#000000", lw=0.65, ls="-", zorder=4)
    ax_bot.text(xs[4], vals[4] + 0.04, r"$K_{\mathrm{box}}\!\geq\!m$", fontsize=5.1, color="#000000", ha="center", va="bottom")
    ax_bot.text(xs[4], 0.14, r"$0$" "\n" r"if $<\!m$", fontsize=4.9, color="#000000", ha="center", va="center", zorder=6)

    ax_bot.set_xlim(-0.55, 4.55)
    ax_bot.set_ylim(0.0, n_pool + 0.08)
    ax_bot.set_xticks(xs)
    ax_bot.set_xticklabels(
        [r"$O$", r"$K_{\mathrm{read}}$", r"$K_{\mathrm{one}}$", r"$K_{\mathrm{box}}$", r"$K^\star$"],
        fontsize=6.0,
        color="#000000",
    )
    ax_bot.set_yticks([0.0, m_thr, n_pool])
    ax_bot.set_yticklabels(["0", r"$m$", r"$N$"], fontsize=6.0, color="#000000")
    ax_bot.set_xlabel("Structural ceiling chain", fontsize=6.8, fontweight="normal", color="#000000")
    ax_bot.set_ylabel("Covered scenarios", fontsize=6.4, fontweight="normal", color="#000000", labelpad=3)
    return ax_top


def main() -> None:
    apply_style()
    cp = CONCEPT_PALETTE
    fig = plt.figure(figsize=figure_size("full", height_mm=84))
    gs = GridSpec(
        1,
        3,
        width_ratios=[1.05, 1.02, 1.05],
        wspace=0.33,
        left=0.055,
        right=0.985,
        top=0.86,
        bottom=0.20,
    )

    ax_a = fig.add_subplot(gs[0, 0])
    _draw_panel_a(ax_a, cp)
    ax_b_top = _draw_panel_b(fig, gs[0, 1], cp)
    ax_c_top = _draw_panel_c(fig, gs[0, 2], cp)

    # Place panel letters a, b, c on one exact shared figure-level baseline
    y_letter = ax_a.get_position().y1 + 0.072
    for ax_ref, letter, dx in ((ax_a, "a", -0.036), (ax_b_top, "b", -0.044), (ax_c_top, "c", -0.044)):
        x_letter = ax_ref.get_position().x0 + dx
        fig.text(
            x_letter,
            y_letter,
            letter,
            fontsize=8.5,
            fontweight="bold",
            color="#000000",
            ha="left",
            va="bottom",
        )

    save_figure_bundle(fig, HERE / "fig3_1_problem_formulation")
    print("Generated symbolic Fig. 3-1 triptych in:", HERE)


if __name__ == "__main__":
    main()
