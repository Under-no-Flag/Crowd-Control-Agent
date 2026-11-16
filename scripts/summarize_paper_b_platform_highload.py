"""Verified platform-loaded world catalog, figures, and honest placement history."""
import json,hashlib,collections,shutil
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import shape
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'artifacts/paper_b_stage1/platform_highload_stationary_20261115'
def load(p):return json.loads(p.read_text(encoding='utf8'))
def main():
    state=load(BASE/'construction_status.json');assert state['phase']=='complete'
    checks=load(BASE/'closeout_verification.json');assert checks['success']
    result=load(BASE/'supplement_evaluation.json');manifest=load(BASE/'manifest.json')
    region=shape(load(BASE/'geometry/research_areas.json')['areas'][0]['geometry']);rows=state['loads']
    catalog=dict(status='verified_platform_highload_development',native_dt_s=1,cutoff_s=300,history_s=120,independent_validation=False,future_external_inflow=0,
                 initial_condition='5000 pre-existing platform visitors, not road-arrival simulation',
                 compatibility_scope='Within this new pair only; not with earlier upstream-congested worlds',worlds=[])
    for s in ['short','long']:
        b=BASE/s/'u0/r0';r=next(r for r in rows if r['scenario']==s and r['control']=='u0')
        catalog['worlds'].append(dict(id='platform_highload_'+s,**r,remaining_dwell_s=20 if s=='short' else 600,
             observation=str(b/'observation_bundle.json'),observation_sha256=hashlib.sha256((b/'observation_bundle.json').read_bytes()).hexdigest(),
             private_prestate_evaluation_only=str(b/'private_prestate.json'),baseline_replay=str(b/'bund_behavior_replay.mm'),
             controlled_replay=str(BASE/s/'u78_up/r0/bund_behavior_replay.mm')))
    assert len({r['observation_sha256'] for r in catalog['worlds']})==1
    (BASE/'scenario_catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf8')
    pre=load(BASE/'short/u0/r0/private_prestate.json');ids=set(pre['cohort']);fig,axs=plt.subplots(2,1,figsize=(14,7),gridspec_kw={'height_ratios':[1,2]})
    for part in list(region.geoms) if hasattr(region,'geoms') else [region]:
        xy=np.asarray(part.exterior.coords);axs[0].fill(xy[:,1],xy[:,0],color='#e8ecef')
    for selected,color,label in [(False,'#2a7188','Shared background'),(True,'#df6628','Different remaining dwell')]:
        xyz=np.asarray([a['position'] for a in pre['actors'] if (a['id'] in ids)==selected])
        axs[0].scatter(xyz[:,2],xyz[:,0],s=3 if not selected else 9,color=color,label=label,alpha=.8)
    axs[0].set(xlabel='MassMotion Z (m)',ylabel='MassMotion X (m)',title='Actual native platform occupancy at cutoff (t = 300 s)');axs[0].legend(loc='upper left',ncol=2)
    axs[0].set_aspect('equal',adjustable='box')
    for s in ['short','long']:
        for c in ['u0','u78_up']:
            r=load(BASE/s/c/'r0/supplement_evaluation.json');axs[1].plot(np.asarray(r['times'])-300,r['series']['platform'],label=s+' / '+c)
    axs[1].axvspan(0,600,color='grey',alpha=.1);axs[1].set(xlabel='Seconds after cutoff',ylabel='Target-region occupants',title='Matched histories; different future dwell assumptions');axs[1].legend();axs[1].grid(alpha=.2)
    fig.tight_layout();fig.savefig(BASE/'platform_highload.png',dpi=160);plt.close(fig)
    d=result['comparisons']['u78_up']['difference_of_effects_mean_people'];doc=ROOT/'doc/record/2026-11-15_平台高负荷观测相容世界.md'
    text=['# 平台高负荷观测相容世界','','状态：新增平台高负荷场景及两个相容行为版本，四个原生分支完成。开发压力场景，尚非独立或现场验证。','',
          '采用5000名平台已有游客初始占用，原生dt=1秒；300秒截点，120秒公开历史，推演1200秒。初始坐标位于真实平台三角网格内，网格间距0.9m、目标片段边界内缩0.6m。原地观景等待防止默认分散等待把游客扩散到目标片段外。',
          '', '300人的剩余停留分别20/600秒；其余4700人的剩余停留为固定种子的60—1200秒分布。初态在仿真开始时建立，不在观测截点瞬移。人口中的西端/河南路标签仅表示最终回程目的地，不表示本次从这些入口自然抵达平台。',
          '', '本组不叠加未来外部来流，主要需求为已有游客下行离场；因此7/8只上在本组相当于限制下行，不能据此评价疏导上行来流的收益。',
          '', '| 行为版本 | 措施 | 全域人数 | MainPlatform人数 | 目标片段人数 | 差异人数 |','| --- | --- | ---: | ---: | ---: | ---: |']
    for r in rows:text.append('| {scenario} | {control} | {total} | {platform} | {target_region} | {cohort} |'.format(**r))
    text+=['',f'平台及目标片段均通过至少4500人的预设门槛；片段面积{region.area:.2f}m²，截点平均密度约{rows[0]["target_region"]/region.area:.3f}人/m²。该总人数条件不等同于每个通道口拥挤或现场危险阈值。',
           '', f'四分支23机公开历史逐项一致，每分支{result["observation_records"]}条记录；完整历史及除剩余停留计时器外的前态一致。新组内部相容，不与之前平台47人的观测混合。',
           '', f'基线仅开放4—8号双向；管控版本300—900秒将7/8号设为只上不下，随后恢复。D={d:.3f}人，为目标片段20分钟平均人数的措施效果差：D=(短停留管控−短停留基线)−(长停留管控−长停留基线)。正的措施效果表示平台留存人数增加，不据D大小认定措施有益或推荐现场执行。',
           '', '人口守恒、数据库、原生方向记录、用户相机、回放1Hz帧率及工程重开核验通过。20项测试通过。1秒轨迹可能漏记短连接经过，未与0.2秒进行数值等价检验；静态遮挡不含动态行人遮挡和视频识别，沿用既有Blender版本兼容告警。',
           '', '## 工程诊断记录','',
           '首个分散等待版本首帧目标片段5000人，300秒时MainPlatform仍5000人，但片段仅4351人，未通过4500人门槛。协调器停止追加分支，该次原生运行完整保留。修正版明确使用原地停留并新建目录，没有降低门槛、修改原相机或覆盖旧结果。总原生尝试为1次诊断＋4次修正版。',
           '', f'修正版原生进程耗时合计{checks["total_completed_process_seconds"]/60:.2f}分钟（非并行墙钟），最大单进程工作集{max(checks["peak_process_gib_range"]):.2f}GiB。',
           '', '观测计算对完全相同坐标复用静态射线结果，对完全相同的历史坐标、ID、时间窗复用观测结果；不进行坐标取整或降低采样，复用来源和历史哈希保存在visibility/report.json。',
           '', '[配置](../../config/paper_b_platform_highload_stationary.json) · [场景目录](../../artifacts/paper_b_stage1/platform_highload_stationary_20261115/scenario_catalog.json) · [核验](../../artifacts/paper_b_stage1/platform_highload_stationary_20261115/closeout_verification.json)',
           '', '![平台分布与曲线](../../artifacts/paper_b_stage1/platform_highload_stationary_20261115/platform_highload.png)','', '## 回放工程','']
    for r in rows:
        s,c=r['scenario'],r['control'];text.append(f'- [{s}/{c}](../../artifacts/paper_b_stage1/platform_highload_stationary_20261115/{s}/{c}/r0/bund_behavior_replay.mm)')
    text+=['','## 后续人数核对','','| 行为版本 | 措施 | 20分钟平均片段人数 | 结束时全域仍在场 |','| --- | --- | ---: | ---: |']
    for r in result['branches']:
        text.append(f'| {r["scenario"]} | {r["control"]} | {r["metrics"]["mean_platform"]:.3f} | {r["metrics"]["active_at_end"]} |')
    text+=['','运行完成表示达到1500秒仿真终点，不表示所有游客已经离场。']
    text+=['','打开后定位300秒查看共同前态。工程用于连接已保存的原生数据库回放；重新运行须经配置和脚本建立新目录。私有前态仅供评价，不替代公开观测输入。','']
    doc.write_text('\n'.join(text),encoding='utf8');shutil.copy2(__file__,BASE/'analysis_source_snapshot/summarize_paper_b_platform_highload.py')
    print(json.dumps(dict(loads=rows,D=d,observations=result['observation_records']),indent=2))
if __name__=='__main__':main()
