"""Create the bounded DM-Count FC deployment using the local OAuth CLI profile.

The installed CLI manages OAuth credentials; the HTTP gateway uses IAM signing.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / 'artifacts/aliyun_fc/dm-count-qnrf'
CLI = Path(os.environ['LOCALAPPDATA']) / 'Programs/AliyunCLI/aliyun.exe'
USER_AGENT = 'AlibabaCloud-Agent-Skills/alibabacloud-cli-guidance'


def call(config, operation, arguments=None, timeout=90):
    command = [str(CLI), 'fc', operation] + (arguments or []) + [
        '--profile', config['profile'], '--region', config['region'],
        '--user-agent', USER_AGENT]
    result = subprocess.run(command, capture_output=True, encoding='utf-8',
                            errors='replace', timeout=timeout)
    if result.returncode:
        error = result.stderr + result.stdout
        raise RuntimeError(operation + ': ' + error[:2500])
    return json.loads(result.stdout) if result.stdout.strip() else {}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--image-digest', required=True)
    parser.add_argument('--resume', action='store_true', help='Resume this recorded deployment only')
    args = parser.parse_args()
    if not args.image_digest.startswith('sha256:') or len(args.image_digest) != 71:
        raise ValueError('A pushed image digest is required')
    config = json.loads((ROOT / 'config/dm_count_fc.json').read_text())
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    verification = ARTIFACTS / 'service_verification.json'
    if not verification.exists() or json.loads(verification.read_text())['status'] != 'complete':
        raise RuntimeError('Local Alphapose HTTP verification must pass first')
    function = config['function_name']
    image_tag = '{registry}/{repository}:{image_tag}'.format(**config)
    # Refuse to overwrite an unrelated existing deployment.
    existing = call(config, 'list-functions', ['--prefix', function, '--limit', '100'])
    already_created = any(v.get('functionName') == function for v in existing.get('functions', []))
    if already_created:
        prior_path = ARTIFACTS / 'deployment.json'
        if not args.resume or not prior_path.exists():
            raise RuntimeError('Function already exists; inspect the saved deployment before updating')
        prior = json.loads(prior_path.read_text())
        actual = call(config, 'get-function', ['--function-name', function])
        if (prior.get('image_digest') != args.image_digest
                or actual.get('customContainerConfig', {}).get('image') != image_tag
                or not actual.get('description', '').startswith('DM-Count QNRF, one-camera trial')):
            raise RuntimeError('Refusing to resume a function that does not match the recorded deployment')
    private = {'auth_type': 'function'}
    (ARTIFACTS / 'private.json').write_text(json.dumps(private, indent=2) + '\n', encoding='utf-8')
    container = {'image': image_tag, 'port': 9000}
    parameters = [
        '--function-name', function, '--runtime', 'custom-container', '--handler', 'index.handler',
        '--description', 'DM-Count QNRF, one-camera trial; no scheduled video capture',
        '--custom-container-config', json.dumps(container),
        '--gpu-config', json.dumps({'gpuType': config['gpu_type'],
                                    'gpuMemorySize': config['gpu_memory_mb']}),
        '--cpu', str(config['cpu']), '--memory-size', str(config['memory_mb']),
        '--disk-size', '512', '--instance-concurrency', str(config['instance_concurrency']),
        '--timeout', str(config['timeout_seconds']), '--idle-timeout', str(config['idle_timeout_seconds']),
        '--internet-access', 'false', '--disable-inject-credentials', 'All',
    ]
    record = {'status': 'creating', 'config': config, 'image_tag': image_tag,
              'image_digest': args.image_digest, 'created_at_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
    record_path = ARTIFACTS / 'deployment.json'
    record_path.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    created = already_created
    try:
        if not already_created:
            response = call(config, 'create-function', parameters)
            created = True
            print('Created GPU function configuration; no test invocation yet.', flush=True)
        deadline = time.monotonic() + 900
        while True:
            function_state = call(config, 'get-function', ['--function-name', function])
            update_status = function_state.get('lastUpdateStatus')
            state = function_state.get('state')
            if update_status == 'Failed' or state == 'Failed':
                raise RuntimeError('Function initialization failed: ' + str(function_state.get('stateReason') or function_state.get('lastUpdateStatusReason')))
            if update_status != 'InProgress' and state not in ('Pending', 'Creating', 'Updating'):
                break
            if time.monotonic() > deadline:
                raise RuntimeError('Function configuration did not become ready within 900 seconds')
            time.sleep(5)
        call(config, 'put-concurrency-config', ['--function-name', function, '--reserved-concurrency', '1'])
        call(config, 'put-scaling-config', ['--function-name', function, '--min-instances', '0',
                                           '--enable-on-demand-scaling', 'true'])
        trigger = {'authType': 'function', 'methods': ['GET', 'POST'], 'disableURLInternet': False}
        response = None
        if already_created:
            try:
                response = call(config, 'get-trigger', ['--function-name', function, '--trigger-name', 'http'])
            except RuntimeError as error:
                if 'NotFound' not in str(error) and 'does not exist' not in str(error):
                    raise
        if response:
            existing_config = response.get('triggerConfig', '{}')
            if isinstance(existing_config, str):
                existing_config = json.loads(existing_config)
            if response.get('triggerType') != 'http' or existing_config.get('authType') != 'function':
                raise RuntimeError('Existing HTTP trigger does not match the signed deployment')
        else:
            response = call(config, 'create-trigger', ['--function-name', function, '--trigger-name', 'http',
                                                       '--trigger-type', 'http', '--trigger-config', json.dumps(trigger)])
        private['trigger_response'] = response
        (ARTIFACTS / 'private.json').write_text(json.dumps(private, indent=2) + '\n', encoding='utf-8')
        record['function'] = call(config, 'get-function', ['--function-name', function])
        record['concurrency'] = call(config, 'get-concurrency-config', ['--function-name', function])
        record['scaling'] = call(config, 'get-scaling-config', ['--function-name', function])
        record['url'] = response.get('httpTrigger', {}).get('urlInternet')
        record['status'] = 'deployed_not_cloud_tested'
        print(json.dumps({'status': record['status'], 'function_name': function,
                          'url': record['url'], 'region': config['region']}, indent=2), flush=True)
    except Exception as error:
        record['status'] = 'incomplete'
        record['error'] = str(error)
        if created:
            try:
                call(config, 'put-concurrency-config', ['--function-name', function, '--reserved-concurrency', '0'])
                record['invocations_suspended'] = True
            except Exception as suspension_error:
                record['suspension_error'] = str(suspension_error)
        raise
    finally:
        record_path.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
