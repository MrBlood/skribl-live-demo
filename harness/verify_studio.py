#!/usr/bin/env python3
"""The Studio (social/studio.py, studio.html, studio.js; the owner's big idea,
Dec 12, "We're artists first... You're safe from the masses, until you're
ready", and round one of the mocks, C, the easel: "All yes"; DECISIONS.md,
"The Studio, the owner's big idea"; docs/SOCIAL-SITE.md section 109), through
the demo's own server, with Chromium's virtual authenticator for the site's
people.

  1. THE WAY IN, AND NOBODY ELSE'S: signed out, /studio is the way in (Sign
     in, back here); your own page has the Studio button beside Edit profile,
     painted, with the Pad's nib, and nobody else's page has it; your tabs
     are Posts, Gallery, Likes and Bookmarks (the Drafts tab moved in), its
     old address sends you to the Studio and anybody else to your page; and
     a Studio shows its own person's work and nobody else's, in the page and
     in its source.
  2. THE EASEL: the piece last saved, its title, "Started just now", Keep
     drawing to the editor that made it (?draft=<id>); its board in the
     drawing's own shape from the first paint (a tall one tall), and the
     same once the player has it (nothing moves); played by the in-post
     player from its own drawing, painted, its pill "drawn in N sec" and no
     second time beside it; its ground the drawing's own; a Flip there says
     its pages and opens in Flip.
  3. THE SHELVES: "Also working on", the rest newest saved first, each to
     its own editor with its line; Released, your art newest first ("Released
     just now"), never a post with words nor anybody else's; "Start
     something", Make's own doors, as many as she has; quiet: no bell nor letters, the
     arrow at the top's start, back to your page, and Blooby's bar (the
     owner's yes, Dec 13: never a dead end); a heading only over something.
  4. EMPTY, AND PARTLY: nothing yet, Draw and Flip under the head and one
     quiet line, no heading; one piece and some art, no "Also working on".
  5. THE SHELF (the one Studio, the owner's "Yes", Dec 13): everything
     released is in the Studio, past twenty-four the newest twenty-four and
     Load more, which brings the rest after them (no See all off to the
     Gallery tab); each released piece wears the Gallery tab's eye, one tap
     hiding it from the Gallery and another bringing it back; past twelve
     pieces the search, which finds by name in progress and released alike,
     Start something stepping aside, and says so kindly when nothing is
     called that.
  6. KEEP DRAWING OPENS IT: the Pad with the easel's draft open and drawn;
     a Flip piece's tile opens Flip with its pages.
  7. A DESK (the one Studio's player, Dec 13): the stage beside the shelf,
     the easel at the left with its words under its drawing, the shelf at its
     right two across, and the stage in view while the shelf scrolls.
  8. EVERY WORD 4.5:1 ON WHAT IS PAINTED BEHIND IT, every target 44px:
     phone and desk, light and dark, full and empty.
  10. RELEASE (round two, "All yes"): beside Keep drawing, it opens the
     piece in the editor that made it with its Post sheet up, Post as art
     chosen and its title filled in, the address clean; posted, it opens its
     post and the piece has moved: gone from the drafts, the one before it on
     the easel, it first under Released; nobody lets go of anybody else's
     draft; a Flip piece's Release the same, in Flip.
  11. THE SITTINGS (round two, "All yes"): the Pad keeps when each take
     began (a finished take, then Keep drawing: two, the second from the first
     one's end), in the drawing and its autosave; a draft made over three
     weeks says "3 sittings" on the easel and on a tile, its pill "drawn in
     27 sec, over 3 weeks"; posted, its pill says the same and the drawing
     anybody can fetch holds no times.
  12. THE PAD'S WAY IN (round two's A, then "Yes to you": in Safari too):
     signed in at the site's address, the Pad's and Flip's ☰ has Studio
     where its Library was, with the Pad's nib, named "Your Studio", in
     Skribl's own app and in a browser; a tap opens the Studio, and its arrow
     goes back to the Pad. Signed out, the Studio too (one Studio, Dec 13),
     which asks them to sign in and comes back.
  13. WATCHING THE SITTINGS (round four's A, the owner's "Yes", Dec 13): a
     post's line keeps where each sitting after the first began, as places in
     the replay, never times; on its own page the strip under it breaks there,
     open through to the page; its link page says "sitting 2 of 3" between
     its clocks, and the bubble says it while scrubbing; the Pad's own replay
     breaks at the same places, worked out from its takes; a drawing of one
     sitting is as it was.
  14. THE PLAYER (the one Studio, the owner's "Yes", Dec 13): on a phone a
     released piece grows out of its tile into a sheet and plays there (read
     on every frame), Open its page and Copy link; swiped sideways, the next;
     swiped down, back into its own tile (read on every frame, from the
     sheet's size), the tile focused; the grow and the shrink each under way
     two frames after the picture is put on the page, asked without helping
     them (the frame reader works the picture's style out, which made a
     shrink that snapped look like a glide: Dec 13, filmed); with Reduce
     Motion nothing flies; on a desk it plays on the stage beside the shelf,
     fading in (asked the same way) with its finished picture held until it
     draws itself, its tile "Playing now", the arrow key stepping on, Back to
     your work in progress bringing the easel back.
  15. THE ⋯ MENUS (the one Studio's third answer, "Yes", Dec 13): a piece
     in progress has its ⋯ on the easel and each tile, Save as a .skribl file
     (its drawing whole, named for it), Rename (where it shows and inside its
     drawing; its owner's alone, a name too long refused) and Delete, which
     asks once; a released piece's ⋯, from its player: Edit, Share…, Hide
     from your Gallery (the site told) or Show, and Delete, which asks once.
  16. THE OLD ICON'S DRAWINGS, BROUGHT ALONG (the Pad, Blooby's everywhere,
     part B, the owner's "Yes", Dec 13): in Skribl's own app at the address
     Skribl moved from (127.0.0.1 in this run), its note rises once, saying
     what comes along (the drawing whose key it holds, its draft), and the
     ☰'s row opens it again; Bring my drawings packs them, a drawing whose
     key does not fit left behind, and opens the Studio with a token, kept
     through signing in; the Studio asks once, its address forgetting the
     token; brought, the drawing is theirs (its owner, its key no longer
     needed) and the draft joins theirs; the same link again asks nothing; a
     made-up one says so kindly; packing answers nowhere else.
  18. A, THE EASEL TAKES ANY PIECE (the owner's "A on th easel", Dec 13): on
     a desk the wall is every piece in progress, "Working on", the easel's
     own first and "On the easel"; a click puts a piece on the easel, where
     it draws itself, made ready out of sight and fading in, its picture
     held then let go (asked without helping it), its tile "On the easel";
     a Flip the same, its pages; a released piece then Back brings back the
     piece put there last; a tall piece no taller than the player's own
     ceiling. On a phone the wall is the rest, "Also working on"; a tap
     grows the piece into the sheet, where it draws itself; swiped back from
     the first it stays, swiped on the next slides in, swiped down it goes
     back into its tile, each move under way.
  20. THE ROOM LEFT (M4, the owner's "Yes", Dec 19): below ninety nothing
     of how many; from ninety "92 of 100 drafts", quiet at the right end of
     the heading that shows, on its baseline and its line, in the page's
     secondary ink, 4.5:1 light and dark, the heading's name "Also working on
     92 of 100 drafts"; at 100 the line that says what makes room, and a save
     past it refused in the Studio's words; a deletion said at once.
  21. FLIP KEEPS ITS SITTINGS (M4): its takes kept as it is drawn (a line
     half an hour and more after the last a new one), in the drawing and its
     autosave, never added by opening, playing or looking, gone with Clear
     all pages and back with its Undo; a Flip begun before its takes were
     kept counting that work as one sitting more (its day unknown, {at: 0,
     end: 0} first, put there by the first thing done to it); counted by the
     Pad's rule; "3
     sittings · 3 pages" on a tile, the easel's "Started just now · 3
     sittings", its pill "3 pages, over 3 weeks"; posted, the same, and no
     times in the drawing anybody can fetch.
  23. SAVED MEANS SAVED IN THE STUDIO (the owner's yes, Dec 24, to A on
     "Blooby, walked": the Studio said Saved and the piece was not in it):
     the Studio, Draw, a line, Done, and the piece is in the Studio, on the
     easel after the arrow; Draw again, Keep drawing, Done: the same piece
     further along, never a copy; the menu's Save still asks its name the
     first time; left in the middle of a take and opened again from the
     Studio it is not asked about, the canvas stays and the Studio has it; a
     new drawing is a new piece, and two Dones at once make one; changed on
     another device since, both are kept and it says why; a note gone
     stale never writes over another drawing; with no signal it says where
     the drawing is and goes by itself when the signal is back, or the next
     time the Pad opens; Done and the arrow at once, and the way back
     waits for the piece; the menu's Save takes it up again too, and names
     it; a full Studio says so in its own words; and in a composer, or signed out,
     Done keeps nothing but what it always did (lib/savedrafts.js keepSelf).
  26. NEVER WITHOUT WHAT HAS NOT COME BACK (Dec 26; the Pad and Flip): this
     browser's store refuses a piece's photo as it is opened again. The
     arrow, nothing touched: the Studio's copy still has the photo (it was
     written over without it). Drawn on meanwhile, it waits as it was and is
     owed the line, saying nothing by itself; once the photo is back both go
     together. The menu's Save keeps both and says why, and the copy is saved
     into after; the Studio's Release does not let the piece go. Its wrapping
     paper the same, and Done says where the drawing is. And a photo still
     being read as the arrow is tapped is waited for. STUDIO_ED=Pad or Flip.
  27. WHAT THE STUDIO WAS PROMISED REACHES IT, WHATEVER THE CANVAS HOLDS BY
     THEN (Dec 26; the Pad and Flip; lib/tostudio.js): a drawing with a
     photo, kept with no signal ("Your Studio gets it when you're back
     online"), then New and another drawn; a file opened over it; the page
     closed and the OTHER editor opened. The signal back, it is in the
     Studio, whole, once. New undone, it is one piece and not two; a piece
     the Studio has, drawn on with no signal and changed on another device
     meanwhile, both are kept. Two tabs as the signal comes back send one.
     Somebody else signed in on that browser is not sent it. A store that
     will not keep it, or its photo still on its way: it waits, and is
     offered. A full Studio: said, and it goes when there is room.
     STUDIO_ED as for 26; STUDIO_ROW=<words> runs the stories they name.
  9. NO PAGE ERRORS, NO CONSOLE ERRORS AND NO CSP VIOLATIONS (run last).

TWO HALVES (Dec 26): with 26 it stood near the ten minutes a suite has on CI.
This file runs sections 1 to 22 as itself, and verify_studio2.py runs it again
with STUDIO_HALF=2 for 23 to 26, the pieces that keep themselves, and
verify_tostudio.py (the Pad) and verify_tostudio2.py (Flip) with
STUDIO_HALF=3 for 27; 9 is last in each. STUDIO_PART=<n>[,<m>] runs those sections only (calibration). Each row was
shown red by breaking the part it reads, and green as built: DECISIONS.md,
"The Studio, step 1".
"""
import base64
import html
import io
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
from http.cookiejar import CookieJar
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import browsing
from assertions import make_check
import waits  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PART = os.environ.get("STUDIO_PART", "")
HALF = os.environ.get("STUDIO_HALF", "1")
HALVES = {23: "2", 24: "2", 25: "2", 26: "2", 27: "3"}      # verify_studio2.py's, and verify_tostudio.py's (TWO HALVES, above)
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART:
        if str(n) not in PART.split(","):
            return False
    elif n != 9 and HALVES.get(n, "1") != HALF:
        return False
    print(f"\nSTUDIO {n} — {label}")
    return True


def stopped(n, exc):
    """A section whose steps could not go on says so as a red row, and the run goes on."""
    check(f"section {n} ran to its end", False, str(exc).splitlines()[0][:200] if str(exc) else repr(exc))


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence the Studio works.")
    raise SystemExit(77)
try:
    import webauthn  # noqa: F401  -- the site's own dependency (constraints.txt)
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc} (pip install -r constraints.txt --require-hashes)")
    raise SystemExit(77)
try:
    from PIL import Image, ImageDraw
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc} (harness/requirements.txt: a draft's picture is made with Pillow here)")
    raise SystemExit(77)


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ---- the demo's own server, with what the site's people need -------------------
TMP = tempfile.mkdtemp(prefix="studio-")
DB = os.path.join(TMP, "site.db")
OWN = owndb.fresh(DB)
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=OWN.url, SECRET_KEY="verify-studio-" + secrets.token_hex(8),
           SKRIBL_CSRF_PROTECT="1", SKRIBL_SOCIAL_FIRST_INVITE=FIRST, SKRIBL_STAND_IN="0",
           SKRIBL_TRUSTED_PROXIES="1", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000",
           # The site at the top of its own address, as blooby.app is: the Pad and Flip post on the site there
           # (Post as art), which Release is (section 10).
           SKRIBL_SOCIAL_HOME_HOSTS="localhost",
           # And 127.0.0.1 the address Skribl moved from, as the demo's own name is once blooby.app is its home
           # (section 16: the old icon's note). No other section opens a page there.
           SKRIBL_SOCIAL_MOVED_HOSTS="127.0.0.1",
           # Unlocked: the lock is verify_lock's (app.py, _site_lock).
           BLOOBY_LOCK="0")
for k in ("SKRIBL_SOCIAL", "SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_DEMO_IDENTITY",
          "SKRIBL_DEMO_LOGIN_KEY", "SKRIBL_SOCIAL_HOSTS", "SKRIBL_SQLITE_FOREIGN_KEYS"):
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

# A PHONE IS A TOUCH PHONE (WORKING-AGREEMENTS): is_mobile and has_touch, the owner's 402 x 874.
PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=1, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1280, "height": 800}, device_scale_factor=1)
ERRS = []
WATCH = ("document.addEventListener('securitypolicyviolation', e => "
         "(window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));")
# THE BOARD AT ITS FIRST PAINT: its height when the page is parsed, before the drawing is fetched (studio.js).
FIRST_PAINT = ("document.addEventListener('DOMContentLoaded', () => { const b = document.querySelector('.st-board');"
               " if (b) { const r = b.getBoundingClientRect(); window.__board0 = { w: r.width, h: r.height }; } });")
# DOES IT GLIDE, ASKED WITHOUT HELPING IT (verify_studio 14 and 18; Dec 13: filmed, the shrink landed in its tile in one frame and the
# stage's piece popped in). FLY above reads the picture's box on every frame, and that read works out its
# style where it starts, which is the very thing the code forgot: under FLY a glide that would snap glides.
# This asks each moving piece, two frames after it is put on the page (past the style change that starts a
# transition or doesn't), which transitions it has running; and notes the held picture coming and going.
PROBE = """window.__probe = []; window.__stills = []; window.__order = [];
  new MutationObserver(rs => rs.forEach(r => {
    if (r.type === 'attributes') {
      const t = r.target;
      if (r.attributeName === 'class' && t.matches('.st-easel') && t.classList.contains('is-turning')
          && !(r.oldValue || '').split(' ').includes('is-turning')) window.__order.push('turn');
      if (r.attributeName === 'data-skribl-inline' && r.oldValue === null)
        window.__order.push(t.closest('.st-easel') ? 'built on the easel' : t.closest('.st-view') ? 'built in the sheet' : 'built away');
      return;
    }
    r.addedNodes.forEach(n => { if (!(n instanceof Element)) return;
      if (n.classList.contains('st-still')) { window.__stills.push(['in', !!n.closest('.st-easel')]);
        window.__order.push(n.closest('.st-easel') ? 'held on the easel' : 'held away'); }
      const kind = n.classList.contains('st-fly') ? 'fly'
        : (n.parentElement && n.parentElement.matches('.st-easel')) ? (n.classList.contains('st-piece') ? 'stage' : 'easel') : null;
      const ready = !!n.querySelector('.skribl-inline[data-skribl-inline]'), held = !!n.querySelector('.st-still');
      const work = n.classList.contains('is-work');
      if (kind) requestAnimationFrame(() => requestAnimationFrame(() => { const running = n.isConnected ? n.getAnimations().map(a => a.transitionProperty || 'other') : null;
        window.__probe.push({ kind, work, ready, held, running,
          shown: n.isConnected && n.getBoundingClientRect().height > 0 && getComputedStyle(n).visibility !== 'hidden' }); })); });
    r.removedNodes.forEach(n => { if (n instanceof Element && n.classList.contains('st-still')) window.__stills.push(['out', null]); });
  })).observe(document, { childList: true, subtree: true, attributes: true, attributeOldValue: true,
                         attributeFilter: ['class', 'data-skribl-inline'] });"""
# `__order` (18, A): a piece in progress is made ready out of sight, its player built and its finished picture held
# away from the easel BEFORE the easel begins to turn, so the turn is only a swap and no empty easel shows between.

RECT = "(s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }"
_addr = [0]


def address():
    _addr[0] += 1
    return f"10.{190 + _addr[0] // 250}.{_addr[0] % 250}.9"


def db(sql, args=()):
    con = OWN.connect()
    try:
        return con.execute(sql, args).fetchall()
    finally:
        con.close()


def cli(*args):
    out = subprocess.run([sys.executable, "-m", "flask", "--app", "app", "social", *args, "--base", BASE],
                         cwd=ROOT, env=ENV, capture_output=True, text=True, timeout=120)
    return out.stdout.strip().splitlines()[-1] if out.returncode == 0 else None


def drawing(seed=0, n=40, step=30, size=(816, 612), flip=False):
    """A small drawing as the editors hand one back (`n` points `step` ms apart), or a Flip of three pages."""
    pts = [{"x": round(size[0] / 2 + math.cos((i + seed) / 9) * (30 + i * 3), 1),
            "y": round(size[1] / 2 + math.sin((i + seed) / 9) * (30 + i * 3), 1),
            "color": "#7c5cff", "size": 6 + (i % 4), "t": i * step, "start": i == 0} for i in range(n)]
    body = {"version": 2, "schemaVersion": 2, "playbackMode": "flip" if flip else "replay",
            "canvasSize": {"cssWidth": size[0], "cssHeight": size[1]},
            "frames": [{"strokes": pts, "strokeGroups": [n], "background": {"color": "#f6f2ea"}}]}
    if flip:
        body["fps"] = 12
        body["frames"] += [{"strokes": [dict(p, x=p["x"] + 20 * k) for p in pts], "strokeGroups": [n],
                            "background": {"color": "#f6f2ea"}} for k in (1, 2)]
    return body


def thumb_of(rgb, size=(240, 180)):
    """A draft's small picture as the editors make one: a JPEG data URL of the canvas's shape, the paper and a line."""
    w, h = size
    im = Image.new("RGB", size, (246, 242, 234))
    ImageDraw.Draw(im).line([(w * 0.15, h * 0.66), (w * 0.38, h * 0.27), (w * 0.62, h * 0.77), (w * 0.85, h * 0.32)],
                            fill=rgb, width=8)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **kw):
        return None


class Client:
    """The site's own requests, without a browser, as a signed-in person (or nobody)."""

    def __init__(self, cookies=None, xff=None, origin=BASE):
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()), _NoRedirect())
        self.xff = xff or address()
        self.origin = origin
        self.token = None
        self.cookie_header = "; ".join(f"{c['name']}={c['value']}" for c in (cookies or []))

    def _req(self, method, path, body=None, headers=None):
        h = {"X-Forwarded-For": self.xff}
        if self.cookie_header:
            h["Cookie"] = self.cookie_header
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            h["Content-Type"] = "application/json"
        if method == "POST" and self.origin:
            h["Origin"] = self.origin
        h.update(headers or {})
        req = urllib.request.Request(BASE + path, data=data, method=method, headers=h)
        try:
            with self.op.open(req, timeout=60) as r:
                return r.status, r.read().decode("utf-8", "replace"), dict(r.headers)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace"), dict(e.headers)

    def get(self, path):
        st, text, headers = self._req("GET", path)
        m = re.search(r'<meta name="social-csrf" content="([^"]+)"', text)
        if m:
            self.token = m.group(1)
        return st, text, headers

    def post_json(self, path, body):
        st, text, _ = self._req("POST", path, body=body, headers={"X-Social-CSRF": self.token or ""})
        try:
            return st, json.loads(text)
        except ValueError:
            return st, text


class Person:
    """One browser with its own passkey, from an address of its own."""

    def __init__(self, b):
        self.xff = address()
        self.ctx = b.new_context(extra_http_headers={"X-Forwarded-For": self.xff}, **PHONE)
        self.ctx.add_init_script(WATCH)
        self.pg = self.ctx.new_page()
        self.pg.on("pageerror", lambda e: ERRS.append(f"join pageerror: {e} @ {self.pg.url}"))
        cdp = self.ctx.new_cdp_session(self.pg)
        cdp.send("WebAuthn.enable")
        cdp.send("WebAuthn.addVirtualAuthenticator", {"options": {
            "protocol": "ctap2", "transport": "internal", "hasResidentKey": True, "hasUserVerification": True,
            "isUserVerified": True, "automaticPresenceSimulation": True}})
        self.handle = None

    def client(self):
        return Client(cookies=self.ctx.cookies(BASE), xff=self.xff)


def browser_as(b, who, screen="phone", scheme="light", reduced=False, init=None):
    kw = {"reduced_motion": "reduce"} if reduced else {}
    ctx = b.new_context(color_scheme=scheme, extra_http_headers={"X-Forwarded-For": who.xff if who else address()},
                        **(PHONE if screen == "phone" else DESK), **kw)
    ctx.add_init_script(WATCH)
    for s_ in ([init] if isinstance(init, str) else (init or [])):
        ctx.add_init_script(s_)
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


def member(b, handle, name):
    """Somebody who joined through an invite (the first through the first invite code), signed in."""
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


def save_draft(who, kind, title, payload, thumbnail):
    """A draft saved to `who`'s account through Skribl's own API, as the editors' Save does: its id."""
    ctx = who.ctx
    ctx.request.get(BASE + "/api/skribls?limit=1")
    tok = next((c["value"] for c in ctx.cookies(BASE) if c["name"] == "skribl_csrf"), "")
    r = ctx.request.post(BASE + "/api/drafts", data=json.dumps({"kind": kind, "title": title, "payload": payload,
                                                                "thumbnail": thumbnail}),
                         headers={"Content-Type": "application/json", "X-Skribl-CSRF": tok})
    return r.json().get("id") if r.ok else f"refused {r.status} {r.text()[:120]}"


def post_art(who, title, seed):
    """Art, as Post as art sends it (/posts, art: true): its post's address, or None."""
    c = who.client()
    c.get("/")
    st, j = c.post_json("/posts", {"art": True, "title": title, "payload": drawing(seed=seed)})
    return j.get("post") if st == 200 and isinstance(j, dict) else None


def post_words(who, words, seed):
    """A post with words and a drawing (not art): its address, or None."""
    c = who.client()
    c.get("/")
    st, j = c.post_json("/posts", {"words": words, "payload": drawing(seed=seed)})
    return j.get("post") if st == 200 and isinstance(j, dict) else None


def studio(pg, wait_player=True):
    """The Studio opened, and (with a piece on the easel) its player ready."""
    pg.goto(BASE + "/studio")
    pg.wait_for_load_state("load")
    if wait_player and pg.query_selector("[data-studio-easel]"):
        try:
            pg.wait_for_function("() => document.querySelector('[data-studio-easel]').classList.contains('is-playing-ready')",
                                 timeout=15000)
        except Exception:  # noqa: BLE001 -- a player that never came is the rows' red
            pass
    pg.wait_for_timeout(500)


# What a Studio shows, read off the page: its parts in order, each painted where it is.
READ_STUDIO = r"""() => {
  const painted = e => { if (!e || !e.getClientRects().length) return false; const r = e.getBoundingClientRect();
    const x = r.left + r.width / 2, y = r.top + Math.min(r.height / 2, innerHeight - r.top - 2);
    if (y < 0 || y > innerHeight) return 'offscreen';
    const at = document.elementFromPoint(x, y); return !!at && (at === e || e.contains(at)); };
  // A RELEASED TILE SITS IN ITS EYE'S CELL (the one Studio's shelf, Dec 13): the tile, its eye beside it.
  // WHAT IS SHOWN (A, the easel takes any piece, Dec 13: the piece on the easel has its tile on a desk only, hidden
  // under the easel on a phone).
  const tiles = sel => [...document.querySelectorAll(sel + ' > .gal-tile, ' + sel + ' > .gal-cell > .gal-tile')].filter(a => a.getClientRects().length).map(a => ({
    href: a.getAttribute('href'), draft: a.getAttribute('data-draft'), kind: a.getAttribute('data-kind'), post: a.getAttribute('data-post'),
    title: (a.querySelector('.gal-title') || {}).textContent, line: (a.querySelector('.ga-who') || {}).textContent,
    eye: (() => { const c = a.closest('[data-eye-cell]'), e = c && c.querySelector('.gal-eye');
                  return e ? { hidden: c.classList.contains('is-hidden'), pressed: e.getAttribute('aria-pressed'), at: e.getAttribute('data-eye'),
                               painted: painted(e) } : null; })(),
    img: (() => { const i = a.querySelector('img'); return i ? { ok: i.complete && i.naturalWidth > 0, fit: getComputedStyle(i).objectFit } : null; })() }));
  const easel = document.querySelector('[data-studio-easel]');
  const board = easel && easel.querySelector('.st-board');
  const box = document.getElementById('studioEasel');
  const keep = easel && easel.querySelector('.st-acts a');
  const dur = box && box.querySelector('.skribl-inline-dur');
  const pill = box && box.querySelector('.skribl-inline-play');
  // THE PILL IS SEEN, NOT TAPPED (the veil takes the tap, so a point there finds the veil): on the drawing,
  // whole inside the board, and drawn (not hidden, not faded out).
  const shown = e => { if (!e || !e.getClientRects().length) return false; const r = e.getBoundingClientRect(), o = board.getBoundingClientRect(), c = getComputedStyle(e);
    return r.left >= o.left - 0.5 && r.right <= o.right + 0.5 && r.top >= o.top - 0.5 && r.bottom <= o.bottom + 0.5
           && c.visibility === 'visible' && +c.opacity > 0.9 && r.width > 40; };
  let ink = null;
  const cv = box && box.querySelector('canvas.skribl-inline-canvas');
  if (cv && cv.width && cv.height) { try { const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data; let n = 0;
    for (let i = 0; i < d.length; i += 16) { if (Math.abs(d[i] - 246) + Math.abs(d[i + 1] - 242) + Math.abs(d[i + 2] - 234) > 60) n++; } ink = n; } catch (e) { ink = 'unread'; } }
  const back = document.querySelector('header.top a.top-back');
  const br = board && board.getBoundingClientRect();
  const doors = [...document.querySelectorAll('.st-ways .make-door')].map(a => ({ href: a.getAttribute('href'),
    words: a.querySelector('.make-words').innerText.replace(/\s+/g, ' ').trim() }));
  return {
    title: (document.querySelector('.page-title') || {}).textContent, sub: (document.querySelector('.page-sub') || {}).textContent,
    heads: [...document.querySelectorAll('.st-page h2.st-h')].filter(h => h.getClientRects().length).map(h => h.textContent.trim()),
    easel: easel ? { title: easel.querySelector('.st-ttl').textContent, line: easel.querySelector('.st-line').textContent,
                     keep: keep && keep.getAttribute('href'), keepWords: keep && keep.textContent.trim(), keepPainted: painted(keep),
                     ready: easel.classList.contains('is-playing-ready'), w: br.width, h: br.height,
                     first: window.__board0 || null, boxAr: box ? box.style.aspectRatio : null,
                     ground: getComputedStyle(board).getPropertyValue('--plate-ground').trim(),
                     ink: ink, pill: pill ? pill.innerText.trim() : null, pillPainted: shown(pill),
                     dur: dur ? (dur.getClientRects().length ? dur.getBoundingClientRect().width : 0) : 0 } : null,
    works: tiles('[data-studio-works]'), released: tiles('[data-studio-released]'),
    more: (() => { const m = document.querySelector('.st-more'); return m ? { tag: m.tagName, href: m.getAttribute('href'), words: m.textContent.trim(),
                                                                              next: !!m.getAttribute('data-next') } : null; })(),
    find: (() => { const i = document.querySelector('.st-find input[type=search]'); return i ? { value: i.value, placeholder: i.placeholder,
                                                                                               label: i.getAttribute('aria-label'), painted: painted(i) } : null; })(),
    doors: doors, empty: (document.querySelector('.st-empty') || {}).textContent || null,
    order: [...document.querySelectorAll('.st-page > *:not(.st-shelf), .st-page > .st-shelf > *')].map(e => e.className.split(' ')[0] || e.tagName),
    nav: (() => { const n = document.querySelector('nav.nav'); if (!n || !n.getClientRects().length) return null;
                  const r = n.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
                  return { painted: !!at && n.contains(at), tabs: n.querySelectorAll('a[href], button').length }; })(),
    bell: !!document.querySelector('.top-bell, .top-letters'),
    back: back ? { href: back.getAttribute('href'), label: back.getAttribute('aria-label'), left: back.getBoundingClientRect().left,
                   painted: painted(back) } : null,
  }; }"""

READ = """(sel) => {
  const rgba = s => { const m = (s.match(/[\\d.]+/g) || []).map(Number); return m.length >= 3 ? [m[0], m[1], m[2], m.length > 3 ? m[3] : 1] : null; };
  const lum = c => { const v = c.slice(0, 3).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
                     return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const ground = e => { const layers = [];
    for (let n = e; n; n = n.parentElement) { const b = rgba(getComputedStyle(n).backgroundColor);
      if (b && b[3] > 0) { layers.push(b); if (b[3] >= 1) break; } }
    let g = [255, 255, 255];
    for (let i = layers.length - 1; i >= 0; i--) { const l = layers[i]; g = [0, 1, 2].map(k => l[k] * l[3] + g[k] * (1 - l[3])); }
    return g; };
  const SKRIBLS = '.skribl-inline, .skribl-inline-line';
  const out = { read: 0, low: [], small: [], lowest: 99 };
  const roots = [...document.querySelectorAll(sel)];
  roots.forEach(root => root.querySelectorAll('*').forEach(e => {
    if (!e.getClientRects().length || e.closest('[hidden], .words, .sr, ' + SKRIBLS)) return;
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (!own) return;
    const r = e.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) return;
    const c = document.elementFromPoint(Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), Math.min(innerHeight - 1, Math.max(0, r.top + r.height / 2)));
    if (!c || !(c === e || e.contains(c) || c.contains(e))) return;
    const st = getComputedStyle(e);
    if (+st.opacity === 0) return;
    const k = ratio(rgba(st.color), ground(e));
    out.read++; out.lowest = Math.min(out.lowest, Math.round(k * 100) / 100);
    if (k < 4.5) out.low.push((e.className || e.tagName) + ' "' + e.textContent.trim().slice(0, 24) + '" ' + k.toFixed(2));
  }));
  roots.forEach(root => root.querySelectorAll('a[href], button').forEach(e => {
    if (!e.getClientRects().length || e.closest('[hidden], .words, ' + SKRIBLS)) return;
    if (getComputedStyle(e).visibility === 'hidden') return;
    const r = e.getBoundingClientRect();
    if (r.width < 44 || r.height < 44) out.small.push((e.className || e.tagName) + ' "' + (e.textContent || '').trim().slice(0, 20) + '" ' + Math.round(r.width) + 'x' + Math.round(r.height));
  }));
  return out; }"""

T = {}


def people(b):
    """Ana's work in progress and art, Ben's own, Cy with nothing, and Dee's thirteen pieces of art."""
    if T:
        return T
    tag = secrets.token_hex(3)
    ana, ben, cy, dee = (member(b, "ana", "Ana Ruiz"), member(b, "ben", "Ben Ode"), member(b, "cyd", "Cyd Park"),
                         member(b, "dee", "Dee Fox"))
    # HER DRAFTS, oldest saved first: the cat, the bike (a Flip), the snail, and last a tall one, on the easel.
    d1 = save_draft(ana, "pad", f"Marlowe {tag}", drawing(seed=1), thumb_of((31, 27, 46)))
    d2 = save_draft(ana, "flip", f"The bike {tag}", drawing(seed=2, flip=True), thumb_of((255, 111, 145)))
    d3 = save_draft(ana, "pad", f"Slow going {tag}", drawing(seed=3), thumb_of((124, 92, 255)))
    d4 = save_draft(ana, "pad", f"A tall one {tag}", drawing(seed=4, size=(612, 816)), thumb_of((124, 92, 255), (180, 240)))
    art = [post_art(ana, f"Memento {tag}", 11), post_art(ana, f"Biscuit {tag}", 12)]
    words = post_words(ana, f"Just words and a doodle {tag}", 13)
    bd = save_draft(ben, "pad", f"Ben's own draft {tag}", drawing(seed=21), thumb_of((31, 27, 46)))
    bart = post_art(ben, f"Ben's art {tag}", 22)
    dart = [post_art(dee, f"Dee {k} {tag}", 30 + k) for k in range(13)]
    T.update(tag=tag, ana=ana, ben=ben, cy=cy, dee=dee, d1=d1, d2=d2, d3=d3, d4=d4, art=art, words=words, bd=bd,
             bart=bart, dart=dart)
    made = [d1, d2, d3, d4, bd] + art + [words, bart] + dart
    check("the Studio's people: Ana's four drafts (the last a tall one), her two pieces of art and a post with words;"
          " Ben's draft and art; Cy with nothing; Dee's thirteen pieces of art",
          all(isinstance(x, str) and not x.startswith("refused") for x in made), json.dumps(made)[:400])
    return T


