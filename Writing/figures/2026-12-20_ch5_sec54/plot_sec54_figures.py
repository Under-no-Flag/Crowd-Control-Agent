"""Generate publication-grade Chapter 5 Section 5.4 figures (Figs. 5-7 and 5-8).

Reads exclusively from the audited zero-simulation V5 JSON
`Writing/figures/2026-12-20_ch5_sec54/sec54_v5_standardized_metrics.json` produced by
`crowd_control_agent.evaluation.paper_b_v5_mechanisms` (strictly 5D main scenes).
Follows the project Nature 2025/2026 figure specification and WCAG contrast gate.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from experiment_style import (  # noqa: E402
    FILL_PALETTE,
    FONT,
    INK,
    JOURNAL_FILL,
    JOURNAL_STROKE,
    PALETTE,
    add_panel_label,
    apply_style,
    figure_size,
    save_figure_bundle,
)

METRICS_JSON = HERE / "sec54_v5_standardized_metrics.json"


def _find_scan_block(blocks: list[dict], pool: int, level: float) -> dict:
    for b in blocks:
        if b["pool"] == pool and abs(float(b["level"]) - level) < 1e-6:
            return b
    raise KeyError((pool, level))


def _find_overview(blocks: list[dict], pool: int, axis: str, level: float) -> dict:
    for b in blocks:
        if b["pool"] == pool and b["axis"] == axis and abs(float(b["level"]) - level) < 1e-6:
            return b
    raise KeyError((pool, axis, level))


# ---------------------------------------------------------------------------
# Figure 5-7: Weighted net-saving scan (a) & peak-reduction efficiency (b)
# ---------------------------------------------------------------------------

def plot_fig5_7(data: dict) -> None:
    apply_style()
    w_scan = data["full_scans_5d"]["weighted_scan"]
    eff_list = data["cost_peak_efficiency_5d"]
    overview = data["main_5d_overview"]

    fig = plt.figure(figsize=figure_size("full", height_mm=72))
    gs = fig.add_gridspec(
        nrows=1,
        ncols=2,
        width_ratios=[1.14, 1.0],
        left=0.075,
        right=0.985,
        top=0.875,
        bottom=0.175,
        wspace=0.38,
    )
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])

    # ---- Panel a: Net cost saving (%) across 7 travel-time weights (pool=96) ----
    add_panel_label(ax_a, "a", x=-0.15, y=1.09)
    ax_a.set_title(r"Net cost saving vs. $\alpha$ (96-sc.)", loc="left", pad=6)

    alphas = [1.0, 0.5, 0.33, 0.25, 0.2, 0.1, 0.05]
    x_a = np.arange(len(alphas))

    ax_a.axhline(0.0, color=INK["zero"], lw=0.55, ls="--", zorder=1)

    specs_a = [
        ("V5", "PhysRes-Active (Ours)", JOURNAL_STROKE["blue"], "-", "o", 1.45, 4.0, 8),
        ("v2.2", "Single-Index SK", JOURNAL_STROKE["terracotta"], "--", "s", 1.20, 3.4, 5),
        ("v3-hier", "Single-Index Hier-RKHS", JOURNAL_STROKE["charcoal"], "-.", "^", 1.10, 3.3, 4),
    ]
    for mkey, lbl, col, ls, mk, lw, ms, zo in specs_a:
        ys = [_find_scan_block(w_scan, 96, a)["methods"][mkey]["saving_pct"] for a in alphas]
        ax_a.plot(
            x_a, ys, color=col, ls=ls, lw=lw, marker=mk, ms=ms,
            mfc=col, mec=col, mew=0.0, label=lbl, zorder=zo,
        )

    # Static + 1D-Rule (Verified) archived markers at alpha=1.00 and 0.10 (zero white halo)
    st_x = [0, 5]
    st_y = [_find_overview(overview, 96, "weighted", a)["methods"]["fixed-LOHO"]["saving_pct"] for a in (1.0, 0.1)]
    ax_a.scatter(
        st_x, st_y, marker="D", s=28, facecolor=JOURNAL_STROKE["sage"],
        edgecolor="none", lw=0.0, label="Static + 1D (Verified)", zorder=9,
    )

    ax_a.annotate(
        r"+1.9% ($\alpha = 0.25$)",
        xy=(3, _find_scan_block(w_scan, 96, 0.25)["methods"]["V5"]["saving_pct"]),
        xytext=(1.75, 14.5),
        ha="center",
        fontsize=5.6,
        weight="normal",
        color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.6, shrinkA=1, shrinkB=3),
        zorder=10,
    )
    ax_a.annotate(
        "+34.8%",
        xy=(6, _find_scan_block(w_scan, 96, 0.05)["methods"]["V5"]["saving_pct"]),
        xytext=(4.55, 34.5),
        ha="center",
        fontsize=5.6,
        weight="normal",
        color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.6, shrinkA=1, shrinkB=3),
        zorder=10,
    )
    ax_a.annotate(
        "+16.2% (4 hard)",
        xy=(5, st_y[1]),
        xytext=(5.25, 6.8),
        ha="center",
        fontsize=5.4,
        color="#000000",
        weight="normal",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.6, shrinkA=1, shrinkB=3),
        zorder=10,
    )

    ax_a.set_xticks(x_a)
    ax_a.set_xticklabels([f"{a:.2f}" for a in alphas], fontsize=FONT["tick"])
    ax_a.set_ylim(-16, 42)
    ax_a.set_xlabel(r"Travel-time weight $\alpha$ (vs. 1 s exposure)", fontsize=FONT["axis"])
    ax_a.set_ylabel("Total-ratio cost net saving (%)", fontsize=FONT["axis"])
    ax_a.legend(
        loc="upper left",
        fontsize=5.6,
        frameon=False,
        handlelength=1.7,
    )

    # ---- Panel b: Peak-reduction efficiency ratio g_m / c_m (pool=32 & 96) ----
    add_panel_label(ax_b, "b", x=-0.36, y=1.08)
    ax_b.set_title(r"Peak-reduction efficiency ($\alpha = 1$)", loc="left", pad=6)

    eff_32 = next(e for e in eff_list if e["pool"] == 32)["methods"]
    eff_96 = next(e for e in eff_list if e["pool"] == 96)["methods"]

    eff_items = [
        ("V5", "PhysRes-Active (Ours)"),
        ("A3a", "One-Shot Confirmation"),
        ("v3-hier", "Single-Index Hier-RKHS"),
        ("v2.2", "Single-Index SK"),
    ][::-1]

    y_b = np.arange(len(eff_items))
    h_b = 0.34
    for i, (mkey, lbl) in enumerate(eff_items):
        r32 = eff_32[mkey]["efficiency_ratio_pp_per_pct"] or 0.0
        r96 = eff_96[mkey]["efficiency_ratio_pp_per_pct"] or 0.0
        is_ours = mkey == "V5"
        c32 = JOURNAL_FILL["blue"] if is_ours else JOURNAL_FILL["blue_light"]
        c96 = JOURNAL_FILL["sage"] if is_ours else JOURNAL_FILL["slate_light"]
        ax_b.barh(i + h_b / 2, r32, height=h_b, color=c32, edgecolor="none", label="32-sc. pool" if i == len(eff_items) - 1 else None)
        ax_b.barh(i - h_b / 2, r96, height=h_b, color=c96, edgecolor="none", label="96-sc. pool" if i == len(eff_items) - 1 else None)
        ax_b.text(r32 + 0.05, i + h_b / 2, f"{r32:.2f}", ha="left", va="center", fontsize=5.8, weight="normal", color="#000000")
        if r96 > 0:
            ax_b.text(r96 + 0.05, i - h_b / 2, f"{r96:.2f}", ha="left", va="center", fontsize=5.8, weight="normal", color="#000000")
        else:
            ax_b.text(0.06, i - h_b / 2, "0 active", ha="left", va="center", fontsize=5.5, color="#000000", weight="normal")

    ax_b.set_yticks(y_b)
    ax_b.set_yticklabels([lbl for _, lbl in eff_items], fontsize=6.1, color="#000000")
    ax_b.set_xlim(0, 2.95)
    ax_b.set_xlabel("Peak exceedance gain per 1% cost (pp / %)", fontsize=FONT["axis"])
    ax_b.legend(
        loc="lower right",
        fontsize=5.8,
        frameon=False,
    )

    save_figure_bundle(fig, HERE / "fig5_7_multiobjective_overview")


# ---------------------------------------------------------------------------
# Figure 5-8: Epsilon-constraint frontiers (a), target-aware online
#             re-planning gain (b), and exposure-floor scan (c)
# ---------------------------------------------------------------------------

def plot_fig5_8(data: dict) -> None:
    apply_style()
    t_scan = data["full_scans_5d"]["time_cap_scan"]
    e_scan = data["full_scans_5d"]["exposure_floor_scan"]
    replan = data["replanning_vs_frozen"]
    overview = data["main_5d_overview"]

    fig = plt.figure(figsize=figure_size("full", height_mm=74))
    gs = fig.add_gridspec(
        nrows=1,
        ncols=3,
        width_ratios=[1.02, 1.12, 1.00],
        left=0.068,
        right=0.985,
        top=0.790,
        bottom=0.175,
        wspace=0.35,
    )
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[0, 2])

    # ---- Panel a: Delay-capped exposure reduction scan (L_T = 60..180 s, pool=96) ----
    add_panel_label(ax_a, "a", x=-0.20, y=1.13)
    ax_a.set_title("Exposure reduction vs. delay cap", loc="left", pad=6)

    caps = [60, 90, 105, 120, 150, 180]
    x_t = np.arange(len(caps))
    specs = [
        ("V5", "PhysRes-Active (Ours)", JOURNAL_STROKE["blue"], "-", "o", 1.45, 4.0, 8),
        ("v2.2", "Single-Index SK", JOURNAL_STROKE["terracotta"], "--", "s", 1.20, 3.4, 5),
        ("v3-hier", "Single-Index Hier-RKHS", JOURNAL_STROKE["charcoal"], "-.", "^", 1.10, 3.3, 4),
    ]
    for mkey, lbl, col, ls, mk, lw, ms, zo in specs:
        ys = [_find_scan_block(t_scan, 96, c)["methods"][mkey]["saved_E"] for c in caps]
        ax_a.plot(
            x_t, ys, color=col, ls=ls, lw=lw, marker=mk, ms=ms,
            mfc=col, mec=col, mew=0.0, label=lbl, zorder=zo,
        )

    st_tx = [3, 5]
    st_ty = [_find_overview(overview, 96, "time_cap", c)["methods"]["fixed-LOHO"]["saved_E"] for c in (120, 180)]
    ax_a.scatter(
        st_tx, st_ty, marker="D", s=28, facecolor=JOURNAL_STROKE["sage"],
        edgecolor="none", lw=0.0, label="Static + 1D (Verified)", zorder=9,
    )

    v5_e120 = _find_scan_block(t_scan, 96, 120)["methods"]["V5"]["saved_E"]
    ax_a.annotate(
        f"{v5_e120:.1f} vs. {st_ty[0]:.1f} s",
        xy=(3, v5_e120),
        xytext=(1.45, 22.8),
        ha="center",
        va="center",
        fontsize=5.5,
        weight="normal",
        color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.55, shrinkA=1, shrinkB=3),
        zorder=10,
    )
    ax_a.set_xticks(x_t)
    ax_a.set_xticklabels([str(c) for c in caps], fontsize=FONT["tick"])
    ax_a.set_ylim(-1.2, 27.5)
    ax_a.set_xlabel(r"Delay cap $L_T$ (s/ped)", fontsize=FONT["axis"])
    ax_a.set_ylabel("Mean exposure reduction (s/ped)", fontsize=FONT["axis"])

    # ---- Panel b: Target-aware online re-planning vs. frozen equal-weight decision ----
    add_panel_label(ax_b, "b", x=-0.20, y=1.13)
    ax_b.set_title(r"Online re-planning vs. frozen $\alpha = 1$", loc="left", pad=6)

    rp_caps = [90, 105, 120, 150, 180]
    x_rp = np.arange(len(rp_caps))
    w_rp = 0.36
    rp_rows = [
        next(r for r in replan if r["pool"] == 96 and r["axis"] == "time_cap" and r["method"] == "V5" and int(r["level"]) == c)
        for c in rp_caps
    ]
    fr_ok = [r["frozen_ok"] for r in rp_rows]
    rp_ok = [r["replanned_ok"] for r in rp_rows]

    ax_b.bar(x_rp - w_rp / 2, fr_ok, width=w_rp, color=JOURNAL_FILL["slate_light"], edgecolor="none", label=r"Frozen $\alpha=1$")
    ax_b.bar(x_rp + w_rp / 2, rp_ok, width=w_rp, color=JOURNAL_FILL["blue"], edgecolor="none", label="Re-planned")

    for i, r in enumerate(rp_rows):
        ax_b.text(i - w_rp / 2, r["frozen_ok"] + 10, str(r["frozen_ok"]), ha="center", va="bottom", fontsize=5.4, color="#000000", weight="normal")
        ax_b.text(i + w_rp / 2, r["replanned_ok"] + 10, str(r["replanned_ok"]), ha="center", va="bottom", fontsize=5.4, color="#000000", weight="normal")
        if r["frozen_over"] > 0:
            ax_b.text(
                i,
                max(r["frozen_ok"], r["replanned_ok"]) + 52,
                f"over:\n{r['frozen_over']}" + r"$\rightarrow$" + f"{r['replanned_over']}",
                ha="center",
                va="bottom",
                fontsize=5.1,
                color="#000000",
                weight="normal",
            )

    ax_b.set_xticks(x_rp)
    ax_b.set_xticklabels([f"{c}" for c in rp_caps], fontsize=FONT["tick"])
    ax_b.set_ylim(0, 680)
    ax_b.set_xlabel(r"Target delay cap $L_T$ (s/ped)", fontsize=FONT["axis"])
    ax_b.set_ylabel("Feasible hits (of 576)", fontsize=FONT["axis"])
    ax_b.legend(loc="upper left", fontsize=5.4, handlelength=1.1, frameon=False)

    # ---- Panel c: Exposure-floor scan across L_E = 5..30 s (pool=96) ----
    add_panel_label(ax_c, "c", x=-0.20, y=1.13)
    ax_c.set_title("Recall vs. exposure floor", loc="left", pad=6)

    floors = [5, 10, 15, 20, 25, 30]
    x_e = np.arange(len(floors))
    for mkey, lbl, col, ls, mk, lw, ms, zo in specs:
        ys = [_find_scan_block(e_scan, 96, f)["methods"][mkey]["recall_pct"] for f in floors]
        ax_c.plot(
            x_e, ys, color=col, ls=ls, lw=lw, marker=mk, ms=ms,
            mfc=col, mec=col, mew=0.0, zorder=zo,
        )

    sk_e20 = _find_overview(overview, 96, "exposure_floor", 20)["methods"]["v2.2-C12"]
    ax_c.scatter(
        [3], [sk_e20["recall_pct"]], marker="^", s=34,
        facecolor="white", edgecolor=JOURNAL_STROKE["terracotta"], lw=0.95,
        label="Tiered-SK (at 20 s)", zorder=9,
    )
    ax_c.annotate(
        "Tiered-SK\n(50.5% FPR)",
        xy=(3.05, sk_e20["recall_pct"]),
        xytext=(4.35, 88.0),
        ha="center",
        va="center",
        fontsize=5.3,
        color="#000000",
        weight="normal",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.55, shrinkA=1, shrinkB=3),
        zorder=10,
    )

    ax_c.set_xticks(x_e)
    ax_c.set_xticklabels([str(f) for f in floors], fontsize=FONT["tick"])
    ax_c.set_ylim(-5, 105)
    ax_c.set_xlabel(r"Exposure floor $L_E$ (s/ped)", fontsize=FONT["axis"])
    ax_c.set_ylabel("Feasible-intervention recall (%)", fontsize=FONT["axis"])

    handles_ac, labels_ac = ax_a.get_legend_handles_labels()
    handles_ac.append(
        Line2D(
            [0], [0], marker="^", color="none", mfc="white",
            mec=JOURNAL_STROKE["terracotta"], mew=0.95, ms=4.6, label="Tiered-SK (20 s)",
        )
    )
    labels_ac.append("Tiered-SK (20 s)")
    fig.legend(
        handles_ac,
        labels_ac,
        loc="upper center",
        ncol=5,
        fontsize=5.8,
        columnspacing=1.0,
        handlelength=1.6,
        frameon=False,
        bbox_to_anchor=(0.52, 0.992),
    )

    save_figure_bundle(fig, HERE / "fig5_8_epsilon_constraint_frontiers")


def main() -> None:
    data = json.loads(METRICS_JSON.read_text(encoding="utf-8"))
    plot_fig5_7(data)
    plot_fig5_8(data)
    print("Generated Figs. 5-7 and 5-8 in:", HERE)


if __name__ == "__main__":
    main()
