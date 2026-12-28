import json, sys
sys.path[:0] = ["/home/user/skribl-live-demo/harness/tools", "/home/user/skribl-live-demo/harness"]
import ownphone
from playwright.sync_api import sync_playwright
Q = "() => { const o = {}; for (const s of ['.header', '#editorBackBtn', '.brand', '.brand svg', '#recIndicator', '#playBtn', '#postBtn', '#tuneBtn', '#menuBtn', '#modeTab', '#recordBtn', '.frame', '#frame', '#padFrame']) { const e = document.querySelector(s); if (!e) continue; const r = e.getBoundingClientRect(), c = getComputedStyle(e); if (r.width && c.display !== 'none' && +c.opacity > .05) o[s] = [r.left, r.top, r.width, r.height].map(v => +v.toFixed(1)); } o.body = document.body.className; return o; }"
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for th in ("light", "dark"):
        o = dict(ownphone.SCREEN); o["device_scale_factor"] = 2; c = b.new_context(color_scheme=th, **o); q = c.new_page()
        q.goto("http://127.0.0.1:5001/skribl-pad?back=/social/"); q.wait_for_timeout(1500); print(th, "blank", json.dumps(q.evaluate(Q))); q.screenshot(path=f"way/real-{th}-0.png")
        bx = q.evaluate("() => { const e = document.querySelector('canvas'), r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }"); x, y = bx[0] + 80, bx[1] + 160; q.mouse.move(x, y); q.mouse.down(); [(q.mouse.move(x + 6 * i, y + 30 * (i % 5)), q.wait_for_timeout(14)) for i in range(30)]; q.mouse.up(); q.wait_for_timeout(900); print(th, "a take", json.dumps(q.evaluate(Q))); q.screenshot(path=f"way/real-{th}-1.png")
        d = q.evaluate("() => { const l = [...document.querySelectorAll('.header button')].filter(e => e.getBoundingClientRect().width).map(e => [e.id, e.textContent.trim().slice(0, 20), e.getAttribute('aria-label')]); return l; }"); print("  buttons", d)
        if th == "light" or True:
            try: q.locator("#recordBtn").click(timeout=2500); q.wait_for_timeout(1000); print(th, "done", json.dumps(q.evaluate(Q))); q.screenshot(path=f"way/real-{th}-2.png")
            except Exception as e: print("no done", str(e)[:120])
            try: q.locator("[data-side=bloob]").first.click(timeout=2500); q.wait_for_timeout(1200); print(th, "bloob", json.dumps(q.evaluate(Q))); q.screenshot(path=f"way/real-{th}-3.png")
            except Exception as e: print("no bloob", str(e)[:120])
        c.close()
    b.close()
