"""Generate §5.3 figures from the V5.1 archive and matched baseline decisions."""

from __future__ import annotations

import csv
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))

from experiment_style import (  # noqa: E402
    FILL_PALETTE,
    FONT,
    INK,
    JOURNAL_FILL,
    JOURNAL_STROKE,
    NATURE_2025,
    add_panel_label,
    apply_style,
    figure_size,
    save_figure_bundle,
)

sys.path.insert(0, str(ROOT / "src"))
from crowd_control_agent.evaluation import paper_b_sec53_report as sec53  # noqa: E402

V5_DIR = ROOT / "out/paper_b_v5_1_sealed_70h"
CHAMP = "V5.1"
V4_DIR = ROOT / "out/step0-20261224/step0-v4"
BUDGETS = list(sec53.BUDGETS)


def load_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fval(v: str | None) -> float:
    return float("nan") if v in ("", None) else float(v)


def index_v4(rows: list[dict]) -> dict[tuple, dict]:
    out = {}
    for r in rows:
        sc = "pooled" if r["scene"] in ("all", "pooled") else r["scene"]
        key = (sc, r["track"], int(r["budget"]), r["taxonomy"], r["delivery"], r["method"])
        out[key] = r
    return out


def index_v5(rows: list[dict]) -> dict[tuple, dict]:
    out = {}
    for r in rows:
        sc = "pooled" if r["scene"] in ("all", "pooled") else r["scene"]
        key = (sc, r["track"], int(r["budget"]), r["taxonomy"], r["delivery"], r["variant"])
        out[key] = r
    return out


# ---------------------------------------------------------------------------
# Figure 5-5 (v2 compact 2x3 editorial journal grid, 183 mm x 128 mm):
#   Row 1:
#     a: 70-instance Pareto frontier at B=48 (n15 Tax-S)
#     b: High-budget (B=48,64,96) mean Pareto frontier (shared y-axis with a)
#     c: Intervention outcomes across 25 opportunities by budget (compact right col)
#   Row 2:
#     d: Risk-adjusted F1 sensitivity to degradation penalty (7-budget mean,
#        high-budget mean, and best-method regime strip aligned to the 3 columns)
# ---------------------------------------------------------------------------


