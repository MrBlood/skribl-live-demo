"""Does a way hop as it sets out or as it lands? The page's own clock is taken away: each way is held at its very first and very last frame, and those
are laid over the page as it stood and as it stays. argv: the page's folder, the ways. ENG names the engine.
SHOWN RED FIRST with BREAK=1: the gliding tab two pixels off its word, which this must see at both ends."""
import functools
import http.server
import io
import os
import sys
import threading

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

ROOT, ENG, BREAK = sys.argv[1], os.environ.get("ENG", "chromium"), os.environ.get("BREAK")


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
HOLD = "() => { window.__steps = []; window.run = (ms, step, done) => { window.__steps.push([step, done]); step(0); }; }"
LIVE = "const e = [...document.querySelectorAll('#try .ph')].find(x => getComputedStyle(x).display !== 'none');"


def shot(q):
    q.wait_for_timeout(380)     # what fades under the paper has faded
    box = q.evaluate("() => { " + LIVE + " const r = e.querySelector('.pt-sheet').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    return Image.open(io.BytesIO(q.screenshot(clip={"x": 0, "y": box[1] - 34, "width": 402, "height": box[3] + 36}))).convert("RGB")


def apart(a, b):
    d = ImageChops.difference(a, b).convert("L")
    return d.getextrema()[1], d.point(lambda v: 255 if v > 5 else 0).getbbox()


bad = 0
with sync_playwright() as p:
    b = getattr(p, ENG).launch()
    for place in ("post", "pad"):
        for th in ("light", "dark"):
            c = b.new_context(viewport={"width": 402, "height": 860}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme=th)
            q = c.new_page()
            q.goto(f"http://127.0.0.1:{srv.server_port}/index.html")
            for way in sys.argv[2:] or ("glide", "ink", "folder"):
                q.evaluate("(a) => { document.querySelector('#places [data-place=\"' + (a[1] === 'pad' ? 'post' : 'pad') + '\"]').click(); document.querySelector('#places [data-place=\"' + a[1] + '\"]').click(); document.querySelector('#ways [data-way=\"' + a[0] + '\"]').click(); document.getElementById('try').scrollIntoView(); }", [way, place])
                if place == "post":
                    q.wait_for_timeout(900)
                    q.evaluate("() => { " + LIVE + " e.querySelector('.pt-view').click(); }")       # stopped: nothing plays while it is looked at
                    q.wait_for_timeout(900)
                q.evaluate("() => { if (!window.__run) window.__run = window.run; window.run = window.__run; }")
                for side in (1, 0):
                    before = shot(q)
                    q.evaluate(HOLD)
                    q.evaluate("(i) => { " + LIVE + " e.querySelector('.pt-tab[data-side=\"' + i + '\"]').click(); }", side)
                    if BREAK:
                        q.add_style_tag(content=".pt-move{margin-left:2px}")
                    first = shot(q)
                    steps = 0
                    while q.evaluate("() => window.__steps.length"):
                        q.evaluate("() => { const s = window.__steps[window.__steps.length - 1]; s[0](1); }")
                        last = shot(q)
                        # `done` may start the way's second half, which is held in its turn.
                        q.evaluate("() => { const s = window.__steps.pop(); s[1](); }")
                        steps += 1
                        if q.evaluate("() => window.__steps.length"):
                            mid = shot(q)
                    if place == "post":       # it plays on once it has landed: stop it before looking
                        q.evaluate("() => { const S0 = performance.now(); }")
                    after = shot(q) if place == "pad" else None
                    out, land = apart(before, first), apart(last, after) if after else None
                    # On a post the ink goes on writing as soon as the way has landed: there only the tabs are laid over one another.
                    if place == "post":
                        a2 = shot(q)
                        land = apart(last.crop((0, 0, 804, 60)), a2.crop((0, 0, 804, 60)))
                        q.evaluate("() => { " + LIVE + " e.querySelector('.pt-view').click(); }")
                        q.wait_for_timeout(950)       # the pause mark has gone
                    wrong = out[0] > 12 or land[0] > 12
                    bad += wrong
                    print(f"{way:6} {place:4} {th:5} to {side}: sets out {out}, lands {land}", "HOPS" if wrong else "still", flush=True)
                    q.evaluate("() => { window.run = window.__run; }")
            c.close()
    b.close()
print("no hop anywhere" if not bad else f"{bad} HOPS")
