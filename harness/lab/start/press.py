"""The empty Pad's page (cal's mock of Dec 30), pressed in another engine: every way, the corner turned, the fan, a heart drawn, Done, Undo. Prints what it read, and the pictures."""
import base64, io, json, math, os, pathlib, sys
from PIL import Image
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; TH = sys.argv[1]; errs = []; ims = []
with sync_playwright() as pw:
    b = getattr(pw, os.environ.get('ENG', 'webkit')).launch()
    c = b.new_context(color_scheme=TH, viewport={'width': 402, 'height': 720}, is_mobile=True, has_touch=True, device_scale_factor=2); pg = c.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto((HERE / 'page' / 'index.html').as_uri()); pg.wait_for_timeout(500)
    snap = lambda n: ims.append((n, Image.open(io.BytesIO(pg.screenshot())).convert('RGB').resize((402, 720))))
    slow = {}
    def tap(q):      # (pressed, and then at rest: how long that took is said)
        pg.locator(q).tap(); t = pg.evaluate("() => new Promise((ok) => { const a = performance.now(); (function look() { const on = document.getAnimations().filter((x) => x.playState === 'running').length; if (!on && performance.now() - a > 60 || performance.now() - a > 4000) ok(Math.round(performance.now() - a)); else setTimeout(look, 30); })(); })"); slow[q] = max(slow.get(q, 0), t)
    for w in ('now', 'paper', 'words', 'corner'): tap(f'[data-way="{w}"]'); pg.wait_for_timeout(600); snap(w)
    tap('#corner'); pg.wait_for_timeout(330); snap('turning'); pg.wait_for_timeout(1200); snap('turned')
    r = pg.evaluate("() => { const r = document.getElementById('ink').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    def heart(q):
        a = math.pi * 2 * q; k = min(r[2], r[3]) * .19; return r[0] + r[2] * .5 + k * 1.05 * (16 * math.sin(a) ** 3) / 16, r[1] + r[3] * .45 - k * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16
    tap('[data-way="paper"]'); pg.wait_for_timeout(300); tap('#fan'); pg.wait_for_timeout(500); snap('fan'); tray = pg.evaluate("() => { const t = document.getElementById('tray'), r = t.getBoundingClientRect(), e = document.elementFromPoint(r.left + 30, r.top + 26), c = getComputedStyle(t); return [c.opacity, c.transform, !!(e && e.closest('#tray')), [r.left, r.top, r.width, r.height].map(Math.round)]; }"); pg.locator('#tray [data-paper="#ffffff"]').tap(); pg.wait_for_timeout(260); snap('picked'); pg.wait_for_timeout(1200); snap('white')
    pg.mouse.move(*heart(0)); pg.mouse.down()
    for i in range(1, 50): pg.mouse.move(*heart(i / 49)); pg.wait_for_timeout(8)
    pg.mouse.up(); pg.wait_for_timeout(400); snap('drawn'); tap('#fin'); pg.wait_for_timeout(400); snap('done'); tap('#undo'); pg.wait_for_timeout(400); snap('undone')
    ink = pg.evaluate("() => { const c = document.getElementById('ink'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) n += d[i] > 9; return n; }")
    tap('#redo'); pg.wait_for_timeout(300)
    back = pg.evaluate("() => { const c = document.getElementById('ink'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) n += d[i] > 9; return n; }")
    fits = pg.evaluate("""() => [...document.querySelectorAll('.ways button, .day, .post, .fin, .sides span, .papers button, #over')].map((e) => [e.textContent.trim().slice(0, 12), Math.round(e.scrollWidth - e.clientWidth)]).filter((v) => v[1] > 0)""")
    print('READ', TH, json.dumps({'wide': pg.evaluate("() => [document.documentElement.scrollWidth, innerWidth]"), 'undone': ink, 'redone': back, 'words that do not fit': fits, 'errors': errs, 'tray': tray, 'ms to rest': slow}))
    b.close()
out = Image.new('RGB', (4 * 402 + 30, 3 * 720 + 20), (90, 80, 120))
for i, (n, im) in enumerate(ims[:12]): out.paste(im, ((i % 4) * 412, (i // 4) * 730))
o = io.BytesIO(); out.resize((out.width * 2 // 3, out.height * 2 // 3)).save(o, 'JPEG', quality=72); t = base64.b64encode(o.getvalue()).decode()
for i in range(0, len(t), 3000): print(f'PIC {TH} {i // 3000:04d} {t[i:i + 3000]}')
