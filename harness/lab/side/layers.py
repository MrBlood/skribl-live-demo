"""The real Pad and Flip on a desk, taken apart: the page with its bar, the paper and its tools, and each drawer, at 2x, for the side-tabs mock."""
import json, sys
from playwright.sync_api import sync_playwright
from PIL import Image
import io
S = "/tmp/claude-0/s/154058375957/scratchpad/side/"; ROOT = "/home/user/skribl-live-demo/"; W, H = 1440, 789
theme, ed = sys.argv[1], sys.argv[2]
E = {"pad": dict(path="/skribl-pad", ctl="_padDrawerCtl", load="(d) => loadSkribl(d)", demo="skribl/static/help/demos/cat.json", col=".canvas-area, #toolBar"),
     "flip": dict(path="/flip", ctl="_flipDrawerCtl", load="(d) => applyFlipDraftObject(d)", demo="skribl/static/help/demos/flip-blooby-card.json", col=".flip-stage, .strip-wrap, .flip-tools, .flip-bar")}[ed]
def save(png, name, box=None):
    im = Image.open(io.BytesIO(png)).convert("RGBA")
    if box: im = im.crop([round(v * 2) for v in box])
    im.save(S + f"img/{ed}-{name}-{theme}.webp", quality=88, method=6, exact=False); return im.size
out = {}
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": W, "height": H}, color_scheme=theme, device_scale_factor=2); q = c.new_page(); q.goto("http://localhost:5002" + E["path"], wait_until="load"); q.wait_for_timeout(1500)
    q.evaluate("() => SkriblHints.hide()"); q.evaluate(E["load"], json.load(open(ROOT + E["demo"]))); q.wait_for_timeout(1500); q.evaluate("() => SkriblHints.hide()")
    q.add_style_tag(content=".toast, #toast, .flip-chip, .autosave-status, .drawer-tab, .skribl-tip, #addTakePill, .keep-pill { visibility: hidden !important }")
    q.evaluate("() => { const e = document.getElementById('addTakePill'); if (e) e.style.setProperty('display', 'none', 'important'); }")
    q.add_style_tag(content="#mediaOpenBtn, #mediaTabs { display: none !important }"); q.wait_for_timeout(400)
    rect = lambda s: q.evaluate("(s) => { const e = document.querySelector(s), r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map(v => +v.toFixed(2)); }", s)
    out["paper"] = rect(".canvas-wrap" if ed == "pad" else "#pad"); out["dock"] = rect("#toolBar" if ed == "pad" else ".flip-tools")
    hide = q.add_style_tag(content=f":is({E['col']}), :is({E['col']}) * {{ visibility: hidden !important }}"); q.wait_for_timeout(200); print("page", save(q.screenshot(), "page")); hide.evaluate("e => e.remove()")
    only = q.add_style_tag(content=f"html, body, .app {{ background: none !important }} body *, body::before, body::after, .app::before, .app::after {{ visibility: hidden !important }} :is({E['col']}), :is({E['col']}) * {{ visibility: visible !important }} [hidden], [hidden] * {{ visibility: hidden !important }} :is(.toast, #toast, .flip-chip, .autosave-status, #addTakePill, .canvas-wrap .keep-pill, #modeTab), :is(.toast, #toast, .flip-chip, .autosave-status, #addTakePill) * {{ visibility: hidden !important }}")
    q.wait_for_timeout(300); print("col", save(q.screenshot(omit_background=True), "col")); only.evaluate("e => e.remove()")
    for k, do in (("pen", f"() => {E['ctl']}.open('draw')"), ("text", "() => document.querySelector('#shapeSeg [data-shape=\"text\"]').click()"), ("photo", f"() => {E['ctl']}.open('photo')"), ("music", f"() => {E['ctl']}.open('music')")):
        q.evaluate(do); q.wait_for_timeout(1000); r = q.evaluate("() => { const e = document.querySelector('.drawer-side'), r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }")
        st = q.add_style_tag(content="html, body, .app { background: none !important } body *, body::before, body::after, .app::before, .app::after { visibility: hidden !important } .drawer-side, .drawer-side * { visibility: visible !important } .drawer-side [hidden], .drawer-side [hidden] * { visibility: hidden !important }")
        q.evaluate("() => document.activeElement && document.activeElement.blur()"); q.wait_for_timeout(250); box = [r[0] - 4, r[1] - 4, r[2] + 4, r[3] + 4]; out[k] = [round(r[2] - r[0], 1), round(r[3] - r[1], 1), round(r[0], 1), round(r[1], 1)]; print(k, out[k], save(q.screenshot(omit_background=True), k, box)); st.evaluate("e => e.remove()")
    b.close()
json.dump(out, open(S + f"{ed}-{theme}.json", "w")); print(json.dumps(out))