def plot_penalty_sensitivity(fig, comparison):
    """Row 2 (d): smooth continuous curves (zero white marker gaps) + regime strip."""
    data = sec53.penalty_sensitivity(comparison)
    x = np.array(data["weights"], dtype=float)
    # Harmonious editorial Tier-1 strokes + matching Tier-2 medium-light fills
    styles = {
        comparison["primary"]: (JOURNAL_STROKE["blue"], JOURNAL_FILL["blue"], "-", 1.40),
        "B3-Mitig": (JOURNAL_STROKE["terracotta"], JOURNAL_FILL["rose"], "--", 1.25),
        "B7": (JOURNAL_STROKE["ochre_dark"], JOURNAL_FILL["sand"], "-.", 1.25),
    }
    handles = [
        Line2D([], [], color=stroke, ls=ls, lw=lw, label=comparison["names"][m])
        for m, (stroke, _, ls, lw) in styles.items()
    ]
    fig.legend(
        handles=handles,
        loc="center right",
        bbox_to_anchor=(0.988, 0.402),
        frameon=False,
        ncol=3,
        fontsize=6.3,
        handlelength=1.9,
        columnspacing=1.25,
    )

    # Three tightly aligned columns matching Row 1
    col_specs = [
        (0.068, 0.268),
        (0.378, 0.268),
        (0.718, 0.258),
    ]
    axes = [fig.add_axes([left, 0.084, width, 0.266]) for left, width in col_specs]
    for ax in axes:
        ax.set_xlim(0, 2)
        ax.set_xticks([0, 0.5, 1, 1.5, 2], ["0", "0.5", "1", "1.5", "2"])
        ax.set_xlabel(r"Penalty weight $\lambda$", fontsize=6.8)
        ax.tick_params(labelsize=6.3)

    for idx_ax, (ax, budgets, title, bounds, ticks) in enumerate([
        (axes[0], BUDGETS, "Seven-budget mean", (44, 60), [45, 50, 55, 60]),
        (axes[1], [48, 64, 96], "High-budget mean", (35, 70), [40, 50, 60, 70]),
    ]):
        ax.set_title(title, loc="left", pad=4, fontsize=6.8, fontweight="normal")
        ax.set_ylim(*bounds)
        ax.set_yticks(ticks)
        if idx_ax == 0:
            ax.set_ylabel("Risk-adjusted F1 (%)", fontsize=6.8)
        for m, (stroke, _, ls, lw) in styles.items():
            y = 100 * np.mean([data["curves"][m, b] for b in budgets], axis=0, dtype=float)
            ax.plot(x, y, color=stroke, lw=lw, ls=ls, zorder=3)

    # Mark ONLY the exact crossover point (clean open black-rimmed dot, zero gaps)
    point = float(data["crossover"]), float(100 * data["level"])
    axes[0].plot(
        *point,
        marker="o",
        ms=3.8,
        mfc="white",
        mec="#000000",
        mew=0.75,
        zorder=6,
    )
    axes[0].annotate(
        rf"$\lambda \approx {point[0]:.3f}$",
        xy=point,
        xytext=(1.42, 57.6),
        fontsize=6.0,
        ha="center",
        va="center",
        color="#000000",
        arrowprops=dict(arrowstyle="-", lw=0.50, shrinkB=2.8, color="#000000"),
    )

    ax = axes[2]
    ax.set_title("Best method by budget", loc="left", pad=4, fontsize=6.8, fontweight="normal")
    ax.set_ylabel(r"Budget $B$", fontsize=6.8)
    ax.set_ylim(len(BUDGETS) - 0.5, -0.5)
    ax.set_yticks(range(len(BUDGETS)), BUDGETS)
    ax.tick_params(axis="y", length=0, pad=3)
    for row, b in enumerate(BUDGETS):
        for left, right, winner in data["intervals"][b]:
            fill = styles[winner][1]
            ax.barh(
                row,
                float(right - left),
                left=float(left),
                height=0.76,
                edgecolor="white",
                lw=0.45,
                color=fill,
            )
            if left:
                ax.plot(
                    float(left),
                    row,
                    marker="o",
                    ms=3.8,
                    mfc="white",
                    mec="#000000",
                    mew=0.70,
                    zorder=6,
                )
                ax.annotate(
                    rf"$\lambda = {left}$",
                    (float(left), row),
                    xytext=(1.60, 2.02),
                    ha="center",
                    va="center",
                    fontsize=5.9,
                    color="#000000",
                    arrowprops=dict(arrowstyle="-", lw=0.50, color="#000000", shrinkB=2.8),
                    zorder=7,
                )
    # Direct pure-black regime labels centered cleanly at x = 1.00 (zero white text!)
    ax.text(1.00, 1.0, "cOCBA-CRN", ha="center", va="center", fontsize=6.0, color="#000000")
    ax.text(0.60, 3.0, "MAP-T", ha="center", va="center", fontsize=5.8, color="#000000")
    ax.text(1.00, 5.0, "PhysRes-Active", ha="center", va="center", fontsize=6.0, color="#000000")


def plot_opportunity_outcomes(fig, comparison):
    """Fig. 5-5c: compact stacked bars in Row 1 right column; 100% pure-black text."""
    styles = [
        ("direct_c1", JOURNAL_FILL["blue"], r"Direct $C_1$"),
        ("conditional_c1", JOURNAL_FILL["blue_light"], r"Conditional $C_1$"),
        ("feasible_c2", JOURNAL_FILL["sage"], r"Feasible $C_2$"),
        ("nondegrading_miss", JOURNAL_FILL["sand"], "Infeasible, no deg."),
        ("degraded", JOURNAL_FILL["rose"], "Degradation"),
        ("status_quo", JOURNAL_FILL["slate_light"], "Status quo"),
    ]
    ax = fig.add_axes([0.692, 0.592, 0.238, 0.302])
    ax.set_xlim(0, 25)
    ax.set_ylim(len(BUDGETS) - 0.5, -0.5)
    ax.set_yticks(range(len(BUDGETS)), BUDGETS)
    ax.set_xticks([0, 5, 10, 15, 20, 25])
    ax.tick_params(axis="y", length=0, pad=3, labelsize=6.3)
    ax.tick_params(axis="x", labelsize=6.3, length=2.2, width=0.50)
    ax.spines[["left", "right", "top"]].set_visible(False)
    ax.spines["bottom"].set_linewidth(0.50)
    ax.set_xlabel("Opportunity cases (of 25)", fontsize=6.8)
    ax.set_ylabel(r"Budget $B$", fontsize=6.8, labelpad=3)
    ax.text(
        1.105,
        1.05,
        "Feas.",
        transform=ax.transAxes,
        fontsize=6.2,
        ha="center",
        va="bottom",
        color="#000000",
    )

    for i, b in enumerate(BUDGETS):
        outcomes = comparison["opportunity_outcomes"][b]
        left = 0
        for key, color, _ in styles:
            n = outcomes[key]
            if not n:
                continue
            ax.barh(i, n, left=left, height=0.72, color=color, edgecolor="white", lw=0.45)
            # Every Tier-2 fill guarantees CR >= 6.5:1 against pure black -> zero white text
            ax.text(
                left + n / 2,
                i,
                str(n),
                ha="center",
                va="center",
                fontsize=5.8,
                color="#000000",
            )
            left += n
        counts = comparison["counts"]["pooled", comparison["primary"], b]
        ax.text(
            1.105,
            i,
            f"{counts['n_feasible_acted']}/{counts['n_opportunity']}",
            transform=ax.get_yaxis_transform(),
            ha="center",
            va="center",
            fontsize=6.1,
            color="#000000",
        )

    # Compact 2-row frameless legend neatly tucked under c's x-axis
    fig.legend(
        handles=[Patch(fc=color, ec="none", label=label) for _, color, label in styles],
        loc="upper center",
        bbox_to_anchor=(0.816, 0.514),
        ncol=3,
        fontsize=5.65,
        handlelength=1.0,
        handletextpad=0.35,
        columnspacing=0.85,
        labelspacing=0.26,
        frameon=False,
    )


