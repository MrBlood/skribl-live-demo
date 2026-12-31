"""The pen on a real post of the harness's own site, a moment at a time: look.py OUT.png [--draw cat] [--words cat] [--dark] [--desk] [--back] [--times 0,100,...] [--way pen] [--crop]"""
import argparse, json, pathlib, sys
R = pathlib.Path('/home/user/skribl-live-demo'); sys.path[:0] = [str(R), str(R / 'harness')]
from namesite import *  # noqa
H = pathlib.Path(__file__).parent
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--draw', default='cat'); ap.add_argument('--words', default='cat'); ap.add_argument('--dark', action='store_true'); ap.add_argument('--desk', action='store_true'); ap.add_argument('--back', action='store_true')
ap.add_argument('--times', default=''); ap.add_argument('--way', default='pen'); ap.add_argument('--cols', type=int, default=5); ap.add_argument('--w', type=int, default=350); ap.add_argument('--full', action='store_true'); ap.add_argument('--ground', default=PAPER); ap.add_argument('--photo', action='store_true'); ap.add_argument('--whole', action='store_true')
A = ap.parse_args(); D, WD = json.loads((H / 'fix/draws.json').read_text()), json.loads((H / 'fix/words.json').read_text())
def lines_of(strokes, size):
    out, cur = [], None
    for p in strokes:
        if p.get('start') or cur is None: cur = (p['color'], p['size'], [], {}); out.append(cur)
        cur[2].append((p['x'] / size[0], p['y'] / size[1]))
    return [c for c in out if len(c[2]) > 1]
size = tuple(int(round(v)) for v in WD[A.words]['as']['page'])
with sync_playwright() as pw:
    b = pw.chromium.launch()
    ls = HOUSE if A.draw == 'house' else lines_of(D[A.draw], (816, 612)) if A.draw != 'none' else []
    p = drawing(ls, size=size, ground=A.ground, photo=photo() if A.photo else None)
    if A.draw not in ('house', 'none'): p['frames'][0]['strokes'] = D[A.draw]
    pid, sid = post('She lives here', {**WD[A.words], 'comes': A.way}, who=juno, more=p, size=size, ground=A.ground)
    s = See(b, owner, color_scheme='dark' if A.dark else 'light', **(DESK if A.desk else PHONE)); s.page(pid)
    s.run("() => L.load().then(() => { L.seek(1e9); })"); s.until("!T.classList.contains('is-away') && !T.getAnimations({ subtree: true }).length"); s.pg.wait_for_timeout(2600)
    if A.full: s.pg.locator(".post-page [aria-label*='ull screen']").first.click(); s.pg.wait_for_timeout(1500)
    if A.back: s.press('bloob'); s.pg.wait_for_timeout(300)
    shot = (lambda: Image.open(io.BytesIO(s.pg.screenshot())).convert('RGB')) if A.full or A.whole else (lambda: s.shot(12))
    ims = [('rest', shot())]; s.pg.evaluate("() => { HOLD = true; }"); s.press(); s.until("!!E.querySelector('.skribl-lift')"); at = 0
    ms = s.run("() => { const l = E.querySelector('.skribl-lift'); return 1; }")
    T = [int(v) for v in A.times.split(',')] if A.times else [16, 90, 200, 320, 480, 700, 900, 1300, 1900, 2600, 3300, 4200, 4700, 5000, 5200, 5400, 5600]
    for t in T:
        s.pg.evaluate("(ms) => { for (let t = 0; t < ms; t += 16) frame(16); }", t - at); at = t; s.pg.wait_for_timeout(50); ims.append((str(t), shot()))
        if not s.run("() => !!E.querySelector('.skribl-lift')"): break
    s.pg.evaluate("() => letGo()"); s.pg.wait_for_timeout(500); ims.append(('after', shot())); print('side', s.run("() => T._two.side()"), 'errors', ERRS[:4], 'pens left', s.pg.evaluate("() => document.querySelectorAll('.skribl-pen').length"))
    b.close()
w = A.w; h = round(ims[0][1].height * w / ims[0][1].width); n = len(ims); o = Image.new('RGB', (A.cols * (w + 6) - 6, -(-n // A.cols) * (h + 6) - 6), '#777'); d = ImageDraw.Draw(o)
for i, (t, im) in enumerate(ims):
    x, y = i % A.cols * (w + 6), i // A.cols * (h + 6); o.paste(im.resize((w, h), Image.LANCZOS), (x, y)); d.text((x + 5, y + 4), t, fill='#d00')
o.save(A.out); print(o.size, n); SRV.shutdown()
