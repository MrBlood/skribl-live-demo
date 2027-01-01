"""A real post of Mira's with words on the back of a hill and a moon: to see where a name stands, and the words once they are up."""
import sys, math; sys.path.insert(0, "/tmp/claude-0/s/812149439735/scratchpad/bl"); from kit import *
from playwright.sync_api import sync_playwright
def hill(W=816, H=612):
    pts, groups, t = [], [], 0
    def line(P, size=7, col="#7c5cff"):
        nonlocal t; n = 0
        for i, (x, y) in enumerate(P): t += 14; pts.append({"x": round(x, 2), "y": round(y, 2), "color": col, "size": size, "t": t, **({"start": True} if not i else {})}); n += 1
        groups.append(n); t += 260
    line([(40 + 736 * i / 70, 470 - 150 * math.sin(i / 70 * 3.14) + 6 * math.sin(i / 9)) for i in range(71)], 8); line([(590 + 62 * math.cos(-1.2 + a / 46 * 6.5), 140 + 60 * math.sin(-1.2 + a / 46 * 6.5)) for a in range(47)], 7, "#1a1530")
    for k in range(7): x = 120 + 90 * k; y = 470 - 150 * math.sin((x - 40) / 736 * 3.14); line([(x + 2 * i, y - 5 * i) for i in range(5)], 5)
    line([(392 + 26 * math.cos(a / 20 * 6.3), 268 + 26 * math.sin(a / 20 * 6.3)) for a in range(21)], 6, "#1a1530"); line([(392, 294 + 3 * i) for i in range(12)], 6, "#1a1530")
    return {"version": 1, "strokes": pts, "strokeGroups": groups, "canvasSize": {"cssWidth": W, "cssHeight": H}, "background": {"color": "#f6f2ea"}, "duration": t}
with sync_playwright() as p:
    b = p.chromium.launch(); c0 = b.new_context(viewport={"width": 420, "height": 400}); q = c0.new_page()
    q.route("**/a-bloob", lambda r: r.fulfill(body=bloobpage.PAGE % {"s": bloobpage.S, "cls": ""}, content_type="text/html")); q.goto(B + "/a-bloob"); text = "The hill remembers\neveryone who sat on it\nand watched the moon."
    look = {"style": "skribl", "size": .062, "weight": 5, "speed": 4, "ink": None, "align": "center"}; q.evaluate(GO, {"W": 816, "H": 612, "w": 314, "text": text, "look": look, "paper": "#f6f2ea", "clear": False}); q.wait_for_function("() => B.now().rows.length > 0"); q.wait_for_timeout(300)
    doc = {"v": 1, "text": text, "look": q.evaluate("() => B.look()"), "as": q.evaluate("() => B.writing()"), "for": "all"}
    c = b.new_context(color_scheme="light", service_workers="block", **ownphone.SCREEN); ownphone.dress(c); c.add_cookies(PEOPLE["mira"]["cookies"]); pg = c.new_page(); ownphone.frame(pg); pg.goto(B + "/"); pg.wait_for_timeout(900)
    r = pg.evaluate("""async (body) => { const t = document.querySelector('meta[name=social-csrf]').content; const r = await fetch('/posts', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': t }, body: JSON.stringify(body) }); return [r.status, (await r.text()).slice(0, 300)]; }""", {"words": "", "payload": {**hill(), "bloob": doc}})
    print(r); pg.goto(B + "/"); pg.wait_for_timeout(2200)
    n = pg.evaluate("() => { const e = document.querySelector('[data-skribl-name]'); if (!e) return null; const r = e.getBoundingClientRect(), s = e.querySelector('svg').getBoundingClientRect(), a = e.parentElement.getBoundingClientRect(); return [[r.left, r.top, r.width, r.height], [s.left, s.top, s.width, s.height], [a.left, a.top, a.width, a.height]].map(q => q.map(v => Math.round(v * 10) / 10)); }"); print(n)
    a = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
    if n: pg.touchscreen.tap(n[1][0] + n[1][2] / 2, n[1][1] + n[1][3] / 2); pg.wait_for_timeout(9000)
    z = Image.open(io.BytesIO(pg.screenshot())).convert("RGB"); out = Image.new("RGB", (824, 812), (90, 90, 90)); out.paste(a.resize((402, 812)), (0, 0)); out.paste(z.resize((402, 812)), (412, 0)); out.save(OUT + "/look.png"); b.close()