with sync_playwright() as p:
    b = p.chromium.launch()

    # ------------------------------------------------------------------ 1
    if part(1, "the way in, and nobody else's"):
        try:
            P = people(b)
            ana, ben, tag = P["ana"], P["ben"], P["tag"]
            st_, _, hd = Client()._req("GET", "/studio")
            loc = urllib.parse.urlsplit(hd.get("Location") or "")
            check("signed out, the Studio is the way in: Sign in, and back to the Studio after",
                  st_ == 302 and loc.path == "/signin" and urllib.parse.parse_qs(loc.query).get("next") == ["/studio"],
                  f"{st_} {hd.get('Location')}")
            seen = {}
            for who, path, label in ((ana, "/@ana", "her own"), (ben, "/@ana", "Ben's view"),
                                     (None, "/@ana", "signed out"), (ben, "/@ben", "Ben's own")):
                ctx, pg = browser_as(b, who)
                pg.goto(BASE + path)
                pg.wait_for_load_state("load")
                pg.wait_for_timeout(300)
                seen[label] = pg.evaluate("""() => { const a = document.querySelector('[data-studio-door]');
                  const acts = a ? [...a.parentElement.children].filter(e => e.getClientRects().length).map(e => e.textContent.trim()) : null;
                  let hit = false; if (a) { const r = a.getBoundingClientRect(); const at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); hit = !!at && (at === a || a.contains(at)); }
                  return { door: a ? { href: a.getAttribute('href'), words: a.textContent.trim(), nib: !!a.querySelector('svg.nib-ic'),
                                       painted: hit, h: a.getBoundingClientRect().height, acts: acts } : null,
                           tabs: [...document.querySelectorAll('[data-prof-tabs] a')].map(t => t.textContent.trim()),
                           src: document.documentElement.outerHTML.includes('/studio') }; }""")
                close_ctx(ctx, pg)
            own = seen["her own"]["door"]
            check("her own page has the Studio button: beside Edit profile, \"Studio\" with the Pad's nib, painted, 44px"
                  " tall or more, to /studio; Ben's own page has his",
                  bool(own) and own["href"] == "/studio" and own["words"] == "Studio" and own["nib"] and own["painted"] is True
                  and own["h"] >= 44 and (own["acts"] or [None, None])[0] == "Edit profile" and own["acts"][1] == "Studio"
                  and bool(seen["Ben's own"]["door"]), json.dumps(seen)[:700])
            check("nobody else's view of her page has it, nor its address, in the page or its source (Ben's, signed out)",
                  all(not seen[k]["door"] and not seen[k]["src"] for k in ("Ben's view", "signed out")),
                  json.dumps({k: (seen[k]["door"], seen[k]["src"]) for k in ("Ben's view", "signed out")}))
            check("her tabs are Posts, Gallery, Likes and Bookmarks: the Drafts tab moved into the Studio",
                  seen["her own"]["tabs"] == ["Posts", "Gallery", "Likes", "Bookmarks"], json.dumps(seen["her own"]["tabs"]))
            ac, bc = ana.client(), ben.client()
            a_old, _, a_hd = ac._req("GET", "/@ana/drafts")
            b_old, _, b_hd = bc._req("GET", "/@ana/drafts")
            more = ac._req("GET", "/@ana/more?tab=drafts")[0]
            check("the Drafts tab's old address sends her to the Studio and anybody else to her page; its JSON answers 404",
                  a_old == 302 and urllib.parse.urlsplit(a_hd.get("Location") or "").path == "/studio"
                  and b_old == 302 and urllib.parse.urlsplit(b_hd.get("Location") or "").path == "/@ana" and more == 404,
                  f"hers {a_old} {a_hd.get('Location')}; Ben {b_old} {b_hd.get('Location')}; JSON {more}")
            # The source as it reads: a name's apostrophe is written &#39; there.
            a_src = html.unescape(ac.get("/studio")[1])
            b_src = html.unescape(bc.get("/studio")[1])
            hers = [f"Marlowe {tag}", f"The bike {tag}", f"Slow going {tag}", f"A tall one {tag}", f"Memento {tag}",
                    f"Biscuit {tag}", P["d1"], P["d2"], P["d3"], P["d4"]]
            his = [f"Ben's own draft {tag}", f"Ben's art {tag}", P["bd"]]
            check("a Studio is its own person's: Ben's has his draft and art and none of Ana's, in its source; Ana's has"
                  " hers and none of Ben's",
                  all(x in b_src for x in his) and not any(x in b_src for x in hers)
                  and all(x in a_src for x in hers) and not any(x in a_src for x in his),
                  f"Ben's has Ana's {[x for x in hers if x in b_src]}; Ana's has Ben's {[x for x in his if x in a_src]};"
                  f" missing {[x for x in his if x not in b_src] + [x for x in hers if x not in a_src]}")
        except Exception as exc:  # noqa: BLE001
            stopped(1, exc)

    # ------------------------------------------------------------------ 2
    if part(2, "the easel: the piece last saved, its shape from the first paint, played and painted"):
        try:
            P = people(b)
            ana, tag = P["ana"], P["tag"]
            looks = {}
            for scheme in ("light", "dark"):
                ctx, pg = browser_as(b, ana, "phone", scheme, init=FIRST_PAINT)
                studio(pg)
                looks[scheme] = pg.evaluate(READ_STUDIO)
                close_ctx(ctx, pg)
            e = (looks["light"] or {}).get("easel") or {}
            check("the easel holds the piece last saved (the tall one): its title, \"Started just now\", and Keep drawing,"
                  " painted, to the Pad with ?draft=<its id>",
                  e.get("title") == f"A tall one {tag}" and e.get("line") == "Started just now"
                  and e.get("keep") == f"/skribl-pad?draft={P['d4']}" and e.get("keepWords") == "Keep drawing"
                  and e.get("keepPainted") is True, json.dumps(e)[:500])
            shapes = {k: (v.get("easel") or {}) for k, v in looks.items()}
            check("its board is the drawing's own shape from the first paint (a tall one 3:4, from its picture) and the"
                  " same once the player has it: nothing moves; light and dark",
                  all(x.get("first") and abs(x["first"]["w"] / x["first"]["h"] - 0.75) <= 0.01
                      and abs(x["first"]["h"] - x["h"]) <= 0.5 and abs(x["w"] / x["h"] - 0.75) <= 0.01
                      and (x.get("boxAr") or "").replace(" ", "") in ("612/816",) for x in shapes.values()),
                  json.dumps({k: (x.get("first"), x.get("w"), x.get("h"), x.get("boxAr")) for k, x in shapes.items()}))
            check("it is played by the in-post player from its own drawing: ready, painted (its ink on the canvas), its"
                  " pill \"drawn in N sec\" on the drawing, no second time beside it, its ground the drawing's own;"
                  " light and dark",
                  all(x.get("ready") and isinstance(x.get("ink"), int) and x["ink"] > 40
                      and re.fullmatch(r"drawn in \d+ sec", x.get("pill") or "") and x.get("pillPainted") is True
                      and not x.get("dur") and x.get("ground") == "#f6f2ea" for x in shapes.values()),
                  json.dumps({k: {q: x.get(q) for q in ("ready", "ink", "pill", "pillPainted", "dur", "ground")}
                              for k, x in shapes.items()}))
            # A FLIP ON THE EASEL: Eve's one piece is a Flip; its pill says its pages, Keep drawing opens Flip.
            eve = member(b, "eve", "Eve Lund")
            ef = save_draft(eve, "flip", f"Eve's flip {tag}", drawing(seed=40, flip=True), thumb_of((255, 111, 145)))
            ctx, pg = browser_as(b, eve, "phone", "light")
            studio(pg)
            f_ = (pg.evaluate(READ_STUDIO) or {}).get("easel") or {}
            close_ctx(ctx, pg)
            check("a Flip on the easel: played, painted, its pill \"3 pages\", and Keep drawing to Flip with ?draft=<its id>",
                  f_.get("ready") and isinstance(f_.get("ink"), int) and f_["ink"] > 40 and f_.get("pill") == "3 pages"
                  and f_.get("keep") == f"/flip?draft={ef}", json.dumps(f_)[:400])
        except Exception as exc:  # noqa: BLE001
            stopped(2, exc)

    # ------------------------------------------------------------------ 3
    if part(3, "the shelves: Also working on, Released, Start something; quiet"):
        try:
            P = people(b)
            ana, tag = P["ana"], P["tag"]
            ctx, pg = browser_as(b, ana, "phone", "light")
            studio(pg)
            s = pg.evaluate(READ_STUDIO)
            close_ctx(ctx, pg)
            want_w = [(P["d3"], "pad", f"/skribl-pad?draft={P['d3']}", f"Slow going {tag}", "Pad · saved just now"),
                      (P["d2"], "flip", f"/flip?draft={P['d2']}", f"The bike {tag}", "Flip · saved just now"),
                      (P["d1"], "pad", f"/skribl-pad?draft={P['d1']}", f"Marlowe {tag}", "Pad · saved just now")]
            got_w = [(t["draft"], t["kind"], t["href"], t["title"], t["line"]) for t in s["works"]]
            check("Also working on: the rest, newest saved first, each to the editor that made it (?draft=<id>), its"
                  " title and \"Pad · saved just now\" (or Flip), its picture whole",
                  got_w == want_w and all(t["img"] and t["img"]["ok"] and t["img"]["fit"] == "contain" for t in s["works"]),
                  json.dumps(s["works"])[:600])
            want_r = [(P["art"][1], f"/p/{P['art'][1]}", f"Biscuit {tag}", "Released just now"),
                      (P["art"][0], f"/p/{P['art'][0]}", f"Memento {tag}", "Released just now")]
            got_r = [(t["post"], t["href"], t["title"], t["line"]) for t in s["released"]]
            check("Released: her art, newest first, each to its post, its title and \"Released just now\"; never her"
                  " post with words, nor anybody else's art",
                  got_r == want_r and P["words"] not in json.dumps(s["released"]) and P["bart"] not in json.dumps(s["released"]),
                  json.dumps(s["released"])[:500])
            check("Start something: Make's own doors, word for word, to the Pad, to Flip and to the Pad's words' side",
                  s["doors"] == [{"href": "/skribl-pad", "words": "Draw It plays back."}, {"href": "/flip", "words": "Flip It moves."},
                                 {"href": "/skribl-pad?side=bloob", "words": "Bloob It writes itself."}],
                  json.dumps(s["doors"]))
            check("a heading only over something, in the mock's order: the easel, Also working on, Released, Start something",
                  s["heads"] == ["Also working on", "Released", "Start something"]
                  and s["order"][:3] == ["page-head", "st-easel", "st-h"], json.dumps([s["heads"], s["order"]]))
            back = s.get("back") or {}
            check("quiet, and part of Blooby: Blooby's bar, painted, so it is never a dead end (the owner's yes, Dec 13);"
                  " no bell nor letters; the arrow at the top's start, painted, \"Back\", to her page;"
                  " the head says \"Studio\" and, once, \"Just you in here. Nothing leaves until you release it.\"",
                  bool(s["nav"]) and s["nav"]["painted"] and s["nav"]["tabs"] >= 5
                  and not s["bell"] and back.get("href") == "/@ana" and back.get("label") == "Back"
                  and back.get("left", 99) <= 24 and back.get("painted") is True and s["title"] == "Studio"
                  and s["sub"] == "Just you in here. Nothing leaves until you release it.",
                  json.dumps({k: s[k] for k in ("nav", "bell", "back", "title", "sub")}))
        except Exception as exc:  # noqa: BLE001
            stopped(3, exc)

    # ------------------------------------------------------------------ 4
    if part(4, "empty, and partly"):
        try:
            P = people(b)
            cy, ben, tag = P["cy"], P["ben"], P["tag"]
            ctx, pg = browser_as(b, cy, "phone", "light")
            studio(pg)
            c = pg.evaluate(READ_STUDIO)
            close_ctx(ctx, pg)
            check("nothing yet: Draw, Flip and a Bloob under the head, then one quiet line, \"Room for a quick doodle, or a piece"
                  " that takes months.\", Blooby looking over his own line on top of it (verify_him 6); no easel, no heading, no wall",
                  not c["easel"] and c["heads"] == [] and not c["works"] and not c["released"]
                  and c["doors"] == [{"href": "/skribl-pad", "words": "Draw It plays back."}, {"href": "/flip", "words": "Flip It moves."},
                                     {"href": "/skribl-pad?side=bloob", "words": "Bloob It writes itself."}]
                  and c["order"] == ["page-head", "make-ways", "st-new"]
                  and c["empty"] == "Room for a quick doodle, or a piece that takes months.", json.dumps(c)[:500])
            ctx, pg = browser_as(b, ben, "phone", "light")
            studio(pg)
            bn = pg.evaluate(READ_STUDIO)
            close_ctx(ctx, pg)
            check("one piece and some art: his piece on the easel, no \"Also working on\" (nothing under it), Released"
                  " and Start something",
                  (bn["easel"] or {}).get("title") == f"Ben's own draft {tag}" and bn["heads"] == ["Released", "Start something"]
                  and [t["title"] for t in bn["released"]] == [f"Ben's art {tag}"], json.dumps(bn["heads"]))
        except Exception as exc:  # noqa: BLE001
            stopped(4, exc)

    # ------------------------------------------------------------------ 5
    if part(5, "the shelf: everything released, its eye, and the search"):
        try:
            P = people(b)
            tag = P["tag"]
            dee = P["dee"]
            # Dee, past twenty-four: her thirteen and twelve more, the newest last.
            more_art = T.get("dee_more") or [post_art(dee, f"Dee {k} {tag}", 30 + k) for k in range(13, 25)]
            T["dee_more"] = more_art
            every = [f"/p/{x}" for x in reversed(P["dart"] + more_art)]
            ctx, pg = browser_as(b, dee, "phone", "light")
            studio(pg)
            d = pg.evaluate(READ_STUDIO)
            first = [t["href"] for t in d["released"]]
            tapped = {}
            try:
                pg.evaluate("() => document.querySelector('.st-more').scrollIntoView({ block: 'center' })")
                pg.wait_for_timeout(200)
                pg.tap(".st-more")
                pg.wait_for_function("() => !document.querySelector('.st-more')", timeout=15000)
                pg.wait_for_timeout(300)
                tapped = pg.evaluate(READ_STUDIO)
            except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                tapped = {"stopped": str(exc).splitlines()[0][:160]}
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, P["ana"], "phone", "light")
            studio(pg)
            a = pg.evaluate(READ_STUDIO)
            close_ctx(ctx, pg)
            check("everything released is in the Studio: past twenty-four, the twenty-four newest and Load more under them,"
                  " a button in the site's own words; at twenty-four or fewer, none; and no See all off to the Gallery tab",
                  first == every[:24] and (d["more"] or {}).get("tag") == "BUTTON" and (d["more"] or {}).get("words") == "Load more"
                  and (d["more"] or {}).get("next") and not (d["more"] or {}).get("href") and a["more"] is None,
                  json.dumps([len(first), d["more"], a["more"]]))
            got = [t["href"] for t in tapped.get("released") or []]
            check("Load more brings the rest after them, each with its eye, nothing twice, and goes",
                  got == every and len(set(got)) == len(got) and all(t.get("eye") for t in tapped.get("released") or [])
                  and tapped.get("more") is None, json.dumps({"n": len(got), "more": tapped.get("more")})[:300])

            # THE EYE: as on her Gallery tab. One tap hides a piece from the Gallery (the site told, the post's own
            # flag), the tile faded and saying Hidden; another brings it back.
            pid = P["dart"][-1]
            ctx, pg = browser_as(b, dee, "phone", "light")
            seen = {}
            try:
                studio(pg)
                sel = f'[data-studio-released] .gal-cell:has(.gal-tile[href="/p/{pid}"]) .gal-eye'
                seen["before"] = pg.evaluate("(s) => { const e = document.querySelector(s); return e ? e.getAttribute('aria-pressed') : null; }", sel)
                pg.evaluate("(s) => document.querySelector(s).scrollIntoView({ block: 'center' })", sel)
                pg.wait_for_timeout(200)
                pg.tap(sel)
                pg.wait_for_timeout(1500)
                seen["hid"] = pg.evaluate("(s) => { const e = document.querySelector(s), c = e.closest('[data-eye-cell]');"
                                          " return { pressed: e.getAttribute('aria-pressed'), faded: c.classList.contains('is-hidden'),"
                                          " word: getComputedStyle(c.querySelector('.gal-eye-word')).opacity }; }", sel)
                seen["db hid"] = db("select gallery_hidden_at is not null from social_posts where public_id = ?", (pid,))
                pg.tap(sel)
                pg.wait_for_timeout(1500)
                seen["back"] = pg.evaluate("(s) => document.querySelector(s).getAttribute('aria-pressed')", sel)
                seen["db back"] = db("select gallery_hidden_at is not null from social_posts where public_id = ?", (pid,))
            except Exception as exc:  # noqa: BLE001
                seen["stopped"] = str(exc).splitlines()[0][:160]
            close_ctx(ctx, pg)
            check("each released piece wears her Gallery tab's eye: in the Gallery, one tap hides it (the site told, the"
                  " tile faded and saying Hidden), and another brings it back",
                  seen.get("before") == "true" and (seen.get("hid") or {}).get("pressed") == "false"
                  and (seen.get("hid") or {}).get("faded") is True and float((seen.get("hid") or {}).get("word") or 0) > 0.9
                  and seen.get("db hid") == [(1,)] and seen.get("back") == "true" and seen.get("db back") == [(0,)],
                  json.dumps(seen)[:400])

            # THE SEARCH: past twelve pieces; by name, in progress and released alike, case aside.
            ctx, pg = browser_as(b, P["ana"], "phone", "light")
            pg.goto(BASE + "/studio?q=BI")
            pg.wait_for_load_state("load")
            pg.wait_for_timeout(600)
            found = pg.evaluate(READ_STUDIO)
            pg.goto(BASE + "/studio?q=zebra")
            pg.wait_for_load_state("load")
            pg.wait_for_timeout(400)
            none = pg.evaluate(READ_STUDIO)
            clear = pg.evaluate("() => { const a = document.querySelector('.st-empty a'); return a ? [a.textContent.trim(), a.getAttribute('href')] : null; }")
            close_ctx(ctx, pg)
            check("the search: past twelve pieces the Gallery's own field under the head, \"Find a piece by its name or words\";"
                  " at twelve or fewer, none",
                  (d.get("find") or {}).get("placeholder") == "Find a piece by its name or words"
                  and (d.get("find") or {}).get("label") == "Find a piece by its name or words" and (d.get("find") or {}).get("painted") is True
                  and a.get("find") is None, json.dumps({"dee": d.get("find"), "ana": a.get("find")}))
            check("it finds by name, case aside, a piece in progress and one released alike, and Start something steps"
                  " aside; nothing found, one quiet line and Show everything",
                  (found.get("easel") or {}).get("title") == f"The bike {tag}" and not found.get("works")
                  and [t["title"] for t in found.get("released") or []] == [f"Biscuit {tag}"]
                  and "Start something" not in found.get("heads", []) and (found.get("find") or {}).get("value") == "BI"
                  and none.get("empty") == "Nothing here says “zebra”.Show everything" and clear == ["Show everything", "/studio"]
                  and not none.get("doors"),
                  json.dumps({"found": {k: found.get(k) for k in ("heads", "works")}, "easel": (found.get("easel") or {}).get("title"),
                              "released": [t["title"] for t in found.get("released") or []], "none": none.get("empty"), "clear": clear})[:500])
        except Exception as exc:  # noqa: BLE001
            stopped(5, exc)

    # ------------------------------------------------------------------ 6
    if part(6, "keep drawing opens it"):
        try:
            P = people(b)
            ana = P["ana"]
            opened = {}
            # A (the owner's "A on th easel", Dec 13): a Flip piece's tile shows it, in the sheet on a phone, and the
            # sheet's Keep drawing opens it in Flip.
            for key, sel, then, did, path, read in (
                    ("easel", "[data-studio-easel] .st-acts a", None, P["d4"], "/skribl-pad", "strokes.length"),
                    ("flip", f'[data-studio-works] .gal-tile[data-draft="{P["d2"]}"]', ".st-view .st-acts [data-work-keep]",
                     P["d2"], "/flip", "serializeFlip({ recipes: true }).frames.length")):
                ctx, pg = browser_as(b, ana, "phone", "light")
                under = None
                try:
                    studio(pg, wait_player=False)
                    # A PERSON SCROLLS A TILE INTO VIEW BEFORE TAPPING IT, clear of Blooby's bar along the bottom (the
                    # Studio wears it since Dec 13); how far below the bar's top it began is kept beside what opened.
                    # WITH THE BAR CAME MAKE'S SHEET, whose script took a draft tile's tap into a new post (compose.js);
                    # the Studio's own tiles are the artist's and open their editor, which this row asks of a Flip's.
                    under = pg.evaluate("""(s) => { const t = document.querySelector(s), n = document.querySelector('nav.nav');
                        if (!t) return null; const r = t.getBoundingClientRect(), top = n ? n.getBoundingClientRect().top : innerHeight;
                        t.scrollIntoView({ block: 'center' }); return Math.round(r.bottom - top); }""", sel)
                    pg.wait_for_timeout(300)
                    pg.tap(sel)
                    if then:
                        pg.wait_for_function("() => { const p = document.querySelector('.st-view-panel'); return p && p.classList.contains('is-landed'); }", timeout=15000)
                        pg.wait_for_timeout(300)
                        pg.tap(then)
                    pg.wait_for_url(lambda u, p_=path: urllib.parse.urlsplit(u).path == p_, timeout=20000)
                    pg.wait_for_function("(id) => !!window.SkriblSavedDrafts && window.SkriblSavedDrafts.current() === id",
                                         arg=did, timeout=20000)
                    opened[key] = pg.evaluate("() => ({ current: SkriblSavedDrafts.current(), at: location.pathname + location.search,"
                                              " drawn: " + read + " })")
                except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                    opened[key] = {"stopped": str(exc).splitlines()[0][:160]}
                opened[key]["under the bar by"] = under
                close_ctx(ctx, pg)
            check("Keep drawing opens the easel's piece in the Pad, open and drawn (?draft= gone once read); a Flip piece's"
                  " tile shows it in the sheet, and its Keep drawing opens it in Flip with its three pages",
                  opened.get("easel", {}).get("current") == P["d4"] and opened["easel"].get("at") == "/skribl-pad"
                  and (opened["easel"].get("drawn") or 0) > 0 and opened.get("flip", {}).get("current") == P["d2"]
                  and opened["flip"].get("at") == "/flip" and opened["flip"].get("drawn") == 3, json.dumps(opened))
        except Exception as exc:  # noqa: BLE001
            stopped(6, exc)

    # ------------------------------------------------------------------ 7
    if part(7, "a desk: the stage beside the shelf, in view while the shelf scrolls"):
        try:
            P = people(b)
            ctx, pg = browser_as(b, P["ana"], "desk", "light")
            studio(pg)
            DESK_READ = """() => { const r = s => { const e = document.querySelector(s); return e ? e.getBoundingClientRect().toJSON() : null; };
              const tops = [...document.querySelectorAll('[data-studio-works] > *')].map(t => Math.round(t.getBoundingClientRect().top));
              return { stage: r('[data-studio-easel]'), board: r('.st-board'), words: r('.st-words'), shelf: r('.st-shelf'), tops: tops }; }"""
            g = pg.evaluate(DESK_READ)
            pg.evaluate("() => window.scrollTo(0, 700)")
            pg.wait_for_timeout(300)
            g2 = pg.evaluate(DESK_READ)
            close_ctx(ctx, pg)
            st_, bd, wd, sh = (g.get(k) or {} for k in ("stage", "board", "words", "shelf"))
            check("a desk: the stage beside the shelf, as the Library's player beside its list: the easel at the left, its"
                  " words under its drawing; the shelf at its right, every piece in progress two across (A: the easel's own"
                  " among them); scrolled, the stage stays in view",
                  bool(st_) and bool(sh) and sh.get("left", 0) >= st_.get("right", 0) + 20 and wd.get("top", 0) >= bd.get("bottom", 1) - 1
                  and len(g["tops"]) == 4 and len(set(g["tops"][:2])) == 1 and len(set(g["tops"][2:])) == 1 and g["tops"][2] > g["tops"][0]
                  and abs((g2.get("stage") or {}).get("top", -99) - 24) <= 1,
                  json.dumps({"tops": g.get("tops"), "stage right": st_.get("right"), "shelf left": sh.get("left"),
                              "board bottom": bd.get("bottom"), "words top": wd.get("top"),
                              "scrolled stage top": (g2.get("stage") or {}).get("top")}))
        except Exception as exc:  # noqa: BLE001
            stopped(7, exc)

    # ------------------------------------------------------------------ 8
    if part(8, "every word 4.5:1 on what is painted behind it, every target 44px"):
        try:
            P = people(b)
            looks = {}
            for who, label in ((P["ana"], "full"), (P["cy"], "empty")):
                for screen in ("phone", "desk"):
                    for scheme in ("light", "dark"):
                        ctx, pg = browser_as(b, who, screen, scheme, reduced=True)
                        studio(pg)
                        for y in (0, 700, 1400, 2100):
                            pg.evaluate(f"() => window.scrollTo(0, {y})")
                            pg.wait_for_timeout(150)
                            looks[(label, screen, scheme, y)] = pg.evaluate(READ, "main, header.top")
                        close_ctx(ctx, pg)
            low = [f"{' '.join(map(str, k))}: {x}" for k, v in looks.items() for x in v["low"]]
            small = sorted({x for v in looks.values() for x in v["small"]})
            reads = sum(v["read"] for v in looks.values())
            check("every word in the Studio reads at 4.5:1 or more on what is painted behind it, and every link and button"
                  " is 44px or more each way: phone and desk, light and dark, full and empty",
                  reads >= 100 and not low and not small, f"{reads} read; under 4.5: {low[:5]}; small: {small[:5]}")
        except Exception as exc:  # noqa: BLE001
            stopped(8, exc)

    # ------------------------------------------------------------------ 10
    if part(10, "release: the Post sheet up on Post as art; posted, the piece moves from Working on to Released"):
        try:
            P = people(b)
            tag = P["tag"]
            fay = member(b, "fay", "Fay Moss")
            f1 = save_draft(fay, "pad", f"First piece {tag}", drawing(seed=50), thumb_of((31, 27, 46)))
            f2 = save_draft(fay, "pad", f"Ready piece {tag}", drawing(seed=51), thumb_of((124, 92, 255)))
            ff = save_draft(fay, "flip", f"A flip to go {tag}", drawing(seed=53, flip=True), thumb_of((255, 111, 145)))
            # NOBODY ELSE'S: Ben's art naming Fay's draft is posted, and her draft stays.
            bc = P["ben"].client()
            bc.get("/")
            ben_st, ben_j = bc.post_json("/posts", {"art": True, "title": f"Not hers {tag}", "payload": drawing(seed=52),
                                                           "draft": f1})
            OPEN = ("(id) => !!window.SkriblSavedDrafts && SkriblSavedDrafts.current() === id"
                    " && !!document.querySelector('.open #postSheet, #postSheet.open')")
            SHEET = ("() => ({ at: location.pathname + location.search, art: SkriblPostSheet.current.art(),"
                     " title: document.getElementById('postTitleInput').value,"
                     " button: document.getElementById('postSubmitLabel').textContent.trim(),"
                     " releasing: SkriblSavedDrafts.releasing() })")
            sheets = {}
            # A FLIP PIECE'S RELEASE: on the easel (saved last), its own Flip with its sheet up; put away, nothing posted.
            ctx, pg = browser_as(b, fay, "phone", "light")
            try:
                studio(pg, wait_player=False)
                pg.tap("[data-studio-release]")
                pg.wait_for_url(lambda u: urllib.parse.urlsplit(u).path == "/flip", timeout=20000)
                pg.wait_for_function(OPEN, arg=ff, timeout=20000)
                sheets["flip"] = pg.evaluate(SHEET)
            except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                sheets["flip"] = {"stopped": str(exc).splitlines()[0][:160]}
            close_ctx(ctx, pg)
            # Its draft let go another way (the flip's row is read, not posted): the Pad's piece on the easel next.
            fay.ctx.request.delete(BASE + f"/api/drafts/{ff}", headers={"X-Skribl-CSRF": next(
                (c["value"] for c in fay.ctx.cookies(BASE) if c["name"] == "skribl_csrf"), "")})
            ctx, pg = browser_as(b, fay, "phone", "light")
            try:
                studio(pg, wait_player=False)
                rel = pg.get_attribute("[data-studio-release]", "href")
                pg.tap("[data-studio-release]")
                pg.wait_for_url(lambda u: urllib.parse.urlsplit(u).path == "/skribl-pad", timeout=20000)
                pg.wait_for_function(OPEN, arg=f2, timeout=20000)
                sheets["pad"] = dict(pg.evaluate(SHEET), href=rel)
                pg.tap("#postSubmitBtn")
                pg.wait_for_url(lambda u: urllib.parse.urlsplit(u).path.startswith("/p/"), timeout=20000)
                sheets["landed"] = urllib.parse.urlsplit(pg.url).path
            except Exception as exc:  # noqa: BLE001
                sheets.setdefault("pad", {"stopped": str(exc).splitlines()[0][:160]})
            close_ctx(ctx, pg)
            left = [d_["id"] for d_ in (fay.ctx.request.get(BASE + "/api/drafts").json() or {}).get("items", [])]
            ctx, pg = browser_as(b, fay, "phone", "light")
            studio(pg)
            after = pg.evaluate(READ_STUDIO)
            close_ctx(ctx, pg)
            pad_ = sheets.get("pad") or {}
            check("Release, beside Keep drawing, opens the piece in the Pad with its Post sheet up: Post as art chosen,"
                  " its title filled in, the address clean (no ?draft=, no &release=); a Flip piece's in Flip the same",
                  pad_.get("href") == f"/skribl-pad?draft={f2}&release=1" and pad_.get("at") == "/skribl-pad"
                  and pad_.get("art") == {"title": f"Ready piece {tag}"} and pad_.get("title") == f"Ready piece {tag}"
                  and pad_.get("button") == "Post as art" and pad_.get("releasing") == f2
                  and (sheets.get("flip") or {}).get("at") == "/flip"
                  and (sheets.get("flip") or {}).get("art") == {"title": f"A flip to go {tag}"}
                  and (sheets.get("flip") or {}).get("releasing") == ff, json.dumps(sheets)[:700])
            new_post = (sheets.get("landed") or "").rsplit("/", 1)[-1]
            check("posted as art, it opens its post, and the piece has moved: gone from her drafts, the one before it on"
                  " the easel, and it first under Released, \"Released just now\"",
                  bool(new_post) and f2 not in left and f1 in left
                  and (after.get("easel") or {}).get("title") == f"First piece {tag}"
                  and [(t["post"], t["title"], t["line"]) for t in after["released"]][:1]
                  == [(new_post, f"Ready piece {tag}", "Released just now")],
                  json.dumps({"landed": sheets.get("landed"), "left": left, "easel": (after.get("easel") or {}).get("title"),
                              "released": after.get("released")})[:600])
            check("nobody lets go of anybody else's draft: Ben's art naming Fay's draft is posted, and her draft stays",
                  ben_st == 200 and isinstance(ben_j, dict) and ben_j.get("ok") and f1 in left,
                  json.dumps([ben_st, ben_j, f1 in left])[:300])
        except Exception as exc:  # noqa: BLE001
            stopped(10, exc)

    # ------------------------------------------------------------------ 11
    if part(11, "the sittings: kept by the Pad, said in the Studio and on the pill, never posted"):
        try:
            P = people(b)
            tag = P["tag"]
            DAY = 86400000
            T0 = int(time.time() * 1000) - 30 * DAY

            def weeks(seed):
                """Three takes of ten points each, three weeks apart: each take's points count from its start."""
                pts = []
                for k in range(3):
                    pts += [{"x": round(300 + i * 9 + k * 30, 1), "y": round(200 + math.sin((i + seed) / 3) * 40, 1),
                             "color": "#7c5cff", "size": 6, "t": i * 1000, "start": i == 0} for i in range(10)]
                body = drawing(seed=seed)
                body["frames"][0]["strokes"], body["frames"][0]["strokeGroups"] = pts, [10, 10, 10]
                body["takes"] = [{"at": T0, "from": 0}, {"at": T0 + 10 * DAY, "from": 10}, {"at": T0 + 21 * DAY, "from": 20}]
                return body

            gus = member(b, "gus", "Gus Hale")
            one = drawing(seed=60, n=10, step=1000)
            one["takes"] = [{"at": T0 + 25 * DAY, "from": 0}]
            q = save_draft(gus, "pad", f"Quick one {tag}", one, thumb_of((31, 27, 46)))
            w = save_draft(gus, "pad", f"Three weeks {tag}", weeks(61), thumb_of((124, 92, 255)))
            ctx, pg = browser_as(b, gus, "phone", "light")
            studio(pg)
            g = pg.evaluate(READ_STUDIO)
            close_ctx(ctx, pg)
            e_ = g.get("easel") or {}
            check("a draft made over three weeks says so: the easel \"Started just now · 3 sittings\" and its pill \"drawn"
                  " in 27 sec, over 3 weeks\"; another, one sitting, \"1 sitting · 9 sec\" on its tile",
                  e_.get("title") == f"Three weeks {tag}" and e_.get("line") == "Started just now · 3 sittings"
                  and e_.get("pill") == "drawn in 27 sec, over 3 weeks"
                  and [(t["title"], t["line"]) for t in g["works"]] == [(f"Quick one {tag}", "1 sitting · 9 sec")],
                  json.dumps({"easel": {k: e_.get(k) for k in ("title", "line", "pill")}, "works": g["works"]})[:500])
            # POSTED, as Release sends it: the line keeps the count and the span; the drawing holds no times.
            gc = gus.client()
            gc.get("/")
            st_, j = gc.post_json("/posts", {"art": True, "title": f"Three weeks {tag}", "payload": weeks(61), "draft": w})
            post = (j or {}).get("post") if isinstance(j, dict) else None
            sk = db("select skribl_id from social_posts where public_id = ?", (post or "",))
            sk = sk[0][0] if sk else None
            stored = db("select payload_json, line_json from skribl_posts where public_id = ?", (sk or "",))
            payload_s, line_s = (stored[0] if stored else ("", ""))
            fetched = (gus.ctx.request.get(BASE + f"/api/skribls/{sk}").json() or {}) if sk else {}
            # ON A CARD (his page's Posts, as the mock had it): the pill. ON ITS OWN PAGE: the line under the drawing.
            ctx, pg = browser_as(b, gus, "phone", "light")
            pg.goto(BASE + "/@gus")
            pg.wait_for_load_state("load")
            pg.wait_for_timeout(800)
            pill = pg.evaluate("(id) => { const e = document.querySelector('.post-card[data-post=\"' + id + '\"] .skribl-inline-play span');"
                               " return e ? e.textContent.trim() : null; }", post)
            pg.goto(BASE + f"/p/{post}")
            pg.wait_for_load_state("load")
            pg.wait_for_timeout(1200)
            said = pg.evaluate("() => { const e = document.querySelector('.post-art .rl-drawn'); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; }")
            close_ctx(ctx, pg)
            line = json.loads(line_s) if line_s else {}
            check("posted, it keeps how many sittings and over how long, and never when: its line has sittings 3 and"
                  " three weeks; the drawing stored and the drawing anybody can fetch hold no takes; on a card its pill"
                  " says \"drawn in 27 sec, over 3 weeks\", and on its own page the line under it \"Drawn in 27 sec over"
                  " 3 weeks · watching at …\"",
                  st_ == 200 and line.get("sittings") == 3 and 21 * DAY <= line.get("over", 0) < 22 * DAY
                  and "takes" not in json.loads(payload_s or "{}") and '"takes"' not in json.dumps(fetched)
                  and pill == "drawn in 27 sec, over 3 weeks" and said == "Drawn in 27 sec over 3 weeks ·",
                  json.dumps({"status": st_, "line": line, "stored has takes": '"takes"' in (payload_s or ""),
                              "fetched has takes": '"takes"' in json.dumps(fetched), "pill": pill, "line words": said})[:600])
            # THE PAD KEEPS THEM: a take, finished; Keep drawing; another.
            ctx, pg = browser_as(b, None, "desk", "light")
            pg.goto(BASE + "/skribl-pad")
            pg.wait_for_function("() => typeof serializeSkribl === 'function' && !!document.getElementById('canvas')", timeout=20000)
            pg.wait_for_timeout(600)
            box = pg.eval_on_selector("#canvas", "c => { const r = c.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; }")

            def stroke(dy):
                pg.mouse.move(box["x"] + box["w"] * 0.3, box["y"] + box["h"] * 0.4 + dy)
                pg.mouse.down()
                for i in range(12):
                    pg.mouse.move(box["x"] + box["w"] * (0.3 + i * 0.03), box["y"] + box["h"] * 0.4 + dy + (i % 3) * 4)
                    pg.wait_for_timeout(16)
                pg.mouse.up()
                pg.wait_for_timeout(200)
            kept = {}
            try:
                stroke(0)
                first = pg.evaluate("() => strokes.length")
                pg.click("#recordBtn")
                pg.wait_for_selector("#addTakePill:not([hidden])", timeout=10000)
                pg.wait_for_timeout(1100)
                pg.click("#addTakePill")
                pg.wait_for_timeout(300)
                stroke(60)
                kept = pg.evaluate("() => ({ now: Date.now(), takes: serializeSkribl().takes, auto: serializeAutosave().takes, n: strokes.length })")
                kept["first"] = first
            except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                kept = {"stopped": str(exc).splitlines()[0][:160]}
            close_ctx(ctx, pg)
            tk = kept.get("takes") or []
            check("the Pad keeps when each take began: a take finished, then Keep drawing, two takes, the first from its"
                  " first point and the second from where the first one's lines end, a second or more apart, both now;"
                  " in the drawing and in its autosave",
                  len(tk) == 2 and tk[0]["from"] == 0 and tk[1]["from"] == kept.get("first") and 0 < kept["first"] < kept["n"]
                  and tk[1]["at"] - tk[0]["at"] >= 1000 and all(abs(kept["now"] - k["at"]) < 120000 for k in tk)
                  and kept.get("auto") == tk, json.dumps(kept)[:400])
        except Exception as exc:  # noqa: BLE001
            stopped(11, exc)

    # ------------------------------------------------------------------ 12
    if part(12, "the Pad's way in: the menu's Library tile is the Studio, signed in at the site's address"):
        try:
            P = people(b)
            ana = P["ana"]
            TILE = """(id) => { const a = document.getElementById(id); if (!a) return null;
              return { href: a.getAttribute('href'), words: a.textContent.trim(), label: a.getAttribute('aria-label'),
                       nib: !!a.querySelector('svg.nib-ic'), studio: a.hasAttribute('data-studio-tile') }; }"""
            tiles = {}
            for who, path, tid, label in ((ana, "/skribl-pad?app=1", "postedItem", "app"), (ana, "/skribl-pad", "postedItem", "browser"),
                                          (ana, "/flip", "miPosted", "flip"), (None, "/skribl-pad?app=1", "postedItem", "app, signed out"),
                                          (None, "/skribl-pad", "postedItem", "browser, signed out")):
                ctx, pg = browser_as(b, who, "phone", "light")
                pg.goto(BASE + path)
                pg.wait_for_load_state("load")
                pg.wait_for_timeout(600)
                tiles[label] = pg.evaluate(TILE, tid)
                close_ctx(ctx, pg)
            want = {"href": "/studio", "words": "Studio", "label": "Your Studio", "nib": True, "studio": True}
            check("signed in at the site's address, the Pad's and Flip's menu has Studio where the Library was: to the"
                  " Studio, the Pad's nib, \"Your Studio\" aloud; in Skribl's own app and in a browser",
                  all(tiles.get(k) == want for k in ("app", "browser", "flip")), json.dumps(tiles)[:600])
            # ONE STUDIO, SIGNED OUT TOO (the owner's "Yes", Dec 13): the tile is the Studio there as well, and the
            # Studio asks them to sign in, then comes back.
            check("signed out, the tile is the Studio too, to the Studio (which asks them to sign in and comes back): in"
                  " Skribl's own app and in a browser",
                  all(tiles.get(k) == want for k in ("app, signed out", "browser, signed out")), json.dumps(tiles)[-400:])
            ctx, pg = browser_as(b, ana, "phone", "light")
            walk = {}
            try:
                pg.goto(BASE + "/skribl-pad")
                pg.wait_for_load_state("load")
                pg.wait_for_timeout(600)
                pg.tap("#menuBtn")
                pg.wait_for_timeout(500)
                pg.tap("#postedItem")
                pg.wait_for_url(lambda u: urllib.parse.urlsplit(u).path == "/studio", timeout=15000)
                walk["studio"] = True
                pg.wait_for_timeout(500)
                pg.tap("header.top a.top-back")
                pg.wait_for_url(lambda u: urllib.parse.urlsplit(u).path == "/skribl-pad", timeout=15000)
                walk["back"] = urllib.parse.urlsplit(pg.url).path
            except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                walk["stopped"] = str(exc).splitlines()[0][:160]
            close_ctx(ctx, pg)
            check("a tap on it opens the Studio, and the Studio's arrow goes back to the Pad",
                  walk.get("studio") and walk.get("back") == "/skribl-pad", json.dumps(walk))
        except Exception as exc:  # noqa: BLE001
            stopped(12, exc)

    # ------------------------------------------------------------------ 13
    if part(13, "watching the sittings: each one a chapter of the strip, and which one you are watching"):
        try:
            P = people(b)
            tag = P["tag"]
            DAY = 86400000
            T0 = int(time.time() * 1000) - 30 * DAY

            def three(seed):
                """Three takes of ten points, three weeks apart (each take's points count from its own start)."""
                pts = []
                for k in range(3):
                    pts += [{"x": round(250 + i * 12 + k * 40, 1), "y": round(220 + math.sin((i + seed) / 3) * 50, 1),
                             "color": "#7c5cff", "size": 7, "t": i * 1000, "start": i == 0} for i in range(10)]
                body = drawing(seed=seed)
                body["frames"][0]["strokes"], body["frames"][0]["strokeGroups"] = pts, [10, 10, 10]
                body["takes"] = [{"at": T0, "from": 0}, {"at": T0 + 10 * DAY, "from": 10}, {"at": T0 + 21 * DAY, "from": 20}]
                return body

            hal = member(b, "hal", "Hal Moss")
            hc = hal.client()
            hc.get("/")
            st3, j3 = hc.post_json("/posts", {"art": True, "title": f"Three sittings {tag}", "payload": three(71)})
            one = drawing(seed=72, n=20, step=400)
            one["takes"] = [{"at": T0 + 25 * DAY, "from": 0}]
            st1, j1 = hc.post_json("/posts", {"art": True, "title": f"One sitting {tag}", "payload": one})
            p3 = (j3 or {}).get("post") if isinstance(j3, dict) else None
            p1 = (j1 or {}).get("post") if isinstance(j1, dict) else None
            sk3 = (db("select skribl_id from social_posts where public_id = ?", (p3 or "",)) or [[None]])[0][0]
            sk1 = (db("select skribl_id from social_posts where public_id = ?", (p1 or "",)) or [[None]])[0][0]
            stored = db("select payload_json, line_json from skribl_posts where public_id = ?", (sk3 or "",))
            payload_s, line_s = (stored[0] if stored else ("", ""))
            line = json.loads(line_s) if line_s else {}
            begins, play = line.get("begins") or [], line.get("play") or 0
            fetched = (hal.ctx.request.get(BASE + f"/api/skribls/{sk3}").json() or {}) if sk3 else {}
            check("posted, its line keeps where each sitting after the first began, as places in the replay at 1x: two,"
                  " whole numbers, in order, inside its length; and still nothing of when: no takes stored or fetched",
                  st3 == 200 and line.get("sittings") == 3 and len(begins) == 2
                  and all(isinstance(v, int) for v in begins) and 0 < begins[0] < begins[1] < play
                  and "takes" not in json.loads(payload_s or "{}") and '"takes"' not in json.dumps(fetched),
                  json.dumps({"status": st3, "line": {k: line.get(k) for k in ("sittings", "begins", "play")},
                              "stored has takes": '"takes"' in (payload_s or "")})[:400])
            fr = [v / play for v in begins] if play else []

            # THE STRIP (the link page's and the Pad's), READ OFF ITS CANVAS: at each break a column open top to bottom, the page through it; inside
            # each sitting the bar's own colour painted; and whether the bar's own ground stepped aside.
            STRIP = """([sel, fr]) => { const bar = document.querySelector(sel); if (!bar) return null;
              const cv = bar.querySelector('canvas.rl-strip'); if (!cv || !cv.width) return { bar: true };
              const x = cv.getContext('2d'), W = cv.width, H = cv.height;
              const col = (px) => { const d = x.getImageData(Math.max(0, Math.min(W - 1, Math.round(px))), 0, 1, H).data;
                let a = 0; for (let k = 3; k < d.length; k += 4) a = Math.max(a, d[k]); return a; };
              const cuts = [0].concat(fr, [1]);
              return { open: fr.map(f => col(f * W)), inside: cuts.slice(1).map((f, k) => col((cuts[k] + f) / 2 * W)),
                       ground: bar.style.background }; }"""
            # THE LINE, READ OFF ITS CANVAS (the quiet one: lib/quietline.js): at each break a column open top to bottom,
            # the page through it; inside each sitting the line painted. Held a little way in, clear of both.
            LINE_ = """async ([sel, fr]) => { const box = document.querySelector(sel + ' [data-skribl-inline]'), P = box && box._skriblInline, bar = document.querySelector(sel + ' .own-line'); if (!bar) return null;
              P.pause(); P.seek(P.state().totalMs * .04); await new Promise((k) => setTimeout(k, 250));
              const cv = bar.querySelector('.own-hand'); if (!cv || !cv.width) return { bar: true };
              const x = cv.getContext('2d'), k = cv.width / cv.getBoundingClientRect().width, W = cv.width / k - 32, H = cv.height;      // (16px wider than the line at each end)
              const col = (f) => { const d = x.getImageData(Math.round((16 + f * W) * k), 0, 1, H).data;
                let a = 0; for (let i = 3; i < d.length; i += 4) a = Math.max(a, d[i]); return a; };
              const cuts = [0].concat(fr, [1]);
              return { open: fr.map(col), inside: cuts.slice(1).map((f, i) => col((cuts[i] + f) / 2)) }; }"""
            ctx, pg = browser_as(b, hal, "phone", "light")
            pg.goto(BASE + f"/p/{p3}")
            pg.wait_for_load_state("load")
            pg.wait_for_timeout(1200)
            on_post = pg.evaluate(LINE_, [".post-art", fr])
            pg.goto(BASE + f"/p/{p1}")
            pg.wait_for_load_state("load")
            pg.wait_for_timeout(1200)
            on_one = pg.evaluate(LINE_, [".post-art", [0.5]])
            close_ctx(ctx, pg)
            check("on its own page the line under it breaks where each sitting began, open through to the page, each"
                  " sitting a piece of its own",
                  bool(on_post) and len(on_post.get("open") or []) == 2 and all(a == 0 for a in on_post["open"])
                  and len(on_post.get("inside") or []) == 3 and all(a > 0 for a in on_post["inside"]), json.dumps(on_post))

            # THE LINK PAGE: the words between its two clocks, at the start, partway into the second sitting, and
            # in the bubble while the strip is dragged there.
            ctx, pg = browser_as(b, hal, "phone", "light")
            seen = {}
            try:
                pg.goto(BASE + f"/s/{sk3}")
                pg.wait_for_function("() => !document.body.classList.contains('player-pending')", timeout=20000)
                pg.wait_for_timeout(600)
                CLOCKS = "() => Array.from(document.querySelectorAll('.player-time > span')).map(e => e.textContent.trim())"
                seen["start"] = pg.evaluate(CLOCKS)
                r = pg.eval_on_selector("#playerProgress", "e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
                mid = (fr[0] + fr[1]) / 2 if len(fr) == 2 else 0.5
                pg.mouse.move(r[0] + r[2] * mid, r[1] + r[3] / 2)
                pg.mouse.down()
                pg.mouse.move(r[0] + r[2] * mid + 2, r[1] + r[3] / 2)
                pg.wait_for_timeout(200)
                seen["bubble"] = pg.evaluate("() => (document.querySelector('#playerProgress .rl-bubble') || {}).textContent || null")
                pg.mouse.up()
                pg.wait_for_timeout(400)
                seen["second"] = pg.evaluate(CLOCKS)
                pg.goto(BASE + f"/s/{sk1}")
                pg.wait_for_function("() => !document.body.classList.contains('player-pending')", timeout=20000)
                pg.wait_for_timeout(600)
                seen["one"] = pg.evaluate(CLOCKS)
                seen["one strip"] = pg.evaluate(STRIP, ["#playerProgress", [0.5]])
            except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                seen["stopped"] = str(exc).splitlines()[0][:160]
            close_ctx(ctx, pg)
            clk = re.compile(r"^\d+:\d\d$")
            st_, nd = seen.get("start") or [], seen.get("second") or []
            check("on the drawing's link page \"sitting 1 of 3\" between its two clocks at the start, \"sitting 2 of 3\""
                  " partway into the second sitting, and the bubble says it while the strip is dragged there",
                  len(st_) == 3 and bool(clk.match(st_[0])) and st_[1] == "sitting 1 of 3" and bool(clk.match(st_[2]))
                  and len(nd) == 3 and nd[1] == "sitting 2 of 3" and "· sitting 2 of 3" in (seen.get("bubble") or ""),
                  json.dumps(seen)[:500])
            one_strip = seen.get("one strip") or {}
            # (Its track is the bar's own ground, never paint on the canvas: kept is whole.)
            check("a drawing made in one sitting is as it was: no words between its clocks, its strip whole, the bar's"
                  " own ground kept, on its link page; and its line whole on its own",
                  len(seen.get("one") or []) == 2 and one_strip.get("ground") == "" and all((on_one or {}).get("open") or [0]),
                  json.dumps({"one": seen.get("one"), "link strip": one_strip, "post strip": on_one})[:500])

            # THE PAD'S OWN REPLAY: the same drawing as a draft, opened in the Pad and replayed. It works its
            # sittings out from its takes (editor_draft.js), the post's line from the server: they must agree.
            d3 = save_draft(hal, "pad", f"Three sittings draft {tag}", three(71), thumb_of((124, 92, 255)))
            ctx, pg = browser_as(b, hal, "phone", "light")
            pad = {}
            try:
                pg.goto(BASE + f"/skribl-pad?draft={d3}")
                pg.wait_for_function("() => typeof strokes !== 'undefined' && strokes.length >= 30", timeout=20000)
                pg.wait_for_timeout(800)
                pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
                pg.click("#playBtn")
                pg.wait_for_function("() => { const s = document.getElementById('playScrub'); return s && !s.hidden; }", timeout=10000)
                pg.wait_for_timeout(500)
                pad["fracs"] = pg.evaluate("() => typeof padSit === 'undefined' || !padSit ? null : padSit")
                pad["strip"] = pg.evaluate(STRIP, ["#playScrub", pad["fracs"] or []])
            except Exception as exc:  # noqa: BLE001
                pad["stopped"] = str(exc).splitlines()[0][:160]
            close_ctx(ctx, pg)
            pf = pad.get("fracs") or []
            check("the Pad's own replay breaks where its sittings began, at the places the post's line keeps (to a"
                  " thousandth of the replay), open through to the page",
                  len(pf) == 2 and len(fr) == 2 and all(abs(a - c) < 0.001 for a, c in zip(pf, fr))
                  and all(a == 0 for a in ((pad.get("strip") or {}).get("open") or [1])),
                  json.dumps({"pad": pad, "post": fr})[:500])
        except Exception as exc:  # noqa: BLE001
            stopped(13, exc)

    # ------------------------------------------------------------------ 14
    if part(14, "the player: it comes to you on a phone, and beside the shelf on a desk"):
        try:
            P = people(b)
            dee = P["dee"]
            # THE PICTURE ON ITS WAY, read on every animation frame from the first paint: the flying drawing's box.
            FLY = """window.__fly = []; (function tick() { const f = document.querySelector('.st-fly');
              if (f) { const r = f.getBoundingClientRect(); window.__fly.push([r.left, r.top, r.width, r.height]); }
              requestAnimationFrame(tick); })();"""
            VIEW = """() => { const v = document.querySelector('.st-view'); if (!v) return null;
              const box = v.querySelector('.st-view-panel .skribl-inline'), id = box && box.getAttribute('data-skribl-id');
              const p = id && SkriblInline.find(id), sheet = v.querySelector('.st-view-sheet'), open = v.querySelector('.st-acts a');
              // PLAYED, not "still playing": a short drawing has finished by the time it is read.
              return { role: sheet.getAttribute('role'), label: sheet.getAttribute('aria-label'), id: id, state: p ? p.state().state : null,
                       played: !!p && p.state().loaded && (p.state().state === 'playing' || p.state().elapsedMs > 0),
                       line: !!v.querySelector('.skribl-inline-line .skribl-inline-scrub'), words: (v.querySelector('.st-line') || {}).textContent,
                       open: open && open.getAttribute('href'), lifted: document.querySelectorAll('.gal-tile.is-lifted').length }; }"""
            near = lambda a, b_, px=3: bool(a) and bool(b_) and all(abs(x - y) <= px for x, y in zip(a, b_))

            def glide(samples, start, end):
                """Each frame no further from where it is going than the one before, from the start to the end."""
                if not samples or not start or not end:
                    return False
                dist = [sum(abs(x - y) for x, y in zip(s_, end)) for s_ in samples]
                return near(samples[0], start, 4) and near(samples[-1], end, 3) and all(b_ <= a + 1 for a, b_ in zip(dist, dist[1:]))

            ctx, pg = browser_as(b, dee, "phone", "light", init=FLY)
            ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=BASE)
            seen = {}
            try:
                studio(pg)
                pg.evaluate("() => { const h = [...document.querySelectorAll('.st-h')].find(e => e.textContent === 'Released');"
                            " window.scrollTo(0, h.getBoundingClientRect().top + scrollY - 70); }")
                pg.wait_for_timeout(500)
                tl = pg.evaluate("() => [...document.querySelectorAll('[data-studio-released] a.st-out')].slice(0, 3).map(a => [a.getAttribute('data-piece'), a.getAttribute('href')])")
                first = f'[data-studio-released] a.st-out[data-piece="{tl[1][0]}"]'
                seen["from"] = pg.evaluate(RECT, first + " .gal-plate")
                pg.evaluate("() => { window.__fly = []; }")
                pg.tap(first)
                pg.wait_for_function("() => { const p = document.querySelector('.st-view-panel'); return p && p.classList.contains('is-landed'); }", timeout=15000)
                pg.wait_for_timeout(1500)
                seen["grow"] = pg.evaluate("() => window.__fly")
                seen["to"] = pg.evaluate(RECT, ".st-view-panel .skribl-inline")
                seen["view"] = pg.evaluate(VIEW)
                pg.click(".st-view .st-acts [data-studio-copy]")
                pg.wait_for_timeout(500)
                seen["copied"] = pg.evaluate("() => navigator.clipboard.readText()")
                # SIDEWAYS, ON THE DRAWING, as a finger does: the next on the shelf. (The line under it is the
                # scrubber's, and a drag there scrubs.)
                bx = seen["to"] or [16, 69, 370, 277]
                cx, cy = bx[0] + bx[2] * 0.8, bx[1] + bx[3] / 2
                pg.mouse.move(cx, cy)
                pg.mouse.down()
                for k in range(1, 15):
                    pg.mouse.move(cx - 20 * k, cy + 2)
                    pg.wait_for_timeout(16)
                pg.mouse.up()
                pg.wait_for_timeout(2400)
                seen["next"] = pg.evaluate(VIEW)
                seen["was"] = pg.evaluate("(id) => { const p = SkriblInline.find(id); return p ? p.state().state : 'gone'; }", (seen["view"] or {}).get("id"))
                # DOWN: back into its own tile.
                pg.evaluate("() => { window.__fly = []; }")
                pg.mouse.move(bx[0] + bx[2] / 2, bx[1] + bx[3] * 0.3)
                pg.mouse.down()
                for k in range(1, 19):
                    pg.mouse.move(bx[0] + bx[2] / 2 + 2, bx[1] + bx[3] * 0.3 + 20 * k)
                    pg.wait_for_timeout(16)
                pg.mouse.up()
                pg.wait_for_function("() => !document.querySelector('.st-view')", timeout=10000)
                pg.wait_for_timeout(300)
                second = f'[data-studio-released] a.st-out[data-piece="{tl[2][0]}"]'
                seen["shrink"] = pg.evaluate("() => window.__fly")
                seen["home"] = pg.evaluate(RECT, second + " .gal-plate")
                seen["after"] = pg.evaluate("() => ({ focus: document.activeElement && document.activeElement.getAttribute('data-piece'),"
                                            " overflow: document.documentElement.style.overflow, lifted: document.querySelectorAll('.is-lifted').length })")
            except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                seen["stopped"] = str(exc).splitlines()[0][:160]
            close_ctx(ctx, pg)
            v = seen.get("view") or {}
            check("on a phone a released piece plays over the shelf when tapped: a dialog named for it, its own player and"
                  " line (the post's own) having played it, \"Released … · in your Gallery\", Open its page to its post, and Copy"
                  " link copying its address",
                  v.get("role") == "dialog" and bool(v.get("label")) and v.get("played") is True and v.get("line") is True
                  and (v.get("words") or "").startswith("Released") and (v.get("words") or "").endswith("· in your Gallery")
                  and v.get("open") == tl[1][1] and (seen.get("copied") or "").endswith(tl[1][1]),
                  json.dumps({"view": v, "copied": seen.get("copied"), "stopped": seen.get("stopped")})[:500])
            check("it grows out of the tile it was tapped on, read on every frame: from the tile's own picture to the"
                  " player's box, each frame nearer, never a jump back; its tile's picture lifted while it is up",
                  glide(seen.get("grow"), seen.get("from"), seen.get("to")) and len(seen.get("grow") or []) >= 8 and v.get("lifted") == 1,
                  json.dumps({"frames": len(seen.get("grow") or []), "first": (seen.get("grow") or [None])[0],
                              "last": (seen.get("grow") or [None])[-1], "from": seen.get("from"), "to": seen.get("to")}))
            nx = seen.get("next") or {}
            check("swiped sideways on the drawing, the next on the shelf slides in and plays, and the one before stops",
                  nx.get("open") == tl[2][1] and nx.get("played") is True and seen.get("was") not in ("playing", None),
                  json.dumps({"next": nx, "was": seen.get("was")})[:400])
            af = seen.get("after") or {}
            sk, hm_ = seen.get("shrink") or [], seen.get("home")
            # FROM WHERE IT WAS: its first frame at the sheet's size, not already home (a picture that lands in one
            # frame reads as home on every frame, each "no further" than the last).
            big = bool(sk) and bool(hm_) and sk[0][2] >= 1.5 * hm_[2]
            check("swiped down, it shrinks back into its own tile, read on every frame from the sheet's size to the tile's,"
                  " the sheet gone; the tile has the focus and the page scrolls again",
                  glide(sk, (sk or [None])[0], hm_) and big and len(sk) >= 8
                  and af.get("focus") == tl[2][0] and af.get("overflow") == "" and af.get("lifted") == 0,
                  json.dumps({"frames": len(sk), "first": (sk or [None])[0], "last": (sk or [None])[-1],
                              "home": hm_, "after": af}))

            # THE SAME TWO MOVES, ASKED WITHOUT HELPING THEM (PROBE; no FLY in this page).
            ctx, pg = browser_as(b, dee, "phone", "light", init=PROBE)
            moved = []
            try:
                studio(pg)
                pg.evaluate("() => { const h = [...document.querySelectorAll('.st-h')].find(e => e.textContent === 'Released');"
                            " window.scrollTo(0, h.getBoundingClientRect().top + scrollY - 70); }")
                pg.wait_for_timeout(500)
                pg.tap("[data-studio-released] a.st-out >> nth=1")
                pg.wait_for_function("() => { const p = document.querySelector('.st-view-panel'); return p && p.classList.contains('is-landed'); }", timeout=15000)
                pg.wait_for_timeout(1200)
                bx = pg.evaluate(RECT, ".st-view-panel .skribl-inline") or [16, 69, 370, 277]
                pg.mouse.move(bx[0] + bx[2] / 2, bx[1] + bx[3] * 0.3)
                pg.mouse.down()
                for k in range(1, 19):
                    pg.mouse.move(bx[0] + bx[2] / 2 + 2, bx[1] + bx[3] * 0.3 + 20 * k)
                    pg.wait_for_timeout(16)
                pg.mouse.up()
                pg.wait_for_function("() => !document.querySelector('.st-view')", timeout=10000)
                pg.wait_for_timeout(300)
                moved = pg.evaluate("() => window.__probe.filter(p => p.kind === 'fly')")
            except Exception as exc:  # noqa: BLE001
                moved = [{"stopped": str(exc).splitlines()[0][:160]}]
            close_ctx(ctx, pg)
            check("asked without helping them, the grow and the shrink each have their move under way two frames after the"
                  " flying picture is put on the page (a transition of its transform), so neither lands in one frame",
                  len(moved) == 2 and all("transform" in (m.get("running") or []) for m in moved), json.dumps(moved)[:300])

            # REDUCE MOTION: nothing grows, slides or shrinks; it fades in where it lands.
            ctx, pg = browser_as(b, dee, "phone", "light", reduced=True, init=FLY)
            calm = {}
            try:
                studio(pg)
                pg.evaluate("() => { window.__fly = []; document.querySelector('[data-studio-released] a.st-out').scrollIntoView({ block: 'center' }); }")
                pg.wait_for_timeout(300)
                pg.tap("[data-studio-released] a.st-out")
                pg.wait_for_function("() => { const p = document.querySelector('.st-view-panel'); return p && p.classList.contains('is-landed'); }", timeout=15000)
                pg.wait_for_timeout(800)
                calm = {"frames": len(pg.evaluate("() => window.__fly")), "view": pg.evaluate(VIEW)}
            except Exception as exc:  # noqa: BLE001
                calm["stopped"] = str(exc).splitlines()[0][:160]
            close_ctx(ctx, pg)
            check("with Reduce Motion nothing flies: the piece is simply there in its sheet, playing, its tile left in place",
                  calm.get("frames") == 0 and (calm.get("view") or {}).get("played") is True and (calm.get("view") or {}).get("lifted") == 0,
                  json.dumps(calm)[:300])

            # ON A DESK: the stage beside the shelf.
            ana = P["ana"]
            ctx, pg = browser_as(b, ana, "desk", "light", init=PROBE)
            dk = {}
            STAGE = """() => { const e = document.querySelector('[data-studio-easel]'), box = e.querySelector('.skribl-inline[data-skribl-id]');
              const p = box && SkriblInline.find(box.getAttribute('data-skribl-id'));
              return { title: (e.querySelector('.st-ttl') || {}).textContent, state: p ? p.state().state : null, back: !!e.querySelector('.st-back'),
                       played: !!p && p.state().loaded && (p.state().state === 'playing' || p.state().elapsedMs > 0),
                       playing: [...document.querySelectorAll('.gal-tile.is-playing')].map(a => [a.getAttribute('href'), (a.querySelector('.ga-who') || {}).textContent]),
                       sheet: !!document.querySelector('.st-view') }; }"""
            try:
                studio(pg)
                hrefs = pg.evaluate("() => [...document.querySelectorAll('[data-studio-released] a.st-out')].map(a => a.getAttribute('href'))")
                easel0 = pg.evaluate("() => document.querySelector('[data-studio-easel] .st-ttl').textContent")
                pg.evaluate("() => { window.__probe.length = 0; window.__stills.length = 0; }")
                pg.click("[data-studio-released] a.st-out")
                pg.wait_for_timeout(1800)
                dk["picked"] = pg.evaluate(STAGE)
                dk["moves"] = pg.evaluate("() => ({ stage: window.__probe.filter(p => p.kind === 'stage'), stills: window.__stills.slice() })")
                pg.keyboard.press("ArrowRight")
                pg.wait_for_timeout(1500)
                dk["stepped"] = pg.evaluate(STAGE)
                pg.evaluate("() => { window.__probe.length = 0; }")
                pg.click(".st-back")
                pg.wait_for_timeout(700)
                dk["home"] = pg.evaluate(STAGE)
                dk["back moves"] = pg.evaluate("() => window.__probe.filter(p => p.kind === 'easel')")
                dk["hrefs"], dk["easel"] = hrefs, easel0
            except Exception as exc:  # noqa: BLE001
                dk["stopped"] = str(exc).splitlines()[0][:160]
            close_ctx(ctx, pg)
            pk, sp, hm = (dk.get(k) or {} for k in ("picked", "stepped", "home"))
            hr = dk.get("hrefs") or ["", ""]
            check("on a desk a released piece plays on the stage beside the shelf, never a sheet: its title there, playing,"
                  " its tile \"Playing now\"; the arrow key steps to the next; Back to your work in progress brings the"
                  " easel back, its own tile \"On the easel\" (A) and nothing Playing now",
                  pk.get("title") == f"Biscuit {P['tag']}" and pk.get("played") is True and pk.get("back") is True and not pk.get("sheet")
                  and pk.get("playing") == [[hr[0], "Playing now"]] and sp.get("playing") == [[hr[1], "Playing now"]]
                  and hm.get("title") == dk.get("easel") and hm.get("playing") == [[f"/skribl-pad?draft={P['d4']}", "On the easel"]]
                  and not hm.get("back"),
                  json.dumps(dk)[:600])
            mv = dk.get("moves") or {}
            check("asked without helping it, the piece fades onto the stage (two frames after it is put there, its opacity"
                  " is on its way), and its finished picture is held in its box until it has begun to draw itself, then let"
                  " go: never a pop, never a blink to blank paper",
                  len(mv.get("stage") or []) == 1 and "opacity" in ((mv.get("stage") or [{}])[0].get("running") or [])
                  and (mv.get("stills") or [])[:2] == [["in", True], ["out", None]],
                  json.dumps(mv)[:300])
            bm = dk.get("back moves") or []
            # What is put back and shown: its board (the drawing) and its words, and the line under the board where
            # it has been opened (a line still waiting to be played has no room and nothing painted: it cannot pop).
            shown = [m for m in bm if m.get("shown")]
            check("and Back to your work in progress fades the easel back the same way: its drawing and its words each on"
                  " their way in two frames after they are put back, never a pop",
                  len(shown) >= 2 and [m.get("ready") for m in shown][:1] == [True]
                  and all("opacity" in (m.get("running") or []) for m in shown), json.dumps(bm)[:400])
        except Exception as exc:  # noqa: BLE001
            stopped(14, exc)

    # ------------------------------------------------------------------ 15
    if part(15, "the ⋯ menus: a piece in progress's, and a released piece's"):
        try:
            P = people(b)
            tag = P["tag"]
            ivy = member(b, "ivy", "Ivy Lund")   # her own: section 10 has a Fay of its own
            # Two pieces in progress (the second on the easel) and two of art, hers alone, for this section to change.
            f1 = save_draft(ivy, "pad", f"Ivy's first {tag}", drawing(seed=81, n=30), thumb_of((124, 92, 255)))
            # The easel's piece carries its name inside its drawing, as the editors' own save does (serializeAutosave).
            f2 = save_draft(ivy, "pad", f"Ivy's easel {tag}", dict(drawing(seed=82, n=30), title=f"Ivy's easel {tag}",
                                                                          post={"caption": "Typed and not posted"}),
                            thumb_of((31, 27, 46)))
            fa = [post_art(ivy, f"Ivy's art {k} {tag}", 83 + k) for k in range(2)]
            MENU = "(s) => [...document.querySelectorAll(s + ' [data-work-act], ' + s + ' [data-piece-act]')].filter(b => !b.hidden).map(b => b.textContent.trim())"
            ctx, pg = browser_as(b, ivy, "phone", "light")
            seen = {}
            try:
                studio(pg)
                seen["easel dots"] = pg.evaluate("() => { const b = document.querySelector('[data-studio-easel] [data-work-menu]');"
                                                 " return b ? [b.getAttribute('data-draft'), Math.round(b.getBoundingClientRect().width), Math.round(b.getBoundingClientRect().height)] : null; }")
                # Each tile shown (A, Dec 13: on a phone the easel's own piece has its tile hidden, under the easel).
                seen["tile dots"] = pg.evaluate("() => [...document.querySelectorAll('[data-studio-works] [data-work-menu]')].filter(b => b.getClientRects().length).map(b => {"
                                                " const r = b.getBoundingClientRect(); return [b.getAttribute('data-draft'), Math.round(r.width), Math.round(r.height)]; })")
                pg.tap("[data-studio-easel] [data-work-menu]")
                pg.wait_for_timeout(600)
                seen["work rows"] = pg.evaluate(MENU, "#studioWorkSheet")
                # SAVE AS A FILE: the drawing, named for it.
                with pg.expect_download(timeout=10000) as dl:
                    pg.tap("#studioWorkSheet [data-work-act=file]")
                d = dl.value
                body = json.loads(open(d.path()).read())
                seen["file"] = [d.suggested_filename, body.get("title"), len((body.get("frames") or [{}])[0].get("strokes") or []), "Typed and not posted" in json.dumps(body)]
                pg.wait_for_timeout(500)
                # RENAME: the easel's piece.
                pg.tap("[data-studio-easel] [data-work-menu]")
                pg.wait_for_timeout(600)
                pg.tap("#studioWorkSheet [data-work-act=rename]")
                pg.wait_for_timeout(900)
                seen["field"] = pg.evaluate("() => { const f = document.querySelector('[data-name-field]'); return [f.value, parseFloat(getComputedStyle(f).fontSize)]; }")
                pg.fill("[data-name-field]", f"Ivy's easel, renamed {tag}")
                pg.tap("#studioNameSheet button[type=submit]")
                pg.wait_for_timeout(1200)
                seen["easel title"] = pg.evaluate("() => document.querySelector('#stEaselTitle').textContent")
                # DELETE ASKS ONCE: the other piece.
                pg.evaluate("() => document.querySelector('[data-studio-works] .gal-cell:not(.st-work-easel) [data-work-menu]').scrollIntoView({ block: 'center' })")
                pg.wait_for_timeout(200)
                pg.tap("[data-studio-works] .gal-cell:not(.st-work-easel) [data-work-menu]")
                pg.wait_for_timeout(600)
                pg.tap("#studioWorkSheet [data-work-act=delete]")
                pg.wait_for_timeout(300)
                seen["asks"] = pg.evaluate("() => document.querySelector('[data-work-delete-words]').textContent")
                seen["still there"] = db("select count(*) from skribl_drafts where public_id = ?", (f1,))
                pg.tap("#studioWorkSheet [data-work-act=delete]")
                pg.wait_for_timeout(1500)
                seen["tiles after"] = pg.evaluate("() => document.querySelectorAll('[data-studio-works] .gal-cell:not(.st-work-easel) [data-work-menu]').length")
                seen["gone"] = db("select count(*) from skribl_drafts where public_id = ?", (f1,))
            except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                seen["stopped"] = str(exc).splitlines()[0][:160]
            close_ctx(ctx, pg)
            got = (ivy.ctx.request.get(BASE + f"/api/drafts/{f2}").json() or {})
            inner = got.get("payload")
            inner = json.loads(inner) if isinstance(inner, str) else (inner or {})
            ed, td = seen.get("easel dots") or [None, 0, 0], seen.get("tile dots") or []
            check("a piece in progress has its ⋯ on the easel and on each tile, 44px each way: Save as a .skribl file,"
                  " Rename and Delete",
                  ed[0] == f2 and min(ed[1:]) >= 44 and [t[0] for t in td] == [f1] and all(min(t[1:]) >= 44 for t in td)
                  and seen.get("work rows") == ["Save as a .skribl file", "Rename", "Delete"],
                  json.dumps({k: seen.get(k) for k in ("easel dots", "tile dots", "work rows", "stopped")}))
            check("Save as a .skribl file saves its drawing whole, as a file named for it, without the words typed for its post and not posted",
                  (seen.get("file") or [None])[0] == f"Ivy's easel {tag}.skribl" and (seen.get("file") or [0, 0, 0])[2:] == [30, False],
                  json.dumps(seen.get("file")))
            renamed = f"Ivy's easel, renamed {tag}"
            size_now = len(json.dumps(inner, separators=(",", ":"))) + len(got.get("thumbnail") or "")
            check("Rename gives it a new name where it shows and inside its drawing, so the editor that opens it says the"
                  " same and its file is named for it; its drawing as it was, its size counted again; its field in type"
                  " iOS does not magnify (16px or more)",
                  seen.get("easel title") == renamed and got.get("title") == renamed and inner.get("title") == renamed
                  and len(((inner.get("frames") or [{}])[0]).get("strokes") or []) == 30
                  and got.get("sizeBytes") == size_now
                  and (seen.get("field") or [None, 0])[0] == f"Ivy's easel {tag}" and (seen.get("field") or [None, 0])[1] >= 16,
                  json.dumps({"title": seen.get("easel title"), "api": got.get("title"), "inside": inner.get("title"),
                              "size": [got.get("sizeBytes"), size_now], "field": seen.get("field")}))
            check("Delete asks once (\"Tap again to delete\"), then the piece is gone from the Studio and from Skribl's drafts",
                  seen.get("asks") == "Tap again to delete" and seen.get("still there") == [(1,)]
                  and seen.get("tiles after") == 0 and seen.get("gone") == [(0,)],
                  json.dumps({k: seen.get(k) for k in ("asks", "still there", "tiles after", "gone")}))
            # NOBODY ELSE'S, AND A NAME TOO LONG: Skribl's own address for it, as Ben.
            ben = P["ben"]
            ben.ctx.request.get(BASE + "/api/skribls?limit=1")
            btok = next((c["value"] for c in ben.ctx.cookies(BASE) if c["name"] == "skribl_csrf"), "")
            other = ben.ctx.request.patch(BASE + f"/api/drafts/{f2}", data=json.dumps({"title": "not mine"}),
                                          headers={"Content-Type": "application/json", "X-Skribl-CSRF": btok})
            ivy.ctx.request.get(BASE + "/api/skribls?limit=1")
            ftok = next((c["value"] for c in ivy.ctx.cookies(BASE) if c["name"] == "skribl_csrf"), "")
            long_ = ivy.ctx.request.patch(BASE + f"/api/drafts/{f2}", data=json.dumps({"title": "x" * 500}),
                                          headers={"Content-Type": "application/json", "X-Skribl-CSRF": ftok})
            bare = ivy.ctx.request.patch(BASE + f"/api/drafts/{f2}", data=json.dumps({"title": "no token"}),
                                         headers={"Content-Type": "application/json"})
            check("a rename is its owner's alone (anybody else's draft is as missing as none), refuses a name too long,"
                  " and needs Skribl's own check",
                  other.status == 404 and long_.status == 400 and bare.status == 403
                  and (ivy.ctx.request.get(BASE + f"/api/drafts/{f2}").json() or {}).get("title") == f"Ivy's easel, renamed {tag}",
                  json.dumps({"someone else": other.status, "too long": long_.status, "no check": bare.status}))

            # A RELEASED PIECE'S ⋯, from its player: Hide tells the site; Delete asks once, then the post is gone.
            ctx, pg = browser_as(b, ivy, "phone", "light")
            rel = {}
            try:
                studio(pg)
                first = f'[data-studio-released] a.st-out[href="/p/{fa[-1]}"]'
                pg.evaluate("(s) => document.querySelector(s).scrollIntoView({ block: 'center' })", first)
                pg.wait_for_timeout(300)
                pg.tap(first)
                pg.wait_for_function("() => { const p = document.querySelector('.st-view-panel'); return p && p.classList.contains('is-landed'); }", timeout=15000)
                pg.wait_for_timeout(600)
                pg.tap(".st-view [data-piece-menu]")
                pg.wait_for_timeout(700)
                rel["rows"] = pg.evaluate(MENU, "#studioPieceSheet")
                pg.tap("#studioPieceSheet [data-piece-act=hide]")
                pg.wait_for_timeout(1500)
                rel["hidden"] = db("select gallery_hidden_at is not null from social_posts where public_id = ?", (fa[-1],))
                rel["line"] = pg.evaluate("() => (document.querySelector('.st-view .st-line') || {}).textContent")
                pg.tap(".st-view [data-piece-menu]")
                pg.wait_for_timeout(700)
                rel["rows hidden"] = pg.evaluate(MENU, "#studioPieceSheet")
                pg.tap("#studioPieceSheet [data-piece-act=delete]")
                pg.wait_for_timeout(300)
                rel["asks"] = pg.evaluate("() => document.querySelector('[data-piece-delete-words]').textContent")
                pg.tap("#studioPieceSheet [data-piece-act=delete]")
                pg.wait_for_timeout(1800)
                rel["post"] = db("select count(*) from social_posts where public_id = ?", (fa[-1],))
                rel["viewer"] = pg.evaluate("() => !!document.querySelector('.st-view')")
                rel["tile"] = pg.evaluate("(s) => !!document.querySelector(s)", first)
            except Exception as exc:  # noqa: BLE001
                rel["stopped"] = str(exc).splitlines()[0][:160]
            close_ctx(ctx, pg)
            check("a released piece's ⋯, from its player: Edit, Share…, Hide from your Gallery, Delete; Hide tells the site"
                  " (its tile's own eye) and its words say \"not in your Gallery\", the ⋯ offering Show in your Gallery then;"
                  " Delete asks once, then the post is gone, the player and its tile with it",
                  rel.get("rows") == ["Edit", "Share…", "Hide from your Gallery", "Delete"] and rel.get("hidden") == [(1,)]
                  and (rel.get("line") or "").endswith("· not in your Gallery")
                  and rel.get("rows hidden") == ["Edit", "Share…", "Show in your Gallery", "Delete"]
                  and rel.get("asks") == "Tap again to delete" and rel.get("post") == [(0,)]
                  and rel.get("viewer") is False and rel.get("tile") is False,
                  json.dumps(rel)[:500])
        except Exception as exc:  # noqa: BLE001
            stopped(15, exc)

    # ------------------------------------------------------------------ 16
    if part(16, "the old icon's drawings, brought along: its note once, Bring my drawings, the Studio's ask"):
        try:
            OLD = BASE.replace("localhost", "127.0.0.1")   # the address Skribl moved from, in this run
            jo = member(b, "joy", "Joy Lane")
            jo_pid = (db("select public_id from social_people where handle = 'joy'") or [[None]])[0][0]
            tag = secrets.token_hex(3)
            SEED = r"""async ([tag]) => {
              const d = { version: 2, schemaVersion: 2, playbackMode: 'replay', canvasSize: { cssWidth: 816, cssHeight: 612 },
                frames: [{ strokes: Array.from({ length: 30 }, (_, i) => ({ x: 400 + Math.cos(i / 5) * (30 + i * 5),
                  y: 300 + Math.sin(i / 5) * (30 + i * 5), color: '#7c5cff', size: 6, t: i * 40, start: i === 0 })),
                  strokeGroups: [30], background: { color: '#f6f2ea' } }] };
              const post = async (title) => {
                const r = await fetch('/api/skribls', { method: 'POST', credentials: 'same-origin',
                  headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': window.SKRIBL_CSRF_TOKEN || '' },
                  body: JSON.stringify(Object.assign({}, d, { title, visibility: 'unlisted' })) });
                return r.json(); };
              const fits = await post('Kept with its key ' + tag), wrong = await post('Its key lost ' + tag);
              window.SkriblPosted.add({ id: fits.id, url: fits.url, kind: 'pad', pages: 1, title: 'Kept with its key ' + tag,
                                        tok: fits.deleteToken, visibility: 'unlisted' });
              window.SkriblPosted.add({ id: wrong.id, url: wrong.url, kind: 'pad', pages: 1, title: 'Its key lost ' + tag,
                                        tok: 'not-its-key-' + tag, visibility: 'unlisted' });
              const id = 'loc' + tag, now = new Date().toISOString();
              await window.SkriblDraftStore.put('saved:' + id, { id, kind: 'pad', title: 'Kept on the phone ' + tag,
                payload: Object.assign({}, d, { title: 'Kept on the phone ' + tag }), thumbnail: null, savedAt: now });
              await window.SkriblDraftStore.put('saved:index', { items: [{ id, kind: 'pad', title: 'Kept on the phone ' + tag,
                                                                           thumbnail: null, updatedAt: now }] });
              return { fits: fits.id, wrong: wrong.id }; }"""
            NOTE = r"""() => { const n = document.getElementById('movingNote'); if (!n) return null;
              return { shown: !n.hidden && n.classList.contains('is-open'), title: n.querySelector('.mv-title').textContent,
                       line: (n.querySelector('.mv-line') || {}).textContent || null,
                       say: n.querySelector('[data-mv-card]').hidden ? null : n.querySelector('[data-mv-say]').textContent,
                       pics: n.querySelectorAll('[data-mv-pics] img').length, go: n.querySelector('[data-mv-go]').textContent,
                       later: n.querySelector('.mv-later').textContent,
                       star: !!n.querySelector('.mv-star') && n.querySelector('.mv-star').naturalWidth > 0 }; }"""
            octx = b.new_context(extra_http_headers={"X-Forwarded-For": address()}, **PHONE)
            octx.add_init_script(WATCH)
            og = octx.new_page()
            og.on("pageerror", lambda e: ERRS.append(f"old icon pageerror: {e}"))
            old = {}
            try:
                og.goto(OLD + "/skribl-pad?app=1", wait_until="load")          # Skribl's own app, at the old address
                og.wait_for_function("() => !!window.SkriblPosted && !!window.SkriblDraftStore", timeout=20000)
                old["seeded"] = og.evaluate(SEED, [tag])
                og.evaluate("() => localStorage.removeItem('skribl_moved_note_v1')")
                og.goto(OLD + "/skribl-pad", wait_until="load")                # the app's visit keeps it the app
                og.wait_for_function("() => { const n = document.getElementById('movingNote'); return n && !n.hidden; }", timeout=15000)
                og.wait_for_timeout(500)
                old["first"] = og.evaluate(NOTE)
                og.click("#movingNote .mv-later")
                og.wait_for_timeout(500)
                og.goto(OLD + "/skribl-pad", wait_until="load")
                og.wait_for_timeout(2500)
                old["again"] = og.evaluate(NOTE)
                og.click("#menuBtn")
                og.wait_for_timeout(700)
                old["row"] = og.evaluate("() => { const r = document.getElementById('movingItem'); if (!r) return null; const t = r.querySelector('.menu-item-text'); return [t.firstChild.textContent.trim(), r.querySelector('.menu-item-sub').textContent.trim()]; }")
                og.click("#movingItem")
                og.wait_for_timeout(700)
                old["reopened"] = (og.evaluate(NOTE) or {}).get("shown")
                # A DIALOG, AS verify_a11y's CENSUS WALKS ONE (its SEAM_MODALS names this walk): focus inside on
                # open, Tab kept inside, Escape takes it down and focus goes back to the ☰'s button; and the ☰'s row
                # opens it again for Bring my drawings.
                keys = {"in": og.evaluate("() => document.getElementById('movingSheet').contains(document.activeElement)")}
                stays = []
                for _ in range(6):
                    og.keyboard.press("Tab")
                    stays.append(og.evaluate("() => document.getElementById('movingSheet').contains(document.activeElement)"))
                keys["tab"] = stays
                og.keyboard.press("Escape")
                og.wait_for_timeout(700)
                keys["down"] = og.evaluate("() => document.getElementById('movingNote').hidden")
                keys["back"] = og.evaluate("() => document.activeElement && document.activeElement.id")
                old["keys"] = keys
                og.click("#menuBtn")
                og.wait_for_timeout(700)
                og.click("#movingItem")
                og.wait_for_timeout(700)
                went = []
                og.on("request", lambda r: went.append(r.url) if r.is_navigation_request() and "bring=" in r.url else None)
                og.click("#movingNote [data-mv-go]")
                og.wait_for_timeout(2500)
                old["went"] = went[-1] if went else None
            except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                old["stopped"] = str(exc).splitlines()[0][:160]
            close_ctx(octx, og)
            f1 = old.get("first") or {}
            check("in Skribl's own app at the address Skribl moved from, the note rises once: Blooby's star, \"Skribl lives at"
                  " localhost now\", the site's line, what it holds to bring (the drawings it holds a key for, and its draft;"
                  " which keys still fit is the server's to find) with their pictures, \"Bring my drawings\" and \"Not now\";"
                  " opened again it stays down; the ☰'s row opens it",
                  f1.get("shown") and f1.get("title") == "Skribl lives at localhost now" and f1.get("star")
                  and f1.get("line") == "Draw there and everything you make waits in your Studio, just you, until you release it."
                  and f1.get("say") == "The 2 you posted from this icon, and 1 draft." and f1.get("pics", 0) == 2
                  and f1.get("go") == "Bring my drawings" and f1.get("later") == "Not now"
                  and not (old.get("again") or {}).get("shown")
                  and old.get("row") == ["Skribl lives at localhost now", "Bring your drawings there"] and old.get("reopened"),
                  json.dumps({k: old.get(k) for k in ("row", "reopened", "stopped", "first", "again")})[:700])
            kk = old.get("keys") or {}
            check("the note is a dialog as every sheet here is: focus inside when it opens, Tab kept inside, Escape takes"
                  " it down and focus goes back to the ☰'s button that opened it",
                  kk.get("in") is True and kk.get("tab") == [True] * 6 and kk.get("down") is True and kk.get("back") == "menuBtn",
                  json.dumps(kk))
            went = old.get("went") or ""
            check("Bring my drawings packs them and opens the Studio at the site's address with a token",
                  went.startswith(BASE + "/studio?bring=") and len(went) > len(BASE + "/studio?bring=") + 20,
                  json.dumps({"went": went[:120]}))
            # SIGNED OUT THERE FIRST: the token waits in the Studio's own cookie through signing in.
            sctx = b.new_context(extra_http_headers={"X-Forwarded-For": jo.xff}, **PHONE)
            sctx.add_init_script(WATCH)
            sp = sctx.new_page()
            ask, done, after = {}, {}, {}
            try:
                sp.goto(went, wait_until="load")
                ask["signed out at"] = urllib.parse.urlsplit(sp.url).path
                ask["kept"] = [[c["path"], c["httpOnly"]] for c in sctx.cookies() if c["name"] == "social_bring"]
                sctx.add_cookies([dict({k: v for k, v in c.items() if k in ("name", "value", "path", "httpOnly", "sameSite",
                                                                            "secure", "expires")}, domain="localhost")
                                  for c in jo.ctx.cookies(BASE) if c["name"] != "social_bring"])
                sp.goto(BASE + "/studio", wait_until="load")
                sp.wait_for_function("() => { const s = document.getElementById('studioBringSheet'); return s && !s.hidden; }", timeout=10000)
                sp.wait_for_timeout(500)
                ask.update(sp.evaluate("""() => { const s = document.getElementById('studioBringSheet');
                  return { title: s.querySelector('#studioBringTitle').textContent,
                           items: [...s.querySelectorAll('.st-bring-list li')].map(li => [li.querySelector('b').textContent,
                             li.querySelector('.st-bring-words > span').textContent]),
                           pics: [...s.querySelectorAll('.st-bring-pic img')].length, at: location.pathname + location.search }; }"""))
                ask["cookie after"] = [c["name"] for c in sctx.cookies() if c["name"] == "social_bring"]
                sp.click("[data-bring-go]")
                sp.wait_for_function("() => !document.querySelector('[data-bring-done]').hidden", timeout=10000)
                done = sp.evaluate("""() => ({ words: document.querySelector('[data-bring-done-words]').textContent,
                  step: document.querySelector('.st-bring-step').textContent.replace(/\\s+/g, ' ').trim(),
                  icon: (i => i ? { src: i.getAttribute('src').split('?')[0], nat: i.naturalWidth } : null)(
                    document.querySelector('.st-bring-step img')) })""")
                with sp.expect_navigation(timeout=15000):
                    sp.click("[data-bring-finish]")
                sp.wait_for_timeout(1200)
                after["sheet"] = sp.evaluate("() => !!document.getElementById('studioBringSheet')")
                after["easel"] = sp.evaluate("() => (document.querySelector('#stEaselTitle') || {}).textContent || null")
                after["released"] = sp.evaluate("() => [...document.querySelectorAll('[data-studio-released] .gal-tile, .st-shelf .gal-tile[data-piece]')].map(t => t.textContent.replace(/\\s+/g, ' ').trim()).filter(t => t.includes('" + tag + "'))")
                # THE SAME LINK AGAIN: nothing left to ask about.
                sp.goto(went, wait_until="load")
                sp.wait_for_timeout(800)
                after["again"] = sp.evaluate("() => !!document.getElementById('studioBringSheet')")
                # A MADE-UP ONE: said so, kindly.
                sp.goto(BASE + "/studio?bring=made-up-" + tag, wait_until="load")
                sp.wait_for_timeout(800)
                after["made up"] = sp.evaluate("() => { const t = document.querySelector('#studioBringTitle'); return t ? t.textContent : null; }")
                after["made up at"] = sp.evaluate("() => location.pathname + location.search")
            except Exception as exc:  # noqa: BLE001
                ask["stopped"] = str(exc).splitlines()[0][:160]
            close_ctx(sctx, sp)
            seeded = old.get("seeded") or {}
            check("signed out at the site's address, the link goes to Sign in and its token waits in the Studio's own cookie"
                  " (server-read); signed in, the Studio asks once over itself: \"From your old Skribl icon\", the drawing"
                  " whose key fit (\"Posted, link only\") and the draft (\"A draft\"), never the one whose key did not; its"
                  " address forgets the token, and the cookie goes",
                  ask.get("signed out at") == "/signin" and ask.get("kept") == [["/studio", True]]
                  and ask.get("title") == "From your old Skribl icon"
                  and ask.get("items") == [[f"Kept with its key {tag}", "Posted, link only"], [f"Kept on the phone {tag}", "A draft"]]
                  and ask.get("pics") == 1 and ask.get("at") == "/studio" and ask.get("cookie after") == [],
                  json.dumps(ask)[:600])
            owned = db("select user_id, delete_token_hash is null from skribl_posts where public_id = ?", (seeded.get("fits"),))
            kept = db("select user_id from skribl_posts where public_id = ?", (seeded.get("wrong"),))
            drafts_jo = db("select title from skribl_drafts where user_id = ?", (jo_pid,))
            check("Bring them into my Studio: the drawing is theirs (its owner, its key no longer needed) and the draft joins"
                  " theirs; the one whose key did not fit stays nobody's; the sheet says where they are and the one step left"
                  " (Blooby on the Home Screen, beside the icon it adds: Gw2, blooby-home-192); Done shows them in the Studio",
                  owned == [(jo_pid, 1)] and kept == [(None,)] and (f"Kept on the phone {tag}",) in drafts_jo
                  and done.get("words") == "The 1 you posted is in Released, as it was; the draft is with your work in progress."
                  and "Add Blooby to your Home Screen" in (done.get("step") or "")
                  and done.get("icon") == {"src": "/social/static/blooby-home-192.png", "nat": 192}
                  and after.get("sheet") is False and after.get("easel") == f"Kept on the phone {tag}"
                  and any(f"Kept with its key {tag}" in t for t in after.get("released") or []),
                  json.dumps({"owned": owned, "kept": kept, "done": done, "after": after})[:600])
            check("the same link again asks nothing and changes nothing; a made-up one says it ran out, kindly, and the"
                  " address forgets it",
                  after.get("again") is False and after.get("made up") == "That link from your old icon ran out"
                  and after.get("made up at") == "/studio"
                  and db("select user_id from skribl_posts where public_id = ?", (seeded.get("fits"),)) == [(jo_pid,)],
                  json.dumps({k: after.get(k) for k in ("again", "made up", "made up at")}))
            # PACKING ANSWERS NOWHERE ELSE: a browser at the old address, and anybody at the site's own.
            bctx = b.new_context(extra_http_headers={"X-Forwarded-For": address()}, **PHONE)
            nowhere = {}
            for name, base_ in (("a browser at the old address", OLD), ("the site's own address", BASE)):
                bctx.request.get(base_ + "/api/skribls?limit=1")
                tok = next((c["value"] for c in bctx.cookies(base_) if c["name"] == "skribl_csrf"), "")
                r = bctx.request.post(base_ + "/api/moving", data=json.dumps({"posts": [], "drafts": []}),
                                      headers={"Content-Type": "application/json", "X-Skribl-CSRF": tok})
                nowhere[name] = r.status
            pad_sent = bctx.request.get(OLD + "/skribl-pad", max_redirects=0)
            bctx.close()
            check("packing answers nowhere else (404 in a browser at the old address and at the site's own), and in a"
                  " browser at the old address the Pad is sent on to the site's",
                  nowhere == {"a browser at the old address": 404, "the site's own address": 404}
                  and pad_sent.status == 302 and pad_sent.headers.get("location", "").startswith(BASE + "/skribl-pad"),
                  json.dumps({"nowhere": nowhere, "pad": [pad_sent.status, pad_sent.headers.get("location")]}))
        except Exception as exc:  # noqa: BLE001
            stopped(16, exc)

    # ------------------------------------------------------------------ 17
    if part(17, "Blooby's words on the Pad and Flip, a drawing with no name, and How it works both ways (items 15, 16)"):
        try:
            ka = member(b, "kai", "Kai Moss")
            pg = ka.pg
            WORDS = r"""() => { const W = window.SKRIBL_WORDS || {};
              return { app: W.app, piece: W.piece, name: window.SkriblName ? window.SkriblName.get() : null,
                       foot: (document.querySelector('.menu-version') || {}).textContent,
                       newTitle: [...document.querySelectorAll('.menu-page-title')].map(e => e.textContent).find(t => /^New /.test(t)),
                       purple: window.SkriblPalette ? window.SkriblPalette.PEN[0].name : null }; }"""
            got = {}
            for kind, path in (("pad", "/skribl-pad"), ("flip", "/flip")):
                pg.goto(BASE + path)
                pg.wait_for_function("() => !!(window.SkriblName && window.SkriblName.get && window.SkriblPalette)", timeout=30000)
                got[kind] = pg.evaluate(WORDS)
            # the little book's first page, opened as New here? opens it
            pg.goto(BASE + "/skribl-pad")
            pg.wait_for_function("() => !!window.SkriblBook", timeout=30000)
            pg.evaluate("() => window.SkriblBook.open()")
            pg.wait_for_timeout(600)
            got["book"] = pg.text_content("#bkTitle")
            check("at the site's address the Pad and Flip say Blooby's words (item 15): Blooby where they name the app"
                  " (the ☰'s foot, the first colour, the little book), and a drawing, a flip in Flip, for what you make"
                  " (the New page, the name a new one gets)",
                  got["pad"]["app"] == "Blooby" and got["pad"]["piece"] == "drawing"
                  and (got["pad"]["name"] or "").startswith("Drawing · ") and (got["pad"]["foot"] or "").startswith("Blooby Pad · ")
                  and got["pad"]["newTitle"] == "New drawing" and got["pad"]["purple"] == "Blooby purple"
                  and got["flip"]["piece"] == "flip" and (got["flip"]["name"] or "").startswith("Flip · ")
                  and (got["flip"]["foot"] or "").startswith("Blooby Flip · ") and got["flip"]["newTitle"] == "New flip"
                  and got["book"] == "This is Blooby Pad",
                  json.dumps(got, ensure_ascii=False))
            # A DRAWING KEPT WITH NO NAME: the engine keeps "Untitled Skribl"; the Studio says "Untitled drawing"
            # ("Untitled flip" for a Flip), on its tile and in its ⋯, and its link page says the same and wears
            # Blooby's mark at its foot, drawn in as the page opens.
            d_pad = save_draft(ka, "pad", "", drawing(seed=71), thumb_of((214, 200, 255)))
            d_flip = save_draft(ka, "flip", "", drawing(seed=72, flip=True), thumb_of((255, 214, 226)))
            kept = {r[0]: r[1] for r in db("select public_id, title from skribl_drafts where public_id in (?, ?)", (d_pad, d_flip))}
            studio(pg, wait_player=False)
            shown = pg.evaluate("""(ids) => ids.map(id => { const m = document.querySelector('[data-work-menu][data-draft="' + id + '"]');
                const t = [...document.querySelectorAll('[data-draft="' + id + '"] .gal-title, .gal-tile[data-draft="' + id + '"] .gal-title')][0];
                // the newest piece is on the easel, its title the easel's heading
                const e = !t && document.querySelector('[data-studio-easel] [data-draft="' + id + '"]') && document.getElementById('stEaselTitle');
                return [m ? m.getAttribute('data-title') : null, t ? t.textContent.trim() : e ? e.textContent.trim() : null]; })""", [d_pad, d_flip])
            post_words(ka, "", 73)
            sid = (db("select skribl_id from social_posts where skribl_id is not null order by id desc limit 1") or [[None]])[0][0]
            ptitle = (db("select title from skribl_posts where public_id = ?", (sid,)) or [[None]])[0][0]
            pg.goto(BASE + "/s/" + str(sid))
            pg.wait_for_load_state("networkidle")
            pg.wait_for_timeout(3000)
            link = pg.evaluate("""() => { const f = document.querySelector('.player-brand'); const s = f && f.querySelector('.brand-own-foot > svg');
                const p = s && s.querySelector('path');
                return { title: (document.getElementById('playerTitle') || {}).textContent,
                         mark: !!(s && s.classList.contains('brand-blooby')), named: (f && f.querySelector('[role=img]') || {getAttribute: () => null}).getAttribute('aria-label'),
                         drawnIn: !!(p && p.style.strokeDasharray), done: p ? getComputedStyle(p).strokeDashoffset : null }; }""")
            check("a drawing kept with no name (the engine's \"Untitled Skribl\", kept as it is) says \"Untitled drawing\""
                  " in the Studio, on its tile and in its ⋯ (\"Untitled flip\" for a Flip), and on its link page, whose"
                  " foot wears Blooby's mark, named, drawn in as the page opens",
                  kept.get(d_pad) == "Untitled Skribl" and kept.get(d_flip) == "Untitled Skribl"
                  and shown == [["Untitled drawing", "Untitled drawing"], ["Untitled flip", "Untitled flip"]]
                  and ptitle == "Untitled Skribl" and link.get("title") == "Untitled drawing" and link.get("mark")
                  and link.get("named") == "Blooby" and link.get("drawnIn") and link.get("done") == "0px",
                  json.dumps({"kept": kept, "shown": shown, "post": ptitle, "link": link}, ensure_ascii=False))
            # HOW IT WORKS, BOTH WAYS (item 16): the Pad's is named for it and its first screen ends with a line to
            # Blooby's, which opens it; Blooby's names its rows for the Pad and Flip, each opening that one's.
            pg.goto(BASE + "/skribl-pad")
            pg.wait_for_function("() => !!(window.SkriblName && window.SkriblName.get)", timeout=30000)
            waits.help_in(pg)
            how = pg.evaluate("""() => { const d = document.getElementById('helpDrawer'); const o = document.querySelector('.ask-out');
                const row = [...document.querySelectorAll('.menu-item-text')].find(e => /works/.test(e.textContent));
                return { drawer: d && d.getAttribute('aria-label'), row: row ? row.firstChild.textContent : null,
                         out: o ? [o.textContent.trim(), o.getAttribute('href')] : null }; }""")
            pg.goto(BASE + "/how")
            pg.wait_for_load_state("load")
            how["blooby rows"] = pg.evaluate("""() => [...document.querySelectorAll('[data-how-editor]')].map(a =>
                [a.getAttribute('data-how-editor'), (a.querySelector('.how-words b, .how-words strong, .how-words > span, .how-words') || a).textContent.trim().split('\\n')[0]])""")
            check("How it works, both ways (item 16): the Pad's is named \"How the Pad works\", in the ☰ and on its"
                  " sheet, and its first screen ends with \"How Blooby works\", to Blooby's own; Blooby's names its rows"
                  " \"How the Pad works\" and \"How Flip works\"",
                  how.get("drawer") == "How the Pad works" and how.get("row") == "How the Pad works"
                  and how.get("out") == ["How Blooby works", "/how"]
                  and [k for k, _ in how["blooby rows"]] == ["pad", "flip"]
                  and how["blooby rows"][0][1].startswith("How the Pad works") and how["blooby rows"][1][1].startswith("How Flip works"),
                  json.dumps(how, ensure_ascii=False))
        except Exception as exc:  # noqa: BLE001
            stopped(17, exc)

    # ------------------------------------------------------------------ 18
    if part(18, "A, the easel takes any piece: on the easel on a desk, in the sheet on a phone"):
        try:
            P = people(b)
            ana, tag = P["ana"], P["tag"]
            # WHAT THE EASEL SHOWS, AND THE MARKS: its piece's words and links, whether its player has played, the
            # board's height against the player's own ceiling, and every tile marked, as painted.
            EASEL = """() => { const e = document.querySelector('[data-studio-easel]'), box = e && e.querySelector('.skribl-inline');
              const w = e && e.querySelector('.st-words'), acts = w ? [...w.querySelectorAll('.st-acts a')] : [];
              const dots = w && w.querySelector('[data-work-menu]'), b = e && e.querySelector('.st-board');
              const p = box && SkriblInline.players().find(x => x.el === box), k = acts[0] && acts[0].getBoundingClientRect();
              const pill = box && box.querySelector('.skribl-inline-play'), say = e && e.querySelector('.skribl-inline-line.is-on .skribl-inline-say');
              return { title: w && w.querySelector('.st-ttl').textContent, line: w && w.querySelector('.st-line').textContent,
                       says: say ? say.innerText.trim() : null,
                       keep: acts[0] && acts[0].getAttribute('href'), release: acts[1] && acts[1].getAttribute('href'),
                       dots: dots && dots.getAttribute('data-draft'), id: !!document.getElementById('stEaselTitle'),
                       played: !!p && p.state().loaded && (p.state().state === 'playing' || p.state().elapsedMs > 0),
                       pill: pill ? pill.innerText.trim() : null, boardH: b ? b.getBoundingClientRect().height : null,
                       keepOn: !!k && k.top >= 0 && k.bottom <= innerHeight, at: location.pathname,
                       marks: [...document.querySelectorAll('.gal-tile.is-playing')].filter(a => a.getClientRects().length)
                         .map(a => [a.getAttribute('data-draft') || a.getAttribute('data-piece'), a.querySelector('.ga-who').textContent]),
                       wall: [...document.querySelectorAll('[data-studio-works] a.st-work')].filter(a => a.getClientRects().length)
                         .map(a => a.getAttribute('data-draft')),
                       heads: [...document.querySelectorAll('.st-shelf > h2.st-h')].filter(h => h.getClientRects().length).map(h => h.textContent) }; }"""
            seen = {}
            ctx, pg = browser_as(b, ana, "desk", "light", init=PROBE)
            try:
                studio(pg)
                seen["rest"] = pg.evaluate(EASEL)
                pg.evaluate("() => { window.__probe.length = 0; window.__stills.length = 0; window.__order.length = 0; }")
                pg.click(f'[data-studio-works] a.st-work[data-draft="{P["d1"]}"]')
                pg.wait_for_timeout(2600)
                seen["picked"] = pg.evaluate(EASEL)
                seen["moves"] = pg.evaluate("() => ({ stage: window.__probe.filter(p => p.kind === 'stage'), stills: window.__stills.slice(),"
                                            " order: window.__order.slice() })")
                pg.click(f'[data-studio-works] a.st-work[data-draft="{P["d2"]}"]')
                pg.wait_for_timeout(2600)
                seen["flip"] = pg.evaluate(EASEL)
                # A RELEASED PIECE, THEN BACK: your work in progress is the piece you put on the easel last.
                pg.click("[data-studio-released] a.st-out")
                pg.wait_for_timeout(1800)
                seen["released"] = pg.evaluate(EASEL)
                pg.click(".st-back")
                pg.wait_for_timeout(900)
                seen["back"] = pg.evaluate(EASEL)
                # A PIECE IN PROGRESS CHOSEN WHILE A RELEASED ONE PLAYS: it is your work on the easel from then on.
                pg.click("[data-studio-released] a.st-out")
                pg.wait_for_timeout(1500)
                pg.click(f'[data-studio-works] a.st-work[data-draft="{P["d1"]}"]')
                pg.wait_for_timeout(2200)
                pg.click("[data-studio-released] a.st-out")
                pg.wait_for_timeout(1500)
                pg.click(".st-back")
                pg.wait_for_timeout(900)
                seen["back2"] = pg.evaluate(EASEL)
            except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                seen["stopped"] = str(exc).splitlines()[0][:160]
            close_ctx(ctx, pg)
            r, pk, fl, rl, bk, b2 = (seen.get(k) or {} for k in ("rest", "picked", "flip", "released", "back", "back2"))
            check("on a desk the wall is every piece in progress, \"Working on\", the easel's own first and marked \"On the"
                  " easel\", the rest newest saved first; and a tall piece on the easel no taller than the player's own"
                  " ceiling (min(70vh, 640px)), its Keep drawing on the screen",
                  r.get("heads", [])[:1] == ["Working on"] and r.get("wall") == [P["d4"], P["d3"], P["d2"], P["d1"]]
                  and r.get("marks") == [[P["d4"], "On the easel"]] and (r.get("boardH") or 999) <= min(0.7 * 800, 640) + 1
                  and r.get("keepOn") is True,
                  json.dumps({k: r.get(k) for k in ("heads", "wall", "marks", "boardH", "keepOn")}))
            check("a click on a piece in progress puts it on the easel, where it draws itself: its title, \"Started …\","
                  " Keep drawing to its editor, Release, its ⋯, the easel still named by its title; its tile \"On the"
                  " easel\" and the one before back to its line; the address unchanged",
                  pk.get("title") == f"Marlowe {tag}" and bool(re.fullmatch(r"Started (just now|\d+ min ago)", pk.get("line") or ""))
                  and pk.get("keep") == f"/skribl-pad?draft={P['d1']}" and pk.get("release") == f"/skribl-pad?draft={P['d1']}&release=1"
                  and pk.get("dots") == P["d1"] and pk.get("id") is True and pk.get("played") is True
                  and pk.get("marks") == [[P["d1"], "On the easel"]] and pk.get("at") == "/studio",
                  json.dumps(pk)[:500])
            mv = seen.get("moves") or {}
            st18 = [m for m in (mv.get("stage") or []) if m.get("work")]
            def ordered(o):
                # built and held away from the easel, both before it begins to turn, and nothing built on it after
                return ("turn" in o and "built away" in o and "held away" in o and o.index("built away") < o.index("turn")
                        and o.index("held away") < o.index("turn") and "built on the easel" not in o)
            check("asked without helping it, it comes onto the easel made ready out of sight (its player already built, its"
                  " finished picture already over it) and fading in, then the picture is let go: no empty easel, no pop,"
                  " no blink to blank paper",
                  len(st18) == 1 and "opacity" in (st18[0].get("running") or []) and (mv.get("stills") or [])[-1:] == [["out", None]]
                  and ordered(mv.get("order") or []),
                  json.dumps(mv)[:400])
            check("a Flip in progress goes on the easel the same way: playing, its line says its pages (a released piece's"
                  " line, the owner's \"Yes\", Dec 13 evening), Keep drawing opens Flip",
                  fl.get("title") == f"The bike {tag}" and (fl.get("says") or "").startswith("3 pages") and fl.get("played") is True
                  and fl.get("keep") == f"/flip?draft={P['d2']}" and fl.get("marks") == [[P["d2"], "On the easel"]],
                  json.dumps(fl)[:400])
            check("a released piece takes the stage with \"Playing now\" alone; Back to your work in progress brings back the"
                  " piece put on the easel last, \"On the easel\" again, even one chosen while a released piece played",
                  [m[1] for m in (rl.get("marks") or [])] == ["Playing now"] and bk.get("title") == f"The bike {tag}"
                  and bk.get("marks") == [[P["d2"], "On the easel"]]
                  and b2.get("title") == f"Marlowe {tag}" and b2.get("marks") == [[P["d1"], "On the easel"]],
                  json.dumps({"released": rl.get("marks"), "back": {k: bk.get(k) for k in ("title", "marks")},
                              "chosen while one played, then back": {k: b2.get(k) for k in ("title", "marks")}})[:500])

            # ON A PHONE: the sheet, as a released piece's.
            ctx, pg = browser_as(b, ana, "phone", "light", init=PROBE)
            ph = {}
            SHEET = """() => { const v = document.querySelector('.st-view'); if (!v) return null;
              const w = v.querySelector('.st-words'), box = v.querySelector('.st-view-panel .skribl-inline');
              const p = box && SkriblInline.players().find(x => x.el === box), acts = [...w.querySelectorAll('.st-acts a')];
              return { label: v.querySelector('.st-view-sheet').getAttribute('aria-label'), title: w.querySelector('.st-ttl').textContent,
                       keep: acts[0] && acts[0].getAttribute('href'), dots: (w.querySelector('[data-work-menu]') || {}).getAttribute
                         ? w.querySelector('[data-work-menu]').getAttribute('data-draft') : null,
                       played: !!p && p.state().loaded && (p.state().state === 'playing' || p.state().elapsedMs > 0) }; }"""
            try:
                studio(pg)
                ph["wall"] = pg.evaluate("() => ({ heads: [...document.querySelectorAll('.st-shelf > h2.st-h')].filter(h => h.getClientRects().length).map(h => h.textContent),"
                                         " tiles: [...document.querySelectorAll('[data-studio-works] a.st-work')].filter(a => a.getClientRects().length).map(a => a.getAttribute('data-draft')) })")
                first = f'[data-studio-works] a.st-work[data-draft="{P["d3"]}"]'
                pg.evaluate("(s) => document.querySelector(s).scrollIntoView({ block: 'center' })", first)
                pg.wait_for_timeout(400)
                pg.evaluate("() => { window.__probe.length = 0; }")
                pg.tap(first)
                pg.wait_for_function("() => { const p = document.querySelector('.st-view-panel'); return p && p.classList.contains('is-landed'); }", timeout=15000)
                pg.wait_for_timeout(1500)
                ph["open"] = pg.evaluate(SHEET)
                bx = pg.evaluate(RECT, ".st-view-panel .skribl-inline") or [16, 69, 370, 277]

                def drag(fx, dx, dy):
                    # ON THE DRAWING, AS A THUMB DOES, starting where the move stays on the screen.
                    x0, y0 = bx[0] + bx[2] * fx, bx[1] + bx[3] / 2
                    pg.mouse.move(x0, y0)
                    pg.mouse.down()
                    for k in range(1, 15):
                        pg.mouse.move(x0 + dx * k / 14, y0 + dy * k / 14)
                        pg.wait_for_timeout(16)
                    pg.mouse.up()
                drag(0.2, 160, 4)     # back: nothing before it on this shelf (the easel's own piece is above, not here)
                pg.wait_for_timeout(900)
                ph["before"] = pg.evaluate(SHEET)
                drag(0.8, -260, 4)    # on: the next piece in progress
                pg.wait_for_timeout(2400)
                ph["next"] = pg.evaluate(SHEET)
                drag(0.5, 4, 340)     # down: back into its tile
                pg.wait_for_function("() => !document.querySelector('.st-view')", timeout=10000)
                pg.wait_for_timeout(300)
                ph["moves"] = pg.evaluate("() => window.__probe.filter(p => p.kind === 'fly')")
                ph["focus"] = pg.evaluate("() => document.activeElement && document.activeElement.getAttribute('data-draft')")
            except Exception as exc:  # noqa: BLE001
                ph["stopped"] = str(exc).splitlines()[0][:160]
            close_ctx(ctx, pg)
            op, bf, nx = (ph.get(k) or {} for k in ("open", "before", "next"))
            check("on a phone the wall is the rest under \"Also working on\" (the easel's own piece above it); a tap grows"
                  " the piece into the sheet, where it draws itself: a dialog named for it, Keep drawing, its ⋯",
                  (ph.get("wall") or {}).get("heads", [])[:1] == ["Also working on"]
                  and (ph.get("wall") or {}).get("tiles") == [P["d3"], P["d2"], P["d1"]]
                  and op.get("label") == f"Slow going {tag}" and op.get("title") == f"Slow going {tag}"
                  and op.get("keep") == f"/skribl-pad?draft={P['d3']}" and op.get("dots") == P["d3"] and op.get("played") is True,
                  json.dumps({"wall": ph.get("wall"), "open": op, "stopped": ph.get("stopped")})[:500])
            mv = ph.get("moves") or []
            check("swiped back from the first, it stays (nothing before it on this shelf); swiped on, the next piece in"
                  " progress slides in and draws itself; swiped down, it goes back into its own tile, the grow and the"
                  " shrink each under way, asked without helping them; the tile has the focus",
                  bf.get("title") == f"Slow going {tag}" and nx.get("title") == f"The bike {tag}" and nx.get("played") is True
                  and len(mv) == 2 and all("transform" in (m.get("running") or []) for m in mv) and ph.get("focus") == P["d2"],
                  json.dumps({"before": bf.get("title"), "next": nx, "moves": mv, "focus": ph.get("focus")})[:500])
        except Exception as exc:  # noqa: BLE001
            stopped(18, exc)

    # ------------------------------------------------------------------ 9
    if part(19, "a piece in progress wears a released piece's line: the scrubber with its sittings, the speeds, full screen"):
        try:
            # The owner, Dec 13 evening: "not player has no controls until released? Why is that?", then "Yes" to
            # the same line as a released piece's. Ivy's newest draft was drawn in three sittings, three weeks apart.
            tag19 = secrets.token_hex(3)
            DAY = 86400000
            T0 = int(time.time() * 1000) - 30 * DAY
            pts = []
            for k in range(3):
                pts += [{"x": round(250 + i * 12 + k * 40, 1), "y": round(220 + math.sin(i / 3) * 50, 1),
                         "color": "#7c5cff", "size": 7, "t": i * 400, "start": i == 0} for i in range(10)]
            # Tall, so its board is taller than a draft's own preview lets a box be (inlineplayer.css is-preview):
            # the stage full screen leaves behind has to fill the board itself, not by the shapes agreeing.
            three = drawing(seed=81, size=(612, 816))
            three["frames"][0]["strokes"], three["frames"][0]["strokeGroups"] = pts, [10, 10, 10]
            three["takes"] = [{"at": T0, "from": 0}, {"at": T0 + 10 * DAY, "from": 10}, {"at": T0 + 21 * DAY, "from": 20}]
            ivy = member(b, "ivy", "Ivy Lane")
            older = save_draft(ivy, "pad", f"An older one {tag19}", drawing(seed=82), thumb_of((31, 27, 46)))
            newest = save_draft(ivy, "pad", f"Three sittings {tag19}", three, thumb_of((124, 92, 255), (180, 240)))
            # THE LINE OF A BOX, AS PAINTED: where it is (out of the board's clip, under it, at its width), what it
            # holds (the scrubber's strip, the speeds, mute, loop, full screen), its sittings read off the strip
            # (columns open top to bottom inside the bar), and the board's height.
            LINE19 = """(sel) => { const root = document.querySelector(sel); if (!root) return null;
              const board = root.querySelector('.st-board'), box = board && board.querySelector('.skribl-inline');
              const line = root.querySelector('.skribl-inline-line'); if (!board || !line) return { board: !!board, line: !!line };
              const b = board.getBoundingClientRect(), l = line.getBoundingClientRect();
              const seen = (s) => { const e = line.querySelector(s); if (!e || !e.getClientRects().length) return false;
                const r = e.getBoundingClientRect(), hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
                return !!hit && (e === hit || e.contains(hit)); };
              // ITS SITTINGS, read at their own places (section 13's way): where each began, as a share of the replay
              // (the tile's `told.begins` over the player's own length), a column open top to bottom; inside each, the
              // line painted (the quiet one's own canvas, 16px wider than the line at each end: lib/ownink.js).
              const cv = line.querySelector('.own-hand'), p = box && SkriblInline.players().find(x => x.el === box);
              let told = {}; try { told = JSON.parse(root.closest('[data-told]') ? root.closest('[data-told]').getAttribute('data-told') : '{}') || {}; } catch (e) {}
              let gaps = null;
              if (cv && cv.width && p && p.state().totalMs && Array.isArray(told.begins)) {
                const x = cv.getContext('2d'), k = cv.width / cv.getBoundingClientRect().width, W = cv.width / k - 32, H = cv.height, fr = told.begins.map(v => v / p.state().totalMs);
                const col = (f) => { const d = x.getImageData(Math.round((16 + f * W) * k), 0, 1, H).data;
                  let a = 0; for (let i = 3; i < d.length; i += 4) a = Math.max(a, d[i]); return a; };
                const cuts = [0].concat(fr, [1]);
                gaps = { fr: fr.map(f => +f.toFixed(3)), open: fr.map(col), inside: cuts.slice(1).map((f, i) => col((cuts[i] + f) / 2)) }; }
              return { inBoard: board.contains(line), under: +(l.top - b.bottom).toFixed(1), width: [+b.width.toFixed(1), +l.width.toFixed(1)],
                       on: line.classList.contains('is-on'), waiting: line.classList.contains('is-waiting'),
                       scrub: seen('.own-line') || line.classList.contains('is-resting') && !!line.querySelector('.own-made').textContent, full: seen('.skribl-inline-full'), mute: !!line.querySelector('.own-sound'),
                       gaps, boardH: +b.height.toFixed(1), corner: box && box.getAttribute('data-skribl-full') }; }"""
            seen19 = {}
            ctx, pg = browser_as(b, ivy, "desk", "light")
            try:
                studio(pg)
                seen19["rest"] = pg.evaluate(LINE19, "[data-studio-easel]")
                pg.click("[data-studio-easel] .skribl-inline")
                pg.wait_for_timeout(1600)
                seen19["easel"] = pg.evaluate(LINE19, "[data-studio-easel]")
                # FULL SCREEN, AND BACK: the box goes into a stage of its own, which fills the board as the box did
                browsing.full_ready(pg)
                pg.click("[data-studio-easel] .skribl-inline-full")
                pg.wait_for_timeout(900)
                seen19["full"] = pg.evaluate("""() => { const st = document.querySelector('[data-studio-easel] .skribl-post-stage');
                  const r = st && st.getBoundingClientRect();
                  return { stage: !!st, cover: !!r && r.width >= innerWidth - 2 && r.height >= innerHeight - 2,
                           corner: (document.querySelector('.fb-who, .full-who, [data-full-who]') || {}).textContent || null }; }""")
                # out, the way a person leaves it: the band's Leave (Escape is the browser's own, and a headless
                # one keeps its full screen up)
                pg.mouse.move(640, 400)
                pg.mouse.move(660, 420)
                pg.click("[data-studio-easel] .skribl-post-stage .player-btn.full-exit")
                pg.wait_for_timeout(900)
                seen19["back"] = pg.evaluate("""() => { const board = document.querySelector('[data-studio-easel] .st-board');
                  const box = board && board.querySelector('.skribl-inline'), b = board && board.getBoundingClientRect(), r = box && box.getBoundingClientRect();
                  return { inBoard: !!box, fill: !!(b && r) && Math.abs(b.width - r.width) <= 1 && Math.abs(b.height - r.height) <= 1,
                           boardH: b ? +b.height.toFixed(1) : null }; }""")
                # A PIECE FROM THE WALL, put on the easel: its own line, its full screen's corner its name
                pg.click(f'[data-studio-works] a.st-work[data-draft="{older}"]')
                pg.wait_for_timeout(2600)
                seen19["picked"] = pg.evaluate(LINE19, "[data-studio-easel]")
            except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                seen19["stopped"] = str(exc).splitlines()[0][:160]
            close_ctx(ctx, pg)
            # ON A PHONE: the piece grows into the sheet and plays there, its line under it
            ctx, pg = browser_as(b, ivy, "phone", "light")
            try:
                studio(pg)
                pg.locator(f'[data-studio-works] a.st-work[data-draft="{older}"]').scroll_into_view_if_needed()
                pg.click(f'[data-studio-works] a.st-work[data-draft="{older}"]')
                pg.wait_for_timeout(2600)
                seen19["phone"] = pg.evaluate(LINE19, ".st-view-panel")
            except Exception as exc:  # noqa: BLE001
                seen19["stopped_phone"] = str(exc).splitlines()[0][:160]
            close_ctx(ctx, pg)
            # PICTURES FOR A PERSON TO LOOK AT (STUDIO_SHOTS=<folder>): the easel playing with its line, a desk and a
            # phone, light and dark. Nothing here is checked; it only photographs what the rows above read.
            shots = os.environ.get("STUDIO_SHOTS", "")
            if shots:
                for screen in ("desk", "phone"):
                    for scheme in ("light", "dark"):
                        ctx, pg = browser_as(b, ivy, screen, scheme)
                        try:
                            studio(pg)
                            pg.click("[data-studio-easel] .skribl-inline")
                            pg.wait_for_timeout(2200)
                            pg.screenshot(path=os.path.join(shots, f"studio-line-{screen}-{scheme}.png"))
                        except Exception as exc:  # noqa: BLE001 -- a picture not taken is said, never a red row
                            print(f"  (no picture for {screen} {scheme}: {str(exc).splitlines()[0][:120]})")
                        close_ctx(ctx, pg)
            r19, e19, f19, k19, p19, ph = (seen19.get(k) or {} for k in ("rest", "easel", "full", "back", "picked", "phone"))
            out_of_clip = lambda s: (s.get("inBoard") is False and s.get("under") is not None and 0 <= s["under"] <= 24
                                     and abs(s["width"][0] - s["width"][1]) <= 1)
            check("the easel's piece in progress waits with a released piece's line, out of sight until it plays, and once"
                  " played the line opens under its board (out of the board's clip, at its width): the scrubber, mute and"
                  " full screen painted there, the board as tall as it was",
                  r19.get("waiting") is True and e19.get("on") is True and e19.get("waiting") is False and out_of_clip(e19)
                  and e19.get("scrub") and e19.get("full") and e19.get("mute") and e19.get("boardH") == r19.get("boardH"),
                  json.dumps({k: seen19.get(k) for k in ("rest", "easel", "stopped")})[:700])
            g19 = e19.get("gaps") or {}
            check("...its scrubber shows its three sittings as three chapters: at the two places a sitting began, the"
                  " strip open top to bottom; inside each sitting, painted",
                  len(g19.get("open") or []) == 2 and all(a == 0 for a in g19["open"])
                  and len(g19.get("inside") or []) == 3 and all(a > 0 for a in g19["inside"]), json.dumps(g19))
            check("...full screen opens around it, its corner its name and yours, and its Leave gives it back filling its board",
                  f19.get("stage") and f19.get("cover") and k19.get("inBoard") and k19.get("fill")
                  and k19.get("boardH") == e19.get("boardH")
                  and json.loads(e19.get("corner") or "{}").get("title") == f"Three sittings {tag19}",
                  json.dumps({"full": f19, "back": k19, "corner": e19.get("corner")})[:500])
            check("...and a piece put on the easel from the wall wears it too, its corner its own name; on a phone, in the"
                  " sheet, under its board",
                  p19.get("on") is True and out_of_clip(p19) and p19.get("full")
                  and json.loads(p19.get("corner") or "{}").get("title") == f"An older one {tag19}"
                  and ph.get("on") is True and out_of_clip(ph) and ph.get("scrub"),
                  json.dumps({"picked": p19, "phone": ph, "stopped": seen19.get("stopped_phone")})[:700])
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(19, exc)

    # ------------------------------------------------------------------ 20
    if part(20, "the room left: \"92 of 100 drafts\" from ten short of the limit; at it, what makes room (M4)"):
        try:
            # M4, the owner's "Yes", Dec 19: quiet at the heading's end from ten short of the limit (100, as on the
            # site), at it one line under the heading, a deletion said at once; a save past it in the Studio's words.
            tag20 = secrets.token_hex(3)
            rhea = member(b, "rhea", "Rhea Moss")
            tiny = thumb_of((124, 92, 255), (120, 90))
            made20 = []

            def fill20(n):
                while len(made20) < n:
                    k = len(made20)
                    made20.append(save_draft(rhea, "pad", f"Piece {k} {tag20}", drawing(seed=k, n=6), tiny))
            # WHAT IS SAID, AS PAINTED: the count in the heading that shows, where it sits on that heading's line (its
            # right end, its baseline: each one's words' box less its face's descent at its size, the face measured by
            # a canvas; within a quarter of a pixel, as centring it instead puts it 0.7px off), in what ink against the
            # page's secondary ink, and the full line under the heading.
            ROOM20 = r"""() => {
              const box = e => e.getBoundingClientRect();
              const words = n => { const r = document.createRange(); r.selectNodeContents(n); return r.getBoundingClientRect(); };
              const painted = e => { if (!e || !e.getClientRects().length) return false; const r = box(e);
                const at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!at && (at === e || e.contains(at)); };
              const rooms = [...document.querySelectorAll('[data-studio-room]')], one = rooms.find(e => e.getClientRects().length);
              const heads = [...document.querySelectorAll('.st-page h2.st-h')].filter(h => h.getClientRects().length);
              const h = one ? one.closest('h2') : heads[0], full = document.querySelector('[data-studio-full]');
              const grid = document.querySelector('[data-studio-works]');
              const c = document.createElement('canvas').getContext('2d');
              const base = (n, el) => { const s = getComputedStyle(el); c.font = s.fontWeight + ' ' + s.fontSize + ' ' + s.fontFamily;
                return words(n).bottom - c.measureText('x').fontBoundingBoxDescent; };
              const probe = document.createElement('span'); probe.style.color = 'var(--ink-2)'; (h || document.body).appendChild(probe);
              const ink2 = getComputedStyle(probe).color; probe.remove();
              const s = one && getComputedStyle(one);
              return { rooms: rooms.length, shown: rooms.filter(e => e.getClientRects().length).length,
                       heads: heads.map(e => e.firstChild.textContent.trim()), headH: h ? box(h).height : null,
                       words: one ? one.textContent.trim() : null, painted: painted(one),
                       size: s && s.fontSize, weight: s && s.fontWeight, ink: s && s.color, ink2: ink2,
                       right: one ? box(h).right - box(one).right : null, gap: one ? box(one).left - words(h.firstChild).right : null,
                       inside: one ? box(one).top >= box(h).top - 0.5 && box(one).bottom <= box(h).bottom + 0.5 : null,
                       baseline: one ? base(h.firstChild, h) - base(one.lastChild, one) : null,
                       full: full ? { words: full.textContent.trim(), painted: painted(full), size: getComputedStyle(full).fontSize,
                                      ink: getComputedStyle(full).color,
                                      under: box(full).top >= box(h).bottom - 0.5 && (!grid || box(full).bottom <= box(grid).top + 0.5) } : null };
            }"""
            seen20 = {}

            def look20(key, screen, scheme, n_head=None):
                ctx, pg = browser_as(b, rhea, screen, scheme)
                try:
                    studio(pg, wait_player=False)
                    seen20[key] = pg.evaluate(ROOM20)
                    seen20[key]["contrast"] = pg.evaluate(READ, ".st-page .st-h.has-room, .st-page [data-studio-full]")
                    if n_head:
                        seen20[key]["named"] = pg.get_by_role("heading", name=n_head, exact=True).count()
                except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                    seen20[key] = {"stopped": str(exc).splitlines()[0][:160]}
                close_ctx(ctx, pg)
            def within(v, tol):
                return isinstance(v, (int, float)) and abs(v) <= tol
            fill20(89)
            look20("89", "phone", "light")
            fill20(92)
            look20("92", "phone", "light", "Also working on 92 of 100 drafts")
            look20("92 dark", "phone", "dark")
            look20("92 desk", "desk", "light", "Working on 92 of 100 drafts")
            a, n92, dk, dsk = seen20["89"], seen20["92"], seen20["92 dark"], seen20["92 desk"]
            check("below ninety, ten short of the limit, the Studio says nothing of how many: no count, no line",
                  a.get("rooms") == 0 and a.get("full") is None and (a.get("heads") or [])[:1] == ["Also working on"], json.dumps(a)[:300])
            check("at 92: \"92 of 100 drafts\", painted, at the right end of the heading that shows (\"Also working on\" on a"
                  " phone, \"Working on\" on a desk), on its baseline and its own line (the heading no taller), 15px 400 in"
                  " the page's secondary ink, 12px or more from the heading's words; the heading named \"Also working on 92"
                  " of 100 drafts\"",
                  n92.get("words") == "92 of 100 drafts" and n92.get("painted") and n92.get("shown") == 1 and n92.get("rooms") == 2
                  and (n92.get("heads") or [])[:1] == ["Also working on"] and within(n92.get("right"), 1) and within(n92.get("baseline"), 0.25)
                  and n92.get("inside") and abs((n92.get("headH") or 0) - (a.get("headH") or 99)) <= 0.5
                  and n92.get("size") == "15px" and n92.get("weight") == "400" and n92.get("ink") == n92.get("ink2")
                  and (n92.get("gap") or 0) >= 11.5 and n92.get("named") == 1
                  and dsk.get("words") == "92 of 100 drafts" and (dsk.get("heads") or [])[:1] == ["Working on"] and dsk.get("shown") == 1
                  and within(dsk.get("right"), 1) and within(dsk.get("baseline"), 0.25) and dsk.get("named") == 1,
                  json.dumps({"92": n92, "desk": dsk, "89 head": a.get("headH")})[:700])
            check("...and it reads at 4.5:1 or more on what is painted behind it, light and dark",
                  all(v.get("contrast", {}).get("read", 0) >= 1 and not v["contrast"].get("low") for v in (n92, dk))
                  and dk.get("ink") == dk.get("ink2"),
                  json.dumps({k: seen20[k].get("contrast") for k in ("92", "92 dark")}))
            fill20(100)
            look20("100", "phone", "light")
            look20("100 dark", "phone", "dark")
            f_, fd = seen20["100"], seen20["100 dark"]
            ffull, fdfull = f_.get("full") or {}, fd.get("full") or {}
            # A SAVE PAST IT, as the editors' Save sends one: refused, in the Studio's own words.
            ctx_ = rhea.ctx
            ctx_.request.get(BASE + "/api/skribls?limit=1")
            tok = next((c["value"] for c in ctx_.cookies(BASE) if c["name"] == "skribl_csrf"), "")
            r101 = ctx_.request.post(BASE + "/api/drafts", data=json.dumps({"kind": "pad", "title": f"One more {tag20}",
                                                                           "payload": drawing(seed=101, n=6), "thumbnail": tiny}),
                                     headers={"Content-Type": "application/json", "X-Skribl-CSRF": tok})
            said101 = (r101.json() or {}).get("error") if r101.status != 200 else None
            check("at 100: \"100 of 100 drafts\", and under the heading, above the pieces, \"Your Studio is full. Release a"
                  " piece, or delete one, to make room for the next.\", painted, 15px, in the same ink, light and dark",
                  f_.get("words") == "100 of 100 drafts" and ffull.get("words") == "Your Studio is full. Release a piece, or"
                  " delete one, to make room for the next." and ffull.get("painted") and ffull.get("under")
                  and ffull.get("size") == "15px" and ffull.get("ink") == f_.get("ink2") and fdfull.get("painted")
                  and not (f_.get("contrast") or {}).get("low") and not (fd.get("contrast") or {}).get("low")
                  and (fd.get("contrast") or {}).get("read", 0) >= 2,
                  json.dumps({"100": f_, "dark": fd})[:700])
            check("...and a save past it is refused (409) in the Studio's words: \"Your Studio is full. Release a piece, or"
                  " delete one, to make room for this one.\"",
                  r101.status == 409 and said101 == "Your Studio is full. Release a piece, or delete one, to make room for this one.",
                  f"{r101.status} {said101!r}")
            # A DELETION SAID AT ONCE: one piece deleted in the Studio (its ⋯, Delete, asked once), then from 90 one more.
            gone = {}
            ctx, pg = browser_as(b, rhea, "phone", "light")
            try:
                def delete_one():
                    sel = "[data-studio-works] .gal-cell:not(.st-work-easel) [data-work-menu]"
                    pg.evaluate("(s) => document.querySelector(s).scrollIntoView({ block: 'center' })", sel)
                    pg.wait_for_timeout(200)
                    pg.tap(sel)
                    pg.wait_for_timeout(600)
                    pg.tap("#studioWorkSheet [data-work-act=delete]")
                    pg.wait_for_timeout(300)
                    pg.tap("#studioWorkSheet [data-work-act=delete]")
                    pg.wait_for_timeout(1500)
                studio(pg, wait_player=False)
                delete_one()
                gone["99"] = pg.evaluate(ROOM20)
                pg.reload(wait_until="load")
                pg.wait_for_timeout(700)
                gone["99 again"] = pg.evaluate(ROOM20)
                # Nine more let go another way (Skribl's own address), the easel's piece kept: 90 left.
                left = [d for (d,) in db("select public_id from skribl_drafts where user_id = (select user_id from"
                                         " skribl_drafts where public_id = ?)", (made20[-1],)) if d != made20[-1]]
                for d in left[:9]:
                    rhea.ctx.request.delete(BASE + f"/api/drafts/{d}", headers={"X-Skribl-CSRF": tok})
                gone["left"] = db("select count(*) from skribl_drafts where user_id = (select user_id from skribl_drafts"
                                  " where public_id = ?)", (made20[-1],))[0][0]
                pg.reload(wait_until="load")
                pg.wait_for_timeout(700)
                gone["90"] = pg.evaluate(ROOM20)
                delete_one()
                gone["89"] = pg.evaluate(ROOM20)
            except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                gone["stopped"] = str(exc).splitlines()[0][:160]
            close_ctx(ctx, pg)
            g99, g99b, g90, g89 = (gone.get(k) or {} for k in ("99", "99 again", "90", "89"))
            check("a piece deleted in the Studio is said at once: at 100, deleted, \"99 of 100 drafts\" and the full line gone,"
                  " as the page says after a reload; from 90, one more and the count is gone too (the heading as it was)",
                  g99.get("words") == "99 of 100 drafts" and g99.get("full") is None and g99b.get("words") == "99 of 100 drafts"
                  and g99b.get("full") is None and g90.get("words") == "90 of 100 drafts" and g89.get("rooms") == 0
                  and (g89.get("heads") or [])[:1] == ["Also working on"] and abs((g89.get("headH") or 0) - (a.get("headH") or 99)) <= 0.5,
                  json.dumps({k: (gone.get(k) or {}).get("words") if isinstance(gone.get(k), dict) else gone.get(k)
                              for k in gone})[:500])
        except Exception as exc:  # noqa: BLE001
            stopped(20, exc)

    # ------------------------------------------------------------------ 21
    if part(21, "Flip keeps its sittings: in the editor and its draft, on its tile and the easel, on its pill; never posted (M4)"):
        try:
            # M4, the owner's "Yes", Dec 19: Flip keeps its sittings as the Pad does, by the Pad's own half hour; said on
            # its tile ("3 sittings · 3 pages"), the easel and its pill ("3 pages, over 3 weeks"); no breaks on its strip.
            sys.path.insert(0, str(ROOT))
            from skribl.validation import _payload_sittings
            tag21 = secrets.token_hex(3)
            DAY = 86400000
            T0 = int(time.time() * 1000) - 30 * DAY
            # THE EDITOR KEEPS THEM: a line, then (its sitting moved half an hour and more into the past) two more.
            ed = {}
            ctx, pg = browser_as(b, None, "desk", "light")
            try:
                pg.goto(BASE + "/flip")
                pg.wait_for_function("() => typeof serializeFlip === 'function' && !!document.getElementById('pad')", timeout=20000)
                pg.wait_for_timeout(600)
                pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide && window.SkriblHints.hide()")
                box = pg.locator("#pad").bounding_box()

                def line21(y):
                    pg.mouse.move(box["x"] + box["width"] * 0.3, box["y"] + box["height"] * y)
                    pg.mouse.down()
                    for k in range(1, 12):
                        pg.mouse.move(box["x"] + box["width"] * (0.3 + 0.03 * k), box["y"] + box["height"] * y + (k % 3) * 3)
                        pg.wait_for_timeout(16)
                    pg.mouse.up()
                    pg.wait_for_timeout(200)
                TAKES = "() => JSON.parse(JSON.stringify(flipTakes))"
                ed["before"] = pg.evaluate(TAKES)
                line21(0.3)
                ed["one"] = pg.evaluate("() => ({ now: Date.now(), takes: JSON.parse(JSON.stringify(flipTakes)) })")
                pg.evaluate("() => { flipTakes[0].at -= 31 * 60000 + 5000; flipTakes[0].end -= 31 * 60000; }")
                line21(0.5)
                line21(0.7)
                ed["two"] = pg.evaluate("() => ({ now: Date.now(), takes: JSON.parse(JSON.stringify(flipTakes)),"
                                        " doc: serializeFlip({ recipes: true }).takes })")
                pg.wait_for_timeout(1700)   # the autosave's quiet (scheduleSave)
                ed["slot"] = pg.evaluate("() => { try { const s = JSON.parse(localStorage.getItem('skribl_flip_autosave_v1') || 'null');"
                                         " return s && s.takes; } catch (e) { return 'unread'; } }")
                pg.reload(wait_until="load")
                pg.wait_for_function("() => typeof serializeFlip === 'function' && frames.some(f => f.strokes.length)", timeout=20000)
                pg.wait_for_timeout(1700)   # past the restore's own save
                ed["back"] = pg.evaluate(TAKES)
                pg.evaluate("() => play()")
                pg.wait_for_timeout(700)
                pg.evaluate("() => stop()")
                pg.wait_for_timeout(300)
                ed["played"] = pg.evaluate(TAKES)
                pg.evaluate("() => clearAllPages()")
                ed["cleared"] = pg.evaluate(TAKES)
                pg.evaluate("() => restoreClear()")
                ed["undone"] = pg.evaluate(TAKES)
                # A FLIP BEGUN BEFORE ITS TAKES WERE KEPT: this one, its takes left out, opened as a draft is.
                pg.evaluate("() => { const d = serializeFlip({ recipes: true }); delete d.takes; window.__old = JSON.stringify(d);"
                            " applyFlipDraftObject(JSON.parse(window.__old)); }")
                pg.wait_for_timeout(1700)   # past the load's own save
                ed["old"] = pg.evaluate("() => ({ takes: JSON.parse(JSON.stringify(flipTakes)), doc: serializeFlip({ recipes: true }).takes || null })")
                # Cleared and its Undo straight after (a line drawn first would spend the Undo): as it was.
                pg.evaluate("() => { clearAllPages(); restoreClear(); }")
                ed["old back"] = pg.evaluate(TAKES)
                line21(0.4)
                ed["old drawn"] = pg.evaluate("() => ({ now: Date.now(), takes: JSON.parse(JSON.stringify(flipTakes)),"
                                              " doc: serializeFlip({ recipes: true }).takes })")
                # ...and kept: saved and opened again, the work from before still first.
                pg.evaluate("() => applyFlipDraftObject(JSON.parse(JSON.stringify(serializeFlip({ recipes: true }))))")
                pg.wait_for_timeout(300)
                ed["old again"] = pg.evaluate(TAKES)
                # Opened once more as it was, then cleared, it is drawn new: a line, and only its own take.
                pg.evaluate("() => { applyFlipDraftObject(JSON.parse(window.__old)); clearAllPages(); }")
                line21(0.4)
                ed["old cleared"] = pg.evaluate(TAKES)
            except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                ed["stopped"] = str(exc).splitlines()[0][:160]
            close_ctx(ctx, pg)
            one, two = (ed.get("one") or {}).get("takes") or [], (ed.get("two") or {}).get("takes") or []
            check("Flip keeps when it was worked on: none before a line, one take at the first line (now), and a line more"
                  " than half an hour after the last is a new one while the next, straight after, joins it; in the drawing"
                  " and in its autosave",
                  ed.get("before") == [] and len(one) == 1 and abs(ed["one"]["now"] - one[0]["at"]) < 120000
                  and one[0]["end"] >= one[0]["at"] and len(two) == 2 and abs(ed["two"]["now"] - two[1]["at"]) < 120000
                  and two[1]["end"] > two[1]["at"] and two[1]["at"] - two[0]["end"] > 30 * 60000
                  and ed["two"].get("doc") == two and ed.get("slot") == two, json.dumps(ed)[:600])
            check("...opening it, playing it and looking are no sittings: reloaded, played and stopped, its takes as they"
                  " were; Clear all pages starts over with none, and its Undo brings them back",
                  ed.get("back") == two and ed.get("played") == two and ed.get("cleared") == [] and ed.get("undone") == two,
                  json.dumps({k: ed.get(k) for k in ("back", "played", "cleared", "undone", "stopped")})[:500])
            old, od = ed.get("old") or {}, ed.get("old drawn") or {}
            ok_ = od.get("takes") or []
            oc_ = ed.get("old cleared") or []
            check("...and a Flip begun before its takes were kept (lines, and no takes) gets none for being opened; the"
                  " first line after puts the work from before first, {at: 0, end: 0}, its day unknown, then its own, and"
                  " opened again it is still first; cleared, it is drawn new (one take of its own), and Undo brings it"
                  " back as it was",
                  old.get("takes") == [] and old.get("doc") is None and len(ok_) == 2 and ok_[0] == {"at": 0, "end": 0}
                  and abs(od["now"] - ok_[1]["at"]) < 120000 and ok_[1]["end"] >= ok_[1]["at"] and od.get("doc") == ok_
                  and ed.get("old again") == ok_ and len(oc_) == 1 and oc_[0]["at"] > 0 and ed.get("old back") == [],
                  json.dumps({k: ed.get(k) for k in ("old", "old cleared", "old back", "old drawn", "old again", "stopped")})[:600])
            # COUNTED AS THE PAD'S ARE, by the same half hour, from stretches in any order; none where nothing is drawn.
            three = [{"at": T0, "end": T0 + 60000}, {"at": T0 + 10 * DAY, "end": T0 + 10 * DAY + 90000},
                     {"at": T0 + 21 * DAY, "end": T0 + 21 * DAY + 30000}]
            flip3 = drawing(seed=92, flip=True)
            near = [{"at": T0, "end": T0 + 1000}, {"at": T0 + 1000 + 30 * 60000, "end": T0 + 2000 + 30 * 60000}]
            counted = {
                "three": _payload_sittings(dict(flip3, takes=three)),
                "shuffled": _payload_sittings(dict(flip3, takes=[three[2], {"at": True, "end": 5}, "x", three[0], three[1]])),
                "half an hour": _payload_sittings(dict(flip3, takes=near)),
                "nothing drawn": _payload_sittings(dict(flip3, frames=[{"strokes": [], "strokeGroups": []}] * 3, takes=three)),
                "one page": _payload_sittings(dict(drawing(seed=93), takes=three)),
                "before": _payload_sittings(dict(flip3, takes=[{"at": 0, "end": 0}] + three)),
                "before alone": _payload_sittings(dict(flip3, takes=[{"at": 0, "end": 0}])),
            }
            check("counted by the Pad's own rule: three stretches three weeks apart are 3 sittings over three weeks, in any"
                  " order and past anything that is not a stretch; half an hour apart is one; a Flip with nothing drawn has"
                  " none; a Flip of one page, posted as a replay, keeps its own; the work from before its takes were kept"
                  " one sitting more and no time, alone nothing; no places on its strip",
                  (counted["three"] or {}).get("sittings") == 3 and 21 * DAY <= counted["three"]["over"] < 22 * DAY
                  and counted["shuffled"] == counted["three"] and "begins" not in (counted["three"] or {"begins": 1})
                  and (counted["half an hour"] or {}).get("sittings") == 1 and counted["nothing drawn"] is None
                  and (counted["one page"] or {}).get("sittings") == 3
                  and counted["before"] == {"sittings": 4, "over": counted["three"]["over"]} and counted["before alone"] is None,
                  json.dumps(counted))
            # THE STUDIO SAYS THEM: Ola's Flip of three weeks on her easel; Pia's tile beside a Flip of one sitting.
            ola = member(b, "ola", "Ola Berg")
            pia = member(b, "pia", "Pia Holt")
            w21 = save_draft(ola, "flip", f"Waving {tag21}", dict(flip3, takes=three), thumb_of((124, 92, 255)))
            save_draft(pia, "flip", f"Waving {tag21}", dict(flip3, takes=three), thumb_of((124, 92, 255)))
            save_draft(pia, "flip", f"One go {tag21}", dict(drawing(seed=94, flip=True),
                                                            takes=[{"at": T0 + 25 * DAY, "end": T0 + 25 * DAY + 5000}]),
                       thumb_of((31, 27, 46)))
            ctx, pg = browser_as(b, ola, "phone", "light")
            studio(pg)
            g_ola = pg.evaluate(READ_STUDIO)
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, pia, "phone", "light")
            studio(pg)
            g_pia = pg.evaluate(READ_STUDIO)
            close_ctx(ctx, pg)
            e_ = g_ola.get("easel") or {}
            pe = g_pia.get("easel") or {}
            check("in the Studio: a Flip made over three weeks says \"Started just now · 3 sittings\" on the easel and its"
                  " pill \"3 pages, over 3 weeks\", and on a tile \"3 sittings · 3 pages\"; one of one sitting, on the easel,"
                  " \"Started just now · 1 sitting\" and \"3 pages\"",
                  e_.get("title") == f"Waving {tag21}" and e_.get("line") == "Started just now · 3 sittings"
                  and e_.get("pill") == "3 pages, over 3 weeks"
                  and [(t["title"], t["line"]) for t in g_pia["works"]] == [(f"Waving {tag21}", "3 sittings · 3 pages")]
                  and pe.get("title") == f"One go {tag21}" and pe.get("line") == "Started just now · 1 sitting"
                  and pe.get("pill") == "3 pages",
                  json.dumps({"ola easel": {k: e_.get(k) for k in ("title", "line", "pill")}, "pia easel":
                              {k: pe.get(k) for k in ("title", "line", "pill")}, "pia works": g_pia.get("works")})[:600])
            # TOO NARROW FOR THE WHOLE: a tall thin Flip of three weeks, alone on Quin's easel, keeps its pages, as a
            # Pad's keeps its time (inlineplayer.js fitSays), inside its drawing; its name still says it all.
            quin = member(b, "quin", "Quin Avery")
            save_draft(quin, "flip", f"Tall one {tag21}", dict(drawing(seed=95, flip=True, size=(200, 800)), takes=three),
                       thumb_of((124, 92, 255), (60, 240)))
            ctx, pg = browser_as(b, quin, "phone", "light")
            studio(pg)
            g_q = pg.evaluate(READ_STUDIO)
            q_name = pg.evaluate("() => { const b = document.getElementById('studioEasel'); return b && b.getAttribute('aria-label'); }")
            close_ctx(ctx, pg)
            qe = g_q.get("easel") or {}
            check("a Flip too narrow for \"3 pages, over 3 weeks\" says \"3 pages\", inside its drawing, as a Pad's keeps its"
                  " time; its name still says all of it",
                  qe.get("pill") == "3 pages" and qe.get("pillPainted") and (q_name or "").endswith(", 3 pages, over 3 weeks")
                  and (qe.get("w") or 999) < 200,
                  json.dumps({k: qe.get(k) for k in ("title", "pill", "pillPainted", "w", "h")} | {"name": q_name}))
            # POSTED BY FLIP'S OWN POST (Release, on the easel: the editor's own payload, never one built here), as the
            # holds once went missing from it (flip.js, "PER-PAGE HOLDS HAVE NEVER TRAVELLED WITH A POST"): the line
            # keeps the count and the span; the drawing holds no times.
            rel21 = {}
            ctx, pg = browser_as(b, ola, "phone", "light")
            try:
                studio(pg, wait_player=False)
                pg.tap("[data-studio-release]")
                pg.wait_for_url(lambda u: urllib.parse.urlsplit(u).path == "/flip", timeout=20000)
                pg.wait_for_function("(id) => !!window.SkriblSavedDrafts && SkriblSavedDrafts.current() === id"
                                     " && !!document.querySelector('.open #postSheet, #postSheet.open')", arg=w21, timeout=20000)
                rel21["takes"] = pg.evaluate("() => flipTakes.length")
                pg.tap("#postSubmitBtn")
                pg.wait_for_url(lambda u: urllib.parse.urlsplit(u).path.startswith("/p/"), timeout=30000)
                rel21["landed"] = urllib.parse.urlsplit(pg.url).path
            except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                rel21["stopped"] = str(exc).splitlines()[0][:160]
            close_ctx(ctx, pg)
            st21 = 200 if rel21.get("landed") else rel21
            post21 = (rel21.get("landed") or "").rsplit("/", 1)[-1] or None
            sk21 = db("select skribl_id from social_posts where public_id = ?", (post21 or "",))
            sk21 = sk21[0][0] if sk21 else None
            stored21 = db("select payload_json, line_json from skribl_posts where public_id = ?", (sk21 or "",))
            pay21, line21s = (stored21[0] if stored21 else ("", ""))
            fetched21 = (ola.ctx.request.get(BASE + f"/api/skribls/{sk21}").json() or {}) if sk21 else {}
            ctx, pg = browser_as(b, ola, "phone", "light")
            pg.goto(BASE + "/@ola")
            pg.wait_for_load_state("load")
            pg.wait_for_timeout(800)
            pill21 = pg.evaluate("(id) => { const e = document.querySelector('.post-card[data-post=\"' + id + '\"] .skribl-inline-play span');"
                                 " return e ? e.textContent.trim() : null; }", post21)
            close_ctx(ctx, pg)
            l21 = json.loads(line21s) if line21s else {}
            check("released by Flip's own Post, a Flip keeps how many sittings and over how long, and never when: its"
                  " line has sittings 3 and three weeks; the drawing stored and the drawing anybody can fetch hold no"
                  " takes; on a card its pill says \"3 pages, over 3 weeks\"",
                  st21 == 200 and l21.get("sittings") == 3 and 21 * DAY <= l21.get("over", 0) < 22 * DAY
                  and "takes" not in json.loads(pay21 or "{}") and '"takes"' not in json.dumps(fetched21)
                  and pill21 == "3 pages, over 3 weeks",
                  json.dumps({"released": rel21, "line": l21, "stored has takes": '"takes"' in (pay21 or ""),
                              "fetched has takes": '"takes"' in json.dumps(fetched21), "pill": pill21})[:600])
        except Exception as exc:  # noqa: BLE001
            stopped(21, exc)

    # ------------------------------------------------------------------ 22
    if part(22, "back to your Studio: your own posted drawing a draft again, the post gone; asked once (Dec 20)"):
        try:
            # THE OWNER, Dec 20, of their Kind Kitten: "Move it back as a draft", then "Yes" to the mock's A
            # (https://claude.ai/artifact/4DuUNDbGs1VKzYk1h4jzXf): the ⋯'s last line in its first card on your own
            # post with a drawing of yours, asked once; the drawing a draft again, its hearts and comments not
            # coming with it; the Studio, where it waits.
            tag22 = secrets.token_hex(3)
            nia, omar, pia = member(b, "nia", "Nia Holt"), member(b, "omar", "Omar Vale"), member(b, "pia_full", "Pia Lund")
            small22 = thumb_of((255, 111, 145), (120, 90))
            nc = nia.client()
            nc.get("/")
            kit_body = dict(drawing(seed=41), thumbnailSmall=small22)
            st_k, j_k = nc.post_json("/posts", {"art": True, "title": f"Kind Kitten {tag22}", "payload": kit_body})
            kit = j_k.get("post") if st_k == 200 and isinstance(j_k, dict) else None
            st_f, j_f = nc.post_json("/posts", {"art": True, "title": f"Flip piece {tag22}",
                                                       "payload": drawing(seed=42, flip=True)})
            flip22 = j_f.get("post") if st_f == 200 and isinstance(j_f, dict) else None
            words22 = post_words(nia, f"Words and a doodle {tag22}", 43)
            st_w, j_w = nc.post_json("/posts", {"words": f"Just words {tag22}"})
            only22 = j_w.get("post") if st_w == 200 and isinstance(j_w, dict) else None
            theirs22 = post_art(omar, f"Omar's art {tag22}", 44)
            back22 = post_words(nia, f"Her draw-back {tag22}", 45)
            _con = OWN.connect()
            _con.execute("update social_posts set is_drawback = true where public_id = ?", (back22,))
            _con.commit()
            _con.close()
            sk = dict(db("select public_id, skribl_id from social_posts where public_id in (?, ?)", (kit, flip22)))
            # Omar's heart on the Kind Kitten (an art post takes no new words): it does not come with it.
            oc = omar.client()
            oc.get(f"/p/{kit}")
            st_like, _ = oc.post_json(f"/p/{kit}/like", {"liked": True})
            check("(setup) Nia's Kind Kitten (art, with its own small picture), a Flip of hers, a post of words with a"
                  " drawing, one of words alone, a draw-back of hers; Omar's art, and his heart on her Kind Kitten",
                  all([kit, flip22, words22, only22, theirs22, back22]) and st_like == 200,
                  f"{[kit, flip22, words22, only22, theirs22, back22]} like {st_like}")

            ROWS22 = """() => { const s = document.getElementById('postSheet'); if (!s) return null;
              const cards = [...s.querySelectorAll(':scope .make-sheet > .post-acts')];
              return cards.map(c => [...c.querySelectorAll(':scope > .post-act')].filter(b => !b.hidden && b.getClientRects().length)
                .map(b => ((b.querySelector('b') || b.querySelector('span') || b).textContent || '').trim())); }"""

            def menu_of(who, pid):
                ctx, pg = browser_as(b, who, "phone", "light")
                pg.goto(BASE + f"/p/{pid}")
                pg.wait_for_timeout(700)
                pg.locator(".post-page .post-row [data-post-menu]").first.click()
                pg.wait_for_timeout(800)
                got = pg.evaluate(ROWS22)
                return ctx, pg, got
            seen = {}
            for name, who, pid in (("her art", nia, kit), ("her words and drawing", nia, words22),
                                   ("her words alone", nia, only22), ("her draw-back", nia, back22),
                                   ("his art", omar, kit), ("his own art, seen by her", nia, theirs22)):
                ctx, pg, got = menu_of(who, pid)
                seen[name] = got and got[0]
                close_ctx(ctx, pg)
            check("Back to your Studio is the last line of the first card of your own post's ⋯ where it has a drawing of"
                  " yours (art, or words with a drawing), and nowhere else: not on words alone, not on your draw-back"
                  " (it holds somebody else's lines too), not on anybody else's",
                  (seen["her art"] or [])[-1:] == ["Back to your Studio"]
                  and (seen["her words and drawing"] or [])[-1:] == ["Back to your Studio"]
                  and all("Back to your Studio" not in (seen[k] or ["?"]) for k in
                          ("her words alone", "her draw-back", "his art", "his own art, seen by her")),
                  json.dumps(seen))

            ctx, pg, _ = menu_of(nia, kit)
            pg.locator("#postSheet [data-act=studio]").click()
            pg.wait_for_timeout(800)
            ASK22 = """() => { const s = document.getElementById('studioSheet'); if (!s) return null;
              const tv = document.querySelector('.top-tv');
              return { open: !s.hidden && !!s.querySelector('.make-sheet').getClientRects().length,
                       title: s.querySelector('.make-title').textContent.trim(),
                       lede: s.querySelector('[data-studio-lede]').textContent.trim(),
                       buttons: [...s.querySelectorAll('.post-sheet-acts .btn')].map(x => [x.textContent.trim(),
                                 x.classList.contains('btn-primary'), x.classList.contains('btn-danger')]) }; }"""
            ask = pg.evaluate(ASK22)
            # The feed's name as the site says it in its top bar (BloobToob on trial, else Flows).
            hp = pg.context.new_page()
            hp.goto(BASE + "/")
            hp.wait_for_timeout(500)
            tv = hp.evaluate("() => { const t = document.querySelector('.top-tv'); return t ? t.getAttribute('aria-label') : null; }")
            hp.close()
            said = (f" leaves Home, {tv} and your page, and waits in your Studio as a draft until you release it."
                    " Its hearts, comments and reposts don’t come with it, and quotes of it will say it’s gone.")
            check("tapped, it asks once: \"Back to your Studio?\", naming the piece by its title (\"Kind Kitten … leaves"
                  " Home, BloobToob and your page, and waits in your Studio as a draft until you release it. Its hearts,"
                  " comments and reposts don’t come with it, and quotes of it will say it’s gone.\"), Keep it here, and Move it back in an action's purple, not Delete's red",
                  ask and ask["open"] and ask["title"] == "Back to your Studio?"
                  and ask["lede"] == f"Kind Kitten {tag22}" + said
                  and ask["buttons"] == [["Keep it here", False, False], ["Move it back", True, False]],
                  json.dumps(ask))
            pg.locator("#studioSheet .post-sheet-acts [data-make-close]").click()
            pg.wait_for_timeout(700)
            kept = pg.evaluate("() => document.getElementById('studioSheet').hidden")
            close_ctx(ctx, pg)
            ctx, pg, _ = menu_of(nia, words22)
            pg.locator("#postSheet [data-act=studio]").click()
            pg.wait_for_timeout(800)
            it = pg.evaluate(ASK22)
            close_ctx(ctx, pg)
            check("Keep it here puts it away and nothing changes; a post with no title is \"It\" (\"It leaves Home, …\")",
                  kept and db("select count(*) from social_posts where public_id = ?", (kit,)) == [(1,)]
                  and it and it["lede"] == "It" + said, f"kept {kept}; {it and it['lede']!r}")

            ctx, pg, _ = menu_of(nia, kit)
            pg.locator("#postSheet [data-act=studio]").click()
            pg.wait_for_timeout(800)
            try:
                with pg.expect_navigation(timeout=20000):
                    pg.locator("#studioSheet [data-studio-now]").click()
                pg.wait_for_timeout(1200)
            except Exception:  # noqa: BLE001 -- not landing is the row's red
                pass
            landed = urllib.parse.urlparse(pg.url).path
            easel = pg.evaluate("() => { const t = document.getElementById('stEaselTitle');"
                                " return t ? t.textContent.trim() : (document.body.innerText.includes(%s) ? 'listed' : null); }"
                                % json.dumps(f"Kind Kitten {tag22}"))
            close_ctx(ctx, pg)
            draft = db("select title, kind, payload_json, thumbnail from skribl_drafts where title = ?", (f"Kind Kitten {tag22}",))
            pl = json.loads(draft[0][2]) if draft else {}
            check("Move it back lands in the Studio, where it waits: a draft of hers again, its title, the Pad's, the"
                  " drawing whole (every stroke), its own small picture as the draft's",
                  landed.endswith("/studio") and easel in (f"Kind Kitten {tag22}", "listed") and len(draft) == 1
                  and draft[0][1] == "pad" and len(pl.get("frames", [{}])[0].get("strokes", [])) == 40
                  and draft[0][3] == small22,
                  f"landed {landed}; easel {easel!r}; drafts {[(d[0], d[1], d[3] == small22) for d in draft]}")
            check("...and the post is gone as Delete takes it: its row, its drawing and Omar's heart",
                  db("select count(*) from social_posts where public_id = ?", (kit,)) == [(0,)]
                  and db("select count(*) from skribl_posts where public_id = ?", (sk.get(kit),)) == [(0,)]
                  and db("select count(*) from social_likes l join social_people p on p.id = l.person_id"
                         " where p.handle_key = 'omar'") == [(0,)],
                  str(db("select count(*) from social_posts where public_id = ?", (kit,))))

            st_fl, j_fl = nc.post_json(f"/p/{flip22}/studio", {})
            fd = db("select kind, payload_json from skribl_drafts where title = ?", (f"Flip piece {tag22}",))
            check("a Flip goes back as a Flip: a draft that opens in Flip, its three pages",
                  st_fl == 200 and isinstance(j_fl, dict) and j_fl.get("ok") and len(fd) == 1 and fd[0][0] == "flip"
                  and len(json.loads(fd[0][1]).get("frames", [])) == 3, f"{st_fl} {j_fl} {[f[0] for f in fd]}")

            nc.get("/")
            st_th, _ = nc.post_json(f"/p/{theirs22}/studio", {})
            st_db, _ = nc.post_json(f"/p/{back22}/studio", {})
            st_ow, _ = nc.post_json(f"/p/{only22}/studio", {})
            stale = Client(cookies=nia.ctx.cookies(BASE), xff=nia.xff)
            stale.token = "stale"
            st_st, _ = stale.post_json(f"/p/{words22}/studio", {})
            check("never anybody else's (404), never your draw-back (404), never words alone (404), never without the"
                  " page's token (403): each post stays, and no draft is made",
                  (st_th, st_db, st_ow, st_st) == (404, 404, 404, 403)
                  and db("select count(*) from social_posts where public_id in (?, ?, ?, ?)",
                         (theirs22, back22, only22, words22)) == [(4,)]
                  and db("select count(*) from skribl_drafts where title in (?, ?, ?)",
                         (f"Omar's art {tag22}", f"Her draw-back {tag22}", f"Words and a doodle {tag22}")) == [(0,)],
                  f"theirs {st_th}, draw-back {st_db}, words alone {st_ow}, stale {st_st}")

            # A STUDIO WITH NO ROOM: the drafts' own words, and the post stays.
            pc = pia.client()
            pc.get("/")
            st_p, j_p = pc.post_json("/posts", {"art": True, "title": f"Pia's piece {tag22}", "payload": drawing(seed=46)})
            pias = j_p.get("post") if st_p == 200 and isinstance(j_p, dict) else None
            # Every draft of hers counted (somebody of this section's own, so no other section's drafts are hers).
            pid22 = db("select public_id from social_people where handle_key = 'pia_full'")[0][0]
            have22 = db("select count(*) from skribl_drafts where user_id = ?", (pid22,))[0][0]
            for k in range(max(0, 100 - have22)):
                save_draft(pia, "pad", f"Pia {k} {tag22}", drawing(seed=k, n=6), None)
            n_pia = db("select count(*) from skribl_drafts where user_id = ?", (pid22,))[0][0]
            ctx, pg, _ = menu_of(pia, pias)
            pg.locator("#postSheet [data-act=studio]").click()
            pg.wait_for_timeout(800)
            pg.locator("#studioSheet [data-studio-now]").click()
            pg.wait_for_timeout(1500)
            full = pg.evaluate("() => { const s = document.querySelector('[data-studio-say]'); return s && !s.hidden ? s.textContent.trim() : null; }")
            at22 = urllib.parse.urlparse(pg.url).path
            close_ctx(ctx, pg)
            check("with a Studio already holding all it can (100 drafts), the sheet says so in the drafts' own words and"
                  " the post stays where it is",
                  n_pia == 100 and full == "Your Studio is full. Release a piece, or delete one, to make room for this one."
                  and at22.endswith(f"/p/{pias}")
                  and db("select count(*) from social_posts where public_id = ?", (pias,)) == [(1,)],
                  f"drafts {n_pia}; said {full!r}; at {at22}")
        except Exception as exc:  # noqa: BLE001
            stopped(22, exc)

    if part(23, "Saved means saved in the Studio: Done keeps the piece there, one piece and never a copy (Dec 24)"):
        try:
            # THE OWNER'S YES, Dec 24 ("I like all your ideas"), to A on the page "Blooby, walked": "a piece drawn from
            # the Studio saves itself into the Studio, at the moment it says Saved." Walked that morning: the Studio,
            # Draw, a line, Done, "Saved. Play to watch it, or Keep drawing to add more", back: the Studio empty.
            # lib/savedrafts.js keepSelf, asked by the Pad as Done says Saved (app.js endRecordingTake).
            SAVED = "Saved. Play to watch it, or Keep drawing to add more"
            # THE PAD CAN BE DRAWN ON ONCE ITS PEN'S OWN FILE HAS COME, and that is after the boot mark (app.js raises it; editor_draw.js is
            # four files on): on a slow line half a second later, and a line drawn in it was no line (main red after #1646, one lane; made to
            # happen here with the network at 700 ms). So it waits for the page whole, as 26 and 27 do; and so do 24 and 25.
            READY23 = "() => document.readyState === 'complete' && !!(window.__skriblBoot && window.__skriblBoot.pad) && !!window.SkriblSavedDrafts && typeof strokes !== 'undefined'"
            LANDED = "() => !window.SkriblSavedDrafts.keeping()"
            TOAST = "() => [...document.querySelectorAll('.toast, #toast')].filter(e => e.getClientRects().length).map(e => e.innerText.trim())"
            ASKED = "() => { const a = document.querySelector('.sdrafts-ask'); return !!a && !a.hidden; }"

            def pad23(pg, points=None):
                """The Pad ready (and, with `points`, its drawing back on the canvas)."""
                pg.wait_for_function(READY23, timeout=30000)
                if points is not None:
                    pg.wait_for_function("(n) => strokes.length === n", arg=points, timeout=15000)
                pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")

            def line23(pg, y, done=True, landed=True):
                """A line across the Pad at `y` of its height with a real pointer; Done, and its keeping landed."""
                # THE CANVAS WHERE IT WILL STAY, AND PAINTED THERE, before the pen goes down: for a few frames after
                # New it is laid out again, and a press in them lands on the page behind it (under a tenth of a
                # second, less than a finger takes from the menu; this row's pen is quicker than a finger).
                pg.wait_for_function("""() => { const c = document.getElementById('canvas'), r = c.getBoundingClientRect();
                  const k = [r.left, r.top, r.width, r.height].join(), still = window.__box23 === k; window.__box23 = k;
                  return still && r.width > 50 && document.elementFromPoint(r.left + r.width * 0.2, r.top + r.height * 0.5) === c; }""", timeout=10000)
                box = pg.eval_on_selector("#canvas", "c => { const r = c.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; }")
                pg.mouse.move(box["x"] + box["w"] * 0.2, box["y"] + box["h"] * y)
                pg.mouse.down()
                for i in range(1, 15):
                    pg.mouse.move(box["x"] + box["w"] * (0.2 + i * 0.04), box["y"] + box["h"] * y + (i % 3) * 3)
                    pg.wait_for_timeout(16)
                pg.mouse.up()
                pg.wait_for_function("() => typeof recording !== 'undefined' && recording && !document.body.classList.contains('stroking')", timeout=5000)
                if done:
                    pg.click("#recordBtn")
                    if landed:
                        pg.wait_for_function(LANDED, timeout=15000)
                return pg.evaluate("() => strokes.length")

            def more23(pg):
                """Keep drawing: the next take begun."""
                pg.wait_for_selector("#addTakePill:not([hidden])", timeout=10000)
                pg.click("#addTakePill")
                pg.wait_for_function("() => typeof recording !== 'undefined' && recording", timeout=5000)

            def pieces23(who):
                """Their drafts as the server has them, newest saved first: [id, title, points, updatedAt]."""
                items = who.ctx.request.get(BASE + "/api/drafts").json().get("items", [])
                out = []
                for d in items:
                    j = who.ctx.request.get(BASE + "/api/drafts/" + d["id"]).json()
                    out.append([d["id"], d["title"], len(((j.get("payload") or {}).get("frames") or [{}])[0].get("strokes") or []), d.get("updatedAt")])
                return out

            tess = member(b, "tess", "Tess Rowan")
            ctx, pg = browser_as(b, tess, "phone", "light")
            w = {}
            studio(pg, wait_player=False)
            w["empty"] = len(pieces23(tess))
            pg.click(".st-ways a.make-door >> nth=0")
            pad23(pg)
            n1 = line23(pg, 0.3)
            w["toast"] = pg.evaluate(TOAST)
            one = pieces23(tess)
            w["one"] = [[d[1], d[2]] for d in one]
            w["arrow"] = pg.evaluate("() => { const b = document.getElementById('editorBackBtn'); return !!(b && b.getClientRects().length); }")
            pg.click("#editorBackBtn")
            pg.wait_for_url(re.compile(r"/studio(\?|$)"), timeout=10000)
            studio(pg)
            g1 = pg.evaluate(READ_STUDIO)
            e1 = g1.get("easel") or {}
            check("the Studio, Draw, a line, Done: it says \"Saved. Play to watch it, or Keep drawing to add more\", and the"
                  " piece is in the Studio, its lines whole; the arrow, and it stands on the easel under its own name",
                  w["empty"] == 0 and w["toast"] == [SAVED] and len(one) == 1 and one[0][2] == n1 and n1 > 5 and w["arrow"]
                  and e1.get("title") == one[0][1] and bool(one[0][1]),
                  json.dumps({"seen": w, "points": n1, "easel": {k: e1.get(k) for k in ("title", "line")}})[:500])

            # ONE PIECE, NOT A COPY: Draw again (the page has forgotten which draft its canvas was), Keep drawing, Done.
            pg.click(".st-ways a.make-door >> nth=0")
            pad23(pg, n1)
            forgot = pg.evaluate("() => SkriblSavedDrafts.current()")
            more23(pg)
            n2 = line23(pg, 0.45)
            two = pieces23(tess)
            named = pg.evaluate("() => (document.getElementById('skriblName') || {}).value")
            check("...Draw again from the Studio and it is back on the canvas; Keep drawing, a line, Done: the same piece,"
                  " further along, and still the only one (a copy of it was a second piece of the same name); its name"
                  " is in the Pad's name tab, as a draft opened brings its own",
                  forgot is None and len(two) == 1 and two[0][0] == one[0][0] and two[0][2] == n2 > n1 and two[0][1] == one[0][1]
                  and named == one[0][1],
                  json.dumps({"the page remembered": forgot, "pieces": [[d[0] == one[0][0], d[1], d[2]] for d in two], "canvas": n2, "name tab": named}))

            # THE MENU'S SAVE STILL ASKS A NAME, of a piece that only ever kept itself.
            pg.evaluate("() => { SkriblSavedDrafts.saveAsking(); }")
            try:
                pg.wait_for_function("() => { const s = document.getElementById('nameShell'); return !!s && s.classList.contains('open'); }", timeout=4000)
                asks = True
            except Exception:  # noqa: BLE001 -- the box that never opened is the row's red
                asks = False
            pg.press("#skriblName", "Escape")      # (the box's own key: backed out of, nothing saved)
            pg.wait_for_function("() => { const s = document.getElementById('nameShell'); return !s || !s.classList.contains('open'); }", timeout=4000)
            check("...and the menu's Save still asks its name the first time (a piece that only ever kept itself has not been"
                  " asked); backed out of, it is as it was",
                  asks and [d[:3] for d in pieces23(tess)] == [d[:3] for d in two], json.dumps({"asked": asks}))

            # LEFT IN THE MIDDLE OF A TAKE, THEN OPENED AGAIN FROM THE STUDIO: no question, the canvas stays, the Studio has it.
            more23(pg)
            n3 = line23(pg, 0.6, done=False)
            pg.goto(BASE + "/studio")
            studio(pg)
            keep_href = pg.evaluate("() => { const a = document.querySelector('[data-studio-easel] .st-acts a'); return a && a.getAttribute('href'); }")
            pg.click("[data-studio-easel] .st-acts a")
            pad23(pg, n3)
            # (whichever comes: the draft taken up and kept, or the question this row is red for)
            pg.wait_for_function("() => (SkriblSavedDrafts.current() && !SkriblSavedDrafts.keeping()) || (" + ASKED + ")()", timeout=15000)
            asked = pg.evaluate(ASKED)
            three = pieces23(tess)
            check("...left in the middle of a take and opened again from the Studio's Keep drawing: it is not asked about as"
                  " another drawing (\"Open ...? What's on your canvas now goes to Drafts first\" filed the newer one as a"
                  " second piece of the same name); the canvas stays as it was left, and the Studio's piece is brought up to it",
                  (keep_href or "").endswith("draft=" + one[0][0]) and not asked and len(three) == 1 and three[0][0] == one[0][0]
                  and three[0][2] == n3 > n2 and pg.evaluate("() => strokes.length") == n3,
                  json.dumps({"keep drawing": keep_href, "asked": asked, "pieces": [[d[0] == one[0][0], d[2]] for d in three], "canvas": n3}))

            # A NEW DRAWING IS A NEW PIECE; and two Dones, the second while the first is on its way, make one.
            # HELD IN THE PAGE (its own fetch, a moment late for a draft's write), never in this suite's hands: a
            # route held here holds every other step with it, and the second Done could not be pressed while the
            # first was on its way (the first cut of this row was green with nothing keeping the two apart).
            HOLD23 = """(ms) => { if (!window.__held23) { const real = window.fetch; window.__held23 = { ms: 0 };
              window.fetch = function (u, o) { const m = ((o && o.method) || 'GET').toUpperCase();
                return window.__held23.ms && (m === 'POST' || m === 'PUT') && String(u).indexOf('/api/drafts') >= 0
                  ? new Promise(r => setTimeout(r, window.__held23.ms)).then(() => real.call(window, u, o)) : real.call(window, u, o); }; }
              window.__held23.ms = ms; }"""
            pg.evaluate("() => clearAllWithUndo()")
            pg.wait_for_function("() => strokes.length === 0 && !SkriblSavedDrafts.current()", timeout=5000)
            pg.evaluate(HOLD23, 1500)
            line23(pg, 0.3, landed=False)
            more23(pg)
            n4 = line23(pg, 0.5, landed=False)
            both = pg.evaluate("() => !!SkriblSavedDrafts.keeping()")
            pg.wait_for_function(LANDED, timeout=20000)
            pg.evaluate(HOLD23, 0)
            four = pieces23(tess)
            new = [d for d in four if d[0] != one[0][0]]
            check("...a new drawing (New) is a new piece, the first left as it was; and two Dones, the second while the first"
                  " is still on its way (its write held 1.5 s), make one piece holding both lines, not two",
                  both and len(four) == 2 and len(new) == 1 and new[0][2] == n4 and [d for d in four if d[0] == one[0][0]][0][2] == n3,
                  json.dumps({"the second Done found the first on its way": both, "pieces": [[d[0] == one[0][0], d[2]] for d in four], "canvas": n4}))

            # CHANGED SOMEWHERE ELSE SINCE THIS BROWSER WROTE IT: both are kept, as the menu's Save keeps both.
            tess.ctx.request.get(BASE + "/api/skribls?limit=1")
            tok23 = next((c["value"] for c in tess.ctx.cookies(BASE) if c["name"] == "skribl_csrf"), "")
            elsewhere = tess.ctx.request.put(BASE + "/api/drafts/" + new[0][0], data=json.dumps(
                {"kind": "pad", "title": new[0][1], "payload": drawing(seed=77, n=9), "thumbnail": thumb_of((31, 27, 46), (120, 90))}),
                headers={"Content-Type": "application/json", "X-Skribl-CSRF": tok23})
            more23(pg)
            n4b = line23(pg, 0.6)
            said = pg.evaluate(TOAST)
            kept2 = pieces23(tess)
            theirs = [d for d in kept2 if d[0] == new[0][0]]
            copy = [d for d in kept2 if d[0] not in (one[0][0], new[0][0])]
            check("...and a piece changed on another device since this browser wrote it is not written over: Done keeps this"
                  " one beside it as a copy, and says why (\"This draft changed on another device, so yours was saved as a"
                  " copy.\"); the other device's is as it left it",
                  elsewhere.ok and said == ["This draft changed on another device, so yours was saved as a copy."]
                  and len(theirs) == 1 and theirs[0][2] == 9 and len(copy) == 1 and copy[0][2] == n4b and copy[0][1] == new[0][1] + " (copy)",
                  json.dumps({"the other device's write": elsewhere.status, "said": said, "theirs": [d[1:3] for d in theirs],
                              "the copy": [d[1:3] for d in copy], "canvas": n4b}))

            # A HINT GONE STALE NEVER WRITES OVER ANOTHER PIECE: this browser's note names the first piece, the canvas is the copy.
            first = [d for d in kept2 if d[0] == one[0][0]][0]
            pg.evaluate("(a) => { localStorage.setItem('skribl.drafts.held.pad', a[0]); localStorage.setItem('skribl.drafts.held.pad.base', a[1]); }", [first[0], first[3]])
            pg.reload()
            pad23(pg, n4b)
            more23(pg)
            n5 = line23(pg, 0.7)
            five = pieces23(tess)
            check("...and a note gone stale never writes over another drawing: this browser's note of which draft its canvas"
                  " was made to name the first piece, the canvas another; a line, Done: the first piece is as it was"
                  " (its lines, its moment), and what is on the canvas is kept whole as a piece of its own",
                  [d[:4] for d in five if d[0] == first[0]] == [first[:4]] and any(d[2] == n5 for d in five if d[0] != first[0]),
                  json.dumps({"the first, before and after": [first[2:4], [d[2:4] for d in five if d[0] == first[0]]],
                              "pieces": [[d[0] == first[0], d[2]] for d in five], "canvas": n5}))

            # NO SIGNAL AS DONE IS PRESSED: said, nothing lost, and it goes by itself when the signal is back. (The
            # page is past its first three seconds first, when what was owed from before goes: the next row's.)
            more23(pg)
            pg.wait_for_function("() => performance.now() > 3600", timeout=10000)
            ctx.set_offline(True)
            n6 = line23(pg, 0.85)
            off = {"toast": pg.evaluate(TOAST), "canvas": pg.evaluate("() => strokes.length"),
                   "owed": pg.evaluate("() => localStorage.getItem('skribl.drafts.held.pad.owed')")}
            ctx.set_offline(False)

            def arrives23(n, secs=12):
                t0 = time.time()
                while time.time() - t0 < secs:
                    if any(d[2] == n for d in pieces23(tess)):
                        return round(time.time() - t0, 1)
                    pg.wait_for_timeout(250)
                return None
            back_by = arrives23(n6)
            off["owed after"] = pg.evaluate("() => localStorage.getItem('skribl.drafts.held.pad.owed')")
            check("...with no signal as Done is pressed it says so in place of Saved (\"Kept on this device. Your Studio gets"
                  " it when you’re back online.\"), the drawing whole on the canvas; and with the signal back it goes by"
                  " itself, no tap asked",
                  off["toast"] == ["Kept on this device. Your Studio gets it when you’re back online."] and off["canvas"] == n6
                  and bool(off["owed"]) and back_by is not None and off["owed after"] is None,
                  json.dumps(dict(off, **{"in the Studio after (s)": back_by})))

            # ...AND OWED FROM A PAGE PUT AWAY WITH NO SIGNAL: it goes the next time the Pad opens. THE PAGE IS
            # CLOSED, not sent elsewhere, before the signal comes back: a page on its way out could still hear the
            # signal return and send what it owed (one run in fifteen here, the piece in the Studio before the Pad
            # had opened again), and this row is about the page that never heard it.
            more23(pg)
            ctx.set_offline(True)
            n6b = line23(pg, 0.15)
            owed2 = pg.evaluate("() => localStorage.getItem('skribl.drafts.held.pad.owed')")
            pg.evaluate("() => window.dispatchEvent(new Event('pagehide'))")   # the editor's own keeping as its page goes
            pg.close()
            ctx.set_offline(False)
            had = any(d[2] == n6b for d in pieces23(tess))
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: ERRS.append(f"phone/light as tess pageerror: {e} @ {pg.url}"))
            pg.on("console", lambda m: ERRS.append(f"phone/light as tess console {m.type}: {m.text[:160]}")
                  if m.type == "error" and "Failed to load resource" not in m.text else None)
            pg.goto(BASE + "/skribl-pad")
            pad23(pg, n6b)
            later_by = arrives23(n6b)
            check("...and put away with no signal (the page gone before the signal is back), it goes the next time the Pad"
                  " opens, a few seconds in, no tap asked",
                  bool(owed2) and not had and later_by is not None,
                  json.dumps({"owed": owed2, "in the Studio before the Pad opened again": had, "after it opened (s)": later_by}))

            # DONE, AND THE ARROW AT ONCE: the way back waits for a piece still on its way.
            pg.goto(BASE + "/studio")
            studio(pg)
            pg.click("[data-studio-easel] .st-acts a")
            pad23(pg, n6b)
            pg.wait_for_function("() => (SkriblSavedDrafts.current() && !SkriblSavedDrafts.keeping())", timeout=15000)
            more23(pg)
            pg.evaluate(HOLD23, 1000)
            n7 = line23(pg, 0.25, landed=False)
            pg.click("#editorBackBtn")
            pg.wait_for_url(re.compile(r"/studio(\?|$)"), timeout=10000)
            studio(pg)
            went = pieces23(tess)
            check("...and Done, then the arrow at once, the piece still on its way (its write held a second): the way back"
                  " waits for it, and the Studio it goes back to has the piece with its last line",
                  any(d[2] == n7 for d in went) and n7 > n6b, json.dumps({"pieces": [d[2] for d in went], "canvas": n7}))

            # THE MENU'S SAVE, come back to before any Done: the same piece, and its name asked once, as it was owed.
            pg.click(".st-ways a.make-door >> nth=0")
            pad23(pg, n7)
            n_was = len(went)
            mine = [d for d in went if d[2] == n7][0]
            pg.evaluate("() => { SkriblSavedDrafts.saveAsking(); }")
            try:
                pg.wait_for_function("() => { const s = document.getElementById('nameShell'); return !!s && s.classList.contains('open'); }", timeout=6000)
                offered = pg.evaluate("() => document.getElementById('skriblName').value")
                pg.fill("#skriblName", "Hill and moon")
                pg.press("#skriblName", "Enter")
                pg.wait_for_function("() => [...document.querySelectorAll('.toast, #toast')].some(e => e.getClientRects().length && /Draft updated|Saved to your drafts/.test(e.innerText))", timeout=10000)
            except Exception as exc:  # noqa: BLE001 -- a box that never opened, or a save that never said so, is the row's red
                offered = "stopped: " + str(exc).splitlines()[0][:120]
            named23 = {"offered": offered, "toast": pg.evaluate(TOAST), "pieces": [[d[0] == mine[0], d[1], d[2]] for d in pieces23(tess)]}
            check("...and the menu's Save, on a piece come back to before any Done, takes it up again too: its name is asked"
                  " for once (its own date name offered, not a new one), and named it is the same piece under that name,"
                  " \"Draft updated\", never a second",
                  offered == mine[1] and named23["toast"] == ["Draft updated"] and len(named23["pieces"]) == n_was
                  and [True, "Hill and moon", n7] in named23["pieces"], json.dumps(named23))
            close_ctx(ctx, pg)


            # A FULL STUDIO: said in the Studio's own words, nothing lost, nothing made.
            quin = member(b, "quin", "Quin Adler")
            tiny23 = thumb_of((124, 92, 255), (120, 90))
            for k in range(100):
                save_draft(quin, "pad", f"Piece {k}", drawing(seed=k, n=6), tiny23)
            ctx, pg = browser_as(b, quin, "phone", "light")
            pg.goto(BASE + "/skribl-pad")
            pad23(pg)
            n7 = line23(pg, 0.4)
            full = {"toast": pg.evaluate(TOAST), "canvas": pg.evaluate("() => strokes.length"),
                    "drafts": db("select count(*) from skribl_drafts where user_id = (select public_id from social_people where handle = ?)", ("quin",))[0][0]}
            close_ctx(ctx, pg)
            check("...and a full Studio says so in its own words (\"Kept on this device. Your Studio is full. Release a piece,"
                  " or delete one, to make room for this one.\"): the drawing whole on the canvas, and no piece made",
                  full["toast"] == ["Kept on this device. Your Studio is full. Release a piece, or delete one, to make room for this one."]
                  and full["canvas"] == n7 > 5 and full["drafts"] == 100, json.dumps(full))

            # NOT IN A COMPOSER (its drawing is its post's), and not signed out: Done keeps nothing anywhere but the device.
            ctx, pg = browser_as(b, tess, "phone", "light")
            before = len(pieces23(tess))
            pg.goto(BASE + "/skribl-pad?compose=1")
            pad23(pg)
            comp = {"studio": pg.evaluate("() => window.SKRIBL_DRAFTS.studio"), "mode": pg.evaluate("() => window.SKRIBL_MODE")}
            line23(pg, 0.5)
            comp["after"] = len(pieces23(tess))
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, None, "phone", "light")
            pg.goto(BASE + "/skribl-pad")
            pad23(pg)
            line23(pg, 0.5)
            out = {"signedIn": pg.evaluate("() => window.SKRIBL_DRAFTS.signedIn"), "toast": pg.evaluate(TOAST),
                   "here": pg.evaluate("async () => (await SkriblSavedDrafts.list()).length")}
            close_ctx(ctx, pg)
            check("...in a composer (a post's drawing is its post's) Done keeps nothing in the Studio; and signed out it says"
                  " Saved as it always did and makes no draft in the browser either",
                  comp["mode"] == "compose" and comp["studio"] is False and comp["after"] == before
                  and out["signedIn"] is False and out["toast"] == [SAVED] and out["here"] == 0,
                  json.dumps({"composer": comp, "pieces before": before, "signed out": out}))
        except Exception as exc:  # noqa: BLE001
            stopped(23, exc)

    if part(24, "where there is a Studio, what a new drawing's papers say is true there (the owner's yes, Dec 24)"):
        try:
            # THE OWNER, Dec 24, of the page "Blooby: three small looks": "Three small looks is yes to all". Its first
            # two: the Studio says "Just you in here", Draw, and the first thing the Pad said was "Everyone sees it on
            # this paper" (the owner's line of Dec 11, about the paper; read straight after the Studio's promise it
            # sounded like everyone sees the drawing). So where the person has a Studio the paper's line says the rule
            # and nothing of being seen. Everywhere else, the owner's line as it was. (It was under the papers on the
            # canvas then, and the line above said where Done puts a drawing; since Dec 30 the papers are up over the
            # bar when their fan is pressed, and there is no other line: verify_start.) _skribl_paper_pick.html.
            OURS, THEIRS = "This paper stays with your drawing", "Everyone sees it on this paper"
            READ24 = """() => { const say = document.querySelector('.paper-say'), tray = document.getElementById('paperTray');
              if (!say || !tray) return null;
              if (tray.hidden) document.getElementById('paperBtn').click();
              const r = document.createRange(); r.selectNodeContents(say);
              const rs = [...r.getClientRects()], cs = getComputedStyle(say), c = tray.getBoundingClientRect();
              const at = rs.length ? document.elementFromPoint(rs[0].left + rs[0].width / 2, rs[0].top + rs[0].height / 2) : null;
              return { say: say.textContent.trim(), other: !!document.querySelector('.canvas-empty-sub'), lines: new Set(rs.map(r => Math.round(r.top))).size,
                       width: Math.round(Math.max(0, ...rs.map(r => r.width))), room: Math.round(c.width),
                       look: [cs.fontSize, cs.fontWeight, cs.color].join(' '), painted: !!at && (at === say || say.contains(at)) }; }"""

            def new24(pg, path, boot="pad"):
                """A new drawing at `path`, its papers up and what they say read."""
                pg.goto(BASE + path)
                pg.wait_for_function(f"() => document.readyState === 'complete' && !!(window.__skriblBoot && window.__skriblBoot.{boot})", timeout=30000)
                pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
                pg.wait_for_timeout(400)
                return pg.evaluate(READ24)

            wren = member(b, "wren", "Wren Sato")
            ctx, pg = browser_as(b, wren, "phone", "light")
            seen = {}
            studio(pg, wait_player=False)
            pg.click(".st-ways a.make-door >> nth=0")
            pg.wait_for_function("() => !!(window.__skriblBoot && window.__skriblBoot.pad)", timeout=30000)
            pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
            pg.wait_for_timeout(400)
            seen["from the Studio"] = pg.evaluate(READ24)
            door = pg.evaluate("() => location.pathname + location.search")
            pg.set_viewport_size({"width": 360, "height": 740})
            seen["a small phone"] = new24(pg, door)
            seen["Flip"] = new24(pg, "/flip", "flip")
            seen["a post's Pad"] = new24(pg, "/skribl-pad?compose=1")
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, None, "phone", "light")
            seen["signed out"] = new24(pg, "/skribl-pad")
            close_ctx(ctx, pg)
            st, sm = seen["from the Studio"] or {}, seen["a small phone"] or {}
            check("where the person has a Studio (the Studio, Draw), a new drawing's papers say what is true there: \"This"
                  " paper stays with your drawing\", painted, one line with room to spare on a phone and on a small one (360"
                  " wide), and nothing else is said of it",
                  all(v.get("say") == OURS and v.get("painted") and v.get("lines") == 1 and not v.get("other")
                      and 0 < v.get("width", 0) < v.get("room", 0) - 12 for v in (st, sm)),
                  json.dumps({k: seen[k] for k in ("from the Studio", "a small phone")}))
            out, post = seen["signed out"] or {}, seen["a post's Pad"] or {}
            check("...and everywhere else the owner's line as it was, in the same size, weight and ink: signed out, and in"
                  " a post's Pad (Make's Draw), \"Everyone sees it on this paper\"",
                  all(v.get("say") == THEIRS and v.get("lines") == 1 for v in (out, post))
                  and out.get("look") == st.get("look") and bool(st.get("look")),
                  json.dumps({k: seen[k] for k in ("signed out", "a post's Pad")}))
            fl = seen["Flip"] or {}
            check("Flip, with a Studio: the same line, one line of it",
                  fl.get("say") == OURS and fl.get("lines") == 1 and not fl.get("other"), json.dumps(fl))
        except Exception as exc:  # noqa: BLE001
            stopped(24, exc)

    if part(25, "the arrow keeps the piece too, in the Pad and in Flip (the owner's yes, Dec 24)"):
        try:
            # THE OWNER, Dec 24, "Three small looks is yes to all", its fifth: "both the Pad and Flip also keep the piece
            # in the Studio when you tap the back arrow. One more moment besides Done, the one where you would look for
            # it. No extra phone data while you draw." Flip has no Done, so a Flip reached the Studio only by its menu's
            # Save; a Pad left with a take still open had this device's copy alone. lib/savedrafts.js, THE WAY BACK
            # KEEPS THE PIECE TOO.
            def pieces25(who):
                """Their pieces as the server has them: [id, kind, points on every page, updatedAt]."""
                out = []
                for d in who.ctx.request.get(BASE + "/api/drafts").json().get("items", []):
                    j = who.ctx.request.get(BASE + "/api/drafts/" + d["id"]).json()
                    frames = (j.get("payload") or {}).get("frames") or [{}]
                    out.append([d["id"], d.get("kind"), sum(len(f.get("strokes") or []) for f in frames), d.get("updatedAt")])
                return out

            def open25(pg, door, boot, points=None):
                """An editor opened from the Studio by its door (0 Draw, 1 Flip), ready, its drawing back on the canvas."""
                studio(pg, wait_player=False)
                pg.click(f".st-ways a.make-door >> nth={door}")
                pg.wait_for_function(f"() => document.readyState === 'complete' && !!(window.__skriblBoot && window.__skriblBoot.{boot}) && !!window.SkriblSavedDrafts", timeout=30000)
                if points is not None:
                    pg.wait_for_function("(n) => strokes.length === n", arg=points, timeout=15000)
                pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
                pg.wait_for_timeout(400)

            def line25(pg, sel, y):
                """A line across the canvas at `y` of its height, with a real pointer. No Done."""
                pg.wait_for_function("""(s) => { const c = document.querySelector(s), r = c.getBoundingClientRect();
                  const k = [r.left, r.top, r.width, r.height].join(), still = window.__box25 === k; window.__box25 = k;
                  return still && r.width > 50 && document.elementFromPoint(r.left + r.width * 0.2, r.top + r.height * 0.5) === c; }""",
                                     arg=sel, timeout=10000)
                box = pg.eval_on_selector(sel, "c => { const r = c.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; }")
                pg.mouse.move(box["x"] + box["w"] * 0.2, box["y"] + box["h"] * y)
                pg.mouse.down()
                for i in range(1, 15):
                    pg.mouse.move(box["x"] + box["w"] * (0.2 + i * 0.04), box["y"] + box["h"] * y + (i % 3) * 3)
                    pg.wait_for_timeout(16)
                pg.mouse.up()
                pg.wait_for_timeout(300)

            def arrow25(pg):
                """The arrow, and the Studio again: how long it took."""
                t0 = time.time()
                pg.click("#editorBackBtn")
                pg.wait_for_url(re.compile(r"/studio(\?|$)"), timeout=10000)
                return round(time.time() - t0, 2)

            ines = member(b, "ines", "Ines Okafor")
            ctx, pg = browser_as(b, ines, "phone", "light")
            w = {}
            open25(pg, 0, "pad")
            line25(pg, "#canvas", 0.3)
            w["a take still open"] = pg.evaluate("() => typeof recording !== 'undefined' && !!recording")
            n1 = pg.evaluate("() => strokes.length")
            w["took"] = arrow25(pg)
            one = pieces25(ines)
            check("the Pad: the Studio, Draw, a line, and the arrow with the take still open (no Done): the piece is in the"
                  " Studio, its line whole, and the arrow took its two seconds at most",
                  w["a take still open"] and n1 > 5 and len(one) == 1 and one[0][1] == "pad" and one[0][2] == n1 and w["took"] < 3,
                  json.dumps({"seen": w, "points": n1, "pieces": one}))

            # ONE PIECE, FURTHER ALONG; AND NOTHING NEW WRITES NOTHING.
            open25(pg, 0, "pad", n1)
            if pg.evaluate("() => { const k = document.getElementById('addTakePill'); return !!k && !k.hidden; }"):
                pg.click("#addTakePill")
                pg.wait_for_function("() => typeof recording !== 'undefined' && recording", timeout=5000)
            line25(pg, "#canvas", 0.5)
            n2 = pg.evaluate("() => strokes.length")
            arrow25(pg)
            two = pieces25(ines)
            open25(pg, 0, "pad", n2)
            idle = arrow25(pg)
            still = pieces25(ines)
            check("...Draw again, a second line, the arrow: the same piece, further along, and still the only one; and with"
                  " nothing new the arrow writes nothing (the piece as the Studio had it) and goes at once",
                  n2 > n1 and len(two) == 1 and two[0][0] == one[0][0] and two[0][2] == n2
                  and still == two and idle < 1.5, json.dumps({"points": [n1, n2], "after a line": two, "after none": still, "took": idle}))

            # FLIP HAS NO DONE: the arrow is how its piece reaches the Studio without the menu.
            open25(pg, 1, "flip")
            line25(pg, "#pad", 0.4)
            f1 = pg.evaluate("() => frames.reduce((n, f) => n + f.strokes.length, 0)")
            arrow25(pg)
            both = pieces25(ines)
            flips = [d for d in both if d[1] == "flip"]
            check("Flip: the Studio, Flip, a line on its page, the arrow: the flip is in the Studio, its line whole, beside"
                  " the drawing",
                  f1 > 5 and len(both) == 2 and len(flips) == 1 and flips[0][2] == f1, json.dumps({"points": f1, "pieces": both}))

            # THE STUDIO COULD NOT TAKE IT ON THE WAY OUT: nothing is said, nothing is lost, and it goes by itself.
            open25(pg, 0, "pad", n2)
            if pg.evaluate("() => { const k = document.getElementById('addTakePill'); return !!k && !k.hidden; }"):
                pg.click("#addTakePill")
                pg.wait_for_function("() => typeof recording !== 'undefined' && recording", timeout=5000)
            line25(pg, "#canvas", 0.7)
            n3 = pg.evaluate("() => strokes.length")
            pg.route("**/api/drafts**", lambda route: route.abort() if route.request.method in ("POST", "PUT") else route.continue_())
            lost = {"took": arrow25(pg)}
            pg.unroute("**/api/drafts**")
            lost["the Studio's"] = [d[2] for d in pieces25(ines) if d[1] == "pad"]
            lost["owed"] = pg.evaluate("() => Object.keys(localStorage).filter(k => /^skribl\\.drafts\\.held\\.pad\\.owed$/.test(k)).map(k => localStorage.getItem(k))")
            open25(pg, 0, "pad", n3)
            for _ in range(100):
                got = [d[2] for d in pieces25(ines) if d[1] == "pad"]
                if got == [n3]:
                    break
                pg.wait_for_timeout(200)
            lost["after the Pad opened again"] = got
            check("the Studio could not take it on the way out (its answer never came): the arrow still goes, the piece is"
                  " owed, and it reaches the Studio by itself the next time the Pad opens, the same piece",
                  n3 > n2 and lost["took"] < 3 and lost["the Studio's"] == [n2] and len(lost["owed"]) == 1
                  and lost["after the Pad opened again"] == [n3], json.dumps(dict(lost, points=[n2, n3])))

            # A POSTED DRAWING OPENED AGAIN IS THE POST'S, never a piece of its own (Wrap it again; the Library's Edit).
            go_home = pg.goto(BASE + "/")
            DRAWN25 = {"version": 2, "schemaVersion": 2, "playbackMode": "replay", "canvasSize": {"cssWidth": 816, "cssHeight": 612},
                       "frames": [{"strokes": [{"x": 300 + i * 8, "y": 300 + (i % 7) * 9, "color": "#7c5cff", "size": 8,
                                                "t": i * 30, "start": i == 0} for i in range(30)], "strokeGroups": [30]}]}
            st25, post25 = pg.evaluate("""async (body) => { const t = document.querySelector('meta[name="social-csrf"]').content;
              const r = await fetch('/posts', { method: 'POST', credentials: 'same-origin',
                headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': t }, body: JSON.stringify(body) });
              const j = await r.json().catch(() => ({})); return [r.status, j.post || null]; }""",
                                       {"words": "A drawing posted.", "payload": DRAWN25})
            sk25 = (db("select skribl_id from social_posts where public_id = ?", (post25 or "",)) or [[None]])[0][0]
            before25 = pieces25(ines)
            again = {"posted": [st25, bool(sk25)]}
            if sk25:
                pg.goto(BASE + f"/skribl-pad?wrap={sk25}")
                pg.wait_for_function("() => document.readyState === 'complete' && !!(window.__skriblBoot && window.__skriblBoot.pad) && !!window.SkriblSavedDrafts && typeof strokes !== 'undefined' && strokes.length > 0", timeout=30000)
                again["opened to wrap again"] = pg.evaluate("() => !!window.SKRIBL_REWRAP")
                again["kept"] = pg.evaluate("() => window.SkriblSavedDrafts.keepSelf().then(r => r === null ? 'nothing' : r)")
                pg.wait_for_timeout(600)
            again["pieces as they were"] = pieces25(ines) == before25
            check("a posted drawing opened to wrap again is the post's, never a piece of its own: nothing is kept of it, and"
                  " the Studio's pieces are as they were",
                  again.get("opened to wrap again") is True and again.get("kept") == "nothing" and again["pieces as they were"],
                  json.dumps(again))
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(25, exc)

    if part(26, "a piece whose photo has not come back is never kept in the Studio without it (Dec 26)"):
        # A PIECE KEEPS ITSELF IN THE STUDIO, at Done and at the arrow (23, 25), and this browser's own store can be late
        # or refuse as the page opens: the photo is "Media missing" for a while. Kept then, the Studio's copy was written
        # over WITHOUT ITS PHOTO, by nothing more than opening the piece and going back; and that copy may be the only
        # one that has it (a phone short of room lets go of the store and keeps the rest). Made to happen on main first.
        GATE26 = """(() => { let s; Object.defineProperty(window, 'SkriblDraftStore', { configurable: true, get() { return s; },
          set(v) { if (v && v.get && !v.__gated) { const get = v.get; v.get = function (k) { let no = [];
            try { no = JSON.parse(localStorage.getItem('__refuse26') || '[]'); } catch (e) {}
            return no.some(p => String(k).indexOf(p) === 0) ? Promise.reject(new Error('refused by the row')) : get.apply(this, arguments); }; v.__gated = true; } s = v; } }); })()"""
        buf26 = io.BytesIO()
        Image.new("RGB", (320, 240), (220, 40, 40)).save(buf26, "PNG")
        ED26 = {
            "Pad": {"door": 0, "input": "#photoInput", "key": "pad:photo", "canvas": "#canvas", "boot": "pad", "photo": lambda p_: ((p_.get("frames") or [{}])[0].get("photo") or {}).get("data"),
                    "on": "() => photoAttached() && !!photoBgImg._draftData && mediaDraft.photo === 'durable'", "lines": "() => strokeGroups.length",
                    "kept": "() => draftRev === durableRev"},
            "Flip": {"door": 1, "input": "#imageInput", "key": "flip:photo", "canvas": "#pad", "boot": "flip", "photo": lambda p_: p_.get("bgImage"),
                     "on": "() => !!bgImage && !_flipDirty", "lines": "() => frames.reduce((n, f) => n + f.strokeGroups.length, 0)", "kept": "() => !_flipDirty"},
        }
        MISSING26 = "() => { const t = document.getElementById('autosaveStatusText'), p = document.getElementById('autosaveStatus'); return !!p && !p.hidden && t.textContent.trim() === 'Media missing'; }"

        def one26(who, e_):
            """Their one piece as the server has it: how many lines, and whether its photo is in it."""
            items = who.ctx.request.get(BASE + "/api/drafts").json().get("items", [])
            if len(items) != 1:
                return {"pieces": len(items)}
            p_ = who.ctx.request.get(BASE + "/api/drafts/" + items[0]["id"]).json().get("payload") or {}
            return {"lines": sum(len(f.get("strokeGroups") or []) for f in p_.get("frames") or []), "photo": str(e_["photo"](p_) or "").startswith("data:image")}

        for ed26, e26 in ED26.items():
            if os.environ.get("STUDIO_ED", ed26) != ed26:
                continue
            try:
                uma = member(b, "uma" if ed26 == "Pad" else "ugo", "Uma Field" if ed26 == "Pad" else "Ugo Field")
                ctx, pg = browser_as(b, uma, "phone", "light", init=GATE26)

                def open26(lines=None):
                    """The editor by the Studio's own door, the drawing it was left with back on the canvas."""
                    studio(pg, wait_player=False)
                    pg.click(f".st-ways a.make-door >> nth={e26['door']}")
                    # (Every file in, not only the ones a pen needs: the Pad can be drawn on while its later ones come.)
                    pg.wait_for_function("(b) => document.readyState === 'complete' && !!(window.__skriblBoot && window.__skriblBoot[b]) && !!window.SkriblSavedDrafts", arg=e26["boot"], timeout=30000)
                    if lines is not None:
                        pg.wait_for_function(f"() => ({e26['lines']})() === {lines}", timeout=15000)
                    pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")

                def line26(y):
                    keep = pg.locator("#addTakePill:not([hidden])")
                    if keep.count() and keep.first.is_visible():
                        keep.first.click()
                        pg.wait_for_timeout(400)
                    # (The canvas where it will stay, and painted there, as 23's pen waits.)
                    pg.wait_for_function("""(s) => { const c = document.querySelector(s), r = c.getBoundingClientRect(), k = [r.left, r.top, r.width, r.height].join();
                      const still = window.__box26 === k; window.__box26 = k;
                      return still && r.width > 50 && document.elementFromPoint(r.left + r.width * 0.2, r.top + r.height * 0.5) === c; }""", arg=e26["canvas"], timeout=10000)
                    bx = pg.eval_on_selector(e26["canvas"], "c => { const r = c.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
                    n26 = pg.evaluate(e26["lines"])
                    pg.mouse.move(bx[0] + bx[2] * 0.2, bx[1] + bx[3] * y)
                    pg.mouse.down()
                    for i in range(1, 15):
                        pg.mouse.move(bx[0] + bx[2] * (0.2 + i * 0.04), bx[1] + bx[3] * y + (i % 3) * 3)
                        pg.wait_for_timeout(16)
                    pg.mouse.up()
                    pg.wait_for_function(f"() => ({e26['lines']})() > {n26}", timeout=5000)

                def back26():
                    pg.wait_for_function(e26["kept"], timeout=8000)
                    pg.click(".editor-back")
                    pg.wait_for_url(re.compile(r"/studio(\?|$)"), timeout=10000)
                    pg.wait_for_timeout(300)
                    return one26(uma, e26)

                open26()
                pg.set_input_files(e26["input"], files=[{"name": "hill.png", "mimeType": "image/png", "buffer": buf26.getvalue()}])
                pg.wait_for_function(e26["on"], timeout=15000)
                line26(0.3)
                pg.wait_for_timeout(1500)
                pg.wait_for_function(e26["on"], timeout=15000)
                first26 = back26()
                # The store refuses the photo as the piece is opened again; nothing is drawn; the arrow.
                pg.evaluate("(k) => localStorage.setItem('__refuse26', JSON.stringify([k]))", e26["key"])
                open26(1)
                pg.wait_for_function(MISSING26, timeout=15000)
                looked26 = back26()
                check(f"{ed26}: a piece with a photo, opened again while this browser's store will not give the photo back, and the arrow:"
                      " the Studio's copy still has its photo", first26 == {"lines": 1, "photo": True} and looked26 == {"lines": 1, "photo": True},
                      json.dumps({"kept first": first26, "after opening it and going back": looked26}))
                # ...and drawn on meanwhile: the Studio's copy waits as it was, and is owed the line.
                open26(1)
                pg.wait_for_function(MISSING26, timeout=15000)
                line26(0.6)
                drawn26 = back26()
                owed26 = pg.evaluate("(k) => localStorage.getItem('skribl.drafts.held.' + k + '.owed')", e26["boot"])
                # (Opened again with it still missing: what is owed is tried by itself, three seconds on, and says nothing.)
                open26(2)
                pg.wait_for_function("() => performance.now() > 4200", timeout=15000)
                hush26 = pg.evaluate("() => [...document.querySelectorAll('.toast, #toast, .chip, #flipChip')].filter(e => e.getClientRects().length && +getComputedStyle(e).opacity > 0.05).map(e => e.innerText.trim()).filter(t => /Studio/.test(t))")
                # RELEASE, posting a piece as art, lets go of the Studio's copy: not of the only one that has its photo.
                goes26 = pg.evaluate("""async () => { const D = SkriblSavedDrafts, l = await D.list(), id = l[0].id;
                  history.replaceState(null, '', location.pathname + '?draft=' + id + '&release=1'); return id; }""")
                pg.reload()
                pg.wait_for_function("(b) => document.readyState === 'complete' && !!(window.__skriblBoot && window.__skriblBoot[b]) && !!window.SkriblSavedDrafts", arg=e26["boot"], timeout=30000)
                pg.wait_for_function(MISSING26, timeout=15000)
                pg.wait_for_timeout(3600)
                let26 = pg.evaluate("() => { const a = document.querySelector('.sdrafts-ask'); return { asked: !!a && !a.hidden, here: SkriblSavedDrafts.current(), letsGo: SkriblSavedDrafts.releasing() }; }")
                check(f"{ed26}: ...and a post made of it meanwhile (the Studio's Release) does not let the Studio's piece go",
                      let26["letsGo"] is None and let26["here"] == goes26 and not let26["asked"], json.dumps(let26 | {"the piece": goes26}))
                pg.goto(BASE + "/studio")
                # The store gives it back: opened again, the photo and the line go to the Studio together, by themselves.
                pg.evaluate("() => localStorage.removeItem('__refuse26')")
                open26(2)
                t26 = time.time()
                came26 = one26(uma, e26)
                while came26 != {"lines": 2, "photo": True} and time.time() - t26 < 12:
                    pg.wait_for_timeout(300)
                    came26 = one26(uma, e26)
                check(f"{ed26}: ...drawn on while it is missing, the Studio's copy waits as it was, whole, and is owed the line; and once the"
                      " store gives the photo back the piece goes to the Studio by itself, the photo and the line together",
                      drawn26 == {"lines": 1, "photo": True} and bool(owed26) and hush26 == [] and came26 == {"lines": 2, "photo": True},
                      json.dumps({"drawn on, and back": drawn26, "owed": owed26, "said by itself": hush26, "after the store answers": came26}))
                # THE MENU'S SAVE, pressed while the photo is missing: both are kept, and it says why; pressed again, no third.
                pg.evaluate("(k) => localStorage.setItem('__refuse26', JSON.stringify([k]))", e26["key"])
                open26(2)
                pg.wait_for_function(MISSING26, timeout=15000)
                line26(0.8)
                pg.wait_for_function(e26["kept"], timeout=8000)
                # (What is said is written down in the page as it is seen, so a runner held up between the press and the look
                # still reads it: main red after #1563, "" where the copy had been made and the word had come and gone.)
                saves26 = []
                pg.evaluate("""() => { window.__words26 = []; let was = '';
                  setInterval(() => { const e = [...document.querySelectorAll('.toast, #toast, .chip, #flipChip')].find(e => e.getClientRects().length && +getComputedStyle(e).opacity > 0.05
                      && /saved as a copy|Draft updated|Saved to your drafts/.test(e.innerText)), now = e ? e.innerText.trim() : '';
                    if (now && now !== was) window.__words26.push(now); was = now; }, 40); }""")
                for n_ in range(2):
                    pg.evaluate("() => { SkriblSavedDrafts.saveAsking(); }")
                    pg.wait_for_timeout(500)
                    if pg.evaluate("() => { const s = document.getElementById('nameShell'); return !!s && s.classList.contains('open'); }"):
                        pg.press("#skriblName", "Enter")
                    try:
                        pg.wait_for_function("(n) => window.__words26.length > n", arg=n_, timeout=20000)
                    except Exception:  # noqa: BLE001 -- the row says what was said
                        pass
                    saves26.append(pg.evaluate("(n) => window.__words26[n] || ''", n_))
                all26 = []
                for d_ in uma.ctx.request.get(BASE + "/api/drafts").json().get("items", []):
                    p_ = uma.ctx.request.get(BASE + "/api/drafts/" + d_["id"]).json().get("payload") or {}
                    all26.append([sum(len(f.get("strokeGroups") or []) for f in p_.get("frames") or []), str(e26["photo"](p_) or "").startswith("data:image"), d_["title"].endswith("(copy)")])
                check(f"{ed26}: the menu's Save while the photo is missing keeps both: the piece whole as it was, and this one as a copy, and it says why;"
                      " saved again it is that copy brought up to date, never a third",
                      saves26 == ["Your photo or song is still missing, so this was saved as a copy.", "Draft updated"] and sorted(all26) == [[2, True, False], [3, False, True]],
                      json.dumps({"said": saves26, "pieces": all26}))
                close_ctx(ctx, pg)
            except Exception as exc:  # noqa: BLE001
                stopped(26, exc)

            # A PHOTO STILL BEING READ AS THE ARROW IS TAPPED: waited for (two seconds at most), not left out.
            if ed26 == "Pad":
                try:
                    may26 = member(b, "may", "May Field")
                    ctx, pg = browser_as(b, may26, "phone", "light")
                    open26()
                    line26(0.3)
                    pg.evaluate("() => { const f = normalizePhotoDataURL; window.normalizePhotoDataURL = (...a) => new Promise(r => setTimeout(r, 900)).then(() => f(...a)); }")
                    pg.set_input_files(e26["input"], files=[{"name": "hill.png", "mimeType": "image/png", "buffer": buf26.getvalue()}])
                    pg.wait_for_function("() => mediaBusy > 0", timeout=8000)
                    pg.click(".editor-back")
                    pg.wait_for_url(re.compile(r"/studio(\?|$)"), timeout=10000)
                    pg.wait_for_timeout(300)
                    read26 = one26(may26, e26)
                    check("Pad: a photo still being read as the arrow is tapped is waited for: the Studio has the piece with its photo",
                          read26 == {"lines": 1, "photo": True}, json.dumps(read26))
                    close_ctx(ctx, pg)
                except Exception as exc:  # noqa: BLE001
                    stopped(26, exc)

            # ITS WRAPPING PAPER the same (its bytes are kept beside the photo's); Done says where the drawing is; and Release
            # does not let the piece go from the Studio while something of it is missing.
            try:
                who26 = member(b, "una" if ed26 == "Pad" else "udo", "Una Field" if ed26 == "Pad" else "Udo Field")
                ctx, pg = browser_as(b, who26, "phone", "light", init=GATE26)
                open26()
                pg.evaluate("""(u) => Promise.resolve(SkriblWrapPaper.fresh({ picture: u, drawing: { version: 2, frames: [{ strokes: [] }] } }))
                  .then(() => (typeof scheduleAutosave === 'function' ? scheduleAutosave : scheduleSave)())""",
                            "data:image/png;base64," + base64.b64encode(buf26.getvalue()).decode())
                line26(0.3)
                pg.wait_for_timeout(1500)
                pg.wait_for_function(e26["kept"], timeout=8000)
                PAPER26 = lambda p_: str((((p_.get("wrap") or {}).get("paper") or {}).get("fresh") or {}).get("picture") or "").startswith("data:image")  # noqa: E731

                def paper26():
                    items = who26.ctx.request.get(BASE + "/api/drafts").json().get("items", [])
                    return [PAPER26(who26.ctx.request.get(BASE + "/api/drafts/" + d_["id"]).json().get("payload") or {}) for d_ in items]
                pg.click(".editor-back")
                pg.wait_for_url(re.compile(r"/studio(\?|$)"), timeout=10000)
                had26 = paper26()
                pg.evaluate("(k) => localStorage.setItem('__refuse26', JSON.stringify([k]))", "pad:wrap" if ed26 == "Pad" else e26["key"])
                open26(1)
                pg.wait_for_timeout(1200)
                said26 = None
                if ed26 == "Pad":
                    line26(0.6)
                    pg.click("#recordBtn")
                    pg.wait_for_function("() => !SkriblSavedDrafts.keeping()", timeout=15000)
                    pg.wait_for_timeout(200)
                    said26 = pg.evaluate("() => [...document.querySelectorAll('.toast, #toast')].filter(e => e.getClientRects().length).map(e => e.innerText.trim())")
                pg.click(".editor-back")
                pg.wait_for_url(re.compile(r"/studio(\?|$)"), timeout=10000)
                then26 = paper26()
                check(f"{ed26}: a piece's wrapping paper the same: it has not come back, and the Studio's copy still has it"
                      + ("; Done says where the drawing is, and what the Studio is waiting for" if ed26 == "Pad" else ""),
                      had26 == [True] and then26 == [True] and (ed26 != "Pad" or said26 == ["Kept on this device. Your Studio gets it when its wrapping paper is back."]),
                      json.dumps({"kept first": had26, "after": then26, "Done said": said26}))
                # ...and in a visit the paper's own file does not come to (lib/wrappaper.js, a weak signal): the page has no paper to
                # keep, and the Studio's copy is not written over without it (Dec 27).
                pg.evaluate("() => localStorage.removeItem('__refuse26')")
                pg.route("**/lib/wrappaper.js*", lambda r: r.abort())
                open26(2 if ed26 == "Pad" else 1)
                lacks26 = pg.evaluate("() => !window.SkriblWrapPaper")
                line26(0.75)
                pg.wait_for_timeout(1500)
                pg.click(".editor-back")
                pg.wait_for_url(re.compile(r"/studio(\?|$)"), timeout=10000)
                pg.wait_for_timeout(400)
                last26 = paper26()
                pg.unroute("**/lib/wrappaper.js*")
                check(f"{ed26}: ...and in a visit the paper's own file does not come to, a line drawn and the arrow tapped: the Studio's copy"
                      " still has it", lacks26 and last26 == [True], json.dumps({"without it": lacks26, "the Studio's": last26}))
                close_ctx(ctx, pg)
            except Exception as exc:  # noqa: BLE001
                stopped(26, exc)

    if part(27, "what the Studio was promised with no signal reaches it, whatever the canvas holds by then (Dec 26)"):
        # Done with no signal says "Kept on this device. Your Studio gets it when you're back online." What went then was
        # what was ON THE CANVAS: New in between, or a file opened, and the drawing it was said of was nowhere. The Pad says
        # it at Done; Flip has no Done, and is owed what its back arrow could not send (nothing is said on the way out).
        buf27 = io.BytesIO()
        Image.new("RGB", (320, 240), (40, 140, 90)).save(buf27, "PNG")
        ED27 = {
            "Pad": {"path": "/skribl-pad", "menu": "#menuBtn", "boot": "pad", "input": "#photoInput", "canvas": "#canvas", "start": "#clearMenuItem", "key": "pad:photo", "wait": "skribl_autosave_v1:waiting:",
                    "photo": lambda p_: ((p_.get("frames") or [{}])[0].get("photo") or {}).get("data"),
                    "on": "() => photoAttached() && !!photoBgImg._draftData && mediaDraft.photo === 'durable'",
                    "lines": "() => strokeGroups.length", "kept": "() => draftRev === durableRev"},
            "Flip": {"path": "/flip", "menu": "#moreBtn", "boot": "flip", "input": "#imageInput", "canvas": "#pad", "start": "#miClearAll", "key": "flip:photo", "wait": "flip_autosave_v1:waiting:",
                     "photo": lambda p_: p_.get("bgImage"), "on": "() => !!bgImage && !_flipDirty",
                     "lines": "() => frames.reduce((n, f) => n + f.strokeGroups.length, 0)", "kept": "() => !_flipDirty"},
        }
        # The store refuses what the row names (by the start of a key), reading or writing; and says when it is asked.
        GATE27 = """(() => { let s; Object.defineProperty(window, 'SkriblDraftStore', { configurable: true, get() { return s; },
          set(v) { if (v && v.get && !v.__gated) { for (const f of ['get', 'put']) { const was = v[f]; v[f] = function (k) { let no = {};
            try { no = JSON.parse(localStorage.getItem('__refuse27') || '{}'); } catch (e) {}
            return (no[f] || []).some(p => String(k).indexOf(p) === 0) ? Promise.reject(new Error('refused by the row')) : was.apply(this, arguments); }; } v.__gated = true; } s = v; } }); })()"""
        SAID27 = "() => [...document.querySelectorAll('.toast, #toast, .chip, #flipChip')].filter(e => e.getClientRects().length && +getComputedStyle(e).opacity > 0.05).map(e => e.innerText.trim()).filter(Boolean)"
        # Every write of a piece held so long on its way, in this page (a song from a phone is longer); 0 lets the next go at once.
        HOLD27 = """(ms) => { if (!window.__fetch27) { window.__fetch27 = window.fetch; window.fetch = function (u, o) {
          const f = () => window.__fetch27(u, o), m = (o && o.method) || 'GET';
          return window.__hold27 && /drafts/.test(String(u)) && /POST|PUT/.test(m) ? new Promise(r => setTimeout(r, window.__hold27)).then(f) : f(); }; } window.__hold27 = ms; }"""
        ASKS27 = "() => [...document.querySelectorAll('.othertab')].filter(e => !e.hidden).map(e => (e.querySelector('.othertab-words') || e).textContent)"
        LEFT27 = "() => SkriblDraftStore.keys().then(ks => ks.filter(k => String(k).indexOf('tostudio:') === 0).length)"

        def pieces27(who, e_):
            """Their pieces as the server has them, each [lines, has its photo, its name says (copy)]."""
            out = []
            for d_ in who.ctx.request.get(BASE + "/api/drafts").json().get("items", []):
                p_ = who.ctx.request.get(BASE + "/api/drafts/" + d_["id"]).json().get("payload") or {}
                out.append([sum(len(f.get("strokeGroups") or []) for f in p_.get("frames") or []), str(e_["photo"](p_) or "").startswith("data:image"), d_["title"].endswith("(copy)")])
            return sorted(out)

        def elsewhere27(who, how, title, **kw):
            """Their piece of that name deleted, or saved over with what it was (`put`), from another device: the status."""
            who.ctx.request.get(BASE + "/api/skribls?limit=1")
            tok = next((c["value"] for c in who.ctx.cookies(BASE) if c["name"] == "skribl_csrf"), "")
            d_ = next(d for d in who.ctx.request.get(BASE + "/api/drafts").json()["items"] if title is None or d["title"] == title)
            if how == "put":
                kw["data"] = {"kind": d_["kind"], "title": d_["title"], "payload": who.ctx.request.get(BASE + "/api/drafts/" + d_["id"]).json()["payload"]}
            return getattr(who.ctx.request, how)(BASE + "/api/drafts/" + d_["id"], headers={"X-Skribl-CSRF": tok}, **kw).status

        def comes27(who, e_, want, secs=14):
            t0 = time.time()
            got = pieces27(who, e_)
            while got != sorted(want) and time.time() - t0 < secs:
                time.sleep(0.3)
                got = pieces27(who, e_)
            return got

        for ed27, e27 in ED27.items():
            if os.environ.get("STUDIO_ED", ed27) != ed27:
                continue
            other27 = ED27["Flip" if ed27 == "Pad" else "Pad"]
            n27 = [0]

            def story27(words):
                """Is this story asked for (STUDIO_ROW), and somebody new to live it."""
                only = os.environ.get("STUDIO_ROW")
                if only and not any(w_ in words for w_ in only.split("|")):
                    return None
                n27[0] += 1
                return member(b, f"{'w' if ed27 == 'Pad' else 'x'}ren{n27[0]}", f"{'Wren' if ed27 == 'Pad' else 'Xan'} Field {n27[0]}")

            def open27(pg, e_=None, lines=None):
                """An editor opened from the Studio, every file in; `lines`: with that much back on its canvas."""
                e_ = e_ or e27
                pg.goto(BASE + e_["path"], referer=BASE + "/studio")
                pg.wait_for_function("(b) => document.readyState === 'complete' && !!(window.__skriblBoot && window.__skriblBoot[b]) && !!window.SkriblSavedDrafts", arg=e_["boot"], timeout=30000)
                if lines is not None:
                    pg.wait_for_function(f"() => ({e_['lines']})() === {lines}", timeout=15000)
                pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")

            def ready27(pg):
                """...and past its first moments: what keeps a drawing for the Studio comes once the page is up."""
                pg.wait_for_function("() => window.SKRIBL_VENDOR && !SKRIBL_VENDOR.tostudio || !!window.SkriblToStudio", timeout=15000)
                pg.wait_for_function("() => performance.now() > 3600", timeout=15000)

            def line27(pg, y, e_=None):
                e_ = e_ or e27
                keep = pg.locator("#addTakePill:not([hidden])")
                if keep.count() and keep.first.is_visible():
                    keep.first.click()
                    pg.wait_for_timeout(400)
                pg.wait_for_function("""(s) => { const c = document.querySelector(s), r = c.getBoundingClientRect(), k = [r.left, r.top, r.width, r.height].join();
                  const still = window.__box27 === k; window.__box27 = k;
                  return still && r.width > 50 && document.elementFromPoint(r.left + r.width * 0.2, r.top + r.height * 0.5) === c; }""", arg=e_["canvas"], timeout=10000)
                bx = pg.eval_on_selector(e_["canvas"], "c => { const r = c.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
                n_ = pg.evaluate(e_["lines"])
                pg.mouse.move(bx[0] + bx[2] * 0.2, bx[1] + bx[3] * y)
                pg.mouse.down()
                for i in range(1, 15):
                    pg.mouse.move(bx[0] + bx[2] * (0.2 + i * 0.04), bx[1] + bx[3] * y + (i % 3) * 3)
                    pg.wait_for_timeout(16)
                pg.mouse.up()
                pg.wait_for_function(f"() => ({e_['lines']})() > {n_}", timeout=5000)

            def photo27(pg):
                pg.set_input_files(e27["input"], files=[{"name": "hill.png", "mimeType": "image/png", "buffer": buf27.getvalue()}])
                pg.wait_for_function(e27["on"], timeout=15000)

            def signal27(ctx, on):
                """The Studio out of reach (its own address answers nothing), or back, as the browser says it: `online`."""
                if on:
                    ctx.unroute("**/api/drafts**")
                    for p_ in ctx.pages:
                        p_.evaluate("() => { window.dispatchEvent(new Event('online')); }")
                else:
                    ctx.route("**/api/drafts**", lambda r_: r_.abort("internetdisconnected"))

            def kept27(pg):
                """The Pad's Done, or Flip's back arrow and the flip opened again: what it says, if it says anything."""
                pg.wait_for_function(e27["kept"], timeout=8000)
                if ed27 == "Pad":
                    pg.click("#recordBtn")
                    pg.wait_for_function("() => !SkriblSavedDrafts.keeping()", timeout=15000)
                    pg.wait_for_timeout(150)
                    return pg.evaluate(SAID27)
                n_ = pg.evaluate(e27["lines"])
                pg.click(".editor-back")
                pg.wait_for_url(lambda u_: "/flip" not in u_, timeout=10000)
                open27(pg, lines=n_)
                return None

            def keep27(pg):
                """The piece kept as Done, or the back arrow, keeps it, and the page still here."""
                if ed27 == "Pad":
                    pg.click("#recordBtn")
                else:
                    pg.evaluate("() => { SkriblSavedDrafts.keepSelf(); }")

            def new27(pg):
                """New Skribl, by the menu's own buttons. (On the Pad a take ends before it can be pressed.)"""
                pg.click(e27["menu"])
                pg.wait_for_timeout(350)
                pg.click("#menuNewTile")
                pg.wait_for_timeout(350)
                pg.click(e27["start"])
                pg.wait_for_function(f"() => ({e27['lines']})() === 0", timeout=8000)
                pg.wait_for_timeout(500)

            def undo27(pg):
                pg.evaluate("() => { const a = [...document.querySelectorAll('.toast-action, .chip button')].find(x => x.textContent.trim() === 'Undo' && x.getClientRects().length); a.click(); }")

            SAYS27 = ["Kept on this device. Your Studio gets it when you\u2019re back online."]
            LONG27 = "the promise kept: New"
            who27 = story27(LONG27)
            if who27:
                try:
                    ctx, pg = browser_as(b, who27, "phone", "light", init=GATE27)
                    pg.goto(BASE + "/studio")
                    open27(pg)
                    ready27(pg)
                    photo27(pg)
                    line27(pg, 0.3)
                    signal27(ctx, False)
                    said27 = kept27(pg)
                    if ed27 == "Flip":
                        ready27(pg)
                    new27(pg)
                    line27(pg, 0.5)
                    line27(pg, 0.7)
                    pg.wait_for_function(e27["kept"], timeout=8000)
                    if ed27 == "Pad":
                        kept27(pg)
                    none27 = pieces27(who27, e27)
                    signal27(ctx, True)
                    want27 = [[1, True, False]] + ([[2, False, False]] if ed27 == "Pad" else [])
                    got27 = comes27(who27, e27, want27)
                    pg.wait_for_timeout(600)
                    left27 = pg.evaluate(LEFT27)
                    check(f"{ed27}: a drawing with a photo, "
                          + ("Done with no signal" if ed27 == "Pad" else "left by the arrow with no signal and opened again")
                          + ", then New and another drawn: once the signal is back the first is in the Studio, whole, its photo with it, and once; nothing of it is left to send",
                          none27 == [] and got27 == sorted(want27) and pieces27(who27, e27) == sorted(want27) and left27 == 0 and (ed27 == "Flip" or said27 == SAYS27),
                          json.dumps({"said": said27, "with no signal": none27, "the signal back": got27, "still kept to send": left27}))
                    close_ctx(ctx, pg)
                except Exception as exc:  # noqa: BLE001
                    stopped(27, exc)

            # A SAVE STILL ON ITS WAY WHEN NEW IS PRESSED (a phone, a song): it told the page, not the piece, when it landed,
            # and the next drawing was written over the first in the Studio. By Done (the Pad) and by the menu's Save.
            for how27 in (("Done", "the menu's Save") if ed27 == "Pad" else ("the menu's Save",)):
                who27 = story27("New before its save lands")
                if not who27:
                    continue
                try:
                    ctx, pg = browser_as(b, who27, "phone", "light", init=GATE27)
                    pg.goto(BASE + "/studio")
                    open27(pg)
                    ready27(pg)

                    line27(pg, 0.3)
                    if how27 != "Done" and ed27 == "Pad":
                        # (Done's own keeping is not what this reads: the Pad's take ends first, and lands.)
                        pg.click("#recordBtn")
                        pg.wait_for_function("() => !SkriblSavedDrafts.keeping() && !!SkriblSavedDrafts.current()", timeout=10000)
                        line27(pg, 0.4)
                        pg.click("#recordBtn")
                        pg.wait_for_function("() => !SkriblSavedDrafts.keeping()", timeout=10000)
                        first27 = 2
                    else:
                        first27 = 1
                    pg.evaluate(HOLD27, 3500)
                    if how27 == "Done":
                        pg.click("#recordBtn")
                    else:
                        pg.evaluate("() => { SkriblSavedDrafts.save(); }")
                    pg.wait_for_timeout(250)
                    new27(pg)
                    for y27 in (0.5, 0.6, 0.7):
                        line27(pg, y27)
                    comes27(who27, e27, [[first27, False, False]], secs=8)      # the first save has landed
                    pg.wait_for_timeout(300)
                    pg.evaluate(HOLD27, 0)
                    if ed27 == "Pad":
                        pg.click("#recordBtn")
                    if how27 != "Done":
                        pg.wait_for_function("() => !SkriblSavedDrafts.keeping()", timeout=10000)
                        pg.evaluate("() => SkriblSavedDrafts.save()")
                    want27 = [[first27, False, False], [3, False, False]]
                    got27 = comes27(who27, e27, want27, secs=8)
                    # (And nothing of it waits to be asked about the next time: the Studio has it.)
                    open27(pg)
                    pg.wait_for_timeout(1200)
                    asks27 = pg.evaluate(ASKS27)
                    check(f"{ed27}: New pressed while the drawing's own save ({how27}) is still on its way, and another drawn and saved: both are in the"
                          " Studio, the first as it was, and nothing is left waiting", got27 == sorted(want27) and asks27 == [],
                          json.dumps({"lines, by piece": got27, "wanted": sorted(want27), "asked the next time": asks27}))
                    close_ctx(ctx, pg)
                except Exception as exc:  # noqa: BLE001
                    stopped(27, exc)

            for no27 in (False, True):
                who27 = story27("New undone" + (", the record refused" if no27 else ""))
                if not who27:
                    continue
                try:
                    ctx, pg = browser_as(b, who27, "phone", "light", init=GATE27)
                    pg.goto(BASE + "/studio")
                    open27(pg)
                    ready27(pg)
                    if no27:
                        pg.evaluate("() => localStorage.setItem('__refuse27', JSON.stringify({ put: ['tostudio:'] }))")
                    line27(pg, 0.3)
                    signal27(ctx, False)
                    kept27(pg)
                    if ed27 == "Flip":
                        ready27(pg)
                    new27(pg)
                    undo27(pg)
                    pg.wait_for_function(f"() => ({e27['lines']})() === 1", timeout=8000)
                    pg.wait_for_timeout(900)
                    signal27(ctx, True)
                    got27 = comes27(who27, e27, [[1, False, False]])
                    # ...and drawn on after, it is that piece further along; and nothing of it is asked about the next time.
                    line27(pg, 0.6)
                    pg.wait_for_function(e27["kept"], timeout=8000)
                    kept27(pg)
                    on27 = comes27(who27, e27, [[2, False, False]])
                    open27(pg)
                    pg.wait_for_timeout(1200)
                    asks27 = pg.evaluate(ASKS27)
                    check(f"{ed27}: ...New undone while there is no signal{' (and this browser refusing the record)' if no27 else ''}: once it is back that is one piece, not two, drawn on it is that piece"
                          " further along, and nothing is left waiting", got27 == [[1, False, False]] and on27 == [[2, False, False]] and asks27 == [],
                          json.dumps({"the signal back": got27, "drawn on": on27, "asked the next time": asks27}))
                    close_ctx(ctx, pg)
                except Exception as exc:  # noqa: BLE001
                    stopped(27, exc)

            who27 = story27("undone after its save landed")
            if who27:
                try:
                    ctx, pg = browser_as(b, who27, "phone", "light", init=GATE27)
                    pg.goto(BASE + "/studio")
                    open27(pg)
                    ready27(pg)
                    line27(pg, 0.3)
                    pg.wait_for_function(e27["kept"], timeout=8000)
                    pg.evaluate(HOLD27, 2500)
                    keep27(pg)
                    pg.wait_for_timeout(250)
                    new27(pg)
                    landed27 = comes27(who27, e27, [[1, False, False]], secs=8)
                    pg.evaluate(HOLD27, 0)
                    pg.wait_for_timeout(300)
                    undo27(pg)
                    pg.wait_for_function(f"() => ({e27['lines']})() === 1", timeout=8000)
                    line27(pg, 0.6)
                    pg.wait_for_function(e27["kept"], timeout=8000)
                    keep27(pg)
                    pg.wait_for_function("() => !SkriblSavedDrafts.keeping()", timeout=15000)
                    on27 = comes27(who27, e27, [[2, False, False]], secs=6)
                    # ...the Studio's copy changed on another device, New and its Undo, and drawn on: both are kept.
                    st27 = elsewhere27(who27, "put", None)
                    new27(pg)
                    undo27(pg)
                    pg.wait_for_function(f"() => ({e27['lines']})() === 2", timeout=8000)
                    line27(pg, 0.8)
                    pg.wait_for_function(e27["kept"], timeout=8000)
                    keep27(pg)
                    pg.wait_for_function("() => !SkriblSavedDrafts.keeping()", timeout=15000)
                    both27 = comes27(who27, e27, [[2, False, False], [3, False, True]], secs=6)
                    check(f"{ed27}: ...New pressed while its save is on its way, and undone once it has landed: drawn on, it is that piece, never a second; and New undone,"
                          " a change made on another device is still not written over", landed27 == [[1, False, False]] and on27 == [[2, False, False]] and st27 == 200
                          and both27 == [[2, False, False], [3, False, True]], json.dumps({"landed": landed27, "undone, drawn on": on27, "changed elsewhere": both27}))
                    close_ctx(ctx, pg)
                except Exception as exc:  # noqa: BLE001
                    stopped(27, exc)

            # COME BACK TO WITH NO SIGNAL (a reload; the page knows its piece only by this browser's note, and cannot look at it).
            who27 = story27("come back to with no signal")
            if who27:
                try:
                    ctx, pg = browser_as(b, who27, "phone", "light", init=GATE27)
                    pg.goto(BASE + "/studio")
                    open27(pg)
                    ready27(pg)
                    line27(pg, 0.2)
                    pg.wait_for_function(e27["kept"], timeout=8000)
                    keep27(pg)
                    comes27(who27, e27, [[1, False, False]])
                    pg.wait_for_function("() => !SkriblSavedDrafts.keeping()", timeout=15000)
                    signal27(ctx, False)
                    open27(pg, lines=1)
                    ready27(pg)
                    line27(pg, 0.4)
                    pg.wait_for_function(e27["kept"], timeout=8000)
                    keep27(pg)
                    pg.wait_for_function("() => !SkriblSavedDrafts.keeping()", timeout=15000)
                    # The signal is back, and nothing told the page; kept again by the person.
                    ctx.unroute("**/api/drafts**")
                    line27(pg, 0.6)
                    pg.wait_for_function(e27["kept"], timeout=8000)
                    keep27(pg)
                    pg.wait_for_function("() => !SkriblSavedDrafts.keeping()", timeout=15000)
                    one27 = comes27(who27, e27, [[3, False, False]], secs=6)
                    # ...and the same again, with New before the signal: it goes from where it was kept, into its own piece.
                    signal27(ctx, False)
                    open27(pg, lines=3)
                    ready27(pg)
                    line27(pg, 0.8)
                    pg.wait_for_function(e27["kept"], timeout=8000)
                    keep27(pg)
                    pg.wait_for_function("() => !SkriblSavedDrafts.keeping()", timeout=15000)
                    new27(pg)
                    signal27(ctx, True)
                    two27 = comes27(who27, e27, [[4, False, False]])
                    check(f"{ed27}: ...a piece come back to with no signal and drawn on: kept once there is signal it is that piece, never a second; and with New"
                          " pressed first, the same", one27 == [[3, False, False]] and two27 == [[4, False, False]], json.dumps({"kept again": one27, "New first": two27}))
                    close_ctx(ctx, pg)
                except Exception as exc:  # noqa: BLE001
                    stopped(27, exc)

            # WHAT WAS KEPT FOR THE STUDIO GOES AS SOON AS THE STUDIO HAS IT ANOTHER WAY: the menu's Save; a draft opened over it.
            who27 = story27("had another way")
            if who27:
                try:
                    ctx, pg = browser_as(b, who27, "phone", "light", init=GATE27)
                    other_id = save_draft(who27, ed27.lower(), "Another", drawing(seed=3, n=40, flip=ed27 == "Flip"), thumb_of((124, 92, 255), (120, 90)))
                    pg.goto(BASE + "/studio")
                    open27(pg)
                    ready27(pg)
                    line27(pg, 0.3)
                    pg.wait_for_function(e27["kept"], timeout=8000)
                    signal27(ctx, False)
                    keep27(pg)
                    pg.wait_for_function("() => !SkriblSavedDrafts.keeping()", timeout=15000)
                    left27 = [pg.evaluate(LEFT27)]
                    ctx.unroute("**/api/drafts**")
                    pg.evaluate("() => SkriblSavedDrafts.save()")
                    pg.wait_for_timeout(500)
                    left27.append(pg.evaluate(LEFT27))
                    line27(pg, 0.5)
                    pg.wait_for_function(e27["kept"], timeout=8000)
                    signal27(ctx, False)
                    keep27(pg)
                    pg.wait_for_function("() => !SkriblSavedDrafts.keeping()", timeout=15000)
                    left27.append(pg.evaluate(LEFT27))
                    ctx.unroute("**/api/drafts**")
                    pg.evaluate("() => SkriblSavedDrafts.open()")
                    pg.wait_for_selector(".sdrafts-row", timeout=8000)
                    pg.evaluate("() => { const r = [...document.querySelectorAll('.sdrafts-row')].find(x => /Another/.test(x.innerText)); (r.querySelector('.sdrafts-open') || r.querySelector('button') || r).click(); }")
                    pg.wait_for_function("() => SkriblSavedDrafts.current() === " + json.dumps(other_id), timeout=12000)
                    pg.wait_for_timeout(500)
                    left27.append(pg.evaluate(LEFT27))
                    n27_ = len(who27.ctx.request.get(BASE + "/api/drafts").json()["items"])
                    open27(pg)
                    ready27(pg)
                    pg.wait_for_timeout(1200)
                    then27 = len(who27.ctx.request.get(BASE + "/api/drafts").json()["items"])
                    check(f"{ed27}: ...what was kept for the Studio is let go once the Studio has it another way: the menu's Save, and a draft opened over it (which files"
                          " it first); opened again, nothing more is sent", left27 == [1, 0, 1, 0] and then27 == n27_, json.dumps({"kept to send": left27, "pieces": [n27_, then27]}))
                    close_ctx(ctx, pg)
                except Exception as exc:  # noqa: BLE001
                    stopped(27, exc)

            for no27 in (False, True):
                who27 = story27("a file opened over it" + (", the record refused" if no27 else ""))
                if not who27:
                    continue
                try:
                    ctx, pg = browser_as(b, who27, "phone", "light", init=GATE27)
                    pg.goto(BASE + "/studio")
                    open27(pg)
                    ready27(pg)
                    line27(pg, 0.2)
                    line27(pg, 0.4)
                    line27(pg, 0.6)
                    file27 = pg.evaluate("() => JSON.stringify(" + ("serializeSkribl({ draft: true })" if ed27 == "Pad" else "serializeFlip()") + ")")
                    if ed27 == "Pad":
                        kept27(pg)      # (a take ends before New can be pressed; so those three lines are a piece of their own)
                    new27(pg)
                    line27(pg, 0.3)
                    signal27(ctx, False)
                    kept27(pg)
                    if ed27 == "Flip":
                        ready27(pg)
                    if no27:
                        # (Not kept for the Studio: taken away here, as a store that lost it.)
                        pg.evaluate("() => { localStorage.removeItem('skribl.drafts.tostudio'); }")
                    pg.set_input_files("#draftInput", files=[{"name": "three.skribl", "mimeType": "application/json", "buffer": file27.encode()}])
                    pg.wait_for_function(f"() => ({e27['lines']})() === 3", timeout=10000)
                    pg.wait_for_timeout(1200)
                    signal27(ctx, True)
                    want27 = [[1, False, False]] + ([[3, False, False]] if ed27 == "Pad" else [])
                    if no27:
                        open27(pg)
                        pg.wait_for_timeout(1200)
                        asks27 = pg.evaluate(ASKS27)
                        check(f"{ed27}: ...and where this browser could not keep it for the Studio, it is offered the next time", len(asks27) == 1 and asks27[0].startswith("Another drawing is waiting, left"), json.dumps(asks27))
                        close_ctx(ctx, pg)
                        continue
                    got27 = comes27(who27, e27, want27)
                    pg.wait_for_timeout(1500)
                    then27 = pieces27(who27, e27)
                    check(f"{ed27}: ...a file opened over it: once the signal is back it is in the Studio, once, and the file on the canvas makes no piece (nobody asked that)",
                          got27 == want27 and then27 == want27, json.dumps({"pieces": got27, "a moment on": then27, "wanted": want27}))
                    close_ctx(ctx, pg)
                except Exception as exc:  # noqa: BLE001
                    stopped(27, exc)

            who27 = story27("the other editor sends it")
            if who27:
                try:
                    ctx, pg = browser_as(b, who27, "phone", "light", init=GATE27)
                    pg.goto(BASE + "/studio")
                    open27(pg)
                    ready27(pg)
                    line27(pg, 0.3)
                    signal27(ctx, False)
                    kept27(pg)
                    line27(pg, 0.6)      # (...and drawn on since, on the canvas alone)
                    pg.wait_for_function(e27["kept"], timeout=8000)
                    pg.close()
                    ctx.unroute("**/api/drafts**")
                    pg = ctx.new_page()
                    open27(pg, other27)
                    got27 = comes27(who27, e27, [[1, False, False]])
                    # ...and its own editor opened after, by the Studio's Keep drawing, the drawing still on its canvas and
                    # further along: it stays, nothing is asked, and it is that piece.
                    pg.goto(BASE + e27["path"] + "?draft=" + who27.ctx.request.get(BASE + "/api/drafts").json()["items"][0]["id"], referer=BASE + "/studio")
                    pg.wait_for_function("(b) => document.readyState === 'complete' && !!(window.__skriblBoot && window.__skriblBoot[b]) && !!window.SkriblSavedDrafts", arg=e27["boot"], timeout=30000)
                    on27 = comes27(who27, e27, [[2, False, False]])
                    ask27 = pg.evaluate("() => { const a = document.querySelector('.sdrafts-ask'); return !!a && !a.hidden; }")
                    check(f"{ed27}: ...the page closed, and the other editor opened once there is signal: it goes from there; and come back to by the"
                          " Studio's Keep drawing, drawn on since on its own canvas: it stays, nothing is asked, and it is that piece, never a second",
                          got27 == [[1, False, False]] and on27 == [[2, False, False]] and not ask27, json.dumps({"the other editor": got27, "its own, further along": on27, "asked": ask27}))
                    close_ctx(ctx, pg)
                except Exception as exc:  # noqa: BLE001
                    stopped(27, exc)

            who27 = story27("two tabs")
            if who27:
                try:
                    ctx, pg = browser_as(b, who27, "phone", "light", init=GATE27)
                    pg.goto(BASE + "/studio")
                    open27(pg)
                    ready27(pg)
                    line27(pg, 0.3)
                    signal27(ctx, False)
                    kept27(pg)
                    if ed27 == "Flip":
                        ready27(pg)
                    p2 = ctx.new_page()
                    open27(p2, other27)
                    ready27(p2)
                    # (Each write held a second, so that the two would be on their way at once.)
                    ctx.unroute("**/api/drafts**")
                    for p_ in (pg, p2):
                        p_.evaluate(HOLD27, 1000)
                    for p_ in (pg, p2):
                        p_.evaluate("() => { window.dispatchEvent(new Event('online')); }")
                    got27 = comes27(who27, e27, [[1, False, False]])
                    p2.wait_for_timeout(2500)
                    then27 = pieces27(who27, e27)
                    check(f"{ed27}: ...two tabs open as the signal comes back, the canvas's own and the other editor's: one piece, not two",
                          got27 == [[1, False, False]] and then27 == got27, json.dumps({"first": got27, "a moment on": then27}))
                    close_ctx(ctx, pg)
                except Exception as exc:  # noqa: BLE001
                    stopped(27, exc)

            who27 = story27("two tabs of one editor")
            if who27:
                try:
                    ctx, pg = browser_as(b, who27, "phone", "light", init=GATE27)
                    pg.goto(BASE + "/studio")
                    open27(pg)
                    ready27(pg)
                    line27(pg, 0.3)
                    pg.wait_for_function(e27["kept"], timeout=8000)
                    p2 = ctx.new_page()
                    open27(p2, lines=1)
                    ready27(p2)
                    new27(p2)
                    line27(p2, 0.5)
                    line27(p2, 0.7)
                    signal27(ctx, False)
                    for p_ in (pg, p2):
                        if ed27 == "Pad":
                            p_.bring_to_front()
                            p_.click("#recordBtn")
                        else:
                            p_.evaluate("() => { SkriblSavedDrafts.keepSelf(); }")
                        p_.wait_for_function("() => !SkriblSavedDrafts.keeping()", timeout=15000)
                        p_.evaluate(HOLD27, 700)
                    ctx.unroute("**/api/drafts**")
                    for p_ in (pg, p2):
                        p_.evaluate("() => { window.dispatchEvent(new Event('online')); }")
                    want27 = [[1, False, False], [2, False, False]]
                    got27 = comes27(who27, e27, want27)
                    p2.wait_for_timeout(3500)
                    then27 = pieces27(who27, e27)
                    # ...and the second's, sent from the first's tab, drawn on in its own: that piece further along.
                    p2.bring_to_front()
                    line27(p2, 0.85)
                    p2.wait_for_function(e27["kept"], timeout=8000)
                    p2.evaluate("() => { SkriblSavedDrafts.keepSelf(); }")
                    on27 = comes27(who27, e27, [[1, False, False], [3, False, False]], secs=6)
                    check(f"{ed27}: ...two tabs of one editor, a drawing in each, both kept with no signal: as it comes back each is one piece, and drawn on it is still that piece",
                          got27 == want27 and then27 == want27 and on27 == [[1, False, False], [3, False, False]], json.dumps({"first": got27, "a moment on": then27, "drawn on": on27}))
                    close_ctx(ctx, pg)
                except Exception as exc:  # noqa: BLE001
                    stopped(27, exc)

            who27 = story27("closed while its save is on its way")
            if who27 and ed27 == "Pad":
                try:
                    ctx, pg = browser_as(b, who27, "phone", "light", init=GATE27)
                    pg.goto(BASE + "/studio")
                    open27(pg)
                    ready27(pg)
                    line27(pg, 0.3)
                    pg.evaluate(HOLD27, 20000)
                    pg.click("#recordBtn")
                    pg.wait_for_timeout(500)
                    pg.close()
                    none27 = pieces27(who27, e27)
                    pg = ctx.new_page()
                    open27(pg, lines=1)
                    got27 = comes27(who27, e27, [[1, False, False]], secs=9)
                    # ...and New pressed as it opens again, before it has gone: it is offered, not lost.
                    line27(pg, 0.6)
                    pg.evaluate(HOLD27, 20000)
                    pg.click("#recordBtn")
                    pg.wait_for_timeout(500)
                    pg.close()
                    pg = ctx.new_page()
                    open27(pg, lines=2)
                    new27(pg)
                    pg.wait_for_timeout(4500)
                    open27(pg)
                    pg.wait_for_timeout(1500)
                    asks27 = pg.evaluate(ASKS27)
                    on27 = pieces27(who27, e27)
                    check("Pad: ...the app closed while Done's save is still on its way: it goes by itself the next time the Pad opens, no tap asked; and New"
                          " pressed before it has gone, its last line is not lost: in the Studio, or offered",
                          none27 == [] and got27 == [[1, False, False]] and (on27 == [[2, False, False]] or len(asks27) == 1),
                          json.dumps({"closed": none27, "opened again": got27, "then New at once": on27, "asked": asks27}))
                    close_ctx(ctx, pg)
                except Exception as exc:  # noqa: BLE001
                    stopped(27, exc)

            who27 = story27("changed on another device")
            if who27:
                try:
                    ctx, pg = browser_as(b, who27, "phone", "light", init=GATE27)
                    pg.goto(BASE + "/studio")
                    open27(pg)
                    ready27(pg)
                    line27(pg, 0.3)
                    pg.wait_for_function(e27["kept"], timeout=8000)
                    kept27(pg)
                    comes27(who27, e27, [[1, False, False]])
                    if ed27 == "Flip":
                        ready27(pg)
                        pg.evaluate("() => SkriblSavedDrafts.keepSelf()")   # (taken up again, as its next leaving would)
                        pg.wait_for_function("() => !SkriblSavedDrafts.keeping() && !!SkriblSavedDrafts.current()", timeout=10000)
                    signal27(ctx, False)
                    line27(pg, 0.5)
                    pg.wait_for_function(e27["kept"], timeout=8000)
                    kept27(pg)
                    if ed27 == "Flip":
                        ready27(pg)
                    # Saved from another device: the Studio's copy is no longer the one this browser wrote.
                    r27 = elsewhere27(who27, "put", None)
                    new27(pg)
                    line27(pg, 0.7)
                    line27(pg, 0.8)
                    line27(pg, 0.9)
                    signal27(ctx, True)
                    got27 = comes27(who27, e27, [[1, False, False], [2, False, True]])
                    check(f"{ed27}: ...a piece the Studio has, drawn on with no signal and changed on another device meanwhile, then New: both are kept, this one as a copy",
                          r27 == 200 and got27 == [[1, False, False], [2, False, True]], json.dumps({"saved elsewhere": r27, "pieces": got27}))
                    close_ctx(ctx, pg)
                except Exception as exc:  # noqa: BLE001
                    stopped(27, exc)

            who27 = story27("somebody else")
            if who27:
                try:
                    else27 = member(b, f"{'y' if ed27 == 'Pad' else 'z'}oe", f"{'Yoe' if ed27 == 'Pad' else 'Zoe'} Else")
                    ctx, pg = browser_as(b, who27, "phone", "light", init=GATE27)
                    pg.goto(BASE + "/studio")
                    open27(pg)
                    ready27(pg)
                    line27(pg, 0.3)
                    signal27(ctx, False)
                    kept27(pg)
                    if ed27 == "Flip":
                        ready27(pg)
                    new27(pg)
                    line27(pg, 0.5)
                    pg.close()
                    ctx.unroute("**/api/drafts**")

                    def as27(p_):
                        ctx.clear_cookies()
                        ctx.add_cookies([{k: v for k, v in c.items() if k in ("name", "value", "domain", "path", "httpOnly", "sameSite", "secure", "expires")} for c in p_.ctx.cookies(BASE)])
                    as27(else27)
                    pg = ctx.new_page()
                    open27(pg, other27)
                    ready27(pg)
                    pg.wait_for_timeout(2500)
                    theirs27 = pieces27(else27, e27)
                    as27(who27)
                    open27(pg, other27)
                    got27 = comes27(who27, e27, [[1, False, False]])
                    check(f"{ed27}: ...somebody else signed in on that browser as the signal comes back is not sent it; signed in again, its own person is",
                          theirs27 == [] and got27 == [[1, False, False]], json.dumps({"somebody else's Studio": theirs27, "its own": got27}))
                    close_ctx(ctx, pg)
                except Exception as exc:  # noqa: BLE001
                    stopped(27, exc)

            for why27, no27 in (("the store will not keep it", {"put": ["tostudio:"]}), ("its photo on its way", None)):
                who27 = story27(why27)
                if not who27:
                    continue
                try:
                    ctx, pg = browser_as(b, who27, "phone", "light", init=GATE27)
                    pg.goto(BASE + "/studio")
                    open27(pg)
                    ready27(pg)
                    if no27 is None:
                        photo27(pg)
                    line27(pg, 0.3)
                    pg.wait_for_function(e27["kept"], timeout=8000)
                    if no27:
                        pg.evaluate("(n) => localStorage.setItem('__refuse27', JSON.stringify(n))", no27)
                    else:                      # (Flip lived this one from Dec 26: until then New took its photo)
                        pg.wait_for_timeout(1500)
                        pg.evaluate("(k) => localStorage.setItem('__refuse27', JSON.stringify({ get: [k] }))", e27["key"])
                        open27(pg, lines=1)
                        ready27(pg)
                        line27(pg, 0.6)
                    signal27(ctx, False)
                    kept27(pg)
                    if ed27 == "Flip":
                        ready27(pg)
                    new27(pg)
                    line27(pg, 0.5)
                    pg.wait_for_function(e27["kept"], timeout=8000)
                    pg.evaluate("() => localStorage.removeItem('__refuse27')")
                    ctx.unroute("**/api/drafts**")
                    pg.wait_for_timeout(400)
                    open27(pg)
                    pg.wait_for_selector(".othertab:not([hidden])", timeout=8000)
                    asked27 = pg.eval_on_selector(".othertab-words", "e => e.textContent")
                    pg.click(".othertab-later")
                    want27 = [[1, False, False]] if no27 else [[2, True, False]]
                    got27 = comes27(who27, e27, want27)
                    check(f"{ed27}: ...{why27} ({'this browser refuses the record' if no27 else 'the store has not given it back'}) as New is pressed: it waits, is offered the next time, and Keep for later puts it in the Studio whole",
                          asked27.startswith("Another drawing is waiting") and got27 == want27, json.dumps({"asked": asked27, "pieces": got27}))
                    close_ctx(ctx, pg)
                except Exception as exc:  # noqa: BLE001
                    stopped(27, exc)

            who27 = story27("a full Studio")
            if who27:
                try:
                    tiny27 = thumb_of((124, 92, 255), (120, 90))
                    for k in range(100):
                        save_draft(who27, "pad", f"Piece {k}", drawing(seed=k, n=6), tiny27)
                    ctx, pg = browser_as(b, who27, "phone", "light", init=GATE27)
                    pg.goto(BASE + "/studio")
                    open27(pg)
                    ready27(pg)
                    line27(pg, 0.2)
                    line27(pg, 0.5)
                    kept27(pg)
                    if ed27 == "Flip":
                        ready27(pg)
                    new27(pg)
                    pg.wait_for_timeout(600)
                    open27(pg)
                    FULL27 = "A drawing is waiting on this device. Your Studio is full. Release a piece, or delete one, to make room for this one."
                    try:
                        pg.wait_for_function("(w) => [...document.querySelectorAll('.toast, #toast, .chip, #flipChip')].some(e => e.getClientRects().length && +getComputedStyle(e).opacity > 0.5 && e.innerText.trim() === w)", arg=FULL27, timeout=12000)
                    except Exception:  # noqa: BLE001 -- the row says what was said
                        pass
                    told27 = pg.evaluate(SAID27)
                    n_was = db("select count(*) from skribl_drafts where user_id = (select public_id from social_people where handle = ?)", (who27.handle,))[0][0]
                    gone27 = elsewhere27(who27, "delete", "Piece 7")
                    open27(pg)
                    t27, n_now = time.time(), 0
                    while time.time() - t27 < 14 and n_now != 100:
                        pg.wait_for_timeout(300)
                        n_now = db("select count(*) from skribl_drafts where user_id = (select public_id from social_people where handle = ?)", (who27.handle,))[0][0]
                    top27 = who27.ctx.request.get(BASE + "/api/drafts").json()["items"][0]
                    p_ = who27.ctx.request.get(BASE + "/api/drafts/" + top27["id"]).json().get("payload") or {}
                    lines27 = sum(len(f.get("strokeGroups") or []) for f in p_.get("frames") or [])
                    check(f"{ed27}: ...a full Studio, and New: opened again it says a drawing is waiting on this device, and why; once there is room it goes",
                          told27 == [FULL27] and n_was == 100 and gone27 in (200, 204) and n_now == 100 and lines27 == 2,
                          json.dumps({"said": told27, "one deleted": gone27, "drafts": [n_was, n_now], "the newest's lines": lines27}))
                    close_ctx(ctx, pg)
                except Exception as exc:  # noqa: BLE001
                    stopped(27, exc)

    if part(9, "no page errors, no console errors, no CSP violations"):
        # (26 and 27 have the store refuse on purpose, and the editors name it in the console by their own rule.)
        real = [e for e in ERRS if "refused by the row" not in e]
        check("no page errors, console errors or CSP violations on any page this suite opened", not real, "; ".join(real[:6]))

    b.close()

bad = [(n, d) for ok, n, d in results if not ok]
print("\n" + "=" * 62)
print(f"{len(results) - len(bad)}/{len(results)} passed"
      + (("  FAILURES: " + "; ".join(n for n, _ in bad)) if bad else ""))
sys.exit(1 if bad else 0)
