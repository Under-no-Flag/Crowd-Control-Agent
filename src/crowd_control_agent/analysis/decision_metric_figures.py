"""Plots of task-level service reduction and safe-action coverage."""
from pathlib import Path
from .ivr_replay import LABELS
from .ivr_replay_figures import BLUE, GREEN, BROWN, save
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D


def ranges(ax, y, lo, hi):
    ax.hlines(y,lo,hi,color=GREEN,lw=2)
    ax.plot(lo,y,"o",color=GREEN,ms=5)
    if hi>lo:
        ax.plot(hi,y,"o",mec=GREEN,mfc="white",ms=5)


def main_figure(out,stem,groups,replay):
    fig,axes=plt.subplots(1,3,figsize=(11.2,3.45),sharey=True)
    fig.subplots_adjust(left=.15,right=.975,top=.71,bottom=.23,wspace=.32)
    for i,site in enumerate(LABELS):
        s=groups[f"常规/{site}/{replay['fixed_actions'][site]}"]
        lo=100*s["hits"]/s["n"]
        ranges(axes[0],i,lo,lo+100*s["hit_unknown"]/s["n"])
        for ax,key in zip(axes[1:],("rdr","npr_feasible")):
            v=s[key]
            if v["mean"] is None:
                ax.text(.04,i,"无可评分任务",transform=ax.get_yaxis_transform(),va="center",fontsize=8)
            else:
                ax.errorbar(v["mean"],i,xerr=v["se"],fmt="D",color=BLUE,capsize=3,ms=5)
                ax.annotate(f"n={v['n']}",(v["mean"],i),xytext=(0,9),textcoords="offset points",ha="center",fontsize=7)
    axes[0].set_yticks(range(3),["车站 · 开东闸","窄桥 · 暂缓放行","外滩 · 6、7号分向"])
    axes[0].set_xlim(-4,103)
    axes[0].set_ylim(2.55,-.55)
    for ax,title in zip(axes,("安全有效干预率 · 全任务","相对延误削减率","可行选择的相对全知后悔率")):
        ax.set_title(title,fontsize=10,pad=10)
        ax.set_xlabel("%")
        ax.grid(axis="x",color="#dce3e7",lw=.65)
        ax.axvline(0,color="#788790",lw=.6)
        ax.tick_params(length=0,labelsize=8)
    fig.suptitle("相同历史与未来次序下的三项固定干预",fontsize=15,y=.97)
    fig.text(.53,.035,"左图实点为已确认比例，空点为纳入未定任务后的上界。其余两图为历史均值和一个标准误。",ha="center",fontsize=8)
    return save(fig,out,stem,"常规留出")


def conditions_figure(out,stem,groups):
    settings={"station":(["18","82"],["open_east","open_west","field_dispatch"],["开东闸","开西闸","按队列开闸"],["西行 18%","西行 82%"]),
              "gorge":(["96","288"],["meter","loop","loop_meter"],["暂缓放行","单向环线","环线＋暂缓"],["后续 96 人","后续 288 人"]),
              "bund_waterfront":(["48","100"],["metered","down_only","split"],["7号波次限流","7号只下","6、7号分向"],
                                 ["停留上限 48 秒","停留上限 100 秒"])}
    fig,axes=plt.subplots(1,3,figsize=(11.8,3.95))
    fig.subplots_adjust(left=.08,right=.97,top=.75,bottom=.27,wspace=.52)
    for ax,(site,(conditions,policies,names,labels)) in zip(axes,settings.items(),strict=True):
        for ix,condition in enumerate(conditions):
            for y,policy in enumerate(policies):
                key="gain" if site=="gorge" else "rdr"
                s=groups[f"条件/{site}/{condition}/{policy}"][key]
                if s["mean"] is not None:
                    value=s["mean"]/1000 if site=="gorge" else s["mean"]
                    ax.plot(value,y+(-.13 if ix==0 else .13),"o" if ix==0 else "D",ms=5,
                            color=BLUE if ix==0 else BROWN)
        ax.set_title(LABELS[site],pad=12,fontsize=11)
        ax.set_yticks(range(3),names)
        ax.set_ylim(2.5,-.5)
        ax.axvline(0,color="#67787f",lw=.9)
        ax.grid(axis="x",lw=.6,color="#e0e6e9")
        ax.set_xlabel("相对现状的净减负（千人秒）" if site=="gorge" else "相对现状的延误削减率（%）",fontsize=8)
        ax.tick_params(labelsize=8,length=0)
        legend=[Line2D([],[],ls="",marker=m,color=c,label=l,ms=5) for m,c,l in zip(("o","D"),(BLUE,BROWN),labels)]
        ax.legend(handles=legend,ncol=2,loc="upper center",bbox_to_anchor=(.5,-.23),frameon=False,fontsize=8,
                  handletextpad=.2,columnspacing=.6)
    fig.suptitle("改变流向、到达量与观景时长，措施还能减负吗？",y=.97,fontsize=14)
    fig.text(.5,.025,"每个条件含两段历史。正值表示减负。窄桥低负荷现状代价接近零，图中使用原单位。",ha="center",fontsize=8)
    return save(fig,out,stem,"客流条件")


def render(out,stem,groups,replay):
    font=Path("C:/Windows/Fonts/msyh.ttc")
    if font.exists():
        font_manager.fontManager.addfont(font)
    with plt.rc_context({"font.family":["Microsoft YaHei","DejaVu Sans"],"font.size":9,
                         "svg.fonttype":"none","svg.hashsalt":"paper-b-decision","axes.unicode_minus":False,
                         "axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#9aabb3"}):
        return main_figure(out,stem,groups,replay)+conditions_figure(out,stem,groups)
