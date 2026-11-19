"""Plot all histories, including abstentions, on the common L3 service panel."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from pathlib import Path

from run_paper_b_bund_direction import load
from run_paper_b_l3_shared_service import paths


def plot():
    cfg,out,native=paths()
    histories=[h["id"] for h in cfg["histories"]]
    inputs=load(out/"support_diagnosis.json")["rows"]
    results=load(out/"timing_opportunity.json")["cases"]
    events=load(out/"event_scores.json")
    font_manager.fontManager.addfont("C:/Windows/Fonts/msyh.ttc")
    plt.rcParams.update({"font.family":"Microsoft YaHei","axes.unicode_minus":False,"font.size":10})
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10,3.8),layout="constrained")
    for i,(work,color,marker) in enumerate(zip(cfg["work_histories"],["#124a66","#af542e"],["o","s"],strict=True)):
        rows=[next(r for r in inputs if r["history"]==h and r["work"]==work) for h in histories]
        assert all(not r["mask_mismatch"] for r in rows)
        ax.scatter([r["largest_scaled_error"] for r in rows],[j+(2*i-1)*.10 for j in range(len(rows))],
                   marker=marker,s=48,color=color,label=f"工作历史 {i+1}")
    ax.axvline(1,ls="--",color="#424242",label="原接纳上限")
    ax.set(xlabel="各观测分量的最大标准化差异",title="首次观测的相容性")
    for i,(color,mark) in enumerate(zip(["#124a66","#af542e"],["o","s"],strict=True),1):
        rows=[next(r for r in results if r["history"]==h and r["start"]==i) for h in histories]
        bx.scatter([r["early_minus_original"][str(cfg["score_s"])] for r in rows],
                   [j+(2*i-3)*.13 for j in range(len(rows))],s=40,marker=mark,color=color,label=f"预先指派条件 {i}")
    trend=[next(r for r in events if r["history"]==h and r["method"]=="trend" and r["budget"]==4) for h in histories]
    bx.scatter([r["rolling_minus_fixed"] for r in trend],range(len(trend)),s=45,marker="x",color="#222222",label="反馈规则（两条件均值）")
    bx.axvline(0,color="#888888",ls="--",lw=1)
    bx.set(xlabel="相对原定恢复的服务负担差（人·秒）",title="200 秒内的服务后果")
    for a in (ax,bx):
        a.set(yticks=range(len(histories)),yticklabels=histories,ylim=(len(histories)-.55,-.45))
        a.spines[["top","right"]].set_visible(False)
        a.grid(axis="x",alpha=.15)
        a.legend(loc="upper center",bbox_to_anchor=(.5,-.19),ncol=2,frameon=False,fontsize=8)
    fig.savefig(out/"service_and_support.png",dpi=180)
    plt.close(fig)


if __name__=="__main__":
    plot()
