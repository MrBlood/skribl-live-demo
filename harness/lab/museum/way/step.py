import functools, http.server, io, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory="page")); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for th in ("light", "dark"):
        c = b.new_context(viewport={"width": 402, "height": 860}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=th); q = c.new_page(); q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(700)
        for d in ("cord", "word", "hold"):
            q.evaluate("(d) => MOCK.show(MOCK.IDEAS.findIndex(x => x.id === d))", d); q.wait_for_function("() => MOCK.live.phone"); q.wait_for_timeout(500); im = Image.open(io.BytesIO(q.locator(".ph").screenshot())).convert("RGB"); k = im.width / 402
            for x in (8, 100, 200, 300, 394):
                col = [im.getpixel((round(x * k), y)) for y in range(round(40 * k), round((70 if d == "hold" else 96) * k))]; st = max(((max(abs(a - z) for a, z in zip(p, r)), round((i + 1) / k + 40, 1), p, r) for i, (p, r) in enumerate(zip(col, col[1:]))), key=lambda t: t[0]); print(th, d, x, "largest step", st)
        c.close()
    b.close()
