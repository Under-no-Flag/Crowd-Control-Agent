"""Generate Nature 2026 / NMI 2024 multi-modal Section 5.2 figures (Figs. 5-2, 5-3, 5-4).

Weaves together:
  - Native MassMotion 11.0 hardware-OpenGL 3D animated-avatar + 60 s AverageDensityMapQuery plates
  - Physical-mechanism visuals (non-smooth bottleneck ridge, rolling bridge wave superposition)
  - High-density quantitative charts adhering strictly to the upgraded nature-figure skill:
      * Dual-tier color separation (crisp line accents vs. softened area fills with 0.45 pt edges)
      * Programmatic WCAG >= 4.5:1 text-on-fill contrast gate (zero white-on-medium-green labels)
      * Compact matrix/barcode tracks with zero wasted vertical whitespace
      * Translucent corner pill badges on 3D simulation plates & delta brackets

Outputs 600 DPI PNG + TrueType PDF + editable SVG bundles directly into this directory.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import lzma
from pathlib import Path
import sys
import zipfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))

from experiment_style import (  # noqa: E402
    FILL_PALETTE,
    FONT,
    INK,
    PALETTE,
    add_corner_tag,
    add_delta_bracket,
    add_panel_label,
    add_plate_header,
    apply_style,
    contrast_text_color,
    figure_size,
    save_figure_bundle,
    style_closed_box,
    style_image_plate,
)

STAGE1_ZIP = ROOT / "doc/record/assets/2026-12-18_Stage1双场景评分与核验数据.zip"
TW_ZIP = ROOT / "doc/record/assets/2026-12-19_夫子庙时间权重回放与评分.zip"
FLOW_CSV = ROOT / "doc/record/assets/2026-12-21_夫子庙v09配对热力图/flow.csv"
TRANSFER_CSV = ROOT / "doc/record/assets/2026-12-21_论文B主方法三维图/transfer.csv"
NATIVE_DIR = HERE / "native_mm_shots"

# Exact native MassMotion 11.0 AverageDensityMapQuery custom color ramp
MM_DENS_SWATCHES = [
    ("#f5f0e6", "<0.04"),
    ("#fad199", "0.04–0.14"),
    ("#f28a42", "0.14–0.28"),
    ("#d62929", "0.28–0.48"),
    ("#80081a", ">0.48"),
]


def _draw_gate_bar(ax, p0: tuple[float, float], p1: tuple[float, float]):
    """Draw a clean architectural gate-barrier indicator in axes-fraction coordinates on a native MassMotion 3D plate."""
    ax.plot(
        [p0[0], p1[0]], [p0[1], p1[1]],
        transform=ax.transAxes, color="#ffffff", lw=3.0, solid_capstyle="round", zorder=15,
    )
    ax.plot(
        [p0[0], p1[0]], [p0[1], p1[1]],
        transform=ax.transAxes, color="#111111", lw=1.8, solid_capstyle="round", zorder=16,
    )


def _load_flow_series() -> dict[tuple[str, str], tuple[np.ndarray, np.ndarray]]:
    by_key: dict[tuple[str, str], list[tuple[float, float]]] = {}
    with FLOW_CSV.open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            k = (r["branch"], r["bridge"])
            by_key.setdefault(k, []).append((float(r["end_s"]), float(r["crossings_last_60s"])))
    out = {}
    for k, pts in by_key.items():
        arr = np.asarray(pts, dtype=float)
        # Subsample every 1 s (every 5th row at 0.2 s) for crisp SVG size & zero visual loss
        out[k] = (arr[::5, 0], arr[::5, 1])
    return out


def _show_plate(ax, img_path: Path, *, crop: tuple[float, float, float, float] | None = None):
    """Display a 3D MassMotion simulation plate with optional fractional (x0, x1, y0, y1) crop."""
    img = mpimg.imread(str(img_path))
    h, w = img.shape[:2]
    if crop is not None:
        x0, x1, y0, y1 = crop
        img = img[int(y0 * h) : int(y1 * h), int(x0 * w) : int(x1 * w)]
    ax.imshow(img, aspect="auto", interpolation="bilinear")
    style_image_plate(ax, edgecolor="#000000", lw=0.50)


# ===========================================================================
# FIGURE 5-2: Feasibility Switching + Dwell-Wave 3D MassMotion Evidence
# ===========================================================================

def plot_fig5_2():
    apply_style()
    with zipfile.ZipFile(STAGE1_ZIP) as zf:
        hrows = [
            r
            for r in csv.DictReader(io.StringIO(zf.read("history.csv").decode("utf-8-sig")))
            if r["tax"] == "Tax-S" and r["mode"] == "M-Mitig"
        ]
        crows = [
            r
            for r in csv.DictReader(io.StringIO(zf.read("cells.csv").decode("utf-8-sig")))
            if r["tax"] == "Tax-S" and r["mode"] == "M-Mitig"
        ]
    flows = _load_flow_series()

    # Regime counts (Section 5.2.1 Table 5-6)
    regimes: dict[str, dict[str, int]] = {}
    for label, sub in [
        ("Fuzimiao\n(n = 24)", [r for r in hrows if r["scene"] == "fzm"]),
        ("Itaewon\n(n = 22)", [r for r in hrows if r["scene"] == "itw"]),
        ("Combined\n(n = 46)", hrows),
    ]:
        regimes[label] = {
            "D": sum(r["category"] == "D" for r in sub),
            "B": sum(r["category"] == "B" for r in sub),
            "A": sum(r["category"] == "A" for r in sub),
            "n": len(sub),
        }

    by_ha: dict[tuple[str, str], list[dict]] = {}
    for r in crows:
        by_ha.setdefault((r["history"], r["action"]), []).append(r)

    # Failure causes among 25 switching instances (exact audited definition)
    cause_sets: dict[str, set[str]] = {
        "Hard or local worsening": set(),
        "Hard safety exceedance": set(),
        "Mitigation cost >15%": set(),
        "Rescue cost >35%": set(),
        "Exceedance duration >90 s": set(),
        "Activation hurdle": set(),
        "Residual peak >40%": set(),
    }
    for h in hrows:
        if h["switch"] != "True":
            continue
        hid = h["history"]
        for act in h["varying"].split():
            for r in by_ha[(hid, act)]:
                if r["grade"] != "-":
                    continue
                rs = set(r["reasons"].split())
                if "hard" in rs:
                    cause_sets["Hard safety exceedance"].add(hid)
                if "hard" in rs or rs & {"new_event", "worse_peak", "worse_longest", "worse_total"}:
                    cause_sets["Hard or local worsening"].add(hid)
                if "mitigation_cost" in rs:
                    cause_sets["Mitigation cost >15%"].add(hid)
                if "rescue_cost" in rs:
                    cause_sets["Rescue cost >35%"].add(hid)
                if "duration" in rs:
                    cause_sets["Exceedance duration >90 s"].add(hid)
                if "hurdle" in rs:
                    cause_sets["Activation hurdle"].add(hid)
                if "residual_peak" in rs:
                    cause_sets["Residual peak >40%"].add(hid)

    # Full-width Nature 2026 composite layout (183 mm x 154 mm) with legend anchored directly under Panel d
    fig = plt.figure(figsize=figure_size("full", height_mm=154))
    gs = fig.add_gridspec(
        nrows=2,
        ncols=2,
        width_ratios=[0.90, 1.38],
        height_ratios=[0.84, 1.56],
        left=0.115,
        right=0.988,
        top=0.952,
        bottom=0.070,
        wspace=0.22,
        hspace=0.44,
    )

    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[1, 0])

    # Top-right: 2 side-by-side MassMotion 3D crowd snapshots (v09 60 s vs 180 s)
    gs_c = gs[0, 1].subgridspec(1, 2, wspace=0.055)
    ax_c1 = fig.add_subplot(gs_c[0])
    ax_c2 = fig.add_subplot(gs_c[1])

    # Bottom-right: v09 barcode + v19 barcode + dedicated C1/C2 legend directly under d + Panel e rolling wave
    gs_d = gs[1, 1].subgridspec(4, 1, height_ratios=[0.82, 0.86, 0.42, 1.44], hspace=0.72)
    ax_d1 = fig.add_subplot(gs_d[0])
    ax_d2 = fig.add_subplot(gs_d[1])
    ax_dleg = fig.add_subplot(gs_d[2])
    ax_d3 = fig.add_subplot(gs_d[3])

    # ---- Panel a: Stacked regime distribution (Dual-tier fills + WCAG text contrast!) ----
    add_panel_label(ax_a, "a", x=-0.30, y=1.08)
    ax_a.set_title("Decision regimes (n = 46)", loc="left", pad=6)
    labels_a = list(regimes.keys())[::-1]
    y_pos = np.arange(len(labels_a))
    bar_h = 0.56
    c_univ = FILL_PALETTE["navy"]
    c_cond = FILL_PALETTE["teal"]
    c_none = FILL_PALETTE["slate_light"]
    edge_c = FILL_PALETTE["bar_edge"]

    for i, lbl in enumerate(labels_a):
        d = regimes[lbl]
        n = d["n"]
        p_d, p_b, p_a = 100 * d["D"] / n, 100 * d["B"] / n, 100 * d["A"] / n
        if d["D"] > 0:
            ax_a.barh(i, p_d, left=0, height=bar_h, color=c_univ, edgecolor=edge_c, lw=0.45)
            ax_a.text(
                p_d / 2, i, f"{d['D']}", ha="center", va="center",
                color=contrast_text_color(c_univ), fontsize=6.2, weight="normal",
            )
        if d["B"] > 0:
            ax_a.barh(i, p_b, left=p_d, height=bar_h, color=c_cond, edgecolor=edge_c, lw=0.45)
            ax_a.text(
                p_d + p_b / 2, i, f"{d['B']} ({p_b:.0f}%)", ha="center", va="center",
                color=contrast_text_color(c_cond), fontsize=6.1, weight="normal",
            )
        if d["A"] > 0:
            ax_a.barh(
                i, p_a, left=p_d + p_b, height=bar_h,
                color=c_none, edgecolor=edge_c, lw=0.45,
            )
            ax_a.text(
                p_d + p_b + p_a / 2, i, f"{d['A']} ({p_a:.0f}%)", ha="center", va="center",
                color=contrast_text_color(c_none), fontsize=6.0, weight="normal",
            )

    ax_a.set_yticks(y_pos)
    ax_a.set_yticklabels(labels_a, fontsize=6.5)
    ax_a.set_xlim(0, 100)
    ax_a.set_xlabel("Share of test instances (%)", fontsize=FONT["axis"])
    ax_a.spines["left"].set_visible(False)
    ax_a.tick_params(axis="y", length=0)
    ax_a.legend(
        handles=[
            Patch(fc=c_univ, ec=edge_c, lw=0.45, label="Universal"),
            Patch(fc=c_cond, ec=edge_c, lw=0.45, label="Conditional"),
            Patch(fc=c_none, ec=edge_c, lw=0.45, label="No feasible"),
        ],
        loc="upper center",
        ncol=3,
        fontsize=6.0,
        columnspacing=0.85,
        handlelength=1.15,
        frameon=False,
        bbox_to_anchor=(0.48, -0.26),
    )

    # ---- Panel b: Failure causes in switching instances (n = 25) ----
    add_panel_label(ax_b, "b", x=-0.30, y=1.04)
    ax_b.set_title("Failure causes (n = 25)", loc="left", pad=5)
    cause_order = [
        ("Hard or local worsening", "primary_risk"),
        ("Hard safety exceedance", "secondary_risk"),
        ("Mitigation cost >15%", "cost"),
        ("Rescue cost >35%", "cost"),
        ("Exceedance duration >90 s", "cost"),
        ("Activation hurdle", "cost"),
        ("Residual peak >40%", "cost"),
    ][::-1]
    ys = np.arange(len(cause_order))
    counts = [len(cause_sets[k]) for k, _ in cause_order]
    for y, c, (_, role) in zip(ys, counts, cause_order):
        if role == "primary_risk":
            fc = FILL_PALETTE["crimson"]
        elif role == "secondary_risk":
            fc = FILL_PALETTE["crimson_soft"]
        else:
            fc = FILL_PALETTE["slate_light"]
        ax_b.barh(y, c, height=0.60, color=fc, edgecolor=edge_c, lw=0.45)
        ax_b.text(
            c + 0.5, y, f"{c}/25 ({100 * c / 25:.0f}%)",
            va="center", ha="left", fontsize=6.1, color="#000000", weight="normal",
        )
    ax_b.set_yticks(ys)
    ax_b.set_yticklabels([k for k, _ in cause_order], fontsize=6.4)
    ax_b.set_xlim(0, 30.5)
    ax_b.set_xlabel("Instances with ≥1 failing scenario", fontsize=FONT["axis"])

    # ---- Panel c: Native MassMotion 11.0 3D + AverageDensityMapQuery Plates (Fuzimiao v09, t = 580 s) ----
    add_panel_label(ax_c1, "c", x=-0.10, y=1.08)
    crop_wende = (0.04, 0.96, 0.00, 0.98)
    _show_plate(ax_c1, NATIVE_DIR / "v09_w0_u0_wende_close_t580_density.png", crop=crop_wende)
    _show_plate(ax_c2, NATIVE_DIR / "v09_w5_u0_wende_close_t580_density.png", crop=crop_wende)
    add_plate_header(ax_c1, r"Short dwell (60 s, $t = 580$ s)", pad=2.8, fontsize=6.7)
    add_plate_header(ax_c2, r"Long dwell (180 s, $t = 580$ s)", pad=2.8, fontsize=6.7)
    # Native MassMotion AverageDensityMapQuery ramp key directly under Panel c
    ax_c1.legend(
        handles=[
            Patch(fc=col, ec="#333333", lw=0.35, label=lbl) for col, lbl in MM_DENS_SWATCHES
        ],
        title="60 s density (ped/m²):",
        title_fontsize=5.6,
        loc="upper center",
        ncol=5,
        fontsize=5.4,
        columnspacing=0.65,
        handlelength=1.0,
        handletextpad=0.30,
        frameon=False,
        bbox_to_anchor=(1.03, -0.01),
    )

    # ---- Panel d: Compact feasibility barcodes (v09 & v19) + Rolling bridge wave ----
    code_color = {
        0: FILL_PALETTE["navy"],
        1: FILL_PALETTE["teal"],
        2: FILL_PALETTE["crimson"],
        3: FILL_PALETTE["slate_light"],
    }

    def draw_compact_barcode(ax, hid: str, subtitle: str, pair_tags: tuple[str, str], show_x: bool):
        sub = [r for r in crows if r["history"] == hid]
        worlds = sorted({int(r["world"]) for r in sub})
        dwell_by_w = {int(r["world"]): float(r["square_residual_dwell_s"]) for r in sub if r["action"] == "u1"}
        order = sorted(worlds, key=lambda w: (dwell_by_w[w], w))
        actions = ["u1", "u2", "u3", "u4", "u5"]
        lookup = {(int(r["world"]), r["action"]): r for r in sub}

        for r_i, act in enumerate(actions):
            for c_i, w in enumerate(order):
                r = lookup[(w, act)]
                rs = set(r["reasons"].split())
                if r["grade"] == "C1":
                    cat = 0
                elif r["grade"] == "C2":
                    cat = 1
                elif "hard" in rs or rs & {"new_event", "worse_peak", "worse_longest", "worse_total"}:
                    cat = 2
                else:
                    cat = 3
                ax.add_patch(
                    Rectangle(
                        (c_i + 0.08, r_i + 0.10), 0.84, 0.80,
                        facecolor=code_color[cat], edgecolor="white", linewidth=0.35,
                    )
                )

        for col, tag in ((order.index(0), pair_tags[0]), (order.index(5), pair_tags[1])):
            ax.add_patch(
                Rectangle((col + 0.02, 0.02), 0.96, 4.96, fc="none", ec="#000000", lw=1.05, zorder=8)
            )
            ax.annotate(
                tag, xy=(col + 0.5, 0.0), xytext=(col + 0.5, -1.05),
                ha="center", va="bottom", fontsize=5.8, weight="normal", color="#000000",
                annotation_clip=False,
                arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.65, shrinkA=0, shrinkB=1),
            )

        ax.set_xlim(0, 32)
        ax.set_ylim(5.05, -0.05)
        ax.set_yticks(np.arange(5) + 0.5)
        ax.set_yticklabels([r"$u_1$", r"$u_2$", r"$u_3$", r"$u_4$", r"$u_5$"], fontsize=6.0)
        ax.set_title(subtitle, loc="left", pad=14, fontsize=6.7, fontweight="normal", color="#000000")
        ax.tick_params(axis="y", length=0)
        for sp in ax.spines.values():
            sp.set_visible(False)
        if show_x:
            ticks = [0.5, 7.5, 15.5, 23.5, 31.5]
            ax.set_xticks(ticks)
            ax.set_xticklabels([f"{dwell_by_w[order[int(t)]]:.0f}" for t in ticks], fontsize=6.1)
            ax.set_xlabel("Consistent scenarios sorted by plaza residual dwell time (s)", fontsize=6.5, labelpad=2)
        else:
            ax.set_xticks([])

    add_panel_label(ax_d1, "d", x=-0.09, y=1.54)
    draw_compact_barcode(
        ax_d1, "fzm1-v09",
        "Instance v09",
        ("60 s", "180 s"), show_x=False,
    )
    draw_compact_barcode(
        ax_d2, "fzm1-v19",
        "Instance v19",
        ("68 s", "191 s"), show_x=True,
    )

    # Bottom sub-panel (e): Real 60 s rolling crossing wave on Wende Bridge explaining v09 flip!
    add_panel_label(ax_d3, "e", x=-0.09, y=1.08)
    style_closed_box(ax_d3, lw=0.50)
    add_corner_tag(ax_d3, r"Wende Bridge (v09, $u_0$)", loc="top_left", fontsize=6.5, pad_xy=(0.025, 0.08))
    t_s, f_s = flows[("w0_u0", "wende")]
    t_l, f_l = flows[("w5_u0", "wende")]
    mask = (t_s >= 360) & (t_s <= 900)
    ax_d3.axvspan(550, 610, color="#eaf1f8", alpha=0.85, zorder=0)
    ax_d3.axhline(75, color=INK["muted"], ls="--", lw=0.65, zorder=1)
    ax_d3.text(892, 77.2, "Limit: 75", ha="right", va="bottom", fontsize=5.8, color="#555555", weight="normal")
    ax_d3.plot(t_s[mask], f_s[mask], color=PALETTE["navy"], lw=1.25, label="Short dwell (60 s)", zorder=3)
    ax_d3.plot(t_l[mask], f_l[mask], color=PALETTE["ochre"], lw=1.30, label="Long dwell (180 s)", zorder=4)
    ax_d3.fill_between(
        t_l[mask], 75, np.maximum(f_l[mask], 75),
        color=FILL_PALETTE["crimson_soft"], alpha=0.45, zorder=2,
    )
    ax_d3.text(580, 6.0, "550–610 s", ha="center", va="bottom", fontsize=5.5, color="#555555", weight="normal")
    ax_d3.set_xlim(360, 900)
    ax_d3.set_ylim(0, 98)
    ax_d3.set_yticks([0, 25, 50, 75])
    ax_d3.set_xlabel("Simulation time (s)", fontsize=6.6, labelpad=2)
    ax_d3.set_ylabel("Crossings / 60 s", fontsize=6.6)
    ax_d3.legend(
        loc="lower center", ncol=2, fontsize=6.0, bbox_to_anchor=(0.50, 1.03),
        handlelength=1.5, columnspacing=1.2, frameon=False,
    )

    # Dedicated compact C1/C2 legend directly below Panel d (above Panel e)
    ax_dleg.axis("off")
    ax_dleg.legend(
        handles=[
            Patch(fc=code_color[0], label="Strictly feasible (C1)"),
            Patch(fc=code_color[1], ec=edge_c, lw=0.35, label="Bounded mitigation (C2)"),
            Patch(fc=code_color[2], label="Hard exceedance / local worsening"),
            Patch(fc=code_color[3], ec=edge_c, lw=0.35, label="Cost, hurdle, or soft-limit fail"),
            Patch(fc="none", ec="#000000", lw=1.0, label="Matched dwell-only pair"),
        ],
        loc="center",
        ncol=3,
        fontsize=5.6,
        columnspacing=0.90,
        handlelength=1.10,
        handletextpad=0.35,
        frameon=False,
        bbox_to_anchor=(0.48, 0.28),
    )

    save_figure_bundle(fig, HERE / "fig5_2_feasibility_switching")
    print("Saved redesigned Fig 5-2")


# ===========================================================================
# FIGURE 5-3: Non-Smooth Bottleneck Switching + MassMotion Spillover Chain
# ===========================================================================

def plot_fig5_3():
    apply_style()
    flows = _load_flow_series()

    # Load real 7,360-row transfer.csv (3,840 Fuzimiao + 3,520 Itaewon)
    tr_fzm, tr_itw = [], []
    with TRANSFER_CSV.open("r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            item = (float(r["x"]), float(r["z"]), int(r["switched"]), int(r["worse"]))
            if r["scene"] == "fzm":
                tr_fzm.append(item)
            else:
                tr_itw.append(item)
    fzm_arr = np.asarray(tr_fzm, dtype=float)
    itw_arr = np.asarray(tr_itw, dtype=float)

    # Restrained Nature / Nat. Commun. print palette (marks only; NEVER prose text)
    c_primary = "#0b4f8a"       # u4 one-way (consistent across d1 & d2)
    c_status = "#5a6065"        # u0 status quo (consistent across d1 & d2)
    c_same = "#4a749c"          # unchanged bottleneck scatter points
    c_switched = "#3d9a82"      # switched (net relief) scatter points
    c_loss = "#c43c39"          # net loss triangle markers ONLY
    c_surf_a = "#7a9bb8"        # primary plane (-x)
    c_edge_a = "#3b5d7a"
    c_surf_b = "#84bfb0"        # secondary plane (y')
    c_edge_b = "#356e5e"
    c_win_blue = "#eaf1f8"      # t = 550-610 s snapshot window tint
    c_win_warm = "#f6e6e5"      # t = 711-771 s spillover window tint
    c_surge_fill = "#e8b7b5"    # subtle area between u4 and u0 on Wenyuan
    c_limit = "#7a8084"

    fig = plt.figure(figsize=figure_size("full", height_mm=128))
    gs = fig.add_gridspec(
        nrows=2,
        ncols=2,
        width_ratios=[0.94, 1.26],
        height_ratios=[1.00, 1.06],
        left=0.055,
        right=0.985,
        top=0.928,
        bottom=0.085,
        wspace=0.22,
        hspace=0.34,
    )

    # Top-left: Clean 3D non-smooth ridge z = max(-x, y')
    ax_a = fig.add_subplot(gs[0, 0], projection="3d")
    # Top-right: 2 stacked macro transfer scatters (closed boxes, shared legend above)
    gs_b = gs[0, 1].subgridspec(2, 1, hspace=0.34)
    ax_b1 = fig.add_subplot(gs_b[0])
    ax_b2 = fig.add_subplot(gs_b[1])
    # Bottom-left: 2 stacked MassMotion 3D spillover plates (external plain-black headers)
    gs_c = gs[1, 0].subgridspec(2, 1, hspace=0.22)
    ax_c1 = fig.add_subplot(gs_c[0])
    ax_c2 = fig.add_subplot(gs_c[1])
    # Bottom-right: Coupled dual-bridge rolling flow (shared Time axis, inner ticks suppressed)
    gs_d = gs[1, 1].subgridspec(2, 1, hspace=0.10)
    ax_d1 = fig.add_subplot(gs_d[0])
    ax_d2 = fig.add_subplot(gs_d[1], sharex=ax_d1)

    # ---- Panel a: Non-smooth bottleneck-switching ridge z = max(-x, y') ----
    xs = np.linspace(-1.0, 1.0, 41)
    ys = np.linspace(-1.0, 1.0, 41)
    X, Y = np.meshgrid(xs, ys)
    Z1 = np.where(-X >= Y, -X, np.nan)
    Z2 = np.where(Y >= -X, Y, np.nan)
    ax_a.plot_surface(
        X, Y, Z1, color=c_surf_a, edgecolor=c_edge_a, lw=0.18,
        alpha=0.88, rstride=2, cstride=2, shade=False,
    )
    ax_a.plot_surface(
        X, Y, Z2, color=c_surf_b, edgecolor=c_edge_b, lw=0.18,
        alpha=0.88, rstride=2, cstride=2, shade=False,
    )
    t_line = np.linspace(-1.0, 1.0, 80)
    ax_a.plot(t_line, -t_line, -t_line, color="#000000", lw=1.35, zorder=20)
    ax_a.view_init(elev=24, azim=-56)
    ax_a.set_xlim(-1, 1)
    ax_a.set_ylim(-1, 1)
    ax_a.set_zlim(-1, 1)
    ax_a.set_xticks([-1, 0, 1])
    ax_a.set_yticks([-1, 0, 1])
    ax_a.set_zticks([-1, 0, 1])
    ax_a.tick_params(labelsize=6.0, pad=0, colors="#000000")
    ax_a.set_xlabel("Primary relief $x$", fontsize=6.4, labelpad=1, color="#000000", fontweight="normal")
    ax_a.set_ylabel("Secondary load $y'$", fontsize=6.4, labelpad=1, color="#000000", fontweight="normal")
    ax_a.set_zlabel("Net change $z$", fontsize=6.4, labelpad=0, color="#000000", fontweight="normal")
    for pane in (ax_a.xaxis.pane, ax_a.yaxis.pane, ax_a.zaxis.pane):
        pane.fill = False
        pane.set_edgecolor("#d8dde0")
    ax_a.grid(True, linestyle=":", linewidth=0.35, color="#cfd5d8")
    ax_a.text2D(-0.10, 1.04, "a", transform=ax_a.transAxes, fontsize=FONT["panel_letter"], fontweight="bold", color="#000000")
    ax_a.text2D(0.50, 1.04, r"$z = \max(-x, y')$", transform=ax_a.transAxes, ha="center", fontsize=6.8, fontweight="normal", color="#000000")
    ax_a.legend(
        handles=[
            Patch(fc=c_surf_a, ec=c_edge_a, lw=0.4, label=r"Primary ($-x$)"),
            Patch(fc=c_surf_b, ec=c_edge_b, lw=0.4, label=r"Secondary ($y'$)"),
            Line2D([0], [0], color="#000000", lw=1.35, label=r"Ridge ($-x = y'$)"),
        ],
        loc="upper center", ncol=3, fontsize=5.8, bbox_to_anchor=(0.50, -0.10),
        columnspacing=0.80, handlelength=1.05, frameon=False,
    )

    # ---- Panel b: Macro bottleneck-switching distributions (monochrome text, closed boxes) ----
    def plot_transfer_scatter(ax, arr: np.ndarray, *, asinh_scale: float | None = None):
        x, z, sw, wr = arr[:, 0], arr[:, 1], arr[:, 2] == 1, arr[:, 3] == 1
        if asinh_scale is not None:
            px, pz = np.arcsinh(x / asinh_scale), np.arcsinh(z / asinh_scale)
        else:
            px, pz = x, z
        m_same = (~sw) & (~wr)
        m_sw = sw & (~wr)
        m_wr = wr
        style_closed_box(ax, lw=0.50)
        ax.axhline(0, color=c_limit, ls="--", lw=0.60, zorder=1)
        ax.scatter(px[m_same], pz[m_same], s=4.0, color=c_same, alpha=0.38, lw=0, rasterized=True, label="Same unit")
        ax.scatter(px[m_sw], pz[m_sw], s=4.5, color=c_switched, alpha=0.48, lw=0, rasterized=True, label=r"Switched ($z \leq 0$)")
        ax.scatter(px[m_wr], pz[m_wr], s=13.0, marker="^", color=c_loss, edgecolor="white", lw=0.25, zorder=6, label=r"Net loss ($z > 0$)")
        ax.tick_params(labelsize=6.2, colors="#000000")

    add_panel_label(ax_b1, "b", x=-0.125, y=1.18)
    plot_transfer_scatter(ax_b1, fzm_arr)
    ax_b1.set_xlim(-0.05, 2.15)
    ax_b1.set_ylim(-1.25, 2.85)
    ax_b1.set_yticks([-1, 0, 1, 2])
    add_corner_tag(ax_b1, "Fuzimiao", loc="top_left", fontsize=6.5, pad_xy=(0.025, 0.07))
    n_sw_fzm = int((fzm_arr[:, 2] == 1).sum())
    n_wr_fzm = int((fzm_arr[:, 3] == 1).sum())
    add_corner_tag(
        ax_b1,
        rf"{100 * n_sw_fzm / len(fzm_arr):.1f}% switched; {n_wr_fzm} $z > 0$",
        loc="top_right", fontsize=6.0, pad_xy=(0.025, 0.07),
    )
    ax_b1.legend(
        loc="lower center", ncol=3, fontsize=6.2, bbox_to_anchor=(0.50, 1.04),
        handletextpad=0.30, columnspacing=1.10, markerscale=1.25, frameon=False,
    )

    plot_transfer_scatter(ax_b2, itw_arr, asinh_scale=0.4)
    xticks_raw = [-10, -1, 0, 1, 10, 100]
    yticks_raw = [-100, -10, 0, 10]
    ax_b2.set_xticks(np.arcsinh(np.array(xticks_raw) / 0.4))
    ax_b2.set_xticklabels([str(v) for v in xticks_raw], fontsize=6.2)
    ax_b2.set_yticks(np.arcsinh(np.array(yticks_raw) / 0.4))
    ax_b2.set_yticklabels([str(v) for v in yticks_raw], fontsize=6.2)
    ax_b2.set_ylim(np.arcsinh(-150.0 / 0.4), np.arcsinh(140.0 / 0.4))
    n_sw_itw = int((itw_arr[:, 2] == 1).sum())
    n_wr_itw = int((itw_arr[:, 3] == 1).sum())
    add_corner_tag(ax_b2, "Itaewon (asinh)", loc="top_left", fontsize=6.5, pad_xy=(0.025, 0.06))
    add_corner_tag(ax_b2, f"{100 * n_sw_itw / len(itw_arr):.1f}% switched", loc="bottom_left", fontsize=6.0, pad_xy=(0.025, 0.07))
    add_corner_tag(ax_b2, rf"{n_wr_itw} $z > 0$", loc="top_right", fontsize=6.0, pad_xy=(0.025, 0.06))
    ax_b2.set_xlabel("Primary relief $x$", fontsize=7.0, labelpad=2.5, fontweight="normal", color="#000000")

    # Shared centered y-axis label spanning ax_b1 + ax_b2
    fig.canvas.draw()
    pos_b1, pos_b2 = ax_b1.get_position(), ax_b2.get_position()
    fig.text(
        pos_b1.x0 - 0.044, 0.5 * (pos_b1.y1 + pos_b2.y0), "Net change $z$",
        ha="center", va="center", rotation=90, fontsize=7.0, fontweight="normal", color="#000000",
    )

    # ---- Panel c: Native MassMotion 3D Plates (external plain-black headers, zero pill boxes) ----
    add_panel_label(ax_c1, "c", x=-0.085, y=1.08)
    _show_plate(ax_c1, NATIVE_DIR / "v09_w5_u4_wende_close_t580_density.png", crop=(0.04, 0.96, 0.06, 0.96))
    style_image_plate(ax_c1, edgecolor="#000000", lw=0.50)
    add_plate_header(ax_c1, r"Wende Bridge ($t = 580$ s)", pad=2.8, fontsize=6.7)
    # Clean architectural gate bar across south bridge mouth (zero text / zero red pill!)
    ax_c1.plot([0.58, 0.72], [0.16, 0.22], transform=ax_c1.transAxes, color="#ffffff", lw=3.0, solid_capstyle="round", zorder=15)
    ax_c1.plot([0.58, 0.72], [0.16, 0.22], transform=ax_c1.transAxes, color="#111111", lw=1.8, solid_capstyle="round", zorder=16)

    _show_plate(ax_c2, NATIVE_DIR / "v09_w5_u4_wenyuan_close_t740_density.png", crop=(0.14, 0.99, 0.14, 0.88))
    style_image_plate(ax_c2, edgecolor="#000000", lw=0.50)
    add_plate_header(ax_c2, r"Wenyuan Bridge ($t = 740$ s)", pad=2.8, fontsize=6.7)

    # Ultra-clean single horizontal key below ax_c2: gate bar + 5 density swatches
    key_handles = [
        Line2D([0], [0], color="#111111", lw=1.8, solid_capstyle="round", label="Closed gate"),
        *[Patch(fc=col, ec="#333333", lw=0.35, label=lbl) for col, lbl in MM_DENS_SWATCHES],
    ]
    ax_c2.legend(
        handles=key_handles,
        loc="upper center", ncol=6, fontsize=5.1, bbox_to_anchor=(0.50, -0.05),
        columnspacing=0.68, handlelength=0.92, handletextpad=0.28, frameon=False,
    )
    ax_c2.text(
        0.50, -0.23, r"60 s density (ped/m$^2$)", transform=ax_c2.transAxes,
        ha="center", va="top", fontsize=5.6, fontweight="normal", color="#000000",
    )

    # ---- Panel d: Coupled Dual-Bridge 60 s Rolling Flow (shared Time axis, consistent hues) ----
    add_panel_label(ax_d1, "d", x=-0.125, y=1.08)
    tw0, fw0 = flows[("w5_u0", "wende")]
    tw4, fw4 = flows[("w5_u4", "wende")]
    m1 = (tw0 >= 360) & (tw0 <= 960)
    style_closed_box(ax_d1, lw=0.50)
    ax_d1.axvspan(550, 610, color=c_win_blue, alpha=0.85, zorder=0)
    ax_d1.axhline(75, color=c_limit, ls="--", lw=0.60, zorder=1)
    ax_d1.plot(tw0[m1], fw0[m1], color=c_status, ls="--", lw=1.05, label=r"Status quo ($u_0$)", zorder=3)
    ax_d1.plot(tw4[m1], fw4[m1], color=c_primary, lw=1.25, label=r"One-way ($u_4$)", zorder=4)
    ax_d1.annotate(
        r"85 $\rightarrow$ 50", xy=(580, 50), xytext=(695, 48),
        fontsize=6.0, fontweight="normal", color="#000000",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.55, shrinkA=1, shrinkB=2),
    )
    ax_d1.text(950, 77.5, "Limit: 75", ha="right", va="bottom", fontsize=5.8, fontweight="normal", color="#555555")
    add_corner_tag(ax_d1, "Wende Bridge", loc="top_left", fontsize=6.5, pad_xy=(0.025, 0.08))
    ax_d1.set_xlim(360, 960)
    ax_d1.set_ylim(0, 98)
    ax_d1.set_yticks([0, 25, 50, 75])
    ax_d1.tick_params(labelsize=6.2, labelbottom=False, colors="#000000")
    ax_d1.legend(
        loc="lower center", ncol=2, fontsize=6.2, bbox_to_anchor=(0.50, 1.04),
        handlelength=1.6, columnspacing=1.3, frameon=False,
    )

    ty0, fy0 = flows[("w5_u0", "wenyuan")]
    ty4, fy4 = flows[("w5_u4", "wenyuan")]
    m2 = (ty0 >= 360) & (ty0 <= 960)
    style_closed_box(ax_d2, lw=0.50)
    ax_d2.axvspan(711, 771, color=c_win_warm, alpha=0.85, zorder=0)
    ax_d2.axhline(70, color=c_limit, ls="--", lw=0.60, zorder=1)
    ax_d2.plot(ty0[m2], fy0[m2], color=c_status, ls="--", lw=1.05, zorder=3)
    ax_d2.plot(ty4[m2], fy4[m2], color=c_primary, lw=1.25, zorder=4)
    ax_d2.fill_between(
        ty4[m2], fy0[m2], np.maximum(fy4[m2], fy0[m2]),
        color=c_surge_fill, alpha=0.32, lw=0, zorder=2,
    )
    ax_d2.annotate(
        r"0 $\rightarrow$ 31", xy=(741, 31), xytext=(815, 38),
        fontsize=6.0, fontweight="normal", color="#000000",
        va="center",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.55, shrinkA=1, shrinkB=2),
    )
    ax_d2.annotate(
        "", xy=(741, 50), xytext=(580, 50),
        arrowprops=dict(arrowstyle="<->", color="#000000", lw=0.60, shrinkA=0, shrinkB=0),
    )
    ax_d2.text(660.5, 53.0, r"$\Delta t \approx 160$ s", ha="center", va="bottom", fontsize=6.0, fontweight="normal", color="#000000")
    ax_d2.text(950, 72.0, "Limit: 70", ha="right", va="bottom", fontsize=5.8, fontweight="normal", color="#555555")
    add_corner_tag(ax_d2, "Wenyuan Bridge", loc="top_left", fontsize=6.5, pad_xy=(0.025, 0.08))
    ax_d2.set_xlim(360, 960)
    ax_d2.set_ylim(0, 84)
    ax_d2.set_yticks([0, 25, 50, 70])
    ax_d2.tick_params(labelsize=6.2, colors="#000000")
    ax_d2.set_xlabel("Time (s)", fontsize=7.0, labelpad=2.5, fontweight="normal", color="#000000")

    # Shared centered y-axis label spanning ax_d1 + ax_d2
    fig.canvas.draw()
    pos_d1, pos_d2 = ax_d1.get_position(), ax_d2.get_position()
    fig.text(
        pos_d1.x0 - 0.044, 0.5 * (pos_d1.y1 + pos_d2.y0), "Flow (ped / 60 s)",
        ha="center", va="center", rotation=90, fontsize=7.0, fontweight="normal", color="#000000",
    )

    save_figure_bundle(fig, HERE / "fig5_3_bottleneck_transfer")
    print("Saved redesigned Fig 5-3")


# ===========================================================================
# FIGURE 5-4: Weight Robustness + v23 3D Bridge Plates + Preference Reversal
# ===========================================================================

def plot_fig5_4():
    apply_style()
    with zipfile.ZipFile(TW_ZIP) as zf:
        hrows = list(csv.DictReader(io.StringIO(zf.read("scored/histories.csv").decode("utf-8-sig"))))
        costs = json.loads(lzma.decompress(zf.read("input/costs.json.xz")).decode())

    avail_alphas = sorted({r["alpha"] for r in hrows}, key=lambda s: -float(s))
    alpha_labels = [f"{float(a):.2f}" for a in avail_alphas]
    histories = sorted({r["history"] for r in hrows})
    lookup = {(r["history"], r["alpha"]): r for r in hrows}

    mat = np.zeros((len(histories), len(avail_alphas)), dtype=int)
    for i, hid in enumerate(histories):
        for j, a in enumerate(avail_alphas):
            r = lookup[(hid, a)]
            sw, tp = r["any_switch"] == "True", r["top_switch"] == "True"
            mat[i, j] = 3 if (sw and tp) else (2 if sw else (1 if tp else 0))

    order = sorted(
        range(len(histories)),
        key=lambda i: (
            -int(np.sum(mat[i] == 3)),
            -int(np.sum(mat[i] >= 2)),
            -int(np.sum((mat[i] == 1) | (mat[i] == 3))),
            histories[i],
        ),
    )
    mat_s = mat[order]
    h_labels = [histories[i].split("-")[1] for i in order]

    v23 = costs["panels"]["pool"]["fzm1-v23"]
    def te_of(w: int, act_idx: int) -> tuple[float, float]:
        born, trip, exp, _ = v23[w][1][act_idx]
        return trip / born, exp / born

    t_u2_s, e_u2_s = te_of(0, 2)
    t_u4_s, e_u4_s = te_of(0, 4)
    t_u2_l, e_u2_l = te_of(5, 2)
    t_u4_l, e_u4_l = te_of(5, 4)

    fig = plt.figure(figsize=figure_size("full", height_mm=142))
    gs = fig.add_gridspec(
        nrows=3,
        ncols=2,
        width_ratios=[0.96, 1.24],
        height_ratios=[1.08, 0.90, 0.98],
        left=0.062,
        right=0.986,
        top=0.932,
        bottom=0.092,
        wspace=0.22,
        hspace=0.58,
    )

    # Left column: Top marginal bar trend + 24x7 weight-stability matrix
    gs_left = gs[:, 0].subgridspec(2, 1, height_ratios=[0.30, 1.70], hspace=0.08)
    ax_top = fig.add_subplot(gs_left[0])
    ax_a = fig.add_subplot(gs_left[1])

    # Right column:
    # Row 0 (b): Side-by-side 3D MassMotion plates for v23 long dwell (u2 balanced vs u4 overloaded Wende!)
    gs_b = gs[0, 1].subgridspec(1, 2, wspace=0.055)
    ax_b1 = fig.add_subplot(gs_b[0])
    ax_b2 = fig.add_subplot(gs_b[1])
    # Row 1 (c): Travel time T & Over-capacity exposure E paired bars with WalkON delta brackets
    gs_c = gs[1, 1].subgridspec(1, 2, wspace=0.30)
    ax_c1 = fig.add_subplot(gs_c[0])
    ax_c2 = fig.add_subplot(gs_c[1])
    # Row 2 (d): Cost difference J_alpha(u4) - J_alpha(u2) crossover curve
    ax_d = fig.add_subplot(gs[2, 1])

    # ---- Panel a (top marginal + matrix): 24 instances x 7 weights ----
    add_panel_label(ax_top, "a", x=-0.14, y=1.08)
    ax_top.set_title("Weight stability (Fuzimiao, n = 24)", loc="left", pad=5)
    n_sw_list = [sum(lookup[(h, a)]["any_switch"] == "True" for h in histories) for a in avail_alphas]
    n_tp_list = [sum(lookup[(h, a)]["top_switch"] == "True" for h in histories) for a in avail_alphas]
    xs_top = np.arange(len(avail_alphas)) + 0.5
    edge_c = FILL_PALETTE["bar_edge"]
    ax_top.bar(xs_top - 0.16, n_sw_list, width=0.29, color=FILL_PALETTE["teal"], edgecolor=edge_c, lw=0.4, label="Intervention-need flip")
    ax_top.bar(xs_top + 0.16, n_tp_list, width=0.29, color=FILL_PALETTE["navy"], edgecolor=edge_c, lw=0.4, label="Best-action flip")
    for x0, ns, nt in zip(xs_top, n_sw_list, n_tp_list):
        ax_top.text(x0 - 0.16, ns + 0.6, str(ns), ha="center", va="bottom", fontsize=5.5, color="#000000", weight="normal")
        ax_top.text(x0 + 0.16, nt + 0.6, str(nt), ha="center", va="bottom", fontsize=5.5, color="#000000", weight="normal")
    ax_top.set_xlim(0, len(avail_alphas))
    ax_top.set_ylim(0, 19.5)
    ax_top.set_xticks([])
    ax_top.set_yticks([0, 10, 15])
    ax_top.tick_params(axis="y", labelsize=5.8)
    ax_top.set_ylabel("Count", fontsize=6.1)
    ax_top.spines["bottom"].set_visible(False)

    cell_colors = {
        3: FILL_PALETTE["navy"],
        2: FILL_PALETTE["teal"],
        1: FILL_PALETTE["amber"],
        0: FILL_PALETTE["slate_pale"],
    }
    for i in range(len(h_labels)):
        for j in range(len(avail_alphas)):
            ax_a.add_patch(
                Rectangle(
                    (j + 0.06, i + 0.08), 0.88, 0.84,
                    facecolor=cell_colors[mat_s[i, j]], edgecolor="white", linewidth=0.45,
                )
            )
    # Highlight outline around v23 row
    idx_v23 = h_labels.index("v23")
    ax_a.add_patch(Rectangle((0.02, idx_v23 + 0.02), len(avail_alphas) - 0.04, 0.96, fc="none", ec="#000000", lw=0.95, zorder=8))

    ax_a.set_xlim(0, len(avail_alphas))
    ax_a.set_ylim(len(h_labels), -0.05)
    ax_a.set_xticks(np.arange(len(avail_alphas)) + 0.5)
    ax_a.set_xticklabels(alpha_labels, fontsize=6.3)
    ax_a.set_yticks(np.arange(len(h_labels)) + 0.5)
    ax_a.set_yticklabels(h_labels, fontsize=6.0)
    ax_a.set_xlabel(r"Travel-time weight $\alpha$ (vs. 1 s exposure)", fontsize=6.7)
    ax_a.set_ylabel("Fuzimiao test instance", fontsize=6.7)
    ax_a.tick_params(length=0)
    for sp in ax_a.spines.values():
        sp.set_visible(False)

    ax_a.legend(
        handles=[
            Patch(fc=cell_colors[3], label="Intervention-need + best-action flip"),
            Patch(fc=cell_colors[2], ec=edge_c, lw=0.35, label="Intervention-need flip only"),
            Patch(fc=cell_colors[1], ec=edge_c, lw=0.35, label="Best-action flip (always feasible)"),
            Patch(fc=cell_colors[0], ec=INK["rule"], lw=0.4, label="Neither"),
        ],
        loc="upper center",
        ncol=2,
        fontsize=5.4,
        columnspacing=0.65,
        handlelength=1.0,
        handletextpad=0.35,
        frameon=False,
        bbox_to_anchor=(0.48, -0.085),
    )

    # ---- Panel b: Native MassMotion 11.0 3D + Density Plates for v23 Long Dwell (u2 vs u4, t = 590 s) ----
    add_panel_label(ax_b1, "b", x=-0.10, y=1.08)
    crop_v23 = (0.04, 0.96, 0.00, 0.98)
    _show_plate(ax_b1, NATIVE_DIR / "v23_u2_wende_close_t590_density.png", crop=crop_v23)
    _show_plate(ax_b2, NATIVE_DIR / "v23_u4_wende_close_t590_density.png", crop=crop_v23)
    add_plate_header(ax_b1, r"Coordinated $u_2$ ($t = 590$ s)", pad=2.8, fontsize=6.7)
    add_plate_header(ax_b2, r"Southbound $u_4$ ($t = 590$ s)", pad=2.8, fontsize=6.7)

    # Clean architectural gate barriers (zero text / zero red pill!)
    _draw_gate_bar(ax_b1, (0.37, 0.65), (0.48, 0.68))
    _draw_gate_bar(ax_b2, (0.59, 0.18), (0.73, 0.24))

    key_handles = [
        Line2D([0], [0], color="#111111", lw=1.8, solid_capstyle="round", label="Closed gate"),
        *[Patch(fc=col, ec="#333333", lw=0.35, label=lbl) for col, lbl in MM_DENS_SWATCHES],
    ]
    ax_b1.legend(
        handles=key_handles,
        loc="upper center", ncol=6, fontsize=5.1, bbox_to_anchor=(1.03, -0.04),
        columnspacing=0.68, handlelength=0.92, handletextpad=0.28, frameon=False,
    )

    # ---- Panel c: Paired T & E bars with WalkON-style delta brackets ----
    add_panel_label(ax_c1, "c", x=-0.34, y=1.10)
    ax_c1.set_title("Travel time $T$ (v23)", loc="left", pad=4, fontsize=6.7)
    ax_c2.set_title("Exposure $E$ (v23)", loc="left", pad=4, fontsize=6.7)

    x = np.arange(2)
    w = 0.34
    c_u2 = FILL_PALETTE["navy_soft"]
    c_u4 = FILL_PALETTE["crimson_soft"]
    c_u2_dark = FILL_PALETTE["navy"]
    c_u4_dark = FILL_PALETTE["crimson"]

    # c1: Travel time T
    ax_c1.bar(x[0] - w / 2, t_u2_s, width=w, color=c_u2, edgecolor=edge_c, lw=0.45, hatch="///", label=r"$u_2$ (coordinated)")
    ax_c1.bar(x[0] + w / 2, t_u4_s, width=w, color=c_u4, edgecolor=edge_c, lw=0.45, hatch="///", label=r"$u_4$ (Wende S only)")
    ax_c1.bar(x[1] - w / 2, t_u2_l, width=w, color=c_u2_dark, edgecolor=edge_c, lw=0.45)
    ax_c1.bar(x[1] + w / 2, t_u4_l, width=w, color=c_u4_dark, edgecolor=edge_c, lw=0.45)
    for xi, (v2, v4) in enumerate([(t_u2_s, t_u4_s), (t_u2_l, t_u4_l)]):
        ax_c1.text(xi - w / 2, v2 + 0.5, f"{v2:.1f}", ha="center", va="bottom", fontsize=5.8, color="#000000", weight="normal")
        ax_c1.text(xi + w / 2, v4 + 0.5, f"{v4:.1f}", ha="center", va="bottom", fontsize=5.8, color="#000000", weight="normal")
    add_delta_bracket(ax_c1, 1 - w / 2, 1 + w / 2, 480.8, "−8.1 s", tick_h=0.9, color="#000000", fontsize=5.9, weight="normal", va_pad=0.35)
    ax_c1.set_ylim(458, 485.0)
    ax_c1.set_xticks(x)
    ax_c1.set_xticklabels(["Short\n(64.4 s)", "Long\n(220.7 s)"], fontsize=6.2)
    ax_c1.set_ylabel("Travel time (s/ped)", fontsize=6.5)

    # c2: Over-capacity exposure E
    ax_c2.bar(x[0] - w / 2, e_u2_s, width=w, color=c_u2, edgecolor=edge_c, lw=0.45, hatch="///")
    ax_c2.bar(x[0] + w / 2, e_u4_s, width=w, color=c_u4, edgecolor=edge_c, lw=0.45, hatch="///")
    ax_c2.bar(x[1] - w / 2, e_u2_l, width=w, color=c_u2_dark, edgecolor=edge_c, lw=0.45)
    ax_c2.bar(x[1] + w / 2, e_u4_l, width=w, color=c_u4_dark, edgecolor=edge_c, lw=0.45)
    for xi, (v2, v4) in enumerate([(e_u2_s, e_u4_s), (e_u2_l, e_u4_l)]):
        ax_c2.text(xi - w / 2, v2 + 0.22, f"{v2:.2f}", ha="center", va="bottom", fontsize=5.8, color="#000000", weight="normal")
        ax_c2.text(xi + w / 2, v4 + 0.22, f"{v4:.2f}", ha="center", va="bottom", fontsize=5.8, color="#000000", weight="normal")
    add_delta_bracket(ax_c2, 1 - w / 2, 1 + w / 2, 9.65, "+7.6 s", tick_h=0.40, color="#000000", fontsize=5.9, weight="normal", va_pad=0.18)
    ax_c2.set_ylim(0, 11.4)
    ax_c2.set_xticks(x)
    ax_c2.set_xticklabels(["Short\n(64.4 s)", "Long\n(220.7 s)"], fontsize=6.2)
    ax_c2.set_ylabel("Exposure $E$ (s/ped)", fontsize=6.5)

    ax_c1.legend(
        handles=[
            Patch(fc=c_u2_dark, ec=edge_c, lw=0.45, label=r"$u_2$ (Wende N, Wenyuan S)"),
            Patch(fc=c_u4_dark, ec=edge_c, lw=0.45, label=r"$u_4$ (Wende S only)"),
        ],
        loc="upper center", ncol=2, fontsize=5.8, bbox_to_anchor=(1.15, 1.40),
        columnspacing=1.0, handlelength=1.15, frameon=False,
    )

    # ---- Panel d: Preference-reversal crossover curve ----
    add_panel_label(ax_d, "d", x=-0.14, y=1.08)
    style_closed_box(ax_d, lw=0.50)
    ax_d.set_title(r"Cost difference $J_\alpha(u_4) - J_\alpha(u_2)$", loc="left", pad=4, fontsize=6.7)

    alpha_grid = np.linspace(0.05, 1.05, 200)
    alpha_pts = np.array([1.0, 0.5, 1.0 / 3.0, 0.25, 0.2, 0.1, 0.05])
    diff_short = alpha_grid * (t_u4_s - t_u2_s) + (e_u4_s - e_u2_s)
    diff_long = alpha_grid * (t_u4_l - t_u2_l) + (e_u4_l - e_u2_l)
    pts_short = alpha_pts * (t_u4_s - t_u2_s) + (e_u4_s - e_u2_s)
    pts_long = alpha_pts * (t_u4_l - t_u2_l) + (e_u4_l - e_u2_l)
    alpha_star = (e_u4_l - e_u2_l) / (t_u2_l - t_u4_l)

    ax_d.axhline(0, color=INK["muted"], lw=0.65, ls="--", zorder=1)

    ax_d.plot(alpha_grid, diff_short, color="#2e8b75", lw=1.35, label="Short dwell (64.4 s)", zorder=4)
    ax_d.scatter(alpha_pts, pts_short, s=14, color="#2e8b75", edgecolor="white", lw=0.45, zorder=5)
    ax_d.plot(alpha_grid, diff_long, color=c_u4_dark, lw=1.35, ls="--", label="Long dwell (220.7 s)", zorder=4)
    ax_d.scatter(alpha_pts, pts_long, s=14, marker="s", color=c_u4_dark, edgecolor="white", lw=0.45, zorder=5)

    ax_d.scatter([alpha_star], [0.0], s=26, facecolor="white", edgecolor="#000000", lw=1.0, zorder=6)
    ax_d.annotate(
        rf"$\alpha^* = {alpha_star:.2f}$",
        xy=(alpha_star, 0.0), xytext=(0.76, -4.6),
        fontsize=6.1, color="#000000", weight="normal",
        arrowprops=dict(arrowstyle="-|>", color="#000000", lw=0.6, shrinkA=1, shrinkB=3),
    )
    ax_d.text(0.055, 7.6, r"$u_2$ lower ($>0$)", fontsize=5.8, color="#555555", weight="normal")
    ax_d.text(0.055, -8.1, r"$u_4$ lower ($<0$)", fontsize=5.8, color="#555555", weight="normal")
    ax_d.set_xlim(0.03, 1.05)
    ax_d.set_ylim(-9.4, 9.4)
    ax_d.set_xlabel(r"Travel-time weight $\alpha$", fontsize=6.6, labelpad=2)
    ax_d.set_ylabel(r"$J_\alpha(u_4)-J_\alpha(u_2)$ (eq. s/ped)", fontsize=6.4)
    ax_d.legend(loc="upper right", fontsize=5.8, bbox_to_anchor=(0.99, 0.99), frameon=False)

    save_figure_bundle(fig, HERE / "fig5_4_weight_robustness_reversal")
    print("Saved redesigned Fig 5-4")


def main():
    parser = argparse.ArgumentParser(description="Render Section 5.2 multi-modal figures.")
    parser.add_argument(
        "--only",
        choices=("all", "fig5_2", "fig5_3", "fig5_4"),
        default="all",
        help="Render only the specified figure (default: all).",
    )
    args = parser.parse_args()
    if args.only in ("all", "fig5_2"):
        plot_fig5_2()
    if args.only in ("all", "fig5_3"):
        plot_fig5_3()
    if args.only in ("all", "fig5_4"):
        plot_fig5_4()
    print(f"Done ({args.only})!")


if __name__ == "__main__":
    main()
