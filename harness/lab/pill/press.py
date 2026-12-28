"""The owner's page, pressed: pagepress.py PAGE OUT [light|dark]; ENG=webkit for the iPhone's engine; PRINT=1 sends the pictures back in the log."""
import base64, functools, http.server, io, json, os, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright
PAGE, OUT, TH = sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "light"; ENG = os.environ.get("ENG", "chromium"); os.makedirs(OUT, exist_ok=True)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=PAGE)); threading.Thread(target=srv.serve_forever, daemon=True).start()
bad, shots = 0, []
def say(ok, what):
    global bad
    bad += not ok; print(("  ok   " if ok else "  NOT  ") + f"{ENG} {TH} {what}", flush=True)
def sheet(name, high):
    ims = [Image.open(io.BytesIO(s)).convert("RGB") for s in shots]; shots.clear(); ims = [i.resize((round(i.width * high / i.height), high), Image.LANCZOS) for i in ims]; o = Image.new("RGB", (sum(i.width + 8 for i in ims) - 8, high), "#777"); x = 0
    for i in ims: o.paste(i, (x, 0)); x += i.width + 8
    o.save(f"{OUT}/{ENG}-{TH}-{name}.png")
    if os.environ.get("PRINT"):
        r = io.BytesIO(); o.save(r, "JPEG", quality=82); t = base64.b64encode(r.getvalue()).decode(); print(f"PICTURE {ENG}-{TH}-{name}"); [print("PIC|" + t[i:i + 900]) for i in range(0, len(t), 900)]; print("ENDPICTURE", flush=True)
