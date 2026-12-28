import functools, http.server, io, threading
from PIL import Image
from playwright.sync_api import sync_playwright
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory="page")); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch(); S = []
    for th in ("light", "dark"):
        c = b.new_context(viewport={"width": 402, "height": 860}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme=th); q = c.new_page(); q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(700)
        for d in ("hold", "tabs"):
            q.evaluate("(d) => MOCK.show(MOCK.IDEAS.findIndex(x => x.id === d))", d); q.wait_for_function("() => MOCK.live.phone"); q.evaluate("() => document.querySelector('#kinds [data-kind=flip]').click()"); q.wait_for_timeout(500); S.append(q.locator(".ph").screenshot())
            if d == "hold": q.evaluate("() => { const p = MOCK.live.phone; p.go(1); }"); q.wait_for_timeout(900); S.append(q.locator(".ph").screenshot()); q.evaluate("() => { MOCK.live.phone.type('h', true); }"); q.locator(".ph .ok").tap(); q.wait_for_timeout(1400); S.append(q.locator(".ph").screenshot())
        c.close()
    ims = [Image.open(io.BytesIO(s)).convert("RGB") for s in S]; w, h = ims[0].size; o = Image.new("RGB", (len(ims) * (w // 2 + 8) - 8, h // 2), "#777"); [o.paste(i.resize((w // 2, h // 2), Image.LANCZOS), (n * (w // 2 + 8), 0)) for n, i in enumerate(ims)]; o.save("../museum-shots/way-flips.png"); print(o.size); b.close()
