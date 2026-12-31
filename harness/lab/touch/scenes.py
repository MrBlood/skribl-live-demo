import os, shutil
from freeze import *
if OUT.exists(): shutil.rmtree(OUT)
A.mkdir(parents=True, exist_ok=True)
def bare(s):
    for e in s.select("script[src*='splash'], script[src*='push.js'], script[src*='letters.js']"): e.decompose()
for n in ('boat', 'dandelion', 'cat', 'night'): page(n, f"/p/{P[n]}", bare, scripts=['touch.js', f'd-{n}.js', 'meet.js'])
from PIL import Image
for n, c in {'boat': (400, 90, 660, 350), 'dandelion': (190, 90, 470, 370), 'cat': (230, 60, 500, 330), 'night': (190, 90, 570, 470)}.items():
    s = BeautifulSoup(get(f"/p/{P[n]}")[0], 'html.parser'); import io; u = s.select_one('.post-page .skribl-inline-poster')['src']; im = Image.open(io.BytesIO(get(u)[0])).convert('RGB'); k = im.width / 816
    k2 = im.height / 612; print(n, im.size); im.crop([round(c[0] * k), round(c[1] * k2), round(c[2] * k), round(c[3] * k2)]).resize((114, 114), Image.LANCZOS).save(OUT / f'pic-{n}.webp', quality=88, method=6)
for f in ("index.html", "deck.js", "yours.html", "yours.js", "touch.js"): shutil.copy(S / "deck3/src" / f if (S / "deck3/src" / f).exists() else S / "deck3" / f, OUT / f)
fs = [f for f in OUT.rglob('*') if f.is_file()]; print('files', len(fs), round(sum(f.stat().st_size for f in fs) / 1e6, 2), 'MB')
