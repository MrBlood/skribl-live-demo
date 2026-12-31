"""press.py WAY DAY OUT [--ten] [--engine webkit] [--text 124] [--dir page]: the page as it is met."""
import argparse, functools, http.server, json, pathlib, sys, threading, time
from playwright.sync_api import sync_playwright
H = pathlib.Path(__file__).parent
ap = argparse.ArgumentParser(); ap.add_argument('way'); ap.add_argument('day'); ap.add_argument('out'); ap.add_argument('--ten', action='store_true'); ap.add_argument('--engine', default='chromium'); ap.add_argument('--text', default=''); ap.add_argument('--dir', default=str(H / 'page')); A = ap.parse_args()
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=A.dir)); threading.Thread(target=srv.serve_forever, daemon=True).start()
rows = []; 
def row(ok, what, more=''): rows.append(ok); print(('ok  ' if ok else 'NOT ') + what, more, flush=True)
with sync_playwright() as pw:
    b = getattr(pw, A.engine).launch(); ctx = b.new_context(viewport={'width': 402, 'height': 760}, is_mobile=True, has_touch=True, device_scale_factor=2); pg = ctx.new_page(); errs, lost = [], []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('response', lambda r: lost.append(r.url[-60:]) if r.status >= 400 else None)
    pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html?way={A.way}&day={A.day}' + (f'&text={A.text}' if A.text else ''))
    pg.wait_for_function("() => document.querySelector('#phone iframe.up')", timeout=20000); pg.wait_for_timeout(900)
    LIVE = "(() => { const f = document.querySelector('#phone iframe.up'), d = f.contentDocument, n = d.querySelector('.post-page .skribl-name'); return { f, d, n, el: n.nextElementSibling }; })()"
    z = pg.evaluate("() => [document.documentElement.scrollWidth, innerWidth, [...document.querySelectorAll('#ways button, .ten, .again, .say .on p')].map((e) => [e.textContent.trim().slice(0, 24), e.scrollWidth <= e.clientWidth + 1])]")
    row(z[0] <= z[1] and all(q[1] for q in z[2]), 'the page fits the phone, and its words their buttons', json.dumps(z[:2]))
    if not A.ten:
        shots = [pg.screenshot()]
        r = pg.evaluate(f"() => {{ const L = {LIVE}, a = L.f.getBoundingClientRect(), r = L.n.querySelector('svg').getBoundingClientRect(); return [a.left + r.left + r.width / 2, a.top + r.top + r.height / 2]; }}")
        if r[1] > 740: pg.evaluate("(y) => scrollBy(0, y)", r[1] - 500); r[1] -= r[1] - 500 if False else 0; r = pg.evaluate(f"() => {{ const L = {LIVE}, a = L.f.getBoundingClientRect(), r = L.n.querySelector('svg').getBoundingClientRect(); return [a.left + r.left + r.width / 2, a.top + r.top + r.height / 2]; }}")
        pg.touchscreen.tap(*r); t = time.time()
        for ms in (350, 900, 900, 1300): pg.wait_for_timeout(ms); shots.append(pg.screenshot())
        pg.wait_for_function(f"() => {{ const L = {LIVE}; return L.n._two.side() === 'bloob' && !L.el.querySelector('.skribl-lift'); }}", timeout=20000); row(True, 'touched on the name, its words are written', f'{time.time() - t:.1f} s'); shots.append(pg.screenshot())
        pg.touchscreen.tap(*r); pg.wait_for_function(f"() => {{ const L = {LIVE}; return L.n._two.side() === 'skribl' && !L.el.querySelector('.skribl-lift'); }}", timeout=20000); row(True, 'and touched again, the drawing')
        from PIL import Image; import io
        ims = [Image.open(io.BytesIO(s)).convert('RGB').resize((402, 760)) for s in shots]; o = Image.new('RGB', (len(ims) * 410, 760), '#777')
        for i, im in enumerate(ims): o.paste(im, (i * 410, 0))
        o.save(A.out)
    else:
        from PIL import Image; import io
        pg.locator('#ten').tap(); t = time.time(); seen, shots = [], []
        while time.time() - t < 100:
            s = pg.evaluate("() => [document.getElementById('ten').textContent, document.querySelectorAll('#phone iframe').length, window.TENS || 0]")
            if not seen or seen[-1][1] != s[0]: seen.append([round(time.time() - t, 1), s[0], s[1]]); pg.wait_for_timeout(2300) ; shots.append(pg.screenshot())
            if s[2]: break
            pg.wait_for_timeout(120)
        row(len(seen) >= 10 and s[2] == 1, 'ten in a row, to the end', json.dumps(seen)); row(max(q[2] for q in seen) <= 3, '...never more than three pages at once')
        ims = [Image.open(io.BytesIO(s)).convert('RGB').resize((301, 570)) for s in shots[:10]]; o = Image.new('RGB', (5 * 306, 2 * 576), '#777')
        for i, im in enumerate(ims): o.paste(im, (i % 5 * 306, i // 5 * 576))
        o.save(A.out)
    w = pg.evaluate("() => window.WRONG || []"); row(not errs and not w and not lost, 'nothing went wrong', json.dumps([errs, w, lost])[:400]); b.close()
print(f'{sum(rows)}/{len(rows)}')
