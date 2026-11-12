"""Validate HTTP inference against existing local density artifacts in Alphapose."""
import io
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def main():
    if 'alphapose' not in sys.prefix.lower():
        raise RuntimeError('AGENTS.md requires Alphapose for neural-network tests')
    import numpy as np
    output = ROOT / 'artifacts/aliyun_fc/dm-count-qnrf'
    context = output / 'context'
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    env = os.environ.copy()
    env.update(HOST='127.0.0.1', PORT=str(port), DM_COUNT_MODEL_DIR=str(context / 'model'))
    base_url = 'http://127.0.0.1:' + str(port)
    report = {'status': 'running', 'python': sys.executable, 'rows': []}
    with (output / 'service_local.log').open('w', encoding='utf-8') as log:
        process = subprocess.Popen([sys.executable, '-u', '-s', str(context / 'server.py')],
                                   cwd=str(context), env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 60
            while True:
                if process.poll() is not None:
                    raise RuntimeError('Service exited; inspect service_local.log')
                try:
                    with urllib.request.urlopen(base_url + '/healthz', timeout=2) as response:
                        report['health'] = json.load(response)
                    break
                except (OSError, urllib.error.URLError):
                    if time.monotonic() >= deadline:
                        raise RuntimeError('Service startup timed out')
                    time.sleep(0.2)
            prior_dir = ROOT / 'artifacts/crowd_counting/native_tiled/dm-count'
            prior = json.loads((prior_dir / 'report.json').read_text())
            prior['rows'].extend(json.loads((ROOT / 'artifacts/crowd_counting/empty_control/dm-count/report.json').read_text())['rows'])
            for scene, index, endpoint in [('low', 99, '/predict'),
                                            ('dense', 99, '/predict/density'),
                                            ('empty', 0, '/predict')]:
                row = next(v for v in prior['rows'] if v['scene'] == scene and v['frame_index'] == index)
                image = ROOT / row['image']
                request = urllib.request.Request(base_url + endpoint, data=image.read_bytes(),
                                                 headers={'Content-Type': 'image/png'})
                with urllib.request.urlopen(request, timeout=30) as response:
                    body = response.read()
                    assert response.status == 200
                if endpoint.endswith('/density'):
                    with np.load(io.BytesIO(body), allow_pickle=False) as bundle:
                        metadata = json.loads(str(bundle['metadata']))
                        density = bundle['count_mass']
                        expected = np.load(str(ROOT / row['density_file']))['count_mass']
                        max_error = float(np.max(np.abs(density - expected)))
                        assert np.isclose(density.sum(dtype=np.float64), metadata['count'], atol=1e-5)
                        assert max_error < 1e-5, (scene, max_error)
                else:
                    metadata = json.loads(body)
                    max_error = None
                error = abs(metadata['count'] - row['predicted_count'])
                assert error < 1e-4, (scene, error)
                assert abs(sum(map(sum, metadata['image_partition_counts_2x3'])) - metadata['count']) < 1e-5
                report['rows'].append({'scene': scene, 'frame_index': index,
                                       'count': metadata['count'], 'count_error': error,
                                       'max_density_error': max_error})
            try:
                urllib.request.urlopen(urllib.request.Request(base_url + '/predict', data=b'invalid'), timeout=5)
            except urllib.error.HTTPError as error:
                assert error.code == 400
                report['invalid_image_http_status'] = error.code
            else:
                raise AssertionError('Invalid image was accepted')
            report['status'] = 'complete'
        finally:
            if report['status'] != 'complete':
                report['status'] = 'failed'
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
            (output / 'service_verification.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
