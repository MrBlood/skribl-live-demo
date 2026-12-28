"""The eleven kept, each in the moment that says it best."""
import functools, http.server, io, threading
from PIL import Image
from playwright.sync_api import sync_playwright
def serve(d):
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=d)); threading.Thread(target=s.serve_forever, daemon=True).start(); return s.server_port
A, B = serve("../museum/harness/lab/museum/page"), serve("../more/page")
def keep(q, sel, name):
    r = q.locator(sel).bounding_box(); r["y"] += r["height"] - 300 if name in ("label", "panel", "opera") else 0      # (these three say it under the drawing)
    im = Image.open(io.BytesIO(q.screenshot(clip={"x": r["x"] - 4, "y": r["y"] - 2, "width": 378, "height": 296}))).convert("RGB"); im.resize((360, 282), Image.LANCZOS).save(f"page/img/kept-{name}.webp", quality=84, method=6)
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme="light")
    q = c.new_page(); q.goto(f"http://127.0.0.1:{A}/index.html"); q.wait_for_timeout(700)
    for w, s, f in (("light", 1, "lamp"), ("scroll", .42, "scroll"), ("panel", 0, "panel")):
        q.evaluate("(w) => document.querySelector(`.hold[data-way='${w}']`).scrollIntoView({ block: 'center' })", w); q.wait_for_timeout(150)
        q.evaluate("([w, s]) => { const p = MOCK.pieces.find(p => p.way === w); p.on = false; if (w !== 'panel') p.at[1] = 1e6; p.painted[1] = -1; p.paint(); p.put(s); }", [w, s]); q.wait_for_timeout(250); keep(q, f".hold[data-way={w}]", f)
    q = c.new_page(); q.goto(f"http://127.0.0.1:{B}/index.html"); q.wait_for_timeout(600)
    for w, s in (("label", 0), ("leaf", .55), ("violet", 1), ("opera", 0), ("seal", 1), ("note", 1), ("panels", .32), ("words", 0)):
        q.evaluate("(w) => document.querySelector(`.hold[data-way='${w}']`).scrollIntoView({ block: 'center' })", w); q.wait_for_timeout(150)
        q.evaluate("([w, s]) => { const p = MOCK.get(w); p.on = false; if (w === 'opera') { p.at[0] = 13200; p.paint(); p.W.tick(p); } p.at[1] = 1e6; p.painted[1] = -1; p.paint(); p.put(s); }", [w, s]); q.wait_for_timeout(420); keep(q, f".hold[data-way={w}]", w)
    b.close()
