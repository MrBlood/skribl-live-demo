"""look2.py [THEME]: round two, each thing in each of its places at the moments that matter, in the page itself."""
import functools
import http.server
import io
import sys
import threading

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

th = (sys.argv[1:] or ['dark'])[0]


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


D = '/tmp/claude-0/s/651654901693/scratchpad/about/'
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=D + 'page2'))
threading.Thread(target=srv.serve_forever, daemon=True).start()
AT = {'posted': [1000, 1500, 1720, 2200, 2420], 'first': [1000, 1500, 1800, 2400, 2700], 'home': [100, 260, 420, 1660], 'light': [400, 700, 1500], 'dark': [400, 700, 1500]}
GO = """async ([ms, again]) => { const s = MOCK.live; s.tick_ = s.tick_ || s.tick.bind(s); s.tick = () => {}; if (again) s.again();
  for (let k = 0; k < ms; k += 10) { s.tick_(10); await 0; await new Promise((ok) => queueMicrotask(ok)); } }"""
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_context(viewport={'width': 402, 'height': 812}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme=th).new_page()
    errs, rows = [], []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('response', lambda r: errs.append(f'{r.status} {r.url}') if r.status > 399 and 'favicon' not in r.url else None)
    pg.goto(f'http://127.0.0.1:{srv.server_port}/')
    pg.wait_for_timeout(500)
    for i, n in enumerate(pg.evaluate("() => MOCK.IDEAS.map((x) => x.id)")):
        pg.evaluate("(i) => MOCK.show(i)", i)
        for c in pg.evaluate("() => [...document.querySelectorAll('[data-chip]')].map((e) => e.dataset.chip)"):
            pg.locator(f'[data-chip={c}]').click()
            pg.wait_for_timeout(260)
            t, ims, first = 0, [], True
            for a in AT[c]:
                pg.evaluate(GO, [a - t, first])
                t, first = a, False
                pg.wait_for_timeout(40)
                ims.append(Image.open(io.BytesIO(pg.locator('.bench').screenshot())).convert('RGB'))
            rows.append((f'{n} {c}', ims))
    b.close()
w = 260
cols = 3
cell = []
for n, ims in rows:
    hh = max(round(i.height * w / i.width) for i in ims)
    o = Image.new('RGB', (len(ims) * (w + 4), hh + 20), '#666')
    ImageDraw.Draw(o).text((4, 4), n, fill='#fff')
    for k, m in enumerate(ims):
        o.paste(m.resize((w, round(m.height * w / m.width)), Image.LANCZOS), (k * (w + 4), 20))
    cell.append(o)
W = max(c.width for c in cell)
out = Image.new('RGB', (W, sum(c.height for c in cell)), '#666')
y = 0
for c in cell:
    out.paste(c, (0, y))
    y += c.height
out.save(D + f'look2-{th}.png')
print(out.size, errs[:4])
