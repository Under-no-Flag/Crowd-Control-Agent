"""Post-run aggregate development evaluation; only this stage reads reference truth."""
import csv,json,collections,hashlib
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from hybrid_geometry import HybridGeometry,ROOT

out=ROOT/'artifacts/platform_hybrid';h=HybridGeometry();state=json.loads((out/'hybrid_initial_state.json').read_text());verified=json.loads((out/'verification.json').read_text());assert verified['success']
names=[r['id'] for r in state['regions']];areas=np.array([r['area_m2'] for r in state['regions']]);times=[89.8,94.8,99.8,119.8];truth={t:[] for t in times};true_population=collections.Counter()
with (ROOT/'artifacts/platform_1000/trajectories.csv').open(newline='') as f:
    for row in csv.DictReader(f):
        t=float(row['time_s'])
        if t in truth:truth[t].append([float(row[k]) for k in ['x_m','y_m','z_m']]);true_population[t]+=1

def counts(points):
    counter=collections.Counter();frustum=0
    for p in points:
        rid=h.owner(p)
        if rid:frustum+=1
        if rid and h.visible(p):counter[rid]+=1
    return np.array([counter[n] for n in names]),frustum

def trajectory_states(directory):
    r=json.loads((directory/'injection_report.json').read_text());initial=[c['position'] for c in r['estimated']['checks']];frames=json.loads((directory/'initialized_prediction.json').read_text());states={89.8:initial}
    for t in times[1:]:states[t]=[a['position'] for a in min(frames,key=lambda f:abs(f['global_time_s']-t))['agents']]
    return states

hybrid=trajectory_states(out);baseline=trajectory_states(ROOT/'artifacts/platform_1000/initializer');scores=[]
for t in times:
    target,frustum=counts(truth[t]);H,hf=counts(hybrid[t]);B,bf=counts(baseline[t]);scores.append(dict(time_s=t,horizon_s=round(t-89.8,1),reference_active_population=true_population[t],reference_geometric_frustum=frustum,reference_static_head_visible=int(target.sum()),hybrid_static_head_visible=int(H.sum()),tracking_only_static_head_visible=int(B.sum()),hybrid_region_count_mae=float(np.mean(abs(H-target))),tracking_only_region_count_mae=float(np.mean(abs(B-target))),hybrid_joint_area_average_density_mae_ppm2=float(np.mean(abs(H-target)/np.maximum(areas,.001))),tracking_only_joint_area_average_density_mae_ppm2=float(np.mean(abs(B-target)/np.maximum(areas,.001))),region_counts=dict(reference=target.tolist(),hybrid=H.tolist(),tracking_only=B.tolist())))

