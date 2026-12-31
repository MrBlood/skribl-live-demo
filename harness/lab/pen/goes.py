"""The pen going on by itself, on a real post: the drawing's last second, signed, and on. goes.py OUT.png [--draw cat] [--words cat] [--dark] [--start 14000]: the page's own clock held (clockfilm), a picture every --every ms"""
import argparse, json, pathlib, sys
R = pathlib.Path('/home/user/skribl-live-demo'); sys.path[:0] = [str(R), str(R / 'harness'), str(R / 'harness/tools')]
from namesite import *  # noqa
import clockfilm
H = pathlib.Path(__file__).parent
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--draw', default='cat'); ap.add_argument('--words', default='cat'); ap.add_argument('--dark', action='store_true'); ap.add_argument('--every', type=int, default=250); ap.add_argument('--n', type=int, default=30); ap.add_argument('--from_', type=float, default=.94); ap.add_argument('--cols', type=int, default=6); ap.add_argument('--w', type=int, default=290); ap.add_argument('--high', type=int, default=430)
A = ap.parse_args(); D, WD = json.loads((H / 'fix/draws.json').read_text()), json.loads((H / 'fix/words.json').read_text())
def lines_of(strokes, size):
    out, cur = [], None
    for p in strokes:
        if p.get('start') or cur is None: cur = (p['color'], p['size'], [], {}); out.append(cur)
        cur[2].append((p['x'] / size[0], p['y'] / size[1]))
    return [c for c in out if len(c[2]) > 1]
size = tuple(int(round(v)) for v in WD[A.words]['as']['page'])
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = drawing(lines_of(D[A.draw], (816, 612)), size=size); p['frames'][0]['strokes'] = D[A.draw]
    pid, sid = post('She lives here', {**WD[A.words], 'comes': 'pen'}, who=juno, more=p, size=size)
    ctx = b.new_context(color_scheme='dark' if A.dark else 'light', **PHONE); ctx.add_init_script(QUIET + "window.SKRIBL_PEN = { goes: true };" + clockfilm.CLOCK)
    ctx.add_cookies([{"name": security.COOKIE, "value": cookie(owner), "url": BASE}]); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('console', lambda m: errs.append(m.text[:300]) if m.type == 'error' else None)
    pg.goto(BASE + "/p/" + pid); pg.wait_for_timeout(1500); print("so far", errs); pg.wait_for_function("() => { const n = document.querySelector('[data-skribl-name]'); return n && n._two && !n.hidden; }")
    J = "const n = document.querySelector('[data-skribl-name]'), E = n.nextElementSibling, L = E._skriblInline;"
    pg.evaluate("() => { " + J + " return L.load().then(() => L.play()); }"); pg.wait_for_function("() => !!document.querySelector('[data-skribl-name]')._two.words()", timeout=8000); pg.wait_for_timeout(900)
    pg.evaluate("(f) => { " + J + " L.seek(L.state().totalMs * f); }", A.from_); pg.wait_for_timeout(200)
    pg.evaluate("() => CLOCK.hold()"); pg.evaluate("() => { " + J + " L.play(); }"); ims = []
    for k in range(A.n):
        pg.evaluate("(ms) => { for (let t = 0; t < ms; t += 16.667) CLOCK.step(16.667); }", A.every); pg.wait_for_timeout(30)
        ims.append((f'{(k + 1) * A.every}', Image.open(io.BytesIO(pg.screenshot(clip={'x': 0, 'y': 110, 'width': 402, 'height': A.high}))).convert('RGB')))
    print('side', pg.evaluate("() => { " + J + " return [n._two.side(), L.state(), document.querySelectorAll('.skribl-pen').length]; }"), 'errors', errs[:4]); b.close()
w = A.w; h = round(ims[0][1].height * w / ims[0][1].width); n = len(ims); o = Image.new('RGB', (A.cols * (w + 6) - 6, -(-n // A.cols) * (h + 6) - 6), '#777'); d = ImageDraw.Draw(o)
for i, (t, im) in enumerate(ims):
    x, y = i % A.cols * (w + 6), i // A.cols * (h + 6); o.paste(im.resize((w, h), Image.LANCZOS), (x, y)); d.text((x + 5, y + 4), t, fill='#d00')
o.save(A.out); print(o.size, n); SRV.shutdown()
