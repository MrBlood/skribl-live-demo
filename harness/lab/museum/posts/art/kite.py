"""A tall drawing: a kite, its long string, and who holds it. 531 by 944, a phone's own paper."""
import math, random
W, H = 531, 944
INK, VIO, ROSE = "#1f1b2e", "#7c5cff", "#ff5d8f"
R = random.Random(3); strokes = []
def cat(P, step=2.6):
    P = [P[0]] + list(P) + [P[-1]]; out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1], P[i], P[i + 1], P[i + 2]; n = max(1, int(math.dist(b, c) / step))
        for k in range(n):
            t = k / n; t2, t3 = t * t, t ** 3; out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t2 + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t3) for j in (0, 1)))
    return out + [tuple(P[-2])]
def line(P, w, col=INK, g="form", taper=(.1, .18), lo=.3, press=None):
    q = cat(P); n = len(q); out = []
    for i, (x, y) in enumerate(q):
        u = i / max(1, n - 1); e = math.sin(math.pi / 2 * min(1, u / taper[0])) * math.sin(math.pi / 2 * min(1, (1 - u) / taper[1])); out.append((x, y, w * (lo + (1 - lo) * e) * (press(u) if press else 1)))
    strokes.append([col, out, g])
# the kite, first: four sides and its cross
T, L_, D, Q = (376, 92), (300, 206), (338, 326), (452, 184)
line([T, (340, 146), L_], 8, INK, "contour"); line([L_, (316, 264), D], 8.6, INK, "contour"); line([D, (392, 258), Q], 8.6, INK, "contour"); line([Q, (418, 136), T], 8, INK, "contour")
line([T, (360, 208), D], 4.2, INK, "form"); line([L_, (372, 198), Q], 4.2, INK, "form")
# its colours, a scribble in each of two panels
def fill(a, b, c, col, n, w=6.4):
    P = []
    for i in range(n + 1):
        t = i / n; p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); q = (a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t); P += [p, q] if i % 2 else [q, p]
    line(P[1:], w, col, "fill", (.03, .05), lo=.6)
M = (365, 199); inn = lambda p, k=.84: (M[0] + (p[0] - M[0]) * k + 0, M[1] + (p[1] - M[1]) * k)
g = lambda a, b: (((a[0] + b[0]) / 2), ((a[1] + b[1]) / 2))
fill((372, 112), (314, 199), (364, 192), VIO, 15); fill((344, 306), (374, 208), (434, 196), VIO, 16)
fill((380, 112), (436, 180), (374, 190), ROSE, 14, 6)
# the tail: one long wave with bows on it
tail = [(338, 326), (322, 356), (352, 384), (330, 416), (300, 440), (318, 472), (296, 498)]; line(tail, 4, INK, "form", (.03, .3))
for (x, y), c in (((343, 372), ROSE), ((316, 428), VIO), ((309, 462), ROSE)):
    line([(x, y), (x - 15, y - 9), (x - 13, y + 8), (x, y), (x + 15, y - 8), (x + 13, y + 9), (x, y)], 4.6, c, "detail", (.05, .1), lo=.7)
# the string, all the way down
line([(362, 206), (352, 300), (306, 420), (232, 540), (176, 640), (150, 716), (149, 752)], 3, INK, "form", (.02, .04), lo=.7, press=lambda u: 1 + .12 * math.sin(u * 9))
# who holds it: a coat, a scarf, two boots, looking up
line([(120, 700), (102, 708), (94, 726), (100, 745), (118, 752), (136, 744), (140, 724), (134, 707), (120, 700)], 7.4, INK, "contour", (.05, .08))
line([(97, 716), (100, 700), (116, 692), (134, 699), (139, 712)], 7, INK, "contour"); line([(119, 692), (122, 684), (128, 688)], 4, INK, "detail")
line([(104, 752), (88, 800), (78, 852)], 8.4, INK, "contour"); line([(130, 750), (146, 796), (158, 850)], 8.4, INK, "contour"); line([(78, 852), (116, 860), (158, 850)], 7.6, INK, "contour")
line([(100, 752), (118, 762), (136, 752)], 9, ROSE, "form", (.1, .1), lo=.8); line([(104, 758), (84, 764), (62, 756), (44, 764)], 8, ROSE, "form", (.05, .3), lo=.6)
line([(134, 774), (146, 766), (150, 750)], 7, INK, "contour", (.1, .1)); line([(98, 776), (120, 780), (143, 772), (149, 758)], 5.2, INK, "form", (.1, .1))
line([(100, 858), (99, 886), (86, 890)], 7.4, INK, "contour", (.1, .1)); line([(132, 857), (134, 886), (148, 889)], 7.4, INK, "contour", (.1, .1))
for x, y in ((124, 722), (134, 721)): line([(x, y), (x + .5, y + 4)], 4.4, INK, "detail", (.1, .1), lo=.9)
line([(122, 734), (128, 737), (133, 733)], 3, INK, "detail")
fill((112, 770), (92, 846), (146, 844), VIO, 17, 5.4)
# the ground, and the wind
line([(16, 896), (90, 892), (180, 895), (300, 889), (420, 896), (516, 892)], 4.6, INK, "gesture", (.08, .3), lo=.2)
for a in ([(196, 868), (190, 850), (194, 838)], [(204, 868), (208, 848), (216, 838)], [(420, 884), (416, 868), (408, 860)], [(428, 885), (432, 866), (440, 858)]): line(a, 3.2, INK, "accent", (.05, .7), lo=.2)
line([(60, 236), (118, 222), (160, 238), (152, 262), (134, 254)], 3.4, VIO, "accent", (.2, .3), lo=.2); line([(40, 292), (120, 282), (190, 290)], 3, VIO, "accent", (.2, .5), lo=.2); line([(300, 640), (372, 626), (420, 642), (410, 666), (392, 658)], 3.2, VIO, "accent", (.2, .3), lo=.2)
if __name__ == "__main__":
    from PIL import Image, ImageDraw
    k = 3; im = Image.new("RGB", (W * k, H * k), "#f6f2ea"); d = ImageDraw.Draw(im)
    for col, P, g_ in strokes:
        for (x0, y0, w0), (x1, y1, w1) in zip(P, P[1:]):
            w = (w0 + w1) / 2 * k; d.line([(x0 * k, y0 * k), (x1 * k, y1 * k)], fill=col, width=max(1, round(w))); d.ellipse([x1 * k - w / 2, y1 * k - w / 2, x1 * k + w / 2, y1 * k + w / 2], fill=col)
    im.resize((W, H), Image.LANCZOS).save("kite.png"); print(len(strokes), sum(len(s[1]) for s in strokes))
