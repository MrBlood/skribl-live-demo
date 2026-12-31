"""Names signed for the practice people, as the strip sends them: Script's own lines, joined close and rising, thick coming down and a hair going up. signs.json"""
import json, math, pathlib, sys
R = pathlib.Path('/home/user/skribl-live-demo'); sys.path[:0] = [str(R), str(pathlib.Path(__file__).parent)]
from social import signature as sg
from kite import cat as smooth
kern = {'T': -.42, 'J': -.06, 'M': -.02, 'i': -.05, 'r': -.05}
def sign(name, tight=.93, slant=-.13, up=1.7, down=4.3, wild=0, tall=1.0, k=70):
    hand, _ = sg._hand('script'); x, rows = 0.0, []
    for ch in name:
        ls = hand[ch]; lo, hi = min(p[0] for r in ls for p in r), max(p[0] for r in ls for p in r)
        rows += [[((px - lo + x) * tight, -py * tall) for px, py in r] for r in ls]; x += hi - lo + kern.get(ch, -.035)
    out, t = [], 0
    for r in rows:
        q = smooth([(a * k, b * k) for a, b in r], 2.2) if len(r) > 1 else [(r[0][0] * k, r[0][1] * k)] * 2; w, row = up, []
        for i, (x_, y_) in enumerate(q):
            a, b = q[max(0, i - 3)], q[min(len(q) - 1, i + 3)]; d = math.dist(a, b) or 1; v = (b[1] - a[1]) / d; w += ((up + (down - up) * max(0, v) ** 1.3) - w) * .16; e = min(1, i / 5, (len(q) - 1 - i) / 7)
            xx, yy = x_ + wild * math.sin(y_ / 11 + i / 40), y_ + wild * math.sin(x_ / 15)
            row.append((xx * math.cos(slant) - yy * math.sin(slant) + 60, xx * math.sin(slant) + yy * math.cos(slant) + 130, max(.8, w * (.5 + .5 * e)), t)); t += 7
        out.append(row); t += 90
    said = []
    for row in out:
        was, l = (0, 0, 0, 0), []
        for p in row:
            v = [round(p[0] * 10), round(p[1] * 10), round(p[2] * 10), round(p[3])]; l += [a - b for a, b in zip(v, was)]; was = v
        said.append(l)
    return {'wide': 370, 'lines': said}
P = {'mira': sign('Mira', wild=.6), 'juno': sign('Juno', tight=.9, slant=-.16, down=4.8), 'theo': sign('Theo', tight=.98, slant=-.05, up=2.1, down=3.8, tall=.94)}
for n, s in P.items(): print(n, len(s['lines']), sum(map(len, s['lines'])) // 4, bool(sg.check(s)))
(pathlib.Path(__file__).parent / 'signs.json').write_text(json.dumps(P))
h = ''
for n, q in P.items():
    m = sg.mark(sg.drawn(sg.check(q)), up=7); h += f'<div><svg viewBox="{m["box"]}" width="{m["wide"]*1.1:.0f}" height="{m["high"]*1.1:.0f}" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">' + ''.join(f'<path d="{d}" stroke-width="{w}"/>' for d, w in m['d']) + '</svg></div>'
open('signs.html', 'w').write('<body style="margin:0;background:#f6f2ea;color:#5d3ce0;display:flex;gap:40px;padding:24px;width:1100px">' + h)
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={'width': 1100, 'height': 200}); pg.goto((pathlib.Path('signs.html').resolve()).as_uri()); pg.screenshot(path='signs.png'); b.close()
