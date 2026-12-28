"""The bar's picture runs into the page behind it: what it differs by, away from its buttons, is taken off little by little down to its foot."""
from PIL import Image
def box(a, n):      # a running mean, twice over, is smooth enough
    for _ in range(2):
        p = [a[0]] * n + a + [a[-1]] * n; s = [0]
        for v in p: s.append(s[-1] + v)
        a = [(s[i + 2 * n + 1] - s[i]) / (2 * n + 1) for i in range(len(a))]
    return a
for t in ("light", "dark"):
    bar = Image.open(f"yes/page/img/bar-{t}.webp").convert("RGB"); bg = Image.open(f"way/behind-{t}.png").convert("RGB"); W, H = bar.size; A, B = bar.load(), bg.load()
    for y in range(72, H):
        w = min(1, max(0, (y / 2 - 36) / 22)); w = w * w * (3 - 2 * w)
        if not w: continue
        d = [tuple(B[x, y][c] - A[x, y][c] for c in range(3)) for x in range(W)]; ok = [x for x in range(W) if max(map(abs, d[x])) < 10]
        if len(ok) < 40: continue
        full, k = [], 0
        for x in range(W):      # over a button, from the page on one side of it to the page on the other
            while k + 1 < len(ok) and ok[k + 1] <= x: k += 1
            a, z = ok[k], ok[min(k + 1, len(ok) - 1)]; q = min(1, max(0, (x - a) / (z - a))) if z > a else 0; full.append(tuple(d[a][c] + (d[z][c] - d[a][c]) * q for c in range(3)))
        ch = [box([f[c] for f in full], 9) for c in range(3)]
        for x in range(W): A[x, y] = tuple(min(255, max(0, round(A[x, y][c] + w * ch[c][x]))) for c in range(3))
    bar.save(f"way/page/img/bar-{t}.webp", quality=97, method=6)
