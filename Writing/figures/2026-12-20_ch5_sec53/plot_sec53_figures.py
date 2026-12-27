"""Generate publication-grade Chapter 5 Section 5.3 figures (Figs. 5-5 and 5-6).

Reads exclusively from the 100%-closed 70-instance (Fuzimiao 24 + Itaewon 22 +
Lan Kwai Fong 24) audited archives (`out/paper_b_v5_sealed_70h/` or fallback
`out/step0-20261224/v5-champ-closed/` plus `out/step0-20261224/step0-v4/`).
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
from matplotlib.patches import Patch, Rectangle
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))

from experiment_style import (  # noqa: E402
    FILL_PALETTE,
    FONT,
    INK,
    NATURE_2025,
    add_panel_label,
    apply_style,
    figure_size,
    save_figure_bundle,
)

V5_DIR = (
    ROOT / "out/paper_b_v5_sealed_70h"
    if (ROOT / "out/paper_b_v5_sealed_70h/summary.csv").exists()
    else ROOT / "out/step0-20261224/v5-champ-closed"
)
V4_DIR = ROOT / "out/step0-20261224/step0-v4"
BUDGETS = [12, 16, 24, 32, 48, 64, 96]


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
# Figure 5-5 (file: fig5_4_main_comparison):
#   a: 70-instance Pareto frontier at B=48 (n15 Tax-S)
#   b: High-budget (B=48,64,96) mean Pareto frontier (n15 Tax-S)
#   c: All 25 opportunity instances x 7 budgets execution matrix (PhysRes-Active)
# ---------------------------------------------------------------------------

def plot_fig5_4(v4_idx: dict, v5_idx: dict, hist_rows: list[dict]) -> None:
    apply_style()

    fig = plt.figure(figsize=figure_size("full", height_mm=164))
    gs = fig.add_gridspec(
        nrows=2,
        ncols=2,
        width_ratios=[1.0, 1.0],
        height_ratios=[1.02, 1.18],
        left=0.075,
        right=0.985,
        top=0.950,
        bottom=0.080,
        wspace=0.28,
        hspace=0.38,
    )
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[1, :])
    pos_c = ax_c.get_position()
    ax_c.set_position([0.095, pos_c.y0, 0.985 - 0.095, pos_c.height])

    def get_metric(method: str, budget: int, key: str) -> float:
        if method == "V5":
            r = v5_idx[("pooled", "n15", budget, "Tax-S", "含即时条件触发", "V5")]
        else:
            r = v4_idx[("pooled", "n15", budget, "Tax-S", "含即时条件触发", method)]
        return fval(r[key])

    # ---- Shared scatter styling for Panels a & b ----
    method_specs = [
        # key, label, marker, color, hollow, size
        ("V5", "PhysRes-Active (Ours)", "*", NATURE_2025["navy"], False, 130),
        ("CVaR-SAA (Tiered)", "CVaR-SAA (Tiered)", "^", NATURE_2025["emerald"], True, 42),
        ("cOCBA-CRN", "cOCBA-CRN", "o", NATURE_2025["amber_text"], False, 36),
        ("Pure-cBO/SK", "Pure-cBO/SK & u0", "o", NATURE_2025["charcoal"], True, 32),
        ("CVaR-SAA", "CVaR-SAA", "s", NATURE_2025["vermilion"], False, 34),
        ("MAP-CRN (Tiered)", "MAP-CRN (Tiered)", "^", NATURE_2025["crimson"], True, 36),
        ("MAP-CRN", "MAP-CRN", "s", NATURE_2025["crimson"], False, 38),
        ("Macro-RMPC", "Macro-RMPC", "D", NATURE_2025["charcoal"], False, 32),
        ("Smoothed-Feedback", "Smoothed-Feedback", "s", FILL_PALETTE["crimson"], False, 36),
    ]

    # ---- Panel a: B = 48 Pareto Frontier (n = 70, n15, Tax-S) ----
    add_panel_label(ax_a, "a", x=-0.16, y=1.06)
    ax_a.set_title("Pareto frontier (B = 48, n = 70)", loc="left", pad=6)

    ax_a.axvline(0.0, color=INK["muted"], lw=0.65, ls="--", zorder=1)
    ax_a.axvspan(18.0, 75.0, color=INK["band"], alpha=0.90, zorder=0)
    ax_a.text(
        0.08, 97.0, "Zero degradation",
        ha="left", va="top", fontsize=5.7, color="#555555", weight="normal",
    )
    ax_a.text(
        39.0, 5.0, "High-risk region",
        ha="center", va="bottom", fontsize=5.6, color="#555555", weight="normal",
    )

    # Pareto frontier line at B=48: V5 -> MAP-CRN -> Smoothed-Feedback
    pf_a = [
        (get_metric("V5", 48, "baseline_degradation_rate_pct"), get_metric("V5", 48, "intervention_recall_pct")),
        (get_metric("MAP-CRN", 48, "baseline_degradation_rate_pct"), get_metric("MAP-CRN", 48, "intervention_recall_pct")),
        (get_metric("Smoothed-Feedback", 48, "baseline_degradation_rate_pct"), get_metric("Smoothed-Feedback", 48, "intervention_recall_pct")),
    ]
    ax_a.plot(
        [p[0] for p in pf_a], [p[1] for p in pf_a],
        color=NATURE_2025["navy"], lw=0.9, ls=":", alpha=0.75, zorder=2,
    )

    offsets_a = {
        "V5": (6, 3, "left", "PhysRes-Active"),
        "CVaR-SAA (Tiered)": (6, 0, "left", "CVaR-SAA (Tiered)"),
        "cOCBA-CRN": (6, -2, "left", "cOCBA-CRN"),
        "Pure-cBO/SK": (6, 2, "left", "Pure-cBO/SK & u0"),
        "CVaR-SAA": (6, -6, "left", "CVaR-SAA"),
        "MAP-CRN (Tiered)": (6, -3, "left", "MAP-CRN (Tiered)"),
        "MAP-CRN": (5, 7, "left", "MAP-CRN"),
        "Macro-RMPC": (-5, 7, "right", "Macro-RMPC"),
        "Smoothed-Feedback": (-6, 5, "right", "Smoothed-Feedback"),
    }
    for key, _, mk, col, hollow, sz in method_specs:
        x = get_metric(key, 48, "baseline_degradation_rate_pct")
        y = get_metric(key, 48, "intervention_recall_pct")
        fc = "white" if hollow else col
        ec = col if hollow else ("white" if key != "V5" else NATURE_2025["navy"])
        ax_a.scatter([x], [y], marker=mk, s=sz, facecolor=fc, edgecolor=ec, lw=0.9 if hollow else 0.5, zorder=8 if key == "V5" else 6)
        dx, dy, ha, txt = offsets_a[key]
        ax_a.annotate(
            txt, xy=(x, y), xytext=(dx, dy), textcoords="offset points",
            ha=ha, va="center", fontsize=5.5,
            weight="normal", color="#000000", zorder=9,
        )

    ax_a.set_xscale("symlog", linthresh=1.5, linscale=0.55)
    ax_a.set_xlim(-0.35, 72.0)
    ax_a.set_xticks([0, 1, 2, 5, 10, 25, 50])
    ax_a.set_xticklabels(["0", "1", "2", "5", "10", "25", "50"])
    ax_a.set_ylim(-5, 102)
    ax_a.set_xlabel("Baseline degradation rate (%)", fontsize=FONT["axis"])
    ax_a.set_ylabel("Feasible-intervention recall (%)", fontsize=FONT["axis"])

    # ---- Panel b: High-Budget Mean Frontier (B = 48, 64, 96; 210 runs/method) ----
    add_panel_label(ax_b, "b", x=-0.16, y=1.06)
    ax_b.set_title("High-budget frontier (B = 48–96)", loc="left", pad=6)

    hi_b = [48, 64, 96]

    def hi_mean(method: str, key: str) -> float:
        return float(np.mean([get_metric(method, b, key) for b in hi_b]))

    ax_b.axvline(0.0, color=INK["muted"], lw=0.65, ls="--", zorder=1)
    ax_b.axvspan(18.0, 75.0, color=INK["band"], alpha=0.90, zorder=0)

    vx = hi_mean("V5", "baseline_degradation_rate_pct")
    vy = hi_mean("V5", "intervention_recall_pct")
    ax_b.add_patch(
        Rectangle(
            (vx, -5.0), 72.0 - vx, vy + 5.0,
            facecolor=FILL_PALETTE["navy_tint"], alpha=0.22, edgecolor="none", zorder=0.5,
        )
    )
    ax_b.text(
        11.0, 8.0, "Dominated by\nPhysRes-Active",
        ha="center", va="bottom", fontsize=5.5, color="#555555", weight="normal",
    )

    pf_b = [
        (hi_mean("CVaR-SAA (Tiered)", "baseline_degradation_rate_pct"), hi_mean("CVaR-SAA (Tiered)", "intervention_recall_pct")),
        (vx, vy),
        (hi_mean("MAP-CRN", "baseline_degradation_rate_pct"), hi_mean("MAP-CRN", "intervention_recall_pct")),
        (hi_mean("Smoothed-Feedback", "baseline_degradation_rate_pct"), hi_mean("Smoothed-Feedback", "intervention_recall_pct")),
    ]
    ax_b.plot([p[0] for p in pf_b], [p[1] for p in pf_b], color=NATURE_2025["navy"], lw=0.9, ls=":", alpha=0.75, zorder=2)

    offsets_b = {
        "V5": (0, 11, "center", "PhysRes-Active"),
        "CVaR-SAA (Tiered)": (6, -4, "left", "CVaR-SAA (Tiered)"),
        "cOCBA-CRN": (6, 5, "left", "cOCBA-CRN"),
        "Pure-cBO/SK": (6, 2, "left", "Pure-cBO/SK & u0"),
        "CVaR-SAA": (6, -7, "left", "CVaR-SAA"),
        "MAP-CRN (Tiered)": (6, -1, "left", "MAP-CRN (Tiered)"),
        "MAP-CRN": (5, 7, "left", "MAP-CRN"),
        "Macro-RMPC": (-5, 7, "right", "Macro-RMPC"),
        "Smoothed-Feedback": (-6, 4, "right", "Smoothed-Feedback"),
    }
    for key, _, mk, col, hollow, sz in method_specs:
        x = hi_mean(key, "baseline_degradation_rate_pct")
        y = hi_mean(key, "intervention_recall_pct")
        fc = "white" if hollow else col
        ec = col if hollow else ("white" if key != "V5" else NATURE_2025["navy"])
        ax_b.scatter([x], [y], marker=mk, s=sz, facecolor=fc, edgecolor=ec, lw=0.9 if hollow else 0.5, zorder=8 if key == "V5" else 6)
        dx, dy, ha, txt = offsets_b[key]
        ax_b.annotate(
            txt, xy=(x, y), xytext=(dx, dy), textcoords="offset points",
            ha=ha, va="center", fontsize=5.5,
            weight="normal", color="#000000", zorder=9,
        )

    ax_b.set_xscale("symlog", linthresh=1.5, linscale=0.55)
    ax_b.set_xlim(-0.35, 72.0)
    ax_b.set_xticks([0, 1, 2, 5, 10, 25, 50])
    ax_b.set_xticklabels(["0", "1", "2", "5", "10", "25", "50"])
    ax_b.set_ylim(-5, 102)
    ax_b.set_xlabel("Mean baseline degradation rate (%)", fontsize=FONT["axis"])
    ax_b.set_ylabel("Mean recall across B = 48, 64, 96 (%)", fontsize=FONT["axis"])

    # ---- Panel c: All 25 opportunity instances x 7 budgets (PhysRes-Active, n15 Tax-S) ----
    add_panel_label(ax_c, "c", x=-0.088, y=1.08)
    ax_c.set_title("Opportunity execution across budgets (n = 25)", loc="left", pad=16)

    # Collect ordered 25 opportunity instances: FZM (10) | LKF (12) | ITW (3)
    h_lookup = {}
    opps_by_scene = {"fzm": set(), "lkf": set(), "itw": set()}
    for r in hist_rows:
        if r["variant"] == "V5" and r["track"] == "n15" and r["taxonomy"] == "Tax-S" and r["delivery"] == "含即时条件触发":
            h_lookup[(int(r["budget"]), r["history"])] = r
            if r["opportunity"] == "True":
                opps_by_scene[r["scene"]].add(r["history"])

    ordered_opps = (
        sorted(opps_by_scene["fzm"])
        + sorted(opps_by_scene["lkf"])
        + sorted(opps_by_scene["itw"])
    )
    n_fzm = len(opps_by_scene["fzm"])
    n_lkf = len(opps_by_scene["lkf"])
    n_itw = len(opps_by_scene["itw"])
    n_opps = len(ordered_opps)  # 25

    # X positions with subtle gaps between scenes and summary table on right
    col_x = []
    cur_x = 0.0
    for idx, h in enumerate(ordered_opps):
        if idx == n_fzm or idx == n_fzm + n_lkf:
            cur_x += 0.45
        col_x.append(cur_x)
        cur_x += 1.0
    sum_start = cur_x + 0.7

    # Scene group header bars
    groups = [
        (0, n_fzm - 1, f"Fuzimiao ({n_fzm}/24)", NATURE_2025["navy"]),
        (n_fzm, n_fzm + n_lkf - 1, f"Lan Kwai Fong ({n_lkf}/24)", NATURE_2025["emerald"]),
        (n_fzm + n_lkf, n_opps - 1, f"Itaewon ({n_itw}/22)", NATURE_2025["charcoal"]),
    ]
    for i0, i1, glbl, gcol in groups:
        x0, x1 = col_x[i0] + 0.06, col_x[i1] + 0.94
        ax_c.plot([x0, x1], [-0.30, -0.30], color=gcol, lw=1.2, clip_on=False)
        ax_c.text((x0 + x1) / 2, -0.45, glbl, ha="center", va="bottom", fontsize=5.8, weight="normal", color="#000000")

    # Summary column headers
    sum_cols = [("Rec", 0.0), ("Prec", 2.0), ("FPR", 3.9), ("Deg", 5.7), ("q", 7.3)]
    for sh, dx in sum_cols:
        ax_c.text(sum_start + dx + 0.75, -0.42, sh, ha="center", va="bottom", fontsize=5.8, weight="normal", color="#000000")

    for r_idx, b in enumerate(BUDGETS):
        for c_idx, h in enumerate(ordered_opps):
            rec = h_lookup[(b, h)]
            res = json.loads(rec["result"])
            acted = rec["action"] != "u0"
            grade = rec["grade"]
            trig = rec["triggered"] == "True"
            hit = res["intervention_recall_pct"] == 100.0
            deg = bool(res["baseline_degradation_rate_pct"] and res["baseline_degradation_rate_pct"] > 0)

            x0 = col_x[c_idx]
            if not acted:
                fc, ec, tc, sym = FILL_PALETTE["slate_pale"], "#e2e6e8", "#555555", "–"
            elif hit and grade == "C1" and not trig:
                fc, ec, tc, sym = FILL_PALETTE["navy"], FILL_PALETTE["navy"], "white", "1"
            elif hit and grade == "C1" and trig:
                fc, ec, tc, sym = FILL_PALETTE["navy_tint"], FILL_PALETTE["navy"], "#000000", "1"
            elif hit and grade == "C2":
                fc, ec, tc, sym = FILL_PALETTE["teal"], NATURE_2025["emerald"], "#000000", "2"
            elif deg:
                fc, ec, tc, sym = FILL_PALETTE["crimson"], FILL_PALETTE["crimson"], "white", "D"
            else:
                fc, ec, tc, sym = FILL_PALETTE["amber_tint"], NATURE_2025["amber_text"], "#000000", "×"

            ax_c.add_patch(
                Rectangle(
                    (x0 + 0.08, r_idx + 0.10), 0.84, 0.80,
                    facecolor=fc, edgecolor=ec, linewidth=0.70 if acted else 0.35, zorder=2,
                )
            )
            ax_c.text(
                x0 + 0.50, r_idx + 0.52, sym,
                ha="center", va="center", fontsize=5.6,
                weight="normal", color=tc, zorder=4,
            )

        # Right-hand 70-instance summary numbers
        srow = v5_idx[("pooled", "n15", b, "Tax-S", "含即时条件触发", "V5")]
        rec_p = fval(srow["intervention_recall_pct"])
        prec_p = fval(srow["intervention_precision_pct"])
        fpr_p = fval(srow["false_intervention_rate_pct"])
        deg_p = fval(srow["baseline_degradation_rate_pct"])
        q_p = fval(srow["mean_sim_queries"])
        vals = [
            f"{rec_p:.0f}%",
            f"{prec_p:.0f}%",
            f"{fpr_p:.1f}%",
            f"{deg_p:.1f}%",
            f"{q_p:.1f}",
        ]
        for txt, (_, dx) in zip(vals, sum_cols):
            ax_c.text(
                sum_start + dx + 0.75, r_idx + 0.52, txt,
                ha="center", va="center", fontsize=5.7,
                weight="normal", color="#000000",
            )

    ax_c.axvline(sum_start - 0.15, color=INK["rule"], lw=0.6)
    ax_c.set_xlim(-0.1, sum_start + 8.9)
    ax_c.set_ylim(len(BUDGETS) + 0.05, -0.75)
    ax_c.set_yticks(np.arange(len(BUDGETS)) + 0.50)
    ax_c.set_yticklabels([f"B = {b}" for b in BUDGETS], fontsize=6.2)

    # Clean short instance tick labels
    short_lbls = [h.split("-")[1] for h in ordered_opps]
    ax_c.set_xticks([x + 0.5 for x in col_x])
    ax_c.set_xticklabels(short_lbls, fontsize=5.1, rotation=55, ha="right")
    ax_c.tick_params(length=0)
    for sp in ax_c.spines.values():
        sp.set_visible(False)

    # Compact legend cleanly below Panel c
    leg_c = [
        Patch(fc=FILL_PALETTE["navy"], ec=FILL_PALETTE["navy"], label="1: Direct C1"),
        Patch(fc=FILL_PALETTE["navy_tint"], ec=FILL_PALETTE["navy"], lw=0.75, label="1: Cond. C1"),
        Patch(fc=FILL_PALETTE["teal"], ec=NATURE_2025["emerald"], lw=0.75, label="2: Feasible C2"),
        Patch(fc=FILL_PALETTE["amber_tint"], ec=NATURE_2025["amber_text"], lw=0.75, label="×: Non-degrading miss"),
        Patch(fc=FILL_PALETTE["crimson"], ec=FILL_PALETTE["crimson"], label="D: Degraded (2/175)"),
        Patch(fc=FILL_PALETTE["slate_pale"], ec="#d2d7d9", lw=0.5, label="–: Status Quo (0% FPR)"),
    ]
    ax_c.legend(
        handles=leg_c, loc="upper center", ncol=3, fontsize=5.6,
        columnspacing=1.1, handlelength=1.1, frameon=False, bbox_to_anchor=(0.46, -0.22),
    )

    save_figure_bundle(fig, HERE / "fig5_5_main_comparison")


# ---------------------------------------------------------------------------
# Figure 5-6 (file: fig5_6_robustness_budget_scaling):
#   a: Dual-stack budget scaling (n15 Tax-S):
#        upper: Intervention precision (%) across all active methods
#        lower: Feasible-intervention recall (%) among safety-gated methods
#   b: Noise-free (n00, 0% deg) & Strict Hard Taxonomy (Tax-H) scaling
#   c: Three-scene breakdown (Fuzimiao, Lan Kwai Fong, Itaewon)
# ---------------------------------------------------------------------------

def plot_fig5_5(v4_idx: dict, v5_idx: dict) -> None:
    apply_style()
    x_b = np.arange(len(BUDGETS))

    fig = plt.figure(figsize=figure_size("full", height_mm=150))
    gs_top = fig.add_gridspec(
        nrows=2, ncols=2,
        width_ratios=[1.12, 0.98],
        height_ratios=[0.98, 1.06],
        left=0.072, right=0.985, top=0.885, bottom=0.435,
        wspace=0.25, hspace=0.14,
    )
    gs_bot = fig.add_gridspec(
        nrows=1, ncols=3,
        width_ratios=[1.0, 1.15, 0.90],
        left=0.072, right=0.985, top=0.320, bottom=0.080,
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
                r = v5_idx[(scene, track, b, tax, "含即时条件触发", "V5")]
            else:
                r = v4_idx[(scene, track, b, tax, "含即时条件触发", method)]
            out.append(fval(r[key]))
        return out

    def draw_fpr_curve(ax, ys, fprs, col, ls, mk, lw, ms, zo, is_ours=False):
        ax.plot(x_b, ys, color=col, ls=ls, lw=lw, zorder=zo - 1)
        for xi, (yv, fpr) in enumerate(zip(ys, fprs)):
            if np.isnan(yv):
                continue
            zero_fpr = fpr <= 1e-6
            mfc = col if zero_fpr else "white"
            mec = "white" if (zero_fpr and is_ours) else col
            mew = 0.45 if (zero_fpr and is_ours) else (0.90 if not zero_fpr else 0.45)
            ax.plot(
                [xi], [yv], linestyle="none", marker=mk, ms=ms,
                mfc=mfc, mec=mec, mew=mew, zorder=zo,
            )

    # Shared method visual style for Panel a
    style_map = {
        "V5": ("PhysRes-Active (Ours)", NATURE_2025["navy"], "-", "o", 1.70, 4.5, 10),
        "CVaR-SAA (Tiered)": ("CVaR-SAA (Tiered)", NATURE_2025["emerald"], ":", "^", 1.30, 4.0, 7),
        "cOCBA-CRN": ("cOCBA-CRN", NATURE_2025["amber_text"], "-.", "D", 1.25, 3.6, 8),
        "Pure-cBO/SK": ("Pure-cBO/SK", NATURE_2025["charcoal"], ":", "x", 1.05, 3.5, 4),
        "CVaR-SAA": ("CVaR-SAA (unverified)", NATURE_2025["vermilion"], "--", "s", 1.15, 3.5, 5),
        "MAP-CRN (Tiered)": ("MAP-CRN (Tiered)", NATURE_2025["crimson"], (0, (3, 1.5)), "v", 1.10, 3.6, 6),
    }

    # ---- Panel a (upper): Precision (%) across all active methods (n15, Tax-S) ----
    add_panel_label(ax_a_top, "a", x=-0.145, y=1.13)
    ax_a_top.set_title("Precision & safety-gated recall (n15, Tax-S)", loc="left", pad=5)

    for ax_sub in (ax_a_top, ax_a_bot):
        ax_sub.axvspan(-0.45, 2.45, color=INK["band"], alpha=0.88, zorder=0)
        ax_sub.axvline(2.45, color=INK["rule"], lw=0.60, ls="--", zorder=1)

    ax_a_top.text(
        1.0, 108.5, "Tight B ≤ 24",
        ha="center", va="top", fontsize=5.2, weight="normal", color="#000000", zorder=2,
    )
    ax_a_top.text(
        4.5, 108.5, "Operational B ≥ 32",
        ha="center", va="top", fontsize=5.2, weight="normal", color="#000000", zorder=2,
    )

    for mkey in ("V5", "CVaR-SAA (Tiered)", "cOCBA-CRN", "CVaR-SAA", "MAP-CRN (Tiered)"):
        _, col, ls, mk, lw, ms, zo = style_map[mkey]
        ps = series("pooled", "n15", "Tax-S", mkey, "intervention_precision_pct")
        fprs = series("pooled", "n15", "Tax-S", mkey, "false_intervention_rate_pct")
        draw_fpr_curve(ax_a_top, ps, fprs, col, ls, mk, lw, ms, zo, is_ours=(mkey == "V5"))

    ax_a_top.set_ylim(46, 111)
    ax_a_top.set_yticks([50, 75, 100])
    ax_a_top.set_ylabel("Precision (%)", fontsize=FONT["axis"])
    ax_a_top.tick_params(axis="x", labelbottom=False)

    # ---- Panel a (lower): Recall (%) among safety-gated methods (n15, Tax-S) ----
    for mkey in ("V5", "CVaR-SAA (Tiered)", "cOCBA-CRN", "Pure-cBO/SK"):
        _, col, ls, mk, lw, ms, zo = style_map[mkey]
        rs = series("pooled", "n15", "Tax-S", mkey, "intervention_recall_pct")
        fprs = series("pooled", "n15", "Tax-S", mkey, "false_intervention_rate_pct")
        draw_fpr_curve(ax_a_bot, rs, fprs, col, ls, mk, lw, ms, zo, is_ours=(mkey == "V5"))

    ax_a_bot.text(
        1.0, 61.0, "Deg 4.3%",
        ha="center", va="bottom", fontsize=5.2, weight="normal", color="#000000", zorder=10,
    )
    ax_a_bot.annotate(
        "52.0%",
        xy=(5, 52.0), xytext=(5.0, 62.5), ha="center", va="bottom",
        fontsize=5.5, weight="normal", color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.55, shrinkA=1, shrinkB=3),
        zorder=10,
    )
    ax_a_bot.annotate(
        "20.0%",
        xy=(6, 20.0), xytext=(5.15, 7.5), ha="center", va="center",
        fontsize=5.5, weight="normal", color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.55, shrinkA=1, shrinkB=3),
        zorder=10,
    )

    ax_a_bot.set_xlim(-0.45, 6.45)
    ax_a_bot.set_xticks(x_b)
    ax_a_bot.set_xticklabels([str(b) for b in BUDGETS], fontsize=FONT["tick"])
    ax_a_bot.set_ylim(-5, 72)
    ax_a_bot.set_yticks([0, 20, 40, 60])
    ax_a_bot.set_xlabel("Online microsimulation budget B", fontsize=FONT["axis"])
    ax_a_bot.set_ylabel("Recall (%)", fontsize=FONT["axis"])

    # ---- Panel b: Noise-Free (n00) & Strict Hard Taxonomy (Tax-H) Scaling ----
    add_panel_label(ax_b, "b", x=-0.16, y=1.06)
    ax_b.set_title("Noise-free (n00) & strict Tax-H", loc="left", pad=5)

    # Shade tight-budget stress regime (B <= 24) to match Section 5.1.2
    ax_b.axvspan(-0.45, 2.45, color=INK["band"], alpha=0.88, zorder=0)
    ax_b.axvline(2.45, color=INK["rule"], lw=0.60, ls="--", zorder=1)
    ax_b.text(
        1.0, 69.5, "Tight B ≤ 24",
        ha="center", va="top", fontsize=5.2, weight="normal", color="#000000", zorder=2,
    )

    curves_b = [
        ("V5", "n15", "Tax-H", "PhysRes-Active (n15, Tax-H)", NATURE_2025["navy"], "-", "o", 1.65, 4.5, 9),
        ("V5", "n00", "Tax-S", "PhysRes-Active (n00, Tax-S)", NATURE_2025["sky"], "--", "s", 1.45, 4.1, 8),
        ("CVaR-SAA (Tiered)", "n00", "Tax-S", "CVaR-SAA Tiered (n00)", NATURE_2025["emerald"], ":", "^", 1.25, 3.9, 6),
        ("cOCBA-CRN", "n00", "Tax-S", "cOCBA-CRN (n00)", NATURE_2025["amber_text"], "-.", "D", 1.20, 3.5, 5),
    ]
    for mkey, trk, tax, lbl, col, ls, mk, lw, ms, zo in curves_b:
        ys = series("pooled", trk, tax, mkey, "intervention_recall_pct")
        fprs = series("pooled", trk, tax, mkey, "false_intervention_rate_pct")
        draw_fpr_curve(ax_b, ys, fprs, col, ls, mk, lw, ms, zo, is_ours=(mkey == "V5"))

    ax_b.text(
        0.98, 0.96, "n00: 0% deg, 0% FPR (490/490)",
        transform=ax_b.transAxes, ha="right", va="top", fontsize=5.3, weight="normal",
        color="#000000",
    )
    ax_b.annotate("56.5%", xy=(5, 56.5), xytext=(5.0, 61.5), ha="center", fontsize=5.5, weight="normal", color="#000000")
    ax_b.annotate(
        "52.0%", xy=(6, 52.0), xytext=(5.25, 36.5), ha="center", fontsize=5.5, weight="normal", color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.6, shrinkA=1, shrinkB=3),
    )

    ax_b.set_xlim(-0.45, 6.45)
    ax_b.set_xticks(x_b)
    ax_b.set_xticklabels([str(b) for b in BUDGETS], fontsize=FONT["tick"])
    ax_b.set_ylim(-4, 73)
    ax_b.set_yticks([0, 20, 40, 60])
    ax_b.set_xlabel("Online microsimulation budget B", fontsize=FONT["axis"])
    ax_b.set_ylabel("Feasible-intervention recall (%)", fontsize=FONT["axis"])
    leg_b = [
        Line2D([0], [0], color=col, ls=ls, lw=lw, marker=mk, ms=ms, mfc=col, mec="white" if mkey == "V5" else col, mew=0.45, label=lbl)
        for mkey, _, _, lbl, col, ls, mk, lw, ms, _ in curves_b
    ]
    ax_b.legend(handles=leg_b, loc="lower left", fontsize=5.15, frameon=False, handlelength=1.7)

    # ---- Panels c1, c2, c3: Three-Scene Breakdown at B = 32, 48, 64, 96 ----
    sub_b = [32, 48, 64, 96]
    xs = np.arange(len(sub_b))
    w = 0.25

    def sub_s(scene: str, track: str, method: str, key: str) -> list[float]:
        out = []
        for b in sub_b:
            r = v5_idx[(scene, track, b, "Tax-S", "含即时条件触发", "V5")] if method == "V5" else v4_idx[(scene, track, b, "Tax-S", "含即时条件触发", method)]
            out.append(fval(r[key]))
        return out

    # c1: Fuzimiao (n=24, 10 opps)
    add_panel_label(ax_c1, "c", x=-0.22, y=1.12)
    ax_c1.set_title("Fuzimiao (n = 24)", loc="left", pad=5)
    fzm_v5_15 = sub_s("fzm", "n15", "V5", "intervention_recall_pct")
    fzm_v5_00 = sub_s("fzm", "n00", "V5", "intervention_recall_pct")
    fzm_cv_15 = sub_s("fzm", "n15", "CVaR-SAA (Tiered)", "intervention_recall_pct")
    ax_c1.bar(xs - w, fzm_v5_15, width=w, color=FILL_PALETTE["navy"], label="Ours (n15)")
    ax_c1.bar(xs, fzm_v5_00, width=w, color=FILL_PALETTE["teal"], label="Ours (n00)")
    ax_c1.bar(xs + w, fzm_cv_15, width=w, color=FILL_PALETTE["slate_light"], edgecolor=FILL_PALETTE["bar_edge"], lw=0.4, label="CVaR-T (n15)")
    ax_c1.text(3, 92.0, "90%", ha="center", va="bottom", fontsize=5.5, weight="normal", color="#000000")
    ax_c1.set_xticks(xs)
    ax_c1.set_xticklabels([f"B{b}" for b in sub_b], fontsize=6.0)
    ax_c1.set_ylim(0, 126)
    ax_c1.set_yticks([0, 25, 50, 75, 100])
    ax_c1.set_ylabel("Recall (%)", fontsize=FONT["axis"])
    ax_c1.legend(loc="upper center", ncol=3, fontsize=4.9, frameon=False, handlelength=0.9, columnspacing=0.6, bbox_to_anchor=(0.50, 1.01))

    # c2: Lan Kwai Fong (n=24, 12 opps) — includes B5 Pretrained-DeepEns (+Verify)!
    ax_c2.set_title("Lan Kwai Fong (n = 24)", loc="left", pad=5)
    lkf_v5 = sub_s("lkf", "n15", "V5", "intervention_recall_pct")
    lkf_b5v = sub_s("lkf", "n15", "Pretrained-DeepEns (+Verify)", "intervention_recall_pct")
    lkf_cv = sub_s("lkf", "n15", "CVaR-SAA (Tiered)", "intervention_recall_pct")
    lkf_oc = sub_s("lkf", "n15", "cOCBA-CRN", "intervention_recall_pct")
    w2 = 0.20
    ax_c2.bar(xs - 1.5 * w2, lkf_v5, width=w2, color=FILL_PALETTE["navy"], label="Ours (n15)")
    ax_c2.bar(xs - 0.5 * w2, lkf_b5v, width=w2, color=FILL_PALETTE["teal"], label="DeepEns+Ver")
    ax_c2.bar(xs + 0.5 * w2, lkf_cv, width=w2, color=FILL_PALETTE["slate_light"], edgecolor=FILL_PALETTE["bar_edge"], lw=0.4, label="CVaR-T")
    ax_c2.bar(xs + 1.5 * w2, lkf_oc, width=w2, color=FILL_PALETTE["amber"], label="cOCBA")
    for xi, v in enumerate(lkf_v5):
        ax_c2.text(xi - 1.5 * w2, v + 2.0, f"{v:.0f}", ha="center", va="bottom", fontsize=5.3, weight="normal", color="#000000")
    ax_c2.set_xticks(xs)
    ax_c2.set_xticklabels([f"B{b}" for b in sub_b], fontsize=6.0)
    ax_c2.set_ylim(0, 76)
    ax_c2.set_ylabel("Recall (%)", fontsize=FONT["axis"])
    ax_c2.legend(loc="upper left", ncol=2, fontsize=5.0, frameon=False, handlelength=1.0, columnspacing=0.7)

    # c3: Itaewon (n=22, 3 opps) — Degradation & Safety Floor Comparison at B=48
    ax_c3.set_title("Itaewon (B = 48)", loc="left", pad=5)
    itw_methods = [
        ("V5", "Ours", FILL_PALETTE["navy"]),
        ("CVaR-SAA (Tiered)", "CVaR-T", FILL_PALETTE["teal"]),
        ("MAP-CRN", "MAP", FILL_PALETTE["amber"]),
        ("Macro-RMPC", "RMPC", FILL_PALETTE["crimson_soft"]),
        ("Smoothed-Feedback", "Feedback", FILL_PALETTE["crimson"]),
    ]
    y_i = np.arange(len(itw_methods))
    degs = []
    for mk, _, _ in itw_methods:
        r = v5_idx[("itw", "n15", 48, "Tax-S", "含即时条件触发", "V5")] if mk == "V5" else v4_idx[("itw", "n15", 48, "Tax-S", "含即时条件触发", mk)]
        degs.append(fval(r["baseline_degradation_rate_pct"]))
    for yi, ((mk, lbl, col), d) in enumerate(zip(itw_methods, degs)):
        ax_c3.barh(yi, max(d, 0.8 if d == 0 else d), height=0.56, color=col)
        ax_c3.text(
            d + 2.2, yi, f"{d:.1f}%",
            ha="left", va="center", fontsize=5.5,
            weight="normal", color="#000000",
        )
    ax_c3.set_yticks(y_i)
    ax_c3.set_yticklabels([x[1] for x in itw_methods], fontsize=5.7)
    ax_c3.invert_yaxis()
    ax_c3.set_xlim(0, 112)
    ax_c3.set_xticks([0, 25, 50, 75, 100])
    ax_c3.set_xlabel("Degradation rate (%)", fontsize=FONT["axis"])

    # Shared top legend: balanced 4x2 grid (6 methods + 2 FPR-marker semantics)
    leg_order = [
        "V5", "CVaR-SAA (Tiered)",
        "cOCBA-CRN", "Pure-cBO/SK",
        "CVaR-SAA", "MAP-CRN (Tiered)",
    ]
    leg_top = [
        Line2D(
            [0], [0],
            color=style_map[k][1], ls=style_map[k][2], lw=style_map[k][4],
            marker=style_map[k][3], ms=style_map[k][5],
            mfc=style_map[k][1], mec="white" if k == "V5" else style_map[k][1],
            mew=0.45, label=style_map[k][0],
        )
        for k in leg_order
    ] + [
        Line2D([0], [0], linestyle="none", marker="o", ms=4.2, mfc="#4d4d4d", mec="#4d4d4d", mew=0.6, label="Filled: 0% FPR"),
        Line2D([0], [0], linestyle="none", marker="o", ms=4.2, mfc="white", mec="#4d4d4d", mew=0.9, label="Open: FPR > 0%"),
    ]
    fig.legend(
        handles=leg_top, loc="upper center", ncol=4, fontsize=5.50,
        columnspacing=1.05, handlelength=1.7, frameon=False, bbox_to_anchor=(0.51, 0.992),
    )

    save_figure_bundle(fig, HERE / "fig5_6_robustness_budget_scaling")


def main() -> None:
    v4_s = load_csv(V4_DIR / "summary.csv")
    v5_s = load_csv(V5_DIR / "summary.csv")
    v5_h = load_csv(V5_DIR / "histories.csv")
    v4_idx = index_v4(v4_s)
    v5_idx = index_v5(v5_s)
    plot_fig5_4(v4_idx, v5_idx, v5_h)
    plot_fig5_5(v4_idx, v5_idx)
    print(f"Generated 70-instance Figs. 5-5 & 5-6 in {HERE} from {V5_DIR}")


if __name__ == "__main__":
    main()
