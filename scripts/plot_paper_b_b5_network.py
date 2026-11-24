"""Plot the held-out queue errors and the measured time between two distinct entrance areas."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from predict_paper_b_b5_network import read_events
from run_paper_b_b5_network import OUT, ROOT, SPEC, cells, load, locations


def draw():
    results=load(OUT/"results.json")["summary"]
    horizon=SPEC["bund"]["horizon_s"]
    departures=np.zeros(horizon+1); arrivals=np.zeros(horizon+1)
    for cell in cells("evaluation"):
        if cell[0]!="bund":
            continue
        folder,branch=locations(cell); cut=load(folder/"effective_config.json")["cutoff_s"]
        for t,_,kind,_,origin,target in read_events(branch):
            if 0<=t-cut<=horizon and origin!=target:
                if kind=="divert":
                    departures[t-cut]+=1
                elif kind=="tail":
                    arrivals[t-cut]+=1
    assert departures.sum()==results["bund"]["diverted"] and arrivals.sum()==results["bund"]["reached"]
    plt.rcParams.update({"font.family":"Microsoft YaHei","axes.unicode_minus":False,"svg.fonttype":"none",
                          "axes.spines.top":False,"axes.spines.right":False,"font.size":9})
    fig,(ax,bx)=plt.subplots(1,2,figsize=(8.0,3.25),gridspec_kw={"width_ratios":[0.93,1.25]})
    methods=results["hall"]["models"]
    values=[methods[k]["peak_mae"] for k in ("instant","free_speed","network")]
    bars=ax.barh([2,1,0],values,color=["#738596","#b38c5e","#39796c"],height=.47)
    ax.set_yticks([2,1,0],["请求即到队","原自由步速","标定到队时滞"]); ax.set_ylim(-.65,2.65); ax.set_xlim(0,max(values)*1.2)
    for b,v in zip(bars,values):
        ax.text(v+max(values)*.025,b.get_y()+b.get_height()/2,f"{v:.1f}",va="center")
    ax.set_xlabel("队列峰值平均绝对误差（人）"); ax.set_title("(a)  匿名双接收区",loc="left",fontsize=11)
    t=np.arange(horizon+1); total=departures.sum(); d=np.cumsum(departures)*100/total; a=np.cumsum(arrivals)*100/total
    bx.fill_between(t,a,d,color="#d8e8e4",step="post"); bx.step(t,d,where="post",color="#254a64",label="离开原入口",linewidth=1.8)
    bx.step(t,a,where="post",color="#39796c",label="实际抵达邻道",linewidth=1.8)
    bx.set(xlim=(0,horizon),ylim=(0,105),xlabel="措施启用后时间（秒）",ylabel="占全部改道人次（%）")
    bx.set_title("(b)  外滩多层通道",loc="left",fontsize=11); bx.legend(loc="lower right",frameon=False,fontsize=8)
    for a in (ax,bx):
        a.grid(axis="x" if a is ax else "y",color="#e0e4e5",linewidth=.6); a.set_axisbelow(True)
    fig.subplots_adjust(left=.14,right=.985,bottom=.22,top=.87,wspace=.43)
    base=ROOT/"doc/record/assets/2026-11-24_B5到队时滞与跨通道改道检验"
    base.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(base.with_suffix(".svg")); fig.savefig(base.with_suffix(".png"),dpi=600); plt.close(fig)


if __name__=="__main__":
    draw()
