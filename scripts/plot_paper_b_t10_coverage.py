"""Show achieved coverage, selective risk and the cost of actual execution."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter

from experiment_paper_b_baselines import load


def plot(out):
    data=[r for r in load(out/"curve.json") if r["budget"]==14]
    labels=[("boundary","边界优先","#176b78","o"),("stratified","标准分层","#b66a2f","x")]
    chinese=font_manager.FontProperties(fname="C:/Windows/Fonts/msyh.ttc").get_name()
    with plt.rc_context({"font.family":chinese,"axes.unicode_minus":False}):
        fig,axes=plt.subplots(1,2,figsize=(10,4),layout="constrained")
        for ax,key,title in zip(axes,("risk","loss"),("直接建议中的有害率","全事件服务负担变化")):
            for method,label,color,marker in labels:
                pts=sorted({(r["direct"]/r["n"],r[key]) for r in data if r["method"]==method and r[key] is not None})
                ax.scatter(*zip(*pts),color=color,marker=marker,label=label,s=43,alpha=.82)
            ax.axvline(2/3,ls="--",lw=1,color="#666666")
            ax.set_xlim(-.02,1.02)
            ax.xaxis.set_major_formatter(PercentFormatter(xmax=1))
            ax.set_xlabel("直接推荐覆盖率（36 段历史）")
            ax.set_title(title)
            ax.grid(alpha=.2)
            ax.spines[["right","top"]].set_visible(False)
        axes[0].set_ylim(bottom=-.004)
        axes[0].yaxis.set_major_formatter(PercentFormatter(xmax=1))
        axes[1].set_ylabel("相对均衡默认，人·秒")
        axes[1].axhline(0,color="#999999",lw=.7)
        handles,labels_=axes[0].get_legend_handles_labels()
        handles.append(Line2D([],[],ls="--",color="#666666",label="目标 2/3"))
        axes[1].legend(handles=handles,loc="best",frameon=True,fontsize=8)
        fig.suptitle("同一原生预算下各冻结阈值的实际表现",fontsize=14)
        fig.savefig(out/"coverage_risk_cost.png",dpi=175)
        plt.close(fig)


def plot_windows(out):
    rows=load(out/"window_summary.json")
    completion=out/"completion_cells.json"
    terminal=load(completion) if completion.exists() else []
    if terminal:
        rows=rows+[dict(t=900,violations=sum(r["violation"] for r in terminal),
                        cleared=sum(r["clearance_second"] is not None for r in terminal))]
    chinese=font_manager.FontProperties(fname="C:/Windows/Fonts/msyh.ttc").get_name()
    with plt.rc_context({"font.family":chinese,"axes.unicode_minus":False}):
        fig,ax=plt.subplots(figsize=(8.4,3.6),layout="constrained")
        times=[r["t"] for r in rows]
        ax.plot(times,[r["violations"] for r in rows],marker="o",linestyle="none",label="各观察窗内曾越限",color="#965732")
        if terminal:
            clear_times=sorted(r["clearance_second"] for r in terminal if r["clearance_second"] is not None)
            ax.step([times[0],*clear_times,900],[0,*range(1,len(clear_times)+1),len(clear_times)],where="post",
                    color="#176b78",label="截至该秒已完成全部请求")
        else:
            ax.plot(times,[r["cleared"] for r in rows],marker="o",label="截至窗末已完成全部请求",color="#176b78")
        ax.axvline(140,ls="--",color="#777777",lw=1,label="主评分窗")
        ax.set_xticks(times)
        ax.set_ylim(-1,37)
        ax.set_yticks(range(0,37,6))
        ax.set_xlabel("决策后模拟时间（秒）")
        ax.set_ylabel("原生分支数（共 36 条）")
        ax.grid(axis="y",alpha=.2)
        ax.spines[["top","right"]].set_visible(False)
        ax.legend(frameon=False,loc="upper left")
        ax.set_title("同一批请求在不同观察窗内的越限和完成情况")
        fig.savefig(out/"time_window.png",dpi=175)
        plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    out=parser.parse_args().out
    plot(out)
    if (out/"window_summary.json").exists():
        plot_windows(out)
