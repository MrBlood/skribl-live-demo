"""scenes.py TREE: the four posts' pages frozen from the tree a practice site runs: `old` (5012, the nib that was seen) or `new` (5013, the quieter one)"""
import os, sys, shutil
W = sys.argv[1]; os.environ["BASE"] = {"old": "http://localhost:5012", "new": "http://localhost:5013"}[W]; os.environ["SUB"] = W + "/"
from freeze import *
A.mkdir(parents=True, exist_ok=True)
def bare(s):      # (nothing that another page would be wanted for)
    for e in s.select("script[src*='splash'], script[src*='push.js'], script[src*='letters.js']"): e.decompose()
for n in ('cat', 'jelly', 'coffee', 'kite'): page(f"{W}-{n}", f"/p/{P[n]}", bare, scripts=['try.js'])
if W == 'new':
    for n in ('cat', 'jelly', 'coffee', 'kite'): shutil.copy(S / f'deck/page/pic-{n}.webp', OUT)
    for f in (S / 'deck2/words').glob('*.json'): shutil.copy(f, A / f'w-{f.stem}.json')
    for f in ("index.html", "deck.js"): shutil.copy(S / "deck2/src" / f, OUT / f)
