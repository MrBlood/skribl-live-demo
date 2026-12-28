"""look_post.py TREE FOLDER OUT [light|dark] [pad|flip]: Make, Draw, a Bloob, the Post sheet, as the practice site's owner, on the owner's phone."""
import json, sys, time
TREE, FOLDER, OUT = sys.argv[1:4]
scheme = sys.argv[4] if len(sys.argv) > 4 else "light"
kind = sys.argv[5] if len(sys.argv) > 5 else "pad"
sys.path[:0] = [TREE + "/harness", TREE + "/harness/tools"]
import ownphone
from playwright.sync_api import sync_playwright
base = json.load(open(FOLDER + "/site.json"))["base"]
state = json.load(open(FOLDER + "/STATE.json"))
POEM = "Moss asleep on the warm stone\nno one told him\nthe world was his\n\nhe had it already"
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(color_scheme=scheme, **ownphone.SCREEN)
    ownphone.dress(ctx)
    ctx.add_cookies(state["people"]["owner"]["cookies"])
    pg = ctx.new_page()
    pg.on("console", lambda m: print("console", m.type, m.text[:200]) if m.type in ("error",) else None)
    pg.on("pageerror", lambda e: print("PAGEERROR", str(e)[:300]))
    ownphone.frame(pg)
    pg.goto(base + "/")
    pg.wait_for_timeout(600)
    pg.locator("[data-make]:visible").first.tap()
    pg.wait_for_timeout(700)
    pg.locator('[data-compose-open="%s"]' % kind).tap()
    fe = pg.wait_for_selector("#compose%s .facepad-frame" % ("Flip" if kind == "flip" else "Pad"))
    fr = fe.content_frame()
    pg.wait_for_selector("#compose%s.is-ready" % ("Flip" if kind == "flip" else "Pad"), timeout=30000)
    pg.wait_for_timeout(700)
    print("frame", fr.url, fr.evaluate("() => ({tabs: !!document.querySelector('#modeTab.mode-pair'), goes: (typeof bloob !== 'undefined') && bloob.goes})"))
    pg.screenshot(path=f"{OUT}/{kind}-{scheme}-0.png")
    box = fr.query_selector("#canvas, #pad").bounding_box()
    cdp = ctx.new_cdp_session(pg)
    def line(pts):
        for i, (x, y) in enumerate(pts):
            cdp.send("Input.dispatchTouchEvent", {"type": "touchStart" if i == 0 else "touchMove", "touchPoints": [{"x": box["x"] + x * box["width"], "y": box["y"] + y * box["height"], "force": .6}]})
            time.sleep(.008)
        cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        time.sleep(.05)
    import math
    line([(.5 + .22 * math.cos(a / 18 * 6.283 / 2), .52 + .24 * math.sin(a / 18 * 6.283 / 2)) for a in range(37)])
    line([(.34, .36), (.33, .24), (.43, .31)]); line([(.57, .31), (.67, .24), (.66, .36)])
    line([(.43, .5), (.44, .5)]); line([(.56, .5), (.57, .5)]); line([(.47, .6), (.5, .63), (.53, .6)])
    pg.wait_for_timeout(300)
    if kind == "pad" and fr.locator("#recordBtn").is_visible(): fr.locator("#recordBtn").tap()
    pg.wait_for_timeout(500)
    pg.screenshot(path=f"{OUT}/{kind}-{scheme}-1.png")
    fr.locator('#modeTab [data-side="bloob"]').tap()
    fr.wait_for_function("() => window.SkriblSides && SkriblSides.side() === 'bloob' && !SkriblSides.moving()", timeout=20000)
    pg.wait_for_timeout(200)
    fr.locator(".bl-view").tap()
    pg.wait_for_timeout(200)
    pg.keyboard.type(POEM.replace("\n", "\r"), delay=12) if False else fr.locator(".bl-field").type(POEM, delay=12)
    pg.wait_for_timeout(500)
    pg.screenshot(path=f"{OUT}/{kind}-{scheme}-2.png")
    fr.evaluate("() => document.activeElement && document.activeElement.blur()")
    pg.wait_for_timeout(300)
    t0 = time.time()
    fr.locator("#postBtn").tap()
    fr.wait_for_selector("#postOverlay.open", timeout=8000)
    pg.wait_for_timeout(900)
    pg.screenshot(path=f"{OUT}/{kind}-{scheme}-3.png")
    print("sheet", fr.evaluate("""() => { const q = (s) => document.querySelector(s), r = (e) => { const b = e.getBoundingClientRect(); return [b.x, b.y, b.width, b.height].map((v) => +v.toFixed(2)); };
      return { row: !q('#postItsBloob').hidden, tabs: q('#postTabs') && !q('#postTabs').hidden && r(q('#postTabs')), pic: r(q('#postPreview')), who: bloob.who(), hint: q('#postItsBloobHint').textContent,
        pressed: [...document.querySelectorAll('#postItsBloobSeg button')].map((b) => [b.textContent, b.getAttribute('aria-pressed')]) }; }"""))
    if fr.locator("#postTabs").count():
        fr.locator('#postTabs [data-side="bloob"]').tap()
        fr.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.querySelector('#postTabs .mode-move')", timeout=12000)
        pg.wait_for_timeout(300)
        pg.screenshot(path=f"{OUT}/{kind}-{scheme}-4.png")
    fr.locator('#postItsBloobSeg [data-who="me"]').tap()
    pg.wait_for_timeout(600)
    pg.screenshot(path=f"{OUT}/{kind}-{scheme}-5.png")
    print("after", fr.evaluate("""async () => { await bloob.ready(); const p = bloob.into({}); return { who: bloob.who(), kept: bloob.kept().for, into: { for: p.bloob.for, text: p.bloob.text.length, as: p.bloob.as ? JSON.stringify(p.bloob.as).length : 0, lines: p.bloob.as && p.bloob.as.lines.length } }; }"""))
    b.close()
