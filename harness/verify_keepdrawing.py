"""KEPT WHILE IT IS MADE (Dec 21: a drawing being made in the Pad over a page was
lost when that page went; and the owner, as it was being mended: "You are finding
so many things, maybe look harder?"), on the site as people use it: the demo's own
server, three people signed in with passkeys, a real pen in Skribl's real Pad and
Flip over the page, and then the page taken away.

  1. THE PAGE LOST, AT EVERY DOOR: Make's Draw and Flip, a comment's Draw, a
     letter and a letter written back, a draw-back and one on a Flip page for
     page, your face. Each drawn on, the page gone (a reload; another page, as a
     nudge tapped on a phone leaves it), and the same door opened again: every
     line is there, every point at its place and its time, theirs under the pen
     where there was one, Keep drawing on it, Undo reaching its lines.
  2. THE LAST LINE: the page taken as the pen lifts, before the editor would
     have saved itself; with a store that never answers; and the whole tab dead
     with no word (a phone putting the app away), a moment after a line.
  3. EACH ITS OWN: one door's drawing is never shown at another (Make's in a
     comment, one post's comment on another post, a letter to one friend in a
     letter to another), nor to another person signed in on the same browser,
     nor in the Pad's own page, whose own draft is untouched.
  4. NOTHING GOES WHILE THE PAGE STAYS EITHER: a drawing under way in Make is
     there after a draw-back made in between, and Make's Draw is never still
     drawing back on somebody; what Make holds (its words, its drawing) is
     whole after a draw-back and after an art edit put away; a finished
     draw-back put away is in its sheet when its pen is pressed again; lines
     drawn after Add, put away with x, are there at Edit drawing.
  5. LET GO: posted, posted as art, sent, commented, taken out with Remove, or
     started again with New, it is never offered again, and nothing of it is
     left on the device.
  6. WHOLE: a photo and a song come back with it, an undone line can still be
     redone, and a drawing of 24,000 points, on the Pad and on Flip.
  7. WHAT IS TYPED TOO: a comment's words and the finished drawing in its box;
     Edit post's words, not after they are put away; Edit profile's fields, not
     over a profile changed since, nor after Cancel.
  8. A SAVED DRAFT OPENED IN A POST: what was drawn on it is there with it, and
     is still that draft; one changed on the account since opens as it is now.
  9. IT RISES QUIET: with a drawing on its way in, the empty canvas's words are
     never seen on any frame, and the canvas is the drawing's own shape from the
     first one, Pad and Flip; with none, the words show as they always did.
 10. A SHELF THAT IS SLOW, OR NEVER ANSWERS, AND NO NETWORK: no door waits on it
     for good; what is typed while it is on its way stays, under what was kept;
     a finished draw-back whose original cannot be fetched is there all the same.
 11. NO PAGE ERRORS, NO CONSOLE ERRORS AND NO CSP VIOLATIONS (run last).
 12. TWO TABS OF ONE DOOR (Dec 23: Make's Draw open in two tabs, a line in
     each, and the first was gone with nothing said): each tab's drawing is
     kept, the door's own opens and the other is offered in the Pad's own
     words, never while its tab is still open; Keep for later and Open it
     lose neither, Open it not even with Drafts out of reach; a post made
     from one tab lets go of its own drawing alone, from the page that drew
     it and from one that only held it in its sheet; Flip the same; and one
     tab alone is never asked anything. WHAT IS TYPED TOO: Make's words and a
     comment's, typed in two tabs, come back as one, each tab's on its own
     line; posted from one tab, the other's are still there.
 13. THE LAST WORDS AS THE PAGE GOES, AND KEPT WORDS EACH ONCE (Dec 23, the
     grid's square "a post being written x Back"). One try in forty, a line
     typed in Make and the page left at once was in neither place: the store
     answers later, and the page was gone first. So what is put goes into the
     shelf's own note at once: with the store's put made to do nothing as the
     page leaves, the line is in Make all the same, typed on after a drawing
     was added too (the note never carries a drawing), and what a page typed
     whose store never answered is the next page's. Posted or rubbed out,
     nothing is kept. AND a line typed, Make put away, another page looked
     at, Back: in Make once, where it stood twice.
 14. A PHONE THAT CAN KEEP NOTHING (Dec 23, the grid's square "a post being
     written x storage full": every write refused, a line typed in Make gone
     with the page, nothing said). The page's own history entry holds what
     the store and the note both refused: the line is in Make after a
     reload, and after another page and Back; with no store at all, the
     same; a profile's tab changed, it goes with the page; posted, nothing
     of it is anywhere; and where the store takes what it is given, the
     entry holds nothing, so nothing let go elsewhere comes back out of one.

 15. ONE DRAWING OPEN IN TWO TABS OF ONE DOOR (Dec 26; the Pad's own page has
     had it since Dec 25, verify_twotabs). Drawn in one, opened in the other
     too: New there and another drawn, or every line undone and another drawn,
     and the first tab closed untouched, and the first drawing was nowhere. It
     waits beside the door now, and is offered; also where the first tab never
     gets a last word. AND NOTHING IS ASKED WHERE NOTHING IS LOST: drawn on in
     the other tab, New undone, posted from it, or filed in Drafts by its
     "Open it". Pad and Flip.

KEEP_PART=<n>[,<m>] runs those sections only; a section makes what it needs.
How each row was shown red: DECISIONS.md, "Kept while it is made".

TWO HALVES (Dec 23). Whole, it ran past the ten minutes every suite has on CI
(main after #1485: section 12's twenty-six rows took it from about six
minutes to eleven, and both lanes cut it off at 600 s with every row it had
read green). So this file runs sections 1 to 11 as itself, and
verify_keepdrawing2.py runs it again with KEEPDRAWING_HALF=2 for sections 12,
13 and 14, with 11 (no page errors) after them there too; and
verify_keepdrawing3.py and 4 with KEEPDRAWING_HALF=3 for 15, the Pad and Flip (Dec 26). A section named by KEEP_PART
runs in either.
"""
import json
import math
import os
import re
import secrets
import socket
import sqlite3
import owndb
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from assertions import make_check

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
sys.path.insert(0, str(ROOT / "harness" / "tools"))
PART = os.environ.get("KEEP_PART", "")
# The sections verify_keepdrawing2.py runs (TWO HALVES, above); 11 runs last in both.
SECOND_HALF, THIRD = {12, 13, 14}, {15}      # (15: verify_keepdrawing3.py the Pad, verify_keepdrawing4.py Flip)
HALF = os.environ.get("KEEPDRAWING_HALF", "1")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART:
        if str(n) not in PART.split(","):
            return False
    elif n != 11 and ("3" if n in THIRD else "2" if n in SECOND_HALF else "1") != HALF:
        return False
    print(f"\nKEEP {n} — {label}")
    return True


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence a drawing is kept.")
    raise SystemExit(77)
try:
    import webauthn  # noqa: F401  -- the site's own dependency (constraints.txt)
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc} (pip install -r constraints.txt --require-hashes)")
    raise SystemExit(77)
import artdraw  # noqa: E402


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ---- the demo's own server, with what the site's people need -------------------
TMP = tempfile.mkdtemp(prefix="keepdrawing-")
DB = os.path.join(TMP, "site.db")
OWN = owndb.fresh(DB)
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=OWN.url, SECRET_KEY="verify-keepdrawing-" + secrets.token_hex(8),
           SKRIBL_CSRF_PROTECT="1", SKRIBL_SOCIAL_FIRST_INVITE=FIRST, SKRIBL_STAND_IN="0",
           SKRIBL_TRUSTED_PROXIES="1", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000")
for k in ("SKRIBL_SOCIAL", "SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_DEMO_IDENTITY",
          "SKRIBL_DEMO_LOGIN_KEY", "SKRIBL_SOCIAL_HOSTS"):
    ENV.pop(k, None)
subprocess.run([sys.executable, "-c", "from app import app, db; app.app_context().push(); db.create_all()"],
               cwd=ROOT, env=ENV, check=True, capture_output=True, timeout=120)
_logf = open(LOG, "w")
SERVER = subprocess.Popen([sys.executable, "-m", "flask", "--app", "app", "run", "--port", str(PORT), "--no-reload"],
                          cwd=ROOT, env=ENV, stdout=_logf, stderr=subprocess.STDOUT)


def _stop():
    SERVER.terminate()
    try:
        SERVER.wait(10)
    except subprocess.TimeoutExpired:
        SERVER.kill()


import atexit  # noqa: E402
atexit.register(_stop)
for _ in range(120):
    try:
        with urllib.request.urlopen(BASE + "/api/skribls?limit=1", timeout=2) as r:
            if r.status == 200:
                break
    except Exception:
        time.sleep(0.25)
else:
    print(f"server on {PORT} did not answer; {open(LOG).read()[-800:]}")
    raise SystemExit(1)

PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=1, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1280, "height": 860}, device_scale_factor=1)
ERRS = []
WATCH = ("document.addEventListener('securitypolicyviolation', e => "
         "(window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));")
_addr = [0]


def address():
    _addr[0] += 1
    return f"10.{70 + _addr[0] // 250}.{_addr[0] % 250}.9"


def db(sql, args=()):
    con = OWN.connect()
    try:
        out = con.execute(sql, args).fetchall()
        con.commit()
        return out
    finally:
        con.close()


def cli(*args):
    out = subprocess.run([sys.executable, "-m", "flask", "--app", "app", "social", *args, "--base", BASE],
                         cwd=ROOT, env=ENV, capture_output=True, text=True, timeout=120)
    return out.stdout.strip().splitlines()[-1] if out.returncode == 0 else None


def drawing(n=40, seed=0, flip=False, size=(816, 612)):
    """A small drawing, as the Pad's Add hands one back (or a Flip's)."""
    pts = [{"x": round(408 + math.cos((i + seed) / 9) * (30 + i * 3), 1),
            "y": round(306 + math.sin((i + seed) / 9) * (30 + i * 3), 1),
            "color": "#7c5cff", "size": 6 + (i % 4), "t": i * 30, "start": i == 0} for i in range(n)]
    body = {"version": 2, "schemaVersion": 2, "playbackMode": "flip" if flip else "replay",
            "canvasSize": {"cssWidth": size[0], "cssHeight": size[1]},
            "frames": [{"strokes": pts, "strokeGroups": [len(pts)], "background": {"color": "#f6f2ea"}}]}
    if flip:
        body["fps"] = 12
        body["frames"].append({"strokes": [dict(p, x=p["x"] + 20) for p in pts], "strokeGroups": [len(pts)],
                               "background": {"color": "#f6f2ea"}})
    return body


#: Is this page one of the site's (it wears the site's stylesheet), rather than the Pad's, Flip's or none? Their
#: addresses do not say since Dec 21: the site is at the top, as they are.
ON_THE_SITE = "() => !!document.querySelector('link[rel=stylesheet][href*=\"/social/static/social.css\"]')"


class Person:
    """One browser with its own passkey, from an address of its own."""

    def __init__(self, b, screen="phone", scheme="light"):
        self.xff = address()
        self.ctx = b.new_context(color_scheme=scheme, extra_http_headers={"X-Forwarded-For": self.xff},
                                 **(PHONE if screen == "phone" else DESK))
        self.ctx.add_init_script(WATCH)
        self.pg = self.ctx.new_page()
        tag = f"{screen}/{scheme}"
        self.pg.on("pageerror", lambda e: ERRS.append(f"{tag} pageerror: {e} @ {self.pg.url}"))
        self.pg.on("console", lambda m: ERRS.append(f"{tag} console {m.type}: {m.text[:160]}")
                   if m.type == "error" and "Failed to load resource" not in m.text else None)
        cdp = self.ctx.new_cdp_session(self.pg)
        cdp.send("WebAuthn.enable")
        cdp.send("WebAuthn.addVirtualAuthenticator", {"options": {
            "protocol": "ctap2", "transport": "internal", "hasResidentKey": True, "hasUserVerification": True,
            "isUserVerified": True, "automaticPresenceSimulation": True}})
        self.handle = None

    def api(self, method, path, body=None, token=True):
        """A request as this person from their own page (its token, its Origin)."""
        if not self.pg.evaluate(ON_THE_SITE):
            self.pg.goto(BASE + "/explore")
        return self.pg.evaluate("""async ([m, p, b, t]) => {
          const tok = t ? ((document.querySelector('meta[name="social-csrf"]') || {}).content || '') : '';
          const h = { 'Content-Type': 'application/json' }; if (tok) h['X-Social-CSRF'] = tok;
          const r = await fetch(p, { method: m, credentials: 'same-origin', headers: h, redirect: 'manual',
                                     body: b === null ? undefined : JSON.stringify(b) });
          let j = null; try { j = await r.json(); } catch (e) {}
          return [r.status, j]; }""", [method, path, body, token])

    def skribl(self, title, vis="public", seed=0):
        """A drawing shared from the Pad on its own page (its own Post): Skribl's
        API as this person, its own token from its own cookie: outside a post."""
        self.pg.goto(BASE + "/skribl-pad")
        self.pg.wait_for_timeout(300)
        return self.pg.evaluate("""async ([title, vis, seed]) => {
          await fetch('/api/skribls?limit=1', { credentials: 'same-origin' });
          const tok = (document.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || '';
          const pts = Array.from({ length: 30 }, (_, i) => ({ x: 300 + i * 6, y: 300 + Math.sin((i + seed) / 3) * 60,
            color: '#7c5cff', size: 8, t: i * 30, start: i === 0 }));
          const r = await fetch('/api/skribls', { method: 'POST', credentials: 'same-origin',
            headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': decodeURIComponent(tok) },
            body: JSON.stringify({ title, visibility: vis, version: 2, schemaVersion: 2, playbackMode: 'replay',
              canvasSize: { cssWidth: 816, cssHeight: 612 }, frames: [{ strokes: pts, strokeGroups: [pts.length] }] }) });
          const j = await r.json().catch(() => ({})); return j.id || null; }""", [title, vis, seed])

    def draft(self, title, n=40, seed=0):
        """A draft saved to this person's account, as ⋯ Save draft saves one."""
        self.pg.goto(BASE + "/skribl-pad")
        self.pg.wait_for_timeout(300)
        return self.pg.evaluate("""async ([title, payload]) => {
          await fetch('/api/drafts', { credentials: 'same-origin' });
          const tok = (document.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || '';
          const r = await fetch('/api/drafts', { method: 'POST', credentials: 'same-origin',
            headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': decodeURIComponent(tok) },
            body: JSON.stringify({ kind: 'pad', title, payload }) });
          const j = await r.json().catch(() => ({})); return j.id || null; }""", [title, drawing(n=n, seed=seed)])


def browser_as(b, who, screen="phone", scheme="light", reduced=False, init=None):
    kw = {"reduced_motion": "reduce"} if reduced else {}
    ctx = b.new_context(color_scheme=scheme, extra_http_headers={"X-Forwarded-For": who.xff if who else address()},
                        **(PHONE if screen == "phone" else DESK), **kw)
    ctx.add_init_script(WATCH)
    if init:
        ctx.add_init_script(init)
    if who:
        ctx.add_cookies([{k: v for k, v in c.items() if k in ("name", "value", "domain", "path", "httpOnly",
                                                             "sameSite", "secure", "expires")}
                         for c in who.ctx.cookies(BASE)])
    pg = ctx.new_page()
    tag = f"{screen}/{scheme}{' reduced' if reduced else ''} as {who.handle if who else 'nobody'}"
    pg.on("pageerror", lambda e: ERRS.append(f"{tag} pageerror: {e} @ {pg.url}"))
    pg.on("console", lambda m: ERRS.append(f"{tag} console {m.type}: {m.text[:160]}")
          if m.type == "error" and "Failed to load resource" not in m.text else None)
    return ctx, pg


