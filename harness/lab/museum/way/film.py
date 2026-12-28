"""Each way's own motion, a tenth as fast: ten frames there, and ten back."""
import functools, http.server, io, os, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright
TH = sys.argv[1]; ONLY = sys.argv[2].split(","); BACK = len(sys.argv) > 3
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory="page")); threading.Thread(target=srv.serve_forever, daemon=True).start()
SLOW = """(() => { const r = window.requestAnimationFrame.bind(window), T = { now: 0, step: 0 }; window.TICK = T; let q = []; window.requestAnimationFrame = (f) => { if (!T.hold) return r(f); q.push(f); return 0; }; window.FRAME = (ms) => { T.now += ms; const l = q; q = []; l.forEach((f) => f(T.now)); return l.length; }; window.HOLD = (v) => { T.hold = v; T.now = performance.now(); if (!v) { const l = q; q = []; l.forEach((f) => r(f)); } }; })()"""
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(viewport={"width": 402, "height": 830}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme=TH); c.add_init_script(SLOW); q = c.new_page(); q.on("pageerror", lambda e: print("ERROR", str(e)[:300])); q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(700); rows = []
    for d in ONLY:
        q.evaluate("(d) => { MOCK.show(MOCK.IDEAS.findIndex(x => x.id === d), 1); }", d); q.wait_for_function("() => MOCK.live.phone", timeout=5000); q.wait_for_timeout(500); q.evaluate("() => { const p = MOCK.live.phone; p.text = 'She likes the door.'; Object.assign(p.leaf.d, p.lay(), { text: p.text }); const r = document.querySelector('.ph').getBoundingClientRect(); scrollTo(0, r.top + scrollY); }"); q.wait_for_timeout(200)
        for way in ((1, 0) if BACK else (1,)):
            ms = {"pill": 30, "sheet": 56, "fold": 78, "word": 64, "cord": 60, "folder": 40, "hold": 40, "tabs": 40}[d]; S = []; q.evaluate("(s) => { HOLD(true); [...document.querySelectorAll(`.ph [data-side='${s}']`)].find(e => e.getBoundingClientRect().width && !e.closest('.keys')).click(); FRAME(0); }", way)
            for n in range(12): S.append(Image.open(io.BytesIO(q.locator(".ph").screenshot())).convert("RGB").crop((0, 60, 804, 1300)).resize((268, 413), Image.LANCZOS)); q.evaluate("(ms) => { FRAME(ms); }", ms)
            q.evaluate("() => HOLD(false)"); q.wait_for_timeout(1400); rows.append(S)
    o = Image.new("RGB", (12 * 274 - 6, len(rows) * 419 - 6), "#777")
    for y, S in enumerate(rows):
        for x, i in enumerate(S): o.paste(i, (x * 274, y * 419))
    o.save(f"../museum-shots/way-film-{ONLY[0]}-{TH}.png"); print(o.size); b.close()
