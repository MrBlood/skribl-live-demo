"""THE THREE LIGHTS BEHIND HIM on a dark page, as pictures with nothing but light in them (2 dots to a px, a hair of noise so no stripe shows): page/light/*.webp.
lamp(w, h): the stage's own, hung at the top, its cone, and the pool on what he stands on; glow(w, h): coming up from under him; moon(d): a small one, its edge crisp."""
import pathlib
import numpy as np
from PIL import Image
OUT = pathlib.Path(__file__).resolve().parent / 'page' / 'light'; OUT.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(7)
def save(name, rgb, a):
    a = np.clip(a * 255 + rng.triangular(-.9, 0, .9, a.shape), 0, 255); im = np.dstack([np.clip(rgb, 0, 255), a]).astype(np.uint8); Image.fromarray(im, 'RGBA').save(OUT / f'{name}.webp', 'WEBP', quality=90, alpha_quality=92, method=6); print(name, im.shape[1] // 2, im.shape[0] // 2, (OUT / f'{name}.webp').stat().st_size)
def mix(a, b, t): return np.asarray(a)[None, None, :] * (1 - t[..., None]) + np.asarray(b)[None, None, :] * t[..., None]
smooth = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def lamp(name, w, h, floor, wide, top=6.):
    W, H = 2 * w, 2 * h; y, x = np.mgrid[0:H, 0:W].astype(float); x = (x - W / 2) / 2; y /= 2; d = np.clip((y - top) / (floor - top), 0, 1); half = 11 + (wide / 2 - 11) * d; soft = 2.5 + 15 * d
    cone = smooth((half - np.abs(x)) / soft + .5) * (y > top) * (.86 - .34 * d) * smooth((floor + 4 - y) / 22 + .35)
    e = (x / (wide / 2)) ** 2 + ((y - floor) / (wide * .088)) ** 2; pool = smooth((1.12 - e) / .42) * .98
    lens = smooth((1.25 - ((x / 13) ** 2 + ((y - top) / 2.4) ** 2)) / .5); halo = np.exp(-((x / 30) ** 2 + ((y - top) / 12) ** 2)) * .55
    a = 1 - (1 - cone * .92) * (1 - pool) * (1 - lens) * (1 - halo); white = np.clip(lens + pool * .82 + cone * (1 - d) * .55, 0, 1); save(name, mix((158, 136, 255), (247, 243, 255), white), a)
def glow(name, w, h, under=0):
    W, H = 2 * w, 2 * h; y, x = np.mgrid[0:H, 0:W].astype(float); x = (x - W / 2) / (W / 2); y = (H - 2 * under - y) / (H - 2 * under); y = np.where(y < 0, -y * (h - under) / max(1, under), y); r = np.sqrt((x / .98) ** 2 + (y / .98) ** 2); core = np.clip(1 - r, 0, 1); a = smooth(core) ** .82 * .97; save(name, mix((124, 92, 255), (236, 229, 255), np.clip(smooth(core * 1.25), 0, 1)), a)
def moon(name, d):
    D = 2 * d; y, x = np.mgrid[0:D, 0:D].astype(float); x = (x - D / 2 + .5) / 2; y = (y - D / 2 + .5) / 2; r = np.sqrt(x * x + y * y); R = d / 2 - 1; a = np.clip((R - r) * 2 + .5, 0, 1); t = np.clip((np.sqrt((x + R * .34) ** 2 + (y + R * .38) ** 2)) / (R * 1.5), 0, 1); rgb = mix((243, 238, 255), (190, 172, 250), smooth(t))
    save(name, rgb, a)
lamp('lamp-posted', 220, 140, 121, 132); lamp('lamp-home', 240, 200, 174, 150, 30.); lamp('lamp-first', 380, 354, 316, 268, 30.)
glow('glow-posted', 210, 118); glow('glow-home', 230, 156, 28); glow('glow-first', 400, 268)
moon('moon-posted', 116); moon('moon-home', 146); moon('moon-first', 248)
