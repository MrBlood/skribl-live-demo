"""The Room card's line for the page the owner is shown: now, offered, going, done; a phone by day and at night, a computer."""
import os, sys, sqlite3
os.environ["SITE"] = "/tmp/claude-0/s/642407649465/scratchpad/songsite"
from kit import *
import io
from PIL import Image
def again():      # the older songs put back, as they were
    a, b = sqlite3.connect(SITE + "/older.db"), sqlite3.connect(SITE + "/site.db", timeout=20); a.backup(b); b.commit(); b.close(); a.close()
def card(pg, name, pad=14):
    pg.evaluate("() => document.getElementById('runRoom').closest('section').scrollIntoView({ block: 'center' })"); pg.wait_for_timeout(350)
    f = pg.query_selector("#runRoom"); r = pg.evaluate("() => { const r = document.getElementById('runRoom').closest('section').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    pg.screenshot(path=f"{OUT}/{name}.png", clip={"x": max(0, r[0] - pad), "y": r[1] - pad, "width": r[2] + 2 * pad, "height": r[3] + 2 * pad}); print(name, [round(v) for v in r])
with sync_playwright() as p:
    b = p.chromium.launch()
    for tag, make in [x for x in (("light", lambda: phone(b, who="owner", scale=2)), ("dark", lambda: phone(b, who="owner", dark=True, scale=2)), ("desk", lambda: desk(b, who="owner", scale=2)), ("deskdark", lambda: desk(b, who="owner", dark=True, scale=2))) if x[0] in (sys.argv[1:] or [x[0]])]:
        again(); pg = make(); pg.goto(BASE + "/running"); pg.wait_for_timeout(800)
        pg.evaluate("() => { const e = document.querySelector('.run-songs'); e.style.display = 'none'; }"); card(pg, f"songs-now-{tag}"); pg.evaluate("() => { document.querySelector('.run-songs').style.display = ''; }")
        card(pg, f"songs-offer-{tag}"); asked = []
        def hear(r):
            asked.append(1)
            if len(asked) == 1: r.fulfill(json={"ok": True, "moved": 9, "after": 0, "left": 15, "more": True})
            elif len(asked) == 2: pg._held = r
            else: r.continue_()
        pg.route("**/running/songs", hear); pg.evaluate("() => document.querySelector('[data-songs-go]').click()"); pg.wait_for_function("() => /to go$/.test(document.querySelector('[data-songs-name]').textContent)"); card(pg, f"songs-going-{tag}"); pg._held.continue_()
        pg.wait_for_function("() => !document.querySelector('[data-songs-go]')", timeout=30000); pg.wait_for_timeout(300); print(pg.evaluate("() => document.querySelector('[data-songs-meta]').textContent")); card(pg, f"songs-done-{tag}"); pg.context.close()
    print(ERR[:4]); b.close()
for tag in sys.argv[1:] or ("light", "dark", "desk", "deskdark"): sheet([f"songs-{k}-{tag}" for k in ("now", "offer", "going", "done")], f"songs-{tag}", h=900)
