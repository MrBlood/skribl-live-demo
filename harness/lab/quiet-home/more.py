"""The other cards on the page, each pressed: a photo, a Flip, a song, and the whole screen and back."""
import functools, http.server, io, json, sys, threading
from playwright.sync_api import sync_playwright
from PIL import Image
S = "/tmp/claude-0/s/687834978695/scratchpad/"
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=S + "qpage")); threading.Thread(target=srv.serve_forever, daemon=True).start(); ims = []
way, day = (sys.argv[1:] + ["under", "light"][len(sys.argv) - 1:])[:2]
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_context(viewport={"width": 402, "height": 720}, is_mobile=True, has_touch=True, device_scale_factor=2).new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:200])); pg.goto(f"http://127.0.0.1:{srv.server_port}/index.html?way={way}&day={day}"); pg.wait_for_function("(w) => window.SHOWN === w", arg=way); pg.wait_for_timeout(1900)
    f = next(f for f in pg.frames if f.url.endswith(f"/{way}.html")); off = pg.evaluate("() => document.getElementById('stage').getBoundingClientRect().top"); shot = lambda: ims.append(Image.open(io.BytesIO(pg.screenshot())).convert("RGB"))
    for n in (2, 4, 5, 6):
        E = f"document.querySelectorAll('.post-card .skribl-inline[data-skribl-id]')[{n}]"; f.evaluate(f"() => {E}.scrollIntoView({{ block: 'end', behavior: 'instant' }})"); f.evaluate("() => { const p = [document.scrollingElement, ...document.querySelectorAll('*')].find((e) => e.scrollHeight > e.clientHeight + 300 && /auto|scroll/.test(getComputedStyle(e).overflowY)) || document.scrollingElement; p.scrollTop += 190; }"); pg.wait_for_timeout(500)
        r = f.evaluate(f"() => {{ const r = {E}.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }}"); pg.touchscreen.tap(r[0] + r[2] * .5, off + max(60, r[1] + r[3] * .5)); pg.wait_for_timeout(1700); f.evaluate(f"() => {{ const p = {E}._skriblInline; p.seek(p.state().totalMs * .6); p.play(); }}"); pg.wait_for_timeout(700); shot(); f.evaluate(f"() => {E}._skriblInline.pause()"); pg.wait_for_timeout(500); shot()
    q = f.evaluate(f"() => {{ const r = {E}.closest('.post-card').querySelector('.qc-full').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }}"); pg.touchscreen.tap(q[0], off + q[1]); pg.wait_for_timeout(1500); shot(); print("full:", f.evaluate(f"() => {E}.className"))
    x = f.evaluate("() => { const e = document.elementFromPoint(innerWidth - 32, 36).closest('button'); return e && [innerWidth - 32, 36, e.className, e.getAttribute('aria-label')]; }"); print("x", x); x and pg.touchscreen.tap(x[0], off + x[1]); pg.wait_for_timeout(1300); shot(); print("back:", f.evaluate(f"() => [{E}.className, {E}._skriblInline.state()]"))
    pg.touchscreen.tap(r[0] + r[2] * .5, off + 300); pg.wait_for_timeout(1000); shot(); print("errors", errs, pg.evaluate("() => window.WRONG || []")); b.close()
    k = 300 / ims[0].width; ims = [i.resize((300, round(i.height * k))) for i in ims]; o = Image.new("RGB", (6 * 306, -(-len(ims) // 6) * (ims[0].height + 6)), "#777")
    for i, im in enumerate(ims): o.paste(im, (i % 6 * 306, i // 6 * (im.height + 6)))
    o.save(S + f"qmore_{way}_{day}.png")
