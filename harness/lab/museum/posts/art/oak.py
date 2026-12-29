"""A long drawing: an old oak on a hill with a swing, in pen and ink, some thousands of lines. (For a mock: worked out, not recorded; each line is a hand's: its own bow, its own pressure, its own time.)"""
import json, math, random
import numpy as np
W, H = 816, 612
INK, VIO, ROSE = "#1f1b2e", "#6a48f0", "#ff5d8f"
R = random.Random(7); N = np.random.default_rng(7)
strokes = []      # [color, [(x, y, w)], group]

def cat(P, step=3.0):
    """A line through P, its points about `step` apart (Catmull-Rom)."""
    P = [P[0]] + list(P) + [P[-1]]; out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1], P[i], P[i + 1], P[i + 2]; n = max(1, int(math.dist(b, c) / step))
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t2 + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t3) for j in (0, 1)))
    return out + [tuple(P[-2])]
def line(P, w, col=INK, g="form", taper=(.18, .3), lo=.22, step=3.0, bow=0.0, press=None):
    q = cat(P, step); n = len(q)
    if n < 2: return
    if bow:
        ph = R.uniform(0, 6.28); L = max(1, n - 1)
        q = [(x + bow * math.sin(ph + 2.2 * i / L * 3.1) * math.sin(math.pi * i / L), y + bow * math.cos(ph * 1.7 + 1.9 * i / L * 3.1) * math.sin(math.pi * i / L)) for i, (x, y) in enumerate(q)]
    out = []
    for i, (x, y) in enumerate(q):
        u = i / max(1, n - 1); r = min(1, u / taper[0]) if taper[0] else 1; f = min(1, (1 - u) / taper[1]) if taper[1] else 1; e = math.sin(math.pi / 2 * r) * math.sin(math.pi / 2 * f)
        k = press(u) if press else 1
        out.append((x, y, max(.35, w * (lo + (1 - lo) * e) * k)))
    strokes.append([col, out, g])

# ---- the ground: a long low hill, and two far ones
def hill(x): return 508 - 46 * math.exp(-((x - 372) / 250) ** 2) + 5 * math.sin(x / 71) + 2 * math.sin(x / 23)
def far1(x): return 452 - 26 * math.sin((x + 120) / 210) - 5 * math.sin(x / 47)
def far2(x): return 424 - 20 * math.sin((x - 60) / 160) - 4 * math.sin(x / 39 + 1)

# ---- the canopy: clumps of leaves, each a ball lit from the upper left
C = [(250, 196, 92, 66), (338, 128, 104, 70), (442, 118, 108, 70), (540, 176, 100, 70), (600, 246, 82, 56), (196, 268, 78, 52), (300, 248, 104, 62), (420, 214, 122, 74), (520, 280, 96, 54), (372, 300, 84, 42), (246, 318, 62, 34), (470, 322, 70, 34)]
LX, LY = -.62, -.66
def shade(x, y):
    """How dark the leaves are there, 0 to 1; None outside them. The nearest clump in front says."""
    best = None
    for i, (cx, cy, rx, ry) in enumerate(C):
        u, v = (x - cx) / rx, (y - cy) / ry; d = u * u + v * v
        edge = 1 + .10 * math.sin(math.atan2(v, u) * 7 + i * 1.7) + .05 * math.sin(math.atan2(v, u) * 13 + i)
        if d < edge * edge:
            z = math.sqrt(max(0, 1 - d / (edge * edge))); lit = u * LX + v * LY + z * .42
            s = (z, i, max(0, min(1, .62 - .72 * lit)))
            if best is None or s[0] + i * .015 > best[0] + best[1] * .015: best = s
    return None if best is None else (best[2] + .10 * max(0, (y - 170) / 200), best[1])
# places among the leaves where the sky comes through
HOLES = [(318, 196, 15), (470, 170, 13), (392, 262, 14), (560, 226, 12), (246, 250, 11), (438, 300, 12), (352, 168, 10)]
def hole(x, y): return any((x - a) ** 2 + ((y - b) * 1.25) ** 2 < (r * (1 + .25 * math.sin(math.atan2(y - b, x - a) * 5))) ** 2 for a, b, r in HOLES)

# 1. gesture: light, to find it
line([(8, far1(8)), (150, far1(150)), (300, far1(300)), (452, far1(452)), (610, far1(610)), (808, far1(808))], 1.5, INK, "gesture", bow=1.2)
line([(6, far2(6)), (130, far2(130)), (270, far2(270)), (420, far2(420)), (590, far2(590)), (810, far2(810))], 1.1, INK, "gesture", bow=1)
line([(4, hill(4)), (120, hill(120)), (240, hill(240)), (330, hill(330))], 2.6, INK, "gesture", bow=1)
line([(452, hill(452)), (560, hill(560)), (680, hill(680)), (812, hill(812))], 2.6, INK, "gesture", bow=1)

