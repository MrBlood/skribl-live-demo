import functools, http.server, io, sys, threading
from PIL import Image
from playwright.sync_api import sync_playwright
TH = sys.argv[1] if len(sys.argv) > 1 else "light"
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory="page")); threading.Thread(target=srv.serve_forever, daemon=True).start()
def sheet(S, name, high, per):
    ims = [Image.open(io.BytesIO(s)).convert("RGB") for s in S]; ims = [i.resize((round(i.width * high / i.height), high), Image.LANCZOS) for i in ims]; w = max(i.width for i in ims); o = Image.new("RGB", (per * (w + 8) - 8, -(-len(ims) // per) * (high + 8) - 8), "#777")
    for n, i in enumerate(ims): o.paste(i, ((n % per) * (w + 8), (n // per) * (high + 8)))
    o.save(f"../museum-shots/top-{name}-{TH}.png"); print(name, o.size)
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=TH); q = c.new_page(); q.on("pageerror", lambda e: print("ERROR", str(e)[:300])); q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(900); print("sideways", q.evaluate("() => document.documentElement.scrollWidth - innerWidth"))
    cuts = lambda: [q.locator(f'.in[data-look="{k}"]').screenshot() for k in ("two", "one", "pill", "tabs")]
    A = cuts(); q.evaluate("() => MOCK.cuts.forEach(t => t.go(1))"); q.wait_for_timeout(600); A += cuts(); q.evaluate("() => { MOCK.cuts.forEach(t => t.go(0)); const e = document.querySelector('#size'); e.value = 13; e.dispatchEvent(new Event('input')); }"); q.wait_for_timeout(600); A += cuts(); sheet(A, "cuts", 500, 4)
    q.evaluate("() => { const e = document.querySelector('#size'); e.value = 14; e.dispatchEvent(new Event('input')); }")
    S = [q.screenshot()]
    for y in (700, 1300, 2000, 2700, 3300): q.evaluate("(y) => scrollTo(0, y)", y); q.wait_for_timeout(350); S.append(q.screenshot())
    sheet(S, "page", 812, 6)
    P = []
    for k in ("two", "one", "pill"):
        q.evaluate("(k) => document.querySelector(`#which [data-look='${k}']`).click()", k); q.evaluate("() => { const r = document.querySelector('#phone').getBoundingClientRect(); scrollTo(0, r.top + scrollY - 70); }"); q.wait_for_timeout(300); q.locator('#phone [data-side="1"]').first.tap(); q.wait_for_timeout(160); P.append(q.locator("#phone").screenshot()); q.wait_for_timeout(500); [q.locator(f'#phone .key[data-k="{x}"]').tap() for x in "hi"]; q.locator("#phone .ok").tap(); q.wait_for_timeout(1900); P.append(q.locator("#phone").screenshot()); q.evaluate("() => { MOCK.phone.text = ''; MOCK.phone.build(); }")
    q.evaluate("() => document.querySelector('#which [data-look=one]').click()"); q.wait_for_timeout(200); P.append(q.locator("#desk").screenshot()); sheet(P[:6], "phone", 700, 6); Image.open(io.BytesIO(P[6])).save(f"../museum-shots/top-desk-{TH}.png"); b.close()
