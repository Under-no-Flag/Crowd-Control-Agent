"""Summarize saved inference outputs; reference trajectories are evaluation-only."""
import csv
import hashlib
import json
from pathlib import Path
import sys

if 'alphapose' not in sys.prefix.lower():
    raise RuntimeError('Use the alphapose environment')
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import PowerNorm

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'artifacts/crowd_counting'
MODES = ['native_tiled', 'half_fullframe', 'half_tiled', 'empty_control']
MODELS = ['dm-count', 'mpcount']

def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()

reports = {}
summary = dict(success=True, environment='D:/Anaconda/envs/Alphapose', models={},
               official_sources=json.loads((BASE / 'model_provenance.json').read_text()),
               independent_accuracy_established=False, training_performed=False,
               limits=['Two synthetic clips, one camera; no independent labelled real-camera validation',
                       'Geometric frustum count includes potentially occluded people; not a detection/counting accuracy label',
                       'Native 4K uses context tiles; 1920 full-frame is a separate inference condition',
                       'No background subtraction, masking or count calibration applied',
                       'No cloud deployment or cloud cost benchmark performed'])
all_rows = []
for mode in MODES:
    for model in MODELS:
        path = BASE / mode / model / 'report.json'
        report = json.loads(path.read_text(encoding='utf-8'))
        assert report['status'] == 'complete', str(path)
        assert 'alphapose' in report['environment']['prefix'].lower()
        assert report['protocol']['strict_weight_load']
        assert not report['protocol']['missing_keys'] and not report['protocol']['unexpected_keys']
        reports[mode, model] = report
        entry = dict(report=str(path.relative_to(ROOT)), report_sha256=sha(path),
                     samples=report['rows_completed'], by_scene={},
                     inference_s_median=float(np.median([r['infer_and_copy_s'] for r in report['rows']])),
                     peak_cuda_allocated_mib=max(r['peak_cuda_allocated_mib'] for r in report['rows']))
        for scene in sorted(set(r['scene'] for r in report['rows'])):
            rows = [r for r in report['rows'] if r['scene'] == scene]
            counts = [r['predicted_count'] for r in rows]
            entry['by_scene'][scene] = dict(mean=float(np.mean(counts)), minimum=min(counts), maximum=max(counts),
                                           last_frame_count=rows[-1]['predicted_count'])
        summary['models'].setdefault(model, {})[mode] = entry
        for row in report['rows']:
            density = ROOT / row['density_file']
            assert sha(density) == row['density_sha256']
            with np.load(str(density)) as data:
                assert np.isfinite(data['count_mass']).all()
                assert abs(float(data['count_mass'].sum(dtype=np.float64)) - row['predicted_count']) < 1e-5
            all_rows.append(dict(mode=mode, model=model, scene=row['scene'], frame=row['frame_index'],
                                 predicted_count=row['predicted_count'], inference_s=row['infer_and_copy_s'],
                                 peak_cuda_allocated_mib=row['peak_cuda_allocated_mib']))

# Only the evaluator accesses reference coordinates, never the inference program.
cam = next(c for c in json.loads((ROOT / 'config/camera_calibration_4k.json').read_text())['cameras']
           if c['camera_id'] == '02_platform34')
R, t, K = [np.array(cam[k]) for k in ['world_mm_to_opencv_R', 'world_mm_to_opencv_t_m', 'K_pixels']]
frame_times = {round(70 + i * .2, 6) for i in [0, 24, 49, 74, 99]}
summary['geometric_reference_context'] = {}
for scene, path in [('low', ROOT / 'artifacts/bund_reference/trajectories.csv'),
                    ('dense', ROOT / 'artifacts/platform_1000/trajectories.csv')]:
    counts = {tt: dict(scene_population=0, geometric_head_frustum=0) for tt in frame_times}
    with path.open(newline='') as f:
        for row in csv.DictReader(f):
            tt = round(float(row['time_s']), 6)
            if tt not in frame_times:
                continue
            counts[tt]['scene_population'] += 1
            point = np.array([float(row[k]) for k in ['x_m', 'y_m', 'z_m']]) + [0, 1.515, 0]
            q = K @ (R @ point + t)
            if q[2] > 0 and 0 <= q[0] / q[2] < 3840 and 0 <= q[1] / q[2] < 2160:
                counts[tt]['geometric_head_frustum'] += 1
    summary['geometric_reference_context'][scene] = counts

summary['empty_control'] = dict(actual_population=0,
    dm_count_false_count=reports['empty_control', 'dm-count']['rows'][0]['predicted_count'],
    mpcount_false_count=reports['empty_control', 'mpcount']['rows'][0]['predicted_count'],
    provenance=json.loads((BASE / 'controls/provenance.json').read_text()))
with (BASE / 'results.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(all_rows[0]))
    writer.writeheader()
    writer.writerows(all_rows)

# Comparison uses one fixed color scale and smooths only the displayed field.
samples = [('low', 99, 'native_tiled'), ('dense', 99, 'native_tiled'), ('empty', 0, 'empty_control')]
fig, axes = plt.subplots(3, 3, figsize=(18, 12.5))
display_maps = {}
for scene, idx, mode in samples:
    for model in MODELS:
        row = next(r for r in reports[mode, model]['rows'] if r['scene'] == scene and r['frame_index'] == idx)
        with np.load(str(ROOT / row['density_file'])) as data:
            display_maps[scene, model] = gaussian_filter(data['count_mass'], 1, mode='reflect')
vmax = max(float(v.max()) for v in display_maps.values())
norm = PowerNorm(.4, vmin=0, vmax=vmax)
for i, (scene, idx, mode) in enumerate(samples):
    row0 = next(r for r in reports[mode, MODELS[0]]['rows'] if r['scene'] == scene and r['frame_index'] == idx)
    image = Image.open(ROOT / row0['image']).convert('RGB')
    axes[i, 0].imshow(image)
    axes[i, 0].set_title('{} / {}'.format(scene, 'known empty' if scene == 'empty' else 't=89.8s'), pad=10)
    for j, model in enumerate(MODELS, 1):
        row = next(r for r in reports[mode, model]['rows'] if r['scene'] == scene and r['frame_index'] == idx)
        axes[i, j].imshow(image)
        field = display_maps[scene, model]
        axes[i, j].imshow(field, cmap='inferno', norm=norm, extent=(0, image.width, image.height, 0),
                          alpha=np.where(field > 0.001, .82, 0))
        axes[i, j].set_title('{}: {:.2f} persons'.format(model, row['predicted_count']), pad=10)
for ax in axes.flat:
    ax.axis('off')
fig.suptitle('Official pretrained weights / native 4K context tiles / no fine-tuning\n'
             'Display smoothing only; counts use raw density mass. No independent accuracy claim.', fontsize=12)
fig.subplots_adjust(left=.015, right=.985, bottom=.015, top=.90, hspace=.22, wspace=.035)
fig.savefig(str(BASE / 'comparison.png'), dpi=140)
plt.close(fig)
summary['comparison_image'] = 'artifacts/crowd_counting/comparison.png'
summary['total_primary_inferences'] = len(all_rows)
(BASE / 'summary.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding='utf-8')
print(json.dumps(summary, indent=2, ensure_ascii=False), flush=True)
