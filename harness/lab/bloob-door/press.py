"""The page "A Bloob's door, and its paper", every button pressed: press.py chromium|webkit. Words in their places, nothing wider than the phone, each film and picture there."""
import base64, functools, http.server, io, pathlib, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright
ENG = sys.argv[1] if len(sys.argv) > 1 else "webkit"; HERE = pathlib.Path(__file__).parent / "page"; bad = []
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(HERE))); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f"http://127.0.0.1:{srv.server_port}/index.html"
def check(name, ok, more=""): print(f"  [{'PASS' if ok else 'FAIL'}] {name}  — {more}", flush=True); bad.append(name) if not ok else None
SEE = """() => ({ wide: document.documentElement.scrollWidth, room: innerWidth, out: [...document.querySelectorAll('button, h1, h2, p')].filter(e => e.getClientRects().length && e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.trim().slice(0, 40)),
  tall: [...document.querySelectorAll('.seg button')].filter(e => e.getClientRects().length && e.scrollHeight > e.clientHeight + 1).map(e => e.textContent), boxes: [...document.querySelectorAll('[data-box]')].map(b => { const v = b.firstElementChild, r = b.getBoundingClientRect(); return [b.dataset.u, v.tagName, v.tagName === 'IMG' ? v.naturalWidth > 0 : [v.readyState, v.videoWidth, v.controls, !!v.error], Math.round(r.width), Math.round(r.height)]; }) })"""
with sync_playwright() as p:
    b = getattr(p, ENG).launch()
    for where, opt in (("a phone", dict(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True, device_scale_factor=2)), ("a computer", dict(viewport={"width": 1280, "height": 800}))):
        for day in ("light", "dark"):
            c = b.new_context(**opt); pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(U + f"?day={day}&text=124"); pg.wait_for_timeout(1500)
            for w in ("phone", "desk"):
                pg.click(f"[data-w={w}]"); pg.wait_for_timeout(700)
                for s, v in (("door", "now"), ("door", "new"), ("pick", "b"), ("pick", "a"), ("start", "b"), ("start", "a")):
                    pg.click(f"[data-set={s}] [data-v={v}]"); pg.wait_for_timeout(500); on = pg.evaluate("([s, v]) => document.querySelector(`[data-set=${s}] [data-v=${v}]`).getAttribute('aria-pressed')", [s, v]); g = pg.evaluate(SEE)
                    if on != "true" or g["wide"] > g["room"] or g["out"] or g["tall"] or any(x[1] == "IMG" and not x[2] for x in g["boxes"]): check(f"{where}, {day}, {w}: {s} {v}", False, str(g)[:600])
            g = pg.evaluate(SEE); check(f"{where}, {day}: every button pressed, words in their places, every picture there", not errs and g["wide"] <= g["room"], f"{[x[2] for x in g['boxes']]} {errs[:2]}")
            if where == "a phone":
                pg.evaluate("() => scrollTo(0, 0)"); pg.wait_for_timeout(300); im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB"); im.thumbnail((603, 1300)); o = io.BytesIO(); im.save(o, "JPEG", quality=70); t = base64.b64encode(o.getvalue()).decode(); print(f"PICTURE {ENG}-{day}"); [print("PIC|" + t[k:k + 3000]) for k in range(0, len(t), 3000)]; print("ENDPICTURE", flush=True)
            c.close()
    b.close()
print("FAILURES: " + ", ".join(bad) if bad else "all pressed"); sys.exit(1 if bad else 0)
