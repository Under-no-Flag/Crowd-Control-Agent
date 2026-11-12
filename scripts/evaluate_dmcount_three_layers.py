"""Evaluate cached image mass, native world state and actual 30 s continuations.

Evaluation-only reference access. No truth feedback into the initializer. Run
in alphapose per AGENTS.md because layer 1 evaluates a neural model's output.
"""
import collections
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from hybrid_geometry import HybridGeometry, ROOT
from prepare_dmcount_hybrid_counts import integrate_mass


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def tv(a, b):
    return float(np.abs(a/a.sum()-b/b.sum()).sum()/2) if a.sum() and b.sum() else None


class Scoring:
    def __init__(self, h, protocol, state):
        self.h = h
        self.protocol = protocol
        self.area = np.array([r['area_m2'] for r in state['regions']])
        self.surfaces = list(h.g.rows)

    def project(self, P, common_roi=True):
        P = np.asarray(P, dtype=float).reshape(-1, 3)
        Q = (P+[0, self.h.cfg['head_anchor_m'], 0])@self.h.R.T+self.h.t
        U = Q@self.h.K.T
        uv = U[:, :2]/U[:, 2:]
        u, v = np.floor(uv).astype(int).T
        c = np.searchsorted(self.h.xe, uv[:, 0], side='right')-1
        r = np.searchsorted(self.h.ye, uv[:, 1], side='right')-1
        mask = (Q[:, 2] > 0)&(u >= 0)&(u < 3840)&(v >= 0)&(v < 2160)
        if common_roi:
            mask &= (r >= 0)&(r < 4)&(c >= 0)&(c < 8)
        i = np.flatnonzero(mask)
        mask[i] &= Q[i, 2] <= self.h.depth[v[i], u[i]]+self.h.cfg['static_depth_tolerance_m']
        return uv, mask, r*8+c

    def world_counts(self, P, surfaces, step):
        # Fixed world box and separate surface channels, unchanged across methods.
        nx, nz = int(np.ceil(66/step)), int(np.ceil(100/step))
        x = np.floor((P[:, 0]-35)/step).astype(int)
        z = np.floor((P[:, 2]+190)/step).astype(int)
        sf = np.array([self.surfaces.index(s) for s in surfaces])
        valid = (x >= 0)&(x < nx)&(z >= 0)&(z < nz)
        assert valid.all(), 'Visible points outside the registered world scoring box'
        indices = (sf*nz+z)*nx+x
        return np.bincount(indices, minlength=len(self.surfaces)*nx*nz)

    def reduce(self, frame):
        uv, mask, owner = self.project(frame['points'])
        P = frame['points'][mask]
        surfaces = frame['surfaces'][mask]
        return dict(counts=np.bincount(owner[mask], minlength=32),
                    world={str(step): self.world_counts(P, surfaces, step) for step in self.protocol['world_evaluation_cell_sizes_m']},
                    points=P, surfaces=surfaces, velocity=frame['velocity'][mask], uv=uv[mask])


def frame(points, surfaces, velocity):
    return dict(points=np.asarray(points, dtype=float).reshape(-1, 3), surfaces=np.asarray(surfaces),
                velocity=np.asarray(velocity, dtype=float).reshape(-1, 3))


def nearest_distribution_distance(reference, prediction):
    forward, reverse = [], []
    unmatched_ref, unmatched_pred = 0, 0
    for s in set(reference['surfaces']) | set(prediction['surfaces']):
        A = reference['points'][reference['surfaces'] == s]
        B = prediction['points'][prediction['surfaces'] == s]
        if not len(A) or not len(B):
            unmatched_ref += len(A)
            unmatched_pred += len(B)
            continue
        forward.extend(cKDTree(B).query(A)[0].tolist())
        reverse.extend(cKDTree(A).query(B)[0].tolist())
    return dict(reference_to_prediction_mean_nearest_m=float(np.mean(forward)) if forward else None,
                prediction_to_reference_mean_nearest_m=float(np.mean(reverse)) if reverse else None,
                reference_points_on_missing_surfaces=unmatched_ref, predicted_points_on_missing_surfaces=unmatched_pred,
                note='Same-surface distribution distance; not identity matching. Missing-surface points are reported separately, never scored as zero distance.')


