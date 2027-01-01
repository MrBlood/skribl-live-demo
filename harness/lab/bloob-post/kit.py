import json, sys, io, os, pathlib
sys.path[:0] = ["/home/user/skribl-live-demo/harness", "/home/user/skribl-live-demo/harness/tools"]
import ownphone
from playwright.sync_api import sync_playwright
from PIL import Image
SITE = os.environ.get("SITE", "/tmp/claude-0/s/008126436390/scratchpad/site")
BASE = json.load(open(SITE + "/site.json"))["base"]
PEOPLE = json.load(open(SITE + "/STATE.json"))["people"]
OUT = "/tmp/claude-0/s/008126436390/scratchpad/look"
def phone(b, who="owner", dark=False, scale=2, **kw):
    k = dict(ownphone.SCREEN, device_scale_factor=scale); k.update(kw)
    c = b.new_context(color_scheme="dark" if dark else "light", service_workers="block", **k)
    ownphone.dress(c)
    if who: c.add_cookies(PEOPLE[who]["cookies"])
    pg = c.new_page(); pg.set_default_timeout(9000); ownphone.frame(pg); listen(pg); return pg
def desk(b, who="owner", dark=False, scale=1, size=(1280, 800), **kw):
    c = b.new_context(color_scheme="dark" if dark else "light", service_workers="block", viewport={"width": size[0], "height": size[1]}, device_scale_factor=scale, **kw)
    if who: c.add_cookies(PEOPLE[who]["cookies"])
    pg = c.new_page(); pg.set_default_timeout(9000); listen(pg); return pg
ERR = []
def listen(pg):
    pg.on("pageerror", lambda e: ERR.append("pageerror " + str(e)[:300]))
    pg.on("console", lambda m: ERR.append("console " + m.text[:300]) if m.type == "error" else None)
def editor(pg, sel="#composePad iframe"):
    pg.wait_for_selector(sel, state="attached"); fr = pg.query_selector(sel).content_frame()
    fr.wait_for_function("() => !!(window.__skriblBoot && (window.__skriblBoot.pad || window.__skriblBoot.flip))", timeout=9000)
    fr.evaluate("() => window.SkriblSides ? 1 : window.skriblLoadSides ? skriblLoadSides().then(() => 1) : 0"); return fr
def make(pg, door, path="/"):
    pg.goto(BASE + path); pg.wait_for_timeout(500)
    pg.evaluate("() => [...document.querySelectorAll('[data-make]')].find(e => e.getClientRects().length).click()"); pg.wait_for_timeout(500)
    pg.evaluate("(d) => [...document.querySelectorAll('[data-compose-open=\"' + d + '\"]')].find(e => e.getClientRects().length).click()", door)
    return editor(pg, "#compose" + ("Flip" if door == "flip" else "Pad") + " iframe")
def write(pg, fr, text, delay=8):
    fr.evaluate("() => document.querySelector('.bl-field').focus()"); pg.keyboard.type(text, delay=delay); pg.wait_for_timeout(350)
def sheet(names, out, scale=.5, gap=14):
    im = [Image.open(OUT + "/" + n + ".png").convert("RGB") for n in names]
    W = sum(i.width for i in im) + gap * (len(im) - 1); H = max(i.height for i in im)
    o = Image.new("RGB", (W, H), (120, 120, 120)); x = 0
    for i in im: o.paste(i, (x, 0)); x += i.width + gap
    o.resize((int(W * scale), int(H * scale))).save(OUT + "/" + out + ".png")
import math
def draw(pg, fr, sel="#canvas"):
    r = fr.evaluate("(q) => { const r = document.querySelector(q).getBoundingClientRect(); const f = frameElement ? frameElement.getBoundingClientRect() : {left:0,top:0}; return [r.left + f.left, r.top + f.top, r.width, r.height]; }", sel)
    def line(P):
        pg.mouse.move(r[0] + P[0][0] * r[2], r[1] + P[0][1] * r[3]); pg.mouse.down()
        for x, y in P[1:]: pg.mouse.move(r[0] + x * r[2], r[1] + y * r[3], steps=4)
        pg.mouse.up()
    line([(.06 + .88 * i / 20, .76 - .24 * math.sin(i / 20 * 3.14)) for i in range(21)])
    line([(.72 + .08 * math.cos(a / 16 * 6.4), .2 + .06 * math.sin(a / 16 * 6.4)) for a in range(17)]); pg.wait_for_timeout(250)
    fr.evaluate("() => { const d = document.getElementById('recordBtn'); if (d && !d.hidden && document.body.classList.contains('recording')) d.click(); }"); pg.wait_for_timeout(250)
def turn(pg, fr, side):
    fr.evaluate("(s) => document.querySelector('#sidePill [data-side=' + s + ']').click()", side); pg.wait_for_timeout(1000)
def add(pg, fr, ms=1500):
    fr.evaluate("() => { document.activeElement && document.activeElement.blur(); document.getElementById('postBtn').click(); }"); pg.wait_for_timeout(ms)
