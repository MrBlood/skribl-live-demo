"""The page as a phone with larger text shows it: the words of the pictured phone, measured against their boxes."""
import functools, http.server, io, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright
def serve(d): s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=d)); threading.Thread(target=s.serve_forever, daemon=True).start(); return f"http://127.0.0.1:{s.server_port}/index.html"
with sync_playwright() as pw:
    b = pw.chromium.launch(); S = []
    for name, d in (("before", "way-old/harness/lab/museum/way/page"), ("now", "way/page")):
        for pc in (100, 124):
            c = b.new_context(viewport={"width": 402, "height": 860}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme="dark"); q = c.new_page(); q.goto(serve(d)); q.wait_for_timeout(600); q.evaluate("(p) => { document.documentElement.style.webkitTextSizeAdjust = document.body.style.webkitTextSizeAdjust = p + '%'; }", pc); q.evaluate("() => MOCK.show(0)"); q.wait_for_function("() => MOCK.live.phone"); q.wait_for_timeout(500)
            r = q.evaluate("() => { const p = document.querySelector('.ph .pill'), s = p.querySelector('.in span'), g = document.createRange(); g.selectNodeContents(s); const a = g.getBoundingClientRect(), b = p.getBoundingClientRect(), h = document.querySelector('h1').getBoundingClientRect(); return { word: [+a.width.toFixed(1), +a.height.toFixed(1)], low: +((a.top + a.height / 2) - (b.top + b.height / 2)).toFixed(1), h1: +h.height.toFixed(1) }; }"); print(name, pc, r); im = Image.open(io.BytesIO(q.locator(".ph").screenshot())).convert("RGB"); k = im.width / 402; S.append(im.crop((0, round(14 * k), im.width, round(84 * k)))); c.close()
    w, h = S[0].size; o = Image.new("RGB", (w, 4 * (h + 8)), "#777"); [o.paste(i, (0, n * (h + 8))) for n, i in enumerate(S)]; o.save("museum-shots/textsize.png"); b.close()
