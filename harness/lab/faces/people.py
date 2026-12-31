"""Faces for the moving profile pictures (Dec 31): each as somebody would draw it, on a 700 square: what is always there, and what is drawn once more, right over it."""
import math, sys
sys.path.insert(0, '/home/user/skribl-live-demo/harness/tools')
from artdraw import INK, PURPLE, Stroke as S
import artworks
PINK, ROSE, SKIN = "#ff6f91", "#ff9db4", "#ffe3d3"


def arc(cx, cy, rx, ry, a0, a1, n=12):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def spun(cx, cy, rx, ry, turns=2.4, n=30):
    """Colour laid in with one loose spiral, from its edge to its middle."""
    return [(cx + rx * (1 - k / n) ** 0.85 * math.cos(-0.9 + 2 * math.pi * turns * k / n), cy + ry * (1 - k / n) ** 0.85 * math.sin(-0.9 + 2 * math.pi * turns * k / n)) for k in range(n + 1)]


def juno(turn=0.0, tilt=0.0, sway=0.0, eyes='open', mouth='smile', up=0.0, look=0.0):
    """A girl with a purple bob. `turn` -1..1 to her right or left, `tilt` in degrees about her neck, `sway` how far her hair swings, `up` how far she lifts, `look` where her eyes go."""
    N = (350, 560)
    def at(x, y, deep=0.0, hair=0.0):
        # deep: how near the front of her head it is (a nose 1, an ear -.5); hair: how much it swings
        x += turn * (deep * 46) + hair * sway * 34; y += -up * 14 + abs(turn) * deep * 2
        a = math.radians(tilt); dx, dy = x - N[0], y - N[1]
        return (N[0] + dx * math.cos(a) - dy * math.sin(a), N[1] + dx * math.sin(a) + dy * math.cos(a))
    P = lambda pts, deep=0.0, hair=0.0: [at(x, y, deep, hair) for x, y in pts]
    H = lambda pts, deep=0.0: [at(x, y, deep, max(0.0, min(1.0, (y - 250) / 230)) ** 1.4) for x, y in pts]      # hair swings from its roots
    out = []
    # her hair, laid in first as colour: the back of the bob, then the top
    out += [S(H([(196, 470), (182, 400), (184, 320), (204, 250), (244, 190), (300, 156), (364, 146), (430, 160), (484, 202), (518, 266), (528, 340), (524, 410), (510, 470)], -.25), 'fill', PURPLE, size=58, peak=1, flat=True, pace=1.7),
            S(H([(226, 462), (216, 396), (222, 322), (250, 250), (300, 206), (372, 188), (440, 210), (486, 268), (496, 340), (492, 404), (484, 458)], -.15), 'fill', PURPLE, size=46, peak=1, flat=True, pace=1.9)]
    # her face over it: skin first, up to her parting, and her neck
    out += [S(P([(400, 232), (388, 262), (352, 292), (420, 282), (440, 302)], .05), 'fill', SKIN, size=46, peak=1, flat=True, pace=2.0), S(P(spun(352, 392, 112, 122, 3.6, 44), .05), 'fill', SKIN, size=56, peak=1, flat=True, pace=2.0),
            S([(336, 520), (337, 570), (352, 598), (368, 570), (369, 520)], 'fill', SKIN, size=42, peak=1, flat=True, pace=2.0)]
    # neck and shoulders
    out += [S([(314, 520), (312, 566), (296, 590), (232, 612), (166, 650)], 'contour', INK, size=11, weight=[(0, .5), (.6, 1), (1, .7)]),
            S([(390, 520), (392, 566), (408, 590), (470, 612), (536, 650)], 'contour', INK, size=11, weight=[(0, .5), (.6, 1), (1, .7)]),
            S([(300, 592), (350, 622), (404, 592)], 'form', INK, size=7)]
    # the jaw, one sweep
    out += [S(P([(224, 330), (224, 392), (236, 448), (268, 498), (318, 528), (352, 534), (388, 528), (436, 498), (466, 448), (480, 392), (480, 330)], .02), 'gesture', INK, size=14, weight=[(0, .6), (.25, .85), (.55, 1.05), (.8, .9), (1, .6)])]
    # the fringe: colour over the brow, then its line
    out += [S(H([(402, 176), (352, 236), (290, 280), (226, 306)], .12), 'fill', PURPLE, size=50, peak=1, flat=True, pace=1.7),
            S(H([(408, 176), (440, 232), (474, 276), (492, 312)], .12), 'fill', PURPLE, size=44, peak=1, flat=True, pace=1.7),
            S(H([(300, 206), (260, 252), (226, 296)], .05), 'fill', PURPLE, size=44, peak=1, flat=True, pace=1.7)]
    out += [S(H([(196, 498), (166, 440), (152, 372), (160, 288), (194, 208), (252, 150), (326, 122), (398, 124), (468, 156), (520, 216), (548, 296), (552, 380), (536, 446), (508, 498)], -.25), 'gesture', INK, size=14, weight=[(0, .7), (.3, 1), (.6, .85), (1, .75)]),
            S(H([(196, 498), (222, 494), (236, 474), (232, 440)], -.1), 'contour', INK, size=11),
            S(H([(508, 498), (482, 494), (470, 474), (474, 440)], -.1), 'contour', INK, size=11),
            S(H([(404, 134), (384, 196), (336, 252), (276, 292), (222, 314)], .12), 'contour', INK, size=11, weight=[(0, .5), (.6, 1), (1, .6)]),
            S(H([(404, 134), (430, 206), (464, 264), (496, 318)], .12), 'contour', INK, size=11, weight=[(0, .5), (.6, 1), (1, .6)]),
            S(H([(352, 152), (300, 188), (254, 236)], .0), 'detail', '#4a2fc9', size=6), S(H([(446, 178), (484, 226), (508, 284)], .0), 'detail', '#4a2fc9', size=6)]
    # her brows, her eyes, her nose
    lift = 6 if mouth == 'laugh' else 0
    out += [S(P([(254, 346 - lift), (276, 334 - lift), (304, 337 - lift)], .7), 'detail', INK, size=8), S(P([(400, 337 - lift), (428, 334 - lift), (450, 346 - lift)], .7), 'detail', INK, size=8)]
    out += open_eyes(P, look) if eyes == 'open' else shut_eyes(P, eyes)
    out += [S(P([(350, 404), (342, 430), (354, 438)], 1.0), 'detail', INK, size=6.5)]
    if mouth == 'smile':
        out += [S(P([(312, 470), (330, 484), (352, 489), (375, 484), (394, 468)], .85), 'form', INK, size=9.5), S(P([(340, 505), (352, 508), (366, 505)], .85), 'accent', INK, size=4.5)]
    elif mouth == 'laugh':
        out += [S(P(spun(353, 486, 34, 20, 2.2, 24), .85), 'fill', '#7a1f3c', size=17, peak=1, flat=True), S(P(spun(353, 499, 20, 8, 1.6, 16), .85), 'fill', PINK, size=11, peak=1, flat=True),
                S(P([(306, 464), (330, 468), (353, 469), (378, 468), (402, 462), (394, 490), (374, 510), (352, 515), (330, 510), (313, 490), (306, 464)], .85), 'form', INK, size=9)]
    elif mouth == 'small':
        out += [S(P([(326, 478), (352, 486), (380, 476)], .85), 'form', INK, size=9)]
    # and a little colour, last
    out += [S(P(spun(262, 446, 22, 13, 1.8, 18), .55), 'fill', ROSE, size=12, peak=.9, flat=True), S(P(spun(444, 446, 22, 13, 1.8, 18), .55), 'fill', ROSE, size=12, peak=.9, flat=True)]
    return out


