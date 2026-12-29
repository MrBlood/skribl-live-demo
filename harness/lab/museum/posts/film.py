"""film.py SCENE OUT.png [n]: the lift a frame at a time, the page's own clock held: there, and back"""
import http.server, io, sys, threading
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
D = "/tmp/claude-0/s/690668761740/scratchpad/deck/page"; i, out = sys.argv[1], sys.argv[2]; q = ".skribl-name"
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=D, **k)
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Q); threading.Thread(target=srv.serve_forever, daemon=True).start()
HOLD = "() => { const w = window; w.__q = []; w.__t = performance.now(); w.__raf = w.requestAnimationFrame; w.requestAnimationFrame = (f) => w.__q.push(f); w.__step = (ms) => { w.__t += ms; const l = w.__q; w.__q = []; l.forEach((f) => { try { f(w.__t); } catch (e) { console.error(e); } }); }; w.__go = () => { w.requestAnimationFrame = w.__raf; const l = w.__q; w.__q = []; l.forEach((f) => w.__raf(f)); }; }"
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True, device_scale_factor=2); p = c.new_page(); p.on("pageerror", lambda e: print("ERR", str(e)[:200])); p.goto(f"http://127.0.0.1:{srv.server_port}/{i}.html", wait_until="load"); p.wait_for_function("(q) => { const n = document.querySelector(q); return n && n._two; }", arg=q); p.wait_for_timeout(500)
    p.evaluate("(q) => { const e = document.querySelector(q).nextElementSibling._skriblInline; if (e.state().state !== 'idle') e.seek(1e9); }", q); p.wait_for_timeout(2600); r = p.locator(q + " + .skribl-inline").first.bounding_box(); clip = {"x": r["x"] - 1, "y": r["y"] - 1, "width": r["width"] + 2, "height": r["height"] + 2}
    shot = lambda: Image.open(io.BytesIO(p.screenshot(clip=clip))).convert("RGB")
    def way(name):
        F = [("rest", shot())]; p.evaluate("(q) => { const n = document.querySelector(q); return n._skW = 1; }", q); p.evaluate(HOLD); p.evaluate("(q) => document.querySelector(q).click()", q); p.wait_for_timeout(500)
        if not p.evaluate("() => !!document.querySelector('.skribl-lift')"): p.wait_for_timeout(900)
        F.append(("0", shot())); t = 0
        for k in range(1, 60):
            p.evaluate("() => __step(40)"); t += 40
            if not p.evaluate("() => !!document.querySelector('.skribl-lift')") or t > 1760: F.append((f"{t} landed", shot())); break
            if t in (40, 80, 120, 200, 320, 480, 640, 800, 960, 1120, 1280, 1440, 1600, 1680, 1720): F.append((str(t), shot()))
        p.evaluate("() => __go()"); p.wait_for_timeout(700); F.append(("after", shot())); return F
    A = way("there"); B = way("back"); b.close()
def unlike(a, b): d = ImageChops.difference(a, b).convert("L"); return round(sum(1 for v in d.resize((d.width // 2, d.height // 2)).tobytes() if v > 40) / (d.width * d.height / 4) * 100, 2)
for n, F in (("there", A), ("back", B)): print(n, "each frame against the one before, % of it changed:", " ".join(f"{F[k][0]}:{unlike(F[k-1][1], F[k][1])}" for k in range(1, len(F))))
w = 300; h = round(A[0][1].height * w / A[0][1].width); n = max(len(A), len(B)); s = Image.new("RGB", (n * (w + 6), 2 * (h + 6)), "#777")
for y, F in enumerate((A, B)):
    for x, (t, m) in enumerate(F): s.paste(m.resize((w, h), Image.LANCZOS), (x * (w + 6), y * (h + 6)))
s.save(out); print(s.size)
