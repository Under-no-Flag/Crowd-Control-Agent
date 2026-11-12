"""Aggregate existing simulation trajectories into coarse risk proxies.

No model inference, new simulation, API calls or threshold tuning. Reference
trajectories are evaluation-only. Temporal samples are not independent cases.
"""
import csv,json,hashlib,collections
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from hybrid_geometry import ROOT,HybridGeometry

def main():
    cfg=json.loads((ROOT/'config/existing_data_risk_diagnostics.json').read_text());out=ROOT/'artifacts/risk_diagnostics';out.mkdir(exist_ok=True)
    h=HybridGeometry();state=json.loads((ROOT/'artifacts/platform_dmcount/hybrid_initial_state.json').read_text());names=[r['id'] for r in state['regions']];area=np.array([r['area_m2'] for r in state['regions']]);assert (area>0).all()
    t0=cfg['state_time_s'];dt=cfg['sample_interval_s'];steps=round(max(cfg['forecast_horizons_s'])/dt);time=t0+np.arange(steps+1)*dt
    def observation(points):
        P=np.asarray(points,dtype=float).reshape(-1,3)
        if not len(P):return np.zeros(0,dtype=bool),np.zeros(0,dtype=int)
        Q=(P+[0,h.cfg['head_anchor_m'],0])@h.R.T+h.t;UV=Q@h.K.T;uv=UV[:,:2]/UV[:,2:]
        cols=np.searchsorted(h.xe,uv[:,0],side='right')-1;rows=np.searchsorted(h.ye,uv[:,1],side='right')-1;u,v=np.floor(uv).astype(int).T
        inside=(Q[:,2]>0)&(cols>=0)&(cols<8)&(rows>=0)&(rows<4)&(u>=0)&(u<3840)&(v>=0)&(v<2160)
        visible=np.zeros(len(P),dtype=bool);i=np.flatnonzero(inside);visible[i]=Q[i,2]<=h.depth[v[i],u[i]]+h.cfg['static_depth_tolerance_m']
        return visible,rows*8+cols
    def reduce_frames(frames):
        counts=[];flows=[];active=[];previous={};seen_times=[];line=cfg['diagnostic_cross_section']
        for t,ids,points in frames:
            assert abs(t-time[len(counts)])<1e-5,(t,time[len(counts)])
            P=np.asarray(points,dtype=float).reshape(-1,3);mask,owner=observation(P);counts.append(np.bincount(owner[mask],minlength=32));active.append(len(ids));seen_times.append(t)
            pairs=[(previous[int(a)],p) for a,p in zip(ids,P) if int(a) in previous];flow=[0,0]
            if pairs:
                A=np.array([p[0] for p in pairs]);B=np.array([p[1] for p in pairs]);up=(A[:,2]<line['z_m'])&(B[:,2]>=line['z_m']);down=(A[:,2]>=line['z_m'])&(B[:,2]<line['z_m']);cross=up|down
                if cross.any():
                    alpha=(line['z_m']-A[cross,2])/(B[cross,2]-A[cross,2]);Q=A[cross]+alpha[:,None]*(B[cross]-A[cross]);visible,_=observation(Q);valid=visible&(Q[:,0]>=line['x_min_m'])&(Q[:,0]<line['x_max_m']);flow=[int((valid&up[cross]).sum()),int((valid&down[cross]).sum())]
            flows.append(flow);previous={int(a):p for a,p in zip(ids,P)}
        assert len(counts)==steps+1
        return dict(counts=np.array(counts),flows=np.array(flows),active=np.array(active))
    def reference_frames():
        ids=[];points=[];current=None
        with (ROOT/cfg['reference_trajectory_file']).open(newline='') as f:
            for r in csv.DictReader(f):
                t=float(r['time_s'])
                if t<t0-1e-6:continue
                if t>time[-1]+1e-6:break
                if current is not None and abs(t-current)>1e-6:
                    yield current,ids,points;ids=[];points=[]
                current=t;ids.append(int(r['agent_id']));points.append([float(r[k]) for k in ['x_m','y_m','z_m']])
        if current is not None:yield current,ids,points
    folders={'tracking_only':ROOT/'artifacts/platform_1000/initializer','baidu_hybrid':ROOT/'artifacts/platform_hybrid','dm_count_hybrid':ROOT/'artifacts/platform_dmcount'}
    source_files=[ROOT/cfg['reference_trajectory_file'],ROOT/'config/existing_data_risk_diagnostics.json',ROOT/'artifacts/platform_dmcount/hybrid_initial_state.json',ROOT/'config/camera_calibration_4k.json',ROOT/'config/platform_hybrid.json',ROOT/'artifacts/platform_1000/blender/02_platform34_environment.exr',Path(__file__)]
    def predicted_frames(folder):
        report=json.loads((folder/'injection_report.json').read_text());assert report['success'];initial=report['estimated']['checks'];yield t0,[c['native_id'] for c in initial],[c['position'] for c in initial]
        for frame in json.loads((folder/'initialized_prediction.json').read_text()):yield frame['global_time_s'],[a['id'] for a in frame['agents']],[a['position'] for a in frame['agents']]
    data={'reference':reduce_frames(reference_frames())}
    for name,folder in folders.items():
        data[name]=reduce_frames(predicted_frames(folder));source_files.extend([folder/'initialized_prediction.json',folder/'injection_report.json'])
    for method,v in data.items():assert (v['counts'].sum(1)<=v['active']).all(),method
    truth=data['reference']['counts'];rho_ref=truth/area;results=[];levels=cfg['diagnostic_density_levels_ppm2'];topk=cfg['hotspot_top_k']
    def div(a,b):return float(a/b) if b else None
    def first_onsets(mask):
        return {c:int(np.flatnonzero(mask[:,c])[0]) for c in range(mask.shape[1]) if not mask[0,c] and mask[:,c].any()}
    for H in cfg['forecast_horizons_s']:
        stop=round(H/dt);T=truth[:stop+1];R=rho_ref[:stop+1];sl=slice(1,stop+1)
        for name in folders:
            P=data[name]['counts'][:stop+1];Q=P/area;error=P[sl]-T[sl];idx_true=np.unravel_index(np.argmax(R),R.shape);idx_pred=np.unravel_index(np.argmax(Q),Q.shape)
            ious=[]
            for tr,pr in zip(R[sl],Q[sl]):
                ai=np.flatnonzero(tr>0);bi=np.flatnonzero(pr>0);a=set(ai[np.argsort(-tr[ai],kind='stable')[:topk]]);b=set(bi[np.argsort(-pr[bi],kind='stable')[:topk]])
                if a|b:ious.append(len(a&b)/len(a|b))
            ref_flow=data['reference']['flows'][1:stop+1].sum(0);pred_flow=data[name]['flows'][1:stop+1].sum(0)
            row=dict(method=name,horizon_s=H,future_intervals=stop,region_population_mae=float(np.mean(abs(error))),region_population_bias=float(np.mean(error)),region_density_mae_ppm2=float(np.mean(abs(error)/area)),reference_population_person_seconds=float(T[sl].sum()*dt),predicted_population_person_seconds=float(P[sl].sum()*dt),reference_density_weighted_load=float((T[sl]*R[sl]).sum()*dt),predicted_density_weighted_load=float((P[sl]*Q[sl]).sum()*dt),density_weighted_load_units='persons squared seconds / m2; concentration proxy, not accident risk',reference_peak_mean_density_ppm2=float(R[idx_true]),predicted_peak_mean_density_ppm2=float(Q[idx_pred]),peak_density_absolute_error_ppm2=float(abs(Q[idx_pred]-R[idx_true])),reference_peak_region=names[idx_true[1]],predicted_peak_region=names[idx_pred[1]],reference_peak_horizon_s=float(idx_true[0]*dt),predicted_peak_horizon_s=float(idx_pred[0]*dt),mean_top3_density_region_iou=float(np.mean(ious)),reference_diagnostic_crossings_plus_minus_z=ref_flow.tolist(),predicted_diagnostic_crossings_plus_minus_z=pred_flow.tolist(),diagnostic_crossing_absolute_errors=abs(pred_flow-ref_flow).tolist(),density_level_sensitivity=[])
            for level in levels:
                rt=R>level;pt=Q>level;tp=float((rt[sl]&pt[sl]).sum()*dt);fn=float((rt[sl]&~pt[sl]).sum()*dt);fp=float((~rt[sl]&pt[sl]).sum()*dt)
                E=float((T[sl]*rt[sl]).sum()*dt);Ep=float((P[sl]*pt[sl]).sum()*dt);tr_on=first_onsets(rt);pr_on=first_onsets(pt);matched=set(tr_on)&set(pr_on)
                row['density_level_sensitivity'].append(dict(diagnostic_level_ppm2=level,operational_warning_limit=False,reference_exceedance_person_seconds=E,predicted_exceedance_person_seconds=Ep,absolute_exposure_error_person_seconds=abs(Ep-E),reference_exceedance_region_seconds=float(rt[sl].sum()*dt),predicted_exceedance_region_seconds=float(pt[sl].sum()*dt),false_alarm_region_seconds=fp,missed_region_seconds=fn,region_time_recall=div(tp,tp+fn),region_time_precision=div(tp,tp+fp),region_time_iou=div(tp,tp+fp+fn),reference_future_onset_regions=len(tr_on),predicted_future_onset_regions=len(pr_on),matched_noncensored_future_onset_regions=len(matched),missed_reference_future_onset_regions=len(set(tr_on)-set(pr_on)),onset_time_mae_s=float(np.mean([abs(tr_on[c]-pr_on[c])*dt for c in matched])) if matched else None,reference_left_censored_regions=int(rt[0].sum()),reference_right_censored_regions=int(rt[-1].sum()),interpretation='region-time occupancy, not independent episode recall; onsets already active at t0 are censored'))
            assert all(a['reference_exceedance_person_seconds']>=b['reference_exceedance_person_seconds'] for a,b in zip(row['density_level_sensitivity'],row['density_level_sensitivity'][1:]))
            assert all(a['predicted_exceedance_person_seconds']>=b['predicted_exceedance_person_seconds'] for a,b in zip(row['density_level_sensitivity'],row['density_level_sensitivity'][1:]))
            results.append(row)
    peak=np.unravel_index(np.argmax(rho_ref),rho_ref.shape)
    report=dict(success=True,evidence='Existing-data single-case coarse-region development diagnostics; not operational acceptance',protocol=cfg,reference_cases=1,frames_including_initial=steps+1,reference_peak_region_mean_density_ppm2=float(rho_ref[peak]),reference_peak_region=names[peak[1]],reference_peak_horizon_s=float(peak[0]*dt),count_scope='same fixed 32 joint-surface ROIs; generic head-height static visibility, no dynamic head visibility labels',results=results,not_evaluated=dict(probabilistic_forecast='Only one actual forecast trajectory per method; initial samples are not forecast ensemble',operational_warning_accuracy='Operational threshold, sustained-event definition and alarm/latency policy unregistered',queue_and_spillback_accuracy='No registered queue definition, queue zones or independent queue label',independent_generalization='Only one synthetic reference scenario',pure_initialization_error='Reference and initialized runs use different desired-speed priors and unresolved future boundaries'),sha256={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in source_files})
    (out/'metrics.json').write_text(json.dumps(report,indent=2));np.savez_compressed(out/'series.npz',time_s=time,area_m2=area,region_names=np.array(names),**{name+'_counts':v['counts'] for name,v in data.items()},**{name+'_flows':v['flows'] for name,v in data.items()})
    fig,axes=plt.subplots(1,3,figsize=(16,4.5))
    for name,v in data.items():
        axes[0].plot(time-t0,v['counts'].sum(1),label=name);axes[1].plot(time-t0,(v['counts']/area).max(1),label=name)
        N=v['counts'][1:];rho=N/area;axes[2].plot(levels,[float((N*(rho>x)).sum()*dt) for x in levels],marker='o',label=name)
    axes[0].set(xlabel='Forecast horizon (s)',ylabel='Population in common observed support');axes[1].set(xlabel='Forecast horizon (s)',ylabel='Maximum joint-ROI mean density (persons/m2)');axes[2].set(xlabel='Diagnostic density level (not safety limit)',ylabel='Exceedance exposure (person seconds)')
    for ax in axes:ax.legend(fontsize=6)
    fig.tight_layout();fig.savefig(out/'risk_proxy_diagnostics.png',dpi=160);plt.close(fig)
    lines=[]
    for row in results:
        if row['horizon_s']==30:lines.append(f"| {row['method']} | {row['region_population_mae']:.3f} | {row['region_density_mae_ppm2']:.4f} | {row['predicted_peak_mean_density_ppm2']:.3f} | {row['mean_top3_density_region_iou']:.3f} | {row['predicted_diagnostic_crossings_plus_minus_z']} |")
    exposure=[]
    for level in levels:
        selected=[next(v for v in r['density_level_sensitivity'] if v['diagnostic_level_ppm2']==level) for r in results if r['horizon_s']==30]
        exposure.append(f"| {level:g} | {selected[0]['reference_exceedance_person_seconds']:.1f} | "+' | '.join(f"{r['predicted_exceedance_person_seconds']:.1f}" for r in selected)+' |')
    reference_flow=data['reference']['flows'][1:].sum(0).tolist()
    document=f'''# 利用已有数据进行客流风险预测评价

可以立即建立并计算单场景的粗分区风险代理指标。“风险预测证据不足”不等于没有数据或不能计算，而是此前主要只计算了人数终点误差，尚未完成风险指标覆盖和独立验收。本次只读取已有参考轨迹、实际续跑、相机及静态面积，没有新增神经网络推理、云API或仿真。

## 数据与口径

起点89.8秒，5Hz，完整覆盖未来30秒；每条轨迹包含初态及150个未来时刻。按相同32个联合支撑区域、相同静态头部可见性算子计数。区域面积沿用既有静态可行走支持；楼层联合平均密度不是精细世界密度。人体互相遮挡未标注，此处不是人头召回率。

积分采用未来区间右端矩形法，时间分辨率0.2秒；峰值包括t0当前状态。前3个密度热点区域及z=-140米、x在[45,90)米的双向诊断断面在计算前写入配置。断面不是经过业务确认的出入口。阈值0.5、1、1.5、2仅用于敏感性曲线，不是安全标准，也不据此判业务合格。

## 已经计算的指标

| 指标 | 当前可回答的问题 |
| --- | --- |
| 全窗口人数MAE、偏差与密度MAE | 不是只看第30秒，而是整个预测期间区域状态差多少 |
| 峰值密度、位置及出现时刻 | 是否低估或错置粗尺度积聚 |
| 前3热点区域IoU | 是否把最拥挤区域预测在相近的位置 |
| 人口驻留人时、密度加权人口负荷 | 预测的人口规模、持续时间和集中程度是否一致；不是事故概率 |
| 分方向累计过线人数 | 是否预测到双向流动，而非仅看净流量 |
| 暴露曲线E(rho) | 对一系列分析密度水平，预测暴露人时和参考相差多少 |
| 超限区域时间的命中、漏报和误报 | 覆盖多少区域·秒；不冒充独立风险事件召回率 |
| 首次未来超限与截尾标记 | 区分新发生、初态已存在和窗口末仍持续；不是已验收的实时预警 |

## 30秒完整窗口结果

| 方案 | 区域人数MAE | 密度MAE 人/平方米 | 最大区域均值密度 | 前3热点平均IoU | 双向累计过线人数 [+Z,-Z] |
| --- | --- | --- | --- | --- | --- |
{chr(10).join(lines)}

参考世界对应断面人数为{reference_flow}；参考全窗口最大区域均值密度为{report['reference_peak_region_mean_density_ppm2']:.3f}人/平方米，出现在{report['reference_peak_region']}、预测第{report['reference_peak_horizon_s']:.1f}秒。不能由粗分区均值推断楼梯口等更小空间不存在热点。

| 分析密度水平 | 参考暴露 人·秒 | tracking_only | baidu_hybrid | dm_count_hybrid |
| --- | --- | --- | --- | --- |
{chr(10).join(exposure)}

若某水平没有参考超限，漏报率分母为0，输出null而不是“0漏报、风险合格”；仍可报告误报。初态已超限的区域不是新事件，不用于证明提前预警能力。完整逐时长、逐阈值结果在JSON中。

## 证据不足具体指什么

1. **缺少独立验证，不是缺少计算材料。**当前只有一个合成参考场景，不能把150个相邻时刻当作150个独立案例。
2. **缺少已登记的业务风险定义与容忍误差。**可以算密度、暴露与阈值曲线，但不能擅自把某数值定为警戒线并判报警合格。
3. **评价尺度与覆盖有限。**现有32区是联合支撑的粗分区，不能代替固定世界网格、具体楼梯口队列及画面外风险；现有原始轨迹可继续用于建立这些空间指标。
4. **缺少概率预测证据。**各方案只有一条实际未来轨迹，20组初态不等于20条未来预测；目前不能据此验收概率预测和区间校准。单点可以作为退化分布打分，但这不等于已验证概率能力。
5. **尚未隔离误差来源。**期望速度先验、未来边界和初态均有差异，结果是单案例端到端开发表现，不能全部归因于初始化。
6. **缺少特定业务指标的定义或标注。**例如排队、回溢、报警触发和实际在线可用时间；这不妨碍先评价其他已有区域指标。

风险预测评价本身不需要先做管控干预分支，也不要求先恢复所有人的身份或精确轨迹。当前结论应表述为“已取得单案例、粗尺度、确定性风险代理评价”，其后再验独立泛化、业务事件和概率能力，而不是笼统说完全没有风险预测证据。

## 文件

- [完整指标与输入哈希](../../artifacts/risk_diagnostics/metrics.json)
- [逐时刻人数、面积及双向流量](../../artifacts/risk_diagnostics/series.npz)
- [人数、峰值及暴露曲线图](../../artifacts/risk_diagnostics/risk_proxy_diagnostics.png)
- [分析配置](../../config/existing_data_risk_diagnostics.json)

复现：`python scripts/evaluate_existing_risk_diagnostics.py`。这属于仿真后处理，不加载或评测神经网络。
'''
    doc_path = ROOT/'doc/record/2026-11-11_已有数据的客流风险代理评价.md'
    doc_path.parent.mkdir(parents=True, exist_ok=True)
    doc_path.write_text(document,encoding='utf8')
    print('EXISTING_RISK_DIAGNOSTICS',json.dumps(dict(success=True,frames=steps+1,reference_max_density=report['reference_peak_region_mean_density_ppm2'],reference_flow=reference_flow,window_30s=[{k:r[k] for k in ['method','region_population_mae','region_density_mae_ppm2','predicted_peak_mean_density_ppm2','mean_top3_density_region_iou']} for r in results if r['horizon_s']==30]),ensure_ascii=False))
if __name__=='__main__':main()
