"""Plot attainable coverage points and held-out errors in predicted feasible action sets."""
import argparse
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

from experiment_paper_b_baselines import load


def render(out):
    font_manager.fontManager.addfont("C:/Windows/Fonts/msyh.ttc")
    plt.rcParams.update({"font.family":"Microsoft YaHei","axes.unicode_minus":False,"font.size":10})
    budget=load(out/"registration.json")["primary_budget"]
    curves=load(out/"coverage/curves.json")
    rows=[r for r in curves if r["budget"]==budget]
    names={"maintain":"维持现状","rule":"业务规则","point":"单点","mean":"多情景平均",
           "random":"随机","stratified":"标准稳健","boundary":"边界优先"}
    groups=defaultdict(list)
    for m in names:
        points=sorted({(r["direct"]/r["n"],r["risk"]) for r in rows if r["method"]==m and r["risk"] is not None})
        groups[tuple(points)].append(names[m])
    fig,(ax,bx)=plt.subplots(1,2,figsize=(11.1,4.25),layout="constrained")
    colors=["#125b73","#c56036","#6a5c86","#21806e","#8e4c6e","#5a7437","#333333"]
    for i,(points,methods) in enumerate(groups.items()):
        if not points:
            continue
        x,y=zip(*points)
        label="、".join(methods)
        if len(methods)>4:
            label="、".join(methods[:4])+"、\n"+"、".join(methods[4:])
        ax.plot(x,y,marker=["o","s","^","D","v","x","+"][i],color=colors[i],fillstyle="none",
                linestyle="none",ms=7,label=label)
    ax.set(xlim=(0,1.06),ylim=(-.05,1.05),xticks=[0,.25,.5,.75,1],yticks=[0,.25,.5,.75,1],
           title="校准阈值在四段验证历史上的表现",xlabel="直接推荐的历史比例",ylabel="直接建议中的有害率")
    ax.legend(loc="upper left",fontsize=8,frameon=False)
    ax.grid(alpha=.16)
    failures={r["arm"]:r for r in load(out/"action_claims_summary.json")}
    arms=["coarse","filtered","target_only"]
    for i,(key,label,color) in enumerate([("infeasible_accepted","误放不可行动作","#bd5739"),
                                          ("feasible_rejected","未放行可行动作","#366c85")]):
        bars=bx.bar([j+(i-.5)*.34 for j in range(len(arms))],[failures[a][key] for a in arms],
                    width=.31,label=label,color=color)
        bx.bar_label(bars,padding=3)
    bx.set(xticks=range(3),xticklabels=["粗条件","历史筛选","仅目标侧"],ylabel="世界与行动配对数",
           title="各约束检查方式的逐行动误判")
    bx.set_ylim(0,max(3,max(failures[a][k] for a in arms for k in ["infeasible_accepted","feasible_rejected"])*1.35))
    bx.legend(loc="upper left",fontsize=9,frameon=False)
    bx.spines[["right","top"]].set_visible(False)
    ax.spines[["right","top"]].set_visible(False)
    fig.savefig(out/"coverage_and_action_errors.png",dpi=155)
    plt.close(fig)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    render(p.parse_args().output.resolve())
