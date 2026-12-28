import json, sys
sys.path[:0] = ["/home/user/skribl-live-demo/harness/tools", "/home/user/skribl-live-demo/harness"]
import ownphone
from PIL import Image
from playwright.sync_api import sync_playwright
st = json.load(open("site/STATE.json")); base = json.load(open("site/site.json"))["base"]
Q = "() => { const o = {}; for (const s of ['#editorBackBtn', '#composeCloseBtn', '.brand', '#recIndicator', '#playBtn', '#postBtn', '#tuneBtn', '#menuBtn', '#modeTab', '#recordBtn']) { const e = document.querySelector(s); if (!e) continue; const r = e.getBoundingClientRect(), c = getComputedStyle(e); if (r.width && c.display !== 'none' && +c.opacity > .05) o[s] = [r.left, r.top, r.width, r.height].map(v => Math.round(v)).join(' ') + (e.textContent.trim() ? ' \"' + e.textContent.trim().slice(0, 14) + '\"' : ''); } o.url = location.pathname + location.search.slice(0, 60); return o; }"
with sync_playwright() as pw:
    b = pw.chromium.launch(); S = []
    for th in ("light",):
        c = b.new_context(color_scheme=th, **ownphone.SCREEN); c.add_cookies(st["people"]["owner"]["cookies"]); ownphone.dress(c); q = c.new_page(); ownphone.frame(q)
        for path in sys.argv[1:]:
            q.goto(base + path); q.wait_for_timeout(2500); fr = next((f for f in q.frames if f.evaluate("() => !!document.querySelector('#menuBtn')")), q.main_frame); print(path, "blank", json.dumps(fr.evaluate(Q)))
            try:
                bx = fr.evaluate("() => { const e = document.querySelector('canvas'), r = e.getBoundingClientRect(); return [r.left, r.top]; }"); x, y = bx[0] + 80, bx[1] + 160; q.mouse.move(x, y); q.mouse.down(); [(q.mouse.move(x + 6 * i, y + 30 * (i % 5)), q.wait_for_timeout(9)) for i in range(20)]; q.mouse.up(); q.wait_for_timeout(500); fr.locator("#recordBtn").click(timeout=2500); q.wait_for_timeout(900); print(path, "drawn", json.dumps(fr.evaluate(Q)))
            except Exception as e: print("  stopped", str(e)[:120])
            q.screenshot(path="way/mk.png"); S.append(Image.open("way/mk.png").convert("RGB").crop((0, 0, 804, 230)))
        c.close()
    o = Image.new("RGB", (804, 238 * len(S)), "#777"); [o.paste(i, (0, 238 * n)) for n, i in enumerate(S)]; o.save("museum-shots/makebar.png"); b.close()
