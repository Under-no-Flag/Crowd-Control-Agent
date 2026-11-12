"""Prepare an isolated Docker context from verified local DM-Count artifacts."""
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]


def main():
    output = ROOT / 'artifacts/aliyun_fc/dm-count-qnrf/context'
    model = output / 'model'
    model.mkdir(parents=True, exist_ok=True)
    source = ROOT / 'services/dm_count'
    for name in ['Dockerfile', 'requirements.txt', 'inference.py', 'server.py']:
        shutil.copy2(source / name, output / name)
    base = ROOT / 'artifacts/crowd_counting'
    inputs = {
        'models.py': (base / 'vendor/DM-Count/models.py',
                      'b7aeb849311dc434d9b13bc178cf15ddb78c082067721b70f267c006b5c7475e'),
        'dm_count_qnrf.pth': (base / 'weights/dm_count_qnrf.pth',
                              '16ef954a2cef40c66ee664f69273559553b735d5e2c9f90e2444f3c25dd45e05'),
    }
    for name, (path, expected) in inputs.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise RuntimeError('Checksum mismatch: ' + str(path))
        shutil.copy2(path, model / name)
    shutil.copy2(base / 'vendor/DM-Count/LICENSE', model / 'LICENSE')
    provenance = json.loads((base / 'model_provenance.json').read_text())
    manifest = {'model': provenance['DM-Count'],
                'weight': provenance['dm_count_qnrf.pth'], 'files': {}}
    for path in output.rglob('*'):
        if path.is_file() and path.name != 'manifest.json':
            manifest['files'][path.relative_to(output).as_posix()] = {
                'bytes': path.stat().st_size,
                'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
    (model / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print(str(output))
    print('Verified source and QNRF weights; Docker context contains only service artifacts.')


if __name__ == '__main__':
    main()
