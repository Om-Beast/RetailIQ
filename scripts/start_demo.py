"""Serve the built, fully static demo with no extra dependency."""
import http.server
from functools import partial
from pathlib import Path
import argparse

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8080);args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]/'dist'
    if not (root/'index.html').exists():raise SystemExit('Build frontend first: npm ci && npm run build')
    handler=partial(http.server.SimpleHTTPRequestHandler,directory=str(root))
    print(f'RetailIQ static demo: http://localhost:{args.port}')
    http.server.ThreadingHTTPServer(('127.0.0.1',args.port),handler).serve_forever()
