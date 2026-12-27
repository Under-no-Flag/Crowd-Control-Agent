"""Generate publication-grade Chapter 5 Section 5.5 figures (Figs. 5-9, 5-10, and 5-11).

Reads from the audited zero-simulation V5 JSON
`Writing/figures/2026-12-20_ch5_sec55/sec55_v5_standardized_metrics.json` (for V5
component ablations and hierarchical residual levels), the sealed 70-instance V5
archive `out/paper_b_v5_sealed_70h/`, and `sec55_standardized_metrics.json` (for
controlled Stage 2 kernel safety comparisons).
Follows the Nature 2025/2026 dual-tier palette and mandatory WCAG contrast gate.
"""

from __future__ import annotations

import csv
import json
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
    NATURE_2025,
    PALETTE,
    add_panel_label,
    apply_style,
    figure_size,
    save_figure_bundle,
)

METRICS_JSON = HERE / "sec55_v5_standardized_metrics.json"
LEGACY_SOLVER_JSON = HERE / "sec55_standardized_metrics.json"
V5_DIR = (
    ROOT / "out/paper_b_v5_sealed_70h"
    if (ROOT / "out/paper_b_v5_sealed_70h/summary.csv").exists()
    else ROOT / "out/step0-20261224/v5-champ-closed"
)
V4_DIR = ROOT / "out/step0-20261224/step0-v4"
BUDGETS = [12, 16, 24, 32, 48, 64, 96]


def _load_csv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------------------
# Figure 5-9:
#   a: 70-instance x 7-budget closed-loop assimilation & conditional trigger lift
#   b: 70-instance B=32 foundational structural ablations
# ---------------------------------------------------------------------------

