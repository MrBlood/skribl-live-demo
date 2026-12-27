"""The two tabs on Home, on a post and in the Pad, pressed by a finger, there and back, twice, in the engine ENG names; and Home's own: its tag, and a
tap that plays. argv: the page's folder, where to. With PRINT=1 each strip is printed too, to be read out of a log."""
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
AT = [0, 60, 120, 180, 250, 340, 470]
NAMES = {"home": ["Skribl", "Bloob"], "post": ["Skribl", "Bloob"], "pad": ["Pad", "Bloob"]}


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
LIVE = "const e = [...document.querySelectorAll('#try .ph')].find(x => getComputedStyle(x).display !== 'none');"
TAB = "(i) => { " + LIVE + " const t = e.querySelector('.pt-tab[data-side=\"' + i + '\"]').getBoundingClientRect(); return [t.left + t.width / 2, t.top + 12]; }"
NOW = "() => { " + LIVE + " const tag = e.querySelector('.tag'), o = e.querySelector('.other'); return { on: [...e.querySelectorAll('.pt-tab.pt-on')].map(t => t.textContent), sheets: e.querySelectorAll('.pt-sheet').length, canvases: e.querySelectorAll('.pt-view canvas').length, left: e.querySelectorAll('.pt-move,.gone').length, other: o ? o.classList.contains('on') : null, tag: tag ? (tag.classList.contains('off') ? 'away' : tag.textContent.trim()) : null, fingers: [...e.querySelectorAll('.pt-tab')].map(t => { const b = t.getBoundingClientRect(), x = document.elementFromPoint(b.left + b.width / 2, b.top + 12); return x && x.textContent; }) }; }"
INK = "() => { " + LIVE + " const c = e.querySelector('.pt-view canvas'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 0; i < d.length; i += 40) if (d[i] < 120) n++; return n; }"
bad = 0


def say(ok, words):
    global bad
    bad += not ok
    print(("  ok   " if ok else "  NOT  ") + words, flush=True)


with sync_playwright() as p:
    b = getattr(p, ENG).launch()
    for place in ("home", "post", "pad"):
        for th in ("light", "dark"):
            c = b.new_context(viewport={"width": 402, "height": 860}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme=th)
            q = c.new_page()
            errs, rows = [], []
            q.on("pageerror", lambda e: errs.append(str(e)))
            q.clock.install(time=0)
            q.goto(f"http://127.0.0.1:{srv.server_port}/index.html")
            q.clock.pause_at(20000)
            q.evaluate("(a) => document.querySelector('#places [data-place=\"' + a + '\"]').click()", place)
            q.clock.run_for(9000)
            top = q.evaluate("() => { document.getElementById('try').scrollIntoView(); " + LIVE + " return e.getBoundingClientRect().top; }")
            y, h = {"home": (118, 480), "post": (118, 414), "pad": (196, 640)}[place]
            clip = {"x": 0, "y": top + y, "width": 402, "height": min(h, 860 - top - y)}
            shot = lambda: Image.open(io.BytesIO(q.screenshot(clip=clip))).convert("RGB")
            fine = True
            for turn_, side in enumerate((1, 0, 1, 0)):
                q.touchscreen.tap(*q.evaluate(TAB, side))
                shots, was = [], 0
                for ms in AT:
                    if ms > was:
                        q.clock.run_for(ms - was)
                    was = ms
                    if turn_ < 2:
                        shots.append(shot())
                    if ms == 250 and place == "home" and q.evaluate(NOW)["tag"] != "away":
                        fine = False
                        print("     the tag stood while the paper moved", place, th, side)
                q.clock.run_for(2400)
                q.wait_for_timeout(330)
                if turn_ < 2:
                    shots.append(shot())
                    rows.append(shots)
                n = q.evaluate(NOW)
                ok = n["on"] == [NAMES[place][side]] and n["sheets"] == 1 and n["canvases"] == 1 and not n["left"] and n["fingers"] == NAMES[place]
                ok = ok and (n["other"] == bool(side) if place != "home" else n["tag"] == ["drawn in 32 sec", "written in 16 sec"][side])
                if not ok:
                    fine = False
                    print("     ", place, th, side, n)
            say(fine and not errs, f"{ENG} {place} {th}: pressed four times, each time as it should be {errs[:2]}")
            if place == "home":
                whole = q.evaluate(INK)
                r = q.evaluate("() => { " + LIVE + " const r = e.querySelector('.pt-sheet').getBoundingClientRect(); return [r.left + 30, r.top + 40]; }")
                q.touchscreen.tap(*r)
                q.clock.run_for(3000)
                part, n = q.evaluate(INK), q.evaluate(NOW)
                say(0 < part < whole * .8 and n["tag"] == "away", f"{ENG} home {th}: a tap draws it from the start, its tag away ({part} of {whole})")
                q.clock.run_for(40000)
                n = q.evaluate(NOW)
                say(abs(q.evaluate(INK) - whole) < whole * .02 and n["tag"] == "drawn in 32 sec", f"{ENG} home {th}: and rests whole, its tag back ({n['tag']})")
            w, h = rows[0][0].size
            o = Image.new("RGB", ((w + 8) * len(rows[0]), (h + 8) * 2), "white")
            for r, shots in enumerate(rows):
                for k, f in enumerate(shots):
                    o.paste(f, (k * (w + 8), r * (h + 8)))
            o.save(os.path.join(OUT, f"{ENG}-{place}-{th}.png"))
            if os.environ.get("PRINT") and (place == "home" or th == "light"):
                o.thumbnail((2400, 2400))
                raw = io.BytesIO()
                o.save(raw, "JPEG", quality=78)
                t = base64.b64encode(raw.getvalue()).decode()
                print(f"PICTURE {ENG}-{place}-{th}")
                for i in range(0, len(t), 900):
                    print("PIC|" + t[i:i + 900])
                print("ENDPICTURE", flush=True)
            c.close()
    c = b.new_context(viewport={"width": 402, "height": 860}, is_mobile=True, has_touch=True, device_scale_factor=2)
    q = c.new_page()
    q.goto(f"http://127.0.0.1:{srv.server_port}/index.html")
    q.locator("summary").tap()
    q.wait_for_timeout(1500)
    n = q.evaluate("() => [document.querySelectorAll('img').length, [...document.querySelectorAll('img')].filter(i => !i.naturalWidth).map(i => i.src), document.documentElement.scrollWidth - innerWidth, [...document.querySelectorAll('.seg button')].map(b => { const r = document.createRange(); r.selectNodeContents(b); const t = r.getBoundingClientRect(), k = b.getBoundingClientRect(); return Math.round(Math.min(t.left - k.left, k.right - t.right)); })]")
    say(not n[1] and n[2] <= 0 and min(n[3]) >= 8, f"{ENG} the page: {n[0]} pictures, none missing {n[1]}, nothing sideways ({n[2]}), each choice {min(n[3])}px clear of its button")
    b.close()
print("everything as it should be" if not bad else f"{bad} NOT AS IT SHOULD BE")
