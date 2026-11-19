"""Compare the predeclared and calibrated cutoffs with all six held-out O3 histories."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from math import isfinite

from calibrate_paper_b_l3_o3_support import CONFIG,residual
from paper_b_pilot import ROOT
from run_paper_b_bund_direction import load


if __name__=="__main__":
    spec=load(CONFIG)
    out=ROOT/spec["panel"]
    train=load(out/"calibration_scores.json")
    test=load(out/"test_scores.json")
    thresholds=load(out/"thresholds.json")
    font_manager.fontManager.addfont("C:/Windows/Fonts/msyh.ttc")
    plt.rcParams.update({"font.family":"Microsoft YaHei","axes.unicode_minus":False,"font.size":10})
    fig,axes=plt.subplots(1,2,figsize=(9,3.7),layout="constrained",sharey=True)
    for idx,(ax,w) in enumerate(zip(axes,spec["work_histories"],strict=True)):
        ax.set_title("对工作机制 "+str(idx+1)+" 的相容性检验")
        series=[[residual(r["checks"][w]) for r in train if r["family"]==w]]
        series.extend([residual(r["checks"][w]) for r in test if r["family"]==f] for f in (*spec["work_histories"],"outside"))
        for j,vals in enumerate(series):
            # An infinite score is explicitly marked at the top in axes-relative coordinates.
            for i,val in enumerate(vals):
                pos=j+(i-(len(vals)-1)/2)*(.23/max(1,len(vals)-1))
                if isfinite(val):
                    ax.scatter(pos,val,s=26 if not j else 43,color=("#717b7e" if not j else "#165375"))
                else:
                    ax.text(pos,.97,"∞",transform=ax.get_xaxis_transform(),ha="center")
        ax.axhline(1,color="#333333",ls=":",label="原门槛")
        if thresholds[w] is not None:
            ax.axhline(thresholds[w],color="#b35027",ls="--",label="独立标定门槛")
        ax.set(xticks=range(4),xticklabels=["同机制标定","机制一留出","机制二留出","库外留出"],xlim=(-.45,3.45))
        ax.spines[["top","right"]].set_visible(False)
        ax.grid(axis="y",alpha=.12)
        ax.legend(loc="best",frameon=False,fontsize=8)
    axes[0].set_ylabel("各观测分量的最大标准化差异")
    fig.savefig(out/"calibration_and_holdout.png",dpi=180)
    plt.close(fig)
