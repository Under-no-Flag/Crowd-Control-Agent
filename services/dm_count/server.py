"""Single-request HTTP server for an FC instance configured with concurrency=1."""
import io
import json
import os
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
import traceback
from urllib.parse import urlsplit
import uuid
import warnings

import numpy as np
from PIL import Image, UnidentifiedImageError

from inference import Counter

MAX_BODY = 16 * 1024 * 1024
Image.MAX_IMAGE_PIXELS = 16_777_216
warnings.simplefilter('error', Image.DecompressionBombWarning)


def main():
    model_dir = os.environ.get('DM_COUNT_MODEL_DIR', str(Path(__file__).parent / 'model'))
    counter = Counter(model_dir)

    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(30)

        def reply(self, status, payload, mime='application/json', extra=None):
            if isinstance(payload, dict):
                payload = json.dumps(payload, allow_nan=False).encode('utf-8')
            self.send_response(status)
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(len(payload)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Connection', 'close')
            for key, value in (extra or {}).items():
                self.send_header(key, str(value))
            self.end_headers()
            self.wfile.write(payload)
            self.close_connection = True

        def do_GET(self):
            if urlsplit(self.path).path == '/healthz':
                self.reply(200, counter.health())
            else:
                self.reply(404, {'error': 'unknown endpoint'})

        def do_POST(self):
            path = urlsplit(self.path).path
            if path not in ('/predict', '/predict/density'):
                self.reply(404, {'error': 'unknown endpoint'})
                return
            request_id = uuid.uuid4().hex
            if self.headers.get('Transfer-Encoding'):
                self.reply(400, {'error': 'send an image with Content-Length'})
                return
            if self.headers.get('Content-Length') is None:
                self.reply(411, {'error': 'Content-Length required'})
                return
            try:
                size = int(self.headers['Content-Length'])
            except ValueError:
                self.reply(400, {'error': 'invalid Content-Length'})
                return
            if size <= 0 or size > MAX_BODY:
                self.reply(413, {'error': 'image must be between 1 byte and 16 MiB'})
                return
            try:
                payload = self.rfile.read(size)
                if len(payload) != size:
                    raise ValueError('incomplete image body')
                with Image.open(io.BytesIO(payload)) as image:
                    if image.format not in ('JPEG', 'PNG'):
                        raise ValueError('only JPEG and PNG images are supported')
                    if image.width * image.height > Image.MAX_IMAGE_PIXELS:
                        raise ValueError('image exceeds 16 megapixels')
                    image.load()
                    metadata, density = counter.predict(image)
                metadata['request_id'] = request_id
                if path == '/predict':
                    self.reply(200, metadata)
                else:
                    output = io.BytesIO()
                    np.savez_compressed(output, count_mass=density, count=metadata['count'],
                                        stride=8, image_size=metadata['image_size'],
                                        metadata=json.dumps(metadata))
                    self.reply(200, output.getvalue(), 'application/octet-stream',
                               {'X-Predicted-Count': metadata['count'],
                                'X-Model-Sha256': metadata['weight_sha256'],
                                'X-Request-Id': request_id})
            except (UnidentifiedImageError, ValueError, Image.DecompressionBombError,
                    Image.DecompressionBombWarning):
                self.reply(400, {'error': 'invalid or unsupported image', 'request_id': request_id})
            except Exception:
                traceback.print_exc()
                self.reply(500, {'error': 'inference failed', 'request_id': request_id})

        def log_message(self, fmt, *args):
            print(fmt % args, flush=True)

    address = (os.environ.get('HOST', '0.0.0.0'), int(os.environ.get('PORT', '9000')))
    print(json.dumps({'listening': address, **counter.health()}), flush=True)
    HTTPServer(address, Handler).serve_forever()


if __name__ == '__main__':
    main()
