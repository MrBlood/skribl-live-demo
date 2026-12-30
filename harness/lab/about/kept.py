"""The small picture of each idea for the page's list: its own scene at its best moment, a square round him, light and dark."""
import functools, http.server, io, threading
from PIL import Image
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
D = '/tmp/claude-0/s/651654901693/scratchpad/about/page'; srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=D)); threading.Thread(target=srv.serve_forever, daemon=True).start()
import pathlib; pathlib.Path(D, 'kept').mkdir(exist_ok=True)
#        when,  and the square: left, top, side
AT = {'posted': (1200, 228, 0, 170), 'empty': (3800, 116, 246, 170), 'caught': (700, 106, 206, 190), 'blank': (1500, 214, 326, 160), 'drawback': (1500, 80, 110, 236), 'release': (2900, 210, 40, 180), 'wrapped': (2200, 196, 40, 190), 'first': (1550, 58, 296, 288)}
with sync_playwright() as p:
    b = p.chromium.launch()
    for th in ('light', 'dark'):
        ctx = b.new_context(viewport={'width': 402, 'height': 900}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme=th); pg = ctx.new_page(); pg.goto(f'http://127.0.0.1:{srv.server_port}/'); pg.wait_for_timeout(400); names = pg.evaluate("() => MOCK.IDEAS.map((x) => x.id)")
        for i, n in enumerate(names):
            pg.evaluate("(i) => MOCK.show(i)", i); pg.wait_for_timeout(300); t, x, y, w = AT[n]
            pg.evaluate("async (ms) => { const s = MOCK.live, f = s.tick.bind(s); s.tick = () => {}; s.again(); for (let k = 0; k < ms; k += 10) { f(10); await 0; await new Promise((ok) => queueMicrotask(ok)); } }", t); pg.wait_for_timeout(60)
            r = pg.locator('.stage').bounding_box(); im = Image.open(io.BytesIO(pg.screenshot(clip={'x': r['x'] + x, 'y': r['y'] + y, 'width': w, 'height': w}))).convert('RGB'); im.resize((216, 216), Image.LANCZOS).save(f'{D}/kept/{n}-{th}.webp', 'WEBP', quality=88, method=6)
        ctx.close()
    b.close()
o = Image.new('RGB', (8 * 222, 444), '#888')
for r, th in enumerate(('light', 'dark')):
    for k, n in enumerate(names): o.paste(Image.open(f'{D}/kept/{n}-{th}.webp').convert('RGB'), (k * 222, r * 222))
o.save('/tmp/claude-0/s/651654901693/scratchpad/about/kept.png')
