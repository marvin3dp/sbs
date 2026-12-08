#!/usr/bin/env python3
"""Preview only the generated public Pages artifact, mounted at /sbs/.

No directory listing, parent/source/vault access, origin check, or iframe block.
Use tools/build_site.py first. Bind 0.0.0.0 for Agent Mode's live preview.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit
import argparse
import json
import mimetypes

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / '_site'

from urllib.parse import urlparse
import json as _json
_pub = _json.loads((ROOT / 'site/publication.json').read_text())
BASE = urlparse(_pub['base_url']).path
if not BASE.endswith('/'):
    BASE += '/'


class Handler(BaseHTTPRequestHandler):
    def serve(self, head=False):
        path = unquote(urlsplit(self.path).path)
        if BASE != '/':
            if path in ['/', BASE.rstrip('/')]:
                self.send_response(302); self.send_header('Location', BASE); self.end_headers(); return
            if not path.startswith(BASE):
                self.send_error(404); return
            relative = path[len(BASE):]
        else:
            relative = path.lstrip('/')
        if relative.endswith('/') or not relative:
            relative += 'index.html'
        try:
            allowed = json.loads((SITE / 'build-manifest.json').read_text())['files']
        except (OSError, ValueError):
            self.send_error(503, 'Build the public site first'); return
        target = SITE / relative
        if any(part.startswith('.') or part == '..' for part in Path(relative).parts) or relative not in {*allowed, 'build-manifest.json'} or not target.is_file():
            self.send_error(404); return
        try:
            target.resolve().relative_to(SITE.resolve())
        except ValueError:
            self.send_error(404); return
        data = target.read_bytes()
        mime = mimetypes.guess_type(target.name)[0] or 'application/octet-stream'
        if mime.startswith('text/') or mime in ['application/json', 'image/svg+xml']:
            mime += '; charset=utf-8'
        self.send_response(200); self.send_header('Content-Type', mime); self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store'); self.send_header('X-Content-Type-Options', 'nosniff'); self.end_headers()
        if not head:
            self.wfile.write(data)

    def do_GET(self):
        self.serve()

    def do_HEAD(self):
        self.serve(True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8000)
    args = parser.parse_args()
    server = ThreadingHTTPServer(('0.0.0.0', args.port), Handler)
    print('SBS public Pages preview: http://0.0.0.0:' + str(server.server_address[1]) + BASE, flush=True)
    server.serve_forever()
