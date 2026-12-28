import json, sys
sys.path[:0] = ["/home/user/skribl-live-demo/harness/tools", "/home/user/skribl-live-demo/harness"]
import ownphone
from playwright.sync_api import sync_playwright
st = json.load(open("site/STATE.json")); base = json.load(open("site/site.json"))["base"]; print(base, list(st["people"]))
Q = "() => { const o = {}; for (const s of ['.header', '#editorBackBtn', '#composeCloseBtn', '.brand', '.brand svg', '.brand img', '#recIndicator', '#recTimer', '#playBtn', '#postBtn', '#tuneBtn', '#menuBtn', '#modeTab', '#recordBtn']) { const e = document.querySelector(s); if (!e) continue; const r = e.getBoundingClientRect(), c = getComputedStyle(e); if (r.width && c.display !== 'none' && +c.opacity > .05) o[s] = [r.left, r.top, r.width, r.height].map(v => +v.toFixed(1)); } o.body = document.body.className; o.html = document.documentElement.className; return o; }"
def draw(q):
    bx = q.evaluate("() => { const e = document.querySelector('canvas'), r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }"); x, y = bx[0] + 80, bx[1] + 160; q.mouse.move(x, y); q.mouse.down(); [(q.mouse.move(x + 6 * i, y + 30 * (i % 5)), q.wait_for_timeout(10)) for i in range(24)]; q.mouse.up(); q.wait_for_timeout(700)
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for th in ("light", "dark"):
        o = dict(ownphone.SCREEN); o["device_scale_factor"] = 2; c = b.new_context(color_scheme=th, **o); c.add_cookies(st["people"]["owner"]["cookies"]); ownphone.dress(c); q = c.new_page(); ownphone.frame(q); q.goto(base + "/"); q.wait_for_timeout(1200); q.evaluate("() => { const a = document.createElement('a'); a.href = '/skribl-pad'; a.id = 'gogo'; a.textContent = 'x'; a.style.cssText = 'position:fixed;left:10px;top:300px;z-index:99999;padding:20px;background:#fff'; document.body.append(a); }"); q.locator("#gogo").click(); q.wait_for_timeout(2600); print(th, q.url[-30:], "blank", json.dumps(q.evaluate(Q))); q.screenshot(path=f"way/blue-{th}-0.png")
        try: draw(q); print(th, "take", json.dumps(q.evaluate(Q))); q.screenshot(path=f"way/blue-{th}-1.png"); q.locator("#recordBtn").click(timeout=2500); q.wait_for_timeout(900); print(th, "done", json.dumps(q.evaluate(Q))); q.screenshot(path=f"way/blue-{th}-2.png"); q.locator("[data-side=bloob]").first.click(timeout=2500); q.wait_for_timeout(900); print(th, "bloob", json.dumps(q.evaluate(Q))); q.screenshot(path=f"way/blue-{th}-3.png")
        except Exception as e: print("stopped", str(e)[:200]); q.screenshot(path=f"way/blue-{th}-1.png")
        c.close()
    b.close()
