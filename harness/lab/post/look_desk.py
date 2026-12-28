"""look_desk.py TREE FOLDER OUT [light|dark] [pad|flip] [tall|wide]: the same on a computer, 1280 by 800, with a mouse."""
import json, sys, math
TREE, FOLDER, OUT = sys.argv[1:4]
scheme, kind = (sys.argv + ["light", "pad"])[4:6] if len(sys.argv) > 5 else ("light", "pad")
sys.path[:0] = [TREE + "/harness"]
from playwright.sync_api import sync_playwright
base = json.load(open(FOLDER + "/site.json"))["base"]; state = json.load(open(FOLDER + "/STATE.json"))
POEM = "Moss asleep on the warm stone\nno one told him\nthe world was his\n\nhe had it already"
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(color_scheme=scheme, viewport={"width": 1280, "height": 800}, device_scale_factor=2)
    ctx.add_cookies(state["people"]["owner"]["cookies"]); pg = ctx.new_page()
    pg.on("pageerror", lambda e: print("PAGEERROR", str(e)[:300]))
    pg.goto(base + "/"); pg.wait_for_timeout(500)
    pg.locator("[data-make]:visible").first.click(); pg.wait_for_timeout(500)
    pg.locator('[data-compose-open="%s"]' % kind).click()
    W = "Flip" if kind == "flip" else "Pad"
    fr = pg.wait_for_selector("#compose%s .facepad-frame" % W).content_frame()
    pg.wait_for_selector("#compose%s.is-ready" % W, timeout=30000); pg.wait_for_timeout(700)
    bx = fr.query_selector("#canvas, #pad").bounding_box()
    def line(pts):
        for i, (x, y) in enumerate(pts):
            (pg.mouse.move)(bx["x"] + x * bx["width"], bx["y"] + y * bx["height"])
            if not i: pg.mouse.down()
        pg.mouse.up()
    line([(.5 + .2 * math.cos(a / 18 * 3.1416), .55 + .28 * math.sin(a / 18 * 3.1416)) for a in range(37)]); line([(.36, .36), (.36, .2), (.45, .3)]); line([(.55, .3), (.64, .2), (.64, .36)])
    if kind == "pad" and fr.locator("#recordBtn").is_visible(): fr.locator("#recordBtn").click()
    pg.wait_for_timeout(300)
    fr.locator('#modeTab [data-side="bloob"]').click()
    fr.wait_for_function("() => window.SkriblSides && SkriblSides.side() === 'bloob' && !SkriblSides.moving()", timeout=20000)
    fr.locator(".bl-field").type(POEM, delay=6); pg.wait_for_timeout(400)
    pg.screenshot(path=f"{OUT}/desk-{kind}-{scheme}-2.png")
    fr.locator("#postBtn").click(); fr.wait_for_selector("#postOverlay.open", timeout=8000); pg.wait_for_timeout(800)
    pg.screenshot(path=f"{OUT}/desk-{kind}-{scheme}-3.png")
    fr.locator('#postTabs [data-side="bloob"]').click(); pg.wait_for_timeout(1200)
    pg.screenshot(path=f"{OUT}/desk-{kind}-{scheme}-4.png")
    print(kind, scheme, fr.evaluate("() => { const r = (s) => { const b = document.querySelector(s).getBoundingClientRect(); return [b.x, b.y, b.width, b.height].map((v) => +v.toFixed(1)); }; return { tabs: r('#postTabs'), pic: r('#postPreview'), row: r('#postItsBloob'), foot: r('#postFoot'), sheet: r('#postSheet') }; }"))
    b.close()
