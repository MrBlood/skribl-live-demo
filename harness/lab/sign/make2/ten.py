"""Ten posts to watch one after the other, each on a paper of its own: real performances where the repo has them (skribl/static/help/demos, drawn through the real
Pad), the rest by a hand's own rules (harness/tools/handmotion.py). Writes ten.json: [{name, payload, ...}], payloads the site takes as they are."""
import base64, io, json, math, random, sys
R_ = "/home/user/skribl-live-demo/"; sys.path[:0] = [R_ + "harness/tools", "/tmp/claude-0/s/369627140072/scratchpad/q"]
import handmotion as hm
D = R_ + "skribl/static/help/demos/"; W, H = 531, 944
INK = "#1f1b2e"
def relay(name, box, size=(W, H), paper="#f6f2ea", inks=None, flipx=False):
    """A recorded performance laid out again on a paper of another shape: where and how large, never when or how hard."""
    d = json.load(open(D + name + ".json")); P = [p for f in d["frames"] for p in f["strokes"]]
    x0, y0, x1, y1 = min(p["x"] for p in P), min(p["y"] for p in P), max(p["x"] for p in P), max(p["y"] for p in P); X0, Y0, X1, Y1 = box
    k = min((X1 - X0) / (x1 - x0), (Y1 - Y0) / (y1 - y0)); ox, oy = (X0 + X1) / 2 - (x0 + x1) / 2 * k, (Y0 + Y1) / 2 - (y0 + y1) / 2 * k
    for f in d["frames"]:
        for p in f["strokes"]: p.update(x=round(p["x"] * k + ox, 1), y=round(p["y"] * k + oy, 1), size=round(p["size"] * k, 2)); p["color"] = (inks or {}).get(p["color"], p["color"])
        f["background"] = {"color": paper}
    d["background"] = {"color": paper}; d["canvasSize"] = {"cssWidth": size[0], "cssHeight": size[1]}; return d
def perform(strokes, paper, size=(W, H), seed=3, gap=.55, rests=None, photo=None, music=None):
    """Lines as a hand would draw them: [(points, colour, width, pace)], `rests` {stroke: ms} where it stopped to look."""
    pts, groups, t, last = [], [], 0, None
    for n, (path, col, big, pc) in enumerate(strokes):
        path = hm.catmull([tuple(p[:2]) for p in path], 2.0); got = hm.stroke(path, pace=pc, seed=seed + n)
        if last: t += hm.pause(last, path[0], seed=seed + n) * gap
        t += (rests or {}).get(n, 0); lx = ly = None; lt = -1; m = 0
        for i, g in enumerate(got):
            x, y, tt, pr = tuple(g)
            if lx is not None and i < len(got) - 1 and math.hypot(x - lx, y - ly) < 1.9 and tt - lt < 42: continue
            pts.append({"x": round(x, 1), "y": round(y, 1), "t": int(t + tt), "color": col, "size": round(big * (.28 + .72 * pr), 2), **({"start": True} if m == 0 else {})}); lx, ly, lt = x, y, tt; m += 1
        groups.append(m); t += got[-1][2]; last = path[-1]
    f = {"strokes": pts, "strokeGroups": groups, "background": {"color": paper}, **({"photo": photo} if photo else {}), **({"music": music} if music else {})}
    return {"frames": [f], "background": {"color": paper}, "canvasSize": {"cssWidth": size[0], "cssHeight": size[1]}, "playbackMode": "replay", "version": 2, "schemaVersion": 2, "playSpeed": "auto"}
ring = lambda cx, cy, rx, ry, a0=0, a1=6.5, n=26, w=0: [(cx + (rx + w * math.sin(a * 2.3)) * math.cos(a), cy + (ry + w * math.cos(a * 1.7)) * math.sin(a)) for a in [a0 + (a1 - a0) * i / (n - 1) for i in range(n)]]      # noqa: E731

