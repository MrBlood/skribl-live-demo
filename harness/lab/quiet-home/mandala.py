"""A drawing that fills its paper: twelve petals, drawn one after another by a hand's own pace, violet and near black on a deep purple. Posted by Juno."""
import math, random, sys
sys.argv = sys.argv[:1]
import mkposts as m
R = random.Random(7); T = [0]; out = []
def stroke(pts, c, w, ms, pen=lambda u: .55 + .45 * math.sin(math.pi * min(1, max(0, u)))):
    n = max(6, int(ms / 14)); p = []
    for i in range(n + 1):
        u = i / n; e = u * u * (3 - 2 * u); k = e * (len(pts) - 1); a = min(len(pts) - 2, int(k)); f = k - a; x = pts[a][0] + (pts[a + 1][0] - pts[a][0]) * f + R.gauss(0, .25); y = pts[a][1] + (pts[a + 1][1] - pts[a][1]) * f + R.gauss(0, .25)
        p += [round(x, 1), round(y, 1), round(w * pen(u), 2), round(T[0] + ms * u)]
    T[0] += ms + 60; out.append({"c": c, "p": p})
C, V, K, P = 306, "#8f79ff", "#15101f", "#ff8fa3"
circ = lambda r, a0=-1.57: [(C + r * math.cos(a0 + 6.35 * i / 60), C + r * math.sin(a0 + 6.35 * i / 60)) for i in range(61)]
even = lambda u: .9
stroke(circ(286), V, 2.2, 1500, even); stroke(circ(176), V, 2, 1000, even); stroke(circ(120), V, 2, 800, even)
def petal(a, r0, r1, wide): return [(C + r * math.cos(a + d), C + r * math.sin(a + d)) for r, d in [(r0 + (r1 - r0) * i / 20, wide * math.sin(math.pi * (i / 20) ** .8)) for i in range(21)] + [(r1 - (r1 - r0) * i / 20, -wide * math.sin(math.pi * (1 - i / 20) ** .8)) for i in range(21)]]
for k in range(12): stroke(petal(-1.5708 + k * math.pi / 6, 172, 284, .2), K, 6.5, 620)
for k in range(24): stroke([(C + r * math.cos(k * math.pi / 12 + .1309), C + r * math.sin(k * math.pi / 12 + .1309)) for r in (120, 172)], V, 1.8, 120, even)
for k in range(12): stroke(petal(-1.5708 + k * math.pi / 6 + .2618, 44, 118, .2), V, 4, 380)
for k in range(8): stroke([(C + 30 * math.cos(k * math.pi / 4) + d, C + 30 * math.sin(k * math.pi / 4) + (d % 3)) for d in (-5, 5, -5, 5)], V, 7, 150, even)
stroke([(C + 9 * math.cos(i * .8) * (1 - i / 30), C + 9 * math.sin(i * .8) * (1 - i / 30)) for i in range(26)], P, 9, 620, even)
m.TEN["mandala"] = {"w": 612, "h": 612, "paper": "#2b1a4d", "strokes": out}
p = m.payload("mandala"); print(len(p["frames"][0]["strokes"]), "points,", T[0] / 1000, "s"); a = m.ask("juno", "/posts", {"words": "Sunday mandala", "payload": p}); print(str(a)[:160])
import json; j = json.load(open(m.S + "qh/posts.json")); j["mandala"] = a["post"]; json.dump(j, open(m.S + "qh/posts.json", "w"))
json.dump([j[k] for k in ("cat", "mandala", "sun", "curly", "bounce", "sea", "skull", "flower", "pug", "pears")], open(m.S + "qh/order.json", "w"))
