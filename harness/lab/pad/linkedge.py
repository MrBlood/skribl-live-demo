"""The link page's paper and its two tabs, seen close to, in the engine named (ENG, webkit): the seam under the tabs and the paper's left edge, both sides up, light and dark, at one, two and three pixels a point; and the numbers behind them."""
import base64, io, json, os, sys
from PIL import Image
from playwright.sync_api import sync_playwright
BASE, SEAT = sys.argv[1:3]
S = json.loads(open(SEAT).read()[len("window.SEAT = "):-2])
def out(name, im, q=88):
    b = io.BytesIO(); im.convert("RGB").save(b, "PNG"); t = base64.b64encode(b.getvalue()).decode()
    print(f"PICTURE {name} {len(t)}")
    for i in range(0, len(t), 3000): print("PIC|" + t[i:i + 3000])
    print("ENDPICTURE", flush=True)
with sync_playwright() as p:
    b = getattr(p, os.environ.get("ENG", "webkit")).launch()
    for scheme in ("light", "dark"):
        rows = []
        for k, vp in ((1, (1280, 860)), (2, (1280, 860)), (3, (402, 812))):
            c = b.new_context(viewport={"width": vp[0], "height": vp[1]}, device_scale_factor=k, color_scheme=scheme); g = c.new_page()
            g.goto(BASE + "/s/" + S["links"]["theo"]); g.wait_for_function("() => { const t = document.querySelector('[data-skribl-two]'); return t && t._two && !t.hidden && !t.getAnimations().length; }"); g.wait_for_timeout(1200)
            for side in ("skribl", "bloob"):
                if side == "bloob": g.click('[data-skribl-two] > [data-side="bloob"]'); g.wait_for_timeout(1500)
                r = g.evaluate("""() => { const q = (e) => { if (!e) return null; const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map((v) => +v.toFixed(3)); }, w = document.querySelector('.canvas-wrap'), t = document.querySelector('[data-skribl-two]');
                  return { wrap: q(w), tabs: q(t), words: q(w.querySelector('.is-words')), on: q(t.querySelector('.on')), off: q(t.querySelector('.mode-side:not(.on)')), shadow: getComputedStyle(w).boxShadow, line: getComputedStyle(t.querySelector('.ms-line')).strokeWidth, edge: getComputedStyle(t).getPropertyValue('--edge') }; }""")
                print("EDGE", scheme, k, side, json.dumps(r))
                im = Image.open(io.BytesIO(g.screenshot())).convert("RGB")
                x, y = r["tabs"][0], r["wrap"][1]
                seam = im.crop((int((x - 6) * k), int((y - 8) * k), int((x + r["tabs"][2] + 6) * k), int((y + 8) * k)))
                e = im.crop((int((r["wrap"][0] - 6) * k), int((y + r["wrap"][3] / 2 - 4) * k), int((r["wrap"][0] + 10) * k), int((y + r["wrap"][3] / 2 + 4) * k)))
                rows.append((seam.resize((1074, 96 * 1), Image.NEAREST), e.resize((192, 96), Image.NEAREST)))
                print("COLS", scheme, k, side, "down by the tab off", [im.getpixel((int((r["off"][0] + r["off"][2] / 2 - 20) * k), int(y * k) + d)) for d in range(-3 * k, 3 * k + 1)], "across the left edge", [im.getpixel((int(r["wrap"][0] * k) + d, int((y + r["wrap"][3] / 2) * k))) for d in range(-2 * k, 3 * k + 1)])
            c.close()
        s = Image.new("RGB", (1074 + 8 + 192, 102 * len(rows)), "red")
        for i, (a, e) in enumerate(rows): s.paste(a, (0, 102 * i)); s.paste(e, (1082, 102 * i))
        out("edge-" + scheme, s)
    b.close()
