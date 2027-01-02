"""look.py OUT TH [which]: the cards on Home, quiet, as they play, stopped, touched, and at their end"""
import json, sys, os, io
sys.path[:0] = ["/home/user/quiet/harness/tools", "/home/user/quiet/harness"]; import ownphone
from playwright.sync_api import sync_playwright
from PIL import Image
S = "/tmp/claude-0/s/687834978695/scratchpad/"; out, th = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 0; now = os.environ.get("NOW")
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(color_scheme=th, bypass_csp=True, **ownphone.SCREEN); c.add_cookies([{k: v for k, v in q.items() if k in ("name", "value", "domain", "path", "httpOnly", "secure", "sameSite")} for q in json.load(open(S + "practice_q/STATE.json"))["people"]["owner"]["cookies"]])
    c.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); localStorage.setItem('blooby.splash.v1', '1'); localStorage.setItem('blooby.nameTip', '1'); localStorage.setItem('blooby.tvTip', '1'); } catch (e) {}")
    ownphone.dress(c); pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300])); ownphone.frame(pg); pg.goto("http://localhost:5012/"); pg.wait_for_timeout(2600)
    if not now: pg.evaluate("(w) => { window.QUIET = w; }", os.environ.get("WHERE", "under")); pg.add_style_tag(path=S + "qh/quietcard.css"); pg.add_script_tag(path=S + "qh/quietcard.js")
    E = f"[...document.querySelectorAll('.post-card .skribl-inline[data-skribl-id]')][{n}]"; ims = []
    pg.evaluate(f"() => {E}.scrollIntoView({{ block: 'center', behavior: 'instant' }})"); pg.wait_for_timeout(500)
    r = pg.evaluate(f"() => {{ const r = {E}.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }}"); at = lambda u, v: pg.touchscreen.tap(r[0] + r[2] * u, r[1] + r[3] * v)
    def look(): ims.append(Image.open(io.BytesIO(pg.screenshot())).convert("RGB"))
    look(); at(.4, .3); pg.wait_for_timeout(1500); pg.evaluate(f"() => {{ const p = {E}._skriblInline; p.seek(p.state().totalMs * .45); p.play(); }}"); pg.wait_for_timeout(900); look(); at(.4, .3); pg.wait_for_timeout(700); look()
    if not now:
        pg.wait_for_timeout(100)
        q = pg.evaluate(f"() => {{ const e = ({E}.nextElementSibling.querySelector('.own-speed') || {E}.querySelector('.own-speed')); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }}"); print("speed at", q); q and pg.touchscreen.tap(*q); pg.wait_for_timeout(400); look(); pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.evaluate(f"() => {{ const p = {E}._skriblInline; p.seek(p.state().totalMs - 250); p.play(); }}"); pg.wait_for_timeout(1600); look(); print("errors", errs); print(pg.evaluate(f"() => [{E}.className, {E}.closest('.post-card').getBoundingClientRect().height]"))
    o = Image.new("RGB", (len(ims) * 410, 812), "#777")
    for i, im in enumerate(ims): o.paste(im.resize((402, 812)), (i * 410, 0))
    o.save(S + out); b.close()
