import functools, http.server, io, threading
from PIL import Image
from playwright.sync_api import sync_playwright
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory="page")); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch(); q = b.new_page(viewport={"width": 402, "height": 900}, device_scale_factor=3); q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(800)
    for d, x, y in (("pill", 28, 14), ("sheet", 81, 50), ("folder", 10, 50), ("fold", 152, 44), ("cord", 152, 44), ("hold", 0, 620), ("word", 81, 50), ("tabs", 81, 50)):
        q.evaluate("(d) => MOCK.show(MOCK.IDEAS.findIndex(x => x.id === d))", d); q.wait_for_function("() => MOCK.live.phone"); q.wait_for_timeout(600); im = Image.open(io.BytesIO(q.locator(".ph").screenshot())).convert("RGB"); k = im.width / 402; im.crop((round(x * k), round(y * k), round((x + 240) * k), round((y + 180) * k))).resize((360, 270), Image.LANCZOS).save(f"page/img/kept-{d}.webp", quality=90, method=6)
    b.close()
