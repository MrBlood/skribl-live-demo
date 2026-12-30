"""BLOOBY'S NEW POSES, for the eight ideas: each a layer or two of his own strokes, drawn by the real Pad on a clear ground, all on the one 816 x 612 canvas so
that they lie on each other. poses.py [NAME ...] draws them (three browsers side by side) into raw/<name>.png at 4x; no name, all of them."""
import copy
import math
import pathlib
import sys
import time

REPO = '/home/user/skribl-live-demo/harness'
sys.path[:0] = [REPO + '/tools', REPO]
import blooby as B  # noqa: E402
from artdraw import INK, PURPLE, Stroke as S  # noqa: E402
from flipworks import PINK, _ellipse, _fill, _offset  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
RAW = HERE / 'raw'
LILAC, LILAC2, PAPER = '#cdbfff', '#b8a5fb', '#f6f2ea'
E = 322          # the edge he looks over, in his own units: under his eyes, over his smile


def ball(hx, e=E):
    """His own round hand, on an edge."""
    return [S(_fill(hx, e + 1, 12, 12, turns=1.8, n=16), 'fill', PURPLE, size=24, pace=2.0, taper=(.03, .04)), S(_ellipse(hx, e + 1, 23, 22, a0=-60), 'form', size=8)]



def shoe(line):
    """One of his shoes, its own line, filled in with the same ink."""
    q = line.pts
    mid = lambda u, v: ((q[0][0] * (1 - u) + q[3][0] * u) * (1 - v) + (q[1][0] * (1 - u) + q[2][0] * u) * v, (q[0][1] * (1 - u) + q[3][1] * u) * (1 - v) + (q[1][1] * (1 - u) + q[2][1] * u) * v)  # noqa: E731
    return [S([mid(.12, v), mid(.5, v), mid(.88, v)], 'fill', INK, size=9, pace=1.4, peak=1.0, flat=True) for v in (.25, .55, .82)] + [line]


BODY = [B.FILL, B.OUTL, B.OUTR]
EYES_OPEN = [S(_ellipse(344, 283, 8, 13, n=12), 'detail', size=8), S(_ellipse(386, 283, 8, 13, n=12), 'detail', size=8)]
EYES_SHUT = [S([(333, 285), (344, 290), (355, 285)], 'detail', size=8), S([(375, 285), (386, 290), (397, 285)], 'detail', size=8)]
EYES_GLAD = B.JUMP_HAPPY
OH = [S(_ellipse(362, 336, 7, 9, n=12), 'detail', size=7)]


def leg(x, lean=0):
    """A leg of his, hanging: a short tube as his arms are, and the shoe he has always had at its end. Its top is hidden behind nothing: it starts inside him."""
    path = [(x, 452), (x + lean * .4, 486), (x + lean, 516)]
    fx, fy = x + lean, 520
    return [S(path, 'fill', PURPLE, size=20, pace=1.2, taper=(.03, .05)), S(_offset(path, 11), 'form', size=7), S(_offset(path, -11), 'form', size=7),
            S([(fx - 14, fy - 6), (fx - 26, fy + 15), (fx + 12, fy + 20), (fx + 15, fy - 4)], 'form', size=8)]


def sat_arm(side):
    """A hand put down beside him on what he sits on."""
    s = -1 if side == 'L' else 1
    c = 372
    return B.arm([(c + s * 100, 336), (c + s * 128, 384), (c + s * 132, 434)], (c + s * 132, 448), 15 * -s)


def out_arm(pts, hand, side):
    return B.arm(pts, hand, 15 * (1 if side == 'L' else -1))


def cloth(poly, folds, fill=LILAC):
    """A cloth: its colour laid in rows inside its edge, its edge in one ink line, its folds in a darker lilac."""
    ys = [p[1] for p in poly]
    out, y = [], min(ys) + 8
    while y < max(ys) - 4:
        xs = []
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            if (y0 <= y) != (y1 <= y):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            if b - a > 14:
                out.append(S([(a + 8, y), ((a + b) / 2, y + 1), (b - 8, y)], 'fill', fill, size=20, pace=3.2, peak=1.0, flat=True))
        y += 12
    out += [S(f, 'detail', LILAC2, size=8, taper=(.1, .4)) for f in folds]
    return out + [S(poly + [poly[0]], 'contour', INK, size=9, pace=1.6, weight=[(0, .8), (.5, 1), (1, .8)])]


