"""Simulation aggregate comparison after inference/injection; no NN evaluation claim."""
import csv,json,collections,hashlib
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from hybrid_geometry import ROOT,HybridGeometry,hybrid_output

def main():
    out=hybrid_output();h=HybridGeometry();state=json.loads((out/'hybrid_initial_state.json').read_text());v=json.loads((out/'verification.json').read_text());assert v['success'] and state['provenance']['count_source']=='dm-count'
    count_report=json.loads((out/'count_report.json').read_text());observations=[json.loads(l) for l in (out/'count_responses.jsonl').read_text().splitlines()];latest=observations[-1];names=[r['id'] for r in state['regions']];times=[89.8,94.8,99.8,119.8]
    reference={t:[] for t in times}
    with (ROOT/'artifacts/platform_1000/trajectories.csv').open(newline='') as f:
        for row in csv.DictReader(f):
            t=float(row['time_s'])
            if t in reference:reference[t].append([float(row[k]) for k in ['x_m','y_m','z_m']])
    def distribution(points):
        n=collections.Counter()
        for p in points:
            rid=h.owner(p)
            if rid and h.visible(p):n[rid]+=1
        return np.array([n[k] for k in names])
    def trajectories(directory):
        checks=json.loads((directory/'injection_report.json').read_text())['estimated']['checks'];frames=json.loads((directory/'initialized_prediction.json').read_text());result={89.8:[c['position'] for c in checks]}
        for t in times[1:]:result[t]=[a['position'] for a in min(frames,key=lambda f:abs(f['global_time_s']-t))['agents']]
        return result
    methods={'dm_count_hybrid':trajectories(out),'baidu_roi_hybrid':trajectories(ROOT/'artifacts/platform_hybrid'),'tracking_only':trajectories(ROOT/'artifacts/platform_1000/initializer')};scores=[]
    for t in times:
        truth=distribution(reference[t]);row=dict(horizon_s=round(t-89.8,1),reference_active=len(reference[t]),reference_static_head_visible=int(truth.sum()),reference_regions=truth.tolist())
        for name,states in methods.items():
            x=distribution(states[t]);row[name]=dict(static_head_visible=int(x.sum()),region_count_mae=float(np.mean(abs(x-truth))),region_counts=x.tolist(),active=len(states[t]))
        scores.append(row)
    summary=dict(success=True,count_source='dm-count',source_agent_id=state['source_plan_agent_id'],network_inference_interpreter=count_report['environment']['python'],weight_sha256=count_report['weight_sha256'],local_inference_frames=count_report['inference_frames'],new_cloud_count_calls=0,new_dynamic_tracking_calls=0,dynamic_tracking_cache_frames=100,raw_model_count=latest['mass_accounting']['full_image_mass'],mass_assigned_to_32_regions=latest['mass_accounting']['assigned_region_mass'],unassigned_border_mass=latest['mass_accounting']['unassigned_image_border_mass'],float_mass_residual=latest['mass_accounting']['mass_residual'],integer_count_budget=state['consistency_checks']['count_union'],integer_rounding_delta=state['consistency_checks']['integer_rounding_delta'],observed_individuals=len(state['individuals']),anonymous_group_samples=sum(g['count'] for g in state['groups']),modeled_population=state['consistency_checks']['modeled_population'],unexplained_observed_count=state['consistency_checks']['unexplained_observed_count'],unobserved_population=None,region_modes=dict(collections.Counter(r['mode'] for r in state['regions'])),max_region_mean_density_ppm2=max(r['density_ppm2'] for r in state['regions']),background_control_count=count_report['background_control_raw_count'],background_subtraction_applied=False,baidu_roi_counts_used=False,world_density_map_established=False,anonymous_position_distribution='same legal-area prior as Baidu baseline; DM-Count currently replaces counts, not intra-region position weights',native_initial_population=v['forecast_first_agents'],native_population_after_30s=v['forecast_last_agents'],generated_ensembles=20,actually_simulated_samples=[0],native_and_causality_checks_passed=True,aggregate_development_scores=scores,limitations=['Raw DM-Count is uncalibrated and has flowerbed background false positives','Only one synthetic case, no visibility-aware counting accuracy labels','32-region mean density does not establish fine world density or high-density switching','Group positions remain conditional anonymous samples; targets and flow are partly priors','Offline zero-latency replay; 20 sensitivity samples are not calibrated intervals'],state_sha256=hashlib.sha256((out/'hybrid_initial_state.json').read_bytes()).hexdigest())
    (out/'summary.json').write_text(json.dumps(summary,indent=2))
    image=plt.imread(ROOT/'artifacts/platform_1000/blender/layered/02_platform34/00099.png');mass=np.load(latest['density_file'],allow_pickle=False)['count_mass']
    fig,axes=plt.subplots(1,2,figsize=(16,5));im=axes[0].imshow(mass,cmap='inferno');axes[0].set_title(f"DM-Count raw image mass: {summary['raw_model_count']:.2f}");fig.colorbar(im,ax=axes[0],label='persons / 8x8 output cell');axes[1].imshow(image)
    for r in state['regions']:
        p=r['image_polygon'];x,y=p[0];w=p[1][0]-x;ht=p[2][1]-y;color='lime' if r['mode']=='INDIVIDUAL' else ('red' if r['mode']=='UNKNOWN' else 'orange');axes[1].add_patch(Rectangle((x,y),w,ht,fill=False,color=color,lw=.8));axes[1].text(x+8,y+40,str(r['count']),color=color,fontsize=7,bbox=dict(facecolor='black',alpha=.5,pad=1))
    axes[1].set_title('Integrated counts; green individual / orange group ownership')
    for ax in axes:ax.axis('off')
    fig.tight_layout();fig.savefig(out/'dm_count_replacement.png',dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,5));ax.plot([r['horizon_s'] for r in scores],[r['reference_static_head_visible'] for r in scores],marker='o',label='Reference static-head-visible')
    for key,label in [('dm_count_hybrid','DM-Count hybrid'),('baidu_roi_hybrid','Baidu ROI hybrid'),('tracking_only','Tracking only')]:ax.plot([r['horizon_s'] for r in scores],[r[key]['static_head_visible'] for r in scores],marker='o',label=label)
    ax.set(xlabel='Forecast horizon (s)',ylabel='Population in common observed support',title='Simulation development comparison; not independent count accuracy');ax.legend();fig.tight_layout();fig.savefig(out/'aggregate_comparison.png',dpi=160);plt.close(fig)
    table='\n'.join(f"| {r['horizon_s']:g} | {r['reference_static_head_visible']} | {r['tracking_only']['static_head_visible']} | {r['baidu_roi_hybrid']['static_head_visible']} | {r['dm_count_hybrid']['static_head_visible']} | {r['baidu_roi_hybrid']['region_count_mae']:.2f} | {r['dm_count_hybrid']['region_count_mae']:.2f} |" for r in scores)
    document=f'''# 本机DM-Count替换ROI计数

已核对会话 `91fb2489-faec-4bb7-a1d1-6ad285b6ff9d` 的本地计数测试，并将混合初始化默认计数源替换为DM-Count QNRF。百度动态短轨迹继续负责低密观测个体和群体运动约束；不再调用百度静态ROI计数，也不读取旧的粗区人数校正DM-Count结果。旧百度方案及结果保留为独立对照。

本文记录最初的区域内均匀布人对照。当前默认已升级为[密度布人与三层评价](2026-11-11_DM-Count密度布人与三层评价.md)，旧结果保留，执行本方案请显式使用`-PositionSource uniform`。

## 本地推理与计数合同

网络推理实际使用 `{count_report['environment']['python']}`，CUDA、FP32、ImageNet归一化、768像素核心分块、64像素上下文边缘；不缩放原始3840×2160图像。权重SHA256为 `{count_report['weight_sha256']}`。复用了已验证的推理脚本，在87.8、88.8、89.8秒三个历史帧重新推理，没有训练、微调或读取参考人口真值。

NPZ中的 `count_mass` 是每个8×8图像单元的人数质量，**不能再次乘64，也不是人/平方米**。按输出单元与原32区的分数面积相交积分，确保每份质量只归属一次；不从彩色热力图读数。密度积分、几何后处理使用既有Python环境，MassMotion使用自带SDK解释器，均不加载神经网络。

| 末帧质量核对 | 数值 |
| --- | ---: |
| 原始密度矩阵求和 | {summary['raw_model_count']:.6f} |
| 分配到32区 | {summary['mass_assigned_to_32_regions']:.6f} |
| 现有边界外未分配质量 | {summary['unassigned_border_mass']:.6f} |
| 浮点质量残差 | {summary['float_mass_residual']:.10f} |
| 全局一次取整后的区域人口预算 | {summary['integer_count_budget']} |
| 取整差（整数减区域质量） | {summary['integer_rounding_delta']:.6f} |

边界外质量单列保留，不重新归一化塞回32区。只对全域区域质量取整一次，再用最大余数法分配整数区域人数，取消旧的“8个粗区→32个细区”计数重校正。本次只替换计数，匿名位置仍使用相同合法面积先验，未宣称已把原始图像密度重建为精细世界密度图。

## 实际初始化与续跑

- 观测个体：{summary['observed_individuals']}人；匿名群体条件样本：{summary['anonymous_group_samples']}人；实际注入{summary['modeled_population']}人。
- 另有{summary['unexplained_observed_count']}人的区域计数无法定位，保留为未知；模型人数＋未解释人数等于{summary['integer_count_budget']}。视野外及静态遮挡后人口仍为UNKNOWN。
- 生成20组未校准敏感性样本，实际续跑样本0。30秒、150帧：{summary['native_initial_population']}→{summary['native_population_after_30s']}名活跃代理。
- 最大区域平均密度{summary['max_region_mean_density_ppm2']:.3f}人/平方米；不是细尺度峰值，未独立验证高密阈值切换。
- 质量守恒、唯一所有权、身体间距、未来/尚未返回观测隔离、原生位置/速度/计算面、SQLite和回放连接检查通过。复用此前20个输入未变化的烟雾测试，实际初态重新注入。

模型空背景对照仍计数约{summary['background_control_count']:.2f}人，已观察到花坛误响应。本次没有偷偷扣除该常数、做背景减法或按真值标定。由此可能生成虚假匿名人口，当前仅作可审计研究原型。

## 聚合开发对照

按同一32分区及静态头部可见性算子统计，未标注人体互相遮挡，不能作为检测召回率或神经网络准确率。两个计数模型的图像编码也不同：DM-Count用PNG，百度缓存由PNG转JPEG；本轮不是只改变模型的一次独立盲测。

| 预测秒数 | 参考范围人数 | 仅跟踪 | 百度ROI混合 | DM-Count混合 | 百度区域人数MAE | DM-Count区域人数MAE |
| --- | --- | --- | --- | --- | --- | --- |
{table}

所有初态都没有额外提供未来到达，参考世界有画面外人口；未来误差还包含边界与动力学误差。没有声称DM-Count必然优于百度，也未验证管控措施排序、预测区间覆盖或独立泛化能力。离线零延迟回放不等于实时5Hz系统。

## 使用

```powershell
# 现在默认使用本机DM-Count缓存，重建状态并运行MassMotion
./scripts/run_platform_hybrid.ps1 -PositionSource uniform
# 重新在alphapose中推理3帧，不调用百度静态API
./scripts/run_platform_hybrid.ps1 -PositionSource uniform -RefreshCounts
# 仅检查已有DM-Count初始化和回放
./scripts/run_platform_hybrid.ps1 -PositionSource uniform -SkipSimulation
# 显式复核旧百度ROI对照
./scripts/run_platform_hybrid.ps1 -CountSource baidu-roi -SkipSimulation
```

本机依赖已存在的Alphapose模型环境、权重、视频图像和动态跟踪缓存；不是空目录即可运行的独立发布包。当前结果在 `artifacts/platform_dmcount/`：

- [权威混合初态](../../artifacts/platform_dmcount/hybrid_initial_state.json)
- [密度积分与分区图](../../artifacts/platform_dmcount/dm_count_replacement.png)
- [聚合对照图](../../artifacts/platform_dmcount/aggregate_comparison.png)
- [原生回放](../../artifacts/platform_dmcount/platform_initialized_replay.mm)，选择PlatformEstimated；本地0.4秒映射全局89.8秒。
- [统计和计数来源](../../artifacts/platform_dmcount/summary.json)

原百度、54人和15人样例保留；原始场景和TongjiMotion源码未修改。
'''
    doc_path = ROOT/'doc/record/2026-11-11_DM-Count本机混合初始化替换实测.md'
    doc_path.parent.mkdir(parents=True, exist_ok=True)
    doc_path.write_text(document,encoding='utf8')
    print('DM_COUNT_HYBRID_DONE',json.dumps({k:val for k,val in summary.items() if k not in ['aggregate_development_scores','limitations','anonymous_position_distribution']},ensure_ascii=False))

if __name__=='__main__':main()
