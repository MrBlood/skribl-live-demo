"""WHERE BLOOBY TURNS UP, pressed: press.py PAGE OUT light|dark; ENG=webkit for the iPhone's engine; PRINT=1 sends the pictures back in the log."""
import base64, functools, http.server, io, os, sys, threading
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
PAGE, OUT, TH = sys.argv[1], sys.argv[2], sys.argv[3]; ENG = os.environ.get("ENG", "chromium"); os.makedirs(OUT, exist_ok=True)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=PAGE)); threading.Thread(target=srv.serve_forever, daemon=True).start()
bad = 0
def say(ok, what):
    global bad
    bad += not ok; print(("  ok   " if ok else "  NOT  ") + f"{ENG} {TH} {what}", flush=True)
def send(ims, name, w=402):
    ims = [i.resize((w, round(i.height * w / i.width)), Image.LANCZOS) for i in ims]; s = Image.new("RGB", (len(ims) * (w + 6), max(i.height for i in ims)), "#777"); [s.paste(m, (k * (w + 6), 0)) for k, m in enumerate(ims)]; s.save(f"{OUT}/{ENG}-{TH}-{name}.png")
    if os.environ.get("PRINT"): r = io.BytesIO(); s.save(r, "JPEG", quality=84); t = base64.b64encode(r.getvalue()).decode(); print(f"PICTURE {ENG}-{TH}-{name}"); [print("PIC|" + t[i:i + 900]) for i in range(0, len(t), 900)]; print("ENDPICTURE", flush=True)
