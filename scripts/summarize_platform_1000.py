"""Saved evidence for dense stress test; no recall claim without visibility labels."""
import json,csv,hashlib,collections,sqlite3,subprocess
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from platform_geometry import Geometry
root=Path(__file__).resolve().parents[1];out=root/'artifacts/platform_1000';init=out/'initializer'
reference=json.loads((out/'reference_report.json').read_text());comparison=json.loads((out/'comparison.json').read_text());api=comparison['tests'][0]['result'];apiroot=Path(comparison['tests'][0]['report']).parent
responses=[json.loads(l) for l in (apiroot/'02_platform34/responses.jsonl').read_text(encoding='utf8').splitlines()]
state=json.loads((init/'estimated_state.json').read_text());verify=json.loads((init/'verification.json').read_text());evaluation=json.loads((init/'development_evaluation.json').read_text());injection=json.loads((init/'injection_report.json').read_text());causal=json.loads((init/'causality_check/verification.json').read_text());estimator=json.loads((init/'estimator_report.json').read_text())
assert reference['success'] and comparison['success'] and verify['success'] and injection['success'] and causal['success']
state_sha=hashlib.sha256((init/'estimated_state.json').read_bytes()).hexdigest()
assert state_sha==verify['source_state_sha256']==evaluation['source_state_sha256']
assert api['input_resolution']==[3840,2160]
with sqlite3.connect(init/'PlatformEstimated.mmdb') as db:
    native_agent_count=db.execute('SELECT COUNT(*) FROM AgentInfo').fetchone()[0]
assert native_agent_count==len(state['agents'])
assert len(responses)==100 and all(r['http_status']==200 and 'error_code' not in r['response'] for r in responses)
assert [r['simulation_time_s'] for r in responses]==[round(70+i*.2,10) for i in range(100)]
counts=[r['response'].get('person_num',0) for r in responses];boxes=[len(r['response'].get('person_info',[])) for r in responses]
cam=next(c for c in json.loads((root/'config/camera_calibration_4k.json').read_text())['cameras'] if c['camera_id']=='02_platform34');R=np.array(cam['world_mm_to_opencv_R']);t=np.array(cam['world_mm_to_opencv_t_m']);K=np.array(cam['K_pixels'])
frustum=collections.Counter();truth=[]
with (out/'trajectories.csv').open(newline='') as f:
    for a in csv.DictReader(f):
        now=float(a['time_s'])
        if now<70 or now>89.8:continue
        p=np.array([float(a[k]) for k in ['x_m','y_m','z_m']]);q=K@(R@(p+[0,1.515,0])+t);uv=q[:2]/q[2]
        inside=bool(q[2]>0 and 0<=uv[0]<3840 and 0<=uv[1]<2160)
        if inside:frustum[now]+=1
        if abs(now-89.8)<1e-6:truth.append(dict(id=int(a['agent_id']),p=p.tolist(),inside=inside,surface=a['floor']))
assert len(truth)==1000
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,nb_frames,duration','-of','json',str(out/'blender/02_platform34_blender.mp4')]))['streams'][0]
assert int(probe['width'])==3840 and int(probe['height'])==2160 and int(probe['nb_frames'])==100 and abs(float(probe['duration'])-20)<.01
lat=np.array([r['latency_s'] for r in responses]);summary=dict(success=True,reference_population_at_t0=len(truth),reference_population_by_surface=dict(collections.Counter(a['surface'] for a in truth)),reference_geometric_frustum_at_t0=frustum[89.8],visibility_occlusion_labeled=False,api_successful_frames=100,api_person_num_min=min(counts),api_person_num_max=max(counts),api_person_num_mean=float(np.mean(counts)),api_person_num_at_t0=counts[-1],api_tracking_boxes_min=min(boxes),api_tracking_boxes_max=max(boxes),api_tracking_boxes_mean=float(np.mean(boxes)),api_tracking_boxes_at_t0=boxes[-1],api_unique_raw_ids=api['tracked_ids'],api_mean_latency_s=float(lat.mean()),api_p95_latency_s=float(np.quantile(lat,.95)),initialized_agents=len(state['agents']),initialized_surfaces=dict(collections.Counter(a['surface'] for a in state['agents'])),estimator_counts=estimator['counts'],excluded_tracks_by_reason=dict(collections.Counter(a['reason'] for a in estimator['excluded_tracks'])),smoke_passed=verify['smoke_agents'],prediction_seconds=30,prediction_first_agents=verify['forecast_first_agents'],prediction_last_agents=verify['forecast_last_agents'],association_position_rmse_m=evaluation.get('association_position_rmse_m'),association_velocity_rmse_mps=evaluation.get('association_velocity_rmse_mps'),ambiguous_spatial_associations=evaluation['ambiguous_matches'],matched_spatial_associations=evaluation['matched'],max_native_position_error_m=verify['max_native_canonical_injection_position_error_m'],max_native_velocity_error_mps=verify['max_injection_velocity_error_mps'],max_free_step_displacement_m=verify['max_free_step_displacement_m'],causal_cutoff_passed=causal['success'],offline_zero_latency_only=True,all_20_ensembles_simulated=False,video_probe=probe,api_report=comparison['tests'][0]['report'],limitations=['1000 reference agents does not imply 1000 detectable or initialized agents','Geometric frustum count is not visibility-aware ground truth; no detection recall established','Crowded spatial associations do not establish identity or velocity accuracy','Target probabilities remain heuristic; final destinations unknown','Single synthetic seed, static scanned poses, no skeletal gait'])
for file in [out/'reference_design.json',out/'trajectories.csv',init/'estimated_state.json',init/'PlatformEstimated.mmdb',out/'blender/02_platform34_blender.mp4']:
    summary.setdefault('sha256',{})[file.relative_to(out).as_posix()]=hashlib.sha256(file.read_bytes()).hexdigest()
