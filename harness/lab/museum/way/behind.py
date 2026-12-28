import functools, http.server, io, threading
from PIL import Image
from playwright.sync_api import sync_playwright
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory="way/page")); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for th in ("light", "dark"):
        c = b.new_context(viewport={"width": 420, "height": 860}, device_scale_factor=2, color_scheme=th); q = c.new_page(); q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(700); q.evaluate("() => MOCK.show(MOCK.IDEAS.findIndex(x => x.id === 'hold'))"); q.wait_for_function("() => MOCK.live.phone"); q.add_style_tag(content=".ph .head,.ph .stage{display:none!important}.fit{--fit:1!important}"); q.wait_for_timeout(500); im = Image.open(io.BytesIO(q.locator(".ph").screenshot())).convert("RGB"); print(th, im.size); im.crop((0, 0, 804, 190)).save(f"way/behind-{th}.png"); c.close()
    b.close()
