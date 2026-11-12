"""At most five authorized test requests; no camera polling or background workload."""
import io
import json
from pathlib import Path
import sys
import time
import urllib.error

from deploy_dm_count_fc import ARTIFACTS, ROOT, call
from sign_dm_count_fc import refresh_cli_session
from request_dm_count_fc import request as transport_request


def main():
    if 'alphapose' not in sys.prefix.lower():
        raise RuntimeError('Use Alphapose for model verification')
    import numpy as np
    config = json.loads((ROOT / 'config/dm_count_fc.json').read_text())
    deployment = json.loads((ARTIFACTS / 'deployment.json').read_text())
    url = deployment['url']
    if not url or not url.startswith('https://'):
        raise RuntimeError('An HTTPS trigger URL is required')
    refresh_cli_session(config)
    start = time.monotonic()
    calls = 0
    report = {'status': 'running', 'region': config['region'], 'url': url, 'rows': []}

    def request(path, data=None, authorize=True):
        nonlocal calls
        remaining = config['max_test_seconds'] - (time.monotonic() - start)
        if remaining <= 0:
            raise RuntimeError('Test time limit reached')
        if authorize:
            if calls >= config['max_test_requests']:
                raise RuntimeError('Test request limit reached')
            calls += 1
        return transport_request(config, url.rstrip('/') + path, data, authorize, min(90, remaining))

    try:
        try:
            request('/healthz', authorize=False)
        except urllib.error.HTTPError as error:
            report['unauthenticated_http_status'] = error.code
            assert error.code in (400, 401, 403), error.code
        else:
            raise RuntimeError('Unauthenticated request unexpectedly succeeded')
        _, body, _ = request('/healthz')
        report['health'] = json.loads(body)
        assert report['health']['ready'] is True
        assert report['health']['weight_sha256'] == '16ef954a2cef40c66ee664f69273559553b735d5e2c9f90e2444f3c25dd45e05'
        prior_dir = ROOT / 'artifacts/crowd_counting/native_tiled/dm-count'
        prior = json.loads((prior_dir / 'report.json').read_text())['rows']
        prior += json.loads((ROOT / 'artifacts/crowd_counting/empty_control/dm-count/report.json').read_text())['rows']
        for scene, index, path in [('low', 99, '/predict'), ('dense', 99, '/predict/density'),
                                   ('empty', 0, '/predict')]:
            row = next(v for v in prior if v['scene'] == scene and v['frame_index'] == index)
            _, body, headers = request(path, (ROOT / row['image']).read_bytes())
            max_error = None
            if path.endswith('/density'):
                (ARTIFACTS / 'cloud_dense.npz').write_bytes(body)
                with np.load(io.BytesIO(body), allow_pickle=False) as bundle:
                    metadata = json.loads(str(bundle['metadata']))
                    density = bundle['count_mass']
                    expected = np.load(str(ROOT / row['density_file']))['count_mass']
                    max_error = float(np.max(np.abs(density - expected)))
                    np.testing.assert_allclose(density, expected, rtol=1e-4, atol=1e-5)
                    assert abs(density.sum(dtype=np.float64) - metadata['count']) < 1e-5
            else:
                metadata = json.loads(body)
            error = abs(metadata['count'] - row['predicted_count'])
            assert error <= max(1e-4, abs(row['predicted_count']) * 1e-4)
            report['rows'].append({'scene': scene, 'frame_index': index, 'count': metadata['count'],
                                   'local_reference_count': row['predicted_count'], 'count_abs_error': error,
                                   'max_density_abs_error': max_error, 'infer_and_copy_s': metadata['infer_and_copy_s']})
            print(json.dumps(report['rows'][-1]), flush=True)
        if calls < config['max_test_requests']:
            try:
                request('/predict', b'invalid image')
            except urllib.error.HTTPError as error:
                assert error.code == 400
                report['invalid_image_http_status'] = error.code
            else:
                raise AssertionError('Invalid image was accepted')
        report['status'] = 'complete'
    except Exception as error:
        report['status'] = 'failed'
        report['error'] = str(error)
        if isinstance(error, urllib.error.HTTPError):
            try:
                body = json.loads(error.read())
                report['provider_error'] = {k: v for k, v in body.items()
                                            if k in ('Code', 'Message', 'ErrorCode', 'ErrorMessage', 'RequestId')}
            except Exception:
                pass
        # Prevent more invocations after an unsuccessful trial.
        try:
            call(config, 'put-concurrency-config', ['--function-name', config['function_name'],
                                                   '--reserved-concurrency', '0'])
            report['invocations_suspended'] = True
        except Exception as suspension_error:
            report['suspension_error'] = str(suspension_error)
        raise
    finally:
        report['authorized_test_requests'] = calls
        report['wall_seconds'] = time.monotonic() - start
        (ARTIFACTS / 'cloud_verification.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': report['status'], 'authorized_test_requests': calls,
                      'wall_seconds': report['wall_seconds']}, indent=2), flush=True)


if __name__ == '__main__':
    main()
