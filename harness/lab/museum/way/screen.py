import functools, http.server, io, threading
from PIL import Image
from playwright.sync_api import sync_playwright
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory="way/page")); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch(); F = []
    for th, pc, of in (("light", 100, "glass"), ("dark", 124, "glass"), ("light", 124, "paper"), ("dark", 100, "paper")):
        c = b.new_context(viewport={"width": 402, "height": 780}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=th); q = c.new_page(); q.on("pageerror", lambda e: print("ERROR", str(e)[:300])); q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(600); q.evaluate("(p) => { document.body.style.webkitTextSizeAdjust = p + '%'; }", pc); q.evaluate("() => MOCK.show(0)"); q.wait_for_function("() => MOCK.live.phone"); q.evaluate("(o) => document.querySelector(`#made [data-of=${o}]`).click()", of); q.wait_for_timeout(500)
        if of == "paper": q.evaluate("() => { document.querySelector('.alone [data-side=\"1\"]').click(); }"); q.wait_for_timeout(700)
        F.append(Image.open(io.BytesIO(q.screenshot())).convert("RGB")); c.close()
    w, h = F[0].size; o = Image.new("RGB", (4 * (w * 2 // 3 + 8) - 8, h * 2 // 3), "#777"); [o.paste(i.resize((w * 2 // 3, h * 2 // 3), Image.LANCZOS), (n * (w * 2 // 3 + 8), 0)) for n, i in enumerate(F)]; o.save("museum-shots/screen.png"); print(o.size); b.close()
