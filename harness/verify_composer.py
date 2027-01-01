"""The composer (docs/SOCIAL-SITE.md section 17, part two's first piece; the
owner's "Yes", Nov 14, to the mock beside Bluesky's new-post screen, B, and
to one drawing, one conversation), through the demo's own server, with
Chromium's virtual authenticator for the site's people and a real pen in
Skribl's real Pad.

  1. ONE MAKE, EVERYWHERE: signed in, every page with the bar (Home, the
     Gallery, Activity, your page, a post's page, Settings) carries the
     composer and no two-door sheet, and Make (the bar on a touch phone, the
     rail on a desk) opens it: a modal dialog, the words' field focused, the
     page behind inert. Home's row opens the same sheet, its words with the
     field ready and its Draw with the Pad rising over it. On a phone the
     sheet rises almost to the top (5vh short of it), on a desk it is a
     600px card in the middle. Signed out, the same composer (13).
  2. IT GLIDES, NEVER A JUMP, read on every frame: up from below the screen
     and back down on Cancel (focus back on Make); a desk's card rising a
     little as it fades in; under Reduce Motion it never moves, it fades.
     Turning to Yours and back, the sheet keeps its box on every frame, one
     view fading out before the other fades in.
  3. THE SHEET, as the mock drew it: Cancel at the top left and Post at the
     top right, dim until a drawing is attached (a press says what is
     missing and sends nothing); Draw, Flip and a Bloob as equal cards under
     its top and over the words (the owner's 1A, Dec 11; the third, Dec 31:
     verify_bloobdoor.py); your face beside "Say
     something…" at 18px; Yours along the bottom and the characters left at
     its end, 500, counting down as words are typed. On a phone's keyboard
     (stood in) its tools ride above it and ITS PAPER RUNS DOWN BEHIND IT
     to the screen's foot (the owner's picture, Nov 20: no strip of Home
     under the sheet), and a pinch's zoom is no keyboard.
  4. DRAW AND FLIP: Draw opens Skribl's Pad over the sheet in compose mode,
     asking for no gallery tick; Add hands the drawing back, PLAYING in the
     sheet's in-post player, Post lit and focus on Edit drawing; Edit drawing
     reopens it with the drawing put back; Remove takes it away and lets the
     frame go; Flip opens Flip the same way; with a drawing attached a tool
     says a post holds one and opens nothing; Post sends the words and the
     drawing as one post. Under Reduce Motion the drawing stays still.
  5. YOURS, "Use one you made": the one pill, Drafts | Drawings, Drafts
     first; your drafts (none of anybody else's), newest first; your
     drawings shared outside a post, link-only ones too, never a post's, a
     face, a comment's drawing or anybody else's, a page at a time with Load
     more; each tile a button. A drawing picked is attached as it is
     (playing, no Edit drawing, Remove ready); a draft picked opens in the
     editor that made it with the draft on its canvas, closing it is back to
     the picker, and Add to post attaches it playing. Its address refuses
     nobody and a list it does not have.
  6. ONE DRAWING, ONE CONVERSATION: an older drawing posted through Yours is
     the post's drawing (nothing new made in Skribl); its hearts (their
     moments kept), its comments and their answers, and its bookmarks
     (bookmarks, Nov 14) move onto the post, their times kept, in the same
     transaction as the post (a failure at the move leaves no post and
     nothing moved); its old page sends everybody to the post, and its old
     like, comment and bookmark addresses take nothing new; Search
     shows it once, as the post, with the conversation's counts, and the
     Gallery (art alone since the art posts plan's step 3) holds neither;
     Activity's row for a comment already seen opens the post, and the dot
     stays dark; one hidden from the Gallery stays hidden. Guards: somebody
     else's drawing, a face, a comment's drawing, one already in a post, a
     drawing beside a new one, no token, nobody.
  7. EVERY WORD AT 4.5:1 on what is painted behind it, every control 44px,
     every text field 16px: the composer empty, with words and a drawing,
     and Yours' Drafts and Drawings, phone and desk, light and dark.
  9. A QUOTE (reposts; the owner's "All yes", Nov 14): the repost sheet's
     Quote opens the composer with the post small under the words (no link
     there), "Add your words, or draw something…", the words' field focused;
     Post dim until there are words (a press says what is missing and sends
     nothing), then awake; Post sends the words and the quote and lands on the
     new post, a quote of words alone; a drawing shown outside a post quoted
     the same way; Make, on the same page once the quote was put away with
     Cancel, opens the sheet without it.
 10. YOUR HAND INSIDE A POST (the owner's "All yes", Nov 19): in the Pad the
     composer opened, Text's "+ Make yours" used to take the composer's
     frame to Your hand, the drawing gone and the way back to the post with
     it. Now Your hand opens over the Pad, in a frame of its own inside the
     composer's: the page, the sheet and the composer's frame stay where
     they are, the drawing is there after Close, and Add attaches it
     (Skribl's side, both editors and every frame of the glide:
     verify_text 23).
 13. SIGNED OUT, MAKE IS MAKE (the cohesion review's third decision, the
     owner's "All yes" to its mock, Dec 9): Home's "Make a drawing" opens the
     member's Make without a face or Yours; Post asks instead of posting,
     "Post this?" for words and "Post your drawing?" for a drawing, Sign in
     coming back with ?make=kept, Not now leaving Make as it was, nothing
     posted, everything kept on the device under its own key; signed in at
     that address, Make opens on it, the signed-out copy gone, and a
     member's own kept words are never put over; Post as art in the Pad's
     sheet, and in Flip's, asks the same, the editor and its sheet put away
     (the Post sheet both editors share); the ask's words 4.5:1, light and
     dark.
  8. NO PAGE ERRORS, NO CONSOLE ERRORS AND NO CSP VIOLATIONS (run last).

COMPOSER_PART=<n>[,<m>] runs those sections only (calibration); a section
makes the people it needs. Every row was shown red by breaking one part and
green as built: DECISIONS.md, "The composer: one Make, and an older
drawing's conversation comes with it" (and for 13, "Signed out, Make is
Make, built").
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
PART = os.environ.get("COMPOSER_PART", "")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nCOMPOSER {n} — {label}")
    return True


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence the composer works.")
    raise SystemExit(77)
try:
    import webauthn  # noqa: F401  -- the site's own dependency (constraints.txt)
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc} (pip install -r constraints.txt --require-hashes)")
    raise SystemExit(77)
import artdraw  # noqa: E402
import waits  # noqa: E402


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ---- the demo's own server, with what the site's people need -------------------
TMP = tempfile.mkdtemp(prefix="composer-")
DB = os.path.join(TMP, "site.db")
OWN = owndb.fresh(DB)
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=OWN.url, SECRET_KEY="verify-composer-" + secrets.token_hex(8),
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


def tap(pg, sel, screen="phone"):
    """A finger on a phone, a click on a desk; aria-disabled is pressed too."""
    loc = pg.locator(sel).first
    if screen == "phone":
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


class InFrame:
    """artdraw's page, for an editor in an iframe: the pen goes in at the top
    page's own coordinates, the editor's state is the frame's."""

    def __init__(self, page, frame):
        self.page, self.frame = page, frame
        outer = page.context

        class _Ctx:
            def new_cdp_session(_self, _p):
                return outer.new_cdp_session(page)
        self.context = _Ctx()

    def locator(self, sel):
        return self.frame.locator(sel)

    def evaluate(self, js, arg=None):
        return self.frame.evaluate(js, arg) if arg is not None else self.frame.evaluate(js)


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


S = artdraw.Stroke
CIRCLE = [S([(354 + 150 * math.cos(a / 10), 300 + 130 * math.sin(a / 10)) for a in range(0, 64)], "gesture",
            artdraw.INK, size=16),
          S([(300, 280), (312, 292)], "detail", artdraw.PURPLE, size=14)]


# POST AS ART (the art posts plan's step 2b, round six's A): Make offers art in the editor's own Post sheet, starting
# there when nothing is written; a drawing meant for the post is added to it as a person does, choosing Add to a post.
TO_POST = ("() => { const b = document.querySelector('#postAs:not([hidden]) button[data-as=post]');"
           " if (b && !b.classList.contains('on')) b.click(); }")


def add_from_pad(pg, fr):
    """Draw, end the take, and press Add, then Add to post."""
    fr.evaluate("() => { if (window.SkriblHints) window.SkriblHints.hide(); setTool('pen');"
                " if (window.SkriblPressure) SkriblPressure.setEnabled(true); }")
    artdraw.draw(InFrame(pg, fr), CIRCLE, tempo=2.5, pause_tempo=3)
    pg.wait_for_timeout(400)
    if fr.evaluate("() => typeof recording !== 'undefined' && !!recording"):
        fr.click("#recordBtn")
        pg.wait_for_timeout(400)
    fr.click("#postBtn")
    pg.wait_for_timeout(700)
    fr.evaluate(TO_POST)
    pg.wait_for_timeout(200)
    sheet = fr.evaluate("""() => ({ label: (document.getElementById('postSubmitLabel') || {}).textContent,
      tick: [...document.querySelectorAll('#postSheet label')].map(l => l.textContent.trim()).filter(t => /gallery/i.test(t)),
      box: !!document.getElementById('postPublicInput'),
      speed: (() => { const g = document.getElementById('postChoice-speed'); return !!g && g.getClientRects().length > 0; })() })""")
    fr.click("#postSubmitBtn")
    pg.wait_for_timeout(1400)
    return sheet


# ---- the composer, as it is now ---------------------------------------------------
SHEET = """() => { const w = document.getElementById('composeSheet'); if (!w) return null;
  const s = w.querySelector('.make-sheet'), a = document.activeElement, r = s.getBoundingClientRect();
  const att = window.SocialComposer ? SocialComposer.attached() : null;
  return { open: !w.hidden && w.classList.contains('is-open'), hidden: w.hidden, role: s.getAttribute('role'),
    modal: s.getAttribute('aria-modal'), focusIn: !!a && s.contains(a),
    focus: !a ? null : a === s ? 'the sheet' : a.matches('[data-compose-words]') ? 'words' : (a.textContent || '').trim().replace(/\\s+/g, ' ').slice(0, 24) || a.tagName,
    inert: ['body > .top', 'body > .nav', '#main'].map(q => { const e = document.querySelector(q); return !!e && e.hasAttribute('inert'); }),
    top: Math.round(r.top * 10) / 10, bottom: Math.round(r.bottom * 10) / 10, left: Math.round(r.left), right: Math.round(r.right),
    width: Math.round(r.width), opacity: +getComputedStyle(s).opacity, att,
    views: [...s.querySelectorAll('[data-compose-view]')].filter(v => !v.hidden).map(v => v.getAttribute('data-compose-view')),
    expanded: [...document.querySelectorAll('[data-make]')].filter(m => m.getClientRects().length).map(m => m.getAttribute('aria-expanded')),
    two: !!document.getElementById('makeSheet') }; }"""

# Its top, its opacity and whether it is hidden, on every frame for `ms`,
# from a press on `sel` (or "Cancel": the sheet's own Cancel).
GLIDE = """([sel, ms]) => new Promise(res => { const w = document.getElementById('composeSheet'), s = w.querySelector('.make-sheet'), out = [];
  const t0 = performance.now(); document.querySelector(sel === 'Cancel' ? '#composeSheet [data-compose-cancel]' : sel).click();
  (function f() { const r = s.getBoundingClientRect(); out.push([Math.round(r.top * 10) / 10, +getComputedStyle(s).opacity, w.hidden]);
    if (performance.now() - t0 < ms) requestAnimationFrame(f); else res(out); })(); })"""

# Turning to Yours (or Back), on every frame for `ms`: the sheet's box, and
# each view's opacity as painted (0 while it is hidden). `rest`: WATCH UNTIL
# THE TURN IS OVER, not for a set time: past `ms`, go on while either view
# still has an animation of its own (the page's own word that it has not
# come to rest; four seconds more at the longest). One fade ends and the
# next begins in the page's own time, and beside two other suites the view
# coming in was read at 0.92 when a 700 ms watch ended (Nov 20: red beside
# others, green alone).
SWAP = """([sel, ms, rest]) => new Promise(res => { const s = document.querySelector('#composeSheet .make-sheet'), out = [];
  const v = k => s.querySelector('[data-compose-view="' + k + '"]');
  const op = e => e.hidden || !e.getClientRects().length ? 0 : +getComputedStyle(e).opacity;
  const turning = () => v('write').getAnimations().length + v('pick').getAnimations().length > 0;
  const t0 = performance.now(); document.querySelector(sel).click();
  (function f() { const r = s.getBoundingClientRect(), now = performance.now();
    out.push({ top: Math.round(r.top * 10) / 10, h: Math.round(r.height * 10) / 10, write: Math.round(op(v('write')) * 100) / 100,
               pick: Math.round(op(v('pick')) * 100) / 100 });
    if (now - t0 < ms || (rest && turning() && now - t0 < ms + 4000)) requestAnimationFrame(f); else res(out); })(); })"""


def glide(frames, rest, start):
    """The tops of the frames read: did it start where it rests closed, end
    where it rests open, move on many frames, one way, and never jump?"""
    tops = [f[0] for f in frames]
    travel = abs(start - rest)
    steps = [b - a for a, b in zip(tops, tops[1:])]
    big = max((abs(s) for s in steps), default=0)
    way = [s for s in steps if s != 0]
    one_way = all(s < 0 for s in way) if start > rest else all(s > 0 for s in way)
    return {"from": tops[0], "to": tops[-1], "positions": len(set(tops)), "biggest step": round(big, 1),
            "travel": round(travel, 1), "one way": one_way}


def swap_ok(frames, going):
    """The swap read on every frame: the sheet's box one box throughout; the
    view going out fades on several frames before the one coming in is seen,
    and that one fades in on several; never both seen at once."""
    out_k, in_k = ("write", "pick") if going == "pick" else ("pick", "write")
    boxes = {(f["top"], f["h"]) for f in frames}
    outs = [f[out_k] for f in frames]
    first_in = next((i for i, f in enumerate(frames) if f[in_k] > 0), None)
    fading_out = sorted({o for o in outs[:first_in] if 0 < o < 1}) if first_in is not None else []
    fading_in = sorted({f[in_k] for f in frames if 0 < f[in_k] < 1})
    both = [f for f in frames if f["write"] > 0 and f["pick"] > 0]
    return {"one box": len(boxes) == 1, "fading out": len(fading_out), "fading in": len(fading_in),
            "both seen": len(both), "ends": [frames[-1][out_k], frames[-1][in_k]] if frames else None}


# A PHONE'S KEYBOARD, STOOD IN (verify_socialcomments' own): this box has
# none, so the visual viewport is stood in for (before the page's scripts
# run), and a keyboard of `px` is reported as iPhone's Safari reports one:
# the visual viewport shorter, the layout viewport unchanged. Not a phone.
KEYBOARD = """(() => { const t = new EventTarget(); let h = null, off = 0, scale = 1;
  const vv = { get width() { return innerWidth; }, get height() { return h === null ? innerHeight : h; },
    get offsetTop() { return off; }, get offsetLeft() { return 0; }, get scale() { return scale; },
    addEventListener: (...a) => t.addEventListener(...a), removeEventListener: (...a) => t.removeEventListener(...a) };
  Object.defineProperty(window, 'visualViewport', { configurable: true, get: () => vv });
  window.__keyboard = (px, zoom) => { scale = zoom || 1; h = innerHeight - px; off = 0; t.dispatchEvent(new Event('resize')); };
  window.__keyboardQuiet = (px) => { h = innerHeight - px; }; })();"""

# THE SHEET ON A KEYBOARD (the owner's picture, Nov 20: Home showed between
# the sheet's foot and the keyboard's own bar; "All yes to everything"). The
# sheet is not lifted: its paper runs down behind the keyboard and what is in
# it rides above. Read: where the paper ends (the screen's foot), where its
# tools and its field end (above the keyboard's line), and WHAT IS PAINTED
# where the keyboard is, at three heights of its band: the sheet's own paper,
# never the page, dimmed or not (a rect is not a paint).
ON_KEYBOARD = """(sel) => { const w = document.querySelector(sel), s = w.querySelector('.make-sheet'), r = s.getBoundingClientRect(),
  scrim = w.querySelector('.make-scrim'), kb = Math.round(innerHeight - visualViewport.height);
  const foot = q => { const e = w.querySelector(q); return e && e.getClientRects().length ? Math.round(e.getBoundingClientRect().bottom) : null; };
  const band = kb > 20 ? [0.08, 0.5, 0.94].map(f => { const at = document.elementFromPoint(innerWidth / 2, Math.round(innerHeight - kb + kb * f));
    return at && s.contains(at) ? 'paper' : at === scrim ? 'the dimmed page' : at ? 'the page' : 'nothing'; }) : [];
  return { top: Math.round(r.top), paper: Math.round(r.bottom), tools: foot('.cmp-tools'), field: foot('[data-compose-words]'),
           floor: innerHeight - kb, foot: innerHeight, band }; }"""

