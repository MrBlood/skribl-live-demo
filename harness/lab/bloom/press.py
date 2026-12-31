"""A color picker that blooms (Dec 31), pressed in an engine: the flower opened, slid over, taken from light to dark and folded; the shades; Blossom; a line drawn with each; day and night. Prints what it read, and the pictures."""
import base64, io, json, math, os, pathlib, sys
from PIL import Image
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; TH = sys.argv[1]; errs = []; ims = []; got = {}
INK = "() => { const c = document.getElementById('ink'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; const s = {}; for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 250) { n++; const k = '#' + [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join(''); s[k] = (s[k] || 0) + 1; } return [n, Object.entries(s).sort((a, b) => b[1] - a[1]).slice(0, 4).map((v) => v[0])]; }"
FRAMES = "() => new Promise((done) => { const out = []; let last = performance.now(); requestAnimationFrame(function f(t) { out.push(Math.round(t - last)); last = t; if (out.length < 50) requestAnimationFrame(f); else done([Math.max(...out.slice(2)), out.slice(2).sort((a, b) => a - b)[24]]); }); })"
with sync_playwright() as pw:
    eng = os.environ.get('ENG', 'webkit'); b = getattr(pw, eng).launch(); c = b.new_context(viewport={'width': 402, 'height': 740}, is_mobile=True, has_touch=True, device_scale_factor=3); pg = c.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto((HERE / 'page' / 'index.html').as_uri() + '?day=' + TH); pg.wait_for_timeout(700); snap = lambda n: ims.append((n, Image.open(io.BytesIO(pg.screenshot())).convert('RGB').resize((402, 740)))); tap = lambda q: pg.locator(q).first.tap(); col = lambda: pg.evaluate('() => PAGE.color'); snap('as it opens')
    def draw(y):
        r = pg.locator('#ink').bounding_box(); pg.mouse.move(r['x'] + 40, r['y'] + r['height'] * y); pg.mouse.down(); [pg.mouse.move(r['x'] + 40 + i * 12, r['y'] + r['height'] * y + 12 * math.sin(i / 3)) for i in range(26)]; pg.mouse.up()
    tap('#rain'); frames = pg.evaluate(FRAMES); pg.wait_for_timeout(500); snap('open'); f = pg.locator('.bloom canvas').bounding_box(); R = min(118, (f['height'] - 10) / 2, f['width'] * .31); x, y = f['x'] + 24 + R, f['y'] + f['height'] / 2; seen = []
    pg.mouse.move(x - R * .8, y); pg.mouse.down()
    for i in range(48): a = math.pi + i / 48 * 2 * math.pi; pg.mouse.move(x + math.cos(a) * R * .82, y + math.sin(a) * R * .82); seen.append(col()); i == 20 and (pg.wait_for_timeout(120), snap('sliding'))
    pg.mouse.up(); one = col(); pg.wait_for_timeout(200); ar = R + 32; pg.mouse.move(x + ar, y); pg.mouse.down(); tones = []
    for i in range(12): a = i / 11 * .75; pg.mouse.move(x + math.cos(a) * ar, y + math.sin(a) * ar); tones.append(col())
    pg.mouse.up(); pg.wait_for_timeout(250); snap('darker'); dk = col(); code = pg.evaluate("() => { const i = document.querySelector('.more input'), r = i.getBoundingClientRect(), was = i.value; i.value = '#ff8800'; i.dispatchEvent(new Event('input', { bubbles: true })); return [was, PAGE.color, document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) === i]; }"); pg.wait_for_timeout(250); snap('from the phone sheet'); tap('.done'); pg.wait_for_timeout(700); snap('folded'); draw(.3); got['flower'] = {'frames': frames, 'colours met': len(set(seen)), 'picked': one, 'dark': dk, 'number': code, 'tones': len(set(tones)), 'open still': pg.locator('.bloom').count(), 'on the paper': pg.evaluate(INK)}
    tap('#rain'); pg.wait_for_timeout(700); draw(.45); pg.wait_for_timeout(500); got['drawn on while open'] = {'open still': pg.locator('.bloom').count(), 'ink': pg.evaluate(INK)[0]}
    tap('[data-way=shades]'); tap('.dot[data-c="#00a95c"]'); pg.wait_for_timeout(200); tap('.dot[data-c="#00a95c"]'); pg.wait_for_timeout(700); snap('shades'); f = pg.locator('canvas.fan').bounding_box(); s0 = col(); pg.mouse.move(f['x'] + 201, f['y'] + 90); pg.mouse.down(); sh = []
    for i in range(16): pg.mouse.move(f['x'] + 201 + i * 5, f['y'] + 90 - i * 3); sh.append(col())
    pg.mouse.up(); pg.wait_for_timeout(500); draw(.62); got['shades'] = {'from': s0, 'to': col(), 'met': len(set(sh)), 'open still': pg.locator('canvas.fan').count()}
    tap('[data-way=blossom]'); pg.wait_for_timeout(300); s0 = col(); pg.evaluate('() => PAGE.bcp.expand()'); pg.wait_for_timeout(900); snap('blossom'); r = pg.locator('#bcp').bounding_box(); q = pg.evaluate("() => { const e = [...document.querySelectorAll('#bcp button, #bcp [role=radio], #bcp [role=option]')].filter((v) => v.getClientRects().length && v.getBoundingClientRect().width > 20); return e.slice(0, 40).map((v) => { const r = v.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2, v.className]; }); }"); got['blossom'] = {'pressable': len(q)}
    pg.locator('[data-shape=sakura]').tap(); pg.wait_for_timeout(1000); snap('sakura'); pg.wait_for_timeout(100); draw(.8); pg.wait_for_timeout(600); snap('drawn')
    tap('#day'); pg.wait_for_timeout(300); tap('[data-way=flower]'); tap('#rain'); pg.wait_for_timeout(900); snap('the other light'); tap('.done'); pg.wait_for_timeout(500); tap('[data-way=now]'); got['now has its own'] = pg.evaluate("() => { const i = document.querySelector('.rain input'), r = i.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return e === i; }")
    print('READ', eng, TH, json.dumps({**got, 'wide': pg.evaluate("() => [document.documentElement.scrollWidth, innerWidth, document.documentElement.scrollHeight, innerHeight]"), 'words that do not fit': pg.evaluate("""() => [...document.querySelectorAll('.ways button, .day, .tile b, .tile i')].map((e) => [e.textContent.trim().slice(0, 12), Math.round(e.scrollWidth - e.clientWidth)]).filter((v) => v[1] > 0)"""), 'errors': errs})); b.close()
n = len(ims); out = Image.new('RGB', (5 * 412 - 10, ((n + 4) // 5) * 750 - 10), (90, 80, 120)); [out.paste(im, ((i % 5) * 412, (i // 5) * 750)) for i, (_, im) in enumerate(ims)]
if os.environ.get('SAVE'): out.save(os.environ['SAVE'])
else:
    o = io.BytesIO(); out.resize((out.width * 2 // 3, out.height * 2 // 3)).save(o, 'JPEG', quality=76); t = base64.b64encode(o.getvalue()).decode()
    for i in range(0, len(t), 3000): print(f'PIC {TH} {i // 3000:04d} {t[i:i + 3000]}')
