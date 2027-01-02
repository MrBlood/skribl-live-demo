"""Following on the Skribl site (phase 2, follows; docs/SOCIAL-SITE.md "Built:
follows"), through the demo's own server, with Chromium's virtual
authenticator for the site's people. The owner's "Yes to all" on the follow
mock, B (Nov 13): who follows whom is yours alone; and since the
quick-patterns mock's A ("Yes on everything", Nov 13), counts on every
profile, the lists still yours alone.

  1. THE BUTTON, WHERE IT IS: first in the row on somebody's page, before
     Share and ⋯ (on a desk the same row, beside their face); Follow in the
     action's purple, a plus in our pen, 44px, named "Follow <name>"; never on
     your own page, nor on somebody you blocked; there signed out; never on a
     card.
  2. A TAP FOLLOWS, AND ASKS ONCE TO STOP: Following at once and kept by the
     site, still so after a reload; as wide as Following either way, so
     nothing beside it moves (phone and desk); a tap on Following raises
     "Unfollow <first>?" (Unfollow the big button, Keep following beside it);
     Keep following keeps it; Unfollow ends it; following again keeps the
     first time.
  3. WHO MAY FOLLOW: signed out, without the token or from elsewhere, taken
     down, yourself, nobody by that name, a block either way, somebody taken
     down, a body that is not a yes or a no: refused, nothing kept; the limit
     (60 an hour); a refusal in the page puts the button back and says why;
     Home's pick, its guards.
  4. COUNTS ON EVERY PROFILE (the quick-patterns mock's A, the map's step 5):
     "3 followers · 2 following", "1 follower", "New here" (never "0
     followers"), a following count only when it isn't zero, the same signed
     in and out; right under the @handle, centred on a phone and from the left
     on a desk, the number in the first ink and its word in the second, "New
     here" in the small violet words; THE LISTS YOURS ALONE: on somebody
     else's page words, not links, and none of who, not in the page and not
     in its source; on your own each count a 44px button opening its own list
     ("Followed by…" gone), "New here" never a way anywhere; counted by the
     viewer (a block either way leaves them out, a mute changes no number,
     somebody taken down is in nobody's counts or lists).
  5. THE LISTS: your count opens Make's own sheet in its paper, the one pill, Followers and
     Following newest first with when, "Only you can see…", a row to their
     page; the sheet keeps its height between them; the switch read on every
     frame (the pill glides, one list fades out before the other fades in;
     under Reduce Motion the pill is put there); #followers and #following
     open it on that list.
  6. KIND, NEVER JUMPY (the button, and the counts), read on every frame:
     following fades the fill and the words and draws the check, nothing
     moving; unfollowing fades, nothing un-drawing; the counts follow the tap,
     changing only while unseen, a fade out and back, nothing beside them
     moving; under Reduce Motion only fades.
  7. HOME'S PILL: Following | Everyone under the composer, the Gallery's pill
     value for value, 44px to a finger; opens on Everyone before you follow
     anybody and on Following after; your pick kept for the account, on
     another device too; a switch that cannot reach the site puts the pill
     back and says why; the switch read on every frame (the pill glides, the
     posts fade, change while unseen and fade back, the page doesn't scroll);
     under Reduce Motion the pill is put there and the posts fade.
  8. FOLLOWING NEVER RUNS OUT: the people you follow and you, their posts
     (never a drawing shown outside a post: Home is posts only since the
     map's step 3), newest first, nothing else; then "You're caught up…" with its
     check and Fresh from everyone, everybody else's, nothing twice; Load more
     carries on through both; following nobody, the kind card and everyone's;
     somebody taken down is in nobody's Following (all of it walked).
  9. ACTIVITY: "Mira followed you", the face wearing a small Follow (the
     action's purple, a white plus), no picture; grouped since you last
     looked ("… and 2 others", "… and …"); one person opens their page,
     several open who follows you; under Earlier a day's follows one row;
     following again never new twice, a follow taken back no row; follows
     never light the bell's dot; the heading's and the empty page's words.
 10. SIGNED OUT: Follow raises "Follow <first>?" in a sheet's paper; Not now
     gives Follow its focus back; Sign in comes back to the page, where
     Follow waits, nothing pressed.
 11. BLOCKS: a block ends a follow both ways and none can begin while it
     stands; lifting it brings none back.
 12. THE DATA: the chain on a populated database (the table, its three
     indexes, its CHECK, Home's pick; back down); one row a pair, never
     yourself; the reads on their indexes (SQLite's own plan), a profile's
     counts one read; Home's
     Following with no read a card; deleting an account takes its follows
     both ways in code, with SQLite's cascade off.
 13. WORDS AND MARKS: every word on every new screen at 4.5:1 on what is
     painted behind it, every mark at 3:1, every target 44px to a finger, no
     field under 16px, phone (touch) and desk, light and dark.
 14. NO PAGE ERRORS, NO CONSOLE ERRORS AND NO CSP VIOLATIONS (run last).

SOCIALFOLLOW_PART=<n>[,<m>] runs those sections only (calibration); a section
makes the people it needs. Every row was shown red by breaking one part and
green as built: DECISIONS.md, "Following at /social".
"""
import json
import math
import os
import re
import secrets
import socket
import sqlite3
import owndb
import said as said_where
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from http.cookiejar import CookieJar
from pathlib import Path

from assertions import make_check

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
PART = os.environ.get("SOCIALFOLLOW_PART", "")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nSOCIALFOLLOW {n} — {label}")
    return True


def stopped(n, exc):
    """A section whose steps could not go on (a control not there, a page that
    never came) says so as a red row, and the run goes on to the next."""
    check(f"section {n} ran to its end", False, str(exc).splitlines()[0][:200] if str(exc) else repr(exc))


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence following works.")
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
TMP = tempfile.mkdtemp(prefix="socialfollow-")
DB = os.path.join(TMP, "site.db")
OWN = owndb.fresh(DB)
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=OWN.url, SECRET_KEY="verify-socialfollow-" + secrets.token_hex(8),
           SKRIBL_CSRF_PROTECT="1", SKRIBL_SOCIAL_FIRST_INVITE=FIRST, SKRIBL_STAND_IN="0",
           SKRIBL_TRUSTED_PROXIES="1", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000")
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
ERRS = []
WATCH = ("document.addEventListener('securitypolicyviolation', e => "
         "(window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));")
_addr = [0]


def address():
    _addr[0] += 1
    return f"10.{140 + _addr[0] // 250}.{_addr[0] % 250}.9"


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
    pts = [{"x": round(408 + math.cos((i + seed) / 9) * (30 + i * 3), 1),
            "y": round(306 + math.sin((i + seed) / 9) * (30 + i * 3), 1),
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
                        **(PHONE if screen == "phone" else DESK), **kw)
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


def make_post(who, words, seed=0):
    """A post as Home's composer sends one: its public id, or None."""
    c = who.client()
    c.get("/")
    st, j = c.post_json("/posts", {"words": words, "payload": drawing(seed=seed)})
    return j.get("post") if st == 200 and isinstance(j, dict) else None


def make_drawing(who, title, seed=0, vis="public"):
    """A drawing from the Pad (shown in the gallery when public): its skribl's public id, or None."""
    who.pg.goto(BASE + "/")
    st, sid = who.pg.evaluate(PAD, [title, vis, seed])
    return sid if st == 201 else None


def give_face(who, seed):
    """A face for them, so a face on the page says whose it is: a drawing of
    theirs, kept unlisted, named as their face on their row. Its skribl's id."""
    sid = make_drawing(who, f"{who.handle}'s face", seed=seed, vis="unlisted")
    db_write("update social_people set face_id = ?, face_w = 816, face_h = 612 where handle_key = ?",
             (sid, who.handle.lower()))
    return sid


def follow(who, handle, following=True, raw=None, token=None, origin=BASE):
    """A follow (or taking it back) as the button sends one: (status, answer)."""
    c = who.client() if who is not None else Client()
    c.origin = origin
    c.get(f"/@{handle}")
    if not c.token:
        c.get("/")      # a page they cannot open: the token from one they can
    return c.post_json(f"/@{handle}/follow", raw if raw is not None else {"following": following}, token=token)


def pick(who, show, raw=None, token=None, page="/"):
    """Home's pill, as it keeps a pick: (status, answer). Somebody signed out
    takes the token from a page that carries one for everybody (`page`)."""
    c = who.client() if who is not None else Client()
    c.get(page)
    return c.post_json("/home/show", raw if raw is not None else {"show": show}, token=token)


def follows_of(handle=None, of=None):
    """The rows kept: [(follower, followed, created_at, ended_at)], oldest first."""
    q = ("select a.handle, b.handle, f.created_at, f.ended_at from social_follows f"
         " join social_people a on a.id = f.follower_id join social_people b on b.id = f.followed_id")
    where, args = [], []
    if handle:
        where.append("a.handle_key = ?")
        args.append(handle)
    if of:
        where.append("b.handle_key = ?")
        args.append(of)
    return db(q + (" where " + " and ".join(where) if where else "") + " order by f.id", tuple(args))


def block(who, handle):
    c = who.client()
    c.get("/")
    return c.post_json(f"/@{handle}/block", {})[0]


def unblock(who, handle):
    c = who.client()
    c.get("/")
    return c.post_json(f"/@{handle}/unblock", {})[0]


def ready(pg):
    """The page and its deferred scripts (they have all run once it is complete)."""
    pg.wait_for_function("() => document.readyState === 'complete' && !!window.SocialSheet", timeout=15000)


def go(pg, path, wait=300):
    r = pg.goto(BASE + path)
    ready(pg)
    pg.wait_for_timeout(wait)
    return r.status if r else None


def press(pg, sel):
    """A finger on a phone (a touch phone taps), a click on a desk."""
    loc = pg.locator(sel).first
    if pg.evaluate("() => matchMedia('(pointer: coarse)').matches"):
        loc.tap(timeout=5000)
    else:
        loc.click(timeout=5000)


def tap_follow(pg, after=300):
    """Tap Follow (click it, on a desk) and wait for the site's answer. A tap
    that sends nothing reads as the row's own red, never a section that stops."""
    try:
        with pg.expect_response(lambda r: r.url.endswith("/follow") and r.request.method == "POST", timeout=8000):
            press(pg, ".fo-btn")
    except Exception:  # noqa: BLE001
        pass
    pg.wait_for_timeout(after)


def tap_if(pg, sel, after=800):
    """Tap `sel` if the page has it, and wait: one that is not there reads as
    the row's own red (what it opens is not open), never a section that stops."""
    if pg.locator(sel).count():
        pg.locator(sel).first.tap(timeout=5000)
    pg.wait_for_timeout(after)


def tap_to(pg, loc, timeout=10000):
    """Tap something that should open a page, and wait for it: one that does
    not go anywhere reads as the row's own red."""
    try:
        with pg.expect_navigation(timeout=timeout):
            loc.tap(timeout=5000)
    except Exception:  # noqa: BLE001
        pass


def walk(pg, pages=6):
    """Home's feed as Load more brings it, page after page (at most `pages`
    more), in order (FEED)."""
    for _ in range(pages):
        if not pg.evaluate("() => { const b = document.querySelector('[data-feed-next]'); return !!b && !b.hidden; }"):
            break
        n0 = pg.evaluate("() => document.querySelectorAll('[data-feed] > *').length")
        pg.locator("[data-feed-next]").click()
        pg.wait_for_function("(n) => document.querySelectorAll('[data-feed] > *').length > n", arg=n0, timeout=15000)
        pg.wait_for_timeout(300)
    return pg.evaluate(FEED)


def handle_of(pid):
    got = db("select p.handle from social_posts s join social_people p on p.id = s.person_id where s.public_id = ?", (pid or "",))
    return got[0][0] if got else None


# ---- what the page shows, read in the page ---------------------------------------
# A profile's row of buttons, in order: what each is and its box.
ROW = r"""() => { const acts = document.querySelector('.prof-acts'); if (!acts) return null;
  return [...acts.children].filter(e => e.getClientRects().length).map(e => { const r = e.getBoundingClientRect();
    return { what: e.matches('.fo-btn') ? 'follow' : e.matches('[data-share]') ? 'share' : e.matches('[data-person-menu]') ? 'more'
             : e.matches('[href$="/you/edit"]') ? 'edit' : e.matches('[data-face-sheet]') ? 'face'
             : e.matches('[aria-label=Settings]') ? 'gear' : e.tagName.toLowerCase(),
             x: Math.round(r.left * 100) / 100, y: Math.round(r.top * 100) / 100, w: Math.round(r.width * 100) / 100,
             h: Math.round(r.height * 100) / 100 }; }); }"""

# The Follow button: its state, its name, its words, its paint and its box.
FBTN = r"""() => { const b = document.querySelector('.fo-btn'); if (!b || !b.getClientRects().length) return null;
  const r = b.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
  const off = b.querySelector('.fo-off'), on = b.querySelector('.fo-on'), chk = b.querySelector('.fo-on svg path');
  const plus = b.querySelector('.fo-off svg'), cs = getComputedStyle(b), face = document.querySelector('.prof-face');
  const fr = face ? face.getBoundingClientRect() : null, onw = on.getBoundingClientRect().width, offw = off.getBoundingClientRect().width;
  return { x: r.left, y: r.top, w: Math.round(r.width * 100) / 100, h: Math.round(r.height * 100) / 100,
    label: b.getAttribute('aria-label'), following: b.classList.contains('is-following'), popup: b.getAttribute('aria-haspopup'),
    hit: !!at && (at === b || b.contains(at)), bg: cs.backgroundColor, color: cs.color, shadow: cs.boxShadow !== 'none',
    offOp: +getComputedStyle(off).opacity, onOp: +getComputedStyle(on).opacity,
    dash: chk ? parseFloat(getComputedStyle(chk).strokeDashoffset) : null, arr: chk ? getComputedStyle(chk).strokeDasharray : null,
    plus: !!plus && plus.classList.contains('pen-ic') && plus.querySelectorAll('path[pathLength="1"]').length === 2,
    check: !!chk && chk.getAttribute('pathLength') === '1' && chk.closest('svg').classList.contains('pen-ic'),
    words: [off.textContent.trim(), on.textContent.trim()], wide: Math.round((Math.max(onw, offw) + 38) * 100) / 100,
    onWider: onw >= offw, follow: b.getAttribute('data-follow'), out: b.hasAttribute('data-follow-out'),
    face: fr ? { right: fr.right, top: fr.top, bottom: fr.bottom } : null }; }"""

# A profile's counts (the quick-patterns mock's A, the map's step 5): their
# words as the page reads (the dot's spaces collapsed), where they stand (right
# after the @handle, the gap under it, their middle against the handle's on a
# phone and their left against its left on a desk), their size, their inks
# against the name's and the handle's (the first ink and the second) and "New
# here"'s against the small violet words; each count's button where there is
# one (what it opens, its height, its reach: a press at its middle and 21px
# above and below lands on it), any link, whether the page holds the lists,
# and whether the old "Followed by…" line is there.
COUNTS = r"""() => { const c = document.querySelector('[data-follow-counts]'); if (!c || !c.getClientRects().length) return null;
  const h = document.querySelector('.prof-handle'), r = c.getBoundingClientRect(), hr = h.getBoundingClientRect();
  const kids = [...c.children].filter(e => e.getClientRects().length).map(e => e.getBoundingClientRect());
  const left = Math.min(...kids.map(q => q.left)), right = Math.max(...kids.map(q => q.right));
  const probe = document.createElement('span'); probe.style.color = 'var(--accent-ink)'; c.parentElement.appendChild(probe);
  const accent = getComputedStyle(probe).color; probe.remove();
  const num = c.querySelector('b'), word = c.querySelector('.fo-n'), nw = c.querySelector('.fo-new');
  return { words: c.textContent.replace(/\s+/g, ' ').trim(), after: h.nextElementSibling === c,
    gap: Math.round((r.top - hr.bottom) * 100) / 100, mid: Math.round(((left + right) / 2 - (hr.left + hr.width / 2)) * 100) / 100,
    left: Math.round((left - hr.left) * 100) / 100, size: getComputedStyle(c).fontSize,
    num: num ? getComputedStyle(num).color === getComputedStyle(document.querySelector('.prof-name')).color
               && getComputedStyle(num).fontWeight === '600' : null,
    word: word ? getComputedStyle(word).color === getComputedStyle(h).color : null,
    newHere: nw ? getComputedStyle(nw).color === accent && getComputedStyle(nw).fontWeight === '600' : null,
    links: c.querySelectorAll('a').length,
    buttons: [...c.querySelectorAll('button')].map(b => { const q = b.getBoundingClientRect(), mx = q.left + q.width / 2, my = q.top + q.height / 2;
      const hit = d => { const e = document.elementFromPoint(mx, my + d); return !!e && (e === b || b.contains(e)); };
      return { words: b.textContent.replace(/\s+/g, ' ').trim(), opens: b.getAttribute('data-follows-open'), h: Math.round(q.height * 100) / 100,
               popup: b.getAttribute('aria-haspopup'), controls: b.getAttribute('aria-controls'), reach: hit(0) && hit(-21) && hit(21) }; }),
    lists: !!document.getElementById('followsSheet'), line: !!document.querySelector('.fo-by, .lk-by-words') }; }"""


def counts_of(who, handle):
    """A profile's counts as the server sends them to `who` (None: signed out):
    their words, the tags taken out, or None where there are none."""
    st, html = (who.client() if who is not None else Client()).get(f"/@{handle}")
    m = re.search(r"data-follow-counts>(.*?)</p>", html, re.S)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.group(1))).strip() if st == 200 and m else None

# A sheet: open, its paper, its title, its words, its buttons (in order, and
# which is the action), where Sign in goes, and what has focus.
SHEET = r"""(id) => { const w = document.getElementById(id); if (!w) return null;
  const s = w.querySelector('.make-sheet'), a = w.querySelector('.post-sheet-acts a'), r = s.getBoundingClientRect();
  return { open: w.classList.contains('is-open') && !w.hidden, paper: getComputedStyle(s).backgroundColor,
    role: s.getAttribute('role'), modal: s.getAttribute('aria-modal'), title: w.querySelector('.make-title').textContent.trim(),
    lede: (w.querySelector('.post-lede') || {}).textContent ? w.querySelector('.post-lede').textContent.replace(/\s+/g, ' ').trim() : null,
    acts: [...w.querySelectorAll('.post-sheet-acts > *')].map(e => [e.textContent.trim(), e.classList.contains('btn-primary'),
                                                                    Math.round(e.getBoundingClientRect().height)]),
    href: a ? new URL(a.href).pathname + new URL(a.href).search : null, h: Math.round(r.height * 10) / 10,
    focus: document.activeElement ? (document.activeElement.textContent || '').trim() : null }; }"""

