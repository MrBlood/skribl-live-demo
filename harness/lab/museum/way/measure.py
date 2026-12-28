import functools, http.server, io, threading
from PIL import Image
from playwright.sync_api import sync_playwright
def lum(c): f = lambda v: v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4; r, g, b = (f(v / 255) for v in c[:3]); return .2126 * r + .7152 * g + .0722 * b
def ratio(a, b): a, b = sorted((lum(a), lum(b)), reverse=True); return (a + .05) / (b + .05)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory="page")); threading.Thread(target=srv.serve_forever, daemon=True).start()
HIT = """(side) => { const e = [...document.querySelectorAll(`.ph [data-side="${side}"]`)].find(e => e.getBoundingClientRect().width && !e.closest('.keys')), s = e.querySelector('span,canvas,img') || e, r = s.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2, on = (x, y) => { const h = document.elementFromPoint(x, y); return !!h && (h === e || e.contains(h)); }; let u = 0, d = 0, l = 0, g = 0; while (on(cx, cy - u - 1)) u++; while (on(cx, cy + d + 1)) d++; while (on(cx - l - 1, cy)) l++; while (on(cx + g + 1, cy)) g++; const p = document.querySelector('.ph').getBoundingClientRect(); return { box: [l + g + 1, u + d + 1], word: [r.left - p.left, r.top - p.top, r.width, r.height], text: s.textContent }; }"""
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for th in ("light", "dark"):
        c = b.new_context(viewport={"width": 402, "height": 860}, is_mobile=True, has_touch=True, device_scale_factor=3, color_scheme=th); q = c.new_page(); q.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); q.wait_for_timeout(700)
        for d in ("pill", "sheet", "folder", "fold", "cord", "hold", "word", "tabs"):
            q.evaluate("(d) => MOCK.show(MOCK.IDEAS.findIndex(x => x.id === d))", d); q.wait_for_function("() => MOCK.live.phone"); q.wait_for_timeout(450); q.evaluate("() => { const r = document.querySelector('.ph').getBoundingClientRect(); scrollTo(0, r.top + scrollY - 10); }"); q.wait_for_timeout(80); out = []
            for side in (1, 0):
                try: h = q.evaluate(HIT, side)
                except Exception: continue
                im = Image.open(io.BytesIO(q.locator(".ph").screenshot())).convert("RGB"); k = im.width / 402; x, y, w, ht = h["word"]; z = im.crop((round(x * k), round(y * k), round((x + w) * k), round((y + ht) * k))); px = list(z.getdata()); cnt = {}
                for v in px: cnt[v] = cnt.get(v, 0) + 1
                ground = max(cnt, key=cnt.get); far = sorted(((ratio(v, ground), n) for v, n in cnt.items()), reverse=True); acc = 0
                for r, n in far:
                    acc += n
                    if acc > len(px) * .012: break
                out.append(f"{'to' if side else 'on'} '{h['text'] or 'drawn'}' {r:.1f}:1, a finger has {h['box'][0]} by {h['box'][1]}")
            print(th, d, "|", " | ".join(out))
        c.close()
    b.close()
