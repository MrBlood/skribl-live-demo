"""WHY DOES HOME JUMP in the iPhone's engine as the paper sets off? The same press, held at its first frame, with one thing changed at a time; and how far
the picture moved, looked for a pixel at a time."""
import functools, http.server, io, os, sys, threading, base64
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
ROOT, ENG = sys.argv[1], os.environ.get("ENG", "chromium")
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
LIVE = "const e = [...document.querySelectorAll('#try .ph')].find(x => getComputedStyle(x).display !== 'none');"
HOLD = "() => { window.__steps = []; window.run = (ms, step, done) => { window.__steps.push([step, done]); step(0); }; }"
WAYS = {
    "as it is": "",
    "no tag at all": ".tag{display:none!important}",
    "the tag without its glass": ".tag{-webkit-backdrop-filter:none!important;backdrop-filter:none!important}",
    "canvases in layers of their own at rest": ".pt-view canvas{will-change:transform}",
    "the view in a layer of its own at rest": ".pt-view{will-change:transform}",
    "no round corners on the view": ".pt-view,.pt-view canvas{border-radius:0!important}",
    "nothing hidden past the view": ".pt-view{overflow:visible!important}",
}
def shot(q):
    q.wait_for_timeout(260)
    b = q.evaluate("() => { " + LIVE + " const r = e.querySelector('.pt-sheet').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    return Image.open(io.BytesIO(q.screenshot(clip={"x": 0, "y": b[1] - 34, "width": 402, "height": b[3] + 36}))).convert("L")
def far(a, b):
    d = ImageChops.difference(a, b)
    if d.getextrema()[1] < 13:
        return "still"
    w, h = a.size; best = None
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            x = ImageChops.difference(a.crop((10, 80, w - 10, h - 10)), b.crop((10 + dx, 80 + dy, w - 10 + dx, h - 10 + dy)))
            s = sum(i * n for i, n in enumerate(x.histogram()))
            if best is None or s < best[0]:
                best = (s, dx, dy, x.getextrema()[1])
    return f"moved by {best[1]}, {best[2]} device px (what is left then: {best[3]}); as it lies: {d.getextrema()[1]}"
with sync_playwright() as p:
    b = getattr(p, ENG).launch()
    c = b.new_context(viewport={"width": 402, "height": 860}, is_mobile=True, has_touch=True, device_scale_factor=2)
    for place in ("home", "pad"):
        for name, css in WAYS.items():
            q = c.new_page(); q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(500)
            if css: q.add_style_tag(content=css)
            q.evaluate("(p) => { document.querySelector('#places [data-place=post]').click(); document.querySelector('#places [data-place=\"' + p + '\"]').click(); document.getElementById('try').scrollIntoView(); }", place)
            q.wait_for_timeout(500)
            before = shot(q)
            q.evaluate(HOLD); q.evaluate("() => { " + LIVE + " e.querySelector('.pt-tab[data-side=\"1\"]').click(); }")
            first = shot(q)
            print(f"{ENG} {place}: {name}: {far(before, first)}", flush=True)
            if place == "home" and not css and os.environ.get("PRINT"):
                w, h = before.size; o = Image.new("L", (w * 2 + 8, h), 255); o.paste(before, (0, 0)); o.paste(first, (w + 8, 0)); raw = io.BytesIO(); o.save(raw, "JPEG", quality=88); t = base64.b64encode(raw.getvalue()).decode()
                print("PICTURE home-hop")
                for i in range(0, len(t), 900): print("PIC|" + t[i:i + 900])
                print("ENDPICTURE", flush=True)
            q.close()
    b.close()