# The lists: open, the pill (which is pressed), each list's rows in order, which
# list is shown, the note, and the sheet's height.
LISTS = r"""() => { const w = document.getElementById('followsSheet'); if (!w) return null;
  const s = w.querySelector('.make-sheet'), seg = w.querySelector('.fo-seg');
  const list = k => { const ul = w.querySelector('[data-list="' + k + '"]'); const cs = getComputedStyle(ul);
    return { shown: cs.visibility === 'visible' && +cs.opacity > 0.99, card: cs.backgroundColor,
      rows: [...ul.querySelectorAll('.lk-row')].map(a => ({ name: a.querySelector('.lk-who b').textContent.trim(),
        handle: (a.querySelector('.fo-handle') || a.querySelector('.lk-who span')).textContent.trim(), href: new URL(a.href).pathname,
        when: (a.querySelector('time') || {}).textContent || null, iso: (a.querySelector('time') || {}).dateTime || null })),
      empty: (ul.querySelector('.fo-empty') || {}).textContent || null }; };
  return { open: w.classList.contains('is-open') && !w.hidden, paper: getComputedStyle(s).backgroundColor,
    title: w.querySelector('.make-title').textContent.trim(), h: Math.round(s.getBoundingClientRect().height * 10) / 10,
    pressed: (seg.querySelector('button[aria-pressed="true"]') || {}).textContent || null,
    pill: [...seg.querySelectorAll('button')].map(b => b.textContent.trim()),
    followers: list('followers'), following: list('following'),
    note: (w.querySelector('.lk-note') || {}).textContent || null,
    focus: document.activeElement ? (document.activeElement.textContent || '').trim() : null }; }"""

# A pill: where it is, its paint, which option is pressed, whether its tint is
# placed under that option, and each option's box, paint and reach (a press at
# its middle and 21px above and below lands on it: 44px to a finger).
# Its line is read where it is drawn: a ring of --edge outside a transparent
# border (social.css, THE EDGES), in the second button's line since the one
# switch (the owner's "all yes" to "Just a Border", Nov 16; --card-edge
# before); the border's own colour where it shows one. The token as the page
# resolves it rides along.
PILL = r"""(sel) => { const seg = document.querySelector(sel); if (!seg || !seg.getClientRects().length) return null;
  const r = seg.getBoundingClientRect(), sl = seg.querySelector('.fo-slider'), sr = sl.getBoundingClientRect();
  const on = seg.querySelector('button[aria-pressed="true"]'), onr = on ? on.getBoundingClientRect() : null, cs = getComputedStyle(seg);
  const lineOf = (c) => { const t = c.borderTopColor; if (t !== 'transparent' && !/^rgba\(.*,\s*0\)$/.test(t)) return t;
    const m = (c.boxShadow || '').match(/^((?:rgba?|color)\([^)]*\)) 0px 0px 0px [\d.]+px/); return m ? m[1] : t; };
  const pr = document.createElement('i'); pr.style.color = 'var(--btn2-line)'; seg.appendChild(pr);
  const token = getComputedStyle(pr).color; pr.remove();
  return { top: r.top, bottom: r.bottom, left: r.left, w: Math.round(r.width * 100) / 100, h: Math.round(r.height * 100) / 100,
    bg: cs.backgroundColor, line: lineOf(cs), token, radius: cs.borderTopLeftRadius, placed: seg.hasAttribute('data-pill'),
    pressed: on ? on.textContent.trim() : null, tint: getComputedStyle(sl).backgroundColor, tintOp: +getComputedStyle(sl).opacity,
    under: !!onr && Math.abs(sr.left - onr.left) < 0.6 && Math.abs(sr.width - onr.width) < 0.6 && sr.height > 30,
    buttons: [...seg.querySelectorAll('button')].map(b => { const q = b.getBoundingClientRect(), mid = q.left + q.width / 2;
      const hit = d => { const e = document.elementFromPoint(mid, q.top + q.height / 2 + d); return !!e && (e === b || b.contains(e)); };
      const bs = getComputedStyle(b);
      return { words: b.textContent.trim(), w: Math.round(q.width * 100) / 100, h: Math.round(q.height * 100) / 100,
               color: bs.color, size: bs.fontSize, weight: bs.fontWeight, pressed: b.getAttribute('aria-pressed'),
               reach: hit(0) && hit(-21) && hit(21) }; }) }; }"""

# Home's feed, in order: each card (p: and its post's id; Home is posts only
# since the map's step 3, so a drawing shown outside a post would be a card
# whose post is none of the site's), and what Following says between them.
FEED = r"""() => { const f = document.querySelector('[data-feed]'); if (!f) return null;
  return [...f.children].map(e => e.matches('.post-card') ? 'p:' + e.getAttribute('data-post')
    : e.matches('.fo-caught') ? 'caught' : e.matches('.fo-fresh') ? 'fresh' : e.matches('.fo-none') ? 'none' : e.tagName.toLowerCase()); }"""

# What Following says between its cards: the caught-up line (Blooby over it,
# him.js; verify_him), the heading, and the kind card for somebody who follows nobody.
EXTRAS = r"""() => { const c = document.querySelector('.fo-caught'), h = document.querySelector('.fo-fresh'), n = document.querySelector('.fo-none');
  return { caught: c ? c.textContent.replace(/\s+/g, ' ').trim() : null,
    him: c ? !!c.querySelector('[data-him="home"]') : null,
    fresh: h ? [h.tagName, h.textContent.trim()] : null,
    none: n ? { title: n.querySelector('h2').textContent.trim(), words: n.querySelector('p').textContent.replace(/\s+/g, ' ').trim(),
                btn: n.querySelector('.btn').textContent.trim(), href: new URL(n.querySelector('.btn').href).pathname } : null,
    more: (b => b && !b.hidden ? b.getAttribute('data-feed-next') : null)(document.querySelector('[data-feed-next]')) }; }"""

# The rows of Activity, each section's, with the small Follow on a follow's face.
ROWS = r"""() => [...document.querySelectorAll('.act-list')].map(ul => {
  const h = document.getElementById(ul.getAttribute('aria-labelledby'));
  return { sec: h ? h.textContent.trim() : null, rows: [...ul.querySelectorAll(':scope > li > a.act-row')].map(a => {
    const pic = a.querySelector('.act-pic'), badge = a.querySelector('.fo-badge'), disc = badge && badge.querySelector('.fo-disc');
    let d = null;
    if (disc) { const q = disc.getBoundingClientRect(), at = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2);
                const p = disc.querySelector('svg path');
                d = { painted: !!at && badge.contains(at), w: Math.round(q.width), bg: getComputedStyle(disc).backgroundColor,
                      plus: p ? getComputedStyle(p).stroke : null, pen: !!disc.querySelector('svg.pen-ic') }; }
    return { say: a.querySelector('.act-say').textContent.replace(/\s+/g, ' ').trim(),
             when: (a.querySelector('.act-when') || {}).textContent || null, faces: a.querySelectorAll('.face-ring').length,
             follow: !!badge, disc: d, pic: getComputedStyle(pic).visibility,
             href: new URL(a.href).pathname + new URL(a.href).hash, isNew: a.classList.contains('is-new') }; }) }; })"""

# Whether a bell (the phone's top, or a desk's rail) wears a dot.
DOT = r"""(sel) => { const a = document.querySelector(sel); if (!a || !a.getClientRects().length) return 'no bell';
  return !!a.querySelector('.act-dot'); }"""

# Every animation frame for `ms` from now: the Follow button's paint and the
# boxes of it and what is beside it.
BFRAMES = r"""([ms]) => { window.__ff = []; const b = document.querySelector('.fo-btn'), t0 = performance.now();
  const share = document.querySelector('.prof-acts [data-share]'), more = document.querySelector('.prof-acts [data-person-menu]');
  const box = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; };
  const step = () => { const p = b.querySelector('.fo-on svg path'), pc = getComputedStyle(p);
    window.__ff.push({ t: Math.round(document.timeline.currentTime - t0), b: box(b), share: share ? box(share) : null, more: more ? box(more) : null,
      bg: getComputedStyle(b).backgroundColor, off: +getComputedStyle(b.querySelector('.fo-off')).opacity,
      on: +getComputedStyle(b.querySelector('.fo-on')).opacity, dash: parseFloat(pc.strokeDashoffset), arr: pc.strokeDasharray });
    if (performance.now() - t0 < ms) requestAnimationFrame(step); };
  requestAnimationFrame(step); }"""

# Every animation frame for `ms` from now: the profile's counts (their
# opacity, their words, their top) and the top of the row of buttons under them.
CFRAMES = r"""([ms]) => { window.__cf = []; const c = document.querySelector('[data-follow-counts]'), acts = document.querySelector('.prof-acts');
  const t0 = performance.now();
  const step = () => { window.__cf.push({ t: Math.round(document.timeline.currentTime - t0), op: +getComputedStyle(c).opacity,
      words: c.textContent.replace(/\s+/g, ' ').trim(), top: c.getBoundingClientRect().top, acts: acts.getBoundingClientRect().top });
    if (performance.now() - t0 < ms) requestAnimationFrame(step); };
  requestAnimationFrame(step); }"""

# A phone that is late with the first frame of every fade on the site (its processor held for a fifth of a second as the fade is asked for), and
# how much of what was faded could still be seen each time something in it was changed.
LATE = r"""(() => { window.__late = []; const of = '.fo-counts, .gal-swap, .prof-swap, .prof-body, .feed-swap';
  new MutationObserver((all) => all.forEach((m) => {
    if (m.type === 'attributes') {
      const t = performance.now(), now = m.target.matches(of) && m.target.classList.contains('is-out'), was = (m.oldValue || '').split(/\s+/).includes('is-out');
      if (now && !was) while (performance.now() - t < 190);
      return;
    }
    const e = m.target.closest && m.target.closest(of);
    if (e && e.classList.contains('is-out')) window.__late.push([e.classList[0], +getComputedStyle(e).opacity]);
  })).observe(document, { subtree: true, childList: true, attributes: true, attributeOldValue: true, attributeFilter: ['class'] }); })()"""

# Every animation frame for `ms` from now: Home's pill's tint, the posts'
# opacity, which posts are there, and where the page is scrolled.
# BY THE FRAME'S OWN TIME (what requestAnimationFrame hands over), as the lists'
# recorder below. Until Dec 24 this one alone read performance.now() as its turn
# came: a frame whose read was held up behind other work looked a frame long when
# it had been three, and three frames of an honest fade read as one step of 0.65
# (main after #1526, "under Reduce Motion ... the posts only fade", dark: the row
# asks for 0.35 or less). Made to happen first: one frame held 48 ms before the
# read, and both of the pill's rows were red at 0.50; with this, green.
PFRAMES = r"""([ms]) => { window.__pf = []; const seg = document.querySelector('[data-home-pill]'), sl = seg.querySelector('.fo-slider');
  const swap = document.querySelector('[data-feed-swap]'), feed = document.querySelector('[data-feed]'), t0 = document.timeline.currentTime;
  const sig = () => [...feed.children].slice(0, 4).map(e => e.getAttribute('data-post') || e.className).join('|') + '#' + feed.children.length;
  const step = now => { const r = sl.getBoundingClientRect();
    window.__pf.push({ t: Math.round(now - t0), x: r.left, w: r.width, op: +getComputedStyle(swap).opacity, sig: sig(),
                       y: window.scrollY });
    if (now - t0 < ms) requestAnimationFrame(step); };
  requestAnimationFrame(step); }"""

# Every animation frame for `ms` from now: the lists' pill's tint, each list's
# opacity, and the sheet's height.
LFRAMES = r"""([ms]) => { window.__lf = []; const w = document.getElementById('followsSheet'), sl = w.querySelector('.fo-slider');
  const s = w.querySelector('.make-sheet'), t0 = document.timeline.currentTime, op = k => +getComputedStyle(w.querySelector('[data-list="' + k + '"]')).opacity;
  const step = now => { const r = sl.getBoundingClientRect(), q = s.getBoundingClientRect();
    window.__lf.push({ t: Math.round(now - t0), x: r.left, a: op('followers'), b: op('following'), top: q.top, h: q.height });
    if (now - t0 < ms) requestAnimationFrame(step); };
  requestAnimationFrame(step); }"""

