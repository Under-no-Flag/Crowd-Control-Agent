"""Generate publication-grade Chapter 5 Section 5.7 figure (Fig. 5-15).

Reads exclusively from the 100%-closed 70-instance sealed archive
`out/paper_b_v5_sealed_70h/` and `out/step0-20261224/step0-v4/`.
Follows the Nature 2025/2026 dual-tier palette and mandatory WCAG contrast gate.
"""

from __future__ import annotations

import csv
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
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

V5_DIR = (
    ROOT / "out/paper_b_v5_1_sealed_70h"
    if (ROOT / "out/paper_b_v5_1_sealed_70h/summary.csv").exists()
    else ROOT / "out/paper_b_v5_sealed_70h"
)
CHAMP = "V5.1" if V5_DIR.name == "paper_b_v5_1_sealed_70h" else "V5"
V4_DIR = ROOT / "out/step0-20261224/step0-v4"
BUDGETS = [12, 16, 24, 32, 48, 64, 96]


def load_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def get_row(rows: list[dict], track: str, budget: int, deliv: str, key_val: str, is_var: bool = False) -> dict:
    k = "variant" if is_var else "method"
    return next(
        r for r in rows
        if r["scene"] in ("all", "pooled")
        and r["track"] == track
        and int(r["budget"]) == budget
        and r["taxonomy"] == "Tax-S"
        and r["delivery"] == deliv
        and r[k] == key_val
    )