assert summary['sha256']['blender/02_platform34_blender.mp4']==api['source_sha256']
summary.update(reference_seed=reference['seed'],initialization_seed=state['protocol']['seed'],api_case_id=api['case_id'],native_agent_count=native_agent_count,protocol_sha256=hashlib.sha256((root/'config/platform_initializer.json').read_bytes()).hexdigest())
summary['native_surface_canonicalizations']=[dict(estimated_id=c['estimated_id'],input_surface=c['geometry_projection']['input_surface'],native_surface=c['expected_surface']) for c in injection['estimated']['checks'] if c['geometry_projection'].get('input_surface',c['expected_surface'])!=c['expected_surface']]
summary['smoke_evidence_reused_from']=injection.get('smoke_evidence_reused_from')
smoke_note='修正后复用了此前已通过且输入归属不变的20个烟雾测试，复用路径和静态适配器检查均已记录。' if injection.get('smoke_evidence_reused_from') else '本轮重新执行了20个烟雾测试。'
(out/'summary.json').write_text(json.dumps(summary,indent=2))
document=f'''# 高平台千人场景端到端重试

本次使用固定相机02、原生3840×2160、5Hz、70.0—89.8秒的100帧。保持原有锚点、滤波门限和目标候选规则，先实际生成1000名MassMotion行人，再渲染真实服装静态扫描模型，重新请求百度云头肩跟踪，估计初态并自由续跑30秒。没有将参考世界真值直接复制为检测初态。

| 环节 | 本次实测 |
| --- | --- |
| 参考人口 | 检测时段全程1000人；初始主平台600、高平台400 |
| 89.8秒几何视锥内人数 | {summary['reference_geometric_frustum_at_t0']}；未标注遮挡可见性 |
| 百度成功请求 | 100/100，独立动态跟踪case |
| 百度每帧person_num | {min(counts)}—{max(counts)}，平均{np.mean(counts):.2f} |
| 截点百度person_num / 跟踪框数 | {counts[-1]} / {boxes[-1]}；两种字段含义不同 |
| 20秒内原始API轨迹ID数 | {api['tracked_ids']}；不能作为人口数 |
| 满足定位及近期轨迹条件的初态 | {len(state['agents'])}人 |
| SDK注入烟雾检查 | {verify['smoke_agents']}/20通过 |
| 实际初态注入 | {len(state['agents'])}/{len(state['agents'])}通过，位置/速度/计算面检查通过 |
| 30秒自由续跑 | 90.0—119.8秒，150帧；首帧{verify['forecast_first_agents']}人，末帧{verify['forecast_last_agents']}人 |
| 最大单步位移 | {verify['max_free_step_displacement_m']:.4f}米/0.2秒 |
| SQLite、原始组件保留、未来帧隔离 | 全部通过 |

**实测结论：当前整帧百度头肩观测存在很大人口缺口，尚不足以完成千人参考场景的全量初始化。** 成功续跑的只是可定位的观测子集。视锥内人数含可能被遮挡的人，不能把检测数除以它直接称为召回率；场景外及未恢复人口仍为未知，未使用真值补齐。

首次正式注入在计算面归属检查处中止，记录保存在 `first_injection_failed.json`。适配器补充了共面上端平台的明确规则：当楼梯估计位置同时位于高平台网格上且高度相差小于0.00001米时，请求等价的高平台原生归属。本次{len(summary['native_surface_canonicalizations'])}人使用该规则；原始估计标签和后验仍保留，不通过修改真值或放宽位置/速度门限消除错误。{len(state['agents'])}人的正式注入已重新执行。{smoke_note}

位置关联RMSE为{evaluation.get('association_position_rmse_m',float('nan')):.4f}米，速度关联RMSE为{evaluation.get('association_velocity_rmse_mps',float('nan')):.4f}米/秒；{evaluation['matched']}个空间关联中，{evaluation['ambiguous_matches']}个的两个最近候选间距差小于0.5米。密集人群中的空间匹配不是身份真值，这些数值不能证明个体跟踪或速度精度。单种子合成样例不是独立泛化验证。

候选下一目标仍是启发式概率，最终目的地未知；生成20份状态候选，只实际运行样本0。使用离线零延迟回放假设，真实API平均延迟{lat.mean():.3f}秒、P95延迟{np.quantile(lat,.95):.3f}秒没有并入在线状态估计。扫描人物只有根节点运动，没有骨骼步态。

运行 `./scripts/run_platform_1000.ps1` 可从参考世界重新生成；已有完整结果仅需复查时运行 `./scripts/run_platform_1000.ps1 -SkipReference -SkipRender -SkipDetection -SkipInitialize`，不会再次调用云API。大文件均在独立目录 `artifacts/platform_1000/`，原15人样例保留。

- [千人4K参考视频](../../artifacts/platform_1000/blender/02_platform34_blender.mp4)
- [末帧百度检测叠加图](../../artifacts/platform_1000/detection_overlay.png)
- [人数与空间分布诊断](../../artifacts/platform_1000/dense_chain_diagnostic.png)
- [估计状态JSON](../../artifacts/platform_1000/initializer/estimated_state.json)
- [原生初始化回放](../../artifacts/platform_1000/initializer/platform_initialized_replay.mm)：选择PlatformEstimated，本地0.4秒为全局89.8秒；本地0.6秒开始自由运动。
- [完整统计与文件哈希](../../artifacts/platform_1000/summary.json)

参考真值只由独立评估与结果汇总脚本读取。原场景组件逐元素保留，原始场景及TongjiMotion源码未修改。仿真按30秒预算停止，未声称全场疏散完成。
'''
doc_path = root/'doc/record/2026-11-11_高平台千人场景重试.md'
doc_path.parent.mkdir(parents=True, exist_ok=True)
doc_path.write_text(document,encoding='utf8')
fig,ax=plt.subplots(figsize=(19.2,10.8),dpi=160);ax.imshow(plt.imread(apiroot/'02_platform34/frames/0100.jpg'))
for d in responses[-1]['response'].get('person_info',[]):
    b=d['location'];ax.add_patch(Rectangle((b['left'],b['top']),b['width'],b['height'],fill=False,edgecolor='red',linewidth=.65))
