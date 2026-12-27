"""The typing page, its files where the repository has them, and what it says of itself (POST /note), printed. argv: port, the page's folder, [the repository]"""
import http.server, os, sys, time
PORT, HERE = int(sys.argv[1]), sys.argv[2]
REPO = sys.argv[3] if len(sys.argv) > 3 else None
WHERE = ['', 'skribl/static/lib/', 'skribl/static/']
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def translate_path(self, path):
        name = path.split('?')[0].lstrip('/') or 'index.html'
        for base in [HERE] + ([os.path.join(REPO, w) for w in WHERE[1:]] if REPO else []):
            q = os.path.join(base, name)
            if os.path.exists(q): return q
        return os.path.join(HERE, name)
    def end_headers(self): self.send_header('Cache-Control', 'no-store'); self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; connect-src 'self' data: blob:; font-src 'self'; object-src 'none'"); super().end_headers()
    def do_POST(self):
        print(f'NOTE {time.time():.3f}| ' + self.rfile.read(int(self.headers.get('Content-Length') or 0)).decode('utf-8', 'replace'), flush=True)
        self.send_response(204); self.end_headers()
http.server.ThreadingHTTPServer(('127.0.0.1', PORT), Q).serve_forever()
