"""Names signed for the page's people: a pen's own weight on Script's lines (thick coming down, a hair going up), close and rising, no two alike."""
import json, math, sys
sys.path.insert(0, "/home/user/skribl-live-demo"); from social import signature as sg
from kite import cat
def sign(name, font="script", tight=.93, slant=-.13, up=4.0, down=9.0, wild=0, tail=None, tall=1.0):
    lines, wide = sg._laid(name, font); out = []
    for r in lines:
        q = cat([(x * sg.CAP * tight, -y * sg.CAP * tall) for x, y in r], 2.0) if len(r) > 1 else [(r[0][0] * sg.CAP * tight, -r[0][1] * sg.CAP)] * 2; row = []; w = up
        for i, (x, y) in enumerate(q):
            a, b = q[max(0, i - 3)], q[min(len(q) - 1, i + 3)]; d = math.dist(a, b) or 1; v = (b[1] - a[1]) / d; w += ((up + (down - up) * max(0, v) ** 1.3) - w) * .16; e = min(1, i / 5, (len(q) - 1 - i) / 7); x, y = x + wild * math.sin(y / 23 + i / 40) , y + wild * math.sin(x / 31)
            row.append((x * math.cos(slant) - y * math.sin(slant), x * math.sin(slant) + y * math.cos(slant), max(1.4, w * (.45 + .55 * e))))
        out.append(row)
    return out
P = {"mira": sign("Mira", wild=1.2), "juno": sign("Juno", tight=.9, slant=-.16, down=10), "theo": sign("Theo", tight=.98, slant=-.05, up=5, down=7.4, tall=.94), "ada": sign("Ada", tight=.96, slant=-.2, up=3.4, down=9.6), "leo": sign("Leo", tight=.88, slant=-.1, up=5, down=10.5, tall=1.06), "wren": sign("Wren", tight=.86, slant=-.15, wild=1.8), "kit": sign("Kit", tight=.95, slant=-.08, up=4.4, down=8.4), "wilhelmina": sign("Wilhelmina", tight=.8, slant=-.07, up=3.8, down=8.2, wild=1.4), "pip_test": sign("Pip", tight=.9), "rook_test": sign("Rook", tight=.9, slant=-.1)}
json.dump({k: [[[round(v, 1) for v in p] for p in r] for r in s] for k, s in P.items()}, open("signs.json", "w")); print(sum(len(r) for s in P.values() for r in s))
class W:
    def __init__(s, h, n): s.handle, s.display_name = h, n
import os; os.environ["BLOOBY_SIGNS"] = os.path.abspath("signs.json")
rows = []
for h, n in (("mira", "Mira"), ("juno", "Juno"), ("theo", "Theo"), ("ada", "Ada"), ("leo", "Leo"), ("wren", "Wren"), ("kit", "Kit"), ("wilhelmina", "Wilhelmina"), ("", "Sam Reyes"), ("", "Thelonious"), ("", "Jo"), ("", "Zoë")):
    m = sg.signature_of(W(h, n)); k = .22; svg = "".join(f'<path d="{d}" stroke-width="{w}"/>' for d, w in m["d"]); rows.append((n, m, len(svg))); 
    rows[-1] += (f'<svg viewBox="{m["box"]}" width="{m["wide"]*k:.1f}" height="{m["high"]*k:.1f}" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round">{svg}</svg>',)
    print(n, m["wide"], m["high"], "paths", len(m["d"]), "bytes", len(svg))
open("signs.html", "w").write('<body style="margin:0;background:#f6f2ea;color:#5d3ce0;display:flex;flex-wrap:wrap;gap:22px;padding:20px;width:640px">' + "".join(f'<div>{r[3]}</div>' for r in rows) + "".join(f'<div>{r[3].replace("width=", "style=zoom:3 width=", 1)}</div>' for r in rows[:9]))
