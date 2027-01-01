"""Theo draws back on Mira's Bloob, whole: the pen, the drawing, Add, the sheet, Post, and Home. answer.py [dark] [desk] [keep]"""
from kit import *
from art import ANSWER
dark, big = "dark" in sys.argv, "desk" in sys.argv; ids = json.load(open(OUT + "/ids.json")); tag = ("-desk" if big else "") + ("-dark" if dark else "")
with sync_playwright() as p:
    b = p.chromium.launch(); pg = (desk if big else phone)(b, who="theo", dark=dark, scale=1); pg.goto(BASE + "/p/" + ids["hill"]); pg.wait_for_timeout(900)
    pg.evaluate("() => [...document.querySelectorAll('[data-drawback]')].find((e) => e.getClientRects().length).click()"); fr = editor(pg); pg.wait_for_timeout(1300)
    lines(pg, fr, ANSWER, ms=7); pg.wait_for_timeout(700); shot(pg, "draw" + tag); done(fr); pg.wait_for_timeout(300)
    fr.evaluate("() => document.getElementById('postBtn').click()"); pg.wait_for_timeout(900); shot(pg, "sheet0" + tag); pg.wait_for_timeout(3200); shot(pg, "sheet1" + tag)
    print("sheet:", pg.evaluate("() => { const w = document.querySelector('.cmp'); return w.innerText.replace(/\\n+/g, ' | ').slice(0, 500); }"))
    if "keep" not in sys.argv:
        pg.evaluate("() => [...document.querySelectorAll('[data-compose-post]')].find((e) => e.getClientRects().length).click()")
        pg.wait_for_url(lambda u: "/p/" in u and ids["hill"] not in u, timeout=12000); ids["answer"] = pg.url.split("/p/")[1].split("?")[0].split("#")[0]; json.dump(ids, open(OUT + "/ids.json", "w"))
        pg.wait_for_timeout(1500); shot(pg, "posted" + tag); print("answer", ids["answer"], pg.evaluate("() => document.querySelector('.post-page').innerText.replace(/\\n+/g, ' | ').slice(0, 400)"))
    print(ERR[:5]); b.close()