def close_ctx(ctx, pg):
    try:
        ERRS.extend(f"csp: {v}" for v in pg.evaluate("() => window.__csp || []"))
    except Exception:
        pass
    ctx.close()


_people = {}


def someone(b, handle, name):
    """Somebody who joined through an invite (the first through the first
    invite code), signed in, in a browser of their own."""
    if handle in _people:
        return _people[handle]
    p = Person(b)
    link = (BASE + "/join#" + FIRST) if not db("select id from social_people limit 1") else cli("invite")
    pg = p.pg
    pg.goto(link)
    pg.wait_for_function("() => { const c = document.querySelector('[data-link]'); return !!c && !c.classList.contains('is-checking'); }",
                         timeout=15000)
    pg.fill("#joinName", name)
    pg.fill("#joinHandle", handle)
    pg.check("#joinAge")
    with pg.expect_navigation(timeout=20000):
        pg.click("form[data-passkey] button[type=submit]")
    p.handle = handle
    _people[handle] = p
    return p


def go(pg, path, wait=500):
    pg.goto(BASE + path)
    pg.wait_for_timeout(wait)


def tap(pg, sel):
    """A finger on a phone, a click on a desk; aria-disabled is pressed too."""
    loc = pg.locator(sel).first
    if pg.viewport_size["width"] < 640:
        loc.tap(force=True, timeout=5000)
    else:
        loc.click(force=True, timeout=5000)


def press(pg, sel):
    """A button's own click, without waiting for it to be pressable."""
    pg.evaluate("(s) => { const e = document.querySelector(s); if (e) e.click(); }", sel)


def stopped(n, exc):
    """A section that cannot go on is a red row of its own, never a stop; and it says where it stopped, the step first (main after #1624: "outside of the
    viewport", on one database of two, and nothing to say which of five taps)."""
    said = str(exc).splitlines()[0][:200] if str(exc) else ""
    at = [f"{f.lineno}: {f.line}" for f in traceback.extract_tb(exc.__traceback__) if f.filename.endswith("verify_keepdrawing.py")]
    check(f"section {n} ran to its end", False, f"{type(exc).__name__}: {said} @ {' < '.join(reversed(at))[:420]}")


def editor_frame(pg, needle, timeout=30):
    """The editor (needle: its address) over the page, once it can be drawn on."""
    end = time.time() + timeout
    while time.time() < end:
        fr = next((f for f in pg.frames if needle in (f.url or "") and "compose=1" in (f.url or "")), None)
        if fr:
            try:
                fr.wait_for_function("() => !!(window.__skriblBoot && (window.__skriblBoot.pad || window.__skriblBoot.flip))",
                                     timeout=1000)
                return fr
            except Exception:
                pass
        pg.wait_for_timeout(200)
    return None




# ---- a pen on the editor over the page --------------------------------------------
class Pen:
    """A finger on a touch phone, the mouse on a desk, in the canvas's own fractions."""

    def __init__(self, pg, fr, touch=True):
        self.pg, self.fr = pg, fr
        self.cdp = pg.context.new_cdp_session(pg) if touch else None

    def line(self, *pts):
        b = self.fr.locator("#canvas, #pad").first.bounding_box()
        xy = [(b["x"] + b["width"] * x, b["y"] + b["height"] * y) for x, y in pts]
        way = []
        for (x0, y0), (x1, y1) in zip(xy, xy[1:]):
            n = max(2, int(max(abs(x1 - x0), abs(y1 - y0)) / 14))
            way += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
        way.append(xy[-1])
        if self.cdp:
            for i, (x, y) in enumerate(way):
                self.cdp.send("Input.dispatchTouchEvent", {"type": "touchStart" if not i else "touchMove", "touchPoints": [{"x": x, "y": y}]})
                self.pg.wait_for_timeout(8)
            self.cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        else:
            self.pg.mouse.move(*way[0])
            self.pg.mouse.down()
            for x, y in way[1:]:
                self.pg.mouse.move(x, y)
                self.pg.wait_for_timeout(8)
            self.pg.mouse.up()


A, B, C, D = [(0.25, 0.3), (0.7, 0.32)], [(0.25, 0.5), (0.5, 0.56), (0.7, 0.5)], [(0.3, 0.7), (0.65, 0.72)], [(0.4, 0.2), (0.6, 0.22)]

# What is on the canvas, as a save spells it (0.01 px, whole milliseconds).
HELD = """() => { const r = (v) => Math.round(v * 100) / 100;
  const pts = (l) => l.map(p => [r(p.x), r(p.y), Math.round(p.t || 0), r(p.size), p.color, !!p.start]);
  const under = window.SkriblDrawBack && SkriblDrawBack.state ? SkriblDrawBack.state() : null;
  if (typeof strokeGroups !== 'undefined') return { ed: 'pad', lines: strokeGroups.length, pts: [pts(strokes)], under: under ? under.strokes : 0,
    undo: undoStack.length, redo: redoStack.length, locked: !!finishedRecording && !recording,
    photo: photoBgImg && photoBgImg.style.display !== 'none' ? (photoBgImg._fileName || '') + '/' + (photoBgImg._draftData || '').length : '',
    song: audioEl ? (audioEl._fileName || '') + '/' + (audioEl._draftData || '').length : '', shape: authoredW + 'x' + authoredH };
  return { ed: 'flip', lines: frames.reduce((n, f) => n + f.strokeGroups.length, 0), pages: frames.length, pts: frames.map(f => pts(f.strokes)),
    under: under ? 1 : 0, photo: _db ? '' : (bgImage ? imageName + '/' + bgImage.length : ''), song: musicData ? musicName + '/' + musicData.length : '',
    shape: CW + 'x' + CH }; }"""
# Every note of a drawing kept on this device, and what the store holds of them.
NOTES = "() => Object.keys(localStorage).filter(k => k.indexOf('skribl_kept:') === 0).map(k => k.slice(12))"
STORE = """() => new Promise(res => { const r = indexedDB.open('skribl-drafts'); r.onerror = () => res([]);
  r.onsuccess = () => { try { const q = r.result.transaction('media').objectStore('media').getAllKeys(); q.onsuccess = () => res(q.result.filter(k => String(k).indexOf('compose:') === 0)); } catch (e) { res([]); } }; })"""
ATT = """() => ({ words: document.getElementById('composeWords').value, att: SocialComposer.attached(),
  shown: !document.querySelector('[data-compose-draft]').hidden, post: document.querySelector('[data-compose-post]').textContent.trim() })"""


def ready(pg, needle="skribl-pad", want=None):
    """The editor over the page, up and still, with `want` lines on it if any are on their way."""
    fr = editor_frame(pg, needle)
    pg.wait_for_function("() => { const w = [...document.querySelectorAll('.facepad')].find(e => !e.hidden);"
                         " return !!w && w.classList.contains('is-ready') && w.classList.contains('is-open'); }", timeout=15000)
    if want:
        try:
            fr.wait_for_function("(n) => (typeof strokeGroups !== 'undefined' ? strokeGroups.length : frames.reduce((a, f) => a + f.strokeGroups.length, 0)) >= n",
                                 arg=want, timeout=6000)
        except Exception:
            pass
    pg.wait_for_timeout(450)       # its glide
    fr.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); if (typeof setTool === 'function') setTool('pen'); }")
    return fr


def draw(pg, fr, *lines, touch=True):
    pen = Pen(pg, fr, touch)
    for l in lines:
        pen.line(*l)
        pg.wait_for_timeout(90)


def go_on(fr):
    """Keep drawing, where the drawing is finished and says so."""
    fr.evaluate("() => { const b = [...document.querySelectorAll('button')].find(b => /keep drawing/i.test(b.textContent) && b.getClientRects().length); if (b) b.click(); }")
    fr.page.wait_for_timeout(350)


def away(pg):
    """The editor's own x."""
    for f in pg.frames:
        if "compose=1" in (f.url or "") and f.frame_element().is_visible():
            f.click("#composeCloseBtn")
            break
    pg.wait_for_timeout(500)


def make(pg, kind=None):
    pg.evaluate("() => [...document.querySelectorAll('[data-make]')].find(m => m.getClientRects().length).click()")
    pg.wait_for_function("() => document.getElementById('composeSheet').classList.contains('is-open')", timeout=6000)
    # (Up, and at rest: 450 ms of a busy runner was once not enough, and the tap after it was "outside of the viewport"; main after #1624.)
    pg.wait_for_function("() => { const s = document.querySelector('#composeSheet .make-sheet'); return s.getBoundingClientRect().top < innerHeight - 60 && s.getAnimations({ subtree: true }).every((a) => a.playState !== 'running'); }",
                         timeout=6000, polling=50)
    pg.wait_for_timeout(150)
    if kind:
        tap(pg, f"#composeSheet [data-compose-open={kind}]")


def cancel(pg):
    tap(pg, "#composeSheet [data-compose-cancel]")
    pg.wait_for_timeout(500)


def add_to_post(pg, fr):
    """Done, Add, Add to a post."""
    if fr.evaluate("() => typeof recording !== 'undefined' && !!recording"):
        fr.click("#recordBtn")
        pg.wait_for_timeout(300)
    fr.click("#postBtn")
    pg.wait_for_timeout(600)
    fr.evaluate("() => { const b = document.querySelector('#postAs:not([hidden]) button[data-as=post]'); if (b && !b.classList.contains('on')) b.click(); }")
    pg.wait_for_timeout(150)
    fr.click("#postSubmitBtn")
    pg.wait_for_function("() => !document.querySelector('[data-compose-draft]').hidden", timeout=15000)
    pg.wait_for_timeout(500)


def lose(pg, how="reload", settle=1500):
    """The page taken away: reloaded, or gone to another as a nudge tapped on a phone leaves it, and back."""
    pg.wait_for_timeout(settle)
    here = pg.url.replace(BASE, "")
    if how == "reload":
        pg.reload()
    else:
        pg.goto(BASE + "/activity")
        pg.wait_for_timeout(300)
        pg.goto(BASE + here)
    pg.wait_for_timeout(700)


def same(a, b):
    """The same lines, point for point: where, when, how wide, what colour."""
    return bool(a["lines"]) and a["lines"] == b["lines"] and a["pts"] == b["pts"] and a["shape"] == b["shape"]


def short(h):
    return {k: v for k, v in h.items() if k != "pts"}


def edit_post(pg, post):
    """Edit post, from the post's own page."""
    go(pg, "/p/" + post, wait=600)
    tap(pg, "[data-post-menu]")
    pg.wait_for_timeout(500)
    tap(pg, "[data-act=edit]")
    pg.wait_for_timeout(1300)


SAY = "[data-cm-new]"
DB_PEN = ".ans-draw[data-drawback]"

