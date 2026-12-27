"""Each way from one side to the other, frozen at moments, in the engine ENG names. argv: the page's folder, where to, the ways (all, if none).
With PRINT=1 each strip is printed too, to be read out of a log. Every way is pressed by a finger, there and back, twice."""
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
WAYS = {"folder": [0, 90, 180, 300, 370, 560, 690], "ink": [0, 120, 230, 340, 470, 700, 1000], "shuffle": [0, 130, 230, 310, 390, 480, 640], "slide": [0, 90, 170, 210, 250, 330, 440], "turn": [0, 230, 340, 412, 480, 600, 840]}


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
LIVE = "const e = [...document.querySelectorAll('#try .ph')].find(x => getComputedStyle(x).display !== 'none');"
TAB = "(i) => { " + LIVE + " const t = e.querySelector('.stage > .pt-sheet:not(.pt-leaf) .pt-tab[data-side=\"' + i + '\"]').getBoundingClientRect(); return [t.left + t.width / 2, t.top + 12]; }"
NOW = "() => { " + LIVE + " const on = [...e.querySelectorAll('.pt-tab.pt-on')].map(t => t.textContent), r = e.querySelector('.stage > .pt-sheet .pt-tabs').getBoundingClientRect(); return { on, sheets: e.querySelectorAll('.pt-sheet').length, canvases: e.querySelectorAll('.pt-view canvas').length, 'the words line': getComputedStyle(e.querySelector('.say')).display !== 'none', fingers: [...e.querySelectorAll('.pt-tab')].map(t => { const b = t.getBoundingClientRect(), x = document.elementFromPoint(b.left + b.width / 2, b.top + 12); return x && x.textContent; }) }; }"
bad = 0
with sync_playwright() as p:
    b = getattr(p, ENG).launch()
    for way in sys.argv[3:] or WAYS:
        for th in ("light", "dark"):
            c = b.new_context(viewport={"width": 402, "height": 760}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme=th)
            q = c.new_page()
            errs, rows = [], []
            q.on("pageerror", lambda e: errs.append(str(e)))
            q.clock.install(time=0)
            q.goto(f"http://127.0.0.1:{srv.server_port}/index.html")
            q.clock.pause_at(20000)
            q.evaluate("(w) => document.querySelector('#ways [data-way=\"' + w + '\"]').click()", way)
            q.clock.run_for(9000)
            top = q.evaluate("() => { document.getElementById('try').scrollIntoView(); " + LIVE + " return e.getBoundingClientRect().top; }")
            clip = {"x": 0, "y": top + 118, "width": 402, "height": 414}
            for turn_, side in enumerate((1, 0, 1, 0)):
                q.touchscreen.tap(*q.evaluate(TAB, side))
                shots, was = [], 0
                for ms in WAYS[way]:
                    if ms > was:
                        q.clock.run_for(ms - was)
                    was = ms
                    if turn_ < 2:
                        shots.append(Image.open(io.BytesIO(q.screenshot(clip=clip))).convert("RGB"))
                q.clock.run_for(2400)
                if turn_ < 2:
                    shots.append(Image.open(io.BytesIO(q.screenshot(clip=clip))).convert("RGB"))
                    rows.append(shots)
                n = q.evaluate(NOW)
                ok = n["on"] == [["Drawing", "Words"][side]] and n["sheets"] == 1 and n["canvases"] == 1 and n["the words line"] == bool(side) and n["fingers"] == ["Drawing", "Words"]
                bad += not ok
                if not ok:
                    print("   NOT AS IT SHOULD BE", way, th, side, n)
            w, h = rows[0][0].size
            o = Image.new("RGB", ((w + 8) * len(rows[0]), (h + 8) * 2), "white")
            for r, shots in enumerate(rows):
                for k, f in enumerate(shots):
                    o.paste(f, (k * (w + 8), r * (h + 8)))
            o.save(os.path.join(OUT, f"{ENG}-{way}-{th}.png"))
            if os.environ.get("PRINT"):
                o.thumbnail((2400, 2400))
                raw = io.BytesIO()
                o.save(raw, "JPEG", quality=80)
                t = base64.b64encode(raw.getvalue()).decode()
                print(f"PICTURE {ENG}-{way}-{th}")
                for i in range(0, len(t), 900):
                    print("PIC|" + t[i:i + 900])
                print("ENDPICTURE", flush=True)
            bad += len(errs)
            print(way, th, "pressed four times; errors:", errs[:2], flush=True)
            c.close()
    b.close()
print("everything as it should be" if not bad else f"{bad} NOT AS IT SHOULD BE")