def open_eyes(P, look=0.0):
    out = []
    for c, s in ((286, -1), (418, 1)):
        out += [S(P(spun(c, 390, 19, 20, 2.2, 22), .75), 'fill', '#ffffff', size=16, peak=1, flat=True), S(P(spun(c + 2 + look * 9, 392, 12.5, 14.5, 2.2, 22), .75), 'fill', INK, size=10, peak=1, flat=True),
                S(P([(c + 6 + look * 9, 386), (c + 7 + look * 9, 387)], .75), 'accent', '#ffffff', size=8, peak=1, flat=True),
                S(P([(c - s * 27, 390), (c - s * 18, 374), (c, 366), (c + s * 18, 371), (c + s * 28, 386), (c + s * 38, 380)], .75), 'form', INK, size=10, weight=[(0, .5), (.45, 1), (.85, .9), (1, .5)])]
    return out


def shut_eyes(P, how='shut'):
    out = []
    for c, s in ((286, -1), (418, 1)):
        if how == 'happy':
            out += [S(P([(c - 27, 400), (c - 15, 384), (c, 378), (c + 15, 384), (c + 27, 400)], .75), 'form', INK, size=10)]
        else:
            out += [S(P([(c - 28, 392), (c - 15, 402), (c, 406), (c + 15, 402), (c + 28, 392)], .75), 'form', INK, size=10), S(P([(c + s * 22, 399), (c + s * 31, 408)], .75), 'accent', INK, size=6), S(P([(c + s * 10, 405), (c + s * 14, 417)], .75), 'accent', INK, size=6)]
    return out