def main():
    assert 'alphapose' in sys.prefix.lower(), 'Use the alphapose interpreter for model-output evaluation'
    cfg_path = ROOT/'config/dmcount_density_placement.json'
    cfg = json.loads(cfg_path.read_text())
    base = ROOT/cfg['baseline_directory']
    out = ROOT/cfg['output_directory']
    evaluation = out/'evaluation'
    evaluation.mkdir(exist_ok=True)
    verified = json.loads((out/'verification.json').read_text())
    assert verified['success'] and verified['native_injection_passed']
    density_verified = json.loads((out/'density_verification.json').read_text())
    assert density_verified['success'] and density_verified['native_roi_counts_equal_requested']
    state = json.loads((out/'hybrid_initial_state.json').read_text())
    h = HybridGeometry()
    scorer = Scoring(h, cfg, state)
    t0 = cfg['state_time_s']
    reference_path = ROOT/'artifacts/platform_1000/trajectories.csv'
    reference_raw = collections.defaultdict(lambda: dict(points=[], surfaces=[], velocity=[]))
    with reference_path.open(newline='') as f:
        for r in csv.DictReader(f):
            t = float(r['time_s'])
            if t < 87.8-1e-6:
                continue
            if t > t0+30+1e-6:
                break
            q = reference_raw[round(t*5)]
            q['points'].append([float(r[k]) for k in ['x_m', 'y_m', 'z_m']])
            q['surfaces'].append(r['floor'])
            q['velocity'].append([float(r[k]) for k in ['vx_mps', 'vy_mps', 'vz_mps']])
    reference_raw = {k: frame(**v) for k, v in reference_raw.items()}
    reference = [scorer.reduce(reference_raw[round(t0*5)+i]) for i in range(151)]
    records = list(map(json.loads, (base/'count_responses.jsonl').read_text().splitlines()))
    image_results = []
    image_grids = None
    for r in records:
        assert r['observed_at_s'] <= t0 and r['available_at_s'] <= t0
        path = Path(r['density_file'])
        assert sha(path) == r['density_sha256']
        with np.load(path, allow_pickle=False) as f:
            mass = f['count_mass']
            stride = int(f['stride'])
        uv, mask, _ = scorer.project(reference_raw[round(r['observed_at_s']*5)]['points'], common_roi=False)
        heads = uv[mask]
        grids = []
        for size in cfg['image_evaluation_cell_sizes_px']:
            xe = list(range(0, 3840, size))+[3840]
            ye = list(range(0, 2160, size))+[2160]
            predicted, audit = integrate_mass(mass, stride, xe, ye)
            P = np.array(predicted).reshape(len(ye)-1, len(xe)-1)
            T = np.histogram2d(heads[:, 1], heads[:, 0], bins=[ye, xe])[0]
            assert abs(P.sum()-mass.sum(dtype=np.float64)) < 1e-6
            grids.append(dict(cell_size_px=size, grid_count_mae=float(abs(P-T).mean()),
                              grid_count_l1=float(abs(P-T).sum()), normalized_mass_total_variation=tv(T, P)))
            if size == 128 and abs(r['observed_at_s']-t0) < 1e-6:
                image_grids = T, P
        image_results.append(dict(observation_time_s=r['observed_at_s'], reference_projected_static_heads=len(heads),
                                  raw_dm_count=float(mass.sum(dtype=np.float64)), absolute_count_error=float(abs(mass.sum(dtype=np.float64)-len(heads))),
                                  relative_count_error=float(abs(mass.sum(dtype=np.float64)-len(heads))/len(heads)), spatial_grids=grids))
    methods = {'baidu_hybrid': ROOT/'artifacts/platform_hybrid', 'dm_uniform': base, 'dm_density': out}
    reduced = {}
    source_files = [cfg_path, reference_path, ROOT/'config/camera_calibration_4k.json', ROOT/'config/platform_hybrid.json',
                    ROOT/'artifacts/platform_1000/blender/02_platform34_environment.exr', Path(__file__).resolve(),
                    ROOT/'scripts/sample_dmcount_density.py', base/'count_responses.jsonl',
                    out/'spatial_sampling_report.json', out/'state_ensemble.json', out/'density_verification.json', out/'hybrid_initial_state.json',
                    ROOT/'scripts/verify_dmcount_density.py', ROOT/'scripts/inject_platform_state_sdk.py']
    source_files.extend([Path('E:/MassMotion/Bund_v2038_20261109/bund_v2038.mm'), Path('E:/MassMotion/Bund_v2038_20261109/config/network_layout.json')])
    for r in records:
        source_files.extend([Path(r['density_file']), ROOT/'artifacts/platform_1000/blender/layered/02_platform34'/('{:05d}.png'.format(r['frame']))])
    initial_scores, forecast_scores = [], []
    R = np.array([r['counts'] for r in reference])
    for name, folder in methods.items():
        injection = json.loads((folder/'injection_report.json').read_text())
        assert injection['success']
        rows = injection['estimated']['checks']
        frames = [frame([a['position'] for a in rows], [a['actual_surface'] for a in rows], [a['velocity'] for a in rows])]
        predictions = json.loads((folder/'initialized_prediction.json').read_text())
        assert len(predictions) == 150
        for i, f in enumerate(predictions):
            assert abs(f['global_time_s']-(t0+(i+1)*.2)) < 1e-5
            frames.append(frame([a['position'] for a in f['agents']], [a['surface'] for a in f['agents']], [a['velocity'] for a in f['agents']]))
        scored = [scorer.reduce(f) for f in frames]
        reduced[name] = scored
        P = np.array([s['counts'] for s in scored])
        source_files.extend([folder/'injection_report.json', folder/'initialized_prediction.json', folder/'state_ensemble.json'])
        initial = dict(method=name, reference_count=int(R[0].sum()), predicted_count=int(P[0].sum()),
                       region_count_mae=float(abs(P[0]-R[0]).mean()), region_density_mae_ppm2=float((abs(P[0]-R[0])/scorer.area).mean()),
                       normalized_roi_total_variation=tv(R[0], P[0]),
                       reference_mean_speed_mps=float(np.linalg.norm(reference[0]['velocity'], axis=1).mean()),
                       predicted_mean_speed_mps=float(np.linalg.norm(scored[0]['velocity'], axis=1).mean()),
                       reference_surface_counts=dict(collections.Counter(reference[0]['surfaces'])),
                       predicted_surface_counts=dict(collections.Counter(scored[0]['surfaces'])),
                       same_surface_nearest_distance=nearest_distribution_distance(reference[0], scored[0]), world_grids=[])
        for step in cfg['world_evaluation_cell_sizes_m']:
            a, b = reference[0]['world'][str(step)], scored[0]['world'][str(step)]
            initial['world_grids'].append(dict(cell_size_m=step, count_l1=float(abs(a-b).sum()), normalized_mass_total_variation=tv(a, b)))
        initial_scores.append(initial)
        for H in cfg['forecast_horizons_s']:
            stop = round(H/.2)
            error = P[1:stop+1]-R[1:stop+1]
            result = dict(method=name, horizon_s=H, region_population_mae=float(abs(error).mean()),
                          region_density_mae_ppm2=float((abs(error)/scorer.area).mean()),
                          reference_population_person_seconds=float(R[1:stop+1].sum()*.2), predicted_population_person_seconds=float(P[1:stop+1].sum()*.2),
                          endpoint_reference_count=int(R[stop].sum()), endpoint_predicted_count=int(P[stop].sum()),
                          endpoint_region_population_mae=float(abs(P[stop]-R[stop]).mean()),
                          endpoint_region_density_mae_ppm2=float((abs(P[stop]-R[stop])/scorer.area).mean()),
                          mean_world_2m_total_variation=float(np.mean([tv(a['world']['2.0'], b['world']['2.0']) for a, b in zip(reference[1:stop+1], scored[1:stop+1])])),
                          density_level_sensitivity=[])
            for level in cfg['diagnostic_density_levels_ppm2']:
                T = R[1:stop+1]
                Q = P[1:stop+1]
                rt, pt = T/scorer.area > level, Q/scorer.area > level
                tp, fn, fp = (rt & pt).sum(), (rt & ~pt).sum(), (~rt & pt).sum()
                E, Ep = float((T*rt).sum()*.2), float((Q*pt).sum()*.2)
                result['density_level_sensitivity'].append(dict(diagnostic_level_ppm2=level, safety_limit=False,
                    reference_exposure_person_seconds=E, predicted_exposure_person_seconds=Ep, absolute_exposure_error_person_seconds=abs(Ep-E),
                    region_time_recall=float(tp/(tp+fn)) if tp+fn else None, region_time_precision=float(tp/(tp+fp)) if tp+fp else None))
            forecast_scores.append(result)
    old = json.loads((ROOT/'artifacts/risk_diagnostics/metrics.json').read_text())
    for new_name, old_name in [('baidu_hybrid', 'baidu_hybrid'), ('dm_uniform', 'dm_count_hybrid')]:
        for H in cfg['forecast_horizons_s']:
            a = next(r for r in forecast_scores if r['method'] == new_name and r['horizon_s'] == H)
            b = next(r for r in old['results'] if r['method'] == old_name and r['horizon_s'] == H)
            for k in ['region_population_mae', 'region_density_mae_ppm2']:
                assert abs(a[k]-b[k]) < 1e-10, (new_name, H, k)
    baseline_sampling = json.loads((base/'state_ensemble.json').read_text())
    weighted_sampling = json.loads((out/'state_ensemble.json').read_text())
    for a, b in zip(baseline_sampling['samples'], weighted_sampling['samples']):
        assert a['group_counts'] == b['group_counts']
        assert len(a['agents']) == len(b['agents'])
        for x, y in zip(a['agents'], b['agents']):
            assert x['estimated_id'] == y['estimated_id'] and x['goal'] == y['goal']
            assert np.array_equal(np.array(x['velocity_mps'])[[0, 2]], np.array(y['velocity_mps'])[[0, 2]])
            if x['source_kind'] == 'observed_individual':
                assert x == y
    sampling_report = json.loads((out/'spatial_sampling_report.json').read_text())
    assert sampling_report['baseline_hashes_unchanged'] == {name: sha(base/name) for name in sampling_report['baseline_hashes_unchanged']}
    accepted = collections.Counter()
    for counts in sampling_report['samples'][0]['regions'].values():
        accepted.update(counts)
    report = dict(success=True, evaluation_python=sys.executable, evaluation_prefix=sys.prefix, protocol=cfg,
                  evidence='Single synthetic case; posthoc development comparison, not operational acceptance',
                  layer_1_image=dict(truth='generic projected head-anchor static-visibility proxy; human occlusion not annotated; not an independent detector benchmark',
                                     baidu_fine_density_comparison='Unavailable: Baidu baseline retains ROI counts, not a native fine image mass field', frames=image_results),
                  layer_2_native_world_initial_state=dict(scoring_scope='common static-head-visible support; fixed world box x[35,101), z[-190,-90), separate surface channels',
                                                         scores=initial_scores),
                  layer_3_actual_free_forecast=dict(seconds=30, frames=150, actually_simulated_samples=[0], scores=forecast_scores),
                  matched_ablation=dict(baseline='dm_uniform', intervention='dm_density', counts_individuals_horizontal_velocities_goals_equal=True,
                                        native_profile_seed_and_threads_equal=True, vertical_velocity='recomputed tangent to sampled surface',
                                        native_desired_speed_prior='Same 1.3m/s mean in both estimated runs; reference mean prior 1.0m/s remains different'),
                  sampling_sample0=dict(accepted_anonymous=accepted['accepted_agents'], density_component_accepted=accepted['dm_count_mass_accepted'],
                                        area_regularization_accepted=accepted['legal_area_regularization_accepted'], counters=dict(accepted)),
                  checks=dict(baseline_metrics_regression=True, baseline_artifacts_unchanged=True, native_verification=True, paired_motion_contract=True,
                              future_or_unavailable_density_ignored=sampling_report['future_or_unavailable_density_ignored']),
                  native_density_verification=density_verified,
                  limitations=['Only one actual weighted continuation; 20 initial sensitivity samples are not 20 forecast trajectories',
                               'Fixed regional counts preserve background false positives and 10 unlocated people; no truth-based correction',
                               'Multi-surface assignment and head height remain priors; no identity reconstruction',
                               'Image and world metrics use synthetic projection proxies, not human-annotated visible heads',
                               'No extra unseen future arrivals; future error includes boundary and motion-model mismatch'],
                  sha256={(p.relative_to(ROOT).as_posix() if ROOT in p.parents else p.as_posix()): sha(p) for p in set(source_files)})
    (evaluation/'three_layers.json').write_text(json.dumps(report, indent=2))
    np.savez_compressed(evaluation/'forecast_series.npz', time_s=np.arange(151)*.2,
                        reference_counts=R, area_m2=scorer.area, **{name+'_counts': np.array([s['counts'] for s in v]) for name, v in reduced.items()})
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5), constrained_layout=True)
    T, P = image_grids
    vmax = max(T.max(), P.max())
    for ax, values, title in zip(axes[:2], [T, P], ['Reference projected heads (128 px cells)', 'Raw DM-Count integrated mass (128 px cells)']):
        im = ax.imshow(values, vmin=0, vmax=vmax, cmap='inferno', interpolation='nearest')
        ax.set_title(title, fontsize=10)
        ax.axis('off')
    fig.colorbar(im, ax=list(axes[:2]), shrink=.7, label='Persons per image bin')
    limit = float(abs(P-T).max())
    residual = axes[2].imshow(P-T, cmap='coolwarm', vmin=-limit, vmax=limit)
    fig.colorbar(residual, ax=axes[2], shrink=.7, label='Count difference per image bin')
    axes[2].set_title('DM-Count minus projection proxy', fontsize=10)
    axes[2].axis('off')
    fig.savefig(evaluation/'layer1_image.png', dpi=170)
    plt.close(fig)
    fig, axes = plt.subplots(1, 4, figsize=(15, 5), sharex=True, sharey=True)
    for ax, name, values in zip(axes, ['Reference', 'Baidu hybrid', 'DM uniform', 'DM density weighted'],
                                 [reference[0], reduced['baidu_hybrid'][0], reduced['dm_uniform'][0], reduced['dm_density'][0]]):
        for surface in scorer.surfaces:
            points = values['points'][values['surfaces'] == surface]
            if len(points):
                ax.scatter(points[:, 0], points[:, 2], s=3, alpha=.75, label=surface)
        ax.set_title(name+'; N='+str(len(values['points'])), fontsize=10)
        ax.set_xlabel('World x (m)')
        ax.set_aspect('equal')
    axes[0].set_ylabel('World z (m)')
    legend = {}
    for ax in axes:
        handles, labels = ax.get_legend_handles_labels()
        legend.update(zip(labels, handles))
    fig.legend(legend.values(), legend.keys(), loc='lower center', ncol=5, fontsize=6)
    fig.tight_layout(rect=(0, .08, 1, 1))
    fig.savefig(evaluation/'layer2_world.png', dpi=170)
    plt.close(fig)
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
    times = np.arange(151)*.2
    axes[0].plot(times, R.sum(1), label='Reference', color='black')
    for name, values in reduced.items():
        P = np.array([s['counts'] for s in values])
        axes[0].plot(times, P.sum(1), label=name)
        axes[1].plot(times, abs(P-R).mean(1), label=name)
        axes[2].plot(times, (abs(P-R)/scorer.area).mean(1), label=name)
    for ax, ylabel in zip(axes, ['Population in common support', 'Region population MAE (persons)', 'Region density MAE (persons/m2)']):
        ax.set(xlabel='Forecast horizon (s)', ylabel=ylabel)
        ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(evaluation/'layer3_forecast.png', dpi=170)
    plt.close(fig)
    write_document(report, evaluation)
    print('THREE_LAYERS_VERIFIED', json.dumps(dict(initial=initial_scores, future30=[r for r in forecast_scores if r['horizon_s'] == 30],
                                                   sampling=report['sampling_sample0']), ensure_ascii=False))


