"""raw/*.png (his layers, each on the Pad's whole 816 x 612 canvas at 4x) -> page/him/*.webp, cropped to their ink, white where his marker did not reach inside his own
line (as on the Home Screen's icon), and page/him.js: where each stood on that canvas, so they lie on each other as they were drawn. SCALE: dots kept for each of his own px."""
import json, pathlib, sys
sys.path[:0] = ['/home/user/skribl-live-demo/harness/tools', '/home/user/skribl-live-demo/harness']
import blooby as B
from PIL import Image, ImageFilter
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE / 'page' / 'him'; OUT.mkdir(parents=True, exist_ok=True)
SCALE = 1.7
WHITE = {'wave0', 'wave1', 'wave2', 'body', 'ballL', 'ballR', 'sat', 'feet', 'face', 'hold', 'reach', 'tada', 'rest'}
where = {}
for f in sorted((HERE / 'raw').glob('*.png')):
    im = Image.open(f).convert('RGBA'); n = f.stem; px = im.width / 816
    if n in WHITE:
        inside = B._enclosed(im.getchannel('A')).filter(ImageFilter.MinFilter(5)); under = Image.new('RGBA', im.size, (0, 0, 0, 0)); under.paste(Image.new('RGBA', im.size, (255, 255, 255, 255)), (0, 0), inside); under.alpha_composite(im); im = under
    if n in ('shoeL', 'shoeR'):      # (black all through: a gap the pen left is filled with its own ink)
        inside = B._enclosed(im.getchannel('A')).filter(ImageFilter.MinFilter(5)); under = Image.new('RGBA', im.size, (0, 0, 0, 0)); under.paste(Image.new('RGBA', im.size, (31, 27, 46, 255)), (0, 0), inside); under.alpha_composite(im); im = under
    x0, y0, x1, y1 = B._ink_box(im); p = 6; box = (max(0, x0 - p), max(0, y0 - p), min(im.width, x1 + p), min(im.height, y1 + p)); c = im.crop(box); s = SCALE / px
    c = c.resize((max(1, round(c.width * s)), max(1, round(c.height * s))), Image.LANCZOS); c.save(OUT / f'{n}.webp', 'WEBP', quality=90, method=6)
    where[n] = [round(box[0] / px, 1), round(box[1] / px, 1), round((box[2] - box[0]) / px, 1), round((box[3] - box[1]) / px, 1)]
    print(n, where[n], c.size, (OUT / f'{n}.webp').stat().st_size)
(HERE / 'page' / 'him.js').write_text('/* HIM: each picture of Blooby, drawn by the real Pad on one 816 by 612 canvas: where it stood there (left, top, wide, high), so they lie on each other as drawn. */\nconst HIM = ' + json.dumps(where) + ';\n')
# HIS JUMP, seven pictures side by side, HIS SHOES BLACK (the owner, Dec 30): the inside of each filled with its own line's ink.
j = Image.open('/home/user/skribl-live-demo/social/static/brand/blooby-splash-jump.webp').convert('RGBA'); w = j.width // 7; o_ = Image.new('RGBA', j.size, (0, 0, 0, 0))
for i in range(7):
    f = j.crop((i * w, 0, (i + 1) * w, j.height)); inside = B._enclosed(f.getchannel('A').point(lambda v: 255 if v > 90 else 0).filter(ImageFilter.MaxFilter(9))).filter(ImageFilter.MinFilter(17)); bb = B._ink_box(f); inside.paste(0, (0, 0, f.width, bb[1] + round((bb[3] - bb[1]) * .885))); under = Image.new('RGBA', f.size, (0, 0, 0, 0)); under.paste(Image.new('RGBA', f.size, (31, 27, 46, 255)), (0, 0), inside); under.alpha_composite(f); o_.paste(under, (i * w, 0))
o_.save(OUT / 'jump.webp', 'WEBP', quality=88, method=6); print('jump', o_.size, (OUT / 'jump.webp').stat().st_size)
