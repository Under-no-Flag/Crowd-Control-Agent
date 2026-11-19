"""Plot the audited anonymous paired trajectories at their registered horizons."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from experiment_paper_b_baselines import load


def rows(p):
    with (p/"frames.csv").open() as f:
        return list(csv.DictReader(f))[1:]


def plot(out):
    plt.rcParams.update({"font.family":"Microsoft YaHei","axes.unicode_minus":False,"font.size":10})
    fig,(left,right)=plt.subplots(1,2,figsize=(11,4.2),layout="constrained")
    seeds=load(out/"boundary_repeats/registration.json")["postcutoff_order_seeds"]
    for w,label,color in [("short_dwell","短驻留","#9b4728"),("long_dwell","长驻留","#226c84")]:
        curves=[]
        for root in [out/"evaluation/L1",*[out/"boundary_repeats"/str(s) for s in seeds]]:
            curves.append([max(int(r["q_a"]),int(r["q_b"])) for r in rows(root/w/"allocate_a")])
        t=np.arange(1,len(curves[0])+1)
        left.fill_between(t,np.min(curves[1:],axis=0),np.max(curves[1:],axis=0),color=color,alpha=.18)
        left.plot(t,curves[0],color=color,label=label,lw=2)
    left.axhline(180,color="#5c5761",ls="--",lw=1,label="合成队列上限")
    left.set(title="L1　同一调配措施的两种驻留情景",ylabel="两侧队列中较大者（人）")
    for a,label,color in [("baseline","均衡","#333333"),("allocate_a","向 A 调配","#226c84"),("allocate_b","向 B 调配","#9b4728")]:
        rr=rows(out/"recovery/evaluation/lower_demand"/a)
        pending=[sum(int(r["requests_"+s])-int(r["completed_"+s]) for s in ("a","b")) for r in rr]
        right.plot(range(1,len(rr)+1),pending,label=label,color=color,lw=1.6)
    right.axvline(140,color="#7a7a7a",ls="--",lw=1)
    right.set_yscale("symlog",linthresh=8)
    right.set_yticks([0,5,10,30,100,300,1000],labels=["0","5","10","30","100","300","1000"])
    right.set_ylim(-0.5,1000)
    right.set(title="L2　低需求世界的请求完成过程",ylabel="未完成请求（人，分段对数刻度）")
    for ax in (left,right):
        ax.set_xlabel("决策截点后时间（秒）")
        ax.legend(frameon=False)
        ax.grid(axis="y",alpha=.19)
        ax.spines[["right","top"]].set_visible(False)
    fig.savefig(out/"queue_and_recovery.png",dpi=190)
    plt.close(fig)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    plot(p.parse_args().out.resolve())
