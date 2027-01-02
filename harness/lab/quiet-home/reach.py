"""How tall the part of a card is that a finger can take the line by: today's, and each quiet one; and how wide."""
import json, sys, os
sys.path[:0] = ["/home/user/quiet/harness/tools", "/home/user/quiet/harness"]; import ownphone
from playwright.sync_api import sync_playwright
S = "/tmp/claude-0/s/687834978695/scratchpad/"
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for where in ("today", "under", "on"):
        c = b.new_context(color_scheme="light", bypass_csp=True, **ownphone.SCREEN); c.add_cookies([{k: v for k, v in q.items() if k in ("name", "value", "domain", "path", "httpOnly", "secure", "sameSite")} for q in json.load(open(S + "practice_q/STATE.json"))["people"]["owner"]["cookies"]])
        c.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); localStorage.setItem('blooby.splash.v1', '1'); localStorage.setItem('blooby.nameTip', '1'); localStorage.setItem('blooby.tvTip', '1'); } catch (e) {}")
        ownphone.dress(c); pg = c.new_page(); ownphone.frame(pg); pg.goto("http://localhost:5012/"); pg.wait_for_timeout(2600)
        if where != "today": pg.evaluate("(w) => { window.QUIET = w; }", where); pg.add_style_tag(path=S + "qh/quietcard.css"); pg.add_script_tag(path=S + "qh/quietcard.js")
        E = "document.querySelectorAll('.post-card .skribl-inline[data-skribl-id]')[1]"; pg.evaluate(f"() => {E}.scrollIntoView({{ block: 'center', behavior: 'instant' }})"); pg.wait_for_timeout(400); r = pg.evaluate(f"() => {{ const r = {E}.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }}"); pg.touchscreen.tap(r[0] + 120, r[1] + 90); pg.wait_for_timeout(1500)
        if where == "on": pg.touchscreen.tap(r[0] + 120, r[1] + 90); pg.wait_for_timeout(500)
        print(where, pg.evaluate("""(E) => { const el = """ + E + """, card = el.closest('.post-card'), line = [...card.querySelectorAll('.own-line, .skribl-inline-scrub')].filter((e) => e.getClientRects().length && e.getBoundingClientRect().height)[0], q = line.getBoundingClientRect(), hits = (x, y) => { const e = document.elementFromPoint(x, y); return !!e && (e === line || line.contains(e)); };
          const xs = [.15, .5, .85].map((u) => q.left + q.width * u), tall = xs.map((x) => { let n = 0; for (let y = q.top - 50; y < q.bottom + 50; y += .5) n += hits(x, y); return n / 2; }); return { look: [Math.round(q.width), Math.round(q.height)], tall: tall }; }""", None)); c.close()
    b.close()
