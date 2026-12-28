"""flip_post.py: a Flip with words on its back, posted from Make's Flip, then read on its post, Home, BloobToob and its link; says what each is doing"""
import json, sys, sqlite3
S = "/tmp/claude-0/s/863979594509/scratchpad/"; F = S + "practice"; OUT = S + "flipread"
import os; os.makedirs(OUT, exist_ok=True)
from playwright.sync_api import sync_playwright
base = json.load(open(F + "/site.json"))["base"]; state = json.load(open(F + "/STATE.json"))
AT = "const T = document.querySelector(q + ' [data-skribl-two]'), E = T && T.nextElementSibling, W = T && T._two && T._two.words(), P = W && W.player;"
LOOK = "(q) => { " + AT + " if (!T) return 'NO TABS'; const L = E._skriblInline && E._skriblInline.state(), s = P && P.state(), l = [...document.querySelectorAll(q + ' .skribl-inline-line')].filter((e) => !e.hidden && e.getBoundingClientRect().height > 4)[0]; return { side: T._two && T._two.side(), tabs: [...T.children].map((x) => x.textContent.trim()).join('|').slice(0, 40), kind: L && L.kind, drawing: L && [L.state, Math.round(L.elapsedMs), Math.round(L.totalMs)], words: s && [s.state, Math.round(s.elapsedMs), Math.round(s.totalMs)], says: l && l.textContent.replace(/\\s+/g, ' ').trim().slice(0, 60) }; }"
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True); ctx.add_cookies(state["people"]["mira"]["cookies"]); pg = ctx.new_page()
    pg.on("pageerror", lambda e: print("PAGEERROR", str(e)[:300])); pg.on("console", lambda m: print("console", m.text[:200]) if m.type == "error" else None)
    pg.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}")
    pg.goto(base + "/explore"); pg.wait_for_function("() => !!window.SocialComposer"); pg.evaluate("() => SocialComposer.open(null)"); pg.click('[data-compose-open="flip"]'); pg.wait_for_selector("#composeFlip.is-ready", timeout=40000)
    fr = pg.query_selector("#composeFlip .facepad-frame").content_frame(); pg.wait_for_timeout(900)
    box = fr.query_selector(".flip-wrap").bounding_box(); m = pg.mouse
    def line(y):
        m.move(box["x"] + box["width"] * .2, box["y"] + box["height"] * y); m.down()
        for i in range(24): m.move(box["x"] + box["width"] * (.2 + .025 * i), box["y"] + box["height"] * (y + .05 * ((i % 6) / 6)))
        m.up(); pg.wait_for_timeout(200)
    for k in range(4):
        line(.3 + .1 * k)
        if k < 3: fr.evaluate("() => document.getElementById('addFrameBtn') ? document.getElementById('addFrameBtn').click() : addFrame()"); pg.wait_for_timeout(250)
    print("pages", fr.evaluate("() => frames.length"))
    fr.click('#modeTab [data-side="bloob"]'); fr.wait_for_function("() => window.SkriblSides && SkriblSides.side() === 'bloob' && !SkriblSides.moving()", timeout=20000)
    fr.evaluate("() => SkriblSides.words.start()"); pg.keyboard.insert_text("A line goes down the stairs,\nand up again, and down."); pg.wait_for_timeout(400)
    fr.evaluate("() => document.getElementById('postBtn').click()"); fr.wait_for_selector("#postOverlay.open"); pg.wait_for_timeout(700); pg.screenshot(path=OUT + "/0-sheet.png")
    fr.fill("#postTitleInput", "Stairs"); fr.evaluate("() => document.getElementById('postSubmitBtn').click()"); pg.wait_for_url("**/p/*", timeout=30000)
    pid = pg.url.split("/p/")[1].split("?")[0]; sid = sqlite3.connect(F + "/site.db").execute("select skribl_id from social_posts where public_id=?", (pid,)).fetchone()[0]; print(pid, sid)
    def go(name, url, q):
        pg.goto(base + url); pg.wait_for_function("(q) => { const t = document.querySelector(q + ' [data-skribl-two]'); return !t || t._two; }", arg=q); pg.wait_for_timeout(1300); print(name, json.dumps(pg.evaluate(LOOK, q))); 
        if pg.evaluate("(q) => !document.querySelector(q + ' [data-skribl-two]')", q): pg.screenshot(path=OUT + f"/{name}-a.png"); return
        pg.evaluate("(q) => document.querySelector(q + ' [data-skribl-two]').scrollIntoView({ block: 'center' })", q); pg.wait_for_timeout(300); pg.screenshot(path=OUT + f"/{name}-a.png")
        pg.locator(q + ' [data-skribl-two] > [data-side="bloob"]').first.tap(); pg.wait_for_timeout(1900); print("  turned", json.dumps(pg.evaluate(LOOK, q))); pg.screenshot(path=OUT + f"/{name}-b.png")
        pg.locator(q + ' [data-skribl-two] > [data-side="skribl"]').first.tap(); pg.wait_for_timeout(900); print("  back", json.dumps(pg.evaluate(LOOK, q))); pg.screenshot(path=OUT + f"/{name}-c.png")
    go("post", "/p/" + pid, ".post-page"); go("home", "/?feed=everyone", f'.post-card[data-post="{pid}"]'); go("toob", "/watch?show=everyone&start=" + pid, f'.wt-slide .post-card[data-post="{pid}"]'); go("link", "/s/" + sid, "body")
    b.close()
