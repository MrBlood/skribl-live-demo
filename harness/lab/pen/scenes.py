"""scenes.py [names]: each post's page, frozen"""
import sys, shutil
from freeze import *
ONLY = set(sys.argv[1:])
if not ONLY and OUT.exists(): shutil.rmtree(OUT)
A.mkdir(parents=True, exist_ok=True)
def bare(s):      # (nothing that another page would be wanted for)
    for e in s.select("script[src*='splash'], script[src*='push.js'], script[src*='letters.js']"): e.decompose()
for n in ('cat', 'jelly', 'coffee', 'kite'):
    if ONLY and n not in ONLY: continue
    page(n, f"/p/{P[n]}", bare, scripts=['try.js'])
from PIL import Image
import io
for n in ('cat', 'jelly', 'coffee', 'kite'):
    s = BeautifulSoup(get(f"/p/{P[n]}")[0], 'html.parser'); u = s.select_one('.post-page img.skribl-inline-poster, .post-page .skribl-inline-poster')['src']; im = Image.open(io.BytesIO(get(u)[0])).convert('RGB'); w, h = im.size
    k = 630 / 492; print(n, u, im.size); im.save(S / f'deck/card-{n}.png')
for n, c in {'cat': (300, 20, 1150, 870), 'jelly': (420, 180, 1180, 940), 'coffee': (300, 0, 1300, 1000), 'kite': (300, 100, 820, 620)}.items():
    Image.open(S / f'deck/card-{n}.png').crop(c).resize((114, 114), Image.LANCZOS).save(OUT / f'pic-{n}.webp', quality=86, method=6)
for f in ("index.html", "deck.js"):
    if (S / "deck/src" / f).exists(): shutil.copy(S / "deck/src" / f, OUT / f)
fs = [f for f in OUT.rglob('*') if f.is_file()]; print('files', len(fs), round(sum(f.stat().st_size for f in fs) / 1e6, 2), 'MB; biggest', sorted(((f.stat().st_size // 1024, f.name) for f in fs), reverse=True)[:6])
