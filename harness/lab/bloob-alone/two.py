import sys; sys.path.insert(0, "/tmp/claude-0/s/812149439735/scratchpad/bl"); from kit import *
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(); ims = []
    c = b.new_context(color_scheme="light", service_workers="block", **ownphone.SCREEN); ownphone.dress(c); c.add_cookies(PEOPLE["juno"]["cookies"]); pg = c.new_page(); ownphone.frame(pg)
    def shot(say): ims.append(Image.open(io.BytesIO(pg.screenshot())).convert("RGB")); print(len(ims), say, pg.url, flush=True)
    pg.goto(B + "/gallery"); pg.wait_for_timeout(1500); shot("gallery"); print(pg.evaluate("() => [document.querySelectorAll('.gal-grid > *').length, [...document.querySelectorAll('.gal-grid > *')].slice(0, 2).map(e => e.outerHTML.slice(0, 900))]"))
    pg.goto(B + "/"); pg.wait_for_timeout(1300); pg.evaluate("() => { const e = [...document.querySelectorAll('.db-pen')].find(x => x.getClientRects().length); e && e.click(); }"); pg.wait_for_timeout(5000); shot("draw back"); print([f.url[-90:] for f in pg.frames])
    fr = next((f for f in pg.frames if "compose=1" in f.url), None)
    if fr: print(fr.evaluate("() => { const u = [...document.querySelectorAll('canvas, img')].filter(e => e.getClientRects().length).map(e => { const r = e.getBoundingClientRect(); return [e.tagName, e.id, e.className, getComputedStyle(e).opacity, Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; }); return u.slice(0, 14); }"))
    b.close()
w = 402; out = Image.new("RGB", (len(ims) * (w + 10), 812), (90, 90, 90))
for i, im in enumerate(ims): out.paste(im.resize((w, 812)), (i * (w + 10), 0))
out.save(OUT + "/look.png")
