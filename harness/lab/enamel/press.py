"""The enamel page, pressed: press.py PAGE OUT light|dark; ENG=webkit for the iPhone's engine; PRINT=1 sends the pictures back in the log."""
import base64, functools, http.server, io, os, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright
PAGE, OUT, TH = sys.argv[1], sys.argv[2], sys.argv[3]; ENG = os.environ.get("ENG", "chromium"); os.makedirs(OUT, exist_ok=True)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=PAGE)); threading.Thread(target=srv.serve_forever, daemon=True).start()
bad = 0
def say(ok, what):
    global bad
    bad += not ok; print(("  ok   " if ok else "  NOT  ") + f"{ENG} {TH} {what}", flush=True)
def send(png, name, w=804):
    im = Image.open(io.BytesIO(png)).convert("RGB"); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS); im.save(f"{OUT}/{ENG}-{TH}-{name}.png")
    if os.environ.get("PRINT"): r = io.BytesIO(); im.save(r, "JPEG", quality=88); t = base64.b64encode(r.getvalue()).decode(); print(f"PICTURE {ENG}-{TH}-{name}"); [print("PIC|" + t[i:i + 900]) for i in range(0, len(t), 900)]; print("ENDPICTURE", flush=True)
AT = "(e) => { const w = e.querySelector('.sp-well').getBoundingClientRect(), c = e.querySelector('.sp-card').getBoundingClientRect(), k = w.width / (e.querySelector('.sp-well').offsetWidth || 1); return [Math.abs(+((c.left - w.left - .967 * k) / c.width).toFixed(2)), e.querySelector('[aria-pressed=true]').textContent.trim()]; }"
with sync_playwright() as pw:
    b = getattr(pw, ENG).launch(); c = b.new_context(viewport={"width": 402, "height": 760}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=TH); q = c.new_page(); errs = []
    q.on("pageerror", lambda e: errs.append(str(e)[:300])); q.on("requestfailed", lambda r: errs.append("failed " + r.url[-60:])); q.on("response", lambda r: r.status > 399 and errs.append(f"{r.status} {r.url[-50:]}"))
    q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(1200); say(q.evaluate("() => document.documentElement.scrollWidth <= innerWidth"), "the page is its own width"); send(q.screenshot(), "top")
    for i in range(9):
        e = q.locator(".side-pill").nth(i); e.scroll_into_view_if_needed(); q.evaluate("(e) => { const r = e.getBoundingClientRect(); scrollTo(0, r.top + scrollY - 330); }", e.element_handle()); q.wait_for_timeout(150); h = e.element_handle()
        mid = lambda k: (lambda r: (r["x"] + r["width"] / 2, r["y"] + r["height"] / 2))(e.locator(".sp-side").nth(k).bounding_box())
        q.touchscreen.tap(*mid(1)); q.wait_for_timeout(110); a = q.evaluate(AT, h); q.wait_for_timeout(650); z = q.evaluate(AT, h); q.touchscreen.tap(*mid(0)); q.wait_for_timeout(700); y = q.evaluate(AT, h)
        x0, y0 = mid(0); q.mouse.move(x0, y0); q.mouse.down(); [(q.mouse.move(x0 + 26 * k / 12, y0), q.wait_for_timeout(12)) for k in range(1, 13)]; q.wait_for_timeout(90); half = q.evaluate(AT, h)
        if i in (0, 1, 8): send(q.screenshot(clip={"x": 0, "y": 270, "width": 402, "height": 150}), f"half-{i}")
        q.mouse.up(); q.wait_for_timeout(650); back = q.evaluate(AT, h)
        q.mouse.move(x0, y0); q.mouse.down(); [(q.mouse.move(x0 + 58 * k / 12, y0), q.wait_for_timeout(12)) for k in range(1, 13)]; q.mouse.up(); q.wait_for_timeout(700); on = q.evaluate(AT, h)
        say(0 < a[0] < 1 and z == [1, "Bloob"] and y == [0, "Pad"] and .15 < half[0] < .5 and back == [0, "Pad"] and on == [1, "Bloob"], f"slider {i + 1}: pressed {a[0]} then {z}, back {y}; pushed a third {half[0]}, let go {back}; pushed past the middle {on}")
        if i < 8 and i % 2: send(q.screenshot(clip={"x": 0, "y": 270, "width": 402, "height": 120}), f"row-{i // 2}")
    for f in ("lilac", "midnight", "now", "violet"):
        for t in ("light", "dark"):
            q.locator(f"#fin [data-v={f}]").tap(); q.locator(f"#th [data-v={t}]").tap(); q.wait_for_timeout(350); say(q.evaluate("([f, t]) => { const p = document.querySelector('#ph'); return p.classList.contains(f) && p.classList.contains('dark') === (t === 'dark') && [...document.querySelectorAll('#ph img, .wide img')].every(i => i.complete && i.naturalWidth > 600); }", [f, t]), f"{f}, {t}: on the phone and the computer")
            if f == "violet": q.evaluate("() => { const r = document.querySelector('.fit').getBoundingClientRect(); scrollTo(0, r.top + scrollY - 112); }"); q.wait_for_timeout(200); send(q.screenshot(), f"phone-{t}")
    say(not errs, f"nothing went wrong {errs}"); b.close()
print("everything as it should be" if not bad else f"{bad} NOT AS IT SHOULD BE"); sys.exit(1 if bad else 0)
