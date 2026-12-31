"""WHAT IS PUT ON THE POST SHEET IS KEPT WITH THE DRAWING (Dec 21, the owner: "You
are finding so many things, maybe look harder?"). A reload, or a phone putting the
app away, brought the drawing back and took what had been chosen and typed for it:
on the Pad its whole wrap, on both editors the title and the caption, and a
wrapping paper still being drawn in its own layer. On the demo's own server, in
Skribl's real Pad and Flip, with a real pen.

  1. THE WRAP: a ready-made paper with its see-through and how it comes off, and
     the moment chosen before Play, are on the Pad after a reload, saved by
     themselves a moment after they are chosen; Flip's paper and page as before.
  2. A PAPER DRAWN BY HAND, AND A TUNE: whole after a reload, on both, with the
     drawing's own photo and song beside them. The record in localStorage names
     what they weigh and never carries it; and a page put away again before they
     had loaded back does not write them away, nor the photo, nor the song.
  3. THE WORDS: a title and a caption typed and not posted, on both; the name the
     sheet put in the title by itself is not one; New takes them and its Undo
     brings them back; once posted they are the post's, not the next drawing's.
     And the words in Text's box, not yet written, when a phone has put the whole
     app away (a new tab: what this one kept for itself is gone). THE WORDS
     FIRST (Dec 22, the auditor's poem: typed on a blank canvas, the tab closed,
     "The words disappeared. When I drew a single stroke first, the words
     survived"): with nothing drawn at all they are kept as a drawing is, on the
     paper chosen for them, and said to be back; New takes them for good, and
     its Undo brings them back to be kept again.
  4. OVER A PAGE: a drawing wrapped in Make's Draw, the page gone, is wrapped when
     it comes back, a paper drawn by hand and its tune with it, and the words in
     Text's box, Pad and Flip; and the words alone, with nothing drawn.
  5. A PAPER STILL BEING DRAWN: closed with its x, or gone with a reload, it is
     there when Draw on it is opened again, the drawing faint under it, begun on
     New or on a ready-made one; never for another drawing; once used, or started
     again with New, the next one starts blank.
  6. NO PAGE ERRORS, NO CONSOLE ERRORS AND NO CSP VIOLATIONS (run last).
  7. TWO TABS, EACH WITH ONLY WORDS IN TEXT'S BOX (Dec 23; left and said on
     Dec 22, when "Keep for later" filed an empty draft and the words were
     gone, and "Open it" kept one tab's words over the other's): on the Pad's
     own page, on Flip's, and in Make's Draw over a page, both tabs' words are
     kept and the other's are offered; Keep for later files nothing without
     them and says they stay waiting, and they do; Open it brings the other's
     words into the box while this tab's wait with their own drawing, and
     Open it once more brings those back.

SHEET_PART=<n>[,<m>] runs those sections only; a section makes what it needs.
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
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from assertions import make_check

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
sys.path.insert(0, str(ROOT / "harness" / "tools"))
PART = os.environ.get("SHEET_PART", "")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nSHEET {n} — {label}")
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
import browsing  # noqa: E402


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ---- the demo's own server, with what the site's people need -------------------
TMP = tempfile.mkdtemp(prefix="keepsheet-")
DB = os.path.join(TMP, "site.db")
OWN = owndb.fresh(DB)
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=OWN.url, SECRET_KEY="verify-keepsheet-" + secrets.token_hex(8),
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
    """A section that cannot go on is a red row of its own, never a stop."""
    said = str(exc).splitlines()[0][:200] if str(exc) else ""
    check(f"section {n} ran to its end", False, f"{type(exc).__name__}: {said}")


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
    pg.wait_for_timeout(450)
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


VERSE = "Tide goes out, tide comes in, and I am still here"
EDITORS = (("Pad", "/skribl-pad", "#canvas"), ("Flip", "/flip", "#pad"))
# A second of a quiet tone, as the music drawer hands a tune back.
TONE = """() => { const r = 8000, n = r, b = new Uint8Array(44 + n * 2), v = new DataView(b.buffer), s = (o, t) => [...t].forEach((c, i) => b[o + i] = c.charCodeAt(0));
  s(0, 'RIFF'); v.setUint32(4, 36 + n * 2, true); s(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, r, true);
  v.setUint32(28, r * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true); s(36, 'data'); v.setUint32(40, n * 2, true);
  for (let i = 0; i < n; i++) v.setInt16(44 + i * 2, Math.sin(i / r * 6.283 * 330) * 6000, true);
  let t = ''; b.forEach(x => t += String.fromCharCode(x)); return { data: 'data:audio/wav;base64,' + btoa(t), seconds: 1, name: 'A quiet tone', of: 1 }; }"""
# What the sheet holds, as it says it and as the editor would post it.
SHEET = """() => { const W = SkriblWrapPaper, st = W.state(), k = W.keep(), seg = (id) => { const b = [...document.querySelectorAll('#' + id + ' button')].find(b => b.classList.contains('on')); return b ? b.textContent.trim() : null; };
  return { paper: st.name, see: st.see, off: st.off, draws: st.draws, tune: st.tune && st.tune.name, bytes: k && k.fresh ? [k.fresh.picture.length, JSON.stringify(k.fresh.drawing || null).length, k.tune ? k.tune.data.length : 0] : null,
    mode: seg('postWrapMode'), hint: document.getElementById('postWrapHint').textContent, title: document.getElementById('postTitleInput').value, caption: document.getElementById('postCaptionInput').value,
    at: typeof wrapAt !== 'undefined' ? wrapAt : (wrapFrame ? frames.indexOf(wrapFrame) : null) }; }"""
# This browser's own record of it.
RECORD = "(k) => JSON.parse(localStorage.getItem(k) || 'null')"
# What an editor says as it opens (the Pad's toast, Flip's chip), heard from the page's first moment: the page's
# own document is watched, which is there before any of it is.
HEAR = ("window.__said = []; new MutationObserver(() => { for (const id of ['toast', 'flipChip']) { const t = document.getElementById(id),"
        " w = t && t.textContent.trim(); if (w && !window.__said.includes(w)) window.__said.push(w); } })"
        ".observe(document, { childList: true, subtree: true, characterData: true });")
SAID = "() => (window.__said || []).join(' | ')"
KEY = {"Pad": "skribl_autosave_v1", "Flip": "skribl_flip_autosave_v1"}


def own(b, path, scheme="light"):
    """An editor on its own page, nobody signed in."""
    ctx, pg = browser_as(b, None, scheme=scheme)
    pg.set_default_timeout(8000)
    pg.set_default_navigation_timeout(30000)
    go(pg, path, wait=900)
    pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
    return ctx, pg


def finish(fr):
    """The Pad's take ended, where one is going."""
    if fr.evaluate("() => typeof recording !== 'undefined' && !!recording"):
        fr.click("#recordBtn")
        fr.wait_for_timeout(450)


