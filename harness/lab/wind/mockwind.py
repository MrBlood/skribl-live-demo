"""The wind as the owner said yes to it (their page "Yes or no"), a moment at a time, on its drawings."""
import functools, http.server, io, sys, threading
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright
PAGE = '/tmp/claude-0/s/651654901693/scratchpad/lab/harness/lab/museum/yes/page'
OUT = '/tmp/claude-0/s/651654901693/scratchpad/wind'
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=PAGE))
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch()
    q = b.new_page(viewport={"width": 402, "height": 760}, device_scale_factor=2)
    q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(1200)
    ids = q.evaluate("() => MOCK.IDEAS.map(x => x.id)")
    q.evaluate("(i) => MOCK.show(i, 1)", ids.index("wind")); q.wait_for_timeout(700)
    which = q.locator(".which button")
    print('which', which.count(), q.evaluate("() => Object.keys(DOCS)"))
    for w in range(which.count()):
        which.nth(w).click(); q.wait_for_timeout(600)
        L = "MOCK.live"
        q.evaluate("() => { const L = MOCK.live; L.quiet && L.quiet(); L.hinted = true; L.at = L.end; L.on = false; L.draw(); }")
        q.wait_for_timeout(200)
        for back in (0, 1):
            q.evaluate("(k) => { const L = MOCK.live; L.side = k; L.s = k; L.rest(); L.leave(); }", back)
            ims = []
            for n in range(20):
                s = n / 19 if not back else 1 - n / 19
                x = n / 19
                e = q.evaluate("(x) => ARRIVE.wind.ease(x)", s)
                q.evaluate("(s) => { const L = MOCK.live; L.put(Math.max(.0005, Math.min(.9995, s))); }", e)
                r = q.evaluate("() => { const r = MOCK.live.stage.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
                ims.append(Image.open(io.BytesIO(q.screenshot(clip={"x": r[0], "y": r[1], "width": r[2], "height": r[3]}))).convert("RGB"))
            q.evaluate("(k) => { const L = MOCK.live; L.put(k); }", 1 - back)
            W, H = 440, round(440 * ims[0].height / ims[0].width)
            sheet = Image.new("RGB", (4 * (W + 8), 5 * (H + 8)), "#777")
            for n, im in enumerate(ims):
                sheet.paste(im.resize((W, H), Image.LANCZOS), ((n % 4) * (W + 8), (n // 4) * (H + 8)))
            sheet.save(f"{OUT}/mock-{w}-{'back' if back else 'there'}.png")
    b.close()
