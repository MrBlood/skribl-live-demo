import json, sqlite3, sys
from playwright.sync_api import sync_playwright
F="/tmp/claude-0/s/863979594509/scratchpad/practice"; base=json.load(open(F+"/site.json"))["base"]; st=json.load(open(F+"/STATE.json")); ENG=sys.argv[1] if len(sys.argv)>1 else "chromium"
with sync_playwright() as p:
    b=getattr(p,ENG).launch(); c=b.new_context(viewport={"width":402,"height":812},device_scale_factor=2,is_mobile=True,has_touch=True); c.add_cookies(st["people"]["juno"]["cookies"]); g=c.new_page()
    g.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}")
    g.on("response", lambda r: print("   ", r.status, r.url.replace(base,"")[:90], r.request.headers.get("cookie","")[:20]) if "bloob" in r.url and "json" in r.url else None)
    g.goto(base+"/explore"); g.wait_for_function("() => !!window.SocialComposer"); g.evaluate("() => SocialComposer.open(null)"); g.click('[data-compose-open="pad"]'); g.wait_for_selector("#composePad.is-ready",timeout=40000)
    fr=g.query_selector("#composePad .facepad-frame").content_frame(); g.wait_for_timeout(900); r=fr.query_selector(".canvas-wrap").bounding_box(); m=g.mouse
    m.move(r["x"]+80,r["y"]+200); m.down(); [m.move(r["x"]+80+i*8,r["y"]+200+i*3) for i in range(20)]; m.up(); fr.click("#recordBtn")
    fr.click('#modeTab [data-side="bloob"]'); fr.wait_for_function("() => window.SkriblSides && SkriblSides.side()==='bloob' && !SkriblSides.moving()"); fr.evaluate("() => SkriblSides.words.start()"); g.keyboard.insert_text("Mine alone"); g.wait_for_timeout(300)
    fr.evaluate("() => document.getElementById('postBtn').click()"); fr.wait_for_selector("#postOverlay.open"); g.wait_for_timeout(600); fr.click('#postItsBloobSeg [data-who="me"]'); g.wait_for_timeout(200); fr.evaluate("() => document.getElementById('postSubmitBtn').click()"); g.wait_for_url("**/p/*",timeout=30000)
    print(g.url); g.wait_for_timeout(1500); g.locator('[data-skribl-two] > [data-side="bloob"]').first.tap(); g.wait_for_timeout(1500); print(g.evaluate("() => document.querySelector('.skribl-inline.is-words').textContent.slice(0,120)")); b.close()
