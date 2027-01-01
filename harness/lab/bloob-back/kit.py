"""A phone in the owner's own frame and a computer, signed in on the practice site, and what a Bloob's pictures need."""
import io, json, math, os, sys
sys.path[:0] = ["/home/user/skribl-live-demo/harness", "/home/user/skribl-live-demo/harness/tools"]
import ownphone, waits
from playwright.sync_api import sync_playwright
from PIL import Image
S = "/tmp/claude-0/s/642407649465/scratchpad"; SITE = os.environ.get("SITE", S + "/mine"); OUT = S + "/back"
BASE = json.load(open(SITE + "/site.json"))["base"]; PEOPLE = json.load(open(SITE + "/STATE.json"))["people"]; ERR = []
QUIET = "try { localStorage.setItem('skribl.hello.v1', '1'); localStorage.setItem('skribl_hints', 'off'); } catch (e) {}"
def listen(pg):
    pg.on("pageerror", lambda e: ERR.append("pageerror " + str(e)[:300])); pg.on("console", lambda m: ERR.append("console " + m.text[:300]) if m.type == "error" else None)
def phone(b, who="mira", dark=False, scale=2, **kw):
    c = b.new_context(color_scheme="dark" if dark else "light", service_workers="block", **dict(ownphone.SCREEN, device_scale_factor=scale, **kw)); ownphone.dress(c)
    if who: c.add_cookies(PEOPLE[who]["cookies"])
    c.add_init_script(QUIET); pg = c.new_page(); pg.set_default_timeout(9000); ownphone.frame(pg); listen(pg); return pg
def desk(b, who="mira", dark=False, scale=1.5, size=(1280, 800), **kw):
    c = b.new_context(color_scheme="dark" if dark else "light", service_workers="block", viewport={"width": size[0], "height": size[1]}, device_scale_factor=scale, **kw)
    if who: c.add_cookies(PEOPLE[who]["cookies"])
    c.add_init_script(QUIET); pg = c.new_page(); pg.set_default_timeout(9000); listen(pg); return pg
def editor(pg, sel="#composePad iframe"):
    pg.wait_for_selector(sel, state="attached"); fr = pg.query_selector(sel).content_frame()
    fr.wait_for_function("() => !!(window.__skriblBoot && (window.__skriblBoot.pad || window.__skriblBoot.flip))", timeout=9000); return fr
def make(pg, door, path="/"):
    pg.goto(BASE + path); pg.wait_for_timeout(500)
    pg.evaluate("() => [...document.querySelectorAll('[data-make]')].find(e => e.getClientRects().length).click()"); pg.wait_for_timeout(450)
    pg.evaluate("(d) => [...document.querySelectorAll('[data-compose-open=\"' + d + '\"]')].find(e => e.getClientRects().length).click()", door)
    fr = editor(pg, "#compose" + ("Flip" if door == "flip" else "Pad") + " iframe"); fr.evaluate("() => window.SkriblSides ? 1 : window.skriblLoadSides ? skriblLoadSides().then(() => 1) : 0"); return fr
def write(pg, fr, text, delay=1):
    fr.evaluate("() => document.querySelector('.bl-field').focus()"); pg.keyboard.type(text, delay=delay); pg.wait_for_timeout(350)
def lines(pg, fr, L, sel="#canvas", ms=9, steps=2):
    """Lines drawn with a real pen, each [(x, y), ...] in shares of the paper."""
    r = fr.evaluate("(q) => { const r = document.querySelector(q).getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }", sel)
    o = pg.evaluate("() => { const f = [...document.querySelectorAll('iframe')].find((x) => x.getClientRects().length && /compose=1/.test(x.src)); if (!f) return [0, 0]; const q = f.getBoundingClientRect(); return [q.left, q.top]; }")
    for P in L:
        pg.mouse.move(o[0] + r[0] + P[0][0] * r[2], o[1] + r[1] + P[0][1] * r[3]); pg.mouse.down()
        for x, y in P[1:]: pg.mouse.move(o[0] + r[0] + x * r[2], o[1] + r[1] + y * r[3], steps=steps); pg.wait_for_timeout(ms)
        pg.mouse.up(); pg.wait_for_timeout(110)
def done(fr): fr.evaluate("() => { const d = document.getElementById('recordBtn'); if (d && document.body.classList.contains('recording')) d.click(); }")
def post(pg, fr, title, way=None, front=None):
    """Add, a title, and Post: the post's own id."""
    fr.evaluate("() => { document.activeElement && document.activeElement.blur(); document.getElementById('postBtn').click(); }"); pg.wait_for_timeout(1200)
    if front: fr.evaluate("(s) => { const b = document.getElementById('postOver'); if (b && b.dataset.front !== s && b.getClientRects().length) b.click(); }", front); pg.wait_for_timeout(900)
    fr.evaluate("(t) => { const i = document.getElementById('postTitleInput'); i.value = t; i.dispatchEvent(new Event('input', { bubbles: true })); }", title)
    if way: fr.evaluate("(w) => { document.getElementById('postChoice-comes').click(); [...document.querySelectorAll('[data-comes]')].find((e) => e.dataset.comes === w).click(); }", way); pg.wait_for_timeout(2400)
    fr.evaluate("() => document.getElementById('postSubmitBtn').click()"); pg.wait_for_url("**/p/**", timeout=12000); return pg.url.split("/p/")[1].split("?")[0].split("#")[0]
def shot(pg, name, bar=True):
    if bar and pg.viewport_size["width"] < 500: ownphone.home_bar(pg)
    pg.screenshot(path=f"{OUT}/{name}.png"); return name
def sheet(names, out, h=900, gap=14):
    im = [Image.open(f"{OUT}/{n}.png").convert("RGB") for n in names]; im = [i.resize((round(i.width * h / i.height), h)) for i in im]
    o = Image.new("RGB", (sum(i.width for i in im) + gap * (len(im) - 1), h), (120, 120, 120)); x = 0
    for i in im: o.paste(i, (x, 0)); x += i.width + gap
    o.save(f"{OUT}/{out}.png"); print(out, o.size)
