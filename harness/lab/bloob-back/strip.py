"""(scratch) a post with five draw-backs, on a phone: how wide is its page?   strip.py TREE"""
import json, sys
T = sys.argv[1]; sys.argv = [sys.argv[0]]; sys.path[:0] = [T, T + "/harness"]
import os; os.chdir(T)
import namesite as N
MINE = [N.line(N.VIOLET, (.04, .93), (.5, .86), (.96, .93))]
CUL = """() => { const W = document.documentElement.clientWidth, out = []; const clip = (e) => { for (let p = e.parentElement; p && p !== document.body; p = p.parentElement) { const s = getComputedStyle(p); if (/(hidden|auto|scroll|clip)/.test(s.overflowX)) return true; if (s.position === 'fixed') return true; } return false; };
  document.querySelectorAll('body *').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width && r.right > W + 1 && getComputedStyle(e).position !== 'fixed' && !clip(e)) out.push([e.tagName, String(e.className.baseVal ?? e.className).slice(0, 60), Math.round(r.left), Math.round(r.right), getComputedStyle(e).overflowX]); });
  return { inner: innerWidth, client: W, who: out.slice(0, 6), strip: [...document.querySelectorAll('[class*=db-strip], [class*=db-row], .db-list, .db-tiles')].map((e) => [e.className, getComputedStyle(e).overflowX, e.clientWidth, e.scrollWidth]) }; }"""
with N.sync_playwright() as p:
    b = p.chromium.launch()
    pid, _ = N.post("A drawing", lines=MINE)
    def ans(on, who=N.owner): return N.Asks(who).ask("/posts", {"words": "", "draw_back": on, "payload": N.drawing(lines=MINE)}).get_json()
    others = [N.person(f"p{i}", f"Person {i}") for i in range(5)]
    for k, w in enumerate(others):
        r = ans(pid, w)
        s = N.See(b, N.owner, **N.PHONE); s.pg.goto(N.BASE + "/p/" + pid); s.pg.wait_for_timeout(1500)
        g = s.pg.evaluate(CUL); print(k + 1, r.get("ok"), json.dumps(g)[:700]); s.pg.screenshot(path=f"/tmp/claude-0/s/642407649465/scratchpad/back/strip-{k + 1}.png"); s.close()
    b.close()
N.SRV.shutdown() if hasattr(N, "SRV") else None
