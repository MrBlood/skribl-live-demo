"""Four drawings that do something when they are touched: each its own strokes, and the ones the pen goes on to while a finger is on it.
`goes`: which of its own lines run back as the new ones come (by number), None where nothing leaves."""
import math, sys
sys.path[:0] = ['/home/user/skribl-live-demo/harness/tools']
from artdraw import INK, PURPLE, Stroke as S
from artworks import _sharp, _blob, _arc, cat
PINK, PALE, WARM, NIGHT, PAPER = '#ff6f91', '#d9ccff', '#ffcf6b', '#1a1530', '#f6f2ea'

def boat():
    base = [
        S([(18, 262), (92, 254), (150, 264), (232, 256), (306, 266), (384, 258), (470, 264), (548, 256), (628, 266), (706, 257), (798, 262)], 'gesture', PURPLE, size=9, weight=[(0, .5), (.5, 1), (1, .5)], taper=(.06, .1)),
        S(_sharp([(494, 226), (512, 258), (586, 258), (610, 224), (494, 226)]), 'contour', size=9, weight=[(0, .8), (.5, 1), (1, .8)]),
        S([(552, 224), (552, 128)], 'form', size=7, taper=(.05, .1)),
        S(_sharp([(558, 134), (600, 206), (558, 206), (558, 134)]), 'form', PINK, size=7),
        S([(520, 222), (520, 204), (528, 192), (537, 203), (537, 222)], 'detail', size=6),
        S(_blob(528, 184, 7, 7, turns=1.6, n=12), 'fill', size=9),
        S([(520, 208), (494, 196), (462, 178)], 'detail', size=4.5),
        S([(462, 178), (460, 230), (461, 292)], 'accent', size=2.6, taper=(.02, .02)),
        S([(120, 108), (134, 96), (146, 108), (158, 96), (172, 106)], 'accent', size=4.5),
        S([(206, 74), (217, 65), (227, 74), (237, 65), (248, 73)], 'accent', size=4),
        S(_blob(704, 92, 25, 25, turns=3, n=32), 'fill', PINK, size=19, pace=1.6),
    ]
    touch = [
        S([(742, 402), (690, 392), (610, 346), (500, 320), (380, 314), (262, 326), (170, 366), (116, 428), (106, 470)], 'gesture', PURPLE, size=12, weight=[(0, .7), (.45, 1), (1, .8)], taper=(.04, .05)),
        S([(106, 470), (122, 512), (180, 552), (290, 576), (410, 578), (530, 556), (630, 508), (700, 446), (744, 414)], 'gesture', PURPLE, size=12, weight=[(0, .8), (.5, 1), (1, .7)], taper=(.04, .05)),
        S([(740, 404), (762, 372), (790, 340), (806, 336), (802, 372), (784, 402), (806, 428), (806, 462), (776, 450), (744, 416)], 'contour', PURPLE, size=10, taper=(.05, .06)),
        S([(110, 474), (176, 490), (262, 488), (330, 456)], 'form', PURPLE, size=8, taper=(.05, .2)),
        S([(150, 520), (220, 528), (300, 522)], 'detail', PURPLE, size=5, taper=(.1, .3)),
        S([(186, 546), (250, 552), (322, 544)], 'detail', PURPLE, size=5, taper=(.1, .3)),
        S([(430, 520), (452, 566), (506, 594), (528, 584), (512, 548), (482, 514)], 'form', PURPLE, size=8, taper=(.06, .1)),
        S(_arc(352, 416, 17, 13, 200, 340, 8), 'detail', size=6),
        S(_blob(352, 422, 7, 7, turns=1.6, n=12), 'fill', size=9),
        S([(286, 318), (284, 270), (280, 212), (262, 176), (236, 172), (222, 190)], 'form', PURPLE, size=7, taper=(.05, .25), pace=1.4),
        S([(286, 230), (298, 186), (324, 170), (342, 186)], 'form', PURPLE, size=7, taper=(.05, .25), pace=1.4),
        S([(214, 214), (210, 226)], 'accent', PURPLE, size=5), S([(350, 208), (354, 221)], 'accent', PURPLE, size=5),
    ]
    for s in touch: s.pts = [(x - 16, y) for x, y in s.pts]
    return base, touch, None, PAPER

