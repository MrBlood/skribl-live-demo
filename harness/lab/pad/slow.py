"""The words' side on a truly slow line: a server in front of the Pad's that holds one of its files back for as long as it is told, nothing in the browser touched. argv: engine"""
import json, os, sys, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright
UP = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001"); WAIT = {"s": 0.0}
class Q(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def go(self):
        if "/lib/bloobside.js" in self.path: time.sleep(WAIT["s"])
        n = int(self.headers.get("Content-Length") or 0); body = self.rfile.read(n) if n else None
        h = {k: v for k, v in self.headers.items() if k.lower() not in ("host", "connection", "accept-encoding")}
        class No(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *a): return None
        try: r = urllib.request.build_opener(No).open(urllib.request.Request(UP + self.path, data=body, headers=h, method=self.command), timeout=60)
        except urllib.error.HTTPError as e: r = e
        d = r.read(); self.send_response(r.status if hasattr(r, "status") else r.code)
        for k, v in r.headers.items():
            if k.lower() not in ("transfer-encoding", "connection", "content-length", "server", "date"): self.send_header(k, v)
        self.send_header("Content-Length", str(len(d))); self.end_headers(); self.wfile.write(d)
    do_GET = do_POST = do_PUT = do_HEAD = go
srv = ThreadingHTTPServer(("127.0.0.1", 0), Q); srv.daemon_threads = True; threading.Thread(target=srv.serve_forever, daemon=True).start()
B = f"http://127.0.0.1:{srv.server_port}/skribl-pad"; READY = "() => window.__skriblBoot && __skriblBoot.pad && !document.getElementById('modeTab').hidden"
ON = "() => !!window.SkriblSides && SkriblSides.side() === 'bloob' && !SkriblSides.moving()"
with sync_playwright() as pw:
    b = getattr(pw, sys.argv[1]).launch(); c = b.new_context(viewport={"width": 402, "height": 812}, has_touch=True); c.add_init_script("localStorage.setItem('skribl.hello.v1','1')")
    def pad():
        p = c.new_page(); p.set_default_navigation_timeout(90000); p.on("pageerror", lambda e: print("   ERR", e)); p.goto(B); p.wait_for_function(READY); return p
    def came(p, what, most=20000):
        t = time.time()
        try: p.wait_for_function(ON, timeout=most); print("ok  ", what, f"after {time.time() - t:.1f} s", flush=True); return True
        except Exception: print("NOT ", what, p.evaluate("() => [!!window.SkriblSides, document.querySelector('.mode-side[data-side=\"bloob\"]').getAttribute('aria-busy'), !!navigator.serviceWorker.controller, performance.getEntriesByType('resource').filter((e) => /bloob|textlook/.test(e.name)).map((e) => [e.name.split('/').pop().slice(0, 14), e.initiatorType, Math.round(e.startTime), Math.round(e.responseEnd)])]"), flush=True); return False
    WAIT["s"] = 3
    p = pad(); p.click('.mode-side[data-side="bloob"]'); came(p, "a first visit: Bloob pressed at once, one file three seconds away")
    p.evaluate("() => SkriblSides.words.start()"); p.keyboard.type("Nobody asked her"); p.evaluate("() => flushPadDraft()"); p.close()
    p = pad(); came(p, "come back to, it goes to its words by itself"); p.close()
    c.clear_cookies(); p = pad(); r = p.locator(".canvas-wrap").bounding_box(); p.evaluate("() => beginRecording(true)"); p.mouse.move(r["x"] + 60, r["y"] + 60); p.mouse.down(); p.mouse.move(r["x"] + 160, r["y"] + 90, steps=4); p.mouse.up(); p.wait_for_timeout(4500)
    print("a line begun meanwhile:", p.evaluate("() => [window.SkriblSides ? SkriblSides.side() : 'not there', strokes.filter((q) => q.start).length, bloobKept() && bloobKept().text, !!navigator.serviceWorker.controller]"))
    p.click('.mode-side[data-side="bloob"]'); came(p, "...and Bloob pressed after it"); b.close()
