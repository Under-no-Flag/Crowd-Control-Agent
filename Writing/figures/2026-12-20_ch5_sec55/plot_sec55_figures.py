"""Generate publication-grade Chapter 5 Section 5.5 figures (Figs. 5-9, 5-10, and 5-11).

Reads strictly from audited zero-simulation archives:
- `out/paper_b_v5_1_sealed_70h/` (V5.1 & V5.1a 70-case closed-loop ablations),
- `out/paper_b_v5_sealed_70h/` (V5 single-rule ablation),
- `out/step0-20261224/step0-v4/summary.csv` (B=32 one-shot structural ablations),
- `Writing/figures/2026-12-20_ch5_sec55/sec55_v5_standardized_metrics.json` &
  `doc/record/assets/2026-12-19_双场景四项消融回放与评分.zip` (11 fixed-radius 5D
  rotation settings and per-seed 10-seed uniform scores),
- `Writing/figures/2026-12-20_ch5_sec55/sec55_standardized_metrics.json`
  (same calibrated-radius signed-kernel trade-off).

Follows the Nature 2025/2026 publication style and WCAG contrast rules.
"""

from __future__ import annotations

from collections import defaultdict
import csv
import io
import json
from pathlib import Path
from statistics import mean
import sys
import zipfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import matplotlib.patheffects as pe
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
    PALETTE,
    add_panel_label,
    apply_style,
    figure_size,
    save_figure_bundle,
)

METRICS_JSON = HERE / "sec55_v5_standardized_metrics.json"
LEGACY_SOLVER_JSON = HERE / "sec55_standardized_metrics.json"
UNIFORM_ZIP = ROOT / "doc/record/assets/2026-12-19_双场景四项消融回放与评分.zip"
V51_DIR = ROOT / "out/paper_b_v5_1_sealed_70h"
V5_DIR = ROOT / "out/paper_b_v5_sealed_70h"
V4_DIR = ROOT / "out/step0-20261224/step0-v4"
BUDGETS = [12, 16, 24, 32, 48, 64, 96]


def _load_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _f1_risk(ok: float, act: float, opp: float, deg: float, lam: float = 1.0) -> float:
    den = act + opp + lam * deg
    return 100.0 * 2.0 * ok / den if den > 0 else 0.0


def _counts_70h(
    hist_rows: list[dict],
    variant: str,
    delivery: str,
    budget: int,
    *,
    ref: bool = False,
) -> tuple[int, int, int, int]:
    sub = [
        r
        for r in hist_rows
        if r["variant"] == variant
        and r["track"] == "n15"
        and int(r["budget"]) == budget
        and r["taxonomy"] == "Tax-S"
        and r["delivery"] == delivery
    ]
    assert len(sub) == 70, f"Expected 70 rows, got {len(sub)}"
    ok = act = opp = deg = 0
    for r in sub:
        if r["opportunity"] == "True":
            opp += 1
        d = json.loads(r["reference" if ref else "result"])
        if r["reference_action" if ref else "action"] != "u0":
            act += 1
        if d["intervention_recall_pct"] == 100.0:
            ok += 1
        if d["baseline_degradation_rate_pct"] and d["baseline_degradation_rate_pct"] > 0:
            deg += 1
    return ok, act, opp, deg


# ---------------------------------------------------------------------------
# Figure 5-9:
#   a: 70-case x 7-budget closed-loop & delivery ablations (Risk-adjusted F1)
#   b: 70-case B = 32 one-shot structural ablations (all 8 rows, Risk-adjusted F1)
# ---------------------------------------------------------------------------