def dandelion():
    cx, cy = 330, 226
    def seed(x, y, a, long, big=1.0):      # out along its hair, and round the fluff at its end, in one line
        c, s = math.cos(a), math.sin(a); p = lambda u, v: (x + u * c - v * s, y + u * s + v * c); L = long
        return [p(0, 0), p(L * .5, 1.5), p(L, 0), p(L + 15 * big, -13 * big), p(L + 2, -1), p(L + 20 * big, -4 * big), p(L + 2, 0), p(L + 19 * big, 6 * big), p(L + 2, 1), p(L + 13 * big, 14 * big)]
    base = [
        S([(300, 610), (318, 520), (336, 420), (336, 320), (331, 244)], 'gesture', size=10, weight=[(0, 1), (1, .6)], taper=(.04, .06)),
        S([(308, 588), (260, 566), (214, 522), (176, 468), (212, 488), (246, 494), (262, 520), (292, 534), (306, 566)], 'contour', PURPLE, size=8, taper=(.06, .08)),
        S([(318, 566), (372, 548), (420, 500), (452, 452), (420, 466), (392, 470), (374, 498), (340, 512), (326, 540)], 'contour', PURPLE, size=8, taper=(.06, .08)),
        S(_blob(cx, cy, 12, 11, turns=2.2, n=20), 'fill', size=13),
    ]
    n0 = len(base); A = [(-90 + k * 360 / 21) for k in range(21)]; order = [(k * 8) % 21 for k in range(21)]; at = {}
    for k in order:
        a = math.radians(A[k]); long = 74 + (k * 37 % 11); at[k] = len(base)
        base.append(S(seed(cx + 13 * math.cos(a), cy + 13 * math.sin(a), a, long), 'accent', PURPLE if k % 3 else INK, size=4.2, pace=1.5, taper=(.05, .12)))
    # The ones the wind has: from the right of its head, up and away, each a little further and turned by the wind.
    go = [4, 6, 3, 7, 5, 2, 8, 1, 9]; fly = [(486, 176, -24), (520, 268, 4), (566, 108, -30), (604, 226, -8), (640, 330, 14), (668, 158, -22), (700, 60, -34), (738, 262, 2), (752, 128, -18)]
    touch = [S(seed(x, y, math.radians(r), 42, .92), 'accent', PURPLE if g % 3 else INK, size=4.2, pace=1.7, taper=(.05, .12)) for g, (x, y, r) in zip(go, fly)]
    return base, touch, [[at[g]] for g in go], PAPER

def pet():
    base = cat()
    touch = [
        S([(277, 218), (292, 200), (312, 195), (332, 201), (343, 214)], 'detail', size=8, taper=(.08, .1)),
        S([(383, 207), (396, 189), (416, 183), (436, 189), (446, 203)], 'detail', size=8, taper=(.08, .1)),
        S([(268, 243), (262, 254)], 'accent', PINK, size=5.5), S([(283, 244), (277, 255)], 'accent', PINK, size=5.5),
        S([(452, 230), (446, 241)], 'accent', PINK, size=5.5), S([(467, 228), (461, 239)], 'accent', PINK, size=5.5),
        S([(560, 178), (538, 150), (520, 128), (528, 106), (546, 106), (560, 124), (574, 104), (594, 106), (602, 128), (584, 152), (560, 178)], 'form', PINK, size=8, taper=(.03, .04)),
        S([(668, 96), (654, 78), (643, 65), (648, 51), (659, 51), (668, 62), (677, 50), (689, 52), (694, 66), (683, 80), (668, 96)], 'form', PINK, size=6.5, taper=(.03, .04)),
    ]
    return base, touch, [[18, 20, 22], [19, 21, 23]], PAPER