def plot_fig5_9_closed_loop() -> None:
    apply_style()
    v5_s = _load_csv(V5_DIR / "summary.csv")
    v4_s = _load_csv(V4_DIR / "summary.csv")

    def get_var(rows: list[dict], var: str, deliv: str = "含即时条件触发", ref: bool = False) -> list[float]:
        p = "reference_" if ref else ""
        out = []
        for b in BUDGETS:
            r = next(
                x for x in rows
                if x["scene"] in ("all", "pooled")
                and x["track"] == "n15"
                and int(x["budget"]) == b
                and x["taxonomy"] == "Tax-S"
                and x["delivery"] == deliv
                and x["variant"] == var
            )
            out.append(float(r[p + "intervention_recall_pct"]))
        return out

    fig = plt.figure(figsize=figure_size("full", height_mm=92))
    gs = fig.add_gridspec(
        nrows=1, ncols=2,
        width_ratios=[1.24, 0.96],
        left=0.072, right=0.985, top=0.815, bottom=0.150,
        wspace=0.40,
    )
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])

    # ---- Panel a: 70-instance x 7-budget closed-loop & conditional ablation ----
    add_panel_label(ax_a, "a", x=-0.14, y=1.10)
    ax_a.set_title("Closed-loop & conditional gain (n = 70)", loc="left", pad=8)

    x_b = np.arange(len(BUDGETS))
    y_full = get_var(v5_s, "V5", "含即时条件触发", False)
    y_oneshot = get_var(v5_s, "V5", "含即时条件触发", True)
    y_direct = get_var(v5_s, "V5", "仅直接下发", False)

    ax_a.fill_between(
        x_b, y_oneshot, y_full,
        where=[a >= b for a, b in zip(y_full, y_oneshot)],
        color=FILL_PALETTE["navy_tint"], alpha=0.45, zorder=1,
    )
    ax_a.plot(
        x_b, y_full, color=NATURE_2025["navy"], ls="-", lw=1.65,
        marker="o", ms=4.6, mfc=NATURE_2025["navy"], mec="white", mew=0.45,
        label="PhysRes-Active (Full)", zorder=9,
    )
    ax_a.plot(
        x_b, y_oneshot, color=NATURE_2025["charcoal"], ls="--", lw=1.35,
        marker="^", ms=4.0, mfc=NATURE_2025["charcoal"], mec="white", mew=0.4,
        label="One-Shot Confirmation", zorder=6,
    )
    ax_a.plot(
        x_b, y_direct, color=NATURE_2025["emerald"], ls=":", lw=1.30,
        marker="s", ms=3.9, mfc="white", mec=NATURE_2025["emerald"], mew=1.0,
        label="Direct-Only Delivery", zorder=5,
    )

    ax_a.annotate(
        "+20.0 pp (p = 0.0625)",
        xy=(4.5, 50.0), xytext=(3.10, 57.5), ha="center", va="center",
        fontsize=5.5, weight="normal", color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.6, shrinkA=1, shrinkB=3),
        zorder=10,
    )
    ax_a.annotate(
        "+36.0 pp vs. direct",
        xy=(5, 16.0), xytext=(4.85, 8.8), ha="center", va="center",
        fontsize=5.4, weight="normal", color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.6, shrinkA=1, shrinkB=3),
        zorder=10,
    )

    ax_a.set_xticks(x_b)
    ax_a.set_xticklabels([str(b) for b in BUDGETS], fontsize=FONT["tick"])
    ax_a.set_ylim(5, 64)
    ax_a.set_yticks([10, 20, 30, 40, 50, 60])
    ax_a.set_xlabel("Online microsimulation budget B", fontsize=FONT["axis"])
    ax_a.set_ylabel("Feasible-intervention recall (%)", fontsize=FONT["axis"])

    # ---- Panel b: 70-instance structural ablations at B = 32 (n15 Tax-S) ----
    add_panel_label(ax_b, "b", x=-0.38, y=1.10)
    ax_b.set_title("Structural ablations (B = 32)", loc="left", pad=8)

    def get_v4_b32(method: str) -> tuple[float, float]:
        r = next(
            x for x in v4_s
            if x["scene"] in ("all", "pooled")
            and x["track"] == "n15"
            and int(x["budget"]) == 32
            and x["taxonomy"] == "Tax-S"
            and x["delivery"] == "含即时条件触发"
            and x["method"] == method
        )
        p = float("nan") if r["intervention_precision_pct"] == "" else float(r["intervention_precision_pct"])
        return float(r["intervention_recall_pct"]), p

    r_full32 = next(
        x for x in v5_s
        if x["scene"] in ("all", "pooled") and x["track"] == "n15"
        and int(x["budget"]) == 32 and x["taxonomy"] == "Tax-S"
        and x["delivery"] == "含即时条件触发" and x["variant"] == "V5"
    )
    r_dir32 = next(
        x for x in v5_s
        if x["scene"] in ("all", "pooled") and x["track"] == "n15"
        and int(x["budget"]) == 32 and x["taxonomy"] == "Tax-S"
        and x["delivery"] == "仅直接下发" and x["variant"] == "V5"
    )

    ab_items = [
        ("PhysRes-Active\n(Full)", float(r_full32["intervention_recall_pct"]), float(r_full32["intervention_precision_pct"]), FILL_PALETTE["navy"]),
        ("Strict C1 Only*", *get_v4_b32("PhysRes-Active (C1 Only)"), FILL_PALETTE["teal"]),
        ("No Physical Prior*", *get_v4_b32("PhysRes-Active (No Physical Prior)"), FILL_PALETTE["amber"]),
        ("Direct-Only Delivery", float(r_dir32["intervention_recall_pct"]), float(r_dir32["intervention_precision_pct"]), FILL_PALETTE["crimson_soft"]),
        ("Joint Screening*", *get_v4_b32("PhysRes-Active (Joint Screening)"), FILL_PALETTE["crimson"]),
    ][::-1]

    y_ab = np.arange(len(ab_items))
    for yi, (lbl, rec, prec, col) in enumerate(ab_items):
        ax_b.barh(yi, max(rec, 0.8 if rec == 0 else rec), height=0.56, color=col)
        if np.isnan(prec):
            txt = "0.0%"
        else:
            txt = f"{rec:.1f}% (prec {prec:.1f}%)"
        ax_b.text(
            rec + 1.2, yi, txt, ha="left", va="center", fontsize=5.5,
            weight="normal", color="#000000",
        )

    ax_b.set_yticks(y_ab)
    ax_b.set_yticklabels([x[0] for x in ab_items], fontsize=5.9, color="#000000")
    ax_b.set_xlim(0, 62)
    ax_b.set_xticks([0, 15, 30, 45])
    ax_b.set_xlabel("Feasible-intervention recall (%)", fontsize=FONT["axis"])

    h_a, l_a = ax_a.get_legend_handles_labels()
    fig.legend(
        h_a, l_a, loc="upper center", ncol=3, fontsize=5.9,
        columnspacing=1.2, handlelength=1.8, frameon=False, bbox_to_anchor=(0.50, 0.992),
    )

    save_figure_bundle(fig, HERE / "fig5_9_closed_loop_ablation")


