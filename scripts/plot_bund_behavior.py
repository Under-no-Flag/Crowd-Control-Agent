"""Source-aligned visitor route and queue diagrams; optional saved-track overlays."""
import json,csv,collections
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as Patch
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
l=json.loads((ROOT/'config/geometry/bund_behavior_layout.json').read_text(encoding='utf8'))
plt.rcParams.update({'font.sans-serif':['Microsoft YaHei','DejaVu Sans'],'axes.unicode_minus':False,'svg.fonttype':'none'})
out=ROOT/'doc/record/assets';out.mkdir(parents=True,exist_ok=True)
def base(ax):
    for r in l['network']['floors']:
        g=r['polygon'];polygons=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
        for p in polygons:ax.add_patch(Patch(p[0],color='#e5e9ec',zorder=0))
    for r in l['network']['connections']:
        g=r['polygon'];ax.add_patch(Patch(g['coordinates'][0],color='#c1cbd2',zorder=1))
    ax.set_aspect('equal');ax.set_xlabel('MassMotion X（米）');ax.set_ylabel('MassMotion Z（米）');ax.grid(alpha=.15)
def segment(ax,name,color,label=None,reverse=False):
    if not l['segments'][name]:return
    p=np.array([l['portals'][n]['position'] for n in l['segments'][name]])[:,[0,2]]
    if reverse:p=p[::-1]
    ax.plot(*p.T,color=color,lw=2,label=label,zorder=3);ax.scatter(*p.T,s=6,color=color,zorder=4)
    if len(p)>1:
        k=len(p)//2;ax.annotate('',p[k],p[k-1],arrowprops=dict(arrowstyle='->',color=color,lw=2))
def queues(ax,name):
    for k,r in enumerate(l['queue_sets'][name]):
        p=np.array(r['polygon']['coordinates'][0]);ax.add_patch(Patch(p,facecolor='#f6bd60' if k<3 else '#e68b91',edgecolor='#84551a',alpha=.8,zorder=5))
        center=p[:-1].mean(0);ax.text(*center,str(k+1) if k<3 else '回溢',ha='center',va='center',fontsize=8,zorder=6)
fig,axes=plt.subplots(1,2,figsize=(16,9),gridspec_kw={'width_ratios':[1.45,1]})
for ax in axes:base(ax)
segment(axes[0],'nj_west_to_henan','#067a9c','向东来流 / 短距离中间目标')
segment(axes[0],'henan_cross','#067a9c');segment(axes[0],'nj_henan_to_east','#067a9c')
segment(axes[0],'tour_04','#db7823','平台游览至10号')
segment(axes[0],'lower_return','#7554a3','10号下行后返回陈毅广场')
axes[0].text(-1460,460,'南京路步行街西端');axes[0].text(-590,170,'河南中路入口');axes[0].text(-180,-70,'陈毅广场 / 南京东路口')
axes[0].set_xlim(-1510,240);axes[0].set_ylim(-270,620);axes[0].set_title('正常游览主线：原路返回两个入口');axes[0].legend(loc='upper left',fontsize=9)
segment(axes[1],'east_to_cross','#067a9c','直行批次：南京东路过街')
segment(axes[1],'north_approach','#ca4771','北向批次：西侧绕行至北京东路')
segment(axes[1],'west_to_beijing','#ca4771')
for name,color in [('BC_CrossNanjingSouth','#067a9c'),('BC_CrossBeijing','#ca4771'),('BC_NorthSidewalkJoin','#ca4771')]:
    p=np.array([l['portals'][n]['position'] for n in next(r for r in l['overlay']['connections'] if r['name']==name)['end_portals']])[:,[0,2]];axes[1].plot(*p.T,color=color,lw=3)
for ch,r in l['events'].items():
    p=l['portals'][r['high']]['position'];axes[1].text(p[0]+3,p[2],ch.replace('channel_','')+'号',fontsize=9)
queues(axes[1],'zhongshan');axes[1].text(-65,-237,'北京东路过街');axes[1].text(-80,25,'南京东路过街');axes[1].set_xlim(-140,210);axes[1].set_ylim(-260,590);axes[1].set_title('过街分流与平台通道分开配置');axes[1].legend(loc='upper left',fontsize=8)
fig.suptitle('参考世界行人行为：示例需求120人；空间依据现有场景与道路定位',fontsize=15);fig.tight_layout()
for ext in ['png','svg']:fig.savefig(out/('2026-11-12_参考世界游览与分流路线.'+ext),dpi=180)
plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(14,4.5))
for ax,name,title in zip(axes,['henan','zhongshan'],['河南中路路口','中山东一路路口']):
    base(ax);queues(ax,name);p=np.array([l['portals'][r['portal']]['position'] for r in l['queue_sets'][name]])[:,[0,2]]
    for a,b in zip(p[:0:-1],p[-2::-1]):ax.annotate('',b,a,arrowprops=dict(arrowstyle='->',color='#af4b18',lw=2),zorder=7)
    ax.set_xlim(p[:,0].min()-18,p[:,0].max()+22);ax.set_ylim(p[:,1].min()-13,p[:,1].max()+13);ax.set_title(title+'：3→2→1→过街（红色为上游回溢）')
fig.tight_layout()
for ext in ['png','svg']:fig.savefig(out/('2026-11-12_两路口三等待区与上游回溢.'+ext),dpi=180)
plt.close(fig)
print('Saved route and queue diagrams to',out)
