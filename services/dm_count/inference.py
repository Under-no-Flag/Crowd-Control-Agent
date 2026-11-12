"""DM-Count QNRF inference using the project's verified preprocessing and tiling."""
import hashlib
import importlib.util
import math
from pathlib import Path
import time

import numpy as np
from PIL import Image
import torch

WEIGHT_SHA256 = '16ef954a2cef40c66ee664f69273559553b735d5e2c9f90e2444f3c25dd45e05'
SOURCE_SHA256 = 'b7aeb849311dc434d9b13bc178cf15ddb78c082067721b70f267c006b5c7475e'


class Counter:
    def __init__(self, model_dir):
        model_dir = Path(model_dir)
        weight = model_dir / 'dm_count_qnrf.pth'
        source = model_dir / 'models.py'
        for path, expected in [(weight, WEIGHT_SHA256), (source, SOURCE_SHA256)]:
            if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                raise RuntimeError('Model artifact checksum mismatch: ' + path.name)
        if not torch.cuda.is_available():
            raise RuntimeError('CUDA is required; CPU fallback is disabled')
        torch.set_num_threads(4)
        torch.manual_seed(20261111)
        torch.backends.cudnn.benchmark = False
        torch.backends.cudnn.deterministic = True
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
        spec = importlib.util.spec_from_file_location('official_dm_count', str(source))
        official = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(official)
        self.model = official.VGG(official.make_layers(official.cfg['E']))
        state = torch.load(str(weight), map_location='cpu', weights_only=True)
        self.model.load_state_dict(state, strict=True)
        self.model.eval().cuda()
        self.mean = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
        self.std = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)
        with torch.inference_mode():
            self.model(torch.zeros(1, 3, 256, 256, device='cuda'))
        torch.cuda.synchronize()

    @torch.inference_mode()
    def predict(self, image):
        image = image.convert('RGB')
        width, height = image.size
        padded_width = math.ceil(width / 16) * 16
        padded_height = math.ceil(height / 16) * 16
        canvas = np.zeros((padded_height, padded_width, 3), dtype=np.uint8)
        canvas[:height, :width] = np.asarray(image)
        tensor = torch.from_numpy(canvas).permute(2, 0, 1).unsqueeze(0).float() / 255.0
        tensor = (tensor - self.mean) / self.std
        density = np.zeros((padded_height // 8, padded_width // 8), dtype=np.float32)
        core, halo = 768, 64
        torch.cuda.reset_peak_memory_stats()
        torch.cuda.synchronize()
        start = time.perf_counter()
        tiles = 0
        for y in range(0, padded_height, core):
            for x in range(0, padded_width, core):
                x1, y1 = min(x + core, padded_width), min(y + core, padded_height)
                a, b = max(0, x - halo), max(0, y - halo)
                c, d = min(padded_width, x1 + halo), min(padded_height, y1 + halo)
                tile = tensor[:, :, b:d, a:c].cuda()
                prediction = self.model(tile)[0]
                patch = prediction[0, 0, (y-b)//8:(y1-b)//8, (x-a)//8:(x1-a)//8]
                density[y//8:y1//8, x//8:x1//8] = patch.cpu().numpy()
                del tile, prediction, patch
                tiles += 1
        torch.cuda.synchronize()
        elapsed = time.perf_counter() - start
        density = density[:math.ceil(height / 8), :math.ceil(width / 8)].copy()
        if height % 8:
            density[-1, :] *= (height % 8) / 8
        if width % 8:
            density[:, -1] *= (width % 8) / 8
        if not np.isfinite(density).all() or density.min() < -1e-6:
            raise RuntimeError('Invalid model output')
        count = float(density.sum(dtype=np.float64))
        gx = np.array_split(np.arange(density.shape[1]), 3)
        gy = np.array_split(np.arange(density.shape[0]), 2)
        partitions = [[float(density[np.ix_(ys, xs)].sum(dtype=np.float64))
                       for xs in gx] for ys in gy]
        metadata = {
            'model': 'DM-Count QNRF', 'weight_sha256': WEIGHT_SHA256,
            'image_size': [width, height], 'density_shape': list(density.shape),
            'count': count, 'image_partition_counts_2x3': partitions,
            'stride': 8, 'units': 'persons per image-space output cell',
            'tile_core': core, 'halo': halo, 'precision': 'float32',
            'infer_and_copy_s': elapsed, 'tiles': tiles,
            'peak_cuda_allocated_mib': torch.cuda.max_memory_allocated() / 1024**2,
        }
        return metadata, density

    def health(self):
        return {'ready': True, 'model': 'DM-Count QNRF', 'weight_sha256': WEIGHT_SHA256,
                'gpu': torch.cuda.get_device_name(0), 'torch': torch.__version__,
                'cuda': torch.version.cuda}
