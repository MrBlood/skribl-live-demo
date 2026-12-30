"""The light behind him, measured all the way round his outline: lit.py -> lit.png, and how dark his line is on it, least first."""
import re
import numpy as np
from PIL import Image, ImageFilter
SP = '/tmp/claude-0/s/651654901693/scratchpad/'; W = SP + 'wt-home/'
sheet = Image.open(W + 'social/static/brand/him.webp').convert('RGBA'); js = open(W + 'social/static/him.js').read()
P = {k: [int(v) for v in at.split(',')] for k, at in re.findall(r'(\w+): \[([-\d, ]+)\]', re.search(r'^  var PARTS = \{(.*)\};$', js, re.M).group(1))}
strip = Image.open(W + 'social/static/brand/blooby-splash-jump.webp').convert('RGBA'); S = 2
def standing(k):      # (his picture at k px to one of his, twice over; and where the floor is in it)
    c = Image.new('RGBA', (620 * 2, 520 * 2), (0, 0, 0, 0))
    for n in ('line', 'body', 'smile', 'glad', 'rest', 'wave2', 'shoeL', 'shoeR'):
        x, y, w, h, u, v = P[n]; c.alpha_composite(sheet.crop((x, y, x + w, y + h)), (u * 2, v * 2))
    c = c.crop((400, 216, 1240, 1036)); return c.resize((round(c.width / 2 * k * S), round(c.height / 2 * k * S)), Image.LANCZOS), (372 - 200) * k, (496 - 108) * k
def leaping(w, up):
    f = strip.width // 7; im = strip.crop((3 * f, 0, 4 * f, strip.height)); h = w * 566 / 540; return im.resize((round(w * S), round(h * S)), Image.LANCZOS), w / 2, h * up
ease = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
def light(kind, him, room, under):
    tall = him * 566 / 540; w = round(him * 1.9); up = round(min(room, tall * 1.32)); h = up + under
    y, x = np.mgrid[0:h * S, 0:w * S].astype(float); x = ((x + .5) / S - w / 2) / (w / 2); Y = up - (y + .5) / S      # (Y: px over the floor)
    if kind == 'now':
        low = tall * .16; v = np.where(Y > low, (Y - low) / (up - low), (low - Y) / ((low + under) if under else low * 3.2)); r = np.hypot(x, v); a = ease(1 - r) ** .62 * .94; near = ease(1 - r * 1.05) ** .8
    else:
        wide, soft, mid, far = kind; c = tall * mid; v = np.where(Y > c, (Y - c) / (up - c), (c - Y) / ((c + under) if under else c * 3)); r = np.hypot(x / wide, v); a = ease((1 - r) / soft) * .96; near = ease(1 - r * .92) ** far
    rgb = np.array([124, 92, 255]) * (1 - near[..., None]) + np.array([236, 229, 255]) * near[..., None]
    return Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8), 'RGBA'), up
L = lambda c: (lambda v: .2126 * v[..., 0] + .7152 * v[..., 1] + .0722 * v[..., 2])(np.where(c / 255 <= .04045, c / 255 / 12.92, ((c / 255 + .055) / 1.055) ** 2.4))
INK = float(L(np.array([31., 27., 46.])))
def one(kind, fig, him, room, under, ground='#0f1218'):
    im, cx, foot = fig; li, up = light(kind, him, room, under); W2, H2 = max(li.width, im.width) + 40, 330 * S; g = Image.new('RGBA', (W2, H2), ground); fl = H2 - 60 * S
    if not under: li = li.crop((0, 0, li.width, up * S))
    g.alpha_composite(li, (W2 // 2 - li.width // 2, fl - up * S)); bare = np.asarray(g.convert('RGB')).astype(float); X, Y = round(W2 / 2 - cx * S), round(fl - foot * S)
    m = Image.new('L', (W2, H2), 0); m.paste(im.getchannel('A').point(lambda v: 255 if v > 200 else 0), (X, Y)); edge = np.asarray(m.filter(ImageFilter.MaxFilter(5))).astype(int) - np.asarray(m).astype(int) > 100
    if not under: edge[fl:, :] = False
    ys, xs = np.nonzero(edge); k = (L(bare[ys, xs]) + .05) / (INK + .05); H = im.height; rel = (ys - Y) / H; body = rel > .24
    g.alpha_composite(im, (X, Y)); return g.convert('RGB').crop((0, H2 - 60 * S - round((up + 14) * S), W2, H2 - 60 * S + 34 * S)), round(float(np.percentile(k[body], 1)), 2), round(float(np.percentile(k[~body], 1)), 2)
CASES = [('home', standing(.38), 156.6, 162, 16), ('posted', leaping(128, .84 + .02), 128, 118, 0), ('first', leaping(262, .98), 262, 280, 0), ('desk', leaping(168, .92), 168, 400, 0)]
KINDS = ['now', (1, .62, .3, .9), (.92, .5, .36, 1.0), (.86, .42, .4, 1.0)]
rows = []
for kind in KINDS:
    row = []; say = []
    for n, fig, him, room, under in CASES:
        im, b, h = one(kind, fig, him, room, under); row.append(im); say.append(f'{n}: body {b}, hands {h}')
    rows.append(row); print(kind, ' | '.join(say))
hh = [max(i.height for i in r) for r in rows]; ww = [max(r[i].width for r in rows) for i in range(4)]; o = Image.new('RGB', (sum(ww) + 24, sum(hh) + 24), '#666'); y = 0
for r, h in zip(rows, hh):
    x = 0
    for i, w in zip(r, ww): o.paste(i, (x, y + h - i.height)); x += w + 8
    y += h + 8
o.resize((o.width // 2, o.height // 2), Image.LANCZOS).save(SP + 'leap/lit.png'); print(o.size)
