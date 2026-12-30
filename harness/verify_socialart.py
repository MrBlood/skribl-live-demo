#!/usr/bin/env python3
"""Art posts on the Skribl site (the map, part three: the owner's "all yes,
go", Dec 8; docs/SOCIAL-SITE.md sections 81 and 82), through the demo's own
server, with Chromium's virtual authenticator for the site's people.

  1. POSTING AS ART (posts.post_new, {"art": true, "title"}): a new drawing
     alone, its title tidied to one line and kept as its drawing's title in
     Skribl (so its player says it too), "Untitled" when blank or not sent;
     refused, nothing made, with words, a quote, a draw-back or an older
     drawing beside it, a title past 80 or with a hidden character, "art"
     anything but true, no drawing; signed out, without the page's token.
     The data: kept as art, no words of its own; the CHECK refuses words on
     an art post.
  2. THE HEAD (round five's c, the gold pill): on Home, a profile's Posts and
     the art's own page, a phone and a desk, light and dark: its title where
     a post's name is (17px, 700, italic), the Art pill beside it (24px tall;
     art's palette and the word Art; gold as approved, its words 4.5:1 and
     more, its line drawn round it), the artist, @handle and when under it;
     its row has no cloud; a post beside it as it was; the card named by its
     title; the page's tab "<title> by <name> on Blooby"; its player at
     /s/<id> says the same title.
  3. THE TAPS: the face and the artist's name open their page, the time the
     post's, each 44px to a finger, none over another; a tap on the title
     opens the post.
  4. NO WORD REPLIES (comments.On.quiet): a comment, a drawn answer and a
     reply on an art post refused (403, art_quiet), its maker's too, nothing
     kept, nothing made in Skribl; its page and a comment's page on it offer
     no box, no "Say something" and no Reply, and a comment from before still
     reads; hearts, reposts, quotes and draw-backs as on any post; a post
     beside it still takes words.
  5. THE THIRD DOOR GOES (art.py, step 2c): a drawing shown outside a post
     that everybody can see, with a heart, a comment, a bookmark and a quote,
     becomes an art post through `flask social art --write` (without --write
     it only counts): marked art, no words, by its maker, at the moment it
     was made, its title Skribl's, everything on it moved to the post; its
     old page goes on to the post; on Home with the gold pill; its comment
     still reads and takes no answer; one kept to its link is left as it
     was, its maker's alone; a second run finds nothing; one its maker's eye
     shows waits like any other, and the next run makes it art; each start
     runs it after the people's words (gunicorn.conf.py).
  7. POST AS ART FROM THE EDITORS (step 2b, round six's A): Make, nothing
     written, then Draw: the Post sheet offers art, chosen (the pill, its
     line, the title first, Post as art with the palette), on the title's
     edges, its words at 4.5:1 light and dark; switching both ways; posting
     says Posting…, a refusal said in the sheet with Try again, which posts
     once; the art's page opens and Make keeps nothing; words first, it starts
     on Add to a post, which hands the drawing back; Flip too; never drawing
     back, nor on a face, a paper or a tune.
  8. THE GALLERY IS ART, ON ITS WALL (step 3; round three's b): everyone's
     Gallery (New, Hot, Moving), a person's Gallery tab and the first
     visit's six hold art alone (an art post, and a drawing shown outside a
     post that waits to be made art), never a post with words, a quote or a
     draw-back; Search holds every drawing still, and the Gallery's own box
     finds art; art's tile says its title (15px, 600, italic) and "name ·
     time" (13px, the second ink), each at 4.5:1 and more, and at the end of
     that line the pen and its count (round seven's a), no other count, named
     "<title>, art by <name>, drawn in <time>, 1 draw-back" and no more; the
     Gallery's grids wear the wall (30px rows,
     18px across, no tile behind, one crisp edge round the picture), Search's
     keeps its tiles, art's tile among them with its title; a person's empty
     Gallery says art.
  9. SKRIBL'S GALLERY AT THE SITE'S OWN ADDRESS (step 4, piece one; the
     server names 127.0.0.1 the site's address for the run, every other
     section asking at localhost): Skribl's listing there is the site's
     Gallery, newest first; at the demo's name Skribl's own; its search finds
     art by its title; a mute narrows it; Skribl's Gallery page sends people
     to the site's Gallery there, in Skribl's own app too (since Dec 13,
     app.py `own_app`; in a browser: 11).
 10. POSTING FROM SKRIBL'S OWN APP THERE (step 4, piece two; round nine):
     signed out, the Pad's Post is a sheet that asks to sign in, in the
     site's words, over the drawing's picture, phone and desk, light and
     dark, its words at 4.5:1 and more; Keep drawing, and the drawing there
     after going to sign in; signed in, Make's two ways; Post as art refused
     once (Try again, the same key), then posted, its page opened and a step
     back finding the Pad as it was left; Add to a post into Make, then posted
     with words; back
     from signing in with ?post=1; Flip the same; the demo's name Skribl's
     own, and Make never carrying it.
 11. SKRIBL'S PAGES USE THE SITE'S PLACES THERE (the cohesion review's
     second decision, the owner's "All yes", Dec 9): the Pad's and Flip's
     own pages, come to from a page of the site, lead with a ‹ in the place
     and at the size of Make's ✕, the name beside it where Make's has it,
     phone and desk; laid out once (read on every frame from the first, the
     name never moves); its ink the header's own, 4.5:1 and more, light and
     dark; with nothing before, in a browser or in Skribl's own app, no ‹
     and the header as it was; in Skribl's own app, the ☰'s door to Blooby
     ("Blooby", or "Sign in to Blooby"), none in a browser; pressed, back where you came from, the drawing kept; the ☰'s
     Library the Studio, signed in and out (the Pad's nib; docs/SOCIAL-SITE.md
     sections 112 and 118), and Public gallery "Gallery",
     "Everyone's art on Blooby", the same tile and row as before, going
     there; Skribl's
     /gallery to the site's Gallery and /library to the Studio, signed out
     through Sign in and back to it, in Skribl's own app as in a browser
     (since Dec 13); the demo's own name as it was.
 12. A DRAWING'S LINK THERE SHOWS THE WAY TO BLOOBY (the fifth decision):
     "‹ Blooby", Skribl's own pill, 36px tall at the corner, 7:1 and more off
     the paint, light and dark, going to the drawing's post (the owner's
     "All yes" to the link mock, Dec 9), to its own page where it is shown
     outside a post, and Home for one nobody on the site made; pressed, it
     goes there; "✶ Make your own" opening
     Make on Home, signed out too, the address forgetting the ask; the ⋯'s
     Gallery the site's, named as the ☰ names it; your own drawing's "Back
     to Pad" still the Pad's; Skribl's own app there the same (since Dec
     13); the demo's own name as it was.
 13. A POST'S LINK, SHARED (the owner's "All yes" to the link mock, Dec 9):
     a post's page carries a preview card (the drawing's picture as
     Skribl's own card, its title or its words, who made it on Blooby; a
     post of words alone, its words and Blooby's own picture), the picture
     answering anybody; a post's ⋯ offers "Copy drawing link" under Copy
     link where there is a drawing (two lines, 4.5:1 and more, light and
     dark), none on words alone; it puts the drawing's own link on the
     clipboard, whose "‹ Blooby" leads back to the post.
 14. THE STRIP UNDER A SHARED DRAWING THERE (the owner, Dec 10: 'Just
     "blooby." No blooby icon'): the card the Pad, Flip and Make's Pad paint
     at the site's address wears the site's word under the drawing, its
     purple and its blush period, no star and no "Skribl Pad", centred, its
     tail clear of the edge, in Skribl's own app there too (since Dec 13);
     the demo's own name keeps Skribl's star and name. Read off the card's
     paint.
  6. NO PAGE ERRORS, NO CONSOLE ERRORS AND NO CSP VIOLATIONS (run last).

SOCIALART_PART=<n>[,<m>] runs those sections only (calibration); a section
makes the people and posts it needs. Every row was shown red by breaking one
part and green as built: DECISIONS.md, "Art posts, step 2a".
"""
import html as html_lib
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

from assertions import make_check
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
PART = os.environ.get("SOCIALART_PART", "")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nSOCIALART {n} — {label}")
    return True


def stopped(n, exc):
    """A section whose steps could not go on (a control not there, a page that
    never came) says so as a red row, and the run goes on to the next."""
    check(f"section {n} ran to its end", False, str(exc).splitlines()[0][:200] if str(exc) else repr(exc))


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence art posts work.")
    raise SystemExit(77)
try:
    import webauthn  # noqa: F401  -- the site's own dependency (constraints.txt)
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc} (pip install -r constraints.txt --require-hashes)")
    raise SystemExit(77)


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ---- the demo's own server, with what the site's people need -------------------
TMP = tempfile.mkdtemp(prefix="socialart-")
DB = os.path.join(TMP, "site.db")
OWN = owndb.fresh(DB)
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=OWN.url, SECRET_KEY="verify-socialart-" + secrets.token_hex(8),
           SKRIBL_CSRF_PROTECT="1", SKRIBL_SOCIAL_FIRST_INVITE=FIRST, SKRIBL_STAND_IN="0",
           SKRIBL_TRUSTED_PROXIES="1", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000",
           # THE SITE'S OWN ADDRESS (section 9), as blooby.app is: 127.0.0.1 here. Every other section asks at
           # localhost, which keeps the demo's name. Unlocked: the lock is verify_lock's (app.py, _site_lock).
           SKRIBL_SOCIAL_HOME_HOSTS="127.0.0.1", BLOOBY_LOCK="0")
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

# A PHONE IS A TOUCH PHONE (WORKING-AGREEMENTS): is_mobile and has_touch.
PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=1, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1280, "height": 860}, device_scale_factor=1)
# A DESK WHERE THE PAD'S SHEET IS SHORTER THAN ITS ROOM, for the switch's glide (section 7's 9): since Plays (Dec 20)
# put its row under the speed's, the sheet in a post box is as tall as an 860px window lets it be, and Post stays put
# there as on a phone; what is read is Post riding the sheet's foot, so the window is taller.
DESK_TALL = dict(viewport={"width": 1280, "height": 1000}, device_scale_factor=1)
ERRS = []
WATCH = ("document.addEventListener('securitypolicyviolation', e => "
         "(window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));")
_addr = [0]


def address():
    _addr[0] += 1
    return f"10.{120 + _addr[0] // 250}.{_addr[0] % 250}.9"


def db(sql, args=()):
    con = OWN.connect()
    try:
        return con.execute(sql, args).fetchall()
    finally:
        con.close()


def db_write(sql, args=()):
    con = OWN.connect()
    try:
        con.execute(sql, args)
        con.commit()
    finally:
        con.close()


def cli(*args):
    out = subprocess.run([sys.executable, "-m", "flask", "--app", "app", "social", *args, "--base", BASE],
                         cwd=ROOT, env=ENV, capture_output=True, text=True, timeout=120)
    return out.stdout.strip().splitlines()[-1] if out.returncode == 0 else None


def drawing(n=40, seed=0, size=(816, 612), step=30):
    """A small drawing, as the Pad's Add hands one back: `n` points `step` ms apart."""
    pts = [{"x": round(408 + math.cos((i + seed) / 9) * (30 + i * 3) * (1 if n <= 60 else 60 / n), 1),
            "y": round(306 + math.sin((i + seed) / 9) * (30 + i * 3) * (1 if n <= 60 else 60 / n), 1),
            "color": "#7c5cff", "size": 6 + (i % 4), "t": i * step, "start": i == 0} for i in range(n)]
    return {"version": 2, "schemaVersion": 2, "playbackMode": "replay",
            "canvasSize": {"cssWidth": size[0], "cssHeight": size[1]},
            "frames": [{"strokes": pts, "strokeGroups": [len(pts)], "background": {"color": "#f6f2ea"}}]}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **kw):
        return None


class Client:
    """The site's own requests, without a browser, as a signed-in person (or
    nobody)."""

    def __init__(self, cookies=None, xff=None, origin=BASE):
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()), _NoRedirect())
        self.xff = xff or address()
        self.origin = origin
        self.token = None
        self.cookie_header = "; ".join(f"{c['name']}={c['value']}" for c in (cookies or []))

    def _req(self, method, path, body=None, headers=None, form=None):
        h = {"X-Forwarded-For": self.xff}
        if self.cookie_header:
            h["Cookie"] = self.cookie_header
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            h["Content-Type"] = "application/json"
        if form is not None:
            data = urllib.parse.urlencode(form).encode()
            h["Content-Type"] = "application/x-www-form-urlencoded"
        if method == "POST" and self.origin:
            h["Origin"] = self.origin
        h.update(headers or {})
        req = urllib.request.Request(BASE + path, data=data, method=method, headers=h)
        try:
            with self.op.open(req, timeout=60) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")

    def get(self, path):
        st, text = self._req("GET", path)
        m = re.search(r'<meta name="social-csrf" content="([^"]+)"', text)
        if m:
            self.token = m.group(1)
        return st, text

    def post_json(self, path, body, token=None):
        st, text = self._req("POST", path, body=body, headers={"X-Social-CSRF": self.token or "" if token is None else token})
        try:
            return st, json.loads(text)
        except ValueError:
            return st, text

    def post_form(self, path, form):
        return self._req("POST", path, form=dict(form, csrf=self.token or ""))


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

    def client(self):
        return Client(cookies=self.ctx.cookies(BASE), xff=self.xff)

    def csp(self):
        try:
            return self.pg.evaluate("() => window.__csp || []")
        except Exception:
            return []


def browser_as(b, who, screen="phone", scheme="light", reduced=False, init=None):
    kw = {"reduced_motion": "reduce"} if reduced else {}
    ctx = b.new_context(color_scheme=scheme, extra_http_headers={"X-Forwarded-For": who.xff if who else address()},
                        **({"phone": PHONE, "desk-tall": DESK_TALL}.get(screen, DESK)), **kw)
    ctx.add_init_script(WATCH)
    for s in ([init] if isinstance(init, str) else (init or [])):
        ctx.add_init_script(s)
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
    """Somebody who joined through an invite (the first through the first
    invite code), signed in, in a browser of their own."""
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


def someone(b, handle, name):
    return _people.get(handle) or member(b, handle, name)


# A drawing posted from the Pad on its own page (Make's Draw), as the Pad posts
# it: Skribl's API, as the person signed in, its own token from its own cookie.
PAD = """async ([title, vis, seed]) => {
  await fetch('/api/skribls?limit=1', { credentials: 'same-origin' });
  const tok = (document.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || '';
  const pts = Array.from({ length: 30 }, (_, i) => ({ x: 300 + i * 6, y: 300 + Math.sin((i + seed) / 3) * 60,
    color: '#7c5cff', size: 8, t: i * 30, start: i === 0 }));
  const r = await fetch('/api/skribls', { method: 'POST', credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': decodeURIComponent(tok) },
    body: JSON.stringify({ title, visibility: vis, version: 2, schemaVersion: 2, playbackMode: 'replay',
      canvasSize: { cssWidth: 816, cssHeight: 612 }, frames: [{ strokes: pts, strokeGroups: [pts.length] }] }) });
  const j = await r.json().catch(() => ({})); return [r.status, j.id || null]; }"""


def make_post(who, words, seed=0, payload=None):
    """A post as Home's composer sends one: its public id, or None."""
    c = who.client()
    c.get("/")
    st, j = c.post_json("/posts", {"words": words, "payload": payload or drawing(seed=seed)})
    return j.get("post") if st == 200 and isinstance(j, dict) else None


def make_drawing(who, title, seed=0, vis="public"):
    """A drawing from the Pad (shown in the gallery when public): its skribl's public id, or None."""
    who.pg.goto(BASE + "/")
    st, sid = who.pg.evaluate(PAD, [title, vis, seed])
    return sid if st == 201 else None


def page_of(on):
    kind, oid = on
    return f"/{'p' if kind == 'p' else 'b'}/{oid}"


def block(who, handle):
    c = who.client()
    c.get("/")
    return c.post_json(f"/@{handle}/block", {})[0]


def skribl_of(post):
    got = db("select skribl_id from social_posts where public_id = ?", (post or "",))
    return got[0][0] if got else None


def ready(pg):
    """The page and its deferred scripts (they have all run once it is complete)."""
    pg.wait_for_function("() => document.readyState === 'complete' && !!window.SocialSheet", timeout=15000)


def go(pg, path, wait=300):
    r = pg.goto(BASE + path)
    ready(pg)
    pg.wait_for_timeout(wait)
    return r.status if r else None


def card(post):
    return f'.post-card[data-post="{post}"]'



# ---- the census of words and targets (verify_sociallikes' READ) -----------------
READ = r"""(sel) => {
  const rgba = s => { const m = (s.match(/[\d.]+/g) || []).map(Number), k = /^color\(srgb/.test(s) ? 255 : 1;
    return m.length >= 3 ? [m[0] * k, m[1] * k, m[2] * k, m.length > 3 ? m[3] : 1] : null; };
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
  const SKRIBLS = '.skribl-inline, .skribl-inline-line, #skriblGallery, .skribl-face';
  const out = { read: 0, low: [], small: [], fields: [], lowest: 99, words: [] };
  const roots = [...document.querySelectorAll(sel || 'main, header.top, nav.nav')];
  roots.forEach(root => root.querySelectorAll('*').forEach(e => {
    if (!e.getClientRects().length || e.closest('[hidden], .words, .sr, ' + SKRIBLS)) return;
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (!own) return;
    const r = e.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) return;
    const c = document.elementFromPoint(Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), Math.min(innerHeight - 1, Math.max(0, r.top + r.height / 2)));
    if (!c || !(c === e || e.contains(c) || c.contains(e))) return;
    let op = 1; for (let n = e; n && n !== document.documentElement; n = n.parentElement) op *= +getComputedStyle(n).opacity;
    const fg = rgba(getComputedStyle(e).color); fg[3] *= op;
    const g = ground(e), col = over(fg, g), k = ratio(col, g);
    out.read++;
    out.words.push(e.textContent.trim().slice(0, 24));
    if (k < out.lowest) out.lowest = Math.round(k * 100) / 100;
    if (k < 4.5) out.low.push((e.className || e.tagName) + ' "' + e.textContent.trim().slice(0, 30) + '" ' + k.toFixed(2));
  }));
  document.querySelectorAll('a[href], button, input, textarea, select, [role=button]').forEach(e => {
    if (!e.getClientRects().length || e.closest('[hidden], .words, .sr, ' + SKRIBLS)) return;
    if (sel && !e.closest(sel)) return;
    if (e.matches('input[type=radio]')) return;
    const r = e.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight) return;
    if (r.width < 44 || r.height < 44) out.small.push((e.className || e.tagName) + ' "' + (e.textContent || e.value || '').trim().slice(0, 20) + '" ' + Math.round(r.width) + 'x' + Math.round(r.height));
  });
  document.querySelectorAll('input[type=text], input:not([type]), input[type=search], textarea, select').forEach(e => {
    if (!e.getClientRects().length) return;
    const fs = parseFloat(getComputedStyle(e).fontSize); if (fs < 16) out.fields.push((e.id || e.name) + ' ' + fs + 'px');
  });
  return out; }"""

# ---- what the suite reads ---------------------------------------------------------
def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])


