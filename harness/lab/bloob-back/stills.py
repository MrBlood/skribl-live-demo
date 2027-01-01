"""The page's still pictures.  stills.py light|dark"""
from kit import *
TH = sys.argv[1]; dark = TH == "dark"; ids = json.load(open(OUT + "/ids.json")); P = OUT + "/page/"
NOW = json.load(open(S + "/now/site.json"))["base"]
def clip(pg, sel, name, room=(12, 12), q=92):
    r = pg.evaluate("(q) => { const r = document.querySelector(q).getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }", sel)
    im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB"); k = im.width / pg.evaluate("() => innerWidth")
    im.crop((0, max(0, round((r[1] - room[0]) * k)), im.width, min(im.height, round((r[1] + r[3] + room[1]) * k)))).save(f"{P}{name}-{TH}.jpg", quality=q); print(name, im.size, flush=True)
def whole(pg, name):
    if pg.viewport_size["width"] < 500: ownphone.home_bar(pg)
    Image.open(io.BytesIO(pg.screenshot())).convert("RGB").save(f"{P}{name}-{TH}.jpg", quality=91); print(name, flush=True)
def card(b, base, who, pid, name, path="/?feed=everyone"):
    pg = phone(b, who=who, dark=dark); pg.goto(base + path); q = f'.post-card[data-post="{pid}"]'; pg.wait_for_selector(q)
    pg.evaluate("(q) => { const e = document.querySelector(q); e.style.scrollMarginTop = '96px'; e.scrollIntoView({ block: 'start' }); }", q); pg.wait_for_timeout(1300)
    pg.evaluate("() => { [...document.querySelectorAll('body *')].filter((e) => getComputedStyle(e).position === 'fixed').forEach((e) => { e.style.visibility = 'hidden'; }); }"); clip(pg, q, name); pg.context.close()
def pen(b, pid, name, turned=False, big=False, art=None):
    pg = (desk if big else phone)(b, who="rook_test", dark=dark); pg.goto(BASE + "/p/" + pid); pg.wait_for_timeout(1100)
    if turned is not None:      # (played to its end: the drawing whole, and its maker's name on it)
        pg.evaluate("() => { const P = document.querySelector('.post-art .skribl-inline')._skriblInline; P.seek(P.state().totalMs - 60); P.play(); }"); pg.wait_for_timeout(2600 if not turned else 1900)
    if turned: pg.evaluate("() => document.querySelector('.post-art [data-skribl-name]').click()"); pg.wait_for_timeout(5600)
    if not big: clip(pg, ".post-art", name + "-card", (70, 78))
    pg.evaluate("() => [...document.querySelectorAll('[data-drawback]')].find((e) => e.getClientRects().length).click()"); fr = editor(pg); pg.wait_for_timeout(1300)
    if art: lines(pg, fr, art, ms=5)
    pg.mouse.move(2, 2); pg.wait_for_timeout(1200 if art else 3600); whole(pg, name); pg.context.close()
with sync_playwright() as p:
    b = p.chromium.launch(); what = sys.argv[2:]
    def want(n): return not what or n in what
    if want("cards"): card(b, NOW, "theo", ids["hill"], "now-card"); card(b, BASE, "theo", ids["hill"], "new-card"); card(b, BASE, "mira", ids["answer"], "answer-card")
    if want("nows"):
        card(b, NOW, "theo", ids["hill"], "now-card"); pg = phone(b, who="mira", dark=dark); pg.goto(NOW + "/explore"); pg.wait_for_function("() => [...document.querySelectorAll('.gal-tile img')].slice(0, 4).every((i) => i.complete && i.naturalWidth)"); pg.wait_for_timeout(900); whole(pg, "now-gal"); pg.context.close()
    if want("sides"): pen(b, ids["both"], "side-drawing"); pen(b, ids["both"], "side-words", True)
    if want("long"): card(b, BASE, "mira", ids["long"], "long-card"); pen(b, ids["long"], "long-pen", None)
    if want("evening"): card(b, BASE, "mira", ids["evening"], "evening-card"); pen(b, ids["evening"], "evening-pen", None)
    if want("gallery"):
        for base, n in ((NOW, "now-gal"), (BASE, "gal")):
            pg = phone(b, who="mira", dark=dark); pg.goto(base + "/explore"); pg.wait_for_function("() => [...document.querySelectorAll('.gal-tile img')].slice(0, 6).every((i) => i.complete && i.naturalWidth)"); pg.wait_for_timeout(900); whole(pg, n); print([x for x in pg.evaluate("() => [...document.querySelectorAll('.gal-tile')].slice(0, 6).map((e) => e.innerText.replace(/\\n+/g, ' | ') + ' // ' + e.getAttribute('aria-label'))")]); pg.context.close()
    if want("desk"):
        from art import ANSWER
        pen(b, ids["hill"], "desk-pen", None, True, ANSWER)
    print(ERR[:4]); b.close()
