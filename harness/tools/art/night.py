"""A little house by the water, at night: the drawing for the whole-song mock (FUTURE.md 6bf), written
as artworks.py's are, each stroke in the order it is drawn, and in the song's order (night_song.py): the
far shore and the moon (intro), the house and the pier (verse), the lights and the stars (chorus), a boat
and a cat (verse), all of it on the water (chorus), the smoke's heart (outro). FIRST says which line
begins each part. 131 lines; drawn through the real Pad at 0.62 of the hand's pace and 0.55 of its pauses
it took two and a quarter minutes, 88.5 seconds as it replays. The app does not use it yet.

    artdraw.draw(page, night.ALL, tempo=.62, pause_tempo=.55)      on a 4:3 canvas in night.NIGHT"""
import math, pathlib, sys
_T = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(_T), str(_T.parent)]
from artdraw import Stroke as S
from artworks import _sharp, _blob
NIGHT, LINE, PUR, WARM, PINK = "#19143a", "#d6ccff", "#7c5cff", "#ffd58c", "#ff7f9f"
W, H = 816, 612
def ring(cx, cy, rx, ry, a0=-110, turn=372, n=26):
    return [(cx + rx * math.cos(math.radians(a0 + turn * k / n)), cy + ry * math.sin(math.radians(a0 + turn * k / n))) for k in range(n + 1)]
def star(x, y, r, c=LINE, k=0):
    """One flick: down, back up and across, the way a hand jots a star."""
    if r <= 3.2: return S([(x - .8, y - .5), (x + .9, y + .6)], "accent", c, size=r * 1.7, taper=(0, 0), flat=True, peak=.9, pace=1.0)
    return S(_sharp([(x, y - r), (x - r * .06, y + r), (x - r * .16, y + r * .1), (x - r, y + r * .04), (x + r, y - r * .06)], 1.2), "accent", c, size=2.6, taper=(.05, .12), pace=.95)
def dash(x, y, w, c, sz=4.2, bow=1.2): return S([(x - w / 2, y + bow * .3), (x, y - bow), (x + w / 2, y + bow * .4)], "accent", c, size=sz, taper=(.22, .3), pace=1.05)
P = {}
P["intro"] = [
    S([(24, 352), (54, 322), (82, 316), (108, 330)], "form", PUR, size=6.5, weight=[(0, .5), (.5, 1), (1, .6)]),
    S([(366, 338), (430, 292), (486, 300), (548, 330), (612, 296), (668, 304), (728, 338), (790, 318)], "form", PUR, size=6.5, weight=[(0, .6), (.5, 1), (1, .5)]),
    S([(372, 378), (520, 381), (660, 377), (792, 380)], "detail", LINE, size=4.2, weight=[(0, .5), (.5, 1), (1, .5)]),
    S(ring(690, 122, 48, 48), "contour", WARM, size=8, weight=[(0, .6), (.5, 1), (1, .7)], taper=(.04, .1)),
    S(_blob(690, 122, 41, 41, turns=3.6, n=54), "fill", WARM, size=13, taper=(.03, .04), pace=1.7, peak=.95),
    S([(24, 478), (92, 452), (190, 444), (330, 445), (424, 449)], "gesture", LINE, size=10, weight=[(0, .5), (.5, 1), (1, .8)]),
]
P["verse1"] = [
    S(_sharp([(120, 346), (120, 443), (334, 443), (334, 346)]), "contour", LINE, size=8.5, weight=[(0, .75), (.5, 1), (1, .8)]),
    S(_sharp([(88, 356), (227, 236), (366, 356)]), "gesture", LINE, size=10.5, weight=[(0, .85), (.45, .8), (.5, .55), (.55, .8), (1, .9)]),
    S([(110, 349), (227, 351), (346, 349)], "form", LINE, size=6),
    S(_sharp([(284, 282), (284, 226), (312, 226), (312, 306)]), "contour", LINE, size=7.5),
    S([(204, 442), (203, 392), (208, 374), (227, 366), (246, 374), (251, 392), (250, 442)], "contour", LINE, size=7),
    S([(240, 409), (241.5, 410)], "accent", WARM, size=6.5, taper=(0, 0), flat=True, pace=1.0),
    S(_sharp([(142, 374), (142, 412), (184, 412), (184, 374), (141, 374)]), "form", LINE, size=6),
    S([(163, 375), (163, 411)], "detail", LINE, size=4), S([(143, 393), (183, 393)], "detail", LINE, size=4),
    S(_sharp([(270, 374), (270, 412), (312, 412), (312, 374), (269, 374)]), "form", LINE, size=6),
    S([(291, 375), (291, 411)], "detail", LINE, size=4), S([(271, 393), (311, 393)], "detail", LINE, size=4),
    S(ring(227, 304, 16, 16), "form", LINE, size=5.5),
    S([(200, 268), (166, 340)], "detail", PINK, size=4.6, pace=1.1), S([(180, 285), (148, 340)], "detail", PINK, size=4.6, pace=1.1), S([(160, 302), (130, 340)], "detail", PINK, size=4.6, pace=1.1),
    S([(254, 268), (270, 303)], "detail", PINK, size=4.6, pace=1.1), S([(322, 324), (330, 340)], "detail", PINK, size=4.6, pace=1.1), S([(276, 316), (290, 340)], "detail", PINK, size=4.6, pace=1.1),
    S([(424, 449), (540, 450), (668, 449)], "contour", LINE, size=9), S(_sharp([(668, 449), (667, 463), (548, 464), (424, 462)]), "form", LINE, size=6),
    S([(458, 465), (457, 516)], "contour", LINE, size=7.5), S([(518, 465), (518, 522)], "contour", LINE, size=7.5), S([(580, 465), (579, 516)], "contour", LINE, size=7.5), S([(642, 465), (642, 524)], "contour", LINE, size=7.5),
    S([(654, 448), (655, 376), (655, 318)], "contour", LINE, size=6.5), S([(655, 319), (650, 303), (634, 300), (625, 312)], "form", LINE, size=5.5),
    S(_sharp([(612, 334), (617, 317), (633, 317), (638, 334), (611, 334)]), "form", LINE, size=5),
    S([(313, 234), (376, 300), (456, 324), (552, 316), (641, 299)], "detail", LINE, size=3.6, weight=[(0, 1), (1, 1)], pace=1.0),
]
import bisect
_str = [(313, 234), (376, 300), (456, 324), (552, 316), (641, 299)]
import handmotion as hm
_c = hm.catmull(_str, 1.0)
def on(u): return _c[int(u * (len(_c) - 1))]
BULB = [on(u) for u in (.07, .16, .25, .34, .43, .52, .61, .70, .79, .88)]
def bulb(x, y): return S(_blob(x, y + 9, 5.2, 6, turns=1.7, n=14), "fill", WARM, size=6.2, taper=(.02, .02), pace=1.5)
def glow(x, y, w, h): return S([(x - w, y - h), (x + w, y - h * .62), (x - w, y - h * .25), (x + w, y + h * .12), (x - w, y + h * .5), (x + w, y + h * .82), (x - w * .5, y + h)], "fill", WARM, size=11.5, taper=(.02, .02), pace=2.2, peak=.95)
def pane(x, y): return glow(x, y, 4.2, 4.4)
STARS = [(56, 92, 9), (420, 70, 10), (560, 60, 8), (112, 168, 7), (500, 150, 10), (344, 150, 6), (250, 66, 8), (600, 210, 7), (772, 214, 8), (32, 230, 6), (430, 214, 3), (196, 118, 3), (762, 48, 7), (470, 36, 3), (90, 262, 3), (560, 250, 3)]
c1 = [glow(163, 393, 13, 12), glow(291, 393, 13, 12), S(_blob(227, 304, 8, 8, turns=1.8, n=16), "fill", WARM, size=9, taper=(.02, .02), pace=1.5),
      S([(619, 326), (631, 326), (620, 330)], "fill", WARM, size=8, taper=(.02, .02), pace=1.2)]
