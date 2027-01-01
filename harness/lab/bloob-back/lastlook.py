"""The finished code, used once from end to end on the practice site, as a phone has it."""
from kit import *
ids = json.load(open(OUT + "/ids.json"))
with sync_playwright() as p:
    b = p.chromium.launch(); pg = phone(b, who="rook_test", scale=2)
    pg.goto(BASE + "/p/" + ids["hill"]); pg.wait_for_timeout(1500)
    pg.evaluate("() => [...document.querySelectorAll('[data-drawback]')].find((e) => e.getClientRects().length).click()")
    fr = editor(pg); fr.wait_for_function("() => window.SkriblDrawBack && !!SkriblDrawBack.state()"); pg.wait_for_timeout(900)
    lines(pg, fr, [[(.06 + .88 * i / 30, .84 - .34 * math.sin(math.pi * i / 30)) for i in range(31)], [(.7 + .05 * math.cos(i / 20 * 6.283), .2 + .045 * math.sin(i / 20 * 6.283)) for i in range(21)]])
    pg.wait_for_timeout(700); shot(pg, "last-1")
    done(fr); pg.wait_for_timeout(500)
    if not pg.evaluate("() => { const d = document.getElementById('composeDraft'); return !!d && d.getClientRects().length > 0; }"): fr.evaluate("() => document.getElementById('postBtn').click()")
    pg.wait_for_timeout(6500); shot(pg, "last-2")
    pg.evaluate("() => document.querySelector('[data-compose-post]').click()"); pg.wait_for_url(lambda u: "/p/" in u and ids["hill"] not in u, timeout=15000); pg.wait_for_timeout(8500)
    pg.evaluate("() => { const g = document.querySelector('.make-note, .toast'); }"); shot(pg, "last-3")
    a = pg.url.split("/p/")[1].split("?")[0]; pg.goto(BASE + "/?feed=everyone"); pg.wait_for_timeout(1800); shot(pg, "last-4"); print(a, ERR[:5]); b.close()
sheet(["last-1", "last-2", "last-3", "last-4"], "last", h=1000)
