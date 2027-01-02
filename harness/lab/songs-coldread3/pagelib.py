"""The page itself (a phone, in a browser), where ONE older drawing's song can't be read and so never moves:
 a  pressed on a fresh page after the others have moved, with room to give back: is it ever given?
 b  the room not to be had (a transaction left open from before) with one that stayed: what the page says of it
 c  everything moved, the room not to be had: what it says, pressed again and again, and what the database holds each time"""
from lib import *
from playwright.sync_api import sync_playwright
P, MADE = load(); boss, juno = P["boss"], P["juno"]; port = int(os.environ.get("PORT", 7140)); ERR = []
SAID = "() => ['[data-songs-name]', '[data-songs-meta]', '[data-songs-go]'].map((q) => { const e = document.querySelector(q); return e ? e.textContent.trim() : null; })"
ROOM = "() => [document.querySelector('[data-room-whole] .key-name').textContent, ...[...document.querySelectorAll('.room li')].map((e) => e.querySelector('b').textContent + ' ' + e.querySelector('span').textContent)]"
def see(b, srv, who):
    c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True); n, _, v = who.cookie.partition("="); c.add_cookies([{"name": n, "value": v, "url": srv.base}])
    pg = c.new_page(); pg.set_default_timeout(30000); pg.on("pageerror", lambda e: ERR.append("pageerror " + str(e)[:200])); return pg
def tap(pg, secs=120):
    """Pressed, and every line it says until it rests."""
    out = []; pg.evaluate("() => { const b = document.querySelector('[data-songs-go]'); b.scrollIntoView({ block: 'center' }); b.click(); }"); end = time.time() + secs
    while time.time() < end:
        s = pg.evaluate(SAID)
        if not out or out[-1] != s: out.append(s)
        if pg.evaluate("() => { const b = document.querySelector('[data-songs-go]'); return !b || !b.hasAttribute('aria-disabled'); }"): break
        time.sleep(.05)
    s = pg.evaluate(SAID); out[-1] != s and out.append(s)
    return out
def odd(url):
    """One older drawing's song made one that can't be read."""
    i, p = q(url, "select id, payload_json from skribl_posts where has_audio order by id limit 1 offset 10")[0]; p["frames"][0]["music"]["data"] = "data:audio/wav;base64,UklGRg"; q(url, "update skribl_posts set payload_json = %s where id = %s", json.dumps(p), i)
