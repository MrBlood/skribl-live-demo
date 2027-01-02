"""Three drawings as a hand would perform them (harness/tools/handmotion.py: the pen's speed, its pressure, its pauses), for the page the owner can press."""
import json, math, sys
sys.path.insert(0, "/home/user/skribl-live-demo/harness/tools"); sys.path.insert(0, "/tmp/claude-0/s/828744287579/scratchpad/halo")
import handmotion as hm
from loops import scribble
A = "/home/user/skribl-live-demo/harness/tools/art/"
def perform(strokes, colors, base, pace=1.0, seed=3, gap=.55):
    t, last, out, box = 0, None, [], [1e9, 1e9, -1e9, -1e9]
    for n, (pts, col, big, pc) in enumerate(strokes):
        if len(pts) < 2: continue
        path = hm.catmull([tuple(p[:2]) for p in pts], 3.0); got = hm.stroke(path, pace=pace * pc, seed=seed + n)
        if last: t += hm.pause(last, path[0], seed=seed + n) * gap
        flat, lx, ly, lt, N = [], None, None, -1, len(got)
        for i, g in enumerate(got):
            g = tuple(g); x, y, tt, pr = g
            if lx is not None and i < N - 1 and math.hypot(x - lx, y - ly) < 2.6 and tt - lt < 50: continue
            flat += [round(x, 1), round(y, 1), round(big * (.28 + .72 * pr), 2), int(t + tt)]; lx, ly, lt = x, y, tt
            box = [min(box[0], x), min(box[1], y), max(box[2], x), max(box[3], y)]
        out.append({"c": colors[col], "p": flat}); t += got[-1][2]; last = path[-1]
    return {"strokes": out, "T": int(t), "box": [round(v) for v in box]}
if __name__ == "__main__":
    cat = json.load(open(A + "cat.json"))["strokes"]; BIG = {"gesture": 13, "contour": 12, "form": 9, "detail": 7.5, "accent": 6, "fill": 7}; PC = {"gesture": .95, "contour": .9, "form": 1, "detail": .85, "accent": 1.5, "fill": 2.2}
    skull = json.load(open(A + "skull.json"))["lines"]; out = []
    import random
    R = random.Random(11)
    def curls(path, r0, r1, every, squash=1.0):      # loops along a way, as a hand scribbles fur
        P, L = [], 0; q = hm.catmull(path, 4.0); tot = sum(math.dist(a, b) for a, b in zip(q, q[1:])); a = R.random() * 6
        for u, v in zip(q, q[1:]):
            d = math.dist(u, v)
            for m in range(6):
                f = (L + d * m / 6) / tot; r = (r0 + (r1 - r0) * f) * (1 + .28 * math.sin(a * .37) + .12 * math.sin(a * 1.9)); a += d / 6 / every * 6.283
                P.append((u[0] + (v[0] - u[0]) * m / 6 + r * math.cos(a), u[1] + (v[1] - u[1]) * m / 6 + r * squash * math.sin(a)))
            L += d
        return P
    mane = [(610 + 175 * math.cos(w), 330 + 165 * math.sin(w)) for w in [x / 10 * 3.9 - 2.55 for x in range(11)]]
    k = [[[(470, 250), (420, 190), (395, 110), (470, 150), (525, 185)], 0, 9, .9], [[(600, 170), (650, 120), (712, 78), (716, 150), (722, 215)], 0, 9, .9],
         [curls(mane, 34, 62, 24), 0, 6.5, 1.5], [curls(mane[::-1], 58, 30, 30), 0, 6, 1.6],
         [[(455, 262), (400, 285), (330, 318), (282, 352), (276, 392), (318, 410), (372, 404), (430, 398), (452, 430), (476, 468), (520, 496)], 0, 9.5, .85],
         [curls([(498, 330), (500, 332), (498, 335)], 3, 11, 1.1), 0, 10, .5], [[(290, 362), (304, 354), (312, 366), (298, 374), (290, 362)], 0, 11, .6],
         [curls([(600, 520), (625, 610), (610, 700), (590, 770)], 60, 92, 22, .8), 0, 6.5, 1.7], [curls([(560, 760), (620, 800), (690, 790)], 50, 40, 20, .7), 0, 6, 1.6],
         [[(540, 740), (528, 800), (532, 858), (500, 872), (556, 876)], 0, 9, .9], [[(640, 770), (640, 824), (646, 866), (612, 878), (676, 880)], 0, 9, .9],
         [curls([(700, 790), (790, 770), (850, 690), (840, 590), (790, 540)], 30, 17, 15), 0, 6, 1.5],
         [[(330, 380), (250, 372), (176, 352)], 0, 5.5, 1.4], [[(330, 390), (250, 398), (170, 398)], 0, 5.5, 1.4], [[(334, 400), (262, 424), (190, 446)], 0, 5.5, 1.4]]
    out.append({"name": "Curly", "paper": "#9861fd", "ink": "#111111", "deep": "#120c2e", **perform(k, ["#111111"], 9)})
    out.append({"name": "Cat", "paper": "#f6f2ea", "ink": "#1f1b2e", "deep": "#1f1b2e", **perform([(x["pts"], x["color"], BIG[x["role"]], PC[x["role"]]) for x in cat], {"ink": "#1f1b2e", "earpink": "#f3a6c8", "purple": "#7c5cff", "pink": "#ff7aa8"}, 9, pace=.9)})
    L = [x["pts"] if isinstance(x, dict) else x for x in skull]; print("skull", len(L), [len(x) for x in L][:20], list(skull[0])[:3] if not isinstance(skull[0], dict) else list(skull[0]))
    out.append({"name": "Skull", "paper": "#17131f", "ink": "#c9bcff", "deep": "#d9cfff", **perform([(x, 0, 10 if len(x) > 30 else 7.5, 1.0) for x in L], ["#c9bcff"], 9)})
    js = "window.DRAWINGS = " + json.dumps(out, separators=(",", ":")) + ";\n"; open("/tmp/claude-0/s/828744287579/scratchpad/halo/page3/drawings.js", "w").write(js)
    for d in out: print(d["name"], "takes", round(d["T"] / 1000, 1), "s;", len(d["strokes"]), "strokes,", sum(len(s["p"]) // 4 for s in d["strokes"]), "points; box", d["box"])
    print(len(js) // 1000, "KB")
    from PIL import Image, ImageDraw
    sheet = Image.new("RGB", (1500, 560), "white")
    for n, d in enumerate(out):
        x0, y0, x1, y1 = d["box"]; f = min(440 / (x1 - x0), 500 / (y1 - y0)); im = Image.new("RGB", (490, 560), d["paper"]); g = ImageDraw.Draw(im)
        for s in d["strokes"]:
            q = s["p"]; P = [(25 + (q[i] - x0) * f, 30 + (q[i + 1] - y0) * f, q[i + 2] * f) for i in range(0, len(q), 4)]
            for a, b in zip(P, P[1:]): g.line([a[:2], b[:2]], fill=s["c"], width=max(1, round((a[2] + b[2]) / 2)))
        sheet.paste(im, (n * 500, 0))
    sheet.save("/tmp/claude-0/s/828744287579/scratchpad/halo/three_drawings.png")
