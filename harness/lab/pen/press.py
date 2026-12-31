"""The page, pressed as somebody would: press.py OUT.png light|dark [H]"""
import base64, functools, http.server, io, json, os, pathlib, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; PAGE = HERE / "page"; TH = sys.argv[2] if len(sys.argv) > 2 else 'light'; H = int(sys.argv[3]) if len(sys.argv) > 3 else 812; errs, ims, rows = [], [], []
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=str(PAGE))); threading.Thread(target=srv.serve_forever, daemon=True).start()
def row(n, ok, more=''): rows.append(ok); print(('ok ' if ok else 'NOT') + ' ' + n, more, flush=True)
IN = "(js) => { const f = document.querySelector('#phone iframe:last-of-type'), w = f.contentWindow, d = f.contentDocument, n = d.querySelector('.post-page .skribl-name'), E = n && n.nextElementSibling, L = E && E._skriblInline; return new w.Function('n', 'E', 'L', 'd', 'w', 'return (' + js + ')')(n, E, L, d, w); }"
with sync_playwright() as pw:
    eng = os.environ.get('ENG', 'chromium'); b = getattr(pw, eng).launch(); c = b.new_context(color_scheme=TH, viewport={'width': 402, 'height': H}, is_mobile=True, has_touch=True, device_scale_factor=2) if eng != 'firefox' else b.new_context(viewport={'width': 402, 'height': H}); pg = c.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' else None)
    q = lambda js: pg.evaluate(IN, js)
    def until(js, ms=15000):
        for _ in range(ms // 60):
            try:
                if q(js): return True
            except Exception: pass
            pg.wait_for_timeout(60)
        return False
    snap = lambda n: ims.append((n, Image.open(io.BytesIO(pg.screenshot())).convert('RGB').resize((402, H))))
    def name():
        r = q("(() => { const r = n.querySelector('svg').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()"); f = pg.locator('#phone iframe').last.bounding_box(); pg.touchscreen.tap(f['x'] + r[0], f['y'] + r[1])
    PART = os.environ.get('PART', '1'); PEN = "!!d.querySelector('.skribl-pen')"
    pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html')
    if PART == '1':
        row('it opens on the pen going on, playing', until("L.state().state === 'playing'")); snap('opens'); pg.wait_for_timeout(1500); snap('its last lines')
        row('...it signs, and goes on by itself, and a pen does it', until("E.classList.contains('is-worded') && " + PEN, 9000)); snap('gone on'); pg.wait_for_timeout(2200); snap('writing')
        row('...and lands on the words', until("n._two.side() === 'bloob' && !E.querySelector('.skribl-lift')")); snap('written'); row('...no pen is left', q("d.querySelectorAll('.skribl-pen').length") == 0)
        bar = q("(() => { const r = d.querySelector('.skribl-inline-line .skribl-inline-scrub').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()"); f = pg.locator('#phone iframe').last.bounding_box()
        at = lambda s: (f['x'] + bar[0] + bar[2] * s, f['y'] + bar[1] + bar[3] / 2)
        def drag(a, z):
            x, y = at(a); pg.mouse.move(x, y); pg.mouse.down()
            for i in range(1, 13): pg.mouse.move(at(a + (z - a) * i / 12)[0], y); pg.wait_for_timeout(16)
            got = q("[n._two.side(), !!E.querySelector('.skribl-lift') && !!d.querySelector('.skribl-pen'), Math.round(L.state().elapsedMs)]"); snap(f'slid to {z}'); pg.mouse.up(); return got
        g = drag(.98, .9); row('slid back into the words, they are held there', g[1], json.dumps(g)); row('...and let go, it goes on', until("n._two.side() === 'bloob' && !E.querySelector('.skribl-lift')"))
        g = drag(.98, .3); row('slid on into the drawing, it is the drawing at that moment', not g[1] and 0 < g[2] < q('L.state().totalMs'), json.dumps(g)); pg.wait_for_timeout(400); snap('let go there')
    if PART in '234':
        w = {'2': 'nib', '3': 'dot', '4': 'now'}[PART]; until("L && L.state().state === 'playing'")
        pg.locator(f'[data-way={w}]').tap(); pg.wait_for_timeout(300); row(w + ': at rest, its name there', until("n && n._two && !n.hidden && L.state().loaded && L.state().state !== 'playing'")); pg.wait_for_timeout(700); snap(w + ', at rest')
        name(); row(w + ': touched, it goes' + ('' if w == 'now' else ', and a pen does it'), until("!!E.querySelector('.skribl-lift') && " + PEN + " === " + ('false' if w == 'now' else 'true'), 5000)); pg.wait_for_timeout(500 if w == 'now' else 2300); snap(w); row(w + ': the words', until("n._two.side() === 'bloob' && !E.querySelector('.skribl-lift')")); pg.wait_for_timeout(300); snap(w + ', written')
        name(); row(w + ': touched again, the drawing', until("n._two.side() === 'skribl' && !E.querySelector('.skribl-lift')")); pg.wait_for_timeout(250)
    if PART in '567':
        p = {'5': 'jelly', '6': 'coffee', '7': 'kite'}[PART]; until("L && L.state().state === 'playing'")
        pg.locator(f'[data-at={p}]').tap(); pg.wait_for_timeout(300); row(p + ': it plays', until("L && L.state().state === 'playing'")); row(p + ': and goes on', until("E.classList.contains('is-worded') && " + PEN, 16000)); pg.wait_for_timeout(1900); snap(p)
        pg.locator('#day').tap(); pg.wait_for_timeout(300); row('the other light', until("L && L.state().state === 'playing'")); pg.wait_for_timeout(900); snap('the other light')
    row('nothing is wider than the phone', pg.evaluate("() => document.documentElement.scrollWidth <= innerWidth")); row('no error', not errs, '; '.join(errs)[:600]); b.close()
print(f'{sum(rows)}/{len(rows)}'); C = 6; R = (len(ims) + C - 1) // C; out = Image.new('RGB', (C * 412, R * (H + 10)), (90, 80, 120)); [out.paste(im, (i % C * 412, i // C * (H + 10))) for i, (n, im) in enumerate(ims)]; out = out.resize((out.width * 2 // 3, out.height * 2 // 3), Image.LANCZOS); out.save(sys.argv[1]); print([n for n, _ in ims], out.size)
if os.environ.get('PIC'):
    o = io.BytesIO(); out.save(o, 'JPEG', quality=74); t = base64.b64encode(o.getvalue()).decode(); [print(f'PIC {eng}{TH} {i // 3000:04d} {t[i:i + 3000]}') for i in range(0, len(t), 3000)]
sys.exit(0 if all(rows) else 1)