def plot_fig5_4(v4_idx: dict, v5_idx: dict) -> None:
    comparison = sec53.intervention_comparison(ROOT)
    apply_style()
    fig = plt.figure(figsize=figure_size("full", height_mm=130))

    # Row 1: a (left) and b (middle) share y-axis; c sits compactly in right column
    ax_a = fig.add_axes([0.068, 0.592, 0.268, 0.302])
    ax_b = fig.add_axes([0.358, 0.592, 0.268, 0.302], sharey=ax_a)
    plot_opportunity_outcomes(fig, comparison)

    for letter, left, top, title in [
        ("a", 0.012, 0.946, r"Budget $B = 48$"),
        ("b", 0.346, 0.946, r"High-budget mean ($B = 48, 64, 96$)"),
        ("c", 0.646, 0.946, r"PhysRes-Active outcomes ($n = 25$)"),
        ("d", 0.012, 0.402, "Risk-adjusted F1 penalty sensitivity"),
    ]:
        fig.text(left, top, letter, fontsize=8.5, fontweight="bold", va="center", color="#000000")
        fig.text(left + 0.024, top, title, fontsize=7.0, fontweight="normal", va="center", color="#000000")

    plot_penalty_sensitivity(fig, comparison)

    def get_metric(method: str, budget: int, key: str) -> float:
        if method == "V5":
            r = v5_idx[("pooled", "n15", budget, "Tax-S", "含即时条件触发", CHAMP)]
        else:
            r = v4_idx[("pooled", "n15", budget, "Tax-S", "含即时条件触发", method)]
        return fval(r[key])

    # Harmonious editorial scatter specs — ZERO white edge halos on filled markers
    method_specs = [
        # key, label, marker, color, hollow, size
        ("V5", "PhysRes-Active", "*", JOURNAL_STROKE["blue"], False, 92),
        ("CVaR-SAA (Tiered)", "CVaR-SAA (Tiered)", "^", JOURNAL_STROKE["sage"], True, 30),
        ("cOCBA-CRN", "cOCBA-CRN", "o", JOURNAL_STROKE["ochre_dark"], False, 24),
        ("Pure-cBO/SK", r"Pure-cBO/SK & $u_0$", "o", JOURNAL_STROKE["charcoal"], True, 24),
        ("CVaR-SAA", "CVaR-SAA", "s", JOURNAL_STROKE["rust"], False, 22),
        ("MAP-CRN (Tiered)", "MAP-CRN (Tiered)", "^", JOURNAL_STROKE["terracotta"], True, 28),
        ("Macro-RMPC", "Macro-RMPC", "D", JOURNAL_STROKE["charcoal"], False, 22),
        ("Smoothed-Feedback", "Smoothed-Feedback", "s", JOURNAL_STROKE["terracotta"], False, 24),
    ]

    def pareto_points(metric):
        points = [
            (metric(key, "baseline_degradation_rate_pct"), metric(key, "intervention_recall_pct"))
            for key, *_ in method_specs
        ]
        frontier = []
        for risk, recall in sorted(points, key=lambda pair: (pair[0], -pair[1])):
            if not frontier or recall > frontier[-1][1]:
                frontier.append((risk, recall))
        return frontier

    def draw_pareto_panel(ax, metric_fn, offsets, xlabel, show_ylabel: bool):
        pf = pareto_points(metric_fn)
        ax.plot(
            [p[0] for p in pf],
            [p[1] for p in pf],
            color=JOURNAL_STROKE["blue"],
            lw=0.85,
            ls="--",
            alpha=0.75,
            zorder=2,
        )
        for key, _, mk, col, hollow, sz in method_specs:
            x = metric_fn(key, "baseline_degradation_rate_pct")
            y = metric_fn(key, "intervention_recall_pct")
            fc = "white" if hollow else col
            ec = col if hollow else "none"
            lw = 0.85 if hollow else 0.0
            ax.scatter(
                [x],
                [y],
                marker=mk,
                s=sz,
                facecolor=fc,
                edgecolor=ec,
                lw=lw,
                zorder=8 if key == "V5" else 6,
            )
            dx, dy, ha, txt, use_leader = offsets[key]
            ap = (
                dict(arrowstyle="-", lw=0.45, color="#4e555b", shrinkA=1, shrinkB=4.5)
                if use_leader
                else None
            )
            ax.annotate(
                txt,
                xy=(x, y),
                xytext=(dx, dy),
                textcoords="offset points",
                ha=ha,
                va="center",
                fontsize=5.8,
                weight="normal",
                color="#000000",
                arrowprops=ap,
                zorder=9,
            )

        ax.set_xscale("symlog", linthresh=1.5, linscale=0.55)
        ax.set_xlim(-0.35, 76.0)
        ax.set_xticks([0, 1, 2, 5, 10, 25, 50])
        ax.set_xticklabels(["0", "1", "2", "5", "10", "25", "50"])
        ax.set_ylim(-5, 98)
        ax.set_yticks([0, 20, 40, 60, 80])
        ax.tick_params(labelsize=6.3)
        ax.set_xlabel(xlabel, fontsize=6.8)
        if show_ylabel:
            ax.set_ylabel("Feasible-intervention recall (%)", fontsize=6.8)
        else:
            ax.tick_params(axis="y", labelleft=False)

    offsets_a = {
        "V5": (4, 10, "left", "PhysRes-Active", False),
        "CVaR-SAA (Tiered)": (5, -2, "left", "CVaR-SAA (Tiered)", False),
        "cOCBA-CRN": (5, 2, "left", "cOCBA-CRN", False),
        "Pure-cBO/SK": (5, 2, "left", r"Pure-cBO/SK & $u_0$", False),
        "CVaR-SAA": (5, -8, "left", "CVaR-SAA", False),
        "MAP-CRN (Tiered)": (-8, 16, "center", "MAP-CRN (Tiered)", True),
        "Macro-RMPC": (-4, -9, "center", "Macro-RMPC", False),
        "Smoothed-Feedback": (-5, 6, "right", "Smoothed-Feedback", False),
    }
    draw_pareto_panel(
        ax_a,
        lambda m, f: get_metric(m, 48, f),
        offsets_a,
        "Baseline degradation rate (%)",
        show_ylabel=True,
    )

    hi_b = [48, 64, 96]

    def hi_mean(method: str, key: str) -> float:
        return float(np.mean([get_metric(method, b, key) for b in hi_b]))

    offsets_b = {
        "V5": (-2, 10, "center", "PhysRes-Active", False),
        "CVaR-SAA (Tiered)": (5, -5, "left", "CVaR-SAA (Tiered)", False),
        "cOCBA-CRN": (5, 5, "left", "cOCBA-CRN", False),
        "Pure-cBO/SK": (5, 2, "left", r"Pure-cBO/SK & $u_0$", False),
        "CVaR-SAA": (5, -8, "left", "CVaR-SAA", False),
        "MAP-CRN (Tiered)": (-8, 16, "center", "MAP-CRN (Tiered)", True),
        "Macro-RMPC": (-4, -9, "center", "Macro-RMPC", False),
        "Smoothed-Feedback": (-5, 6, "right", "Smoothed-Feedback", False),
    }
    draw_pareto_panel(
        ax_b,
        hi_mean,
        offsets_b,
        "Mean degradation rate (%)",
        show_ylabel=False,
    )

    save_figure_bundle(fig, HERE / "fig5_5_main_comparison", bbox_inches=None)


