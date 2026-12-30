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
    x0, y0, x1, y1 = B._ink_box(im); p = 6; box = (max(0, x0 - p), max(0, y0 - p), min(im.width, x1 + p), min(im.height, y1 + p)); c = im.crop(box); s = SCALE / px
    c = c.resize((max(1, round(c.width * s)), max(1, round(c.height * s))), Image.LANCZOS); c.save(OUT / f'{n}.webp', 'WEBP', quality=90, method=6)
    where[n] = [round(box[0] / px, 1), round(box[1] / px, 1), round((box[2] - box[0]) / px, 1), round((box[3] - box[1]) / px, 1)]
    print(n, where[n], c.size, (OUT / f'{n}.webp').stat().st_size)
(HERE / 'page' / 'him.js').write_text('/* HIM: each picture of Blooby, drawn by the real Pad on one 816 by 612 canvas: where it stood there (left, top, wide, high), so they lie on each other as drawn. */\nconst HIM = ' + json.dumps(where) + ';\n')
# HIS JUMP, seven pictures side by side: the splash's own strip, as it is. His shoes are his own line in it.
import shutil
shutil.copy('/home/user/skribl-live-demo/social/static/brand/blooby-splash-jump.webp', OUT / 'jump.webp'); print('jump', (OUT / 'jump.webp').stat().st_size)
