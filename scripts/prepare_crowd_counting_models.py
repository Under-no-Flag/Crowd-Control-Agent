"""Fetch official crowd-counting source snapshots and pretrained weights."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import ssl
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'artifacts/crowd_counting'
SOURCES = [('DM-Count', 'cvlab-stonybrook/DM-Count', 'master'),
           ('MPCount', 'Shimmer93/MPCount', 'main')]
WEIGHTS = [
    ('dm_count_qnrf.pth', '1nnIHPaV9RGqK8JHL645zmRvkNrahD9ru',
     'https://github.com/cvlab-stonybrook/DM-Count/blob/master/demo.py'),
    ('mpcount_sta_deterministic.pth', '1EBQzAcwZOhsrd00XDDnUTQ-wYH36y6oV',
     'https://github.com/Shimmer93/MPCount#new-deterministic-version'),
]

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Crowd-Control-Agent-local-test'})
    context = ssl.create_default_context()
    extra_ca = ROOT / 'artifacts/bund_reference/windows-ca.pem'
    if extra_ca.exists():
        context.load_verify_locations(cafile=str(extra_ca))
    return urllib.request.urlopen(req, timeout=60, context=context)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--weights-only', action='store_true')
    parser.add_argument('--sources-only', action='store_true')
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    provenance_path = OUT / 'model_provenance.json'
    provenance = json.loads(provenance_path.read_text()) if provenance_path.exists() else {}
    if not args.weights_only:
        for name, repo, branch in SOURCES:
            url = 'https://codeload.github.com/{}/zip/refs/heads/{}'.format(repo, branch)
            archive = OUT / (name + '.zip')
            with get(url) as source, archive.open('wb') as target:
                shutil.copyfileobj(source, target)
            target_root = OUT / 'vendor' / name
            target_root.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(archive) as z:
                commit = z.comment.decode('ascii').strip()
                for member in z.infolist():
                    relative = Path(*Path(member.filename).parts[1:])
                    if not relative.parts or member.is_dir():
                        continue
                    target = (target_root / relative).resolve()
                    if target_root.resolve() not in target.parents:
                        raise ValueError('Unsafe archive path')
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with z.open(member) as src, target.open('wb') as dst:
                        shutil.copyfileobj(src, dst)
            provenance[name] = dict(repository='https://github.com/' + repo, commit=commit,
                                    archive_sha256=sha(archive), source_method='official branch archive; commit from ZIP comment')
            provenance_path.write_text(json.dumps(provenance, indent=2), encoding='utf-8')
            print('Source ready: {} {}'.format(name, commit), flush=True)
    if not args.sources_only:
        weights = OUT / 'weights'
        weights.mkdir(exist_ok=True)
        for filename, file_id, reference in WEIGHTS:
            target = weights / filename
            if not target.exists():
                url = 'https://drive.usercontent.google.com/download?id={}&export=download&authuser=0&confirm=t'.format(file_id)
                temporary = target.with_suffix('.part')
                with get(url) as source, temporary.open('wb') as dst:
                    if 'text/html' in source.headers.get('Content-Type', ''):
                        raise RuntimeError('Google Drive returned HTML rather than weights: ' + filename)
                    total = 0
                    while True:
                        data = source.read(1024 * 1024)
                        if not data:
                            break
                        dst.write(data)
                        total += len(data)
                        if total % (16 * 1024 * 1024) == 0:
                            print('{}: {} MiB'.format(filename, total // (1024 * 1024)), flush=True)
                temporary.replace(target)
            if target.stat().st_size < 1024 * 1024:
                raise RuntimeError('Unexpected weight size: ' + filename)
            provenance[filename] = dict(file_id=file_id, official_reference=reference,
                                       bytes=target.stat().st_size, sha256=sha(target))
            provenance_path.write_text(json.dumps(provenance, indent=2), encoding='utf-8')
            print('Weight ready: {} {} bytes'.format(filename, target.stat().st_size), flush=True)

if __name__ == '__main__':
    main()