# ---------------------------------------------------------------------------
# Figure 5-6 (file: fig5_6_robustness_budget_scaling):
#   a: risk-adjusted F1 for all ranked methods (unit extra penalty)
#      and differences from the best risk-adjusted baseline in each budget
#   b: Noise-free (n00, 0% deg) & Strict Hard Taxonomy (Tax-H) scaling
#   c: Three-scene breakdown (Fuzimiao, Lan Kwai Fong, Itaewon)
# ---------------------------------------------------------------------------

def plot_budget_f1(top, bottom, comparison):
    """Use the same unrounded risk-adjusted F1 for both panels of Fig. 5-6a."""
    penalty = sec53.DEGRADATION_PENALTY
    primary = comparison["primary"]
    scores = {
        method: [100 * comparison["scores"]["pooled", method, b] for b in BUDGETS]
        for method in (primary, *sec53.COMPARATORS)
    }
    margins = [
        float(own - max(scores[k][j] for k in sec53.COMPARATORS))
        for j, own in enumerate(scores[primary])
    ]
    values = {k: list(map(float, row)) for k, row in scores.items()}

    x = np.arange(len(BUDGETS))
    # Harmonious editorial strokes — ZERO white marker halos on line curves
    styles = {
        primary: (JOURNAL_STROKE["blue"], "o", "-", 4.2),
        "B3-Mitig": (JOURNAL_STROKE["terracotta"], "v", "--", 3.6),
        "B4": (JOURNAL_STROKE["rust"], "p", (0, (3, 1, 1, 1)), 3.8),
        "B4-Mitig": (JOURNAL_STROKE["sage"], "^", "--", 4.0),
        "B7": (JOURNAL_STROKE["ochre_dark"], "D", "-.", 3.5),
        "B1": (JOURNAL_STROKE["steel"], "h", ":", 3.8),
        "B2": (JOURNAL_STROKE["charcoal"], ">", (0, (5, 2)), 3.6),
        "B6": (JOURNAL_STROKE["charcoal"], "s", ":", 3.1),
    }
    if set(styles) != {primary, *sec53.COMPARATORS}:
        raise ValueError("Missing style for a ranked method in Fig. 5-6a")
    add_panel_label(top, "a", x=-0.14, y=1.075)
    top.set_title(rf"Degradation penalty ($\lambda = {penalty}$)", loc="left", pad=5)
    # Separate near-coincident markers within each categorical budget, never in F1.
    positions = {method: x.astype(float) for method in styles}
    for j in x:
        groups = []
        for key in sorted(styles, key=lambda k: values[k][j]):
            if not groups or values[key][j] - values[groups[-1][-1]][j] >= 3.3:
                groups.append([])
            groups[-1].append(key)
        for group in groups:
            for rank, key in enumerate(group):
                positions[key][j] += 0.16 * (rank - (len(group) - 1) / 2)

    handles = []
    for i, (method, (color, marker, ls, ms)) in enumerate(styles.items()):
        xx, y = positions[method], values[method]
        lw = 1.45 if method == primary else 1.0
        name = comparison["names"][method]
        top.plot(xx, y, color=color, lw=lw, ls=ls, zorder=12 - i, label=name)
        top.plot(
            xx, y, ls="none", marker=marker, ms=ms, mfc=color,
            mec=color, mew=0.0, zorder=25 - i,
        )
        handles.append(
            Line2D(
                [], [], color=color, lw=lw, ls=ls, marker=marker,
                ms=ms, mfc=color, mec=color, mew=0.0, label=name,
            )
        )
        if method == primary:
            peak = int(np.argmax(y))
            top.annotate(
                f"{y[peak]:.1f}%", (xx[peak], y[peak]), xytext=(0, 4),
                textcoords="offset points", ha="center", va="bottom", fontsize=6.1,
            )
    top.set_ylim(-4, 82)
    top.set_yticks([0, 20, 40, 60, 80])
    top.set_ylabel("Risk-adjusted F1 (%)")
    top.tick_params(axis="x", labelbottom=False)
    top.figure.legend(
        handles=handles, loc="upper center", bbox_to_anchor=(0.330, 0.980),
        ncol=4, frameon=False, columnspacing=1.1, handlelength=1.8,
        handletextpad=0.45, fontsize=5.9,
    )

    bottom.bar(
        x, margins, width=0.58, linewidth=0,
        color=[JOURNAL_FILL["blue"] if gap >= 0 else JOURNAL_FILL["sand"] for gap in margins],
    )
    bottom.axhline(0, color="#000000", lw=0.50)
    for xi, gap in zip(x, margins):
        bottom.annotate(
            f"{gap:+.2f}".replace("-", "−"), xy=(xi, gap),
            xytext=(0, 2 if gap >= 0 else -2), textcoords="offset points",
            ha="center", va="bottom" if gap >= 0 else "top", fontsize=6.0,
        )
    bottom.set_xlim(-0.5, len(BUDGETS) - 0.5)
    bottom.set_xticks(x, BUDGETS)
    bottom.set_ylim(-30, 24)
    bottom.set_yticks([-20, -10, 0, 10, 20])
    bottom.set_ylabel("F1 gap (pp)")
    bottom.set_xlabel(r"Online microsimulation budget $B$")
    bottom.text(
        0.025, 0.965, "PhysRes-Active − best baseline",
        ha="left", va="top", transform=bottom.transAxes, fontsize=6.1,
    )


