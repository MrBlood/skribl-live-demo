"""The page, pressed as somebody would: each way, a finger kept on the face, the four people, the eyes drawn closed, a face of one's own, light and dark, and the page's words told a quarter larger."""
import base64, io, json, math, os, pathlib, sys
from PIL import Image
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; TH = sys.argv[1]; H = int(sys.argv[2]) if len(sys.argv) > 2 else 700; errs = []; ims = []; got = {}
EYES = "() => { const c = document.getElementById('alive'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data, n = c.width; let k = 0; for (let y = Math.round(n * .5); y < n * .6; y++) for (let x = Math.round(n * .3); x < n * .71; x++) { const i = (y * n + x) * 4; k += d[i] < 60 && d[i + 1] < 60 && d[i + 3] > 200; } return k; }"
with sync_playwright() as pw:
    eng = os.environ.get('ENG', 'chromium'); b = getattr(pw, eng).launch(); c = b.new_context(color_scheme=TH, viewport={'width': 402, 'height': H}, is_mobile=True, has_touch=True, device_scale_factor=2); pg = c.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    snap = lambda n: ims.append((n, Image.open(io.BytesIO(pg.screenshot())).convert('RGB').resize((402, H)))); mode = lambda: pg.evaluate("() => __live.mode")
    def finger(kind, x, y): pg.evaluate("([k, x, y]) => { const e = document.elementFromPoint(x, y); e.dispatchEvent(new PointerEvent(k, { bubbles: true, cancelable: true, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: x, clientY: y, button: k === 'pointermove' ? -1 : 0, buttons: k === 'pointerup' ? 0 : 1 })); }", [kind, x, y])
    def stroke(pts):
        finger('pointerdown', *pts[0]); [finger('pointermove', *p) for p in pts[1:]]; finger('pointerup', *pts[-1])
    pg.goto((HERE/'page/index.html').as_uri() + (f'?text={os.environ["TEXT"]}' if os.environ.get('TEXT') else '')); pg.wait_for_timeout(1400); snap('drawing itself'); pg.wait_for_function("() => __live.mode === 'rest'", timeout=9000); snap('drawn'); got['open'] = pg.evaluate(EYES)
    f = pg.locator('#face').bounding_box(); fx, fy = f['x'] + 62, f['y'] + 84; tops = {}
    finger('pointerdown', fx, fy); pg.wait_for_timeout(420); got['held'] = [mode(), pg.evaluate(EYES)]; snap('a finger on it'); pg.wait_for_timeout(900); got['still held'] = mode(); finger('pointerup', fx, fy); pg.wait_for_timeout(420); got['let go'] = [mode(), pg.evaluate(EYES)]
    for w in ('moves', 'breathes', 'now'):
        pg.locator(f'[data-way={w}]').tap(); pg.wait_for_timeout(4300 if w == 'moves' else 3500); got[w] = mode(); snap(w); tops[w] = pg.locator('#face').bounding_box()['y']
    pg.locator('[data-way=blinks]').tap()
    for who in ('pug', 'cat', 'snail'):
        pg.locator(f'[data-who={who}]').tap(); pg.wait_for_function("() => __live.mode === 'rest'", timeout=9000); tops[who] = pg.locator('#face').bounding_box()['y']; finger('pointerdown', fx, fy); pg.wait_for_timeout(300); snap(who + ', held'); got[who] = mode(); finger('pointerup', fx, fy); pg.wait_for_timeout(200)
    pg.locator('[data-who=juno]').tap(); pg.wait_for_timeout(200); pg.locator('#shut').tap(); pg.wait_for_timeout(600); snap('the eyes, to draw')
    s = pg.locator('#ink').bounding_box(); at = lambda x, y: (s['x'] + s['width'] * x / 1000, s['y'] + s['height'] * y / 1000); smile = lambda x0, x1, y, d: [at(x0 + (x1 - x0) * i / 16, y + d * math.sin(math.pi * i / 16)) for i in range(17)]
    stroke(smile(318, 432, 560, 26)); pg.wait_for_timeout(90); snap('one, as the open one goes'); pg.wait_for_timeout(300); stroke(smile(574, 690, 560, 26)); pg.wait_for_timeout(400); snap('both'); got['went'] = pg.evaluate("() => Alive.under(FACES.juno.base, FACES.juno.over)"); pg.locator('#next').tap(); pg.wait_for_timeout(700); got['kept'] = pg.evaluate("() => [FACES.juno.over.length, FACES.juno.gone]")
    finger('pointerdown', fx, fy); pg.wait_for_timeout(420); snap('hers, held'); finger('pointerup', fx, fy); pg.wait_for_timeout(300)
    pg.locator('[data-who=you]').tap(); pg.wait_for_timeout(500); snap('your own'); circle = lambda cx, cy, r, n=26: [at(cx + r * math.cos(6.4 * i / n - 1.5), cy + r * math.sin(6.4 * i / n - 1.5)) for i in range(n + 1)]
    stroke(circle(500, 500, 330, 60)); stroke(circle(385, 440, 46)); stroke(circle(615, 440, 46)); stroke(circle(392, 446, 12, 10)); stroke(circle(622, 446, 12, 10)); pg.locator('[data-c="#ff6f91"]').tap(); stroke(smile(380, 620, 620, 70)); snap('drawn, your own'); pg.locator('#next').tap(); pg.wait_for_timeout(200); stroke(smile(330, 440, 450, 22)); stroke(smile(560, 670, 450, 22)); pg.wait_for_timeout(350); snap('its eyes'); pg.locator('#next').tap(); pg.wait_for_timeout(1500); snap('you, drawing yourself'); pg.wait_for_function("() => __live.mode === 'rest'", timeout=9000); finger('pointerdown', fx, fy); pg.wait_for_timeout(420); snap('you, held'); finger('pointerup', fx, fy)
    got['yours'] = pg.evaluate("() => [FACES.you.base.length, FACES.you.over.length, FACES.you.gone]"); pg.reload(); pg.wait_for_timeout(500); got['yours, the next time'] = pg.evaluate("() => !!FACES.you && document.querySelector('.you').classList.contains('has')")
    pg.locator('#day').tap(); pg.wait_for_timeout(3400); snap('the other light')
    print('READ', eng, TH, H, json.dumps({**got, 'the face stood at': [round(f['y'], 1), sorted({round(v, 1) for v in tops.values()})], 'wide': pg.evaluate("() => [document.documentElement.scrollWidth, innerWidth, document.documentElement.scrollHeight, innerHeight]"), 'do not fit': pg.evaluate("() => [...document.querySelectorAll('.ways button, .day, .two button, .acts .go, #say, .tell')].map((e) => [e.textContent.trim().slice(0, 14), Math.round(e.scrollWidth - e.clientWidth), Math.round(e.scrollHeight - e.clientHeight)]).filter((v) => v[1] > 0 || v[2] > 1)"), 'errors': errs})); b.close()
C = 6; R = (len(ims) + C - 1) // C; out = Image.new('RGB', (C * 412, R * (H + 10)), (90, 80, 120)); [out.paste(im, (i % C * 412, i // C * (H + 10))) for i, (n, im) in enumerate(ims)]
if os.environ.get('SAVE'): out.save(os.environ['SAVE']); print([n for n, _ in ims])
else:
    o = io.BytesIO(); out.resize((out.width // 2, out.height // 2), Image.LANCZOS).save(o, 'JPEG', quality=74); t = base64.b64encode(o.getvalue()).decode(); [print(f'PIC {eng}{TH} {i // 3000:04d} {t[i:i + 3000]}') for i in range(0, len(t), 3000)]
