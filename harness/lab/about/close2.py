"""His shoes close to, in the three places and under the three lights, and light; and his happy blink: from the page itself, at 3x."""
import functools, http.server, io, threading
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
D = '/tmp/claude-0/s/651654901693/scratchpad/about/'
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=D + 'page2'))
threading.Thread(target=srv.serve_forever, daemon=True).start()
GO = """async ([ms, again]) => { const s = MOCK.live; s.tick_ = s.tick_ || s.tick.bind(s); s.tick = () => {}; if (again) s.again();
  for (let k = 0; k < ms; k += 10) { s.tick_(10); await 0; await new Promise((ok) => queueMicrotask(ok)); } }"""
WANT = [('dark', 'light-lamp', 'home', 500), ('dark', 'light-lamp', 'first', 1800), ('dark', 'light-glow', 'home', 400), ('dark', 'light-glow', 'first', 1800), ('dark', 'light-lamp', 'posted', 1500), ('dark', 'light-moon', 'first', 1300),
        ('light', 'home-2', 'light', 3000), ('light', 'drawback-2', 'light', 2040), ('dark', 'drawback-2', 'dark', 2040), ('dark', 'drawback-2', 'dark', 1600)]
out = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for th in ('dark', 'light'):
        pg = b.new_context(viewport={'width': 402, 'height': 812}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=th).new_page()
        pg.goto(f'http://127.0.0.1:{srv.server_port}/'); pg.wait_for_timeout(400)
        ids = pg.evaluate("() => MOCK.IDEAS.map((x) => x.id)")
        for t, i, c, ms in WANT:
            if t != th: continue
            pg.evaluate("(i) => MOCK.show(i)", ids.index(i)); pg.locator(f'[data-chip={c}]').click(); pg.wait_for_timeout(240)
            pg.evaluate(GO, [ms, True]); pg.wait_for_timeout(60)
            im = Image.open(io.BytesIO(pg.locator('.bench').screenshot())).convert('RGB'); k = im.width / 402
            box = {'home': (90, 200, 310, 440), 'light': (90, 200, 310, 440), 'first': (40, 250, 362, 560), 'posted': (170, 0, 402, 130)}.get(c, (60, 100, 340, 400)) if i != 'drawback-2' else (60, 110, 342, 400)
            print(i, c, im.size); im = im.crop(tuple(round(v * k) for v in box)); out.append((f'{i} {c} {ms}', im))
    b.close()
W, H = 460, 520
o = Image.new('RGB', (W * 5, H * 2), '#777')
for n, (t, im) in enumerate(out):
    q = min((W - 8) / im.width, (H - 26) / im.height); im = im.resize((round(im.width * q), round(im.height * q)), Image.LANCZOS); x, y = n % 5 * W, n // 5 * H; o.paste(im, (x + 4, y + 20)); ImageDraw.Draw(o).text((x + 6, y + 4), t, fill='#fff')
o.save(D + 'close2.png')
