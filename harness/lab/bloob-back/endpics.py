"""A Bloob's end, as it is and as it would be: endpics.py now|then   (SITE: which practice site)"""
import sys
from kit import *
tag = sys.argv[1]; ids = json.load(open(OUT + "/ids.json"))
END = """async (q) => { const E = document.querySelector(q + ' .skribl-inline'), P = E._skriblInline.up ? E._skriblInline.up() : E._skriblInline; P.seek(P.state().totalMs - 400); P.play(); await new Promise((ok) => setTimeout(ok, 2400)); return P.state().state; }"""
with sync_playwright() as p:
    b = p.chromium.launch()
    for sky in ("day", "night"):
        for n, key, big in (("short", "hill", 0), ("name", "evening", 0), ("long", "long", 0), ("desk", "hill", 1)):
            pg = (desk(b, who="juno", dark=sky == "night", scale=2) if big else phone(b, who="juno", dark=sky == "night", scale=2)); pg.goto(BASE + "/?feed=everyone"); q = f'.post-card[data-post="{ids[key]}"]'; pg.wait_for_selector(q)
            pg.evaluate("(q) => document.querySelector(q).scrollIntoView({ block: 'center' })", q); pg.wait_for_timeout(700)
            pg.evaluate("(q) => document.querySelector(q + ' .skribl-inline-play').click()", q); pg.wait_for_timeout(1500); s = pg.evaluate(END, q)
            pg.evaluate("(q) => document.querySelector(q + ' .post-art').scrollIntoView({ block: 'center' })", q); pg.wait_for_timeout(350)
            r = pg.evaluate("(q) => { const a = document.querySelector(q + ' .skribl-inline').getBoundingClientRect(), l = [...document.querySelectorAll(q + ' .skribl-inline-line')].find((e) => e.getClientRects().length), b = l ? l.getBoundingClientRect() : a; return [a.left, a.top, a.width, b.bottom - a.top]; }", q)
            pg.screenshot(path=f"{OUT}/fin-{n}-{tag}-{sky}.png", clip={"x": r[0] - 10, "y": r[1] - 10, "width": r[2] + 20, "height": r[3] + 14}); print(n, sky, s, [round(v) for v in r]); pg.context.close()
    print(ERR[:3]); b.close()