def plot_fig5_9_closed_loop() -> None:
    apply_style()
    h51 = _load_csv(V51_DIR / "histories.csv")
    h5 = _load_csv(V5_DIR / "histories.csv")
    v4_s = _load_csv(V4_DIR / "summary.csv")

    def f1_curve(rows: list[dict], var: str, deliv: str, ref: bool = False) -> list[float]:
        return [_f1_risk(*_counts_70h(rows, var, deliv, b, ref=ref)) for b in BUDGETS]

    y_full = f1_curve(h51, "V5.1", "含即时条件触发", False)
    y_single = f1_curve(h5, "V5", "含即时条件触发", False)
    y_nodead = f1_curve(h51, "V5.1a", "含即时条件触发", False)
    y_oneshot = f1_curve(h51, "V5.1", "含即时条件触发", True)
    y_direct = f1_curve(h51, "V5.1", "仅直接下发", False)

    fig = plt.figure(figsize=figure_size("full", height_mm=88))
    gs = fig.add_gridspec(
        nrows=1,
        ncols=2,
        width_ratios=[1.16, 1.04],
        left=0.068,
        right=0.985,
        top=0.770,
        bottom=0.145,
        wspace=0.44,
    )
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])

    # ---- Panel a: 7-budget risk-adjusted F1 trajectories (seamless markers, zero white halos) ----
    add_panel_label(ax_a, "a", x=-0.145, y=1.11)
    ax_a.set_title(r"Closed-loop & delivery ($n = 70$)", loc="left", pad=7)

    x_b = np.arange(len(BUDGETS))
    ax_a.fill_between(
        x_b,
        y_oneshot,
        y_full,
        where=[a >= b for a, b in zip(y_full, y_oneshot)],
        color=JOURNAL_FILL["blue_tint"],
        alpha=0.65,
        edgecolor="none",
        zorder=1,
    )
    ax_a.plot(
        x_b,
        y_full,
        color=JOURNAL_STROKE["blue"],
        ls="-",
        lw=1.55,
        marker="o",
        ms=4.1,
        mfc=JOURNAL_STROKE["blue"],
        mec=JOURNAL_STROKE["blue"],
        mew=0.0,
        label="PhysRes-Active (Full)",
        zorder=10,
    )
    ax_a.plot(
        x_b,
        y_single,
        color=JOURNAL_STROKE["steel"],
        ls="--",
        lw=1.20,
        marker="D",
        ms=3.3,
        mfc="white",
        mec=JOURNAL_STROKE["steel"],
        mew=0.85,
        label="Single-rule delivery",
        zorder=8,
    )
    ax_a.plot(
        x_b,
        y_nodead,
        color=JOURNAL_STROKE["ochre_dark"],
        ls="-.",
        lw=1.20,
        marker="v",
        ms=3.6,
        mfc=JOURNAL_STROKE["ochre_dark"],
        mec=JOURNAL_STROKE["ochre_dark"],
        mew=0.0,
        label="No dead-arm deprioritization",
        zorder=7,
    )
    ax_a.plot(
        x_b,
        y_oneshot,
        color=JOURNAL_STROKE["charcoal"],
        ls="--",
        lw=1.25,
        marker="^",
        ms=3.7,
        mfc=JOURNAL_STROKE["charcoal"],
        mec=JOURNAL_STROKE["charcoal"],
        mew=0.0,
        label="One-shot confirmation",
        zorder=6,
    )
    ax_a.plot(
        x_b,
        y_direct,
        color=JOURNAL_STROKE["sage"],
        ls=":",
        lw=1.25,
        marker="s",
        ms=3.5,
        mfc="white",
        mec=JOURNAL_STROKE["sage"],
        mew=0.85,
        label="Direct-only delivery",
        zorder=5,
    )

    ax_a.annotate(
        "+19.8 pp vs. one-shot\n(B = 64, p = 0.0313)",
        xy=(5, y_full[5]),
        xytext=(2.95, 70.8),
        ha="center",
        va="center",
        fontsize=5.4,
        weight="normal",
        color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.55, shrinkA=1, shrinkB=3),
        zorder=11,
    )
    ax_a.annotate(
        "Direct only: 27.6%",
        xy=(5, y_direct[5]),
        xytext=(4.65, 19.0),
        ha="center",
        va="center",
        fontsize=5.4,
        weight="normal",
        color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.55, shrinkA=1, shrinkB=3),
        zorder=11,
    )

    ax_a.set_xlim(-0.35, 6.35)
    ax_a.set_xticks(x_b)
    ax_a.set_xticklabels([str(b) for b in BUDGETS], fontsize=FONT["tick"])
    ax_a.set_ylim(12, 78)
    ax_a.set_yticks([20, 35, 50, 65])
    ax_a.set_xlabel(r"Online microsimulation budget $B$", fontsize=FONT["axis"])
    ax_a.set_ylabel("Risk-adjusted F1 (%)", fontsize=FONT["axis"])

    # ---- Panel b: B = 32 one-shot structural ablations (all 8 rows) ----
    add_panel_label(ax_b, "b", x=-0.42, y=1.11)
    ax_b.set_title(r"One-shot ablations ($B = 32$)", loc="left", pad=7)

    def v4_b32_stats(method: str) -> tuple[float, int, int, float | None]:
        r = next(
            x
            for x in v4_s
            if x["scene"] in ("all", "pooled")
            and x["track"] == "n15"
            and int(x["budget"]) == 32
            and x["taxonomy"] == "Tax-S"
            and x["delivery"] == "含即时条件触发"
            and x["method"] == method
        )
        rec = float(r["intervention_recall_pct"])
        prec = None if r["intervention_precision_pct"] == "" else float(r["intervention_precision_pct"])
        deg = round(float(r["baseline_degradation_rate_pct"]) * 70.0 / 100.0)
        ok = round(rec * 25.0 / 100.0)
        act = round(ok * 100.0 / prec) if (prec is not None and prec > 0) else 0
        return _f1_risk(ok, act, 25, deg), ok, act, prec

    ab_specs = [
        ("No signed low-rank", "PhysRes-Active (No Signed Low Rank)", JOURNAL_FILL["sand"]),
        ("One-shot reference", "PhysRes-Active", JOURNAL_FILL["blue"]),
        ("Fixed confirm. reserve", "PhysRes-Active (Fixed-Reserve)", JOURNAL_FILL["slate"]),
        ("Fixed candidate action", "PhysRes-Active (Fixed Action)", JOURNAL_FILL["slate"]),
        ("Strict C1 only", "PhysRes-Active (C1 Only)", JOURNAL_FILL["sage"]),
        ("No physical prior", "PhysRes-Active (No Physical Prior)", JOURNAL_FILL["sand_tint"]),
        ("Two-rep confirmation", "PhysRes-Active (Two Confirmations)", JOURNAL_FILL["rose_soft"]),
        ("No hierarchical relax.", "PhysRes-Active (Joint Screening)", JOURNAL_FILL["rose"]),
    ][::-1]

    ref_f1, _, _, _ = v4_b32_stats("PhysRes-Active")
    ax_b.axvline(ref_f1, color=INK["zero"], lw=0.60, ls="--", zorder=1)

    y_ab = np.arange(len(ab_specs))
    for yi, (lbl, mkey, col) in enumerate(ab_specs):
        f1v, ok, act, prec = v4_b32_stats(mkey)
        ec = JOURNAL_STROKE["ochre_dark"] if mkey == "PhysRes-Active (No Physical Prior)" else "none"
        lw_b = 0.45 if ec != "none" else 0.0
        ax_b.barh(yi, max(f1v, 0.9 if f1v == 0 else f1v), height=0.64, color=col, edgecolor=ec, lw=lw_b, zorder=3)
        if prec is not None and prec < 99.9:
            txt = f"{f1v:.1f}% ({ok}/25, P={prec:.0f}%)"
        else:
            txt = f"{f1v:.1f}% ({ok}/25)"
        ax_b.text(
            59.0,
            yi,
            txt,
            ha="left",
            va="center",
            fontsize=5.45,
            weight="normal",
            color="#000000",
            zorder=6,
        )

    ax_b.set_yticks(y_ab)
    ax_b.set_yticklabels([x[0] for x in ab_specs], fontsize=5.75, color="#000000")
    ax_b.set_xlim(0, 88)
    ax_b.set_xticks([0, 20, 40, 60])
    ax_b.set_xlabel("Risk-adjusted F1 (%)", fontsize=FONT["axis"])

    h_a, l_a = ax_a.get_legend_handles_labels()
    fig.legend(
        h_a,
        l_a,
        loc="upper center",
        ncol=3,
        fontsize=5.65,
        columnspacing=1.1,
        handlelength=1.7,
        frameon=False,
        bbox_to_anchor=(0.50, 0.992),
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


def _load_uniform_per_seed_f1(settings: list[dict]) -> dict[tuple, tuple[float, float, float]]:
    with zipfile.ZipFile(UNIFORM_ZIP) as zf:
        rows = list(
            csv.DictReader(io.StringIO(zf.read("scored/random_seeds.csv").decode("utf-8-sig")))
        )
    by_key = defaultdict(list)
    for r in rows:
        k = (r["bank"], int(r["n"]), int(r["confirm"]), r["axis"], str(r["level"]))
        by_key[k].append(r)

    out = {}
    for s in settings:
        k = (s["bank"], s["pool"], s["confirm"], s["axis"], str(s["level"]))
        opp = s["opportunities"]
        rs = by_key.get(k, [])
        if not rs:
            for bk in by_key:
                if bk[:4] == k[:4] and abs(float(bk[4]) - float(k[4])) < 1e-9:
                    rs = by_key[bk]
                    break
        assert len(rs) == 10, f"Expected 10 uniform seeds for {k}, got {len(rs)}"
        f1s = [_f1_risk(float(r["hit"]), float(r["acted"]), opp, float(r["unsafe"])) for r in rs]
        out[k] = (min(f1s), mean(f1s), max(f1s))
    return out


# ---------------------------------------------------------------------------
# Figure 5-10: Shared-row 11-setting fixed-radius (R0 = 2) 5D ablations
#              unified on Risk-adjusted F1 (%)
# ---------------------------------------------------------------------------


def plot_fig5_10(data: dict) -> None:
    apply_style()
    settings = data["component_ablations_5d"]["settings"]
    unif_f1 = _load_uniform_per_seed_f1(settings)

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

    fig = plt.figure(figsize=figure_size("full", height_mm=104))
    gs = fig.add_gridspec(
        nrows=1,
        ncols=2,
        width_ratios=[1.0, 1.24],
        left=0.165,
        right=0.985,
        top=0.805,
        bottom=0.120,
        wspace=0.08,
    )
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1], sharey=ax_a)

    for ax in (ax_a, ax_b):
        ax.axhline(4.5, color=INK["rule"], lw=0.60, ls="--", zorder=1)
        ax.axhline(9.5, color=INK["rule"], lw=0.60, ls="--", zorder=1)

    add_panel_label(ax_a, "a", x=-0.34, y=1.06)
    ax_a.set_title(r"Component ablation ($R_0 = 2$)", loc="left", pad=7)

    d_c, d_c2, d_u = [], [], []
    for i, r in enumerate(ordered):
        opp = r["opportunities"]
        ms = r["methods"]
        f_full = _f1_risk(ms["V5-FixedR"]["hit"], ms["V5-FixedR"]["acted"], opp, ms["V5-FixedR"]["unsafe"])
        f_noc = _f1_risk(
            ms["V5-FixedR-No-Conditional"]["hit"],
            ms["V5-FixedR-No-Conditional"]["acted"],
            opp,
            ms["V5-FixedR-No-Conditional"]["unsafe"],
        )
        f_c1 = _f1_risk(
            ms["V5-FixedR-Strict-C1-Only"]["hit"],
            ms["V5-FixedR-Strict-C1-Only"]["acted"],
            opp,
            ms["V5-FixedR-Strict-C1-Only"]["unsafe"],
        )
        d_c.append(f_full - f_noc)
        d_c2.append(f_full - f_c1)

        lo = min(f_full, f_noc, f_c1)
        hi = max(f_full, f_noc, f_c1)
        ax_a.plot([lo, hi], [i, i], color=JOURNAL_FILL["slate_light"], lw=2.0, solid_capstyle="round", zorder=2)
        ax_a.plot([f_noc, f_full], [i, i], color=JOURNAL_FILL["blue_light"], lw=2.3, solid_capstyle="round", zorder=2.5)
        ax_a.scatter([f_noc], [i], marker="s", s=28, facecolor="white", edgecolor=JOURNAL_STROKE["terracotta"], linewidth=1.0, zorder=5)
        ax_a.scatter([f_c1], [i], marker="^", s=32, facecolor="white", edgecolor=JOURNAL_STROKE["sage"], linewidth=1.0, zorder=6)
        ax_a.scatter([f_full], [i], marker="o", s=36, facecolor=JOURNAL_STROKE["blue"], edgecolor="none", linewidth=0.0, zorder=7)

    # Highlight collapse points AND the reverse C1 case transparently
    ax_a.annotate(
        r"90%$\rightarrow$0%",
        xy=(1.5, 4.96),
        xytext=(24.0, 4.30),
        va="center",
        ha="center",
        fontsize=5.4,
        weight="normal",
        color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.55, shrinkA=1, shrinkB=2),
        zorder=9,
    )
    ax_a.annotate(
        r"33%$\rightarrow$0%",
        xy=(1.8, 9.94),
        xytext=(29.0, 9.32),
        va="center",
        ha="center",
        fontsize=5.4,
        weight="normal",
        color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.55, shrinkA=1, shrinkB=2),
        zorder=9,
    )
    ax_a.annotate(
        "C1: 91%",
        xy=(91.2, 2.94),
        xytext=(96.5, 2.30),
        va="center",
        ha="center",
        fontsize=5.2,
        weight="normal",
        color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.50, shrinkA=1, shrinkB=2),
        zorder=9,
    )

    ax_a.set_xlim(-5, 106)
    ax_a.set_xticks([0, 25, 50, 75, 100])
    ax_a.set_ylim(n_rows - 0.4, -0.6)
    ax_a.set_yticks(y_pos)
    ax_a.set_yticklabels([_row_label(r) for r in ordered], fontsize=6.2)
    ax_a.set_xlabel("Risk-adjusted F1 (%)", fontsize=FONT["axis"])
    ax_a.tick_params(axis="y", length=0)

    add_panel_label(ax_b, "b", x=-0.04, y=1.05)
    ax_b.set_title(r"Active vs. 10-seed uniform ($R_0 = 2$)", loc="left", pad=8)

    for i, r in enumerate(ordered):
        opp = r["opportunities"]
        ms = r["methods"]
        f_act = _f1_risk(ms["V5-FixedR"]["hit"], ms["V5-FixedR"]["acted"], opp, ms["V5-FixedR"]["unsafe"])
        k = (r["bank"], r["pool"], r["confirm"], r["axis"], str(r["level"]))
        u_lo, u_mean, u_hi = unif_f1[k]
        d_u.append(f_act - u_mean)

        u = ms["uniform"]
        u_deg = u["unsafe"]
        u_hard = u["hard"]

        ax_b.plot([u_lo, u_hi], [i, i], color=JOURNAL_FILL["slate_light"], lw=4.0, solid_capstyle="round", zorder=2)
        ax_b.plot([u_lo, u_hi], [i, i], color="#7d858c", lw=0.75, zorder=3)
        ax_b.scatter([u_mean], [i], marker="D", s=24, facecolor="white", edgecolor=JOURNAL_STROKE["charcoal"], linewidth=0.95, zorder=5)
        ax_b.scatter([f_act], [i], marker="o", s=38, facecolor=JOURNAL_STROKE["blue"], edgecolor="none", linewidth=0.0, zorder=7)

        badge = f"{u_deg:.1f} deg / {u_hard:.1f} hard" if u_hard > 0 else f"{u_deg:.1f} deg / 0 hard"
        ax_b.text(104.5, i, badge, ha="left", va="center", fontsize=5.35, color="#000000", weight="normal")

    ax_b.axvline(101.5, color=INK["rule"], lw=0.55, zorder=1)
    ax_b.text(104.5, -0.78, "Uniform mean risk", ha="left", va="bottom", fontsize=5.45, weight="normal", color="#000000")

    ax_b.set_xlim(-5, 149)
    ax_b.set_xticks([0, 25, 50, 75, 100])
    ax_b.set_xlabel("Risk-adjusted F1 (%)", fontsize=FONT["axis"])
    ax_b.tick_params(axis="y", labelleft=False, length=0)
    ax_b.spines["left"].set_visible(False)

    lift_c = mean(d_c)
    lift_c2 = mean(d_c2)
    lift_u = mean(d_u)
    handles = [
        Line2D([0], [0], marker="o", color="none", mfc=JOURNAL_STROKE["blue"], mec="none", ms=5.5, label=r"Full ($R_0 = 2$, 0 hard)"),
        Line2D([0], [0], marker="s", color="none", mfc="white", mec=JOURNAL_STROKE["terracotta"], mew=1.0, ms=5.2, label=f"No conditional (−{lift_c:.1f} pp avg)"),
        Line2D([0], [0], marker="^", color="none", mfc="white", mec=JOURNAL_STROKE["sage"], mew=1.0, ms=5.4, label=f"Strict C1 only (−{lift_c2:.1f} pp avg)"),
        Line2D([0], [0], color=JOURNAL_FILL["slate_light"], lw=4.0, label="Uniform 10-seed [min, max]"),
        Line2D([0], [0], marker="D", color="none", mfc="white", mec=JOURNAL_STROKE["charcoal"], mew=0.95, ms=4.8, label=f"Uniform mean (−{lift_u:.1f} pp avg, 12 hard)"),
    ]
    fig.legend(
        handles=handles,
        loc="upper center",
        ncol=3,
        fontsize=5.85,
        columnspacing=1.1,
        handlelength=1.6,
        frameon=False,
        bbox_to_anchor=(0.54, 0.99),
    )

    save_figure_bundle(fig, HERE / "fig5_10_component_ablations_active")


