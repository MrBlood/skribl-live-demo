"""The empty Pad's page (Dec 30, the owner's pick: "Draw anything" goes to vapour), pressed in another engine: each vapour a third of the way in and at its end, a paper picked while the words are there, a line drawn over them, Done, Undo. Prints what it read, and the pictures."""
import base64, io, json, math, os, pathlib, sys
from PIL import Image
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; TH = sys.argv[1]; errs = []; ims = []; got = {}
INK = "(id) => { const c = document.getElementById(id), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) n += d[i] > 9; return n; }"
with sync_playwright() as pw:
    b = getattr(pw, os.environ.get('ENG', 'webkit')).launch()
    c = b.new_context(color_scheme=TH, viewport={'width': 402, 'height': 720}, is_mobile=True, has_touch=True, device_scale_factor=2); pg = c.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto((HERE / 'page' / 'index.html').as_uri()); pg.wait_for_timeout(500)
    snap = lambda n: ims.append((n, Image.open(io.BytesIO(pg.screenshot())).convert('RGB').resize((402, 720)))); tap = lambda q: pg.locator(q).tap()
    for w in ('mist', 'steam', 'dries'):
        tap(f'[data-way="{w}"]'); pg.wait_for_timeout(300); a = pg.evaluate(INK, 'vap'); pg.wait_for_timeout(1350); snap(w); mid = pg.evaluate(INK, 'vap'); pg.wait_for_timeout(3000); got[w] = [a, mid, pg.evaluate(INK, 'vap')]
    snap('bare'); tap('#over'); pg.wait_for_timeout(200); snap('again'); tap('#fan'); pg.wait_for_timeout(250); tap('#tray [data-paper="#ffffff"]'); pg.wait_for_timeout(250); snap('picked over them'); pg.wait_for_timeout(1500); snap('white')
    r = pg.evaluate("() => { const r = document.getElementById('ink').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    def heart(q):
        a = math.pi * 2 * q; k = min(r[2], r[3]) * .19; return r[0] + r[2] * .5 + k * 1.05 * (16 * math.sin(a) ** 3) / 16, r[1] + r[3] * .45 - k * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 16
    tap('#over'); pg.wait_for_timeout(300); pg.mouse.move(*heart(0)); pg.mouse.down()
    for i in range(1, 50):
        pg.mouse.move(*heart(i / 49)); pg.wait_for_timeout(8)
        if i == 30: snap('drawn over them')
    pg.mouse.up(); pg.wait_for_timeout(400); snap('drawn'); tap('#fin'); pg.wait_for_timeout(400); snap('done'); n = pg.evaluate(INK, 'ink'); tap('#undo'); pg.wait_for_timeout(300); snap('undone')
    fits = pg.evaluate("""() => [...document.querySelectorAll('.ways button, .day, .post, .fin, .sides span, .papers button, #over')].map((e) => [e.textContent.trim().slice(0, 12), Math.round(e.scrollWidth - e.clientWidth)]).filter((v) => v[1] > 0)""")
    print('READ', TH, json.dumps({'words, part way, gone': got, 'the words once a line is begun': pg.evaluate("() => getComputedStyle(document.getElementById('vap')).opacity"), 'heart': n, 'undone': pg.evaluate(INK, 'ink'), 'wide': pg.evaluate("() => [document.documentElement.scrollWidth, innerWidth]"), 'words that do not fit': fits, 'errors': errs}))
    b.close()
out = Image.new('RGB', (4 * 402 + 30, 3 * 720 + 20), (90, 80, 120))
for i, (n, im) in enumerate(ims[:12]): out.paste(im, ((i % 4) * 412, (i // 4) * 730))
o = io.BytesIO(); out.resize((out.width * 2 // 3, out.height * 2 // 3)).save(o, 'JPEG', quality=72); t = base64.b64encode(o.getvalue()).decode()
for i in range(0, len(t), 3000): print(f'PIC {TH} {i // 3000:04d} {t[i:i + 3000]}')
