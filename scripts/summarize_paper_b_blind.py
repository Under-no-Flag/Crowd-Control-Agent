"""Summarize verified spatial blind alternatives without claiming dwell effects."""
import json,hashlib,shutil
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import shape
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'artifacts/paper_b_stage1/blind5000_20261115_v2'
def load(p):return json.loads(p.read_text(encoding='utf8'))
def main():
    report=load(BASE/'spatial_evaluation.json');assert report['success']
    manifest=load(BASE/'manifest.json');assert load(BASE/'execution_status.json')['phase']=='complete'
    claims=list((BASE/'run_claims').glob('*.json'));assert len(claims)<=manifest['native_run_limit']
    assert not list(BASE.glob('native_run_*.lock'))
    manual=load(ROOT/'config/reference_camera_overrides.json')
    assert hashlib.sha256(Path(manual['source_project']).read_bytes()).hexdigest()==manual['source_sha256']
    processes=[load(Path(load(Path(p))['output_dir'])/'process_report.json') for p in manifest['branches']]
    closeout=dict(success=True,completed_branches=6,native_attempts=len(claims),native_attempt_limit=manifest['native_run_limit'],user_camera_project_unchanged=True,peak_process_gib=max(p['peak_working_set_bytes'] for p in processes)/2**30,total_process_seconds=sum(p['elapsed_s'] for p in processes),all_native_inputs_unchanged=all(p['source_unchanged'] for p in processes),independent_validation=False)
    assert closeout['all_native_inputs_unchanged']
    (BASE/'closeout_verification.json').write_text(json.dumps(closeout,indent=2),encoding='utf8')
    names=['north_blind','south_blind','split_blind'];labels=['North blind concentration','South blind concentration','Split blind concentration']
    region=shape(load(BASE/'geometry/research_areas.json')['areas'][0]['geometry'])
    snapshots=[load(BASE/n/'u0/r0/private_prestate.json') for n in names]
    # Validate fixed individual attributes; only spatial position / approach route may differ.
    keys=['id','origin','channel','down_channel','resume_s','desired_speed_mps','mode']
    attrs=[[{k:a[k] for k in keys} for a in sorted(p['actors'],key=lambda a:a['id'])] for p in snapshots]
    assert attrs[0]==attrs[1]==attrs[2]
    assert all(sum(region.contains(__import__('shapely').geometry.Point(a['position'][0],a['position'][2])) for a in p['actors'])==5000 for p in snapshots)
    fig,axs=plt.subplots(4,1,figsize=(14,11),gridspec_kw={'height_ratios':[1,1,1,2]})
    for i,(n,label) in enumerate(zip(names,labels)):
        xyz=np.array([a['position'] for a in sorted(snapshots[i]['actors'],key=lambda a:a['id'])])
        for part in list(region.geoms) if hasattr(region,'geoms') else [region]:
            xy=np.asarray(part.exterior.coords);axs[i].fill(xy[:,1],xy[:,0],color='#e8ecef')
        axs[i].scatter(xyz[:4000,2],xyz[:4000,0],s=1,c='#819ba4',label='4000 common')
        axs[i].scatter(xyz[4000:,2],xyz[4000:,0],s=4,c='#db7323',label='1000 relocated outside all 23 frusta')
        axs[i].set(title=label,ylabel='X (m)');axs[i].set_aspect('equal',adjustable='box');axs[i].legend(loc='upper left',fontsize=7,ncol=2)
        a=load(BASE/n/'u0/r0/supplement_evaluation.json');b=load(BASE/n/'u78_up/r0/supplement_evaluation.json')
        axs[3].plot(np.array(a['times'])-300,np.array(b['series']['platform'])-a['series']['platform'],label=label)
    axs[2].set_xlabel('MassMotion Z (m)');axs[3].set(xlabel='Seconds after cutoff',ylabel='Control minus baseline occupants');axs[3].axvspan(0,600,color='grey',alpha=.1);axs[3].legend();axs[3].grid(alpha=.2)
    fig.tight_layout();fig.savefig(BASE/'blind_worlds.png',dpi=160);plt.close(fig)
    catalog=dict(status='verified_development',total_people_per_world=5000,spatially_relocated_people=1000,native_dt_s=1,history_s=120,cutoff_s=300,compatibility_scope='Within these three spatial worlds only',worlds=[])
    lines=['# 5000人盲区空间观测相容情景','','三种空间情景及各自双向/管控分支均完成。原生dt=1秒，300秒截点、120秒历史、后续1200秒。每种情景目标平台片段内实际5000人，其中4000人初态固定，1000人分别位于北侧、南侧、两端分散盲区。','',
    '盲区按全部23台原相机视锥定义：躯干1m和头部1.65m均在视野外，准备时另检查水平四向0.5m缓冲。原生历史再次验证被调整的1000人没有进入任何相机视野；未删除相机或隐藏公开记录。共同4000人的原生历史一致，三组全域私有历史因盲区位置不同而不同。','',
    f'六分支公开观测完全一致，每分支{report["observation_records"]}条。逐人回程目的地、出口分配、剩余停留、期望速度及观景状态跨世界一致；改变的是盲区人群空间位置及由此产生的后续行走距离和接近路径。','',
    '这是平台已有游客初始占用，不是5000人从南京东路自然抵达。首位游客剩余停留20秒，其余按固定逐人种子分布于60—1200秒，各世界相同；历史期间原地观景，无未来外部来流。新组不与之前停留试验混称同一观测。','',
    '基线仅4—8号双向；措施在300—900秒令7/8只上不下，随后恢复。下行出口固定，受阻等待，不主动改道。正效果表示平台平均留存人数增加。','',
    '| 空间情景 | 基线20分钟平均人数 | 管控平均人数 | 措施效果（管控−基线） |','| --- | ---: | ---: | ---: |']
    for n in names:
        a=load(BASE/n/'u0/r0/supplement_evaluation.json');b=load(BASE/n/'u78_up/r0/supplement_evaluation.json')
        lines.append(f'| {n} | {a["metrics"]["mean_platform"]:.3f} | {b["metrics"]["mean_platform"]:.3f} | {report["effects"][n]:.3f} |')
        catalog['worlds'].append(dict(id=n,observation=str(BASE/n/'u0/r0/observation_bundle.json'),baseline_replay=str(BASE/n/'u0/r0/bund_behavior_replay.mm'),controlled_replay=str(BASE/n/'u78_up/r0/bund_behavior_replay.mm'),private_state_evaluation_only=str(BASE/n/'u0/r0/private_prestate.json')))
    claims=list((BASE/'run_claims').glob('*.json'));interrupted=list((BASE/'run_claims').glob('interrupted*.json'))
    lines+=['',f'三种相容空间情景的措施效果范围跨度为{report["effect_range"]:.3f}人。该值为三个已构造实例的差异，不是统计置信区间或所有相容世界的上下界。不能据此声称最优措施排序翻转。','',
    f'原生方向限制、人口守恒、数据库、冻结输入与23机回放重开核验通过。{len(interrupted)}次尝试因会话中断而终止，无完整结果；保留中断文件并原配置重试。累计{len(claims)}次尝试，其中6次完成。窗口完成不代表全部离场。后续采用独立隐藏后台协调器以避免对话中断终止原生进程。','',
    f'六个完整进程耗时之和{closeout["total_process_seconds"]/60:.2f}分钟（非并行墙钟），最大单进程工作集{closeout["peak_process_gib"]:.2f}GiB。用户手动相机原工程哈希保持不变。','',
    '仍为开发实验；未做独立留出世界验证、真实视频识别或动态行人遮挡。1秒步长未与0.2秒做等价核验。静态遮挡模型及Blender文件兼容告警沿用既有说明。','',
    '[配置](../../config/paper_b_blind5000.json) · [空间核验](../../artifacts/paper_b_stage1/blind5000_20261115_v2/spatial_evaluation.json) · [场景目录](../../artifacts/paper_b_stage1/blind5000_20261115_v2/scenario_catalog.json)','',
    '![空间分布及措施效果](../../artifacts/paper_b_stage1/blind5000_20261115_v2/blind_worlds.png)','','## 回放工程','']
    for n in names:
        for c in ['u0','u78_up']:lines.append(f'- [{n}/{c}](../../artifacts/paper_b_stage1/blind5000_20261115_v2/{n}/{c}/r0/bund_behavior_replay.mm)')
    lines+=['','回放时间定位300秒。在Options中关闭Hide agents on hidden floors，否则隐藏计算地面会连带隐藏行人，尽管3D展示地面仍可见。已用同一数据库386秒、同一相机仅切换该开关复现无人/有人差异，见[开关开启](../../artifacts/replay_visibility_diagnostic/hidden.png)与[开关关闭](../../artifacts/replay_visibility_diagnostic/shown.png)。回放工程连接已有数据库，不直接重跑。','']
    (ROOT/'doc/record/2026-11-15_5000人盲区空间相容情景.md').write_text('\n'.join(lines),encoding='utf8')
    (BASE/'scenario_catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf8')
    snap=BASE/'analysis_source_snapshot';snap.mkdir(exist_ok=True)
    for n in ['summarize_paper_b_blind.py','evaluate_paper_b_channels.py','paper_b_observations.py','paper_b_visibility_blender.py','verify_paper_b_observation_contract.py','verify_paper_b_replays_sdk.py']:shutil.copy2(ROOT/'scripts'/n,snap/n)
    print(json.dumps(report['effects']))
if __name__=='__main__':main()
