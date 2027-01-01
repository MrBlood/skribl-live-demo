"""The post box with a drawing and its words in it, as it is today. box.py"""
import sys, math, time; sys.path.insert(0, "/tmp/claude-0/s/812149439735/scratchpad/bl"); from kit import *
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(color_scheme="light", service_workers="block", **ownphone.SCREEN); ownphone.dress(c); c.add_cookies(PEOPLE["mira"]["cookies"]); pg = c.new_page(); ownphone.frame(pg); ims = []
    def shot(say): ims.append(Image.open(io.BytesIO(pg.screenshot())).convert("RGB")); print(len(ims), say, flush=True)
    pg.goto(B + "/"); pg.wait_for_timeout(900); pg.evaluate("() => { const e = [...document.querySelectorAll('button, a')].filter(x => /make/i.test((x.getAttribute('aria-label') || '') + x.className + x.textContent) && x.getClientRects().length); e[0].click(); }"); pg.wait_for_timeout(700)
    pg.evaluate("() => document.querySelector('[data-compose-open=pad]').click()"); fr = None
    for _ in range(60):
        fr = next((f for f in pg.frames if "compose=1" in f.url), None)
        if fr and fr.evaluate("() => !!(window.__skriblBoot && window.__skriblBoot.pad)"): break
        pg.wait_for_timeout(200)
    pg.wait_for_timeout(900); r = fr.evaluate("() => { const q = document.getElementById('canvas').getBoundingClientRect(); return [q.left, q.top, q.width, q.height]; }"); off = pg.evaluate("() => { const f = [...document.querySelectorAll('iframe')].find(x => x.getClientRects().length && /compose=1/.test(x.src)); const q = f.getBoundingClientRect(); return [q.left, q.top]; }"); cdp = c.new_cdp_session(pg)
    def line(pts):
        for i, (u, v) in enumerate(pts): cdp.send("Input.dispatchTouchEvent", {"type": "touchMove" if i else "touchStart", "touchPoints": [{"x": off[0] + r[0] + r[2] * u, "y": off[1] + r[1] + r[3] * v, "id": 1}]}); time.sleep(.01)
        cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}); time.sleep(.08)
    line([(.1 + .8 * i / 40, .72 - .16 * math.sin(i / 40 * 3.14)) for i in range(41)]); line([(.68 + .1 * math.cos(a / 30 * 6.4), .26 + .055 * math.sin(a / 30 * 6.4)) for a in range(31)]); pg.wait_for_timeout(300)
    fr.evaluate("() => { const d = [...document.querySelectorAll('button')].find(x => /done/i.test(x.textContent) && x.getClientRects().length); d && d.click(); }"); pg.wait_for_timeout(700); shot("Done pressed")
    fr.evaluate("() => document.querySelector('#sidePill [data-side=bloob]').click()"); pg.wait_for_timeout(1300); fr.locator(".bl-field").focus(); pg.keyboard.type("The hill remembers\neveryone who sat on it", delay=6); pg.wait_for_timeout(1500); shot("words")
    fr.evaluate("() => document.getElementById('postBtn').click()"); pg.wait_for_timeout(2200); shot("after Add"); pg.wait_for_timeout(1500); shot("a little later"); print(pg.evaluate("""() => { const e = [...document.querySelectorAll('.cmp-sheet, .compose, [class*=cmp-]')].find(x => x.getClientRects().length); const t = (e, d) => { if (d > 9) return ''; const r = e.getBoundingClientRect(); if (!r.width) return ''; return '  '.repeat(d) + e.tagName.toLowerCase() + '.' + [...e.classList].join('.') + (e.id ? '#' + e.id : '') + ' ' + [r.left, r.top, r.width, r.height].map(Math.round) + (e.children.length ? '' : ' "' + e.textContent.trim().slice(0, 40) + '"') + '\\n' + [...e.children].map(k => t(k, d + 1)).join(''); }; return e ? t(e, 0) : 'none'; }""")[:4200])
    b.close()
w = 402; out = Image.new("RGB", (len(ims) * (w + 10), 812), (90, 90, 90))
for i, im in enumerate(ims): out.paste(im.resize((w, 812)), (i * (w + 10), 0))
out.save(OUT + "/look.png")