report=dict(success=True,evidence='Single synthetic case development diagnostics; no independent validation',state_sha256=hashlib.sha256((out/'hybrid_initial_state.json').read_bytes()).hexdigest(),count_basis='same fixed 32 ROIs and generic head-height static depth visibility; dynamic human occlusion is not annotated; no recall claim',scores=scores,not_established=['individual identity accuracy for anonymous samples','fine-scale density map accuracy','calibrated count or forecast intervals','high-density >=2ppm2 switching on this fixed ROI scale','control action ranking or counterfactual benefit','independent forecast skill'],information_difference='Hybrid adds static count observations to the tracking-only baseline; gains cannot be attributed solely to hybrid representation',future_boundary_assumption='No extra future arrivals in either estimated run; reference has unobserved people outside camera. Future discrepancies combine initial state, boundaries and model errors.')
(out/'aggregate_evaluation.json').write_text(json.dumps(report,indent=2))
coarse=json.loads((out/'coarse_count_report.json').read_text());fine=json.loads((out/'count_report.json').read_text());inj=json.loads((out/'injection_report.json').read_text());samples=json.loads((out/'state_ensemble.json').read_text())['samples'];modes=collections.Counter(r['mode'] for r in state['regions']);density=collections.Counter(r['density_class'] for r in state['regions'])
summary=dict(success=True,source_plan_agent_id=state['source_plan_agent_id'],reference_population_at_t0=true_population[89.8],coarse_roi_count=8,fine_roi_count=32,new_static_image_requests=coarse['calls']+fine['calls']+1,dynamic_requests_reused=100,new_dynamic_requests=0,static_union_at_t0=state['consistency_checks']['count_union'],observed_individuals=len(state['individuals']),anonymous_group_agents=sum(g['count'] for g in state['groups']),modeled_population=state['consistency_checks']['modeled_population'],unexplained_observed_count=state['consistency_checks']['unexplained_observed_count'],unobserved_population=None,region_modes=dict(modes),density_classes=dict(density),max_roi_average_density_ppm2=max(r['density_ppm2'] for r in state['regions']),group_reasons=dict(collections.Counter(g['mode_reason'] for g in state['groups'])),ensemble_count=len(samples),ensemble_population_min=min(len(s['agents']) for s in samples),ensemble_population_max=max(len(s['agents']) for s in samples),actually_simulated_samples=[0],forecast_seconds=30,forecast_first_agents=verified['forecast_first_agents'],forecast_last_agents=verified['forecast_last_agents'],causal_cutoff_passed=True,count_conservation_residual=0,native_injection_passed=True,smoke_cases_reused=20,count_reconciliation_audit=state['consistency_checks'],aggregate_development_scores=scores,limitations=report['not_established'])
for path in [out/'hybrid_initial_state.json',out/'state_ensemble.json',out/'PlatformEstimated.mmdb',ROOT/'config/platform_hybrid.json']:
    summary.setdefault('sha256',{})[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
(out/'summary.json').write_text(json.dumps(summary,indent=2))

image=plt.imread(ROOT/'artifacts/baidu_tracking/20261111_131039/02_platform34/frames/0100.jpg');fig,ax=plt.subplots(figsize=(16,9),dpi=160);ax.imshow(image);colors={'GROUP':'darkorange','INDIVIDUAL':'lime','UNKNOWN':'red'}
for r in state['regions']:
    p=r['image_polygon'];x,y=p[0];w=p[1][0]-x;ht=p[2][1]-y;ax.add_patch(Rectangle((x,y),w,ht,fill=False,color=colors[r['mode']],lw=1.5));ax.text(x+8,y+40,f"{r['id']} {r['mode']}\nN={r['count']} rho={r['density_ppm2']:.2f}",fontsize=7,color=colors[r['mode']],bbox=dict(facecolor='black',alpha=.6,pad=2))
ax.set_title('Hybrid ownership: green = observed individuals; orange = anonymous groups. ROI-average density, not a fine density map.');ax.axis('off');fig.tight_layout();fig.savefig(out/'hybrid_roi_modes.png');plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(13,7));actual=samples[0]['agents'];P=np.array([a['position_m'] for a in actual]);kinds=np.array([a['source_kind'] for a in actual]);T=np.array(truth[89.8])
for name,poly in h.g.polygons.items():
    for part in list(poly.geoms) if hasattr(poly,'geoms') else [poly]:axes[0].plot(*part.exterior.xy,color='.8',lw=.5)
axes[0].scatter(T[:,0],T[:,2],s=4,c='gray',alpha=.2,label='Reference (evaluation only)')
for kind,color,label in [('anonymous_group_sample','tab:orange','Anonymous group samples'),('observed_individual','tab:green','Observed individuals')]:
    q=P[kinds==kind];axes[0].scatter(q[:,0],q[:,2],s=7,c=color,label=label)
axes[0].set(xlim=(35,100),ylim=(-190,-90),xlabel='X (m)',ylabel='Z (m)',title='Conditional sample 0; anonymous positions are priors');axes[0].set_aspect('equal');axes[0].legend(fontsize=7)
for key,label in [('reference_static_head_visible','Reference static-head-visible'),('hybrid_static_head_visible','Hybrid'),('tracking_only_static_head_visible','Tracking only')]:axes[1].plot([s['horizon_s'] for s in scores],[s[key] for s in scores],marker='o',label=label)
axes[1].set(xlabel='Forecast horizon (s)',ylabel='Population in common observed support',title='Aggregate development comparison; boundary errors included');axes[1].legend(fontsize=7);fig.tight_layout();fig.savefig(out/'hybrid_aggregate_diagnostic.png',dpi=160);plt.close(fig)

