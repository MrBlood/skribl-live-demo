"""press.py AT WAY DAY OUT [--engine webkit] [--text 124]: the page as it is met, a finger kept on the drawing, and lifted; or a paper of one's own (AT yours)."""
import argparse, functools, http.server, io, json, pathlib, threading, time
from playwright.sync_api import sync_playwright
from PIL import Image
H = pathlib.Path(__file__).parent
ap = argparse.ArgumentParser(); ap.add_argument('at'); ap.add_argument('way'); ap.add_argument('day'); ap.add_argument('out'); ap.add_argument('--engine', default='chromium'); ap.add_argument('--text', default=''); ap.add_argument('--dir', default=str(H / 'page')); ap.add_argument('--desk', action='store_true'); A = ap.parse_args()
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=A.dir)); threading.Thread(target=srv.serve_forever, daemon=True).start(); rows = []
def row(ok, what, more=''): rows.append(ok); print(('ok  ' if ok else 'NOT ') + what, more, flush=True)
with sync_playwright() as pw:
    b = getattr(pw, A.engine).launch(); ctx = b.new_context(**(dict(viewport={'width': 1280, 'height': 860}) if A.desk else dict(viewport={'width': 402, 'height': 760}, is_mobile=True, has_touch=True, device_scale_factor=2))); pg = ctx.new_page(); errs, lost, shots = [], [], []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('response', lambda r: lost.append(r.url[-60:]) if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html?at={A.at}&way={A.way}&day={A.day}' + (f'&text={A.text}' if A.text else '')); pg.wait_for_function("() => document.querySelector('#phone iframe.up') && HEARD.some((m) => m.ready)", timeout=20000)
    z = pg.evaluate("() => [document.documentElement.scrollWidth, innerWidth, [...document.querySelectorAll('#ways button, .say .on p, h1')].every((e) => e.scrollWidth <= e.clientWidth + 1)]"); row(z[0] <= z[1] and z[2], 'the page fits, and its words their buttons', json.dumps(z))
    shot = lambda: shots.append(pg.screenshot())
    chrome = A.engine == 'chromium' and not A.desk; cdp = ctx.new_cdp_session(pg) if chrome else None
    def down(x, y):
        if chrome: cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
        else: pg.mouse.move(x, y); pg.mouse.down()
    def move(x, y):
        if chrome: cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y}]})
        else: pg.mouse.move(x, y)
    def lift():
        if chrome: cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        else: pg.mouse.up()
    F = "document.querySelector('#phone iframe.up')"
    if A.at != 'yours':
        BOX = f"() => {{ const f = {F}, a = f.getBoundingClientRect(), r = f.contentDocument.querySelector('.post-page [data-skribl-inline]').getBoundingClientRect(); return [a.left + r.left, a.top + r.top, r.width, r.height]; }}"
        P = f"() => {F}.contentWindow.H ? {F}.contentWindow.H.p() : -1"
        shot(); t0 = time.time(); most = 0
        while time.time() - t0 < 7: most = max(most, pg.evaluate(P)); pg.wait_for_timeout(60); (most > 200 and pg.evaluate(P) == 0) and pg.wait_for_timeout(10); 
        T = pg.evaluate(f"() => {F}.contentWindow.H.long"); row((0.2 * T if A.way == 'goes' else 90) < most < 0.6 * T and pg.evaluate(P) == 0, 'it does a little of it once by itself, and goes back', f'{most:.0f} of {T}')
        x, y, w, h = pg.evaluate(BOX); rest = shot() or shots[-1]; down(x + w * .55, y + h * .6); 
        for ms in (420, 700, 900, 1700): pg.wait_for_timeout(ms); shot()
        full = pg.evaluate(P); lift(); pg.wait_for_timeout(260); shot(); pg.wait_for_timeout(1700); shot(); back = pg.evaluate(P); row(full >= (T if A.way == 'goes' else 119) and back == 0, 'kept on it, it does it all; lifted, it runs back', json.dumps([full, back]))
        a, c = (Image.open(io.BytesIO(s)).convert('L') for s in (rest, shots[-1])); from PIL import ImageChops; d = ImageChops.difference(a, c); n = sum(d.histogram()[60:]) / (d.width * d.height); row(n < .004, 'and it is the drawing it was', f'{n:.5f}')
        st = pg.evaluate(f"() => {F}.contentDocument.querySelector('.post-page [data-skribl-inline]')._skriblInline.state().state"); (pg.touchscreen.tap if not A.desk else pg.mouse.click)(x + w * .5, y + h * .5); pg.wait_for_timeout(300); st2 = pg.evaluate(f"() => {F}.contentDocument.querySelector('.post-page [data-skribl-inline]')._skriblInline.state().state"); row(st != 'playing' and st2 == 'playing', 'a tap still plays it', f'{st} -> {st2}')
    else:
        R = lambda i: pg.evaluate(f"(i) => {{ const f = {F}, a = f.getBoundingClientRect(), r = f.contentDocument.getElementById(i).getBoundingClientRect(); return [a.left + r.left, a.top + r.top, r.width, r.height]; }}", i)
        def tap(i): x, y, w, h = R(i); (pg.touchscreen.tap if not A.desk else pg.mouse.click)(x + w / 2, y + h / 2); pg.wait_for_timeout(180)
        X, Y, W, HH = R('paper')
        def draw(pts):
            down(X + pts[0][0], Y + pts[0][1]); 
            for a, c in zip(pts, pts[1:]):
                for k in range(1, 7): move(X + a[0] + (c[0] - a[0]) * k / 6, Y + a[1] + (c[1] - a[1]) * k / 6); pg.wait_for_timeout(8)
            lift(); pg.wait_for_timeout(120)
        import math
        shot(); draw([(185 + 90 * math.cos(a / 10 * 2 * math.pi - 1.5), 165 + 90 * math.sin(a / 10 * 2 * math.pi - 1.5)) for a in range(11)]); draw([(152, 140), (152, 158)]); draw([(216, 140), (216, 158)]); draw([(150, 210), (218, 210)]); shot(); tap('next'); shot()
        tap('away'); draw([(140, 210), (230, 210)]); draw([(152, 136), (152, 160)]); tap('away'); draw([(138, 150), (152, 142), (166, 152)]); draw([(146, 200), (166, 222), (200, 222), (222, 198)]); draw([(290, 60), (300, 90), (330, 96), (302, 106), (292, 134), (284, 106), (256, 96), (284, 90), (290, 60)]); shot(); tap('next'); pg.wait_for_timeout(2300); shot()
        down(X + 190, Y + 170); pg.wait_for_timeout(2400); shot(); lift(); pg.wait_for_timeout(1500); shot(); say = pg.evaluate(f"() => {F}.contentDocument.getElementById('say').textContent"); held = pg.evaluate("() => HEARD.filter((m) => m.held !== undefined).map((m) => m.held)"); row(say == 'Keep a finger on it.' and held == [True, False], 'made, and touched', json.dumps([say, held]))
        tap('more'); s2 = pg.evaluate(f"() => {F}.contentDocument.getElementById('say').textContent"); tap('undo'); tap('next'); tap('over'); s3 = pg.evaluate(f"() => [{F}.contentDocument.getElementById('say').textContent, {F}.contentDocument.getElementById('next').disabled]"); row(s2 == 'Now draw what it does.' and s3 == ['Draw something.', True], 'changed, and begun again', json.dumps([s2, s3]))
    w = pg.evaluate("() => window.WRONG || []"); row(not errs and not w and not lost, 'nothing went wrong', json.dumps([errs, w, lost])[:500]); b.close()
ims = [Image.open(io.BytesIO(s)).convert('RGB') for s in shots]; hh = 560; ims = [im.resize((round(im.width * hh / im.height), hh), Image.LANCZOS) for im in ims]; o = Image.new('RGB', (sum(i.width + 6 for i in ims), hh), '#777'); x = 0
for im in ims: o.paste(im, (x, 0)); x += im.width + 6
o.save(A.out); print(f'{sum(rows)}/{len(rows)}')
