"""Paired safety and workload on histories with complete replay costs."""
import matplotlib as mpl
import numpy as np

from .ivr_replay_figures import BLUE, BROWN, GRAY, GREEN, plt


def render(folder, stem, series, baselines):
    style = {"font.family":["Microsoft YaHei","DejaVu Sans"], "font.size":9, "axes.unicode_minus":False,
             "svg.fonttype":"none", "svg.hashsalt":"paper-b-revised", "axes.spines.top":False,
             "axes.spines.right":False}
    with mpl.rc_context(style):
        fig, axes = plt.subplots(2,3, figsize=(11.8,5.5), sharex="col", layout="constrained")
        titles = ("双端车站 · 开东侧备用闸", "窄桥 · 入口暂缓放行", "外滩 · 7 号只上、6 号只下")
        for i,(rows,base) in enumerate(zip(series,baselines,strict=True)):
            a,b = axes[:,i]
            rows = sorted((r for r in rows if r["gain"] is not None), key=lambda r:r["history"])
            common = {r["history"]:r for r in base}
            x = np.arange(len(rows))
            for offset,records,label,color,marker in (
                    (-.12,[common[r["history"]] for r in rows],"现状",GRAY,"s"),
                    (.12,rows,"干预",BLUE,"o")):
                low = np.array([r["wes_low"] for r in records])
                high = np.array([r["wes_high"] for r in records])
                a.errorbar(x+offset,low,yerr=[np.zeros_like(low),high-low],fmt=marker,ms=4,
                           capsize=2,color=color,label=label,linestyle="none")
            a.set_title(titles[i])
            a.set_ylabel("最严重有效超限（%）")
            gains = [r["gain"]/3600 for r in rows]
            b.bar(x,gains,color=[GREEN if g>=0 else BROWN for g in gains],width=.56)
            b.axhline(0,color=GRAY,lw=.7)
            b.set_ylabel("净节省（人小时）")
            b.set_xticks(x,[r["history"].upper() for r in rows],rotation=43)
            for ax in (a,b):
                ax.set_axisbelow(True)
                ax.grid(axis="y",alpha=.2)
        handles,labels = axes[0,0].get_legend_handles_labels()
        fig.legend(handles,labels,loc="outside upper center",ncols=2,frameon=False)
        fig.savefig(folder/(stem+"_同题安全与代价.svg"),metadata={"Date":None})
        fig.savefig(folder/(stem+"_同题安全与代价.png"),dpi=600)
        plt.close(fig)
