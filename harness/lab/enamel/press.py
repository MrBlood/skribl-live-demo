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
    for i in range(11):
        e = q.locator(".side-pill").nth(i); e.scroll_into_view_if_needed(); q.evaluate("(e) => { const r = e.getBoundingClientRect(); scrollTo(0, r.top + scrollY - 330); }", e.element_handle()); q.wait_for_timeout(150); h = e.element_handle()
        mid = lambda k: (lambda r: (r["x"] + r["width"] / 2, r["y"] + r["height"] / 2))(e.locator(".sp-side").nth(k).bounding_box())
        AWAIT = "([e, x, w]) => { const f = (" + AT + ")(e); return Math.abs(f[0] - x) < .02 && f[1] === w && e.querySelector('.sp-card').getAnimations().length === 0; }"
        def there(x, w):
            try: q.wait_for_function(AWAIT, arg=[h, x, w], timeout=9000); return True
            except Exception: return q.evaluate(AT, h)
        q.evaluate("(e) => { const at = (" + AT + "); window.seen = []; const go = () => { seen.push(at(e)[0]); if (seen.length < 400) requestAnimationFrame(go); }; requestAnimationFrame(go); }", h)
        q.touchscreen.tap(*mid(1)); a = there(1, "Bloob"); between = q.evaluate("() => seen.filter((v) => v > .02 && v < .98).length"); q.touchscreen.tap(*mid(0)); z = there(0, "Pad")
        x0, y0 = mid(0); q.mouse.move(x0, y0); q.mouse.down(); [(q.mouse.move(x0 + 26 * k / 12, y0), q.wait_for_timeout(12)) for k in range(1, 13)]
        try: q.wait_for_function("(e) => { const v = (" + AT + ")(e)[0]; return v > .15 && v < .5; }", arg=h, timeout=6000); half = True
        except Exception: half = q.evaluate(AT, h)
        if i in (0, 1, 10): send(q.screenshot(clip={"x": 0, "y": 270, "width": 402, "height": 150}), f"half-{i}")
        q.mouse.up(); back = there(0, "Pad"); q.mouse.move(x0, y0); q.mouse.down(); [(q.mouse.move(x0 + 58 * k / 12, y0), q.wait_for_timeout(12)) for k in range(1, 13)]; q.mouse.up(); on = there(1, "Bloob")
        slid = globals().get("slid", 0) + (between > 0); globals()["slid"] = slid
        say(a is True and z is True and half is True and back is True and on is True, f"slider {i + 1}: pressed, it slides over ({between} frames between) {a}, and back {z}; pushed a third {half}, let go it comes back {back}; pushed past the middle it goes on {on}")
        if i < 10 and i % 2: send(q.screenshot(clip={"x": 0, "y": 270, "width": 402, "height": 120}), f"row-{i // 2}")
    for f in ("flat", "lilac", "midnight", "now", "violet"):
        for t in ("light", "dark"):
            q.locator(f"#fin [data-v={f}]").tap(); q.locator(f"#th [data-v={t}]").tap(); q.wait_for_timeout(350); say(q.evaluate("([f, t]) => { const p = document.querySelector('#ph'); return p.classList.contains(f === 'now' ? 'old' : f) && p.classList.contains('dark') === (t === 'dark') && [...document.querySelectorAll('#ph img, .wide img')].every(i => i.complete && i.naturalWidth > 600); }", [f, t]), f"{f}, {t}: on the phone and the computer")
            if f == "violet": q.evaluate("() => { const r = document.querySelector('.fit').getBoundingClientRect(); scrollTo(0, r.top + scrollY - 112); }"); q.wait_for_timeout(200); send(q.screenshot(), f"phone-{t}")
    say(globals()["slid"] >= 8, f"it is seen on its way over: {globals()['slid']} of the eleven")
    # IS IT IN THE MIDDLE OF ITS SLOT: the two in flat colors, the dots of slot before the slider counted from each side
    FLAT = "body { background: #000 !important; } .half { background: #000 !important; } .sp-groove, .sp-groove::before { background: #00ff00 !important; box-shadow: none !important; } .sp-face, .sp-face::before, .sp-face::after { background: #ff0000 !important; box-shadow: none !important; } .sp-side, .sp-said { visibility: hidden !important; }"
    def gap(line):
        g = 0
        for v in line:
            if v[0] > 235 and v[1] < 20: break
            g += v[1] / 255
        return round(g, 2)
    for dots in (1, 2, 3):
        d = b.new_context(viewport={"width": 402, "height": 760}, device_scale_factor=dots, color_scheme=TH); w = d.new_page(); w.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); w.wait_for_timeout(500); w.add_style_tag(content=FLAT); w.wait_for_timeout(200)
        for name, i in (("violet", 0), ("violet, dark", 1), ("the one that rode high", 2)):
            e = w.locator(".half .side-pill").nth(i); r = e.bounding_box(); shot = lambda: Image.open(io.BytesIO(w.screenshot(clip={"x": r["x"] - 3, "y": r["y"] - 3, "width": r["width"] + 6, "height": r["height"] + 6}))).convert("RGB")
            im = shot(); up, dn, lf = gap([im.getpixel((round(38 * dots), y)) for y in range(im.height)]), gap([im.getpixel((round(38 * dots), y)) for y in range(im.height)][::-1]), gap([im.getpixel((x, im.height // 2)) for x in range(im.width)])
            e.evaluate("(e) => { e.querySelector('.sp-card').style.transform = 'translateX(100%)'; }"); w.wait_for_timeout(120); im = shot(); rt = gap([im.getpixel((x, im.height // 2)) for x in range(im.width)][::-1])
            even = abs(up - dn) <= .34 and abs(lf - rt) <= .34; print(f"  {'ok  ' if even or i == 2 else 'NOT '} {ENG} {TH} {dots} dots a pixel, {name}: above {up}, below {dn}; left {lf}, right {rt}", flush=True); bad += (not even and i < 2)
        d.close()
    say(not errs, f"nothing went wrong {errs}"); b.close()
print("everything as it should be" if not bad else f"{bad} NOT AS IT SHOULD BE"); sys.exit(1 if bad else 0)
