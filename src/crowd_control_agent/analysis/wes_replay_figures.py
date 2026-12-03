"""History-level paired peaks and hidden-state contrasts for three sites."""
from pathlib import Path

from .ivr_replay import ACTIONS, LABELS
from .ivr_replay_figures import BLUE, BROWN, GRAY, GREEN, save
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator


def paired(out, stem, cfg, groups):
    fig, axes = plt.subplots(1, 3, figsize=(11.6, 4.5))
    fig.subplots_adjust(left=.065, right=.985, top=.77, bottom=.20, wspace=.31)
    for ax, (site, label) in zip(axes, LABELS.items(), strict=True):
        fixed = cfg["fixed_actions"][site]
        summary = groups["publication"][site][fixed]
        pairs = [r for r in summary["tasks"] if r["paired"]]
        for y, row in enumerate(pairs):
            usual, action = row["usual_wes"], row["wes"]
            ax.hlines(y, min(usual, action), max(usual, action), colors="#a2adb3", linewidth=1.3)
            ax.plot(usual, y, "o", markerfacecolor="white", markeredgecolor=BLUE, ms=7)
            ax.plot(action, y, "D", color=GREEN, ms=3.6)
        ax.set_yticks(range(len(pairs)), [r["history"].upper() for r in pairs])
        ax.set_ylim(len(pairs)-.45, -.55)
        ax.set_title(f"{label} · {len(pairs)}/{summary['registered']} 段完整配对\n{ACTIONS[fixed]}", fontsize=10, pad=12)
        ax.set_xlabel("可核验位置的任务平均 WES（%）", fontsize=9)
        format_axis(ax)
    legend = [Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=BLUE, label="维持现状"),
              Line2D([], [], marker="D", ls="", color=GREEN, label="固定干预")]
    fig.legend(handles=legend, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(.5, .008))
    fig.suptitle("同一段留出客流，维持现状与固定干预的超限幅度", y=.97, fontsize=15)
    return save(fig, out, stem, "逐历史配对")


def format_axis(ax):
    ax.set_xlim(left=-max(1, ax.get_xlim()[1]*.035))
    ax.xaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
    ax.tick_params(length=0, labelsize=8)
    ax.grid(axis="x", color="#dee4e7", lw=.65)
    ax.set_axisbelow(True)


def conditional(out, stem, groups):
    menus = {"station": (["usual", "open_east", "open_west"], ["维持现状", "开东闸", "开西闸"], "西行占比", "%"),
             "gorge": (["two_way", "meter", "loop", "loop_meter"], ["维持双向", "暂缓放行", "单向环线", "环线＋暂缓"],
                       "后续到达", " 人"),
             "bund_waterfront": (["two_way", "metered", "split"], ["维持双向", "7 号波次限流", "6、7 号分向"],
                                 "观景停留上限", " 秒")}
    fig, axes = plt.subplots(1, 3, figsize=(11.8, 4.0))
    fig.subplots_adjust(left=.085, right=.975, top=.76, bottom=.24, wspace=.52)
    for ax, (site, label) in zip(axes, LABELS.items(), strict=True):
        keys, names, cond, unit = menus[site]
        for i, (value, actions) in enumerate(sorted(groups["conditions"][site].items(), key=lambda p:int(p[0]))):
            color = BLUE if i == 0 else BROWN
            offset = -.13 if i == 0 else .13
            for j, key in enumerate(keys):
                s = actions[key]
                ys = j+offset
                vals = [r["wes"] for r in s["tasks"]]
                ax.hlines(ys, min(vals), max(vals), colors=color, lw=1.3)
                ax.plot(s["action"]["mean"], ys, "o" if i==0 else "D", ms=5, color=color,
                        label=f"{cond} {value}{unit}" if j==0 else None)
        ax.set_title(label, fontsize=11, pad=12)
        ax.set_yticks(range(len(keys)), names)
        ax.set_ylim(len(keys)-.55, -.55)
        ax.set_xlabel("可核验位置的平均 WES（%）", fontsize=9)
        ax.legend(loc="upper center", bbox_to_anchor=(.5, -.23), frameon=False, fontsize=8,
                  ncol=2, handletextpad=.25, columnspacing=.65)
        format_axis(ax)
    fig.suptitle("改变流向、到达人数或观景时长后，哪项措施能减轻超限？", y=.965, fontsize=14)
    fig.text(.5, .018, "点为两段历史的均值，横线连接两段历史的取值。每段先平均两个未来随机次序。", ha="center", fontsize=8, color=GRAY)
    return save(fig, out, stem, "客流状态与措施")


def render(out, stem, cfg, groups):
    path = Path("C:/Windows/Fonts/msyh.ttc")
    if path.exists():
        font_manager.fontManager.addfont(path)
    with plt.rc_context({"font.family":["Microsoft YaHei", "DejaVu Sans"], "font.size":9,
                         "axes.unicode_minus":False, "svg.fonttype":"none", "svg.hashsalt":"paper-b-wes",
                         "axes.spines.top":False, "axes.spines.right":False, "axes.edgecolor":"#97a5ae"}):
        return paired(out, stem, cfg, groups) + conditional(out, stem, groups)
