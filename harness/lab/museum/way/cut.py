"""The pill, shaped by light: a groove with a wall, a floor, and what slides in it. Every point has a slope, the light comes from above and a little from the left, and nothing is a picture of anything.
   One sheet a theme: the groove (it goes over the bar), and the slider with its own shadow (it goes over the groove's floor, and the wall is laid over both)."""
import sys
import numpy as np
from PIL import Image
S, M, SS = 8, 6, 2      # px to one of the page's, room around, and finer still while it is worked out
L = np.array([-.34, -.84, .62]); L = L / np.linalg.norm(L)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def grid(w, h):
    y, x = np.mgrid[0:round((h + 2 * M) * S * SS), 0:round((w + 2 * M) * S * SS)].astype(np.float32); return (x + .5) / (S * SS) - M, (y + .5) / (S * SS) - M
def cap(x, y, x0, y0, w, h):      # how far outside the capsule a point is (inside it is less than nought), and which way is out
    r = h / 2; px = np.clip(x, x0 + r, x0 + w - r); dx, dy = x - px, y - (y0 + r); d = np.sqrt(dx * dx + dy * dy) + 1e-6; return d - r, dx / d, dy / d
def lit(ox, oy, steep): n = np.sqrt(1 + steep * steep); return np.clip((ox * steep * L[0] + oy * steep * L[1] + L[2]) / n, 0, 1.2)      # a slope that falls away outwards by `steep`
col = lambda *c: np.array(c, np.float32) / 255
def over(a, rgb, al): a[..., :3] = rgb * al[..., None] + a[..., :3] * (1 - al[..., None]); a[..., 3] = al + a[..., 3] * (1 - al); return a      # (straight colour, whole where it matters)
def save(a, name):
    h, w = a.shape[0] // SS, a.shape[1] // SS; pm = a.copy(); pm[..., :3] *= a[..., 3:4]; pm = pm[:h * SS, :w * SS].reshape(h, SS, w, SS, 4).mean((1, 3)); pm[..., :3] /= np.maximum(pm[..., 3:4], 1e-4); im = Image.fromarray((np.clip(pm, 0, 1) * 255 + .5).astype(np.uint8), "RGBA"); im.save(name, quality=93, method=6); return im
def value(rng, w, h, cx, cy):      # soft noise, for the paper's fibres
    g = rng.random((cy + 2, cx + 2)); y, x = np.mgrid[0:h, 0:w]; u, v = x / w * cx, y / h * cy; i, j = u.astype(int), v.astype(int); u, v = u - i, v - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); return (g[j, i] * (1 - u) + g[j, i + 1] * u) * (1 - v) + (g[j + 1, i] * (1 - u) + g[j + 1, i + 1] * u) * v
def groove(w, h, th, out):
    x, y = grid(w, h); d, ox, oy = cap(x, y, 0, 0, w, h); dark = th == "dark"; a = np.zeros(x.shape + (4,), np.float32); W = 1.35
    lip = lit(ox, oy, -.9)      # the wall leans in: dark above, lit below
    floor, deep, wall0, wall1 = (col(24, 21, 41), col(3, 3, 8), col(2, 2, 6), col(92, 84, 136)) if dark else (col(226, 218, 249), col(158, 141, 218), col(120, 101, 190), col(255, 255, 255))
    D = 2.35; ds, _, _ = cap(x + D * L[0] / L[2], y + D * L[1] / L[2], W, W, w - 2 * W, h - 2 * W); shade = sm(-1.5, 1.1, ds) * (.92 if dark else .80) + (.30 if dark else .20) * np.exp(np.minimum(0, d + W) / 2.4)
    f = floor * (1 + (.05 if dark else .035) * ((y / h) - .5) * 2)[..., None]; rgb = f * (1 - np.clip(shade, 0, 1)[..., None]) + deep * np.clip(shade, 0, 1)[..., None]
    k = np.clip((lip - .12) / .88, 0, 1)[..., None]; wall = wall0 * (1 - k) + wall1 * k; onw = sm(-W - .18, -W + .18, d)[..., None]; rgb = rgb * (1 - onw) + wall * onw
    a[..., :3] = rgb; a[..., 3] = 1 - sm(-.12, .12, d)
    edge = np.exp(-((d - .35) / .42) ** 2) * (d > -.1)      # the surface's own edge, rounded over: it catches the light below, and turns from it above
    up = np.clip(oy * .9 + ox * .3, 0, 1); dn = np.clip(-oy * .9 - ox * .3, 0, 1); hi = edge * up * (.34 if dark else .98); lo = edge * dn * (.55 if dark else .30); s = (hi + lo) * (d > 0); c = np.where((hi > lo)[..., None], col(255, 255, 255), col(0, 0, 0) if dark else col(84, 66, 150)); o = d > 0; a[o, :3] = c[o]; a[o, 3] = s[o]
    return save(a, out)