# 1. CURLY: black on purple, and its legs run on under the words, as a tall drawing's do.
def curly():
    src = json.loads(open("draft/drawings.js").read()[len("window.DRAWINGS = "):].rstrip().rstrip(";"))[0]; x0, y0, x1, y1 = src["box"]; X0, Y0, X1, Y1 = 34, 170, 497, 868
    k = min((X1 - X0) / (x1 - x0), (Y1 - Y0) / (y1 - y0)); ox, oy = (X0 + X1) / 2 - (x0 + x1) / 2 * k, (Y0 + Y1) / 2 - (y0 + y1) / 2 * k; pts, groups = [], []
    for s in src["strokes"]:
        q = s["p"]; groups.append(len(q) // 4); pts += [{"x": round(q[i] * k + ox, 1), "y": round(q[i + 1] * k + oy, 1), "t": q[i + 3], "color": "#111111", "size": round(q[i + 2] * k, 2), **({"start": True} if not i else {})} for i in range(0, len(q), 4)]
    f = {"strokes": pts, "strokeGroups": groups, "background": {"color": "#9861fd"}}; return {"frames": [f], "background": {"color": "#9861fd"}, "canvasSize": {"cssWidth": W, "cssHeight": H}, "playbackMode": "replay", "version": 2, "schemaVersion": 2}
# 5. A FLOWER IN THREE INKS, the commonest of them too pale to read on white.
def flower():
    Y, G, B = "#ffc928", "#2f8f4e", "#7a4322"; cx, cy, S = 262, 318, []
    def petal(a, r0=44, r1=150, w=.27): return [(cx + r0 * math.cos(a - w * .7), cy + r0 * math.sin(a - w * .7)), (cx + (r0 + r1) * .55 * math.cos(a - w * 1.25), cy + (r0 + r1) * .55 * math.sin(a - w * 1.25)), (cx + r1 * math.cos(a - w * .45), cy + r1 * math.sin(a - w * .45)), (cx + (r1 + 12) * math.cos(a), cy + (r1 + 12) * math.sin(a)), (cx + r1 * math.cos(a + w * .45), cy + r1 * math.sin(a + w * .45)), (cx + (r0 + r1) * .55 * math.cos(a + w * 1.25), cy + (r0 + r1) * .55 * math.sin(a + w * 1.25)), (cx + r0 * math.cos(a + w * .7), cy + r0 * math.sin(a + w * .7))]
    S.append((ring(cx, cy, 40, 38), B, 7, .9))
    for i in range(12): S.append((petal(i * 6.283 / 12 - 1.5, r1=150 + 9 * math.sin(i * 2.1)), Y, 9, .95))
    for i in range(12):      # each petal filled, back and forth, out from the middle
        a = i * 6.283 / 12 - 1.5; z = []
        for m in range(13): r = 56 + 7.4 * m; s = (.2 * math.sin(m / 12 * 3.1) + .05) * (1 if m % 2 else -1); z.append((cx + r * math.cos(a + s), cy + r * math.sin(a + s)))
        S.append((z, Y, 10, 2.2))
    S += [([(cx + r * math.cos(a), cy + r * math.sin(a)) for a, r in [(m * .62, 34 - m * .62) for m in range(50)]], B, 5, 1.9), ([(262, 484), (250, 600), (268, 730), (258, 900)], G, 9, .8)]
    for s, y in ((-1, 640), (1, 730)): S += [([(260, y), (260 + s * 60, y - 62), (260 + s * 140, y - 74), (260 + s * 176, y - 50), (260 + s * 130, y - 8), (260 + s * 60, y + 8), (260, y + 4)], G, 7, .9), ([(262, y), (260 + s * 80, y - 34), (260 + s * 158, y - 50)], G, 4.5, 1.1)] + [([(260 + s * (50 + 30 * m), y - 22 - 8 * m), (260 + s * (64 + 30 * m), y - 50 - 4 * m)], G, 3.5, 1.3) for m in range(3)]
    return perform(S, "#ffffff", seed=11, gap=.5)
# 8. OUT PAST THE BUOY: a pale ink on navy, and a song with it.
def sea(song):
    C, S = "#ffd9a6", []
    w = lambda y, n, amp, x0, x1, ph: [(x0 + (x1 - x0) * i / (n * 8), y + amp * math.sin(i / 8 * 6.283 + ph)) for i in range(n * 8 + 1)]      # noqa: E731
    S += [(ring(366, 236, 62, 61), C, 5.5, .8), ([(40, 430), (150, 426), (270, 431), (390, 427), (492, 430)], C, 3.5, 1.0)]
    S += [([(120, 410), (150, 428), (214, 430), (240, 408), (120, 410)], C, 5.5, .9), ([(182, 408), (181, 340), (183, 268)], C, 4.5, .9), ([(190, 276), (214, 330), (236, 392), (190, 394), (190, 276)], C, 4.5, .9), ([(175, 300), (152, 350), (136, 392), (175, 393), (175, 300)], C, 4.5, .9)]
    for k in range(7): S.append((w(486 + 52 * k, 3 + k % 2, 9 + 1.8 * k, 34 + 9 * (k % 3), 498 - 12 * ((k + 1) % 3), k * 1.3), C, 4 + .35 * k, 1.05))
    S += [([(330, 560), (322, 600), (376, 600), (368, 560), (330, 560)], C, 5.5, .8), ([(349, 558), (349, 520)], C, 5, .8), (ring(349, 511, 9, 9), C, 5, .7), ([(326, 580), (372, 580)], C, 4.5, 1)]
    for x, y in ((92, 196), (136, 168), (72, 250)): S.append(([(x - 17, y - 8), (x - 7, y - 12), (x, y), (x + 8, y - 12), (x + 19, y - 7)], C, 4, 1.1))
    return perform(S, "#123a5c", seed=21, gap=.5, music=song)
# 7. TWO PEARS, FORTY-SEVEN MINUTES: an outline, then tone by hatching, pass over pass, with the stops to look that a long one has.
def pears():
    rnd, C, S = random.Random(4), "#3b2a22", []
    def prof(cx, by, s, lean):      # a pear's edge, from its stem round and back
        q = [(0, -250), (26, -246), (48, -216), (56, -176), (66, -136), (96, -96), (116, -50), (110, -4), (78, 32), (30, 46), (0, 44), (-30, 46), (-80, 32), (-112, -4), (-118, -50), (-98, -96), (-68, -136), (-58, -176), (-48, -216), (-26, -246), (0, -250)]
        return hm.catmull([(cx + (x + lean * (-y / 250) ** 1.5 * 40 if y < 0 else cx * 0 + x) * s if False else cx + (x + (lean * 40 * (max(0, -y) / 250) ** 1.5)) * s, by + y * s) for x, y in q], 3)
    A, B = prof(206, 690, 1.12, -.5), prof(372, 752, .86, .8)
    def inside(P, x, y):
        c, j = False, len(P) - 1
        for i in range(len(P)):
            (xi, yi), (xj, yj) = P[i], P[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi: c = not c
            j = i
        return c
    def tone(P, x, y):      # dark away from the light (up and to the left), a little light coming back at the edge
        ys = [p for p in P if abs(p[1] - y) < 4]; l, r = min(p[0] for p in ys), max(p[0] for p in ys); u = (x - l) / max(1, r - l) * 2 - 1; t, b = min(p[1] for p in P), max(p[1] for p in P); v = (y - t) / (b - t) * 2 - 1
        n = .78 * (u + .32) + .36 * v; return max(0, min(1, .12 + n - (.34 * max(0, u - .8) / .2)))
    def hatch(P, ang, gap, floor, mask=None, wide=2.6, bend=7):
        ca, sa = math.cos(ang), math.sin(ang); xs, ys = [p[0] for p in P], [p[1] for p in P]; mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; R = math.hypot(max(xs) - min(xs), max(ys) - min(ys)) / 2 + 6; out, v = [], -R
        while v < R:
            run, u = [], -R
            while u < R:
                x, y = mx + u * ca - v * sa, my + u * sa + v * ca; ok = inside(P, x, y) and not (mask and inside(mask, x, y)) and tone(P, x, y) > floor + rnd.uniform(-.05, .05)
                if ok: run.append((x, y))
                if (not ok or u + 4 >= R) and run:
                    while len(run) > 4:
                        n = min(len(run), rnd.randint(8, 21)); seg, run = run[:n], run[max(1, n - 2):]
                        if len(seg) < 5: break
                        a, c = seg[0], seg[-1]; m = len(seg) // 2; k = bend * (len(seg) / 20); out.append(([a, (seg[m][0] - sa * k * .6, seg[m][1] + ca * k * .6), c], C, wide * rnd.uniform(.85, 1.15), rnd.uniform(1.3, 2.0)))
                        if n >= len(seg) + len(run): break
                    run = []
                u += 4
            v += gap * rnd.uniform(.85, 1.15)
        return out
    cut = lambda P, M: [p for p in P if not inside(M, *p)]      # noqa: E731
    half = lambda P, a, b: P[int(len(P) * a):int(len(P) * b)]      # noqa: E731
    S += [(half(A, 0, .52), C, 4.4, .6), (half(A, .5, 1), C, 4.0, .6)]; Bv = cut(B, A); S += [(half(Bv, 0, .5), C, 4.4, .6), (half(Bv, .49, 1), C, 4.0, .6)]
    S += [([(178, 408), (182, 380), (196, 352), (204, 350)], C, 5.5, .7), ([(186, 410), (190, 384), (202, 358)], C, 3.5, .8), ([(400, 536), (408, 512), (424, 492)], C, 5.5, .7), ([(406, 538), (414, 516), (428, 498)], C, 3.2, .8)]
    S += [([(196, 366), (240, 322), (306, 306), (352, 322), (318, 356), (256, 374), (200, 368)], C, 3.6, .7), ([(202, 366), (262, 344), (340, 324)], C, 2.6, .9)] + [([(226 + 22 * m, 358 - 6 * m), (240 + 22 * m, 334 - 5 * m)], C, 2, 1.2) for m in range(5)] + [([(232 + 22 * m, 356 - 6 * m), (252 + 22 * m, 364 - 9 * m)], C, 2, 1.2) for m in range(4)]
    first = hatch(A, -.95, 8.6, .30) + hatch(B, -.95, 8.6, .26, A); second = hatch(A, -.35, 8.2, .56, None, 2.5) + hatch(B, -.35, 8.2, .5, A, 2.5); third = hatch(A, .62, 7.6, .78, None, 2.4) + hatch(B, .62, 7.6, .7, A, 2.4)
    shade = []
    for k in range(15):      # their shadow on the table, and the table's edge behind them
        y = 742 + k * 5.2; x0, x1 = 250 - 3 * k + rnd.uniform(-8, 8), 500 - 2.5 * k + rnd.uniform(-14, 8)
        for a, b in ((x0, (x0 + x1) / 2 + rnd.uniform(-16, 16)), ((x0 + x1) / 2 + rnd.uniform(-26, 6), x1)):
            p = [(a + (b - a) * i / 8, y + 2 * math.sin(i)) for i in range(9)]; p = [q for q in p if not inside(A, *q) and not inside(B, *q)]
            if len(p) > 3: shade.append((p, C, 2.5, 1.6))
    behind = []
    for k in range(46):
        x = 30 + k * 10.5 + rnd.uniform(-2, 2); y0, y1 = 520 + rnd.uniform(-30, 20), 640 + rnd.uniform(-10, 6); p = [(x + 6 * math.sin(i / 3), y0 + (y1 - y0) * i / 12) for i in range(13)]; p = [q for q in p if not inside(A, *q) and not inside(B, *q)]
        if len(p) > 3 and p[-1][1] - p[0][1] > 24: behind.append((p, C, 2.0, 1.5))
    edge = [([(24, 644), (70, 642), (88, 643)], C, 3, .9), ([(480, 642), (508, 644)], C, 3, .9)]; S += first + edge + behind + second + shade + third
    S += [([(300, 592), (306, 640), (296, 690)], C, 5.5, .8), ([(252, 738), (300, 726), (322, 700)], C, 5, .8), ([(300, 800), (372, 794), (430, 782), (462, 752)], C, 5.5, .8)]
    n = len(S); marks = sorted(rnd.sample(range(12, n - 4), 64)); rests = {m: int(rnd.uniform(8000, 42000)) for m in marks}; d = perform(S, "#efe6d6", seed=31, gap=.6, rests=rests); T = d["frames"][0]["strokes"][-1]["t"]; want = 47 * 60000 + 12000; k = (want - T + sum(rests.values())) / sum(rests.values()); return perform(S, "#efe6d6", seed=31, gap=.6, rests={m: int(v * k) for m, v in rests.items()})
if __name__ == "__main__":
    p = pears(); print("pears", len(p["frames"][0]["strokeGroups"]), "strokes", len(p["frames"][0]["strokes"]), "points", round(p["frames"][0]["strokes"][-1]["t"] / 60000, 1), "min")
    json.dump({"curly": curly(), "flower": flower(), "sea": sea(None), "pears": p}, open("made.json", "w"))
