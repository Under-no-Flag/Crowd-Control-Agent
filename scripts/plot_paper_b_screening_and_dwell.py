"""Plot event-level screening contrasts and paired whole-system service effects."""
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

from run_paper_b_bund_direction import load
from run_paper_b_l3_dwell_action_cross import context as dwell_context
from run_paper_b_screen_region_factorial import context


def screening():
    _,_,_,_,out,_=context()
    table={(r["group"],r["arm"],r["region"]):r for r in load(out/"operating_results.json")}
    labels=[("coarse","both","粗条件＋双区"),("joint","target","相容＋单区"),("joint","both","相容＋双区"),
            ("matched_size","both","同数量抽取＋双区"),("rule","both","预约规则"),("maintain","both","维持基准")]
    fig,axes=plt.subplots(1,2,figsize=(9.2,3.8),layout="constrained",sharey=True)
    for ax,group,title in zip(axes,["primary","lower_long"],["全组 24 段 · 140 秒","低负荷 12 段 · 240 秒"],strict=True):
        for key,color,symbol,offset,legend in [("harm","#b94e30","o",-.1,"实际处置有害率"),("direct","#176483","s",.1,"直接建议覆盖率")]:
            vals=[100*table[group,arm,zone][key] for arm,zone,_ in labels]
            ax.scatter(vals,[i+offset for i in range(len(labels))],s=42,marker=symbol,color=color,label=legend)
        ax.set(xlim=(-4,104),xticks=[0,25,50,75,100],xlabel="百分比",title=title,
               yticks=range(len(labels)),yticklabels=[v[2] for v in labels],ylim=(len(labels)-.5,-.5))
        ax.grid(axis="x",alpha=.18)
        ax.spines[["top","right"]].set_visible(False)
    axes[0].legend(frameon=False,loc="upper center",bbox_to_anchor=(.5,-.2),ncol=2,fontsize=8)
    fig.savefig(out/"risk_and_coverage.png",dpi=180)
    plt.close(fig)


def dwell():
    cfg,_,_,out,_,seeds=dwell_context()
    rows=load(out/"paired_interactions.json")
    fig,ax=plt.subplots(figsize=(7.2,4.0),layout="constrained")
    actions=list(dict.fromkeys(r["action"] for r in rows))
    for k,a in enumerate(actions):
        x=[next(r["interaction"] for r in rows if r["seed"]==s and r["action"]==a) for s in seeds]
        ax.scatter(x,[i+(.11 if k else -.11) for i in range(len(seeds))],label=f"固定措施 {k+1}",
                   marker="s" if k else "o",color="#b94e30" if k else "#176483",s=45)
    ax.axvline(0,color="#666666",lw=1,ls="--")
    ax.set(yticks=range(len(seeds)),yticklabels=[f"事件 {i+1}" for i in range(len(seeds))],
           ylim=(len(seeds)-.5,-.5),xlabel="驻留变化引起的措施效果差（人·秒）",title="同一可见历史、同一固定措施，分别对照各自的基准")
    ax.spines[["top","right"]].set_visible(False)
    ax.grid(axis="x",alpha=.2)
    ax.legend(frameon=False,loc="best")
    fig.savefig(out/"dwell_interaction.png",dpi=180)
    plt.close(fig)


if __name__=="__main__":
    font_manager.fontManager.addfont("C:/Windows/Fonts/msyh.ttc")
    plt.rcParams.update({"font.family":"Microsoft YaHei","axes.unicode_minus":False,"font.size":10})
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel",choices=["screening","dwell"])
    (screening if parser.parse_args().panel=="screening" else dwell)()
