"""desk.py OUT TH n: a card on a computer: now and quiet, as it plays with no mouse on it, with one, and stopped"""
import json, sys, os, io
from playwright.sync_api import sync_playwright
from PIL import Image
S = "/tmp/claude-0/s/687834978695/scratchpad/"; out, th, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); ims = []
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for now in (1, 0):
        c = b.new_context(color_scheme=th, bypass_csp=True, viewport={"width": 1280, "height": 860}, device_scale_factor=1.5); c.add_cookies([{k: v for k, v in q.items() if k in ("name", "value", "domain", "path", "httpOnly", "secure", "sameSite")} for q in json.load(open(S + "practice_q/STATE.json"))["people"]["owner"]["cookies"]])
        c.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); localStorage.setItem('blooby.splash.v1', '1'); localStorage.setItem('blooby.nameTip', '1'); localStorage.setItem('blooby.tvTip', '1'); } catch (e) {}")
        pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300])); pg.goto("http://localhost:5012/"); pg.wait_for_timeout(2600)
        if not now: pg.evaluate("(w) => { window.QUIET = w; }", os.environ.get("WHERE", "under")); pg.add_style_tag(path=S + "qh/quietcard.css"); pg.add_script_tag(path=S + "qh/quietcard.js")
        E = f"[...document.querySelectorAll('.post-card .skribl-inline[data-skribl-id]')][{n}]"; pg.evaluate(f"() => {E}.scrollIntoView({{ block: 'center', behavior: 'instant' }})"); pg.wait_for_timeout(500)
        r = pg.evaluate(f"() => {{ const r = {E}.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }}"); look = lambda: ims.append(Image.open(io.BytesIO(pg.screenshot())).convert("RGB"))
        pg.mouse.click(r[0] + r[2] * .4, r[1] + r[3] * .3); pg.wait_for_timeout(1300); pg.evaluate(f"() => {{ const p = {E}._skriblInline; p.seek(p.state().totalMs * .5); p.play(); }}"); pg.mouse.move(5, 5); pg.wait_for_timeout(900); look()
        pg.mouse.move(r[0] + r[2] * .5, r[1] + r[3] * .5); pg.wait_for_timeout(500); look(); print(errs)
    o = Image.new("RGB", (ims[0].width * 2 + 10, ims[0].height * 2 + 10), "#555")
    for i, im in enumerate(ims): o.paste(im, ((i // 2) * (im.width + 10), (i % 2) * (im.height + 10)))
    o.thumbnail((1700, 1200)); o.save(S + out); b.close()
