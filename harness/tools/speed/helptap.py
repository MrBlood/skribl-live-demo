"""How it works, tapped straight after drawing, on a slow phone: from the tap on its row to the sheet's first move, and
how much of its glide the page held up. usage: helptap.py BASE [reads MENU ms]"""
import sys, statistics
sys.path.insert(0, sys.argv[2])
from playwright.sync_api import sync_playwright
BASE, MENU = sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 900
READ = """(item) => new Promise(res => { const d = document.getElementById('helpDrawer'), i = d.querySelector('.help-drawer-inner'), out = [], t0 = performance.now();
  const T0 = document.timeline.currentTime; let long = 0;
  document.querySelector(item).click();
  (function tick() { const r = i.getBoundingClientRect(); out.push([performance.now() - t0, d.hidden ? null : Math.round(r.top)]);
    if (performance.now() - t0 < 1500) requestAnimationFrame(tick); else res(out); })(); })"""
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, route, menu, item, cv in (("Pad", "/skribl-pad", "#menuBtn", "#helpItem", "#canvas"), ("Flip", "/flip", "#moreBtn", "#miInfo", "#pad")):
        got = []
        for k in range(4):
            c = b.new_context(**p.devices["iPhone 13"]) if False else b.new_context(viewport={"width": 402, "height": 812}, has_touch=True, is_mobile=True, device_scale_factor=3)
            c.add_init_script("try { localStorage.setItem('skribl.learncard.note.v1', '1'); } catch (e) {}")
            q = c.new_page()
            q.goto(BASE + route); q.wait_for_timeout(1500)
            q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
            cdp = c.new_cdp_session(q); cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
            box = q.locator(cv).bounding_box()
            t = lambda ty, x, y: cdp.send("Input.dispatchTouchEvent", {"type": ty, "touchPoints": [] if ty == "touchEnd" else [{"x": x, "y": y}]})
            for s in range(6):
                x, y = box["x"] + 60, box["y"] + 60 + s * 20
                t("touchStart", x, y)
                for i in range(8): t("touchMove", x + i * 14, y + (i % 3) * 5); q.wait_for_timeout(16)
                t("touchEnd", 0, 0); q.wait_for_timeout(300)
            r = q.locator(menu).bounding_box()
            t("touchStart", r["x"] + r["width"] / 2, r["y"] + r["height"] / 2); t("touchEnd", 0, 0)
            q.wait_for_timeout(MENU)
            was = q.evaluate("() => window.SkriblHelpReady === true || !!document.querySelector('#helpWatch') && !window.skriblLoadHelp")
            fr = q.evaluate(READ, item)
            up = next((t for t, top in fr if top is not None), None)
            gaps = sorted((round(fr[i + 1][0] - fr[i][0]) for i in range(len(fr) - 1) if up is not None and fr[i][0] >= up), reverse=True)[:3]
            got.append((round(up) if up is not None else None, gaps, was))
            c.close()
        print(f"{name}: tap to the sheet's first frame {statistics.median(g[0] for g in got)} ms {[g[0] for g in got]}; longest frames of its rise {got[0][1]}; in already {[g[2] for g in got]}", flush=True)
    b.close()