# (By the scene's own clock, a step at a time, so what is looked at is that moment however busy the machine is.)
GO = "async ([ms, again]) => { const s = MOCK.live; s.tick_ = s.tick_ || s.tick.bind(s); s.tick = () => {}; if (again) s.again(); for (let k = 0; k < ms; k += 10) { s.tick_(10); await 0; await new Promise((ok) => queueMicrotask(ok)); } }"
AT = {"posted": [500, 500, 260, 700], "empty": [900, 1100, 1800, 330], "caught": [300, 700, 700, 900], "blank": [850, 1100, 1200, 900], "drawback": [600, 500, 900, 1200], "release": [500, 1900, 2150, 330], "wrapped": [700, 1000, 500, 1500], "first": [1050, 250, 300, 500]}
with sync_playwright() as pw:
    b = getattr(pw, ENG).launch(); c = b.new_context(viewport={"width": 402, "height": 760}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme=TH); q = c.new_page(); errs = []
    q.on("pageerror", lambda e: errs.append(str(e)[:300])); q.on("console", lambda m: m.type == "error" and "favicon" not in m.text and errs.append(m.text[:200])); q.on("requestfailed", lambda r: errs.append("failed " + r.url[-60:])); q.on("response", lambda r: r.status > 399 and "favicon" not in r.url and errs.append(f"{r.status} {r.url[-50:]}"))
    q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_function("() => window.MOCK && MOCK.live"); q.wait_for_timeout(600)
    shot = lambda: Image.open(io.BytesIO(q.screenshot())).convert("RGB"); stage = lambda: Image.open(io.BytesIO(q.locator(".bench").screenshot())).convert("RGB")
    wide = lambda: q.evaluate("() => document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll('button, h1, p')].every((e) => !e.getClientRects().length || e.getBoundingClientRect().right <= innerWidth + .5)")
    say(wide() and q.locator("#start").inner_text() == "Start", "the first page is its own width, and says Start"); q.evaluate(GO, [3000, True]); send([shot()], "front")
    q.locator("#start").tap(); ids = q.evaluate("() => MOCK.IDEAS.map((x) => x.id)"); says = ["yes", "no", "yes", "yes", "no", "yes", "yes", "yes"]
    for i, n in enumerate(ids):
        q.wait_for_function("(i) => MOCK.at === i", arg=i, timeout=8000); q.wait_for_timeout(350); ims, more = [], True
        for t in AT[n]:
            q.evaluate(GO, [t, more]); more = False; q.wait_for_timeout(50); ims.append(stage())
        moved = [sum(ImageChops.difference(a, z).convert("L").histogram()[24:]) / (a.width * a.height) for a, z in zip(ims, ims[1:])]
        say(max(moved) > .004 and wide(), f"{n}: it moves (between its moments, {[round(m * 100, 1) for m in moved]}% of it), and nothing is wider than the page"); send(ims, f"{i + 1}-{n}")
        if n == "empty":      # a finger near him, and he goes
            r = q.locator(".stage").bounding_box(); q.touchscreen.tap(r["x"] + 201, r["y"] + 330); q.evaluate(GO, [500, False]); d = stage(); say(sum(ImageChops.difference(ims[-1], d).convert("L").histogram()[24:]) / (d.width * d.height) > .01, "...a finger near him, and he is gone")
        if n == "blank":      # a line, and he goes
            r = q.locator(".stage canvas").bounding_box(); x, y = r["x"] + 90, r["y"] + 330; q.mouse.move(x, y); q.mouse.down(); [q.mouse.move(x + k * 12, y - 50 + (k % 4) * 14) for k in range(1, 12)]; q.evaluate(GO, [400, False]); d = stage(); q.mouse.up()
            ink = q.evaluate("() => { const c = document.querySelector('.stage canvas'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 16) n += d[i] > 0; return n; }"); foot = d.crop((round(d.width * .6), round(d.height * .72), round(d.width * .9), round(d.height * .8))); him = sum(1 for v in (foot.get_flattened_data() if hasattr(foot, 'get_flattened_data') else foot.getdata()) if v[2] > 200 and v[0] < 160 and v[1] < 130) / (foot.width * foot.height)
            say(ink > 300 and him < .02, f"...drawn on with a finger, there is a line and he is gone ({ink}, {him:.3f})"); send([d], "4-drawn")
        q.locator(f".say [data-say={says[i]}]").tap(); q.wait_for_timeout(60); say(q.locator(f".say [data-say={says[i]}]").count() == 0 or q.locator(f".say [data-say={says[i]}]").get_attribute("aria-pressed") == "true", f"...{says[i]} is taken")
    q.wait_for_function("() => MOCK.at === 8", timeout=8000); q.wait_for_timeout(300); say("That’s all eight" in q.locator("#card").inner_text() and "6 yes, 2 no." in q.locator("#sum").inner_text() and wide(), "the list at the end: " + q.locator("#sum").inner_text()); say(q.evaluate("() => [...document.querySelectorAll('.row img')].every((i) => i.complete && i.naturalWidth > 100)"), "...with a picture of each"); send([shot()], "9-list")
    q.locator("#note").fill("More of him in the Studio"); q.wait_for_timeout(900); q.locator(".row [data-say=no]").nth(2).tap(); say("5 yes, 3 no." in q.locator("#sum").inner_text(), "...an answer changed there counts"); q.locator(".row .open").nth(2).tap(); q.wait_for_timeout(300); say(q.evaluate("() => MOCK.at") == 2 and q.locator(".say [data-say=no]").get_attribute("aria-pressed") == "true", "...and its picture goes to it, with its answer")
    q.locator("#back").tap(); q.wait_for_timeout(300); say(q.evaluate("() => MOCK.at") == 1, "back goes back"); q.reload(); q.wait_for_function("() => window.MOCK && MOCK.live"); q.wait_for_timeout(400); say(q.locator("#start").inner_text() == "See your answers", "left and come back to, the answers are there")
    # its words a quarter larger, as the owner's phone sets a page's
    if ENG == "chromium" or True:
        q.evaluate("() => { document.body.style.webkitTextSizeAdjust = '124%'; document.documentElement.style.webkitTextSizeAdjust = '124%'; }"); q.wait_for_timeout(200); pics = []
        for i in (-1, 1, 3, 5, 8): q.evaluate("(i) => MOCK.show(i)", i); q.wait_for_timeout(250); say(wide(), f"with larger words, {i + 1}: nothing is wider than the page"); i >= 0 and i < 8 and q.evaluate(GO, [2900, True]); pics.append(shot())
        send(pics, "large")
    still = b.new_context(viewport={"width": 402, "height": 760}, is_mobile=True, has_touch=True, device_scale_factor=1, color_scheme=TH, reduced_motion="reduce"); r = still.new_page(); r.on("pageerror", lambda e: errs.append("still " + str(e)[:200])); r.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); r.wait_for_function("() => window.MOCK && MOCK.live"); pics = []
    for i in range(8): r.evaluate("(i) => MOCK.show(i)", i); r.wait_for_timeout(260); a = r.locator(".bench").screenshot(); r.wait_for_timeout(300); z = r.locator(".bench").screenshot(); same = ImageChops.difference(Image.open(io.BytesIO(a)).convert("RGB"), Image.open(io.BytesIO(z)).convert("RGB")).getbbox() is None; pics.append(Image.open(io.BytesIO(z)).convert("RGB")); same or say(False, f"{ids[i]} moves where less motion is asked for")
    send(pics, "still", 300); say(True, "where less motion is asked for, all eight are looked at"); still.close()
    say(not errs, f"nothing went wrong {errs[:4]}"); b.close()
print("everything as it should be" if not bad else f"{bad} NOT AS IT SHOULD BE"); sys.exit(1 if bad else 0)