P["chorus1"] = [c1[0], star(*STARS[0]), bulb(*BULB[0]), star(*STARS[1]), c1[1], bulb(*BULB[1]), star(*STARS[2]), bulb(*BULB[2]), c1[2], star(*STARS[3]), bulb(*BULB[3]), star(*STARS[4]), c1[3], bulb(*BULB[4]), star(*STARS[5]), bulb(*BULB[5]),
    star(*STARS[6]), bulb(*BULB[6]), star(*STARS[7]), bulb(*BULB[7]), star(*STARS[8]), bulb(*BULB[8]), star(*STARS[9]), bulb(*BULB[9]), star(*STARS[10]), star(*STARS[11]), star(*STARS[12]), star(*STARS[13]), star(*STARS[14]), star(*STARS[15])]
def C(p, k=1.24): return [(577 + (x - 577) * k, 448 + (y - 448) * k) for x, y in p]
P["verse2"] = [
    S([(196, 528), (216, 560), (262, 574), (352, 574), (398, 560), (424, 524)], "gesture", LINE, size=9, weight=[(0, .7), (.5, 1), (1, .7)]),
    S([(196, 528), (250, 540), (310, 543), (370, 539), (424, 524)], "contour", LINE, size=7),
    S([(214, 548), (270, 558), (350, 558), (406, 546)], "detail", PUR, size=5),
    S(_sharp([(268, 541), (270, 532), (344, 532), (346, 541)]), "detail", LINE, size=5),
    S([(300, 535), (356, 520), (450, 556), (478, 568)], "form", LINE, size=5, weight=[(0, .7), (1, 1)]), S([(470, 560), (486, 566), (494, 577), (476, 573), (468, 562)], "form", LINE, size=5),
    S([(402, 535), (404, 500), (404, 484)], "form", LINE, size=5), S(_sharp([(396, 502), (394, 486), (414, 486), (412, 502), (395, 502)]), "form", LINE, size=4.6),
    # the cat, at the end of the pier, looking up at the moon: painted over the shore behind her first
    S(C([(574, 440), (572, 420), (580, 404), (584, 440), (590, 404), (591, 440)]), "fill", NIGHT, size=20, taper=(.02, .02), pace=1.8, peak=1), S(C(_blob(587, 385, 9, 8, turns=1.4, n=12)), "fill", NIGHT, size=16, taper=(.02, .02), pace=1.6, peak=1),
    S(C([(560, 447), (556, 424), (564, 404), (576, 396)]), "contour", LINE, size=8), S(C([(576, 396), (573, 384), (576, 376), (586, 372), (597, 375), (601, 385), (596, 394), (587, 397)]), "contour", LINE, size=7),
    S(_sharp(C([(576, 377), (574, 362), (585, 371)]), 2.4), "form", LINE, size=6), S(_sharp(C([(589, 371), (598, 361), (600, 377)]), 2.4), "form", LINE, size=6),
    S(C([(589, 398), (594, 416), (594, 446)]), "contour", LINE, size=7.5), S(C([(583, 420), (581, 446)]), "detail", LINE, size=5),
    S(C([(560, 446), (548, 456), (543, 474), (549, 490), (541, 499), (534, 494)]), "contour", LINE, size=7.5, taper=(.04, .25)),
    S(C([(581, 383), (582.2, 383.6)]), "accent", WARM, size=5, taper=(0, 0), flat=True, pace=1.0), S(C([(593, 382), (594.2, 382.6)]), "accent", WARM, size=5, taper=(0, 0), flat=True, pace=1.0),
    S(C([(587, 388), (588.4, 389)]), "accent", PINK, size=4.4, taper=(0, 0), flat=True, pace=1.0),
    S(C([(597, 387), (613, 383)]), "accent", LINE, size=2.4, taper=(.05, .5), pace=.9),
    S(C([(597, 389), (614, 389)]), "accent", LINE, size=2.4, taper=(.05, .5), pace=.9),
    S(C([(597, 391), (612, 395)]), "accent", LINE, size=2.4, taper=(.05, .5), pace=.9),
    S(C([(577, 387), (561, 383)]), "accent", LINE, size=2.4, taper=(.05, .5), pace=.9),
    S(C([(577, 389), (560, 389)]), "accent", LINE, size=2.4, taper=(.05, .5), pace=.9),
    S(C([(577, 391), (562, 395)]), "accent", LINE, size=2.4, taper=(.05, .5), pace=.9),
    S([(298, 220), (306, 204), (292, 190), (304, 172), (296, 158)], "accent", LINE, size=5, taper=(.1, .3), pace=1.0),
]
path = [(690, 394, 30), (694, 407, 46), (686, 420, 38), (697, 434, 64), (688, 450, 50), (700, 467, 82), (690, 486, 58), (704, 506, 96), (694, 528, 66)]
refl = [(163, 474, 24), (170, 487, 34), (160, 501, 26), (291, 470, 24), (284, 483, 34), (294, 497, 24)]
P["chorus2"] = [S([(400, 494), (409, 494), (401, 497)], "fill", WARM, size=8, taper=(.02, .02), pace=1.2)]
bl = [(436, 484), (486, 492), (548, 512), (612, 486), (470, 508), (598, 504), (424, 502), (560, 484)]
more = [(384, 40, 7), (142, 40, 8), (612, 30, 3), (34, 150, 3), (352, 96, 3), (706, 232, 7), (520, 100, 3), (786, 130, 3)]
seq = [dash(x, y, w, WARM, 5) for x, y, w in path]; rs = [dash(x, y, w, WARM, 4.6) for x, y, w in refl]; bs = [dash(x, y, 15, WARM, 4.2) for x, y in bl]; ms = [star(*m) for m in more]
order = []
for i in range(9):
    order.append(seq[i])
    if i < 6: order.append(rs[i])
    if i < 8: order.append(bs[i])
    if i < 8: order.append(ms[i])
shoot = S([(262, 30), (190, 62), (112, 104), (74, 126)][::-1][::-1], "accent", WARM, size=5, taper=(.5, .04), pace=1.7)
order.insert(17, shoot); P["chorus2"] += order
P["outro"] = [
    S([(560, 566), (610, 560), (664, 566)], "detail", PUR, size=4.6), S([(622, 590), (680, 583), (742, 590)], "detail", PUR, size=4.6), S([(64, 548), (110, 542), (156, 548)], "detail", PUR, size=4.6), S([(520, 596), (556, 592), (590, 597)], "detail", PUR, size=4.6),
    S([(300, 146), (284, 128), (280, 112), (290, 103), (300, 113)], "contour", PINK, size=6.5, taper=(.1, .05)), S([(300, 113), (311, 102), (322, 111), (317, 128), (300, 146)], "contour", PINK, size=6.5, taper=(.05, .12)),
]
PARTS = list(P); ALL = [s for k in PARTS for s in P[k]]; FIRST = {}; n = 0
for k in PARTS: FIRST[k] = n; n += len(P[k])
if __name__ == "__main__":
    import json; print({k: len(v) for k, v in P.items()}, len(ALL), FIRST)
