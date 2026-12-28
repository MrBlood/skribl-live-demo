import functools, http.server, io, threading
from PIL import Image
from playwright.sync_api import sync_playwright
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory="page")); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch(); o = Image.new("RGB", (1500, 520), "#777")
    for k, th in enumerate(("light", "dark")):
        c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=3, color_scheme=th); q = c.new_page(); q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(800)
        for j, look in enumerate(("one", "tabs")):
            im = Image.open(io.BytesIO(q.locator(f'.in[data-look="{look}"]').screenshot())).convert("RGB"); im = im.crop((300, 180, 900, 330)); o.paste(im.resize((745, round(745 * im.height / im.width)), Image.NEAREST), (k * 755, j * 260))
            if look == "one": px = im.load(); x = (201 - 38) * 3 - 300 + 6; print(th, "down through the tab into the paper:", sorted({px[x, y] for y in range(96, 140)})[:6])
        c.close()
    o.save("../museum-shots/top-zoom.png"); b.close()
