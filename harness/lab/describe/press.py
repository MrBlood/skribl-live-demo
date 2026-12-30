"""The page "Describe a drawing", pressed in WebKit: each button plays its clip to its end, the words change with it, the row slides, nothing runs off the side. ENG=webkit|chromium."""
import base64, functools, http.server, io, os, sys, threading, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image
H = pathlib.Path(__file__).resolve().parent / "page"
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(H))); threading.Thread(target=srv.serve_forever, daemon=True).start()
bad = 0
def row(ok, what, more=""):
    global bad; bad += not ok; print(("ok  " if ok else "RED ") + what + ("  " + str(more) if more else ""), flush=True)
with sync_playwright() as pw:
    b = getattr(pw, os.environ.get("ENG", "webkit")).launch(); pics = []
    for dark, big in ((False, False), (True, True)):
        c = b.new_context(viewport={"width": 402, "height": 700}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme="dark" if dark else "light"); p = c.new_page(); errs = []
        p.on("pageerror", lambda e: errs.append(str(e))); p.on("requestfailed", lambda r: errs.append(r.url)); p.goto(f"http://127.0.0.1:{srv.server_port}/"); p.wait_for_load_state("networkidle")
        if big: p.evaluate("() => { document.documentElement.style.webkitTextSizeAdjust = document.body.style.webkitTextSizeAdjust = '124%'; }")
        for k, secs, says in (("hearToday", 3.74, "Play Theo"), ("hearWords", 11.47, "A cat sitting"), ("hearEmpty", 6.08, "Theo’s drawing, in black")):
            p.locator("#" + k).tap(); p.wait_for_timeout(900); on = p.evaluate("(k) => document.getElementById(k).classList.contains('is-on')", k); strip = p.evaluate("() => document.getElementById('strip').textContent")
            if k == "hearWords": pics.append(p.screenshot())
            t = 0.9
            while p.evaluate("(k) => document.getElementById(k).classList.contains('is-on')", k) and t < secs + 6: p.wait_for_timeout(200); t += .2
            row(on and strip.startswith(says) and secs - 1.2 < t < secs + 4, f"{k}: pressed, it plays to its end and says so", [on, round(t, 1), secs, strip[:30]])
        p.locator("#hearWords").tap(); p.wait_for_timeout(500); p.locator("#hearWords").tap(); p.wait_for_timeout(300); row(not p.evaluate("() => document.querySelectorAll('.is-on').length"), "pressed again, it stops")
        p.evaluate("() => document.querySelector('#light').scrollIntoView({ block: 'start' })"); p.wait_for_timeout(400); pics.append(p.screenshot())
        p.evaluate("() => { document.querySelector('#light').scrollLeft = 330; }"); p.wait_for_timeout(900); row(260 < p.evaluate("() => document.querySelector('#light').scrollLeft") < 420, "the row slides and rests on the next one", p.evaluate("() => document.querySelector('#light').scrollLeft")); pics.append(p.screenshot())
        w = p.evaluate("() => [document.documentElement.scrollWidth, innerWidth]"); row(w[0] <= w[1] and not errs, "nothing off the side, no error, every file there", [w, errs[:3]]); c.close()
    b.close()
ims = [Image.open(io.BytesIO(x)).convert("RGB") for x in pics]; ims = [m.resize((402, 700)) for m in ims]; s = Image.new("RGB", (410 * len(ims) - 8, 700), "#777"); [s.paste(m, (410 * i, 0)) for i, m in enumerate(ims)]
o = io.BytesIO(); s.save(o, "JPEG", quality=80); t = base64.b64encode(o.getvalue()).decode(); print("PICTURE describe"); [print("PIC|" + t[k:k + 3000]) for k in range(0, len(t), 3000)]; print("ENDPICTURE")
print("RED ROWS:", bad); sys.exit(1 if bad else 0)