def _row_label(r: dict) -> str:
    sc = "Itw" if r["bank"].startswith("itw") else "Fzm"
    pool = r["pool"]
    ax = r["axis"]
    lv = r["level"]
    if ax == "weighted":
        tgt = rf"$\alpha={float(lv):.2f}$"
    elif ax == "time_cap":
        tgt = rf"$L_T\leq {int(lv)}$ s"
    else:
        tgt = rf"$L_E\geq {int(lv)}$ s"
    return f"{sc} {pool}, {tgt}"


# ---------------------------------------------------------------------------
# Figure 5-10: Shared-row 11-setting 5D component ablation (a) &
#              Active selection vs. 10-seed uniform variance/risk (b)
# ---------------------------------------------------------------------------

def plot_fig5_10(data: dict) -> None:
    apply_style()
    settings = data["component_ablations_5d"]["settings"]
    summary = data["component_ablations_5d"]["summary"]

    axis_order = {"weighted": 0, "time_cap": 1, "exposure_floor": 2}
    ordered = sorted(
        settings,
        key=lambda r: (
            0 if r["bank"] == "fzm_p2_dev" else 1,
            r["pool"],
            axis_order[r["axis"]],
            -float(r["level"]) if r["axis"] == "weighted" else float(r["level"]),
        ),
    )

    n_rows = len(ordered)
    y_pos = np.arange(n_rows)

    fig = plt.figure(figsize=figure_size("full", height_mm=118))
    gs = fig.add_gridspec(
        nrows=1,
        ncols=2,
        width_ratios=[1.0, 1.24],
        left=0.165,
        right=0.985,
        top=0.815,
        bottom=0.115,
        wspace=0.08,
    )
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1], sharey=ax_a)

    for ax in (ax_a, ax_b):
        ax.axhline(4.5, color=INK["rule"], lw=0.65, ls="--", zorder=1)
        ax.axhline(9.5, color=INK["rule"], lw=0.65, ls="--", zorder=1)

    add_panel_label(ax_a, "a", x=-0.34, y=1.05)
    ax_a.set_title("Component ablation (11 settings)", loc="left", pad=8)

    for i, r in enumerate(ordered):
        ms = r["methods"]
        r_full = ms["V5-FixedR"]["recall_pct"]
        r_noc = ms["V5-FixedR-No-Conditional"]["recall_pct"]
        r_noc2 = ms["V5-FixedR-Strict-C1-Only"]["recall_pct"]
        lo = min(r_full, r_noc, r_noc2)
        hi = max(r_full, r_noc, r_noc2)
        ax_a.plot([lo, hi], [i, i], color=PALETTE["slate_light"], lw=2.0, solid_capstyle="round", zorder=2)
        ax_a.plot([r_noc, r_full], [i, i], color=PALETTE["navy_light"], lw=2.4, solid_capstyle="round", zorder=2.5)
        ax_a.scatter([r_noc], [i], marker="s", s=34, facecolor="white", edgecolor=PALETTE["ochre"], linewidth=1.2, zorder=5)
        ax_a.scatter([r_noc2], [i], marker="^", s=38, facecolor="white", edgecolor=PALETTE["teal"], linewidth=1.2, zorder=6)
        ax_a.scatter([r_full], [i], marker="o", s=44, facecolor=PALETTE["navy"], edgecolor="white", linewidth=0.5, zorder=7)

    ax_a.annotate(
        r"85%$\rightarrow$0%",
        xy=(1.5, 4.96),
        xytext=(24.0, 4.30),
        va="center",
        ha="center",
        fontsize=5.5,
        weight="normal",
        color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.55, shrinkA=1, shrinkB=2),
        zorder=9,
    )
    ax_a.annotate(
        r"20%$\rightarrow$0%",
        xy=(1.8, 9.94),
        xytext=(31.0, 9.32),
        va="center",
        ha="center",
        fontsize=5.5,
        weight="normal",
        color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.55, shrinkA=1, shrinkB=2),
        zorder=9,
    )

    ax_a.set_xlim(-5, 104)
    ax_a.set_xticks([0, 25, 50, 75, 100])
    ax_a.set_ylim(n_rows - 0.4, -0.6)
    ax_a.set_yticks(y_pos)
    ax_a.set_yticklabels([_row_label(r) for r in ordered], fontsize=6.2)
    ax_a.set_xlabel("Feasible-intervention recall (%)", fontsize=FONT["axis"])
    ax_a.tick_params(axis="y", length=0)

    add_panel_label(ax_b, "b", x=-0.04, y=1.05)
    ax_b.set_title("Active vs. 10-seed uniform", loc="left", pad=8)

    for i, r in enumerate(ordered):
        ms = r["methods"]
        r_act = ms["V5-FixedR"]["recall_pct"]
        u = ms["uniform"]
        u_mean = u["recall_pct"]
        u_lo = u["min_recall_pct"]
        u_hi = u["max_recall_pct"]
        u_harm = u["unsafe"]
        u_hard = u["hard"]

        ax_b.plot([u_lo, u_hi], [i, i], color=PALETTE["slate_light"], lw=4.2, solid_capstyle="round", zorder=2)
        ax_b.plot([u_lo, u_hi], [i, i], color=PALETTE["slate_mid"], lw=0.8, zorder=3)
        ax_b.scatter([u_mean], [i], marker="D", s=28, facecolor="white", edgecolor=PALETTE["slate"], linewidth=1.1, zorder=5)
        ax_b.scatter([r_act], [i], marker="o", s=46, facecolor=PALETTE["navy"], edgecolor="white", linewidth=0.5, zorder=7)

        if u_hard > 0:
            badge = f"{u_harm:.1f}h / {u_hard:.1f} hard"
        else:
            badge = f"{u_harm:.1f}h / 0 hard"
        ax_b.text(104.5, i, badge, ha="left", va="center", fontsize=5.6, color="#000000", weight="normal")

    ax_b.axvline(101.5, color=INK["rule"], lw=0.55, zorder=1)
    ax_b.text(104.5, -0.78, "Uniform risk", ha="left", va="bottom", fontsize=5.7, weight="normal", color="#000000")
    ax_b.text(104.5, 10.65, "Active: 0 hard", ha="left", va="top", fontsize=5.6, weight="normal", color="#000000")

    ax_b.set_xlim(-5, 140)
    ax_b.set_xticks([0, 25, 50, 75, 100])
    ax_b.set_xlabel("Feasible-intervention recall (%)", fontsize=FONT["axis"])
    ax_b.tick_params(axis="y", labelleft=False, length=0)
    ax_b.spines["left"].set_visible(False)

    lift_c = summary["full_minus_no_conditional"]["mean_recall_lift_pp"]
    lift_c2 = summary["full_minus_strict_c1"]["mean_recall_lift_pp"]
    lift_u = summary["full_minus_uniform"]["mean_recall_lift_pp"]
    handles = [
        Line2D([0], [0], marker="o", color="none", mfc=PALETTE["navy"], mec="white", ms=6.0, label="Full architecture (0 hard breaches)"),
        Line2D([0], [0], marker="s", color="none", mfc="white", mec=PALETTE["ochre"], mew=1.2, ms=5.5, label=f"No conditional (−{lift_c:.1f} pp avg)"),
        Line2D([0], [0], marker="^", color="none", mfc="white", mec=PALETTE["teal"], mew=1.2, ms=5.8, label=f"Strict C1 only (−{lift_c2:.1f} pp avg)"),
        Line2D([0], [0], color=PALETTE["slate_light"], lw=4.0, label="Uniform 10-seed [min, max]"),
        Line2D([0], [0], marker="D", color="none", mfc="white", mec=PALETTE["slate"], mew=1.1, ms=5.0, label=f"Uniform mean (−{lift_u:.1f} pp avg, 12 hard)"),
    ]
    fig.legend(
        handles=handles,
        loc="upper center",
        ncol=3,
        fontsize=6.0,
        columnspacing=1.1,
        handlelength=1.6,
        frameon=False,
        bbox_to_anchor=(0.54, 0.99),
    )

    save_figure_bundle(fig, HERE / "fig5_10_component_ablations_active")


