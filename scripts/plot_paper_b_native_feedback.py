"""Publish paired loss differences, preserving the six nested development cases."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import TwoSlopeNorm
import numpy as np

from experiment_paper_b_baselines import load


def render(root):
    font_manager.fontManager.addfont("C:/Windows/Fonts/msyh.ttc")
    plt.rcParams.update({"font.family":"Microsoft YaHei","axes.unicode_minus":False})
    data=load(root/"scores.json")
    rows=list(dict.fromkeys((r["history"],r["world"]) for r in data))
    methods=["feedback_rule","rolling_point","rolling_robust","rolling_boundary"]
    tab={(r["history"],r["world"],r["policy"]):r["loss"] for r in data}
    values=np.array([[tab[h,w,m]-tab[h,w,"baseline"] for m in methods] for h,w in rows])
    maximum=max(abs(values.max()),abs(values.min()))
    fig,ax=plt.subplots(figsize=(7.6,4.5),layout="constrained")
    im=ax.imshow(values,cmap="RdBu_r",norm=TwoSlopeNorm(vmin=-maximum,vcenter=0,vmax=maximum),aspect="auto")
    ax.set_xticks(range(4),["朴素规则","滚动单点","标准稳健","边界优先"])
    labels={"balanced":"均衡","demand_a":"偏 A","demand_b":"偏 B"}
    ax.set_yticks(range(len(rows)),[h+"  "+labels[w] for h,w in rows])
    for i in range(len(rows)):
        for j in range(len(methods)):
            v=values[i,j]
            ax.text(j,i,format(v,"+d") if v else "0",ha="center",va="center",color="white" if abs(v)>.65*maximum else "#172c39")
    ax.axhline(2.5,color="white",linewidth=2)
    ax.set_title("各政策相对固定均衡的总损失差（人·秒）",pad=12)
    ax.set_xlabel("负值表示完成服务所付的累计代价较低，含切换代价",labelpad=10)
    for s in ax.spines.values(): s.set_visible(False)
    fig.colorbar(im,ax=ax,shrink=.85)
    fig.savefig(root/"paired_feedback_loss.png",dpi=160)
    plt.close(fig)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    render(p.parse_args().root.resolve())