# WHILE A KEYBOARD PASSES THROUGH A SIZE (the owner's iPhone, Nov 14: a size
# the keyboard only passed through left the sheet a sliver, its rows drawn
# over the page and the page under it undimmed, until a touch): the sheet is
# no sliver now. Read while the keyboard says that size: none of the sheet's
# parts painted outside its paper (each part's middle, where it lies outside
# the sheet's box, is not the sheet's), with ON_KEYBOARD beside it.
PASSING = """(sel) => { const w = document.querySelector(sel), s = w.querySelector('.make-sheet'), r = s.getBoundingClientRect();
  const out = [...s.querySelectorAll('button, textarea, .cmp-left')].filter(e => e.getClientRects().length).map(e => {
    const q = e.getBoundingClientRect(), x = q.left + q.width / 2, y = q.top + q.height / 2;
    if (y >= r.top && y <= r.bottom && x >= r.left && x <= r.right) return null;
    if (y < 0 || y > innerHeight) return null;
    const at = document.elementFromPoint(x, y); return at && s.contains(at) ? (e.textContent.trim() || e.tagName).slice(0, 20) : null; }).filter(Boolean);
  return { sheet: [Math.round(r.top), Math.round(r.bottom)], outside: out }; }"""

# ITS FEET ON EVERY FRAME (no hop): the paper's bottom, the page's height and
# the tools' bottom, read on every frame for 1.2s from now, into window.__feet.
FOOT_WATCH = """(sel) => { const s = document.querySelector(sel + ' .make-sheet'), tl = document.querySelector(sel + ' .cmp-tools'), t0 = performance.now(); window.__feet = [];
  (function f() { window.__feet.push([Math.round(performance.now() - t0), Math.round(s.getBoundingClientRect().bottom), innerHeight, Math.round(tl.getBoundingClientRect().bottom)]);
    if (performance.now() - t0 < 1200) requestAnimationFrame(f); })(); }"""

# THE SHEET'S PARTS, where they are and whether they are what is painted
# there (elementFromPoint at their middle).
PARTS = """() => { const s = document.querySelector('#composeSheet .make-sheet'), r = s.getBoundingClientRect();
  const one = sel => { const e = s.querySelector(sel); if (!e || !e.getClientRects().length) return null; const q = e.getBoundingClientRect();
    const at = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2);
    return { x: Math.round(q.left - r.left), y: Math.round(q.top - r.top), right: Math.round(r.right - q.right), bottom: Math.round(r.bottom - q.bottom),
             w: Math.round(q.width), h: Math.round(q.height), painted: !!at && (at === e || e.contains(at)),
             words: (e.textContent || '').trim().replace(/\\s+/g, ' '), opacity: +getComputedStyle(e).opacity,
             bg: getComputedStyle(e).backgroundColor, ink: getComputedStyle(e).color }; };
  const w = s.querySelector('[data-compose-words]'), cs = getComputedStyle(w);
  const tools = [...s.querySelectorAll('.cmp-tools > *')].filter(e => e.getClientRects().length).map(e => (e.textContent || '').trim().replace(/\\s+/g, ' '));
  const doors = [...s.querySelectorAll('.cmp-doors .make-door')].filter(e => e.getClientRects().length).map(e => { const q = e.getBoundingClientRect();
    return { name: e.querySelector('b').textContent.trim(), kind: e.getAttribute('data-compose-open'), x: Math.round(q.left - r.left), y: Math.round(q.top - r.top),
             w: Math.round(q.width), h: Math.round(q.height) }; });
  return { cancel: one('[data-compose-cancel]'), post: one('[data-compose-post]'), face: one('.cmp-face'), words: one('[data-compose-words]'), doors,
           tools, toolsBox: one('.cmp-tools'), left: one('.cmp-left'), disabled: s.querySelector('[data-compose-post]').getAttribute('aria-disabled'),
           field: { size: cs.fontSize, placeholder: w.getAttribute('placeholder'), max: w.getAttribute('data-limit') },
           say: (s.querySelector('[data-compose-say]') || {}).textContent || '' }; }"""

# THE WORDS IN FOCUS: whether the field is focused and matches :focus-visible
# (a text field always does in Chromium), and the ring it wears there: its
# outline's style (none when it has none) and its shadow.
RING = """() => { const w = document.querySelector('#composeSheet [data-compose-words]'), cs = getComputedStyle(w);
  return { focused: document.activeElement === w, visible: w.matches(':focus-visible'),
           outline: cs.outlineStyle === 'none' || parseFloat(cs.outlineWidth) === 0 ? 'none' : cs.outlineStyle + ' ' + cs.outlineWidth,
           shadow: cs.boxShadow }; }"""

# EVERY WORD on what is painted behind it, every control 44px, every text
# field 16px, in `root` (the site's suites' own reader: the ground composited
# up to the first opaque one, and a word counted only where it is what is
# painted at its middle).
CENSUS = """(root) => {
  const rgba = s => { const m = (s.match(/[\\d.]+/g) || []).map(Number); return m.length >= 3 ? [m[0], m[1], m[2], m.length > 3 ? m[3] : 1] : null; };
  const lum = c => { const v = c.slice(0, 3).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
                     return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  const over = (c, g) => c[3] >= 1 ? c : [0, 1, 2].map(k => c[k] * c[3] + g[k] * (1 - c[3]));
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const ground = e => { const layers = [];
    for (let n = e; n; n = n.parentElement) { const b = rgba(getComputedStyle(n).backgroundColor);
      if (b && b[3] > 0) { layers.push(b); if (b[3] >= 1) break; } }
    let g = [255, 255, 255];
    for (let i = layers.length - 1; i >= 0; i--) { const l = layers[i]; g = [0, 1, 2].map(k => l[k] * l[3] + g[k] * (1 - l[3])); }
    return g; };
  const op = e => { let o = 1; for (let n = e; n; n = n.parentElement) o *= +getComputedStyle(n).opacity; return o; };
  const SKRIBLS = '.skribl-inline, .skribl-inline-line';
  const R = document.querySelector(root); if (!R) return null;
  const out = { read: 0, low: [], small: [], fields: [], lowest: 99 };
  R.querySelectorAll('*').forEach(e => {
    if (!e.getClientRects().length || e.closest('[hidden], .words, .sr, ' + SKRIBLS)) return;
    if (e.closest('[aria-disabled="true"]')) return;   // an inactive control: WCAG 1.4.3 exempts it
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    const isField = e.matches('textarea, input');
    if (!own && !isField) return;
    const r = e.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) return;
    const c = document.elementFromPoint(Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), Math.min(innerHeight - 1, Math.max(0, r.top + r.height / 2)));
    if (!c || !(c === e || e.contains(c) || c.contains(e))) return;
    const g = ground(e), ink = rgba(isField && !e.value ? getComputedStyle(e, '::placeholder').color : getComputedStyle(e).color);
    const k = ratio(over([ink[0], ink[1], ink[2], ink[3] * op(e)], g), g);
    out.read++;
    if (k < out.lowest) out.lowest = Math.round(k * 100) / 100;
    if (k < 4.5) out.low.push((e.className || e.tagName) + ' "' + (e.textContent || e.placeholder || '').trim().slice(0, 30) + '" ' + k.toFixed(2));
  });
  R.querySelectorAll('a[href], button, input, textarea, select, [role=button]').forEach(e => {
    if (!e.getClientRects().length || e.closest('[hidden], .words, .sr, ' + SKRIBLS)) return;
    const r = e.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight) return;
    if (e.matches('.fo-seg > button')) { const mid = r.left + r.width / 2, hit = d => { const x = document.elementFromPoint(mid, r.top + r.height / 2 + d); return !!x && (x === e || e.contains(x)); }; if (r.width >= 44 && hit(0) && hit(-21) && hit(21)) return; }
    if (r.width < 44 || r.height < 44) out.small.push((e.className || e.tagName) + ' "' + (e.textContent || '').trim().slice(0, 20) + '" ' + Math.round(r.width) + 'x' + Math.round(r.height));
  });
  R.querySelectorAll('input[type=text], input:not([type]), input[type=search], textarea, select').forEach(e => {
    if (!e.getClientRects().length) return;
    const fs = parseFloat(getComputedStyle(e).fontSize); if (fs < 16) out.fields.push((e.id || e.name) + ' ' + fs + 'px');
  });
  return out; }"""

# THE DRAFT'S BOX AND ITS GROUND (A of the drawing's edge, the owner, Nov 21; social.js SocialGround): what the
# box's wrapper holds as --plate-ground, what its player says it paints on, what the box wears, the waiting colour.
GROUND = """() => { const w = document.querySelector('[data-compose-draft]'), box = w.querySelector('.skribl-inline'), pl = box && box._skriblInline;
  const probe = document.createElement('i'); probe.style.cssText = 'position:fixed;left:-99px;top:0;width:1px;height:1px;background:var(--draw-wait)';
  document.body.appendChild(probe); const wait = getComputedStyle(probe).backgroundColor; probe.remove();
  return { token: w.style.getPropertyValue('--plate-ground'), says: pl && pl.ground ? pl.ground() : null,
           box: box ? getComputedStyle(box).backgroundColor : null, wait }; }"""
STATE = """() => { const p = window.SkriblInline ? SkriblInline.players() : [];
  const box = document.getElementById('composeDraft'); const me = p.find(x => x.el === box);
  return me ? me.state().state : null; }"""
# PLAYED: playing, or (repeat off to start since Nov 15) a short drawing
# already played through and resting on its end.
PLAYED = """() => { const p = window.SkriblInline ? SkriblInline.players() : [];
  const box = document.getElementById('composeDraft'); const me = p.find(x => x.el === box);
  const s = me ? me.state() : null; return !!s && (s.state === 'playing' || s.elapsedMs > 0); }"""


def unkeyed(body):
    """What Post sent, its own key read and set aside (section 12, A RETRY
    POSTS ONCE): the key is 32 hex digits, or the body is not what was sent."""
    body = dict(body or {})
    key = body.pop("key", None)
    return body if isinstance(key, str) and re.fullmatch(r"[0-9a-f]{32}", key) else {"key": key, **body}


def open_composer(pg, screen="phone"):
    tap(pg, "nav.nav .tab-make", screen)
    pg.wait_for_timeout(700)


def yours(pg, screen="phone", which="drafts"):
    """Yours, and its list `which` (the picker keeps the one last shown)."""
    tap(pg, "#composeSheet [data-compose-yours]", screen)
    pg.wait_for_timeout(700)
    tap(pg, f"#composeSheet [data-compose-pill] button[data-pick={which}]", screen)
    pg.wait_for_timeout(900)


