"""press.py [chromium|webkit] [light|dark] [phone|desk] [OUT]: the page as it is met, each way pressed as a finger does it"""
import functools, http.server, io, json, os, pathlib, sys, threading, time
from playwright.sync_api import sync_playwright
from PIL import Image
H = pathlib.Path(__file__).parent; ENG, DAY, DEV = (sys.argv[1:4] + ["chromium", "light", "phone"][len(sys.argv) - 1:])[:3]; OUT = sys.argv[4] if len(sys.argv) > 4 else ""; PAGE = os.environ.get("PAGE", str(H / "page"))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=PAGE)); threading.Thread(target=srv.serve_forever, daemon=True).start(); rows = []
def row(ok, what, more=""): rows.append(bool(ok)); print(("ok  " if ok else "NOT ") + what, more, flush=True)
with sync_playwright() as pw:
    b = getattr(pw, ENG).launch(); kw = dict(viewport={"width": 402, "height": 720}, is_mobile=True, has_touch=True, device_scale_factor=2) if DEV == "phone" else dict(viewport={"width": 1440, "height": 800}, device_scale_factor=1.25)
    pg = b.new_context(**kw).new_page(); errs, lost = [], []; pg.on("pageerror", lambda e: errs.append(str(e)[:200])); pg.on("response", lambda r: lost.append(r.url[-70:]) if r.status >= 400 else None); ims = []
    pg.goto(f"http://127.0.0.1:{srv.server_port}/index.html?way=now&day={DAY}" + (f"&text={os.environ['TEXT']}" if os.environ.get("TEXT") else "")); tap = pg.touchscreen.tap if DEV == "phone" else pg.mouse.click
    z = pg.evaluate("() => [document.documentElement.scrollWidth <= innerWidth, [...document.querySelectorAll('.ways button, #say p')].map((e) => [e.textContent.slice(0, 20), e.scrollWidth <= e.clientWidth + 1, Math.round(e.getBoundingClientRect().height)]), document.querySelector('header').offsetHeight]"); row(z[0] and all(q[1] for q in z[1]) and max(q[2] for q in z[1]) < 46, "the page fits, and its words their buttons, on one line", json.dumps(z))
    fr = lambda w: next(f for f in pg.frames if f.url.endswith("/" + w + ".html"))
    def shot(): ims.append(Image.open(io.BytesIO(pg.screenshot())).convert("RGB"))
    for w in ("now", "under", "on"):
        if w != "now": pg.locator(f"[data-way={w}]").click()
        pg.wait_for_function("(w) => window.SHOWN === w", arg=w, timeout=20000); pg.wait_for_timeout(1900 if w == "now" else 1500); f = fr(w); n = 1
        E = f"document.querySelectorAll('.post-card .skribl-inline[data-skribl-id]')[{n}]"
        f.evaluate(f"() => {E}.scrollIntoView({{ block: 'center', behavior: 'instant' }})"); pg.wait_for_timeout(500); off = pg.evaluate("() => document.getElementById('stage').getBoundingClientRect().top")
        r = f.evaluate(f"() => {{ const r = {E}.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }}"); tall = f"() => {E}.closest('.post-card').getBoundingClientRect().height"; h0 = f.evaluate(tall); shot()
        tap(r[0] + r[2] * .5, off + r[1] + r[3] * .3); f.wait_for_function(f"() => {E}.classList.contains('is-playing')", timeout=15000); pg.wait_for_timeout(1400); f.evaluate(f"() => {{ const p = {E}._skriblInline; p.seek(p.state().totalMs * .5); p.play(); }}"); pg.wait_for_timeout(500)
        if DEV == "desk": pg.mouse.move(3, 400); pg.wait_for_timeout(400)
        shot(); h1 = f.evaluate(tall)
        row(f.evaluate("() => { const a = document.activeElement; return !a || a === document.body || !a.closest('.own-foot'); }"), f"{w}: nothing on it is picked by itself")
        L = f.evaluate(f"() => {{ const c = {E}.closest('.post-card'), l = [...c.querySelectorAll('.own-line, .skribl-inline-scrub')].find((e) => e.getClientRects().length && e.getBoundingClientRect().height); if (!l) return null; const q = l.getBoundingClientRect(), r = {E}.getBoundingClientRect(), ok = (x, y) => {{ const e = document.elementFromPoint(x, y); return !!e && (e === l || l.contains(e)); }}; return [.2, .5, .8].map((u) => {{ let n = 0; for (let y = q.top - 40; y < q.bottom + 40; y++) n += ok(q.left + q.width * u, y); return n; }}).concat(Math.round(q.width), Math.round(r.bottom)); }}")
        row(L and min(L[:3]) >= (44 if w != "on" else 30), f"{w}: a finger has room on the line", json.dumps(L)); row((h1 - h0 > 60) if w == "now" else (40 <= h1 - h0 <= 56) if w == "under" else abs(h1 - h0) < 1, f"{w}: how much the card grows as it is pressed", f"{h1 - h0:.0f}px")
        if w != "now":
            # a finger drawn along it
            q = f.evaluate(f"() => {{ const r = {E}.closest('.post-card').querySelector('.own-line').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }}"); y = off + (r[1] + r[3] + 9 if w == "under" else r[1] + r[3] - 14); s0 = f.evaluate(f"() => {E}._skriblInline.state().elapsedMs / {E}._skriblInline.state().totalMs")
            if ENG == "chromium" and DEV == "phone":
                c = pg.context.new_cdp_session(pg); T = lambda k, *p: c.send("Input.dispatchTouchEvent", {"type": k, "touchPoints": [{"x": x_, "y": y_} for x_, y_ in p]}); T("touchStart", (q[0] + q[2] * .5, y)); [T("touchMove", (q[0] + q[2] * (.5 + .03 * k), y)) or pg.wait_for_timeout(16) for k in range(1, 12)]; pg.wait_for_timeout(250); shot(); T("touchEnd"); pg.wait_for_timeout(500)
            else:
                pg.mouse.move(q[0] + q[2] * .5, y); pg.mouse.down(); [pg.mouse.move(q[0] + q[2] * (.5 + .03 * k), y) or pg.wait_for_timeout(16) for k in range(1, 12)]; pg.wait_for_timeout(250); shot(); pg.mouse.up(); pg.wait_for_timeout(500)
            s1 = f.evaluate(f"() => {E}._skriblInline.state().elapsedMs / {E}._skriblInline.state().totalMs"); row(.7 < s1 < .97, f"{w}: a finger drawn along it takes the drawing with it", f"{s0:.2f} to {s1:.2f}")
        f.evaluate(f"() => {{ const p = {E}._skriblInline; p.pause(); }}"); pg.wait_for_timeout(500); shot()
        f.evaluate(f"() => {{ const p = {E}._skriblInline; p.seek(p.state().totalMs - 250); p.play(); }}"); pg.wait_for_timeout(1700); shot(); row(f.evaluate(tall) == h1, f"{w}: nothing moves by itself at the end")
    w = pg.evaluate("() => window.WRONG || []"); lost = [x for x in lost if "favicon" not in x]; row(not errs and not w and not lost, "nothing went wrong", json.dumps([errs, w, lost])[:500]); b.close()
if OUT:
    k = 300 / ims[0].width if DEV == "phone" else 620 / ims[0].width; ims = [i.resize((round(i.width * k), round(i.height * k))) for i in ims]; cols = 7 if DEV == "phone" else 3; o = Image.new("RGB", (cols * (ims[0].width + 6), -(-len(ims) // cols) * (ims[0].height + 6)), "#777")
    for i, im in enumerate(ims): o.paste(im, (i % cols * (im.width + 6), i // cols * (im.height + 6)))
    o.save(OUT)
print(f"{sum(rows)}/{len(rows)}"); sys.exit(0 if all(rows) else 1)
