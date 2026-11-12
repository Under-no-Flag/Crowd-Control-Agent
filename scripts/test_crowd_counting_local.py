"""Official pretrained crowd-counting inference, with no training or truth input."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'artifacts/crowd_counting'

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()

def source_module(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--model', choices=['dm-count', 'mpcount'], required=True)
    p.add_argument('--scenes', nargs='+', default=['low', 'dense'])
    p.add_argument('--frames', nargs='+', type=int, default=[0, 24, 49, 74, 99])
    p.add_argument('--tile-core', type=int, default=768)
    p.add_argument('--halo', type=int, default=64)
    p.add_argument('--max-side', type=int, default=0)
    p.add_argument('--output', default='artifacts/crowd_counting/native_tiled')
    args = p.parse_args()
    if 'alphapose' not in sys.prefix.lower():
        raise RuntimeError('AGENTS.md requires the alphapose environment for neural-network tests')

    import numpy as np
    from PIL import Image
    import torch
    import torch.nn.functional as F
    import torchvision
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    if not torch.cuda.is_available():
        raise RuntimeError('CUDA unavailable; refuse to silently replace GPU benchmark with CPU')
    if args.tile_core % 16 or args.halo % 16:
        raise ValueError('Tile dimensions must align to the official model stride')
    torch.set_num_threads(4)
    torch.manual_seed(20261111)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    out = ROOT / args.output / args.model
    out.mkdir(parents=True, exist_ok=True)
    start_load = time.perf_counter()
    if args.model == 'dm-count':
        source = BASE / 'vendor/DM-Count/models.py'
        module = source_module('official_dm_count_models', source)
        model = module.VGG(module.make_layers(module.cfg['E']))
        weight = BASE / 'weights/dm_count_qnrf.pth'
        mean, sd = [0.485, 0.456, 0.406], [0.229, 0.224, 0.225]
        normalizer = 'official validation dataset ImageNet normalization (not the Gradio demo)'
        scale = 1.0
    else:
        source = BASE / 'vendor/MPCount/models/models.py'
        module = source_module('official_mpcount_models', source)
        model = module.DGModel_final(pretrained=False, deterministic=True)
        weight = BASE / 'weights/mpcount_sta_deterministic.pth'
        mean, sd = [0.5] * 3, [0.5] * 3
        normalizer = 'official inference.py normalization'
        scale = 1000.0
    state = torch.load(str(weight), map_location='cpu', weights_only=True)
    load = model.load_state_dict(state, strict=True)
    model = model.eval().cuda()
    torch.cuda.synchronize()
    model_load_s = time.perf_counter() - start_load
    report = dict(status='running', model=args.model, weight=str(weight.relative_to(ROOT)),
                  weight_sha256=sha(weight), source_sha256=sha(source),
                  official_provenance=json.loads((BASE / 'model_provenance.json').read_text()),
                  environment=dict(python=sys.executable, prefix=sys.prefix, version=sys.version,
                                   torch=torch.__version__, torchvision=torchvision.__version__,
                                   cuda=torch.version.cuda, gpu=torch.cuda.get_device_name(0)),
                  protocol=dict(tile_core=args.tile_core, halo=args.halo, max_side=args.max_side,
                                seed=20261111, precision='float32', training=False,
                                normalization=normalizer, output_stride=8,
                                output_units='persons per 8x8 image-space cell; not persons/m2',
                                density_scaling_divisor=scale,
                                inference_adapter=('context-overlap tiles; disjoint core ownership' if args.tile_core else 'full-frame inference'),
                                strict_weight_load=True, missing_keys=list(load.missing_keys),
                                unexpected_keys=list(load.unexpected_keys)),
                  model_load_s=model_load_s, rows=[], limitations=[
                      'Project images are synthetic, not an independently labelled real-camera benchmark',
                      'No visibility-aware head annotations: model counts are not accuracy or recall',
                      'Population outside the image is not an image count target',
                      'Custom context tiling can change predictions relative to full-frame inference',
                      'CUDA timings on this local GPU do not establish cloud cost or latency'])
    report_path = out / 'report.json'
    def persist():
        report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    persist()
    print('Loaded {} with strict weights; GPU {}'.format(args.model, report['environment']['gpu']), flush=True)
    mean = torch.tensor(mean).view(1, 3, 1, 1)
    sd = torch.tensor(sd).view(1, 3, 1, 1)
    with torch.inference_mode():
        warm_start = time.perf_counter()
        model(torch.zeros(1, 3, 256, 256, device='cuda'))
        torch.cuda.synchronize()
        report['warmup_s'] = time.perf_counter() - warm_start
        scenes = {
            'low': ROOT / 'artifacts/bund_reference/blender_closeup_4k/layered/02_platform34',
            'dense': ROOT / 'artifacts/platform_1000/blender/layered/02_platform34',
            'empty': BASE / 'controls',
        }
        for scene in args.scenes:
            for index in args.frames:
                image_path = scenes[scene] / ('{:05d}.png'.format(index))
                original = Image.open(image_path).convert('RGB')
                original_size = original.size
                image = original
                if args.max_side and max(image.size) > args.max_side:
                    ratio = args.max_side / max(image.size)
                    image = image.resize((round(image.width * ratio), round(image.height * ratio)), getattr(Image, 'Resampling', Image).BICUBIC)
                w, h = image.size
                pw, ph = math.ceil(w / 16) * 16, math.ceil(h / 16) * 16
                canvas = np.zeros((ph, pw, 3), dtype=np.uint8)
                canvas[:h, :w] = np.asarray(image)
                image_tensor = torch.from_numpy(canvas).permute(2, 0, 1).unsqueeze(0).float() / 255.0
                image_tensor = (image_tensor - mean) / sd
                result = np.zeros((ph // 8, pw // 8), dtype=np.float32)
                cover = np.zeros_like(result, dtype=np.uint8)
                core = args.tile_core or max(pw, ph)
                torch.cuda.reset_peak_memory_stats()
                torch.cuda.synchronize()
                t0 = time.perf_counter()
                tiles = 0
                for y in range(0, ph, core):
                    for x in range(0, pw, core):
                        x1, y1 = min(x + core, pw), min(y + core, ph)
                        a, b = max(0, x - args.halo), max(0, y - args.halo)
                        c, d = min(pw, x1 + args.halo), min(ph, y1 + args.halo)
                        tile = image_tensor[:, :, b:d, a:c].cuda()
                        pred = model(tile)[0]
                        if args.model == 'mpcount':
                            pred = F.avg_pool2d(pred / scale, 8, 8) * 64
                        patch = pred[0, 0, (y-b)//8:(y1-b)//8, (x-a)//8:(x1-a)//8]
                        patch = patch.cpu().numpy()
                        result[y//8:y1//8, x//8:x1//8] = patch
                        cover[y//8:y1//8, x//8:x1//8] += 1
                        tiles += 1
                        del tile, pred, patch
                torch.cuda.synchronize()
                elapsed = time.perf_counter() - t0
                assert np.all(cover == 1), 'Population image mass copied or omitted at tile boundary'
                assert np.isfinite(result).all(), 'Non-finite density map'
                assert result.min() >= -1e-6, 'Unexpected negative density'
                assert result.shape == (ph // 8, pw // 8)
                # Remove artificial right/bottom padding from the reported image mass.
                result = result[:math.ceil(h / 8), :math.ceil(w / 8)].copy()
                if h % 8:
                    result[-1, :] *= (h % 8) / 8
                if w % 8:
                    result[:, -1] *= (w % 8) / 8
                count = float(result.sum(dtype=np.float64))
                stem = '{}_{:05d}'.format(scene, index)
                map_path = out / (stem + '.npz')
                np.savez_compressed(str(map_path), count_mass=result, stride=8,
                                    original_size=original_size, inference_size=(w, h),
                                    padded_size=(pw, ph), count=count)
                check = np.load(str(map_path))
                assert abs(float(check['count_mass'].sum(dtype=np.float64)) - count) < 1e-5
                gx = np.array_split(np.arange(result.shape[1]), 3)
                gy = np.array_split(np.arange(result.shape[0]), 2)
                partitions = [[float(result[np.ix_(ys, xs)].sum(dtype=np.float64)) for xs in gx] for ys in gy]
                assert abs(sum(sum(row) for row in partitions) - count) < 1e-5
                row = dict(scene=scene, frame_index=index, simulation_time_s=70 + index * 0.2 if scene != 'empty' else None,
                           image=str(image_path.relative_to(ROOT)), image_sha256=sha(image_path),
                           original_size=original_size, inference_size=[w, h], padded_size=[pw, ph],
                           predicted_count=count, image_partition_counts_2x3=partitions,
                           infer_and_copy_s=elapsed, tiles=tiles,
                           peak_cuda_allocated_mib=torch.cuda.max_memory_allocated() / 1024**2,
                           density_file=str(map_path.relative_to(ROOT)), density_sha256=sha(map_path))
                report['rows'].append(row)
                persist()
                print('{} {} frame={} count={:.3f} time={:.3f}s peak={:.0f}MiB'.format(
                    args.model, scene, index, count, elapsed, row['peak_cuda_allocated_mib']), flush=True)
                if index in [args.frames[0], args.frames[-1]]:
                    fig, ax = plt.subplots(1, 2, figsize=(16, 5))
                    ax[0].imshow(original)
                    ax[0].set_title('{} / {} / {}'.format(args.model, scene, 'static background' if scene == 'empty' else 't={:.1f}s'.format(row['simulation_time_s'])))
                    im = ax[1].imshow(result, cmap='inferno', vmin=0)
                    ax[1].set_title('Image density mass; sum={:.2f}'.format(count))
                    fig.colorbar(im, ax=ax[1], label='persons per output cell')
                    for a in ax:
                        a.axis('off')
                    fig.tight_layout()
                    fig.savefig(str(out / (stem + '.png')), dpi=130)
                    plt.close(fig)
        report['status'] = 'complete'
        report['rows_completed'] = len(report['rows'])
        persist()
    print('Completed: ' + str(report_path), flush=True)

if __name__ == '__main__':
    try:
        main()
    except Exception:
        traceback.print_exc()
        sys.exit(1)
