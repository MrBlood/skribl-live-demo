import functools, http.server, io, threading
from PIL import Image
from playwright.sync_api import sync_playwright
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory="page")); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch(); q = b.new_page(viewport={"width": 402, "height": 812}, device_scale_factor=3); q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(700); q.evaluate("() => MOCK.show(2)"); q.wait_for_function("() => MOCK.live.leaf.side === 1", timeout=15000); q.wait_for_timeout(300)
    r = q.locator(".slot").bounding_box(); im = Image.open(io.BytesIO(q.screenshot())).convert("RGB"); w = 236; x, y = r["x"] + r["width"] - w + 6, r["y"] + 112; im.crop((round(x * 3), round(y * 3), round((x + w) * 3), round((y + w * .75) * 3))).resize((360, 270), Image.LANCZOS).save("page/img/kept-first.webp", quality=88, method=6); b.close()
