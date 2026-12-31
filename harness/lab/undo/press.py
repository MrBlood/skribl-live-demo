"""Undo, three ways (Dec 31), pressed in an engine: each way a moment into an undo and a redo, a finger kept on Undo and on Redo, a line drawn, rubbed out and undone, New day and night. Prints what it read, and the pictures."""
import base64, io, json, math, os, pathlib, sys
from PIL import Image
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; TH = sys.argv[1]; errs = []; ims = []; got = {}
INK = "() => { const c = document.getElementById('ink'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) n += d[i] > 9; return n; }"
# every frame of a press: how many of the overlay's dots are on the paper, and how long the frame was
WATCH = """(way) => new Promise((done) => { const out = [], ink = document.getElementById('ink'); let t0 = 0, last = 0; document.getElementById(way).click(); requestAnimationFrame(function f(t) { t0 = t0 || t; out.push([Math.round(t - t0), document.querySelectorAll('.take-back').length, last ? Math.round(t - last) : 0]); last = t; if (t - t0 < 900) requestAnimationFrame(f); else done({ gone: out.find((q) => !q[1] && q[0] > 60)?.[0], frames: out.length, longest: Math.max(...out.map((q) => q[2])) }); }); })"""
with sync_playwright() as pw:
    eng = os.environ.get('ENG', 'webkit'); b = getattr(pw, eng).launch()
    c = b.new_context(color_scheme=TH, viewport={'width': 402, 'height': 720}, is_mobile=True, has_touch=True, device_scale_factor=2); pg = c.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto((HERE / 'page' / 'index.html').as_uri()); pg.wait_for_timeout(500)
    snap = lambda n: ims.append((n, Image.open(io.BytesIO(pg.screenshot())).convert('RGB').resize((402, 720)))); tap = lambda q: pg.locator(q).tap(); whole = pg.evaluate(INK); snap('as it opens')
    def held(q, ms):
        x = pg.locator(q).bounding_box(); pg.mouse.move(x['x'] + 20, x['y'] + 20); pg.mouse.down(); pg.wait_for_timeout(ms); n = pg.evaluate("() => document.getElementById('undo').disabled"); pg.mouse.up(); return n
    for w in ('now', 'back', 'lift', 'mist'):
        tap(f'[data-way="{w}"]'); pg.wait_for_timeout(120)
        for _ in range(6): pg.evaluate("() => document.getElementById('undo').click()"); pg.wait_for_timeout(60)
        pg.wait_for_timeout(700); r = {'undo': pg.evaluate(WATCH, 'undo'), 'tail gone': pg.evaluate(INK), 'redo': pg.evaluate(WATCH, 'redo')}; r['tail back'] = pg.evaluate(INK)
        pg.evaluate("() => document.getElementById('undo').click()"); pg.wait_for_timeout(80 if w != 'mist' else 170); snap(w + ', undo'); pg.wait_for_timeout(600); pg.evaluate("() => document.getElementById('redo').click()"); pg.wait_for_timeout(80 if w != 'mist' else 200); snap(w + ', redo'); pg.wait_for_timeout(600); got[w] = r
    tap('[data-way="back"]'); pg.wait_for_timeout(200); a = pg.evaluate(INK); held('#undo', 1500); mid = pg.evaluate(INK); snap('held, part way'); held('#undo', 5200); pg.wait_for_timeout(400); none = pg.evaluate(INK); held('#redo', 6000); pg.wait_for_timeout(500); back = pg.evaluate(INK); got['held'] = [a, mid, none, back]; snap('held, and back')
    b0 = pg.locator('#ink').bounding_box(); q = lambda x, y: (b0['x'] + b0['width'] * x, b0['y'] + b0['height'] * y)
    pg.mouse.move(*q(.1, .9)); pg.mouse.down(); [pg.mouse.move(*q(.1 + .8 * i / 24, .9 - .12 * math.sin(i / 24 * 6.28))) for i in range(25)]; pg.mouse.up(); n1 = pg.evaluate(INK)
    tap('#eraser'); pg.mouse.move(*q(.12, .45)); pg.mouse.down(); [pg.mouse.move(*q(.12 + .76 * i / 24, .45)) for i in range(25)]; pg.mouse.up(); n2 = pg.evaluate(INK); snap('rubbed out')
    r = pg.evaluate(WATCH, 'undo'); n3 = pg.evaluate(INK); pg.evaluate("() => document.getElementById('undo').click()"); pg.wait_for_timeout(500); got['drawn, rubbed out, undone, undone'] = [n1, n2, n3, pg.evaluate(INK), r]
    tap('#day'); pg.wait_for_timeout(300); snap('the other light'); tap('#over'); pg.wait_for_timeout(300)
    print('READ', eng, TH, json.dumps({'whole': whole, **got, 'again': pg.evaluate(INK), 'left over': pg.evaluate("() => document.querySelectorAll('.take-back').length"), 'wide': pg.evaluate("() => [document.documentElement.scrollWidth, innerWidth, document.documentElement.scrollHeight, innerHeight]"), 'undo in view': pg.evaluate("() => Math.round(document.getElementById('undo').getBoundingClientRect().bottom)"), 'words that do not fit': pg.evaluate("""() => [...document.querySelectorAll('.ways button, .day, #over')].map((e) => [e.textContent.trim().slice(0, 12), Math.round(e.scrollWidth - e.clientWidth)]).filter((v) => v[1] > 0)"""), 'errors': errs}))
    b.close()
out = Image.new('RGB', (5 * 402 + 40, 3 * 720 + 20), (90, 80, 120))
for i, (n, im) in enumerate(ims[:15]): out.paste(im, ((i % 5) * 412, (i // 5) * 730))
if os.environ.get('SAVE'): out.save(os.environ['SAVE'])
else:
    o = io.BytesIO(); out.resize((out.width * 2 // 3, out.height * 2 // 3)).save(o, 'JPEG', quality=72); t = base64.b64encode(o.getvalue()).decode()
    for i in range(0, len(t), 3000): print(f'PIC {TH} {i // 3000:04d} {t[i:i + 3000]}')
