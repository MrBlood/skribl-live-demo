"""What is drawn back on The hill: a hill under the words, somebody sitting on it, and the moon they are watching. In shares of a paper 531 by 360."""
import math
K = 531 / 360
def ring(x, y, r, a0=-1.9, turn=6.6, n=34, lop=1.0): return [(x + r * math.cos(a0 + turn * i / n) * (1 + .02 * math.sin(i)), y + r * K * lop * math.sin(a0 + turn * i / n)) for i in range(n + 1)]
def smooth(P, n=10):
    """A line through P with no corners (Catmull-Rom)."""
    Q = [P[0]] + list(P) + [P[-1]]; out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n):
            t = k / n; out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out + [P[-1]]
HILL = smooth([(.015, .955), (.16, .93), (.36, .885), (.56, .835), (.74, .79), (.86, .772), (.94, .79), (.988, .825)], 9)
MOON = ring(.845, .2, .056)
SITS = [ring(.868, .565, .0165, n=18), smooth([(.862, .603), (.85, .65), (.846, .71), (.855, .768)], 7), smooth([(.858, .765), (.872, .7), (.893, .672), (.9, .715), (.903, .772)], 7), smooth([(.861, .63), (.875, .665), (.896, .69)], 6)]
def star(x, y, r): return [[(x - r, y), (x, y + .002), (x + r, y)], [(x, y - r * K), (x + .001, y), (x, y + r * K)]]
ANSWER = [HILL, *SITS, MOON, *star(.735, .12, .011), *star(.945, .4, .009), *star(.62, .085, .008)]
def ringk(x, y, r, k, **kw):
    """A ring round on a paper `k` times as wide as it is tall."""
    n = kw.get("n", 34); return [(x + r * math.cos(-1.9 + 6.6 * i / n) * (1 + .02 * math.sin(i)), y + r * k * math.sin(-1.9 + 6.6 * i / n)) for i in range(n + 1)]
def sitting(x, y, s, k, lean=0):
    """Somebody sitting, seen from behind, their seat at (x, y), `s` of the paper's width tall."""
    f = lambda u, v: (x + u * s, y + v * s * k)      # noqa: E731
    return [ringk(x + lean * s, y - .84 * s * k, .17 * s, k, n=16), smooth([f(lean * .8 - .03, -.66), f(-.25, -.42), f(-.3, -.14), f(-.24, .02)], 6), smooth([f(lean * .8 + .03, -.66), f(.25, -.42), f(.3, -.14), f(.24, .02)], 6)]
K9 = 531 / 944
NIGHT = [smooth([(.03, .72), (.2, .668), (.42, .622), (.6, .618), (.8, .655), (.97, .715)], 9), *sitting(.44, .619, .12, K9, .1), *sitting(.565, .617, .12, K9, -.12), ringk(.73, .2, .1, K9), *[q for a in ((.2, .14), (.4, .24), (.16, .33)) for q in ([(a[0] - .016, a[1]), (a[0], a[1]), (a[0] + .016, a[1])], [(a[0], a[1] - .016 * K9), (a[0], a[1]), (a[0], a[1] + .016 * K9)])]]
DOOR = [[(.41, .82), (.409, .5), (.41, .17)], [(.41, .17), (.505, .166), (.6, .17)], [(.6, .17), (.601, .5), (.6, .82)], [(.3, .822), (.41, .82), (.6, .822), (.74, .822)], [(.6, .17), (.65, .2), (.702, .232)], [(.702, .232), (.704, .55), (.702, .9)], [(.702, .9), (.65, .86), (.6, .82)], ringk(.684, .57, .006, 531 / 380, n=10),
        smooth([(.472, .742), (.484, .722), (.503, .722), (.514, .742), (.535, .752), (.562, .748), (.54, .778), (.512, .793), (.49, .778), (.484, .755), (.472, .742)], 5), [(.508, .793), (.507, .806), (.508, .82)], [(.522, .79), (.522, .806), (.523, .82)]]