def night():
    w = lambda x, y, a, b: _sharp([(x, y), (x + a, y), (x + a, y + b), (x, y + b), (x, y + 2)])
    base = [
        S([(20, 486), (180, 462), (390, 452), (610, 462), (796, 484)], 'gesture', PALE, size=10, weight=[(0, .5), (.5, 1), (1, .5)], taper=(.06, .1)),
        S(_sharp([(238, 268), (238, 456), (520, 456), (520, 268)]), 'contour', PALE, size=9, weight=[(0, .8), (.5, 1), (1, .8)]),
        S(_sharp([(206, 288), (380, 124), (552, 288)]), 'contour', PALE, size=10, weight=[(0, .8), (.5, 1), (1, .85)]),
        S(_sharp([(452, 190), (452, 134), (488, 134), (488, 226)]), 'form', PALE, size=7.5),
        S(_sharp([(346, 456), (346, 344), (412, 344), (412, 456)]), 'form', PALE, size=7.5),
        S(w(270, 318, 48, 52), 'form', PALE, size=6.5), S(w(440, 318, 48, 52), 'form', PALE, size=6.5),
        S(_arc(380, 226, 21, 21, -90, 285, 22), 'form', PALE, size=6.5),
        S([(664, 470), (668, 400), (674, 330)], 'contour', PALE, size=11, weight=[(0, 1), (1, .6)], taper=(.05, .2)),
        S(_blob(676, 274, 74, 78, turns=3, n=46, start=.95), 'fill', PURPLE, size=30, peak=.95, pace=2, taper=(.03, .05)),
        S([(150, 70), (118, 82), (104, 112), (114, 146), (146, 160), (170, 152), (146, 140), (134, 112), (150, 70)], 'form', PALE, size=7, taper=(.03, .05)),
        S([(366, 462), (330, 510), (250, 604)], 'form', PALE, size=6, taper=(.05, .1)), S([(398, 462), (412, 520), (470, 606)], 'form', PALE, size=6, taper=(.05, .1)),
    ]
    def lit(x, y, a, b, step=9):      # back and forth, as a pen fills a pane
        n = max(2, round((b - 20) / step)); ys = [y + 10 + k * (b - 20) / n for k in range(n + 1)]; return [q for k, v in enumerate(ys) for q in ([(x + 10, v), (x + a / 2, v), (x + a - 10, v)] if k % 2 == 0 else [(x + a - 10, v), (x + a / 2, v), (x + 10, v)])]
    star = lambda x, y, r: [(x, y - r), (x, y + r), (x, y), (x - r, y), (x + r, y)]
    touch = [
        S(lit(440, 318, 48, 52), 'fill', WARM, size=13, pace=1.5, flat=True, peak=.9), S(lit(270, 318, 48, 52), 'fill', WARM, size=13, pace=1.5, flat=True, peak=.9),
        S(_blob(380, 226, 11, 11, turns=2, n=16), 'fill', WARM, size=15, pace=1.6),
        S(lit(346, 344, 66, 112), 'fill', WARM, size=14, pace=1.8, flat=True, peak=.9),
        S([(470, 126), (458, 104), (478, 82), (462, 58), (482, 30)], 'form', PALE, size=7, taper=(.06, .3), pace=1.2),
        S([(378, 470), (362, 516), (330, 580)], 'form', WARM, size=7, taper=(.1, .4)), S([(388, 470), (394, 520), (404, 588)], 'form', WARM, size=7, taper=(.1, .4)),
    ] + [S(star(x, y, r), 'accent', c, size=4.5, taper=(.05, .1)) for x, y, r, c in ((232, 92, 11, PALE), (300, 40, 8, PALE), (60, 210, 9, PALE), (566, 74, 12, WARM), (640, 130, 8, PALE), (756, 96, 11, PALE), (708, 40, 7, PALE), (190, 214, 7, PALE))]
    return base, touch, None, NIGHT
ALL = {'boat': boat, 'dandelion': dandelion, 'cat': pet, 'night': night}
