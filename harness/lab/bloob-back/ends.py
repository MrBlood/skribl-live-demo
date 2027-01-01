"""What stands on a Bloob once it has written itself out, on Home and on its page, beside what stands on a drawing."""
from kit import *
ids = json.load(open(OUT + "/ids.json"))
with sync_playwright() as p:
    b = p.chromium.launch()
    for n, key, path in (("home-bloob", "hill", "/?feed=everyone"), ("home-front", "evening", "/?feed=everyone"), ("home-long", "long", "/?feed=everyone"), ("page-bloob", "hill", "/p/"), ("page-front", "evening", "/p/")):
        pg = phone(b, who="juno", scale=1); pg.goto(BASE + (path + ids[key] if path == "/p/" else path)); q = ".post-page" if path == "/p/" else f'.post-card[data-post="{ids[key]}"]'; pg.wait_for_selector(q)
        pg.evaluate("(q) => document.querySelector(q).scrollIntoView({ block: 'center' })", q); pg.wait_for_timeout(700)
        if path != "/p/": pg.evaluate("(q) => document.querySelector(q + ' .skribl-inline-play').click()", q)
        pg.wait_for_timeout(1500)
        r = pg.evaluate("""async (q) => { const E = document.querySelector(q + ' .skribl-inline'), P = E._skriblInline.up ? E._skriblInline.up() : E._skriblInline; P.seek(P.state().totalMs - 300); P.play(); await new Promise((ok) => setTimeout(ok, 2200));
          return [P.state().state, [...document.querySelectorAll(q + ' .post-art button, ' + q + ' .post-art .db-end')].filter((e) => e.getClientRects().length && +getComputedStyle(e).opacity > .1 && getComputedStyle(e).visibility !== 'hidden').map((e) => e.className + ':' + e.innerText.trim().slice(0, 30))]; }""", q)
        print(n, r); shot(pg, "end-" + n); pg.context.close()
    print(ERR[:3]); b.close()
