"""Home with the Bloob and its answer on it: at rest, and the answer at four moments. homes.py"""
from kit import *
ids = json.load(open(OUT + "/ids.json"))
with sync_playwright() as p:
    b = p.chromium.launch(); pg = phone(b, who="mira", scale=1); pg.goto(BASE + "/?feed=everyone"); q = f'.post-card[data-post="{ids["answer"]}"]'; pg.wait_for_selector(q); pg.wait_for_timeout(900)
    print(pg.evaluate("(q) => document.querySelector(q).innerText.replace(/\\n+/g, ' | ')", q), "//", pg.evaluate("(q) => [...document.querySelectorAll(q + ' [aria-label]')].map((e) => e.getAttribute('aria-label'))", q))
    shot(pg, "home-rest")
    pg.evaluate("(q) => document.querySelector(q + ' .skribl-inline-play').click()", q)
    for i, ms in enumerate((900, 1700, 1500, 3200, 4200)): pg.wait_for_timeout(ms); shot(pg, f"home-{i}")
    print(pg.evaluate("(q) => { const P = document.querySelector(q + ' .skribl-inline')._skriblInline; return P.state(); }", q))
    pg.context.close()
    pg = phone(b, who="theo", scale=1); pg.goto(BASE + "/p/" + ids["long"]); pg.wait_for_timeout(700); pg.evaluate("() => [...document.querySelectorAll('[data-drawback]')].find((e) => e.getClientRects().length).click()"); fr = editor(pg); pg.wait_for_timeout(1200); shot(pg, "long-0"); pg.wait_for_timeout(3300); shot(pg, "long-1"); pg.context.close()
    print(ERR[:4]); b.close()