# ---- placed in the circle: (x, y, side) of the 700 square that fills the Pad's own 707 ------------------------------------------------------------------
ROOM = {'juno': (80, 92, 540), 'pug': (112, 14, 474), 'cat': (72, 6, 470), 'snail': (18, 20, 664)}


def placed(strokes, sq, to=707):
    k = to / sq[2]
    return [S([((x - sq[0]) * k, (y - sq[1]) * k) for x, y in s.pts], s.role, s.color, size=max(2.0, s.size * k), pace=s.pace, peak=s.peak, taper=s.taper, bend=s.bend, weight=s.weight, tool=s.tool, flat=s.flat, brush=s.brush) for s in strokes]


def fit700(strokes):
    xs = [x for s in strokes for x, _ in s.pts]; ys = [y for s in strokes for _, y in s.pts]
    k = 620 / max(max(xs) - min(xs), max(ys) - min(ys)); ox, oy = 350 - k * (max(xs) + min(xs)) / 2, 350 - k * (max(ys) + min(ys)) / 2
    return [S([(x * k + ox, y * k + oy) for x, y in s.pts], s.role, s.color, size=max(2, s.size * k), pace=s.pace, peak=s.peak, taper=s.taper, bend=s.bend, weight=s.weight, flat=s.flat) for s in strokes]


def rub(pts, size): return S(pts, "fill", INK, size=size / 3, tool='eraser', peak=1, flat=True, pace=1.6)


def pug_shut():
    tan = '#fbe1c0'
    return [S(spun(297, 243, 33, 29, 2.8, 34), 'fill', tan, size=24, peak=1, flat=True), S([(280, 218), (300, 211), (320, 214), (334, 224), (328, 240), (318, 262)], 'fill', tan, size=20, peak=1, flat=True),
            S(spun(456, 191, 39, 30, 2.8, 34), 'fill', tan, size=26, peak=1, flat=True), S(spun(486, 186, 11, 13, 1.8, 16), 'fill', tan, size=20, peak=1, flat=True),
            S([(352, 228), (340, 244), (333, 262), (331, 290)], 'detail', INK, size=9.5, peak=.95, flat=True),
            S([(266, 238), (282, 254), (302, 258), (322, 248)], 'form', INK, size=10.5, peak=.95, flat=True), S([(424, 194), (440, 209), (464, 211), (490, 196)], 'form', INK, size=10.5, peak=.95, flat=True)]


def cat_shut():
    return [rub([(196, 250), (240, 224), (282, 246), (240, 270), (204, 254), (240, 246), (276, 246)], 34), rub([(326, 236), (370, 208), (408, 226), (372, 256), (332, 238), (372, 230), (402, 228)], 34),
            S([(208, 246), (226, 260), (248, 262), (272, 246)], 'form', INK, size=8.5), S([(338, 230), (356, 244), (378, 244), (402, 226)], 'form', INK, size=8.5)]


def snail_in():
    return [rub([(474, 246), (580, 246), (476, 274), (580, 278), (472, 302), (572, 306), (470, 330), (560, 336), (468, 358), (552, 364), (470, 384), (548, 388)], 44),
            S([(478, 414), (484, 392), (484, 376), (494, 364), (504, 372), (505, 386), (512, 370), (524, 366), (530, 380), (526, 396), (530, 416)], 'form', PURPLE, size=11, weight=[(0, .9), (.5, .8), (1, .9)])]


FACES = {'juno': (lambda: juno(), lambda: shut_eyes(lambda pts, deep=0: pts)), 'pug': (lambda: fit700(artworks.pug()), pug_shut), 'cat': (lambda: fit700(artworks.cat()), cat_shut), 'snail': (lambda: fit700(artworks.snail()), snail_in)}



# ---- a Flip of her: twelve pages, eight a second ----------------------------------------------------------------------------------------------------------
PAGES = [dict(), dict(turn=-.35, look=-.6, sway=.25, tilt=-1), dict(turn=-.8, look=-1, sway=.7, tilt=-3), dict(turn=-.85, look=-1, sway=.1, tilt=-3.5), dict(turn=-.3, look=.2, sway=-.8, tilt=-1, eyes='shut'),
         dict(turn=.25, look=.5, sway=-.5, tilt=2, mouth='small'), dict(turn=.2, sway=-.1, tilt=3, up=-.3, eyes='happy', mouth='laugh'), dict(turn=.1, sway=.3, tilt=-2, up=.7, eyes='happy', mouth='laugh'),
         dict(turn=.2, sway=-.45, tilt=4, up=.2, eyes='happy', mouth='laugh'), dict(turn=.1, sway=.45, tilt=-1.5, up=.7, eyes='happy', mouth='laugh'), dict(turn=.05, sway=-.2, tilt=1, up=.1, eyes='happy'), dict(sway=.1, tilt=.3)]
