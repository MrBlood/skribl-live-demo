import sys; sys.path[:0] = ['.']
from art import ALL
import artdraw
from PIL import Image, ImageDraw
def rgb(c): return tuple(int(c[i:i+2], 16) for i in (1, 3, 5))
def ink(d, strokes, k, seed=1):
    for st, pts in zip(strokes, artdraw.plan(strokes, seed)):
        prev = None
        for x, y, _ms, p in pts:
            r = st.size * (0.35 + 0.65 * p) * k / 2
            if prev: d.line([prev[0], prev[1], x * k, y * k], fill=rgb(st.color), width=max(1, round(2 * r)))
            d.ellipse([x * k - r, y * k - r, x * k + r, y * k + r], fill=rgb(st.color)); prev = (x * k, y * k)
k = 2; o = Image.new('RGB', (2 * 620, 4 * 470), '#777')
for i, (n, f) in enumerate(ALL.items()):
    base, touch, goes, ground = f(); hide = {j for g in (goes or []) for j in g}
    for j in (0, 1):
        im = Image.new('RGB', (816 * k, 612 * k), ground); d = ImageDraw.Draw(im); ink(d, base if not j else [s for q, s in enumerate(base) if q not in hide], k)
        if j: ink(d, touch, k, 5)
        o.paste(im.resize((612, 459), Image.LANCZOS), (j * 620, i * 470))
o.save('sketch.png'); print(o.size)
