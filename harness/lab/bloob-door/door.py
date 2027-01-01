# The third door on the practice site, looked at: door.py light|dark phone|desk [out-prefix]
import json, sys, time
sys.path[:0] = ["/home/user/skribl-live-demo/harness/tools", "/home/user/skribl-live-demo/harness"]
import ownphone
from playwright.sync_api import sync_playwright
S = "/tmp/claude-0/s/423820022039/scratchpad"; B = "http://localhost:5002"; TH, WHERE = sys.argv[1], sys.argv[2]; OUT = S + "/look/" + (sys.argv[3] if len(sys.argv) > 3 else "door")
PEOPLE = json.load(open(S + "/site/STATE.json"))["people"]; PHONE = WHERE == "phone"
SEEN = "try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}"
def page(b, who="mira", path="/", hints=False):
    c = b.new_context(color_scheme=TH, service_workers="block", **(ownphone.SCREEN if PHONE else dict(viewport={"width": 1280, "height": 800}, device_scale_factor=2)))
    if PHONE: ownphone.dress(c)
    c.add_cookies(PEOPLE[who]["cookies"]); pg = c.new_page(); pg.add_init_script(SEEN + ("" if hints else "try { localStorage.setItem('skribl_hints', 'off'); } catch (e) {}"))
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append("console: " + m.text[:200]) if m.type == "error" else None)
    if PHONE: ownphone.frame(pg)
    pg.goto(B + path); pg.wait_for_timeout(1500); return pg, errs
def make(pg): pg.evaluate("() => { const e = [...document.querySelectorAll('[data-make]')].filter(x => x.getClientRects().length); e[0].click(); }"); pg.wait_for_timeout(900)
def frame_of(pg):
    for _ in range(100):
        f = next((f for f in pg.frames if "compose=1" in f.url), None)
        if f: return f
        pg.wait_for_timeout(50)
def ready(pg):
    f = frame_of(pg); f.wait_for_function("() => !!(window.__skriblBoot && window.__skriblBoot.pad) && !!window.SkriblSides", timeout=20000); return f
if __name__ == "__main__":
    with sync_playwright() as p:
        b = p.chromium.launch(); pg, errs = page(b); make(pg)
        n = [0]
        def shot(name):
            if PHONE: ownphone.home_bar(pg)
            pg.screenshot(path=f"{OUT}-{WHERE}-{TH}-{n[0]}-{name}.png"); print(n[0], name, flush=True); n[0] += 1
        shot("make"); print(pg.evaluate("() => [...document.querySelectorAll('.cmp-doors .make-door')].map(e => { const r = e.getBoundingClientRect(), q = e.querySelector('.make-words > span'); return [e.textContent.trim().replace(/\\s+/g, ' '), Math.round(r.width), Math.round(r.height), q.scrollWidth, Math.round(q.getBoundingClientRect().height)]; })"))
        pg.click("[data-compose-open=bloob]"); f = ready(pg); pg.wait_for_timeout(700); shot("open")
        print(f.url, f.evaluate("() => [document.body.className, SkriblSides.side(), document.activeElement.className, document.getElementById('bloobPaper').className, [...document.querySelectorAll('.bl-field')].length, [...document.querySelectorAll('.bl-dock')].length]"))
        pg.wait_for_timeout(3600); shot("bare")
        if PHONE:
            r = f.evaluate("() => { const r = document.getElementById('bloobPaper').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }"); o = pg.evaluate("() => { const r = document.querySelector('#composePad iframe').getBoundingClientRect(); return [r.left, r.top]; }")
            pg.touchscreen.tap(o[0] + r[0], o[1] + r[1]); pg.wait_for_timeout(500)
        pg.keyboard.type("The hill remembers\neveryone who sat on it\nand watched the moon.", delay=12); pg.wait_for_timeout(900); shot("typed")
        f.evaluate("() => document.querySelector('#sidePill [data-side=skribl]').click()"); pg.wait_for_timeout(1000); shot("drawing")
        pg.wait_for_timeout(3600); shot("drawing-bare")
        print("errors", errs[:5]); b.close()