score_rows='\n'.join(f"| {r['horizon_s']:g} | {r['reference_static_head_visible']} | {r['tracking_only_static_head_visible']} | {r['hybrid_static_head_visible']} | {r['tracking_only_region_count_mae']:.2f} | {r['hybrid_region_count_mae']:.2f} |" for r in scores)
fine_union=json.loads((out/'count_responses.jsonl').read_text().splitlines()[-1])['response']['person_num']
high_note='没有区域达到预设2人/平方米，不能把所有群体模式区域称为已验证的高密区。' if not density.get('high') else f"有{density['high']}区达到预设高密切换阈值，但尚未独立验证。"
document=f'''# 百度单摄像头混合初始化实测

已核对会话 `91fb2489-faec-4bb7-a1d1-6ad285b6ff9d` 及其保存的[设计方案](../plans/2026-11-11_单摄像头高低密度混合初始化方案与国内服务调研.md)。本次在相同千人参考视频上执行“静态ROI计数＋动态短轨迹→互斥所有权→匿名集合采样→MassMotion→30秒续跑”。估计器没有读取参考人员坐标、速度、身份或目标。

## 观测与分区

百度 `body_num` 已获授权且实际成功。8个粗区按1Hz采样21帧，再统一四分为32区，在87.8、88.8、89.8秒各取一次细区计数，每请求8区；新增图像请求34次（含1次授权/ROI探针，不含OAuth请求）。动态分支复用此前100帧实际 `body_tracking` 响应，没有新增动态请求。

89.8秒静态全域并集人数{summary['static_union_at_t0']}，粗区人数之和{state['consistency_checks']['raw_parent_sum']}、细区原始人数之和{state['consistency_checks']['raw_child_sum']}，细区批次并集人数之和{fine_union}。它们是同一画面的相关观测，不相加。采用显式比例投影和最大余数整数分配：先使粗区服从全域并集人数约束，再按细区权重分配父区人口。原始值、每区修正与父子残差全部保存；这是一项未校准的误差模型假设，不能说服务原始输出天然一致。

计数仅提供区域总量，没有原始数值密度矩阵。已按相机内外参、1.515米头肩锚点和静态环境EXR深度构建可见可行走支持，采用0.4米网格面积求积，楼梯按坡面面积换算。EXR深度是相机前向Z，已用4个静态点核对，最大差{verified['static_depth_max_check_error_m']:.4f}米。固定遮挡区域另记面积，人口保持未知；人体互相遮挡仍未获得独立可见性标注。

ROI可以对应多个计算面，此时保留联合人数约束，在各面间的分配属于匿名位置先验。区域平均人数/面积不是细尺度拥挤峰值。**本次该分区尺度下{density.get('low',0)}区为低密、{density.get('transition',0)}区为过渡，最大平均密度{summary['max_roi_average_density_ppm2']:.3f}人/平方米。{high_note}**群体模式也用于跟踪不足、多层歧义和启动过渡区，符合原方案。

## 初始化与人数核对

| 项目 | 结果 |
| --- | --- |
| 个体模式 | {modes.get('INDIVIDUAL',0)}区，{summary['observed_individuals']}名真实观测轨迹ID |
| 群体模式 | {modes.get('GROUP',0)}区，{summary['anonymous_group_agents']}名匿名条件样本 |
| SDK实际初态 | {summary['modeled_population']}人 |
| 低密计数中无法定位的部分 | {summary['unexplained_observed_count']}人，保留为未解释人口，不补造精确坐标 |
| 人数守恒 | {summary['observed_individuals']}＋{summary['anonymous_group_agents']}＋{summary['unexplained_observed_count']}＝{summary['static_union_at_t0']} |
| 视野外及静态遮挡后人口 | UNKNOWN，不设为0 |
| 匿名集合 | 20组；总人数范围{summary['ensemble_population_min']}—{summary['ensemble_population_max']}，属于±20%等未校准敏感性情景 |
| 实际续跑 | 仅样本0；{verified['forecast_first_agents']}→{verified['forecast_last_agents']}人，30秒、150帧 |

在群体区检测到的清晰个体只约束运动混合，不另计人口。方向分北、南、东、西、停留，保留相反流向；观测不足的速度、方向和下一目标使用明确先验，边界流量与最终目的地未知。匿名位置按粗计数约束下的可见合法面积先验采样，不是被识别出的真实人员位置。

原生SDK在共享楼梯平台处出现过随目标路线切换组件归属的情况，两次失败报告保留。匿名位置先验现排除楼梯与平台共享中心、平台侧0.30米连接缓冲和楼梯端部0.10米高度范围，另有0.23米边界净距、0.45米身体间距约束；区域人数不变，观测个体坐标不变。这是工程适配限制，**不能据本轮结果声称已恢复楼梯平台上的精确排队分布或局部风险**。实际注入维持2毫米位置/速度写入门限及计算面归属检查；最大单步位移{verified['max_free_step_displacement_m']:.4f}米/0.2秒。

20组静态样本的计数、唯一归属、合法计算面、身体间距检查通过；计数与跟踪末尾追加畸形未来观测、过去拍摄但尚未返回的计数后，混合状态不变。20个已通过且输入未变化的原生烟雾检查复用原证据，{summary['modeled_population']}人的正式注入与30秒自由续跑重新执行，SQLite、回放数据库连接和原始组件保留检查通过。

## 聚合开发对照

下表对两种初始化与参考世界使用同一32分区、同一静态头部可见性算子；人体互相遮挡没有标注，人数不能当作检测召回率分母。MAE按32区等权计算，包含人口流出画面和未来边界未知的影响。

| 预测秒数 | 参考范围人数 | 仅跟踪初始化 | 混合初始化 | 仅跟踪区域人数MAE | 混合区域人数MAE |
| --- | --- | --- | --- | --- | --- |
{score_rows}

这是同一合成样例的开发诊断，不是独立验证。混合方案多获得了静态计数，收益不能单独归因于混合表示。仅实际运行一个集合样本，未验证预测分位数收敛、风险事件准确率或管控措施排序。两个估计运行都未额外提供未来到达流，参考世界存在画面外人口；误差不能全部归因于初态。

全部为离线零延迟回放。真实API返回延迟未并入在线状态；不能声称已实现实时5Hz混合初始化。

## 文件与复现

本报告保留为旧百度ROI对照。运行 `./scripts/run_platform_hybrid.ps1 -CountSource baidu-roi` 重建该对照；再加 `-RefreshCounts` 重新调用百度静态API，加 `-SkipSimulation` 仅复核已有原生结果。当前不指定CountSource时默认使用本机DM-Count，见[替换实测](2026-11-11_DM-Count本机混合初始化替换实测.md)。原15人和54人样例保持独立。

- [权威混合状态](../../artifacts/platform_hybrid/hybrid_initial_state.json)
- [32区模式与计数图](../../artifacts/platform_hybrid/hybrid_roi_modes.png)
- [聚合对照图](../../artifacts/platform_hybrid/hybrid_aggregate_diagnostic.png)
- [原生回放](../../artifacts/platform_hybrid/platform_initialized_replay.mm)：选择PlatformEstimated，本地0.4秒映射全局89.8秒。
- [统计与审计](../../artifacts/platform_hybrid/summary.json)

百度接口依据：[静态ROI计数官方文档](https://cloud.baidu.com/doc/BODY/s/7k3cpyy1t)。场景源文件及TongjiMotion未修改。
'''
doc_path = ROOT/'doc/record/2026-11-11_百度单摄像头混合初始化实测.md'
doc_path.parent.mkdir(parents=True, exist_ok=True)
doc_path.write_text(document,encoding='utf8')
print('HYBRID_EVALUATION',json.dumps({k:v for k,v in summary.items() if k not in ['aggregate_development_scores','count_reconciliation_audit','sha256']},ensure_ascii=False))
