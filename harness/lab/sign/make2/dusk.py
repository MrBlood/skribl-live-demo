"""A photograph that is nobody's: dusk over water, made of numbers. dusk.jpg, 1062 by 1888."""
import numpy as np
from PIL import Image, ImageFilter
W, H = 1062, 1888; r = np.random.default_rng(7); y, x = np.mgrid[0:H, 0:W].astype(float); hz = 1180
def fbm(w, h, sx, sy, n=5, seed=1):
    g = np.random.default_rng(seed); o = np.zeros((h, w)); a = 1.0
    for k in range(n):
        m = g.random((max(2, int(h / sy * 2 ** k)) + 2, max(2, int(w / sx * 2 ** k)) + 2)); o += a * np.asarray(Image.fromarray((m * 255).astype("uint8")).resize((w, h), Image.BICUBIC)) / 255; a *= .5
    return (o - o.min()) / (o.max() - o.min())
stops = [(0, (38, 32, 84)), (.34, (104, 62, 128)), (.58, (206, 96, 112)), (.78, (246, 150, 92)), (1, (255, 205, 132))]; u = np.clip(y / hz, 0, 1); im = np.zeros((H, W, 3))
for (a, c), (b, d) in zip(stops, stops[1:]):
    m = (u >= a) & (u <= b); f = ((u - a) / (b - a))[..., None]; im = np.where(m[..., None], np.array(c) * (1 - f) + np.array(d) * f, im)
cl = fbm(W, H, 900, 170, 6, 3); cl = np.clip((cl - .52) * 3.2, 0, 1) * np.clip((u - .12) * 1.6, 0, 1) * np.clip((1.02 - u) * 3, 0, 1); lit = np.array((255, 176, 140)) * u[..., None] + np.array((92, 62, 120)) * (1 - u[..., None]); im = im * (1 - .55 * cl[..., None]) + lit * .55 * cl[..., None]
sx, sy, sr = 531, 800, 232; d = np.hypot(x - sx, y - sy); glow = np.exp(-np.clip(d - sr, 0, None) / 190)[..., None]; im = im * (1 - .55 * glow) + np.array((255, 196, 120)) * .55 * glow; disc = np.clip((sr - d) / 5, 0, 1)[..., None]; im = im * (1 - disc) + (np.array((255, 226, 150)) - np.clip((y - sy) / sr, -1, 1)[..., None] * np.array((0, 26, 34))) * disc
v = np.clip((y - hz) / (H - hz), 0, 1); sea = np.array((196, 104, 96)) * (1 - v[..., None]) ** 1.6 + np.array((24, 22, 58)) * (1 - (1 - v[..., None]) ** 1.6); rip = fbm(W, H, 300, 16, 5, 9); path = np.exp(-((x - sx) / (120 + 330 * v)) ** 2); gl = np.clip((rip - .47 + .1 * path) * 5, 0, 1) * (.15 + .85 * path) * (1 - .55 * v); sea = sea * (1 - .8 * gl[..., None]) + np.array((255, 196, 128)) * .8 * gl[..., None] - 10 * (rip[..., None] - .5); im = np.where((y > hz)[..., None], sea, im)
im += r.normal(0, 3.4, (H, W, 1)); im *= 1 - .22 * (np.hypot((x - W / 2) / W, (y - H / 2) / H)[..., None]) ** 2 * 2
Image.fromarray(np.clip(im, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(.7)).save("dusk.jpg", quality=86); print("dusk.jpg")
