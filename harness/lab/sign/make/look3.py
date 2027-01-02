import sys
from playwright.sync_api import sync_playwright
O="/tmp/claude-0/s/828744287579/scratchpad/halo/"
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={"width":402,"height":720},device_scale_factor=2,is_mobile=True,has_touch=True); q=c.new_page(); errs=[]; q.on("pageerror",lambda e: errs.append(str(e))); q.on("console",lambda m: errs.append(m.text) if m.type=="error" else None)
    q.goto("file://"+O+"page3/index.html"); q.wait_for_timeout(300); s=lambda: q.evaluate("() => DEMO.state()"); print(s())
    def finger(pts, ms=16):
        d=c.new_cdp_session(q); d.send("Input.dispatchTouchEvent",{"type":"touchStart","touchPoints":[{"x":pts[0][0],"y":pts[0][1]}]})
        for x,y in pts[1:]: q.wait_for_timeout(ms); d.send("Input.dispatchTouchEvent",{"type":"touchMove","touchPoints":[{"x":x,"y":y}]})
        d.send("Input.dispatchTouchEvent",{"type":"touchEnd","touchPoints":[]}); q.wait_for_timeout(60)
    bx=lambda sel: q.evaluate("(s) => { const r=document.querySelector(s).getBoundingClientRect(); return [r.left,r.top,r.width,r.height]; }",sel)
    x,y,w,h=bx("#sign"); finger([(x+20,y+36)]+[(x+20+(w*.6-20)*i/20,y+36) for i in range(1,21)]); a=s(); print("dragged to .6:", round(a["k"],3), a["playing"]); q.locator("#go").tap(); q.wait_for_timeout(200); q.screenshot(path=O+"p3_0.png"); print("paused:", s()["playing"])
    q.locator(".pick button >> nth=1").tap(); q.wait_for_timeout(500); sx,sy,sw,sh=bx("#stage"); finger([(sx+sw-9,sy+sh*.3)]+[(sx+sw-9,sy+sh*(.3+.03*i)) for i in range(1,14)]); print("frame dragged:", round(s()["k"],3)); q.wait_for_timeout(200); q.screenshot(path=O+"p3_1.png")
    q.locator("#nx").tap(); q.wait_for_timeout(700); q.locator(".pick button >> nth=2").tap(); q.wait_for_timeout(400); px,py,pw,ph=bx("#papers"); q.touchscreen.tap(px+pw*.72,py+50); q.wait_for_timeout(600); print("a paper touched:", round(s()["k"],3), s()["name"]); q.locator("#go").tap(); q.wait_for_timeout(150); q.screenshot(path=O+"p3_2.png")
    X,Y,W,H=bx("#pic"); q.touchscreen.tap(X+W/2,Y+H/2); q.wait_for_timeout(200); print("tap on the drawing:", s()["playing"]); q.locator("#sp").tap(); q.locator("#sp").tap(); print("speed", q.locator("#sp").inner_text()); q.wait_for_timeout(4500); z=s(); print("to its end:", z["k"], z["playing"]); q.screenshot(path=O+"p3_end.png"); q.locator("#nx").tap(); q.wait_for_timeout(600); q.locator(".pick button >> nth=0").tap(); q.wait_for_timeout(2500); q.locator("#go").tap(); q.wait_for_timeout(200); q.screenshot(path=O+"p3_3.png"); print(s()["name"], "wide:", q.evaluate("() => [document.documentElement.scrollWidth, innerWidth]"), "errors:", errs); b.close()