def slider(w, h, th, of, out):
    global M; M = 14; x, y = grid(w, h); M = 6; d, ox, oy = cap(x, y, 0, 0, w, h); dark = th == "dark"; a = np.zeros(x.shape + (4,), np.float32); u, v = x / w, y / h
    ink = col(0, 0, 2) if dark else col(58, 40, 128)
    near = np.exp(-np.maximum(d, 0) / 1.1) * .95; ds, _, _ = cap(x - 2.6, y - 1.3, 0, 0, w, h); cast = (1 - sm(-3.0, 8.5, ds)) ** 1.5 * (.85 if dark else .56); a[..., :3] = ink; a[..., 3] = np.maximum(near * (.9 if dark else .74), cast)
    C = 1.45; ins = -d; cham = 1 - sm(C - .2, C + .2, ins)
    if of == "glass":
        gx, gy = (u - .5) / .58, (v - .98) / .92; glow = np.exp(-(gx * gx + gy * gy) * 1.05); core, mid, rim = (col(228, 218, 255), col(158, 132, 252), col(118, 88, 240))
        rgb = mid + (core - mid) * glow[..., None]; k = np.exp(-ins / 3.4)[..., None] * .50; rgb = rgb * (1 - k) + rim * k
        under = np.exp(-((ins - 2.45) / .62) ** 2) * np.clip(oy * .86 + ox * .42, 0, 1) ** 1.2; rgb = rgb + (col(250, 246, 255) - rgb) * (under * .62)[..., None]      # the light that came in above, gathered at the far edge
        top = np.exp(-((ins - 2.05) / .26) ** 2) * np.clip(-oy * .86 - ox * .42, 0, 1) ** 1.2; rgb = rgb + (col(255, 255, 255) - rgb) * (top * .50)[..., None]
        l = lit(ox, oy, 1.05); q = np.clip(l, 0, 1)[..., None]; bev = col(86, 56, 208) * (1 - q) + col(252, 249, 255) * q
    else:
        rng = np.random.default_rng(7); H_, W_ = x.shape; fib = value(rng, W_, H_, W_ // 26, H_ // 9) * .45 + value(rng, W_, H_, W_ // 9, H_ // 24) * .25 + value(rng, W_, H_, W_ // 5, H_ // 5) * .30; rgb = col(249, 245, 237) * (1 + (fib - .5) * .040 - (v - .5) * .024)[..., None]
        l = lit(ox, oy, 1.3); q = np.clip(l, 0, 1)[..., None]; bev = col(196, 185, 164) * (1 - q) + col(255, 255, 253) * q
    rgb = rgb * (1 - cham[..., None]) + bev * cham[..., None]; line = np.exp(-((ins - C) / .20) ** 2); rgb = rgb * (1 - (line * .16)[..., None]) + (col(60, 34, 170) if of == "glass" else col(150, 136, 110)) * (line * .16)[..., None]
    b = 1 - sm(-.12, .12, d); a[..., :3] = rgb * b[..., None] + a[..., :3] * (1 - b[..., None]); a[..., 3] = b + a[..., 3] * (1 - b); return save(a, out)
if __name__ == "__main__":
    import os; O = sys.argv[1]; os.makedirs(O, exist_ok=True)
    for th in sys.argv[2:] or ("light", "dark"):
        for n, W, H in (("long", 144, 34), ("short", 99, 32)):
            groove(W, H, th, f"{O}/groove-{n}-{th}.webp"); hw, hh = (W - 4.6) / 2, H - 4.6
            for of in ("glass", "paper"): slider(hw, hh, th, of, f"{O}/{of}-{n}-{th}.webp")
    print("cut")