def plot_fig5_5(v4_idx: dict, v5_idx: dict) -> None:
    apply_style()
    x_b = np.arange(len(BUDGETS))

    fig = plt.figure(figsize=figure_size("full", height_mm=158))
    gs_top = fig.add_gridspec(
        nrows=2, ncols=2,
        width_ratios=[1.12, 0.98],
        height_ratios=[1.34, 0.80],
        left=0.072, right=0.985, top=0.848, bottom=0.378,
        wspace=0.24, hspace=0.14,
    )
    gs_bot = fig.add_gridspec(
        nrows=1, ncols=3,
        width_ratios=[1.0, 1.15, 0.92],
        left=0.072, right=0.985, top=0.272, bottom=0.072,
        wspace=0.28,
    )
    ax_a_top = fig.add_subplot(gs_top[0, 0])
    ax_a_bot = fig.add_subplot(gs_top[1, 0], sharex=ax_a_top)
    ax_b = fig.add_subplot(gs_top[:, 1])
    ax_c1 = fig.add_subplot(gs_bot[0, 0])
    ax_c2 = fig.add_subplot(gs_bot[0, 1])
    ax_c3 = fig.add_subplot(gs_bot[0, 2])

    def series(scene: str, track: str, tax: str, method: str, key: str) -> list[float]:
        out = []
        for b in BUDGETS:
            if method == "V5":
                r = v5_idx[(scene, track, b, tax, "含即时条件触发", CHAMP)]
            else:
                r = v4_idx[(scene, track, b, tax, "含即时条件触发", method)]
            out.append(fval(r[key]))
        return out

    def draw_fpr_curve(ax, ys, fprs, col, ls, mk, lw, ms, zo):
        ax.plot(x_b, ys, color=col, ls=ls, lw=lw, zorder=zo - 1)
        for xi, (yv, fpr) in enumerate(zip(ys, fprs)):
            if np.isnan(yv):
                continue
            zero_fpr = fpr <= 1e-6
            mfc = col if zero_fpr else "white"
            mew = 0.0 if zero_fpr else 0.85
            ax.plot(
                [xi], [yv], linestyle="none", marker=mk, ms=ms,
                mfc=mfc, mec=col, mew=mew, zorder=zo,
            )

    plot_budget_f1(ax_a_top, ax_a_bot, sec53.intervention_comparison(ROOT))

    # ---- Panel b: Noise-Free (n00) & Strict Hard Taxonomy (Tax-H) Scaling ----
    add_panel_label(ax_b, "b", x=-0.16, y=1.045)
    ax_b.set_title("Noise-free (n00) & strict Tax-H", loc="left", pad=5)

    # Subtle whisper-grey tight-budget stress regime (B <= 24)
    ax_b.axvspan(-0.45, 2.45, color=JOURNAL_FILL["slate_pale"], alpha=0.95, zorder=0)
    ax_b.axvline(2.45, color=INK["rule"], lw=0.60, ls="--", zorder=1)
    ax_b.text(
        1.0, 73.0, r"Tight $B \leq 24$",
        ha="center", va="top", fontsize=5.6, weight="normal", color="#000000", zorder=2,
    )

    curves_b = [
        ("V5", "n15", "Tax-H", "PhysRes-Active (n15, Tax-H)", JOURNAL_STROKE["blue"], "-", "o", 1.50, 4.1, 9),
        ("V5", "n00", "Tax-S", "PhysRes-Active (n00, Tax-S)", JOURNAL_STROKE["steel"], "--", "s", 1.35, 3.8, 8),
        ("CVaR-SAA (Tiered)", "n00", "Tax-S", "CVaR-SAA Tiered (n00)", JOURNAL_STROKE["sage"], ":", "^", 1.20, 3.7, 6),
        ("cOCBA-CRN", "n00", "Tax-S", "cOCBA-CRN (n00)", JOURNAL_STROKE["ochre_dark"], "-.", "D", 1.15, 3.4, 5),
    ]
    for mkey, trk, tax, lbl, col, ls, mk, lw, ms, zo in curves_b:
        ys = series("pooled", trk, tax, mkey, "intervention_recall_pct")
        fprs = series("pooled", trk, tax, mkey, "false_intervention_rate_pct")
        draw_fpr_curve(ax_b, ys, fprs, col, ls, mk, lw, ms, zo)

    ax_b.text(
        0.98, 0.96, "n00: 0% deg, 0% FPR (490/490)",
        transform=ax_b.transAxes, ha="right", va="top", fontsize=5.5, weight="normal",
        color="#000000",
    )
    ax_b.annotate("60.9%", xy=(5, 60.9), xytext=(4.85, 64.5), ha="center", fontsize=5.6, weight="normal", color="#000000")
    ax_b.annotate(
        "60.0%", xy=(6, 60.0), xytext=(5.90, 66.8), ha="center", va="bottom", fontsize=5.6, weight="normal", color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.55, shrinkA=1, shrinkB=3),
    )

    ax_b.set_xlim(-0.45, 6.45)
    ax_b.set_xticks(x_b)
    ax_b.set_xticklabels([str(b) for b in BUDGETS], fontsize=FONT["tick"])
    ax_b.set_ylim(-4, 78)
    ax_b.set_yticks([0, 20, 40, 60])
    ax_b.set_xlabel(r"Online microsimulation budget $B$", fontsize=FONT["axis"])
    ax_b.set_ylabel("Feasible-intervention recall (%)", fontsize=FONT["axis"])
    leg_b = [
        Line2D([0], [0], color=col, ls=ls, lw=lw, marker=mk, ms=ms, mfc=col, mec=col, mew=0.0, label=lbl)
        for mkey, _, _, lbl, col, ls, mk, lw, ms, _ in curves_b
    ]
    ax_b.legend(handles=leg_b, loc="lower left", fontsize=5.4, frameon=False, handlelength=1.7)

    # ---- Panels c1, c2, c3: Three-Scene Breakdown at B = 32, 48, 64, 96 ----
    sub_b = [32, 48, 64, 96]
    xs = np.arange(len(sub_b))
    w = 0.26

    def sub_s(scene: str, track: str, method: str, key: str) -> list[float]:
        out = []
        for b in sub_b:
            r = v5_idx[(scene, track, b, "Tax-S", "含即时条件触发", CHAMP)] if method == "V5" else v4_idx[(scene, track, b, "Tax-S", "含即时条件触发", method)]
            out.append(fval(r[key]))
        return out

    # c1: Fuzimiao (n=24, 10 opps)
    add_panel_label(ax_c1, "c", x=-0.22, y=1.13)
    ax_c1.set_title(r"Fuzimiao ($n = 24$)", loc="left", pad=5)
    fzm_v5_15 = sub_s("fzm", "n15", "V5", "intervention_recall_pct")
    fzm_v5_00 = sub_s("fzm", "n00", "V5", "intervention_recall_pct")
    fzm_cv_15 = sub_s("fzm", "n15", "CVaR-SAA (Tiered)", "intervention_recall_pct")
    ax_c1.bar(xs - w, fzm_v5_15, width=w, color=JOURNAL_FILL["blue"], edgecolor="none", label="Ours (n15)")
    ax_c1.bar(xs, fzm_v5_00, width=w, color=JOURNAL_FILL["sage"], edgecolor="none", label="Ours (n00)")
    ax_c1.bar(xs + w, fzm_cv_15, width=w, color=JOURNAL_FILL["slate_light"], edgecolor="none", label="CVaR-T (n15)")
    ax_c1.text(3, 92.0, "90%", ha="center", va="bottom", fontsize=5.6, weight="normal", color="#000000")
    ax_c1.set_xticks(xs)
    ax_c1.set_xticklabels([f"B{b}" for b in sub_b], fontsize=6.0)
    ax_c1.set_ylim(0, 128)
    ax_c1.set_yticks([0, 25, 50, 75, 100])
    ax_c1.set_ylabel("Recall (%)", fontsize=FONT["axis"])
    ax_c1.legend(loc="upper center", ncol=3, fontsize=5.0, frameon=False, handlelength=0.9, columnspacing=0.6, bbox_to_anchor=(0.50, 1.05))

    # c2: Lan Kwai Fong (n=24, 12 opps)
    ax_c2.set_title(r"Lan Kwai Fong ($n = 24$)", loc="left", pad=5)
    lkf_v5 = sub_s("lkf", "n15", "V5", "intervention_recall_pct")
    lkf_b5v = sub_s("lkf", "n15", "Pretrained-DeepEns (+Verify)", "intervention_recall_pct")
    lkf_cv = sub_s("lkf", "n15", "CVaR-SAA (Tiered)", "intervention_recall_pct")
    lkf_oc = sub_s("lkf", "n15", "cOCBA-CRN", "intervention_recall_pct")
    w2 = 0.205
    ax_c2.bar(xs - 1.5 * w2, lkf_v5, width=w2, color=JOURNAL_FILL["blue"], edgecolor="none", label="Ours (n15)")
    ax_c2.bar(xs - 0.5 * w2, lkf_b5v, width=w2, color=JOURNAL_FILL["sage"], edgecolor="none", label="DeepEns+Ver")
    ax_c2.bar(xs + 0.5 * w2, lkf_cv, width=w2, color=JOURNAL_FILL["slate_light"], edgecolor="none", label="CVaR-T")
    ax_c2.bar(xs + 1.5 * w2, lkf_oc, width=w2, color=JOURNAL_FILL["sand"], edgecolor="none", label="cOCBA")
    for xi, v in enumerate(lkf_v5):
        ax_c2.text(xi - 1.5 * w2, v + 2.0, f"{v:.0f}", ha="center", va="bottom", fontsize=5.4, weight="normal", color="#000000")
    ax_c2.set_xticks(xs)
    ax_c2.set_xticklabels([f"B{b}" for b in sub_b], fontsize=6.0)
    ax_c2.set_ylim(0, 84)
    ax_c2.set_ylabel("Recall (%)", fontsize=FONT["axis"])
    ax_c2.legend(loc="upper left", ncol=2, fontsize=5.1, frameon=False, handlelength=0.95, columnspacing=0.7)

    # c3: Itaewon (n=22, 3 opps) — Degradation & Safety Floor Comparison at B=48
    ax_c3.set_title(r"Itaewon ($B = 48$)", loc="left", pad=5)
    itw_methods = [
        ("V5", "Ours", JOURNAL_FILL["blue"]),
        ("CVaR-SAA (Tiered)", "CVaR-T", JOURNAL_FILL["sage"]),
        ("MAP-CRN (Tiered)", "MAP-T", JOURNAL_FILL["sand"]),
        ("Macro-RMPC", "RMPC", JOURNAL_FILL["rose_soft"]),
        ("Smoothed-Feedback", "Feedback", JOURNAL_FILL["rose"]),
    ]
    y_i = np.arange(len(itw_methods))
    degs = []
    for mk, _, _ in itw_methods:
        r = v5_idx[("itw", "n15", 48, "Tax-S", "含即时条件触发", CHAMP)] if mk == "V5" else v4_idx[("itw", "n15", 48, "Tax-S", "含即时条件触发", mk)]
        degs.append(fval(r["baseline_degradation_rate_pct"]))
    for yi, ((mk, lbl, col), d) in enumerate(zip(itw_methods, degs)):
        ax_c3.barh(yi, max(d, 0.9 if d == 0 else d), height=0.62, color=col, edgecolor="none")
        ax_c3.text(
            d + 2.2, yi, f"{d:.1f}%",
            ha="left", va="center", fontsize=5.6,
            weight="normal", color="#000000",
        )
    ax_c3.set_yticks(y_i)
    ax_c3.set_yticklabels([x[1] for x in itw_methods], fontsize=5.9)
    ax_c3.invert_yaxis()
    ax_c3.set_xlim(0, 115)
    ax_c3.set_xticks([0, 25, 50, 75, 100])
    ax_c3.set_xlabel("Degradation rate (%)", fontsize=FONT["axis"])

    # Filled and open markers encode false interventions only in panel b.
    ax_b.add_artist(ax_b.get_legend())
    ax_b.legend(handles=[
        Line2D([], [], ls="none", marker="o", ms=3.8, mfc=face, mec="#000000", mew=0.75, label=label)
        for face, label in (("#000000", "Zero FPR"), ("white", "Nonzero FPR"))
    ], loc="lower center", bbox_to_anchor=(0.5, 1.132), ncol=2, frameon=False, fontsize=6.1,
       columnspacing=1.2, handlelength=1.0, handletextpad=0.45)

    save_figure_bundle(fig, HERE / "fig5_6_robustness_budget_scaling")


def main() -> None:
    v4_s = load_csv(V4_DIR / "summary.csv")
    v5_s = load_csv(V5_DIR / "summary.csv")
    v4_idx = index_v4(v4_s)
    v5_idx = index_v5(v5_s)
    plot_fig5_4(v4_idx, v5_idx)
    plot_fig5_5(v4_idx, v5_idx)
    print(f"Generated 70-instance Figs. 5-5 & 5-6 in {HERE} from {V5_DIR}")


if __name__ == "__main__":
    main()