def sheet(fr):
    """The Post sheet, up and still."""
    fr.click("#postBtn")
    fr.wait_for_function("() => { const s = document.getElementById('postSheet'); return s && s.getClientRects().length && document.getElementById('postOverlay').classList.contains('open'); }")
    fr.wait_for_timeout(500)


def on_paper(fr, tile=None):
    browsing.post_row(fr, "wrap")      # (over a page the sheet has Words now, and it is the one up first: Dec 30)
    if fr.evaluate("() => !postWrapMode.querySelector('[data-mode=paper]').classList.contains('on')"):
        fr.click("#postWrapMode button[data-mode=paper]")
        fr.wait_for_timeout(350)
    if tile:
        fr.click(f".post-wrap-tile[data-paper={tile}]")
        fr.wait_for_timeout(350)


def type_in(fr, title=None, caption=None):
    if title is not None:
        fr.fill("#postTitleInput", title)
    if caption is not None:
        if fr.evaluate("() => document.getElementById('postCaptionField').hidden"):
            fr.click("#postCaptionAdd")
            fr.wait_for_timeout(300)
        fr.fill("#postCaptionInput", caption)


def layer(pg, fr, opener="#postWrapPlus"):
    """Draw on it: the Pad in its layer over the editor `fr`."""
    fr.click(opener)
    fr.wait_for_function("() => { const l = document.querySelector('.drawpaper-layer'); return l && !l.hidden && l.classList.contains('is-up'); }")
    end = time.time() + 12
    while time.time() < end:
        got = [f for f in pg.frames if "paper=1" in (f.url or "")]
        try:
            if got and got[0].evaluate("() => !!(window.SkriblKeep && document.querySelector('.db-pill') && document.documentElement.classList.contains('skribl-fit'))"):
                pg.wait_for_timeout(700)
                got[0].evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
                return got[0]
        except Exception:
            pass
        pg.wait_for_timeout(80)
    raise RuntimeError("the paper's layer never came up")


def lines(fr):
    return fr.evaluate("() => typeof strokeGroups !== 'undefined' ? strokeGroups.length : frames.reduce((n, f) => n + f.strokeGroups.length, 0)")


def use(pg, fr, lf):
    """Use this paper."""
    lf.click("#recordBtn" if lf.evaluate("() => typeof recording !== 'undefined' && !!recording") else "#postBtn")
    fr.wait_for_function("() => SkriblWrapPaper.state().name === 'new' && document.querySelector('.drawpaper-layer').hidden", timeout=12000)
    pg.wait_for_timeout(300)