# Every word painted in `sel` (the page's roots by default) against what is
# painted behind it, every target and every text field (verify_sociallikes'
# census). A pill's option is 44px to a finger when a press at its middle and
# 21px above and below lands on it (its band reaches past its 36px).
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
    if (op < 0.01) return;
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
    // Unseen, no target: a finger cannot meet it (the window over a person's posts, there and unseen with New, #1196).
    if (getComputedStyle(e).visibility === 'hidden') return;
    const r = e.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight) return;
    if (e.matches('.fo-seg > button')) { const mid = r.left + r.width / 2, hit = d => { const x = document.elementFromPoint(mid, r.top + r.height / 2 + d);
                                           return !!x && (x === e || e.contains(x)); };
                                         if (r.width >= 44 && hit(0) && hit(-21) && hit(21)) return; }
    if (r.width < 44 || r.height < 44) out.small.push((e.className || e.tagName) + ' "' + (e.textContent || e.value || '').trim().slice(0, 20) + '" ' + Math.round(r.width) + 'x' + Math.round(r.height));
  });
  document.querySelectorAll('input[type=text], input:not([type]), input[type=search], textarea, select').forEach(e => {
    if (!e.getClientRects().length) return;
    const fs = parseFloat(getComputedStyle(e).fontSize); if (fs < 16) out.fields.push((e.id || e.name) + ' ' + fs + 'px');
  });
  return out; }"""

# A pill's chosen option on its tint: the tint is a sibling under it, which the
# census's ground (its ancestors) cannot see, so it is laid over the track here.
PILL_INK = r"""(sel) => { const seg = document.querySelector(sel); if (!seg || !seg.getClientRects().length) return null;
  const KNOWN = /^(rgba?\(|color\(srgb )/;
  const rgba = s => { if (!KNOWN.test(s)) return null; const m = (s.match(/[\d.]+/g) || []).map(Number), k = /^color\(srgb/.test(s) ? 255 : 1;
    return m.length >= 3 ? [m[0] * k, m[1] * k, m[2] * k, m.length > 3 ? m[3] : 1] : null; };
  const lum = c => { const v = c.slice(0, 3).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
                     return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  const over = (c, g) => [0, 1, 2].map(k => c[k] * c[3] + g[k] * (1 - c[3]));
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return Math.round((Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05) * 100) / 100; };
  let g = [255, 255, 255]; const layers = [];
  for (let n = seg; n; n = n.parentElement) { const b = rgba(getComputedStyle(n).backgroundColor); if (b && b[3] > 0) { layers.push(b); if (b[3] >= 1) break; } }
  for (let i = layers.length - 1; i >= 0; i--) g = over(layers[i], g);
  const tint = rgba(getComputedStyle(seg.querySelector('.fo-slider')).backgroundColor), on = seg.querySelector('button[aria-pressed="true"]');
  const off = seg.querySelector('button[aria-pressed="false"]');
  if (!tint || !on) return { unread: true };
  const t = over(tint, g);
  return { on: ratio(rgba(getComputedStyle(on).color), t), off: off ? ratio(rgba(getComputedStyle(off).color), g) : null }; }"""

# Each new mark's line against what is painted behind it: Follow's plus (white
# on the purple), Following's check, the caught-up check, Activity's small
# Follow (its disc on the page's ground, and its white plus on the disc). A
# colour in a form it cannot read is a red mark that says so, never a guess.
MARKS = r"""() => {
  const KNOWN = /^(rgba?\(|color\(srgb )/;
  const rgba = s => { if (!KNOWN.test(s)) return null;
    const m = (s.match(/[\d.]+/g) || []).map(Number), k = /^color\(srgb/.test(s) ? 255 : 1;
    return m.length >= 3 ? [m[0] * k, m[1] * k, m[2] * k, m.length > 3 ? m[3] : 1] : null; };
  const lum = c => { const v = c.slice(0, 3).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
                     return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  const over = (c, g) => c[3] >= 1 ? c : [0, 1, 2].map(k => c[k] * c[3] + g[k] * (1 - c[3]));
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return Math.round((Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05) * 100) / 100; };
  let unread = null;
  const read = s => { const c = rgba(s); if (!c && !unread) unread = s; return c; };
  const ground = e => { const layers = [];
    for (let n = e; n; n = n.parentElement) { const b = read(getComputedStyle(n).backgroundColor);
      if (b && b[3] > 0) { layers.push(b); if (b[3] >= 1) break; } }
    let g = [255, 255, 255];
    for (let i = layers.length - 1; i >= 0; i--) { const l = layers[i]; g = [0, 1, 2].map(k => l[k] * l[3] + g[k] * (1 - l[3])); }
    return g; };
  const out = [];
  const put = (what, fg, g) => { out.push(unread || !fg ? { what, k: 0, unread: unread || 'no colour' } : { what, k: ratio(over(fg, g), g) }); unread = null; };
  const shown = e => !!e && e.getClientRects().length && +getComputedStyle(e).opacity > 0.99;
  document.querySelectorAll('.fo-btn').forEach(b => { if (!b.getClientRects().length) return;
    const f = b.classList.contains('is-following'), span = b.querySelector(f ? '.fo-on' : '.fo-off');
    if (!shown(span)) return;
    put(f ? 'check' : 'plus', read(getComputedStyle(span.querySelector('svg path')).stroke), ground(b)); });
  document.querySelectorAll('.fo-disc').forEach(d => { if (!d.getClientRects().length) return;
    put('disc', read(getComputedStyle(d).backgroundColor), ground(d.parentElement));
    put('disc plus', read(getComputedStyle(d.querySelector('svg path')).stroke), ground(d)); });
  return out; }"""


def colour(css):
    """A colour as Chrome writes it (rgb(), rgba(), or color(srgb ...) in 0 to 1): [r, g, b, a], or None."""
    m = [float(v) for v in re.findall(r"[\d.]+", css or "")]
    if not m or not (css.startswith("rgb") or css.startswith("color(srgb")):
        return None
    k = 255 if css.startswith("color(srgb") else 1
    return [m[0] * k, m[1] * k, m[2] * k, m[3] if len(m) > 3 else 1.0]


# A DISPLAY FRAME, 60 a second. A frame the browser drops is several of them:
# a step is judged over the frames it spans (a 70ms gap is four), so a busy
# machine is not read as a jump. A snap cannot hide in a long frame: each
# change must also show over several frames of its own (`frames`, counted
# as they came).
FRAME_MS = 1000 / 60


# A CHECK THAT COULD NOT SEE LOOKS AGAIN. The times are the frames' own
# (document.timeline: what moves a fade), and they say when the browser painted
# nothing: a runner held up for a quarter of a second let a quarter-second fade go
# by between two frames, and a fade that was right read as a cut (main, Dec 22:
# 41 frames where there are 56). Over HELD ms with no frame, the tap is made and
# read again, three times at the most; the last is judged as it stands. A fade
# that IS cut loses no frames, and is red the first time.
HELD = 100


def held(*reads):
    """The longest the browser went without a frame in any of these reads, in ms."""
    return max([b["t"] - a["t"] for fs in reads for a, b in zip(fs, fs[1:])] or [0])


def looked(read, tag):
    """What `read()` saw, frame by frame, and again while a frame was HELD."""
    for look in (1, 2, 3):
        fs = read()
        gap = held(fs)
        if gap <= HELD:
            break
        print(f"  ({tag}, look {look}: the browser painted nothing for {gap} ms{', looking again' if look < 3 else ''})")
    return fs


def _spans(ts):
    return [max(1.0, round((b - a) / FRAME_MS)) for a, b in zip(ts, ts[1:])] if ts else None


def steps_of(vals, ts=None):
    """How a value changed over frames, as shares of the whole change: the
    frames it changed on, and its biggest step (over the display frames each
    spans, when the frames' times `ts` are given)."""
    pairs = [(v, t) for v, t in zip(vals, ts or [None] * len(vals)) if v is not None]
    vals = [v for v, _ in pairs]
    spans = _spans([t for _, t in pairs]) if ts else [1.0] * max(0, len(vals) - 1)
    if len(vals) < 2:
        return {"frames": 0, "step": 0.0, "way": 0.0}
    way = abs(vals[-1] - vals[0])
    steps = [abs(b - a) for a, b in zip(vals, vals[1:])]
    if way < 1e-6:
        return {"frames": 0, "step": 0.0, "way": 0.0}
    return {"frames": len([s for s in steps if s / way > 0.005]),
            "step": round(max(s / n for s, n in zip(steps, spans)) / way, 3), "way": round(way, 3)}


def colour_steps(cs, ts=None):
    """steps_of() for colours: each frame's distance from the one before, as a share of the whole change."""
    pairs = [(colour(c), t) for c, t in zip(cs, ts or [None] * len(cs))]
    pairs = [(c, t) for c, t in pairs if c]
    cs = [c for c, _ in pairs]
    spans = _spans([t for _, t in pairs]) if ts else [1.0] * max(0, len(cs) - 1)
    if len(cs) < 2:
        return {"frames": 0, "step": 0.0, "way": 0.0}
    d = lambda a, b: math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(3)) + ((a[3] - b[3]) * 255) ** 2)
    whole = d(cs[0], cs[-1])
    if whole < 1e-6:
        return {"frames": 0, "step": 0.0, "way": 0.0}
    steps = [d(a, b) / whole for a, b in zip(cs, cs[1:])]
    return {"frames": len([s for s in steps if s > 0.005]), "step": round(max(s / n for s, n in zip(steps, spans)), 3),
            "way": round(whole, 1)}


def moved(fs, keys=("b", "share", "more")):
    """The most any of these boxes moved or changed size from the first frame, in px."""
    most = 0.0
    for k in keys:
        boxes = [f[k] for f in fs if f.get(k)]
        if boxes:
            most = max(most, max(abs(x - y) for box in boxes for x, y in zip(box, boxes[0])))
    return round(most, 2)


def judge_button(fs, reduced=False, to=True):
    """A tap read on every frame (BFRAMES): nothing moved; the fill and the
    words changed over frames, none more than 35% of the way at once; following,
    the check drew over six frames or more, none more than 35% (under Reduce
    Motion there at once, with nothing to draw); unfollowing, it never un-drew
    while it could be seen."""
    ts = [f["t"] for f in fs]
    fill, off, on = colour_steps([f["bg"] for f in fs], ts), steps_of([f["off"] for f in fs], ts), steps_of([f["on"] for f in fs], ts)
    dash = steps_of([f["dash"] for f in fs], ts)
    out = {"moved": moved(fs), "fill": fill, "off": off, "on": on, "dash": dash, "frames": len(fs),
           "arr": fs[-1]["arr"] if fs else None}
    ok = (out["moved"] == 0 and fill["way"] > 0 and fill["step"] <= 0.35 and fill["frames"] >= 4
          and off["way"] > 0.9 and off["step"] <= 0.35 and off["frames"] >= 4
          and on["way"] > 0.9 and on["step"] <= 0.35 and on["frames"] >= 4)
    if to and not reduced:
        ok = ok and dash["way"] > 0.9 and dash["frames"] >= 6 and dash["step"] <= 0.35
    elif to and reduced:
        ok = ok and out["arr"] == "none"
    else:
        # Unfollowing: while the check can be seen (its word above 0.05), it is whole.
        ok = ok and all(f["dash"] < 0.01 or f["on"] <= 0.05 or f["arr"] == "none" for f in fs)
    out["ok"] = ok
    return out


def judge_counts(fs, before, after):
    """The counts as a follow changes them, read on every frame: they start on
    `before` and end on `after`, changed once and only while they can't be
    seen (opacity 0.02 or less there and on the frame before); they fade out
    and back, three frames or more each way, none carrying more than 60% of
    it (a fade, not a cut); and nothing moves, not they nor the buttons."""
    ops = [f["op"] for f in fs]
    words = [f["words"] for f in fs]
    if not fs:
        return {"ok": False, "frames": 0}
    changes = [i for i in range(1, len(fs)) if words[i] != words[i - 1]]
    unseen = all(fs[i]["op"] <= 0.02 and fs[i - 1]["op"] <= 0.02 for i in changes)
    low = min(ops)
    at = ops.index(low)
    down = [a - b_ for a, b_ in zip(ops[:at + 1], ops[1:at + 1]) if a - b_ > 0.005]
    up = [b_ - a for a, b_ in zip(ops[at:], ops[at + 1:]) if b_ - a > 0.005]
    biggest = round(max(down + up, default=1), 2)
    still = len({round(f["top"], 2) for f in fs}) == 1 and len({round(f["acts"], 2) for f in fs}) == 1
    return {"ok": words[0] == before and words[-1] == after and len(changes) == 1 and unseen and low <= 0.02
            and ops[-1] >= 0.99 and len(down) >= 3 and len(up) >= 3 and biggest <= 0.6 and still,
            "from": words[0], "to": words[-1], "changes": len(changes), "unseen": unseen, "low": round(low, 3),
            "down": len(down), "up": len(up), "biggest": biggest, "still": still}


def judge_lists(fs, reduced=False):
    """A tap on the lists' pill read on every frame (LFRAMES): the tint glided
    (over eight frames or more, none more than 30% of the way), or under Reduce
    Motion was put there; the list shown faded out before the other faded in
    (never both seen at once, no frame more than 35% of a fade); the sheet kept
    its place and its height."""
    ts = [f["t"] for f in fs]
    glide = steps_of([f["x"] for f in fs], ts)
    a, b_ = steps_of([f["a"] for f in fs], ts), steps_of([f["b"] for f in fs], ts)
    both = max((min(f["a"], f["b"]) for f in fs), default=0)
    still = round(max((max(abs(f["top"] - fs[0]["top"]), abs(f["h"] - fs[0]["h"])) for f in fs), default=0), 2)
    out = {"glide": glide, "out": a, "in": b_, "both": round(both, 3), "moved": still, "frames": len(fs)}
    ok = (a["way"] > 0.99 and b_["way"] > 0.99 and a["step"] <= 0.35 and b_["step"] <= 0.35 and both <= 0.05
          and a["frames"] >= 4 and b_["frames"] >= 4 and still == 0 and glide["way"] > 10)
    ok = ok and (glide["frames"] <= 1 if reduced else glide["frames"] >= 8 and glide["step"] <= 0.30)
    out["ok"] = ok
    return out


def judge_pill(fs, reduced=False):
    """A tap on Home's pill read on every frame (PFRAMES): the tint glided (over
    eight frames or more, none more than 30% of the way), or under Reduce
    Motion was put there; the posts faded (no frame more than 35%), changed
    only while they could not be seen (0.05 or less), after the tint had
    started; the page did not scroll."""
    xs, ts = [f["x"] for f in fs], [f["t"] for f in fs]
    glide = steps_of(xs, ts)
    ops = [f["op"] for f in fs]
    spans = _spans(ts) or []
    biggest = round(max([abs(b - a) / n for a, b, n in zip(ops, ops[1:], spans)] or [0]), 3)
    fading = len([1 for a, b in zip(ops, ops[1:]) if abs(b - a) > 0.005])
    change = next((i for i in range(1, len(fs)) if fs[i]["sig"] != fs[i - 1]["sig"]), None)
    started = change is not None and any(abs(fs[j]["x"] - fs[0]["x"]) > 0.3 for j in range(0, change + 1))
    out = {"glide": glide, "fade_step": biggest, "fade_frames": fading,
           "seen_when_changed": fs[change]["op"] if change is not None else None,
           "started_first": started, "scrolled": round(max(abs(f["y"] - fs[0]["y"]) for f in fs), 2) if fs else None,
           "frames": len(fs), "back": fs[-1]["op"] if fs else None}
    ok = (change is not None and out["seen_when_changed"] <= 0.05 and biggest <= 0.35 and fading >= 8
          and out["scrolled"] == 0 and out["back"] > 0.99 and glide["way"] > 10)
    if reduced:
        ok = ok and glide["frames"] <= 1
    else:
        ok = ok and glide["frames"] >= 8 and glide["step"] <= 0.30 and started
    out["ok"] = ok
    return out


# The page's own colour, the editors' ground since the owner's "Yes, A", Nov 14 (verify_socialsettings holds it to styles.css).
LIGHT_PAGE, DARK_PAGE = "rgb(247, 245, 250)", "rgb(15, 18, 24)"
SHEET_PAPER = {"light": "rgb(243, 240, 255)", "dark": "rgb(23, 20, 42)"}
FILL, WHITE = "rgb(109, 76, 240)", "rgb(255, 255, 255)"
# The second button (and every switch's track): Skribl's lilac in both themes
# since the owner's "all yes" to "Just a Border" (Nov 16; white in light
# before), solid since "No dinge" (the owner's "All yes", Nov 16: a see-through
# wash took the grey of what it sat on).
BTN2 = {"light": "rgb(231, 224, 255)", "dark": "rgb(51, 42, 88)"}
CARD = {"light": "rgb(255, 255, 255)", "dark": "rgb(35, 30, 59)"}
# The pill's two inks are the editors' since the colour audit's choice 6
# (the site's copies had drifted a step: #d4c9ff chosen in dark, #3f4756 the
# others in light; verify_socialsettings 14 holds the copies together).
# The chosen word in light is the Gallery's 7:1 ink since Nov 24 (#301c8c).
PILL_ON = {"light": "rgb(48, 28, 140)", "dark": "rgb(218, 209, 255)"}
PILL_OFF = {"light": "rgb(59, 66, 81)", "dark": "rgb(183, 191, 204)"}
TINT = "rgba(124, 92, 255, 0.22)"



# On a copy of the database, the site's code with SQLite's cascade OFF
# (SKRIBL_SQLITE_FOREIGN_KEYS=0, the documented opt-out): what goes then goes
# because the code said so. And the reads, as the code sends them, planned by
# SQLite; and Home's Following, read twice with ten more cards in it.
PROBE = r"""
import json, sys
from datetime import datetime, timezone
from app import create_app, db
import sqlalchemy as sa
from sqlalchemy import event
app = create_app()
with app.app_context():
    from social.models import Follow, Person, Post, new_public_id
    from social.accounts import delete_person
    from social import follows as F
    fk = db.session.execute(sa.text("PRAGMA foreign_keys")).scalar()
    who = db.session.execute(sa.select(Person).where(Person.handle_key == sys.argv[1])).scalar_one()
    other = db.session.execute(sa.select(Person).where(Person.handle_key == sys.argv[2])).scalar_one()
    stranger = db.session.execute(sa.select(Person).where(Person.handle_key == sys.argv[4])).scalar_one()
    out = {"fk": fk}
    rec = []
    def keep(conn, cursor, statement, params, context, executemany):
        if "social_follows" in statement and statement.lstrip().upper().startswith("SELECT"):
            rec.append((statement, params))
    event.listen(db.engine, "before_cursor_execute", keep)
    calls = {}
    with app.test_request_context("/"):
        for name, call in (("followers", lambda: F.people(who, "followers")), ("following", lambda: F.people(who, "following")),
                           ("count", lambda: F.how_many(who, "followers")), ("is", lambda: F.is_following(who, other)),
                           ("circle", lambda: F.circle(who)), ("activity", lambda: F.of_me(who, frozenset({-1}))),
                           ("counts", lambda: F.counts(other, who))):
            rec.clear()
            call()
            calls[name] = list(rec)
    event.remove(db.engine, "before_cursor_execute", keep)
    plan = lambda st, params: [r[3] for r in db.session.connection().exec_driver_sql("EXPLAIN QUERY PLAN " + st, params).fetchall()]
    out["plans"] = {name: [x for st, params in sent for x in plan(st, params)] for name, sent in calls.items()}
    out["sent"] = {name: len(sent) for name, sent in calls.items()}
    def home():
        seen = []
        def count(conn, cursor, statement, params, context, executemany):
            seen.append((statement, params))
        event.listen(db.engine, "before_cursor_execute", count)
        page = app.test_client(use_cookies=False).get("/", headers={"Cookie": sys.argv[3], "X-Forwarded-For": "10.250.1.1"})
        event.remove(db.engine, "before_cursor_execute", count)
        html = page.get_data(as_text=True)
        posts = [(st, pr) for st, pr in seen if "FROM social_posts" in st and "social_follows" in st]
        return {"reads": len(seen), "cards": html.count('class="post-card"'), "caught": "fo-caught" in html,
                "posts_plan": [x for st, pr in posts[:1] for x in plan(st, pr)]}
    # On this copy, only theirs: everybody else's posts gone and drawings put
    # out of the listing, so the cards below are the ones this probe makes.
    circle = [who.id] + [r[0] for r in db.session.execute(sa.select(Follow.followed_id).where(Follow.follower_id == who.id))]
    pubs = [r[0] for r in db.session.execute(sa.select(Person.public_id).where(Person.id.in_(circle)))]
    db.session.execute(sa.delete(Post).where(Post.person_id.notin_(circle)))
    db.session.execute(sa.text("update skribl_posts set visibility = 'unlisted' where user_id not in ("
                               + ", ".join(f"'{p}'" for p in pubs) + ")"))
    db.session.commit()
    home()                  # the process's first request does its one-time work
    out["home1"] = home()
    # Ten more cards, by somebody they don't follow (rows alone: a card whose
    # drawing is not there still renders), so Following's pages read the same.
    now = datetime.now(timezone.utc)
    for i in range(10):
        db.session.add(Post(public_id=new_public_id(8), person_id=stranger.id, words=f"probe {i}", skribl_id=f"probe{i}",
                            created_at=now))
    db.session.commit()
    out["home2"] = home()
    both = lambda: db.session.execute(sa.select(sa.func.count()).select_from(Follow).where(
        sa.or_(Follow.follower_id == who.id, Follow.followed_id == who.id))).scalar()
    before = both()
    delete_person(db.session, who.id)
    db.session.commit()
    out["deleted"] = [before, both()]
    print(json.dumps(out))
"""

with sync_playwright() as p:
    b = p.chromium.launch()

    # ------------------------------------------------------------------ 1
    if part(1, "the button, where it is: first in the row on somebody's page; never yours, never blocked; signed out too"):
        try:
            ann = someone(b, "ann", "Ann Lake")
            ben = someone(b, "ben", "Ben Lind")
            cyd = someone(b, "cyd", "Cyd Park")
            give_face(ben, 11)
            make_post(ben, "Section 1, Ben's")
            rows, btns = {}, {}
            for screen in ("phone", "desk"):
                ctx, pg = browser_as(b, ann, screen=screen)
                go(pg, "/@ben")
                rows[screen], btns[screen] = pg.evaluate(ROW), pg.evaluate(FBTN)
                close_ctx(ctx, pg)
            ph, dk = btns["phone"], btns["desk"]
            check("on somebody's page Follow is first in the row, before Share and ⋯, on a phone and on a desk, where"
                  " the row sits beside their face",
                  [r["what"] for r in rows["phone"] or []] == ["follow", "share", "more"]
                  and [r["what"] for r in rows["desk"] or []] == ["follow", "share", "more"]
                  and dk and dk["face"] and dk["x"] > dk["face"]["right"]
                  and dk["face"]["top"] < dk["y"] < dk["face"]["bottom"],
                  f"phone {[r['what'] for r in rows['phone'] or []]}; desk {[r['what'] for r in rows['desk'] or []]};"
                  f" desk button at {dk and (round(dk['x']), round(dk['y']))}, face {dk and dk['face']}")
            check("it is the action: the action's purple with white on it and its drop, a plus drawn in our pen (two"
                  " strokes, each one unit long), 44px tall, painted where it stands, named 'Follow Ben Lind', not yet"
                  " following, its words Follow and Following",
                  all(x and x["bg"] == FILL and x["color"] == WHITE and x["shadow"] and x["plus"] and x["h"] == 44
                      and x["hit"] and x["label"] == "Follow Ben Lind" and not x["following"] and x["popup"] is None
                      and x["words"] == ["Follow", "Following"] and x["follow"] == "/@ben/follow"
                      for x in (ph, dk)),
                  json.dumps({k: (ph or {}).get(k) for k in ("bg", "color", "shadow", "plus", "h", "hit", "label", "following", "words")}))
            ctx, pg = browser_as(b, ann)
            go(pg, "/@ann")
            own_row, own_btn = pg.evaluate(ROW), pg.evaluate(FBTN)
            block(ann, "cyd")
            go(pg, "/@cyd")
            blocked_btn = pg.evaluate(FBTN)
            unblocked = pg.evaluate("() => !!document.querySelector('.prof-unblock')")
            go(pg, "/")
            on_cards = pg.evaluate("() => ({ n: document.querySelectorAll('.post-card').length,"
                                   " follow: document.querySelectorAll('.post-card .fo-btn, .post-card [data-follow]').length,"
                                   " words: /Follow back|Follows you/.test(document.body.innerText) })")
            close_ctx(ctx, pg)
            check("never on your own page (Edit profile leads the row there), never on somebody you blocked (Unblock is"
                  " there instead), and never on a card on Home: no 'Follow back', no 'Follows you'",
                  own_btn is None and [r["what"] for r in own_row or []][:1] == ["edit"] and blocked_btn is None and unblocked
                  and on_cards["n"] >= 1 and on_cards["follow"] == 0 and not on_cards["words"],
                  f"own {[r['what'] for r in own_row or []]}; blocked {blocked_btn and blocked_btn['label']}, unblock {unblocked};"
                  f" cards {on_cards}")
            ctx, pg = browser_as(b, None)
            go(pg, "/@ben")
            out = pg.evaluate(FBTN)
            close_ctx(ctx, pg)
            check("signed out it is there all the same, named the same, asking for a sheet rather than the site",
                  out and out["out"] and out["follow"] is None and out["label"] == "Follow Ben Lind" and out["bg"] == FILL,
                  json.dumps(out and {k: out[k] for k in ("out", "follow", "label", "bg")}))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(1, exc)

    # ------------------------------------------------------------------ 2
    if part(2, "a tap follows, and asks once to stop: Following at once, kept; nothing moves; the sheet; following again"):
        try:
            dee = someone(b, "dee", "Dee Holt")
            eli = someone(b, "eli", "Eli Moss")
            ctx, pg = browser_as(b, dee)
            go(pg, "/@eli")
            row0, b0 = pg.evaluate(ROW), pg.evaluate(FBTN)
            tap_follow(pg, after=700)
            row1, b1 = pg.evaluate(ROW), pg.evaluate(FBTN)
            kept = follows_of("dee", "eli")
            go(pg, "/@eli")
            b2 = pg.evaluate(FBTN)
            check("a tap on Follow makes it Following at once, named 'Following Eli Moss', a tap now raising a sheet;"
                  " the site keeps it (one row, standing), and it is still so after a reload",
                  b1 and b1["following"] and b1["label"] == "Following Eli Moss" and b1["popup"] == "dialog"
                  and b1["bg"] == BTN2["light"] and b1["offOp"] == 0 and b1["onOp"] == 1 and b1["check"]
                  and len(kept) == 1 and kept[0][3] is None and b2 and b2["following"] and b2["dash"] == 0,
                  f"after {b1 and (b1['following'], b1['label'], b1['popup'], b1['bg'])}; kept {kept};"
                  f" reloaded {b2 and (b2['following'], b2['dash'])}")
            same = (row0 and row1 and [r["x"] for r in row0][1:] == [r["x"] for r in row1][1:]
                    and b0 and b1 and b0["w"] == b1["w"] == b0["wide"] and b0["onWider"])
            dctx, dpg = browser_as(b, dee, screen="desk")
            go(dpg, "/@eli")
            drow1, dw1 = dpg.evaluate(ROW), dpg.evaluate(FBTN)
            close_ctx(dctx, dpg)
            check("as wide as Following either way (both words in one place), so nothing beside it moves: Share and ⋯"
                  " where they were, on a phone and a desk",
                  same and dw1 and dw1["w"] == dw1["wide"] and [r["what"] for r in drow1] == ["follow", "share", "more"],
                  f"phone xs {row0 and [r['x'] for r in row0]} then {row1 and [r['x'] for r in row1]}; widths"
                  f" {b0 and b0['w']}/{b1 and b1['w']} (Following's {b0 and b0['wide']}); desk {dw1 and (dw1['w'], dw1['wide'])}")
            pg.locator(".fo-btn").tap()
            pg.wait_for_timeout(700)
            s = pg.evaluate(SHEET, "unfollowSheet")
            check("a tap on Following raises a small sheet, Make's own in its paper: 'Unfollow Eli?', 'You’ll still see"
                  " Eli’s posts under Everyone. They aren’t told.', Keep following beside Unfollow, the big button"
                  " (the action), its focus on Keep following",
                  s and s["open"] and s["role"] == "dialog" and s["modal"] == "true" and s["paper"] == SHEET_PAPER["light"]
                  and s["title"] == "Unfollow Eli?"
                  and s["lede"] == "You’ll still see Eli’s posts under Everyone. They aren’t told."
                  and [a[:2] for a in s["acts"]] == [["Keep following", False], ["Unfollow", True]]
                  and all(a[2] >= 52 for a in s["acts"]) and s["focus"] == "Keep following",
                  json.dumps(s))
            pg.locator("#unfollowSheet .post-sheet-acts [data-make-close]").tap()
            pg.wait_for_timeout(700)
            kept_on = pg.evaluate(FBTN)
            back = pg.evaluate("() => !!document.activeElement && document.activeElement.classList.contains('fo-btn')")
            check("Keep following puts it away and gives Following its focus back; still following",
                  kept_on and kept_on["following"] and back and follows_of("dee", "eli")[0][3] is None,
                  f"following {kept_on and kept_on['following']}, focus back {back}")
            first = follows_of("dee", "eli")[0][2]
            pg.locator(".fo-btn").tap()
            pg.wait_for_timeout(600)
            try:
                with pg.expect_response(lambda r: r.url.endswith("/follow") and r.request.method == "POST", timeout=8000):
                    pg.locator("#unfollowSheet [data-unfollow]").tap(timeout=5000)
            except Exception:  # noqa: BLE001
                pass
            pg.wait_for_timeout(700)
            gone = pg.evaluate(FBTN)
            ended = follows_of("dee", "eli")
            go(pg, "/@eli")
            gone2 = pg.evaluate(FBTN)
            check("Unfollow puts it away and the button back to Follow (named 'Follow Eli Moss', the action's purple);"
                  " the site keeps that it ended, and after a reload it is Follow",
                  gone and not gone["following"] and gone["label"] == "Follow Eli Moss" and gone["bg"] == FILL
                  and gone["popup"] is None and len(ended) == 1 and ended[0][3] is not None
                  and gone2 and not gone2["following"],
                  f"{gone and (gone['following'], gone['label'], gone['bg'])}; kept {ended}; reloaded {gone2 and gone2['following']}")
            tap_follow(pg, after=500)
            again = follows_of("dee", "eli")
            close_ctx(ctx, pg)
            check("following again keeps the first time (one row, standing again, the same created_at), so Activity has"
                  " nothing new to say",
                  len(again) == 1 and again[0][3] is None and again[0][2] == first, f"{again}; first {first}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(2, exc)

    # ------------------------------------------------------------------ 3
    if part(3, "who may follow: refused and nothing kept; the limit; a refusal in the page puts the button back"):
        try:
            fay = someone(b, "fay", "Fay Ito")
            gil = someone(b, "gil", "Gil Ruiz")
            hal = someone(b, "hal", "Hal Ames")
            ivy = someone(b, "ivy", "Ivy Cole")
            s1, j1 = follow(None, "gil")
            c = fay.client()
            c.get("/@gil")
            s2, j2 = c.post_json("/@gil/follow", {"following": True}, token="")
            s3, j3 = follow(fay, "gil", origin="https://elsewhere.example")
            check("signed out, without the page's token, or from another origin: refused (401, 403), nothing kept",
                  s1 == 401 and j1.get("error") == "signed_out" and s2 == 403 and j2.get("error") == "stale"
                  and s3 == 403 and j3.get("error") == "stale" and follows_of("fay") == [],
                  f"{s1} {j1}; {s2} {j2}; {s3} {j3}; kept {follows_of('fay')}")
            s4, j4 = follow(fay, "fay")
            s5, j5 = follow(fay, "nobody_here")
            block(hal, "fay")
            s6, j6 = follow(fay, "hal")
            s7, j7 = follow(hal, "fay")
            db_write("update social_people set taken_down_at = datetime('now') where handle_key = 'ivy'")
            s8, j8 = follow(fay, "ivy")
            check("yourself, nobody by that name, a block either way, somebody taken down: 'gone' (404), nothing kept",
                  all(st == 404 and j.get("error") == "gone" for st, j in ((s4, j4), (s5, j5), (s6, j6), (s7, j7), (s8, j8)))
                  and follows_of("fay") == [] and follows_of("hal") == [],
                  f"self {s4}; nobody {s5}; blocked {s6}/{s7}; taken down {s8}; kept {follows_of('fay') + follows_of('hal')}")
            db_write("update social_people set taken_down_at = datetime('now') where handle_key = 'gil'")
            s9, j9 = follow(gil, "fay")
            db_write("update social_people set taken_down_at = null where handle_key = 'gil'")
            s10, j10 = follow(fay, "gil", raw={"following": "yes"})
            s11, j11 = follow(fay, "gil", raw=["following"])
            check("somebody taken down follows nobody (403, taken_down); a body that is not a yes or a no is refused"
                  " (400); nothing kept",
                  s9 == 403 and j9.get("error") == "taken_down" and s10 == 400 and s11 == 400
                  and follows_of("gil") == [] and follows_of("fay") == [],
                  f"{s9} {j9}; {s10} {j10}; {s11}")
            jon = someone(b, "jon", "Jon Park")
            cj = jon.client()
            cj.get("/@gil")
            got = [cj.post_json("/@gil/follow", {"following": i % 2 == 0})[0] for i in range(61)]
            check("the limit: sixty follows and unfollows an hour a person, the sixty-first refused (429), and the last"
                  " kept is the sixtieth's",
                  got[:60] == [200] * 60 and got[60] == 429 and len(follows_of("jon", "gil")) == 1
                  and follows_of("jon", "gil")[0][3] is not None,
                  f"{got.count(200)} kept, then {got[60:]}; row {follows_of('jon', 'gil')}")
            ctx, pg = browser_as(b, fay)
            go(pg, "/@gil")
            block(gil, "fay")
            tap_follow(pg, after=700)
            back = pg.evaluate(FBTN)
            said = pg.evaluate("() => { const s = document.querySelector('[data-say]'); return s && !s.hidden ? s.textContent : null; }")
            close_ctx(ctx, pg)
            check("a refusal in the page puts the button back (Follow, named so) and says why, kindly: 'They aren’t"
                  " here anymore. Reload the page to see what’s new.'",
                  back and not back["following"] and back["label"] == "Follow Gil Ruiz"
                  and said == "They aren’t here anymore. Reload the page to see what’s new." and follows_of("fay") == [],
                  f"{back and (back['following'], back['label'])}; said {said!r}")
            k1, h1 = pick(None, "everyone", page="/@fay")
            k2, h2 = pick(fay, "everyone", token="")
            k3, h3 = pick(fay, "nobody")
            k4, h4 = pick(fay, "everyone")
            kept_pick = db("select home_feed from social_people where handle_key = 'fay'")
            check("Home's pick: signed out (401), without the token (403) or anything but following or everyone (400)"
                  " refused; a good one kept for the account",
                  k1 == 401 and k2 == 403 and k3 == 400 and k4 == 200 and h4.get("show") == "everyone"
                  and kept_pick == [("everyone",)],
                  f"{k1} {k2} {k3} {k4} {h4}; kept {kept_pick}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(3, exc)

    # ------------------------------------------------------------------ 4
    if part(4, "counts on every profile: their words, under the @handle; the lists yours alone; counted by the viewer"):
        try:
            kim = someone(b, "kim", "Kim Bryn")
            lou = someone(b, "lou", "Lou Dale")
            mae = someone(b, "mae", "Mae Fox")
            ned = someone(b, "ned", "Ned Gray")
            oli = someone(b, "oli", "Oli Hart")
            moe = someone(b, "moe", "Moe Ives")
            nia = someone(b, "nia", "Nia Jory")
            kip = someone(b, "kip", "Kip Kerr")
            lyn = someone(b, "lyn", "Lyn Lowe")
            # Kim: followed by Ned, Nia and Mae (in that order), following Lou
            # and Mae; Nia follows Kim, Lou and Moe. So every count's words:
            for who in (ned, nia, mae):
                follow(who, "kim")
                time.sleep(0.02)
            for h in ("lou", "mae"):
                follow(kim, h)
                time.sleep(0.02)
            for h in ("lou", "moe"):
                follow(nia, h)
            want = {"kim": "3 followers · 2 following", "mae": "1 follower · 1 following", "lou": "2 followers",
                    "moe": "1 follower", "nia": "New here · 3 following", "ned": "New here · 1 following", "oli": "New here"}
            seen_in, seen_out = {}, {}
            ctx, pg = browser_as(b, oli)
            octx, opg = browser_as(b, None)
            for h in want:
                if h != "oli":
                    go(pg, f"/@{h}")
                    seen_in[h] = pg.evaluate(COUNTS)
                go(opg, f"/@{h}")
                seen_out[h] = opg.evaluate(COUNTS)
            close_ctx(ctx, pg)
            close_ctx(octx, opg)
            got_in = {h: (v or {}).get("words") for h, v in seen_in.items()}
            got_out = {h: (v or {}).get("words") for h, v in seen_out.items()}
            check("every profile says its counts: “3 followers · 2 following”, “1 follower · 1 following”, “2 followers”,"
                  " “1 follower”; “New here” while nobody follows them, never “0 followers” (“New here · 3 following”,"
                  " “New here · 1 following”, “New here”); a following count only when it isn't zero; the same to"
                  " somebody signed in and to nobody",
                  got_in == {h: w for h, w in want.items() if h != "oli"} and got_out == want,
                  json.dumps({"signed in": got_in, "signed out": got_out}))
            words_only = [h for h, v in list(seen_in.items()) + list(seen_out.items()) if not v or v["links"] or v["buttons"] or v["lists"]]
            st, page = oli.client().get("/@kim")
            stn, pagen = Client().get("/@kim")
            leaks = [w for w in ("Followed by", "You follow", "followsSheet", "data-follows-open", "fo-by", "@ned", "@nia", "@mae",
                                 "@lou", "Ned Gray", "Nia Jory", "Mae Fox", "Lou Dale") if w in page or w in pagen]
            check("on somebody else's page the counts are words, not links: no button, no way to a list, no lists in the"
                  " page, and none of who follows them or whom they follow, not in the page and not in its source, signed"
                  " in or out", st == 200 and stn == 200 and not words_only and not leaks
                  and "Following Kim Bryn" not in page and "Follow Kim Bryn" in page and "Follow Kim Bryn" in pagen,
                  f"{st}/{stn}; a way in on {words_only}; found {leaks}")
            looks = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    ctx, pg = browser_as(b, oli, screen=screen, scheme=scheme)
                    for h in ("kim", "ned"):
                        go(pg, f"/@{h}")
                        looks[(screen, scheme, h)] = pg.evaluate(COUNTS)
                    close_ctx(ctx, pg)
            bad = [f"{k}: {json.dumps(v)}" for k, v in looks.items()
                   if not (v and v["after"] and v["gap"] == 6 and v["size"] == "15px" and v["num"] and v["word"]
                           and (k[2] != "ned" or v["newHere"]) and (abs(v["mid"]) <= 1 if k[0] == "phone" else v["left"] == 0))]
            check("they sit right under the @handle, 6px below it, at 15px: centred on a phone, as the words above them"
                  " are, and from the left on a desk; each number in the first ink (the name's, 600), its word in the"
                  " second (the handle's), “New here” in the small violet words (600); light and dark",
                  not bad and len(looks) == 8, "; ".join(bad)[:1200])
            ctx, pg = browser_as(b, kim)
            go(pg, "/@kim")
            mine = pg.evaluate(COUNTS)
            tap_if(pg, "[data-follows-open=followers]")
            on_f = pg.evaluate(LISTS)
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(600)
            back_f = pg.evaluate("() => document.activeElement && document.activeElement.getAttribute('data-follows-open')")
            tap_if(pg, "[data-follows-open=following]")
            on_g = pg.evaluate(LISTS)
            close_ctx(ctx, pg)
            check("on your own page each count is a button 44px tall, painted and 44px to a finger, opening a dialog:"
                  " “3 followers” opens your lists on Followers (Mae, Nia, Ned, newest first), “2 following” on Following"
                  " (Mae, Lou), Esc giving the count its focus back; “Followed by…” is gone, the counts in its place",
                  mine and mine["words"] == want["kim"]
                  and [(x["words"], x["opens"], x["h"], x["popup"], x["controls"], x["reach"]) for x in mine["buttons"]]
                  == [("3 followers", "followers", 44, "dialog", "followsSheet", True),
                      ("2 following", "following", 44, "dialog", "followsSheet", True)]
                  and mine["lists"] and not mine["line"] and not mine["links"]
                  and on_f and on_f["open"] and on_f["pressed"] == "Followers"
                  and [r["handle"] for r in on_f["followers"]["rows"]] == ["@mae", "@nia", "@ned"] and back_f == "followers"
                  and on_g and on_g["open"] and on_g["pressed"] == "Following"
                  and [r["handle"] for r in on_g["following"]["rows"]] == ["@mae", "@lou"],
                  json.dumps({"buttons": mine and mine["buttons"], "line": mine and mine["line"],
                              "followers": on_f and [on_f["pressed"], [r["handle"] for r in on_f["followers"]["rows"]]],
                              "following": on_g and [on_g["pressed"], [r["handle"] for r in on_g["following"]["rows"]]],
                              "focus back": back_f}))
            own = {}
            for who in (ned, oli):
                ctx, pg = browser_as(b, who)
                go(pg, f"/@{who.handle}")
                own[who.handle] = pg.evaluate(COUNTS)
                if who is ned:
                    tap_if(pg, "[data-follows-open=following]")
                    own["ned's lists"] = pg.evaluate(LISTS)
                close_ctx(ctx, pg)
            n_, o_, nl = own.get("ned"), own.get("oli"), own.get("ned's lists")
            check("“New here” is never a way anywhere, on your own page too: Ned's “New here · 1 following” opens his lists"
                  " from “1 following” alone, on Following; Oli's “New here” opens nothing, and his page holds no lists",
                  n_ and n_["words"] == want["ned"] and [x["words"] for x in n_["buttons"]] == ["1 following"]
                  and nl and nl["open"] and nl["pressed"] == "Following" and [r["handle"] for r in nl["following"]["rows"]] == ["@kim"]
                  and o_ and o_["words"] == "New here" and not o_["buttons"] and not o_["lists"],
                  json.dumps({"ned": n_ and [n_["words"], n_["buttons"]], "oli": o_ and [o_["words"], o_["buttons"], o_["lists"]],
                              "ned's lists": nl and [nl["open"], nl["pressed"]]}))
            # COUNTED BY THE VIEWER. Kip follows Kim too. Oli blocks Kip (a
            # follower) and Lou (whom Kim follows); Kip blocks Lyn; Oli mutes Nia.
            follow(kip, "kim")
            before = {t_: counts_of(w_, "kim") for t_, w_ in (("nobody", None), ("kim", kim), ("oli", oli), ("lyn", lyn))}
            block(oli, "kip")
            block(oli, "lou")
            block(kip, "lyn")
            blocked = {t_: counts_of(w_, "kim") for t_, w_ in (("nobody", None), ("kim", kim), ("oli", oli), ("lyn", lyn))}
            mc = oli.client()
            mc.get("/")
            muted_st = mc.post_json("/@nia/mute", {})[0]
            muted = counts_of(oli, "kim")
            _, oli_page = oli.client().get("/@kim")
            check("counted by the viewer, as a like's count is: a block either way leaves them out of the counts the"
                  " viewer sees (Oli blocked Kip, who follows Kim, and Lou, whom Kim follows: “3 followers · 1"
                  " following”; Kip blocked Lyn: “3 followers · 2 following” to her), and nothing of them in the page,"
                  " while to nobody, to Kim and before the blocks it is “4 followers · 2 following”; a mute changes no"
                  " number (Oli muted Nia, who follows Kim: still 3)",
                  all(v == "4 followers · 2 following" for v in before.values())
                  and blocked == {"nobody": "4 followers · 2 following", "kim": "4 followers · 2 following",
                                  "oli": "3 followers · 1 following", "lyn": "3 followers · 2 following"}
                  and muted_st == 200 and muted == "3 followers · 1 following"
                  and "@kip" not in oli_page and "Kip Kerr" not in oli_page,
                  json.dumps({"before": before, "after the blocks": blocked, "muted": [muted_st, muted]}))
            db_write("update social_people set taken_down_at = datetime('now') where handle_key = 'ned'")
            down = {t_: counts_of(w_, "kim") for t_, w_ in (("nobody", None), ("kim", kim), ("oli", oli))}
            ctx, pg = browser_as(b, kim)
            go(pg, "/@kim")
            tap_if(pg, "[data-follows-open=followers]", after=700)
            listed = pg.evaluate(LISTS)
            close_ctx(ctx, pg)
            db_write("update social_people set taken_down_at = null where handle_key = 'ned'")
            check("somebody taken down is in nobody's counts and nobody's list: Ned out of Kim's, to nobody, to Kim (her"
                  " Followers Kip, Mae and Nia) and to Oli",
                  down == {"nobody": "3 followers · 2 following", "kim": "3 followers · 2 following",
                           "oli": "2 followers · 1 following"}
                  and listed and [r["handle"] for r in listed["followers"]["rows"]] == ["@kip", "@mae", "@nia"],
                  json.dumps({"down": down, "listed": listed and [r["handle"] for r in listed["followers"]["rows"]]}))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(4, exc)

    # ------------------------------------------------------------------ 5
    if part(5, "the lists: your count opens Make's sheet, the one pill, newest first with when; a row to their page; #followers"):
        try:
            pia = someone(b, "pia", "Pia Lund")
            qua = someone(b, "qua", "Qua Nye")
            rik = someone(b, "rik", "Rik Oto")
            sol = someone(b, "sol", "Sol Penn")
            for who in (qua, rik, sol):
                follow(who, "pia")
                time.sleep(0.02)
            follow(pia, "rik")
            ctx, pg = browser_as(b, pia)
            go(pg, "/@pia")
            pg.locator("[data-follows-open=followers]").tap()
            pg.wait_for_timeout(800)
            l5 = pg.evaluate(LISTS)
            pill5 = pg.evaluate(PILL, "#followsSheet .fo-seg")
            check("your followers' count opens Make's own sheet in its paper (--menu-paper), titled with your handle: the one pill,"
                  " Followers | Following, on Followers, its tint under it; the people on one card",
                  l5 and l5["open"] and l5["paper"] == SHEET_PAPER["light"] and l5["title"] == "@pia"
                  and l5["pill"] == ["Followers", "Following"] and l5["pressed"] == "Followers"
                  and l5["followers"]["shown"] and not l5["following"]["shown"] and l5["followers"]["card"] == CARD["light"]
                  and pill5 and pill5["under"] and pill5["placed"],
                  json.dumps({k: (l5 or {}).get(k) for k in ("open", "paper", "title", "pill", "pressed")})
                  + f"; under {pill5 and pill5['under']}")
            rows = (l5 or {}).get("followers", {}).get("rows", [])
            check("who follows you, newest first: face, name, @handle and when ('now', in your own time), each a way"
                  " to their page; and under them 'Only you can see who follows you, and who you follow.'",
                  [r["handle"] for r in rows] == ["@sol", "@rik", "@qua"] and [r["name"] for r in rows] == ["Sol Penn", "Rik Oto", "Qua Nye"]
                  and all(r["when"] == "now" and r["iso"] for r in rows) and [r["href"] for r in rows] == ["/@sol", "/@rik", "/@qua"]
                  and l5["note"] == "Only you can see who follows you, and who you follow.",
                  json.dumps(rows) + f"; note {l5 and l5['note']!r}")
            h0 = l5 and l5["h"]
            pg.locator("#followsSheet .fo-seg button[data-tab=following]").tap()
            pg.wait_for_timeout(700)
            l6 = pg.evaluate(LISTS)
            check("Following shows whom you follow, the pill on it, the other list put away, and the sheet keeps its"
                  " height", l6 and l6["pressed"] == "Following" and l6["following"]["shown"] and not l6["followers"]["shown"]
                  and [r["handle"] for r in l6["following"]["rows"]] == ["@rik"] and l6["h"] == h0,
                  f"{l6 and (l6['pressed'], [r['handle'] for r in l6['following']['rows']], l6['h'])} from {h0}")
            seen = {}
            for scheme in ("light", "dark"):
                for reduced in (False, True):
                    tag = f"{scheme}{' reduced' if reduced else ''}"

                    def change():
                        lctx, lpg = browser_as(b, pia, scheme=scheme, reduced=reduced)
                        go(lpg, "/@pia")
                        lpg.locator("[data-follows-open=followers]").tap()
                        lpg.wait_for_timeout(900)
                        lpg.evaluate(LFRAMES, [900])
                        lpg.locator("#followsSheet .fo-seg button[data-tab=following]").tap()
                        lpg.wait_for_timeout(1200)
                        fs = lpg.evaluate("() => window.__lf")
                        close_ctx(lctx, lpg)
                        return fs
                    seen[tag] = judge_lists(looked(change, tag), reduced=reduced)
            check("between the lists, read on every frame (light and dark): the pill glides (eight frames or more, none"
                  " more than 30% of the way), the list shown fades out before the other fades in (never both at once,"
                  " no frame more than 35%), and the sheet keeps its place and height; under Reduce Motion the pill is"
                  " put there and the lists only fade",
                  all(v["ok"] for v in seen.values()) and len(seen) == 4, json.dumps(seen))
            # UNFOLLOW FROM YOUR OWN LISTS (the owner's "A", Nov 15): each row wears their page's Follow
            # button; a tap on Following asks once, over the lists; the row stays, its button saying Follow.
            ROWBTN = r"""() => { const w = document.getElementById('followsSheet');
              const rows = k => [...w.querySelectorAll('[data-list="' + k + '"] > .fo-row')].map(li => {
                const b = li.querySelector(':scope > .fo-btn'), r = b && b.getBoundingClientRect(), s = li.querySelector('.lk-who > span');
                return { handle: (li.querySelector('.fo-handle') || {}).textContent || null, line: s ? s.textContent.replace(/\s+/g, ' ').trim() : null,
                         on: b ? b.classList.contains('is-following') : null, to: b ? b.getAttribute('data-follow') : null,
                         size: r ? [Math.round(r.width), Math.round(r.height)] : null }; });
              const c = document.querySelector('[data-follow-counts]');
              return { followers: rows('followers'), following: rows('following'),
                       counts: c ? c.innerText.replace(/\s+/g, ' ').trim() : null,
                       lists: w.classList.contains('is-open'), un: (document.getElementById('unfollowSheet') || {classList: {contains: () => false}}).classList.contains('is-open'),
                       title: (document.getElementById('unfollowTitle') || {}).textContent || null,
                       inert: document.getElementById('main').hasAttribute('inert') }; }"""
            go(pg, "/@pia")
            pg.locator("[data-follows-open=followers]").tap()
            pg.wait_for_timeout(800)
            r0 = pg.evaluate(ROWBTN)
            fo_ok = [(r["handle"], r["on"]) for r in r0["followers"]] == [("@sol", False), ("@rik", True), ("@qua", False)]
            fg_ok = [(r["handle"], r["on"]) for r in r0["following"]] == [("@rik", True)]
            check("each row of your lists wears their page's Follow button, 44px or more: Following on whom you follow,"
                  " Follow on a follower you don't follow back; the when beside the @handle ('@sol · now')",
                  fo_ok and fg_ok and all(r["size"] and r["size"][1] >= 44 and r["size"][0] >= 44 for r in r0["followers"] + r0["following"])
                  and all(r["to"] == f"/{r['handle']}/follow" for r in r0["followers"] + r0["following"])
                  and r0["followers"][0]["line"] == "@sol · now",
                  json.dumps({k: r0[k] for k in ("followers", "following")}))
            pg.locator("#followsSheet .fo-seg button[data-tab=following]").tap()
            pg.wait_for_timeout(700)
            pg.locator("#followsSheet [data-list=following] > .fo-row > .fo-btn").first.tap()
            pg.wait_for_timeout(800)
            asked = pg.evaluate(ROWBTN)
            pg.locator("#unfollowSheet [data-unfollow]").tap()
            # Read once the site has answered and the counts have faded back, not after a fixed 1.3 s: on a slow
            # runner (main's postgresql lane, Dec 18) the answer came later and this read the counts before it.
            # A page whose counts never change still waits out the 10 s and goes red below.
            try:
                pg.wait_for_function("() => { const c = document.querySelector('[data-follow-counts]');"
                                     " return !!c && !c.classList.contains('is-out')"
                                     " && c.innerText.replace(/\\s+/g, ' ').trim() === '3 followers'; }", timeout=10000)
            except Exception:
                pass                          # read below: red, not a crash
            pg.wait_for_timeout(300)
            after = pg.evaluate(ROWBTN)
            ended = [r for r in follows_of("pia") if r[1] == "rik"]
            pg.keyboard.press("Escape")       # nothing over the lists now: Esc closes them
            pg.wait_for_timeout(600)
            gone = pg.evaluate(ROWBTN)
            check("a tap on Following asks \"Unfollow Rik?\" over the lists, both up; Unfollow ends the follow (kept, its"
                  " end said), and the lists stay up, the row too, its button saying Follow, and so does Rik's row in"
                  " Followers (one person, one state); the page behind out of reach until the lists go",
                  asked["un"] and asked["lists"] and (asked["title"] or "").replace("\u00a0", " ") == "Unfollow Rik?"
                  and ended and ended[-1][3] is not None and not after["un"] and after["lists"] and after["inert"]
                  and [(r["handle"], r["on"]) for r in after["following"]] == [("@rik", False)]
                  and not gone["lists"] and not gone["inert"]
                  and [(r["handle"], r["on"]) for r in after["followers"]][1] == ("@rik", False),
                  json.dumps({"asked": {k: asked[k] for k in ("un", "lists", "title")}, "ended": bool(ended and ended[-1][3]),
                              "after": {k: after[k] for k in ("un", "lists", "inert", "following")}, "gone": {k: gone[k] for k in ("lists", "inert")}}))
            check("your page's counts change with the tap, your own (Pia follows nobody now: her following count goes, as"
                  " the page draws a zero), never Rik's",
                  after["counts"] == "3 followers", f"before {r0['counts']!r}, after {after['counts']!r}")
            pg.locator("[data-follows-open=followers]").tap()
            pg.wait_for_timeout(800)
            pg.locator("#followsSheet [data-list=followers] > .fo-row > .fo-btn").nth(1).tap()   # Rik's: Follow, at once
            pg.wait_for_timeout(1300)
            back = pg.evaluate(ROWBTN)
            pg.locator("#followsSheet .fo-seg button[data-tab=following]").tap()
            pg.wait_for_timeout(500)
            pg.locator("#followsSheet [data-list=following] > .fo-row > .fo-btn").first.tap()
            pg.wait_for_timeout(800)
            pg.keyboard.press("Escape")       # the ask over the lists: Esc takes the ask alone
            pg.wait_for_timeout(700)
            esc = pg.evaluate(ROWBTN)
            check("Follow on a row follows again at once, and your count comes back (\"3 followers · 1 following\"); with"
                  " the ask over the lists, Esc takes the ask alone, the lists staying up",
                  [(r["handle"], r["on"]) for r in back["followers"]][1] == ("@rik", True)
                  and back["counts"] == "3 followers · 1 following" and [r[1] for r in follows_of("pia") if r[3] is None] == ["rik"]
                  and not esc["un"] and esc["lists"] and esc["inert"],
                  json.dumps({"back": back["counts"], "esc": {k: esc[k] for k in ("un", "lists", "inert")}}))
            go(pg, "/@pia")
            pg.locator("[data-follows-open=following]").tap()
            pg.wait_for_timeout(800)
            tap_to(pg, pg.locator("#followsSheet [data-list=following] .lk-row").first)
            landed = urllib.parse.urlparse(pg.url).path
            check("a row's person opens their page", landed == "/@rik", landed)
            go(pg, "/@pia#followers", wait=900)
            at_f = pg.evaluate(LISTS)
            go(pg, "/")
            go(pg, "/@pia#following", wait=900)
            at_g = pg.evaluate(LISTS)
            close_ctx(ctx, pg)
            check("opened at #followers (a follow row in Activity) the sheet rises on Followers; at #following, on"
                  " Following",
                  at_f and at_f["open"] and at_f["pressed"] == "Followers" and at_f["followers"]["shown"]
                  and at_g and at_g["open"] and at_g["pressed"] == "Following" and at_g["following"]["shown"],
                  f"{at_f and (at_f['open'], at_f['pressed'])}; {at_g and (at_g['open'], at_g['pressed'])}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(5, exc)

    # ------------------------------------------------------------------ 6
    if part(6, "kind, never jumpy: the button fades and draws, nothing moves; unfollowing fades; the counts fade; Reduce Motion fades"):
        try:
            tom = someone(b, "tom", "Tom Quin")
            uma = someone(b, "uma", "Uma Roth")
            got, counted = {}, {}
            for scheme in ("light", "dark"):
                for reduced in (False, True):
                    tag = f"{scheme}{' reduced' if reduced else ''}"
                    for look in (1, 2, 3):
                        follow(tom, "uma", False)
                        ctx, pg = browser_as(b, tom, scheme=scheme, reduced=reduced)
                        go(pg, "/@uma", wait=500)
                        pg.evaluate(BFRAMES, [900])
                        pg.evaluate(CFRAMES, [1500])
                        pg.locator(".fo-btn").tap()
                        pg.wait_for_timeout(1700)
                        on_f, con_f = pg.evaluate("() => [window.__ff, window.__cf]")
                        pg.locator(".fo-btn").tap()
                        pg.wait_for_timeout(800)
                        pg.evaluate(BFRAMES, [900])
                        pg.evaluate(CFRAMES, [1500])
                        pg.locator("#unfollowSheet [data-unfollow]").tap()
                        pg.wait_for_timeout(1700)
                        off_f, coff_f = pg.evaluate("() => [window.__ff, window.__cf]")
                        close_ctx(ctx, pg)
                        gap = held(on_f, con_f, off_f, coff_f)
                        if gap <= HELD:
                            break
                        print(f"  ({tag}, look {look}: the browser painted nothing for {gap} ms{', looking again' if look < 3 else ''})")
                    got[tag] = (judge_button(on_f, reduced=reduced, to=True), judge_button(off_f, reduced=reduced, to=False))
                    counted[tag] = (judge_counts(con_f, "New here", "1 follower"), judge_counts(coff_f, "1 follower", "New here"))
            brief = {t: [{k: v for k, v in x.items() if k in ("moved", "fill", "on", "dash", "frames", "arr", "ok")} for x in pair]
                     for t, pair in got.items()}
            check("following, read on every frame (light and dark): nothing moves, not the button and not Share or ⋯;"
                  " the purple fades to the quiet button and the words cross over, no frame doing more than 35% of either;"
                  " the check draws itself in our pen over six frames or more, no frame more than 35% of it",
                  all(got[t][0]["ok"] for t in ("light", "dark")), json.dumps({t: brief[t][0] for t in ("light", "dark")}))
            check("unfollowing fades back the same way, nothing moving and nothing un-drawing while it can be seen",
                  all(got[t][1]["ok"] for t in ("light", "dark")), json.dumps({t: brief[t][1] for t in ("light", "dark")}))
            check("under Reduce Motion it only fades, both ways: the check there at once, nothing drawn, nothing moved",
                  all(got[t][0]["ok"] and got[t][1]["ok"] for t in ("light reduced", "dark reduced")),
                  json.dumps({t: brief[t] for t in ("light reduced", "dark reduced")}))
            check("the counts follow the tap, read on every frame (light and dark): “New here” becomes “1 follower”,"
                  " changed once and only while they can't be seen, fading out and back over three frames or more each"
                  " way, never more than 60% in a frame, nothing beside them moving; unfollowing, back to “New here” the"
                  " same way", all(counted[t][0]["ok"] and counted[t][1]["ok"] for t in ("light", "dark")),
                  json.dumps({t: counted[t] for t in ("light", "dark")}))
            check("under Reduce Motion the counts change the same way, a fade, which moves nothing",
                  all(counted[t][0]["ok"] and counted[t][1]["ok"] for t in ("light reduced", "dark reduced")),
                  json.dumps({t: counted[t] for t in ("light reduced", "dark reduced")}))
            # ON A PHONE LATE WITH A FADE'S FIRST FRAME (main, Jan 2: once, on a busy runner). What fades to be changed is changed once it can't be seen; the net
            # under each fade, for one that never ends, was 260 ms from the tap, and a fade of 140 begun an eighth of a second late was cut off by it.
            make_post(uma, "One to fade.", seed=3)
            follow(tom, "uma", False)
            late = {}
            ctx, pg = browser_as(b, tom, init=LATE)
            for what, page, at in (("a profile's counts", "/@uma", ".fo-btn"), ("a profile's tab", "/@uma", ".prof-tab:not([aria-current])"),
                                   ("a profile's posts", "/@uma", "[data-prof-sort] button[aria-pressed=false]"), ("Home's posts", "/", "[data-home-pill] button[aria-pressed=false]"),
                                   ("the Gallery's tiles", "/explore", "[data-gal-pick] button[aria-pressed=false]")):
                go(pg, page, wait=400)
                pg.locator(at).first.tap()
                pg.wait_for_timeout(1400)
                late[what] = pg.evaluate("() => window.__late")
            close_ctx(ctx, pg)
            check("on a phone late with a fade's first frame, what fades to be changed (a profile's counts, its tabs, its posts' order, Home's posts, the Gallery's tiles) is changed once it can't be seen all the same",
                  all(v and all(o <= 0.02 for _, o in v) for v in late.values()), json.dumps(late))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(6, exc)

    # ------------------------------------------------------------------ 7
    if part(7, "Home's pill: first under the header, the Gallery's own; Everyone, then Following; the pick kept; the switch read on every frame"):
        try:
            vic = someone(b, "vic", "Vic Bell")
            wes = someone(b, "wes", "Wes Cruz")
            xia = someone(b, "xia", "Xia Dunn")
            for i in range(3):
                make_post(wes, f"Section 7, Wes's {i}", seed=70 + i)
                make_post(xia, f"Section 7, Xia's {i}", seed=80 + i)
            ctx, pg = browser_as(b, vic)
            go(pg, "/")
            before = pg.evaluate(PILL, "[data-home-pill]")
            follow(vic, "wes")
            go(pg, "/")
            after = pg.evaluate(PILL, "[data-home-pill]")
            where = pg.evaluate("""() => { const t = document.querySelector('body > .top').getBoundingClientRect(),
              p = document.querySelector('[data-home-pill]').getBoundingClientRect(), f = document.querySelector('[data-feed] > *').getBoundingClientRect();
              return { header: t.bottom, top: p.top, bottom: p.bottom, first: f.top,
                       box: document.querySelectorAll('[data-compose-row], [data-compose-go]').length }; }""")
            check("Home opens on Everyone before you follow anybody, and on Following once you do",
                  before and before["pressed"] == "Everyone" and after and after["pressed"] == "Following",
                  f"{before and before['pressed']} then {after and after['pressed']}")
            check("the pill is the first thing under the header (Home has no box since the owner's \"All yes\", Nov 14), over the posts: the one switch, as the"
                  " Gallery's and the theme's (the owner's \"all yes\", Nov 16: 44px, the second button's tint and line, 12px round, the tint rgba(124, 92, 255, 0.22) under the chosen one, 13px words"
                  " at 600 and the chosen word at 700 (Four Looks' 11 A, Nov 22), the chosen one's ink and the other's), each option 44px to a finger",
                  after and where["box"] == 0 and 0 <= where["top"] - where["header"] <= 24 and where["bottom"] < where["first"]
                  and after["h"] == 44 and after["bg"] == BTN2["light"] and after["line"] == after["token"] != "rgba(0, 0, 0, 0)"
                  and after["radius"] == "12px" and after["tint"] == TINT and after["tintOp"] == 1 and after["under"]
                  and [x["words"] for x in after["buttons"]] == ["Following", "Everyone", "Moving"]
                  and all(x["size"] == "13px" and x["weight"] == ("700" if x["words"] == after["pressed"] else "600")
                          and x["reach"] and x["w"] >= 44 for x in after["buttons"])
                  and after["buttons"][0]["color"] == PILL_ON["light"]
                  and after["buttons"][1]["color"] == after["buttons"][2]["color"] == PILL_OFF["light"],
                  json.dumps({"where": where, "pill": after}))
            pg.locator("[data-home-pill] button[data-show=everyone]").tap()
            pg.wait_for_timeout(1200)
            kept = db("select home_feed from social_people where handle_key = 'vic'")
            showing = pg.evaluate(FEED)
            dctx, dpg = browser_as(b, vic, screen="desk")
            go(dpg, "/")
            there = dpg.evaluate(PILL, "[data-home-pill]")
            close_ctx(dctx, dpg)
            pg.locator("[data-home-pill] button[data-show=following]").tap()
            pg.wait_for_timeout(1200)
            kept2 = db("select home_feed from social_people where handle_key = 'vic'")
            close_ctx(ctx, pg)
            check("your pick is kept for the account: a tap on Everyone shows everyone's and keeps it, so another device"
                  " (a desk) opens Home on Everyone; a tap on Following keeps that",
                  kept == [("everyone",)] and there and there["pressed"] == "Everyone" and "caught" not in (showing or [])
                  and kept2 == [("following",)],
                  f"kept {kept} then {kept2}; the desk's {there and there['pressed']}; shown {showing and showing[:3]}")
            ctx, pg = browser_as(b, vic)
            go(pg, "/")
            before_sw = pg.evaluate(FEED)
            pg.route("**/home/more?show=*", lambda r: r.abort())
            pg.locator("[data-home-pill] button[data-show=everyone]").tap()
            pg.wait_for_timeout(1200)
            back = pg.evaluate(PILL, "[data-home-pill]")
            seen_sw = pg.evaluate("() => +getComputedStyle(document.querySelector('[data-feed-swap]')).opacity")
            said = pg.evaluate(said_where.WORDS)   # the page's own line in view, else the toast (harness/said.py)
            after_sw = pg.evaluate(FEED)
            close_ctx(ctx, pg)
            check("a switch that cannot reach the site puts the pill back on what the posts show, brings the posts back"
                  " into view, unchanged, and says why, kindly",
                  back and back["pressed"] == "Following" and seen_sw == 1 and after_sw == before_sw
                  and said == "That didn’t reach us. Check your connection and try again.",
                  f"pill {back and back['pressed']}; posts at {seen_sw}, same {after_sw == before_sw}; said {said!r}")
            got = {}
            for scheme in ("light", "dark"):
                for reduced in (False, True):
                    tag = f"{scheme}{' reduced' if reduced else ''}"
                    at = []

                    def switch():
                        pick(vic, "following")
                        ctx, pg = browser_as(b, vic, scheme=scheme, reduced=reduced)
                        go(pg, "/", wait=600)
                        # Scrolled down to the pill: its top 12px under the window's (the pill is the first thing under the
                        # header since Home's box went, Nov 14, so 160px under it, as before, is no scroll at all).
                        at.append(pg.evaluate("() => { const p = document.querySelector('[data-home-pill]'); const y = Math.max(0, p.getBoundingClientRect().top + scrollY - 12); scrollTo(0, y); return scrollY; }"))
                        pg.wait_for_timeout(300)
                        pg.evaluate(PFRAMES, [1500])
                        pg.locator("[data-home-pill] button[data-show=everyone]").tap()
                        pg.wait_for_timeout(1900)
                        fs = pg.evaluate("() => window.__pf")
                        close_ctx(ctx, pg)
                        return fs
                    got[tag] = dict(judge_pill(looked(switch, tag), reduced=reduced), at=at[-1])
            check("the switch, read on every frame from the tap (light and dark, the page scrolled down to the pill): the"
                  " pill glides (eight frames or more, none more than 30% of the way) and starts before the posts change;"
                  " the posts fade (none more than 35%), change only while they can't be seen (0.05 or less), and fade"
                  " back; the page doesn't scroll",
                  all(got[t]["ok"] and got[t]["at"] > 0 for t in ("light", "dark")),
                  json.dumps({t: got[t] for t in ("light", "dark")}))
            check("under Reduce Motion the pill is put there, as the site's pills are, and the posts only fade, changing"
                  " while unseen; the page doesn't scroll",
                  all(got[t]["ok"] for t in ("light reduced", "dark reduced")),
                  json.dumps({t: got[t] for t in ("light reduced", "dark reduced")}))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(7, exc)

    # ------------------------------------------------------------------ 8
    if part(8, "Following never runs out: yours and theirs, newest first; caught up; Fresh from everyone; Load more; nobody yet"):
        try:
            yan = someone(b, "yan", "Yan Egan")
            zed = someone(b, "zed", "Zed Ford")
            abe = someone(b, "abe", "Abe Gold")
            cas = someone(b, "cas", "Cas Hale")
            seq, drawn8 = [], []
            for who, kind, i in ((cas, "p", 0), (zed, "p", 0), (abe, "p", 0), (cas, "s", 0), (zed, "s", 0), (yan, "p", 0),
                                 (cas, "p", 1), (zed, "p", 1)):
                if kind == "p":
                    seq.append((who.handle, "p:" + (make_post(who, f"Section 8, {who.handle}'s {i}", seed=90 + i) or "")))
                else:
                    # A drawing shown in the gallery from the Pad, outside a post:
                    # on nobody's Home since the map's step 3 (Home is posts only).
                    drawn8.append(make_drawing(who, f"Section 8, {who.handle}'s drawing", seed=95 + i))
                time.sleep(0.03)
            SKRIBLS = "() => [...document.querySelectorAll('[data-feed] .post-card')].map(c => c.getAttribute('data-skribl'))"
            follow(yan, "zed")
            follow(yan, "abe")
            ctx, pg = browser_as(b, yan)
            go(pg, "/", wait=600)
            feed8 = pg.evaluate(FEED)
            sk8 = pg.evaluate(SKRIBLS)
            ex8 = pg.evaluate(EXTRAS)
            newest = list(reversed(seq))
            circle = [k for h, k in newest if h in ("yan", "zed", "abe")]
            rest = [k for h, k in newest if h == "cas"]
            mine = [x for x in (feed8 or []) if x in circle]
            check("Following is the people you follow and you, their posts, newest first, nothing else before the line:"
                  " their drawings shown outside a post are not on it (Home is posts only)",
                  feed8 and feed8[:len(circle)] == circle and mine == circle and all(drawn8)
                  and not (set(drawn8) & set(sk8 or [])),
                  f"got {feed8}; want {circle} then {rest}; drawings on it {sorted(set(drawn8) & set(sk8 or []))}")
            check("then Blooby and 'You’re caught up with the people you follow.', then 'Fresh from"
                  " everyone' (a heading) and everybody else's, newest first, nothing twice",
                  feed8 and feed8[len(circle):len(circle) + 2] == ["caught", "fresh"]
                  and [x for x in feed8[len(circle) + 2:] if x.startswith("p:")][:len(rest)] == rest
                  and len(feed8) == len(set(feed8)) and ex8["caught"] == "You’re caught up with the people you follow."
                  and ex8["him"] and ex8["fresh"] == ["H2", "Fresh from everyone"],
                  f"{feed8}; {ex8}")
            pg.locator("[data-home-pill] button[data-show=everyone]").tap()
            pg.wait_for_timeout(1300)
            every = pg.evaluate(FEED)
            sk_every = pg.evaluate(SKRIBLS)
            check("Everyone is everyone's posts, newest first, as Home was, none of the drawings shown outside a post",
                  every and [x for x in every if x in circle + rest] == [k for _, k in newest] and "caught" not in every
                  and all(drawn8) and not (set(drawn8) & set(sk_every or [])),
                  f"{every}; drawings on it {sorted(set(drawn8) & set(sk_every or []))}")
            pick(yan, "following")
            for i in range(21):
                make_post(zed, f"Section 8, Zed's page {i}", seed=200 + i)
            go(pg, "/", wait=600)
            first_page = pg.evaluate(FEED)
            cursor = pg.evaluate(EXTRAS)["more"]
            walked = walk(pg, 4)
            cut = walked.index("caught") if "caught" in walked else -1
            check("Load more carries on: a first page of twenty of theirs (its cursor Following's own), then the rest of"
                  " theirs, then the line and everybody else's, nothing twice and nothing missed",
                  len([x for x in first_page if x.startswith("p:")]) == 20 and "caught" not in first_page
                  and (cursor or "").startswith("f.") and cut > 20 and walked[cut + 1] == "fresh"
                  and all(x in walked[cut:] for x in rest) and all(x in walked[:cut] for x in circle)
                  and len(walked) == len(set(walked)),
                  f"first {len(first_page)} (cursor {cursor and cursor[:2]}); walked {len(walked)}, line at {cut}; {walked[cut - 1:cut + 4] if cut > 0 else walked[-4:]}")
            db_write("update social_people set taken_down_at = datetime('now') where handle_key = 'abe'")
            go(pg, "/", wait=500)
            down = walk(pg, 4)
            db_write("update social_people set taken_down_at = null where handle_key = 'abe'")
            close_ctx(ctx, pg)
            abes = [k for h, k in seq if h == "abe"]
            dcut = down.index("caught") if "caught" in down else len(down)
            check("somebody taken down is in nobody's Following: all of Following walked, theirs there before and not"
                  " after, everybody else's still there",
                  abes and all(a in walked[:cut] for a in abes) and not any(a in down for a in abes)
                  and all(x in down[:dcut] for x in circle if x not in abes),
                  f"{abes}: before {[a in walked[:cut] for a in abes]}, after {[a in down for a in abes]};"
                  f" the rest kept {all(x in down[:dcut] for x in circle if x not in abes)}")
            # Following's own cursor, outliving the follows (they stopped following
            # everybody in another tab, then pressed Load more): everyone's carries
            # on, the kind card not again.
            follow(yan, "zed", False)
            follow(yan, "abe", False)
            yc = yan.client()
            st_c, page_c = yc.get("/home/more?before=" + urllib.parse.quote(cursor or ""))
            try:
                got_c = json.loads(page_c)
            except ValueError:
                got_c = {}
            follow(yan, "zed")
            follow(yan, "abe")
            check("a Following page asked for after its follows have gone carries on with everyone's, without the kind"
                  " card again",
                  st_c == 200 and "post-card" in (got_c.get("html") or "") and "fo-none" not in (got_c.get("html") or ""),
                  f"{st_c}; cards {(got_c.get('html') or '').count('post-card')}, card again {'fo-none' in (got_c.get('html') or '')}")
            dan = someone(b, "dan", "Dan Ivey")
            dp = make_post(dan, "Section 8, Dan's first")
            pick(dan, "following")
            ctx, pg = browser_as(b, dan)
            go(pg, "/", wait=600)
            lone = pg.evaluate(FEED)
            ex_l = pg.evaluate(EXTRAS)
            pill_l = pg.evaluate(PILL, "[data-home-pill]")
            close_ctx(ctx, pg)
            check("somebody who follows nobody and is on Following sees a kind card, 'You’re not following anyone yet',"
                  " how, and Look around (to Explore), then Fresh from everyone and everyone's, their own among them",
                  lone and lone[:2] == ["none", "fresh"] and ("p:" + (dp or "")) in lone and pill_l["pressed"] == "Following"
                  and ex_l["none"] == {"title": "You’re not following anyone yet",
                                       "words": "Tap Follow on someone’s page, and their new posts show up here first. Until then, here’s everyone’s.",
                                       "btn": "Look around", "href": "/explore"},
                  f"{lone and lone[:4]}; {ex_l['none']}")
            # THEIR REPOSTS TOO (the reposts mock, the owner's "All yes", Nov 14): a
            # repost by somebody you follow is on Following, the original's own
            # card with "Zed Ford reposted" at its top, before the line; Everyone
            # is posts only, the post there as its own, no line.
            cp = make_post(cas, "Section 8, Cas's, which Zed reposts", seed=230)
            zc = zed.client()
            zc.get(f"/p/{cp}")
            st_r, _ = zc.post_json(f"/p/{cp}/repost", {"reposted": True})
            BY = """(post) => { let part = 'following'; const out = [];
              [...document.querySelector('[data-feed]').children].forEach(c => {
                if (c.classList.contains('fo-caught')) part = 'fresh';
                else if (c.classList.contains('post-card') && c.getAttribute('data-post') === post) {
                  const by = c.querySelector(':scope > .rp-by');
                  out.push([part, by ? by.textContent.trim() : null, c.getAttribute('data-handle')]); } });
              return out; }"""
            ctx, pg = browser_as(b, yan)
            go(pg, "/", wait=600)
            on_f = pg.evaluate(BY, cp)
            pg.locator("[data-home-pill] button[data-show=everyone]").tap()
            pg.wait_for_timeout(1300)
            on_e = pg.evaluate(BY, cp)
            close_ctx(ctx, pg)
            pick(yan, "following")
            check("a repost by somebody you follow is on Following, once, the original's own card (Cas's) with \"Zed"
                  " Ford reposted\" at its top, before the line; Everyone is posts only (Cas's post as hers, no line)",
                  st_r == 200 and on_f == [["following", "Zed Ford reposted", "cas"]] and on_e == [["following", None, "cas"]],
                  json.dumps([on_f, on_e]))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(8, exc)

    # ------------------------------------------------------------------ 9
    if part(9, "Activity: who followed you, grouped since you last looked; a day a row under Earlier; never the bell's dot"):
        try:
            ivo = someone(b, "ivo", "Ivo Jung")
            jai = someone(b, "jai", "Jai Kerr")
            kat = someone(b, "kat", "Kat Lowe")
            lev = someone(b, "lev", "Lev Marr")
            give_face(jai, 91)
            give_face(lev, 93)
            ip = make_post(ivo, "Section 9, Ivo's")
            for who in (jai, kat, lev):
                follow(who, "ivo")
                time.sleep(0.03)
            ctx, pg = browser_as(b, ivo)
            go(pg, "/")
            bell = pg.evaluate(DOT, ".top-bell")
            go(pg, "/activity")
            first = pg.evaluate(ROWS)
            row = next((r for sec in first for r in sec["rows"] if r["follow"]), None)
            check("a follow is a row like a like's, under New: 'Lev and 2 others followed you', the newest face in front,"
                  " wearing a small Follow (the action's purple, a white plus in our pen, painted), no picture; several"
                  " open who follows you (your own page, #followers)",
                  first and first[0]["sec"] == "New" and row and row["say"] == "Lev and 2 others followed you"
                  and row["isNew"] and row["faces"] == 2 and row["disc"] and row["disc"]["painted"] and row["disc"]["pen"]
                  and row["disc"]["bg"] == FILL and row["disc"]["plus"] == WHITE and row["disc"]["w"] == 18
                  and row["pic"] == "hidden" and row["href"] == "/@ivo#followers",
                  json.dumps(first))
            check("follows never light the bell's dot: three new follows, and the bell is quiet",
                  bell is False, f"dot {bell}")
            mia = someone(b, "mia", "Mia Nash")
            follow(mia, "ivo")
            go(pg, "/activity")
            one = pg.evaluate(ROWS)
            nel = someone(b, "nel", "Nel Ortiz")
            ole = someone(b, "ole", "Ole Pratt")
            follow(nel, "ivo")
            time.sleep(0.03)
            follow(ole, "ivo")
            go(pg, "/activity")
            two = pg.evaluate(ROWS)
            one_new = [r for sec in one if sec["sec"] == "New" for r in sec["rows"]]
            two_new = [r for sec in two if sec["sec"] == "New" for r in sec["rows"]]
            check("since you last looked: one follow says one name and opens their page ('Mia followed you', to @mia);"
                  " two say both ('Ole and Nel followed you'); what you saw before sits under Earlier",
                  [(r["say"], r["href"]) for r in one_new] == [("Mia followed you", "/@mia")]
                  and [r["say"] for r in two_new] == ["Ole and Nel followed you"]
                  and any(sec["sec"] == "Earlier" for sec in two),
                  f"one {[(r['say'], r['href']) for r in one_new]}; two {[r['say'] for r in two_new]}")
            ago = lambda h: (datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=h)).strftime("%Y-%m-%d %H:%M:%S.%f")
            for h, hours in (("jai", 2), ("kat", 20), ("lev", 72), ("mia", 100), ("nel", 101), ("ole", 101.5)):
                db_write("update social_follows set created_at = ? where follower_id = (select id from social_people"
                         " where handle_key = ?) and followed_id = (select id from social_people where handle_key = 'ivo')",
                         (ago(hours), h))
            go(pg, "/activity")
            earlier = [r["say"] for sec in pg.evaluate(ROWS) if sec["sec"] == "Earlier" for r in sec["rows"] if r["follow"]]
            check("under Earlier a day's follows stay one row (those within a day of the newest of them), newest first:"
                  " 'Jai and Kat', 'Lev', 'Mia and 2 others'",
                  earlier == ["Jai and Kat followed you", "Lev followed you", "Mia and 2 others followed you"], f"{earlier}")
            follow(lev, "ivo", False)
            follow(lev, "ivo")
            follow(nel, "ivo", False)
            db_write("update social_people set taken_down_at = datetime('now') where handle_key = 'kat'")
            go(pg, "/activity")
            after = pg.evaluate(ROWS)
            db_write("update social_people set taken_down_at = null where handle_key = 'kat'")
            new_after = [r["say"] for sec in after if sec["sec"] == "New" for r in sec["rows"] if r["follow"]]
            all_after = [r["say"] for sec in after for r in sec["rows"] if r["follow"]]
            check("following again is never new twice (Lev's row stays under Earlier, at its first time); a follow taken"
                  " back has no row (Nel), and nobody hidden is in one (Kat, taken down)",
                  new_after == [] and all_after == ["Jai followed you", "Lev followed you", "Mia and Ole followed you"],
                  f"new {new_after}; all {all_after}")
            jay = make_post(jai, "Section 9, Jai's, a comment to come")
            del jay
            cm = jai.client()
            cm.get(f"/p/{ip}")
            cst, _ = cm.post_json(f"/p/{ip}/comments", {"words": "Love this one."})
            go(pg, "/")
            lit = pg.evaluate(DOT, ".top-bell")
            check("...while a comment, as before, does light it (the bell can say something new)",
                  cst in (200, 201) and lit is True, f"comment {cst}; dot {lit}")
            go(pg, "/activity")
            tap_to(pg, pg.locator("a.act-row[href='/@ivo#followers']").first)
            pg.wait_for_timeout(900)
            landed = (urllib.parse.urlparse(pg.url).path, pg.evaluate(LISTS))
            go(pg, "/activity")
            tap_to(pg, pg.locator("a.act-row[href='/@lev']").first)
            one_to = urllib.parse.urlparse(pg.url).path
            sub = None
            go(pg, "/activity")
            dctx, dpg = browser_as(b, ivo, screen="desk")
            go(dpg, "/activity")
            sub = dpg.evaluate("() => (document.querySelector('.act-head .page-sub') || {}).textContent || null")
            close_ctx(dctx, dpg)
            close_ctx(ctx, pg)
            check("a row for several lands on your own page with who follows you open, on Followers; a row for one,"
                  " on their page",
                  landed[0] == "/@ivo" and landed[1] and landed[1]["open"] and landed[1]["pressed"] == "Followers"
                  and one_to == "/@lev",
                  f"several to {landed[0]} open {landed[1] and (landed[1]['open'], landed[1]['pressed'])}; one to {one_to}")
            quiet = someone(b, "ray", "Ray Quist")
            qctx, qpg = browser_as(b, quiet, screen="desk")
            go(qpg, "/activity")
            empty = qpg.evaluate("() => (document.querySelector('.act-empty-words') || {}).textContent || null")
            close_ctx(qctx, qpg)
            # (Since reposts, the reposts mock, Nov 14, the same lines say reposts too, and
            # since mentions, the mentions mock, Nov 15, mentions.)
            check("Activity's words say follows (and, since Nov 19, draw-backs): 'Who followed you, liked or reposted your"
                  " posts, said something on them or drew back on them, and who replied to you or mentioned you.', and with"
                  " nothing yet 'When someone follows you, likes or reposts your post, says something on it, draws back on"
                  " it, replies to you or mentions you, you’ll see it here.'",
                  sub == "Who followed you, liked or reposted your posts, said something on them or drew back on them, and who replied to you or mentioned you."
                  and empty == "When someone follows you, likes or reposts your post, says something on it, draws back on it, replies to you or mentions you, you’ll see it here.",
                  f"{sub!r}; {empty!r}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(9, exc)

    # ------------------------------------------------------------------ 10
    if part(10, "signed out: Follow raises the sheet that says how; Not now; Sign in comes back, nothing pressed"):
        try:
            sia = someone(b, "sia", "Sia Rowe")
            tal = someone(b, "tal", "Tal Shaw")
            ctx, pg = browser_as(b, None)
            go(pg, "/@sia")
            pg.locator(".fo-btn").tap()
            pg.wait_for_timeout(700)
            o = pg.evaluate(SHEET, "followOutSheet")
            check("signed out, a tap on Follow raises the small sheet the heart uses, in a sheet's paper: 'Follow Sia?',"
                  " 'Sign in, and Sia’s new posts show first on your Home.', Not now and Sign in (the action)",
                  o and o["open"] and o["role"] == "dialog" and o["paper"] == SHEET_PAPER["light"] and o["title"] == "Follow Sia?"
                  and o["lede"] == "Sign in, and Sia’s new posts show first on your Home."
                  and [a[:2] for a in o["acts"]] == [["Not now", False], ["Sign in", True]],
                  json.dumps(o))
            pg.locator("#followOutSheet .post-sheet-acts [data-make-close]").tap()
            pg.wait_for_timeout(700)
            o2 = pg.evaluate(SHEET, "followOutSheet")
            back = pg.evaluate("() => !!document.activeElement && document.activeElement.classList.contains('fo-btn')")
            close_ctx(ctx, pg)
            check("Not now puts it away and gives Follow its focus back; Sign in goes to signing in, with this page to come"
                  " back to; nothing is kept",
                  o2 and not o2["open"] and back and o and o["href"] == "/signin?next=/@sia"
                  and follows_of(of="sia") == [],
                  f"open {o2 and o2['open']}; focus {back}; to {o and o['href']}")
            tpg = tal.pg
            tpg.goto(BASE + "/you")
            with tpg.expect_navigation(timeout=15000):
                tpg.click("form[action$='/signout'] button", timeout=5000)
            go(tpg, "/@sia")
            tpg.locator(".fo-btn").tap()
            tpg.wait_for_timeout(700)
            tap_to(tpg, tpg.locator("#followOutSheet .post-sheet-acts a"))
            try:
                with tpg.expect_navigation(timeout=20000):
                    tpg.click("[data-passkey=signin]", timeout=5000)
                ready(tpg)
            except Exception:  # noqa: BLE001 -- not landing is the row's red
                pass
            tpg.wait_for_timeout(1200)
            landed = urllib.parse.urlparse(tpg.url).path
            fb = tpg.evaluate(FBTN)
            check("signed in from there, they land on the same page, where Follow waits: not following, nothing kept for"
                  " them",
                  landed == "/@sia" and fb and not fb["following"] and fb["follow"] == "/@sia/follow"
                  and follows_of("tal") == [],
                  f"landed {landed}; {fb and (fb['following'], fb['follow'])}; kept {follows_of('tal')}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(10, exc)

    # ------------------------------------------------------------------ 11
    if part(11, "blocks: a block ends a follow both ways and keeps it from coming back; lifting it restores nothing"):
        try:
            una = someone(b, "una", "Una Toll")
            van = someone(b, "van", "Van Udo")
            follow(una, "van")
            follow(van, "una")
            both = len(follows_of("una", "van")) + len(follows_of("van", "una"))
            st = block(una, "van")
            gone = follows_of("una", "van") + follows_of("van", "una")
            s1, _ = follow(una, "van")
            s2, _ = follow(van, "una")
            check("a block ends a follow both ways (the rows go), and neither can follow the other while it stands",
                  both == 2 and st == 200 and gone == [] and s1 == 404 and s2 == 404
                  and follows_of("una", "van") + follows_of("van", "una") == [],
                  f"before {both}; block {st}; left {gone}; then {s1}/{s2}")
            ub = unblock(una, "van")
            back = follows_of("una", "van") + follows_of("van", "una")
            ctx, pg = browser_as(b, una)
            go(pg, "/@van")
            fb = pg.evaluate(FBTN)
            close_ctx(ctx, pg)
            check("lifting the block brings no follow back: Follow, not Following, either way",
                  ub == 200 and back == [] and fb and not fb["following"], f"unblock {ub}; rows {back}; {fb and fb['following']}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(11, exc)

    # ------------------------------------------------------------------ 12
    if part(12, "the data: the chain on a populated database; one row a pair, never yourself; the reads; deleting in code"):
        try:
            mdb = os.path.join(TMP, "chain-follows.db")
            # The chain's head before follows (its migration's down_revision).
            BEFORE = "a81c5c4dde3a"

            def chain(*args):
                return subprocess.run([sys.executable, "-m", "alembic", "-c", "social/alembic.ini", *args], cwd=ROOT,
                                      env=dict(os.environ, DATABASE_URL=f"sqlite:///{mdb}"), capture_output=True,
                                      text=True, timeout=180)

            def at(sql, args=()):
                con = sqlite3.connect(mdb)
                try:
                    return con.execute(sql, args).fetchall()
                finally:
                    con.close()

            up1 = chain("upgrade", BEFORE)
            con = sqlite3.connect(mdb)
            then = "2026-11-13 10:00:00"
            for i, h in ((1, "ann"), (2, "bob")):
                con.execute("insert into social_people (id, public_id, handle, handle_key, display_name, user_handle,"
                            " is_admin, session_gen, age_confirmed_at, created_at) values (?, ?, ?, ?, ?, ?, 0, 1, ?, ?)",
                            (i, "site:" + h, h, h, h.title(), bytes([i]) * 32, then, then))
            con.commit()
            con.close()
            up2 = chain("upgrade", "head")
            idx = {r[0]: r[1] for r in at("select name, sql from sqlite_master where type = 'index' and tbl_name = 'social_follows'")}
            cols = [r[1] for r in at("pragma table_info(social_follows)")]
            sql = (at("select sql from sqlite_master where name = 'social_follows'") or [[""]])[0][0] or ""
            people = [r[1] for r in at("pragma table_info(social_people)")]
            check("the site's chain on a database with people in it adds social_follows (who, whom, when first, when it"
                  " ended), its three indexes (the pair unique; whom a person follows and who follows a person, newest"
                  " first) and its CHECK, and Home's pick on the person, touching nothing else",
                  up1.returncode == 0 and up2.returncode == 0
                  and cols == ["id", "follower_id", "followed_id", "created_at", "ended_at"]
                  and set(idx) == {"ix_social_follows_pair", "ix_social_follows_follower_created", "ix_social_follows_followed_created"}
                  and "UNIQUE" in (idx.get("ix_social_follows_pair") or "") and "ck_social_follows_not_self" in sql
                  and "home_feed" in people and at("select count(*) from social_people") == [(2,)],
                  f"up {up1.returncode}/{up2.returncode} {up2.stderr.strip().splitlines()[-1:] if up2.returncode else ''};"
                  f" cols {cols}; indexes {sorted(idx)}; people {people[-3:]}")
            con = sqlite3.connect(mdb)
            errs = []
            for vals in ((1, 2), (1, 2), (2, 1), (1, 1)):
                try:
                    con.execute("insert into social_follows (follower_id, followed_id, created_at) values (?, ?, ?)", vals + (then,))
                    errs.append("kept")
                except owndb.IntegrityError as e:
                    errs.append(str(e).split(":")[0])
            con.rollback()
            con.close()
            check("one row a pair (a second is refused, the other way round is its own pair), and nobody follows"
                  " themselves (refused)",
                  errs == ["kept", "UNIQUE constraint failed", "kept", "CHECK constraint failed"], json.dumps(errs))
            down = chain("downgrade", BEFORE)
            gone = at("select name from sqlite_master where tbl_name = 'social_follows'")
            people2 = [r[1] for r in at("pragma table_info(social_people)")]
            check("taken back down, the chain drops the table, its indexes and Home's pick, every person kept",
                  down.returncode == 0 and gone == [] and "home_feed" not in people2
                  and at("select handle from social_people order by id") == [("ann",), ("bob",)],
                  f"down {down.returncode} {down.stderr.strip().splitlines()[-1:] if down.returncode else ''}; left {gone}")
            wyn = someone(b, "wyn", "Wyn Yale")
            xan = someone(b, "xan", "Xan Zorn")
            yul = someone(b, "yul", "Yul Abel")
            someone(b, "zia", "Zia Bond")
            for who in (xan, yul):
                follow(wyn, who.handle)
                follow(who, "wyn")
            make_post(xan, "Section 12, Xan's")
            make_post(yul, "Section 12, Yul's")
            make_post(wyn, "Section 12, Wyn's")
            copy = os.path.join(TMP, "probe12.db")
            src = OWN.connect()
            dst = sqlite3.connect(copy)
            src.backup(dst)
            src.close()
            dst.close()
            home_as = "; ".join(f"{c['name']}={c['value']}" for c in wyn.ctx.cookies(BASE))
            probe = subprocess.run([sys.executable, "-c", PROBE, "wyn", "xan", home_as, "zia"], cwd=ROOT, capture_output=True,
                                   text=True, timeout=180,
                                   env=dict(ENV, DATABASE_URL=f"sqlite:///{copy}", SKRIBL_SQLITE_FOREIGN_KEYS="0"))
            try:
                out = json.loads(probe.stdout.strip().splitlines()[-1])
            except Exception:  # noqa: BLE001
                out = {"err": (probe.stderr or probe.stdout)[-600:]}
            plans = out.get("plans") or {}
            flat = [x for v in plans.values() for x in v]
            check("the reads, as the code sends them, are searches on their own indexes (SQLite's own plan): who follows"
                  " you and how many by whom, newest first; whom you follow by who; whether you follow somebody by the"
                  " pair; Activity's by whom; a profile's counts, for whoever looks, one read, by whom and by who",
                  any("ix_social_follows_followed_created (followed_id=?)" in x for x in plans.get("followers", []))
                  and any("(followed_id=?)" in x and "social_follows" in x for x in plans.get("counts", []))
                  and any("(follower_id=?)" in x and "social_follows" in x for x in plans.get("counts", []))
                  and (out.get("sent") or {}).get("counts") == 1
                  and any("ix_social_follows_follower_created (follower_id=?)" in x for x in plans.get("following", []))
                  and any("(followed_id=?)" in x and "social_follows" in x for x in plans.get("count", []))
                  and any("ix_social_follows_pair (follower_id=? AND followed_id=?)" in x for x in plans.get("is", []))
                  and any("(follower_id=?)" in x for x in plans.get("circle", []))
                  and any("ix_social_follows_followed_created (followed_id=?)" in x for x in plans.get("activity", []))
                  and not any(x.startswith("SCAN social_follows") for x in flat)
                  and not any("TEMP B-TREE" in x for k in ("followers", "following", "activity") for x in plans.get(k, [])),
                  json.dumps(plans or out.get("err"))[:700])
            h1, h2 = out.get("home1") or {}, out.get("home2") or {}
            check("Home's Following is one read of posts (the people you follow as a subquery, on the posts' own"
                  " indexes) and no read a card: ten more cards on the page, the same number of reads",
                  h1.get("caught") and h2.get("caught") and (h2.get("cards") or 0) >= (h1.get("cards") or 0) + 10
                  and h1.get("reads") == h2.get("reads") and h1.get("posts_plan")
                  and not any(x.startswith("SCAN social_posts") and "INDEX" not in x for x in h1.get("posts_plan") or [])
                  and any("social_follows" in x for x in h1.get("posts_plan") or []),
                  json.dumps({"home1": h1, "home2": h2, "err": out.get("err")})[:700])
            check("deleting an account takes its follows both ways, in code: with SQLite's cascade off, none is left",
                  out.get("fk") == 0 and out.get("deleted") and out["deleted"][0] == 4 and out["deleted"][1] == 0,
                  json.dumps({k: out.get(k) for k in ("fk", "deleted", "err")}))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(12, exc)

    # ------------------------------------------------------------------ 13
    if part(13, "words and marks: every new screen, phone and desk, light and dark"):
        try:
            ada = someone(b, "ada", "Ada Bloom")
            bex = someone(b, "bex", "Bex Crane")
            cid = someone(b, "cid", "Cid Dove")
            dot = someone(b, "dot", "Dot Ellis")
            for who in (ada, bex, cid):
                give_face(who, 130 + len(who.handle) + ord(who.handle[1]))
            make_post(bex, "Section 13, Bex's")
            make_post(cid, "Section 13, Cid's")
            make_post(dot, "Section 13, Dot's")
            follow(ada, "bex")
            follow(bex, "ada")
            follow(cid, "ada")
            pick(dot, "following")
            lows, smalls, fields, marks, inks, read = [], [], [], [], [], 0
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    tag = f"{screen}/{scheme}"
                    got = []
                    follow(ada, "cid", False)
                    ctx, pg = browser_as(b, ada, screen=screen, scheme=scheme)
                    go(pg, "/@cid")
                    got.append(("somebody's page", pg.evaluate(READ)))
                    marks += [(tag, "Follow", m) for m in pg.evaluate(MARKS)]
                    tap_follow(pg, after=900)
                    got.append(("Following", pg.evaluate(READ)))
                    marks += [(tag, "Following", m) for m in pg.evaluate(MARKS)]
                    press(pg, ".fo-btn")
                    pg.wait_for_timeout(800)
                    got.append(("the unfollow sheet", pg.evaluate(READ, "#unfollowSheet")))
                    go(pg, "/@ada")
                    got.append(("your own page", pg.evaluate(READ)))
                    press(pg, "[data-follows-open=followers]")
                    pg.wait_for_timeout(800)
                    got.append(("the lists, Followers", pg.evaluate(READ, "#followsSheet")))
                    inks.append((tag, "the lists' pill", pg.evaluate(PILL_INK, "#followsSheet .fo-seg")))
                    press(pg, "#followsSheet .fo-seg button[data-tab=following]")
                    pg.wait_for_timeout(800)
                    got.append(("the lists, Following", pg.evaluate(READ, "#followsSheet")))
                    go(pg, "/", wait=600)
                    got.append(("Home on Following", pg.evaluate(READ)))
                    inks.append((tag, "Home's pill", pg.evaluate(PILL_INK, "[data-home-pill]")))
                    pg.evaluate("() => { const c = document.querySelector('.fo-caught'); if (c) scrollTo(0, c.getBoundingClientRect().top + scrollY - innerHeight / 2); }")
                    pg.wait_for_timeout(400)
                    got.append(("Home, caught up", pg.evaluate(READ)))
                    marks += [(tag, "caught up", m) for m in pg.evaluate(MARKS)]
                    db_write("update social_people set activity_seen_at = null where handle_key = 'ada'")
                    go(pg, "/activity")
                    got.append(("Activity", pg.evaluate(READ)))
                    marks += [(tag, "Activity", m) for m in pg.evaluate(MARKS)]
                    close_ctx(ctx, pg)
                    ctx, pg = browser_as(b, dot, screen=screen, scheme=scheme)
                    go(pg, "/", wait=600)
                    got.append(("Home, following nobody", pg.evaluate(READ)))
                    close_ctx(ctx, pg)
                    ctx, pg = browser_as(b, None, screen=screen, scheme=scheme)
                    go(pg, "/@cid")
                    press(pg, ".fo-btn")
                    pg.wait_for_timeout(800)
                    got.append(("the signed-out sheet", pg.evaluate(READ, "#followOutSheet")))
                    close_ctx(ctx, pg)
                    for where, r in got:
                        read += r["read"]
                        lows += [f"{tag} {where}: {x}" for x in r["low"]]
                        smalls += [f"{tag} {where}: {x}" for x in r["small"]]
                        fields += [f"{tag} {where}: {x}" for x in r["fields"]]
                    check(f"every word at 4.5:1 or more on what is painted behind it, {tag}: somebody's page (its counts,"
                          " “New here · 1 following”, Follow, then Following and “1 follower · 1 following”), the"
                          " unfollow sheet, your own page with its counts, the lists (both), Home on"
                          " Following (the pill, caught up, Fresh from everyone), following nobody, Activity with follows,"
                          " the signed-out sheet",
                          all(r["read"] > 0 for _, r in got) and not any(r["low"] for _, r in got),
                          f"read {[(w, r['read'], r['lowest']) for w, r in got]}; low {[x for _, r in got for x in r['low']][:3]}")
            check("every target 44px or more to a finger (a pill's option by its band) and no text field under 16px, on"
                  " all of them", not smalls and not fields, f"small {smalls[:4]}; fields {fields[:3]}")
            kinds = {m["what"] for _, _, m in marks}
            weak = [(t, w, m) for t, w, m in marks if m["k"] < 3]
            check("every new mark at 3:1 or more on what is painted behind it, light and dark: Follow's plus, Following's"
                  " check, Activity's small Follow on the page and its white plus",
                  {"plus", "check", "disc", "disc plus"} <= kinds and not weak,
                  f"under {weak[:3]}; lowest by kind, light and dark: "
                  + json.dumps({k: [min((m["k"] for t, _, m in marks if m["what"] == k and t.endswith(sch)), default=None)
                                    for sch in ("light", "dark")] for k in sorted(kinds)}))
            check("each pill's chosen option on its tint, and the other on the track, at 4.5:1 or more, light and dark",
                  len(inks) == 8 and all(i and not i.get("unread") and i["on"] >= 4.5 and i["off"] >= 4.5 for _, _, i in inks),
                  json.dumps(inks))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(13, exc)

    # ------------------------------------------------------------------ 14
    # ------------------------------------------------------------------ 15
    if part(15, "follow back: when they follow you, their button says Follow back, on their page and your Followers"):
        # FOLLOW BACK (the owner's "all yes" to Talking, mocked, Nov 28; it took back the Nov 13 NEVER). Nothing else
        # says it: Home's cards still carry no button (section 1).
        try:
            fia = someone(b, "fiab", "Fia Back")
            gil = someone(b, "gilb", "Gil Back")
            follow(gil, "fiab")                     # Gil follows Fia; Fia does not follow Gil
            ctx, pg = browser_as(b, fia)
            go(pg, "/@gilb")
            before = pg.evaluate("""() => { const b = document.querySelector('.fo-btn');
              return b && { words: b.querySelector('.fo-off').innerText.trim(), label: b.getAttribute('aria-label') }; }""")
            go(pg, "/@fiab#followers", wait=900)
            row = pg.evaluate("""() => { const b = document.querySelector('.fo-row .fo-btn');
              return b && { words: b.querySelector('.fo-off').innerText.trim(), label: b.getAttribute('aria-label') }; }""")
            go(pg, "/@gilb")
            pg.click(".fo-btn")
            pg.wait_for_timeout(900)
            after = pg.evaluate("() => { const b = document.querySelector('.fo-btn'); return { following: b.classList.contains('is-following'), label: b.getAttribute('aria-label') }; }")
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, gil)
            go(pg, "/@fiab")
            plain = pg.evaluate("() => { const b = document.querySelector('.fo-btn'); return b && b.getAttribute('aria-label'); }")
            close_ctx(ctx, pg)
            check("when they follow you their button says Follow back (named \"Follow back Gil Back\"), on their page and"
                  " on your Followers; tapped, it is Following; to the one who follows, Following as ever",
                  before == {"words": "Follow back", "label": "Follow back Gil Back"}
                  and row == {"words": "Follow back", "label": "Follow back Gil Back"}
                  and after == {"following": True, "label": "Following Gil Back"} and plain == "Following Fia Back",
                  json.dumps({"page": before, "list": row, "after": after, "theirs": plain}))
        except Exception as exc:  # noqa: BLE001
            stopped(15, exc)

    if part(16, "Moving: Home's third, the drawings drawn back on most this week, most first, by the count's own rules;"
                " the pick kept; Flows plays it; nothing comes in above it; it fits a phone in CI's face"):
        try:
            from datetime import datetime as _dt, timedelta as _td
            nia = someone(b, "nia16", "Nia Cole")        # a viewer with nobody blocked
            mia = someone(b, "mia16", "Mia Rowe")        # a viewer who blocks Sam
            una = someone(b, "una16", "Una Hart")        # a viewer who blocks everybody who drew back
            art16 = {h: someone(b, h, n) for h, n in (("ola16", "Ola Berg"), ("pip16", "Pip Shaw"), ("rae16", "Rae Tan"))}
            hands16 = {h: someone(b, h, n) for h, n in (("sam16", "Sam Ray"), ("tia16", "Tia Fox"), ("uma16", "Uma Lee"),
                                                        ("val16", "Val Ng"))}
            p16 = {k: make_post(art16[h], f"Section 16, {k}", seed=s) for k, h, s in
                   (("big", "ola16", 160), ("mid", "pip16", 161), ("tie", "rae16", 162), ("old", "ola16", 163), ("none", "pip16", 164),
                    ("sams", "rae16", 165))}

            def back_on(who, post, seed):
                c = who.client()
                c.get("/")
                st_, j_ = c.post_json("/posts", {"words": "", "payload": drawing(seed=seed), "draw_back": post})
                return j_.get("post") if st_ == 200 and isinstance(j_, dict) else None
            plan16 = {"big": ["sam16", "tia16", "uma16", "val16", "sam16"], "mid": ["sam16", "tia16", "uma16"],
                      "tie": ["tia16", "uma16"], "old": ["sam16", "tia16", "uma16"], "sams": ["sam16"] * 4}
            b16 = {k: [back_on(hands16[h], p16[k], 300 + i) for i, h in enumerate(hs)] for k, hs in plan16.items()}
            ago = lambda days: (_dt.utcnow() - _td(days=days)).strftime("%Y-%m-%d %H:%M:%S.%f")  # noqa: E731
            for pid in b16["old"]:
                db_write("update social_posts set created_at = ? where public_id = ?", (ago(8), pid))
            for pid in b16["mid"]:
                db_write("update social_posts set created_at = ? where public_id = ?", (ago(6.5), pid))
            for pid in b16["sams"]:
                db_write("update social_posts set created_at = ? where public_id = ?", (ago(2), pid))
            check("the instrument: six drawings, answered five, three, two, three (eight days ago) and four times (all"
                  " Sam's), and one not at all", all(p16.values()) and all(all(v) for v in b16.values()),
                  json.dumps({"posts": p16, "backs": {k: len([x for x in v if x]) for k, v in b16.items()}}))
            ORDER = """(html) => { const d = document.createElement('div'); d.innerHTML = html;
              return [...d.querySelectorAll('.post-card')].map(c => c.dataset.post); }"""
            name16 = {v: k for k, v in p16.items()}

            def moving_of(who):
                c = who.client()
                c.get("/")
                st_, j_ = c.get_json("/home/more?show=moving") if hasattr(c, "get_json") else (None, None)
                if st_ is None:
                    st_, text = c._req("GET", "/home/more?show=moving")
                    j_ = json.loads(text) if st_ == 200 else {}
                return j_
            got_n = moving_of(nia)
            ctx, pg = browser_as(b, nia)
            go(pg, "/")
            seen_n = [name16.get(x, "other") for x in pg.evaluate(ORDER, got_n.get("html", ""))]
            close_ctx(ctx, pg)
            check("Moving is the drawings drawn back on most this week, most first: five, four, three, then two; nothing"
                  " with none, and nothing whose draw-backs are older than the week (three, eight days ago); one answered"
                  " six and a half days ago is in; each once; Moving is one page, so it never repeats or skips at a seam",
                  seen_n == ["big", "sams", "mid", "tie"] and got_n.get("show") == "moving" and got_n.get("next") is None,
                  json.dumps({"order": seen_n, "show": got_n.get("show"), "next": got_n.get("next")}))
            st_blk = block(mia, "sam16")
            db_write("update social_posts set drawn_on_hidden_at = ? where public_id = ?", (ago(0), b16["mid"][2]))
            got_m = moving_of(mia)
            ctx, pg = browser_as(b, mia)
            go(pg, "/")
            seen_m = [name16.get(x, "other") for x in pg.evaluate(ORDER, got_m.get("html", ""))]
            close_ctx(ctx, pg)
            got_n2 = moving_of(nia)
            ctx, pg = browser_as(b, nia)
            go(pg, "/")
            seen_n2 = [name16.get(x, "other") for x in pg.evaluate(ORDER, got_n2.get("html", ""))]
            close_ctx(ctx, pg)
            check("counted by the count's own rules: Mia, who blocked Sam, counts nobody across it (the drawing only Sam"
                  " answered is not in her Moving, five becomes three), and a draw-back Pip hid from his drawing counts for"
                  " nobody (three becomes one for Mia, two for Nia): Mia sees five's, two's, three's; Nia five's, four's,"
                  " then a tie of two broken by the newer draw-back",
                  st_blk == 200 and seen_m == ["big", "tie", "mid"] and seen_n2 == ["big", "sams", "tie", "mid"],
                  json.dumps({"mia": seen_m, "nia": seen_n2}))
            # IN THE BROWSER: the pill's third; the quiet line; the pick kept; Home reopens on it; Flows plays it.
            ctx, pg = browser_as(b, nia)
            go(pg, "/")
            pg.locator("[data-home-pill] button[data-show=moving]").tap()
            pg.wait_for_function("() => !document.querySelector('[data-feed-swap]').classList.contains('is-out')"
                                 " && !!document.querySelector('[data-feed] .post-card')", timeout=10000)
            pg.wait_for_timeout(700)
            shown = pg.evaluate("""() => ({ order: [...document.querySelectorAll('[data-feed] .post-card')].map(c => c.dataset.post),
              note: (() => { const n = document.querySelector('[data-moving-note]'); return n && !n.hidden && n.getClientRects().length ? n.textContent.trim() : null; })(),
              noneShown: !document.querySelector('[data-feed-none]').hidden })""")
            kept16 = db("select home_feed from social_people where handle_key = 'nia16'")
            go(pg, "/")
            reopened = pg.evaluate(PILL, "[data-home-pill]")
            go(pg, "/bloobtoob", wait=700)
            # What it says it is playing, as a phone shows it: the chip (Dec 19; the pill before, which a wider screen keeps).
            flows16 = pg.evaluate("() => [((document.querySelector('[data-wt-chip]') || {}).innerText || '').trim(), [...document.querySelectorAll('.wt-slide .post-card')].map(c => c.dataset.post)]")
            top16 = pg.evaluate("() => document.querySelector('[data-feed]') ? document.querySelector('[data-feed]').getAttribute('data-feed-top') : null")
            close_ctx(ctx, pg)
            c16 = nia.client()
            c16.get("/")
            st_new, text_new = c16._req("GET", "/home/new?show=moving&since=")
            new16 = json.loads(text_new) if st_new == 200 else {}
            check("on Home, Moving is the pill's third: a tap shows its drawings in its order, with its one quiet line over"
                  " them (\"What people drew back on most this week.\"), and keeps the pick, so Home opens on Moving",
                  [name16.get(x, "other") for x in shown["order"]] == ["big", "sams", "tie", "mid"]
                  and shown["note"] == "What people drew back on most this week." and not shown["noneShown"]
                  and kept16 == [("moving",)] and reopened and reopened["pressed"] == "Moving",
                  json.dumps({"shown": shown, "kept": kept16, "reopened": reopened and reopened["pressed"]}))
            check("Flows plays Moving, its chip saying so, in Moving's order; nothing comes in above Moving (it is an order,"
                  " not a stream: no \"new drawings\")",
                  flows16[0] == "Moving" and [name16.get(x, "other") for x in flows16[1][:4]] == ["big", "sams", "tie", "mid"]
                  and st_new == 200 and new16.get("n") == 0,
                  json.dumps({"flows": [flows16[0], [name16.get(x, "other") for x in flows16[1][:4]]], "new": [st_new, new16.get("n")]}))
            for h in hands16:
                block(una, h)
            pick(una, "moving")
            ctx, pg = browser_as(b, una)
            go(pg, "/")
            empty16 = pg.evaluate("""() => ({ cards: document.querySelectorAll('[data-feed] .post-card').length,
              none: (() => { const n = document.querySelector('[data-feed-none]'); return n && !n.hidden ? n.textContent.trim() : null; })(),
              note: !document.querySelector('[data-moving-note]').hidden })""")
            close_ctx(ctx, pg)
            check("an empty Moving says its own one quiet line (\"Nothing’s been drawn back on this week yet.\"), and no line"
                  " over nothing", empty16 == {"cards": 0, "none": "Nothing’s been drawn back on this week yet.", "note": False},
                  json.dumps(empty16))
            # IT FITS A PHONE, in this box's face and in CI's (DejaVu Sans, wider than SF or Segoe UI). THE RULE,
            # not a fact about a font: the page is never wider than the phone (a phone lays a page out wider than
            # its screen when what is on it will not fit, and shows it zoomed out, so it is held to the phone's own
            # 402, never to a window that has grown); on Home the pill alone (BloobToob's way in, at the row's end
            # from Nov 28, is the TV at the top since Dec 19); every option's word whole in its own option with 8px
            # or more a side, READ OFF THE WORD (a Range over it), never the pill's box; where the pill's own width
            # fits the row, nothing gives way (each word its full 14px a side; social.css, .wt-row > .fo-seg). In
            # BloobToob, on a phone, one chip saying which (Dec 19), clear of the feed's name, inside the phone.
            FIT = """() => { const p = document.querySelector('[data-home-pill]');
              const r1 = (n) => Math.round(n * 10) / 10;
              const words = (pill) => [...pill.children].filter(o => o.matches('button, a')).map(o => {
                const t = [...o.childNodes].find(n => n.nodeType === 3 && n.textContent.trim());
                const rg = document.createRange(); rg.selectNodeContents(t); const w = rg.getBoundingClientRect(), b = o.getBoundingClientRect();
                return { word: t.textContent.trim(), side: r1(Math.min(w.left - b.left, b.right - w.right)) }; });
              const wide = document.documentElement.scrollWidth;
              if (p) { const row = p.parentElement;
                p.style.minWidth = 'max-content'; const own = p.getBoundingClientRect().width; p.style.minWidth = '';
                return { home: true, wide, alone: row.children.length === 1, fits: own <= row.getBoundingClientRect().width + 0.5,
                         words: words(p) }; }
              const n = document.querySelector('.wt-name'), c = document.querySelector('[data-wt-chip]');
              const a = n.getBoundingClientRect(), z = c.getBoundingClientRect();
              return { wide, gap: r1(z.left - a.right), inside: z.right <= 402.5 && z.width > 0, said: c.innerText.trim() }; }"""
            fits = {}
            for face in ("site", "dejavu"):
                ctx, pg = browser_as(b, nia, init=None if face == "site" else
                                     "document.addEventListener('DOMContentLoaded', () => { const s = document.createElement('style');"
                                     " s.textContent = ':root { --font: \"DejaVu Sans\" !important; } body { font-family: \"DejaVu Sans\" !important; }';"
                                     " document.head.appendChild(s); });")
                go(pg, "/", wait=400)
                fits[face + " home"] = pg.evaluate(FIT)
                go(pg, "/bloobtoob", wait=600)
                fits[face + " flows"] = pg.evaluate(FIT)
                close_ctx(ctx, pg)
            def fit_ok(v):
                if not v or v["wide"] > 402:
                    return False
                if v.get("home"):
                    return (v["alone"] and len(v["words"]) == 3 and all(w["side"] >= 8 for w in v["words"])
                            and (not v["fits"] or all(w["side"] >= 13.5 for w in v["words"])))
                return v["gap"] >= 8 and v["inside"] and v["said"] in ("Following", "Everyone", "Moving")
            check("Following | Everyone | Moving fits a phone, in this box's face and in CI's: the page never wider than the"
                  " phone; on Home the pill alone, each word whole in its option with 8px or more a side, and where the"
                  " pill's own width fits, nothing gives way; in BloobToob one chip saying which (Dec 19), clear of its"
                  " name by 8px or more and inside the phone",
                  all(fit_ok(v) for v in fits.values()) and len(fits) == 4, json.dumps(fits))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(16, exc)

    if part(17, "past a page (the outside review's B04): 205 followers, the newest 200 and Load more under them; a tap"
                " brings the other 5, their times said; the button goes; nobody twice"):
        try:
            # Her own handle, nobody else's in this suite: her list is the 205 and nobody more.
            peg = someone(b, "pgo", "Peg Ono")
            zid = db("select id from social_people where handle = 'pgo'")[0][0]
            con = OWN.connect()
            try:
                for i in range(205):
                    # i minutes after the oldest, the oldest five hours ago: the times say "4h", in your own time.
                    when = (datetime.now(timezone.utc) - timedelta(minutes=300 - i)).strftime("%Y-%m-%d %H:%M:%S.%f")
                    h = f"pg{i:03d}"
                    row = con.execute("insert into social_people (public_id, handle, handle_key, display_name, user_handle,"
                                      " is_admin, session_gen, age_confirmed_at, created_at) values (?, ?, ?, ?, ?, false, 1, ?, ?)",
                                      ("site:" + h, h, h, f"Page {i}", os.urandom(32), when, when))
                    con.execute("insert into social_follows (follower_id, followed_id, created_at) values (?, ?, ?)",
                                (row.lastrowid, zid, when))
                con.commit()
            finally:
                con.close()
            ctx, pg = browser_as(b, peg)
            go(pg, "/@pgo")
            pg.locator("[data-follows-open=followers]").tap()
            pg.wait_for_timeout(800)
            READ = """() => { const l = document.querySelector('#followsSheet [data-list="followers"]');
              const rows = [...l.querySelectorAll('.fo-row .lk-row')].map(a => a.getAttribute('href'));
              const more = l.querySelector('[data-fo-next]'), r = more && more.getBoundingClientRect();
              return { rows, more: !!more, h: r ? r.height : 0, words: more ? more.textContent.trim() : '',
                       last: [...l.querySelectorAll('.fo-row time')].slice(-5).map(t => t.textContent.trim()) }; }"""
            got = pg.evaluate(READ)
            check("205 followers: the sheet shows the newest 200, and the site's own Load more under them (44px)",
                  len(got["rows"]) == 200 and got["more"] and got["h"] >= 44 and got["words"] == "Load more",
                  {k: (len(v) if k == "rows" else v) for k, v in got.items() if k != "last"})
            pg.evaluate("""() => { const l = document.querySelector('#followsSheet [data-list="followers"]');
                                   l.scrollTop = l.scrollHeight; }""")
            pg.wait_for_timeout(300)
            pg.locator('#followsSheet [data-list="followers"] [data-fo-next]').tap()
            gone = True
            try:
                pg.wait_for_function("""() => !document.querySelector('#followsSheet [data-list="followers"] [data-fo-next]')""",
                                     timeout=8000)
            except Exception:  # noqa: BLE001 -- a wait that never comes true is a red row
                gone = False
            after = pg.evaluate(READ)
            want = [f"/@pg{i:03d}" for i in range(204, -1, -1)]
            check("...a tap brings the other 5 under them: all 205, newest first, nobody twice; the button goes at the"
                  " end; the new rows' times said in your own time (\"4h\")",
                  gone and after["rows"] == want and not after["more"]
                  and all(re.fullmatch(r"\d+h", t) for t in after["last"]),
                  {"rows": len(after["rows"]), "in order": after["rows"] == want, "button gone": not after["more"],
                   "last times": after["last"]})
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(17, exc)

    if part(14, "no page errors, no console errors and no CSP violations"):
        try:
            for who in list(_people.values()):
                ERRS.extend(f"csp: {v}" for v in who.csp())
            check("no page errors, no console errors and no CSP violations, in every browser the suite opened",
                  not ERRS, f"{len(ERRS)}: {ERRS[:4]}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(14, exc)
    b.close()

bad = [(n, d) for ok, n, d in results if not ok]
print("\n" + "=" * 62)
print(f"{len(results) - len(bad)}/{len(results)} passed"
      + (("  FAILURES: " + "; ".join(n for n, _ in bad)) if bad else ""))
sys.exit(1 if bad else 0)
