"""The hand's own movement unrolled along a line: across with the time, and round and up and down as the hand went, so it looks like handwriting, and no two drawings' are alike."""
import json, math, random
from sig import CAT
def scribble(seed=5):      # a stand-in for the kitty: loops of hair, a few long lines, small marks
    r = random.Random(seed); S = []
    def loop(cx, cy, rx, ry, turns, n=150):
        a0, w = r.random() * 6, .22; return [[cx + rx * (1 - .35 * k / n) * math.cos(a0 + k / n * turns * 6.283) * (1 + w * math.sin(k / 9)), cy + ry * (1 - .3 * k / n) * math.sin(a0 + k / n * turns * 6.283) * (1 + w * math.cos(k / 13)) + 30 * k / n] for k in range(n)]
    def way(*p): return [[a[0] + (b[0] - a[0]) * u / 14, a[1] + (b[1] - a[1]) * u / 14] for a, b in zip(p, p[1:]) for u in range(14)]
    S += [loop(500, 300, 170, 150, 5), way((380, 260), (180, 330), (130, 430), (280, 440), (330, 520)), loop(640, 290, 110, 120, 4, 120), loop(560, 480, 120, 150, 5), [[440, 380], [446, 384], [441, 388]], loop(540, 600, 60, 130, 3, 90), way((700, 400), (760, 300), (740, 380)), loop(330, 720, 180, 70, 4), loop(520, 690, 90, 60, 4, 110), way((600, 640), (620, 760), (560, 770))]
    return [{"pts": p} for p in S]
def unroll(strokes, w=350, per=7.2, ax=9.5, ay=12.5, n=900):
    P, t, last = [], 0, None
    for s in strokes:
        p = s["pts"]
        if last:
            d = math.dist(last[:2], p[0][:2])
            for u in range(1, 7): P.append((t + d / 2600 * u / 6, last[0] + (p[0][0] - last[0]) * u / 6, last[1] + (p[0][1] - last[1]) * u / 6, .35))
            t += d / 2600 + .1
        for a, b in zip(p, p[1:]): P.append((t, a[0], a[1], 1)); t += max(.002, math.dist(a[:2], b[:2]) / 900)
        P.append((t, p[-1][0], p[-1][1], 1)); last = p[-1]
    T, out, j = t, [], 0
    for i in range(n):
        q = i / (n - 1) * T
        while j < len(P) - 2 and P[j + 1][0] < q: j += 1
        a, b = P[j], P[j + 1]; u = (q - a[0]) / ((b[0] - a[0]) or 1); u = max(0, min(1, u)); out.append([a[k] + (b[k] - a[k]) * u for k in (1, 2)] + [b[3]])
    def smooth(v, r):
        c, o = [0], []
        for x in v: c.append(c[-1] + x)
        for i in range(len(v)): lo, hi = max(0, i - r), min(len(v), i + r + 1); o.append((c[hi] - c[lo]) / (hi - lo))
        return o
    res = []
    for k, amp in ((0, ax), (1, ay)):
        v = smooth(smooth([p[k] for p in out], 3), 3); mid = smooth(v, 42); d = [a - b for a, b in zip(v, mid)]; size = smooth([abs(x) for x in d], 70); m = sorted(size)[int(n * .8)]
        res.append([max(-1.9, min(1.9, x / (.55 * s + .45 * m + 1e-6) * .62)) * amp for x, s in zip(d, size)])
    speed = [math.hypot(out[min(n - 1, i + 1)][0] - out[i][0], out[min(n - 1, i + 1)][1] - out[i][1]) for i in range(n)]; speed = smooth(speed, 5); top = sorted(speed)[int(n * .9)] or 1
    thick = smooth([(3.7 - 2.3 * min(1, s / top)) * (.45 + .55 * o[2]) for s, o in zip(speed, out)], 6)
    ends = lambda i: min(1, i / 40, (n - 1 - i) / 40)
    return [(i / (n - 1) * w + res[0][i] * ends(i), res[1][i] * ends(i), thick[i] * (.25 + .75 * min(1, i / 26, (n - 1 - i) / 26))) for i in range(n)]
def ribbon(f, k=1.0):      # short pieces, each with its own width: loops cross themselves, so no one outline
    return "".join(f'<path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" stroke-width="{max(.5, (a[2] + b[2]) / 2 * k):.2f}"/>' for a, b in zip(f, f[1:]))
def svg(f, upto, ink, dot="#fff", h=60, style="", faint=.34, bead=True):
    i = int(upto * (len(f) - 1)); p = f[i]
    return p, f'<svg class=foot viewBox="0 0 350 {h}" style="{style}"><g transform="translate(0 {h / 2})" fill="none" stroke="{ink}" stroke-linecap="round"><g opacity="{faint}">{ribbon(f[i:], .55)}</g>{ribbon(f[:i + 1], 1.0)}' + (f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="7.5" fill="{ink}" stroke="{dot}" stroke-width="2.5"/>' if bead else "") + "</g></svg>"
if __name__ == "__main__":
    from playwright.sync_api import sync_playwright
    O = "/tmp/claude-0/s/828744287579/scratchpad/halo/"
    h = "<body style='margin:20px;background:#9861fd;width:390px'>" + "".join(svg(f, k, "#120c2e", style="position:static;display:block;margin:10px 0;width:350px;height:60px")[1] for f, k in ((unroll(scribble()), .514), (unroll(CAT), .7), (unroll(scribble(9)), 1)))
    with sync_playwright() as pw:
        b = pw.chromium.launch(); q = b.new_page(viewport={"width": 390, "height": 260}, device_scale_factor=3); q.set_content(h); q.screenshot(path=O + "loops.png"); b.close()
