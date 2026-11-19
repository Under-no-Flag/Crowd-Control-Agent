"""Display the stages from native history acceptance to execution outcomes."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from experiment_paper_b_baselines import load


def plot(out):
    spec=load(out/"registration.json")
    arms=spec["arms"]
    members=load(out/"membership.json")
    curve=load(out/"risk_coverage.json")
    rows=[next(r for r in curve if (r["arm"],r["budget"],r["method"],r["threshold"])==
         (arm,spec["primary_budget"],"boundary","natural")) for arm in arms]
    has=[sum(r["histories"]>0 for r in members if r["arm"]==a) for a in arms]
    y=np.arange(len(arms))
    fig,axes=plt.subplots(1,2,figsize=(9.6,3.7),sharey=True,layout="constrained")
    ax=axes[0]
    ax.barh(y-.17,has,height=.31,label="At least one work history",color="#a7c3d1")
    ax.barh(y+.17,[r["direct"] for r in rows],height=.31,label="Direct recommendation",color="#20677a")
    ax.set_xlim(0,spec["tasks"]+.7)
    ax.set_xticks(range(0,spec["tasks"]+1,2))
    ax.set_yticks(y,["Original only","Nearest match","All matches","All, unscreened"])
    ax.invert_yaxis()
    ax.set_xlabel("Decision histories (out of 12)")
    ax.legend(loc="upper center",bbox_to_anchor=(.5,-.20),ncol=1,frameon=False,fontsize=8)
    ax=axes[1]
    violations=[round(2*spec["tasks"]*r["violation"]) for r in rows]
    ax.barh(y,violations,height=.43,color="#84533f")
    for i,v in enumerate(violations):
        ax.text(v+.15,i,str(v),va="center")
    ax.set_xlim(0,max(violations+[1])+2)
    ax.set_xlabel("Reference worlds above the queue limit (out of 24)")
    for a in axes:
        a.spines[["right","top"]].set_visible(False)
        a.grid(axis="x",alpha=.16)
        a.set_axisbelow(True)
    fig.suptitle(f"Native work-history screening at the {spec['primary_budget']}-cell budget")
    fig.savefig(out/"screening_and_execution.png",dpi=175)
    plt.close(fig)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    plot(p.parse_args().out)
