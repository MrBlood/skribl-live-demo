"""look_watch.py TREE FOLDER OUT POST WHO [light|dark] [phone|desk] [name]: a post with words, looked at and turned over, by WHO."""
import json, sys
TREE, FOLDER, OUT, POST, WHO = sys.argv[1:6]
A = sys.argv[6:]; scheme, screen, name = (A + ["light", "phone", "w"][len(A):])[:3]
sys.path[:0] = [TREE + "/harness", TREE + "/harness/tools"]
import ownphone
from playwright.sync_api import sync_playwright
base = json.load(open(FOLDER + "/site.json"))["base"]; state = json.load(open(FOLDER + "/STATE.json"))
with sync_playwright() as p:
    b = p.chromium.launch()
    kw = ownphone.SCREEN if screen == "phone" else dict(viewport={"width": 1280, "height": 860}, device_scale_factor=2)
    ctx = b.new_context(color_scheme=scheme, **kw)
    if screen == "phone": ownphone.dress(ctx)
    if WHO != "nobody": ctx.add_cookies(state["people"][WHO]["cookies"])
    pg = ctx.new_page()
    pg.on("console", lambda m: print("console", m.text[:240]) if m.type == "error" else None); pg.on("pageerror", lambda e: print("PAGEERROR", str(e)[:400]))
    if screen == "phone": ownphone.frame(pg)
    pg.goto(base + "/p/" + POST); pg.wait_for_timeout(1500)
    pg.screenshot(path=f"{OUT}/{name}-0.png")
    T = '.post-page [data-skribl-two] [data-side="bloob"]'
    print("tabs", pg.evaluate("""() => { const t = document.querySelector('.post-page [data-skribl-two]'); if (!t) return null; const e = t.nextElementSibling, r = t.getBoundingClientRect(), f = e.getBoundingClientRect(); return { hidden: t.hidden, tab: [r.x, r.y, r.width, r.height], box: [f.x, f.y, f.width, f.height], foot: f.top - r.bottom, fill: t.style.cssText }; }"""))
    if pg.locator(T).count():
        (pg.locator(T).tap if screen == "phone" else pg.locator(T).click)()
        pg.wait_for_function("() => { const t = document.querySelector('.post-page [data-skribl-two]'); return t._two && t._two.side() === 'bloob' && !t.querySelector('.mode-move'); }", timeout=15000)
        pg.wait_for_timeout(500); pg.screenshot(path=f"{OUT}/{name}-1.png")
        print("words", pg.evaluate("""() => { const b = document.querySelector('.post-page .is-words'), v = b.querySelector('.skribl-words-view'), c = b.querySelector('canvas'), t = document.querySelector('.post-page [data-skribl-two]')._two.words(); return { over: v.scrollHeight - v.clientHeight, canvas: [c.width, c.height], line: t.row.textContent.replace(/\\s+/g, ' ').trim(), rows: t.row.getBoundingClientRect().height, said: b.querySelector('.bw-said').textContent.length, state: t.player.state() }; }"""))
        box = pg.locator(".post-page .is-words"); (box.tap if screen == "phone" else box.click)()
        pg.wait_for_timeout(1300); pg.screenshot(path=f"{OUT}/{name}-2.png")
        print("playing", pg.evaluate("() => { const t = document.querySelector('.post-page [data-skribl-two]')._two.words(); return t.player.state(); }"))
    b.close()