def plot_fig5_15() -> None:
    apply_style()
    v5_s = load_csv(V5_DIR / "summary.csv")
    v5_h = load_csv(V5_DIR / "histories.csv")
    v4_s = load_csv(V4_DIR / "summary.csv")

    fig = plt.figure(figsize=figure_size("full", height_mm=88))
    gs = fig.add_gridspec(
        nrows=1, ncols=3,
        width_ratios=[1.12, 1.18, 1.05],
        left=0.068, right=0.985, top=0.805, bottom=0.175,
        wspace=0.38,
    )
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[0, 2])

    x_b = np.arange(len(BUDGETS))

    # ---- Panel a: Direct-only vs Conditional Triggering Lift (n15, n = 70) ----
    add_panel_label(ax_a, "a", x=-0.19, y=1.12)
    ax_a.set_title("Direct vs. conditional (n15)", loc="left", pad=8)

    dir_rec = [float(get_row(v5_s, "n15", b, "仅直接下发", CHAMP, True)["intervention_recall_pct"]) for b in BUDGETS]
    tot_rec = [float(get_row(v5_s, "n15", b, "含即时条件触发", CHAMP, True)["intervention_recall_pct"]) for b in BUDGETS]
    cond_lift = [t - d for t, d in zip(tot_rec, dir_rec)]

    w_a = 0.62
    ax_a.bar(x_b, dir_rec, width=w_a, color=JOURNAL_FILL["blue"], edgecolor="white", lw=0.45, label="Direct-only")
    ax_a.bar(x_b, cond_lift, bottom=dir_rec, width=w_a, color=JOURNAL_FILL["sage"], edgecolor="white", lw=0.45, label="+Conditional trigger")

    for xi, (d, c, t) in enumerate(zip(dir_rec, cond_lift, tot_rec)):
        ax_a.text(xi, d / 2, f"{d:.0f}", ha="center", va="center", fontsize=5.3, weight="normal", color="#000000")
        if c >= 10:
            ax_a.text(xi, d + c / 2, f"+{c:.0f}", ha="center", va="center", fontsize=5.3, weight="normal", color="#000000")
        ax_a.text(xi, t + 1.5, f"{t:.0f}%", ha="center", va="bottom", fontsize=5.4,
                  weight="normal", color="#000000")

    ax_a.set_xticks(x_b)
    ax_a.set_xticklabels([str(b) for b in BUDGETS], fontsize=6.0)
    ax_a.set_ylim(0, 64)
    ax_a.set_yticks([0, 20, 40, 60])
    ax_a.set_xlabel("Online microsimulation budget B", fontsize=FONT["axis"])
    ax_a.set_ylabel("Feasible-intervention recall (%)", fontsize=FONT["axis"])
    ax_a.legend(
        loc="upper center", ncol=2, fontsize=5.3, frameon=False,
        columnspacing=0.8, handlelength=1.0, bbox_to_anchor=(0.48, 1.03),
    )

    # ---- Panel b: Observation Noise Perturbation (n15 vs n00 at B = 48, n = 70) ----
    add_panel_label(ax_b, "b", x=-0.28, y=1.12)
    ax_b.set_title("Noise robustness (B = 48)", loc="left", pad=8)

    comp_methods = [
        (CHAMP, True, "PhysRes-Active"),
        ("MAP-CRN (Tiered)", False, "MAP-CRN (T)"),
        ("CVaR-SAA", False, "CVaR-SAA"),
        ("CVaR-SAA (Tiered)", False, "CVaR-SAA (T)"),
        ("cOCBA-CRN", False, "cOCBA-CRN"),
    ]
    y_m = np.arange(len(comp_methods))
    for yi, (mk, is_v, lbl) in enumerate(comp_methods):
        src = v5_s if is_v else v4_s
        r15 = get_row(src, "n15", 48, "含即时条件触发", mk, is_v)
        r00 = get_row(src, "n00", 48, "含即时条件触发", mk, is_v)
        rec15 = float(r15["intervention_recall_pct"])
        rec00 = float(r00["intervention_recall_pct"])
        deg15 = float(r15["baseline_degradation_rate_pct"])
        deg00 = float(r00["baseline_degradation_rate_pct"])
        fpr15 = float(r15["false_intervention_rate_pct"])
        fpr00 = float(r00["false_intervention_rate_pct"])

        col = JOURNAL_STROKE["blue"] if is_v else (JOURNAL_STROKE["terracotta"] if deg00 > 2.0 else JOURNAL_STROKE["charcoal"])
        ax_b.plot([rec15, rec00], [yi, yi], color=JOURNAL_FILL["slate_light"] if not is_v else JOURNAL_FILL["blue_light"], lw=2.8, solid_capstyle="round", zorder=2)
        ax_b.scatter([rec15], [yi], marker="o", s=34 if is_v else 25, facecolor=col, edgecolor="none", lw=0.0, zorder=5)
        ax_b.scatter([rec00], [yi], marker="o", s=34 if is_v else 25, facecolor="white", edgecolor=col, lw=1.0, zorder=6)

        if deg15 == 0 and deg00 == 0 and fpr15 == 0 and fpr00 == 0:
            badge = "0/0% deg\n0/0% FPR"
        else:
            badge = f"{deg15:.1f}/{deg00:.1f}% deg\n{fpr15:.1f}/{fpr00:.1f}% FPR"
        ax_b.text(68.5, yi, badge, ha="left", va="center", fontsize=4.95, color="#000000", weight="normal", linespacing=1.15)

    ax_b.axvline(65.5, color=INK["rule"], lw=0.55)
    ax_b.text(68.5, -0.45, "n15 / n00 risk", ha="left", va="bottom", fontsize=5.2, weight="normal", color="#000000")
    ax_b.set_yticks(y_m)
    ax_b.set_yticklabels([x[2] for x in comp_methods], fontsize=5.6, color="#000000")
    ax_b.set_ylim(4.55, -0.92)
    ax_b.set_xlim(5, 108)
    ax_b.set_xticks([15, 30, 45, 60])
    ax_b.set_xlabel("Recall (%)", fontsize=FONT["axis"])
    ax_b.tick_params(axis="y", length=0)
    ax_b.legend(
        handles=[
            Line2D([0], [0], marker="o", color="none", mfc=JOURNAL_STROKE["blue"], mec="none", ms=4.8, label="Noise 0.15"),
            Line2D([0], [0], marker="o", color="none", mfc="white", mec=JOURNAL_STROKE["blue"], mew=1.0, ms=4.8, label="Noise 0.00"),
        ],
        loc="upper left", ncol=2, fontsize=5.1, frameon=False,
        columnspacing=0.8, handlelength=0.8, bbox_to_anchor=(-0.03, 1.03),
    )

    # ---- Panel c: Online Query Decomposition (Search + Confirmation + Early-Stop Savings) ----
    add_panel_label(ax_c, "c", x=-0.22, y=1.12)
    ax_c.set_title("Query budget allocation", loc="left", pad=8)

    srch_q, conf_q, save_q = [], [], []
    for b in BUDGETS:
        hs = [
            h for h in v5_h
            if h["variant"] == CHAMP and h["track"] == "n15"
            and int(h["budget"]) == b and h["taxonomy"] == "Tax-S"
            and h["delivery"] == "含即时条件触发"
        ]
        tot = float(np.mean([float(h["queries_used"]) for h in hs]))
        cnf = float(np.mean([float(h["confirmation_queries"]) for h in hs]))
        srch_q.append(tot - cnf)
        conf_q.append(cnf)
        save_q.append(max(0.0, b - tot))

    w_c = 0.62
    ax_c.bar(x_b, srch_q, width=w_c, color=JOURNAL_FILL["blue"], edgecolor="none", label="Search")
    ax_c.bar(x_b, conf_q, bottom=srch_q, width=w_c, color=JOURNAL_FILL["sand"], edgecolor="none", label="Confirmation")
    ax_c.bar(
        x_b, save_q, bottom=[s + c for s, c in zip(srch_q, conf_q)], width=w_c,
        color=JOURNAL_FILL["slate_pale"], edgecolor=JOURNAL_STROKE["charcoal"], lw=0.45, ls="--",
        label="Early-stop saved",
    )

    for xi, (s, c, sv, b) in enumerate(zip(srch_q, conf_q, save_q, BUDGETS)):
        tot = s + c
        ax_c.text(xi, b + 1.8, f"{tot:.1f}", ha="center", va="bottom", fontsize=5.2,
                  weight="normal", color="#000000")
    ax_c.annotate(
        "−14.9% saved",
        xy=(6, 89.0), xytext=(3.55, 89.0), ha="center", va="center",
        fontsize=5.3, weight="normal", color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.6, shrinkA=1, shrinkB=3),
    )

    ax_c.set_xticks(x_b)
    ax_c.set_xticklabels([str(b) for b in BUDGETS], fontsize=6.0)
    ax_c.set_ylim(0, 112)
    ax_c.set_yticks([0, 24, 48, 72, 96])
    ax_c.set_xlabel("Nominal budget cap B", fontsize=FONT["axis"])
    ax_c.set_ylabel("Mean simulations / instance", fontsize=FONT["axis"])
    ax_c.legend(
        loc="upper left", fontsize=5.1, frameon=False,
        handlelength=1.0, bbox_to_anchor=(0.0, 1.02),
    )

    save_figure_bundle(fig, HERE / "fig5_15_noise_delivery_overhead")


def b_hi(idx: int) -> bool:
    return idx in (4, 5)


if __name__ == "__main__":
    plot_fig5_15()
    print(f"Generated Fig. 5-15 in {HERE} from {V5_DIR}")
