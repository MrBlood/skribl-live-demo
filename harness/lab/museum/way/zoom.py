import functools, http.server, io, json, os, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright
TH = sys.argv[1] if len(sys.argv) > 1 else "light"; KIND = os.environ.get("KIND", "tall")
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory="page")); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(viewport={"width": 402, "height": 830}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=TH); q = c.new_page(); q.on("pageerror", lambda e: print("ERROR", str(e)[:400])); q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(800); S = []
    for d in ("pill", "sheet", "folder", "fold", "cord", "hold", "word", "tabs"):
        q.evaluate("(d) => { MOCK.show(MOCK.IDEAS.findIndex(x => x.id === d), 1); }", d); q.wait_for_function("() => MOCK.live.phone", timeout=5000)
        if KIND != "tall": q.locator(f'#kinds [data-kind="{KIND}"]').tap()
        q.wait_for_timeout(500)
        if d == "sheet" and KIND == "tall": print(json.dumps(q.evaluate("() => { const b = document.querySelector('.behind'), s = b.firstChild, r = s.getBoundingClientRect(), p = document.querySelector('.ph').getBoundingClientRect(), k = getComputedStyle(s); return [s.textContent, r.left - p.left, r.top - p.top, r.width, r.height, k.fontSize, k.color, k.lineHeight, (document.elementFromPoint(r.left + r.width / 2, r.top + 10) || {}).className]; }")))
        top = {"tall": 0, "wide": 170, "flip": 80}[KIND]
        for side in (0, 1):
            if side: q.evaluate("() => { const p = MOCK.live.phone; p.text = 'Hi'; Object.assign(p.leaf.d, p.lay(), { text: 'Hi' }); [...document.querySelectorAll('.ph [data-side=\"1\"]')].find(e => e.getBoundingClientRect().width && !e.closest('.keys')).click(); }"); q.wait_for_timeout(1500)
            im = Image.open(io.BytesIO(q.locator(".ph").screenshot())).convert("RGB"); k = im.width / 402; box = (0, 640, 402, 812) if d == "hold" else (0, top + 20, 402, top + 192); S.append(im.crop(tuple(round(v * k) for v in box)))
    w, h = S[0].size; o = Image.new("RGB", (2 * w + 10, 8 * (h + 8)), "#777")
    for n, i in enumerate(S): o.paste(i, ((n % 2) * (w + 10), (n // 2) * (h + 8)))
    o = o.resize((o.width * 2 // 3, o.height * 2 // 3), Image.LANCZOS); o.save(f"../museum-shots/way-zoom-{KIND}-{TH}.png"); print(o.size); b.close()