def ratio(a, b):
    x, y = lum(a), lum(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


def rgb(s):
    m = [float(x) for x in re.findall(r"[\d.]+", s or "")]
    return tuple(round(v) for v in m[:3]) if len(m) >= 3 else None


#: The gold the owner approved (round five's c, Dec 8), as a browser resolves it.
GOLD = {"light": {"fill": (255, 240, 191), "ink": (110, 75, 0), "line": (233, 185, 58)},
        "dark": {"fill": (58, 46, 14), "ink": (255, 215, 116), "line": (138, 106, 28)}}

# An art card's head and row, as painted: its title, the pill and its icon, the line under it, the row.
HEAD = r"""(sel) => {
  const box = document.querySelector(sel); if (!box) return null;
  const t = box.querySelector('.art-title'), tag = box.querySelector('.art-tag'), sub = box.querySelector('.post-head .post-sub, .art-who .post-sub');
  const cs = e => getComputedStyle(e), r = e => { const b = e.getBoundingClientRect(); return [b.left, b.top, b.width, b.height]; };
  const ground = e => { for (let n = e; n; n = n.parentElement) { const c = cs(n).backgroundColor;
    if (c && !/rgba\(0, 0, 0, 0\)|transparent/.test(c)) return c; } return 'rgb(255, 255, 255)'; };
  const lab = (box.getAttribute('aria-labelledby') || '').split(' ').map(id => (document.getElementById(id) || {}).textContent || '').join(' ').trim();
  const row = box.querySelector('.post-row');
  return { title: t && t.textContent, titleFont: t && [cs(t).fontSize, cs(t).fontWeight, cs(t).fontStyle], titleInk: t && cs(t).color,
           titleGround: t && ground(t), name: !!box.querySelector('.post-head .post-name'),
           tag: tag && { words: tag.textContent.trim(), box: r(tag), fill: cs(tag).backgroundColor, ink: cs(tag).color,
                         line: cs(tag).boxShadow, icon: (() => { const i = tag.querySelector('svg'); return i ? [i.getBoundingClientRect().width,
                         i.getBoundingClientRect().height, i.querySelectorAll('path, circle').length] : null; })(),
                         size: cs(tag).fontSize, weight: cs(tag).fontWeight, ground: ground(tag.parentElement) },
           sub: sub && sub.textContent.replace(/\s+/g, ' ').trim(), label: lab,
           cloud: row ? row.querySelectorAll('a.post-count:not(.db-pen), button.post-count[data-cm-new]').length : null,
           pen: row ? row.querySelectorAll('[data-drawback]').length : null, heart: row ? row.querySelectorAll('.lk-heart').length : null,
           repost: row ? row.querySelectorAll('.rp-btn').length : null };
}"""


def press(pg, sel):
    """A finger on a phone (a touch phone taps), a click on a desk."""
    loc = pg.locator(sel).first
    if pg.evaluate("() => matchMedia('(pointer: coarse)').matches"):
        loc.tap(timeout=5000)
    else:
        loc.click(timeout=5000)


def art_post(who, title, payload=None, seed=0):
    """An art post as the Post sheet will send one: (status, answer)."""
    c = who.client()
    c.get("/")
    body = {"art": True, "payload": payload or drawing(seed=seed)}
    if title is not None:
        body["title"] = title
    return c.post_json("/posts", body)


def kept_title(post):
    """The title Skribl keeps for a post's drawing (its player's)."""
    got = db("select k.title from skribl_posts k join social_posts s on s.skribl_id = k.public_id where s.public_id = ?",
             (post or "",))
    return got[0][0] if got else None


def counts():
    return (db("select count(*) from social_posts")[0][0], db("select count(*) from skribl_posts")[0][0],
            db("select count(*) from social_comments")[0][0])


with sync_playwright() as p:
    b = p.chromium.launch()
    # The scene every section reads: Kit's post (words and a drawing), Ana's art.
    kit = someone(b, "kit", "Kit Park")
    ana = someone(b, "ana", "Ana Ruiz")
    theo = someone(b, "theo", "Theo Lane")
    kit_post = make_post(kit, "Biscuit sat still for two whole minutes. A record.", seed=4)
    st, j = art_post(ana, "  The cat,\n  in one   go ", seed=3)
    art = j.get("post") if st == 200 and isinstance(j, dict) else None
    TITLE = "The cat, in one go"

    # ------------------------------------------------------------------ 1
    if part(1, "posting as art: a new drawing alone, under its title"):
        try:
            check("an art post is made from a new drawing with {art: true, title}", st == 200 and art and j.get("go"),
                  f"{st} {j}")
            row = db("select is_art, words, is_quote, is_drawback, skribl_id from social_posts where public_id = ?",
                     (art or "",))
            check("it is kept as art, with no words of its own, no quote and no draw-back",
                  row and row[0][0] == 1 and row[0][1] == "" and not row[0][2] and not row[0][3], row)
            check("its title is tidied to one line and kept as its drawing's own title in Skribl",
                  kept_title(art) == TITLE, kept_title(art))
            kept_copy = db("select title from social_posts where public_id = ?", (art or "",))
            check("...and on the post too, the site's copy, for Search", kept_copy == [(TITLE,)], kept_copy)
            def searched(q):
                st_q, txt = Client()._req("GET", "/explore/more?show=everyone&sort=new&q=" + urllib.parse.quote(q))
                html_q = json.loads(txt).get("html", "") if st_q == 200 else ""
                st_s, page_s = Client()._req("GET", "/search?q=" + urllib.parse.quote(q))
                return (f'data-post="{art}"' in html_q, st_s == 200 and f'data-post="{art}"' in page_s)
            check("Search finds it by its title, in the Gallery's search and on Search's own page",
                  searched("in one go") == (True, True), searched("in one go"))
            vis = db("select visibility from skribl_posts where public_id = ?", (row[0][4] if row else "",))
            check("its drawing is unlisted in Skribl, as every post's (the site's own Gallery shows it)",
                  vis and vis[0][0] == "unlisted", vis)
            st2, j2 = art_post(ana, "   ", seed=5)
            st3, j3 = art_post(ana, None, seed=6)
            check("left blank, or not sent, it is Untitled (the owner's \"Untitled if blank\")",
                  st2 == 200 and st3 == 200 and kept_title(j2.get("post")) == "Untitled"
                  and kept_title(j3.get("post")) == "Untitled"
                  and db("select title from social_posts where public_id in (?, ?)", (j2.get("post"), j3.get("post")))
                  == [("Untitled",), ("Untitled",)], f"{st2} {kept_title(j2.get('post'))}; {st3}"
                  f" {kept_title(j3.get('post'))}")
            before = counts()
            c = ana.client()
            c.get("/")
            refused = []
            for body, err, why in (
                    ({"art": True, "title": "x", "words": "Hello", "payload": drawing()}, "art_alone", "with words"),
                    ({"art": True, "title": "x", "quote": kit_post, "payload": drawing()}, "art_alone", "beside a quote"),
                    ({"art": True, "title": "x", "draw_back": kit_post, "payload": drawing()}, "art_alone", "as a draw-back"),
                    ({"art": True, "title": "x", "skribl": "s" * 10}, "art_alone", "with an older drawing"),
                    ({"art": True, "title": "x" * 81, "payload": drawing()}, "title_long", "with a title past 80"),
                    ({"art": True, "title": "Cat‮hidden", "payload": drawing()}, "title_chars", "with a hidden character"),
                    ({"art": "yes", "title": "x", "payload": drawing()}, "bad", "when art is anything but true"),
                    ({"art": True, "title": "x"}, "empty", "with no drawing")):
                s_, j_ = c.post_json("/posts", body)
                refused.append((why, s_, j_.get("error") if isinstance(j_, dict) else j_, err))
            check("refused, each saying why: with words, beside a quote, as a draw-back, with an older drawing, a title"
                  " past 80, a hidden character, art anything but true, no drawing",
                  all(s_ == 400 and e == err for _, s_, e, err in refused), refused)
            s_, j_ = c.post_json("/posts", {"art": True, "title": "x", "payload": drawing()}, token="")
            s2_, j2_ = Client().post_json("/posts", {"art": True, "title": "x", "payload": drawing()})
            check("refused without the page's token, and signed out", s_ == 403 and s2_ in (401, 403), f"{s_} {s2_}")
            check("nothing made by any refusal: no post, no drawing in Skribl", counts() == before, f"{before} {counts()}")
            try:
                db_write("update social_posts set words = 'Hello' where public_id = ?", (art,))
                held = False
            except owndb.IntegrityError as exc:
                held = "ck_social_posts_art_alone" in str(exc)
            check("the database refuses words on an art post (ck_social_posts_art_alone)", held)
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(1, exc)

    # ------------------------------------------------------------------ 2
    if part(2, "the head: the title, the gold pill and the artist, on Home, Posts and its page"):
        try:
            seen = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    tag = f"{screen} {scheme}"
                    ctx, pg = browser_as(b, theo, screen, scheme, reduced=True)
                    go(pg, "/?show=everyone", 900)
                    seen[(tag, "home")] = pg.evaluate(HEAD, card(art))
                    seen[(tag, "post")] = pg.evaluate(HEAD, card(kit_post))
                    go(pg, "/@ana", 900)
                    seen[(tag, "posts")] = pg.evaluate(HEAD, card(art))
                    go(pg, "/p/" + art, 900)
                    seen[(tag, "page")] = pg.evaluate(HEAD, ".post-page")
                    seen[(tag, "tab")] = pg.title()
                    close_ctx(ctx, pg)
            bad = {}
            for (tag, where), h in seen.items():
                if where in ("post", "tab"):
                    continue
                scheme = tag.split()[1]
                g = GOLD[scheme]
                t = h and h["tag"]
                why = []
                if not h or h["title"] != TITLE or h["name"]:
                    why.append(f"title {h and h['title']!r}, a name {h and h['name']}")
                elif h["titleFont"] != ["17px", "700", "italic"]:
                    why.append(f"title font {h['titleFont']}")
                elif ratio(rgb(h["titleInk"]), rgb(h["titleGround"])) < 4.5:
                    why.append("title contrast")
                if not t or t["words"] != "Art" or round(t["box"][3]) != 24 or not t["icon"] or round(t["icon"][0]) != 16:
                    why.append(f"pill {t}")
                elif rgb(t["fill"]) != g["fill"] or rgb(t["ink"]) != g["ink"] or tuple(rgb(t["line"]) or ()) != g["line"]:
                    why.append(f"gold {t['fill']} {t['ink']} {t['line']}")
                elif ratio(rgb(t["ink"]), rgb(t["fill"])) < 4.5 or t["size"] != "13px" or t["weight"] != "600":
                    why.append(f"pill words {t['size']} {t['weight']}")
                if where in ("home", "posts"):
                    if not (h["sub"] or "").startswith("Ana Ruiz · @ana · "):
                        why.append(f"line {h['sub']!r}")
                    if h["label"] != TITLE:
                        why.append(f"named {h['label']!r}")
                    if h["cloud"] != 0 or h["heart"] != 1 or h["repost"] != 1 or h["pen"] != 1:
                        why.append(f"row cloud {h['cloud']} heart {h['heart']} repost {h['repost']} pen {h['pen']}")
                elif h["sub"] != "Ana Ruiz · @ana":
                    why.append(f"line {h['sub']!r}")
                if why:
                    bad[f"{tag} {where}"] = why
            check("an art post's head says its title where a post's says a name (17px, 700, italic, 4.5:1 and more),"
                  " the Art pill beside it (24px, art's palette at 16px and the word Art, 13px 600, in the approved gold,"
                  " its line round it), and the artist under it: on Home, a profile's Posts and its own page, a phone"
                  " and a desk, light and dark", len(seen) == 20 and not bad, json.dumps(bad)[:700])
            check("its row has no cloud, and keeps its repost, its heart and its pen",
                  all(h and h["cloud"] == 0 for (t_, w), h in seen.items() if w in ("home", "posts")), "")
            posts_ = [h for (t_, w), h in seen.items() if w == "post"]
            check("a post beside it is as it was: its maker's name, no pill, its cloud in its row",
                  len(posts_) == 4 and all(h and h["name"] and not h["tag"] and h["cloud"] == 1 for h in posts_),
                  json.dumps(posts_[:1])[:300])
            tabs = {s for (t_, w), s in seen.items() if w == "tab"}
            check("its page's tab says \"The cat, in one go by Ana Ruiz on Blooby\"",
                  tabs == {"The cat, in one go by Ana Ruiz on Blooby"}, tabs)
            st_, html = Client().get("/s/" + skribl_of(art))
            check("its player (/s/<id>), the art alone, says the same title", st_ == 200 and TITLE in html, st_)
            st_, home = theo.client().get("/?show=everyone")
            box = re.search(r'<article class="post-card" data-post="' + re.escape(art) + r'".*?</article>', home, re.S)
            full = re.search(r"data-skribl-full='([^']*)'", box.group(0) if box else "")
            meta = json.loads(html_lib.unescape(full.group(1))) if full else None
            check("its full screen's corner names it by its title, the artist under it",
                  meta and meta.get("title") == TITLE and meta.get("name") == "Ana Ruiz" and meta.get("handle") == "@ana",
                  meta)
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(2, exc)

    # ------------------------------------------------------------------ 3
    if part(3, "the taps: the face and the artist their page, the time the post, the title the post"):
        try:
            got = {}
            for screen in ("phone", "desk"):
                ctx, pg = browser_as(b, theo, screen, "light", reduced=True)
                go(pg, "/?show=everyone", 900)
                got[screen] = pg.evaluate(r"""(sel) => {
                  const c = document.querySelector(sel), out = {};
                  // On the screen, whatever came above it: a point off the screen is nobody's.
                  c.scrollIntoView({ block: 'center' });
                  for (const [k, q] of [['face', '.post-face'], ['by', '.art-by'], ['when', '.post-when']]) {
                    const e = c.querySelector(q); if (!e) { out[k] = null; continue; }
                    const r = e.getBoundingClientRect();
                    const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
                    out[k] = { w: Math.round(r.width * 100) / 100, h: Math.round(r.height * 100) / 100,
                               reach: Math.max(r.width, parseFloat(getComputedStyle(e, '::after').width) || 0),
                               href: e.getAttribute('href'), mine: !!hit && (hit === e || e.contains(hit)) };
                  }
                  const t = c.querySelector('.art-title').getBoundingClientRect();
                  const at = document.elementFromPoint(t.left + Math.min(20, t.width / 2), t.top + t.height / 2);
                  out.title = at ? (at.closest('a') ? at.closest('a').getAttribute('href') : 'ground') : null;
                  return out; }""", card(art))
                press(pg, card(art) + " .art-title")
                pg.wait_for_url("**/p/" + art, timeout=8000)
                got[screen]["went"] = pg.url.split(BASE)[-1]
                close_ctx(ctx, pg)
            bad = {s: g for s, g in got.items()
                   if not (g["face"] and g["face"]["href"] == "/@ana" and g["face"]["h"] >= 44
                           and g["by"] and g["by"]["href"] == "/@ana" and g["by"]["h"] >= 44 and g["by"]["reach"] >= 44
                           and g["by"]["mine"] and g["when"] and g["when"]["href"] == "/p/" + art
                           and g["when"]["h"] >= 44 and g["when"]["mine"])}
            check("the face and the artist's name open their page, the time the post's, each 44px or more to a finger"
                  " and each the one under its own middle, a phone and a desk", not bad, json.dumps(bad)[:600])
            # A SHORT NAME: no gap after it, and a finger's room all the same.
            short = {}
            con = OWN.connect()
            was = con.execute("select display_name from social_people where handle = 'ana'").fetchone()[0]
            con.execute("update social_people set display_name = 'Mo' where handle = 'ana'")
            con.commit()
            for screen in ("phone", "desk"):
                ctx, pg = browser_as(b, theo, screen, "light", reduced=True)
                go(pg, "/?show=everyone", 900)
                short[screen] = pg.evaluate(r"""(sel) => {
                  const e = document.querySelector(sel + ' .art-by'), r = document.createRange();
                  e.scrollIntoView({ block: 'center' });
                  r.selectNodeContents(e); const name = r.getBoundingClientRect();
                  const dot = e.nextSibling; r.setStart(dot, dot.data.indexOf('\u00b7')); r.setEnd(dot, dot.data.indexOf('\u00b7') + 1);
                  const at = r.getBoundingClientRect(), box = e.getBoundingClientRect();
                  return { says: e.textContent, gap: Math.round((at.left - name.right) * 10) / 10,
                           reach: [2, 22, 42].map((x) => document.elementFromPoint(name.left + x, box.top + 30) === e) }; }""", card(art))
                close_ctx(ctx, pg)
            con.execute("update social_people set display_name = ? where handle = 'ana'", (was,))
            con.commit()
            check("an artist's short name is as wide as its letters, the dot a space after it, and a finger still has 44px",
                  all(g["says"] == "Mo" and 0 < g["gap"] < 7 and all(g["reach"]) for g in short.values()), json.dumps(short))
            check("the title is the card's own ground (no link of its own), and a tap on it opens the post",
                  all(g["title"] == "ground" and g["went"] == "/p/" + art for g in got.values()),
                  {s: (g["title"], g.get("went")) for s, g in got.items()})
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(3, exc)

    # ------------------------------------------------------------------ 4
    if part(4, "no word replies on art: refused, and nothing offers it"):
        try:
            before = counts()
            tc, ac = theo.client(), ana.client()
            tc.get("/p/" + art)
            ac.get("/p/" + art)
            said = [tc.post_json(f"/p/{art}/comments", {"words": "Lovely."}),
                    ac.post_json(f"/p/{art}/comments", {"words": "Thank you!"}),
                    tc.post_json(f"/p/{art}/comments", {"words": "", "payload": drawing(seed=9)})]
            check("a comment on an art post is refused (403, art_quiet), its maker's too, and a drawn answer",
                  all(s_ == 403 and isinstance(j_, dict) and j_.get("error") == "art_quiet" for s_, j_ in said),
                  [(s_, j_.get("error") if isinstance(j_, dict) else j_) for s_, j_ in said])
            check("nothing kept and nothing made in Skribl", counts() == before, f"{before} {counts()}")
            # A comment from before it was art (a drawing shown outside a post, adopted: section 82's next step).
            pid, theo_id = (db("select id from social_posts where public_id = ?", (art,))[0][0],
                            db("select id from social_people where handle = 'theo'")[0][0])
            owner = db("select person_id from social_posts where id = ?", (pid,))[0][0]
            db_write("insert into social_comments (public_id, person_id, post_id, owner_id, words, created_at)"
                     " values ('artold1', ?, ?, ?, 'I saw this one first.', '2026-12-01 10:00:00')", (theo_id, pid, owner))
            s_, j_ = tc.post_json(f"/p/{art}/comments", {"words": "And again.", "answer_to": "artold1"})
            check("a reply to a comment on it is refused too (403, art_quiet)",
                  s_ == 403 and isinstance(j_, dict) and j_.get("error") == "art_quiet", f"{s_} {j_}")
            seen = {}
            for who, tag in ((theo, "theo"), (ana, "its maker"), (None, "signed out")):
                ctx, pg = browser_as(b, who, "phone", "light", reduced=True)
                go(pg, "/p/" + art, 900)
                seen[(tag, "page")] = pg.evaluate("""() => ({ box: document.querySelectorAll('[data-cm-words], .cm-fold').length,
                  say: document.querySelectorAll('.ans-say, [data-cm-new]').length,
                  reply: document.querySelectorAll('[data-cm-answer]').length,
                  read: [...document.querySelectorAll('.cm-words')].map(e => e.textContent.trim()),
                  back: document.querySelectorAll('.ans-draw[data-drawback]').length })""")
                go(pg, "/c/artold1", 900)
                seen[(tag, "comment")] = pg.evaluate("""() => ({ box: document.querySelectorAll('[data-cm-words], .cm-fold').length,
                  say: document.querySelectorAll('.ans-say, [data-cm-new]').length,
                  reply: document.querySelectorAll('[data-cm-answer]').length })""")
                close_ctx(ctx, pg)
            check("its page and a comment's page on it offer no box, no \"Say something\" and no Reply, signed in, its"
                  " maker and signed out",
                  all(v["box"] == 0 and v["say"] == 0 and v["reply"] == 0 for v in seen.values()),
                  json.dumps({f"{a} {w}": v for (a, w), v in seen.items()})[:600])
            check("a comment from before it was art still reads on its page",
                  all(v["read"] == ["I saw this one first."] for (a, w), v in seen.items() if w == "page"),
                  [v["read"] for (a, w), v in seen.items() if w == "page"])
            lc = theo.client()
            lc.get("/p/" + art)
            st_, more = lc._req("GET", f"/p/{art}/comments")
            more = json.loads(more) if st_ == 200 else {}
            check("a page of its comments (Load more) offers no Reply on them either",
                  st_ == 200 and "artold1" in more.get("html", "") and "data-cm-answer" not in more.get("html", ""),
                  f"{st_} {more.get('html', '')[:120]!r}")
            check("Draw back is still offered on its page, signed in",
                  seen[("theo", "page")]["back"] == 1, seen[("theo", "page")])
            tc.get("/p/" + art)
            liked = tc.post_json(f"/p/{art}/like", {"liked": True})
            reposted = tc.post_json(f"/p/{art}/repost", {"reposted": True})
            quoted = tc.post_json("/posts", {"words": "Look at this cat.", "quote": art})
            backed = tc.post_json("/posts", {"words": "", "draw_back": art, "payload": drawing(seed=11)})
            check("hearts, reposts, quotes and draw-backs as on any post",
                  [x[0] for x in (liked, reposted, quoted, backed)] == [200, 200, 200, 200],
                  [(x[0], x[1].get("error") if isinstance(x[1], dict) else "") for x in (liked, reposted, quoted, backed)])
            tc.get("/p/" + kit_post)
            s_, j_ = tc.post_json(f"/p/{kit_post}/comments", {"words": "Good dog."})
            check("a post beside it still takes words", s_ == 200 and isinstance(j_, dict) and j_.get("ok"), f"{s_}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(4, exc)

    # ------------------------------------------------------------------ 5
    if part(5, "the third door goes: a drawing shown outside a post becomes an art post"):
        try:
            def art_cli(*args):
                out = subprocess.run([sys.executable, "-m", "flask", "--app", "app", "social", "art", *args],
                                     cwd=ROOT, env=ENV, capture_output=True, text=True, timeout=120)
                return out.returncode, (out.stdout.strip().splitlines() or [""])[-1]
            mira = someone(b, "mira", "Mira Cho")
            shown = make_drawing(mira, "Morning pug", seed=21, vis="public")
            kept = make_drawing(mira, "Secret sketch", seed=22, vis="unlisted")
            tc = theo.client()
            tc.get("/b/" + shown)
            said = [tc.post_json(f"/b/{shown}/like", {"liked": True})[0],
                    tc.post_json(f"/b/{shown}/comments", {"words": "Love the ears."})[0],
                    tc.post_json(f"/b/{shown}/bookmark", {"bookmarked": True})[0],
                    tc.post_json("/posts", {"words": "Look at this pug.", "quote_drawing": shown})[0]]
            before_page = Client().get("/b/" + shown)[0]
            check("before: a drawing shown outside a post, its own page, a heart, a comment, a bookmark and a quote on it",
                  shown and kept and said == [200, 200, 200, 200] and before_page == 200, f"{shown} {kept} {said} {before_page}")
            code, dry = art_cli()
            check("`flask social art` only counts: one waiting (the public one; the one kept to its link is not)",
                  code == 0 and dry.startswith("art: 1 drawing is shown outside a post, waiting to be art")
                  and not db("select id from social_posts where skribl_id = ?", (shown,)), f"{code} {dry!r}")
            code, wrote = art_cli("--write")
            check("`--write` makes it an art post, and says so", code == 0
                  and wrote == "art: 1 drawing shown outside a post made an art post; 0 waiting", f"{code} {wrote!r}")
            row = db("select s.public_id, s.is_art, s.words, s.created_at, p.handle, k.created_at from social_posts s"
                     " join social_people p on p.id = s.person_id join skribl_posts k on k.public_id = s.skribl_id"
                     " where s.skribl_id = ?", (shown,))
            new = row[0][0] if row else None
            check("marked art, no words, its maker's, at the moment the drawing was made",
                  row and row[0][1] == 1 and row[0][2] == "" and row[0][4] == "mira"
                  and str(row[0][3])[:19] == str(row[0][5])[:19], row)
            moved = {"heart": db("select post_id, drawing_id from social_likes where post_id = (select id from social_posts"
                                 " where public_id = ?)", (new,)),
                     "comment": db("select words, drawing_id from social_comments where post_id = (select id from"
                                   " social_posts where public_id = ?)", (new,)),
                     "bookmark": db("select drawing_id from social_bookmarks where post_id = (select id from social_posts"
                                    " where public_id = ?)", (new,)),
                     "quote": db("select quoted_drawing_id from social_posts where quoted_post_id = (select id from"
                                 " social_posts where public_id = ?)", (new,)),
                     "left": db("select count(*) from social_likes where drawing_id = ?", (shown,))[0][0]
                     + db("select count(*) from social_comments where drawing_id = ?", (shown,))[0][0]
                     + db("select count(*) from social_bookmarks where drawing_id = ?", (shown,))[0][0]
                     + db("select count(*) from social_posts where quoted_drawing_id = ?", (shown,))[0][0]}
            check("its heart, its comment, its bookmark and its quote moved onto the art post, none left on the drawing",
                  len(moved["heart"]) == 1 and moved["comment"] == [("Love the ears.", None)]
                  and moved["bookmark"] == [(None,)] and moved["quote"] == [(None,)] and moved["left"] == 0, moved)
            st_, loc = Client()._req("GET", "/b/" + shown)
            hdr = None
            req = urllib.request.Request(BASE + "/b/" + shown, headers={"X-Forwarded-For": address()})
            try:
                Client().op.open(req, timeout=30)
            except urllib.error.HTTPError as e:
                hdr = (e.code, e.headers.get("Location"))
            check("its old page goes on to its post", hdr and hdr[0] in (301, 302, 303, 308)
                  and (hdr[1] or "").endswith("/p/" + str(new)), hdr)
            ctx, pg = browser_as(b, theo, "phone", "light", reduced=True)
            go(pg, "/@mira", 900)
            h = pg.evaluate(HEAD, card(new))
            go(pg, "/p/" + str(new), 900)
            page = pg.evaluate("""() => ({ read: [...document.querySelectorAll('.cm-words')].map(e => e.textContent.trim()),
              box: document.querySelectorAll('[data-cm-words], .cm-fold, .ans-say, [data-cm-answer]').length })""")
            close_ctx(ctx, pg)
            check("on its maker's Posts with the gold pill and its title, Skribl's", h and h["title"] == "Morning pug"
                  and h["tag"] and h["tag"]["words"] == "Art", h and (h["title"], h["tag"] and h["tag"]["words"]))
            check("its comment from before still reads on its page, and nothing there takes an answer",
                  page["read"] == ["Love the ears."] and page["box"] == 0, page)
            mc = mira.client()
            mc.get("/@mira")
            mine = mc._req("GET", "/b/" + kept)[0]
            theirs = tc._req("GET", "/b/" + kept)[0]
            check("the one kept to its link is left as it was: in no post, its page its maker's alone",
                  not db("select id from social_posts where skribl_id = ?", (kept,)) and mine == 200 and theirs == 404,
                  f"{mine} {theirs}")
            code, again = art_cli("--write")
            check("a second run finds nothing to do", code == 0
                  and again == "art: 0 drawings shown outside a post made art posts; 0 waiting", f"{code} {again!r}")
            mc.get("/@mira")
            s_, j_ = mc.post_json(f"/b/{kept}/gallery", {"gallery": True})
            waits = db("select id from social_posts where skribl_id = ?", (kept,))
            code, then = art_cli("--write")
            made = db("select public_id, is_art from social_posts where skribl_id = ?", (kept,))
            check("one its maker's eye shows in the Gallery waits like any other (the eye as it was), and the next run"
                  " makes it art", s_ == 200 and isinstance(j_, dict) and j_ == {"ok": True, "gallery": True}
                  and not waits and code == 0 and then.startswith("art: 1 drawing shown outside a post made an art post")
                  and made and made[0][1] == 1, f"{s_} {j_} {waits} {then!r} {made}")
            copy5 = db("select title from social_posts where public_id = ?", (new,))
            st_q, txt = Client()._req("GET", "/explore/more?show=everyone&sort=new&q=" + urllib.parse.quote("Morning pug"))
            found5 = st_q == 200 and f'data-post="{new}"' in json.loads(txt).get("html", "")
            check("its title is kept on the post for Search too, and Search finds it by it",
                  copy5 == [("Morning pug",)] and found5, f"{copy5} {found5}")
            db_write("update social_posts set title = null where public_id = ?", (new,))
            code_d, dry5 = art_cli()
            code_w, wrote5 = art_cli("--write")
            back5 = db("select title from social_posts where public_id = ?", (new,))
            check("an art post from before its title was kept gets its drawing's from Skribl: the count says it"
                  " waits, --write gives it, and says so",
                  code_d == 0 and "1 art post waits for its title" in dry5 and code_w == 0
                  and wrote5.endswith("; 1 art post given its title for Search") and back5 == [("Morning pug",)],
                  f"{dry5!r} {wrote5!r} {back5}")
            src = (ROOT / "gunicorn.conf.py").read_text(encoding="utf-8")
            body_ = src.split("def _site_chain", 1)[-1].split("\ndef ", 1)[0]
            runs = src.split("def _site_art", 1)[-1].split("\ndef ", 1)[0]
            check("each start runs it, after the people's words (gunicorn.conf.py)",
                  "_site_words(log, here)\n        _site_art(log, here)" in body_
                  and '"social", "art", "--write"' in runs, "")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(5, exc)

    # ------------------------------------------------------------------ 7
    if part(7, "Post as art from the editors (step 2b): the sheet's pill, art posted and opened, never where it can't be"):
        # ROUND SIX'S A (the owner's "all yes", Dec 8, about 12:25 PM): in the Pad's and Flip's own Post sheet, Make
        # offers art (composehost art, lib/postsheet.js offerArt), starting on it when nothing is written. Built on
        # round six's very scene it matches its pictures pixel for pixel (DECISIONS.md, "Art posts, step 2b"); these
        # rows hold what it does.
        try:
            ana7 = someone(b, "ana7", "Ana Ruiz")
            ben7 = someone(b, "ben7", "Ben Ito")
            FLIPDOC = json.loads((ROOT / "skribl/static/help/demos/flip-bounce.json").read_text())
            FLIPDOC.pop("thumbnail", None)

            def make_open(pg_, screen, words7=""):
                pg_.evaluate("""() => { const b = [...document.querySelectorAll('[data-make]')].find(e => e.getClientRects().length
                  && getComputedStyle(e).visibility !== 'hidden'); b.click(); }""")
                pg_.wait_for_function("() => { const w = document.getElementById('composeSheet'); return !!w && !w.hidden; }", timeout=15000)
                pg_.wait_for_timeout(700)
                if words7:
                    pg_.fill("#composeSheet [data-compose-words]", words7)
                    pg_.wait_for_timeout(200)

            def editor7(pg_, kind="pad", load=True):
                box = "#composeFlip" if kind == "flip" else "#composePad"
                pg_.click(f"#composeSheet [data-compose-open={kind}]")
                fe = pg_.wait_for_selector(box + " .facepad-frame", state="attached", timeout=15000)
                pg_.wait_for_function("(s) => { const o = document.querySelector(s); return !o.hidden && o.classList.contains('is-ready'); }",
                                      arg=box, timeout=30000)
                fr_ = fe.content_frame()
                fr_.wait_for_function("() => typeof window.SkriblComposeLoad === 'function'" if kind == "flip"
                                      else "() => typeof loadSkribl === 'function' && !!(window.__skriblBoot && window.__skriblBoot.pad)",
                                      timeout=30000)
                pg_.wait_for_timeout(500)
                if load:
                    fr_.evaluate("(d) => window.SkriblComposeLoad(d)" if kind == "flip" else "(d) => loadSkribl(d)",
                                 FLIPDOC if kind == "flip" else drawing(n=40, seed=71))
                    pg_.wait_for_timeout(900)
                    if fr_.evaluate("() => typeof recording !== 'undefined' && !!recording"):
                        fr_.click("#recordBtn")
                        pg_.wait_for_timeout(300)
                    fr_.click("#postBtn")
                    pg_.wait_for_timeout(800)
                return fr_

            SHEET7 = r"""() => { const d = document, seg = d.getElementById('postAs'), t = d.getElementById('postTitleInput');
              const f = t && t.closest('.post-field'), fs = t && t.closest('.post-fields');
              const r = e => { if (!e || !e.getClientRects().length) return null; const b = e.getBoundingClientRect();
                return [Math.round(b.left * 100) / 100, Math.round(b.right * 100) / 100, Math.round(b.height * 100) / 100]; };
              const icon = d.getElementById('postSubmitIcon'), path = icon && icon.querySelector('path');
              const head = d.querySelector('#postSheet .export-head'), st = d.getElementById('postStatus');
              return { pill: r(seg), buttons: seg && !seg.hidden ? [...seg.querySelectorAll('button')].map(x => [x.textContent, x.getAttribute('aria-pressed')]) : null,
                       line: (d.getElementById('postSub') || {}).textContent, title: r(t), titleShown: !!(f && !f.hidden && f.getClientRects().length),
                       first: !!(fs && fs.firstElementChild === f), hint: t && t.placeholder,
                       button: (d.getElementById('postSubmitLabel') || {}).textContent,
                       palette: !!(path && (path.getAttribute('d') || '').indexOf('M12 3.2a8.8') === 0),
                       head: !!(head && head.getClientRects().length),
                       open: !d.getElementById('postOverlay').hidden,
                       status: st && !st.hidden ? d.getElementById('postStatusLabel').textContent : null }; }"""
            CONTRAST7 = r"""() => {
              const lum = (c) => { const m = c.match(/[\d.]+/g).map(Number); const [r, g, b] = m.slice(0, 3).map(v => { v /= 255;
                return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
              const rgba = (c) => { const m = c.match(/[\d.]+/g).map(Number); return [m[0], m[1], m[2], m.length > 3 ? m[3] : 1]; };
              const over = (top, under) => { const a = rgba(top), b = rgba(under); return 'rgb(' + [0, 1, 2].map(i => a[i] * a[3] + b[i] * (1 - a[3])).join(', ') + ')'; };
              const ratio = (a, b) => { const x = lum(a), y = lum(b); return Math.round(100 * (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05)) / 100; };
              const ground = (el) => { for (let e = el; e; e = e.parentElement) { const c = getComputedStyle(e).backgroundColor;
                if (c && !/rgba\(0, 0, 0, 0\)|transparent/.test(c)) return c; } return 'rgb(255, 255, 255)'; };
              const d = document, seg = d.getElementById('postAs'), on = seg.querySelector('.on'), off = seg.querySelector('button:not(.on)');
              const pill = seg.querySelector('.seg-slider'), sub = d.getElementById('postSub');
              return [ratio(getComputedStyle(on).color, over(getComputedStyle(pill).backgroundColor, ground(seg))),
                      ratio(getComputedStyle(off).color, ground(seg)), ratio(getComputedStyle(sub).color, ground(sub))]; }"""
            SAID7 = """() => { window.__said7 = []; const l = document.getElementById('postStatusLabel');
              new MutationObserver(() => { const t = l.textContent; if (t && window.__said7[window.__said7.length - 1] !== t) window.__said7.push(t); })
                .observe(l, { childList: true, characterData: true, subtree: true }); }"""

            # 1 AND 2. OFFERED, NOTHING WRITTEN: chosen, as round six drew it, a phone and a desk; its words read.
            seen7, ink7, still7 = {}, {}, {}
            for screen, scheme in (("phone", "light"), ("desk", "light"), ("phone", "dark")):
                ctx, pg = browser_as(b, ana7, screen, scheme, reduced=True)
                go(pg, "/")
                make_open(pg, screen)
                fr = editor7(pg)
                seen7[(screen, scheme)] = fr.evaluate(SHEET7)
                ink7[(screen, scheme)] = fr.evaluate(CONTRAST7)
                # WITH MUSIC the sheet's sound mark shows in its head (lib/postsheet.js): the head stays for it, and
                # its words still step aside for the pill.
                seen7[(screen, scheme)]["with music"] = fr.evaluate("""() => { const m = document.getElementById('postSound');
                  m.hidden = false; const h = document.querySelector('#postSheet .export-head'), w = h.querySelector('.post-head-words');
                  const out = [h.getClientRects().length > 0, getComputedStyle(w).display !== 'none'];
                  m.hidden = true; return out; }""")
                # UNDER REDUCE MOTION THE SWITCH IS AT ONCE (lib/postsheet.js settle()): the title gone, and back, on
                # the click's own turn, no animation on it.
                still7[(screen, scheme)] = fr.evaluate("""() => { const f = document.getElementById('postTitleInput').closest('.post-field');
                  const q = s => document.querySelector('#postAs button[data-as=' + s + ']');
                  q('post').click(); const out = { anims: f.getAnimations().length, hidden: f.hidden, shown: f.getClientRects().length > 0 };
                  q('art').click(); out.back = { anims: f.getAnimations().length, hidden: f.hidden, h: Math.round(f.getBoundingClientRect().height) };
                  return out; }""")
                close_ctx(ctx, pg)
            ART_ON = [["Post as art", "true"], ["Add to a post", "false"]]
            bad7 = {f"{k[0]} {k[1]}": v for k, v in seen7.items()
                    if not (v["buttons"] == ART_ON and v["line"] == "It goes on Home and in the Gallery, on its own"
                            and v["titleShown"] and v["first"] and v["hint"] == "Untitled" and v["button"] == "Post as art"
                            and v["palette"] and not v["head"] and v["with music"] == [True, False] and v["pill"] and v["title"]
                            and v["pill"][:2] == v["title"][:2] and v["pill"][2] == 44)}
            check("Make, nothing written, then Draw: the Pad's Post sheet offers art, chosen: the pill in the head's place"
                  " (Post as art | Add to a post), the line under it, the title first in the fields (\"Untitled\"), the"
                  " button Post as art with art's palette, the head's words folded (with music, its sound mark alone);"
                  " the pill 44px, its edges on the title's, a phone and a desk",
                  len(seen7) == 3 and not bad7, json.dumps(bad7 or {f"{k[0]} {k[1]}": v["pill"] for k, v in seen7.items()}))
            check("...its words at 4.5:1 and more on what is painted behind them, light and dark: the chosen one on the"
                  " pill's tint, the other, and the line under them",
                  len(ink7) == 3 and all(min(v) >= 4.5 for v in ink7.values()),
                  json.dumps({f"{k[0]} {k[1]}": v for k, v in ink7.items()}))

            # 3, 4 AND 5. SWITCHING, POSTING (a refusal, Try again) AND AFTER.
            n_before = db("select count(*) from social_posts where person_id = (select id from social_people where handle_key = 'ana7')")[0][0]
            ctx, pg = browser_as(b, ana7, "phone", "light")
            go(pg, "/")
            make_open(pg, "phone")
            fr = editor7(pg)
            # Read once the switch has glided (block 9): the title folds away over 0.38s.
            fr.click("#postAs button[data-as=post]")
            pg.wait_for_timeout(700)
            as_post = fr.evaluate(SHEET7)
            fr.click("#postAs button[data-as=art]")
            pg.wait_for_timeout(700)
            as_art = fr.evaluate(SHEET7)
            check("one sheet, both ways: Add to a post is the sheet as it was (its line \"It goes inline in the post\", no"
                  " title, Add to post with the paper plane), and Post as art again is art's",
                  as_post["buttons"] == [["Post as art", "false"], ["Add to a post", "true"]]
                  and (as_post["line"] or "").startswith("It goes inline in the post") and not as_post["titleShown"]
                  and as_post["button"] == "Add to post" and not as_post["palette"]
                  and as_art["buttons"] == ART_ON and as_art["titleShown"] and as_art["button"] == "Post as art" and as_art["palette"],
                  json.dumps({"post": as_post, "art": as_art}))
            fr.fill("#postTitleInput", "Harbour lights")
            fr.evaluate(SAID7)
            sent7 = []

            def refuse7(route):
                sent7.append(route.request.post_data_json)
                route.fulfill(status=429, content_type="application/json", body=json.dumps({"ok": False}))
            pg.route(lambda u: u.split("?")[0].endswith("/posts"), refuse7)
            fr.click("#postSubmitBtn")
            pg.wait_for_timeout(1200)
            refused7 = fr.evaluate(SHEET7)
            said7 = fr.evaluate("() => window.__said7")
            pg.unroute_all()
            with pg.expect_navigation(timeout=30000):
                fr.click("#postSubmitBtn")
            pg.wait_for_timeout(800)
            landed = {"path": urllib.parse.urlsplit(pg.url).path,
                      "title": pg.evaluate("() => (document.querySelector('.art-title') || {}).textContent || ''"),
                      "pill": pg.evaluate("() => !!document.querySelector('.art-tag')")}
            mine7 = db("select public_id, is_art, words, title from social_posts where person_id ="
                       " (select id from social_people where handle_key = 'ana7') order by id")
            made7 = mine7[n_before:]
            sent_ok = bool(sent7) and sent7[0].get("art") is True and sent7[0].get("title") == "Harbour lights" \
                and isinstance(sent7[0].get("payload"), dict) and "words" not in sent7[0]
            check("posting: while it goes the sheet says Posting… (it posts, not Adding…); refused (too many posts), the"
                  " sheet says why in Make's words and its button says Try again, the editor still up; Try again posts it,"
                  " once: art, its title, no words",
                  "Posting…" in (said7 or []) and "Adding…" not in (said7 or []) and sent_ok
                  and refused7["status"] == "Lots of posts in a short while. Wait a little, then try again."
                  and refused7["button"] == "Try again" and refused7["open"]
                  and len(made7) == 1 and made7[0][1] == 1 and made7[0][2] == "" and made7[0][3] == "Harbour lights",
                  json.dumps({"said": said7, "sent": [{k: v for k, v in (x or {}).items() if k != "payload"} for x in sent7],
                              "refused": refused7, "made": made7}))
            make_open(pg, "phone")
            pg.wait_for_timeout(900)
            after7 = pg.evaluate("() => ({ words: document.querySelector('#composeSheet [data-compose-words]').value,"
                                 " att: !!(window.SocialComposer && SocialComposer.attached()) })")
            close_ctx(ctx, pg)
            check("posted, its page opens: the art, its title and the gold pill; and Make keeps nothing of it (opened"
                  " again, no words and no drawing)",
                  bool(made7) and landed["path"] == f"/p/{made7[0][0]}" and landed["title"] == "Harbour lights"
                  and landed["pill"] and after7 == {"words": "", "att": False},
                  json.dumps({"landed": landed, "make after": after7}))

            # 6. WORDS FIRST: it starts on Add to a post, and Add to a post hands the drawing back, nothing posted.
            n_before = db("select count(*) from social_posts")[0][0]
            ctx, pg = browser_as(b, ana7, "phone", "light")
            go(pg, "/")
            make_open(pg, "phone", "A walk by the harbour")
            fr = editor7(pg)
            first7 = fr.evaluate(SHEET7)
            fr.click("#postSubmitBtn")
            pg.wait_for_function("() => !!window.SocialComposer.attached()", timeout=25000)
            pg.wait_for_timeout(400)
            n_after = db("select count(*) from social_posts")[0][0]
            # ...then Edit drawing, Post as art: the art goes on its own; the words stay in Make, the drawing with the art.
            pg.click("#composeSheet [data-compose-edit]")
            pg.wait_for_function("() => document.querySelector('#composePad').classList.contains('is-ready')"
                                 " && !document.querySelector('#composePad').hidden", timeout=30000)
            pg.wait_for_timeout(900)
            fr.click("#postBtn")
            pg.wait_for_timeout(800)
            fr.click("#postAs button[data-as=art]")
            fr.fill("#postTitleInput", "Harbour walk")
            with pg.expect_navigation(timeout=30000):
                fr.click("#postSubmitBtn")
            pg.wait_for_timeout(600)
            walk7 = db("select is_art, words, title from social_posts where public_id = ?",
                       (urllib.parse.urlsplit(pg.url).path.rsplit("/", 1)[-1],))
            make_open(pg, "phone")
            pg.wait_for_timeout(1200)
            kept7 = pg.evaluate("() => ({ words: document.querySelector('#composeSheet [data-compose-words]').value,"
                                " att: !!(window.SocialComposer && SocialComposer.attached()) })")
            close_ctx(ctx, pg)
            check("with words written first it starts on Add to a post, the sheet as it was; Add to a post hands the"
                  " drawing back to Make, attached, nothing posted; then Edit drawing and Post as art posts it on its"
                  " own, and Make keeps the words, not the drawing",
                  first7["buttons"] == [["Post as art", "false"], ["Add to a post", "true"]] and first7["button"] == "Add to post"
                  and not first7["titleShown"] and n_after == n_before and walk7 == [(1, "", "Harbour walk")]
                  and kept7 == {"words": "A walk by the harbour", "att": False},
                  json.dumps({"sheet": first7, "posts": [n_before, n_after], "art": walk7, "make after": kept7}))

            # 7. FLIP, THE SHEET BOTH EDITORS SHARE: offered, and posted as art.
            ctx, pg = browser_as(b, ana7, "phone", "light")
            go(pg, "/")
            make_open(pg, "phone")
            fr = editor7(pg, "flip")
            flip7 = fr.evaluate(SHEET7)
            fr.fill("#postTitleInput", "Bounce")
            pg.route(lambda u: u.split("?")[0].endswith("/posts"),
                     lambda r: r.fulfill(status=429, content_type="application/json", body="{}"))
            fr.click("#postSubmitBtn")
            pg.wait_for_timeout(1200)
            flipno7 = fr.evaluate(SHEET7)
            pg.unroute_all()
            with pg.expect_navigation(timeout=30000):
                fr.click("#postSubmitBtn")
            pg.wait_for_timeout(600)
            fpost = urllib.parse.urlsplit(pg.url).path.rsplit("/", 1)[-1]
            frow = db("select is_art, words, title from social_posts where public_id = ?", (fpost,))
            close_ctx(ctx, pg)
            check("Flip too (the Post sheet both editors share): Make's Flip offers art, chosen; refused, its sheet stays"
                  " up saying why, Try again on its button; and Try again posts it as art, its page opening",
                  flip7["buttons"] == ART_ON and flip7["button"] == "Post as art" and flip7["titleShown"]
                  and flipno7["open"] and flipno7["button"] == "Try again"
                  and flipno7["status"] == "Lots of posts in a short while. Wait a little, then try again."
                  and frow == [(1, "", "Bounce")], json.dumps({"sheet": flip7, "refused": flipno7, "post": frow}))

            # 8. NEVER WHERE THE DRAWING IS NOT A POST OF ONE'S OWN: drawing back, and a face, a paper or a tune.
            HEARD7 = "window.__heard7 = []; addEventListener('message', (e) => { if (e.data && e.data.type) window.__heard7.push(e.data); });"
            ctx, pg = browser_as(b, ben7, "phone", "light", init=HEARD7)
            go(pg, f"/p/{made7[0][0]}" if made7 else "/")
            # Draw first, offered art, put away; then Draw back: the offer must not follow it.
            make_open(pg, "phone")
            fro = editor7(pg, load=False)
            offered7 = fro.evaluate("() => { const s = document.getElementById('postAs'); return !!s && !s.hidden; }")
            fro.click("#composeCloseBtn")
            pg.wait_for_timeout(900)
            pg.click("#composeSheet [data-compose-cancel]")
            pg.wait_for_timeout(900)
            pg.click(f'[data-drawback="{made7[0][0]}"]' if made7 else "[data-drawback]")
            fe = pg.wait_for_selector("#composePad .facepad-frame", state="attached", timeout=15000)
            pg.wait_for_function("() => document.querySelector('#composePad').classList.contains('is-ready')", timeout=30000)
            frb = fe.content_frame()
            frb.wait_for_function("() => typeof loadSkribl === 'function'", timeout=30000)
            pg.wait_for_timeout(1200)
            back7 = frb.evaluate("() => { const s = document.getElementById('postAs'); return s ? (s.hidden ? 'hidden' : 'shown') : 'none'; }")
            # Each guard on its own: the host sent no offer to the drawing back's editor (composehost art(null)),
            # and an offer sent to it anyway is not taken (editor_compose.js onArt).
            heard7 = frb.evaluate("() => (window.__heard7 || []).filter(m => m.type === 'skribl:compose:art' && m.start).length")
            frb.evaluate("() => window.postMessage({ type: 'skribl:compose:art', start: 'art' }, location.origin)")
            pg.wait_for_timeout(400)
            forced7 = frb.evaluate("() => { const s = document.getElementById('postAs'); return s ? (s.hidden ? 'hidden' : 'shown') : 'none'; }")
            src7 = pg.evaluate("() => document.querySelector('#composePad').getAttribute('data-compose')")
            close_ctx(ctx, pg)
            c7 = ana7.client()
            kinds7 = {}
            for k, q in (("plain", ""), ("face", "&face=1"), ("paper", "&paper=1"), ("tune", "&tune=1")):
                st_, html_ = c7.get(src7 + q)
                kinds7[k] = [st_, 'id="postAs"' in html_]
            check("never where the drawing is not a post of one's own: drawing back on Ana's art (just after Draw offered"
                  " it) the Pad's sheet has no pill, the host sending it no offer and an offer sent anyway not taken; a"
                  " face's, a paper's and a tune's editors carry none at all (the plain one carries it, hidden until"
                  " offered)",
                  offered7 and back7 in ("hidden", "none") and heard7 == 0 and forced7 in ("hidden", "none")
                  and kinds7 == {"plain": [200, True], "face": [200, False], "paper": [200, False], "tune": [200, False]},
                  json.dumps({"offered first": offered7, "drawing back": back7, "offers sent it": heard7,
                              "an offer sent anyway": forced7, "editors": kinds7}))

            # 9. THE SWITCH GLIDES (the owner, Dec 8, switching between the two: the pill "has problems gliding"). Art's
            # title came and went in one frame, the sheet 70px taller or shorter at once and the pill with it: 70px on a
            # phone, 35 on a desk, where the card stays centred (and its button 35 the other way). Read on every
            # animation frame, by real clicks: Pad on a phone and on a desk in dark (as the owner saw it), Flip on a
            # phone (lib/postsheet.js settle(), the sheet both editors share). Since Dec 9 THE SHEET HOLDS STILL (the
            # owner's "All yes, go": "every choice changes the height and none of them are smooth"): the pill no longer
            # moves at all; on a desk the sheet's top holds and Post rides its foot, on a phone it keeps the screen's
            # room (verify_sheetstill.py reads every choice on the sheet).
            FRAMES7 = r"""() => { const d = document; window.__fr7 = []; window.__rec7 = true;
              const seg = d.getElementById('postAs'), btn = d.getElementById('postSubmitBtn');
              const f = d.getElementById('postTitleInput').closest('.post-field'), r2 = v => Math.round(v * 100) / 100;
              const tick = () => { if (!window.__rec7) return;
                window.__fr7.push({ pill: r2(seg.getBoundingClientRect().top), button: r2(btn.getBoundingClientRect().top),
                                    field: f.getClientRects().length ? r2(f.getBoundingClientRect().height) : 0 });
                requestAnimationFrame(tick); };
              requestAnimationFrame(tick); }"""
            LEFT7 = r"""() => { const f = document.getElementById('postTitleInput').closest('.post-field');
              return { hidden: f.hidden, style: f.getAttribute('style') || '', anims: f.getAnimations().length }; }"""
            # Turned back halfway: Add to a post, and Post as art again on the first frame the title is painted partway
            # folded (a fixed delay turned too soon on a loaded box, before any frame was drawn), timed in the page.
            TURN7 = r"""() => { const q = s => document.querySelector('#postAs button[data-as=' + s + ']');
              const f = document.getElementById('postTitleInput').closest('.post-field'), full = f.getBoundingClientRect().height;
              q('post').click(); const t0 = performance.now();
              const wait = () => { const h = f.getClientRects().length ? f.getBoundingClientRect().height : 0;
                if (h < full * 0.8 || performance.now() - t0 > 2000) q('art').click(); else requestAnimationFrame(wait); };
              requestAnimationFrame(wait); }"""

            def frames7(fr_, pg_, act):
                fr_.evaluate(FRAMES7)
                pg_.wait_for_timeout(120)
                act()
                pg_.wait_for_timeout(800)
                return fr_.evaluate("() => { window.__rec7 = false; return window.__fr7; }")

            def glided(v, span):
                """A value that went `span` over the frames (signed; 0 for one that stays): by frames in between, never
                in one, or not at all."""
                steps = [abs(y - x) for x, y in zip(v, v[1:])]
                if not span:
                    return max(steps, default=0) < 0.5
                a, z = v[0], v[-1]
                between = sum(1 for x in v if min(a, z) + 1 < x < max(a, z) - 1)
                return abs((z - a) - span) < 1 and between >= 2 and max(steps) < 0.9 * abs(span)

            def turned(v, full):
                """The title folded partway and grew back: down to a low inside, then up, each way frame by frame."""
                lo = min(range(len(v)), key=lambda i: v[i])
                down, up = v[:lo + 1], v[lo:]
                return (all(y <= x + 0.5 for x, y in zip(down, down[1:])) and all(y >= x - 0.5 for x, y in zip(up, up[1:]))
                        and 1 < v[lo] < full - 1 and sum(1 for x in up if v[lo] + 1 < x < full - 1) >= 2
                        and abs(v[0] - full) < 1 and abs(v[-1] - full) < 1)

            def follows(v, full, desk):
                """THE SHEET HOLDS STILL (the owner's "All yes, go", Dec 9; verify_sheetstill.py): the pill never moves,
                and frame by frame what is under the title moves by its height and its share of the fields' 10px gap,
                Post with it on a desk, where the sheet's foot glides; on a phone, where the sheet keeps the screen's
                room, Post stays. A gap that came or went at once is off by more than a pixel and a half."""
                g = lambda h: h + 10 * h / full  # noqa: E731
                return all(abs(f["pill"] - v[0]["pill"]) < 0.5
                           and abs((f["button"] - v[0]["button"]) - ((g(f["field"]) - g(v[0]["field"])) if desk else 0)) < 1.5
                           for f in v)

            glide7 = {}
            for kind, screen, scheme in (("pad", "phone", "light"), ("pad", "desk", "dark"), ("flip", "phone", "light")):
                ctx, pg = browser_as(b, ana7, "desk-tall" if screen == "desk" else screen, scheme)
                go(pg, "/")
                make_open(pg, screen)
                fr = editor7(pg, kind)
                pg.wait_for_timeout(600)
                # The title's height as it is laid out here (60px in Inter, its own in CI's face) and the fields' gap
                # with it: what the sheet changes by, all of it on a phone, half on a desk.
                full = fr.evaluate("() => document.getElementById('postTitleInput').closest('.post-field').getBoundingClientRect().height")
                span = full + 10   # what the sheet's content changes by: the title and its share of the gap
                seen = {}
                for to, sign in (("post", 1), ("art", -1)):
                    v = frames7(fr, pg, lambda: fr.click(f"#postAs button[data-as={to}]"))
                    seen[to] = {"pill": glided([f["pill"] for f in v], 0),
                                "button": glided([f["button"] for f in v], 0 if screen == "phone" else -sign * span),
                                "title": full > 40 and glided([f["field"] for f in v], -sign * full),
                                "follows": follows(v, full, screen == "desk"),
                                "left": fr.evaluate(LEFT7), "frames": len(v),
                                "pill moved": round(v[-1]["pill"] - v[0]["pill"], 2)}
                v = frames7(fr, pg, lambda: fr.evaluate(TURN7))
                pills = [f["pill"] for f in v]
                seen["turned back"] = {"title": turned([f["field"] for f in v], full) and follows(v, full, screen == "desk"),
                                       "pill": max(pills) - min(pills) < 0.5,
                                       "low": min(f["field"] for f in v), "left": fr.evaluate(LEFT7)}
                glide7[f"{kind} {screen} {scheme}"] = seen
                close_ctx(ctx, pg)
            bad9 = {k: v for k, v in glide7.items()
                    if not all(v[t]["pill"] and v[t]["button"] and v[t]["title"] and v[t]["follows"]
                               and v[t]["left"] == {"hidden": t == "post", "style": "", "anims": 0} for t in ("post", "art"))}
            check("switching glides, read on every frame (the owner, Dec 8: the pill \"has problems gliding\"): to Add to a"
                  " post and back, the title folds away and grows again over frames, never in one, and the sheet holds"
                  " still (Dec 9): the pill never moves; on a desk Post rides the sheet's foot by the title's height and"
                  " its share of the gap, every frame; on a phone, where the sheet keeps the screen's room, Post stays;"
                  " after, nothing left on the title (no style,"
                  " no animation); the Pad on a phone and a desk in dark, Flip on a phone",
                  len(glide7) == 3 and not bad9, json.dumps(bad9 or glide7)[:900])
            bad9t = {k: v["turned back"] for k, v in glide7.items()
                     if not (v["turned back"]["title"] and v["turned back"]["pill"]
                             and v["turned back"]["left"] == {"hidden": False, "style": "", "anims": 0})}
            check("...turned back halfway it turns from where it is: the title folds partway and grows back, frame by"
                  " frame, never jumping, and the pill holds still",
                  len(glide7) == 3 and not bad9t, json.dumps(bad9t or {k: v["turned back"] for k, v in glide7.items()}))
            check("...and under Reduce Motion it changes at once: the title gone, and back, on the click's own turn, no"
                  " animation on it (a phone and a desk, light and dark)",
                  len(still7) == 3 and all({**v, "back": {**v["back"], "h": v["back"]["h"] > 40}}
                                           == {"anims": 0, "hidden": True, "shown": False,
                                               "back": {"anims": 0, "hidden": False, "h": True}} for v in still7.values()),
                  json.dumps({f"{k[0]} {k[1]}": v for k, v in still7.items()}))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(7, exc)

    # ------------------------------------------------------------------ 8
    if part(8, "the Gallery is art, on its wall; Search holds every drawing"):
        try:
            zoe = someone(b, "zoe", "Zoe Grant")
            ned = someone(b, "ned", "Ned Ash")
            tag6 = secrets.token_hex(3)
            st6, j6 = art_post(zoe, f"Harbour {tag6}", seed=31)
            art6 = j6.get("post") if st6 == 200 else None
            words6 = make_post(ned, f"Ned's post {tag6}, words and a drawing", seed=32)
            nc = ned.client()
            nc.get(f"/p/{art6}")
            s_b, j_b = nc.post_json("/posts", {"words": "", "draw_back": art6, "payload": drawing(seed=33)})
            back6 = j_b.get("post") if s_b == 200 else None
            s_q, j_q = nc.post_json("/posts", {"words": f"Quoting {tag6}", "quote": art6})
            quote6 = j_q.get("post") if s_q == 200 else None
            loose6 = make_drawing(zoe, f"Waiting {tag6}", seed=34, vis="public")
            anon = Client()
            anon.get("/")

            def tiles_of(path):
                st_, txt = anon._req("GET", path)
                try:
                    return json.loads(txt).get("html", "") if st_ == 200 else ""
                except ValueError:
                    return ""
            seen6 = {
                "New": tiles_of(f"/explore/more?show=everyone&sort=new&q={tag6}"),
                "Hot": tiles_of(f"/explore/more?show=everyone&sort=hot&q={tag6}"),
                "Moving": tiles_of("/explore/more?show=everyone&sort=moving"),
                "her tab": tiles_of("/@zoe/more?tab=gallery"),
                "his tab": tiles_of("/@ned/more?tab=gallery"),
                "first visit": anon.get("/")[1],
            }
            art_in = {k: f'data-post="{art6}"' in v for k, v in seen6.items() if k not in ("his tab",)}
            waiting_in = {k: f'data-drawing="{loose6}"' in v for k, v in seen6.items() if k in ("New", "her tab")}
            out_ = {k: [x for x in (words6, back6, quote6) if x and f'data-post="{x}"' in v] for k, v in seen6.items()}
            check("everyone's Gallery (New, Hot, Moving), a person's tab and the first visit hold her art, and the"
                  " drawing that waits to be made art; never a post with words, a quote or a draw-back",
                  art6 and words6 and back6 and quote6 and loose6 and all(art_in.values()) and all(waiting_in.values())
                  and not any(out_.values()) and f'data-post="' not in seen6["his tab"],
                  json.dumps({"art": art_in, "waiting": waiting_in, "out": out_}))
            st_s, page6 = anon._req("GET", "/search?q=" + urllib.parse.quote(f"Ned's post {tag6}"))
            st_a, page6a = anon._req("GET", "/search?q=" + urllib.parse.quote(f"Harbour {tag6}"))
            gal_box = tiles_of("/explore/more?show=everyone&sort=new&q=" + urllib.parse.quote(f"Ned's post {tag6}"))
            # Search's own next pages (its Load more, and its box as it is typed in) read as its first does.
            more6 = tiles_of("/search/more?q=" + urllib.parse.quote(f"Ned's post {tag6}"))
            check("Search holds every drawing still (his post found by its words, her art by its title), on its first"
                  " page and the ones it asks for after; the Gallery's own box finds art alone",
                  st_s == 200 and f'data-post="{words6}"' in page6 and st_a == 200 and f'data-post="{art6}"' in page6a
                  and f'data-post="{words6}"' in more6 and f'data-post="{words6}"' not in gal_box,
                  f"{st_s} {st_a}; Search's next pages hold his post {words6 in more6}")
            looks6, bad6 = {}, {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    ctx, pg = browser_as(b, None, screen, scheme, reduced=True)
                    for where, path, grid in (("gallery", f"/explore?show=everyone&q={tag6}", "[data-gal-grid].gal-grid"),
                                              ("her tab", "/@zoe/gallery", "[data-prof-list]"),
                                              ("first visit", "/", "[data-fresh]"),
                                              ("search", "/search?q=" + urllib.parse.quote(tag6), ".gal-grid[data-gal-grid]")):
                        go(pg, path, 700)
                        looks6[(screen, scheme, where)] = pg.evaluate(r"""([grid, art]) => {
                          const g = document.querySelector(grid); if (!g) return null;
                          const cs = getComputedStyle(g), first = g.firstElementChild;
                          const t = g.querySelector('.gal-tile[data-post="' + art + '"]');
                          const ground = e => { for (let n = e; n; n = n.parentElement) { const c = getComputedStyle(n).backgroundColor;
                            if (c && !/rgba\(0, 0, 0, 0\)|transparent/.test(c)) return c; } return 'rgb(255, 255, 255)'; };
                          const out = { wall: g.classList.contains('is-wall'), gaps: [cs.rowGap, cs.columnGap],
                                        tile: first ? getComputedStyle(first, '::before').display : null };
                          if (t) { const ti = t.querySelector('.gal-title'), ar = t.querySelector('.gal-artist'), pic = t.querySelector('.gal-pic');
                            out.art = { title: ti && [ti.textContent, getComputedStyle(ti).fontSize, getComputedStyle(ti).fontWeight, getComputedStyle(ti).fontStyle, getComputedStyle(ti).color, ground(ti)],
                                        artist: ar && [(ar.querySelector('.ga-who') || ar).textContent, getComputedStyle(ar).fontSize, getComputedStyle(ar).color, ground(ar)],
                                        counts: [t.querySelectorAll('.gal-n, .gal-line').length,
                                                 ((t.querySelector('.gal-artist > .db-n') || {}).textContent || '').trim()],
                                        // The pen at the line's right end, kept 8px clear of a name that runs long (its own
                                        // padding: a short name leaves more), its pen 16px.
                                        pen: (() => { const n = t.querySelector('.gal-artist > .db-n'), w = t.querySelector('.gal-artist > .ga-who');
                                          if (!n || !w) return null; const nr = n.getBoundingClientRect(), lr = ar.getBoundingClientRect(),
                                          ir = n.querySelector('.ic').getBoundingClientRect();
                                          return [Math.round((lr.right - nr.right) * 10) / 10, parseFloat(getComputedStyle(n).paddingLeft),
                                                  Math.round(ir.width * 10) / 10, Math.round((ir.left - w.getBoundingClientRect().right) * 10) / 10]; })(),
                                        label: t.getAttribute('aria-label'),
                                        edge: getComputedStyle(pic).boxShadow, radius: getComputedStyle(pic).borderTopLeftRadius }; }
                          return out; }""", [grid, art6])
                    close_ctx(ctx, pg)
            for k, v in looks6.items():
                why = []
                a = (v or {}).get("art")
                if not v or not a or not a["title"] or not a["artist"]:
                    why.append(f"no art tile {v}")
                else:
                    if a["title"][:4] != [f"Harbour {tag6}", "15px", "600", "italic"] or ratio(rgb(a["title"][4]), rgb(a["title"][5])) < 4.5:
                        why.append(f"title {a['title']}")
                    if not a["artist"][0].startswith("Zoe Grant · ") or a["artist"][1] != "13px" or ratio(rgb(a["artist"][2]), rgb(a["artist"][3])) < 4.5:
                        why.append(f"artist {a['artist']}")
                    if not a["pen"] or abs(a["pen"][0]) > 0.5 or a["pen"][1] != 8 or a["pen"][2] != 16 or a["pen"][3] < 8:
                        why.append(f"pen {a['pen']}")
                    # (Its colours, for somebody who can't see it, and its time in whole words: skribl/telling.py, verify_told.)
                    if a["counts"] != [0, "1"] or not re.fullmatch(rf"Harbour {tag6}, art by Zoe Grant, in [a-z, ]+, drawn in {a['artist'][0].split(' · ', 1)[-1].split(' ')[0]} (second|minute)s?, 1 draw-back", a["label"] or ""):
                        why.append(f"counts {a['counts']} label {a['label']}")
                    if k[2] != "search" and (v["gaps"] != ["30px", "18px"] or v["tile"] != "none" or not v["wall"]
                                             or a["radius"] != "6px" or "0px 0px 0px" not in (a["edge"] or "")):
                        why.append(f"wall {v['wall']} {v['gaps']} {v['tile']} {a['radius']} {a['edge']}")
                    if k[2] == "search" and v["wall"]:
                        why.append("search on the wall")
                if why:
                    bad6[" ".join(k)] = why
            check("art's tile says its title (15px, 600, italic) and its artist and time (13px, the second ink), each 4.5:1"
                  " and more, the pen and its count at the end of the artist's line and no other count (round seven's"
                  " a), named by them and no more (\", 1 draw-back\"); the Gallery's grids, her tab's and the first"
                  " visit's wear the wall"
                  " (30px, 18px, no tile behind, one edge round a picture of 6px corners); Search keeps its tiles, art's"
                  " tile among them with its title: a phone and a desk, light and dark",
                  len(looks6) == 16 and not bad6, json.dumps(bad6)[:700])
            empty = {}
            nina = someone(b, "nina", "Nina Ward")
            ctx, pg = browser_as(b, nina, "phone", "light", reduced=True)
            go(pg, "/@nina/gallery", 600)
            empty["own"] = pg.evaluate("() => (document.querySelector('[data-prof-none]') || {}).textContent")
            go(pg, "/@ned/gallery", 600)
            empty["his"] = pg.evaluate("() => (document.querySelector('[data-prof-none]') || {}).textContent")
            close_ctx(ctx, pg)
            check("a person's Gallery with no art says so, in art's words",
                  (empty["own"] or "").strip() == "No art here yet. When you post a drawing as art, it shows up here."
                  and (empty["his"] or "").strip() == "No art from Ned yet. When Ned posts some, it shows up here.", empty)
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(8, exc)

    # ------------------------------------------------------------------ 9
    if part(9, "Skribl's Gallery at the site's own address holds the site's (step 4's first piece)"):
        try:
            # THE SITE'S ADDRESS AND THE DEMO'S NAME (the map, part three, decisions 9 and 10; section 86): at an
            # address SKRIBL_SOCIAL_HOME_HOSTS names (127.0.0.1 in this run) Skribl's listing of many people's
            # drawings holds what the site's Gallery holds; at the demo's own name (localhost) it is Skribl's own.
            HOME9 = BASE.replace("localhost", "127.0.0.1")

            def listing9(base, q="", who=None):
                h = {"X-Forwarded-For": address()}
                if who is not None:
                    h["Cookie"] = "; ".join(f"{c['name']}={c['value']}" for c in who.ctx.cookies(BASE))
                url = base + "/api/skribls?limit=100" + ("&q=" + urllib.parse.quote(q) if q else "")
                with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
                    return [i["id"] for i in json.loads(r.read())["items"]]

            vic = someone(b, "vic9", "Vic Ray")
            wes = someone(b, "wes9", "Wes Lund")
            uma = someone(b, "uma9", "Uma Bell")

            def art9(who, title, seed):
                c = who.client()
                c.get("/")
                st_, j_ = c.post_json("/posts", {"art": True, "title": title, "payload": drawing(seed=seed)})
                return j_.get("post") if st_ == 200 and isinstance(j_, dict) else None

            a9 = art9(vic, "Harbour at nine", 91)
            hid9 = art9(vic, "Quiet pond at nine", 92)
            hc = vic.client()
            hc.get("/")
            hidden_st = hc.post_json(f"/p/{hid9}/gallery", {"gallery": False})[0]
            words9 = make_post(vic, "Words at nine, and a drawing", seed=93)
            c9 = art9(wes, "Windmill at nine", 94)
            d9 = make_drawing(vic, "Shown outside a post at nine", seed=95)
            uc = uma.client()
            uc.get("/")
            muted_st = uc.post_json("/@wes9/mute", {})[0]
            # Skribl's own drawing, nobody's: posted at the demo's name through Skribl's API, public.
            anon_ctx, anon_pg = browser_as(b, None, "desk", "light")
            anon_pg.goto(BASE + "/skribl-pad", wait_until="domcontentloaded")
            anon_st, anon9 = anon_pg.evaluate(PAD, ["Nobody's at nine", "public", 96])
            close_ctx(anon_ctx, anon_pg)
            sk = {k: skribl_of(v) for k, v in (("art", a9), ("hidden", hid9), ("words", words9), ("wes", c9))}
            at_home = listing9(HOME9)
            at_demo = listing9(BASE)
            held = [d9, sk["wes"], sk["art"]]   # newest first: the drawing outside a post, Wes's art, Vic's art
            # The site's own Gallery, for everybody, as its tiles say it (the same scene).
            gst, gal = vic.client().get("/explore")
            gal_ids = set(re.findall(r'data-post="([^"]+)"', gal))
            mine9 = [x for x in at_home if x in set(sk.values()) | {d9, anon9}]
            check("at the site's own address Skribl's listing holds the site's Gallery: its art and the drawing waiting"
                  " to be made art, newest first; never a post with words, art hidden from the Gallery, or Skribl's own"
                  " drawing that nobody on the site made",
                  all([a9, hid9, words9, c9, d9, anon9]) and hidden_st == 200 and mine9 == held
                  and {a9, c9} <= gal_ids and hid9 not in gal_ids and words9 not in gal_ids,
                  json.dumps({"listed": mine9, "wanted": held, "hidden": hidden_st, "gallery": [a9 in gal_ids, c9 in gal_ids,
                              hid9 in gal_ids, words9 in gal_ids]}))
            check("...at the demo's own name it is Skribl's own, as it was: the public drawings (nobody's, and the one"
                  " shown outside a post), none of the site's art",
                  anon_st == 201 and anon9 in at_demo and d9 in at_demo
                  and not ({sk["art"], sk["hidden"], sk["words"], sk["wes"]} & set(at_demo)),
                  json.dumps({"listed": [x for x in at_demo if x in set(sk.values()) | {d9, anon9}]}))
            check("...its search at the site's address finds art by its title, and nothing it does not hold",
                  listing9(HOME9, "Harbour at nine") == [sk["art"]] and listing9(HOME9, "Nobody's at nine") == []
                  and listing9(HOME9, "Quiet pond") == [],
                  json.dumps({"harbour": listing9(HOME9, "Harbour at nine"), "nobody": listing9(HOME9, "Nobody's at nine")}))
            uma_home = listing9(HOME9, who=uma)
            check("...and the viewer's mute still narrows it: Uma, who muted Wes, is not shown his art there",
                  muted_st == 200 and sk["wes"] not in uma_home and sk["art"] in uma_home,
                  json.dumps({"muted": muted_st, "listed": [x for x in uma_home if x in set(sk.values())]}))
            # Skribl's own Gallery page there, in Skribl's own app (?app=1): since Dec 13 (the owner's yes to
            # "Blooby's Pad, the same everywhere", app.py `own_app`) the site's own Gallery, as in a browser there
            # (section 11), showing them.
            ctx, pg = browser_as(b, None, "desk", "light")
            pg.goto(HOME9 + "/gallery?app=1", wait_until="networkidle")
            pg.wait_for_timeout(1500)
            landed9 = urllib.parse.urlsplit(pg.url).path
            close_ctx(ctx, pg)
            check("...Skribl's own Gallery page at the site's address, in Skribl's own app too, sends people to the"
                  " site's own Gallery",
                  landed9 == "/explore", json.dumps({"landed": landed9}))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(9, exc)

    # ------------------------------------------------------------------ 10
    if part(10, "posting from Skribl's own pages at the site's address (step 4's second piece)"):
        # ROUND NINE (the owner's "I'll say yes to all", Dec 8, about 6:40 PM; docs/SOCIAL-SITE.md section 86): at
        # the site's own address (127.0.0.1 in this run) the Pad and Flip on their own pages post on the site
        # (skribl/posttarget.py, social/compose.py skribl_post_target). Signed out, the sheet asks them to sign in,
        # the drawing kept; signed in, Make's two ways: art posted there and opened, a post's drawing handed into
        # Make. At the demo's own name (localhost) the sheet is Skribl's own, as it was.
        try:
            HOME10 = BASE.replace("localhost", "127.0.0.1")
            cara = someone(b, "cara10", "Cara Moss")
            FLIP10 = json.loads((ROOT / "skribl/static/help/demos/flip-bounce.json").read_text())
            FLIP10.pop("thumbnail", None)
            DOC10 = drawing(n=40, seed=101)

            def home10(who, screen="phone", scheme="light"):
                """A browser at the site's own address, signed in as `who` (their cookies, at that address) or nobody."""
                ctx_, pg_ = browser_as(b, None, screen, scheme)
                if who is not None:
                    ctx_.add_cookies([dict({k: v for k, v in c.items() if k in ("name", "value", "path", "httpOnly",
                                                                            "sameSite", "secure", "expires")},
                                           domain="127.0.0.1") for c in who.ctx.cookies(BASE)])
                return ctx_, pg_

            def editor10(pg_, base, path="/skribl-pad", kind="pad", load=True):
                pg_.goto(base + path, wait_until="networkidle")
                pg_.wait_for_function("() => typeof applyFlipDraftObject === 'function'" if kind == "flip"
                                      else "() => typeof loadSkribl === 'function'", timeout=20000)
                pg_.wait_for_timeout(900)
                if load:
                    pg_.evaluate("(d) => applyFlipDraftObject(d)" if kind == "flip" else "(d) => loadSkribl(d)",
                                 FLIP10 if kind == "flip" else DOC10)
                    pg_.wait_for_timeout(500)
                    pg_.evaluate("() => { const r = document.getElementById('recordBtn');"
                                 " if (typeof recording !== 'undefined' && recording && r) r.click(); }")
                    pg_.wait_for_timeout(200)

            def post10(pg_):
                pg_.click("#postBtn")
                pg_.wait_for_function("() => !document.getElementById('postOverlay').hidden", timeout=15000)
                pg_.wait_for_timeout(900)

            def points10(pg_):
                return pg_.evaluate("() => typeof strokes !== 'undefined' ? strokes.length"
                                    " : (typeof frames !== 'undefined' ? frames.length : -1)")

            SHEET10 = r"""() => { const d = document, s = d.getElementById('postSheet'), vis = e => !!e && e.getClientRects().length > 0;
              const go = d.getElementById('postSigninGo'), t = d.getElementById('postTitleInput'), st = d.getElementById('postStatus');
              const tick = d.getElementById('postPublicInput');
              return { signin: s.classList.contains('is-signin'), open: !d.getElementById('postOverlay').hidden,
                words: [...s.querySelectorAll('.post-signin-top .export-head, .post-signin-top .export-sub, #postSigninGo, .post-signin-note, #postSigninKeep')]
                  .filter(vis).map(e => e.textContent.trim().replace(/\s+/g, ' ')),
                go: vis(go) ? go.getAttribute('href') : null,
                tall: [...s.querySelectorAll('#postSigninGo, #postSigninKeep')].filter(vis).map(e => Math.round(e.getBoundingClientRect().height)),
                preview: vis(d.getElementById('postPreviewImg')) && !!d.getElementById('postPreviewImg').getAttribute('src'),
                pill: vis(d.getElementById('postAs')) ? [...d.querySelectorAll('#postAs button')].map(x => [x.textContent, x.getAttribute('aria-pressed')]) : null,
                line: vis(d.getElementById('postSub')) ? d.getElementById('postSub').textContent : null,
                title: vis(t), hint: t ? t.placeholder : null,
                button: vis(d.getElementById('postSubmitBtn')) ? d.getElementById('postSubmitLabel').textContent : null,
                own: [vis(d.getElementById('postCaptionAdd')), vis(tick && tick.closest('.post-check'))],
                target: !!d.getElementById('skriblPostTarget'),
                status: st && !st.hidden ? d.getElementById('postStatusLabel').textContent : null }; }"""
            INK10 = r"""() => {
              const lum = (c) => { const m = c.match(/[\d.]+/g).map(Number); const [r, g, b] = m.slice(0, 3).map(v => { v /= 255;
                return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
              const rgba = (c) => { const m = c.match(/[\d.]+/g).map(Number); return [m[0], m[1], m[2], m.length > 3 ? m[3] : 1]; };
              const over = (top, under) => { const a = rgba(top), b = rgba(under); return 'rgb(' + [0, 1, 2].map(i => a[i] * a[3] + b[i] * (1 - a[3])).join(', ') + ')'; };
              const ratio = (a, b) => { const x = lum(a), y = lum(b); return Math.round(100 * (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05)) / 100; };
              const ground = (el) => { const st = []; for (let e = el; e; e = e.parentElement) { const c = getComputedStyle(e).backgroundColor;
                if (c && !/rgba\(0, 0, 0, 0\)|transparent/.test(c)) { st.push(c); if (rgba(c)[3] >= 1) break; } }
                let g = 'rgb(255, 255, 255)'; for (let i = st.length - 1; i >= 0; i--) g = over(st[i], g); return g; };
              const s = document.getElementById('postSheet');
              return [...s.querySelectorAll('.post-signin-top .export-head, .post-signin-top .export-sub, #postSigninGo, .post-signin-note, #postSigninKeep')]
                .filter(e => e.getClientRects().length).map(e => { const g = ground(e);
                  return [e.id || e.className, ratio(over(getComputedStyle(e).color, g), g)]; }); }"""

            # 1. SIGNED OUT: the sheet is its sign-in, in the site's words, over the drawing's picture; a phone in
            # light and a desk in dark.
            out10, ink10 = {}, {}
            for screen, scheme in (("phone", "light"), ("desk", "dark")):
                ctx, pg = home10(None, screen, scheme)
                editor10(pg, HOME10)
                post10(pg)
                out10[(screen, scheme)] = pg.evaluate(SHEET10)
                ink10[(screen, scheme)] = pg.evaluate(INK10)
                close_ctx(ctx, pg)
            SIGNIN = ["Post it on Blooby", "Sign in first. Your drawing stays right here while you do.",
                      "Sign in with a passkey", "Face ID, Touch ID or Windows Hello. No password.",
                      "New to Blooby? It’s invite-only for now: a friend on Blooby can send you a link.", "Keep drawing"]
            bad10 = {f"{k[0]} {k[1]}": v for k, v in out10.items()
                     if not (v["signin"] and v["open"] and v["words"] == SIGNIN and v["preview"] and v["target"]
                             and v["pill"] is None and not v["title"] and v["button"] is None and v["own"] == [False, False]
                             and min(v["tall"] or [0]) >= 44 and len(v["tall"]) == 2
                             and urllib.parse.urlsplit(v["go"] or "").path == "/signin"
                             and urllib.parse.parse_qs(urllib.parse.urlsplit(v["go"] or "").query).get("next") == ["/skribl-pad?post=1"])}
            check("signed out at the site's address, the Pad's Post is a sheet that asks to sign in, in the site's words"
                  " (Post it on Blooby, the drawing stays, Sign in with a passkey, how, invite-only, Keep drawing), over"
                  " the drawing's picture, nothing else of the sheet; its link signs in and comes back to the Pad with"
                  " ?post=1; its two buttons 44px and more: a phone in light, a desk in dark",
                  len(out10) == 2 and not bad10, json.dumps(bad10 or {f"{k[0]} {k[1]}": v["go"] for k, v in out10.items()}))
            check("...its words at 4.5:1 and more on what is painted behind them, light and dark",
                  len(ink10) == 2 and all(len(v) == 6 and min(r for _, r in v) >= 4.5 for v in ink10.values()),
                  json.dumps({f"{k[0]} {k[1]}": v for k, v in ink10.items()}))
            # Keep drawing puts it away; Sign in goes, and the drawing is there when they come back.
            ctx, pg = home10(None)
            editor10(pg, HOME10)
            post10(pg)
            pg.click("#postSigninKeep")
            pg.wait_for_timeout(700)
            kept10 = {"closed": pg.evaluate("() => document.getElementById('postOverlay').hidden"), "points": points10(pg)}
            post10(pg)
            with pg.expect_navigation(timeout=20000):
                pg.click("#postSigninGo")
            pg.wait_for_timeout(400)
            went10 = urllib.parse.urlsplit(pg.url)
            editor10(pg, HOME10, load=False)
            pg.wait_for_timeout(600)
            kept10["back"] = points10(pg)
            close_ctx(ctx, pg)
            check("...Keep drawing puts the sheet away, the drawing as it was; Sign in with a passkey goes to sign in"
                  " (asking to come back) and the drawing is on the Pad when they come back",
                  kept10 == {"closed": True, "points": 40, "back": 40} and went10.path == "/signin"
                  and urllib.parse.parse_qs(went10.query).get("next") == ["/skribl-pad?post=1"],
                  json.dumps({"kept": kept10, "went": pg.url if False else went10.geturl()}))

            # 2. SIGNED IN: Make's two ways, art chosen; nothing of Skribl's own sheet.
            ctx, pg = home10(cara)
            editor10(pg, HOME10)
            post10(pg)
            in10 = pg.evaluate(SHEET10)
            pg.click("#postAs button[data-as=post]")
            pg.wait_for_timeout(700)
            add10 = pg.evaluate(SHEET10)
            pg.click("#postAs button[data-as=art]")
            pg.wait_for_timeout(700)
            check("signed in, the sheet offers Make's two ways, art chosen: Post as art | Add to a post, art's line, the"
                  " title (\"Untitled\"), Post as art; Add to a post says it goes into Make (Add to post, no title); no"
                  " caption, no public tick and no sign-in",
                  not in10["signin"] and in10["pill"] == [["Post as art", "true"], ["Add to a post", "false"]]
                  and in10["line"] == "It goes on Home and in the Gallery, on its own" and in10["title"]
                  and in10["hint"] == "Untitled" and in10["button"] == "Post as art" and in10["own"] == [False, False]
                  and in10["words"] == [] and add10["pill"] == [["Post as art", "false"], ["Add to a post", "true"]]
                  and add10["line"] == "It goes into Make, where you add your words" and not add10["title"]
                  and add10["button"] == "Add to post",
                  json.dumps({"art": in10, "post": add10}))

            # 3. POST AS ART: refused once (said in the site's words, Try again), then posted, once, with one key,
            # and its page opens; the Pad keeps nothing of it.
            pg.fill("#postTitleInput", "Lanterns from the Pad")
            pg.evaluate("""() => { window.__said10 = []; const l = document.getElementById('postStatusLabel');
              new MutationObserver(() => { const t = l.textContent; if (t && window.__said10[window.__said10.length - 1] !== t) window.__said10.push(t); })
                .observe(l, { childList: true, characterData: true, subtree: true }); }""")
            top10 = db("select coalesce(max(id), 0) from social_posts")[0][0]
            sent10 = []

            def refuse10(route):
                sent10.append(route.request.post_data_json)
                route.fulfill(status=429, content_type="application/json", body=json.dumps({"error": "limited"}))
            pg.route(lambda u: urllib.parse.urlsplit(u).path == "/posts", refuse10)
            pg.click("#postSubmitBtn")
            pg.wait_for_timeout(1200)
            refused10 = pg.evaluate(SHEET10)
            said10 = pg.evaluate("() => window.__said10")
            KEPT10 = "() => JSON.parse(localStorage.getItem('skribl_autosave_v1:done') || '[]').length"
            kept10 = [pg.evaluate(KEPT10)]
            pg.unroute_all()
            pg.route(lambda u: urllib.parse.urlsplit(u).path == "/posts",
                     lambda route: (sent10.append(route.request.post_data_json), route.continue_()))
            with pg.expect_navigation(timeout=30000):
                pg.click("#postSubmitBtn")
            pg.wait_for_timeout(800)
            pg.unroute_all()
            landed10 = {"path": urllib.parse.urlsplit(pg.url).path, "host": urllib.parse.urlsplit(pg.url).hostname,
                        "title": pg.evaluate("() => (document.querySelector('.art-title') || {}).textContent || ''"),
                        "pill": pg.evaluate("() => !!document.querySelector('.art-tag')")}
            kept10.append(pg.evaluate(KEPT10))
            made10 = db("select p.public_id, p.is_art, p.words, p.title, s.payload_json from social_posts p join skribl_posts s"
                        " on s.public_id = p.skribl_id where p.id > ? order by p.id", (top10,))
            pts10 = None
            if made10:
                try:
                    pts10 = sum(len(f.get("strokes") or []) for f in json.loads(made10[0][4]).get("frames") or [])
                except (TypeError, ValueError):
                    pts10 = None
            keys10 = [x.get("key") for x in sent10 if isinstance(x, dict)]
            check("Post as art: while it goes the sheet says Posting…; refused (too many posts), it says why in the site's"
                  " words and its button says Try again; Try again posts it once, with the same key: art, its title, no"
                  " words, the drawing's 40 points",
                  "Posting…" in (said10 or []) and refused10["status"] == "Lots of posts in a short while. Wait a little,"
                  " then try again." and refused10["button"] == "Try again" and refused10["open"]
                  and len(sent10) == 2 and all(x.get("art") is True and x.get("title") == "Lanterns from the Pad"
                                                for x in sent10)
                  and len(set(keys10)) == 1 and bool(keys10[0])
                  and len(made10) == 1 and made10[0][1] == 1 and made10[0][2] == "" and made10[0][3] == "Lanterns from the Pad"
                  and pts10 == 40,
                  json.dumps({"said": said10, "refused": refused10, "sent": [{k: v for k, v in (x or {}).items() if k != "payload"}
                                                                            for x in sent10],
                              "made": [r[:4] for r in made10], "points": pts10}))
            # A STEP BACK finds the Pad as it was left, its drawing on it: as after Skribl's own Post, whose link
            # page's Back to Pad verify_linkpage holds (the Pad writes what is on the screen as the page goes).
            pg.go_back(wait_until="networkidle")
            pg.wait_for_function("() => typeof loadSkribl === 'function'", timeout=20000)
            pg.wait_for_timeout(900)
            after10 = [urllib.parse.urlsplit(pg.url).path, points10(pg)]
            close_ctx(ctx, pg)
            check("...posted, the art's own page opens at the site's address (its title, the gold pill), and a step back"
                  " finds the Pad as it was left, its drawing on it, as after Skribl's own Post",
                  bool(made10) and landed10 == {"path": f"/p/{made10[0][0]}", "host": "127.0.0.1",
                                                "title": "Lanterns from the Pad", "pill": True}
                  and after10 == ["/skribl-pad", 40],
                  json.dumps({"landed": landed10, "back on the Pad": after10}))

            check("...and once it is posted, not before, the Pad's other tabs are told it is kept: one still showing it has"
                  " no need to keep it too (lib/othertab.js done; verify_twotabs)", kept10 == [0, 1], str(kept10))

            # 4. ADD TO A POST: handed into Make, nothing posted, nothing left handed over; the words written there
            # and posted, the post is the words and the drawing. The Pad keeps its drawing until then and after (the
            # site never writes to Skribl's own keeping).
            n10 = db("select count(*) from social_posts")[0][0]
            ctx, pg = home10(cara)
            editor10(pg, HOME10)
            post10(pg)
            pg.click("#postAs button[data-as=post]")
            pg.wait_for_timeout(700)
            with pg.expect_navigation(timeout=30000):
                pg.click("#postSubmitBtn")
            try:
                pg.wait_for_function("() => !!(window.SocialComposer && SocialComposer.attached())", timeout=25000)
            except Exception:  # noqa: BLE001 -- never attached: the row below says so
                pass
            pg.wait_for_timeout(600)
            added10 = pg.evaluate("""async () => { const a = SocialComposer.attached(), w = document.getElementById('composeSheet');
              const left = await new Promise(res => { const q = indexedDB.open('skribl-handoff'); q.onerror = () => res('none');
                q.onsuccess = () => { const db = q.result; try { const g = db.transaction('handed').objectStore('handed').count();
                  g.onsuccess = () => res(g.result); g.onerror = () => res('err'); } catch (e) { res('nostore'); } }; });
              return { open: !!w && !w.hidden, kind: a ? a.kind : null, left, search: location.search, path: location.pathname }; }""")
            added10["posts"] = db("select count(*) from social_posts")[0][0] - n10
            added10["post"] = None
            if added10["open"] and added10["kind"]:
                pg.fill("#composeSheet [data-compose-words]", "Lanterns, and the walk home")
                with pg.expect_navigation(timeout=30000):
                    pg.click("#composeSheet [data-compose-post]")
                pg.wait_for_timeout(800)
                row10 = db("select p.words, p.is_art, s.payload_json from social_posts p join skribl_posts s"
                           " on s.public_id = p.skribl_id where p.public_id = ?",
                           (urllib.parse.urlsplit(pg.url).path.rsplit("/", 1)[-1],))
                try:
                    added10["post"] = [row10[0][0], row10[0][1], sum(len(f.get("strokes") or [])
                                                                     for f in json.loads(row10[0][2]).get("frames") or [])]
                except (IndexError, TypeError, ValueError):
                    pass
            editor10(pg, HOME10, load=False)
            added10["pad"] = points10(pg)
            close_ctx(ctx, pg)
            check("Add to a post: Make opens at the site's address with the drawing in it, the address says nothing of it,"
                  " nothing is posted and nothing is left handed over; posted with words there, the post is the words and"
                  " the drawing (its 40 points); the Pad keeps its drawing",
                  added10 == {"open": True, "kind": "payload", "left": 0, "search": "", "path": "/", "posts": 0,
                              "post": ["Lanterns, and the walk home", 0, 40], "pad": 40},
                  json.dumps(added10))

            # 5. BACK FROM SIGNING IN: the sign-in's way back (signed in, it goes straight on) opens the sheet again
            # over the drawing, and the address forgets ?post=1.
            ctx, pg = home10(cara)
            editor10(pg, HOME10)
            pg.wait_for_timeout(1600)            # the autosave written, as a person's drawing is
            pg.goto(HOME10 + out10[("phone", "light")]["go"], wait_until="networkidle")
            pg.wait_for_function("() => typeof loadSkribl === 'function'", timeout=20000)
            pg.wait_for_timeout(1800)
            back10 = {"path": urllib.parse.urlsplit(pg.url).path, "search": urllib.parse.urlsplit(pg.url).query,
                      "open": pg.evaluate("() => !document.getElementById('postOverlay').hidden"),
                      "points": points10(pg), "pill": pg.evaluate(SHEET10)["pill"]}
            close_ctx(ctx, pg)
            check("back from signing in (?post=1): the Pad, the drawing on it, the sheet open on Make's two ways, and the"
                  " address says nothing of it",
                  back10 == {"path": "/skribl-pad", "search": "", "open": True, "points": 40,
                             "pill": [["Post as art", "true"], ["Add to a post", "false"]]},
                  json.dumps(back10))

            # 6. FLIP TOO: its sheet the same, and art from Flip posted, a flip book.
            ctx, pg = home10(cara)
            editor10(pg, HOME10, "/flip", "flip")
            post10(pg)
            flip10 = pg.evaluate(SHEET10)
            pg.fill("#postTitleInput", "Bouncing from Flip")
            with pg.expect_navigation(timeout=30000):
                pg.click("#postSubmitBtn")
            pg.wait_for_timeout(600)
            fmade = db("select p.public_id, p.is_art, p.title, s.payload_json from social_posts p join skribl_posts s"
                       " on s.public_id = p.skribl_id order by p.id desc limit 1")
            fkind = None
            if fmade:
                try:
                    fkind = json.loads(fmade[0][3]).get("playbackMode")
                except (TypeError, ValueError):
                    fkind = None
            flanded = urllib.parse.urlsplit(pg.url).path
            pg.go_back(wait_until="networkidle")
            pg.wait_for_function("() => typeof applyFlipDraftObject === 'function'", timeout=20000)
            pg.wait_for_timeout(900)
            fafter = pg.evaluate("() => [frames.length, frames.reduce((n, f) => n + f.strokes.length, 0)]")
            fwant = [len(FLIP10["frames"]), sum(len(f.get("strokes") or []) for f in FLIP10["frames"])]
            close_ctx(ctx, pg)
            check("Flip too: its own page at the site's address offers the same two ways, and Post as art posts the flip"
                  " book as art and opens it; a step back finds Flip as it was left, as after its own Post",
                  flip10["pill"] == [["Post as art", "true"], ["Add to a post", "false"]] and flip10["button"] == "Post as art"
                  and flip10["own"] == [False, False] and bool(fmade) and fmade[0][1] == 1
                  and fmade[0][2] == "Bouncing from Flip" and fkind == "flip" and flanded == f"/p/{fmade[0][0]}"
                  and fafter == fwant,
                  json.dumps({"sheet": flip10, "made": [r[:3] for r in fmade], "kind": fkind, "landed": flanded,
                              "flip after": fafter, "want": fwant}))

            # 7. THE DEMO'S OWN NAME, AND MAKE: Skribl's own Post, as it was; and the editors in Make never carry it.
            demo10 = {}
            for who in (None, cara):
                ctx, pg = browser_as(b, who, "phone", "light")
                editor10(pg, BASE)
                post10(pg)
                demo10["cara" if who else "nobody"] = pg.evaluate(SHEET10)
                close_ctx(ctx, pg)
            in_make = {}
            for path in ("/skribl-pad?compose=1", "/flip?compose=1"):
                req = urllib.request.Request(HOME10 + path, headers={
                    "X-Forwarded-For": cara.xff,
                    "Cookie": "; ".join(f"{c['name']}={c['value']}" for c in cara.ctx.cookies(BASE))})
                with urllib.request.urlopen(req, timeout=30) as r:
                    in_make[path] = [r.status, "skriblPostTarget" in r.read().decode("utf-8", "replace")]
            check("at the demo's own name the sheet is Skribl's own, signed out or in (no sign-in, no pill, its caption"
                  " and public tick); and the Pad and Flip in Make at the site's address never carry the site's way",
                  all(not v["signin"] and not v["target"] and v["pill"] is None and v["own"] == [True, True]
                      and v["button"] not in ("Post as art", "Add to post") for v in demo10.values())
                  and in_make == {"/skribl-pad?compose=1": [200, False], "/flip?compose=1": [200, False]},
                  json.dumps({"demo": {k: [v["signin"], v["target"], v["pill"], v["own"], v["button"]] for k, v in demo10.items()},
                              "make": in_make}))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(10, exc)

    # ------------------------------------------------------------------ 11
    if part(11, "at the site's own address Skribl's pages use the site's places: the way back, the menu's rows, Gallery and Library"):
        # THE COHESION REVIEW'S SECOND DECISION (the owner's "All yes" to its mock, Dec 9; docs/SOCIAL-SITE.md section
        # 90): at the site's own address (127.0.0.1 here) the Pad's and Flip's own pages lead with a ‹ in the place and
        # at the size of Make's ✕, going back where you came from, absent with nothing before; the ☰'s Library is
        # "Your page" and its Public gallery the site's Gallery; Skribl's /library and /gallery send people there.
        # Skribl's own app, and the demo's own name (localhost), keep Skribl's.
        try:
            HOME11 = BASE.replace("localhost", "127.0.0.1")
            dee = someone(b, "dee11", "Dee Hart")
            DOC11 = drawing(n=40, seed=111)

            def home11(who, screen="phone", scheme="light"):
                """A browser at the site's own address, signed in as `who` (their cookies, at that address) or nobody."""
                ctx_, pg_ = browser_as(b, None, screen, scheme)
                if who is not None:
                    ctx_.add_cookies([dict({k: v for k, v in c.items() if k in ("name", "value", "path", "httpOnly",
                                                                            "sameSite", "secure", "expires")},
                                           domain="127.0.0.1") for c in who.ctx.cookies(BASE)])
                return ctx_, pg_

            def booted11(fr_):
                fr_.wait_for_function("() => !!(window.__skriblBoot && (window.__skriblBoot.pad || window.__skriblBoot.flip))",
                                      timeout=30000)
                fr_.evaluate("() => { if (window.SkriblHints) window.SkriblHints.hide(); }")

            def own11(pg_, path, base=None, before="/"):
                """The editor's own page; come to from a page of the site (a link followed: the page before is the
                site's), or with `before` None, opened fresh."""
                base = base or HOME11
                if before:
                    pg_.goto(base + before, wait_until="domcontentloaded")
                    pg_.wait_for_timeout(500)
                    with pg_.expect_navigation(timeout=30000):
                        pg_.evaluate("(p) => { location.href = p; }", path)
                else:
                    pg_.goto(base + path, wait_until="domcontentloaded")
                booted11(pg_)
                pg_.wait_for_timeout(500)

            def make11(pg_, kind):
                """The editor over Make: the composer's Draw or Flip, at the site's address; its frame."""
                pg_.goto(HOME11 + "/", wait_until="domcontentloaded")
                ready(pg_)
                pg_.wait_for_timeout(400)
                pg_.evaluate("""() => { const b = [...document.querySelectorAll('[data-make]')].find(e => e.getClientRects().length
                  && getComputedStyle(e).visibility !== 'hidden'); b.click(); }""")
                pg_.wait_for_function("() => document.getElementById('composeSheet').classList.contains('is-open')", timeout=15000)
                pg_.wait_for_timeout(600)
                pg_.click(f"#composeSheet [data-compose-open={kind}]")
                end = time.time() + 30
                while time.time() < end:
                    fr_ = next((f for f in pg_.frames if "compose=1" in (f.url or "")
                                and ("/flip" in f.url) == (kind == "flip")), None)
                    if fr_:
                        try:
                            booted11(fr_)
                            pg_.wait_for_timeout(900)
                            return fr_
                        except Exception:  # noqa: BLE001
                            pass
                    pg_.wait_for_timeout(200)
                return None

            LEAD11 = r"""() => { const r = e => { if (!e || !e.getClientRects().length) return null; const b = e.getBoundingClientRect();
                return [Math.round(b.left * 10) / 10, Math.round(b.top * 10) / 10, Math.round(b.width * 10) / 10, Math.round(b.height * 10) / 10]; };
              const btn = document.getElementById('editorBackBtn') || document.getElementById('composeCloseBtn');
              const name = document.querySelector('.header .side-pill, .header .brand, .header .flip-word');     // (the pill, since Dec 28: the paper has its two sides in Make too)
              return { btn: r(btn), name: r(name), marked: document.documentElement.hasAttribute('data-skribl-back'),
                       inPage: !!document.getElementById('editorBackBtn') }; }"""

            def near(a, b_, tol=0.6):
                return bool(a) and bool(b_) and len(a) == len(b_) and all(abs(x - y) <= tol for x, y in zip(a, b_))

            # 1. THE ‹ WHERE MAKE'S ✕ IS: the Pad's and Flip's own pages, come to from the site's Home, beside the same
            # editor over Make, a phone and a desk.
            lead11 = {}
            for screen in ("phone", "desk"):
                for kind, path in (("pad", "/skribl-pad"), ("flip", "/flip")):
                    ctx, pg = home11(dee, screen)
                    own11(pg, path)
                    own = pg.evaluate(LEAD11)
                    close_ctx(ctx, pg)
                    ctx, pg = home11(dee, screen)
                    fr = make11(pg, kind)
                    made = fr.evaluate(LEAD11) if fr else None
                    close_ctx(ctx, pg)
                    lead11[f"{screen} {kind}"] = {"own": own, "make": made}
            want_size = {"phone": 40, "desk": 44}
            # The Pad's ✕ is its 40px button (44 on a desk), as the mock measured; Flip's is its own tool button,
            # whatever size it is in Make: the ‹ is the same box as the ✕ in each.
            bad11 = [k for k, v in lead11.items()
                     if not (v["own"] and v["own"]["marked"] and v["make"] and near(v["own"]["btn"], v["make"]["btn"])
                             and near(v["own"]["name"], v["make"]["name"])
                             and (k.endswith("flip") or v["own"]["btn"][2] == want_size[k.split()[0]] == v["own"]["btn"][3]))]
            check("the Pad's and Flip's own pages, come to from the site, lead with a ‹ in Make's ✕'s place at its size"
                  " (the Pad's 40px on a phone, 44 on a desk), the pill beside it where it stands in Make: one header, in"
                  " Make or not", not bad11, json.dumps({k: lead11[k] for k in (bad11 or list(lead11))}))

            # 1b. LAID OUT ONCE (kind transitions, never jumpy): read on every frame from the page's first, the pill
            # never moves, and the ‹ is there from the frame it is first seen (decided in the head, not by a script
            # that comes after the first paint), the Pad and Flip.
            FRAMES11 = r"""(() => { const seen = window.__lead11 = [];
              const f = () => { const n = document.querySelector('.header .side-pill, .header .brand, .header .flip-word');
                const b = document.getElementById('editorBackBtn');
                if (n && n.getClientRects().length) seen.push([Math.round(n.getBoundingClientRect().left * 10) / 10,
                                                              !!(b && b.getClientRects().length)]);
                if (seen.length < 400) requestAnimationFrame(f); };
              requestAnimationFrame(f); })();"""
            once11 = {}
            for kind, path in (("pad", "/skribl-pad"), ("flip", "/flip")):
                ctx, pg = home11(dee, "phone")
                ctx.add_init_script(FRAMES11)
                own11(pg, path)
                pg.wait_for_timeout(900)
                seen = pg.evaluate("() => window.__lead11 || []")
                close_ctx(ctx, pg)
                once11[kind] = {"frames": len(seen), "places": sorted({x for x, _ in seen}), "back": sorted({b_ for _, b_ in seen})}
            check("the header is laid out once: read on every frame from the first, the pill never moves and the ‹ is there"
                  " from the first frame it could be seen, the Pad and Flip",
                  all(v["frames"] >= 20 and len(v["places"]) == 1 and v["back"] == [True] for v in once11.values()),
                  json.dumps(once11))

            # 2. ITS INK: the header's own (the ⋯'s), 4.5:1 and more on what is painted behind it, light and dark.
            INK11 = r"""() => { const rgba = c => { const m = c.match(/[\d.]+/g).map(Number); return [m[0], m[1], m[2], m.length > 3 ? m[3] : 1]; };
              const lum = c => { const [r, g, b] = rgba(c).slice(0, 3).map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
                return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
              const over = (top, under) => { const a = rgba(top), b = rgba(under); return 'rgb(' + [0, 1, 2].map(i => a[i] * a[3] + b[i] * (1 - a[3])).join(', ') + ')'; };
              const ground = el => { const st = []; for (let e = el; e; e = e.parentElement) { const c = getComputedStyle(e).backgroundColor;
                if (c && !/rgba\(0, 0, 0, 0\)|transparent/.test(c)) { st.push(c); if (rgba(c)[3] >= 1) break; } }
                let g = getComputedStyle(document.body).backgroundColor; if (!g || rgba(g)[3] < 1) g = 'rgb(255, 255, 255)';
                for (let i = st.length - 1; i >= 0; i--) g = over(st[i], g); return g; };
              const btn = document.getElementById('editorBackBtn'), more = document.getElementById('menuBtn');
              if (!btn) return null; const g = ground(btn), ink = over(getComputedStyle(btn).color, g);
              const x = lum(ink), y = lum(g);
              return { ink: getComputedStyle(btn).color, more: more ? getComputedStyle(more).color : null,
                       ratio: Math.round(100 * (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05)) / 100 }; }"""
            ink11 = {}
            for scheme in ("light", "dark"):
                ctx, pg = home11(dee, "phone", scheme)
                own11(pg, "/skribl-pad")
                ink11[scheme] = pg.evaluate(INK11)
                close_ctx(ctx, pg)
            check("its ink is the header's own (the ⋯'s), 4.5:1 and more on what is painted behind it, light and dark",
                  all(v and v["ink"] == v["more"] and v["ratio"] >= 4.5 for v in ink11.values()), json.dumps(ink11))

            # 3. NOTHING BEFORE, NO ‹: opened fresh at the site's address, in a browser and in Skribl's own app
            # there (the site's too since Dec 13); the name where it stands at the demo's own name, the header as
            # it was.
            fresh11 = {}
            for kind, path in (("pad", "/skribl-pad"), ("flip", "/flip")):
                ctx, pg = home11(dee, "phone")
                own11(pg, path, before=None)
                fresh11[f"{kind} fresh"] = pg.evaluate(LEAD11)
                own11(pg, path + "?app=1", before=None)
                fresh11[f"{kind} in Skribl's app"] = pg.evaluate(LEAD11)
                close_ctx(ctx, pg)
                ctx, pg = browser_as(b, dee, "phone", "light")
                own11(pg, path, base=BASE)
                fresh11[f"{kind} at the demo's name"] = pg.evaluate(LEAD11)
                close_ctx(ctx, pg)
            check("with nothing before (opened fresh) there is no ‹ and no lead, the pill where it stands at the demo's own"
                  " name, in a browser and in Skribl's own app at the site's address alike; at the demo's own name, none"
                  " in the page",
                  all(not fresh11[f"{k} {w}"]["marked"] and fresh11[f"{k} {w}"]["btn"] is None
                      and fresh11[f"{k} {w}"]["inPage"]
                      and near(fresh11[f"{k} {w}"]["name"][:2], fresh11[f"{k} at the demo's name"]["name"][:2])
                      for k in ("pad", "flip") for w in ("fresh", "in Skribl's app"))
                  and all(not fresh11[f"{k} at the demo's name"]["inPage"] for k in ("pad", "flip")),
                  json.dumps(fresh11))

            # 4. PRESSED, BACK WHERE YOU CAME FROM, THE DRAWING KEPT: from the site's Gallery to the Pad, a drawing put
            # on it, the ‹ pressed; the Gallery again, and the Pad, opened again, holds the drawing.
            ctx, pg = home11(dee, "phone")
            own11(pg, "/skribl-pad", before="/explore")
            pg.evaluate("(d) => loadSkribl(d)", DOC11)
            pg.wait_for_timeout(700)
            pg.evaluate("() => { const r = document.getElementById('recordBtn'); if (typeof recording !== 'undefined' && recording && r) r.click(); }")
            pg.wait_for_timeout(300)
            drawn11 = pg.evaluate("() => strokes.length")
            try:
                with pg.expect_navigation(timeout=15000):
                    pg.tap("#editorBackBtn")
            except Exception:  # noqa: BLE001 -- a ‹ that goes nowhere is this row's red, never a stop
                pass
            pg.wait_for_timeout(600)
            back11 = urllib.parse.urlsplit(pg.url).path
            own11(pg, "/skribl-pad", before=None)
            kept11 = pg.evaluate("() => strokes.length")
            close_ctx(ctx, pg)
            check("pressed, it goes back where you came from (the site's Gallery), and the drawing is kept: the Pad, opened"
                  " again, holds it", drawn11 > 0 and back11 == "/explore" and kept11 == drawn11,
                  json.dumps({"drawn": drawn11, "back at": back11, "kept": kept11}))

            # 5. THE ☰'S ROWS: "Your page" (a person for its icon) and "Gallery", "Everyone's art on Blooby", the same
            # tile and row at the same sizes as Library and Public gallery at the demo's name, going there; Flip's too.
            # Signed in, the tile is the person's Studio (the owner's "Yes to you", Dec 12: docs/SOCIAL-SITE.md
            # section 112; verify_studio 12 walks it), the same tile; signed out, the Studio too (one Studio, Dec 13).
            ROWS11 = r"""() => { const r = e => { if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.width * 10) / 10, Math.round(b.height * 10) / 10]; };
              const lib = document.getElementById('postedItem') || document.getElementById('miPosted');
              const gal = document.getElementById('galleryItem') || document.getElementById('miGallery');
              const txt = gal && gal.querySelector('.menu-item-text'), sub = gal && gal.querySelector('.menu-item-sub');
              return { lib: lib && { words: lib.textContent.trim(), name: lib.getAttribute('aria-label'), href: lib.getAttribute('href'),
                                     person: !!lib.querySelector('svg circle[r="4"]'), box: r(lib) },
                       gal: gal && { words: txt ? txt.firstChild.textContent.trim() : null, sub: sub ? sub.textContent.trim() : null,
                                     href: gal.getAttribute('href'), box: r(gal) } }; }"""
            rows11 = {}
            for kind, path, menu in (("pad", "/skribl-pad", "#menuBtn"), ("flip", "/flip", "#moreBtn")):
                for where, base in (("site", HOME11), ("site out", HOME11), ("demo", BASE)):
                    ctx, pg = (home11(dee, "phone") if where == "site" else home11(None, "phone") if where == "site out"
                               else browser_as(b, dee, "phone", "light"))
                    own11(pg, path, base=base, before=None)
                    pg.click(menu)
                    pg.wait_for_timeout(700)
                    rows11[f"{kind} {where}"] = pg.evaluate(ROWS11)
                    close_ctx(ctx, pg)
            # ONE STUDIO, SIGNED OUT TOO (the owner's "Yes", Dec 13): the tile is the Studio there as well.
            ok11 = all(rows11[f"{k} site out"]["lib"] == {"words": "Studio", "name": "Your Studio",
                                                           "href": "/studio", "person": False,
                                                           "box": rows11[f"{k} demo"]["lib"]["box"]}
                       and rows11[f"{k} site"]["lib"] == {"words": "Studio", "name": "Your Studio",
                                                          "href": "/studio", "person": False,
                                                          "box": rows11[f"{k} demo"]["lib"]["box"]}
                       and all(rows11[f"{k} {w}"]["gal"] == {"words": "Gallery", "sub": "Everyone’s art on Blooby",
                                                             "href": "/explore",
                                                             "box": rows11[f"{k} demo"]["gal"]["box"]}
                               for w in ("site", "site out"))
                       and rows11[f"{k} demo"]["lib"]["words"] == "Library"
                       and rows11[f"{k} demo"]["gal"]["words"] == "Public gallery" for k in ("pad", "flip"))
            check("the ☰'s Library is the Studio, signed in and out (one Studio, Dec 13; section 112), and its Public"
                  " gallery \"Gallery\", \"Everyone's art on Blooby\": the same tile and row, the same sizes, going to"
                  " the Studio and the site's Gallery; Flip's ☰ the same", ok11, json.dumps(rows11))

            # 5b. THE DOOR TO BLOOBY IN SKRIBL'S OWN ICON (the owner's yes to the Pad mock's A, Dec 13: "a Blooby row,
            # since an icon's first screen has no ‹ to go back with"; app.py `door`): in Skribl's own app at the site's
            # address the ☰ has it before Settings, Blooby's own icon painted in a row's place, rounded; signed in
            # "Blooby" to Home, signed out "Sign in to Blooby" to Sign in and back to the page; in a browser there,
            # none.
            DOOR11 = r"""() => { const d = document.getElementById('doorItem') || document.getElementById('miDoor');
              if (!d) return null;
              const i = d.querySelector('img'), b = i.getBoundingClientRect(), s = document.querySelector('#menuSettingsItem');
              const at = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2);
              const t = d.querySelector('.menu-item-text');
              return { words: t.firstChild.textContent.trim(), sub: d.querySelector('.menu-item-sub').textContent.trim(),
                       href: d.getAttribute('href'), icon: new URL(i.src).pathname, box: [Math.round(b.width), Math.round(b.height)],
                       round: getComputedStyle(i).borderTopLeftRadius, painted: at === i && i.complete && i.naturalWidth > 0,
                       before: !!s && !!(d.compareDocumentPosition(s) & Node.DOCUMENT_POSITION_FOLLOWING) }; }"""
            door11 = {}
            for kind, path, menu in (("pad", "/skribl-pad", "#menuBtn"), ("flip", "/flip", "#moreBtn")):
                for where in ("in", "out", "browser"):
                    ctx, pg = home11(dee if where != "out" else None, "phone")
                    own11(pg, path + ("" if where == "browser" else "?app=1"), before=None)
                    pg.click(menu)
                    pg.wait_for_timeout(800)
                    door11[f"{kind} {where}"] = pg.evaluate(DOOR11)
                    close_ctx(ctx, pg)
            DOOR_IN = {"words": "Blooby", "sub": "Home, your page and friends", "href": "/"}
            DOOR_OUT = {"words": "Sign in to Blooby", "sub": "For your Studio, and to post there"}
            check("in Skribl's own app at the site's address, the ☰ has the door to Blooby before Settings: Blooby's own"
                  " icon, painted in a row's place (22px, rounded); signed in \"Blooby\", \"Home, your page and friends\","
                  " to Home; signed out \"Sign in to Blooby\", \"For your Studio, and to post there\", to Sign in and back"
                  " to the page; Flip's the same; in a browser there, none",
                  all(door11[f"{k} {w}"] and door11[f"{k} {w}"]["painted"] and door11[f"{k} {w}"]["before"]
                      and door11[f"{k} {w}"]["box"] == [22, 22] and door11[f"{k} {w}"]["round"] == "5px"
                      and door11[f"{k} {w}"]["icon"] == "/social/static/blooby-icon-192.png"
                      for k in ("pad", "flip") for w in ("in", "out"))
                  and all({x: door11[f"{k} in"][x] for x in DOOR_IN} == DOOR_IN
                          and {x: door11[f"{k} out"][x] for x in DOOR_OUT} == DOOR_OUT
                          and door11[f"{k} out"]["href"] == "/signin?next=" + p_
                          and door11[f"{k} browser"] is None
                          for k, p_ in (("pad", "/skribl-pad"), ("flip", "/flip"))),
                  json.dumps(door11))

            # 5c. BLOOBY'S ICON ONLY (the owner's yes, Dec 13, item 14 of "totally integrated", and "I'd pick adding
            # Blooby" for the Pad's own Add to Home Screen; app.py's brand `app`): at the site's address the Pad and
            # Flip link Blooby's manifest and icon, so what Safari adds from them is Blooby; their ☰'s Add to Home
            # Screen, its card and its steps say Blooby with Blooby's icon. At the demo's own name, Skribl's, as before.
            # Since Dec 15 that icon is the Home Screen's, Gw2 (blooby-home-180), as from the site's own pages.
            def page11(url):
                with urllib.request.urlopen(urllib.request.Request(url, headers={"X-Forwarded-For": address()}),
                                            timeout=30) as r_:
                    return r_.read().decode("utf-8", "replace")

            def app11(html):
                man = re.search(r'<link rel="manifest" href="([^"]+)"', html)
                touch = re.search(r'<link rel="apple-touch-icon"[^>]*href="([^"]+)"', html)
                sub = re.search(r'id="homeScreenItem".*?<span class="menu-item-sub">([^<]+)</span>', html, re.S)
                title = re.search(r'<h2 id="homeScreenTitle">([^<]+)</h2>', html)
                steps_img = re.search(r'<div class="hs-steps-head">\s*<img src="([^"]+)"', html)
                return {"manifest": man.group(1) if man else None,
                        "touch": touch.group(1).split("?")[0] if touch else None,
                        "row": sub.group(1) if sub else None, "steps": title.group(1) if title else None,
                        "steps icon": steps_img.group(1).split("?")[0] if steps_img else None,
                        "card": "Keep Blooby on your Home Screen" in html, "skribl card": "Keep Skribl on your Home Screen" in html}
            icon11 = {}
            for name, url in (("pad", HOME11 + "/skribl-pad"), ("flip", HOME11 + "/flip"),
                              ("demo pad", BASE + "/skribl-pad"), ("demo flip", BASE + "/flip")):
                icon11[name] = app11(page11(url))
            man11 = json.loads(page11(HOME11 + (icon11["pad"]["manifest"] or "/nowhere")))
            WANT_BLOOBY = {"manifest": "/social/manifest.webmanifest", "touch": "/social/static/blooby-home-180.png",
                           "row": "Open Blooby like an app", "steps": "Add Blooby to your Home Screen",
                           "steps icon": "/social/static/blooby-home-180.png"}
            check("at the site's address the Pad and Flip link Blooby's own manifest and icon (the Home Screen's, Gw2), so"
                  " what Safari adds from them is Blooby (named Blooby, opening on Home); their Add to Home Screen says \"Open Blooby like an app\", its"
                  " steps \"Add Blooby to your Home Screen\" with Blooby's icon (the Pad's one-time card, \"Keep Blooby on"
                  " your Home Screen\"); at the demo's own name, Skribl's, as before",
                  all({k: icon11[e][k] for k in WANT_BLOOBY} == WANT_BLOOBY for e in ("pad", "flip"))
                  and icon11["pad"]["card"] and not icon11["pad"]["skribl card"]
                  and man11.get("name") == "Blooby" and man11.get("start_url") == "/"
                  and all(icon11[e]["manifest"] == "/manifest.webmanifest" and icon11[e]["touch"].endswith("/apple-touch-icon.png")
                          and icon11[e]["row"] == "Open Skribl like an app" and icon11[e]["steps"] == "Add Skribl to your Home Screen"
                          for e in ("demo pad", "demo flip")),
                  json.dumps({"pages": icon11, "manifest": {k: man11.get(k) for k in ("name", "start_url")}})[:700])

            # 6. SKRIBL'S GALLERY AND LIBRARY THERE SEND PEOPLE ON: /gallery to the site's Gallery, /library to the
            # Studio (one Studio, the owner's "Yes", Dec 13), signed out through Sign in, which brings you back to it; in
            # Skribl's own app too (Dec 13); at the demo's own name, Skribl's own pages.
            def at11(url, who=None):
                h = {"X-Forwarded-For": address()}
                if who is not None:
                    h["Cookie"] = "; ".join(f"{c['name']}={c['value']}" for c in who.ctx.cookies(BASE))

                class _Stay(urllib.request.HTTPRedirectHandler):
                    def redirect_request(self, *a, **k):
                        return None
                try:
                    with urllib.request.build_opener(_Stay).open(urllib.request.Request(url, headers=h), timeout=30) as r:
                        return [r.status, None]
                except urllib.error.HTTPError as e:
                    return [e.code, e.headers.get("Location")]
            sent11 = {"gallery": at11(HOME11 + "/gallery"), "library": at11(HOME11 + "/library"),
                      "the Studio, signed out": at11(HOME11 + "/studio"),
                      "the Studio, signed in": at11(HOME11 + "/studio", dee),
                      "Sign in, once signed in": at11(HOME11 + "/signin?next=/studio", dee),
                      "gallery in Skribl's app": at11(HOME11 + "/gallery?app=1"),
                      "library in Skribl's app": at11(HOME11 + "/library?app=1"),
                      "gallery at the demo's name": at11(BASE + "/gallery"), "library at the demo's name": at11(BASE + "/library")}
            check("Skribl's /gallery there goes to the site's Gallery and /library to the Studio (one Studio, Dec 13),"
                  " in Skribl's own app too (Blooby's Pad, the same everywhere, Dec 13); signed out, the Studio is Sign"
                  " in first, which brings you back to it; at the demo's own name, Skribl's own pages, as they were",
                  sent11["gallery"] == [302, "/explore"] and sent11["library"] == [302, "/studio"]
                  and sent11["gallery in Skribl's app"] == [302, "/explore"]
                  and sent11["library in Skribl's app"] == [302, "/studio"]
                  and sent11["the Studio, signed out"] == [302, "/signin?next=/studio"]
                  and sent11["the Studio, signed in"] == [200, None]
                  and sent11["Sign in, once signed in"] == [303, "/studio"]
                  and all(sent11[k] == [200, None] for k in ("gallery at the demo's name", "library at the demo's name")),
                  json.dumps(sent11))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(11, exc)

    # ------------------------------------------------------------------ 12
    if part(12, "a drawing's link at the site's own address shows the way to Blooby: ‹ Blooby, Make your own, the menu's Gallery"):
        # THE COHESION REVIEW'S FIFTH DECISION (the owner's "All yes" to its mock, Dec 9; docs/SOCIAL-SITE.md section
        # 91): a Skribl link at the site's own address (127.0.0.1 here) leads with Skribl's own way home, "‹ Blooby",
        # and its "Make your own" opens Make on Home; its ⋯'s gallery is the site's, as the ☰'s is (section 11).
        # Skribl's own app, and the demo's own name (localhost), keep Skribl's link page.
        try:
            HOME12 = BASE.replace("localhost", "127.0.0.1")
            eli = someone(b, "eli12", "Eli Park")
            st12, j12 = art_post(eli, "Lantern at twelve", seed=121)
            post12 = j12.get("post") if isinstance(j12, dict) else None
            sk12 = skribl_of(post12)
            LINK12 = r"""() => { const a = document.querySelector('a.player-home'), c = document.querySelector('a.player-cta'),
                g = document.getElementById('playerGalleryLink');
              const r = e => { if (!e) return null; const b = e.getBoundingClientRect(); return [Math.round(b.left * 10) / 10, Math.round(b.top * 10) / 10,
                Math.round(b.width * 10) / 10, Math.round(b.height * 10) / 10]; };
              return { home: a && { words: a.textContent.trim(), href: a.getAttribute('href'), name: a.getAttribute('aria-label'), box: r(a) },
                       make: c && { words: c.textContent.replace(/\s+/g, ' ').trim(), href: c.getAttribute('href') },
                       gallery: g && { words: g.textContent.trim(), href: g.getAttribute('href') },
                       room: document.body.classList.contains('has-home') }; }"""

            def link12(base, screen="phone", scheme="light", query="", init=None):
                ctx_, pg_ = browser_as(b, None, screen, scheme, init=init)
                pg_.goto(base + f"/s/{sk12}{query}", wait_until="load")
                pg_.wait_for_function("() => !document.getElementById('playerShell').hidden", timeout=20000)
                pg_.wait_for_timeout(900)
                return ctx_, pg_

            def worst12(pg_, sel, scale):
                """The words' ink against what is painted behind them, at nine points of their box (verify_linkpage's
                way: the words hidden for the photograph)."""
                box = pg_.evaluate("""(s) => { const e = document.querySelector(s); if (!e) return null;
                  const r = document.createRange(); r.selectNodeContents(e); const b = r.getBoundingClientRect();
                  const c = getComputedStyle(e).color.match(/[\\d.]+/g).map(Number);
                  return { l: b.left, t: b.top, r: b.right, b: b.bottom, ink: c }; }""", sel)
                if not box:
                    return None
                st_ = pg_.add_style_tag(content="body * { color: transparent !important; }")
                pg_.wait_for_timeout(80)
                im = Image.open(io.BytesIO(pg_.screenshot())).convert("RGB")
                st_.evaluate("s => s.remove()")
                a = box["ink"][3] if len(box["ink"]) > 3 else 1
                low = None
                for i in range(3):
                    for j in range(3):
                        g = im.getpixel((int((box["l"] + (box["r"] - box["l"]) * (i + .5) / 3) * scale),
                                         int((box["t"] + (box["b"] - box["t"]) * (j + .5) / 3) * scale)))
                        v = ratio(tuple(box["ink"][k] * a + g[k] * (1 - a) for k in range(3)), g)
                        low = v if low is None else min(low, v)
                return low

            # 1. THERE: the way home, Make your own and the ⋯'s Gallery, a phone and a desk.
            there12 = {}
            for screen in ("phone", "desk"):
                ctx, pg = link12(HOME12, screen)
                there12[screen] = pg.evaluate(LINK12)
                close_ctx(ctx, pg)
            ph = there12["phone"]
            check("a drawing's link at the site's address leads with \"‹ Blooby\", Skribl's own way home (36px tall, 12px from"
                  " the corner), to the drawing's post; \"✶ Make your own\" to Make; its ⋯'s Gallery the site's, named as"
                  " the ☰ names it; a phone and a desk",
                  st12 == 200 and bool(sk12) and all(
                      v["home"] and v["home"]["words"] == "Blooby" and v["home"]["href"] == f"/p/{post12}"
                      and v["home"]["name"] == "Back to Blooby" and v["room"]
                      and v["make"] == {"words": "✶ Make your own", "href": "/?make=open"}
                      and v["gallery"] == {"words": "Gallery", "href": "/explore"} for v in there12.values())
                  and ph["home"]["box"][1] == 12 and ph["home"]["box"][0] == 12 and ph["home"]["box"][3] == 36,
                  json.dumps(there12))

            # 1b. WHERE IT GOES, FOR EACH KIND OF DRAWING (the owner's "All yes" to the link mock, Dec 9): a post's
            # drawing to its post, one shown outside a post to its own page, one nobody on the site made to Home;
            # pressed, there.
            shown12 = make_drawing(eli, "Shown outside a post at twelve", seed=122)
            octx, opg = browser_as(b, None, "desk", "light")
            opg.goto(BASE + "/skribl-pad", wait_until="domcontentloaded")
            ost, own12 = opg.evaluate(PAD, ["Nobody's at twelve", "public", 123])
            close_ctx(octx, opg)
            goes12 = {}
            for name, sid in (("in a post", sk12), ("shown outside a post", shown12), ("nobody's on the site", own12)):
                ctx, pg = browser_as(b, None, "phone", "light")
                pg.goto(HOME12 + f"/s/{sid}", wait_until="load")
                pg.wait_for_timeout(700)
                href = pg.evaluate("() => { const a = document.querySelector('a.player-home'); return a ? a.getAttribute('href') : null; }")
                landed = None
                if href:
                    try:
                        with pg.expect_navigation(timeout=20000):
                            pg.tap("a.player-home")
                        landed = urllib.parse.urlsplit(pg.url).path
                    except Exception as exc:  # noqa: BLE001 -- a way back that goes nowhere is this row's red
                        landed = "stopped: " + str(exc).splitlines()[0][:60]
                close_ctx(ctx, pg)
                goes12[name] = [href, landed]
            check("...\"‹ Blooby\" goes to the drawing's place on the site: a post's drawing to its post, one shown outside a"
                  " post to its own page, one nobody on the site made to Home; pressed, it lands there",
                  bool(shown12) and ost == 201 and goes12 == {
                      "in a post": [f"/p/{post12}", f"/p/{post12}"],
                      "shown outside a post": [f"/b/{shown12}", f"/b/{shown12}"],
                      "nobody's on the site": ["/", "/"]}, json.dumps(goes12))

            # 2. ITS WORDS OFF THE PAINT, light and dark.
            read12 = {}
            for scheme in ("light", "dark"):
                ctx, pg = link12(HOME12, "phone", scheme)
                read12[scheme] = worst12(pg, "a.player-home", PHONE.get("device_scale_factor", 1))
                close_ctx(ctx, pg)
            check("...\"Blooby\" reads 7:1 and more on what is painted behind it, light and dark",
                  all(v is not None and v >= 7 for v in read12.values()),
                  json.dumps({k: v and round(v, 2) for k, v in read12.items()}))

            # 3. MAKE YOUR OWN, PRESSED: Home, Make open, the address forgetting the ask; signed out (nobody here).
            ctx, pg = link12(HOME12, "phone")
            with pg.expect_navigation(timeout=30000):
                pg.tap("a.player-cta")
            try:   # a Make that does not open is this row's red, never a stop
                ready(pg)
                pg.wait_for_function("() => document.getElementById('composeSheet').classList.contains('is-open')",
                                     timeout=10000)
            except Exception:  # noqa: BLE001
                pass
            made12 = pg.evaluate("""() => { const s = document.getElementById('composeSheet');
              return { at: location.pathname + location.search, open: !!s && s.classList.contains('is-open'),
                       out: !!s && s.hasAttribute('data-out') }; }""")
            close_ctx(ctx, pg)
            check("...\"Make your own\", pressed, opens Make on Blooby's Home (signed out too), and the address forgets the ask",
                  made12 == {"at": "/", "open": True, "out": True}, json.dumps(made12))

            # 4. YOUR OWN DRAWING: "Back to Pad" goes to the Pad, never to Make (the editors' own addresses kept).
            MINE12 = "try { localStorage.setItem('skribl_posted_v1', JSON.stringify([{ id: '%s' }])); } catch (e) {}" % sk12
            ctx, pg = link12(HOME12, "phone", init=MINE12)
            mine12 = pg.evaluate("() => { const c = document.querySelector('a.player-cta'); return [c.textContent.trim(), new URL(c.href).pathname]; }")
            close_ctx(ctx, pg)
            check("...a drawing this browser made still says \"Back to Pad\", to the Pad, not to Make",
                  mine12 == ["Back to Pad", "/skribl-pad"], json.dumps(mine12))

            # 5. SKRIBL'S OWN, ELSEWHERE: the demo's own name; and Skribl's own app at the site's address, the
            # site's since Dec 13 (the owner's yes to "Blooby's Pad, the same everywhere", app.py `own_app`).
            else12 = {}
            for name, base, query in (("the demo's own name", BASE, ""), ("Skribl's own app", HOME12, "?app=1")):
                ctx, pg = link12(base, "phone", query=query)
                else12[name] = pg.evaluate(LINK12)
                close_ctx(ctx, pg)
            dm12, ap12 = else12["the demo's own name"], else12["Skribl's own app"]
            check("at the demo's own name the link page is Skribl's: no way home, \"✶ Make your own Skribl\" to the Pad,"
                  " the ⋯'s Public gallery; in Skribl's own app at the site's address, the site's, as in a browser"
                  " there: \"‹ Blooby\", \"✶ Make your own\" to Make on Home, the ⋯'s Gallery the site's",
                  dm12["home"] is None and not dm12["room"]
                  and dm12["make"] == {"words": "✶ Make your own Skribl", "href": "/skribl-pad"}
                  and dm12["gallery"] == {"words": "Public gallery", "href": "/gallery"}
                  and ap12["home"] is not None and ap12["make"] == {"words": "✶ Make your own", "href": "/?make=open"}
                  and ap12["gallery"] == {"words": "Gallery", "href": "/explore"},
                  json.dumps(else12))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(12, exc)

    # ------------------------------------------------------------------ 13
    if part(13, "a post's link, shared: its preview card, and Copy drawing link in its menu"):
        # THE OWNER'S "ALL YES" TO THE LINK MOCK (Dec 9; docs/SOCIAL-SITE.md section 92): a post's link gets a preview
        # card, the drawing's picture as Skribl's own card for it; a post's ⋯ offers the drawing's own link.
        try:
            HOME13 = BASE.replace("localhost", "127.0.0.1")
            fay = someone(b, "fay13", "Fay Lin")
            st13, j13 = art_post(fay, "Kite at thirteen", seed=131)
            art13 = j13.get("post") if isinstance(j13, dict) else None
            sk13 = skribl_of(art13)
            said13 = make_post(fay, "Section 13: a walk, and a drawing of it", seed=132)
            fc = fay.client()
            fc.get("/")
            wst, wj = fc.post_json("/posts", {"words": "Section 13: words alone, nothing drawn"})
            words13 = wj.get("post") if wst == 200 and isinstance(wj, dict) else None

            def og13(path):
                with urllib.request.urlopen(urllib.request.Request(BASE + path, headers={"X-Forwarded-For": address()}),
                                            timeout=30) as r:
                    page = r.read().decode("utf-8", "replace")
                tags = dict(re.findall(r'<meta (?:property|name)="((?:og|twitter):[a-z:_]+)" content="([^"]*)"', page))
                return {k: html_lib.unescape(v) for k, v in tags.items()}

            cards13 = {"art": og13(f"/p/{art13}"), "said": og13(f"/p/{said13}"),
                       "words": og13(f"/p/{words13}")}
            a, w_, wd = cards13["art"], cards13["said"], cards13["words"]
            check("a post's page carries a preview card: an art post its title, who made it on Blooby, the drawing's"
                  " picture as Skribl's own card for it and the post's own address; a post with words, its words; a post"
                  " of words alone, its words and Blooby's own picture",
                  bool(art13 and said13 and words13 and sk13)
                  and a.get("og:title") == "Kite at thirteen" and a.get("og:description") == "by Fay Lin on Blooby"
                  and a.get("og:site_name") == "Blooby" and a.get("og:image") == f"{BASE}/s/{sk13}/card.png"
                  and a.get("og:url") == f"{BASE}/p/{art13}" and a.get("twitter:card") == "summary_large_image"
                  and w_.get("og:title") == "Section 13: a walk, and a drawing of it"
                  and w_.get("twitter:card") == "summary_large_image"
                  and wd.get("og:title") == "Section 13: words alone, nothing drawn" and wd.get("twitter:card") == "summary"
                  and wd.get("og:image", "").startswith(f"{BASE}/social/static/blooby-icon-512.png"),
                  json.dumps(cards13)[:900])
            got13 = {}
            for k, v in cards13.items():
                try:
                    with urllib.request.urlopen(v.get("og:image", ""), timeout=30) as r:
                        got13[k] = [r.status, r.headers.get("Content-Type", "").split(";")[0]]
                except Exception as exc:  # noqa: BLE001
                    got13[k] = [str(exc)[:60]]
            check("...each picture it names answers anybody, as an image",
                  all(v[0] == 200 and v[1].startswith("image/") for v in got13.values()), json.dumps(got13))

            # The ⋯ of each post: the rows it offers, and the new row's words off what is painted behind them.
            ROWS13 = r"""() => { const rows = [...document.querySelectorAll('#postSheet .post-act')].filter(e => e.getClientRects().length);
              const rgba = c => { const m = c.match(/[\d.]+/g).map(Number); return [m[0], m[1], m[2], m.length > 3 ? m[3] : 1]; };
              const lum = c => { const [r, g, b] = rgba(c).slice(0, 3).map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
                return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
              const over = (top, under) => { const a = rgba(top), b = rgba(under); return 'rgb(' + [0, 1, 2].map(i => a[i] * a[3] + b[i] * (1 - a[3])).join(', ') + ')'; };
              const ground = el => { const st = []; for (let e = el; e; e = e.parentElement) { const c = getComputedStyle(e).backgroundColor;
                if (c && !/rgba\(0, 0, 0, 0\)|transparent/.test(c)) { st.push(c); if (rgba(c)[3] >= 1) break; } }
                let g = 'rgb(255, 255, 255)'; for (let i = st.length - 1; i >= 0; i--) g = over(st[i], g); return g; };
              const k = el => { const g = ground(el), x = lum(over(getComputedStyle(el).color, g)), y = lum(g);
                return Math.round(100 * (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05)) / 100; };
              const art = document.querySelector('#postSheet [data-act="copy-art"]');
              return { rows: rows.map(e => (e.querySelector('b') || e.querySelector('span') || e).textContent.trim()),
                       art: art && art.getClientRects().length ? { say: art.querySelector('.mu-say').textContent.trim(),
                         ink: [k(art.querySelector('b')), k(art.querySelector('.mu-say'))], h: Math.round(art.getBoundingClientRect().height) } : null }; }"""

            def sheet13(post, scheme="light"):
                ctx_, pg_ = browser_as(b, fay, "phone", scheme)
                pg_.goto(BASE + f"/p/{post}")
                ready(pg_)
                pg_.wait_for_timeout(500)
                pg_.locator(".post-more").first.tap()
                pg_.wait_for_timeout(800)
                got = pg_.evaluate(ROWS13)
                close_ctx(ctx_, pg_)
                return got

            menus13 = {"art light": sheet13(art13), "art dark": sheet13(art13, "dark"), "said": sheet13(said13),
                       "words alone": sheet13(words13)}
            def after_copy(v):
                rows = v["rows"]
                return "Copy link" in rows and rows.index("Copy link") + 1 < len(rows) and rows[rows.index("Copy link") + 1] == "Copy drawing link"
            check("a post's ⋯ offers \"Copy drawing link\" right under Copy link where the post has a drawing, its second"
                  " line \"Just the drawing, playing full screen.\", its words 4.5:1 and more on what is painted behind them,"
                  " light and dark; none on a post of words alone",
                  all(after_copy(menus13[k]) and menus13[k]["art"] and menus13[k]["art"]["say"] == "Just the drawing, playing full screen."
                      and min(menus13[k]["art"]["ink"]) >= 4.5 for k in ("art light", "art dark", "said"))
                  and menus13["words alone"]["art"] is None and "Copy drawing link" not in menus13["words alone"]["rows"],
                  json.dumps(menus13)[:900])

            # Copied at the site's address: the drawing's own link there, said so; it leads back to the post.
            ctx, pg = browser_as(b, None, "phone", "light")
            ctx.add_cookies([dict({k: v for k, v in c.items() if k in ("name", "value", "path", "httpOnly", "sameSite",
                                                                     "secure", "expires")}, domain="127.0.0.1")
                             for c in fay.ctx.cookies(BASE)])
            ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=HOME13)
            pg.goto(HOME13 + f"/p/{art13}")
            ready(pg)
            pg.wait_for_timeout(500)
            pg.locator(".post-more").first.tap()
            pg.wait_for_timeout(800)
            pg.tap('#postSheet [data-act="copy-art"]')
            pg.wait_for_timeout(500)
            copied13 = pg.evaluate("() => navigator.clipboard.readText()")
            told13 = pg.evaluate("(s) => { const b = document.querySelector(s), w = b.querySelector('.mu-words b') || b.querySelector('span'), r = w.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return at && b.contains(at) ? w.textContent.trim() : 'out of sight'; }", '#postSheet [data-act="copy-art"]')
            back13 = None
            if copied13:
                pg.goto(copied13, wait_until="load")
                pg.wait_for_timeout(700)
                back13 = pg.evaluate("() => { const a = document.querySelector('a.player-home'); return a ? a.getAttribute('href') : null; }")
            close_ctx(ctx, pg)
            check("Copy drawing link puts the drawing's own link on the clipboard, at the address you are on, and its own row says so;"
                  " that link's \"‹ Blooby\" leads back to the post",
                  copied13 == f"{HOME13}/s/{sk13}" and told13 == "Copied" and back13 == f"/p/{art13}",
                  json.dumps({"copied": copied13, "said": told13, "way back": back13}))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(13, exc)

    # ------------------------------------------------------------------ 14
    if part(14, "the strip under a shared drawing at the site's own address: just \"blooby.\""):
        # THE OWNER, Dec 10, of the strip under the drawing on the card a shared drawing shows (the mock, claude.ai
        # artifact 8TVhEDEjQU3sS8yxo4wMTT): 'Just "blooby." No blooby icon'. The card is painted by the editor that
        # posts it (lib/postedcard.js, one module for both); at the site's address (127.0.0.1 here) the Pad and Flip
        # wear the site's mark at their top, and the card wears it under the drawing. Skribl's own app there, and the
        # demo's own name (localhost), keep Skribl's star and name. Read off the paint of the card each page makes:
        # the site's purple, its blush, and Skribl's white letters, in the strip under the drawing.
        try:
            HOME14 = BASE.replace("localhost", "127.0.0.1")
            STRIP14 = r"""async () => {
              const PC = window.SkriblPostedCard;
              if (!PC || !PC.build) return { none: true };
              const f = document.createElement('canvas'); f.width = 400; f.height = 300;
              const x = f.getContext('2d'); x.fillStyle = '#f6f2e9'; x.fillRect(0, 0, 400, 300);
              x.strokeStyle = '#1b1530'; x.lineWidth = 6; x.beginPath(); x.arc(200, 150, 80, 0, 7); x.stroke();
              const url = PC.build(f);
              if (!url) return { none: true };
              const im = new Image(); im.src = url; await im.decode();
              const c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight;
              const cx = c.getContext('2d'); cx.drawImage(im, 0, 0);
              const top = c.height - 84, d = cx.getImageData(0, top, c.width, 84).data;
              const near = (i, r, g, b) => Math.abs(d[i] - r) + Math.abs(d[i + 1] - g) + Math.abs(d[i + 2] - b) < 70;
              let purple = 0, blush = 0, white = 0, x0 = 1e9, x1 = -1, y0 = 1e9, y1 = -1;
              for (let i = 0; i < d.length; i += 4) {
                const p = near(i, 0x8f, 0x74, 0xff), bl = near(i, 0xff, 0x6f, 0x91);
                const w = d[i] > 200 && d[i + 1] > 200 && d[i + 2] > 200;
                if (p) purple++; if (bl) blush++; if (w) white++;
                if (p || bl || w) { const px = (i / 4) % c.width, py = Math.floor(i / 4 / c.width) + top;
                  if (px < x0) x0 = px; if (px > x1) x1 = px; if (py < y0) y0 = py; if (py > y1) y1 = py; }
              }
              return { size: [c.width, c.height], purple, blush, white, ink: x1 < 0 ? null : [x0, y0, x1, y1],
                       wears: !!document.querySelector('.brand-own > svg') || !!document.getElementById('ownMark') };
            }"""

            def strip14(base, path):
                ctx_, pg_ = browser_as(b, None, "phone", "light")
                try:
                    pg_.goto(base + path, wait_until="load")
                    pg_.wait_for_function("() => !!window.SkriblPostedCard", timeout=20000)
                    return pg_.evaluate(STRIP14)
                finally:
                    close_ctx(ctx_, pg_)

            got14 = {"pad": strip14(HOME14, "/skribl-pad"), "flip": strip14(HOME14, "/flip"),
                     "make": strip14(HOME14, "/skribl-pad?compose=1"),
                     "demo": strip14(BASE, "/skribl-pad"), "demoflip": strip14(BASE, "/flip"),
                     "own": strip14(HOME14, "/skribl-pad?app=1")}

            def blooby14(s):
                ink = (s or {}).get("ink")
                return bool(s and ink and s.get("size") == [1200, 630] and s["purple"] >= 200 and s["blush"] >= 5
                            and s["white"] == 0 and abs((ink[0] + ink[2]) / 2 - 600) <= 4
                            and ink[1] >= 556 and ink[3] <= 627)

            def skribl14(s):
                return bool(s and s.get("size") == [1200, 630] and s["white"] >= 200 and s["blush"] == 0)

            check("at the site's own address the card the Pad paints says just \"blooby.\" under the drawing: the"
                  " site's word in its purple and its blush period, no star and no \"Skribl Pad\"; centred, its tail"
                  " clear of the edge",
                  blooby14(got14["pad"]), json.dumps(got14["pad"]))
            check("...Flip's the same (one module, both editors), the Pad's in Make, and the Pad's in Skribl's own app"
                  " there (since Dec 13, app.py `own_app`)",
                  blooby14(got14["flip"]) and blooby14(got14["make"]) and blooby14(got14["own"]),
                  json.dumps({k: got14[k] for k in ("flip", "make", "own")}))
            check("at the demo's own name, the card keeps Skribl's star and its name",
                  skribl14(got14["demo"]) and skribl14(got14["demoflip"]),
                  json.dumps({k: got14[k] for k in ("demo", "demoflip")}))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(14, exc)

    # ------------------------------------------------------------------ 6
    if part(6, "no page errors, no console errors and no CSP violations"):
        try:
            for who in list(_people.values()):
                ERRS.extend(f"csp: {v}" for v in who.csp())
            check("no page errors, no console errors and no CSP violations, in every browser the suite opened",
                  not ERRS, f"{len(ERRS)}: {ERRS[:4]}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(6, exc)
    b.close()

bad = [(n, d) for ok, n, d in results if not ok]
print("\n" + "=" * 62)
print(f"{len(results) - len(bad)}/{len(results)} passed"
      + (("  FAILURES: " + "; ".join(n for n, _ in bad)) if bad else ""))
sys.exit(1 if bad else 0)
