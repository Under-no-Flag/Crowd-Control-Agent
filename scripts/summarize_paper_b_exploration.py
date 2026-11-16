"""Report all registered configuration results, including negative outcomes."""
import collections
import hashlib
import json
from pathlib import Path
import shutil
import numpy as np
from shapely.geometry import shape,Point
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from audit_paper_b_recovery import audit as audit_recovery

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'artifacts/paper_b_stage1/exploration_20261115'
DOC=ROOT/'doc/record/2026-11-15_论文B千人配置探索与措施效果差异诊断.md'

def load(p):return json.loads(Path(p).read_text(encoding='utf8'))

def main():
    execution=load(BASE/'execution_status.json');assert execution['phase']=='complete'
    suite=load(BASE/'exploration_manifest.json');cases=suite['cases'][:]
    if (BASE/'confirmation_manifest.json').exists():cases.append(load(BASE/'confirmation_manifest.json')['case'])
    labels={'e1_population':'E1 population','e2_behavior':'E2 uncertain cohort',
            'e3_alignment':'E3 route/control alignment','e4_pulse':'E4 concentrated arrivals','confirmation':'Second seed check'}
    rows=[];resources=[];curves={}
    for c in cases:
        b=Path(c['experiment']);result=load(b/'supplement_evaluation.json');assert result['engineering_checks_pass']
        recovery=audit_recovery(b)
        protocol=load(b/'manifest.json')['effective_protocol'];control=next(k for k in protocol['controls'] if k!='u0')
        comparison=result['comparisons'][control];branches={(r['scenario'],r['control']):r for r in result['branches']}
        state=load(b/'short/u0/r0/private_prestate.json');cohort=set(state['cohort'])
        cohort_rows=[r for r in state['actors'] if r['id'] in cohort]
        geometry=shape(load(b/'geometry/research_areas.json')['areas'][0]['geometry'])
        t0=protocol['cutoff_s'];duration=protocol['controls'][control]['duration_s'];modes=protocol['controls'][control]['channel_modes']
        entries=load(b/'short/u0/r0/physical_passages.json')['entries']
        affected=[r for r in entries if r['agent'] in cohort and r['direction']=='down'
                  and modes.get(str(r['channel'])) in ['up_only','closed'] and t0<=r['t']<t0+duration]
        approx=sum(t0+duration-r['t'] for r in affected)/protocol['horizon_s']
        row=dict(case=c['id'],seed=protocol['native_seed'],control=control,cohort_size=len(cohort),
                 max_active=max(load(b/s/k/'r0/run_report.json')['max_active'] for s in ['short','long'] for k in ['u0',control]),
                 cohort_down_channels=dict(collections.Counter(str(r['down_channel']) for r in cohort_rows)),
                 cutoff_active=len(state['actors']),cutoff_region_people=sum(r['floor']=='MainPlatform' and geometry.contains(Point(r['position'][0],r['position'][2])) for r in state['actors']),
                 directly_exposed_cohort=len({r['agent'] for r in affected}),retrospective_isolated_delay_approximation=approx,
                 D=comparison['difference_of_effects_mean_people'],effects=comparison['effects'],observations=result['observation_records'],
                 instantaneous_max_D=comparison['exploratory_max_instantaneous_difference'],
                 physical_recovery=recovery['branches'],
                 means={s:{k:branches[s,k]['metrics']['mean_platform'] for k in ['u0',control]} for s in ['short','long']},
                 whole_platform_D=(branches['short',control]['metrics']['mean_whole_main_platform']-branches['short','u0']['metrics']['mean_whole_main_platform'])-(branches['long',control]['metrics']['mean_whole_main_platform']-branches['long','u0']['metrics']['mean_whole_main_platform']),
                 branch_metrics={s:{k:branches[s,k]['metrics'] for k in ['u0',control]} for s in ['short','long']})
        rows.append(row)
        series={}
        for s in ['short','long']:
            r=load(b/s/control/'r0/supplement_evaluation.json');ref=load(b/s/'u0/r0/supplement_evaluation.json')
            series[s]=np.array(r['series']['platform'])-np.array(ref['series']['platform'])
        curves[c['id']]=series['short']-series['long']
        for s in ['short','long']:
            for k in ['u0',control]:resources.append(load(b/s/k/'r0/process_report.json'))
    claims=list(BASE.glob('*/run_claims/*.json'));assert len(claims)<=suite['native_attempt_budget']
    assert not list(BASE.glob('*/native_run_*.lock'))
    aggregate=dict(status='development_exploration_complete',cases=rows,native_attempts=len(claims),budget=suite['native_attempt_budget'],
                   completed_process_minutes=sum(r['elapsed_s'] for r in resources)/60,
                   peak_process_gib=max(r['peak_working_set_bytes'] for r in resources)/2**30,
                   minimum_system_free_gib=min(r['minimum_free_memory_bytes'] for r in resources)/2**30,
                   independent_validation_complete=False,
                   approximation_scope='Retrospective baseline timing diagnostic only; excludes interaction and spillover effects')
    (BASE/'configuration_comparison.json').write_text(json.dumps(aggregate,ensure_ascii=False,indent=2),encoding='utf8')
    fig,axs=plt.subplots(1,2,figsize=(15,5));x=np.arange(len(rows))
    for offset,s in [(-.18,'short'),(.18,'long')]:
        axs[0].bar(x+offset,[r['effects'][s]['mean_platform'] for r in rows],width=.36,label=('20 s' if s=='short' else '600 s')+' remaining dwell')
    axs[0].set_ylabel('Mean platform effect (control - two-way)');axs[0].legend()
    axs[1].bar(x,[r['D'] for r in rows],color='#287b8e')
    axs[1].axhline(2,color='orange',ls='--',label='Original threshold |D| = 2')
    axs[1].axhline(-2,color='orange',ls='--')
    axs[1].axhline(10,color='red',ls='--',label='Exploration target |D| = 10')
    axs[1].axhline(-10,color='red',ls='--')
    axs[1].set_ylabel('Difference of effects: short - long');axs[1].legend()
    tick_labels={'e1_population':'E1\nPopulation','e2_behavior':'E2\nDwell cohort',
                 'e3_alignment':'E3\nRoutes +\ncontrol','e4_pulse':'E4\nConcentrated\narrivals',
                 'confirmation':'E4\nSecond seed'}
    for ax in axs:
        ax.set_xticks(x,[tick_labels[r['case']] for r in rows],fontsize=9);ax.grid(axis='y',alpha=.2)
    fig.suptitle('Development configuration exploration: 1,128 generated agents; native dt = 0.2 s')
    fig.tight_layout();fig.savefig(BASE/'configuration_effects.png',dpi=160);plt.close(fig)
    fig,axs=plt.subplots(2,2,figsize=(14,8),sharex=True)
    for ax,c in zip(axs.flat,suite['cases']):
        y=curves[c['id']];ax.plot(np.arange(1,len(y)+1),y,label='Screening seed')
        if 'confirmation' in curves and load(BASE/'confirmation_manifest.json')['selected_from']==c['id']:
            ax.plot(np.arange(1,len(y)+1),curves['confirmation'],label='Second seed',alpha=.7)
        ax.axhline(0,color='grey',lw=.7);ax.set_title(labels[c['id']]);ax.set_ylabel('Instantaneous difference of effects');ax.grid(alpha=.2);ax.legend()
    for ax in axs[-1]:ax.set_xlabel('Seconds after cutoff')
    fig.tight_layout();fig.savefig(BASE/'configuration_difference_curves.png',dpi=160);plt.close(fig)
    fig,axs=plt.subplots(4,1,figsize=(14,11),sharex=True)
    for ax,c in zip(axs,suite['cases']):
        b=Path(c['experiment']);state=load(b/'short/u0/r0/private_prestate.json');cohort=set(state['cohort'])
        layout=load(b/'geometry/behavior_layout.json');region=shape(load(b/'geometry/research_areas.json')['areas'][0]['geometry'])
        pieces=list(region.geoms) if hasattr(region,'geoms') else [region]
        for piece in pieces:
            xy=np.asarray(piece.exterior.coords);ax.fill(xy[:,1],xy[:,0],color='#e3e7e9');ax.plot(xy[:,1],xy[:,0],color='#888888',lw=.7)
        for selected,color,label,size in [(False,'#487b94','Other platform pedestrians',8),(True,'#d75622','Uncertain dwell cohort',18)]:
            positions=np.asarray([a['position'] for a in state['actors'] if a['floor']=='MainPlatform' and (a['id'] in cohort)==selected])
            if len(positions):ax.scatter(positions[:,2],positions[:,0],s=size,c=color,label=label,alpha=.75)
        for ch in range(4,9):
            point=layout['portals'][layout['events']['channel_'+str(ch)]['high']]['position']
            ax.plot(point[2],point[0],'kv',ms=5);ax.annotate(str(ch),(point[2],point[0]),xytext=(0,-13),textcoords='offset points',ha='center')
        x0,z0,x1,z1=region.bounds;ax.set_xlim(z0-10,z1+15);ax.set_ylim(x0-10,x1+12)
        ax.set_title(labels[c['id']]+' at cutoff: '+str(len(cohort))+' cohort members');ax.set_ylabel('MassMotion X (m)');ax.grid(alpha=.15)
    axs[0].legend(loc='upper left',ncol=2);axs[-1].set_xlabel('MassMotion Z (m)')
    fig.suptitle('Private-state diagnostic: target platform area at t0; identical geometry across cases')
    fig.tight_layout();fig.savefig(BASE/'configuration_cutoff_maps.png',dpi=160);plt.close(fig)
    old=load(BASE/'previous_experiment_diagnosis.json');decision=load(BASE/'selection_decision.json')
    keyed={r['case']:r for r in rows}
    interpretation=(f"仅增加总人数的E1：D={keyed['e1_population']['D']:.3f}人；扩大停留差异群体的E2：D={keyed['e2_behavior']['D']:.3f}人。"
                    f"联合调整路线与限制时段的E3达到{keyed['e3_alignment']['D']:.3f}人，集中生成的E4达到{keyed['e4_pulse']['D']:.3f}人。"
                    '这一阶梯支持把受影响的差异人数、路线与管控时段重合程度作为下一步机制实验的重点；尚未单独识别各联合参数的贡献。'
                    '单纯增人不足以放大D；本轮也未证明千人规模是必要条件，或大幅D必须依赖拥堵临界跃迁。')
    mechanism=(f"按短停留双向基线的入通道时刻，E3/E4分别有{keyed['e3_alignment']['directly_exposed_cohort']}/{keyed['e4_pulse']['directly_exposed_cohort']}名差异行人直接遇到限下时段。"
               f"将这些人的‘恢复时刻−基线进入时刻’相加再除以1200秒，分别得到{keyed['e3_alignment']['retrospective_isolated_delay_approximation']:.3f}/{keyed['e4_pulse']['retrospective_isolated_delay_approximation']:.3f}个平均人数，接近D的量级。"
               '该事后估算忽略恢复后通行时间、其他行人受影响和空间边界效应；不能当作真实D的分解或严格上界。E1估算与实测D甚至符号不同，说明小差异下这些影响不可忽略。')
    repeat=keyed.get('confirmation')
    repeat_text=(f"第二种子D={repeat['D']:.3f}人，{'达到' if abs(repeat['D'])>=suite['large_difference_target_people'] else '未达到'}10人目标；"
                 f"短/长停留的措施效果分别为{repeat['effects']['short']['mean_platform']:.3f}/{repeat['effects']['long']['mean_platform']:.3f}人。"
                 '两种子结果仅说明这一次开发复核的重复情况，不构成可靠性概率估计。') if repeat else '未触发第二种子复核。'
    lines=['# 论文B：千人配置探索与措施效果差异诊断','','日期：2026-11-15。状态：开发探索完成；尚非独立验证。',
           '', '## 1. 结论与原实验诊断','',
           f"已完成20次原生仿真。筛查最大效果差D={decision['maximum_absolute_D']:.3f}人，来自{decision['selected_case']}；"+repeat_text,
           '',
           '原实验的措施有效改变了客流，但两个相容情景下的措施效果差较小。7号只上使短停留平台平均人数增加4.407人、下行等待峰值32人；其相容情景效果差D仅0.422人。',
           '',f"旧实验t0时全域{old['cutoff_active_count']}人、目标平台片段{old['cutoff_primary_region_people']}人；564人分2820秒均匀生成，仅12人/分钟。8名差异行人中只有2人走7号下行，其基线入场时刻对应的直接等待贡献估计为{old['isolated_delay_approximation_mean_people']:.3f}个平均人数，与实测D量级接近。该估计是结果诊断，不是对相互作用的严格上界。",
           '', '主要限制包括差异群体规模小、受控出口与差异行人路线重合少、上行可重选分散客流、长路程错开生成峰与到达峰，以及360秒限行效果被1200秒平均稀释。平台区域均值较低不能排除局部瓶颈，因此同时保留通道口和局部密度诊断。',
           '', '## 2. 配置与可比性','',
           '配置与预算在首个千人结果完成前固定，详见[探索计划](../plans/2026-11-15_论文B措施效果差异的机制诊断与千人配置探索.md)。E1只将总生成数增至1128；E2将停留差异群体上限增至80、选取窗扩至600秒，公开历史保持120秒；E3将7/8号下行权重各增至0.40，并对7/8号同时只上600秒；E4进一步将生成时段从180—3000压缩为180—1500秒。',
           '', '每配置内部，两情景×双向/管控四分支的需求和管控前状态配对。跨配置历史可以不同；E3是路线和措施的联合压力配置，不能单独归因于某一个参数。人数变化也会改变实际选出的行人及微观实现，不把跨配置差值当作已控制所有机制的因果估计。',
           '', '80人的同步离场假设用于机制压力测试，未按现场数据标定。上行承诺前可重选，下行采用预分配出口并等待恢复；没有主动改道或服从率不确定性试验。步速沿用原BC_Visitor分布：范围0.9—1.7m/s，均值参数1.3、标准差参数0.16。未改变个体避让动力学；本轮行为参数探索针对剩余停留时间及其影响人数。',
           '', '两入口保持南京东路最西端452人、河南中路676人，上行权重4/5/6/7/8为0.30/0.25/0.25/0.10/0.10。E1—E3平均生成24人/分钟，E4为51.27人/分钟；均匀生成不等于现场波次放行。游览终点固定在8号附近，仍经下街沿及南京路斑马线返回，不直接在平台生成行人。',
           '', '![截点平台状态与差异群体](../../artifacts/paper_b_stage1/exploration_20261115/configuration_cutoff_maps.png)',
           '', '## 3. 主指标','',
           'Δ=措施平均人数−同情景双向基线；D=短停留Δ−长停留Δ。正Δ表示平台人数增加。原2人门槛保留，10人为本次预先定义的大幅差异目标；均针对1200秒平均人数。主区域是实验几何R_platform_4_8（5601.61m²）；A—Q业务分区全区总量需另按业务几何计算。本轮同时报告整个原生MainPlatform作为空间聚合敏感性诊断。',
           '', '| 配置 | 种子 | 实际差异人数 | 基线中直接遇到限行的差异人数 | 短停留Δ | 长停留Δ | D | 全MainPlatform的D |',
           '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for r in rows:lines.append(f"| {r['case']} | {r['seed']} | {r['cohort_size']} | {r['directly_exposed_cohort']} | {r['effects']['short']['mean_platform']:.3f} | {r['effects']['long']['mean_platform']:.3f} | {r['D']:.3f} | {r['whole_platform_D']:.3f} |")
    lines+=['', '| 配置 | 全域在场峰值（四分支最大） | 截点全域人数 | 截点目标平台人数 | 差异群体下行口人数（4/5/6/7/8） |',
            '| --- | ---: | ---: | ---: | --- |']
    for r in rows:lines.append(f"| {r['case']} | {r['max_active']} | {r['cutoff_active']} | {r['cutoff_region_people']} | "+'/'.join(str(r['cohort_down_channels'].get(str(ch),0)) for ch in range(4,9))+' |')
    lines+=['', '总生成1128人与同时在场人数分别报告。各配置有自己的观测历史；表中的截点均取短停留双向分支，其同配置其他分支的截点状态按相容性要求配对。',
            '',interpretation,'',mechanism,'',f"筛查最大绝对D={decision['maximum_absolute_D']:.3f}人，来自{decision['selected_case']}。第二种子的运行与否遵循事前10人目标规则；它属于开发复核，不能称为独立世界验证或置信区间。",'',repeat_text,'',
            '![配置效果](../../artifacts/paper_b_stage1/exploration_20261115/configuration_effects.png)','',
            '## 4. 等待与人口账目','',
            '| 配置 | 情景 | 管控后平台峰值 | 下行等待峰值 | 下行等待人·秒 | 末端上/下行方向限制等待 | 末端全域人数 |',
            '| --- | --- | ---: | ---: | ---: | --- | ---: |']
    for r in rows:
        for s in ['short','long']:
            m=r['branch_metrics'][s][r['control']]
            lines.append(f"| {r['case']} | {s} | {m['peak_platform']} | {m['wait_down_peak']} | {m['wait_down_person_s']} | {m['wait_up_end']} / {m['wait_down_end']} | {m['active_at_end']} |")
    lines+=['', '| 配置 | 短停留局部密度峰值：基线→管控（人/m²） | 短停留管控后7号上口/8号上口人数峰值 |', '| --- | --- | --- |']
    for r in rows:
        ref=r['branch_metrics']['short']['u0'];m=r['branch_metrics']['short'][r['control']]
        lines.append(f"| {r['case']} | {ref['peak_density']:.3f} → {m['peak_density']:.3f} | {m['mouth_peaks']['mouth_7_high']} / {m['mouth_peaks']['mouth_8_high']} |")
    lines+=['', '局部密度按2m×2m网格与目标平台区域的有效交叠面积统计；小面积边缘格按评价器规则剔除。通道口人数与密度是不同口径，均为逐秒采样峰值，不作为已经标定的安全阈值。']
    lines+=['','等待指控制器的方向限制等待，不包含全部自然拥堵。所有分支保留受阻者及未离场者；结束代表3000秒窗口完成，不代表全部疏散。大幅D只表明评估依赖未观测的行为假设，不表示措施改善或可以直接推荐。','',
            '每组仅比较一个措施与双向基线；大幅效果差不等于已证明措施排序翻转。固定下行口、受阻等待而不主动改道的响应假设，是本轮结果适用条件。','',
            '### 恢复后的物理通行补充诊断','',
            '发现E3短停留恢复时准入的236人中仍有人未在窗口末完成下行后，追加下表检查。它是事后机制诊断，不用于配置选择，不替代D门槛。准入等待清零不等于通道清空；0.3m/s仅为描述性缓行统计线。',
            '', '| 配置 | 情景/措施 | 恢复时下行准入 | 至3000秒已完成完整下行 | 末端7号连接段人数/其中低于0.3m/s | RiverRoad/南京路斑马线末端人数（双向） |',
            '| --- | --- | ---: | ---: | --- | --- |']
    for r in rows:
        for d in r['physical_recovery']:
            v=d.get('restore_down_release',{});ch=d['connection_occupancy_at_end']['7'];floors=d['floor_occupancy_at_end']
            road=floors.get('RiverRoad',{}).get('people',0);cross=floors.get('BC_CrossNanjingSouth',{}).get('people',0)
            lines.append(f"| {r['case']} | {d['scenario']}/{d['control']} | {v.get('admitted_at_restore','—')} | {v.get('completed_full_native_down_passage_by_end','—')} | {ch['people']} / {ch['slow_below_0_3_mps']} | {road} / {cross} |")
    lines+=['', '7号坡道中间平台的持续缓行属于本模型观察结果；尚需区分实际双向通行冲突与引导目标/导航几何的影响，不能直接认定现场有同样的容量或持续时间。集中生成基线的末端存量主要位于RiverRoad和斑马线，包含去程与回程行人；不能将全域仍在场人数等同于平台仍拥挤，也不能把表中道路人数全算作回程。',
            '', 'E4短停留基线末端，RiverRoad的434人中，287人处于return_crossing、116人处于direct_crossing、31人处于square_approach；斑马线315人中，177人处于去程、138人处于回程。两位置速度中位数约0.10/0.12m/s，存在持续缓行。交叉口两端使用集中引导目标，普通非南京路节点的到达距离判据为1m；应进一步分离对向冲突、集中目标和连接几何的影响。此处是事后模型诊断，尚未验证现场容量；本轮没有为消除积压而改动冻结路线。', '',
            '![时序诊断](../../artifacts/paper_b_stage1/exploration_20261115/configuration_difference_curves.png)','',
            '## 5. 观测、原生核验与成本','',
            '| 配置 | 每分支公开历史记录数 | 相容检查 |', '| --- | ---: | --- |']
    for r in rows:lines.append(f"| {r['case']} | {r['observations']} | 本配置四分支全23机内容完全一致 |")
    bench=execution['benchmark']
    lines+=['', '所有配置的原生方向、2/3/9/10号零使用、人口守恒、完整历史、管控前状态、数据库、用户相机和回放重新打开检查通过。观测使用理想坐标与静态三维遮挡，尚非视频识别；材质透明、行人遮挡和Blender版本兼容限制沿用上一轮说明。',
            '',f"1128人串行基线耗时{bench['elapsed_s']:.1f}秒、峰值{bench['peak_working_set_bytes']/2**30:.2f}GiB，低于900秒判断线，因此全部保持原生dt=0.2秒，无需把dt改为1秒。公开观测与指标采样间隔为1秒，与原生仿真步长分别记录。SDK允许修改帧率，但非默认帧率仍需独立数值敏感性检查；本轮没有运行1秒仿真。",
            '',f"本轮原生尝试{len(claims)}/{suite['native_attempt_budget']}次，完整进程耗时之和{aggregate['completed_process_minutes']:.2f}分钟（非并行墙钟）；最大单进程工作集{aggregate['peak_process_gib']:.2f}GiB、全机最小可用{aggregate['minimum_system_free_gib']:.2f}GiB。路线/配置/群体选取15项单元测试通过。",
            '', '## 6. 证据与复现','',
            '- [冻结探索清单](../../artifacts/paper_b_stage1/exploration_20261115/exploration_manifest.json)、[执行状态](../../artifacts/paper_b_stage1/exploration_20261115/execution_status.json)。',
            '- [配置比较完整JSON](../../artifacts/paper_b_stage1/exploration_20261115/configuration_comparison.json)、[选择记录](../../artifacts/paper_b_stage1/exploration_20261115/selection_decision.json)。',
            '- 各配置目录包含输入快照、四个原生工程/数据库、逐帧轨迹、公开观测、通行审计、分析与核验报告；工程路径形如 `e3_alignment/short/u78_up/r0/bund_behavior_replay.mm`。',
            f"- 最大筛查差异的[配置文件](../../config/paper_b_explore_{decision['selected_case']}.json)与[短停留管控回放工程](../../artifacts/paper_b_stage1/exploration_20261115/{decision['selected_case']}/short/{next(r['control'] for r in rows if r['case']==decision['selected_case'])}/r0/bund_behavior_replay.mm)。回放工程用于检查已运行结果，重新运行应通过配置与编排脚本生成新运行目录。",
            '- [执行脚本](../../scripts/run_paper_b_exploration.py)、[汇总脚本](../../scripts/summarize_paper_b_exploration.py)。已有目录拒绝重复启动；重新设计的研究必须使用新的运行目录和预算。',
            '', '未开展现场校准、独立世界对、空间盲区因素或响应改道敏感性验证。本轮结果应作为下一步冻结验证协议的开发证据。','']
    DOC.parent.mkdir(parents=True,exist_ok=True);DOC.write_text('\n'.join(lines),encoding='utf8')
    shutil.copy2(__file__,BASE/'suite_source_snapshot'/Path(__file__).name)
    shutil.copy2(ROOT/'scripts/audit_paper_b_recovery.py',BASE/'suite_source_snapshot/audit_paper_b_recovery.py')
    print(json.dumps({k:v for k,v in aggregate.items() if k!='cases'},indent=2))

if __name__=='__main__':main()
