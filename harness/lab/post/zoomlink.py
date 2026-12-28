import json, sys, io, sqlite3
FOLDER, OUT = sys.argv[1:3]
from PIL import Image
from playwright.sync_api import sync_playwright
base = json.load(open(FOLDER + "/site.json"))["base"]; N = json.load(open("/tmp/claude-0/s/863979594509/scratchpad/look/nice.json")); sid = sqlite3.connect(FOLDER + "/site.db").execute("select skribl_id from social_posts where public_id=?", (N["theo"],)).fetchone()[0]; A = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for scheme in ("light", "dark"):
        for k in (1, 2, 3):
            for side in ("skribl", "bloob"):
                ctx = b.new_context(color_scheme=scheme, viewport={"width": 1280, "height": 800}, device_scale_factor=k); pg = ctx.new_page(); pg.goto(base + "/s/" + sid); pg.wait_for_function("() => { const t = document.querySelector('[data-skribl-two]'); return t && t._two && !t.getAnimations().length; }"); pg.wait_for_timeout(500)
                if side == "bloob": pg.click('[data-skribl-two] > [data-side="bloob"]'); pg.wait_for_function("() => document.querySelector('[data-skribl-two]')._two.side() === 'bloob'"); pg.wait_for_timeout(300)
                g = pg.evaluate("() => { const r = document.querySelector('[data-skribl-two]').getBoundingClientRect(); return [r.left - 14, r.top + 12, r.right + 20, r.bottom + 6]; }")
                im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB").crop([int(v * k) for v in g]); A.append(im.resize((im.width * 6 // k, im.height * 6 // k), Image.NEAREST)); ctx.close()
    b.close()
w, h = max(a.width for a in A), max(a.height for a in A); s = Image.new("RGB", (w * 2 + 14, (h + 10) * 6), "#f0f")
for i, a in enumerate(A): s.paste(a, ((i % 2) * (w + 14), (i // 2) * (h + 10)))
s.thumbnail((1900, 1700), Image.LANCZOS); s.save(OUT); print(s.size)