def paper_and_tune(pg, fr):
    """A paper drawn by hand on New, and a tune with it."""
    lf = layer(pg, fr)
    draw(pg, lf, A, C)
    use(pg, fr, lf)
    fr.evaluate("(t) => { SkriblWrapPaper.setTune(t); document.getElementById('postWrapSee').dispatchEvent(new Event('input', { bubbles: true })); }", fr.evaluate(TONE))
    fr.wait_for_timeout(200)


with sync_playwright() as p:
    b = p.chromium.launch()

    # ------------------------------------------------------------------ 1
    if part(1, "the wrap"):
        try:
            seen = {}
            for name, path, _ in EDITORS:
                ctx, pg = own(b, path)
                draw(pg, pg.main_frame, A, B, C)
                finish(pg.main_frame)
                sheet(pg.main_frame)
                on_paper(pg.main_frame, "hearts")
                pg.evaluate("() => { const r = document.getElementById('postWrapSee'); r.value = '30'; r.dispatchEvent(new Event('input', { bubbles: true })); }")
                pg.click("#postWrapOff button[data-off=slide]")
                was = pg.evaluate(SHEET)
                pg.wait_for_timeout(1700)
                rec = pg.evaluate(RECORD, KEY[name]) or {}
                pg.reload()
                pg.wait_for_timeout(1200)
                now_ = None
                sheet(pg.main_frame)
                now_ = pg.evaluate(SHEET)
                seen[name] = {"was": was, "now": now_, "saved": (rec.get("wrap") or {}).get("paper")}
                if name == "Pad":
                    pg.click("#postWrapMode button[data-mode=moment]")
                    pg.wait_for_timeout(250)
                    pg.click("#postWrapBack")
                    pg.wait_for_timeout(250)
                    w = pg.evaluate(SHEET)
                    pg.reload()                      # at once: the page going is a save too
                    pg.wait_for_timeout(1200)
                    sheet(pg.main_frame)
                    seen["moment"] = {"was": w, "now": pg.evaluate(SHEET)}
                close_ctx(ctx, pg)
            check("a ready-made paper, 30% see-through, sliding off: all of it is on the drawing after a reload, on the Pad and on Flip",
                  all(v["now"] == v["was"] and v["now"]["paper"] == "hearts" and v["now"]["see"] == 30 and v["now"]["off"] == "slide" and v["now"]["mode"] == "Wrapping paper"
                      for v in (seen["Pad"], seen["Flip"])), str({k: v["now"] for k, v in seen.items() if k != "moment"}))
            check("...saved by itself a moment after it is chosen, before the page goes anywhere", all((seen[n]["saved"] or {}).get("ready") == "hearts" and seen[n]["saved"].get("see") == 30 for n in ("Pad", "Flip")),
                  str({n: seen[n]["saved"] for n in ("Pad", "Flip")}))
            m = seen["moment"]
            check("the Pad's moment, one line back, is the one chosen after a reload", m["was"]["at"] > 0 and m["now"]["at"] == m["was"]["at"] and m["now"]["mode"] == "A moment" and m["now"]["paper"] is None,
                  f"{m['was']['at']} points, then {m['now']['at']}; {m['now']['mode']}")
        except Exception as exc:  # noqa: BLE001
            stopped(1, exc)

    # ------------------------------------------------------------------ 2
    if part(2, "a paper drawn by hand, and a tune"):
        try:
            import io
            import struct
            import wave
            from PIL import Image
            pic, snd = io.BytesIO(), io.BytesIO()
            Image.effect_noise((420, 300), 60).convert("RGB").save(pic, "PNG")
            with wave.open(snd, "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(22050)
                w.writeframes(b"".join(struct.pack("<h", int(9000 * math.sin(i / 9.0))) for i in range(22050 * 2)))
            seen = {}
            for name, path, _ in EDITORS:
                ctx, pg = own(b, path)
                fr = pg.main_frame
                fr.set_input_files("#photoInput" if name == "Pad" else "#imageInput", {"name": "harbour.png", "mimeType": "image/png", "buffer": pic.getvalue()})
                fr.set_input_files("#musicInput", {"name": "tide.wav", "mimeType": "audio/wav", "buffer": snd.getvalue()})
                pg.wait_for_timeout(1200)
                draw(pg, fr, A, B)
                finish(fr)
                held = fr.evaluate(HELD)
                sheet(fr)
                on_paper(fr)
                paper_and_tune(pg, fr)
                was = pg.evaluate(SHEET)
                pg.wait_for_timeout(1900)
                rec = pg.evaluate(RECORD, KEY[name]) or {}
                raw = pg.evaluate("(k) => { const raw = localStorage.getItem(k) || '', p = SkriblWrapPaper.keep(); return [p.fresh.picture, p.tune.data].map(t => raw.includes(t.slice(400, 480))); }", KEY[name])
                # The next page's store is slow to answer, and the page is put away again before it has: a save in between.
                ctx.add_init_script("""(() => { let S; Object.defineProperty(window, 'SkriblDraftStore', { configurable: true, get: () => S, set: (v) => { S = v; const get = v.get;
                  v.get = (k) => new Promise((ok) => setTimeout(ok, 1500)).then(() => get(k)); } }); })()""")
                pg.reload()
                pg.wait_for_timeout(700)
                pg.reload()
                between = (pg.evaluate(RECORD, KEY[name]) or {}).get("wrap") or {}
                pg.wait_for_timeout(3400)
                now_held = fr.evaluate(HELD)
                sheet(fr)
                seen[name] = {"was": was, "now": pg.evaluate(SHEET), "light": raw, "rec": (rec.get("wrap") or {}).get("paper") or {}, "between": between.get("paper") or {},
                              "media": [held["photo"], now_held["photo"], held["song"], now_held["song"]]}
                close_ctx(ctx, pg)
            check("a paper drawn in its layer and a tune are whole after a reload, on both: its picture, its drawing, its tune, byte for byte",
                  all(v["now"]["paper"] == "new" and v["now"]["bytes"] == v["was"]["bytes"] and v["was"]["bytes"] and v["was"]["bytes"][1] > 200 and v["now"]["tune"] == "A quiet tone" and v["now"]["draws"] for v in seen.values()),
                  str({k: (v["was"]["bytes"], v["now"]["bytes"], v["now"]["paper"], v["now"]["tune"]) for k, v in seen.items()}))
            check("...the record in localStorage names what they weigh and does not carry it", all(v["rec"].get("left") and "fresh" not in v["rec"] and "tune" not in v["rec"] and v["light"] == [False, False] for v in seen.values()),
                  str({k: (v["rec"], v["light"]) for k, v in seen.items()}))
            check("...and a page put away again before they had loaded back wrote them away on neither: their name was kept", all(v["between"].get("left") == v["rec"].get("left") for v in seen.values()), str({k: v["between"] for k, v in seen.items()}))
            check("...nor its photo, nor its song", all(v["media"][0] == v["media"][1] != "" and v["media"][2] == v["media"][3] != "" for v in seen.values()), str({k: v["media"] for k, v in seen.items()}))
        except Exception as exc:  # noqa: BLE001
            stopped(2, exc)

    # ------------------------------------------------------------------ 3
    if part(3, "the words"):
        try:
            seen = {}
            for name, path, _ in EDITORS:
                ctx, pg = own(b, path)
                fr = pg.main_frame
                draw(pg, fr, A, B)
                finish(fr)
                sheet(fr)
                plain = pg.evaluate("() => SkriblPostSheet.current.words()")
                type_in(fr, "Three waves", "For my sister, who taught me to swim.")
                pg.wait_for_timeout(1700)
                rec = pg.evaluate(RECORD, KEY[name]) or {}
                pg.reload()
                pg.wait_for_timeout(1200)
                sheet(fr)
                back = pg.evaluate("() => { const f = document.getElementById('postCaptionField'); return { title: postTitleInput.value, caption: postCaptionInput.value, shown: !f.hidden, count: postCharCount.textContent.trim() }; }")
                pg.keyboard.press("Escape")
                pg.wait_for_timeout(500)
                # New takes them; its Undo brings them back.
                pg.evaluate("() => { if (typeof clearAllWithUndo === 'function') clearAllWithUndo(); else newSkriblWithUndo(null); }")
                pg.wait_for_timeout(300)
                gone = pg.evaluate("() => [postTitleInput.value, postCaptionInput.value]")
                pg.evaluate("() => { const b = [...document.querySelectorAll('.toast-action')].find(b => /undo/i.test(b.textContent)); b.click(); }")
                pg.wait_for_timeout(700)
                undone = pg.evaluate("() => [postTitleInput.value, postCaptionInput.value]")
                # Posted: they stay in their boxes as the record of it, and are not the next drawing's to keep.
                sheet(fr)
                pg.click("#postSubmitBtn")
                pg.wait_for_function("() => !document.getElementById('postDone').hidden || !document.getElementById('postResult').hidden", timeout=20000)
                pg.wait_for_timeout(400)
                posted = pg.evaluate("() => ({ box: postTitleInput.value, words: SkriblPostSheet.current.words() })")
                close_ctx(ctx, pg)
                # A verse in Text's box, and the whole app put away.
                ctx, pg = own(b, path)
                draw(pg, pg.main_frame, A)
                pg.evaluate("() => document.querySelector('#shapeSeg [data-shape=text]').click()")
                pg.wait_for_selector("#txField", state="visible")
                pg.fill("#txField", VERSE)
                pg.wait_for_timeout(1900)
                pg.close()
                pg = ctx.new_page()
                pg.set_default_timeout(8000)
                pg.add_init_script(HEAR)
                go(pg, path, wait=1200)
                heard = pg.evaluate(SAID)       # a drawing brought back is said to be: the listener's known case
                text = pg.evaluate("() => [SkriblText.words(), typeof strokeGroups !== 'undefined' ? strokeGroups.length : frames[0].strokeGroups.length]")
                pg.evaluate("() => document.querySelector('#shapeSeg [data-shape=text]').click()")
                pg.wait_for_selector("#txField", state="visible")
                text.append(pg.input_value("#txField"))
                close_ctx(ctx, pg)
                # THE WORDS FIRST, ON A BLANK CANVAS (the auditor's poem, Dec 22). Words in Text's box are the first
                # line of the drawing being made, so they are kept as one is: on their paper, through an app put
                # away; New takes them for good, and its Undo brings them back to be kept again.
                ctx, pg = own(b, path)

                def put_away(old):
                    old.wait_for_timeout(1900)
                    old.close()
                    new = ctx.new_page()
                    new.set_default_timeout(8000)
                    new.add_init_script(HEAR)
                    go(new, path, wait=1200)
                    return new

                def text_box(page):
                    page.evaluate("() => document.querySelector('#shapeSeg [data-shape=text]').click()")
                    page.wait_for_selector("#txField", state="visible")

                pg.click("#paperBtn")
                pg.click(".paper-opt[data-paper='#0d0f14']")       # the paper the words are for: Dark
                pg.wait_for_timeout(300)
                text_box(pg)
                pg.fill("#txField", VERSE)
                pg = put_away(pg)
                alone = [pg.evaluate("() => SkriblText.words()"), lines(pg.main_frame), pg.evaluate("() => bgColor")]
                said = pg.evaluate(SAID)
                text_box(pg)
                alone.append(pg.input_value("#txField"))
                pg.evaluate("() => { if (typeof clearAllWithUndo === 'function') clearAllWithUndo(); else newSkriblWithUndo(null); }")
                pg = put_away(pg)
                newed = [pg.evaluate("() => SkriblText.words()"), pg.evaluate(SAID)]
                text_box(pg)
                pg.fill("#txField", VERSE)
                pg.wait_for_timeout(300)
                pg.evaluate("() => { if (typeof clearAllWithUndo === 'function') clearAllWithUndo(); else newSkriblWithUndo(null); }")
                pg.wait_for_timeout(300)
                pg.evaluate("() => { const b = [...document.querySelectorAll('.toast-action')].find(b => /undo/i.test(b.textContent)); b.click(); }")
                pg = put_away(pg)
                again = pg.evaluate("() => SkriblText.words()")
                seen[name] = {"plain": plain, "rec": rec.get("post"), "back": back, "gone": gone, "undone": undone, "posted": posted, "text": text,
                              "alone": alone, "heard": heard, "said": said, "newed": newed, "again": again}
                close_ctx(ctx, pg)
            T, W = "Three waves", "For my sister, who taught me to swim."
            check("a title and a caption typed and not posted are in their boxes after a reload, the caption open and counted, on both; saved by themselves as they are typed",
                  all(v["rec"] == {"title": T, "caption": W} and v["back"]["title"] == T and v["back"]["caption"] == W and v["back"]["shown"] and v["back"]["count"].startswith("37 /") for v in seen.values()),
                  str({k: (v["rec"], v["back"]) for k, v in seen.items()}))
            check("...what the sheet puts there by itself is not somebody's words", all(v["plain"] is None for v in seen.values()), str({k: v["plain"] for k, v in seen.items()}))
            check("New takes them with the drawing, and its Undo brings them back", all(v["gone"] == ["", ""] and v["undone"] == [T, W] for v in seen.values()), str({k: (v["gone"], v["undone"]) for k, v in seen.items()}))
            check("once posted they stay in their boxes as the record of it, and are not kept for what is drawn next", all(v["posted"] == {"box": T, "words": None} for v in seen.values()), str({k: v["posted"] for k, v in seen.items()}))
            check("the words in Text's box, not yet written, are there with the drawing when the whole app was put away, on both", all(v["text"] == [VERSE, 1, VERSE] for v in seen.values()), str({k: v["text"] for k, v in seen.items()}))
            check("THE WORDS FIRST: typed on a blank canvas, nothing drawn, they are there when the whole app was put away, on the paper chosen for them, on both",
                  all(v["alone"] == [VERSE, 0, "#0d0f14", VERSE] for v in seen.values()), str({k: v["alone"] for k, v in seen.items()}))
            check("...and each editor says so, in the words it says of any draft (heard first over a drawing brought back, so the listener can hear)",
                  all("Draft restored" in v["heard"] and "Draft restored" in v["said"] for v in seen.values()), str({k: (v["heard"], v["said"]) for k, v in seen.items()}))
            check("...New takes them for good: they do not come back with the app, and nothing is said to be",
                  all(v["newed"][0] == "" and "Draft restored" not in v["newed"][1] for v in seen.values()), str({k: v["newed"] for k, v in seen.items()}))
            check("...and its Undo brings them back, to be kept again", all(v["again"] == VERSE for v in seen.values()), str({k: v["again"] for k, v in seen.items()}))
        except Exception as exc:  # noqa: BLE001
            stopped(3, exc)

    # ------------------------------------------------------------------ 4
    if part(4, "over a page"):
        try:
            juno = someone(b, "juno", "Juno Vale")
            seen = {}
            for kind, needle in (("pad", "skribl-pad"), ("flip", "/flip")):
                ctx, pg = browser_as(b, juno)
                go(pg, "/")
                make(pg, kind)
                fr = ready(pg, needle)
                draw(pg, fr, A, B)
                finish(fr)
                sheet(fr)
                on_paper(fr)
                paper_and_tune(pg, fr)
                was = fr.evaluate(SHEET)
                fr.evaluate("(w) => { SkriblPostSheet.current.close(); SkriblText.start(); const f = document.getElementById('txField'); f.value = w; f.dispatchEvent(new Event('input', { bubbles: true })); }", VERSE)
                pg.wait_for_timeout(1900)
                fr.evaluate("() => sessionStorage.clear()")      # what this tab keeps for itself goes with an app put away
                lose(pg, settle=0)
                make(pg, kind)
                fr = ready(pg, needle, want=2)
                sheet(fr)
                now_ = fr.evaluate(SHEET)
                seen[kind] = {"was": was, "now": now_, "lines": lines(fr), "text": fr.evaluate("() => SkriblText.words()")}
                fr.evaluate("() => { document.getElementById('postSheet').dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); }")
                pg.wait_for_timeout(500)
                close_ctx(ctx, pg)
                # THE WORDS FIRST (section 3's, over a page): nothing drawn, in a browser that has kept nothing yet.
                ctx, pg = browser_as(b, juno)
                go(pg, "/")
                make(pg, kind)
                fr = ready(pg, needle)
                fr.evaluate("(w) => { SkriblText.start(); const f = document.getElementById('txField'); f.value = w; f.dispatchEvent(new Event('input', { bubbles: true })); }", VERSE)
                pg.wait_for_timeout(1900)
                fr.evaluate("() => sessionStorage.clear()")
                lose(pg, settle=0)
                make(pg, kind)
                fr = ready(pg, needle)
                pg.wait_for_timeout(600)
                seen[kind]["alone"] = [fr.evaluate("() => SkriblText.words()"), lines(fr)]
                close_ctx(ctx, pg)
            check("a drawing wrapped in Make, its page gone, is wrapped when it comes back: the paper drawn by hand, its drawing and its tune, on the Pad and on Flip",
                  all(v["lines"] == 2 and v["now"]["paper"] == "new" and v["was"]["bytes"] and v["now"]["bytes"] == v["was"]["bytes"] and v["now"]["tune"] == "A quiet tone" for v in seen.values()),
                  str({k: (v["lines"], v["was"]["bytes"], v["now"]["bytes"], v["now"]["paper"], v["now"]["tune"]) for k, v in seen.items()}))
            check("...and the words in Text's box are there with it", all(v["text"] == VERSE for v in seen.values()), str({k: v["text"] for k, v in seen.items()}))
            check("...and the words alone, with nothing drawn, are there when the page comes back, on the Pad and on Flip",
                  all(v["alone"] == [VERSE, 0] for v in seen.values()), str({k: v["alone"] for k, v in seen.items()}))
        except Exception as exc:  # noqa: BLE001
            stopped(4, exc)

    # ------------------------------------------------------------------ 5
    if part(5, "a paper still being drawn"):
        try:
            seen = {}
            for name, path, _ in EDITORS:
                ctx, pg = own(b, path)
                fr = pg.main_frame
                draw(pg, fr, A, B)
                finish(fr)
                sheet(fr)
                on_paper(fr, "plaid")
                lf = layer(pg, fr)
                blank = lines(lf)
                draw(pg, lf, A, B, C)
                drawn = lf.evaluate(HELD)
                pg.wait_for_timeout(1500)
                lf.click("#composeCloseBtn")
                pg.wait_for_timeout(700)
                lf = layer(pg, fr)
                x = lf.evaluate(HELD)
                pg.reload()
                pg.wait_for_timeout(1200)
                sheet(fr)
                on_paper(fr)
                # Begun on a ready-made one: a paper of its own, its picture under the pen.
                lf = layer(pg, fr, "#postWrapDraw")
                pg.wait_for_timeout(500)
                other = lf.evaluate("() => [strokeGroups.length, photoBgImg.style.display !== 'none' && (photoBgImg._draftData || '').length > 1000]")
                draw(pg, lf, D)
                pg.wait_for_timeout(1700)
                pg.reload()
                pg.wait_for_timeout(1200)
                sheet(fr)
                on_paper(fr)
                lf = layer(pg, fr, "#postWrapDraw")
                pg.wait_for_timeout(500)
                other += lf.evaluate("() => [strokeGroups.length, photoBgImg.style.display !== 'none' && (photoBgImg._draftData || '').length > 1000]")
                lf.click("#composeCloseBtn")
                pg.wait_for_timeout(600)
                lf = layer(pg, fr)
                r = lf.evaluate(HELD)
                use(pg, fr, lf)
                lf = layer(pg, fr)
                after = lines(lf)
                draw(pg, lf, A)
                pg.wait_for_timeout(1500)
                lf.click("#composeCloseBtn")
                pg.wait_for_timeout(600)
                # Another drawing's Draw on it.
                pg.keyboard.press("Escape")
                pg.wait_for_timeout(500)
                pg.evaluate("() => { if (typeof clearAllWithUndo === 'function') clearAllWithUndo(); else newSkriblWithUndo(null); }")
                pg.wait_for_timeout(500)
                draw(pg, fr, D, C)
                finish(fr)
                sheet(fr)
                on_paper(fr)
                lf = layer(pg, fr)
                seen[name] = {"blank": blank, "x": same(drawn, x) and x["under"] > 0, "reload": same(drawn, r) and r["under"] > 0, "of": (drawn["lines"], x["lines"], r["lines"]), "ready": other, "used": after, "other": lines(lf)}
                close_ctx(ctx, pg)
            check("a wrapping paper still being drawn, closed with its x or gone with a reload, is there when Draw on it is opened again, line for line, the drawing faint under it, on both",
                  all(v["blank"] == 0 and v["x"] and v["reload"] for v in seen.values()), str(seen))
            check("...one begun on a ready-made paper is its own, that paper under the pen", all(v["ready"] == [0, True, 1, True] for v in seen.values()), str({k: v["ready"] for k, v in seen.items()}))
            check("...once used, the next one starts blank; and one drawing's is never another's", all(v["used"] == 0 and v["other"] == 0 for v in seen.values()), str({k: (v["used"], v["other"]) for k, v in seen.items()}))
        except Exception as exc:  # noqa: BLE001
            stopped(5, exc)

    # ------------------------------------------------------------------ 7
    if part(7, "two tabs, each with only words in Text’s box"):
        ONE, OTHER = "the moon is up", "and the hill is quiet"
        LINE = """() => { const b = document.querySelector('.othertab');
          return b && !b.hidden && b.getClientRects().length ? b.querySelector('.othertab-words').textContent : ''; }"""
        NOW = """() => { const t = ['toast', 'flipChip'].map(id => document.getElementById(id)).find(e => e && e.getClientRects().length);
          return t ? t.textContent.trim() : ''; }"""
        DRAFTS = "async () => (await SkriblSavedDrafts.list()).length"
        TYPE = "(w) => { SkriblText.start(); const f = document.getElementById('txField'); f.value = w; f.dispatchEvent(new Event('input', { bubbles: true })); }"
        WAITS = "Couldn’t keep it — it stays waiting"

        def pressed(fr, pg, sel, reloads=False):
            """The question's button pressed, where the question is showing: a row reads what is missing, and goes on."""
            if not fr.evaluate(LINE):
                return False
            if reloads:
                with pg.expect_navigation(timeout=15000):
                    fr.click(sel)
            else:
                fr.click(sel)
            return True

        def asked(fr, pg):
            """What is in Text's box and whether the other is offered; then Keep for later: what it said, and filed."""
            got = {"first": [fr.evaluate("() => SkriblText.words()"), bool(fr.evaluate(LINE)), lines(fr)]}
            n0 = fr.evaluate(DRAFTS)
            pressed(fr, pg, ".othertab-later")
            pg.wait_for_timeout(1300)
            got["later"] = [fr.evaluate(NOW), bool(fr.evaluate(LINE)), fr.evaluate(DRAFTS) - n0]
            return got

        try:
            seen = {}
            for name, path, _ in EDITORS:
                ctx, pa = own(b, path)
                pb = ctx.new_page()
                pb.set_default_timeout(8000)
                go(pb, path, wait=900)
                for pg, words in ((pa, ONE), (pb, OTHER)):
                    pg.bring_to_front()
                    pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
                    pg.evaluate(TYPE, words)
                    pg.wait_for_timeout(1900)
                pa.close()
                pb.close()
                pc = ctx.new_page()
                pc.set_default_timeout(8000)
                go(pc, path, wait=1600)
                got = asked(pc.main_frame, pc)
                for step in ("opened", "again"):
                    asks = pressed(pc.main_frame, pc, ".othertab-open", reloads=True)
                    pc.wait_for_timeout(1600)
                    got[step] = [pc.evaluate("() => SkriblText.words()") if asks else "(nothing was offered)", bool(pc.evaluate(LINE)), lines(pc.main_frame)]
                seen[name] = got
                close_ctx(ctx, pc)
            check("the Pad’s own page and Flip’s, two tabs, each with only words in Text’s box, both gone: the last tab’s words are"
                  " in the box and the other tab’s are offered, as a drawing from another tab is",
                  all(v["first"] == [OTHER, True, 0] for v in seen.values()), str({k: v["first"] for k, v in seen.items()}))
            check("...Keep for later files nothing without the words (Drafts holds a drawing, never Text’s box): it says they stay"
                  " waiting, and the question is still there",
                  all(v["later"] == [WAITS, True, 0] for v in seen.values()), str({k: v["later"] for k, v in seen.items()}))
            check("...Open it brings the other tab’s words into the box, and this tab’s wait in their place; Open it once more"
                  " brings those back: neither set is lost, however often it is asked",
                  all(v["opened"] == [ONE, True, 0] and v["again"] == [OTHER, True, 0] for v in seen.values()),
                  str({k: (v["opened"], v["again"]) for k, v in seen.items()}))
        except Exception as exc:  # noqa: BLE001
            stopped(7, exc)
        try:
            juno = someone(b, "juno", "Juno Vale")
            seen = {}
            for kind, needle in (("pad", "skribl-pad"), ("flip", "/flip")):
                ctx, pa = browser_as(b, juno)
                pb = ctx.new_page()
                for pg, words in ((pa, ONE), (pb, OTHER)):
                    go(pg, "/")
                    make(pg, kind)
                    ready(pg, needle)
                for pg, words in ((pa, ONE), (pb, OTHER)):
                    pg.bring_to_front()
                    editor_frame(pg, needle).evaluate(TYPE, words)
                    pg.wait_for_timeout(1900)
                pa.close()
                pb.close()
                pc = ctx.new_page()
                go(pc, "/")
                make(pc, kind)
                fr = ready(pc, needle)
                pc.wait_for_timeout(900)
                got = asked(fr, pc)
                asks = pressed(fr, pc, ".othertab-open")
                pc.wait_for_timeout(2400)
                got["opened"] = [fr.evaluate("() => SkriblText.words()") if asks else "(nothing was offered)", lines(fr)]
                pc.close()
                pd = ctx.new_page()
                go(pd, "/")
                make(pd, kind)
                fr = ready(pd, needle)
                pd.wait_for_timeout(900)
                got["after"] = [fr.evaluate("() => SkriblText.words()"), bool(fr.evaluate(LINE))]
                asks = pressed(fr, pd, ".othertab-open")
                pd.wait_for_timeout(2400)
                got["again"] = fr.evaluate("() => SkriblText.words()") if asks else "(nothing was offered)"
                seen[kind] = got
                close_ctx(ctx, pd)
            check("Make’s Draw and Make’s Flip over a page, two tabs, each with only words in Text’s box, both gone: the first tab’s"
                  " words are in the box (the door’s own) and the second’s are offered; Keep for later files nothing without them"
                  " and says they stay waiting",
                  all(v["first"] == [ONE, True, 0] and v["later"] == [WAITS, True, 0] for v in seen.values()),
                  str({k: (v["first"], v["later"]) for k, v in seen.items()}))
            check("...Open it brings the second tab’s words into the box; that page gone, the door opens on the first tab’s again"
                  " and offers the second’s; opened once more, they are there: neither set is lost",
                  all(v["opened"] == [OTHER, 0] and v["after"] == [ONE, True] and v["again"] == OTHER for v in seen.values()),
                  str({k: (v["opened"], v["after"], v["again"]) for k, v in seen.items()}))
        except Exception as exc:  # noqa: BLE001
            stopped(7, exc)

    # ------------------------------------------------------------------ 6
    if part(6, "no page errors, no console errors, no CSP violations"):
        check("no page errors, no console errors and no CSP violations on any of it", not ERRS, "; ".join(ERRS[:4]))

    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1][:60] for r in bad)))
sys.exit(1 if bad else 0)
