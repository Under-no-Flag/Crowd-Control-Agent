"""Figures for archived interventions and the underlying physical comparisons."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter

from .ivr_replay import ACTIONS, LABELS


BLUE, GREEN, BROWN, GRAY = "#274967", "#276f62", "#9b6232", "#78828b"
GROUPS = {"all": "全部留出", "common_admissible_alternative": "有共同达标措施",
          "no_common_alternative_with_reversal": "隐状态反转", "all_controls_overloaded": "全部超载"}


def save(fig, folder, stem, suffix):
    files = [folder / f"{stem}_{suffix}.{ext}" for ext in ("svg", "png")]
    fig.savefig(files[0], facecolor="white")
    fig.savefig(files[1], dpi=600, facecolor="white")
    plt.close(fig)
    return files


def rates(folder, cfg, groups):
    fig, axes = plt.subplots(1, 3, figsize=(11.8, 3.65), sharex=True, sharey=True)
    fig.subplots_adjust(left=.16, right=.94, top=.72, bottom=.22, wspace=.18)
    for ax, (site, label) in zip(axes, LABELS.items(), strict=True):
        panel = {r["group"]: r for r in groups if r["panel"] == "publication" and r["site"] == site
                 and r["policy"] == cfg["fixed_actions"][site] and r["order"] == "both"}
        ax.set_title(f"{label}\n{ACTIONS[cfg['fixed_actions'][site]]}", fontsize=10, linespacing=1.5, pad=13)
        for i, group in enumerate(GROUPS):
            if group not in panel:
                ax.text(0.5, i, "无样本", color=GRAY, va="center", ha="center", fontsize=8)
                continue
            row = panel[group]
            for offset, key, color, marker in ((-.13, row["ivr"]["0"], BROWN, "o"),
                                               (.13, row["usual_spatial"], BLUE, "s")):
                ax.hlines(i+offset, key["low"], key["high"], colors=color, lw=1.6)
                ax.plot(key["low"], i+offset, marker=marker, color=color, markersize=4)
                if key["missing"]:
                    ax.plot(key["high"], i+offset, marker=marker, markerfacecolor="white",
                            markeredgecolor=color, markersize=4)
            ax.text(1.075, i, str(row["n"]), color=GRAY, va="center", ha="center", fontsize=8, clip_on=False)
        ax.text(1.075, 1.02, "回放数", color=GRAY, ha="center", va="bottom", fontsize=7.5,
                transform=ax.get_xaxis_transform())
        ax.set_xlim(-.02, 1.025)
        ax.set_ylim(3.6, -.6)
        ax.set_xticks([0, .25, .5, .75, 1])
        ax.xaxis.set_major_formatter(PercentFormatter(1, 0))
        ax.set_yticks(range(len(GROUPS)), list(GROUPS.values()))
        ax.grid(axis="x", color="#dde4e9", linewidth=.65)
        ax.tick_params(axis="both", length=0, labelsize=8)
        ax.set_axisbelow(True)
    fig.suptitle("三场景固定干预的越限率与维持现状的空间越限率", fontsize=15, y=.96)
    handles = [Line2D([], [], color=BROWN, marker="o", label="固定干预 IVR（档案可核验口径）"),
               Line2D([], [], color=BLUE, marker="s", label="维持现状空间越限率"),
               Line2D([], [], color=GRAY, marker="o", markerfacecolor="white", label="缺失分支形成的上界")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=8.5, bbox_to_anchor=(.53, .03))
    return save(fig, folder, cfg["id"], "分工况对照")


def mechanisms(folder, cfg, rows, series):
    fig, axes = plt.subplots(2, 3, figsize=(11.8, 6.2))
    fig.subplots_adjust(left=.07, right=.975, top=.78, wspace=.37, hspace=.65, bottom=.14)
    paired = [r for r in rows if r["panel"] == "inspection" and not r["delay"]
              and r["policy"] == cfg["fixed_actions"][r["site"]]]
    # Same history and future order across the two conditions in each scene.
    selected = {"station": ("h01", 0), "gorge": ("h01", 0), "bund_waterfront": ("h01", 0)}
    for col, (site, (history, order)) in enumerate(selected.items()):
        cases = sorted([r for r in paired if r["site"] == site and (r["history"], r["order"]) == (history, order)],
                       key=lambda r: int(r["condition"]))
        for i, r in enumerate(cases):
            ax = axes[i, col]
            action, base = r["action"], r["baseline"]
            if site == "station":
                fields = ["peak", "max_completed_per_window"]
                thresholds = [105, 170]
                unit = "占对应阈值比例"
                names = ["闸前瞬时峰值", "楼梯滚动60秒流量"]
                values = [r["usual_metrics"], r["action_metrics"]]
                bars(ax, values, fields, thresholds, names, unit)
                subtitle = f"西行占比 {r['condition']}%"
            elif site == "gorge":
                by_action = {s["action"]: s for s in series
                             if (s["site"], s["history"], s["order"], s["world"]) == (site, history, order, r["world"])}
                for arm, color in ((base, BLUE), (action, GREEN)):
                    data = by_action[arm]
                    bridge = [max(cell) for cell in zip(*(data["series"][f"cell{j}"] for j in range(5)), strict=True)]
                    ax.plot(data["time"], bridge, color=color, linewidth=1.15)
                ax.axhline(20, linestyle="--", color=BROWN, lw=.9)
                ax.set_ylabel("桥面最满分格（人）")
                ax.set_xlabel("模拟时刻（秒）", labelpad=2)
                ax.grid(axis="y", color="#e2e5e9", linewidth=.6)
                subtitle = f"截点后到达 {r['condition']} 人"
            else:
                fields = ["peak_6_down", "peak_7_up"]
                values = [r["usual_metrics"], r["action_metrics"]]
                bars(ax, values, fields, [45, 45], ["6号下行入口", "7号上行入口"], "峰值 ÷ 45人")
                subtitle = f"剩余观景参数上限 {r['condition']} 秒"
            ax.set_title(subtitle, fontsize=9, pad=8)
            ax.tick_params(length=0, labelsize=8)
            ax.spines[["top", "right"]].set_visible(False)
        position = axes[0, col].get_position()
        fig.text(position.x0+position.width/2, .857, LABELS[site], ha="center", fontsize=11, color=BLUE)
    fig.suptitle("同一历史与未来次序下的两组客流状态", fontsize=15, y=.965)
    handles = [Line2D([], [], color=BLUE, linewidth=2, label="维持现状"),
               Line2D([], [], color=GREEN, linewidth=2, label="场景固定措施"),
               Line2D([], [], color=BROWN, linestyle="--", label="空间参照阈值")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=8.5, bbox_to_anchor=(.5, .007))
    return save(fig, folder, cfg["id"], "配对机理")


def bars(ax, values, fields, thresholds, names, unit):
    for offset, r, color in zip((-.18, .18), values, (BLUE, GREEN), strict=True):
        xs = [i+offset for i in range(len(fields))]
        ratings = [r[k]/limit for k, limit in zip(fields, thresholds, strict=True)]
        ax.bar(xs, ratings, width=.33, color=color, zorder=2)
        for x, y, key in zip(xs, ratings, fields, strict=True):
            ax.text(x, y+.025, str(r[key]), ha="center", va="bottom", fontsize=7.5)
    ax.axhline(1, linestyle="--", color=BROWN, lw=.9)
    ax.set_ylim(0, max(1.39, ax.get_ylim()[1]+.19))
    ax.set_xticks(range(len(names)), names)
    ax.set_ylabel(unit)
    ax.grid(axis="y", color="#e2e5e9", linewidth=.6)


def render(folder, cfg, groups, rows, series):
    windows_font = Path("C:/Windows/Fonts/msyh.ttc")
    if windows_font.is_file():
        font_manager.fontManager.addfont(windows_font)
    known = {font.name for font in font_manager.fontManager.ttflist}
    fonts = [name for name in ("Microsoft YaHei", "Noto Sans CJK SC", "DejaVu Sans") if name in known]
    with plt.rc_context({"font.family": fonts,
                         "font.size": 9, "axes.unicode_minus": False, "svg.fonttype": "none",
                         "svg.hashsalt": "paper-b-ivr-replay", "axes.edgecolor": "#97a5ae",
                         "axes.spines.top": False, "axes.spines.right": False}):
        return rates(folder, cfg, groups) + mechanisms(folder, cfg, rows, series)
