"""Plot the matched service deltas and feasibility of the actually executed resource choices."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import TwoSlopeNorm

from experiment_paper_b_baselines import load


def plot(out):
    cfg=load(out/"registration.json")
    rows=[r for r in load(out/"results.json") if r["mode"]=="natural" and r["cap"]==cfg["primary_budget"]]
    tasks=cfg["tasks"]
    methods=[("masked","stratified"),("published","rule"),("published","point"),
             ("published","stratified"),("published","boundary")]
    lookup={(r["arm"],r["method"],r["history"]):r for r in rows}
    matrix=np.array([[lookup[a,m,h["id"]]["delta"] for h in tasks] for a,m in methods])
    maximum=max(1,abs(matrix).max())
    fig,ax=plt.subplots(figsize=(9.2,4.5),layout="constrained")
    im=ax.imshow(matrix,cmap="RdBu_r",norm=TwoSlopeNorm(0,vmin=-maximum,vmax=maximum),aspect="auto")
    for i,(a,m) in enumerate(methods):
        for j,h in enumerate(tasks):
            r=lookup[a,m,h["id"]]
            suffix="*" if not r["direct"] else ""
            text=f"{r['delta']:+,.0f}{suffix}\n{int(2*r['violation'])}/2"
            ax.text(j,i,text,ha="center",va="center",size=9,color="white" if abs(r["delta"])>.64*maximum else "#192631")
    ax.set_xticks(range(len(tasks)),[h["id"]+"\n"+{"balanced":"balanced","toward_a":"A majority","toward_b":"B majority"}[h["envelope"]] for h in tasks])
    ax.set_yticks(range(len(methods)),["Masked / robust","Published / rule","Published / point","Published / robust","Published / boundary"])
    ax.set_title(f"Executed service loss and queue violations at the {cfg['primary_budget']}-cell budget",pad=12)
    ax.set_xlabel("First line: mean change from U0 (person·s); * default after abstention.\nSecond line: reference worlds above the queue limit.")
    fig.colorbar(im,ax=ax,pad=.025,label="Change from U0 (person·s)",shrink=.85)
    fig.savefig(out/"paired_execution.png",dpi=170)
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    plot(parser.parse_args().out)
