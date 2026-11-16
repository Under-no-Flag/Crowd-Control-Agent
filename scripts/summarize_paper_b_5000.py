"""Publish a verified, local scenario catalog and high-load diagnostics."""
import json,collections,hashlib,shutil
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'artifacts/paper_b_stage1/highload5000_dt1_20261115'
def load(p):return json.loads(p.read_text(encoding='utf8'))
def main():
    assert load(BASE/'construction_status.json')['phase']=='complete'
    assert load(BASE/'closeout_verification.json')['success']
    result=load(BASE/'supplement_evaluation.json');assert result['engineering_checks_pass']
    catalog=dict(status='verified_development_scenarios',native_dt_s=1,cutoff_s=2400,history_s=120,
                 information='23 cameras, ideal coordinates with static occlusion',independent_validation=False,worlds=[])
    resources=[]
    for s in ['short','long']:
        b=BASE/s/'u0/r0';state=load(b/'private_prestate.json');floors=dict(collections.Counter(a['floor'] for a in state['actors']))
        catalog['worlds'].append(dict(id='highload5000_'+s,phenotype='upstream_congestion',actual_cutoff_population=len(state['actors']),
             cutoff_floor_counts=floors,uncertain_dwell_people=len(state['cohort']),remaining_dwell_s=20 if s=='short' else 600,
             observation=str(b/'observation_bundle.json'),observation_sha256=hashlib.sha256((b/'observation_bundle.json').read_bytes()).hexdigest(),
             private_prestate_evaluation_only=str(b/'private_prestate.json'),baseline_replay=str(b/'bund_behavior_replay.mm'),
             controlled_replay=str(BASE/s/'u78_up/r0/bund_behavior_replay.mm')))
        for c in ['u0','u78_up']:resources.append(load(BASE/s/c/'r0/process_report.json'))
    assert len({w['observation_sha256'] for w in catalog['worlds']})==1
    (BASE/'scenario_catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf8')
    fig,axs=plt.subplots(1,2,figsize=(13,5))
    floors=catalog['worlds'][0]['cutoff_floor_counts'];names=sorted(floors,key=floors.get,reverse=True)
    bars=axs[0].barh(names,[floors[k] for k in names]);axs[0].bar_label(bars,padding=3);axs[0].set_xlim(0,max(floors.values())*1.15);axs[0].invert_yaxis();axs[0].set_xlabel('People at cutoff');axs[0].set_title('5,000 people across the whole domain')
    for s in ['short','long']:
        for c in ['u0','u78_up']:
            d=load(BASE/s/c/'r0/supplement_evaluation.json')
            axs[1].plot([t-2400 for t in d['times']],d['series']['platform'],label=s+' / '+c)
    axs[1].set_xlabel('Seconds after cutoff');axs[1].set_ylabel('Target platform occupants');axs[1].legend();axs[1].grid(alpha=.2)
    axs[1].set_title('Local platform load is reported separately')
    fig.tight_layout();fig.savefig(BASE/'highload_scenarios.png',dpi=160);plt.close(fig)
    doc=ROOT/'doc/record/2026-11-15_5000人一秒步长观测相容场景.md'
    content=doc.read_text(encoding='utf8').split('\n## 场景类型与使用边界')[0]
    content=content.replace('未满足则中止，不在低负荷下启动措施。','未满足则中止；该门槛只约束全域人数，不保证通道口或平台高负荷。')
    content+='\n## 场景类型与使用边界\n\n'
    content+=f"本组为全域拥挤、上游积压型。截点平台实际{floors.get('MainPlatform',0)}人；道路和过街瓶颈阻止负荷充分到达平台。因此工程可作为相容世界输入，但不应称为平台5000人或平台高负荷通道管控验证。\n\n"
    content+='原生非默认1秒步长与集中引导节点均可能影响拥堵；此次未区分二者贡献，也未通过现场标定。管控版本是配对比较产物，不构成推荐。17项配置、路线、群体选取与高负荷保护测试通过。\n\n'
    content+='观测沿用理想坐标与静态遮挡模型，仍有既有Blender文件版本兼容告警；不包含视频识别和动态行人遮挡验证。公开观测与仅供评价的私有全域真值在场景目录中分开标记。\n\n'
    content+=f"四次完整原生进程耗时合计{sum(r['elapsed_s'] for r in resources)/60:.2f}分钟（不是并行墙钟），最大单进程工作集{max(r['peak_working_set_bytes'] for r in resources)/2**30:.2f}GiB。\n\n"
    content+='[场景目录JSON](../../artifacts/paper_b_stage1/highload5000_dt1_20261115/scenario_catalog.json)\n\n![负荷与场景曲线](../../artifacts/paper_b_stage1/highload5000_dt1_20261115/highload_scenarios.png)\n'
    content+='\n图左为全域原生楼面分类，其中MainPlatform包含整个平台；图右为实验目标片段R_platform_4_8，两个空间口径分别标注。\n'
    content+='\n这些.mm工程用于连接已保存的.mmdb并回放。重新仿真应使用配置经paper_b_pilot.py prepare/run生成新运行目录，不能直接重跑已移除旧Journeys的回放工程，也不能覆盖本组结果。\n'
    doc.write_text(content,encoding='utf8')
    shutil.copy2(__file__,BASE/'source_snapshot/summarize_paper_b_5000.py')
    print(json.dumps(catalog,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
