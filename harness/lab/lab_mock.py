"""The mock's turn, frozen at eight moments, and its words measured against their tabs; in the engine ENG names (webkit: the iPhone's).
argv: the page's folder, where to put the pictures. With PRINT=1 each picture is printed too, small, to be read out of a log."""
import base64
import functools
import http.server
import io
import os
import sys
import threading

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT, OUT, ENG = sys.argv[1], sys.argv[2], os.environ.get("ENG", "chromium")


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_port}/index.html"
AT = [0, 230, 340, 395, 412, 428, 480, 600, 840]
LIVE = "[...document.querySelectorAll('#try .ph')].find(x => getComputedStyle(x).display !== 'none')"
FIT = "() => { const e = " + LIVE + "; return [...e.querySelectorAll('.pt-tab')].map(t => { const w = t.getBoundingClientRect(), s = t.querySelector('span').getBoundingClientRect(), side = 28 * .46; return { word: t.textContent, tab: +w.width.toFixed(1), letters: +s.width.toFixed(1), 'air left': +(s.left - w.left - side).toFixed(1), 'air right': +(w.right - s.right - side).toFixed(1) }; }); }"
SEEN = "() => { const e = " + LIVE + ", r = e.querySelector('.stage').getBoundingClientRect(); return { 'tabs that can be seen': [...e.querySelectorAll('.pt-tabs')].filter(t => getComputedStyle(t).visibility === 'visible').map(t => [...t.children].map(b => b.textContent + (b.classList.contains('pt-on') ? ' (on)' : '')).join(', ')), 'under a finger at the words tab': (document.elementFromPoint(r.left + r.width / 2 + 42, r.top - 14) || {}).textContent, paper: getComputedStyle(e.querySelector('.pt-sheet')).transform }; }"
UNDER = "() => { const e = " + LIVE + "; return [...e.querySelectorAll('.pt-tab')].map(t => { const r = t.getBoundingClientRect(), x = document.elementFromPoint(r.left + r.width / 2, r.top + 12); return t.textContent + ': ' + (x ? x.tagName + ' ' + x.textContent : null); }); }"
TAB = "(i) => { const e = " + LIVE + ", t = e.querySelector('.pt-tab[data-side=\"' + i + '\"]').getBoundingClientRect(); return [t.left + t.width / 2, t.top + t.height / 2]; }"


def strip(frames, name):
    w = sum(f.width for f in frames) + 8 * (len(frames) - 1)
    o = Image.new("RGB", (w, frames[0].height), "white")
    x = 0
    for f in frames:
        o.paste(f, (x, 0))
        x += f.width + 8
    o.save(os.path.join(OUT, name + ".png"))
    if os.environ.get("PRINT"):
        o.thumbnail((3400, 3400))
        raw = io.BytesIO()
        o.save(raw, "JPEG", quality=82)
        t = base64.b64encode(raw.getvalue()).decode()
        print("PICTURE " + name)
        for i in range(0, len(t), 900):
            print("PIC|" + t[i:i + 900])
        print("ENDPICTURE", flush=True)


with sync_playwright() as p:
    b = getattr(p, ENG).launch()
    for th, face in (("dark", ""), ("light", ""), ("dark", '"DejaVu Sans"')):
        c = b.new_context(viewport={"width": 402, "height": 700}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme=th)
        q = c.new_page()
        errs = []
        q.on("pageerror", lambda e: errs.append(str(e)))
        q.clock.install(time=0)
        q.goto(URL)
        q.clock.pause_at(20000)
        q.clock.run_for(3200)
        if face:
            q.add_style_tag(content=".pt-tab{font-family:" + face + "!important}")
            q.evaluate("() => cutTabs(document.getElementById('try'))")
        top = q.evaluate("() => { document.getElementById('try').scrollIntoView(); return " + LIVE + ".getBoundingClientRect().top; }")
        clip = {"x": 0, "y": top + 118, "width": 402, "height": 392}
        name = f"{ENG}-{th}" + ("-wide" if face else "")
        print(name, "| before:", q.evaluate(FIT))
        for side, way in ((1, "over"), (0, "back")):
            q.touchscreen.tap(*q.evaluate(TAB, side))
            shots, was = [], 0
            for ms in AT:
                if ms > was:
                    q.clock.run_for(ms - was)
                was = ms
                shots.append(Image.open(io.BytesIO(q.screenshot(clip=clip))).convert("RGB"))
            print("   ", way, q.evaluate(SEEN))
            q.clock.run_for(2600)
            print('       a moment later, under a finger:', q.evaluate(UNDER))
            shots.append(Image.open(io.BytesIO(q.screenshot(clip=clip))).convert("RGB"))
            if way == "over" or not face:
                strip(shots, name + "-" + way)
        print("    after:", q.evaluate(FIT), "errors:", errs[:3], flush=True)
        c.close()
    b.close()
