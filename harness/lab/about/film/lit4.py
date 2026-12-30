"""As the site has it: the light's shape is his size's, cut where something stands in front of it (the drawing, the screen's top), or fading inside the room there is (Home)."""
from PIL import Image
exec(open('/tmp/claude-0/s/651654901693/scratchpad/leap/lit2.py').read().split("if __name__")[0])
def light(kind, him, room, under):
    wide, soft, mid, far = kind; tall = him * 566 / 540; w = round(him * 1.9); fade, cut_ = (room, 1e4) if room > 0 else (1e4, -room); up = round(min(fade, tall * 1.32)); show = round(min(up, cut_)); h = show + under
    y, x = np.mgrid[0:h * S, 0:w * S].astype(float); x = ((x + .5) / S - w / 2) / (w / 2); Y = show - (y + .5) / S; c = tall * mid
    v = np.where(Y > c, (Y - c) / (up - c), (c - Y) / ((c + under) if under else c * 3)); r = np.hypot(x / wide, v); a = ease((1 - r) / soft) * .96; near = ease(1 - r * .92) ** far
    rgb = np.array([124, 92, 255]) * (1 - near[..., None]) + np.array([236, 229, 255]) * near[..., None]
    return Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8), 'RGBA'), show
T = .141
CASES = [('home', standing2(.38), 156.6, 162, 34, A), ('posted', leaping(128, .89), 128, -119, 0, (T - .02, .76, .9)), ('first', leaping(262, 1.03), 262, -280, 0, (T - .02, .76, .9)), ('desk', leaping(168, .97), 168, -400, 0, (T - .02, .76, .9))]
rows = []
for soft, mid in ((.55, .36), (.5, .38), (.5, .42), (.45, .4)):
    out, row = [], []
    for n, fig, him, room, under, cut in CASES:
        im, b, f = one((1, soft, mid, .9), fig, him, room, under, cut); out.append(f'{n} {b} shoes {f}'); row.append(im)
    rows.append(row); print(soft, mid, ' | '.join(out))
hh = [max(i.height for i in r) for r in rows]; ww = [max(r[i].width for r in rows) for i in range(4)]; o = Image.new('RGB', (sum(ww) + 24, sum(hh) + 24), '#666'); y = 0
for r, h in zip(rows, hh):
    x = 0
    for i, w in zip(r, ww): o.paste(i, (x, y + h - i.height)); x += w + 8
    y += h + 8
o.resize((o.width // 2, o.height // 2), Image.LANCZOS).save(SP + 'leap/lit4.png')
