"""A cloud that says it isn't one: the drawing somebody signs for the first time."""
import math
from kite import cat
INK, VIO, ROSE = "#1f1b2e", "#7c5cff", "#ff5d8f"
strokes = []
def line(P, w, col=INK, taper=(.08, .12), lo=.4):
    q = cat(P, 2.6); n = len(q); strokes.append([col, [(x, y, w * (lo + (1 - lo) * math.sin(math.pi / 2 * min(1, i / (n - 1) / taper[0])) * math.sin(math.pi / 2 * min(1, (1 - i / (n - 1)) / taper[1])))) for i, (x, y) in enumerate(q)], "form"])
def arc(cx, cy, r, a, b, n=9, k=1): return [(cx + r * math.cos(math.radians(a + (b - a) * i / n)), cy + r * k * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
line([(236, 350)] + arc(252, 292, 58, 110, 262) + arc(330, 226, 74, 196, 312) + arc(452, 206, 82, 214, 336) + arc(556, 276, 66, 262, 412) + [(570, 346), (480, 354), (380, 352), (290, 355), (232, 348)], 9.5, VIO, (.02, .03), .7)
line([(358, 262), (359, 280)], 8, INK, (.1, .1), .9); line([(448, 260), (449, 278)], 8, INK, (.1, .1), .9)
line([(378, 296), (396, 312), (418, 311), (432, 294)], 6, INK); line([(330, 292), (344, 296)], 7, ROSE, (.1, .1), .8); line([(468, 290), (482, 292)], 7, ROSE, (.1, .1), .8)
for x, y in ((292, 388), (356, 404), (424, 390), (492, 406), (322, 446), (392, 458), (462, 448)): line([(x, y), (x - 6, y + 22), (x - 10, y + 34)], 6, VIO, (.1, .5), .3)
line([(150, 520), (260, 514), (400, 522), (560, 513), (668, 519)], 4.6, INK, (.1, .3), .2)
line([(214, 516), (210, 500), (202, 490)], 3.6); line([(222, 516), (228, 498), (238, 490)], 3.6); line([(600, 514), (597, 498), (590, 488)], 3.6); line([(608, 514), (614, 496), (622, 490)], 3.6)