with sync_playwright() as p:
    b = p.chromium.launch()

    # ------------------------------------------------------------------ 1
    if part(1, "one Make, everywhere: the bar and the rail open the composer on every page; Home has no box of its own"):
        try:
            mira = someone(b, "mira", "Mira Okafor")
            st, made = mira.api("POST", "/posts", {"words": "Section 1's post", "payload": drawing(seed=1)})
            post_url = (made or {}).get("go")
            pages = ["/", "/explore", "/activity", "/@mira", post_url or "/", "/you", "/you/posts"]
            where = {}
            for screen in ("phone", "desk"):
                ctx, pg = browser_as(b, mira, screen)
                for path in pages:
                    try:
                        go(pg, path)
                        before = pg.evaluate(SHEET)
                        open_composer(pg, screen)
                        got = pg.evaluate(SHEET)
                        where[(screen, path)] = (before is not None and not before["open"] and not before["two"]
                                                 and got["open"] and got["role"] == "dialog" and got["modal"] == "true"
                                                 and got["focus"] == ("the sheet" if screen == "phone" else "words")
                                                 and all(got["inert"]) and got["expanded"]
                                                 and all(x == "true" for x in got["expanded"]))
                        if not where[(screen, path)]:
                            where[(screen, path)] = {"before": before, "after": got}
                    except Exception as exc:  # noqa: BLE001 -- the row's red
                        where[(screen, path)] = {"stopped": str(exc).splitlines()[0][:100]}
                close_ctx(ctx, pg)
            check("signed in, every page with the bar carries the composer and no two-door sheet, and Make opens it: the"
                  " bar's on a touch phone, the rail's on a desk; a modal dialog; focus on the sheet itself on a touch phone"
                  " (no keyboard asked for: the owner, Nov 20) and on the words' field on a desk; the page behind"
                  " inert (Home, the Gallery, Activity, your page, a post's page, Settings)",
                  len(where) == 2 * len(pages) and all(v is True for v in where.values()),
                  json.dumps({f"{k[0]} {k[1]}": v for k, v in where.items() if v is not True})[:900])
            # A PHONE OPENS IT CALM (the owner, Nov 20, with two pictures of
            # the composer on their iPhone: "Ours opens like 1st shot and
            # should start like 2nd screenshot"). The words took focus as the
            # sheet rose, so the phone raised its keyboard over half of it
            # before anybody had chosen to type. What can be asked here, with
            # no phone keyboard in this box: WHAT HAS FOCUS. A keyboard comes
            # for a field in focus and for nothing else, so on a touch phone
            # nothing that takes typing may hold it as the sheet opens.
            CALM = """() => { const w = document.getElementById('composeSheet'), s = w.querySelector('.make-sheet'), a = document.activeElement;
              const words = w.querySelector('[data-compose-words]'), r = s.getBoundingClientRect(), foot = w.querySelector('.cmp-tools').getBoundingClientRect();
              return { open: w.classList.contains('is-open'), on: a === s ? 'the sheet' : a === words ? 'the words' : a ? a.tagName : null,
                       typing: !!a && (a.matches('input, textarea, select') || a.isContentEditable),
                       named: (document.getElementById(s.getAttribute('aria-labelledby')) || {}).textContent || null,
                       ring: getComputedStyle(s).outlineStyle !== 'none' && parseFloat(getComputedStyle(s).outlineWidth) > 0,
                       kb: getComputedStyle(w).getPropertyValue('--cmp-kb').trim() || '0',
                       foot: Math.round(innerHeight - foot.bottom), bottom: Math.round(innerHeight - r.bottom), tall: Math.round(r.height), screen: innerHeight }; }"""
            calm = {}
            for screen in ("phone", "desk"):
                ctx, pg = browser_as(b, mira, screen)
                try:
                    go(pg, "/")
                    open_composer(pg, screen)
                    calm[screen] = pg.evaluate(CALM)
                    if screen == "phone":
                        # ...and the words take it when they are tapped, as a person would.
                        pg.tap("#composeSheet [data-compose-words]")
                        pg.wait_for_timeout(300)
                        calm["tapped"] = pg.evaluate(CALM)["on"]
                        # Put away and opened again: calm again, not where it was left.
                        pg.keyboard.press("Escape")
                        pg.wait_for_timeout(700)
                        open_composer(pg, screen)
                        calm["again"] = pg.evaluate(CALM)["on"]
                except Exception as exc:  # noqa: BLE001 -- the row's red
                    calm[screen] = {"stopped": str(exc).splitlines()[0][:120]}
                close_ctx(ctx, pg)
            ph, dk = calm.get("phone") or {}, calm.get("desk") or {}
            check("a touch phone opens the composer CALM (the owner, Nov 20): focus is on the sheet itself, the dialog \"Make a"
                  " post\", so nothing that takes typing holds it and no keyboard is asked for; no ring round the sheet; it"
                  " stands at its full height, its foot on the screen's own, the tools within a row of it; a tap on the words"
                  " gives them focus, and opened again it is calm again",
                  bool(ph.get("open") and ph.get("on") == "the sheet" and ph.get("typing") is False and ph.get("named") == "Make a post"
                       and ph.get("ring") is False and ph.get("kb") in ("0", "0px") and ph.get("bottom") == 0
                       and 0 <= (ph.get("foot") if ph.get("foot") is not None else -1) <= 40 and (ph.get("tall") or 0) >= 0.85 * (ph.get("screen") or 1e9)
                       and calm.get("tapped") == "the words" and calm.get("again") == "the sheet"),
                  json.dumps({k: calm.get(k) for k in ("phone", "tapped", "again")}))
            check("...and on a desk, where the keyboard is its own, the words take focus as the composer opens, as they did",
                  bool(dk.get("open") and dk.get("on") == "the words" and dk.get("typing") is True), json.dumps(dk))
            rests = {}
            for screen in ("phone", "desk"):
                ctx, pg = browser_as(b, mira, screen)
                go(pg, "/explore")
                open_composer(pg, screen)
                rests[screen] = pg.evaluate(SHEET)
                close_ctx(ctx, pg)
            ph, dk = rests["phone"], rests["desk"]
            check("on a phone it rises almost to the top (5vh short of it, 43.7px), the screen's whole width, to the"
                  " bottom; on a desk a 600px card in the middle of the screen",
                  abs(ph["top"] - 874 * 0.05) <= 1 and ph["bottom"] == 874 and ph["left"] == 0 and ph["right"] == 402
                  and dk["width"] == 600 and abs((dk["left"] + dk["right"]) / 2 - 640) <= 2
                  and abs((dk["top"] + dk["bottom"]) / 2 - 430) <= 2,
                  f"phone {[ph[k] for k in ('top', 'bottom', 'left', 'right')]}; desk {[dk[k] for k in ('top', 'bottom', 'left', 'right', 'width')]}")
            # HOME HAS NO BOX AT THE TOP (the owner's "All yes", Nov 14: "Why not make as way to post?"): its pill
            # is the first thing under the header, nothing of a box is in the page, and the bar's Make opens the
            # composer, the field focused.
            ctx, pg = browser_as(b, mira)
            go(pg, "/")
            home = pg.evaluate("""() => { const top = document.querySelector('body > .top').getBoundingClientRect().bottom,
                pill = document.querySelector('[data-home-pill]'), card = document.querySelector('.post-card');
              const p = pill && pill.getBoundingClientRect(), c = card && card.getBoundingClientRect();
              return { box: document.querySelectorAll('[data-compose-row], [data-compose-go], .cmp-row-say').length,
                say: document.body.innerText.includes('Say something, then draw it'),
                pill: p ? Math.round(p.top - top) : null, card: c ? Math.round(c.top - p.bottom) : null }; }""")
            press(pg, "nav.nav .tab-make")
            pg.wait_for_timeout(700)
            by_make = pg.evaluate(SHEET)
            close_ctx(ctx, pg)
            check("Home has no box at the top: nothing of one in the page, its pill the first thing under the header and its"
                  " posts under the pill, and the bar's Make opens the composer (the owner's \"All yes\", Nov 14), on a"
                  " touch phone with focus on the sheet itself",
                  home["box"] == 0 and not home["say"] and home["pill"] is not None and 0 <= home["pill"] <= 24
                  and home["card"] is not None and 0 <= home["card"] <= 24 and by_make["open"] and by_make["focus"] == "the sheet",
                  f"Home {home}; by Make {by_make and {k: by_make[k] for k in ('open', 'focus')}}")
            nctx, npg = browser_as(b, None)
            go(npg, "/")
            raw = urllib.request.urlopen(BASE + "/explore", timeout=20).read().decode()
            press(npg, "nav.nav .tab-make")
            npg.wait_for_timeout(700)
            nobody = npg.evaluate("""() => { const c = document.getElementById('composeSheet');
              return { two: !!document.getElementById('makeSheet'), composer: !!c && c.classList.contains('is-open') }; }""")
            close_ctx(nctx, npg)
            # SIGNED OUT, MAKE IS MAKE since Dec 9 (the cohesion review's third decision; section 13).
            check("signed out, the bar's Make opens the same composer (section 13 says the rest), and no page holds the"
                  " two-door sheet, in the page or its source",
                  nobody == {"two": False, "composer": True} and "composeSheet" in raw and "makeSheet" not in raw, f"{nobody}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(1, exc)

    # ------------------------------------------------------------------ 2
    if part(2, "it glides, read on every frame, never a jump; Reduce Motion still; Yours and back keep the sheet's box"):
        try:
            mira = someone(b, "mira", "Mira Okafor")
            ctx, pg = browser_as(b, mira)
            go(pg, "/explore")
            frames = pg.evaluate(GLIDE, ["nav.nav .tab-make", 900])
            rest = pg.evaluate(SHEET)
            up = glide(frames, rest["top"], 874)
            check("on a phone it glides up from below the screen to where it rests, on many frames, one way, never a jump",
                  up["from"] >= 873 and abs(up["to"] - rest["top"]) <= 0.5 and up["positions"] >= 8 and up["one way"]
                  and up["biggest step"] <= 0.3 * up["travel"], json.dumps(up))
            frames = pg.evaluate(GLIDE, ["Cancel", 900])
            shut = pg.evaluate(SHEET)
            down = glide([f for f in frames if not f[2]], 874, rest["top"])
            check("Cancel puts it away, gliding down the same way, focus back on the bar's Make, the page no longer inert",
                  shut["hidden"] and down["positions"] >= 6 and down["one way"] and down["biggest step"] <= 0.35 * down["travel"]
                  and pg.evaluate("() => document.activeElement.classList.contains('tab-make')") and not any(shut["inert"]),
                  f"{json.dumps(down)}; hidden {shut['hidden']}; inert {shut['inert']}")
            # Yours and back: the sheet keeps its box on every frame.
            open_composer(pg)
            there = pg.evaluate(SWAP, ["#composeSheet [data-compose-yours]", 700, True])
            back = pg.evaluate(SWAP, ["#composeSheet [data-compose-back]", 700, True])
            a, z = swap_ok(there, "pick"), swap_ok(back, "write")
            focus = pg.evaluate("() => document.activeElement.textContent.trim()")
            close_ctx(ctx, pg)
            check("Yours and Back: the sheet keeps its box on every frame; the words fade out on several frames before \"Use"
                  " one you made\" fades in on several, never both seen, and back the same way, focus on Yours again",
                  all(x["one box"] and x["fading out"] >= 3 and x["fading in"] >= 3 and x["both seen"] == 0 and x["ends"] == [0, 1]
                      for x in (a, z)) and focus == "Yours",
                  f"to Yours {a}; back {z}; focus {focus!r}")
            ctx, pg = browser_as(b, mira, "desk")
            go(pg, "/explore")
            frames = pg.evaluate(GLIDE, ["nav.nav .tab-make", 700])
            rest = pg.evaluate(SHEET)
            seen = [f for f in frames if f[1] > 0.02]
            tops = [f[0] for f in seen]
            rises = all(b_ <= a_ for a_, b_ in zip(tops, tops[1:])) and tops and tops[0] - rest["top"] <= 28.5 and abs(tops[-1] - rest["top"]) <= 0.5
            check("on a desk the card rises a little (28px at most) as it fades in, never jumping",
                  rises and len({round(f[1], 2) for f in frames}) >= 4 and len(set(tops)) >= 4,
                  f"tops while seen {tops[:3]}…{tops[-2:]}, rests {rest['top']}; opacities {len({round(f[1], 2) for f in frames})}")
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, mira, reduced=True)
            go(pg, "/explore")
            frames = pg.evaluate(GLIDE, ["nav.nav .tab-make", 700])
            still = pg.evaluate(SHEET)
            gone = pg.evaluate(GLIDE, ["Cancel", 700])
            seen_up = sorted({f[0] for f in frames if f[1] > 0.02})
            seen_down = sorted({f[0] for f in gone if not f[2] and f[1] > 0.02})
            fades = (len({round(f[1], 2) for f in frames}), len({round(f[1], 2) for f in gone if not f[2]}))
            open_composer(pg)
            r_there = swap_ok(pg.evaluate(SWAP, ["#composeSheet [data-compose-yours]", 700, True]), "pick")
            close_ctx(ctx, pg)
            check("under Reduce Motion it does not move: it fades in where it rests and fades out there, every frame; Yours"
                  " is the same fades, the sheet still",
                  still["open"] and len(seen_up) == 1 and abs(seen_up[0] - still["top"]) <= 0.5 and seen_down == seen_up
                  and min(fades) >= 3 and r_there["one box"] and r_there["both seen"] == 0 and r_there["ends"] == [0, 1],
                  f"opening, its tops {seen_up[:3]}; closing {seen_down[:3]}; opacities {fades}; Yours {r_there}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(2, exc)

    # ------------------------------------------------------------------ 3
    if part(3, "the sheet: Cancel and Post, Draw and Flip at its top, your face beside the words, Yours and 500; the keyboard"):
        try:
            mira = someone(b, "mira", "Mira Okafor")
            looks = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    ctx, pg = browser_as(b, mira, screen, scheme)
                    sent = []
                    pg.on("request", lambda r: sent.append(r.url) if r.method == "POST" and r.url.endswith("/posts") else None)
                    go(pg, "/explore")
                    open_composer(pg, screen)
                    look = pg.evaluate(PARTS)
                    tap(pg, "#composeSheet [data-compose-post]", screen)
                    pg.wait_for_timeout(300)
                    look["pressed"] = pg.evaluate(PARTS)["say"]
                    pg.fill("#composeSheet [data-compose-words]", "A slow snail for a slow Saturday.")
                    pg.wait_for_timeout(200)
                    after = pg.evaluate(PARTS)
                    look["typed"] = after["left"]["words"]
                    look["lit"] = after["disabled"]
                    look["ring"] = pg.evaluate(RING)
                    look["sent"] = len(sent)
                    looks[f"{screen} {scheme}"] = look
                    close_ctx(ctx, pg)
            # WAITING, CRISP (No dinge, the owner's "All yes", Nov 16): Post waits on
            # the second button's lilac in the chosen violet, at full strength; it
            # faded the purple to 45%. (Dark's violet is the editors' #dad1ff
            # since the colour audit's choice 6; the site's copy was #d4c9ff.
            # Light's is the Gallery's chosen ink since Nov 24, #301c8c, 7:1.)
            WAIT = {"light": ("rgb(231, 224, 255)", "rgb(48, 28, 140)"), "dark": ("rgb(51, 42, 88)", "rgb(218, 209, 255)")}
            bad = {}
            for k, v in looks.items():
                c, po = v["cancel"], v["post"]
                ok = (c and c["words"] == "Cancel" and c["x"] <= 16 and c["y"] <= 20 and c["painted"] and c["h"] >= 44
                      and po and po["words"] == "Post" and po["right"] <= 16 and abs((po["y"] + po["h"] / 2) - (c["y"] + c["h"] / 2)) <= 1
                      and po["painted"] and v["disabled"] == "true" and po["opacity"] == 1
                      and po["bg"] == WAIT[k.split()[1]][0] and po["ink"] == WAIT[k.split()[1]][1]
                      and v["face"] and v["face"]["w"] == 40 and v["words"] and v["words"]["x"] == v["face"]["x"] + 52
                      and v["field"] == {"size": "18px", "placeholder": "Say something…", "max": "500"}
                      and v["tools"] == ["Yours", "500 characters left"] and v["toolsBox"]["bottom"] <= 32
                      and [(d["name"], d["kind"]) for d in v["doors"]] == [("Draw", "pad"), ("Flip", "flip"), ("Bloob", "bloob")]
                      and all(abs(d["w"] - v["doors"][0]["w"]) <= 1 and d["y"] == v["doors"][0]["y"] and abs(d["h"] - v["doors"][0]["h"]) <= 1 for d in v["doors"])
                      and all(z["x"] >= a["x"] + a["w"] for a, z in zip(v["doors"], v["doors"][1:]))
                      and v["doors"][0]["y"] >= c["y"] + c["h"] and v["doors"][0]["y"] + v["doors"][0]["h"] < v["words"]["y"]
                      and v["left"]["right"] <= 16 and v["pressed"] == "Say something or draw something first, then Post."
                      and v["typed"] == "467 characters left" and v["lit"] == "false" and v["sent"] == 0)
                if not ok:
                    bad[k] = v
            check("as the mock drew it: Cancel at the top left and Post at the top right on its line, waiting on the"
                  " second button's lilac in the chosen violet at full strength (No dinge) with nothing said or drawn, a press saying what is missing and sending nothing, and lit once there are words"
                  " (words alone are a post: the owner's \"I like your pick\", Nov 16); your face (40) beside \"Say"
                  " something…\" (18px, 500 at most); Draw, Flip and a Bloob as equal cards side by side under the top and over"
                  " the words (the owner's 1A, Dec 11, and their third door, Dec 31: this site's first person is its admin, who has it), Yours along the bottom, the characters left at its end, 500, then 467"
                  " after 33 typed; phone and desk, light and dark",
                  not bad, json.dumps(bad)[:1200])
            ringed = {k: v["ring"] for k, v in looks.items() if v["ring"] != {"focused": True, "visible": True, "outline": "none", "shadow": "none"}}
            check("no box around the words: \"Say something…\" in focus wears no ring (the sheet is the box, the caret says"
                  " where you type), though the site's text boxes wear theirs (#934); phone and desk, light and dark",
                  len(looks) == 4 and not ringed, json.dumps(ringed)[:600])
            kctx, kpg = browser_as(b, mira, init=KEYBOARD)
            go(kpg, "/explore")
            open_composer(kpg)
            before_kb = kpg.evaluate(ON_KEYBOARD, "#composeSheet")
            kpg.evaluate("() => window.__keyboard(336)")
            kpg.wait_for_timeout(500)
            on_kb = kpg.evaluate(ON_KEYBOARD, "#composeSheet")
            kpg.evaluate("() => window.__keyboard(0)")
            kpg.wait_for_timeout(500)
            off_kb = kpg.evaluate(ON_KEYBOARD, "#composeSheet")
            kpg.evaluate("() => window.__keyboard(300, 2)")
            kpg.wait_for_timeout(500)
            zoomed = kpg.evaluate("() => Math.round(document.querySelector('#composeSheet .cmp-tools').getBoundingClientRect().bottom)")
            close_ctx(kctx, kpg)
            check("ON A PHONE'S KEYBOARD THE SHEET'S PAPER RUNS DOWN BEHIND IT (the owner's picture, Nov 20: Home showed"
                  " between the sheet's foot and the keyboard's own bar): the paper still ends at the screen's foot, and"
                  " what is painted where the keyboard is, top, middle and bottom, is the sheet's own paper, never the"
                  " page; its tools ride 16px above the keyboard as they sat above the screen's foot, the field in view,"
                  " its top where it was; it all goes back down with the keyboard; a pinch's zoom is no keyboard (a"
                  " stand-in visual viewport: this box has no phone keyboard)",
                  before_kb["paper"] == 874 and before_kb["tools"] == 858
                  and on_kb["paper"] == 874 and on_kb["band"] == ["paper", "paper", "paper"]
                  and abs(on_kb["tools"] - (on_kb["floor"] - 16)) <= 1 and on_kb["field"] < on_kb["floor"]
                  and abs(on_kb["top"] - 44) <= 1 and off_kb["paper"] == 874 and off_kb["tools"] == 858 and zoomed == 858,
                  f"before {before_kb}; on a 336px keyboard {on_kb}; after {off_kb}; zoomed, the tools at {zoomed}")
            # A keyboard that passes through a size and says nothing once it rests (the owner's iPhone, Nov 14).
            kctx, kpg = browser_as(b, mira, init=KEYBOARD)
            go(kpg, "/explore")
            open_composer(kpg)
            kpg.evaluate("() => window.__keyboard(780)")
            kpg.wait_for_timeout(450)
            passing = kpg.evaluate(PASSING, "#composeSheet")
            passing.update({k: v for k, v in kpg.evaluate(ON_KEYBOARD, "#composeSheet").items() if k in ("paper", "band", "top")})
            kpg.evaluate("() => window.__keyboardQuiet(336)")
            kpg.wait_for_timeout(2400)
            rests = kpg.evaluate(ON_KEYBOARD, "#composeSheet")
            close_ctx(kctx, kpg)
            check("a keyboard that passes through a size and says nothing once it rests: meanwhile the sheet is no sliver"
                  " (its paper at the screen's foot, its top where it was, the sheet's own paper painted all the way down"
                  " where the keyboard says it is) and nothing of it is painted outside its paper; then, with no word from"
                  " the keyboard, its tools ride above where the keyboard rests (the owner's iPhone, Nov 14; stood in)",
                  passing["paper"] == 874 and abs(passing["top"] - 44) <= 1 and passing["band"] == ["paper", "paper", "paper"]
                  and not passing["outside"]
                  and rests["paper"] == 874 and abs(rests["tools"] - (rests["floor"] - 16)) <= 1 and abs(rests["top"] - 44) <= 1
                  and rests["band"] == ["paper", "paper", "paper"],
                  f"passing through 780px: {passing}; at rest on 336px: {rests}")
            # CHROME ON AN IPHONE (the owner's screenshots, Nov 14: the bar sat on the keyboard): the page itself
            # shrinks for the keyboard, after the visual viewport did and without a word from it. The keyboard
            # is not to be taken off twice: the sheet fills what is left, its foot on the keyboard. Read after
            # the second reading's timers have run out, so the layout viewport's own change is what is heard.
            kctx, kpg = browser_as(b, mira, init=KEYBOARD)
            go(kpg, "/explore")
            open_composer(kpg)
            kpg.evaluate("() => window.__keyboard(336)")
            kpg.wait_for_timeout(2600)
            kpg.set_viewport_size({"width": 402, "height": 874 - 336})
            kpg.wait_for_timeout(700)
            chrome = kpg.evaluate("""() => { const s = document.querySelector('#composeSheet .make-sheet').getBoundingClientRect(),
              t = document.querySelector('#composeSheet .cmp-tools').getBoundingClientRect(), w = document.querySelector('[data-compose-words]').getBoundingClientRect();
              return { bottom: Math.round(s.bottom), tools: Math.round(t.bottom), field: Math.round(w.bottom), floor: innerHeight, top: Math.round(s.top) }; }""")
            close_ctx(kctx, kpg)
            check("Chrome on an iPhone, where the page itself shrinks for the keyboard after the visual viewport did, saying"
                  " nothing: the keyboard is taken off once, the sheet's foot on it and its words and tools in view (the"
                  " owner's screenshots, Nov 14; stood in)",
                  abs(chrome["bottom"] - chrome["floor"]) <= 1 and chrome["tools"] <= chrome["floor"] and chrome["field"] < chrome["tools"]
                  and chrome["top"] < 60,
                  f"page shrunk to {chrome['floor']}: {chrome}")
            # NO HOP ON THE WAY: Chrome shrinking the page a moment after the visual viewport, the sheet's foot read
            # on every frame never rises above the keyboard (the page's own change is taken at once, not glided to).
            kctx, kpg = browser_as(b, mira, init=KEYBOARD)
            go(kpg, "/explore")
            open_composer(kpg)
            kpg.wait_for_timeout(2600)
            kpg.evaluate(FOOT_WATCH, "#composeSheet")
            kpg.evaluate("() => window.__keyboard(336)")
            kpg.wait_for_timeout(60)
            kpg.set_viewport_size({"width": 402, "height": 874 - 336})
            kpg.wait_for_timeout(1300)
            feet = kpg.evaluate("() => window.__feet")
            close_ctx(kctx, kpg)
            line = 874 - 336
            above = [f for f in feet if f[1] < line - 2 or f[3] < line - 16 - 2]
            check("no hop on the way: Chrome shrinking the page a moment after the visual viewport, the sheet's paper and"
                  " its tools, read on every frame, never rise above where they rest on the keyboard (the tools 16px over"
                  " its line), and rest there (stood in)",
                  len(feet) >= 30 and not above and feet and abs(feet[-1][1] - line) <= 1 and abs(feet[-1][3] - (line - 16)) <= 1,
                  f"{len(feet)} frames; above the keyboard's line ({line}) or the tools above {line - 16}: {above[:6]}; last {feet[-1:] if feet else None}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(3, exc)

    # ------------------------------------------------------------------ 4
    if part(4, "Draw and Flip: Skribl's editor over the sheet; Add hands the drawing back, playing; Edit, Remove, Post"):
        try:
            mira = someone(b, "mira", "Mira Okafor")
            ctx, pg = browser_as(b, mira)
            go(pg, "/@mira")
            open_composer(pg)
            tap(pg, "#composeSheet [data-compose-open=pad]")
            fr = editor_frame(pg, "skribl-pad")
            src = pg.evaluate("() => document.querySelector('#composePad iframe').getAttribute('src')")
            sheet = add_from_pad(pg, fr) if fr else {}
            pg.wait_for_timeout(600)
            got = pg.evaluate(SHEET)
            state, played = pg.evaluate(STATE), pg.evaluate(PLAYED)
            parts_ = pg.evaluate(PARTS)
            g_in = pg.evaluate(GROUND)
            check("Draw opens Skribl's Pad over the sheet in compose mode, asking for no gallery tick (compose=1, no"
                  " gallery=1; the walkthrough's mocks, choice 2), its sheet saying Add to post with no gallery checkbox and"
                  " Viewers start at still asked; Add hands the drawing back into the sheet's own in-post player, PLAYING, Post"
                  " lit, Edit drawing and Remove under it, focus on Edit drawing, the editor gone",
                  bool(fr) and "compose=1" in (src or "") and "gallery=1" not in (src or "") and sheet.get("label") == "Add to post"
                  and sheet.get("box") is False and sheet.get("speed") is True
                  and got["open"] and got["att"] == {"kind": "payload", "id": None} and (state == "playing" or played)
                  and parts_["disabled"] == "false" and got["focus"] == "Edit drawing"
                  and pg.evaluate("() => document.getElementById('composePad').hidden"),
                  f"src {src}; sheet {sheet}; attached {got['att']}; player {state}; Post aria-disabled {parts_['disabled']}; focus {got['focus']}")
            pg.evaluate("""() => { window.__loads = 0; const f = document.querySelector('#composePad iframe');
              f.contentWindow.addEventListener('message', e => { if (e.data && e.data.type === 'skribl:compose:load') window.__loads++; }); }""")
            doors_with = pg.evaluate("() => [...document.querySelectorAll('#composeSheet [data-compose-open]')].filter(e => e.getClientRects().length).length")
            tap(pg, "#composeSheet [data-compose-yours]")
            pg.wait_for_timeout(500)
            one = pg.evaluate("() => ({ said: document.querySelector('[data-compose-say]').textContent, flip: !document.getElementById('composeFlip').hidden, doors: " + str(doors_with) + " })")
            tap(pg, "#composeSheet [data-compose-edit]")
            pg.wait_for_timeout(900)
            reopened = pg.evaluate("() => ({ open: !document.getElementById('composePad').hidden, loads: window.__loads })")
            fr2 = editor_frame(pg, "skribl-pad")
            if fr2:
                fr2.click("#composeCloseBtn")
                pg.wait_for_timeout(700)
            tap(pg, "#composeSheet [data-compose-remove]")
            pg.wait_for_timeout(400)
            removed = pg.evaluate("""() => ({ att: SocialComposer.attached(), shown: !document.querySelector('[data-compose-draft]').hidden,
              post: document.querySelector('[data-compose-post]').getAttribute('aria-disabled'),
              frame: document.querySelector('#composePad iframe').getAttribute('src') })""")
            # THE DRAFT'S BOX IS THE DRAWING'S OWN PAPER TO ITS EDGE (A of "The Drawing's Edge", the owner, Nov 21).
            # A draft is handed to the player as it is, so the page was never told its ground and the box kept
            # the waiting lilac round the picture; the wrapper takes it from the player now.
            g_out = pg.evaluate(GROUND)
            rgb = lambda h: "rgb(%d, %d, %d)" % tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))  # noqa: E731
            check("the draft's box is the drawing's own paper to its edge: with a drawing attached, its wrapper holds the"
                  " ground the player says it paints (the one colour a page may use) and the box wears it, not the waiting"
                  " colour; removed, the wrapper holds none and the box waits again",
                  bool(re.fullmatch(r"#[0-9a-f]{6}", g_in.get("token") or "")) and g_in["token"] == g_in.get("says")
                  and g_in.get("box") == rgb(g_in["token"]) and g_in["box"] != g_in.get("wait")
                  and g_out.get("token") == "" and g_out.get("box") == g_out.get("wait"),
                  f"attached {g_in}; removed {g_out}")
            check("with a drawing attached Draw and Flip step aside (a post holds one) and Yours says so and opens nothing;"
                  " Edit drawing reopens the Pad with the drawing put back in it (a load message); Remove takes it away, Post"
                  " dim again, and the frame is let go",
                  one == {"said": "A post holds one drawing. Remove this one to use another.", "flip": False, "doors": 0}
                  and reopened["open"] and reopened["loads"] >= 1
                  and removed == {"att": None, "shown": False, "post": "true", "frame": "about:blank"},
                  f"a second tool {one}; reopened {reopened}; removed {removed}")
            tap(pg, "#composeSheet [data-compose-open=flip]")
            ffr = editor_frame(pg, "/flip?")
            fsrc = pg.evaluate("() => document.querySelector('#composeFlip iframe').getAttribute('src')")
            fopen = pg.evaluate("() => !document.getElementById('composeFlip').hidden")
            if ffr:
                ffr.click("#composeCloseBtn")
                pg.wait_for_timeout(700)
            check("Flip opens Skribl's Flip over the sheet the same way (compose=1, no gallery=1), and its × puts it away, the sheet"
                  " still there",
                  bool(ffr) and fopen and "compose=1" in (fsrc or "") and "gallery=1" not in (fsrc or "")
                  and pg.evaluate("() => document.getElementById('composeFlip').hidden") and pg.evaluate(SHEET)["open"],
                  f"frame {bool(ffr)}; src {fsrc}; open {fopen}")
            tap(pg, "#composeSheet [data-compose-open=pad]")
            fr3 = editor_frame(pg, "skribl-pad")
            if fr3:
                add_from_pad(pg, fr3)
            pg.fill("#composeSheet [data-compose-words]", "Day 12. The beard took longer than the skull.")
            try:
                with pg.expect_navigation(timeout=30000):
                    tap(pg, "#composeSheet [data-compose-post]")
            except Exception as exc:  # noqa: BLE001
                ERRS.append(f"post did not go: {str(exc).splitlines()[0][:100]}")
            pg.wait_for_timeout(1000)
            url = pg.evaluate("() => location.pathname")
            row = db("select p.words, p.skribl_id, pe.handle from social_posts p join social_people pe on pe.id = p.person_id"
                     " where p.public_id = ?", (url.rsplit("/", 1)[-1],))
            sk = db("select visibility, title, user_id from skribl_posts where public_id = ?", (row[0][1],)) if row else []
            close_ctx(ctx, pg)
            check("Post sends the words and the drawing as one post and lands on its page: its row (the words as typed), its"
                  " skribl through create_post (unlisted without the tick, titled by the words, the person its author)",
                  url.startswith("/p/") and row and row[0][0] == "Day 12. The beard took longer than the skull."
                  and row[0][2] == "mira" and sk and sk[0][0] == "unlisted" and sk[0][1] == row[0][0]
                  and sk[0][2] == db("select public_id from social_people where handle = 'mira'")[0][0],
                  f"url {url}; row {row}; skribl {sk}")
            rctx, rpg = browser_as(b, mira, reduced=True)
            go(rpg, "/explore")
            open_composer(rpg)
            sid = mira.skribl("Still, please", seed=4)
            rpg.goto(BASE + "/explore")
            rpg.wait_for_timeout(500)
            open_composer(rpg)
            yours(rpg, which="drawings")
            tap(rpg, f"#composeSheet [data-pick-drawing='{sid}']")
            rpg.wait_for_timeout(1200)
            still = rpg.evaluate(STATE)
            close_ctx(rctx, rpg)
            check("under Reduce Motion the drawing attached does not play: it rests, finished",
                  still in ("idle", "paused"), f"its player {still}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(4, exc)

    # ------------------------------------------------------------------ 5
    if part(5, "Yours: Drafts | Drawings, yours alone; a drawing attached as it is; a draft through its editor"):
        try:
            ana = someone(b, "ana", "Ana Ruiz")
            ben = someone(b, "ben", "Ben Cho")
            d_old = ana.draft("Pip at the window", seed=2)
            time.sleep(1.1)
            d_new = ana.draft("A snail for Theo", n=52, seed=3)
            ben.draft("Ben's own draft", seed=4)
            loose = ana.skribl("A slow snail", "public", seed=1)
            hidden = ana.skribl("Kept to its link", "unlisted", seed=2)
            theirs = ben.skribl("Ben's drawing", "public", seed=3)
            st, made = ana.api("POST", "/posts", {"words": "Ana's post", "payload": drawing(seed=5)})
            in_post = db("select skribl_id from social_posts where public_id = ?", ((made or {}).get("post"),))
            in_post = in_post[0][0] if in_post else None
            ana.pg.goto(BASE + "/@ana")
            ana.pg.wait_for_timeout(400)
            face_st, face = ana.api("POST", "/you/face", {"payload": drawing(seed=6)})
            st_c, cm = ben.api("POST", f"/p/{(made or {}).get('post')}/comments", {"words": "", "payload": drawing(seed=7)})
            ana_answer_st, _ = ana.api("POST", f"/p/{(made or {}).get('post')}/comments",
                                       {"words": "A drawing back", "payload": drawing(seed=8)})
            ana_cm = db("select c.skribl_id from social_comments c join social_people p on p.id = c.person_id"
                        " where p.handle = 'ana' and c.skribl_id is not null")
            extra = [ana.skribl(f"Older {i}", "public", seed=10 + i) for i in range(24)]
            ctx, pg = browser_as(b, ana)
            go(pg, "/explore")
            open_composer(pg)
            tap(pg, "#composeSheet [data-compose-yours]")
            pg.wait_for_timeout(1500)
            pick = pg.evaluate("""() => { const s = document.querySelector('#composeSheet [data-compose-view=pick]');
              const seg = s.querySelector('[data-compose-pill]');
              return { title: s.querySelector('.cmp-pick-title').textContent, pill: [...seg.querySelectorAll('button')].map(b => [b.textContent, b.getAttribute('aria-pressed')]),
                drafts: [...s.querySelectorAll('[data-compose-list=drafts] .gal-tile')].map(t => [t.tagName, t.getAttribute('data-pick-draft'), t.querySelector('b').textContent, t.querySelector('.gal-when').textContent]),
                focus: document.activeElement.textContent.trim() }; }""")
            check("Yours opens \"Use one you made\": Back, its title, the one pill Drafts | Drawings with Drafts pressed, and your"
                  " drafts, newest first, each a button with its title and \"Pad · saved just now\", none of anybody else's",
                  pick["title"] == "Use one you made" and pick["pill"] == [["Drafts", "true"], ["Drawings", "false"]]
                  and pick["drafts"] == [["BUTTON", d_new, "A snail for Theo", "Pad · saved just now"],
                                         ["BUTTON", d_old, "Pip at the window", "Pad · saved just now"]]
                  and pick["focus"] == "Back",
                  json.dumps(pick)[:600])
            tap(pg, "#composeSheet [data-compose-pill] button[data-pick=drawings]")
            pg.wait_for_timeout(1200)
            first = pg.evaluate("""() => ({ ids: [...document.querySelectorAll('#composeSheet [data-compose-list=drawings] [data-pick-drawing]')].map(t => t.getAttribute('data-pick-drawing')),
              tags: [...new Set([...document.querySelectorAll('#composeSheet [data-compose-list=drawings] .gal-tile')].map(t => t.tagName))],
              more: !document.querySelector('#composeSheet [data-compose-more]').hidden,
              drafts: document.querySelector('#composeSheet [data-compose-list=drafts]').hidden,
              pill: [...document.querySelectorAll('#composeSheet [data-compose-pill] button')].map(b => b.getAttribute('aria-pressed')) })""")
            tap(pg, "#composeSheet [data-compose-more]")
            pg.wait_for_timeout(1200)
            every = pg.evaluate("""() => ({ ids: [...document.querySelectorAll('#composeSheet [data-compose-list=drawings] [data-pick-drawing]')].map(t => t.getAttribute('data-pick-drawing')),
              more: !document.querySelector('#composeSheet [data-compose-more]').hidden })""")
            mine = set(extra) | {loose, hidden}
            never = {in_post, theirs, (face or {}).get("face")} | {r[0] for r in ana_cm}
            check("Drawings: your drawings shared outside a post, newest first, the one kept to its link too, as the Gallery's"
                  " tiles, each a button; never your post's drawing, your face, your drawing answer, or anybody else's; 24 a"
                  " page, Load more bringing the rest",
                  first["tags"] == ["BUTTON"] and len(first["ids"]) == 24 and first["more"] and first["drafts"]
                  and first["pill"] == ["false", "true"] and set(every["ids"]) == mine and len(every["ids"]) == 26
                  and not every["more"] and not (never & set(every["ids"])) and every["ids"][:2] == [extra[-1], extra[-2]],
                  f"first page {len(first['ids'])} {first['tags']} more {first['more']}; all {len(every['ids'])}, the right ones"
                  f" {set(every['ids']) == mine}, any never {never & set(every['ids'])}; face {face_st} answer {st_c}/{ana_answer_st}")
            tap(pg, f"#composeSheet [data-pick-drawing='{loose}']")
            pg.wait_for_timeout(1400)
            got = pg.evaluate(SHEET)
            state, played = pg.evaluate(STATE), pg.evaluate(PLAYED)
            edit = pg.evaluate("() => document.querySelector('[data-compose-edit]').getClientRects().length")
            check("a drawing picked is attached as it is: the words' view back, the drawing PLAYING in the sheet's player, no"
                  " Edit drawing (it is posted as it is), Remove ready (focused), Post lit",
                  got["views"] == ["write"] and got["att"] == {"kind": "skribl", "id": loose} and (state == "playing" or played)
                  and edit == 0 and got["focus"] == "Remove"
                  and pg.evaluate("() => document.querySelector('[data-compose-post]').getAttribute('aria-disabled')") == "false",
                  f"views {got['views']}; attached {got['att']}; player {state}; Edit shown {edit}; focus {got['focus']}")
            tap(pg, "#composeSheet [data-compose-remove]")
            pg.wait_for_timeout(400)
            yours(pg)
            tap(pg, f"#composeSheet [data-pick-draft='{d_new}']")
            fr = editor_frame(pg, "skribl-pad")
            if fr:
                try:
                    fr.wait_for_function("() => typeof strokes !== 'undefined' && strokes.length > 0", timeout=10000)
                except Exception:
                    pass
            opened = pg.evaluate("""() => ({ src: document.querySelector('#composePad iframe').getAttribute('src'),
              pad: !document.getElementById('composePad').hidden })""")
            ink = fr.evaluate("() => typeof strokes !== 'undefined' ? strokes.length : null") if fr else None
            if fr:
                fr.click("#composeCloseBtn")
                pg.wait_for_timeout(700)
            under = pg.evaluate(SHEET)
            check("a draft picked opens in the editor that made it, over the sheet, the draft on its canvas (?draft=<id>, its"
                  " 52 points); closing the editor is back in the picker",
                  opened["pad"] and opened["src"].endswith("draft=" + d_new) and ink == 52 and under["views"] == ["pick"]
                  and under["att"] is None,
                  f"opened {opened}; ink {ink}; after closing it, views {under['views']}, attached {under['att']}")
            tap(pg, f"#composeSheet [data-pick-draft='{d_new}']")
            pg.wait_for_timeout(1500)
            fr = editor_frame(pg, "skribl-pad")
            if fr:
                try:
                    fr.wait_for_function("() => typeof strokes !== 'undefined' && strokes.length > 0", timeout=10000)
                except Exception:
                    pass
                pg.wait_for_timeout(400)
                fr.click("#postBtn")
                pg.wait_for_timeout(700)
                fr.evaluate(TO_POST)
                fr.click("#postSubmitBtn")
                pg.wait_for_timeout(1500)
            got = pg.evaluate(SHEET)
            state, played = pg.evaluate(STATE), pg.evaluate(PLAYED)
            close_ctx(ctx, pg)
            check("Add to post attaches the draft, PLAYING in the sheet's player, the words' view back, Edit drawing ready",
                  got["att"] == {"kind": "payload", "id": None} and got["views"] == ["write"] and (state == "playing" or played)
                  and got["focus"] == "Edit drawing",
                  f"attached {got['att']}; views {got['views']}; player {state}; focus {got['focus']}")
            asked = {}
            for who_, path in ((None, "/make/yours?tab=drafts"), (ana, "/make/yours?tab=nope"),
                               (ben, "/make/yours?tab=drafts"), (ben, "/make/yours?tab=drawings")):
                if who_ is None:
                    try:
                        with urllib.request.urlopen(BASE + path, timeout=20) as r:
                            asked["nobody"] = r.status
                    except urllib.error.HTTPError as e:
                        asked["nobody"] = e.code
                else:
                    c2, p2 = browser_as(b, who_)
                    go(p2, "/explore")
                    asked[f"{who_.handle} {path[-6:]}"] = p2.evaluate("""async (u) => { const r = await fetch(u, { credentials: 'same-origin' });
                      const j = await r.json().catch(() => ({})); return [r.status, (j.html || '').match(/data-pick-(?:draft|drawing)="[^"]+"/g) || []]; }""", path)
                    close_ctx(c2, p2)
            bens = asked.get("ben drafts", [0, []])[1] + asked.get("ben awings", [0, []])[1]
            check("its address is yours alone: nobody signed in is refused (401), a list it does not have is a 400, and Ben"
                  " asking gets his draft and his drawing, nothing of Ana's",
                  asked.get("nobody") == 401 and asked.get("ana b=nope", [0])[0] == 400
                  and sorted(bens) == sorted([f'data-pick-draft="{x}"' for x in [r[0] for r in db(
                      "select public_id from skribl_drafts where title = ?", ("Ben's own draft",))]]
                      + [f'data-pick-drawing="{theirs}"']),
                  json.dumps(asked)[:500])
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(5, exc)

    # ------------------------------------------------------------------ 6
    if part(6, "one drawing, one conversation: its hearts and comments move onto the post, its page sends people there"):
        try:
            cy = someone(b, "cyra", "Cyra Moreau")
            dee = someone(b, "dee", "Dee Park")
            eli = someone(b, "eli", "Eli Stone")
            sid = cy.skribl("A slow snail", "public", seed=1)
            dee.pg.goto(BASE + "/b/" + sid)
            dee.pg.wait_for_timeout(400)
            like_st = dee.api("POST", f"/b/{sid}/like", {"liked": True, "at_ms": 900})[0]
            c_st, c_j = dee.api("POST", f"/b/{sid}/comments", {"words": "Love the shell."})
            eli.pg.goto(BASE + "/b/" + sid)
            eli.pg.wait_for_timeout(300)
            a_st = eli.api("POST", f"/b/{sid}/comments", {"words": "Same!", "answer_to": (c_j or {}).get("comment")})[0]
            e_like = eli.api("POST", f"/b/{sid}/like", {"liked": True})[0]
            # ITS BOOKMARKS (bookmarks, Nov 14): Dee's and Eli's, kept on the drawing.
            marks_st = [dee.api("POST", f"/b/{sid}/bookmark", {"bookmarked": True})[0],
                        eli.api("POST", f"/b/{sid}/bookmark", {"bookmarked": True})[0]]
            before_marks = db("select id, person_id, created_at, owner_id from social_bookmarks where drawing_id = ? order by id", (sid,))
            before_likes = db("select id, person_id, at_ms, created_at, owner_id from social_likes where drawing_id = ? order by id", (sid,))
            before_cms = db("select id, person_id, parent_id, words, created_at, owner_id from social_comments where drawing_id = ? order by id", (sid,))
            # Cy has seen Activity since: the dot is dark.
            go(cy.pg, "/activity", 600)
            skribls_before = db("select count(*) from skribl_posts")[0][0]
            ctx, pg = browser_as(b, cy)
            go(pg, "/explore")
            open_composer(pg)
            yours(pg, which="drawings")
            tap(pg, f"#composeSheet [data-pick-drawing='{sid}']")
            pg.wait_for_timeout(1200)
            pg.fill("#composeSheet [data-compose-words]", "A slow snail for a slow Saturday.")
            with pg.expect_navigation(timeout=30000):
                tap(pg, "#composeSheet [data-compose-post]")
            pg.wait_for_timeout(1000)
            url = pg.evaluate("() => location.pathname")
            pid = url.rsplit("/", 1)[-1]
            row = db("select id, skribl_id, words, gallery_hidden_at from social_posts where public_id = ?", (pid,))
            post_id = row[0][0] if row else None
            after_likes = db("select id, person_id, at_ms, created_at, owner_id from social_likes where post_id = ? order by id", (post_id,))
            after_cms = db("select id, person_id, parent_id, words, created_at, owner_id from social_comments where post_id = ? order by id", (post_id,))
            after_marks = db("select id, person_id, created_at, owner_id from social_bookmarks where post_id = ? order by id", (post_id,))
            left_on = db("select (select count(*) from social_likes where drawing_id = ?) + (select count(*) from social_comments where drawing_id = ?)"
                         " + (select count(*) from social_bookmarks where drawing_id = ?)", (sid, sid, sid))[0][0]
            check("an older drawing posted through Yours is the post's drawing, nothing new made in Skribl; its two hearts (the"
                  " moment 0:00.9 kept), its comment and the answer under it, and its two bookmarks are the post's now, each"
                  " its person, its time, its owner and its answer as they were, and none is left on the drawing",
                  url.startswith("/p/") and row and row[0][1] == sid and row[0][2] == "A slow snail for a slow Saturday."
                  and db("select count(*) from skribl_posts")[0][0] == skribls_before
                  and like_st == 200 and e_like == 200 and c_st == 200 and a_st == 200
                  and len(before_likes) == 2 and after_likes == before_likes
                  and len(before_cms) == 2 and after_cms == before_cms
                  and marks_st == [200, 200] and len(before_marks) == 2 and after_marks == before_marks and left_on == 0,
                  f"url {url}; row {row}; skribls {skribls_before} -> {db('select count(*) from skribl_posts')[0][0]};"
                  f" likes {before_likes} -> {after_likes}; comments {len(before_cms)} -> {len(after_cms)};"
                  f" bookmarks {marks_st} {before_marks} -> {after_marks}; left {left_on}")
            page = pg.evaluate("""() => ({ said: [...document.querySelectorAll('[data-comments] .cm-words')].map(w => w.textContent.trim()),
              more: [...document.querySelectorAll('[data-comments] [data-cm-list] > .cm .cm-acts .cm-n')].map(w => w.textContent.trim()),
              count: (document.getElementById('commentsTitle') || {}).innerText })""")
            close_ctx(ctx, pg)
            old = {}
            for who_ in (dee, None):
                req = urllib.request.Request(BASE + "/b/" + sid,
                                             headers={"Cookie": "; ".join(f"{c['name']}={c['value']}" for c in who_.ctx.cookies(BASE))} if who_ else {})

                class _No(urllib.request.HTTPRedirectHandler):
                    def redirect_request(self, *a, **kw):
                        return None
                try:
                    urllib.request.build_opener(_No).open(req, timeout=20)
                    old[who_.handle if who_ else "nobody"] = None
                except urllib.error.HTTPError as e:
                    old[who_.handle if who_ else "nobody"] = [e.code, e.headers.get("Location")]
            refused = [dee.api("POST", f"/b/{sid}/like", {"liked": False})[0],
                       dee.api("POST", f"/b/{sid}/comments", {"words": "Late"})[0],
                       dee.api("POST", f"/b/{sid}/bookmark", {"bookmarked": True})[0]]
            check("the post's page holds the conversation (Dee's comment, counted 1 by its talk cloud, Eli's reply"
                  " followed down under it: Bluesky's way; its small label says \"2 comments\"); the drawing's old page sends Dee and nobody signed in to the post (a"
                  " redirect), and its old like, comment and bookmark addresses take nothing new",
                  page["said"] == ["Love the shell.", "Same!"] and page["more"] == ["1"]
                  and " ".join((page["count"] or "").split()) == "2 comments"
                  and all(v and v[0] in (302, 303) and v[1] and v[1].endswith(url) for v in old.values()) and refused == [404, 404, 404],
                  f"page {page}; old page {old}; old addresses {refused}")
            # A post with words is Search's since the art posts plan's step 3 (the Gallery is art alone): its tile
            # there, and neither it nor the drawing it was on the wall.
            found = urllib.request.urlopen(BASE + "/search?q=" + urllib.parse.quote("slow snail"), timeout=20).read().decode()
            tiles_of = re.findall(r'<a class="gal-tile" href="([^"]+)"[^>]*aria-label="([^"]*)"', found)
            ours = [t for t in tiles_of if t[0] == url or t[0].endswith("/b/" + sid)]
            wall = urllib.request.urlopen(BASE + "/explore", timeout=20).read().decode()
            on_wall = [h for h in re.findall(r'<a class="gal-tile" href="([^"]+)"', wall) if h == url or h.endswith("/b/" + sid)]
            check("Search shows it once, as the post, with the one conversation's counts (2 likes, 2 comments); the"
                  " Gallery, art alone, holds neither the post nor the drawing it was",
                  len(ours) == 1 and ours[0][0] == url and "2 likes" in ours[0][1] and "2 comments" in ours[0][1]
                  and not on_wall, f"{ours}; on the wall {on_wall}")
            actx, apg = browser_as(b, cy)
            go(apg, "/explore")
            dot = apg.evaluate("() => (document.querySelector('a[data-activity]') || {}).getAttribute ? document.querySelector('a[data-activity]').getAttribute('aria-label') || 'Activity' : null")
            go(apg, "/activity")
            links = apg.evaluate("() => [...document.querySelectorAll('a.act-row')].map(a => a.getAttribute('href')).filter(Boolean)")
            close_ctx(actx, apg)
            check("Activity names the post now: the rows for Dee's and Eli's words open the post's page, none the drawing's"
                  " old one; nothing is new again (the bell's dot stays dark, the times kept)",
                  any(l.startswith(url) for l in links) and not any("/b/" in l for l in links)
                  and dot in ("Activity",),
                  f"links {links}; the bell says {dot!r}")
            # One kept to its link (the eye's hidden): posted, it stays out of the Gallery.
            sid2 = cy.skribl("Kept to its link", "unlisted", seed=2)
            st2, j2 = cy.api("POST", "/posts", {"words": "", "skribl": sid2})
            hid = db("select gallery_hidden_at from social_posts where skribl_id = ?", (sid2,))
            gal = urllib.request.urlopen(BASE + "/explore", timeout=20).read().decode()
            check("one kept to its link (hidden from the Gallery) stays hidden from it as a post, as the eye said",
                  st2 == 200 and hid and hid[0][0] is not None and (j2 or {}).get("go", "?") not in gal and sid2 not in gal,
                  f"{st2} {j2}; hidden {hid}")
            # THE SAME TRANSACTION: a move that fails takes the post with it.
            sid3 = cy.skribl("Moved or nothing", "public", seed=3)
            dee.pg.goto(BASE + "/b/" + sid3)
            dee.pg.wait_for_timeout(300)
            dee.api("POST", f"/b/{sid3}/like", {"liked": True})
            dee.api("POST", f"/b/{sid3}/comments", {"words": "Wait for it"})
            dee.api("POST", f"/b/{sid3}/bookmark", {"bookmarked": True})
            # A trigger that refuses the move, in the words of the engine this runs on (harness/owndb.py).
            if OWN.engine == "postgresql":
                db("create function composer_no_move() returns trigger language plpgsql as"
                   " $$ begin raise exception 'no move'; end $$")
                db("create trigger composer_no_move before update on social_likes for each row"
                   " execute function composer_no_move()")
            else:
                db("create trigger composer_no_move before update on social_likes begin select raise(abort, 'no move'); end")
            try:
                st3, j3 = cy.api("POST", "/posts", {"words": "Half?", "skribl": sid3})
            finally:
                if OWN.engine == "postgresql":
                    db("drop trigger composer_no_move on social_likes")
                    db("drop function composer_no_move()")
                else:
                    db("drop trigger composer_no_move")
            stayed = db("select (select count(*) from social_posts where skribl_id = ?), (select count(*) from social_likes where drawing_id = ?),"
                        " (select count(*) from social_comments where drawing_id = ?), (select count(*) from social_bookmarks where drawing_id = ?)",
                        (sid3, sid3, sid3, sid3))[0]
            st4, j4 = cy.api("POST", "/posts", {"words": "Whole", "skribl": sid3})
            moved = db("select (select count(*) from social_likes where drawing_id = ?), (select count(*) from social_comments where drawing_id = ?),"
                       " (select count(*) from social_bookmarks where drawing_id = ?)", (sid3, sid3, sid3))[0]
            check("in the same transaction as the post: a move refused by the database leaves no post and nothing moved (the"
                  " comment and the bookmark still on the drawing); asked again it all goes, together",
                  st3 >= 500 and stayed == (0, 1, 1, 1) and st4 == 200 and moved == (0, 0, 0),
                  f"refused {st3} {j3}; then post, likes, comments {stayed}; again {st4}, left on the drawing {moved}")
            # Guards.
            st_post, j_post = cy.api("POST", "/posts", {"words": "", "skribl": sid})
            mine_d = eli.skribl("Eli's", "public", seed=5)
            g = {"somebody else's": cy.api("POST", "/posts", {"words": "", "skribl": mine_d}),
                 "in a post": (st_post, j_post),
                 "beside a new one": cy.api("POST", "/posts", {"words": "", "skribl": sid2, "payload": drawing()}),
                 "no token": cy.api("POST", "/posts", {"words": "", "skribl": sid}, token=False),
                 "nothing": cy.api("POST", "/posts", {"words": "", "skribl": "nope"})}
            cy.pg.goto(BASE + "/@cyra")
            cy.pg.wait_for_timeout(300)
            fst, fj = cy.api("POST", "/you/face", {"payload": drawing(seed=9)})
            g["a face"] = cy.api("POST", "/posts", {"words": "", "skribl": (fj or {}).get("face")})
            n_st, n_j = cy.api("POST", f"/p/{pid}/comments", {"words": "", "payload": drawing(seed=6)})
            cm_sk = db("select skribl_id from social_comments where public_id = ?", ((n_j or {}).get("comment"),))
            g["a comment's drawing"] = cy.api("POST", "/posts", {"words": "", "skribl": cm_sk[0][0] if cm_sk else "x"})
            try:
                req = urllib.request.Request(BASE + "/posts", data=json.dumps({"words": "", "skribl": sid}).encode(),
                                             method="POST", headers={"Content-Type": "application/json", "Origin": BASE})
                urllib.request.urlopen(req, timeout=20)
                g["nobody"] = (200, None)
            except urllib.error.HTTPError as e:
                g["nobody"] = (e.code, None)
            want = {"somebody else's": (404, "drawing_gone"), "in a post": (409, "drawing_posted"),
                    "beside a new one": (400, "one_drawing"), "no token": (403, "stale"), "nothing": (404, "drawing_gone"),
                    "a face": (404, "drawing_gone"), "a comment's drawing": (404, "drawing_gone"), "nobody": (403, None)}
            got_g = {k: (v[0], (v[1] or {}).get("error") if isinstance(v[1], dict) else None) for k, v in g.items()}
            check("its guards: somebody else's drawing, nothing by that id, a face and a comment's drawing are as gone as one"
                  " never made; one in a post already is said so (409); a drawing beside a new one is refused; no token, and"
                  " nobody, are refused; posts made: none of these",
                  got_g == want and db("select count(*) from social_posts where skribl_id = ?", (mine_d,))[0][0] == 0,
                  json.dumps(got_g))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(6, exc)

    # ------------------------------------------------------------------ 7
    if part(7, "every word at 4.5:1 on what is painted behind it, 44px, 16px: empty, a drawing, Yours; phone and desk, light and dark"):
        try:
            fay = someone(b, "fay", "Fay Quinn")
            fay.draft("A snail for Theo", seed=3)
            sid = fay.skribl("A slow snail", "public", seed=1)
            out = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    ctx, pg = browser_as(b, fay, screen, scheme)
                    go(pg, "/explore")
                    open_composer(pg, screen)
                    out[f"{screen} {scheme} empty"] = pg.evaluate(CENSUS, "#composeSheet .make-sheet")
                    yours(pg, screen)
                    out[f"{screen} {scheme} drafts"] = pg.evaluate(CENSUS, "#composeSheet .make-sheet")
                    tap(pg, "#composeSheet [data-compose-pill] button[data-pick=drawings]", screen)
                    pg.wait_for_timeout(1000)
                    out[f"{screen} {scheme} drawings"] = pg.evaluate(CENSUS, "#composeSheet .make-sheet")
                    tap(pg, f"#composeSheet [data-pick-drawing='{sid}']", screen)
                    pg.wait_for_timeout(1200)
                    pg.fill("#composeSheet [data-compose-words]", "A slow snail for a slow Saturday.")
                    pg.evaluate("() => document.activeElement.blur()")
                    pg.wait_for_timeout(300)
                    out[f"{screen} {scheme} drawing"] = pg.evaluate(CENSUS, "#composeSheet .make-sheet")
                    close_ctx(ctx, pg)
            bad = {k: {x: v[x] for x in ("low", "small", "fields") if v and v[x]} for k, v in out.items()
                   if not v or v["low"] or v["small"] or v["fields"] or v["read"] < 5}
            check("every word in the composer reads 4.5:1 or more on what is painted behind it, every control is 44px, every"
                  " text field 16px: empty, with words and a drawing, Yours' Drafts and Drawings; phone and desk, light and"
                  " dark (the dim Post, an inactive control, aside)",
                  len(out) == 16 and not bad,
                  f"read {sum(v['read'] for v in out.values() if v)} words, lowest {min((v['lowest'] for v in out.values() if v), default=None)};"
                  f" {json.dumps(bad)[:900]}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(7, exc)

    # ------------------------------------------------------------------ 9
    if part(9, "a quote: the repost sheet's Quote opens the composer with the post small; Post wakes with words, sends it"):
        try:
            quinn = someone(b, "quinn", "Quinn Ash")
            rae = someone(b, "rae", "Rae Bloom")
            st, made = quinn.api("POST", "/posts", {"words": "Quinn's to be quoted", "payload": drawing(seed=91)})
            qp = (made or {}).get("post")
            qsid = quinn.skribl("Quinn's drawing, outside a post", seed=92)
            OPEN = """() => { const w = document.getElementById('composeSheet'), q = w.querySelector('[data-compose-quote]');
              const c = q.querySelector('.qt-card'), words = w.querySelector('[data-compose-words]'), post = w.querySelector('[data-compose-post]');
              return { open: w.classList.contains('is-open') && !w.hidden,
                focus: document.activeElement === words ? 'the words' : document.activeElement === w.querySelector('.make-sheet') ? 'the sheet' : 'elsewhere',
                placeholder: words.getAttribute('placeholder'), shown: !q.hidden, tag: c ? c.tagName : null,
                href: c ? c.getAttribute('href') : null, name: c ? (c.querySelector('.qt-name') || {}).textContent : null,
                words: c ? (c.querySelector('.qt-words') || {}).textContent : null, pic: !!(c && c.querySelector('.qt-pic img')),
                belowWords: !!c && c.getBoundingClientRect().top >= words.getBoundingClientRect().bottom - 1,
                dim: post.getAttribute('aria-disabled'), say: (w.querySelector('[data-compose-say]') || {}).textContent || '',
                quoted: window.SocialComposer.quoted() }; }"""
            got = {}
            for screen in ("phone", "desk"):
                ctx, pg = browser_as(b, rae, screen=screen, scheme="light" if screen == "phone" else "dark")
                sent = []
                pg.on("request", lambda r: sent.append(r.post_data) if r.method == "POST" and r.url.endswith("/posts") else None)
                go(pg, f"/p/{qp}", wait=900)
                tap(pg, ".post-page > .post-row .rp-btn", screen)
                pg.wait_for_timeout(700)
                tap(pg, '#repostSheet [data-rp="quote"]', screen)
                pg.wait_for_timeout(1200)
                got[(screen, "opened")] = pg.evaluate(OPEN)
                tap(pg, "#composeSheet [data-compose-post]", screen)
                pg.wait_for_timeout(500)
                got[(screen, "pressed dim")] = dict(pg.evaluate(OPEN), sent=len(sent))
                pg.fill("#composeWords", f"Rae's words on Quinn's, {screen}")
                pg.wait_for_timeout(200)
                got[(screen, "with words")] = pg.evaluate(OPEN)
                if screen == "phone":
                    try:
                        with pg.expect_navigation(timeout=15000):
                            tap(pg, "#composeSheet [data-compose-post]", screen)
                    except Exception:  # noqa: BLE001 -- no new post is the posted row's red, read below
                        pass
                    pg.wait_for_timeout(500)
                    got[(screen, "posted")] = {"at": pg.url.replace(BASE, ""), "sent": [json.loads(s_) for s_ in sent if s_]}
                else:
                    # MAKE ON THE SAME PAGE, the quote still held (Cancel keeps
                    # what was written, the quote too): Make is a post of your own.
                    tap(pg, "#composeSheet [data-compose-cancel]", screen)
                    pg.wait_for_timeout(700)
                    open_composer(pg, screen)
                    got[(screen, "make")] = pg.evaluate(OPEN)
                close_ctx(ctx, pg)
            o, d, w = got[("phone", "opened")], got[("phone", "pressed dim")], got[("phone", "with words")]
            check("the repost sheet's Quote opens the composer with the post small under the words (Quinn's name, words"
                  " and drawing, no link there), calm on a touch phone (focus on the sheet itself, as Make opens it) and"
                  " the words' field focused on a desk, \"Add your words, or draw something…\", Post"
                  " dim; a press on it says what is missing and sends nothing; words wake it (phone and desk)",
                  all(got[(s, "opened")]["open"] and got[(s, "opened")]["focus"] == ("the sheet" if s == "phone" else "the words")
                      and got[(s, "opened")]["shown"]
                      and got[(s, "opened")]["placeholder"] == "Add your words, or draw something…"
                      and got[(s, "opened")]["tag"] == "DIV" and got[(s, "opened")]["href"] is None
                      and got[(s, "opened")]["name"] == "Quinn Ash" and got[(s, "opened")]["words"] == "Quinn's to be quoted"
                      and got[(s, "opened")]["pic"] and got[(s, "opened")]["belowWords"] and got[(s, "opened")]["dim"] == "true"
                      and got[(s, "opened")]["quoted"] == {"kind": "p", "id": qp}
                      and got[(s, "pressed dim")]["say"] == "Add your words, or a drawing, first." and got[(s, "pressed dim")]["sent"] == 0
                      and got[(s, "with words")]["dim"] == "false" for s in ("phone", "desk")),
                  json.dumps({" ".join(k): v for k, v in got.items() if k[1] != "posted"})[:900])
            posted = got.get(("phone", "posted")) or {}
            new = (posted.get("at") or "").rsplit("/", 1)[-1]
            row = db("select s.is_quote, o.public_id, s.skribl_id, s.words from social_posts s left join social_posts o"
                     " on o.id = s.quoted_post_id where s.public_id = ?", (new,))
            check("Post sends the words and the quote ({words, quote}) and lands on the new post: a quote of words alone"
                  " (no drawing of its own), quoting Quinn's",
                  posted.get("sent") and unkeyed(posted["sent"][-1]) == {"words": "Rae's words on Quinn's, phone", "quote": qp}
                  and posted["at"].startswith("/p/") and new != qp
                  and row == [(1, qp, None, "Rae's words on Quinn's, phone")],
                  json.dumps([posted, row]))
            mk = got.get(("desk", "make")) or {}
            check("Make, on the same page once the quote was put away with Cancel, opens the composer without the quote:"
                  " \"Say something…\", nothing small under the words",
                  mk.get("open") and not mk.get("shown") and mk.get("placeholder") == "Say something…" and mk.get("quoted") is None,
                  json.dumps(mk))
            # A DRAWING SHOWN OUTSIDE A POST: Quote alone, sending quote_drawing.
            ctx, pg = browser_as(b, rae)
            sent = []
            pg.on("request", lambda r: sent.append(r.post_data) if r.method == "POST" and r.url.endswith("/posts") else None)
            go(pg, f"/b/{qsid}", wait=900)
            tap(pg, ".post-page > .post-row .rp-btn", "phone")
            pg.wait_for_timeout(700)
            rows_ = pg.evaluate("() => [...document.querySelectorAll('#repostSheet .post-act')].filter(b => !b.hidden).map(b => b.getAttribute('data-rp'))")
            tap(pg, '#repostSheet [data-rp="quote"]', "phone")
            pg.wait_for_timeout(1200)
            od = pg.evaluate(OPEN)
            pg.fill("#composeWords", "Rae on Quinn's drawing")
            try:
                with pg.expect_navigation(timeout=15000):
                    tap(pg, "#composeSheet [data-compose-post]", "phone")
            except Exception:  # noqa: BLE001 -- nothing sent, or not landing, is the row's red, read below
                pass
            close_ctx(ctx, pg)
            sent_d = [json.loads(s_) for s_ in sent if s_]
            check("a drawing shown outside a post: its sheet has Quote alone; the composer shows it small and Post sends"
                  " {words, quote_drawing}",
                  rows_ == ["quote"] and od["quoted"] == {"kind": "s", "id": qsid} and od["name"] == "Quinn Ash"
                  and sent_d and unkeyed(sent_d[-1]) == {"words": "Rae on Quinn's drawing", "quote_drawing": qsid},
                  json.dumps([rows_, od, sent_d])[:600])
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(9, exc)

    # ------------------------------------------------------------------ 10
    # YOUR HAND INSIDE A POST (the owner's "All yes", Nov 19): THE SCENARIO AS
    # IT WAS WALKED, through the site's own composer. Skribl's side of it
    # (lib/handover.js, both editors, the glide on every frame) is
    # verify_text 23; this is the part only a host's page can show: three
    # frames deep (the page, the composer's Pad, Your hand over it), the
    # composer's frame never leaves, and what Add brings back is the drawing.
    if part(10, "Your hand inside a post: it opens over the composer's Pad, the drawing waits, Add attaches it"):
        try:
            hana = someone(b, "hana", "Hana Bell")
            ctx, pg = browser_as(b, hana)
            go(pg, "/")
            open_composer(pg)
            tap(pg, "#composeSheet [data-compose-open=pad]")
            fr = editor_frame(pg, "skribl-pad")
            fr.evaluate("() => { if (window.SkriblHints) window.SkriblHints.hide(); setTool('pen');"
                        " if (window.SkriblPressure) SkriblPressure.setEnabled(true); }")
            artdraw.draw(InFrame(pg, fr), CIRCLE, tempo=2.5, pause_tempo=3)
            pg.wait_for_timeout(400)
            if fr.evaluate("() => typeof recording !== 'undefined' && !!recording"):
                fr.click("#recordBtn")
                pg.wait_for_timeout(400)
            IN_PAD = """() => ({ strokes: strokes.length, at: location.pathname + location.search,
              add: document.getElementById('postBtn').textContent.replace(/\\s+/g, ' ').trim(),
              hand: !!window.SkriblHandOver && SkriblHandOver.isOpen(), text: !!window.SkriblText && SkriblText.isOpen() })"""
            HOST = """() => ({ at: location.pathname, sheet: SocialComposer.isOpen(), pad: !document.getElementById('composePad').hidden,
              src: document.querySelector('#composePad iframe').getAttribute('src'), attached: SocialComposer.attached() })"""
            before = fr.evaluate(IN_PAD)
            fr.evaluate("() => document.querySelector('#shapeSeg [data-shape=\"text\"]').click()")
            fr.wait_for_function("() => SkriblText.isOpen()", timeout=10000)
            pg.wait_for_timeout(400)
            fr.click('#txStyles [data-style="yours"]')
            hand = None
            end = time.time() + 25
            while time.time() < end and hand is None:
                hand = next((f for f in pg.frames if "letters=1" in (f.url or "")), None)
                if hand is None:
                    pg.wait_for_timeout(200)
            hand.wait_for_function("() => !!window.SkriblLetters && SkriblLetters.view() === 'start'", timeout=20000)
            pg.wait_for_timeout(900)
            up = {"host": pg.evaluate(HOST), "pad": fr.evaluate(IN_PAD), "depth": 0,
                  "hand": hand.evaluate("() => ({ at: location.pathname + location.search, over: window.SKRIBL_LETTERS_OVER || null,"
                                        " wait: (document.getElementById('ltPageWait') || {}).textContent || null })")}
            f = hand
            while f.parent_frame:
                up["depth"] += 1
                f = f.parent_frame
            hand.click(".lt-ptop .lt-pdone")
            pg.wait_for_function("() => true", timeout=1000)
            pg.wait_for_timeout(1500)
            after = {"host": pg.evaluate(HOST), "pad": fr.evaluate(IN_PAD),
                     "hands": len([f for f in pg.frames if "letters=1" in (f.url or "")])}
            # The Text drawer put away, then Add, as anybody adds a drawing.
            fr.evaluate("() => { SkriblText.close(); setTool('pen'); }")
            pg.wait_for_timeout(400)
            fr.click("#postBtn")
            pg.wait_for_timeout(700)
            fr.evaluate(TO_POST)
            fr.click("#postSubmitBtn")
            pg.wait_for_function("() => !!window.SocialComposer.attached()", timeout=25000)
            pg.wait_for_timeout(600)
            added = pg.evaluate(HOST)
            added["post"] = pg.evaluate("() => document.querySelector('[data-compose-post]').getAttribute('aria-disabled')")
            close_ctx(ctx, pg)
            check("Make yours, in the Pad the composer opened: Your hand opens over that Pad, three frames deep (the page,"
                  " the composer's Pad, Your hand), saying \"Your drawing is waiting in your post.\"; the page, the sheet and"
                  " the composer's frame are where they were, the Pad still at compose=1 with every stroke and Add its button",
                  before["strokes"] > 20 and up["host"] == {"at": "/", "sheet": True, "pad": True, "src": "/skribl-pad?compose=1&bloob=1",
                                                            "attached": None}
                  and up["pad"] == dict(before, hand=True, text=False) and up["depth"] == 2
                  and up["hand"] == {"at": "/skribl-pad?letters=1&back=pad&over=1", "over": "post",
                                     "wait": "Your drawing is waiting in your post."},
                  json.dumps({"before": before, "up": up})[:800])
            check("Close takes Your hand away and the Pad is as it was, in the composer still: the same strokes, Add its"
                  " button, Text chosen again; and Add then attaches the drawing to the post, Post lit, the editor gone",
                  after["hands"] == 0 and after["host"] == up["host"]
                  and after["pad"] == dict(before, hand=False, text=True)
                  and added["attached"] == {"kind": "payload", "id": None} and added["sheet"] and not added["pad"]
                  and added["post"] == "false",
                  json.dumps({"after": after, "added": added})[:800])
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(10, exc)

    # ------------------------------------------------------------------ 11
    if part(11, "on a desk the editor over a post is the whole window, and its drawer opens beside the drawing"):
        # The owner, Nov 26, with the Pad from Make on a 1366x768-ish desk, its drawer below and half the drawing
        # scrolled out of view: "don't you think the window that opens should be full-screen...?", then "All yes"
        # to the Room for the Drawer mock. The sheet was a box, 1120px by 840 at most; the drawing in it grew too
        # wide for a drawer beside it. Now it is the window, as on a phone (social.css .facepad-sheet).
        try:
            nell = someone(b, "nell", "Nell Ortiz")
            ctx, pg = browser_as(b, nell, "desk", "dark")
            pg.set_viewport_size({"width": 1366, "height": 768})
            go(pg, "/")
            open_composer(pg, "desk")
            tap(pg, "#composeSheet [data-compose-open=pad]", "desk")
            fr = editor_frame(pg, "skribl-pad")
            pg.wait_for_timeout(700)
            sheet = pg.evaluate("""() => { const w = document.getElementById('composePad'), s = w.querySelector('.facepad-sheet'),
              f = w.querySelector('iframe'), r = (e) => { const b = e.getBoundingClientRect(); return [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)]; };
              return { sheet: r(s), frame: r(f), W: innerWidth, H: innerHeight, open: w.classList.contains('is-open') }; }""")
            inside = {}
            if fr:
                fr.evaluate("() => { window.SkriblHints && SkriblHints.hide && SkriblHints.hide(); _padDrawerCtl.open('draw'); }")
                pg.wait_for_timeout(900)
                inside = fr.evaluate("""() => { const c = document.getElementById('canvas').getBoundingClientRect(), d = document.getElementById('drawPanel').getBoundingClientRect();
                  const seen = Math.max(0, Math.min(c.right, innerWidth) - Math.max(c.left, 0)) * Math.max(0, Math.min(c.bottom, innerHeight) - Math.max(c.top, 0));
                  return { beside: !!(window.skriblDrawers && skriblDrawers.beside()), seen: Math.round(100 * seen / (c.width * c.height)),
                           gap: Math.round(d.left - c.right), scrollY: Math.round(scrollY) }; }""")
            close_ctx(ctx, pg)
            check("on a 1366x768 desk, Draw opens the Pad over the whole window (the sheet and its frame the window's own size, no"
                  " box over the scrim), and the Pen drawer opens beside the drawing: all of it on the screen, the page not scrolled",
                  bool(fr) and sheet["open"] and sheet["sheet"] == [0, 0, sheet["W"], sheet["H"]] and sheet["frame"] == sheet["sheet"]
                  and inside.get("beside") and inside.get("seen") == 100 and inside.get("gap", 0) >= 15 and inside.get("scrollY") == 0,
                  json.dumps({"sheet": sheet, "inside": inside}))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(11, exc)

    # ------------------------------------------------------------------ 13
    if part(13, "signed out, Make is Make: Post asks you to sign in, the drawing kept, and back in Make after"):
        try:
            KEPT_OUT = """() => new Promise(res => { try { const r = indexedDB.open('blooby-compose', 1);
              r.onupgradeneeded = () => r.result.createObjectStore('kept');
              r.onsuccess = () => { const g = r.result.transaction('kept').objectStore('kept').get('~out');
                g.onsuccess = () => res(g.result ? { words: g.result.words, drawing: !!g.result.att } : null);
                g.onerror = () => res('err'); };
              r.onerror = () => res('err'); } catch (e) { res('err'); } })"""
            ASK = """() => { const w = document.getElementById('composeOutSheet'); if (!w) return null;
              const t = e => e ? e.textContent.replace(/\\s+/g, ' ').trim() : null, a = w.querySelector('[data-compose-signin]');
              return { open: !w.hidden && w.classList.contains('is-open'), title: t(w.querySelector('#composeOutTitle')),
                       line: t(w.querySelector('.post-lede')), acts: [...w.querySelectorAll('.post-sheet-acts > *')].map(t),
                       signin: a ? a.getAttribute('href') : null,
                       make: document.getElementById('composeSheet').classList.contains('is-open'),
                       att: !!(window.SocialComposer && SocialComposer.attached()) }; }"""
            SIGNIN = "/signin?next=/?make%3Dkept"
            gil = someone(b, "gil", "Gil Ortega")
            # Counted once the person is there: the site's first person to join gets Blooby's welcome post.
            posts_before = db("select count(*) from social_posts")[0][0]

            def sign_in(ctx):
                ctx.add_cookies([{k: v for k, v in c.items() if k in ("name", "value", "domain", "path", "httpOnly",
                                                                     "sameSite", "secure", "expires")}
                                 for c in gil.ctx.cookies(BASE)])

            def drawing_in(pg, as_art=False):
                """Draw in the Pad over Make and hand it on: Add to a post, or Post as art."""
                press(pg, "#composeSheet [data-compose-open=pad]")
                fr = editor_frame(pg, "skribl-pad")
                if not as_art:
                    add_from_pad(pg, fr)
                    return
                fr.evaluate("() => { if (window.SkriblHints) window.SkriblHints.hide(); setTool('pen'); }")
                artdraw.draw(InFrame(pg, fr), CIRCLE, tempo=2.5, pause_tempo=3)
                pg.wait_for_timeout(400)
                if fr.evaluate("() => typeof recording !== 'undefined' && !!recording"):
                    fr.click("#recordBtn")
                    pg.wait_for_timeout(400)
                fr.click("#postBtn")
                pg.wait_for_timeout(700)
                fr.evaluate("() => { const b = document.querySelector('#postAs:not([hidden]) button[data-as=art]'); if (b) b.click(); }")
                pg.wait_for_timeout(300)
                fr.click("#postSubmitBtn")
                pg.wait_for_timeout(1400)

            # Home's button, signed out: the member's Make, without a face or Yours.
            ctx, pg = browser_as(b, None)
            go(pg, "/")
            home = pg.evaluate("""() => { const m = document.querySelector('.hello .cta [data-make]');
              return m ? { words: m.textContent.trim(), controls: m.getAttribute('aria-controls') } : null; }""")
            press(pg, ".hello .cta [data-make]")
            pg.wait_for_timeout(800)
            made = pg.evaluate(SHEET)
            shape = pg.evaluate("""() => { const s = document.getElementById('composeSheet');
              return { face: !!s.querySelector('.cmp-face'), yours: !!s.querySelector('[data-compose-yours]'),
                       tools: [...s.querySelectorAll('.cmp-doors [data-compose-open]')].map(b => b.querySelector('b').textContent.trim()),
                       keep: s.getAttribute('data-keep'), two: !!document.getElementById('makeSheet') }; }""")
            check("signed out, Home's \"Make a drawing\" opens the member's Make (the cohesion review's third decision): the"
                  " composer, no face and no Yours (nothing of yours yet), Draw, Flip and Bloob, no two-door sheet on the page",
                  home == {"words": "Make a drawing", "controls": "composeSheet"} and bool(made) and made["open"]
                  and shape == {"face": False, "yours": False, "tools": ["Draw", "Flip", "Bloob"], "keep": "~out", "two": False},
                  f"{home} {made and made['open']} {shape}")
            # Words only: Post asks; Not now leaves Make as it was.
            pg.fill("#composeSheet [data-compose-words]", "Hello, nobody yet.")
            press(pg, "#composeSheet [data-compose-post]")
            pg.wait_for_timeout(800)
            words_ask = pg.evaluate(ASK)
            press(pg, "#composeOutSheet .post-sheet-acts [data-make-close]")
            pg.wait_for_timeout(700)
            after = pg.evaluate("""() => ({ ask: document.getElementById('composeOutSheet').classList.contains('is-open'),
              make: document.getElementById('composeSheet').classList.contains('is-open'),
              words: document.querySelector('#composeSheet [data-compose-words]').value })""")
            check("...Post asks instead of posting: \"Post this?\" (words only), \"Sign in to post it. It stays right here while"
                  " you do.\", Not now and Sign in, Sign in coming back to Home with Make (?make=kept); Not now leaves Make"
                  " as it was",
                  bool(words_ask) and words_ask["open"] and words_ask["title"] == "Post this?"
                  and words_ask["line"] == "Sign in to post it. It stays right here while you do."
                  and words_ask["acts"] == ["Not now", "Sign in"] and words_ask["signin"] == SIGNIN
                  and after == {"ask": False, "make": True, "words": "Hello, nobody yet."}, f"{words_ask} {after}")
            # A drawing: Draw, Add to a post, Post.
            drawing_in(pg)
            press(pg, "#composeSheet [data-compose-post]")
            pg.wait_for_timeout(800)
            draw_ask = pg.evaluate(ASK)
            kept = pg.evaluate(KEPT_OUT)
            census = {"light": pg.evaluate(CENSUS, "#composeOutSheet .make-sheet")}
            check("...with a drawing it asks \"Post your drawing?\" over Make holding it; nothing is posted; the words and the"
                  " drawing are kept on this device, under a key of their own",
                  bool(draw_ask) and draw_ask["open"] and draw_ask["title"] == "Post your drawing?" and draw_ask["make"]
                  and draw_ask["att"] and db("select count(*) from social_posts")[0][0] == posts_before
                  and kept == {"words": "Hello, nobody yet.", "drawing": True}, f"{draw_ask} kept {kept}")
            # Signed in, at the address Sign in comes back to.
            sign_in(ctx)
            go(pg, "/?make=kept", wait=1800)
            back = pg.evaluate("""() => ({ at: location.pathname + location.search,
              open: document.getElementById('composeSheet').classList.contains('is-open'),
              words: document.querySelector('#composeSheet [data-compose-words]').value,
              att: !!(window.SocialComposer && SocialComposer.attached()),
              keep: document.getElementById('composeSheet').getAttribute('data-keep') })""")
            left = pg.evaluate(KEPT_OUT)
            close_ctx(ctx, pg)
            check("signed in at Sign in's address: Make opens on what was kept signed out, the words and the drawing, under"
                  " the member's own key; the address forgets the ask, and the signed-out copy is gone",
                  back["at"] == "/" and back["open"] and back["words"] == "Hello, nobody yet." and back["att"]
                  and (back["keep"] or "").startswith("site:") and left is None, f"{back} left {left}")
            # A member's own kept words are never put over: theirs come back, the signed-out copy waits.
            ctx, pg = browser_as(b, None)
            go(pg, "/")
            press(pg, ".hello .cta [data-make]")
            pg.wait_for_timeout(800)
            pg.fill("#composeSheet [data-compose-words]", "Signed out words.")
            press(pg, "#composeSheet [data-compose-post]")
            pg.wait_for_timeout(800)
            sign_in(ctx)
            go(pg, "/", wait=1200)
            open_composer(pg)
            pg.fill("#composeSheet [data-compose-words]", "Mine, from before.")
            pg.wait_for_timeout(900)
            go(pg, "/?make=kept", wait=1800)
            theirs = pg.evaluate("() => document.querySelector('#composeSheet [data-compose-words]').value")
            waiting = pg.evaluate(KEPT_OUT)
            close_ctx(ctx, pg)
            check("...where the member had words of their own kept, those come back and are never put over; what was kept"
                  " signed out waits",
                  theirs == "Mine, from before." and waiting == {"words": "Signed out words.", "drawing": False},
                  f"{theirs!r} {waiting}")
            # Post as art, signed out: the drawing kept in Make, the Pad put away, the ask.
            ctx, pg = browser_as(b, None)
            go(pg, "/")
            press(pg, ".hello .cta [data-make]")
            pg.wait_for_timeout(800)
            drawing_in(pg, as_art=True)
            art_ask = pg.evaluate(ASK)
            pad_away = pg.evaluate("() => { const o = document.getElementById('composePad'); return !o || o.hidden || !o.classList.contains('is-open'); }")
            # The Pad's own sheet put away as it was, not left saying Posting… (skribl:compose:kept).
            fr = editor_frame(pg, "skribl-pad")
            pad_sheet = fr.evaluate("""() => { const o = document.getElementById('postOverlay'), st = document.getElementById('postStatus');
              return { up: !!o && !o.hidden, busy: !!st && !st.hidden && /Posting/.test(st.textContent) }; }""")
            close_ctx(ctx, pg)
            check("...Post as art in the Pad's own sheet asks the same: the Pad and its sheet put away (the sheet as it was,"
                  " not saying Posting…), the drawing in Make, \"Post your drawing?\", nothing posted",
                  bool(art_ask) and art_ask["open"] and art_ask["title"] == "Post your drawing?" and art_ask["att"] and pad_away
                  and pad_sheet == {"up": False, "busy": False}
                  and db("select count(*) from social_posts")[0][0] == posts_before, f"{art_ask} pad away {pad_away} sheet {pad_sheet}")
            # And from Flip: the Post sheet both editors share (editor_compose.js), so Flip is put away the same.
            flipdoc = json.loads((ROOT / "skribl/static/help/demos/flip-bounce.json").read_text())
            flipdoc.pop("thumbnail", None)
            ctx, pg = browser_as(b, None)
            go(pg, "/")
            press(pg, ".hello .cta [data-make]")
            pg.wait_for_timeout(800)
            press(pg, "#composeSheet [data-compose-open=flip]")
            ffr, flip_sheet = editor_frame(pg, "/flip?"), None
            if ffr:
                ffr.wait_for_function("() => typeof window.SkriblComposeLoad === 'function'", timeout=30000)
                ffr.evaluate("(d) => window.SkriblComposeLoad(d)", flipdoc)
                pg.wait_for_timeout(900)
                ffr.click("#postBtn")
                pg.wait_for_timeout(700)
                ffr.evaluate("() => { const b = document.querySelector('#postAs:not([hidden]) button[data-as=art]'); if (b) b.click(); }")
                pg.wait_for_timeout(300)
                ffr.click("#postSubmitBtn")
                pg.wait_for_timeout(1400)
                flip_sheet = ffr.evaluate("""() => { const o = document.getElementById('postOverlay'), st = document.getElementById('postStatus');
                  return { up: !!o && !o.hidden, busy: !!st && !st.hidden && /Posting/.test(st.textContent) }; }""")
            flip_ask = pg.evaluate(ASK)
            flip_away = pg.evaluate("() => { const o = document.getElementById('composeFlip'); return !o || o.hidden || !o.classList.contains('is-open'); }")
            close_ctx(ctx, pg)
            check("...and in Flip's, the sheet both editors share: Flip and its sheet put away the same, the flip in Make,"
                  " \"Post your drawing?\", nothing posted",
                  bool(flip_ask) and flip_ask["open"] and flip_ask["title"] == "Post your drawing?" and flip_ask["att"] and flip_away
                  and flip_sheet == {"up": False, "busy": False}
                  and db("select count(*) from social_posts")[0][0] == posts_before, f"{flip_ask} flip away {flip_away} sheet {flip_sheet}")
            # Its words, read off the paint, light and dark.
            ctx, pg = browser_as(b, None, scheme="dark")
            go(pg, "/")
            press(pg, ".hello .cta [data-make]")
            pg.wait_for_timeout(800)
            pg.fill("#composeSheet [data-compose-words]", "Dark words.")
            press(pg, "#composeSheet [data-compose-post]")
            pg.wait_for_timeout(800)
            census["dark"] = pg.evaluate(CENSUS, "#composeOutSheet .make-sheet")
            close_ctx(ctx, pg)
            bad = {k: {x: v[x] for x in ("low", "small") if v and v[x]} for k, v in census.items()
                   if not v or v["low"] or v["small"] or v["read"] < 4}
            check("the ask's words read 4.5:1 or more on what is painted behind them, light and dark, every control 44px",
                  len(census) == 2 and not bad, json.dumps({k: (v or {}).get("lowest") for k, v in census.items()}) + " " + json.dumps(bad)[:300])
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(13, exc)

    # ------------------------------------------------------------------ 8
    # ------------------------------------------------------------------ 12
    # NOTHING IS LOST WHILE YOU WRITE (the Bluesky diagnostic's first fix, the
    # owner's "yes", Nov 28): what the sheet holds lived only in the page, so a
    # reload (or an iPhone putting the app away) lost the words and the
    # drawing. Kept on the device for this person now, put back unseen.
    # AND COUNTED AS THE SERVER COUNTS: no maxlength cut, an emoji one.
    if part(12, "nothing is lost while you write: words and drawing come back after a reload; counted as the server counts"):
        try:
            nell = someone(b, "nell", "Nell Ortiz")
            ctx, pg = browser_as(b, nell)
            go(pg, "/@nell")
            open_composer(pg)
            pg.fill("#composeWords", "Kept through a reload \U0001F3A8")
            tap(pg, "#composeSheet [data-compose-open=pad]")
            fr = editor_frame(pg, "skribl-pad")
            if fr:
                add_from_pad(pg, fr)
            pg.wait_for_timeout(800)
            before = pg.evaluate("() => SocialComposer.attached()")
            tap(pg, "#composeSheet [data-compose-cancel]")
            pg.wait_for_timeout(900)
            pg.reload()
            pg.wait_for_timeout(1500)
            open_composer(pg)
            back = pg.evaluate("""() => ({ words: document.getElementById('composeWords').value, att: SocialComposer.attached(),
              shown: !document.querySelector('[data-compose-draft]').hidden,
              post: document.querySelector('[data-compose-post]').getAttribute('aria-disabled'),
              left: document.querySelector('[data-compose-left]').textContent })""")
            tap(pg, "#composeSheet [data-compose-edit]")
            fr2 = editor_frame(pg, "skribl-pad")
            pg.wait_for_timeout(1500)
            drawn = fr2.evaluate("() => typeof strokes !== 'undefined' ? strokes.length : null") if fr2 else None
            check("words and a drawing written, put away and the page reloaded: the next Make opens on both, the words as"
                  " typed, the drawing attached and shown in its player, Post lit, the count as the server counts (an"
                  " emoji one); Edit drawing opens the Pad with the drawing on its canvas",
                  before and before.get("kind") == "payload" and back["words"] == "Kept through a reload \U0001F3A8"
                  and back["att"] == {"kind": "payload", "id": None} and back["shown"] and back["post"] == "false"
                  and back["left"] == str(500 - len("Kept through a reload \U0001F3A8")) and bool(drawn),
                  f"before {before}; after the reload {back}; strokes on the canvas {drawn}")
            if fr2:
                fr2.click("#composeCloseBtn")
                pg.wait_for_timeout(700)
            # Emptied, it is forgotten.
            tap(pg, "#composeSheet [data-compose-remove]")
            pg.fill("#composeWords", "")
            pg.wait_for_timeout(700)
            tap(pg, "#composeSheet [data-compose-cancel]")
            pg.wait_for_timeout(700)
            pg.reload()
            pg.wait_for_timeout(1500)
            open_composer(pg)
            empty = pg.evaluate("() => ({ words: document.getElementById('composeWords').value, att: SocialComposer.attached() })")
            # Past the limit: nothing cut, the count says how many over, Post says why.
            long_words = "a" * 510
            pg.fill("#composeWords", long_words)
            pg.wait_for_timeout(300)
            over = pg.evaluate("() => ({ len: document.getElementById('composeWords').value.length, left: document.querySelector('[data-compose-left]').textContent })")
            tap(pg, "#composeSheet [data-compose-post]")
            pg.wait_for_timeout(500)
            said = pg.evaluate("() => document.querySelector('[data-compose-say]').textContent")
            check("emptied (the drawing removed, the words cleared), it is forgotten: after a reload Make opens empty; and"
                  " past the limit nothing is cut, the count says \"10 over\", and Post says it is a little long",
                  empty == {"words": "", "att": None} and over == {"len": 510, "left": "10 over"}
                  and said == "That’s a little long: 500 characters at most.",
                  f"after emptying {empty}; past the limit {over}; Post said {said!r}")
            # Posted, it is forgotten.
            pg.fill("#composeWords", "Section 12, posted and forgotten")
            pg.wait_for_timeout(600)
            tap(pg, "#composeSheet [data-compose-post]")
            pg.wait_for_url(re.compile(r"/p/"), timeout=15000)
            pg.wait_for_timeout(800)
            go(pg, "/@nell")
            pg.wait_for_timeout(800)
            open_composer(pg)
            after_post = pg.evaluate("() => ({ words: document.getElementById('composeWords').value, att: SocialComposer.attached() })")
            check("posted, it is forgotten: the next page's Make opens empty", after_post == {"words": "", "att": None},
                  str(after_post))
            # A RETRY POSTS ONCE: the first Post reaches the server and its answer never comes back (the page hears a
            # network failure); Post again finds the post it made. Two posts by one key are never made.
            go(pg, "/@nell")
            open_composer(pg)
            pg.fill("#composeWords", "Section 12, sent once though pressed twice")
            pg.wait_for_timeout(600)
            lost = {"n": 0}

            def lose_answer(route):
                if lost["n"] == 0:
                    lost["n"] += 1
                    route.fetch()          # the server makes the post...
                    route.abort()          # ...and the page never hears
                else:
                    route.continue_()
            pg.route(re.compile(r"/posts$"), lose_answer)
            tap(pg, "#composeSheet [data-compose-post]")
            pg.wait_for_timeout(1500)
            said_lost = pg.evaluate("() => document.querySelector('[data-compose-say]').textContent")
            tap(pg, "#composeSheet [data-compose-post]")
            pg.wait_for_url(re.compile(r"/p/"), timeout=15000)
            pg.unroute(re.compile(r"/posts$"))
            landed = pg.url.rsplit("/", 1)[-1]
            twice = db("select public_id from social_posts where words = ?", ("Section 12, sent once though pressed twice",))
            k1 = nell.api("POST", "/posts", {"words": "Section 12, by its key", "key": "sectiontwelvekey01"})
            k2 = nell.api("POST", "/posts", {"words": "Section 12, by its key", "key": "sectiontwelvekey01"})
            kbad = nell.api("POST", "/posts", {"words": "Section 12, a bad key", "key": "no spaces!"})[0]
            bykey = db("select count(*) from social_posts where words = ?", ("Section 12, by its key",))[0][0]
            check("a retry posts once: the first Post made the post but its answer was lost (the sheet said it didn't"
                  " go); Post again lands on that same post, and one post was made; through the route, a second ask with"
                  " the same key answers the first post (again) and makes nothing, a key that is not one is refused",
                  lost["n"] == 1 and bool(said_lost) and twice == [(landed,)]
                  and k1[0] == 200 and k2[0] == 200 and (k2[1] or {}).get("post") == (k1[1] or {}).get("post")
                  and (k2[1] or {}).get("again") is True
                  and bykey == 1 and kbad == 400,
                  f"said {said_lost!r}; landed {landed}; rows {twice}; by key {k1} then {k2}, {bykey} row(s); bad key {kbad}")
            # CTRL+ENTER POSTS (the Bluesky diagnostic, Nov 28); Enter alone is a new line.
            go(pg, "/@nell")
            open_composer(pg)
            pg.fill("#composeWords", "Section 12, two lines")
            pg.focus("#composeWords")
            pg.keyboard.press("Enter")
            pg.keyboard.type("and posted from the keys")
            two = pg.evaluate("() => document.getElementById('composeWords').value")
            with pg.expect_navigation(timeout=15000):
                pg.keyboard.press("Control+Enter")
            keyed = db("select words from social_posts where words like 'Section 12, two lines%'")
            check("Ctrl+Enter posts from the words, as Post does; Enter alone is a new line",
                  two == "Section 12, two lines\nand posted from the keys" and "/p/" in pg.url
                  and keyed == [("Section 12, two lines\nand posted from the keys",)], f"{two!r}; {pg.url}; {keyed}")
            # A QUOTE IS KEPT TOO: Quote on her own post, words, put away, the page reloaded; the sheet opened by a
            # script (Make itself is a post of your own and lets a quote go, as it always did) holds the quote again.
            qp = landed
            go(pg, f"/p/{qp}", wait=900)
            tap(pg, ".post-page > .post-row .rp-btn")
            pg.wait_for_timeout(600)
            tap(pg, '#repostSheet [data-rp="quote"]')
            pg.wait_for_timeout(1200)
            pg.fill("#composeWords", "Section 12, a quote kept")
            pg.wait_for_timeout(700)
            tap(pg, "#composeSheet [data-compose-cancel]")
            pg.wait_for_timeout(700)
            pg.reload()
            pg.wait_for_timeout(1500)
            kept_q = pg.evaluate("""() => { SocialComposer.open(); return { words: document.getElementById('composeWords').value,
              quote: SocialComposer.quoted(),
              shown: !document.querySelector('[data-compose-quote]').hidden,
              has: !!document.querySelector('[data-compose-quote] .gal-quote, [data-compose-quote] a, [data-compose-quote] *') }; }""")
            check("a quote is kept too: its words and the post it quotes come back after a reload, the quote shown under the words",
                  bool(qp) and kept_q["words"] == "Section 12, a quote kept" and kept_q["quote"] == {"kind": "p", "id": qp}
                  and kept_q["shown"] and kept_q["has"],
                  f"post {qp}; {kept_q}")
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(12, exc)

    if part(14, "with a drawing attached the words start two lines tall, and the sheet's edge says when more is below (Dec 24)"):
        try:
            # THE OWNER, Dec 24, of the page "Blooby: three small looks": "Three small looks is yes to all". Its third:
            # "Make, after a draw-back: the last choice cut in half". The four quiet rows under a draw-back's drawing,
            # and on the owner's phone the fourth was sliced through its words (23 of its 44px showing). FIT: the box
            # typed in starts two lines tall while a drawing is attached, and still grows. FADE: where something is
            # still below, the sheet's last 34px fade into it, by as much as is left to see, and are clear at the end.
            # compose.js shown() and more(); social.css .cmp.has-drawing, .cmp-scroll.is-more.
            FOOT = """() => { const sc = document.querySelector('#composeSheet .cmp-scroll'), w = document.getElementById('composeWords');
              const rows = [...document.querySelectorAll('#composeSheet .cmp-who')].filter(e => e.getClientRects().length).map(e => e.getBoundingClientRect());
              const box = sc.getBoundingClientRect(), last = rows[rows.length - 1], cs = getComputedStyle(sc);
              const mask = cs.webkitMaskImage || cs.maskImage || 'none';
              return { words: Math.round(w.getBoundingClientRect().height), rows: rows.length,
                       last: last ? [Math.round(last.height), Math.round(Math.max(0, Math.min(box.bottom, last.bottom) - Math.max(box.top, last.top)))] : null,
                       spare: last ? Math.round(box.bottom - last.bottom) : null,
                       below: Math.round(sc.scrollHeight - sc.clientHeight - sc.scrollTop), more: sc.classList.contains('is-more'),
                       by: sc.style.getPropertyValue('--cmp-more') || null, fades: mask !== 'none' && /gradient/.test(mask),
                       // THE MASK'S LAST STOP, as the browser worked it out: how much of the foot is still there (0 gone, 1 whole).
                       foot: (() => { const m = [...mask.matchAll(/rgba?\\(([^)]*)\\)/g)].pop(); if (!m) return null;
                                      const n = m[1].split(/[,\\/\\s]+/).filter(Boolean); return n.length > 3 ? Math.round(parseFloat(n[3]) * 100) / 100 : 1; })() }; }"""
            # A frame on, so what watches the sheet's sizes has had its say.
            NEXT = "() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))"

            def foot(pg):
                pg.evaluate(NEXT)
                return pg.evaluate(FOOT)

            lior = someone(b, "lior", "Lior Ben")
            noor = someone(b, "noor", "Noor Haddad")
            # A DRAWING MADE ON A PHONE (its canvas 378 by 428, the owner's): a draw-back takes the canvas of what it
            # answers, and it is that shape, taller than a computer's, that left the fourth row cut. (On a computer's
            # 816 by 612 the rows have 139px to spare, and the box could be any height.)
            phone14 = {"version": 2, "schemaVersion": 2, "playbackMode": "replay", "canvasSize": {"cssWidth": 378, "cssHeight": 428},
                       "frames": [{"strokes": [{"x": round(189 + math.cos(i / 9) * (20 + i * 2), 1), "y": round(214 + math.sin(i / 9) * (20 + i * 2), 1),
                                                "color": "#7c5cff", "size": 6 + (i % 4), "t": i * 30, "start": i == 0} for i in range(40)],
                                   "strokeGroups": [40], "background": {"color": "#f6f2ea"}}]}
            st14, made14 = lior.api("POST", "/posts", {"words": "A drawing to answer", "payload": phone14})
            theirs = (made14 or {}).get("post")
            ctx, pg = browser_as(b, noor, "phone", "light")
            seen = {}
            go(pg, "/")
            open_composer(pg)
            seen["nothing attached"] = foot(pg)
            pg.evaluate("() => document.querySelector('#composeSheet [data-compose-cancel]').click()")
            pg.wait_for_timeout(700)
            # A DRAW-BACK, THROUGH THE REAL PAD: the pen on their post, a circle, Done; it comes straight back to Make.
            go(pg, "/p/" + str(theirs))
            tap(pg, f'[data-drawback="{theirs}"]')
            fr = editor_frame(pg, "skribl-pad")
            if fr:
                pg.wait_for_function("() => { const w = document.getElementById('composePad'); return !w.hidden && w.classList.contains('is-ready'); }", timeout=20000)
                fr.evaluate("() => { if (window.SkriblHints) window.SkriblHints.hide(); setTool('pen'); }")
                artdraw.draw(InFrame(pg, fr), CIRCLE, tempo=2.5, pause_tempo=3)
                pg.wait_for_timeout(400)
                if fr.evaluate("() => typeof recording !== 'undefined' && !!recording"):
                    fr.click("#recordBtn")
                for _ in range(100):
                    if pg.evaluate("() => !!(window.SocialComposer && SocialComposer.attached())"):
                        break
                    pg.wait_for_timeout(200)
                pg.wait_for_function("() => document.getElementById('composePad').hidden", timeout=15000)
                pg.wait_for_timeout(900)
            seen["a draw-back"] = foot(pg)
            none, back = seen["nothing attached"], seen["a draw-back"]
            check("with nothing attached the words box is as it was (three and a half lines, 92px) and nothing fades; after a"
                  " draw-back on the owner's phone (402 by 874) on a drawing made on one, it starts two lines tall (54px), and"
                  " the four quiet rows under the drawing are whole, the fourth with a little room under it (less than the"
                  " 38px the box gave up, so at three and a half lines it was cut): nothing below, nothing fades",
                  fr is not None and none["words"] == 92 and not none["more"] and not none["fades"]
                  and back["words"] == 54 and back["rows"] == 4 and back["last"] == [44, 44] and 8 <= back["spare"] < 38
                  and back["below"] <= 1 and not back["more"] and not back["fades"],
                  json.dumps(seen))

            # IT STILL GROWS, AND THEN THE EDGE SAYS MORE IS BELOW: whole with 34px or more under the foot, less over
            # the last of the way down, clear at the end.
            edge = {}
            pg.fill("#composeWords", "One line.\nA second.\nA third.\nAnd a fourth, so the rows are pushed under the foot.")
            pg.wait_for_timeout(300)
            edge["four lines typed"] = foot(pg)
            more14 = edge["four lines typed"]["below"]
            pg.evaluate("(by) => { const sc = document.querySelector('#composeSheet .cmp-scroll'); sc.scrollTop = sc.scrollHeight - sc.clientHeight - by; }", 17)
            pg.wait_for_timeout(200)
            edge["17px from the end"] = foot(pg)
            pg.evaluate("() => { const sc = document.querySelector('#composeSheet .cmp-scroll'); sc.scrollTop = sc.scrollHeight; }")
            pg.wait_for_timeout(200)
            edge["at the end"] = foot(pg)
            typed, near, end = edge["four lines typed"], edge["17px from the end"], edge["at the end"]
            check("...it still grows with what is typed (four lines: taller than three and a half), and with the rows pushed"
                  " under the foot the sheet's edge fades, whole (1.00) with 34px or more below, the foot of the mask gone;"
                  " 17px from the end it is half (0.50), AND SO IS THE MASK'S FOOT AS THE BROWSER PAINTS IT (the stylesheet"
                  " reads what the script says); at the end nothing fades",
                  typed["words"] > 92 and more14 >= 34 and typed["more"] and typed["by"] == "1.00" and typed["fades"]
                  and typed["foot"] == 0
                  and near["below"] == 17 and near["more"] and near["by"] == "0.50" and near["fades"] and near["foot"] == 0.5
                  and end["below"] <= 1 and not end["more"] and end["by"] is None and not end["fades"],
                  json.dumps(edge))

            # A SHORTER PHONE (375 by 667): the rows are below the edge either way there, and only the edge says so.
            pg.fill("#composeWords", "")
            pg.wait_for_timeout(200)
            pg.set_viewport_size({"width": 375, "height": 667})
            waits.sized(pg, 375, 667)
            pg.wait_for_timeout(500)
            short = foot(pg)
            # ...AND WITH THE DRAWING TAKEN OFF, the box is as it was.
            pg.set_viewport_size({"width": 402, "height": 874})
            waits.sized(pg, 402, 874)
            pg.wait_for_timeout(300)
            pg.evaluate("() => document.querySelector('#composeSheet [data-compose-remove]').click()")
            pg.wait_for_timeout(500)
            off = foot(pg)
            check("on a shorter phone (375 by 667) the rows are under the foot with the box two lines tall, and the edge fades"
                  " to say so; with the drawing taken off the box is three and a half lines again and nothing fades",
                  short["words"] == 54 and short["below"] >= 34 and short["more"] and short["by"] == "1.00" and short["fades"]
                  and off["words"] == 92 and not off["more"] and not off["fades"],
                  json.dumps({"a shorter phone": short, "the drawing taken off": off}))
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(14, exc)

    if part(8, "no page errors, no console errors, no CSP violations"):
        for who in list(_people.values()):
            try:
                ERRS.extend(f"csp: {v}" for v in who.pg.evaluate("() => window.__csp || []"))
            except Exception:
                pass
        check("no page errors, no console errors and no CSP violations on the composer's pages", not ERRS, "; ".join(ERRS[:4]))

    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1][:60] for r in bad)))
sys.exit(1 if bad else 0)
