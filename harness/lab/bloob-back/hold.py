"""skribl/bloobink.py held to lib/bloobwatch.js: every stroke, every point."""
import json, sys, time
sys.path.insert(0, "/home/user/skribl-live-demo")
from skribl.bloobink import _lay, ink_of, unwritten
R = json.load(open("/tmp/claude-0/s/642407649465/scratchpad/recs.json"))
for n, r in R.items():
    way = r["as"]; h = way["page"][1]; t0 = time.perf_counter(); laid, foot = _lay(way); took = (time.perf_counter() - t0) * 1000
    theirs = r["strokes"]; off, worst = 0, 0.0
    for (c, pts), (tc, tp) in zip(laid, theirs):
        if c != tc or len(pts) != len(tp): off += 1; continue
        worst = max([worst] + [max(abs(a - b) for a, b in zip(p, q)) for p, q in zip(pts, tp)])
    f = ink_of(way); size = len(json.dumps(f["strokes"], separators=(",", ":")))
    print(f"{n:12} strokes {len(laid)}/{len(theirs)} points {sum(len(p) for _, p in laid)} unlike {off} worst {worst:.2e}  foot {foot:.0f} of {h}  took {took:.0f} ms  -> ink {len(f['strokes'])} points, {size // 1024} KB, groups add up {sum(f['strokeGroups']) == len(f['strokes'])}, last at {max([p['y'] for p in f['strokes']] or [0]):.0f}, unwritten {unwritten(way)}")