ax.set_title(f'Baidu head/shoulder boxes at t=89.8s: person_num={counts[-1]}, boxes={boxes[-1]}; reference population=1000');ax.axis('off');fig.tight_layout();fig.savefig(out/'detection_overlay.png');plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(13,7));g=Geometry();P=np.array([a['p'] for a in truth]);E=np.array([a['position_mean_m'] for a in state['agents']]);T=np.array([r['simulation_time_s'] for r in responses])
for name,poly in g.polygons.items():
    for p in list(poly.geoms) if hasattr(poly,'geoms') else [poly]:axes[0].plot(*p.exterior.xy,color='.75',lw=.5)
axes[0].scatter(P[:,0],P[:,2],s=7,c='gray',alpha=.4,label='Reference population (occlusion unknown)');axes[0].scatter(E[:,0],E[:,2],s=12,c='tab:blue',label='Initialized estimates');axes[0].set(xlim=(45,95),ylim=(-185,-95),xlabel='X (m)',ylabel='Z (m)',title=f'Local state: {len(E)} initialized / 1000 reference');axes[0].set_aspect('equal');axes[0].legend(fontsize=7)
axes[1].plot(T,[1000]*100,label='Reference scene population');axes[1].plot(T,[frustum[round(float(t),6)] for t in T],label='Geometric frustum (occlusion unknown)');axes[1].plot(T,counts,label='API person_num');axes[1].plot(T,boxes,label='API tracked boxes');axes[1].scatter([89.8],[len(E)],label='Initialized estimates');axes[1].set(xlabel='Global time (s)',ylabel='Count',title='Count definitions differ; these ratios are not recall');axes[1].legend(fontsize=7);fig.tight_layout();fig.savefig(out/'dense_chain_diagnostic.png',dpi=160);plt.close(fig)
print(json.dumps(summary,indent=2))
