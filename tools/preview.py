#!/usr/bin/env python3
"""Optional local landing preview. Serves only the compiled public HTML, not the vault/repo."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import argparse
PAGE=Path(__file__).resolve().parents[1]/'MULAI-DI-SINI.html'
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.split('?',1)[0] not in ('/','/MULAI-DI-SINI.html'):
            self.send_error(404);return
        data=PAGE.read_bytes();self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(data)
    def do_HEAD(self):
        if self.path.split('?',1)[0] not in ('/','/MULAI-DI-SINI.html'):
            self.send_error(404);return
        self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(PAGE.stat().st_size));self.end_headers()
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--port',type=int,default=8000);args=p.parse_args()
    print('Social Brand Studio preview on port '+str(args.port),flush=True)
    ThreadingHTTPServer(('0.0.0.0',args.port),Handler).serve_forever()