# ---------------------------------------------------------------------------
# Figure 5-11: Hierarchical residual constraint usage (a),
#              signed low-rank kernel safety (b), and
#              online simulation query allocation across 7 budgets (c)
# ---------------------------------------------------------------------------

def plot_fig5_11(data: dict, legacy_solver: dict) -> None:
    apply_style()
    hier = data["hierarchical_uncertainty_usage"]["V5-FixedR"]["main_5d"]
    ke = legacy_solver["kernel_solver_efficiency"]
    st2_96 = next(x for x in ke["stage2_5d"] if x["bank"] == "fzm_p2_dev" and x["pool"] == 96)["methods"]
    st2_32 = next(x for x in ke["stage2_5d"] if x["bank"] == "fzm_p2_dev" and x["pool"] == 32)["methods"]
    v5_h = _load_csv(V5_DIR / "histories.csv")

    fig = plt.figure(figsize=figure_size("full", height_mm=86))
    gs = fig.add_gridspec(
        nrows=1,
        ncols=3,
        width_ratios=[1.16, 0.84, 1.12],
        left=0.105,
        right=0.985,
        top=0.825,
        bottom=0.225,
        wspace=0.40,
    )
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[0, 2])

    # ---- Panel a: Hierarchical residual constraint levels (5D main scenes) ----
    add_panel_label(ax_a, "a", x=-0.34, y=1.12)
    ax_a.set_title("Residual hierarchy (5D)", loc="left", pad=8)

    hier_rows = [
        ("Combined 5D\n(n = 112)", hier["combined_5d"]),
        ("Itaewon 5D\n(n = 52)", hier["itw_5d"]),
        ("Fuzimiao 5D\n(n = 60)", hier["fzm_5d"]),
    ]
    y_a = np.arange(len(hier_rows))
    bar_h = 0.54
    for i, (lbl, d) in enumerate(hier_rows):
        p_j = d["joint_fit_pct"]
        p_f = d["per_action_fixed_r_pct"]
        p_e = d["per_action_expanded_r_pct"]
        ax_a.barh(i, p_j, left=0, height=bar_h, color=FILL_PALETTE["navy"])
        ax_a.barh(i, p_f, left=p_j, height=bar_h, color=FILL_PALETTE["teal"])
        ax_a.barh(i, p_e, left=p_j + p_f, height=bar_h, color=FILL_PALETTE["crimson"])
        if p_j >= 18:
            ax_a.text(p_j / 2, i, f"{p_j:.0f}% ({d['joint_fit_count']})", ha="center", va="center", fontsize=5.8, weight="normal", color="white")
        if p_f >= 25:
            ax_a.text(p_j + p_f / 2, i, f"{p_f:.0f}% ({d['per_action_fixed_r_count']})", ha="center", va="center", fontsize=5.8, weight="normal", color="#000000")
        elif p_f >= 14:
            ax_a.text(p_j + p_f / 2, i, f"{p_f:.0f}%", ha="center", va="center", fontsize=5.7, weight="normal", color="#000000")
        elif p_f > 0:
            ax_a.text(101.8, i, f"{p_f:.0f}% ({d['per_action_fixed_r_count']})", ha="left", va="center", fontsize=5.6, weight="normal", color="#000000")
        if p_e > 0:
            ax_a.text(101.8, i, f"{p_e:.1f}% ({d['per_action_expanded_r_count']}H)", ha="left", va="center", fontsize=5.6, weight="normal", color="#000000")

    ax_a.set_yticks(y_a)
    ax_a.set_yticklabels([r[0] for r in hier_rows], fontsize=6.1, color="#000000")
    ax_a.set_xlim(0, 126)
    ax_a.set_xticks([0, 25, 50, 75, 100])
    ax_a.set_xlabel("Share of 5D decisions (%)", fontsize=FONT["axis"])
    ax_a.spines["left"].set_visible(False)
    ax_a.tick_params(axis="y", length=0)
    ax_a.legend(
        handles=[
            Patch(fc=FILL_PALETTE["navy"], label="Joint fit"),
            Patch(fc=FILL_PALETTE["teal"], label="Per-action (fixed R)"),
            Patch(fc=FILL_PALETTE["crimson"], label="Expanded hard-R"),
        ],
        loc="upper center",
        ncol=2,
        fontsize=5.5,
        columnspacing=0.8,
        handlelength=1.1,
        frameon=False,
        bbox_to_anchor=(0.45, -0.32),
    )

    # ---- Panel b: Signed low-rank kernel safety in 5D Fuzimiao rotations ----
    add_panel_label(ax_b, "b", x=-0.28, y=1.12)
    ax_b.set_title("Signed-kernel safety", loc="left", pad=8)

    k_items = [
        ("Full signed\nkernel", st2_32["A5"]["harm"], st2_96["A5"]["harm"]),
        ("No signed\nlow-rank", st2_32["A5-noLR"]["harm"], st2_96["A5-noLR"]["harm"]),
    ]
    x_k = np.arange(len(k_items))
    w_k = 0.34
    h32 = [k[1] for k in k_items]
    h96 = [k[2] for k in k_items]
    ax_b.bar(x_k - w_k / 2, h32, width=w_k, color=[PALETTE["navy_light"], PALETTE["ochre_light"]], edgecolor="none")
    ax_b.bar(x_k + w_k / 2, h96, width=w_k, color=[PALETTE["navy"], PALETTE["ochre"]], edgecolor="none")

    for xi, (v32, v96) in enumerate(zip(h32, h96)):
        ax_b.text(xi - w_k / 2, v32 + 0.14, str(v32), ha="center", va="bottom", fontsize=5.8, color="#000000", weight="normal")
        ax_b.text(xi + w_k / 2, v96 + 0.14, str(v96), ha="center", va="bottom", fontsize=5.8, color="#000000", weight="normal")

    ax_b.annotate(
        r"2$\rightarrow$5 (2.5$\times$)",
        xy=(1 + w_k / 2, 5.42),
        xytext=(0.45, 5.75),
        ha="center",
        va="center",
        fontsize=5.5,
        weight="normal",
        color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.6, shrinkA=1, shrinkB=2),
    )

    ax_b.set_xticks(x_k)
    ax_b.set_xticklabels([k[0] for k in k_items], fontsize=5.8)
    ax_b.set_xlim(-0.55, 1.55)
    ax_b.set_ylim(0, 6.4)
    ax_b.set_yticks([0, 2, 4, 6])
    ax_b.set_ylabel("Deteriorated executions", fontsize=FONT["axis"])
    ax_b.legend(
        handles=[
            Patch(fc=PALETTE["navy_light"], ec=PALETTE["navy"], lw=0.6, label="32-sc."),
            Patch(fc=PALETTE["navy"], label="96-sc."),
        ],
        loc="upper center",
        ncol=2,
        fontsize=5.5,
        columnspacing=0.9,
        handlelength=1.1,
        frameon=False,
        bbox_to_anchor=(0.50, -0.32),
    )

    # ---- Panel c: Online Query Decomposition across 7 budgets (n = 70) ----
    add_panel_label(ax_c, "c", x=-0.22, y=1.12)
    ax_c.set_title("Query budget allocation (n = 70)", loc="left", pad=8)

    x_b = np.arange(len(BUDGETS))
    srch_q, conf_q, save_q = [], [], []
    for b in BUDGETS:
        hs = [
            h for h in v5_h
            if h["variant"] == "V5" and h["track"] == "n15"
            and int(h["budget"]) == b and h["taxonomy"] == "Tax-S"
            and h["delivery"] == "含即时条件触发"
        ]
        tot = float(np.mean([float(h["queries_used"]) for h in hs]))
        cnf = float(np.mean([float(h["confirmation_queries"]) for h in hs]))
        srch_q.append(tot - cnf)
        conf_q.append(cnf)
        save_q.append(max(0.0, b - tot))

    w_q = 0.62
    ax_c.bar(x_b, srch_q, width=w_q, color=FILL_PALETTE["navy_soft"], label="Search")
    ax_c.bar(x_b, conf_q, bottom=srch_q, width=w_q, color=FILL_PALETTE["teal"], label="Confirmation")
    ax_c.bar(
        x_b, save_q, bottom=[s + c for s, c in zip(srch_q, conf_q)], width=w_q,
        color=FILL_PALETTE["slate_pale"], edgecolor=FILL_PALETTE["bar_edge"], lw=0.45, ls="--",
        label="Early-stop saved",
    )

    for xi, (s, c, b) in enumerate(zip(srch_q, conf_q, BUDGETS)):
        tot = s + c
        ax_c.text(
            xi, b + 1.8, f"{tot:.1f}", ha="center", va="bottom",
            fontsize=5.2, weight="normal", color="#000000",
        )
    ax_c.annotate(
        "−14.9% saved",
        xy=(6, 89.0), xytext=(3.45, 89.0), ha="center", va="center",
        fontsize=5.3, weight="normal", color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.6, shrinkA=1, shrinkB=3),
    )

    ax_c.set_xticks(x_b)
    ax_c.set_xticklabels([str(b) for b in BUDGETS], fontsize=5.9)
    ax_c.set_ylim(0, 114)
    ax_c.set_yticks([0, 24, 48, 72, 96])
    ax_c.set_xlabel("Nominal budget cap B", fontsize=FONT["axis"])
    ax_c.set_ylabel("Mean simulations / case", fontsize=FONT["axis"])
    ax_c.legend(
        loc="upper center",
        ncol=2,
        fontsize=5.3,
        columnspacing=0.8,
        handlelength=1.0,
        frameon=False,
        bbox_to_anchor=(0.48, -0.32),
    )

    save_figure_bundle(fig, HERE / "fig5_11_hierarchy_kernel_efficiency")


def main() -> None:
    data = json.loads(METRICS_JSON.read_text(encoding="utf-8"))
    legacy_solver = json.loads(LEGACY_SOLVER_JSON.read_text(encoding="utf-8"))
    plot_fig5_9_closed_loop()
    plot_fig5_10(data)
    plot_fig5_11(data, legacy_solver)
    print("Generated Figs. 5-9, 5-10, and 5-11 in:", HERE)


if __name__ == "__main__":
    main()