# 2. the trunk and what grows out of it
TR = dict(l=[(332, 482), (352, 462), (360, 430), (358, 396), (350, 362), (336, 332)], r=[(470, 484), (438, 466), (424, 436), (424, 400), (434, 368), (452, 340)])
line(TR["l"], 5.2, INK, "contour", (.1, .3)); line(TR["r"], 5.6, INK, "contour", (.1, .3))
line([(332, 482), (312, 490), (290, 492)], 3.4, INK, "contour"); line([(470, 484), (494, 492), (520, 492)], 3.6, INK, "contour"); line([(386, 478), (380, 490), (366, 498)], 2.8, INK, "contour"); line([(420, 474), (430, 488), (444, 496)], 2.8, INK, "contour")
B = [[(352, 372), (322, 338), (284, 316), (244, 300)], [(360, 352), (346, 306), (322, 266), (300, 232)], [(392, 356), (392, 300), (384, 240), (372, 180)], [(420, 372), (446, 322), (470, 270), (488, 214)], [(436, 372), (482, 340), (536, 318), (590, 300)], [(404, 340), (424, 280), (436, 220), (442, 160)], [(322, 338), (292, 296), (262, 258), (232, 236)], [(482, 340), (522, 294), (552, 250), (572, 216)]]
for i, b in enumerate(B):
    line(b, 4.6 - .25 * i, INK, "contour", (.05, .75), lo=.12, bow=1.5)
    line([(x + 7 - 1.6 * k, y + 3) for k, (x, y) in enumerate(b)], 3.4 - .2 * i, INK, "contour", (.05, .8), lo=.1, bow=1.2)

# 3. the leaves, clump by clump, from the back: little scallops, close where it is dark
def leaf(x, y, s, d):
    """One small run of leaves: three to six scallops along a short bent way."""
    n = R.randint(2, 5); a = R.uniform(-.9, .9) + (.5 if y < 200 else -.2); w = R.uniform(4.2, 7.2) * s; P = []; px, py = x, y
    for k in range(n):
        b = a + R.uniform(-.7, .7); nx, ny = px + math.cos(b) * w, py + math.sin(b) * w * .8; h = R.uniform(.55, 1.05) * w * R.choice((-1, -1, 1)); mx, my = (px + nx) / 2 + math.sin(b) * h, (py + ny) / 2 - math.cos(b) * h
        for t in (0, .2, .4, .6, .8): P.append(((1 - t) ** 2 * px + 2 * t * (1 - t) * mx + t * t * nx, (1 - t) ** 2 * py + 2 * t * (1 - t) * my + t * t * ny))
        px, py = nx, ny; a += R.uniform(-.5, .5)
    P.append((px, py)); return P
order = [1, 2, 0, 3, 4, 5, 6, 7, 8, 9, 10, 11]; made = 0
for i in order:
    cx, cy, rx, ry = C[i]
    # its edge first, on the light side a broken line, on the dark side a heavy one
    for k in range(int(rx / 2.6)):
        t = R.uniform(0, 6.283); e = 1 + .10 * math.sin(t * 7 + i * 1.7) + .05 * math.sin(t * 13 + i); x, y = cx + math.cos(t) * rx * e * .98, cy + math.sin(t) * ry * e * .98; s = shade(x, y)
        if s and s[1] != i and R.random() < .75: continue
        lit = math.cos(t) * LX + math.sin(t) * LY; col = INK; q = leaf(x, y, .95, lit); line(q, 1.0 + 1.1 * max(0, -lit), col, "leaf", (.1, .2), lo=.45, step=2.6)
    want = int(rx * ry / 13)
    for _ in range(want * 2):
        t = R.uniform(0, 6.283); r = math.sqrt(R.random()); x, y = cx + math.cos(t) * rx * r, cy + math.sin(t) * ry * r; s = shade(x, y)
        if s is None or s[1] != i or hole(x, y): continue
        d = s[0]
        if R.random() > .10 + d ** 1.2: continue
        vio = R.random() < (.62 if d > .55 else .30); line(leaf(x, y, .66 + .34 * (1 - d), d), (.75 + 1.1 * d) * (1.12 if vio else 1), VIO if vio else INK, "leaf", (.12, .2), lo=.5, step=2.6); made += 1

# 4. the bark: long lines down the trunk, and across where it turns from the light
def side(P, y):
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        if min(y0, y1) <= y <= max(y0, y1): return x0 + (x1 - x0) * (y - y0) / ((y1 - y0) or 1)
    return P[0][0] if y > P[0][1] else P[-1][0]
for k in range(150):
    u = R.random() ** .75; y0 = R.uniform(350, 462); y1 = min(482, y0 + R.uniform(18, 62)); P = []
    for t in (0, .33, .66, 1): y = y0 + (y1 - y0) * t; l, r = side(TR["l"], y), side(TR["r"], y); P.append((l + (r - l) * (u + .015 * math.sin(y / 9 + k)), y))
    line(P, .8 + 1.5 * u, INK if R.random() < .6 else VIO, "bark", (.15, .3), lo=.35, bow=.8)
