"""How the nib moves from one frame to the next, sixty a second: steps.py [words]: its step each frame in px, in each part of the way; and how often it turns back on itself."""
import json, math, pathlib, sys
R = pathlib.Path('/home/user/skribl-live-demo'); sys.path[:0] = [str(R), str(R / 'harness')]
from namesite import *  # noqa
H = pathlib.Path(__file__).parent; WD = json.loads((H / 'fix/words.json').read_text())
with sync_playwright() as pw:
    b = pw.chromium.launch(); w = sys.argv[1] if len(sys.argv) > 1 else 'cat'; size = tuple(int(round(v)) for v in WD[w]['as']['page'])
    pid, sid = post('x', {**WD[w], 'comes': 'pen'}, who=juno, size=size); s = See(b, owner, **PHONE); s.page(pid); s.end(calm=False); s.pg.wait_for_timeout(2600)
    s.pg.evaluate("() => { HOLD = true; }"); s.press(); s.until("!!E.querySelector('.skribl-lift')")
    P = s.run("""() => { const out = [], f = E.getBoundingClientRect(); for (let i = 0; i < 1400; i++) { frame(16.667); const p = document.querySelector('.skribl-pen'); if (!p) break; const r = p.getBoundingClientRect(); out.push([r.left + r.width / 2 - f.left, r.top + r.height / 2 - f.top, +p.style.opacity]); } return out; }""")
    b.close()
SRV.shutdown()
while len(P) > 2 and P[-1] == P[-2]: P.pop()
st = [math.dist(a[:2], b_[:2]) for a, b_ in zip(P, P[1:])]; n = len(P)
turn = sum(1 for a, b_, c in zip(P, P[1:], P[2:]) if (b_[0] - a[0]) * (c[0] - b_[0]) + (b_[1] - a[1]) * (c[1] - b_[1]) < 0)
print('frames', n, 'secs', round(n / 60, 2), 'biggest steps', sorted([(round(v, 1), i) for i, v in enumerate(st)], reverse=True)[:8]); w0, w1 = round(1.04 * 60), n - round(.79 * 60)
mid = st[w0:w1]; print('writing: median', round(sorted(mid)[len(mid) // 2], 2), 'mean', round(sum(mid) / len(mid), 2), 'p95', round(sorted(mid)[int(.95 * len(mid))], 1), 'turns back', turn, 'of', n)
