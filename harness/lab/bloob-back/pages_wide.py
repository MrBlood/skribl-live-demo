"""(scratch) every page of the site on a phone, with a row long enough to slide: is any wider than the phone?   pages_wide.py TREE"""
import json, sys, os
T = sys.argv[1]; sys.argv = [sys.argv[0]]; sys.path[:0] = [T, T + "/harness"]; os.chdir(T)
import namesite as N
MINE = [N.line(N.VIOLET, (.04, .93), (.5, .86), (.96, .93))]
with N.sync_playwright() as p:
    b = p.chromium.launch()
    def ans(on, who): return N.Asks(who).ask("/posts", {"words": "", "draw_back": on, "payload": N.drawing(lines=MINE)}).get_json()
    others = [N.person(f"pq{i}", f"Somebody With A Long Name {i}") for i in range(6)]
    many = [N.Asks(N.juno).post("/posts", {"art": True, "title": f"A house by the sea number {i}", "payload": N.drawing(lines=MINE)})["post"] for i in range(7)]
    for w in others: ans(many[0], w)
    for m in many[1:]: ans(m, N.owner)
    s = N.See(b, N.owner, **N.PHONE)
    rules = sorted({str(r) for r in N.app.url_map.iter_rules() if "GET" in r.methods and "<" not in str(r) and not str(r).startswith(("/api", "/static", "/media", "/skribl-pad", "/flip")) and "." not in str(r)})
    handle = N.Asks(N.juno).page("/p/" + many[0]); import re; h = re.search(r'href="(/@?[\w/]*juno[\w]*)"', handle); print("her page:", h and h.group(1), len(rules))
    for path in ["/p/" + many[0]] + ([h.group(1)] if h else []) + rules:
        r = s.pg.goto(N.BASE + path); s.pg.wait_for_timeout(120)
        g = s.pg.evaluate("""() => { const W = document.documentElement.clientWidth; return { inner: innerWidth, rows: [...document.querySelectorAll('body *')].filter((e) => /(auto|scroll)/.test(getComputedStyle(e).overflowX) && e.scrollWidth > e.clientWidth + 1).map((e) => [String(e.className).slice(0, 24), getComputedStyle(e).position, e.clientWidth, e.scrollWidth]) }; }""")
        (g["inner"] > 402 or g["rows"]) and print(r.status, path, g["inner"], "WIDER" if g["inner"] > 402 else "", json.dumps(g["rows"])[:260])
    s.close(); b.close()
