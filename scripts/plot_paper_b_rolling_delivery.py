"""Display the paired service consequences of updating, keeping six events visible."""
import argparse
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter

from experiment_paper_b_baselines import load


def plot(out):
    data=load(out/"paired_paths.json")
    labels={"rule":"阈值反馈","point":"单点预测","cell_stratified":"分层稳健（8 格）",
            "cell_boundary":"边界优先（8 格）","stratified":"枚举稳健（9 格）"}
    chinese=font_manager.FontProperties(fname="C:/Windows/Fonts/msyh.ttc").get_name()
    with plt.rc_context({"font.family":chinese,"axes.unicode_minus":False}):
        fig,axes=plt.subplots(1,2,figsize=(10,4.4),sharex=True,sharey=True,layout="constrained")
        for ax,world,title in zip(axes,("full","alternating"),("完整兑现","隔秒兑现")):
            for i,method in enumerate(labels):
                rows=[r for r in data if r["world"]==world and r["method"]==method]
                values=[r["loss"] for r in rows]
                ax.scatter(values,[i+(k-2.5)*.06 for k in range(6)],s=26,color="#367796",alpha=.87)
                ax.scatter(mean(values),i,marker="D",facecolor="#cb7427",edgecolor="white",s=65,zorder=3)
            ax.axvline(0,color="#30383b",lw=1)
            ax.set_title(title,fontsize=12)
            ax.grid(axis="x",alpha=.19)
            ax.spines[["top","right"]].set_visible(False)
            ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:f"{x:,.0f}"))
        axes[0].set_yticks(range(len(labels)),list(labels.values()))
        axes[0].invert_yaxis()
        fig.suptitle("首次决定后继续更新，六段事件的服务成本如何变化",fontsize=15)
        fig.supxlabel("滚动减去首次固定的成本（人·秒，含切换成本；负值为改善）",fontsize=11)
        axes[0].legend(handles=[Line2D([],[],marker="o",linestyle="none",color="#367796",label="单个事件"),
                               Line2D([],[],marker="D",linestyle="none",color="#cb7427",label="六事件均值")],
                       loc="upper left",bbox_to_anchor=(.02,.53),frameon=False,fontsize=8)
        fig.savefig(out/"rolling_vs_once.png",dpi=165)
        plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    plot(parser.parse_args().out)
