"""HIS LIGHT, AND HIS SHOES, pressed: press2.py PAGE OUT light|dark; ENG=webkit for the iPhone's engine; PRINT=1 sends the pictures back in the log. KEPT=1 (here only)
also makes the list's small pictures."""
import base64
import functools
import http.server
import io
import os
import sys
import threading

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

PAGE, OUT, TH = sys.argv[1], sys.argv[2], sys.argv[3]
ENG = os.environ.get("ENG", "chromium")
os.makedirs(OUT, exist_ok=True)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=PAGE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
bad = 0


def say(ok, what):
    global bad
    bad += not ok
    print(("  ok   " if ok else "  NOT  ") + f"{ENG} {TH} {what}", flush=True)


def send(ims, name, w=300):
    ims = [i.resize((w, round(i.height * w / i.width)), Image.LANCZOS) for i in ims]
    s = Image.new("RGB", (len(ims) * (w + 6), max(i.height for i in ims)), "#777")
    for k, m in enumerate(ims):
        s.paste(m, (k * (w + 6), 0))
    s.save(f"{OUT}/{ENG}-{TH}-{name}.png")
    if os.environ.get("PRINT"):
        r = io.BytesIO()
        s.save(r, "JPEG", quality=84)
        t = base64.b64encode(r.getvalue()).decode()
        print(f"PICTURE {ENG}-{TH}-{name}")
        for i in range(0, len(t), 900):
            print("PIC|" + t[i:i + 900])
        print("ENDPICTURE", flush=True)


# (By the scene's own clock, a step at a time, so what is looked at is that moment however busy the machine is.)
GO = """async ([ms, again]) => { const s = MOCK.live; s.tick_ = s.tick_ || s.tick.bind(s); s.tick = () => {}; if (again) s.again();
  for (let k = 0; k < ms; k += 10) { s.tick_(10); await 0; await new Promise((ok) => queueMicrotask(ok)); } }"""
AT = {"posted": [1150, 560, 700], "first": [1150, 650, 900], "home": [140, 1540, 3000], "light": [450, 900, 1300], "dark": [450, 900, 1300]}
rgb = lambda b_: Image.open(io.BytesIO(b_)).convert("RGB")  # noqa: E731
apart = lambda a, z: sum(ImageChops.difference(a, z).convert("L").histogram()[24:]) / (a.width * a.height)  # noqa: E731
with sync_playwright() as pw:
    b = getattr(pw, ENG).launch()
    c = b.new_context(viewport={"width": 402, "height": 760}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme=TH)
    q = c.new_page()
    errs = []
    q.on("pageerror", lambda e: errs.append(str(e)[:300]))
    q.on("requestfailed", lambda r: errs.append("failed " + r.url[-60:]))
    q.on("response", lambda r: r.status > 399 and "favicon" not in r.url and errs.append(f"{r.status} {r.url[-50:]}"))
    q.goto(f"http://127.0.0.1:{srv.server_port}/index.html")
    q.wait_for_function("() => window.MOCK && MOCK.live")
    q.wait_for_timeout(600)
    stage = lambda: rgb(q.locator(".bench").screenshot())  # noqa: E731
    wide = lambda: q.evaluate("""() => document.documentElement.scrollWidth <= innerWidth && [...document.querySelectorAll('button, h1, p')]
      .every((e) => !e.getClientRects().length || e.getBoundingClientRect().right <= innerWidth + .5)""")  # noqa: E731
    say(wide() and q.locator("#start").inner_text() == "Start", "the first page is its own width, and says Start")
    q.evaluate(GO, [300, True])
    send([rgb(q.screenshot())], "front")
    if os.environ.get("KEPT"):
        for i, (n, chip, ms, x, y, w) in enumerate((("light-lamp", "posted", 1720, 236, 0, 152), ("light-glow", "posted", 1720, 236, 0, 152), ("light-moon", "posted", 1150, 236, 0, 152),
                                                    ("home-2", "light", 140, 112, 226, 178), ("drawback-2", "light", 1700, 76, 118, 250))):
            q.evaluate("(i) => MOCK.show(i)", i)
            q.locator(f"[data-chip={chip}]").tap()
            q.wait_for_timeout(260)
            q.evaluate(GO, [ms, True])
            q.wait_for_timeout(60)
            r = q.locator(".stage").bounding_box()
            rgb(q.screenshot(clip={"x": r["x"] + x, "y": r["y"] + y, "width": w, "height": w}, full_page=True)).resize((216, 216), Image.LANCZOS).save(f"{PAGE}/kept/{n}.webp", "WEBP", quality=88, method=6)
        q.evaluate("() => MOCK.show(-1)")
        q.wait_for_timeout(300)
    q.locator("#start").tap()
    says = ["yes", "no", "no", "yes", "yes"]
    for i, n in enumerate(q.evaluate("() => MOCK.IDEAS.map((x) => x.id)")):
        q.wait_for_function("(i) => MOCK.at === i", arg=i, timeout=8000)
        q.wait_for_timeout(300)
        shown = []
        for chip in q.evaluate("() => [...document.querySelectorAll('[data-chip]')].map((e) => e.dataset.chip)"):
            q.locator(f"[data-chip={chip}]").tap()
            q.wait_for_timeout(250)
            ims, first = [], True
            for t in AT[chip]:
                q.evaluate(GO, [t, first])
                first = False
                q.wait_for_timeout(50)
                ims.append(stage())
            moved = max(apart(a, z) for a, z in zip(ims, ims[1:]))
            say(moved > .0004 and wide() and q.locator(f"[data-chip={chip}]").get_attribute("aria-pressed") == "true", f"{n}, {chip}: it moves ({moved * 100:.2f}% of it), and nothing is wider than the page")
            shown += ims[:2]
        send(shown, f"{i + 1}-{n}")
        q.locator(f".say [data-say={says[i]}]").tap()
        q.wait_for_timeout(60)
    q.wait_for_function("() => MOCK.at === 5", timeout=8000)
    q.wait_for_timeout(300)
    say("That’s all five" in q.locator("#card").inner_text() and "3 yes, 2 no." in q.locator("#sum").inner_text() and wide(), "the list at the end: " + q.locator("#sum").inner_text())
    say(q.evaluate("() => [...document.querySelectorAll('.row img')].every((i) => i.complete && i.naturalWidth > 100)"), "...with a picture of each")
    send([rgb(q.screenshot())], "9-list")
    q.reload()
    q.wait_for_function("() => window.MOCK && MOCK.live")
    q.wait_for_timeout(400)
    say(q.locator("#start").inner_text() == "See your answers", "left and come back to, the answers are there")
    q.evaluate("() => { document.body.style.webkitTextSizeAdjust = '124%'; document.documentElement.style.webkitTextSizeAdjust = '124%'; }")
    q.wait_for_timeout(200)
    pics = []
    for i in (-1, 0, 2, 3, 5):
        q.evaluate("(i) => MOCK.show(i)", i)
        q.wait_for_timeout(250)
        say(wide(), f"with larger words, {i + 1}: nothing is wider than the page")
        if 0 <= i < 5:
            q.evaluate(GO, [1500, True])
        pics.append(rgb(q.screenshot()))
    send(pics, "large", 402)
    say(not errs, f"nothing went wrong {errs[:4]}")
    b.close()
print("everything as it should be" if not bad else f"{bad} NOT AS IT SHOULD BE")
sys.exit(1 if bad else 0)
