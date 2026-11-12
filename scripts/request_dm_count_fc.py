"""Windows HTTPS transport; signing headers are passed through stdin, never argv."""
import io
from pathlib import Path
import subprocess
import tempfile
import urllib.error

from sign_dm_count_fc import signed_headers


def request(config, url, data=None, authorize=True, timeout=90):
    method = 'GET' if data is None else 'POST'
    headers = signed_headers(config, url, method) if authorize else {}
    if data is not None:
        headers['Content-Type'] = 'application/octet-stream'
    lines = []
    for key, value in headers.items():
        value = str(value).replace('\\', '\\\\').replace('"', '\\"')
        if '\n' in value or '\r' in value:
            raise ValueError('Invalid HTTP header')
        lines.append('header = "' + key + ': ' + value + '"')
    with tempfile.TemporaryDirectory(prefix='dm-count-http-') as directory:
        root = Path(directory)
        output, header_file = root / 'response', root / 'headers'
        command = ['curl.exe', '--config', '-', '--silent', '--show-error', '--noproxy', '*',
                   '--connect-timeout', '10', '--max-time', str(timeout), '--request', method,
                   '--output', str(output), '--dump-header', str(header_file),
                   '--write-out', '%{http_code}', url]
        if data is not None:
            body_file = root / 'image'
            body_file.write_bytes(data)
            command += ['--data-binary', '@' + str(body_file)]
        result = subprocess.run(command, input='\n'.join(lines) + '\n', capture_output=True,
                                encoding='utf-8', errors='replace', timeout=timeout + 5)
        if result.returncode:
            raise RuntimeError('HTTPS transport failed; curl exit code ' + str(result.returncode))
        status = int(result.stdout)
        body = output.read_bytes()
        response_headers = {}
        for line in header_file.read_text(encoding='iso-8859-1').splitlines():
            if ':' in line:
                key, value = line.split(':', 1)
                response_headers[key] = value.strip()
        if status >= 400:
            raise urllib.error.HTTPError(url, status, 'FC HTTP request failed',
                                         response_headers, io.BytesIO(body))
        return status, body, response_headers
