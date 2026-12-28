"""seam.py TREE FOLDER: is there anything but paper (and the tab's own foot line) between each tab and its paper, on every card that has them, phone and desk, light and dark?"""
import json, sys, io
TREE, FOLDER = sys.argv[1:3]
sys.path[:0] = [TREE + "/harness", TREE + "/harness/tools"]
import ownphone
from PIL import Image
from playwright.sync_api import sync_playwright
base = json.load(open(FOLDER + "/site.json"))["base"]; state = json.load(open(FOLDER + "/STATE.json")); N = json.load(open("/tmp/claude-0/s/863979594509/scratchpad/look/nice.json"))
with sync_playwright() as p:
    b = p.chromium.launch()
    for scheme in ("dark", "light"):
        for kw in ({**ownphone.SCREEN, "device_scale_factor": 3}, dict(viewport={"width": 1280, "height": 860}, device_scale_factor=2), dict(viewport={"width": 1283, "height": 861}, device_scale_factor=1)):
            ctx = b.new_context(color_scheme=scheme, **kw); ctx.add_cookies(state["people"]["owner"]["cookies"]); pg = ctx.new_page(); k = kw["device_scale_factor"]; say = []
            for path, sel in (("/?feed=everyone", ".post-card"), ("/p/" + N["theo"], ".post-page"), ("/watch?show=everyone&start=" + N["mira"], ".wt-slide.is-on .post-card")):
                pg.goto(base + path); pg.wait_for_timeout(1300)
                n = pg.evaluate("(q) => document.querySelectorAll(q + ' [data-skribl-two]').length", sel)
                for i in range(n):
                    g = pg.evaluate("""([q, i]) => { const t = document.querySelectorAll(q + ' [data-skribl-two]')[i]; if (!q.includes('wt-slide')) t.scrollIntoView({ block: 'center' }); const f = t.nextElementSibling.getBoundingClientRect(), at = [...t.querySelectorAll(':scope > .mode-side')].map((b) => { const r = b.getBoundingClientRect(); return [r.left + r.width / 2 - 20, b.classList.contains('on')]; });
                      return { y: f.top, at, two: !!t._two && !t.hidden }; }""", [sel, i]); pg.wait_for_timeout(250)
                    im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
                    for x, on in g["at"]:
                        col = [im.getpixel((int(x * k), round(g["y"] * k) + d)) for d in range(-4 * k, 3 * k)]
                        paper = col[-1]; other = [c for c in col if sum(abs(c[j] - paper[j]) for j in range(3)) > 14]
                        dark = [c for c in col if sum(c) < min(sum(paper), sum(col[0])) - (18 if on else 150)]
                        say.append("%s%s" % ("on " if on else "off", " CLEAN" if not dark and (not on or not other) else " GAP %s" % (dark or other)[:3]))
            print(scheme, k, {s: say.count(s) for s in sorted(set(say))}); ctx.close()
    b.close()