with sync_playwright() as p:
    b = p.chromium.launch()
    ana, ben, cyd = someone(b, "ana", "Ana Ruiz"), someone(b, "ben", "Ben Ode"), someone(b, "cyd", "Cyd Moss")
    for x, y in (("ana", ben), ("ben", ana), ("cyd", ben), ("ben", cyd)):
        y.api("POST", f"/@{x}/follow", {"following": True})
    POST = ana.api("POST", "/posts", {"words": "Ana draws", "payload": drawing()})[1]["post"]
    POST2 = ana.api("POST", "/posts", {"words": "Ana draws again", "payload": drawing(seed=5)})[1]["post"]
    FLIPPED = ana.api("POST", "/posts", {"words": "Ana flips", "payload": drawing(flip=True)})[1]["post"]

    # ------------------------------------------------------------------ 1
    if part(1, "the page lost, at every door"):
        letter = ana.api("POST", "/letters", {"to": "ben", "payload": drawing(seed=2)})[1] or {}
        doors = [
            ("Make’s Draw", "/", lambda pg: make(pg, "pad"), "skribl-pad", "reload", 0),
            ("Make’s Flip", "/", lambda pg: make(pg, "flip"), "/flip", "nudge", 0),
            ("a comment’s Draw", "/p/" + POST, lambda pg: (tap(pg, SAY), pg.wait_for_timeout(500), tap(pg, "[data-cm-open=pad]")), "skribl-pad", "nudge", 0),
            ("a letter", "/@ana", lambda pg: tap(pg, "[data-lt-write]"), "skribl-pad", "reload", 0),
            ("a letter written back", "/letters/@ana", lambda pg: tap(pg, "[data-lt-write-back]"), "skribl-pad", "nudge", 1),
            ("a draw-back", "/p/" + POST, lambda pg: tap(pg, DB_PEN), "skribl-pad", "reload", 1),
            ("a draw-back on a Flip", "/p/" + FLIPPED, lambda pg: tap(pg, DB_PEN), "/flip", "nudge", 1),
            ("your face", "/@ben", lambda pg: (tap(pg, "[data-face-sheet]"), pg.wait_for_timeout(500), tap(pg, "#faceSheet [data-face-open]")), "face=1", "reload", 0),
        ]
        ctx, pg = browser_as(b, ben)
        for name, at, opens, needle, how, under in doors:
            try:
                go(pg, at)
                opens(pg)
                fr = ready(pg, needle)
                draw(pg, fr, A, B)
                was = fr.evaluate(HELD)
                lose(pg, how)
                opens(pg)
                fr = ready(pg, needle, 2)
                now = fr.evaluate(HELD)
                undone = fr.evaluate("""() => { const n = () => typeof strokeGroups !== 'undefined' ? strokeGroups.length : frames.reduce((a, f) => a + f.strokeGroups.length, 0);
                  const b = document.getElementById(typeof strokeGroups !== 'undefined' ? 'undoBtn' : 'undo'); if (b) b.click(); return n(); }""")
                check(f"{name}: drawn on, the page gone ({'reloaded' if how == 'reload' else 'to another page, as a tapped nudge takes it'}), opened again:"
                      " both lines, every point where and when it was drawn" + (", theirs under the pen" if under else "")
                      + ", and Undo takes the last one out",
                      same(was, now) and bool(now["under"]) == bool(under) and undone == 1,
                      f"was {short(was)}; now {short(now)}; after Undo {undone}")
                away(pg)
            except Exception as exc:  # noqa: BLE001 -- a door that cannot be walked is a red row, never a stop
                check(f"{name}: walked", False, str(exc).splitlines()[0][:160])
        close_ctx(ctx, pg)

    # ------------------------------------------------------------------ 2
    if part(2, "the last line, a store that never answers, a tab that dies"):
        try:
            ctx, pg = browser_as(b, ben)
            go(pg, "/")
            make(pg, "pad")
            fr = ready(pg)
            draw(pg, fr, A, B, C)
            was = fr.evaluate(HELD)
            pg.evaluate("() => { location.href = '/activity'; }")      # as the pen lifts
            pg.wait_for_url("**/activity")
            go(pg, "/")
            make(pg, "pad")
            now = ready(pg, want=3).evaluate(HELD)
            check("the page taken as the pen lifts, before the editor would have saved itself: the last line is there too",
                  same(was, now) and now["lines"] == 3, f"was {short(was)}; now {short(now)}")
            close_ctx(ctx, pg)
            # The device's store never answers (WebKit has done it for a page's whole life): the note alone.
            ctx, pg = browser_as(b, ben, init="""(() => { const o = IDBFactory.prototype.open;
              IDBFactory.prototype.open = function (n) { if (n === 'skribl-drafts') return {}; return o.apply(this, arguments); }; })()""")
            go(pg, "/")
            make(pg, "pad")
            fr = ready(pg)
            draw(pg, fr, A, B)
            was = fr.evaluate(HELD)
            lose(pg, "reload", settle=200)
            t0 = time.time()
            make(pg, "pad")
            fr = ready(pg, want=2)
            took = time.time() - t0
            now = fr.evaluate(HELD)
            check("with a store that never answers, the going page's own note brings it back, and the Pad comes up as soon as ever",
                  same(was, now) and took < 6, f"was {short(was)}; now {short(now)}; {took:.1f}s")
            close_ctx(ctx, pg)
            # The tab dies with no word: nobody is told it is going, so nothing is written as it goes, and there is
            # only what was kept as it was drawn. (Page.crash, sent to a page, never answers the one who sent it.)
            ctx, pg = browser_as(b, ben, init="""['pagehide', 'visibilitychange', 'beforeunload', 'freeze'].forEach(t =>
              [window, document].forEach(w => w.addEventListener(t, e => e.stopImmediatePropagation(), true)));""")
            go(pg, "/p/" + POST2)
            tap(pg, DB_PEN)
            fr = ready(pg)
            draw(pg, fr, A, B)
            was = fr.evaluate(HELD)
            pg.wait_for_timeout(2200)
            pg.reload()
            pg.wait_for_timeout(700)
            tap(pg, DB_PEN)
            now = ready(pg, want=2).evaluate(HELD)
            check("the tab dead with no word (a phone putting the app away): what was drawn a moment before is there, theirs under it",
                  same(was, now) and now["under"], f"was {short(was)}; now {short(now)}")
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(2, exc)

    # ------------------------------------------------------------------ 3
    if part(3, "each its own"):
        try:
            ctx, pg = browser_as(b, ben)
            # The Pad's own page has a draft of its own.
            pg.goto(BASE + "/skribl-pad")
            pg.wait_for_function("() => !!(window.__skriblBoot && window.__skriblBoot.pad)")
            pg.wait_for_timeout(600)
            draw(pg, pg.main_frame, D)
            pg.wait_for_timeout(1600)
            own = pg.evaluate("() => (JSON.parse(localStorage.getItem('skribl_autosave_v1')) || {}).strokeGroups")
            go(pg, "/")
            make(pg, "pad")
            fr = ready(pg)
            first = fr.evaluate(HELD)["lines"]
            draw(pg, fr, A, B)
            go(pg, "/p/" + POST)
            tap(pg, SAY)
            pg.wait_for_timeout(500)
            tap(pg, "[data-cm-open=pad]")
            fr = ready(pg)
            on_post = fr.evaluate(HELD)["lines"]
            draw(pg, fr, C)
            go(pg, "/p/" + POST2)
            tap(pg, SAY)
            pg.wait_for_timeout(500)
            tap(pg, "[data-cm-open=pad]")
            on_other = ready(pg).evaluate(HELD)["lines"]
            go(pg, "/@ana")
            tap(pg, "[data-lt-write]")
            fr = ready(pg)
            draw(pg, fr, A, B, C, D)
            go(pg, "/@cyd")
            tap(pg, "[data-lt-write]")
            to_cyd = ready(pg).evaluate(HELD)["lines"]
            check("each door opens its own: Make’s, on a Pad with a draft of its own page’s, starts empty; a comment does not show"
                  " Make’s; another post’s comment not this one’s; a letter to Cyd not the one to Ana",
                  [first, on_post, on_other, to_cyd] == [0, 0, 0, 0], str([first, on_post, on_other, to_cyd]))
            back = {}
            for name, at, opens, n in (("make", "/", lambda: make(pg, "pad"), 2),
                                       ("comment", "/p/" + POST, lambda: (tap(pg, SAY), pg.wait_for_timeout(500), tap(pg, "[data-cm-open=pad]")), 1),
                                       ("letter", "/@ana", lambda: tap(pg, "[data-lt-write]"), 4)):
                go(pg, at)
                opens()
                back[name] = ready(pg, want=n).evaluate(HELD)["lines"]
            check("...and every one of them still has its own", back == {"make": 2, "comment": 1, "letter": 4}, str(back))
            pg.goto(BASE + "/skribl-pad")
            pg.wait_for_function("() => !!(window.__skriblBoot && window.__skriblBoot.pad)")
            pg.wait_for_timeout(900)
            still = pg.evaluate("() => strokeGroups.length")
            check("the Pad’s own page has its own drawing, untouched by any of it", own and len(own) == 1 and still == 1, f"{own}; now {still}")
            # Somebody else, on the same browser.
            ctx.clear_cookies()
            ctx.add_cookies([{k: v for k, v in c.items() if k in ("name", "value", "domain", "path", "httpOnly", "sameSite", "secure", "expires")}
                             for c in cyd.ctx.cookies(BASE)])
            go(pg, "/")
            make(pg, "pad")
            theirs = ready(pg).evaluate(HELD)["lines"]
            go(pg, "/@ana")
            check("another person signed in on the same browser sees none of it", theirs == 0, f"{theirs} line(s)")
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(3, exc)

    # ------------------------------------------------------------------ 4
    if part(4, "nothing goes while the page stays either"):
        try:
            back_on = "(id) => SocialComposer.drawBack({ id: id, first: 'Ana' })"
            ctx, pg = browser_as(b, ben)
            go(pg, "/")
            make(pg, "pad")
            fr = ready(pg)
            draw(pg, fr, A, B, C)
            was = fr.evaluate(HELD)
            away(pg)
            cancel(pg)
            pg.evaluate(back_on, POST)
            fr = ready(pg)
            hers = fr.evaluate(HELD)
            draw(pg, fr, D)
            away(pg)
            cancel(pg)
            make(pg)
            line = pg.evaluate("() => { const l = document.querySelector('[data-compose-backline]'); return l && !l.hidden ? l.textContent : ''; }")
            tap(pg, "#composeSheet [data-compose-open=pad]")
            now = ready(pg, want=3).evaluate(HELD)
            check("a drawing under way in Make, a draw-back made in between on the same page: Make’s Draw has its three lines again,"
                  " and is not still drawing back on her", hers["under"] and hers["lines"] == 0 and same(was, now) and not now["under"] and not line,
                  f"was {short(was)}; the draw-back {short(hers)}; now {short(now)}; the sheet says {line!r}")
            away(pg)
            cancel(pg)
            pg.evaluate(back_on, POST)
            one = ready(pg, want=1).evaluate(HELD)
            check("...and her draw-back has its one line, hers under it", one["lines"] == 1 and bool(one["under"]), str(short(one)))
            # Finished, put away, and its pen pressed again.
            go_on(next(f for f in pg.frames if "compose=1" in f.url and f.frame_element().is_visible()))
            fr = editor_frame(pg, "skribl-pad")
            draw(pg, fr, A)
            fr.click("#recordBtn")
            pg.wait_for_function("() => { const a = SocialComposer.attached(); return !!a; }", timeout=12000)
            pg.wait_for_timeout(500)
            pg.fill("#composeWords", "and the tide")
            pg.wait_for_timeout(600)
            cancel(pg)
            make(pg)
            mine = pg.evaluate(ATT)
            cancel(pg)
            pg.evaluate(back_on, POST)
            pg.wait_for_function("() => { const a = SocialComposer.attached(); return !!a; }", timeout=8000)
            pg.wait_for_timeout(400)
            again = pg.evaluate(ATT)
            check("a finished draw-back put away: Make is not holding it, and its own pen opens its sheet with it, its words too, ready to post",
                  mine["att"] is None and mine["words"] == "" and again["att"] == {"kind": "payload", "id": None}
                  and again["words"] == "and the tide" and again["shown"] and again["post"] == "Post draw-back", f"Make {mine}; the pen {again}")
            pg.reload()
            pg.wait_for_timeout(700)
            pg.evaluate(back_on, POST)
            pg.wait_for_function("() => { const a = SocialComposer.attached(); return !!a; }", timeout=8000)
            pg.wait_for_timeout(300)
            after = pg.evaluate(ATT)
            tap(pg, "#composeSheet [data-compose-edit]")
            on = ready(pg, want=2).evaluate(HELD)
            check("...and after a reload, Edit drawing with hers under it",
                  after["words"] == "and the tide" and after["shown"] and on["lines"] == 2 and bool(on["under"]), f"{after}; {short(on)}")
            close_ctx(ctx, pg)
            # What Make holds, whole, after a draw-back and after an art edit put away.
            art = ben.api("POST", "/posts", {"art": True, "title": "A small sun", "payload": drawing(seed=7)})[1]["post"]
            ctx, pg = browser_as(b, ben)
            go(pg, "/p/" + art)
            make(pg)
            pg.fill("#composeWords", "waiting in Make")
            tap(pg, "#composeSheet [data-compose-open=pad]")
            fr = ready(pg)
            draw(pg, fr, A, B)
            add_to_post(pg, fr)
            tap(pg, "#composeSheet [data-compose-edit]")
            fr = ready(pg)
            go_on(fr)
            draw(pg, fr, C)
            more = fr.evaluate(HELD)
            away(pg)
            tap(pg, "#composeSheet [data-compose-edit]")
            fr = ready(pg, want=3)
            kept = fr.evaluate(HELD)
            check("lines drawn after Add and put away with x are there at Edit drawing, not the drawing as it was added",
                  more["lines"] == 3 and same(more, kept), f"drew {short(more)}; back {short(kept)}")
            away(pg)
            cancel(pg)
            pg.evaluate(back_on, POST2)
            ready(pg)
            away(pg)
            cancel(pg)
            make(pg)
            after_back = pg.evaluate(ATT)
            cancel(pg)
            tap(pg, "[data-post-menu]")
            pg.wait_for_timeout(500)
            tap(pg, "[data-act=edit]")
            ready(pg, want=1)
            away(pg)
            make(pg)
            after_edit = pg.evaluate(ATT)
            want = {"words": "waiting in Make", "att": {"kind": "payload", "id": None}, "shown": True, "post": "Post"}
            check("what Make holds, its words and its drawing, is whole after a draw-back put away, and after an art edit put away",
                  after_back == want and after_edit == want, f"after the draw-back {after_back}; after the edit {after_edit}")
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(4, exc)

    # ------------------------------------------------------------------ 5
    if part(5, "let go: posted, sent, taken out, or started again"):
        try:
            ctx, pg = browser_as(b, ben)
            left = {}

            def reopened(name, at, opens, needle="skribl-pad"):
                go(pg, at)
                opens()
                left[name] = ready(pg, needle).evaluate(HELD)["lines"]
                away(pg)
            # posted
            go(pg, "/")
            make(pg, "pad")
            fr = ready(pg)
            draw(pg, fr, A, B)
            add_to_post(pg, fr)
            tap(pg, "#composeSheet [data-compose-post]")
            pg.wait_for_url(re.compile(r"/p/"), timeout=15000)
            reopened("posted", "/", lambda: make(pg, "pad"))
            cancel(pg)
            # posted as art, from the editor's own sheet
            make(pg, "pad")
            fr = ready(pg)
            draw(pg, fr, A)
            fr.click("#recordBtn")
            pg.wait_for_timeout(300)
            fr.click("#postBtn")
            pg.wait_for_timeout(700)
            fr.click("#postSubmitBtn")
            pg.wait_for_url(re.compile(r"/p/"), timeout=15000)
            reopened("art", "/", lambda: make(pg, "pad"))
            # taken out
            draw(pg, (make(pg, "pad"), ready(pg))[1], A, B) if pg.evaluate("() => document.getElementById('composeSheet').hidden") else None
            if not pg.evaluate("() => document.getElementById('composeSheet').hidden"):
                tap(pg, "#composeSheet [data-compose-open=pad]")
                draw(pg, ready(pg), A, B)
            fr = editor_frame(pg, "skribl-pad")
            add_to_post(pg, fr)
            tap(pg, "#composeSheet [data-compose-remove]")
            pg.wait_for_timeout(500)
            cancel(pg)
            reopened("removed", "/", lambda: make(pg, "pad"))
            # New, in the Pad
            go(pg, "/")
            make(pg, "pad")
            fr = ready(pg)
            draw(pg, fr, A, B)
            pg.wait_for_timeout(1500)
            fr.evaluate("() => resetAll()")
            pg.wait_for_timeout(1500)
            reopened("started again", "/", lambda: make(pg, "pad"))
            # a comment
            say_it = lambda: (tap(pg, SAY), pg.wait_for_timeout(500), tap(pg, "[data-cm-open=pad]"))  # noqa: E731
            go(pg, "/p/" + POST)
            say_it()
            fr = ready(pg)
            draw(pg, fr, A)
            fr.click("#recordBtn")
            pg.wait_for_function("() => !document.querySelector('[data-cm-draft]').hidden", timeout=12000)
            pg.wait_for_timeout(500)
            pg.evaluate("() => document.querySelector('[data-cm-post]').click()")
            pg.wait_for_function("() => document.querySelector('[data-cm-draft]').hidden", timeout=15000)
            pg.wait_for_timeout(600)
            reopened("commented", "/p/" + POST, say_it)
            # a letter
            go(pg, "/@ana")
            tap(pg, "[data-lt-write]")
            fr = ready(pg)
            draw(pg, fr, A, B)
            fr.click("#recordBtn")
            pg.wait_for_timeout(400)
            fr.click("#postBtn")
            pg.wait_for_timeout(700)
            fr.click("#postSubmitBtn")
            pg.wait_for_url(re.compile(r"/letters/@ana"), timeout=15000)
            reopened("sent", "/@ana", lambda: tap(pg, "[data-lt-write]"))
            check("posted, posted as art, taken out with Remove, started again, commented, sent: opened again, each is empty",
                  left == {k: 0 for k in ("posted", "art", "removed", "started again", "commented", "sent")}, str(left))
            notes, stored = pg.evaluate(NOTES), None
            pg.wait_for_timeout(4500)     # the sweep, once an editor has been up a few seconds
            stored = pg.evaluate(STORE)
            check("...and nothing of them is left on the device, no note and nothing in the store", notes == [] and stored == [], f"notes {notes}; stored {stored}")
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(5, exc)

    # ------------------------------------------------------------------ 6
    if part(6, "whole: a photo, a song, an undone line, a long one"):
        try:
            import io
            import struct
            import wave
            from PIL import Image
            pic = io.BytesIO()
            Image.effect_noise((420, 300), 60).convert("RGB").save(pic, "PNG")
            snd = io.BytesIO()
            with wave.open(snd, "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(22050)
                w.writeframes(b"".join(struct.pack("<h", int(9000 * math.sin(i / 9.0))) for i in range(22050 * 4)))
            files = {"photo": {"name": "harbour.png", "mimeType": "image/png", "buffer": pic.getvalue()},
                     "song": {"name": "tide.wav", "mimeType": "audio/wav", "buffer": snd.getvalue()}}
            ctx, pg = browser_as(b, ben)
            for kind, needle, photo, song in (("pad", "skribl-pad", "#photoInput", "#musicInput"), ("flip", "/flip", "#imageInput", "#musicInput")):
                go(pg, "/")
                make(pg, kind)
                fr = ready(pg, needle)
                fr.set_input_files(photo, files["photo"])
                fr.set_input_files(song, files["song"])
                pg.wait_for_timeout(1500)
                draw(pg, fr, A, B, C)
                fr.evaluate("() => document.getElementById(typeof strokeGroups !== 'undefined' ? 'undoBtn' : 'undo').click()")
                pg.wait_for_timeout(300)
                was = fr.evaluate(HELD)
                lose(pg, "nudge", settle=2600)
                make(pg, kind)
                fr = ready(pg, needle, 2)
                pg.wait_for_timeout(900)
                now = fr.evaluate(HELD)
                redo = fr.evaluate("() => { document.getElementById('redoBtn').click(); return strokeGroups.length; }") if kind == "pad" else 3
                check(f"{'the Pad' if kind == 'pad' else 'Flip'}: its photo and its song come back with it, by name and byte for byte"
                      + (", and the line that was undone can still be redone" if kind == "pad" else ""),
                      same(was, now) and was["photo"] == now["photo"] != "" and was["song"] == now["song"] != "" and redo == 3,
                      f"was {short(was)}; now {short(now)}; redone {redo}")
                away(pg)
            # A long one: past the packing's threshold.
            LONG = """(n) => { const pad = typeof strokeGroups !== 'undefined', W = pad ? authoredW : CW, H = pad ? authoredH : CH, all = [], g = [];
              for (let k = 0; k < n / 400; k++) { for (let i = 0; i < 400; i++) all.push(Object.assign({ x: W * (0.1 + 0.8 * i / 400), y: H * (0.5 + 0.4 * Math.sin(k / 7 + i / 40)), color: '#7c5cff', size: 3, t: (k * 400 + i) * 9 }, i ? {} : { start: true })); g.push(400); }
              if (pad) { strokes = all; strokeGroups = g; hasContent = true; recorded = true; finishedRecording = true; preRecordSnapshot = null; updateEmptyHint(); scheduleAutosave(); }
              else { frames[0].strokes = all; frames[0].strokeGroups = g; render(); scheduleSave(); } }"""
            for kind, needle in (("pad", "skribl-pad"), ("flip", "/flip")):
                ctx2, pg2 = browser_as(b, ben, screen="desk")
                go(pg2, "/")
                make(pg2, kind)
                fr = ready(pg2, needle)
                fr.evaluate(LONG, 24000)
                pg2.wait_for_timeout(2600)
                was = fr.evaluate(HELD)
                size = fr.evaluate("""() => new Promise(res => { const r = indexedDB.open('skribl-drafts'); r.onsuccess = () => {
                  const q = r.result.transaction('media').objectStore('media').getAll(); q.onsuccess = () => res(Math.max(...q.result.map(v => (v && v.text || '').length))); }; })""")
                lose(pg2, "reload", settle=300)
                make(pg2, kind)
                now = ready(pg2, needle, 60).evaluate(HELD)
                check(f"{'the Pad' if kind == 'pad' else 'Flip'}: 24,000 points come back, every one, kept packed (a sixth of their plain size, or less)",
                      same(was, now) and now["lines"] == 60 and size < 260000, f"was {short(was)}; now {short(now)}; {size} characters")
                close_ctx(ctx2, pg2)
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(6, exc)

    # ------------------------------------------------------------------ 7
    if part(7, "what is typed is kept too"):
        try:
            mine = ben.api("POST", "/posts", {"words": "Ben says", "payload": drawing(seed=4)})[1]["post"]
            ctx, pg = browser_as(b, ben)
            go(pg, "/p/" + POST)
            tap(pg, SAY)
            pg.wait_for_timeout(500)
            pg.fill("#cmWords", "this, but mine")
            tap(pg, "[data-cm-open=pad]")
            fr = ready(pg)
            draw(pg, fr, A, B)
            fr.click("#recordBtn")
            pg.wait_for_function("() => !document.querySelector('[data-cm-draft]').hidden", timeout=12000)
            lose(pg, "nudge", settle=700)
            shut = pg.evaluate("() => { const s = document.getElementById('commentBoxSheet'); return !s || s.hidden; }")
            tap(pg, SAY)
            pg.wait_for_timeout(600)
            box = pg.evaluate("() => ({ words: document.getElementById('cmWords').value, drawing: !document.querySelector('[data-cm-draft]').hidden })")
            tap(pg, "[data-cm-edit]")
            on = ready(pg, want=2).evaluate(HELD)
            away(pg)
            go(pg, "/p/" + POST2)
            tap(pg, SAY)
            pg.wait_for_timeout(600)
            other = pg.evaluate("() => ({ words: document.getElementById('cmWords').value, drawing: !document.querySelector('[data-cm-draft]').hidden })")
            check("a comment half written: the page gone, its box is still shut, and opened has its words and its finished drawing, Edit opening"
                  " the drawing; another post’s box has neither",
                  shut and box == {"words": "this, but mine", "drawing": True} and on["lines"] == 2 and other == {"words": "", "drawing": False},
                  f"shut {shut}; {box}; Edit {short(on)}; the other {other}")
            go(pg, "/p/" + POST)
            tap(pg, SAY)
            pg.wait_for_timeout(500)
            pg.evaluate("() => document.querySelector('[data-cm-post]').click()")
            pg.wait_for_function("() => document.querySelector('[data-cm-draft]').hidden && !document.getElementById('cmWords').value", timeout=15000)
            lose(pg, "reload", settle=300)
            tap(pg, SAY)
            pg.wait_for_timeout(500)
            gone = pg.evaluate("() => ({ words: document.getElementById('cmWords').value, drawing: !document.querySelector('[data-cm-draft]').hidden })")
            check("...posted, the box is empty, after a reload too", gone == {"words": "", "drawing": False}, str(gone))
            # Edit post's words.
            edit_post(pg, mine)
            pg.fill("#composeWords", "Ben says, with a second thought")
            lose(pg, "reload", settle=700)
            make(pg)
            clear = pg.evaluate("() => document.getElementById('composeWords').value")
            cancel(pg)
            edit_post(pg, mine)
            words = pg.evaluate("() => document.getElementById('composeWords').value")
            cancel(pg)
            edit_post(pg, mine)
            dropped = pg.evaluate("() => document.getElementById('composeWords').value")
            check("Edit post’s changed words: the page gone, they are there at the next Edit post on it and not in Make; put away unsaved, the post’s own",
                  clear == "" and words == "Ben says, with a second thought" and dropped == "Ben says", f"Make {clear!r}; {words!r}; after Cancel {dropped!r}")
            # Edit profile.
            go(pg, "/you/edit")
            pg.fill("#editBio", "I draw small suns.")
            lose(pg, "nudge", settle=600)
            bio = pg.input_value("#editBio")
            tap(pg, "form[data-edit-profile] a.btn")
            pg.wait_for_url(re.compile(r"/@ben"))
            go(pg, "/you/edit")
            cancelled = pg.input_value("#editBio")
            pg.fill("#editBio", "I draw small suns.")
            pg.wait_for_timeout(600)
            db("update social_people set bio = ? where handle = ?", ("Changed on the computer.", "ben"))
            go(pg, "/activity")
            go(pg, "/you/edit")
            since = pg.input_value("#editBio")
            check("Edit profile: what was typed is in its fields again; not after Cancel, and never over a profile changed since",
                  bio == "I draw small suns." and cancelled == "" and since == "Changed on the computer.", f"{bio!r}; after Cancel {cancelled!r}; changed since {since!r}")
            db("update social_people set bio = '' where handle = ?", ("ben",))
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(7, exc)

    # ------------------------------------------------------------------ 8
    if part(8, "a saved draft opened in a post"):
        try:
            did = ben.draft("Harbour at night", n=40, seed=3)
            ctx, pg = browser_as(b, ben)

            def open_draft():
                go(pg, "/")
                make(pg)
                tap(pg, "#composeSheet [data-compose-yours]")
                pg.wait_for_selector(f'[data-pick-draft="{did}"]', timeout=8000)
                pg.wait_for_timeout(300)
                tap(pg, f'[data-pick-draft="{did}"]')
            open_draft()
            fr = ready(pg, want=1)
            go_on(fr)
            draw(pg, fr, C, D)
            was = fr.evaluate(HELD)
            lose(pg, "reload")
            open_draft()
            fr = ready(pg, want=3)
            now = fr.evaluate(HELD)
            still = fr.evaluate("() => SkriblSavedDrafts.current()")
            check("drawn on, the page gone, and picked again: the draft with what was drawn on it, and still that draft (a save updates it)",
                  was["lines"] == 3 and same(was, now) and still == did, f"was {short(was)}; now {short(now)}; it is {still}, the draft {did}")
            # Saved again from another device meanwhile.
            changed = ben.pg.evaluate("""async ([id, payload]) => { await fetch('/api/drafts', { credentials: 'same-origin' });
              const tok = (document.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || '';
              const r = await fetch('/api/drafts/' + id, { method: 'PUT', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': decodeURIComponent(tok) },
                body: JSON.stringify({ kind: 'pad', title: 'Harbour at night', payload }) }); return r.status; }""", [did, drawing(n=60, seed=11)])
            pg.reload()
            pg.wait_for_timeout(600)
            open_draft()
            fr = ready(pg, want=1)
            pg.wait_for_timeout(400)
            fresh = fr.evaluate(HELD)
            check("changed on the account since, it opens as it is now, never under what was drawn on the one before",
                  changed == 200 and fresh["lines"] == 1 and len(fresh["pts"][0]) == 60, f"the save {changed}; {short(fresh)}, {len(fresh['pts'][0])} points")
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(8, exc)

    # ------------------------------------------------------------------ 9
    if part(9, "it rises quiet"):
        # On every frame from the tap: the most the empty canvas's words were seen at, and every size the canvas was, against the size it ends at.
        RISE = """([id, sel, ms]) => new Promise(res => { const w = document.getElementById(id), seen = []; const t0 = performance.now();
          document.querySelector(sel).click();
          (function f() { const t = performance.now() - t0; try { const d = w.querySelector('iframe').contentDocument;
              const h = d && (d.getElementById('canvasEmptyHint') || d.getElementById('flipEmptyHint')), c = d && (d.getElementById('canvas') || d.getElementById('pad'));
              if (d && d.documentElement.classList.contains('skribl-fit') && c) { const r = c.getBoundingClientRect(); let o = 0;
                if (h && h.getClientRects().length) { o = 1; for (let e = h; e && e.nodeType === 1; e = e.parentElement) o *= +d.defaultView.getComputedStyle(e).opacity; }
                seen.push([Math.round(t), Math.round(o * 100) / 100, Math.round(r.width), Math.round(r.height)]); } } catch (e) {}
            if (t < ms) requestAnimationFrame(f); else res(seen); })(); })"""
        try:
            for screen in ("phone", "desk"):
                for kind, needle, box in (("pad", "skribl-pad", "composePad"), ("flip", "/flip", "composeFlip")):
                    ctx, pg = browser_as(b, ben, screen=screen)
                    go(pg, "/")
                    make(pg)
                    bare = pg.evaluate(RISE, [box, f"#composeSheet [data-compose-open={kind}]", 2600])
                    fr = ready(pg, needle)
                    fr.evaluate("() => { const s = SkriblCanvasSizes.byId('square'); if (typeof strokeGroups !== 'undefined') { establishEditorCanvas(s.w, s.h); layoutEditorCanvas(); }"
                                " else { applyCanvasSize(s.w, s.h, { silent: true }); sizeStage(); buildStrip(); render(); } }")
                    pg.wait_for_timeout(300)
                    draw(pg, fr, A, B, touch=screen == "phone")
                    lose(pg, "reload")
                    make(pg)
                    full = pg.evaluate(RISE, [box, f"#composeSheet [data-compose-open={kind}]", 2600])
                    end = full[-1][2:] if full else None
                    moved = [s for s in full if s[2:] != end]
                    words = max([s[1] for s in full] or [9])
                    check(f"{'the Pad' if kind == 'pad' else 'Flip'} on a {screen}: a square drawing on its way in, the empty canvas’s words are never seen and"
                          " the canvas is its own shape on every frame; with none, the words show as they always did",
                          len(full) > 20 and words == 0 and not moved and end and abs(end[0] - end[1]) <= 6 and max([s[1] for s in bare] or [0]) > 0.9,
                          f"{len(full)} frames; the words at most {words}; sizes {sorted(set(tuple(s[2:]) for s in full))}; with none {max([s[1] for s in bare] or [0])}")
                    close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(9, exc)

    # ------------------------------------------------------------------ 10
    if part(10, "a shelf that is slow or never answers, and no network"):
        try:
            sheet = "() => document.getElementById('composeSheet').classList.contains('is-open')"
            mine = ben.api("POST", "/posts", {"words": "Ben said this"})[1]["post"]
            # Never answers, for the page's whole life: no door waits on it for good.
            ctx, pg = browser_as(b, ben, init="""(() => { const o = IDBFactory.prototype.open;
              IDBFactory.prototype.open = function (n) { if (n === 'blooby-compose') return {}; return o.apply(this, arguments); }; })()""")
            go(pg, "/p/" + mine, wait=300)
            tap(pg, "[data-post-menu]")
            pg.wait_for_timeout(650)
            t0 = time.time()
            press(pg, "[data-act=edit]")
            pg.wait_for_function("() => document.getElementById('composeWords').value === 'Ben said this'", timeout=6000)
            edited = time.time() - t0
            pg.wait_for_timeout(500)       # its rise
            cancel(pg)
            go(pg, "/p/" + POST, wait=300)
            t0 = time.time()
            tap(pg, DB_PEN)
            fr = ready(pg)
            backed = time.time() - t0
            under = fr.evaluate(HELD)["under"]
            away(pg)
            cancel(pg)
            t0 = time.time()
            make(pg)
            made = time.time() - t0
            check("a shelf that never answers: Edit post opens with its words, a draw-back with theirs under the pen, and Make, each in a moment",
                  edited < 4 and backed < 8 and made < 3 and bool(under) and pg.evaluate(sheet), f"Edit post {edited:.1f}s; a draw-back {backed:.1f}s; Make {made:.1f}s")
            close_ctx(ctx, pg)
            # Answers late (two and a half seconds): what is typed meanwhile and what was kept are both there, then and after.
            ctx, pg = browser_as(b, ben, init="""(() => { const g = IDBObjectStore.prototype.get;
              IDBObjectStore.prototype.get = function () { const r = g.apply(this, arguments);
                if (this.name !== 'kept' || !sessionStorage.getItem('slow')) return r;
                const late = {}; r.onsuccess = () => setTimeout(() => { late.result = r.result; if (late.onsuccess) late.onsuccess(); }, 2500); return late; }; })()""")
            go(pg, "/")
            make(pg)
            pg.fill("#composeWords", "kept words")
            tap(pg, "#composeSheet [data-compose-open=pad]")
            fr = ready(pg)
            draw(pg, fr, A, B)
            add_to_post(pg, fr)
            lose(pg, "reload", settle=800)
            pg.evaluate("() => sessionStorage.setItem('slow', '1')")
            pg.reload()
            pg.wait_for_timeout(200)
            make(pg)
            before = pg.evaluate(ATT)
            pg.locator("#composeWords").press_sequentially("typed meanwhile", delay=20)
            pg.wait_for_timeout(3000)
            both = pg.evaluate(ATT)
            pg.evaluate("() => sessionStorage.removeItem('slow')")
            lose(pg, "reload", settle=900)
            make(pg)
            after = pg.evaluate(ATT)
            check("a shelf that answers late: what was typed meanwhile stays, what was kept comes in over it, and both are there after a reload",
                  before["words"] == "" and both["words"] == "kept words\ntyped meanwhile" and both["shown"] and after["words"] == both["words"] and after["shown"],
                  f"at first {before}; then {both}; after a reload {after}")
            close_ctx(ctx, pg)
            # No network: theirs cannot be fetched, and what was made of it is there all the same, and still there after.
            ctx, pg = browser_as(b, cyd)
            go(pg, "/p/" + POST)
            tap(pg, DB_PEN)
            fr = ready(pg)
            draw(pg, fr, A, B)
            fr.click("#recordBtn")
            pg.wait_for_function("() => !!SocialComposer.attached()", timeout=12000)
            pg.wait_for_timeout(700)
            pg.fill("#composeWords", "and the gulls")
            lose(pg, "reload", settle=900)
            pg.route("**/drawback", lambda r: r.abort())
            tap(pg, DB_PEN)
            pg.wait_for_function("() => !!SocialComposer.attached()", timeout=8000)
            pg.wait_for_timeout(600)
            off = pg.evaluate(ATT)
            said = pg.evaluate("() => { const s = document.querySelector('#composeSheet [data-compose-say]'); return s ? s.textContent.trim() : null; }")
            pg.unroute("**/drawback")
            lose(pg, "reload", settle=900)
            tap(pg, DB_PEN)
            pg.wait_for_function("() => !!SocialComposer.attached()", timeout=8000)
            pg.wait_for_timeout(400)
            on = pg.evaluate(ATT)
            check("no network at a finished draw-back’s pen: the sheet has it and its words and says why; with the network again, still there",
                  off["shown"] and off["words"] == "and the gulls" and bool(said) and on["shown"] and on["words"] == "and the gulls", f"off {off}, saying {said!r}; on {on}")
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(10, exc)

    # ------------------------------------------------------------------ 12
    if part(12, "two tabs of one door"):
        ASKS = re.compile(r"^Another drawing is waiting, from a different tab at \d{1,2}:\d{2}\s?[AP]M\.$")
        LINE = """() => { const b = document.querySelector('.othertab');
          return b && !b.hidden && b.getClientRects().length ? b.querySelector('.othertab-words').textContent : ''; }"""
        TOAST = """() => [...document.querySelectorAll('.toast, .chip')].filter(e => e.getClientRects().length).map(e => e.textContent.trim()).join(' | ')"""
        # A draft on the account whose name begins so: how many there are in all, and its points as HELD spells them.
        DRAFT = """async (title) => { const r = (v) => Math.round(v * 100) / 100;
          const l = ((await (await fetch('/api/drafts', { credentials: 'same-origin' })).json()).items) || [];
          const d = l.find(x => (x.title || '').indexOf(title) === 0);
          if (!d) return { n: l.length, titles: l.map(x => x.title) };
          const g = await (await fetch('/api/drafts/' + d.id, { credentials: 'same-origin' })).json();
          const p = typeof g.payload === 'string' ? JSON.parse(g.payload) : g.payload;
          return { n: l.length, title: d.title, kind: d.kind, pts: (p.frames || []).map(f => (f.strokes || []).map(q =>
            [r(q.x), r(q.y), Math.round(q.t || 0), r(q.size), q.color, !!q.start])) }; }"""
        KEPT = """() => Object.keys(localStorage).filter(k => k.indexOf('skribl_kept:') === 0).sort().map(k => {
          const n = JSON.parse(localStorage.getItem(k)); return k.slice(12).replace(/^.*\\/(pad|flip)/, '$1').replace(/~.*$/, '~') + (n.h ? ' handed' : ''); })"""

        def two(kind="pad", needle="skribl-pad", first=(A,), second=(C,)):
            """Make's door open in two tabs on an empty canvas; then a line in the first, and one in the second."""
            ctx, pa = browser_as(b, ben)
            pb = ctx.new_page()
            pb.on("pageerror", lambda e: ERRS.append(f"second tab pageerror: {e}"))
            for pg in (pa, pb):
                go(pg, "/")
                make(pg, kind)
                ready(pg, needle)
            fa, fb = editor_frame(pa, needle), editor_frame(pb, needle)
            pa.bring_to_front()
            draw(pa, fa, *first)
            pa.wait_for_timeout(1500)
            pb.bring_to_front()
            draw(pb, fb, *second)
            pb.wait_for_timeout(1500)
            return ctx, pa, pb, fa, fb

        def door(ctx, kind="pad", needle="skribl-pad", want=1):
            """A new tab, and Make's door opened in it."""
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: ERRS.append(f"a later tab pageerror: {e}"))
            go(pg, "/")
            make(pg, kind)
            fr = ready(pg, needle, want)
            pg.wait_for_timeout(900)          # the roll call, and the line
            return pg, fr

        # ---- both kept, the other offered; never while its tab is open; Keep for later
        try:
            ctx, pa, pb, fa, fb = two()
            one, other = fa.evaluate(HELD), fb.evaluate(HELD)
            pc, fc = door(ctx)
            check("Make’s Draw open in two tabs, a line in each: a third tab opened while both are still open comes up on the"
                  " door’s own drawing (the first tab’s) and is asked nothing, an open tab’s drawing being its own",
                  same(one, fc.evaluate(HELD)) and not fc.evaluate(LINE), f"third {short(fc.evaluate(HELD))}; line {fc.evaluate(LINE)!r}")
            for pg in (pc, pa, pb):
                pg.close()
            pd, fd = door(ctx)
            now, said = fd.evaluate(HELD), fd.evaluate(LINE)
            check("both tabs gone and the door opened again: the first tab’s line is on the canvas, every point where and when"
                  " it was drawn, and the second tab’s is offered in the Pad’s own words, with when it was left",
                  same(one, now) and bool(ASKS.match(said)), f"first {short(one)}; now {short(now)}; line {said!r}")
            n0 = fd.evaluate(DRAFT, "From another tab")["n"]
            fd.click(".othertab-later")
            pd.wait_for_timeout(2200)
            d = fd.evaluate(DRAFT, "From another tab")
            check("Keep for later: the second tab’s drawing is in Drafts point for point, named for where it came from, and"
                  " the toast says so; the line goes and the canvas is as it was",
                  d.get("pts") == other["pts"] and d["n"] == n0 + 1 and "Kept in your drafts" in fd.evaluate(TOAST)
                  and not fd.evaluate(LINE) and same(one, fd.evaluate(HELD)),
                  f"draft {d.get('title')!r} {len((d.get('pts') or [[]])[0])} points of {len(other['pts'][0])}; drafts {n0} -> {d['n']};"
                  f" toast {fd.evaluate(TOAST)!r}; line {fd.evaluate(LINE)!r}")
            lose(pd)
            make(pd, "pad")
            fd = ready(pd, want=1)
            pd.wait_for_timeout(900)
            check("...and the door opened once more asks nothing: it was offered once, and is in Drafts",
                  same(one, fd.evaluate(HELD)) and not fd.evaluate(LINE) and pd.evaluate(KEPT) == ["pad"],
                  f"line {fd.evaluate(LINE)!r}; kept {pd.evaluate(KEPT)}")
            close_ctx(ctx, pd)
        except Exception as exc:  # noqa: BLE001
            stopped(12, exc)

        # ---- Open it: what is on the canvas goes to Drafts first, and the other is on the canvas whole
        try:
            ctx, pa, pb, fa, fb = two(first=(A, B), second=(C, D))
            one, other = fa.evaluate(HELD), fb.evaluate(HELD)
            pa.close()
            pb.close()
            pd, fd = door(ctx, want=2)
            n0 = fd.evaluate(DRAFT, "\x00")["n"]
            fd.click(".othertab-open")
            pd.wait_for_timeout(2600)
            now, toast = fd.evaluate(HELD), fd.evaluate(TOAST)
            was = fd.evaluate("""async (n) => { const l = ((await (await fetch('/api/drafts', { credentials: 'same-origin' })).json()).items) || []; return l.length - n; }""", n0)
            check("Open it: the second tab’s two lines are on the canvas, every point where and when it was drawn; the drawing"
                  " that was open is in Drafts first, and the toast says where it went; the line is gone",
                  same(other, now) and was == 1 and "The drawing you had open is in Drafts" in toast and not fd.evaluate(LINE),
                  f"second {short(other)}; now {short(now)}; drafts +{was}; toast {toast!r}")
            lose(pd)
            make(pd, "pad")
            fd = ready(pd, want=2)
            pd.wait_for_timeout(900)
            check("...and after the page is lost the door opens on the one that was opened, with nothing more to ask and one"
                  " drawing kept for the door",
                  same(other, fd.evaluate(HELD)) and not fd.evaluate(LINE) and pd.evaluate(KEPT) == ["pad"],
                  f"now {short(fd.evaluate(HELD))}; line {fd.evaluate(LINE)!r}; kept {pd.evaluate(KEPT)}")
            close_ctx(ctx, pd)
        except Exception as exc:  # noqa: BLE001
            stopped(12, exc)

        # ---- Open it with Drafts out of reach: opened all the same, and what was on the canvas waits in its place
        try:
            ctx, pa, pb, fa, fb = two(first=(A, B), second=(C,))
            one, other = fa.evaluate(HELD), fb.evaluate(HELD)
            pa.close()
            pb.close()
            pd, fd = door(ctx, want=2)
            ctx.route("**/api/drafts", lambda r: r.abort() if r.request.method == "POST" else r.continue_())
            fd.click(".othertab-open")
            pd.wait_for_timeout(2600)
            now, toast, kept = fd.evaluate(HELD), fd.evaluate(TOAST), pd.evaluate(KEPT)
            ctx.unroute("**/api/drafts")
            pd.close()
            pe, fe = door(ctx, want=2)
            back, said = fe.evaluate(HELD), fe.evaluate(LINE)
            check("Open it with Drafts out of reach (no network): the second tab’s line is on the canvas all the same, nothing"
                  " says the other is in Drafts, and the two lines that were on the canvas wait where they were kept: that page"
                  " gone, the door opens on them and offers the one that was opened",
                  same(other, now) and "in Drafts" not in toast and kept == ["pad", "pad~"] and same(one, back) and bool(ASKS.match(said)),
                  f"opened {short(now)}; toast {toast!r}; kept {kept}; the door after {short(back)}; line {said!r}")
            close_ctx(ctx, pe)
        except Exception as exc:  # noqa: BLE001
            stopped(12, exc)

        # ---- posted from one tab: its own drawing is let go, never the other tab's
        try:
            ctx, pa, pb, fa, fb = two()
            one = fa.evaluate(HELD)
            add_to_post(pb, fb)                     # the second tab's, which waits beside the door
            handed = pb.evaluate(KEPT)
            tap(pb, "#composeSheet [data-compose-post]")
            pb.wait_for_url(re.compile(r"/p/"), timeout=15000)
            left = pb.evaluate(KEPT)
            pa.close()
            pb.close()
            pd, fd = door(ctx)
            check("the second tab’s drawing added to a post and posted: what it kept is let go, the first tab’s is still the"
                  " door’s, and the door opens on it with nothing to ask (the posted one is never offered)",
                  handed == ["pad", "pad~ handed"] and left == ["pad"] and same(one, fd.evaluate(HELD)) and not fd.evaluate(LINE),
                  f"kept as added {handed}; after the post {left}; now {short(fd.evaluate(HELD))}; line {fd.evaluate(LINE)!r}")
            close_ctx(ctx, pd)
            # ...and from the first tab, which holds the door: the second's goes on waiting
            ctx, pa, pb, fa, fb = two()
            other = fb.evaluate(HELD)
            add_to_post(pa, fa)
            tap(pa, "#composeSheet [data-compose-post]")
            pa.wait_for_url(re.compile(r"/p/"), timeout=15000)
            left = pa.evaluate(KEPT)
            pa.close()
            pb.close()
            pd, fd = door(ctx, want=None)
            said = fd.evaluate(LINE)
            check("the first tab’s posted instead: the door is empty again, and the second tab’s still waits and is offered",
                  left == ["pad~"] and not fd.evaluate(HELD)["lines"] and bool(ASKS.match(said)),
                  f"after the post {left}; canvas {short(fd.evaluate(HELD))}; line {said!r}")
            fd.click(".othertab-open")
            pd.wait_for_timeout(2400)
            check("...Open it on an empty canvas lays it in, point for point, and files nothing in Drafts",
                  same(other, fd.evaluate(HELD)) and "is in Drafts" not in fd.evaluate(TOAST),
                  f"now {short(fd.evaluate(HELD))}; toast {fd.evaluate(TOAST)!r}")
            close_ctx(ctx, pd)
        except Exception as exc:  # noqa: BLE001
            stopped(12, exc)

        # ---- the two tabs taking turns: a post never lets go of more than its own, nor of less
        try:
            POSTS = "#composeSheet [data-compose-post]"
            ctx, pa, pb, fa, fb = two()
            fb.click("#recordBtn")                                  # the second tab's is finished, and written where it waits
            pb.wait_for_timeout(1500)
            pa.bring_to_front()
            add_to_post(pa, fa)
            tap(pa, POSTS)
            pa.wait_for_url(re.compile(r"/p/"), timeout=15000)       # the first tab's: the door is free again
            pb.bring_to_front()
            add_to_post(pb, fb)                                     # the second's, still where it waited: nothing new to write
            tap(pb, POSTS)
            pb.wait_for_url(re.compile(r"/p/"), timeout=15000)
            left = pb.evaluate(KEPT)
            pa.close()
            pb.close()
            pd, fd = door(ctx, want=None)
            check("both tabs’ drawings posted, the first tab’s and then the second’s: nothing is kept for the door, which opens"
                  " empty and asks nothing (a posted drawing is never offered as one that waits)",
                  left == [] and not fd.evaluate(HELD)["lines"] and not fd.evaluate(LINE),
                  f"kept after both {left}; canvas {short(fd.evaluate(HELD))}; line {fd.evaluate(LINE)!r}")
            close_ctx(ctx, pd)
            ctx, pa, pb, fa, fb = two()
            fb.click("#recordBtn")
            pb.wait_for_timeout(1500)
            pa.bring_to_front()
            add_to_post(pa, fa)
            tap(pa, POSTS)
            pa.wait_for_url(re.compile(r"/p/"), timeout=15000)
            pb.bring_to_front()
            fb.click("#postBtn")                    # as art, from the editor's own sheet: never handed to Make
            pb.wait_for_timeout(700)
            fb.click("#postSubmitBtn")
            pb.wait_for_url(re.compile(r"/p/"), timeout=15000)
            check("...and the second tab’s posted as art from the editor’s own sheet instead, never handed to Make: let go"
                  " just the same, from where it waited",
                  pb.evaluate(KEPT) == [], f"kept after both {pb.evaluate(KEPT)}")
            pa.close()
            pb.close()
            close_ctx(ctx, ctx.new_page())
            # the second tab opened on the first tab's drawing and drew on; then the first posts its own, older one
            ctx, pa = browser_as(b, ben)
            go(pa, "/")
            make(pa, "pad")
            fa = ready(pa)
            draw(pa, fa, A)
            fa.click("#recordBtn")                  # finished, and written: adding it later writes nothing new
            pa.wait_for_timeout(1500)
            pb = ctx.new_page()
            go(pb, "/")
            make(pb, "pad")
            fb = ready(pb, want=1)
            go_on(fb)
            draw(pb, fb, C)
            pb.wait_for_timeout(1500)
            both = fb.evaluate(HELD)
            pa.bring_to_front()
            add_to_post(pa, fa)
            tap(pa, POSTS)
            pa.wait_for_url(re.compile(r"/p/"), timeout=15000)
            left = pa.evaluate(KEPT)
            pa.close()
            pb.close()
            pd, fd = door(ctx, want=2)
            check("the second tab opened on the first tab’s line and drew another; the first tab then posted its own, older"
                  " drawing: the second tab’s two lines are still the door’s, point for point",
                  left == ["pad"] and same(both, fd.evaluate(HELD)) and not fd.evaluate(LINE),
                  f"kept after the post {left}; the second tab had {short(both)}; the door {short(fd.evaluate(HELD))}")
            close_ctx(ctx, pd)
            # the second tab's holds the door; the first's was added, its page reloaded, and Edit drawing drawn on
            ctx, pa = browser_as(b, ben)
            pb = ctx.new_page()
            for pg in (pa, pb):
                go(pg, "/")
                make(pg, "pad")
                ready(pg)
            fa, fb = editor_frame(pa, "skribl-pad"), editor_frame(pb, "skribl-pad")
            pb.bring_to_front()
            draw(pb, fb, C, D)
            pb.wait_for_timeout(1500)
            theirs = fb.evaluate(HELD)
            pa.bring_to_front()
            draw(pa, fa, A)
            pa.wait_for_timeout(1500)
            add_to_post(pa, fa)
            pa.wait_for_timeout(700)
            pa.reload()
            pa.wait_for_timeout(1200)
            make(pa)
            pa.wait_for_function("() => !document.querySelector('[data-compose-draft]').hidden", timeout=8000)
            tap(pa, "#composeSheet [data-compose-edit]")
            fa = ready(pa, want=1)
            go_on(fa)
            draw(pa, fa, B)
            pa.wait_for_timeout(1500)
            mine = fa.evaluate(HELD)
            pa.close()
            pb.close()
            pd = ctx.new_page()                     # Make holds the first tab's added drawing: taken out, its Draw is the door
            go(pd, "/")
            make(pd)
            pd.wait_for_function("() => !document.querySelector('[data-compose-draft]').hidden", timeout=8000)
            tap(pd, "#composeSheet [data-compose-remove]")
            pd.wait_for_timeout(700)
            tap(pd, "#composeSheet [data-compose-open=pad]")
            fd = ready(pd, want=2)
            pd.wait_for_timeout(900)
            check("the second tab’s two lines hold the door; the first tab’s was added to a post, its page reloaded, and Edit"
                  " drawing drawn on: the second tab’s are still the door’s, point for point (an editor handed its host’s"
                  " drawing does not take the door from one it never showed), and what was drawn at Edit drawing waits",
                  mine["lines"] == 2 and same(theirs, fd.evaluate(HELD)) and bool(ASKS.match(fd.evaluate(LINE))),
                  f"the first tab’s after Edit drawing {short(mine)}; the door {short(fd.evaluate(HELD))}; line {fd.evaluate(LINE)!r}")
            close_ctx(ctx, pd)
            # ...and the same, added again after Edit drawing and posted: every copy that page ever kept is let go
            ctx, pa = browser_as(b, ben)
            pb = ctx.new_page()
            for pg in (pa, pb):
                go(pg, "/")
                make(pg, "pad")
                ready(pg)
            fa, fb = editor_frame(pa, "skribl-pad"), editor_frame(pb, "skribl-pad")
            pb.bring_to_front()
            draw(pb, fb, C, D)
            pb.wait_for_timeout(1500)
            pa.bring_to_front()
            draw(pa, fa, A)
            pa.wait_for_timeout(1500)
            add_to_post(pa, fa)
            pa.wait_for_timeout(700)
            pa.reload()
            pa.wait_for_timeout(1200)
            make(pa)
            pa.wait_for_function("() => !document.querySelector('[data-compose-draft]').hidden", timeout=8000)
            tap(pa, "#composeSheet [data-compose-edit]")
            fa = ready(pa, want=1)
            go_on(fa)
            draw(pa, fa, B)
            pa.wait_for_timeout(1500)
            before = pa.evaluate(KEPT)
            add_to_post(pa, fa)
            tap(pa, POSTS)
            pa.wait_for_url(re.compile(r"/p/"), timeout=15000)
            check("...added again after Edit drawing and posted: both copies that page kept (the one handed before the reload,"
                  " the one drawn on after) are let go, and the second tab’s alone is kept",
                  sorted(before) == ["pad", "pad~", "pad~ handed"] and pa.evaluate(KEPT) == ["pad"],
                  f"kept before the post {before}; after {pa.evaluate(KEPT)}")
            pa.close()
            pb.close()
            close_ctx(ctx, ctx.new_page())
            # Edit post in two tabs: the first saves its edit, the second puts its own away unsaved
            mine = ben.api("POST", "/posts", {"words": "Ben’s, to edit", "payload": drawing(seed=6)})[1]["post"]
            ctx, pa = browser_as(b, ben)
            pb = ctx.new_page()
            for pg in (pa, pb):
                pg.bring_to_front()
                edit_post(pg, mine)
                tap(pg, "#composeSheet [data-compose-edit]")
                go_on(ready(pg, want=1))
            fa, fb = editor_frame(pa, "skribl-pad"), editor_frame(pb, "skribl-pad")
            pa.bring_to_front()
            draw(pa, fa, A)
            pa.wait_for_timeout(1500)
            pb.bring_to_front()
            draw(pb, fb, C)
            pb.wait_for_timeout(1500)
            both = pb.evaluate(KEPT)
            pa.bring_to_front()
            add_to_post(pa, fa)
            tap(pa, POSTS)                          # Save, in an edit
            pa.wait_for_url(re.compile(r"/p/"), timeout=15000)
            pa.wait_for_timeout(600)
            saved = pa.evaluate(KEPT)
            pb.bring_to_front()
            away(pb)
            cancel(pb)
            check("Edit post open in two tabs, a line drawn at Edit drawing in each: the first tab saves its edit, and the second"
                  " tab’s still waits; the second then puts its own away unsaved, and nothing of either edit is kept (the host"
                  " said so: an edit put away is let go where it waited, though the door was free by then)",
                  both == ["pad", "pad~"] and saved == ["pad~"] and pb.evaluate(KEPT) == [],
                  f"drawn in both {both}; after the first saved {saved}; after the second was put away {pb.evaluate(KEPT)}")
            gone = pb.evaluate("() => Object.keys(localStorage).filter(k => k.indexOf('skribl_gone:') === 0).length")
            check("...and no word is left lying for a door whose own editor answered (a host that names no editor asks for"
                  " both the Pad’s and Flip’s)", gone == 0, f"{gone} left")
            pa.close()
            pb.close()
            close_ctx(ctx, ctx.new_page())
        except Exception as exc:  # noqa: BLE001
            stopped(12, exc)

        # ---- posted from a page that only holds it in its sheet (reloaded since it was added)
        try:
            ctx, pa, pb, fa, fb = two()
            one = fa.evaluate(HELD)
            add_to_post(pb, fb)
            pb.wait_for_timeout(700)
            pb.reload()                             # its editor is gone; Make's sheet brings the drawing back from its shelf
            pb.wait_for_timeout(1200)
            make(pb)
            pb.wait_for_function("() => !document.querySelector('[data-compose-draft]').hidden", timeout=8000)
            tap(pb, "#composeSheet [data-compose-post]")
            pb.wait_for_url(re.compile(r"/p/"), timeout=15000)
            left = pb.evaluate(KEPT)
            pa.close()
            pb.close()
            pd, fd = door(ctx)
            check("added in the second tab, that page reloaded, and posted from the sheet alone (no editor opened there): the"
                  " first tab’s is still the door’s; the next editor opened for the door lets the posted one go, and never"
                  " offers it",
                  "pad" in left and pd.evaluate(KEPT) == ["pad"] and same(one, fd.evaluate(HELD)) and not fd.evaluate(LINE),
                  f"after the post {left}; with the door open {pd.evaluate(KEPT)}; now {short(fd.evaluate(HELD))}; line {fd.evaluate(LINE)!r}")
            close_ctx(ctx, pd)
            ctx, pa, pb, fa, fb = two()
            other = fb.evaluate(HELD)
            add_to_post(pa, fa)
            pa.wait_for_timeout(700)
            pa.reload()
            pa.wait_for_timeout(1200)
            make(pa)
            pa.wait_for_function("() => !document.querySelector('[data-compose-draft]').hidden", timeout=8000)
            tap(pa, "#composeSheet [data-compose-post]")
            pa.wait_for_url(re.compile(r"/p/"), timeout=15000)
            left = pa.evaluate(KEPT)
            check("...and the same from the first tab, which held the door: the door’s own is let go, the second tab’s waits on",
                  left == ["pad~"], f"after the post {left}")
            pa.close()
            pb.close()
            close_ctx(ctx, ctx.new_page())
        except Exception as exc:  # noqa: BLE001
            stopped(12, exc)

        # ---- Flip the same; and one tab alone is asked nothing
        try:
            ctx, pa, pb, fa, fb = two("flip", "/flip")
            one, other = fa.evaluate(HELD), fb.evaluate(HELD)
            pa.close()
            pb.close()
            pd, fd = door(ctx, "flip", "/flip")
            said = fd.evaluate(LINE)
            check("Make’s Flip in two tabs, a line in each, both gone: the first tab’s is on the page and the second’s is offered",
                  same(one, fd.evaluate(HELD)) and bool(ASKS.match(said)), f"now {short(fd.evaluate(HELD))}; line {said!r}")
            fd.click(".othertab-later")
            pd.wait_for_timeout(2200)
            d = fd.evaluate(DRAFT, "From another tab")
            check("...Keep for later files it in Drafts as a Flip, its line point for point, and Flip’s chip says so",
                  d.get("kind") == "flip" and d.get("pts") == other["pts"] and "Kept in your drafts" in fd.evaluate(TOAST),
                  f"draft {d.get('title')!r} {d.get('kind')}; toast {fd.evaluate(TOAST)!r}")
            close_ctx(ctx, pd)
            ctx, pg = browser_as(b, ben)
            go(pg, "/")
            make(pg, "pad")
            fr = ready(pg)
            draw(pg, fr, A)
            seen = []
            for _ in range(3):
                lose(pg)
                make(pg, "pad")
                fr = ready(pg, want=1)
                pg.wait_for_timeout(900)
                seen.append([fr.evaluate(HELD)["lines"], fr.evaluate(LINE), pg.evaluate(KEPT)])
                go_on(fr)                           # a drawing laid in is a finished one: Keep drawing
                draw(pg, fr, B if len(seen) == 1 else C)
            check("one tab alone, its page lost three times with a line drawn each time: asked nothing, and one drawing kept",
                  [x[0] for x in seen] == [1, 2, 3] and not any(x[1] for x in seen) and all(x[2] == ["pad"] for x in seen), f"{seen}")
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(12, exc)

        # ---- what is typed, in two tabs: Make's words, a comment's
        WORDS = "() => document.getElementById('composeWords').value"

        def typed_in_two(first, second, at="/", opens=make, box="#composeWords"):
            """A sheet open in two tabs on nothing; then words typed in the first, and words in the second."""
            ctx, pa = browser_as(b, ben)
            pb = ctx.new_page()
            for pg in (pa, pb):
                go(pg, at)
                opens(pg)
                pg.wait_for_timeout(500)
            for pg, words in ((pa, first), (pb, second)):
                pg.bring_to_front()
                pg.fill(box, words)
                pg.wait_for_timeout(900)
            return ctx, pa, pb

        def made_again(ctx):
            pg = ctx.new_page()
            go(pg, "/")
            make(pg)
            pg.wait_for_timeout(500)
            return pg

        try:
            ctx, pa, pb = typed_in_two("the moon is up", "and the hill is quiet")
            pa.close()
            pb.close()
            pd = made_again(ctx)
            words = pd.evaluate(WORDS)
            lose(pd)
            make(pd)
            pd.wait_for_timeout(500)
            again = pd.evaluate(WORDS)
            pd.fill("#composeWords", "the moon is up tonight")       # the second tab's line cut out, the first typed on
            lose(pd)
            make(pd)
            pd.wait_for_timeout(500)
            check("Make open in two tabs, a line typed in each, both tabs gone: Make opens with both, the first tab’s above the"
                  " second’s; the page lost, they are there once, not twice; the second tab’s line cut out and the first typed"
                  " on, the page lost again: what was cut stays cut",
                  words == "the moon is up\nand the hill is quiet" and again == words and pd.evaluate(WORDS) == "the moon is up tonight",
                  f"{words!r}; again {again!r}; then {pd.evaluate(WORDS)!r}")
            close_ctx(ctx, pd)
            ctx, pa, pb = typed_in_two("the same line", "the same line")
            pa.close()
            pb.close()
            pd = made_again(ctx)
            check("the same words typed in both tabs come back once", pd.evaluate(WORDS) == "the same line", repr(pd.evaluate(WORDS)))
            close_ctx(ctx, pd)
            ctx, pa, pb = typed_in_two("the first tab’s", "the second tab’s, posted")
            tap(pb, "#composeSheet [data-compose-post]")
            pb.wait_for_url(re.compile(r"/p/"), timeout=15000)
            pa.close()
            pb.close()
            pd = made_again(ctx)
            first_left = pd.evaluate(WORDS)
            close_ctx(ctx, pd)
            ctx, pa, pb = typed_in_two("the first tab’s, posted", "the second tab’s")
            tap(pa, "#composeSheet [data-compose-post]")
            pa.wait_for_url(re.compile(r"/p/"), timeout=15000)
            pa.close()
            pb.close()
            pd = made_again(ctx)
            check("posted from one of the two tabs: the other tab’s words are still Make’s, whichever tab posted, and the posted"
                  " ones are not",
                  first_left == "the first tab’s" and pd.evaluate(WORDS) == "the second tab’s",
                  f"the second posted: {first_left!r}; the first posted: {pd.evaluate(WORDS)!r}")
            close_ctx(ctx, pd)
            says = lambda pg: (tap(pg, SAY), pg.wait_for_timeout(300))  # noqa: E731
            ctx, pa, pb = typed_in_two("this one", "and this", at="/p/" + POST2, opens=says, box="#cmWords")
            pa.close()
            pb.close()
            pd = ctx.new_page()
            go(pd, "/p/" + POST2)
            says(pd)
            pd.wait_for_timeout(500)
            check("a comment’s words typed in two tabs of one post, both gone: its box has both, each on its own line",
                  pd.evaluate("() => document.getElementById('cmWords').value") == "this one\nand this",
                  repr(pd.evaluate("() => document.getElementById('cmWords').value")))
            close_ctx(ctx, pd)
        except Exception as exc:  # noqa: BLE001
            stopped(12, exc)

    # ------------------------------------------------------------------ 13
    if part(13, "the last words as the page goes, and kept words each once"):
        # THE GRID'S SQUARE "A POST BEING WRITTEN x BACK" (Dec 23). Two finds.
        # ONE TRY IN FORTY, a line typed in Make and the page left at once was
        # in neither place: its note signed (the put was made as the page went)
        # and its record never written, because the store answers later and the
        # page was gone first. Here the store's own put is made to do nothing
        # from the moment the page is leaving, which is that try every time.
        # AND EVERY TIME, Make put away, another page looked at, Back: the line
        # stood in Make twice (the browser puts a field's words back as it
        # comes Back; the kept ones were put over them).
        LOST = """(() => { const p = IDBObjectStore.prototype.put;
          IDBObjectStore.prototype.put = function () { if (this.name === 'kept' && window.__lastWriteLost) return {}; return p.apply(this, arguments); }; })()"""
        QUIET = """(() => { const o = IDBFactory.prototype.open;
          IDBFactory.prototype.open = function (n) { if (n === 'blooby-compose' && sessionStorage.getItem('quiet')) return {}; return o.apply(this, arguments); }; })()"""
        WORDS13 = "() => document.getElementById('composeWords').value"
        NOTE = """() => { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i);
          if (k.indexOf('blooby_kept:') === 0 && k.indexOf('~') < 0 && k.indexOf('/') < 0) { const v = localStorage.getItem(k), n = JSON.parse(v);
            return { size: v.length, words: n.last ? n.last.words : null, left: n.last ? n.last['~left'] || [] : null, att: !!(n.last && n.last.att) }; } }
          return null; }"""

        def gone_at_once(pg, more):
            """`more` typed, and the page gone inside the wait every letter restarts, its last write to the store lost."""
            pg.locator("#composeWords").press_sequentially(more, delay=10)
            pg.evaluate("() => { window.__lastWriteLost = true; }")
            pg.reload()
            pg.wait_for_timeout(800)

        try:
            # ---- the last write lost: words alone
            ctx, pg = browser_as(b, ben, init=LOST)
            go(pg, "/")
            make(pg)
            gone_at_once(pg, "a line for the hill, and the page gone at once")
            make(pg)
            alone = pg.evaluate(WORDS13)
            check("a line typed in Make, the page gone at once and its last write to the store lost: the line is in Make all"
                  " the same (it went into the shelf’s own note as the page left, at once)",
                  alone == "a line for the hill, and the page gone at once", repr(alone))
            # ...and typed on after a drawing was added: the words as last typed, the drawing still with them.
            pg.fill("#composeWords", "")
            pg.wait_for_timeout(700)
            pg.fill("#composeWords", "the hill")
            tap(pg, "#composeSheet [data-compose-open=pad]")
            fr = ready(pg)
            draw(pg, fr, A, B)
            add_to_post(pg, fr)
            pg.wait_for_timeout(900)
            note = pg.evaluate(NOTE)
            pg.locator("#composeWords").press("End")
            gone_at_once(pg, ", and the moon over it")
            make(pg)
            both = pg.evaluate(ATT)
            check("...and typed on after a drawing was added, the same: the words as they were last typed and the drawing still"
                  " with them (the note carries the words and names the drawing as the store’s; it never carries one)",
                  both["words"] == "the hill, and the moon over it" and both["shown"] and bool(both["att"])
                  and note is not None and note["words"] == "the hill" and "att" in (note["left"] or []) and not note["att"] and note["size"] < 4000,
                  f"Make {dict(both, att=bool(both['att']))}; the note after the drawing was added {note}")
            # Posted, it is nobody's draft: the note goes with the record.
            tap(pg, "#composeSheet [data-compose-post]")
            pg.wait_for_url(re.compile(r"/p/"), timeout=15000)
            go(pg, "/")
            make(pg)
            pg.wait_for_timeout(500)
            check("...and once it is posted nothing of it is kept: Make is empty, and its note is gone",
                  pg.evaluate(WORDS13) == "" and pg.evaluate(NOTE) is None and not pg.evaluate(ATT)["shown"],
                  f"{pg.evaluate(ATT)}; the note {pg.evaluate(NOTE)}")
            close_ctx(ctx, pg)

            # ---- a page the store never answered: what it typed is the next page's
            # Typed AT ONCE, inside the second and a half Make waits for its shelf, and then left alone: that
            # wait was the words' only one, and nothing asked again once the shelf had answered with nothing.
            ctx, pg = browser_as(b, cyd, init=QUIET)
            go(pg, "/")
            pg.evaluate("() => sessionStorage.setItem('quiet', '1')")
            pg.reload()
            make(pg)
            pg.fill("#composeWords", "typed while the store was quiet")
            pg.wait_for_timeout(2600)
            pg.evaluate("() => sessionStorage.removeItem('quiet')")
            pg.reload()
            pg.wait_for_timeout(800)
            make(pg)
            quiet = pg.evaluate(WORDS13)
            pg.fill("#composeWords", "")
            pg.wait_for_timeout(700)
            lose(pg, "reload", settle=300)
            make(pg)
            check("a page its store never answered (an iPhone’s has gone quiet for a page’s whole life): a line typed there"
                  " as the page opened, and left alone, is in Make on the next page; rubbed out, it stays out",
                  quiet == "typed while the store was quiet" and pg.evaluate(WORDS13) == "", f"{quiet!r}; rubbed out, then {pg.evaluate(WORDS13)!r}")
            close_ctx(ctx, pg)

            # ---- each once: Back to a page whose field the browser has put back
            ctx, pg = browser_as(b, ben)
            go(pg, "/")
            make(pg)
            pg.fill("#composeWords", "A hill, and the moon over it.")
            pg.wait_for_timeout(900)
            cancel(pg)
            pg.evaluate("() => [...document.querySelectorAll('a[href=\"/explore\"]')].find(a => a.getClientRects().length).click()")
            pg.wait_for_url(re.compile(r"/explore"), timeout=10000)
            pg.wait_for_timeout(400)
            pg.go_back()
            pg.wait_for_url(BASE + "/", timeout=10000)
            pg.wait_for_timeout(1200)
            back = pg.evaluate(WORDS13)
            make(pg)
            pg.wait_for_timeout(300)
            check("a line typed in Make, Make put away, another page looked at, Back: the line is in Make once, not twice",
                  back == "A hill, and the moon over it." and pg.evaluate(WORDS13) == back, f"on coming Back {back!r}; with Make open {pg.evaluate(WORDS13)!r}")
            close_ctx(ctx, pg)
            # A COMMENT'S BOX HAS NO SUCH ROW, AND NEEDS NONE: it is made by script as it opens, so a browser
            # coming Back has nothing to put words back into, and its kept words arrive in an empty box. (A
            # row for it stood here and passed with the old way of putting them back: it pinned nothing.)
            # comments.js uses the same helper all the same.
        except Exception as exc:  # noqa: BLE001
            stopped(13, exc)

    # ------------------------------------------------------------------ 14
    if part(14, "a phone that can keep nothing: the page's own history entry"):
        # EVERY WRITE REFUSED, as a full phone refuses them: the note's (localStorage's setItem throws) and the
        # store's (its write is thrown out as it is committed; reads answer, with nothing). And NO STORE AT ALL.
        FULL = """(() => {
          Storage.prototype.setItem = function () { throw new DOMException('The quota has been exceeded.', 'QuotaExceededError'); };
          IDBTransaction.prototype.commit = function () { this.abort(); };
        })()"""
        NONE = """(() => {
          Storage.prototype.setItem = function () { throw new DOMException('The quota has been exceeded.', 'QuotaExceededError'); };
          Object.defineProperty(window, 'indexedDB', { get: () => undefined });
        })()"""
        WORDS14 = "() => document.getElementById('composeWords').value"
        ENTRY = "() => { const s = history.state; return s && s.bloobyKept ? Object.values(s.bloobyKept).map(v => v.last && v.last.words) : null; }"
        LINE = "a line this phone has no room for"
        try:
            for name, init in (("its store and its note both refusing every write", FULL), ("no store at all, and its note refusing", NONE)):
                ctx, pg = browser_as(b, ben, init=init)
                go(pg, "/")
                make(pg)
                pg.fill("#composeWords", LINE)
                pg.wait_for_timeout(900)
                held = pg.evaluate(ENTRY)
                pg.reload()
                pg.wait_for_timeout(900)
                make(pg)
                after_reload = pg.evaluate(WORDS14)
                cancel(pg)
                pg.goto(BASE + "/explore")
                pg.wait_for_timeout(500)
                pg.go_back()
                pg.wait_for_url(BASE + "/", timeout=10000)
                pg.wait_for_timeout(1200)
                make(pg)
                pg.wait_for_timeout(300)
                after_back = pg.evaluate(WORDS14)
                check(f"a phone that can keep nothing ({name}): a line typed in Make is held by the page's own history entry,"
                      " and is in Make after a reload, and after another page and Back, once",
                      held == [LINE] and after_reload == LINE and after_back == LINE,
                      f"the entry holds {held}; after a reload {after_reload!r}; after another page and Back {after_back!r}")
                if init is FULL:
                    # Posted, nothing of it is anywhere: not in Make, not in the entry it was typed on.
                    tap(pg, "#composeSheet [data-compose-post]")
                    pg.wait_for_url(re.compile(r"/p/"), timeout=15000)
                    pg.go_back()
                    pg.wait_for_url(BASE + "/", timeout=10000)
                    pg.wait_for_timeout(1200)
                    left = pg.evaluate(ENTRY)
                    make(pg)
                    pg.wait_for_timeout(300)
                    check("...and posted, nothing of it is kept anywhere: back on the page it was typed on, Make is empty and its"
                          " entry holds nothing",
                          pg.evaluate(WORDS14) == "" and left is None, f"Make {pg.evaluate(WORDS14)!r}; the entry {left}")
                else:
                    # A FORTNIGHT, as everything kept is: an entry's words older than that are not given.
                    pg.evaluate("""() => { const s = JSON.parse(JSON.stringify(history.state));
                        Object.values(s.bloobyKept).forEach(v => { v.at = Date.now() - 15 * 864e5; }); history.replaceState(s, ''); }""")
                    pg.reload()
                    pg.wait_for_timeout(900)
                    make(pg)
                    pg.wait_for_timeout(300)
                    check("...and what an entry holds is kept a fortnight, as everything kept is: older, it is not given",
                          pg.evaluate(WORDS14) == "", f"Make {pg.evaluate(WORDS14)!r}")
                close_ctx(ctx, pg)

            # A PROFILE'S TAB CHANGED (the page writes its own entry there): what is held goes with the page.
            ctx, pg = browser_as(b, ben, init=FULL)
            go(pg, "/@ben")
            make(pg)
            pg.fill("#composeWords", LINE)
            pg.wait_for_timeout(900)
            cancel(pg)
            pg.evaluate("() => [...document.querySelectorAll('.prof-tabs a')].find(a => /gallery/.test(a.pathname)).click()")
            pg.wait_for_url(re.compile(r"/gallery"), timeout=10000)
            pg.wait_for_timeout(900)
            on_tab = pg.evaluate(ENTRY)
            pg.reload()
            pg.wait_for_timeout(900)
            make(pg)
            check("...and a profile's tab changed (the page writes its own entry): what is held goes with the page, and is in"
                  " Make after a reload there",
                  on_tab == [LINE] and pg.evaluate(WORDS14) == LINE, f"the tab's entry {on_tab}; Make after a reload {pg.evaluate(WORDS14)!r}")
            pg.fill("#composeWords", "")
            pg.wait_for_timeout(900)
            close_ctx(ctx, pg)

            # WHERE THE STORE TAKES WHAT IT IS GIVEN, THE ENTRY HOLDS NOTHING: so nothing posted or let go on another
            # page can come back out of an entry. Typed on Home, posted from the Gallery, Back to Home: empty.
            ctx, pg = browser_as(b, ben)
            go(pg, "/")
            make(pg)
            pg.fill("#composeWords", "a line a phone with room keeps in its store")
            pg.wait_for_timeout(1200)
            kept_twice = pg.evaluate(ENTRY)
            cancel(pg)
            pg.goto(BASE + "/explore")
            pg.wait_for_timeout(900)
            make(pg)
            pg.wait_for_timeout(300)
            there = pg.evaluate(WORDS14)
            tap(pg, "#composeSheet [data-compose-post]")
            pg.wait_for_url(re.compile(r"/p/"), timeout=15000)
            pg.goto(BASE + "/")
            pg.wait_for_timeout(900)
            make(pg)
            pg.wait_for_timeout(300)
            check("where the store takes what it is given, the entry holds nothing: a line typed on Home is in Make on the"
                  " Gallery, and posted from there it is not in Make on Home again",
                  kept_twice is None and there == "a line a phone with room keeps in its store" and pg.evaluate(WORDS14) == "",
                  f"the entry {kept_twice}; in Make on the Gallery {there!r}; on Home after it was posted {pg.evaluate(WORDS14)!r}")
            # POSTED, THEN BACK, on a phone with room: a browser keeps a field's words for Back, and the posted line
            # stood in Make again on the page it was posted from.
            pg.fill("#composeWords", "posted, and then Back to the page it was posted from")
            pg.wait_for_timeout(900)
            tap(pg, "#composeSheet [data-compose-post]")
            pg.wait_for_url(re.compile(r"/p/"), timeout=15000)
            pg.wait_for_timeout(500)
            pg.go_back()
            pg.wait_for_url(BASE + "/", timeout=10000)
            pg.wait_for_timeout(1200)
            came_back = pg.evaluate(WORDS14)
            make(pg)
            pg.wait_for_timeout(300)
            check("a line posted from Make, then Back to the page it was posted from: Make is empty (the box was emptied before the"
                  " page was left, so the browser kept no words for Back)",
                  came_back == "" and pg.evaluate(WORDS14) == "", f"as the page came back {came_back!r}; with Make open {pg.evaluate(WORDS14)!r}")
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(14, exc)

    # ------------------------------------------------------------------ 15
    if part(15, "one drawing open in two tabs of one door"):
        LINE = """() => { const b = document.querySelector('.othertab');
          return b && !b.hidden && b.getClientRects().length ? b.querySelector('.othertab-words').textContent : ''; }"""
        DOORS = """() => Object.keys(localStorage).filter(k => k.indexOf('skribl_kept:') === 0).sort().map(k => k.replace(/^.*\\/(pad|flip)/, '$1').replace(/~.*$/, '~'))"""
        import io
        from PIL import Image as Im15
        _hill = io.BytesIO()
        Im15.new("RGB", (120, 90), (214, 120, 70)).save(_hill, "PNG")
        PNG15 = _hill.getvalue()
        for ed, needle in (("pad", "skribl-pad"), ("flip", "flip")):
            if os.environ.get("KEEP_ED", "both") not in (ed, "both"):
                continue
            NEW = "() => clearAllWithUndo()" if ed == "pad" else "() => document.getElementById('miClearAll').click()"

            def tab(ctx, want=None, first=None):
                pg = first or ctx.new_page()
                pg.on("pageerror", lambda e: ERRS.append(f"a tab's pageerror: {e}"))
                go(pg, "/")
                make(pg, ed)
                fr = ready(pg, needle, want)
                pg.wait_for_timeout(700)
                return pg, fr

            # KEEP_STORY=<words>[|<words>] runs only the stories with those words in their name (calibration).
            class Untold(Exception):
                pass

            def story(name):
                w = os.environ.get("KEEP_STORY", "")
                if w and not any(x in f"{ed} {name}" for x in w.split("|")):
                    raise Untold

            UNDO_NEW = "() => { const a = [...document.querySelectorAll('button')].find(x => x.textContent.trim() === 'Undo' && x.getClientRects().length && x.id !== 'undoBtn' && x.id !== 'undo'); a.click(); }"

            # A TAB'S EARS. Asleep ("all") it hears nothing and answers nothing; "leaving", it goes with no last word. Put on every
            # page before its own scripts: Chromium gives a window's own events (storage, pagehide) to its listeners in the order
            # they came, a capturing one no sooner, so a listener added later silences nobody (Dec 26: six breaks came back green).
            EARS = """(() => { const was = EventTarget.prototype.addEventListener;
              EventTarget.prototype.addEventListener = function (t, f, o) {
                if (typeof f === 'function' && ['storage', 'pagehide', 'visibilitychange', 'beforeunload', 'freeze'].includes(t)) { const g = f;
                  f = function (e) { if (window.__deaf === 'all' || (window.__deaf === 'leaving' && t !== 'storage')) return undefined; return g.call(this, e); }; }
                return was.call(this, t, f, o); };
              const say = BroadcastChannel.prototype.postMessage; BroadcastChannel.prototype.postMessage = function (m) { if (window.__deaf !== 'all') say.call(this, m); }; })();"""

            def ears(pg, how):
                """This tab "all" asleep, "leaving" with no last word, or awake ("")."""
                for f in pg.frames:
                    try:
                        f.evaluate("(h) => { window.__deaf = h; }", how)
                    except Exception:  # noqa: BLE001 -- a frame still on its way
                        pass

            def both(photo=False, asleep=False):
                """Two lines drawn in one tab (over a photo); the door opened in a second, and they are on its canvas too. `asleep`: the
                first is, while the second opens, and awake again after."""
                ctx, pa = browser_as(b, ben)
                ctx.add_init_script(EARS)
                pa, fa = tab(ctx, first=pa)
                if photo:
                    fa.set_input_files("#photoInput" if ed == "pad" else "#imageInput", files=[{"name": "hill.png", "mimeType": "image/png", "buffer": PNG15}])
                    fa.wait_for_function("() => typeof photoAttached === 'function' ? photoAttached() && !!photoBgImg._draftData && !mediaBusy : !!bgImage && !flipMediaBusy()", timeout=10000)
                draw(pa, fa, A, B)
                pa.wait_for_timeout(1700)
                if asleep:
                    ears(pa, "all")
                pb, fb = tab(ctx, want=2)
                if asleep:
                    pb.wait_for_timeout(3300)       # (past the while a page keeps what it opened for one that answers)
                    ears(pa, "")
                if photo:
                    fb.wait_for_function("() => typeof photoAttached === 'function' ? photoAttached() : !!bgImage", timeout=10000)
                return ctx, pa, pb, fa, fb

            def after(ctx, want):
                """The door opened again: what is on the canvas, and what it asks."""
                pg, fr = tab(ctx, want=want)
                return pg, fr, fr.evaluate(HELD), fr.evaluate(LINE)

            def undo_all(pb, fb):
                for _ in range(2):
                    fb.evaluate("() => document.getElementById(document.getElementById('undoBtn') ? 'undoBtn' : 'undo').click()")
                    pb.wait_for_timeout(150)

            # `end`: how the first tab goes. Closed; thrown away by the browser, with no last word; or ASLEEP since the second
            # opened (it hears nothing either) and thrown away so.
            for how, end, photo in (("New", "closed untouched", False), ("New", "thrown away with no last word", False), ("every line undone", "closed untouched", False),
                                    ("New", "asleep, and then thrown away", True), ("every line undone", "asleep, and then thrown away", False),
                                    ("New", "asleep as the second opened, awake for this, and thrown away with no last word", False)):
                try:
                    story(f"{how}, {end}")
                    ctx, pa, pb, fa, fb = both(photo, asleep="as the second opened" in end)
                    one = fa.evaluate(HELD)
                    there = same(one, fb.evaluate(HELD))
                    if end != "closed untouched":
                        ears(pa, "all" if end.startswith("asleep, ") else "leaving")
                    pb.bring_to_front()
                    fb.evaluate(NEW) if how == "New" else undo_all(pb, fb)
                    pb.wait_for_timeout(1700 if how == "New" else 100)
                    go_on(fb)      # (a drawing laid in is a finished one: Keep drawing)
                    draw(pb, fb, C)
                    pb.wait_for_timeout(1700)
                    other = fb.evaluate(HELD)
                    pa.close()
                    pb.close()
                    pc, fc, now, said = after(ctx, 1)
                    fine = there and other["lines"] == 1 and same(other, now) and said.startswith("Another drawing is waiting")
                    got = None
                    if said:
                        fc.click(".othertab-open")
                        pc.wait_for_timeout(2600)
                        got = fc.evaluate(HELD)
                    check(f"{ed}: one drawing{' with a photo' if photo else ''} in two tabs, {how} in the second and another drawn, the first {end}:"
                          " the door opens on the newest, and the first is offered and comes back point for point" + (", its photo with it" if photo else ""),
                          fine and got is not None and same(one, got) and bool(one["photo"]) == photo and got["photo"] == one["photo"],
                          f"in both {there}; now {short(now)}; line {said!r}; opened {short(got) if got else None}; was {short(one)}")
                    close_ctx(ctx, pc)
                except Untold:
                    pass
                except Exception as exc:  # noqa: BLE001
                    stopped(15, exc)

            # A PHOTO AND NOTHING DRAWN ON IT is a drawing too: its own bytes say which it is.
            try:
                story("a photo alone")
                ctx, pa = browser_as(b, ben)
                pa, fa = tab(ctx, first=pa)
                fa.set_input_files("#photoInput" if ed == "pad" else "#imageInput", files=[{"name": "hill.png", "mimeType": "image/png", "buffer": PNG15}])
                fa.wait_for_function("() => typeof photoAttached === 'function' ? photoAttached() && !!photoBgImg._draftData && !mediaBusy : !!bgImage && !flipMediaBusy()", timeout=10000)
                pa.wait_for_timeout(1700)
                pb, fb = tab(ctx)
                fb.wait_for_function("() => typeof photoAttached === 'function' ? photoAttached() : !!bgImage", timeout=10000)
                one = fa.evaluate(HELD)
                pb.bring_to_front()
                fb.evaluate(NEW)
                pb.wait_for_timeout(1200)
                draw(pb, fb, C)
                pb.wait_for_timeout(1700)
                pa.close()
                pb.close()
                pc, fc, now, said = after(ctx, 1)
                got = None
                if said:
                    fc.click(".othertab-open")
                    pc.wait_for_timeout(2600)
                    got = fc.evaluate(HELD)
                check(f"{ed}: a photo with nothing drawn on it, in two tabs, New in the second and a line drawn, the first closed untouched: the photo is offered and comes back",
                      bool(one["photo"]) and now["lines"] == 1 and not now["photo"] and got is not None and got["photo"] == one["photo"] and got["lines"] == 0,
                      f"was {short(one)}; now {short(now)}; line {said!r}; opened {short(got) if got else None}")
                close_ctx(ctx, pc)
            except Untold:
                pass
            except Exception as exc:  # noqa: BLE001
                stopped(15, exc)

            # SET ASIDE, THEN DRAWN ON IN THE FIRST; and New undone in the second. What waits has a line the door has not: both stay.
            try:
                story("set aside, drawn on")
                ctx, pa, pb, fa, fb = both()
                pb.bring_to_front()
                fb.evaluate(NEW)
                pb.wait_for_timeout(1700)
                pa.bring_to_front()
                go_on(fa)
                draw(pa, fa, C)
                pa.wait_for_timeout(1700)
                more = fa.evaluate(HELD)
                pb.bring_to_front()
                fb.evaluate(UNDO_NEW)
                pb.wait_for_timeout(1700)
                pa.close()
                pb.close()
                pc, fc, now, said = after(ctx, 2)
                both_ = sorted([now["lines"]] + ([3] if said else []))
                if said:
                    fc.click(".othertab-open")
                    pc.wait_for_timeout(2600)
                got = fc.evaluate(HELD)
                check(f"{ed}: ...let go of in the second, drawn on in the first, and New undone in the second: neither is thrown away for the other, the one"
                      " drawn on is offered or is what the door opens on, whole", more["lines"] == 3 and (same(more, got) or same(more, now)),
                      f"drawn on {short(more)}; the door {short(now)}; line {said!r}; opened {short(got)}; {both_}")
                close_ctx(ctx, pc)
            except Untold:
                pass
            except Exception as exc:  # noqa: BLE001
                stopped(15, exc)

            # THE SAME, WITH THE DOOR HELD BY THE NEW ONE MEANWHILE (a photo on it), so what the first tab draws goes to its own
            # waiting place, over the copy the second set aside there: New undone, that copy is not "a copy too many" any more.
            try:
                story("the door held")
                ctx, pa, pb, fa, fb = both()
                pb.bring_to_front()
                fb.evaluate(NEW)
                pb.wait_for_timeout(500)
                fb.set_input_files("#photoInput" if ed == "pad" else "#imageInput", files=[{"name": "hill.png", "mimeType": "image/png", "buffer": PNG15}])
                fb.wait_for_function("() => typeof photoAttached === 'function' ? photoAttached() && !!photoBgImg._draftData && !mediaBusy : !!bgImage && !flipMediaBusy()", timeout=10000)
                pb.wait_for_timeout(1700)
                pa.bring_to_front()
                go_on(fa)
                draw(pa, fa, C)
                pa.wait_for_timeout(1700)
                more = fa.evaluate(HELD)
                pb.bring_to_front()
                can = fb.evaluate("() => [...document.querySelectorAll('button')].some(x => x.textContent.trim() === 'Undo' && x.getClientRects().length && x.id !== 'undoBtn' && x.id !== 'undo')")
                if can:
                    fb.evaluate(UNDO_NEW)
                pb.wait_for_timeout(1700)
                pa.close()
                pb.close()
                pc, fc, now, said = after(ctx, None)
                if said:
                    fc.click(".othertab-open")
                    pc.wait_for_timeout(2600)
                got = fc.evaluate(HELD)
                check(f"{ed}: ...and with a photo on the new one before New is undone: the line drawn on in the first is not thrown away with the copy set aside for it",
                      more["lines"] == 3 and (same(more, got) or same(more, now)), f"New could be undone {can}; drawn on {short(more)}; the door {short(now)}; line {said!r}; opened {short(got)}")
                close_ctx(ctx, pc)
            except Untold:
                pass
            except Exception as exc:  # noqa: BLE001
                stopped(15, exc)

            # THE FIRST TAB ASLEEP WHILE ITS WAITING COPY IS TAKEN: opened in a third, which begins another; awake again, and closed,
            # the first keeps what it still shows, as it would have the first time.
            try:
                story("a third tab")
                ctx, pa, pb, fa, fb = both()
                one = fa.evaluate(HELD)
                pb.bring_to_front()
                fb.evaluate(NEW)
                pb.wait_for_timeout(1200)
                draw(pb, fb, C)
                pb.wait_for_timeout(1700)
                ears(pa, "all")
                pb.close()
                pc, fc, now, said = after(ctx, 1)
                took = None
                if said:
                    fc.click(".othertab-open")
                    pc.wait_for_timeout(2600)
                    took = fc.evaluate(HELD)
                fc.evaluate(NEW)
                pc.wait_for_timeout(1200)
                draw(pc, fc, A)
                pc.wait_for_timeout(1700)
                ears(pa, "")
                pa.bring_to_front()
                pa.close()
                pc.close()
                pd, fd, last, asks = after(ctx, 1)
                got = None
                if asks:
                    fd.click(".othertab-open")
                    pd.wait_for_timeout(2600)
                    got = fd.evaluate(HELD)
                check(f"{ed}: the first asleep while its waiting copy was opened in a third tab and let go of there: awake again and closed, what it shows is still kept",
                      took is not None and same(one, took) and got is not None and same(one, got), f"offered {said!r}, opened {short(took) if took else None}; the last time {asks!r}, {short(got) if got else None}")
                close_ctx(ctx, pd)
            except Untold:
                pass
            except Exception as exc:  # noqa: BLE001
                stopped(15, exc)

            # A DRAWING HANDED BACK, UNDONE TO NOTHING, IS A BLANK CANVAS: the next line is a take, in the drawing and its replay.
            if ed == "pad":
                try:
                    story("handed back, a blank canvas")
                    ctx, pg = browser_as(b, ben)
                    pg, fr = tab(ctx, first=pg)
                    draw(pg, fr, A, B)
                    add_to_post(pg, fr)
                    tap(pg, "#composeSheet [data-compose-edit]")
                    fr = ready(pg, needle, 2)
                    pg.wait_for_timeout(900)
                    undo_all(pg, fr)
                    draw(pg, fr, C)
                    pg.wait_for_timeout(300)
                    got = fr.evaluate(HELD)
                    check("pad: a drawing in a post opened again to change, every line undone, and another drawn: the line is in the drawing and its replay",
                          got["lines"] == 1 and len(got["pts"][0]) > 3, str(short(got)))
                    close_ctx(ctx, pg)
                except Untold:
                    pass
                except Exception as exc:  # noqa: BLE001
                    stopped(15, exc)

            # NOTHING IS ASKED WHERE NOTHING IS LOST.
            def undone(pb, fb):
                fb.evaluate(NEW)
                pb.wait_for_timeout(1700)
                seen["asleep"] = pb.evaluate(DOORS)
                fb.evaluate(UNDO_NEW)
                pb.wait_for_timeout(1700)

            def posted(pb, fb):
                if ed == "pad":
                    add_to_post(pb, fb)
                else:
                    fb.click("#postBtn")
                    pb.wait_for_timeout(600)
                    fb.evaluate("() => { const b = document.querySelector('#postAs:not([hidden]) button[data-as=post]'); if (b && !b.classList.contains('on')) b.click(); }")
                    fb.click("#postSubmitBtn")
                    pb.wait_for_function("() => !document.querySelector('[data-compose-draft]').hidden", timeout=15000)
                    pb.wait_for_timeout(500)
                tap(pb, "#composeSheet [data-compose-post]")
                pb.wait_for_timeout(2500)

            def posted_and_on(pb, fb):
                posted(pb, fb)
                make(pb, ed)
                fr = ready(pb, needle, None)
                pb.wait_for_timeout(900)
                draw(pb, fr, C)
                pb.wait_for_timeout(1700)

            def asleep_undone(pb, fb):
                ears(seen["pa"], "all")
                undone(pb, fb)

            def late_undone(pb, fb):
                fb.evaluate(NEW)
                pb.wait_for_timeout(1700)
                seen["asleep"] = pb.evaluate(DOORS)
                ears(seen["pa"], "all")          # (a tab thrown away hears nothing after)
                fb.evaluate(UNDO_NEW)
                pb.wait_for_timeout(1700)
            for how, act, want in (("New in the second and its Undo, the first asleep", asleep_undone, 2), ("asleep as the second opened, New there, the first thrown away, and New undone", late_undone, 2), ("drawn on in the second", lambda pb, fb: (go_on(fb), draw(pb, fb, C)), 3), ("New in the second, and its Undo", undone, 2), ("posted from the second", posted, None),
                                   ("posted from the second, and another begun at the same door", posted_and_on, 1)):
                try:
                    story("nothing asked: " + how)
                    seen = {}
                    ctx, pa, pb, fa, fb = both(asleep=how.startswith("asleep as"))
                    seen["pa"] = pa
                    pb.bring_to_front()
                    act(pb, fb)
                    del seen["pa"]
                    pb.wait_for_timeout(1700)
                    pa.close()
                    pb.close()
                    pc, fc, now, said = after(ctx, want)
                    kept = pc.evaluate(DOORS)
                    check(f"{ed}: one drawing in two tabs, {how}, the first closed untouched: nothing is asked, and one drawing is kept, or none",
                          said == "" and now["lines"] == (want or 0) and kept == ([ed] if want else []) and seen.get("asleep", [ed + "~"]) == [ed + "~"],
                          f"line {said!r}; lines {now['lines']}; kept {kept}; {seen}")
                    close_ctx(ctx, pc)
                except Untold:
                    pass
                except Exception as exc:  # noqa: BLE001
                    stopped(15, exc)

    # ------------------------------------------------------------------ 11
    if part(11, "no page errors, no console errors, no CSP violations"):
        for who in list(_people.values()):
            try:
                ERRS.extend(f"csp: {v}" for v in who.pg.evaluate("() => window.__csp || []"))
            except Exception:
                pass
        # The store that never answered (2) says so in the console, by the editors' own rule: a save that did not land is named.
        real = [e for e in ERRS if "kept while drawn, the store" not in e and "storage did not answer" not in e]
        check("no page errors, no console errors and no CSP violations on any of it", not real, "; ".join(real[:4]))

    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1][:60] for r in bad)))
sys.exit(1 if bad else 0)
