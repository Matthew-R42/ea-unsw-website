#!/usr/bin/env python3
"""Local preview of the site: python3 tools/serve.py [port]   (default 4173), then http://127.0.0.1:4173/

- Sends Cache-Control: no-store, so the browser never shows stale site.css / site.js (press Ctrl+Shift+R once).
- /__wait.gif answers after 3 s: test pages load it repeatedly to hold the page "loading" until their
  async checks finish, because headless --screenshot fires on the load event.
- /__pages.json lists the site's pages (the *.html files in the repo root).
- POST /__report?name=X saves the request body to tools/tests/out/X.json (test results; git-ignored).
"""
import functools, glob, http.server, json, os, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def do_GET(self):
        path = self.path.split('?')[0]
        if path == '/__wait.gif':
            time.sleep(3)
            return self._send(b'GIF89a\x01\x00\x01\x00\x00\x00\x00;', 'image/gif')
        if path == '/__pages.json':
            pages = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, '*.html')))
            return self._send(json.dumps(pages).encode(), 'application/json')
        return super().do_GET()

    def do_POST(self):
        name = self.path.split('name=')[-1].split('&')[0]
        os.makedirs(os.path.join(ROOT, 'tools/tests/out'), exist_ok=True)
        with open(os.path.join(ROOT, 'tools/tests/out', os.path.basename(name) + '.json'), 'wb') as f:
            f.write(self.rfile.read(int(self.headers['Content-Length'])))
        self._send(b'ok', 'text/plain')

    def send_error(self, code, message=None, explain=None):
        # like Cloudflare Pages: an address that doesn't exist gets 404.html
        if code == 404 and os.path.exists(os.path.join(ROOT, '404.html')):
            with open(os.path.join(ROOT, '404.html'), 'rb') as f:
                return self._send(f.read(), 'text/html; charset=utf-8', 404)
        super().send_error(code, message, explain)

    def _send(self, body, ctype, code=200):
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 4173
    http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(Handler, directory=ROOT)).serve_forever()
