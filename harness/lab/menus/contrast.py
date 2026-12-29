"""The new lines' words on what is painted behind them, light and dark."""
import json, sys; sys.path[:0] = ["/home/user/skribl-live-demo/harness/tools", "/home/user/skribl-live-demo/harness"]
import ownphone, waits
from playwright.sync_api import sync_playwright
S = "/tmp/claude-0/s/327586703794/scratchpad/"
def lum(c):
    v = [x / 255 for x in c]; v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]; return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
def ratio(a, b): x, y = sorted((lum(a), lum(b)), reverse=True); return round((x + .05) / (y + .05), 2)
INK = "(q) => [...document.querySelectorAll(q)].filter((e) => e.getClientRects().length).slice(0, 1).map((e) => { const r = e.getBoundingClientRect(), g = document.createElement('canvas').getContext('2d'); g.fillStyle = getComputedStyle(e).color; g.fillRect(0, 0, 1, 1); return { ink: [...g.getImageData(0, 0, 1, 1).data].slice(0, 3), at: [r.left - 3, r.top + r.height / 2] }; })[0]"
from PIL import Image; import io
with sync_playwright() as pw:
    b = pw.chromium.launch(); art = json.load(open(S + "mk/art.json")); out = {}
    for th in ("light", "dark"):
        c = b.new_context(color_scheme=th, **ownphone.SCREEN); ownphone.dress(c); c.add_init_script("localStorage.setItem('skribl_theme_v1', '%s'); localStorage.setItem('skribl.hello.v1','1'); localStorage.setItem('skribl_hints_off_v1','1')" % th); c.add_cookies(json.load(open(S + "owner_ck.json"))["phone"] + [{"name": "social_try_names", "value": "names", "url": "http://localhost:5003"}]); p = c.new_page(); ownphone.frame(p)
        def read(names):
            im = Image.open(io.BytesIO(p.screenshot())).convert("RGB"); k = im.width / 402
            for n, q in names.items():
                z = p.evaluate(INK, q); g = im.getpixel((round(z["at"][0] * k), round(z["at"][1] * k))); out[f"{th} {n}"] = [ratio(z["ink"], g), "#%02x%02x%02x on #%02x%02x%02x" % (*z["ink"], *g)]
        p.goto("http://localhost:5003/you"); p.wait_for_timeout(500); read({"a row's name": ".set-row b", "what it says": ".set-row [data-line]", "Delete my account": ".set-gone"})
        p.goto("http://localhost:5003/skribl-pad?lines=a"); p.wait_for_function(waits.EDITOR_UP); p.evaluate("(p) => { loadSkribl(p); }", art); p.wait_for_timeout(600); p.locator("#postBtn").click(); p.wait_for_timeout(1200); read({"a line's name": ".post-line b", "what it says ": ".post-line-says"}); c.close()
    print(json.dumps(out, indent=1)); b.close()