AT = """() => { const w = document.querySelector('.sp-well').getBoundingClientRect(), c = document.querySelector('.sp-card').getBoundingClientRect(); return [Math.abs(+((c.left - w.left - .967) / c.width).toFixed(2)), +(+getComputedStyle(document.querySelector('#b')).opacity).toFixed(3), document.querySelector('.sp-side[aria-pressed=true]').textContent.trim()]; }"""
WORDS = "() => { const box = (e) => { const r = document.createRange(); r.selectNodeContents(e); const b = r.getBoundingClientRect(), p = document.querySelector('#sidePill').getBoundingClientRect(); return [+b.width.toFixed(1), +b.height.toFixed(1), +((b.top + b.height / 2) - (p.top + p.height / 2)).toFixed(1)]; }; return [...document.querySelectorAll('.sp-side > span > span, .sp-said > span > span')].map(box).concat([[+document.querySelector('h1').getBoundingClientRect().height.toFixed(1), 0, 0]]); }"
with sync_playwright() as pw:
    b = getattr(pw, ENG).launch()
    def fresh(w=402, **more):
        c = b.new_context(viewport={"width": w, "height": 860}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=TH, **more); q = c.new_page(); q.errs = []
        q.on("pageerror", lambda e: q.errs.append(str(e)[:300])); q.on("requestfailed", lambda r: q.errs.append("failed " + r.url[-60:])); q.on("response", lambda r: r.status > 399 and q.errs.append(f"{r.status} {r.url[-50:]}"))
        q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(900); return c, q
    c, q = fresh(); say(q.evaluate("() => document.documentElement.scrollWidth <= innerWidth"), "the page is its own width")
    see = lambda: (q.evaluate("() => { const r = document.querySelector('.ph').getBoundingClientRect(); scrollTo(0, r.top + scrollY - 70); }"), q.wait_for_timeout(250))
    for ed in ("pad", "flip"):
        q.locator(f"#ed [data-v={ed}]").tap(); q.wait_for_timeout(500); see(); shots.append(q.locator(".ph").screenshot()); n = q.evaluate("() => [...document.querySelectorAll('.ph img')].map(i => i.naturalWidth)"); say(n == [1206, 1206], f"{ed}: its two pictures are there {n}")
        bx = lambda k: q.locator(f'.sp-side[data-side="{k}"]').bounding_box(); mid = lambda r: (r["x"] + r["width"] / 2, r["y"] + r["height"] / 2)
        q.touchscreen.tap(*mid(bx("bloob"))); q.wait_for_timeout(120); a = q.evaluate(AT); shots.append(q.locator(".ph").screenshot()); q.wait_for_timeout(700); z = q.evaluate(AT); say(0 < a[0] < 1 and 0 < a[1] < 1 and z == [1, 1, "Bloob"], f"{ed}: Bloob touched: on its way {a}, there {z}"); shots.append(q.locator(".ph").screenshot())
        q.touchscreen.tap(*mid(bx("bloob"))); q.wait_for_timeout(130); a = q.evaluate(AT); q.wait_for_timeout(600); z = q.evaluate(AT); say(.8 < a[0] < 1 and z == [1, 1, "Bloob"], f"{ed}: touched again, it only shows which way it goes ({a[0]}, then {z[0]})")
        q.touchscreen.tap(*mid(bx("skribl"))); q.wait_for_timeout(800); z = q.evaluate(AT); say(z[:2] == [0, 0], f"{ed}: and back {z}")
        x, y = mid(bx("skribl")); push = lambda f, t, n=16: [(q.mouse.move(x + f + (t - f) * k / n, y), q.wait_for_timeout(12)) for k in range(1, n + 1)]
        q.mouse.move(x, y); q.mouse.down(); push(0, 28); q.wait_for_timeout(120); a = q.evaluate(AT); shots.append(q.locator(".ph").screenshot()); q.wait_for_timeout(60); q.mouse.up(); q.wait_for_timeout(700); z = q.evaluate(AT); say(.25 < a[0] < .45 and .1 < a[1] < .45 and z[:2] == [0, 0], f"{ed}: pushed a third of the way {a}, let go, as it was {z}")
        q.mouse.move(x, y); q.mouse.down(); push(0, 56); q.wait_for_timeout(120); a = q.evaluate(AT); q.mouse.up(); q.wait_for_timeout(700); z = q.evaluate(AT); say(a[0] > .6 and z == [1, 1, "Bloob"], f"{ed}: pushed past the middle {a}, it goes on {z}")
        q.mouse.move(x + 66, y); q.mouse.down(); push(66, 66 - 24, 3); q.mouse.up(); q.wait_for_timeout(700); z = q.evaluate(AT); say(z[:2] == [0, 0], f"{ed}: flicked back {z}")
    q.locator("#ed [data-v=pad]").tap(); q.locator(f"#th [data-v={'dark' if TH == 'light' else 'light'}]").tap(); q.wait_for_timeout(400); see(); shots.append(q.locator(".ph").screenshot()); q.locator(f"#th [data-v={TH}]").tap(); sheet("push", 620)
    q.evaluate("async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); } }"); q.wait_for_timeout(500)
    for ed in ("pad", "flip"):
        q.locator(f"#ed [data-v={ed}]").tap(); q.wait_for_timeout(700); gone = q.evaluate("() => [...document.querySelectorAll('img')].filter(i => i.offsetParent && i.complete && !i.naturalWidth).map(i => i.src.slice(-40))"); say(not gone, f"{ed}: no picture missing {gone}")
    say(not q.errs, f"nothing went wrong {q.errs}"); q.locator("#ed [data-v=pad]").tap(); q.evaluate("() => scrollTo(0, 0)"); q.wait_for_timeout(300); shots.append(q.screenshot())
    q.evaluate("() => document.querySelector('.bars').scrollIntoView()"); q.wait_for_timeout(400); shots.append(q.screenshot()); a = q.evaluate(WORDS); c.close()
    c, q = fresh(); q.evaluate("() => { document.documentElement.style.webkitTextSizeAdjust = document.body.style.webkitTextSizeAdjust = '124%'; }"); q.wait_for_timeout(400); z = q.evaluate(WORDS); grew = z[-1][0] > a[-1][0] * 1.08; off = [(m, n) for m, n in zip(a[:-1], z[:-1]) if max(abs(i - j) for i, j in zip(m, n)) > .7]
    say(not off, f"words set a quarter larger: the pictured phone's stay as they were {off or ''}{'' if grew else ' (THIS ENGINE MAKES NOTHING LARGER: not asked here)'}"); q.evaluate("() => { const r = document.querySelector('.ph').getBoundingClientRect(); scrollTo(0, r.top + scrollY - 70); }"); q.wait_for_timeout(250); shots.append(q.screenshot()); c.close(); sheet("page", 700)
    c, q = fresh(reduced_motion="reduce"); q.evaluate("() => { const r = document.querySelector('.ph').getBoundingClientRect(); scrollTo(0, r.top + scrollY - 70); }"); r = q.locator('.sp-side[data-side="bloob"]').bounding_box(); q.touchscreen.tap(r["x"] + 30, r["y"] + 16); q.wait_for_timeout(120); say(q.evaluate(AT) == [1, 1, "Bloob"], "with less motion wanted, there at once"); c.close()
    b.close()
print("everything as it should be" if not bad else f"{bad} NOT AS IT SHOULD BE"); sys.exit(1 if bad else 0)