# ---------------------------------------------------------------------------
# Figure 5-11: Hierarchical residual constraint usage (a),
#              same-radius signed-kernel hits vs. deteriorations trade-off (b),
#              and online simulation query allocation across 7 budgets (c)
# ---------------------------------------------------------------------------


def plot_fig5_11(data: dict, legacy_solver: dict) -> None:
    apply_style()
    hier = data["hierarchical_uncertainty_usage"]["V5-FixedR"]["main_5d"]
    ke = legacy_solver["kernel_solver_efficiency"]
    st2_96 = next(x for x in ke["stage2_5d"] if x["bank"] == "fzm_p2_dev" and x["pool"] == 96)["methods"]
    st2_32 = next(x for x in ke["stage2_5d"] if x["bank"] == "fzm_p2_dev" and x["pool"] == 32)["methods"]
    v51_h = _load_csv(V51_DIR / "histories.csv")

    fig = plt.figure(figsize=figure_size("full", height_mm=80))
    gs = fig.add_gridspec(
        nrows=1,
        ncols=3,
        width_ratios=[1.12, 0.96, 1.12],
        left=0.100,
        right=0.985,
        top=0.830,
        bottom=0.240,
        wspace=0.40,
    )
    ax_a = fig.add_subplot(gs[0, 0])
    gs_b = gs[0, 1].subgridspec(nrows=2, ncols=1, height_ratios=[1.0, 1.0], hspace=0.28)
    ax_b_top = fig.add_subplot(gs_b[0, 0])
    ax_b_bot = fig.add_subplot(gs_b[1, 0], sharex=ax_b_top)
    ax_c = fig.add_subplot(gs[0, 2])

    # ---- Panel a: Hierarchical residual constraint levels (100% pure-black text, zero white text) ----
    add_panel_label(ax_a, "a", x=-0.34, y=1.13)
    ax_a.set_title(r"Residual hierarchy ($R_0 = 2$)", loc="left", pad=7)

    hier_rows = [
        ("Combined 5D\n(n = 112)", hier["combined_5d"]),
        ("Itaewon 5D\n(n = 52)", hier["itw_5d"]),
        ("Fuzimiao 5D\n(n = 60)", hier["fzm_5d"]),
    ]
    y_a = np.arange(len(hier_rows))
    bar_h = 0.62
    for i, (_, d) in enumerate(hier_rows):
        p_j = d["joint_fit_pct"]
        p_f = d["per_action_fixed_r_pct"]
        p_e = d["per_action_expanded_r_pct"]
        ax_a.barh(i, p_j, left=0, height=bar_h, color=JOURNAL_FILL["blue"], edgecolor="white", lw=0.45)
        ax_a.barh(i, p_f, left=p_j, height=bar_h, color=JOURNAL_FILL["sage"], edgecolor="white", lw=0.45)
        ax_a.barh(i, p_e, left=p_j + p_f, height=bar_h, color=JOURNAL_FILL["rose"], edgecolor="white", lw=0.45)
        if p_j >= 18:
            ax_a.text(p_j / 2, i, f"{p_j:.0f}% ({d['joint_fit_count']})", ha="center", va="center", fontsize=5.7, weight="normal", color="#000000")
        if p_f >= 25:
            ax_a.text(p_j + p_f / 2, i, f"{p_f:.0f}% ({d['per_action_fixed_r_count']})", ha="center", va="center", fontsize=5.7, weight="normal", color="#000000")
        elif p_f >= 14:
            ax_a.text(p_j + p_f / 2, i, f"{p_f:.0f}%", ha="center", va="center", fontsize=5.6, weight="normal", color="#000000")
        if p_e > 0:
            ax_a.text(101.8, i, f"{p_e:.1f}% ({d['per_action_expanded_r_count']}H)", ha="left", va="center", fontsize=5.5, weight="normal", color="#000000")

    ax_a.set_yticks(y_a)
    ax_a.set_yticklabels([r[0] for r in hier_rows], fontsize=6.0, color="#000000")
    ax_a.set_xlim(0, 128)
    ax_a.set_ylim(-0.52, len(hier_rows) - 0.48)
    ax_a.set_xticks([0, 25, 50, 75, 100])
    ax_a.set_xlabel("Share of 5D decisions (%)", fontsize=FONT["axis"])
    ax_a.spines["left"].set_visible(False)
    ax_a.tick_params(axis="y", length=0)
    ax_a.legend(
        handles=[
            Patch(fc=JOURNAL_FILL["blue"], ec="none", label="Joint fit"),
            Patch(fc=JOURNAL_FILL["sage"], ec="none", label="Per-action (fixed R)"),
            Patch(fc=JOURNAL_FILL["rose"], ec="none", label="Expanded hard-R"),
        ],
        loc="upper center",
        ncol=2,
        fontsize=5.4,
        columnspacing=0.8,
        handlelength=1.05,
        frameon=False,
        bbox_to_anchor=(0.45, -0.34),
    )

    # ---- Panel b: Same calibrated-radius signed-kernel trade-off (A5 vs A5-noLR) ----
    add_panel_label(ax_b_top, "b", x=-0.30, y=1.30)
    ax_b_top.set_title(r"Signed kernel (calib. $R_0$)", loc="left", pad=7)

    x_k = np.arange(2)
    w_k = 0.34
    hits_full = [st2_32["A5"]["ok"], st2_96["A5"]["ok"]]
    hits_nolr = [st2_32["A5-noLR"]["ok"], st2_96["A5-noLR"]["ok"]]
    deg_full = [st2_32["A5"]["harm"], st2_96["A5"]["harm"]]
    deg_nolr = [st2_32["A5-noLR"]["harm"], st2_96["A5-noLR"]["harm"]]

    ax_b_top.bar(x_k - w_k / 2, hits_full, width=w_k, color=JOURNAL_FILL["blue"], edgecolor="none")
    ax_b_top.bar(x_k + w_k / 2, hits_nolr, width=w_k, color=JOURNAL_FILL["sand"], edgecolor="none")
    for xi, (vf, vn) in enumerate(zip(hits_full, hits_nolr)):
        ax_b_top.text(xi - w_k / 2, vf + 12, str(vf), ha="center", va="bottom", fontsize=5.5, color="#000000", weight="normal")
        ax_b_top.text(xi + w_k / 2, vn + 12, str(vn), ha="center", va="bottom", fontsize=5.5, color="#000000", weight="normal")
    ax_b_top.set_ylim(0, 560)
    ax_b_top.set_yticks([0, 250, 500])
    ax_b_top.set_ylabel("Feasible hits", fontsize=6.0)
    ax_b_top.tick_params(axis="x", labelbottom=False)

    ax_b_bot.bar(x_k - w_k / 2, deg_full, width=w_k, color=JOURNAL_FILL["blue"], edgecolor="none")
    ax_b_bot.bar(x_k + w_k / 2, deg_nolr, width=w_k, color=JOURNAL_FILL["sand"], edgecolor="none")
    for xi, (vf, vn) in enumerate(zip(deg_full, deg_nolr)):
        ax_b_bot.text(xi - w_k / 2, vf + 0.18, str(vf), ha="center", va="bottom", fontsize=5.5, color="#000000", weight="normal")
        ax_b_bot.text(xi + w_k / 2, vn + 0.18, str(vn), ha="center", va="bottom", fontsize=5.5, color="#000000", weight="normal")
    ax_b_bot.set_xticks(x_k)
    ax_b_bot.set_xticklabels(["Fzm 32-sc.", "Fzm 96-sc."], fontsize=5.8)
    ax_b_bot.set_xlim(-0.55, 1.55)
    ax_b_bot.set_ylim(0, 6.8)
    ax_b_bot.set_yticks([0, 3, 6])
    ax_b_bot.set_ylabel("Deteriorations", fontsize=6.0)
    ax_b_bot.legend(
        handles=[
            Patch(fc=JOURNAL_FILL["blue"], ec="none", label="Full signed"),
            Patch(fc=JOURNAL_FILL["sand"], ec="none", label="No low-rank"),
        ],
        loc="upper center",
        ncol=2,
        fontsize=5.3,
        columnspacing=0.8,
        handlelength=1.0,
        frameon=False,
        bbox_to_anchor=(0.48, -0.78),
    )

    # ---- Panel c: Online Query Decomposition across 7 budgets (n = 70) ----
    add_panel_label(ax_c, "c", x=-0.22, y=1.13)
    ax_c.set_title(r"Query allocation ($n = 70$)", loc="left", pad=7)

    x_b = np.arange(len(BUDGETS))
    srch_q, conf_q, save_q = [], [], []
    for b in BUDGETS:
        hs = [
            h
            for h in v51_h
            if h["variant"] == "V5.1"
            and h["track"] == "n15"
            and int(h["budget"]) == b
            and h["taxonomy"] == "Tax-S"
            and h["delivery"] == "含即时条件触发"
        ]
        tot = float(np.mean([float(h["queries_used"]) for h in hs]))
        cnf = float(np.mean([float(h["confirmation_queries"]) for h in hs]))
        srch_q.append(tot - cnf)
        conf_q.append(cnf)
        save_q.append(max(0.0, b - tot))

    w_q = 0.62
    ax_c.bar(x_b, srch_q, width=w_q, color=JOURNAL_FILL["blue"], edgecolor="none", label="Search")
    ax_c.bar(x_b, conf_q, bottom=srch_q, width=w_q, color=JOURNAL_FILL["sand"], edgecolor="none", label="Confirmation")
    ax_c.bar(
        x_b,
        save_q,
        bottom=[s + c for s, c in zip(srch_q, conf_q)],
        width=w_q,
        color=JOURNAL_FILL["slate_pale"],
        edgecolor=JOURNAL_STROKE["charcoal"],
        lw=0.45,
        ls="--",
        label="Early-stop saved",
    )

    for xi, (s, c, b) in enumerate(zip(srch_q, conf_q, BUDGETS)):
        tot = s + c
        ax_c.text(
            xi,
            b + 1.8,
            f"{tot:.1f}",
            ha="center",
            va="bottom",
            fontsize=5.3,
            weight="normal",
            color="#000000",
        )
    ax_c.annotate(
        "−14.9% saved",
        xy=(6, 89.0),
        xytext=(3.45, 89.0),
        ha="center",
        va="center",
        fontsize=5.4,
        weight="normal",
        color="#000000",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.55, shrinkA=1, shrinkB=3),
    )

    ax_c.set_xticks(x_b)
    ax_c.set_xticklabels([str(b) for b in BUDGETS], fontsize=5.9)
    ax_c.set_ylim(0, 114)
    ax_c.set_yticks([0, 24, 48, 72, 96])
    ax_c.set_xlabel(r"Nominal budget cap $B$", fontsize=FONT["axis"])
    ax_c.set_ylabel("Mean simulations / case", fontsize=FONT["axis"])
    ax_c.legend(
        loc="upper center",
        ncol=2,
        fontsize=5.3,
        columnspacing=0.8,
        handlelength=1.0,
        frameon=False,
        bbox_to_anchor=(0.48, -0.34),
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
