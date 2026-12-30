"""look.py THEME [IDS]: every scene at seven of its moments, in the page itself, as a phone has it. (Served by itself on a port of its own.)"""
import functools, http.server, io, json, sys, threading
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
th, ids = sys.argv[1], sys.argv[2:]
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory='/tmp/claude-0/s/651654901693/scratchpad/about/page')); threading.Thread(target=srv.serve_forever, daemon=True).start(); base = f'http://127.0.0.1:{srv.server_port}/'
PICK = '--few' in ids; ids = [i for i in ids if i != '--few']
AT = {'posted': [300, 960, 1080, 1300, 1560, 1750, 2300], 'empty': [500, 900, 1900, 3300, 3800, 4050, 5600], 'caught': [200, 700, 1100, 1650, 2300, 3400, 4600], 'blank': [500, 800, 1000, 1500, 2300, 3600, 5300], 'drawback': [450, 800, 1000, 1400, 2300, 2700, 4200], 'release': [500, 1100, 1600, 2300, 3000, 4700, 4900], 'wrapped': [600, 1500, 1800, 2200, 2800, 3300, 4600], 'first': [800, 1050, 1200, 1500, 1900, 2150, 2600], 'hello': [300, 700, 1500, 2350, 2800, 3050, 5200]}
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width': 402, 'height': 812}, is_mobile=True, has_touch=True, device_scale_factor=1.5, color_scheme=th); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('requestfailed', lambda r: errs.append('lost ' + r.url)); pg.on('response', lambda r: errs.append(f'{r.status} {r.url}') if r.status > 399 and 'favicon' not in r.url else None); pg.goto(base); pg.wait_for_timeout(400)
    names = pg.evaluate("() => MOCK.IDEAS.map((x) => x.id)"); rows = []
    for n in (ids or ['hello'] + names):
        # (By the stage's own clock, stepped: what is looked at is that moment, however busy this box is.)
        if n != 'hello': pg.evaluate("(i) => MOCK.show(i)", names.index(n)); pg.wait_for_timeout(250)
        pg.evaluate("() => { const s = MOCK.live; s.tick_ = s.tick_ || s.tick.bind(s); s.tick = () => {}; }"); pg.wait_for_timeout(120); pg.evaluate("() => MOCK.live.again()"); t, ims = 0, []
        for a in (AT[n][1::2] if PICK else AT[n]):
            pg.evaluate("async (ms) => { for (let k = 0; k < ms; k += 10) { MOCK.live.tick_(10); await 0; await new Promise((ok) => queueMicrotask(ok)); } }", a - t); t = a; pg.wait_for_timeout(30)
            ims.append(Image.open(io.BytesIO(pg.locator('.bench').screenshot())).convert('RGB'))
        rows.append((n, ims))
    b.close()
w = 250; hs = [round(r[1][0].height * w / r[1][0].width) for r in rows]; o = Image.new('RGB', (7 * (w + 6), sum(h + 24 for h in hs)), '#777'); y = 0
for (n, ims), h in zip(rows, hs):
    ImageDraw.Draw(o).text((4, y + 5), n, fill='#fff'); y += 20
    for k, im in enumerate(ims): o.paste(im.resize((w, h), Image.LANCZOS), (k * (w + 6), y))
    y += h + 4
o.save(f'look-{th}.png'); print(o.size, errs[:6])
