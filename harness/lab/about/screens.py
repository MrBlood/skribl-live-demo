"""screens/*.png -> page/screens/*.webp at 2x, cut to the height each scene shows, and page/screens.js: how tall, and where things stand on it. And the two pictures that
are not a screen: the wrapping paper, and what a friend drew back (the cat's own picture, with a ball of wool drawn by the Pad)."""
import json, pathlib
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE / 'page' / 'screens'; OUT.mkdir(parents=True, exist_ok=True); W = json.loads((HERE / 'screens' / 'where.json').read_text())
PLAIN = 'radial-gradient(130% 150% at 50% 108%,#efe9ff 0,#cdbfff 46%,#a994f8 100%)'
S = {'hello': {'h': 156, 'plain': PLAIN, 'light': {}}}
for name, src, h, top in (('post', 'post', 452, 0), ('letters', 'letters2', 452, 0), ('caught', 'caught2', 470, 0), ('pad', 'pad', 524, 288), ('activity', 'activity2', 492, 0), ('first', 'post', 624, 108)):
    S[name] = {'h': h}
    for t in ('light', 'dark'):
        im = Image.open(HERE / 'screens' / f'{src}-{t}.png').convert('RGB').crop((0, 2 * top, 804, 2 * (top + h))); im.save(OUT / f'{name}-{t}.webp', 'WEBP', quality=88, method=6); g = im.getpixel((8, h)); S[name][t] = {**{k: v and {x: round(v[x] - (top if x == 'y' else 0), 2) for x in ('x', 'y', 'w', 'h')} for k, v in W[f'{src}-{t}'].items()}, 'ground': '#%02x%02x%02x' % g}
for t in ('light', 'dark'): S['pad'][t]['hint'] = {'x': 60, 'y': 312 - 288, 'w': 282, 'h': 170}; S['first'][t]['bar'] = {'x': 0, 'y': 686 - 108, 'w': 402, 'h': 46}
Image.open('/home/user/skribl-live-demo/skribl/static/papers/hearts.webp').convert('RGB').resize((1110, 832), Image.LANCZOS).save(OUT / 'wrap.webp', 'WEBP', quality=88, method=6)
p = W['post-light']['paper']; cat = Image.open(HERE / 'cat.png').convert('RGB') if (HERE / 'cat.png').exists() else None
if cat and (HERE / 'raw' / 'wool.png').exists():
    w = Image.open(HERE / 'raw' / 'wool.png').convert('RGBA').resize((816, 612), Image.LANCZOS); cat = cat.resize((816, 612), Image.LANCZOS); cat.paste(w, (0, 0), w); cat.save(OUT / 'back.webp', 'WEBP', quality=90, method=6); print('drew back')
(HERE / 'page' / 'screens.js').write_text('/* Blooby\'s own screens, 402 wide as a phone has them: how much of each is shown, and where things stand on it. */\nconst SCREENS = ' + json.dumps(S) + ';\n'); print({k: v['h'] for k, v in S.items()}, sum(f.stat().st_size for f in OUT.iterdir()) // 1024, 'KB')