def small(strokes, k, dx, dy):
    out = []
    for s in strokes:
        c = copy.copy(s)
        c.pts = [(dx + x * k, dy + y * k) for x, y in s.pts]
        c.size = max(2, round(s.size * k, 1))
        if s.weight:
            c.weight = s.weight
        out.append(c)
    return out


HEM = [(778 - 740 * k / 48, 560 + 13 * math.sin(k / 48 * math.pi * 11) + 7 * math.sin(k / 48 * math.pi * 3.1)) for k in range(49)]
CLOTH = [(38, 26), (224, 22), (408, 25), (592, 21), (778, 26), (781, 200), (777, 380)] + HEM + [(36, 380), (39, 200)]
FOLDS = [[(x, 60 + d), (x + 5, 220), (x - 6, 380), (x + 3, 520 - d)] for x, d in ((118, 40), (196, 150), (268, 20), (356, 90), (438, 10), (520, 130), (604, 30), (690, 80))]
WOOL = [S([(140 + (52 - 1.02 * k) * math.cos(k * .43), 520 + (46 - .9 * k) * math.sin(k * .43)) for k in range(50)], 'form', PINK, size=8, taper=(.05, .1)),
        S([(92, 512), (112, 490), (150, 478), (184, 498)], 'form', PINK, size=7), S([(98, 540), (130, 512), (172, 508), (190, 530)], 'form', PINK, size=7),
        S([(186, 548), (232, 566), (284, 556), (330, 566), (372, 552)], 'accent', PINK, size=7, taper=(.05, .2))]

POSES = {
    'body': BODY + [B.BLUSH],
    'eyes': EYES_OPEN, 'shut': EYES_SHUT, 'glad': EYES_GLAD, 'smile': [B.SMILE], 'grin': [B.JUMP_GRIN], 'oh': OH,
    # HE NEVER HAS FINGERS (the owner, Dec 30): his round hands, on the edge.
    'ballL': ball(262), 'ballR': ball(482),
    # What he sits on: the pen line that has always been his ground.
    'line': [S([(196 + 7.7 * k, 474 - 6 * math.sin(k / 46 * 2 * math.pi)) for k in range(47)], 'accent', PURPLE, size=10, taper=(.1, .35))],
    # A cloth over a drawing, its hem hanging in folds; and a ball of wool, for the cat: what a friend might draw back.
    'cloth': cloth(CLOTH, FOLDS), 'wool': WOOL,
    'feet': [B.FOOTL, B.FOOTR],
    # HIS SHOES, AS HE WAS FIRST DRAWN: a loop of black line each, open in the middle, and nothing in it ("I don't remember them being solid", the owner,
    # Dec 30), right under him: he has no legs.
    'shoeL': [B.FOOTL], 'shoeR': [B.FOOTR],
    # His own wave, three moments of it out of his Flip.
    **{f'wave{i}': [q for q in B.W['pages'][k] if q.role in ('fill', 'contour', 'form')][:5] for i, k in enumerate((2, 4, 6)) if k < len(B.W['pages'])},
    'legL': leg(328), 'legR': leg(416), 'sat': sat_arm('L') + sat_arm('R'),
    # He holds something up by its top corners: his own face and hands off the Home Screen's icon.
    'face': B.home_face()[:-2], 'faceEyes': B.home_face()[-2:], 'hold': B.home_hands(),
    'faceGlad': [S(q.pts, 'detail', size=9) for q in B.JUMP_HAPPY],
    # One hand has hold of a cloth, the other goes up.
    'reach': out_arm([(468, 330), (506, 344), (540, 336)], (556, 330), 'R'), 'tada': out_arm([(272, 300), (244, 240), (232, 184)], (228, 166), 'L')[::1],
    'rest': B.REST_L,
}


def draw(names):
    from playwright.sync_api import sync_playwright
    RAW.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        for n in names:
            t = time.time()
            B._pad_draws(b, 'http://127.0.0.1:5001', 4, POSES[n]).save(RAW / f'{n}.png')
            print(f'{n}: {time.time() - t:.1f} s', flush=True)
        b.close()


if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if a != "--one"] or list(POSES)
    if len(want) > 3 and "--one" not in sys.argv:
        import subprocess
        parts = [want[i::3] for i in range(3)]
        ps = [subprocess.Popen([sys.executable, __file__, *q]) for q in parts if q]
        raise SystemExit(max(p.wait() for p in ps))
    draw(want)
