"""look_read.py TREE FOLDER OUT WHO PLACE POST [light|dark] [phone|desk] [name] [wait]: a post with words, read in PLACE (post, home, toob, full), as it stands, turned over, and later."""
import json, sys
TREE, FOLDER, OUT, WHO, PLACE, POST = sys.argv[1:7]
A = sys.argv[7:]; scheme, screen, name, wait = (A + ["light", "phone", PLACE, "1300"][len(A):])[:4]
sys.path[:0] = [TREE + "/harness", TREE + "/harness/tools"]
import ownphone
from playwright.sync_api import sync_playwright
base = json.load(open(FOLDER + "/site.json"))["base"]; state = json.load(open(FOLDER + "/STATE.json"))
with sync_playwright() as p:
    b = p.chromium.launch(); phone = screen == "phone"
    kw = dict(ownphone.SCREEN) if phone else dict(viewport={"width": 1280, "height": 860})
    kw["device_scale_factor"] = 2
    ctx = b.new_context(color_scheme=scheme, **kw)
    if phone: ownphone.dress(ctx)
    ctx.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}")
    if WHO != "nobody": ctx.add_cookies(state["people"][WHO]["cookies"])
    pg = ctx.new_page()
    pg.on("console", lambda m: print("console", m.text[:240]) if m.type == "error" else None); pg.on("pageerror", lambda e: print("PAGEERROR", str(e)[:400]))
    if phone: ownphone.frame(pg)
    at = {"post": "/p/" + POST, "full": "/p/" + POST, "home": "/?feed=everyone", "toob": "/watch?show=everyone&start=" + POST}[PLACE]
    pg.goto(base + at); pg.wait_for_timeout(1500)
    R = {"post": ".post-page", "full": ".post-page", "home": f'[data-post="{POST}"]', "toob": f'.wt-slide [data-post="{POST}"]'}[PLACE]
    if PLACE == "home":
        pg.evaluate("(q) => { const e = document.querySelector(q); e && e.scrollIntoView({ block: 'center' }); }", R); pg.wait_for_timeout(700)
    if PLACE == "full":
        (pg.locator(R + " .post-art .skribl-inline-full").first.tap if phone else pg.locator(R + " .post-art .skribl-inline-full").first.click)(); pg.wait_for_timeout(900)
    pg.screenshot(path=f"{OUT}/{name}-0.png")
    say = """(q) => { const t = document.querySelector(q + ' [data-skribl-two]'); if (!t) return null; const e = t.nextElementSibling, r = t.getBoundingClientRect(), f = e.getBoundingClientRect(), W = t._two && t._two.words();
      return { side: t._two && t._two.side(), hidden: t.hidden, tab: [r.x, r.y, r.width, r.height].map((v) => +v.toFixed(2)), box: [f.x, f.y, f.width, f.height].map((v) => +v.toFixed(2)), drawing: e._skriblInline.state().state,
        words: W && { state: W.player && W.player.state(), over: W.view.scrollHeight - W.view.clientHeight, top: W.view.scrollTop, row: [W.row.className, W.row.getBoundingClientRect().height], canvas: W.player && [W.player.el.querySelector('canvas').width, W.player.el.querySelector('canvas').height] } }; }"""
    print(name, "rest", json.dumps(pg.evaluate(say, R)))
    T = R + ' [data-skribl-two] [data-side="bloob"]'
    if pg.locator(T).count():
        (pg.locator(T).tap if phone else pg.locator(T).click)()
        pg.wait_for_function("(q) => { const t = document.querySelector(q + ' [data-skribl-two]'); return t._two && t._two.side() === 'bloob' && !t.querySelector('.mode-move'); }", arg=R, timeout=15000)
        pg.wait_for_timeout(120); pg.screenshot(path=f"{OUT}/{name}-1.png"); print(name, "turned", json.dumps(pg.evaluate(say, R)))
        pg.wait_for_timeout(int(wait)); pg.screenshot(path=f"{OUT}/{name}-2.png"); print(name, "later", json.dumps(pg.evaluate(say, R)))
    b.close()