def write_document(r, evaluation):
    initial = r['layer_2_native_world_initial_state']['scores']
    future = [x for x in r['layer_3_actual_free_forecast']['scores'] if x['horizon_s'] == 30]
    image = r['layer_1_image']['frames']
    image_rows = '\n'.join('| {:.1f} | {} | {:.2f} | {:.3f} | {:.3f} |'.format(
        x['observation_time_s'], x['reference_projected_static_heads'], x['raw_dm_count'],
        next(g for g in x['spatial_grids'] if g['cell_size_px'] == 128)['grid_count_mae'],
        next(g for g in x['spatial_grids'] if g['cell_size_px'] == 128)['normalized_mass_total_variation']) for x in image)
    initial_rows = '\n'.join('| {} | {} | {:.3f} | {:.3f} | {:.3f} |'.format(
        x['method'], x['predicted_count'], x['region_count_mae'],
        next(g for g in x['world_grids'] if g['cell_size_m'] == 1)['normalized_mass_total_variation'],
        next(g for g in x['world_grids'] if g['cell_size_m'] == 2)['normalized_mass_total_variation']) for x in initial)
    future_rows = '\n'.join('| {} | {:.3f} | {:.4f} | {:.3f} | {} |'.format(
        x['method'], x['region_population_mae'], x['region_density_mae_ppm2'], x['mean_world_2m_total_variation'], x['endpoint_predicted_count']) for x in future)
    s = r['sampling_sample0']
    ui = next(x for x in initial if x['method'] == 'dm_uniform')
    wi = next(x for x in initial if x['method'] == 'dm_density')
    uf = next(x for x in future if x['method'] == 'dm_uniform')
    wf = next(x for x in future if x['method'] == 'dm_density')
    tv_u = next(x for x in ui['world_grids'] if x['cell_size_m'] == 1)['normalized_mass_total_variation']
    tv_w = next(x for x in wi['world_grids'] if x['cell_size_m'] == 1)['normalized_mass_total_variation']
    doc = f'''# DM-Count密度布人与三层评价

已实际生成20组密度条件初态，原生注入样本0并完成30秒、150个未来时刻的自由续跑。当前输出与旧百度、旧DM-Count均匀布人分开保存。

本案例中，密度权重确实进入并改善了世界初态：1米世界网格TV相对均匀布人下降{(1-tv_w/tv_u)*100:.1f}%。30秒区域人数MAE变化{(wf['region_population_mae']/uf['region_population_mae']-1)*100:+.2f}%，密度MAE变化{(wf['region_density_mae_ppm2']/uf['region_density_mae_ppm2']-1)*100:+.2f}%（正数为误差增大），不能据此声称未来预测全面改善。当前评价不按结果调整采样参数。

这是开发案例对比，已经看过本案例的开发诊断。5%正则项先按落位可行性确定，原生高度适配则在诊断后依据SDK审计修正；不将完整流程宣称为独立预登记或盲测。

## 初始化实现与受控比较

按8×8图像单元的人数质量及其与ROI的分数相交面积抽样，再在单元中抽取连续像素。使用固定相机内外参，将像素射线与上移1.515米的可行走三角面求交，得到足点。这样直接推送图像人数质量，不把图像质量误当作人/平方米，也不对透视重复补偿。多合法面采用显式均匀候选面先验，保留楼层歧义。

反投影使用已有SDK落位审计提供的原生平地高度，主平台为3.092500米、高平台为3.888000米；SDK请求仍保留输入网格上的高度。这样修正主平台约3.15厘米的视觉网格/原生地板差异，避免将头部投影越界当作布人误差。实际SDK头部投影与源采样像素的最大回环误差为{r['native_density_verification']['native_head_ray_round_trip_max_error_px']:.5f}像素；原生初态590人均保留其区域所有权，最小身体间距{r['native_density_verification']['native_minimum_body_distance_m']:.4f}米。该校准不读取参考行人轨迹。

维持原区域人数、14名观测个体、每个匿名代理的水平速度及目标。垂直速度随新计算面切向重算。墙体净距、楼梯端部排除和0.45米身体间距沿用旧约束。纯密度尖峰无法完成所有人的合法落位，因此在看评价真值之前固定加入5%的合法面积提议正则项，95%提议来自DM-Count；没有运行中偷偷改成均匀布人的回退。

样本0共576名匿名代理：{s['density_component_accepted']}名由密度提议接受，{s['area_regularization_accepted']}名由面积正则项接受。提议比例不等于最终接受比例，因为二者几何/间距拒绝率不同。另有10人的计数仍未定位；花坛误报没有按真值扣除或修正区域总数。

旧DM-Count初态及续跑保持不变。本次与其配对比较只改匿名位置、所在面和由坡面决定的垂直速度；原生随机种子、代理顺序、速度profile、线程和目标保持一致。百度是历史方案参照，因人数不同，不属于该配对消融。

## 第一层：原始图像密度图

参考标签来自合成真值足点加固定头高、相机投影及静态遮挡筛选，**没有人体互相遮挡标注**。因此这是图像质量与合成头部投影代理的开发诊断，不是独立神经网络可见人头准确率验收。参考轨迹仅在评价器读取，不反馈初始化。

| 时间 秒 | 参考投影头数 | 原始DM-Count | 128像素网格人数MAE | 归一化质量TV |
| --- | ---: | ---: | ---: | ---: |
{image_rows}

另存64、256像素尺度，避免只看一种网格。百度仅保留ROI计数，没有可直接对比的原生精细密度图，不人为伪造百度像素级密度。归一化TV取值0到1，越低表示相对分布越接近；它独立归一化总人数，仅用于评价。

图像层覆盖完整3840×2160画面；后两层沿用32个ROI，排除外缘1像素。这使末帧图像投影代理为575人、共同ROI参考范围为574人，两者统计范围不同。

## 第二层：原生世界坐标初态

在相同静态头部可见范围，用固定世界网格并分计算面统计，避免上下层混为同一密度。下表使用SDK实际受控初态，不将输入视觉网格高度当作原生注入结果。

| 方案 | 范围内人数 | 32区人数MAE | 1米世界网格TV | 2米世界网格TV |
| --- | ---: | ---: | ---: | ---: |
{initial_rows}

JSON另列逐面人数、同面最近邻分布距离、初态平均速度及人数误差。最近邻不是逐人身份配对，缺失计算面人口单列，不用零距离掩盖。

## 第三层：实际30秒自由续跑

| 方案 | 全窗口32区人数MAE | 密度MAE 人/平方米 | 平均2米世界网格TV | 第30秒范围人数 |
| --- | ---: | ---: | ---: | ---: |
{future_rows}

JSON同时给出5、10、30秒窗口及端点、人口驻留人时、0.5/1/1.5/2人每平方米诊断水平的暴露误差与区域时间命中。诊断水平不是安全警戒线；无超限正例时召回率为null，不判预警合格。

三层指标分别回答“图像质量是否合理”“空间信息是否进入仿真初态”“这种初态是否改善未来”。32区人数约束保持时，细分布改善不一定改变初态32区MAE；应同时看世界细网格。未来续跑仍含边界和行为误差，参考世界与估计世界期望速度先验不同。当前只有一个合成案例、一条实际加权续跑，20组初态不是20条预测；不宣称概率校准或业务预警验收。

## 复现与文件

默认：`./scripts/run_platform_hybrid.ps1`。只复核：`./scripts/run_platform_hybrid.ps1 -SkipSimulation`。旧均匀DM-Count：`./scripts/run_platform_hybrid.ps1 -PositionSource uniform -SkipSimulation`。百度：`./scripts/run_platform_hybrid.ps1 -CountSource baidu-roi -SkipSimulation`。

- [图像层](../../artifacts/platform_dmcount_density/evaluation/layer1_image.png)
- [世界初态层](../../artifacts/platform_dmcount_density/evaluation/layer2_world.png)
- [未来续跑层](../../artifacts/platform_dmcount_density/evaluation/layer3_forecast.png)
- [完整指标与输入哈希](../../artifacts/platform_dmcount_density/evaluation/three_layers.json)
- [原生回放](../../artifacts/platform_dmcount_density/platform_initialized_replay.mm)：PlatformEstimated，本地0.4秒对应全局89.8秒。
- [密度布人协议](../../config/dmcount_density_placement.json)

图像模型输出评价实际使用`{r['evaluation_python']}`，没有新增网络推理或百度调用。几何采样使用既有后处理环境，原生运行使用MassMotion 11.0控制台。人数、唯一所有权、20组身体间距、因果截断、原生位置/速度/面、SQLite和回放链接检查通过，旧指标回归通过。原始场景及旧对照文件未改写。
'''
    doc_path = ROOT/'doc/record/2026-11-11_DM-Count密度布人与三层评价.md'
    doc_path.parent.mkdir(parents=True, exist_ok=True)
    doc_path.write_text(doc, encoding='utf8')


if __name__ == '__main__':
    main()
