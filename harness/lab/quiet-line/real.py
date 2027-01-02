"""real.py OUT light|dark phone|desk PATH [n]: the real quiet line on a page of the practice site: at rest, as it plays, its speeds, a finger on it, stopped, and at its end. Prints what is wrong."""
import json, sys, os, io
sys.path[:0] = ["/home/user/quiet/harness/tools", "/home/user/quiet/harness"]; import ownphone
from playwright.sync_api import sync_playwright
from PIL import Image
S = "/tmp/claude-0/s/687834978695/scratchpad/"; out, th, dev, path = sys.argv[1:5]; n = int(sys.argv[5]) if len(sys.argv) > 5 else 0; W = os.environ.get("ROOT", "body")
with sync_playwright() as pw:
    b = pw.chromium.launch()
    c = b.new_context(color_scheme=th, bypass_csp=True, **(ownphone.SCREEN if dev == "phone" else {"viewport": {"width": 1280, "height": 860}}))
    c.add_cookies([{k: v for k, v in q.items() if k in ("name", "value", "domain", "path", "httpOnly", "secure", "sameSite", "expires")} for q in json.load(open(S + "practice_q/STATE.json"))["people"]["owner"]["cookies"]])
    c.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); localStorage.setItem('blooby.splash.v1', '1'); localStorage.setItem('blooby.tvTip', '1'); localStorage.setItem('skribl.theme', '%s'); } catch (e) {}" % th)
    if dev == "phone": ownphone.dress(c)
    pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300])); pg.on("console", lambda m: m.type == "error" and errs.append(m.text[:200]))
    if dev == "phone": ownphone.frame(pg)
    pg.goto("http://localhost:5012" + path); pg.wait_for_timeout(int(os.environ.get("WAIT", 2600)))
    E = f"[...document.querySelectorAll('{W} .skribl-inline[data-skribl-id]')].filter((e) => e.getClientRects().length)[{n}]"; ims = []; L = f"({E}._line || (() => {{ let l = {E}.nextElementSibling; return l && l.classList.contains('skribl-inline-line') ? l : {E}.closest('.skribl-post-stage').nextElementSibling; }})())"
    def look(t=""): ims.append(Image.open(io.BytesIO(pg.screenshot())).convert("RGB"))
    box = lambda e: pg.evaluate(f"() => {{ const r = ({e}).getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }}")
    pg.evaluate(f"() => {E}.scrollIntoView({{ block: 'center', behavior: 'instant' }})"); pg.wait_for_timeout(400); look()
    touch = dev == "phone"; press = (lambda x, y: pg.touchscreen.tap(x, y)) if touch else (lambda x, y: pg.mouse.click(x, y)); r = box(E)
    if not pg.evaluate(f"() => {E}.classList.contains('is-playing')"): press(r[0] + r[2] * .45, r[1] + r[3] * .35)
    pg.wait_for_timeout(1500); pg.evaluate(f"() => {{ const p = {E}._skriblInline; p.seek(p.state().totalMs * .45); p.play(); }}"); pg.wait_for_timeout(600); look(); print("line", pg.evaluate(f"() => [{L}.className, {L}.getBoundingClientRect().height, {L}.getBoundingClientRect().width, {E}.getBoundingClientRect().width, {E}.className]"))
    s = box(L + ".querySelector('.own-speed')"); press(s[0] + s[2] / 2, s[1] + s[3] / 2); pg.wait_for_timeout(450); look(); press(r[0] + 3, r[1] - 12) if False else pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
    t = box(L + ".querySelector('.own-track')"); cd = c.new_cdp_session(pg); y = t[1] + 12; x = t[0] + t[2] * .5
    if touch:
        cd.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
        for k in range(1, 9): cd.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x - 7 * k, "y": y}]}); pg.wait_for_timeout(20)
    else: pg.mouse.move(x, y); pg.mouse.down(); [pg.mouse.move(x - 7 * k, y) for k in range(1, 9)]
    pg.wait_for_timeout(450); look()
    if touch: cd.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    else: pg.mouse.up()
    pg.wait_for_timeout(300); g = box(L + ".querySelector('.own-go')"); press(g[0] + g[2] / 2, g[1] + g[3] / 2); pg.wait_for_timeout(700); look()
    pg.evaluate(f"() => {{ const p = {E}._skriblInline; p.seek(p.state().totalMs - 200); p.play(); }}"); pg.wait_for_timeout(1500); look()
    print("end", pg.evaluate(f"() => [{L}.className, {L}.querySelector('.own-made').textContent, [...{L}.querySelectorAll('button')].filter((b) => b.getClientRects().length && getComputedStyle(b).visibility === 'visible').map((b) => b.getAttribute('aria-label') + ' / ' + (b.title || b.dataset.tip || ''))]")); print("errors", errs)
    w, h = ims[0].size; k = 402 / w if touch else .5; o = Image.new("RGB", (round(len(ims) * (w * k + 8)), round(h * k)), "#777")
    for i, im in enumerate(ims): o.paste(im.resize((round(w * k), round(h * k)), Image.LANCZOS), (round(i * (w * k + 8)), 0))
    o.save(S + out); b.close()
