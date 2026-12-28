"""A piece of walnut for the pill, grown here and not cut out of anybody's picture: long grain, one arch in it, fine fibres and a few pores. Three device px to one of the page."""
import math, random
from PIL import Image, ImageFilter
random.seed(41)
W, H = 420, 108      # (the longest pill's wood, 140 by 36)
def lattice(nx, ny):
    g = [[random.random() for _ in range(nx + 2)] for _ in range(ny + 2)]
    def at(x, y):      # smooth noise, nought to one
        x, y = max(0, min(nx, x)), max(0, min(ny, y)); i, j = int(x), int(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        return (g[j][i] * (1 - u) + g[j][i + 1] * u) * (1 - v) + (g[j + 1][i] * (1 - u) + g[j + 1][i + 1] * u) * v
    return at
slow, wide, fibre, fine = lattice(7, 4), lattice(24, 6), lattice(26, H), lattice(70, H)
C = [(64, 36, 23), (90, 53, 34), (112, 69, 46), (131, 85, 57), (145, 96, 65)]
def tone(v):
    v = max(0, min(.9999, v)) * (len(C) - 1); i = int(v); f = v - i; return tuple(C[i][k] * (1 - f) + C[i + 1][k] * f for k in range(3))
im = Image.new("RGB", (W, H)); p = im.load()
for y in range(H):
    for x in range(W):
        u, v = x / W, y / H
        arch = math.exp(-((u - .62) / .16) ** 2) * (1.02 - v) * 1.15      # the year rings, cut across: one arch, right of the middle
        d = v * 3.1 - arch * 1.9 + (slow(u * 7, v * 4) - .5) * 1.5 + (wide(u * 24, v * 6) - .5) * .22 + .16 * math.sin(u * 5.2 + 1)
        r = d - math.floor(d); ring = r ** 1.7 if r < .86 else (1 - r) / .14 * .774      # each ring darkens slowly, and ends at once
        t = .66 - .40 * ring + (fibre(u * 26, y) - .5) * .26 + (fine(u * 70, y) - .5) * .14
        p[x, y] = tuple(int(max(0, min(255, c))) for c in tone(t))
for _ in range(150):      # pores: short dark strokes along the grain
    x, y, l = random.randrange(W), random.randrange(H), random.randrange(4, 15); k = random.uniform(.66, .86)
    for i in range(l):
        if x + i < W: a = p[x + i, y]; f = 1 - (1 - k) * math.sin(math.pi * (i + 1) / (l + 1)); p[x + i, y] = tuple(int(c * f) for c in a)
im = im.filter(ImageFilter.UnsharpMask(1.1, 60, 0)); im.save("way/page/img/walnut.webp", quality=92, method=6); im.resize((W * 3, H * 3), Image.LANCZOS).save("museum-shots/walnut.png"); print(im.size)
