"""ACS3 signing for FC HTTP triggers with the CLI's cached OAuth STS session.

Follows Alibaba Cloud's HTTP-trigger signing example and openapi-util canonical
request implementation. No keys or tokens are printed or copied to artifacts.
https://help.aliyun.com/zh/functioncompute/configure-signature-authentication-for-http-triggers
https://github.com/aliyun/darabonba-openapi-util/blob/master/python/alibabacloud_openapi_util/client.py
"""
from datetime import datetime
import hashlib
import hmac
import json
import os
from pathlib import Path
import subprocess
from urllib.parse import parse_qs, quote, urlsplit


def refresh_cli_session(config):
    cli = Path(os.environ['LOCALAPPDATA']) / 'Programs/AliyunCLI/aliyun.exe'
    result = subprocess.run([str(cli), 'sts', 'get-caller-identity', '--profile', config['profile'],
                             '--region', config['region'], '--user-agent',
                             'AlibabaCloud-Agent-Skills/alibabacloud-cli-guidance'],
                            capture_output=True, encoding='utf-8', errors='replace', timeout=30)
    if result.returncode:
        raise RuntimeError('CLI OAuth session refresh failed; complete local CLI login again')


def signed_headers(config, url, method):
    data = json.loads((Path.home() / '.aliyun/config.json').read_text(encoding='utf-8-sig'))
    profile = next(v for v in data['profiles'] if v['name'] == config['profile'])
    access_key = profile.get('access_key_id')
    secret = profile.get('access_key_secret')
    security_token = profile.get('sts_token')
    if not access_key or not secret or not security_token:
        raise RuntimeError('OAuth STS credentials are missing; refresh the CLI session')
    headers = {'x-acs-date': datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'),
               'x-acs-security-token': security_token}
    parsed = urlsplit(url)
    query = parse_qs(parsed.query)
    canonical_query = '&'.join(k + '=' + quote(query[k][0], safe='~') for k in sorted(query))
    names = sorted(headers)
    canonical_headers = ''.join(k + ':' + headers[k].strip() + '\n' for k in names)
    signed = ';'.join(names)
    # HTTP-trigger SDK examples use an empty payload argument for ACS3 signing.
    canonical = '\n'.join([method.upper(), (parsed.path or '/').replace('$', '%24'),
                            canonical_query, canonical_headers, signed, ''])
    algorithm = 'ACS3-HMAC-SHA256'
    to_sign = algorithm + '\n' + hashlib.sha256(canonical.encode()).hexdigest()
    signature = hmac.new(secret.encode(), to_sign.encode(), hashlib.sha256).hexdigest()
    headers['Authorization'] = (algorithm + ' Credential=' + access_key +
                                ',SignedHeaders=' + signed + ',Signature=' + signature)
    return headers