for k in range(130):
    y = R.uniform(352, 476); l, r = side(TR["l"], y), side(TR["r"], y); u = R.uniform(.52, .8); x0 = l + (r - l) * u; x1 = min(r - 1, x0 + (r - l) * R.uniform(.16, .34)); line([(x0, y), ((x0 + x1) / 2, y + 3.5), (x1, y + 2)], .9 + .8 * u, VIO if R.random() < .6 else INK, "bark", (.2, .3), lo=.4)
line([(384, 418), (378, 408), (382, 398), (390, 397), (394, 407), (390, 418), (384, 418)], 1.6, INK, "bark")

# 5. its shadow on the hill, to the right, and the grass
for k in range(330):
    x = R.gauss(560, 100); y = hill(x) + R.uniform(6, 62) * R.random() ** .6 + 4; dx = R.uniform(14, 40); e = ((x - 560) / 190) ** 2 + ((y - hill(560) - 26) / 40) ** 2
    if e > 1.05 or x + dx > 806 or x < 380: continue
    line([(x, y), (x + dx * .5, y + R.uniform(-.8, 1.6)), (x + dx, y + R.uniform(0, 3))], .9 + .9 * (1 - e), VIO if R.random() < .66 else INK, "ground", (.2, .35), lo=.4)
for k in range(420):
    x = R.uniform(8, 806); y = hill(x) + R.uniform(-1, 86) * R.random() ** .7
    if y > 604: continue
    n = R.randint(2, 4); s = .5 + (y - hill(x)) / 60
    for j in range(n):
        a = R.uniform(-.5, .5); h = R.uniform(5, 11) * s; line([(x + j * 2.6 * s, y), (x + j * 2.6 * s + a * h * .4, y - h * .55), (x + j * 2.6 * s + a * h, y - h)], .8 + .35 * s, INK if R.random() < .82 else VIO, "grass", (.05, .75), lo=.2, step=2.4)

# 6. the far hills
for k in range(190):
    x = R.uniform(6, 780); y = far1(x) + R.uniform(3, 44)
    if y > hill(x) - 5 or (330 < x + 14 < 472 and y > 300): continue
    dx = R.uniform(12, 44)
    if y > hill(min(806, x + dx)) - 5: continue
    line([(x, y), (x + dx, y + R.uniform(-1.6, 1.6))], .75, VIO if R.random() < .5 else INK, "far", (.2, .4), lo=.45)
for k in range(110):
    x = R.uniform(6, 780); y = far2(x) + R.uniform(2, 24)
    if y > far1(x) - 3 or (340 < x < 460): continue
    line([(x, y), (x + R.uniform(8, 26), y + R.uniform(-3.5, -1))], .6, VIO, "far", (.2, .4), lo=.45)
for x, s in ((92, 1), (108, .8), (690, 1.1), (708, .8), (724, 1)):      # (trees a long way off)
    for j in range(5): line([(x + R.uniform(-5, 5) * s, far1(x) - 1), (x + R.uniform(-7, 7) * s, far1(x) - 9 * s), (x + R.uniform(-3, 3), far1(x) - 16 * s)], 1, INK, "far", (.1, .5), lo=.3)

# 7. the swing: two ropes, a seat, and nobody on it yet
line([(566, 306), (569, 360), (573, 420), (576, 448)], 1.7, INK, "swing", (.05, .1), lo=.6, bow=.8); line([(594, 300), (598, 360), (602, 420), (604, 445)], 1.7, INK, "swing", (.05, .1), lo=.6, bow=.8)
line([(568, 449), (590, 448), (612, 444)], 6.4, ROSE, "swing", (.08, .1), lo=.7); line([(568, 453), (590, 452), (612, 448)], 1.6, INK, "swing", (.1, .15), lo=.5)
line([(572, 449), (576, 443), (580, 449)], 1.6, INK, "swing"); line([(600, 446), (604, 440), (608, 445)], 1.6, INK, "swing")

# 8. the last few: birds, going home
for x, y, s in ((668, 118, 1), (700, 100, .8), (728, 122, .7), (694, 138, .6), (120, 110, .75), (146, 98, .6)): line([(x - 11 * s, y - 3 * s), (x - 5 * s, y - 7 * s), (x, y), (x + 6 * s, y - 8 * s), (x + 12 * s, y - 4 * s)], 1.9 * s + .4, INK, "accent", (.15, .35), lo=.3)

if __name__ == "__main__":
    from PIL import Image, ImageDraw
    k = 3; im = Image.new("RGB", (W * k, H * k), "#f6f2ea"); d = ImageDraw.Draw(im)
    for col, P, g in strokes:
        for (x0, y0, w0), (x1, y1, w1) in zip(P, P[1:]):
            w = (w0 + w1) / 2 * k; d.line([(x0 * k, y0 * k), (x1 * k, y1 * k)], fill=col, width=max(1, round(w)))
    im.resize((W * 2, H * 2), Image.LANCZOS).save("oak.png"); print(len(strokes), "lines", sum(len(s[1]) for s in strokes), "points", made, "leaves")
