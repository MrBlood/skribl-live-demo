import json, sys, io
TREE, FOLDER, OUT = sys.argv[1:4]
sys.path[:0] = [TREE + "/harness", TREE + "/harness/tools"]
import ownphone
from PIL import Image
from playwright.sync_api import sync_playwright
base = json.load(open(FOLDER + "/site.json"))["base"]; state = json.load(open(FOLDER + "/STATE.json")); N = json.load(open("/tmp/claude-0/s/863979594509/scratchpad/look/nice.json")); A = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for scheme in ("dark", "light"):
        for k in (3, 2, 1):
            kw = {**ownphone.SCREEN, "device_scale_factor": 3} if k == 3 else dict(viewport={"width": 1280, "height": 860}, device_scale_factor=k)
            ctx = b.new_context(color_scheme=scheme, **kw); ctx.add_cookies(state["people"]["owner"]["cookies"]); pg = ctx.new_page(); pg.goto(base + "/?feed=everyone"); pg.wait_for_timeout(1300); q = f'[data-post="{N["theo"]}"]'
            g = pg.evaluate("(q) => { const t = document.querySelector(q + ' [data-skribl-two]'); t.scrollIntoView({ block: 'center' }); const r = t.getBoundingClientRect(); return [r.left - 14, r.top - 6, r.right + 30, r.bottom + 10]; }", q); pg.wait_for_timeout(300)
            im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB").crop([int(v * k) for v in g]); A.append(im.resize((im.width * 9 // k // 1, im.height * 9 // k // 1), Image.NEAREST)); ctx.close()
    b.close()
w = max(a.width for a in A); s = Image.new("RGB", (w * 2 // 2 * 2 + 20, (max(a.height for a in A) + 14) * 3), "#f0f")
for i, a in enumerate(A): s.paste(a.resize((w, int(a.height * w / a.width)), Image.NEAREST), ((i // 3) * (w + 20), (i % 3) * (A[0].height + 14)))
s.thumbnail((1900, 1500), Image.LANCZOS); s.save(OUT); print(s.size)
