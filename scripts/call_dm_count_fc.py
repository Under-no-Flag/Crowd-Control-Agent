"""Upload one image to the deployed FC service without printing credentials."""
import argparse
import json
from pathlib import Path
from sign_dm_count_fc import refresh_cli_session
from request_dm_count_fc import request as transport_request

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / 'artifacts/aliyun_fc/dm-count-qnrf'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('image', type=Path)
    parser.add_argument('--density-output', type=Path, help='Save the NPZ density response')
    args = parser.parse_args()
    deployment = json.loads((ARTIFACTS / 'deployment.json').read_text())
    config = json.loads((ROOT / 'config/dm_count_fc.json').read_text())
    refresh_cli_session(config)
    endpoint = '/predict/density' if args.density_output else '/predict'
    url = deployment['url'].rstrip('/') + endpoint
    _, body, _ = transport_request(config, url, args.image.read_bytes())
    if args.density_output:
        args.density_output.write_bytes(body)
        print(str(args.density_output.resolve()))
    else:
        print(json.dumps(json.loads(body), indent=2))


if __name__ == '__main__':
    main()
