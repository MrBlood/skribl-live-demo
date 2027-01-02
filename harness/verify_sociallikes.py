"""Likes on the Skribl site (phase 2, likes; docs/SOCIAL-SITE.md "Built:
likes"), through the demo's own server, with Chromium's virtual
authenticator for the site's people.

  1. THE HEART AND THE COUNT, WHERE THEY ARE (Nov 13, the quick-patterns
     mock's B; until then the owner's way 3, at the start of the drawing's
     line): in the row under the drawing, on Home's cards and on a post's page
     and a drawing's, after the comments and before the ⋯ (Share in it, and
     no Open › since Nov 19): 44px to a finger, a 20px pen heart in the comments' ink and
     on their middle, 14px after them (on a card, since Bluesky's columns of
     Nov 28, the row spread across the column, 6px or more), nothing else moving (the time-and-plays
     line as it was); empty until liked, named "Like"; no number at zero; the
     count everyone's, "1 like", "2 likes".
  2. A TAP LIKES, THE SAME TAP TAKES IT BACK: pressed and counted at once,
     kept by the site, still so after a reload, taken back by the same tap;
     one like a person a thing; quick taps end where the last one left it,
     one request at a time; your own; liked on Home is liked on its page.
  3. WHO MAY LIKE: signed out, without the page's token or from elsewhere,
     taken down, a block either way, a post taken down (its maker's too), a
     drawing kept unlisted or a post's drawing asked as a drawing, a body
     that is not a yes or a no: refused, nothing kept; the limit (120 an
     hour); a refusal in the page puts the heart back and says why.
  4. COUNTED BY THE VIEWER: a like by somebody blocked either way is neither
     shown nor counted for that viewer, a like by somebody taken down for
     nobody; the maker's "Liked by…" the same.
  5. EACH LIKE KEEPS ITS MOMENT: tapped while the drawing plays, where the
     replay was (between the playhead read just before and just after the
     tap); at 4x the drawing's time, not the watcher's; still or paused, no
     moment, counted all the same; only a whole number of ms from 0 to a day
     is kept.
  6. KIND, NEVER JUMPY: liking draws the blush line round over many frames
     and fills, the heart's box never moving; taking it back fades, nothing
     un-drawing; under Reduce Motion it only fades; a count that comes fades
     in and the heart's button grows to it, the rest of the row moving along
     over many frames, one that goes fades first; under Reduce Motion nothing
     glides.
     Read on every animation frame.
  7. SIGNED OUT: the heart and its count are there; a tap raises "Like this
     drawing?" naming the maker, in a sheet's paper; Not now gives the heart
     its focus back; Sign in comes back to the same page, and the heart waits,
     nothing liked for them; a drawing's page too.
  8. "LIKED BY…", THE MAKER'S ALONE: the line's words for one, two, three
     and more, newest first; the newest three faces; nobody else is shown
     who; the sheet (newest first, face, name, @handle, when, the moment
     where one was kept, "Only you can see who liked it."), a row to their
     page. THE LINE LEAVES THE MAKER OUT (the owner's A, Nov 14): their own
     like changes no word and no face, and is in the sheet at once; when they
     are the only one, no line at all, and nothing moves; the line's room
     opening and closing when somebody else's like comes or goes, read on
     every frame.
  9. ACTIVITY: a like is a row ("Otto liked your post", their face wearing a
     small heart, the post's small picture, to "Liked by…"); likes never
     light the bell's dot, they wait under New; grouped since you last looked,
     one row a post under Earlier too; never yourself, never the hidden; a
     drawing's own page; comments still light the dot; a row lands with
     "Liked by…" glowing in the note's tint, read on every frame, and with no
     line (its maker the only one) on the post's heart; the words.
 10. DELETING TAKES THEM, IN CODE: a post, a drawing and an account, through
     the site's own routes, and with SQLite's cascade off (on a copy).
 11. THE DATA: the chain on a populated database (the table, its five
     indexes, its CHECK; at its head the posts' eye column, Nov 14, and
     likes on comments, the comment thread's step 2: a third kind, refused
     going down while one is there; back down); one like a person a thing,
     on exactly one thing; the reads on their indexes (SQLite's own plan); Home's feed
     one grouped read, its cards all posts (a drawing shown outside a post
     is not on Home since the map's step 3).
 12. WORDS AND MARKS: every word on Home, a post's page with "Liked by…", its
     sheet, the signed-out sheet and Activity with likes at 4.5:1 on what is
     painted behind it, every target 44px, no field under 16px, phone (touch)
     and desk, light and dark; the heart's line on the card, empty and
     liked, the small heart and the sheet's dot at 3:1, the heart's count at
     4.5:1; a landed "Liked by…" on the tint; and the heart in the row as
     built on every one of them, read as section 1 reads it.
 13. NO PAGE ERRORS, NO CONSOLE ERRORS AND NO CSP VIOLATIONS (run last, after
     14 and 15).
 14. THE DOTS ON THE LINE (part 2, the owner's D, "All yes, b"): one 5px dot
     a like at its moment, where the drawing's line puts it (where its
     playhead is at that moment), on a post's page and Home's card, a phone
     and a desk; likes together one dot a step redder, two then three or
     more; (b)'s colours, each 3:1 on what is painted behind it, read off the
     screen, light and dark; no dot for a like with no moment or by anybody
     hidden from the viewer; the page sends moments and how many, never who;
     nothing taken down has dots; your own dot follows your heart, fading in
     and out; a dot takes no tap (the scrubber under it does); nothing else
     moves for them.
 15. THE HEARTS THAT RISE: as the replay reaches a dot a heart rises from it,
     read on every frame (fades in, about 30px over many frames, never grows,
     gone in a second; the dot stays), the deeper blush in both themes at
     3:1 on the drawing's paper and the page; one from a redder dot; under
     Reduce Motion a glow and 0px moved; no heart on a scrub; calm at 16x on
     a busy drawing (three in the air at most, a third of a second apart,
     never late); nothing else on the card moves; a heart takes no tap.

 16. ON A COMMENT (the comment thread, step 2; the owner's yes, Nov 17, "the
     same choices as a post"): the heart in every comment's row, between
     Reply and ⋯, in a post's list and on a comment's own page, 44px, the
     row's ink; a tap likes it, the same tap takes it back, kept as the
     liker's on the comment's author's, no moment and no dot on the post's
     line though its drawing plays; counted by the viewer; signed out "Like
     this comment?"; who may (a place, taken down, hidden, no token, no yes
     or no, signed out: refused); Activity ("Dax and 2 others liked your
     comment", its words, landing where it shows; a reply's on the page of
     what it answers; never the bell's dot; quiet for the muted); deleting a
     comment takes its likes, a place's too.

SOCIALLIKES_PART=<n>[,<m>] runs those sections only (calibration); a section
makes the people it needs. Every row was shown red by breaking one part and
green as built: DECISIONS.md, "Likes at /social".
"""
import io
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

import browsing
from assertions import make_check
import proving
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
PART = os.environ.get("SOCIALLIKES_PART", "")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nSOCIALLIKES {n} — {label}")
    return True


def stopped(n, exc):
    """A section whose steps could not go on (a control not there, a page that
    never came) says so as a red row, and the run goes on to the next."""
    check(f"section {n} ran to its end", False, str(exc).splitlines()[0][:200] if str(exc) else repr(exc))


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence likes work.")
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
TMP = tempfile.mkdtemp(prefix="sociallikes-")
DB = os.path.join(TMP, "site.db")
OWN = owndb.fresh(DB)
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=OWN.url, SECRET_KEY="verify-sociallikes-" + secrets.token_hex(8),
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


def readable(name, html):
    """Is `name` in the page as something a person could read? A page carries
    random keys (a token, a push key, each post's id: letters, digits, - and
    _), about 280 places in a member's view of a post where three letters can
    start, so "Xia" sits inside one by chance about one page in 900. Main was
    red for exactly that, once, with nothing of anybody's shown (Dec 23, after
    #1499: 'names in the page [\'Xia\']', and no @xia, no Xia Chen, no "Liked
    by"). A name on the page stands between things that are not a key's own
    characters: a tag, a quote, a space, a comma."""
    return re.search(r"(?<![A-Za-z0-9_-])" + re.escape(name) + r"(?![A-Za-z0-9_-])", html) is not None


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


def give_face(who, seed):
    """A face for them, so a face on the page says whose it is: a drawing of
    theirs, kept unlisted, named as their face on their row. Its skribl's id."""
    sid = make_drawing(who, f"{who.handle}'s face", seed=seed, vis="unlisted")
    db_write("update social_people set face_id = ?, face_w = 816, face_h = 612 where handle_key = ?",
             (sid, who.handle.lower()))
    return sid


def page_of(on):
    kind, oid = on
    return f"/{'p' if kind == 'p' else 'b'}/{oid}"


def like(who, on, liked=True, at=None, raw=None):
    """A like (or taking it back) as the heart sends one, on a post (("p", id))
    or a drawing (("s", id)): (status, answer)."""
    c = who.client() if who is not None else Client()
    c.get(page_of(on))
    if not c.token:
        c.get("/")      # a page they cannot open: the token from one they can
    return c.post_json(page_of(on) + "/like", raw if raw is not None else {"liked": liked, "at_ms": at})


def likes_on(on):
    """The likes kept on a post or a drawing: [(handle, at_ms)], oldest first."""
    kind, oid = on
    if kind == "p":
        return db("select p.handle, l.at_ms from social_likes l join social_posts s on s.id = l.post_id"
                  " join social_people p on p.id = l.person_id where s.public_id = ? order by l.id", (oid,))
    return db("select p.handle, l.at_ms from social_likes l join social_people p on p.id = l.person_id"
              " where l.drawing_id = ? order by l.id", (oid,))



def say_on(who, post, words, answer_to=None):
    """A comment (or a reply) on a post as the box sends one: its public id, or None."""
    c = who.client()
    c.get(f"/p/{post}")
    body = {"words": words}
    if answer_to:
        body["answer_to"] = answer_to
    st, j = c.post_json(f"/p/{post}/comments", body)
    return j.get("comment") if st == 200 and isinstance(j, dict) else None


def like_c(who, cid, liked=True, raw=None, token=None):
    """A like (or taking it back) on a comment or a reply, as its heart sends
    one (the comment thread, step 2): (status, answer)."""
    c = who.client() if who is not None else Client()
    c.get(f"/c/{cid}")
    if not c.token:
        c.get("/")      # a page they cannot open: the token from one they can
    return c.post_json(f"/c/{cid}/like", raw if raw is not None else {"liked": liked}, token=token)


def likes_on_c(cid):
    """The likes kept on a comment: [(handle, whose, at_ms, post_id, drawing_id)], oldest first."""
    return db("select p.handle, o.handle, l.at_ms, l.post_id, l.drawing_id from social_likes l"
              " join social_people p on p.id = l.person_id join social_people o on o.id = l.owner_id"
              " join social_comments c on c.id = l.comment_id where c.public_id = ? order by l.id", (cid,))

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


def tap_heart(pg, sel, after=250):
    """Tap a heart and wait for the site's answer. A tap that sends nothing
    reads as the row's own red, never a section that stops."""
    try:
        with pg.expect_response(lambda r: r.url.endswith("/like") and r.request.method == "POST", timeout=8000):
            pg.locator(sel).first.tap(timeout=5000)
    except Exception:  # noqa: BLE001
        pass
    pg.wait_for_timeout(after)


def tap_to(pg, loc, timeout=10000):
    """Tap something that should open a page, and wait for it: one that does
    not go anywhere reads as the row's own red."""
    try:
        with pg.expect_navigation(timeout=timeout):
            loc.tap(timeout=5000)
    except Exception:  # noqa: BLE001
        pass


PAGE_HEART = ".post-page > .post-row .lk-heart"


def card(post):
    return f'.post-card[data-post="{post}"]'


def drawing_card(sid):
    return f'.post-card[data-skribl="{sid}"]'


# ---- what the page shows, read in the page ---------------------------------------
# A heart: its box, whether it is painted where it stands, its state, its
# name, its count, its parts' paint.
HEART = r"""(sel) => { const el = document.querySelector(sel); if (!el || !el.getClientRects().length) return null;
  const r = el.getBoundingClientRect(), svg = el.querySelector('svg.ic-heart'), n = el.querySelector('.lk-n');
  const at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
  const cs = s => svg && svg.querySelector(s) ? getComputedStyle(svg.querySelector(s)) : null;
  return { w: Math.round(r.width * 10) / 10, h: Math.round(r.height * 10) / 10, left: r.left, right: r.right,
    top: r.top, bottom: r.bottom, mid: r.top + r.height / 2, hit: !!at && (at === el || el.contains(at)),
    pressed: el.getAttribute('aria-pressed'), label: el.getAttribute('aria-label'), n: n ? n.textContent.trim() : null,
    digits: /\d/.test(el.textContent), liked: el.classList.contains('is-liked'),
    pen: !!svg && svg.classList.contains('pen-ic') && svg.querySelectorAll('path[pathLength="1"]').length === 2
         && svg.querySelectorAll('path').length === 3,
    fill: cs('.ht-fill') ? +cs('.ht-fill').opacity : null, ink: cs('.ht-ink') ? +cs('.ht-ink').opacity : null,
    line: cs('.ht-line') ? +cs('.ht-line').opacity : null, lineColor: cs('.ht-line') ? cs('.ht-line').stroke : null,
    inkColor: cs('.ht-ink') ? cs('.ht-ink').stroke : null, fillColor: cs('.ht-fill') ? cs('.ht-fill').fill : null,
    like: el.getAttribute('data-like'), out: el.hasAttribute('data-like-out'), color: getComputedStyle(el).color }; }"""

# THE ROW under a post (Nov 13, the quick-patterns mock's B; the repost
# beside the comments since the reposts mock, Nov 14), in `sel`: what it
# shows, in order; the heart's box beside the comments' (their ink, their
# middle) and 14px after what comes before it (the repost), its ground, its
# icon's size, and whether a press lands on it at each edge; whether any
# heart is left on the drawing's line.
ROW = r"""(sel) => { const root = document.querySelector(sel); if (!root) return null;
  const row = root.querySelector('.post-row'); if (!row) return null;
  const rd = v => Math.round(v * 100) / 100;
  const name = e => e.classList.contains('db-pen') ? 'pen' : e.classList.contains('post-count') ? 'count' : e.classList.contains('lk-heart') ? 'heart'
    : e.classList.contains('rp-btn') ? 'repost' : e.classList.contains('post-share') ? 'share'
    : e.classList.contains('post-more') ? 'more' : e.classList.contains('post-open') ? 'open' : e.className;
  const shown = [...row.children].filter(e => e.getClientRects().length), last = shown[shown.length - 1];
  const out = { kids: shown.map(name), card: root.classList.contains('post-card'),
                spread: last ? rd(row.getBoundingClientRect().right - last.getBoundingClientRect().right) : null,
                h: rd(row.getBoundingClientRect().height),
                inLine: !!root.querySelector('.skribl-inline-line .lk-heart, .skribl-inline-lead'), heart: null };
  const heart = row.querySelector('.lk-heart'), count = row.querySelector('.post-count');
  if (!heart || !count) return out;
  const r = heart.getBoundingClientRect(), c = count.getBoundingClientRect(), hc = getComputedStyle(heart);
  const before = (heart.previousElementSibling || count).getBoundingClientRect();
  const icon = heart.querySelector('svg').getBoundingClientRect(), my = (r.top + r.bottom) / 2, mx = (r.left + r.right) / 2;
  const hit = (x, y) => { const e = document.elementFromPoint(x, y); return !!e && (e === heart || heart.contains(e)); };
  out.heart = { h: rd(r.height), w: rd(r.width), gap: rd(r.left - before.right), mid: rd(my), countMid: rd((c.top + c.bottom) / 2),
    ink: hc.color, countInk: getComputedStyle(count).color, ground: hc.backgroundColor, icon: rd(icon.width),
    hits: [hit(r.left + 1, my), hit(r.right - 1, my), hit(mx, r.top + 1), hit(mx, r.bottom - 1)] };
  return out; }"""

# A COMMENT'S ROW (the comment thread, step 2), in `sel` (its .cm-acts, or a
# comment's own page's .cm-row): what it shows, in order.
CM_ROW = r"""(sel) => { const row = document.querySelector(sel); if (!row) return null;
  return [...row.children].filter(e => e.getClientRects().length).map(e => e.classList.contains('lk-heart') ? 'heart'
    : e.classList.contains('rp-btn') ? 'repost'
    : e.hasAttribute('data-cm-answer') || e.hasAttribute('data-cm-new') ? 'reply' : e.hasAttribute('data-cm-menu') ? 'more' : e.className); }"""
# How many marks the post's own drawing's line carries (its dots), and whether it plays.
POST_MARKS = r"""() => { const art = document.querySelector('.post-page > .post-art');
  const p = art && window.SkriblInline ? SkriblInline.mount(art)[0] : null;
  return p ? { marks: p.marks ? p.marks().length : null, playing: !!(p.playhead && p.playhead().playing) } : null; }"""

# No Open › on a card since Nov 19 (the owner's "completely remove open"): a
# card's row is a page's. DRAW BACK's pen (Nov 19) after the heart, under a
# post's drawing for somebody signed in; a drawing shown outside a post has
# none (verify_socialdrawback).
CARD_ROW = ["count", "repost", "heart", "pen", "more"]
PAGE_ROW = ["count", "repost", "heart", "pen", "more"]
DRAWING_ROW = ["count", "repost", "heart", "more"]


def to_middle(pg, sel):
    """`sel` in the middle of the screen, clear of the bars: a row under the
    bottom bar is "in view" to the browser, and a press there lands on the bar."""
    pg.evaluate("(s) => document.querySelector(s).scrollIntoView({ block: 'center' })", sel)
    pg.wait_for_timeout(300)


def placed(rw, kids=CARD_ROW):
    """The heart's place in the row (ROW's reading), as the quick-patterns
    mock's B has it, and the reposts mock since Nov 14: after the comments
    and the repost, before the ⋯ (no Open › since Nov 19); 44px to a finger
    with a 20px pen heart, in the comments' own ink and on their middle, 14px
    after the repost, on no ground of its own; a press lands on it at every
    edge; none left on the drawing's line. ON A CARD, in Bluesky's columns
    (the owner's "Yes", Nov 28), the row spreads across the column: the heart
    6px or more after the repost, the ⋯ at the row's end."""
    h = (rw or {}).get("heart") or {}
    gap = (h.get("gap", 0) >= 5.4 and rw.get("spread") is not None and abs(rw["spread"]) < 0.6) if (rw or {}).get("card") \
        else abs(h.get("gap", 0) - 14) < 0.6
    return (bool(rw) and rw["kids"] == kids and not rw["inLine"] and h.get("h") == 44 and h.get("w", 0) >= 44
            and h.get("icon") == 20 and gap and abs(h.get("mid", 0) - h.get("countMid", 99)) < 0.6
            and h.get("ink") == h.get("countInk") and h.get("ground") in ("rgba(0, 0, 0, 0)", "transparent")
            and all(h.get("hits") or [False]))


def told(rw):
    h = (rw or {}).get("heart") or {}
    return (f"row {rw and rw['kids']} (a heart on the line: {rw and rw['inLine']}; a card: {rw and rw.get('card')},"
            f" {rw and rw.get('spread')}px left at its end); heart {h.get('w')}x{h.get('h')},"
            f" icon {h.get('icon')}, {h.get('gap')}px after the repost, middle {h.get('mid')} / {h.get('countMid')};"
            f" ink {h.get('ink')} / {h.get('countInk')}, ground {h.get('ground')}; lands {h.get('hits')}")


# A post's page: the time-and-plays line, its words, and whether a heart is in it.
META = r"""() => { const m = document.querySelector('.post-page > .post-meta');
  if (!m) return null; const r = m.getBoundingClientRect();
  return { top: r.top, bottom: r.bottom, h: Math.round(r.height * 100) / 100,
           lh: parseFloat(getComputedStyle(m).lineHeight), words: m.textContent.replace(/\s+/g, ' ').trim(),
           heart: !!m.querySelector('.lk-heart') }; }"""

# The maker's "Liked by…": its words, its faces (a face's still picture names
# whose it is), its size and whether it is painted.
BY = r"""() => { const a = document.querySelector('[data-like-by]'); if (!a || !a.getClientRects().length) return null;
  const r = a.getBoundingClientRect(), at = document.elementFromPoint(r.left + 40, r.top + r.height / 2);
  return { words: a.querySelector('.lk-by-words').textContent.replace(/\s+/g, ' ').trim(),
           faces: [...a.querySelectorAll('.face-ring')].map(f => { const i = f.querySelector('img.skribl-face-still');
                                                                    return i ? new URL(i.src).pathname : 'blank'; }),
           h: Math.round(r.height * 10) / 10, w: Math.round(r.width), top: r.top, bottom: r.bottom,
           hit: !!at && (at === a || a.contains(at)), id: a.id, popup: a.getAttribute('aria-haspopup') }; }"""

# The sheet of who: open, its paper, its title, its rows in order, its note.
SHEET = r"""() => { const w = document.getElementById('likeSheet'); if (!w) return null;
  const s = w.querySelector('.make-sheet');
  return { open: w.classList.contains('is-open') && !w.hidden, paper: getComputedStyle(s).backgroundColor,
    role: s.getAttribute('role'), title: (w.querySelector('.make-title') || {}).textContent,
    card: getComputedStyle(w.querySelector('.lk-list')).backgroundColor,
    rows: [...w.querySelectorAll('.lk-row')].map(a => ({ name: a.querySelector('.lk-who b').textContent.trim(),
      handle: a.querySelector('.lk-who span').textContent.trim(), href: new URL(a.href).pathname,
      when: (a.querySelector('time') || {}).textContent || null, at: a.querySelector('.lk-at')
        ? a.querySelector('.lk-at').textContent.replace(/its moment in the replay,/, '').trim() : null,
      dot: a.querySelector('.lk-mark') ? getComputedStyle(a.querySelector('.lk-mark')).backgroundColor : null,
      face: (f => f ? new URL(f.src).pathname : 'blank')(a.querySelector('img.skribl-face-still')) })),
    note: (w.querySelector('.lk-note') || {}).textContent || null }; }"""

# The signed-out sheet.
OUT = r"""() => { const w = document.getElementById('likeOutSheet'); if (!w) return null;
  const s = w.querySelector('.make-sheet'), a = w.querySelector('.post-sheet-acts a');
  return { open: w.classList.contains('is-open') && !w.hidden, paper: getComputedStyle(s).backgroundColor,
    role: s.getAttribute('role'), title: w.querySelector('.make-title').textContent.trim(),
    lede: w.querySelector('.post-lede').textContent.replace(/\s+/g, ' ').trim(),
    acts: [...w.querySelectorAll('.post-sheet-acts > *')].map(e => e.textContent.trim()),
    href: a ? new URL(a.href).pathname + new URL(a.href).search : null,
    focus: document.activeElement ? document.activeElement.textContent.trim() : null }; }"""

# The rows of Activity, each section's (verify_socialactivity's, with the badge).
ROWS = r"""() => [...document.querySelectorAll('.act-list')].map(ul => {
  const h = document.getElementById(ul.getAttribute('aria-labelledby'));
  return { sec: h ? h.textContent.trim() : null, rows: [...ul.querySelectorAll(':scope > li > a.act-row')].map(a => {
    const pic = a.querySelector('.act-pic'), mark = a.querySelector('.act-mark'), badge = a.querySelector('.act-badge');
    const faces = [...a.querySelectorAll('.face-ring')].map(f => { const i = f.querySelector('img.skribl-face-still');
                                                                   return i ? new URL(i.src).pathname : 'blank'; });
    let front = null;
    const two = a.querySelector('.act-faces');
    if (two) { const f = two.querySelector('.face-ring:last-child'), r2 = f.getBoundingClientRect(),
                     at = document.elementFromPoint(r2.left + r2.width * 0.5, r2.top + r2.height * 0.5);
               front = at && f.contains(at) ? faces[faces.length - 1] : null; }
    let b = null;
    if (badge) { const r3 = badge.getBoundingClientRect(), at3 = document.elementFromPoint(r3.left + r3.width / 2, r3.top + r3.height / 2);
                 const ink = badge.querySelector('.ht-ink'), fill = badge.querySelector('.ht-fill');
                 b = { painted: !!at3 && badge.contains(at3), w: Math.round(r3.width), ink: getComputedStyle(ink).stroke,
                       inkOp: +getComputedStyle(ink).opacity, fill: getComputedStyle(fill).fill, fillOp: +getComputedStyle(fill).opacity }; }
    return { say: a.querySelector('.act-say').textContent.replace(/\s+/g, ' ').trim(),
             peek: a.querySelector('.act-peek') ? a.querySelector('.act-peek').textContent : null,
             when: (a.querySelector('.act-when') || {}).textContent || null, faces, front, badge: b,
             pic: getComputedStyle(pic).backgroundImage, href: new URL(a.href).pathname + new URL(a.href).hash,
             isNew: a.classList.contains('is-new'), mark: getComputedStyle(mark).backgroundColor,
             h: Math.round(a.getBoundingClientRect().height * 10) / 10 }; }) }; })"""

# Whether a bell (the phone's top, or a desk's rail) wears a dot.
DOT = r"""(sel) => { const a = document.querySelector(sel); if (!a || !a.getClientRects().length) return 'no bell';
  return !!a.querySelector('.act-dot'); }"""

# Every animation frame for `ms` from now: a heart's parts' paint, its icon's
# box, the heart's width, and where the next thing in its row (Share) starts.
HSAMPLE = r"""([sel, ms]) => { window.__hf = []; const el = document.querySelector(sel); const t0 = performance.now();
  const after = el.nextElementSibling;
  const step = (ft) => { const svg = el.querySelector('svg.ic-heart'), r = svg.getBoundingClientRect();
    const g = s => getComputedStyle(svg.querySelector(s)), n = el.querySelector('.lk-n');
    window.__hf.push({ ts: ft, t: Math.round(performance.now() - t0), off: parseFloat(g('.ht-ink').strokeDashoffset),
      dash: g('.ht-ink').strokeDasharray, ink: +g('.ht-ink').opacity, fill: +g('.ht-fill').opacity,
      line: +g('.ht-line').opacity, x: r.left, y: r.top, w: r.width, h: r.height,
      pw: el.getBoundingClientRect().width, sw: after ? after.getBoundingClientRect().left : null,
      n: n ? +getComputedStyle(n).opacity : null, tf: getComputedStyle(svg).transform });
    if (performance.now() - t0 < ms) requestAnimationFrame(step); };
  requestAnimationFrame(step); }"""

# Every animation frame for `ms` from now: the maker's line's box and paint,
# and where what is under it (the comments) starts.
BSAMPLE = r"""(ms) => { window.__bf = []; const t0 = performance.now();
  const step = () => { const a = document.querySelector('[data-like-by]'), c = document.querySelector('.post-page > .comments');
    const f = { t: Math.round(performance.now() - t0), there: !!a, acts: c ? c.getBoundingClientRect().top : null };
    if (a) { const r = a.getBoundingClientRect(); f.h = r.height; f.op = +getComputedStyle(a).opacity; }
    window.__bf.push(f);
    if (performance.now() - t0 < ms) requestAnimationFrame(step); };
  requestAnimationFrame(step); }"""

# From the page's first frame, landing at "Liked by…" (#liked): there, in
# view, glowing (is-landed), its tint's opacity and colour, and where it is.
# WATCHED UNTIL THE GLOW HAS GONE, not for a set time (window.__lfDone says
# so): the page's own script starts the glow once it has loaded, holds it,
# then fades it, and beside two other suites a watch of four and a half
# seconds from the first frame ended before the fade began (Nov 20: red
# beside others, green alone). Fifteen seconds at the longest, which a page
# with nothing to land on (Activity itself) simply runs out.
LANDING = r"""window.__lf = []; window.__lfDone = false;
(function () { const t0 = performance.now(); let seen = false, after = 0; const step = () => {
  const a = document.getElementById('liked');
  const f = { t: Math.round(performance.now() - t0), there: !!a, landed: false };
  if (a) { const r = a.getBoundingClientRect(); f.top = Math.round(r.top * 10) / 10; f.bottom = r.bottom;
    if (a.classList.contains('is-landed')) { const cs = getComputedStyle(a, '::before');
      Object.assign(f, { landed: true, op: +cs.opacity, bg: cs.backgroundColor }); } }
  window.__lf.push(f);
  if (f.landed) seen = true; else if (seen) after++;
  if ((seen && after > 3) || performance.now() - t0 > 15000) { window.__lfDone = true; return; }
  requestAnimationFrame(step); };
  requestAnimationFrame(step); })();"""

# How many like requests are out at once, and what each said.
FETCHES = r"""window.__lk = { now: 0, max: 0, sent: [] };
(function () { const f = window.fetch;
  window.fetch = function (u, o) { if (!String(u).endsWith('/like')) return f.apply(this, arguments);
    window.__lk.now++; window.__lk.max = Math.max(window.__lk.max, window.__lk.now);
    try { window.__lk.sent.push(JSON.parse(o.body)); } catch (e) { window.__lk.sent.push(null); }
    return f.apply(this, arguments).finally(() => { window.__lk.now--; }); }; })();"""

# Where the page's own drawing is, through the seam the site reads.
PLAYHEAD = r"""() => { const art = document.querySelector('.post-page > .post-art');
  const p = art && window.SkriblInline ? SkriblInline.mount(art)[0] : null; return p ? p.playhead() : null; }"""

# Every word painted in the page's roots against what is painted behind it,
# every target and every text field (verify_socialcomments' census), in `sel`.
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
    // A pill's option (Home's Following | Everyone: follows) is 36px to see and
    // 44px to a finger, by its band: it counts when a press at its middle and
    // 21px above and below lands on it (verify_socialposts' census, the same);
    // one whose middle is scrolled off the screen is not in view. (Home's cards
    // shorter in Bluesky's columns, Nov 28, this census's scroll left the pill's
    // last 10px on the screen, where it had been scrolled past.)
    if (e.matches('.fo-seg > button')) { const cy = r.top + r.height / 2; if (cy < 0 || cy > innerHeight) return;
      const mid = r.left + r.width / 2, hit = d => { const x = document.elementFromPoint(mid, cy + d); return !!x && (x === e || e.contains(x)); }; if (r.width >= 44 && hit(0) && hit(-21) && hit(21)) return; }
    if (r.width < 44 || r.height < 44) out.small.push((e.className || e.tagName) + ' "' + (e.textContent || e.value || '').trim().slice(0, 20) + '" ' + Math.round(r.width) + 'x' + Math.round(r.height));
  });
  document.querySelectorAll('input[type=text], input:not([type]), input[type=search], textarea, select').forEach(e => {
    if (!e.getClientRects().length) return;
    const fs = parseFloat(getComputedStyle(e).fontSize); if (fs < 16) out.fields.push((e.id || e.name) + ' ' + fs + 'px');
  });
  return out; }"""

# A landed "Liked by…": its words and names against the note's tint over the
# page (the tint is its ::before, which the census cannot see).
LK_TINT = r"""() => { const a = document.getElementById('liked'); if (!a || !a.classList.contains('is-landed')) return null;
  const rgba = s => { const m = (s.match(/[\d.]+/g) || []).map(Number), k = /^color\(srgb/.test(s) ? 255 : 1;
    return m.length >= 3 ? [m[0] * k, m[1] * k, m[2] * k, m.length > 3 ? m[3] : 1] : null; };
  const lum = c => { const v = c.slice(0, 3).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
                     return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  const over = (c, g) => [0, 1, 2].map(k => c[k] * c[3] + g[k] * (1 - c[3]));
  const ratio = (x, y) => { const p = lum(x), q = lum(y); return Math.round((Math.max(p, q) + 0.05) / (Math.min(p, q) + 0.05) * 100) / 100; };
  const tint = rgba(getComputedStyle(a, '::before').backgroundColor), page = rgba(getComputedStyle(document.body).backgroundColor);
  const g = over(tint, page), k = e => e ? ratio(over(rgba(getComputedStyle(e).color), g), g) : null;
  return { tint: getComputedStyle(a, '::before').backgroundColor, words: k(a.querySelector('.lk-by-words')),
           name: k(a.querySelector('.lk-by-words b')) }; }"""

# A mark's line against what is painted behind its box: the hearts (empty,
# liked; on a card or a page), Activity's small heart, the sheet's dot. The
# heart's pill is the player's lilac, a color-mix() Chrome reports as
# color(srgb r g b / a) in 0 to 1: read as such (the likes mock's own reader
# took those for 0 to 255 numbers and read the lilac as grey), and a colour
# in any other form it cannot read is a red mark that says so, never a guess.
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
  const put = (what, word, fg, g) => { out.push(unread || !fg ? { what, word, k: 0, unread: unread || 'no colour' }
                                                               : { what, word, k: ratio(over(fg, g), g) }); unread = null; };
  document.querySelectorAll('.lk-heart, .act-badge').forEach(h => { if (!h.getClientRects().length) return;
    const svg = h.querySelector('svg.ic-heart'); if (!svg) return;
    const liked = h.classList.contains('is-liked') || h.classList.contains('act-badge');
    const p = svg.querySelector(liked ? '.ht-ink' : '.ht-line'), cs = getComputedStyle(p);
    const where = h.classList.contains('act-badge') ? 'badge' : h.closest('.post-card') ? 'card' : 'page';
    let g = ground(h), c = read(cs.stroke); if (c) c[3] *= +cs.opacity;
    put(where + (liked ? ' liked' : ' empty'), false, c, g);
    const n = h.querySelector('.lk-n');
    if (n) { g = ground(h); put('count', true, read(getComputedStyle(n).color), g); } });
  document.querySelectorAll('#likeSheet:not([hidden]) .lk-mark').forEach(d => { const g = ground(d.parentElement);
    put('sheet dot', false, read(getComputedStyle(d).backgroundColor), g); });
  return out; }"""


def faded(ops):
    """Frames shown part-way between whole and gone."""
    return len([o for o in ops if o is not None and 0.03 < o < 0.97])


def glide_of(xs, at=None):
    """How a thing moved over frames: the frames it moved on, its largest step,
    and the whole way (a snap goes the whole way in one frame). `at`, each
    frame's own time: then each step is judged for a frame of ordinary length
    (WORKING-AGREEMENTS, "A step of a glide"), and `frames` is how many of
    those it moved over: read after a frame five frames long it is five frames
    on, and has not hopped. (Main red after #1598, a row older than the rule:
    8.44 of 11.55px in one read, on a runner that held the page up.)"""
    steps = [abs(b - a) for a, b in zip(xs, xs[1:])]
    long = [max(1.0, (q - p) / (1000 / 60)) for p, q in zip(at, at[1:])] if at else [1] * len(steps)
    return {"frames": round(sum(n for s, n in zip(steps, long) if s > 0.3)), "step": round(max([s / n for s, n in zip(steps, long)] or [0]), 2),
            "way": round(abs(xs[-1] - xs[0]), 2) if xs else 0, **({"read": round(max(steps or [0]), 2), "longest": round(max(long or [1]), 1)} if at else {})}


def spread(fs, key):
    vals = [f[key] for f in fs]
    return round(max(vals) - min(vals), 2) if vals else 0


# The page's own colour, the editors' ground since the owner's "Yes, A", Nov 14 (verify_socialsettings holds it to styles.css).
LIGHT_PAGE, DARK_PAGE = "rgb(247, 245, 250)", "rgb(15, 18, 24)"
SHEET_PAPER = {"light": "rgb(243, 240, 255)", "dark": "rgb(23, 20, 42)"}
ROW_BG = {"light": "rgb(255, 255, 255)", "dark": "rgb(35, 30, 59)"}
HEART_INK = {"light": "rgb(230, 74, 120)", "dark": "rgb(255, 111, 145)"}
BLUSH = "rgb(255, 111, 145)"
INK2 = {"light": "rgb(75, 85, 99)", "dark": "rgb(183, 191, 204)"}
TINT = {"light": "rgb(231, 224, 255)", "dark": "rgb(51, 42, 88)"}   # --tint, solid since No dinge's leftovers (Nov 17)

# ---- the dots on the line and the hearts that rise (sections 14 and 15) -----------
# The page's own drawing is here (its player has the drawing).
PLAYER_LOADED = ("() => { const art = document.querySelector('.post-page > .post-art');"
                 " const p = art && window.SkriblInline && SkriblInline.mount(art)[0]; return !!p && p.state().loaded; }")

# The dots on the line in `sel` (Skribl's marks, the page's moments): each one's
# place on the scrubber (x, its middle from the scrubber's left), where it is on
# the screen, how far above the scrubber, its size, its count, its paint, any
# words, and whether a press there lands on the line; left to right. With
# the scrubber's width, the replay's length the line was given, the moments the
# page sent, and where the playhead is drawn.
DOTS = r"""(sel) => { const root = document.querySelector(sel); if (!root) return null;
  const box = root.querySelector('.skribl-inline'), bar = root.querySelector('.skribl-inline-scrub');
  if (!box || !bar) return null;
  const br = bar.getBoundingClientRect(), head = HEAD(root);      // (the quiet line's own dot, as painted: lib/quietline.js)
  let play = null; try { play = JSON.parse(box.getAttribute('data-skribl-line') || 'null').play; } catch (e) {}
  return { w: br.width, play, marks: box.getAttribute('data-skribl-marks'),
    head,
    dots: [...root.querySelectorAll('.skribl-inline-marks i')].map(e => { const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
      const cx = r.left + r.width / 2, cy = r.top + r.height / 2, at = document.elementFromPoint(cx, cy);
      return { x: Math.round((cx - br.left) * 100) / 100, cx, cy, above: Math.round((br.top - cy) * 100) / 100,
               w: r.width, h: r.height, n: e.dataset.n, bg: cs.backgroundColor, op: +cs.opacity,
               words: (e.textContent || '') + (e.getAttribute('title') || '') + (e.getAttribute('aria-label') || ''),
               bar: !!at && !!at.closest('.own-line') }; }).sort((p, q) => p.x - q.x) }; }""".replace("HEAD(", browsing.LINE_HEAD + "(")

# For 700ms from now, every frame: the opacity of a dot that came (new) and of
# one on its way out (gone), on the line in `sel`.
DOT_OPS = r"""(sel) => { const root = document.querySelector(sel); window.__do = { new: [], gone: [] };
  const was = new Set(root.querySelectorAll('.skribl-inline-marks i')), t0 = performance.now();
  const step = () => { const now = [...root.querySelectorAll('.skribl-inline-marks i')];
    const added = now.filter(e => !was.has(e));
    if (added.length) window.__do.new.push(+getComputedStyle(added[0]).opacity);
    const going = [...was].filter(e => e.isConnected && +getComputedStyle(e).opacity < 0.999);
    if (going.length) window.__do.gone.push(+getComputedStyle(going[0]).opacity);
    if (performance.now() - t0 < 700) requestAnimationFrame(step); };
  requestAnimationFrame(step); }"""

# The drawing and its line in `sel`, part by part, as boxes from the drawing's top.
LINE_BOXES = r"""(sel) => { const root = document.querySelector(sel), t = root.querySelector('.skribl-inline').getBoundingClientRect().top;
  return ['.skribl-inline', '.skribl-inline-line', '.skribl-inline-scrub', '.skribl-inline-controls',
          '.skribl-inline-say'].map(s => { const e = root.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect();
    return [Math.round(r.left * 100) / 100, Math.round((r.top - t) * 100) / 100, Math.round(r.width * 100) / 100,
            Math.round(r.height * 100) / 100]; }); }"""

# For `ms` from now, every frame: each rising heart (or glow) in `sel`, as
# painted: which one, its middle, its size, its opacity, its ground colour,
# the time (T, the page's clock), and where the playhead is drawn then (head,
# the middle of the line's playhead mark, and the scrubber's width).
RISE = r"""([sel, ms]) => { window.__rf = []; window.__rt = []; const root = document.querySelector(sel), t0 = performance.now(); let n = 0;
  const P = root.querySelector('.skribl-inline')._skriblInline;
  const step = (ts) => { const T = performance.now(), sc = root.querySelector('.skribl-inline-scrub'), q = sc && sc.getBoundingClientRect();
    const head = q ? q.left + P.playhead().ms / P.state().totalMs * q.width : null, bw = q ? q.width : null;      // (where its line has it: a canvas read on every frame would hold the page up)
    window.__rt.push(ts);
    root.querySelectorAll('.lk-rise, .lk-glow').forEach(e => { if (!e.__k) e.__k = ++n;
      const r = e.getBoundingClientRect(), cs = getComputedStyle(e), go = e.getAnimations()[0];
      window.__rf.push({ T, ts, set: go && go.startTime !== null ? go.startTime : ts, t: Math.round(T - t0), k: e.__k, c: e.className, x: r.left + r.width / 2, y: r.top + r.height / 2,
                         w: Math.round(r.width * 100) / 100, h: Math.round(r.height * 100) / 100, o: +cs.opacity,
                         bg: cs.backgroundColor, head, bw }); });
    if (T - t0 < ms) requestAnimationFrame(step); };
  requestAnimationFrame(step); }"""

# A rising heart's paint now: its line and its inside, and a point of the
# drawing's paper beside it.
RISE_PAINT = r"""(sel) => { const h = document.querySelector(sel + ' .lk-rise'); if (!h) return null;
  const r = h.getBoundingClientRect();
  return { ink: getComputedStyle(h.querySelector('.ht-ink')).stroke, fill: getComputedStyle(h.querySelector('.ht-fill')).fill,
           paper: [r.right + 10, r.top + r.height / 2] }; }"""

# For `ms` from now, every frame: the boxes of a card's parts.
CARD_FRAMES = r"""([sel, ms]) => { window.__cf = []; const c = document.querySelector(sel), t0 = performance.now();
  const parts = { head: '.post-head', words: '.post-words', drawing: '.skribl-inline', heart: '.lk-heart',
                  scrubber: '.skribl-inline-scrub', line: '.skribl-inline-line', words2: '.skribl-inline-say', row: '.post-row',
                  repost: '.post-row .rp-btn', more: '.post-row .post-more' };
  const step = () => { const boxes = {};
    for (const [k, s] of Object.entries(parts)) { const e = c.querySelector(s); if (!e) continue;
      const r = e.getBoundingClientRect(); boxes[k] = [r.left, r.top, r.width, r.height]; }
    window.__cf.push({ t: performance.now() - t0, boxes });
    if (performance.now() - t0 < ms) requestAnimationFrame(step); };
  requestAnimationFrame(step); }"""

# One like's dot, two together and three or more: (b), the owner's "All yes, b".
DOT_INK = {"light": ["rgb(230, 74, 120)", "rgb(227, 49, 87)", "rgb(209, 26, 50)"],
           "dark": ["rgb(255, 111, 145)", "rgb(255, 77, 120)", "rgb(255, 45, 95)"]}


def _lum(c):
    v = [x / 255 for x in c[:3]]
    v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def contrast(a, b):
    x, y = _lum(a), _lum(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


def ratio_over(css, op, ground):
    """A colour (as Chrome writes it, rgb()) at opacity `op` over `ground` (a pixel), against that ground."""
    c = [float(v) for v in re.findall(r"[\d.]+", css or "")[:3]]
    if len(c) < 3 or not ground:
        return 0
    return round(contrast([c[i] * op + ground[i] * (1 - op) for i in range(3)], ground), 2)


def px(img, x, y):
    """The pixel at (x, y), or None where that point is off the picture."""
    x, y = int(x), int(y)
    return img.getpixel((x, y)) if img is not None and 0 <= x < img.width and 0 <= y < img.height else None


def dot_pixels(pg, sel):
    """Each dot on the line in `sel`, read off the screen (one CSS pixel a
    pixel): its middle pixel, the ground 7px above it (between the drawing and
    the line, clear of the line's own dot where the drawing is stopped there),
    and their contrast. The caller scrolls the line into view."""
    d = pg.evaluate(DOTS, sel)
    if not d or not d["dots"]:
        return []
    shot = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
    out = []
    for dot in d["dots"]:
        x, y = int(dot["cx"]), int(dot["cy"])
        if 0 <= x < shot.width and 7 <= y < shot.height:
            fg, bg = shot.getpixel((x, y)), shot.getpixel((x, y - 7))
            out.append({"n": dot["n"], "fg": fg, "bg": bg, "k": round(contrast(fg, bg), 2)})
    return out


def rise_of(fs, dot, frames):
    """A heart rising from `dot`, read on every frame (RISE): it starts at the
    dot, fades in (never whole on its first frame, no frame more than half its
    strength at once), rises about 30px over many frames (none carries a
    quarter of the way), never grows past its 14px, and is gone in about a
    second.

    BY THE FRAMES' OWN CLOCK, each step judged for a frame of ordinary length,
    the first from when the heart set out (WORKING-AGREEMENTS, "A step of a
    glide"): read after a frame seven frames long it is seven frames on, and
    has not hopped. (Main red after #1583, a row older than that rule: one dark
    heart in 32 frames where there are 60, "9.38" in one read.) So it is gone
    between the last frame that had it and the first that did not (`frames`:
    every frame's time, with a heart in it or none)."""
    one = [f for f in fs if fs and f["k"] == fs[0]["k"]]
    if not one or not dot:
        return {"ok": False, "seen": len(one), "dot": bool(dot)}
    at = [one[0]["set"]] + [f["ts"] for f in one]
    long = [max(1.0, (q - p) / (1000 / 60)) for p, q in zip(at, at[1:])]
    pos = [dot["cy"]] + [f["y"] for f in one]
    rise = max(dot["cy"] - f["y"] for f in one)
    steps = [abs(q - p) for p, q in zip(pos, pos[1:])]
    ops = [0.0] + [f["o"] for f in one]
    moving = [n for d, n in zip(steps, long) if d > 0.05]
    after = [t for t in frames if t > at[-1]]
    out = {"frames": len(one), "rise": round(rise, 2), "moving": len(moving), "worth": round(sum(moving), 1),
           "longest": round(max(long), 1), "read": round(max(steps), 2),
           "step": round(max(d / n for d, n in zip(steps, long)), 2), "first": round(one[0]["o"] / long[0], 3),
           "o_step": round(max(abs(q - p) / n for p, q, n in zip(ops, ops[1:], long)), 3),
           "grow": round(max(max(f["w"], f["h"]) for f in one) - 14, 2),
           "life": [round(at[-1] - at[0]), round(after[0] - at[0]) if after else None],
           "from": [round(one[0]["x"] - dot["cx"], 2), round((one[0]["y"] - dot["cy"]) / long[0], 2)]}
    out["ok"] = (26 <= rise <= 34 and out["moving"] >= 8 and out["worth"] >= 20 and out["step"] <= 0.25 * rise
                 and out["first"] < 0.5 and out["o_step"] < 0.5 and out["grow"] <= 0.5
                 and bool(after) and out["life"][0] <= 1150 and out["life"][1] >= 850
                 and abs(out["from"][0]) < 0.6 and -3 < out["from"][1] <= 0.6)
    return out


# On a copy of the database, the site's code with SQLite's cascade OFF
# (SKRIBL_SQLITE_FOREIGN_KEYS=0, the documented opt-out): what goes then goes
# because the code said so. And the reads, as the code sends them, planned
# by SQLite, and how many reads of the likes a page of Home's cards makes.
PROBE = r"""
import json, re, sys
from datetime import datetime, timezone
from app import create_app, db
import sqlalchemy as sa
from sqlalchemy import event
app = create_app()
with app.app_context():
    from social.models import Like, Person, Post
    from social.accounts import delete_person
    from social.posts import drop_post
    from social import likes as L
    fk = db.session.execute(sa.text("PRAGMA foreign_keys")).scalar()
    post_id, person = sys.argv[1], sys.argv[2]
    row = db.session.execute(sa.select(Post).where(Post.public_id == post_id)).scalar_one()
    who = db.session.execute(sa.select(Person).where(Person.handle_key == person)).scalar_one()
    author = db.session.execute(sa.select(Person).where(Person.id == row.person_id)).scalar_one()
    out = {"fk": fk}
    # The reads, as the code makes them (every statement on the likes it
    # sends, with what it sends), planned by SQLite: a page's counts, who
    # liked one, and Activity's.
    rec = []
    def keep(conn, cursor, statement, params, context, executemany):
        if "social_likes" in statement and statement.lstrip().upper().startswith("SELECT"):
            rec.append((statement, params))
    event.listen(db.engine, "before_cursor_execute", keep)
    calls = {}
    with app.test_request_context("/"):
        from social.comments import On
        from social.activity import _likes
        for name, call in (("stats", lambda: L.stats(author, posts=[row.id, row.id + 1])),
                           ("who", lambda: L.who(On(author, post=row), author)),
                           ("activity", lambda: _likes(author, frozenset({-1}), datetime(2026, 1, 1, tzinfo=timezone.utc)))):
            rec.clear()
            call()
            calls[name] = list(rec)
    event.remove(db.engine, "before_cursor_execute", keep)
    conn = db.session.connection()
    out["plans"] = {name: [r[3] for st, params in sent
                           for r in conn.exec_driver_sql("EXPLAIN QUERY PLAN " + st, params).fetchall()]
                    for name, sent in calls.items()}
    out["sent"] = {name: len(sent) for name, sent in calls.items()}
    # Home, as the person whose cookie this is: how many reads of the likes
    # a page of its cards makes.
    seen = []
    def count(conn, cursor, statement, *a):
        if "social_likes" in statement:
            seen.append(statement.split()[0])
    event.listen(db.engine, "before_cursor_execute", count)
    page = app.test_client(use_cookies=False).get("/", headers={"Cookie": sys.argv[3], "X-Forwarded-For": "10.250.1.1"})
    event.remove(db.engine, "before_cursor_execute", count)
    html = page.get_data(as_text=True)
    out["reads"] = seen
    out["cards"] = html.count('class="post-card"')
    out["marked"] = html.count("data-skribl-marks=")
    out["kinds"] = sorted(set(re.findall(r'data-like="/([pb])/', html)))
    # Deleting, with the cascade off: a post with its likes; an account with
    # its likes and every like on what it owned.
    before = db.session.execute(sa.select(sa.func.count()).select_from(Like).where(Like.post_id == row.id)).scalar()
    drop_post(author.public_id, row)
    db.session.commit()
    after = db.session.execute(sa.select(sa.func.count()).select_from(Like).where(Like.post_id == row.id)).scalar()
    out["post"] = [before, after]
    gave = db.session.execute(sa.select(sa.func.count()).select_from(Like).where(Like.person_id == who.id)).scalar()
    owned = db.session.execute(sa.select(sa.func.count()).select_from(Like).where(Like.owner_id == who.id)).scalar()
    delete_person(db.session, who.id)
    db.session.commit()
    gave2 = db.session.execute(sa.select(sa.func.count()).select_from(Like).where(Like.person_id == who.id)).scalar()
    owned2 = db.session.execute(sa.select(sa.func.count()).select_from(Like).where(Like.owner_id == who.id)).scalar()
    out["person"] = [gave, owned, gave2, owned2]
    print(json.dumps(out))
"""


with sync_playwright() as p:
    b = p.chromium.launch()

    # ------------------------------------------------------------------ 1
    if part(1, "the heart and the count, where they are: Home's card, a post's page, a drawing's page"):
        try:
            ann = someone(b, "ann", "Ann Lake")
            bea = someone(b, "bea", "Bea Moss")
            cyd = someone(b, "cyd", "Cyd Park")
            dov = someone(b, "dov", "Dov Reyes")
            p1 = make_post(ann, "Section 1, Ann's")
            p1d = make_post(ann, "Section 1, Ann's, taken down")
            d1 = make_drawing(ann, "Section 1, Ann's drawing", seed=11)
            db_write("update social_posts set taken_down_at = datetime('now') where public_id = ?", (p1d,))


            ctx, pg = browser_as(b, ann)
            go(pg, "/")
            to_middle(pg, card(p1) + " .post-row")
            with_h = pg.evaluate(ROW, card(p1))
            to_middle(pg, card(p1d) + " .post-row")
            without = pg.evaluate(ROW, card(p1d))
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, bea)
            go(pg, "/")
            to_middle(pg, card(p1) + " .post-row")
            rw = pg.evaluate(ROW, card(p1))
            h = pg.evaluate(HEART, card(p1) + " .lk-heart")
            check("on Home's card the heart is in the row under the drawing, after the comments and the repost and before"
                  " the ⋯ (nothing after it): 44px to a finger, the pen's heart 20px, in the comments' own ink and on their"
                  " middle, 6px or more after the repost in a row spread across the column (Bluesky's columns, Nov 28;"
                  " 14px on a post's page), on no ground of its own, a press landing at every edge; none on the"
                  " drawing's line",
                  placed(rw), told(rw))
            check("with nothing liked it stays empty and says so: not pressed, named 'Like', no number at zero; the"
                  " pen's heart (one line drawn round), its blush and ink hidden, its line the row's own ink",
                  h and h["pressed"] == "false" and h["label"] == "Like" and h["n"] is None and not h["digits"]
                  and h["pen"] and h["fill"] == 0 and h["ink"] == 0 and h["line"] == 1
                  and h["lineColor"] == ((rw or {}).get("heart") or {}).get("countInk") and not h["liked"],
                  json.dumps({k: h.get(k) for k in ("pressed", "label", "n", "pen", "fill", "ink", "line", "lineColor")} if h else None))
            check("nothing else moves: a row with the heart is the height of one without (its maker's taken-down card,"
                  " which has none, nor a repost), and the rest keep their order",
                  with_h and without and with_h["h"] == without["h"] == 44
                  and without["kids"] == [k for k in CARD_ROW if k not in ("heart", "repost", "pen")] and with_h["kids"] == CARD_ROW,
                  f"with {with_h and (with_h['kids'], with_h['h'])}; without {without and (without['kids'], without['h'])}")
            go(pg, f"/p/{p1}")
            to_middle(pg, ".post-page > .post-row")
            m = pg.evaluate(META)
            rp = pg.evaluate(ROW, ".post-page")
            hp = pg.evaluate(HEART, PAGE_HEART)
            check("on a post's page the same row under its drawing, the heart in the same place and dress;"
                  " the time-and-plays line as it was, one line, no heart in it",
                  placed(rp, PAGE_ROW) and m and not m["heart"] and abs(m["h"] - m["lh"]) < 0.6 and hp
                  and hp["pressed"] == "false" and hp["label"] == "Like" and hp["n"] is None,
                  told(rp) + f"; meta {m and (m['h'], m['lh'], m['heart'])}")
            go(pg, f"/b/{d1}")
            to_middle(pg, ".post-page > .post-row")
            rd_ = pg.evaluate(ROW, ".post-page")
            hd = pg.evaluate(HEART, PAGE_HEART)
            check("on a drawing's own page (/b/<id>) the same row, the heart in the same place, to its own like",
                  placed(rd_, DRAWING_ROW) and hd and hd["like"] == f"/b/{d1}/like" and hd["label"] == "Like",
                  told(rd_) + f"; like {hd and hd['like']}")
            st1, _ = like(cyd, ("p", p1))
            go(pg, "/")
            one = pg.evaluate(HEART, card(p1) + " .lk-heart")
            like(dov, ("p", p1))
            go(pg, "/")
            two = pg.evaluate(HEART, card(p1) + " .lk-heart")
            check("the count is everyone's: once somebody else likes it a viewer sees 1 beside a heart still empty for"
                  " them ('Like, 1 like'), then 2 ('Like, 2 likes')",
                  st1 == 200 and one and one["n"] == "1" and one["pressed"] == "false" and one["label"] == "Like, 1 like"
                  and not one["liked"] and two and two["n"] == "2" and two["label"] == "Like, 2 likes",
                  f"{one and (one['n'], one['pressed'], one['label'])} then {two and (two['n'], two['label'])}")
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(1, exc)

    # ------------------------------------------------------------------ 2
    if part(2, "a tap likes, the same tap takes it back; one like a person a thing; one request at a time"):
        try:
            cal = someone(b, "cal", "Cal Ito")
            dee = someone(b, "dee", "Dee Holt")
            p2 = make_post(cal, "Section 2, Cal's")
            p2b = make_post(cal, "Section 2, Cal's second")
            ctx, pg = browser_as(b, dee, init=FETCHES)
            go(pg, f"/p/{p2}")
            sel = PAGE_HEART
            tap_heart(pg, sel)
            h = pg.evaluate(HEART, sel)
            kept = likes_on(("p", p2))
            check("a tap on the heart likes it: pressed, named 'Liked, 1 like', 1 beside it, and the site keeps one"
                  " like, theirs",
                  h and h["pressed"] == "true" and h["liked"] and h["label"] == "Liked, 1 like" and h["n"] == "1"
                  and [k[0] for k in kept] == ["dee"],
                  f"{h and (h['pressed'], h['label'], h['n'])}; kept {kept}")
            go(pg, f"/p/{p2}")
            h2 = pg.evaluate(HEART, sel)
            check("it is still liked when the page comes again: the site's word, not the page's",
                  h2 and h2["pressed"] == "true" and h2["n"] == "1" and h2["fill"] == 1 and h2["ink"] == 1,
                  f"{h2 and (h2['pressed'], h2['n'], h2['fill'], h2['ink'])}")
            tap_heart(pg, sel)
            h3 = pg.evaluate(HEART, sel)
            pg.wait_for_timeout(400)
            h3b = pg.evaluate(HEART, sel)
            check("the same tap takes it back: not pressed, 'Like', no number, and the like is gone",
                  h3 and h3["pressed"] == "false" and h3["label"] == "Like" and h3b and h3b["n"] is None
                  and likes_on(("p", p2)) == [],
                  f"{h3 and (h3['pressed'], h3['label'])}, then {h3b and h3b['n']}; kept {likes_on(('p', p2))}")
            sa1, j1 = like(dee, ("p", p2))
            sa2, j2 = like(dee, ("p", p2))
            check("one like a person a thing: liked twice, one is kept and the count says 1",
                  sa1 == 200 and sa2 == 200 and j2.get("liked") is True and j2.get("count") == 1
                  and len(likes_on(("p", p2))) == 1,
                  f"{sa1} {sa2} {j2}; kept {likes_on(('p', p2))}")
            like(dee, ("p", p2), liked=False)
            go(pg, f"/p/{p2}")
            pg.evaluate("() => { window.__lk.max = 0; window.__lk.sent = []; }")
            pg.evaluate("(s) => { const h = document.querySelector(s); h.click(); h.click(); h.click(); }", sel)
            pg.wait_for_timeout(1500)
            three = pg.evaluate(HEART, sel)
            lk3 = pg.evaluate("() => window.__lk")
            kept3 = likes_on(("p", p2))
            pg.evaluate("() => { window.__lk.max = 0; window.__lk.sent = []; }")
            pg.evaluate("(s) => { const h = document.querySelector(s); h.click(); h.click(); }", sel)
            pg.wait_for_timeout(1500)
            two = pg.evaluate(HEART, sel)
            lk2 = pg.evaluate("() => window.__lk")
            kept2 = likes_on(("p", p2))
            check("quick taps end where the last one left it, one request out at a time: three from nothing leave it"
                  " liked (one like kept, the site told once); two more leave it liked as it was (the site told both, in"
                  " order)",
                  three and three["pressed"] == "true" and len(kept3) == 1 and lk3["max"] == 1 and len(lk3["sent"]) == 1
                  and two and two["pressed"] == "true" and len(kept2) == 1 and lk2["max"] == 1
                  and [x and x["liked"] for x in lk2["sent"]] == [False, True],
                  f"three: {three and three['pressed']} kept {len(kept3)} out at once {lk3['max']} sent {lk3['sent']};"
                  f" two: {two and two['pressed']} kept {len(kept2)} out at once {lk2['max']} sent {lk2['sent']}")
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, cal)
            go(pg, f"/p/{p2}")
            tap_heart(pg, sel)
            mine = pg.evaluate(HEART, sel)
            check("you may like your own: its maker's tap likes it",
                  mine and mine["pressed"] == "true" and mine["n"] == "2" and [k[0] for k in likes_on(("p", p2))] == ["dee", "cal"],
                  f"{mine and mine['pressed']}; kept {likes_on(('p', p2))}")
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, dee)
            go(pg, "/")
            pg.locator(card(p2b) + " .lk-heart").scroll_into_view_if_needed()
            tap_heart(pg, card(p2b) + " .lk-heart")
            go(pg, f"/p/{p2b}")
            there = pg.evaluate(HEART, sel)
            check("liked on Home's card, it is liked on its own page too",
                  there and there["pressed"] == "true" and there["n"] == "1",
                  f"{there and (there['pressed'], there['n'])}")
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(2, exc)

    # ------------------------------------------------------------------ 3
    if part(3, "who may like: refused and nothing kept; the limit; a refusal in the page puts the heart back"):
        try:
            eli = someone(b, "eli", "Eli Vance")
            fay = someone(b, "fay", "Fay Dunn")
            gus = someone(b, "gus", "Gus Lowe")
            hal = someone(b, "hal", "Hal Cole")
            ivy = someone(b, "ivy", "Ivy Nash")
            lim = someone(b, "lim", "Lim Soto")
            p3 = make_post(eli, "Section 3, Eli's")
            p3d = make_post(eli, "Section 3, Eli's, taken down")
            d3u = make_drawing(eli, "Section 3, Eli's, unlisted", seed=31, vis="unlisted")
            # A post whose drawing is in the gallery too: still its post's, and liked there.
            p3g = make_post(eli, "Section 3, Eli's, in the gallery", payload=dict(drawing(seed=32), visibility="public"))
            anon = Client()
            anon.get(f"/p/{p3}")
            sa_, ja = anon.post_json(f"/p/{p3}/like", {"liked": True})
            check("signed out, a like is refused (401, signed_out), and nothing is kept",
                  sa_ == 401 and isinstance(ja, dict) and ja.get("error") == "signed_out" and likes_on(("p", p3)) == [],
                  f"{sa_} {ja}")
            c = fay.client()
            c.get(f"/p/{p3}")
            s1, j1 = c.post_json(f"/p/{p3}/like", {"liked": True}, token="")
            c2 = Client(cookies=fay.ctx.cookies(BASE), xff=fay.xff, origin="https://elsewhere.example")
            c2.get(f"/p/{p3}")
            s2, j2 = c2.post_json(f"/p/{p3}/like", {"liked": True})
            check("without the page's token, or from another site, a like is refused as stale (403), nothing kept",
                  s1 == 403 and s2 == 403 and isinstance(j1, dict) and j1.get("error") == "stale"
                  and isinstance(j2, dict) and j2.get("error") == "stale" and likes_on(("p", p3)) == [],
                  f"{s1} {j1}; {s2} {j2}")
            db_write("update social_people set taken_down_at = datetime('now') where handle_key = 'gus'")
            s3, j3 = like(gus, ("p", p3))
            check("somebody taken down cannot like (403, taken_down), nothing kept",
                  s3 == 403 and isinstance(j3, dict) and j3.get("error") == "taken_down" and likes_on(("p", p3)) == [],
                  f"{s3} {j3}")
            block(hal, "eli")
            block(eli, "ivy")
            s4, j4 = like(hal, ("p", p3))
            s5, j5 = like(ivy, ("p", p3))
            check("a block either way closes it: liking the post of somebody you blocked, or who blocked you, is"
                  " refused as gone (404), nothing kept",
                  s4 == 404 and s5 == 404 and j4.get("error") == "gone" and j5.get("error") == "gone"
                  and likes_on(("p", p3)) == [],
                  f"{s4} {j4}; {s5} {j5}")
            db_write("update social_posts set taken_down_at = datetime('now') where public_id = ?", (p3d,))
            s6, _ = like(fay, ("p", p3d))
            s7, _ = like(eli, ("p", p3d))
            ctx, pg = browser_as(b, eli)
            go(pg, "/")
            down_card = pg.evaluate(HEART, card(p3d) + " .lk-heart")
            down_shown = pg.evaluate("(s) => !!document.querySelector(s)", card(p3d))
            go(pg, f"/p/{p3d}")
            down_page = pg.evaluate("() => !!document.querySelector('.lk-heart, [data-like-by]')")
            close_ctx(ctx, pg)
            check("a post taken down takes no likes from anybody, its maker included (404), and shows its maker no"
                  " heart, on Home's card or its page",
                  s6 == 404 and s7 == 404 and likes_on(("p", p3d)) == [] and down_shown and down_card is None
                  and not down_page,
                  f"{s6} {s7}; card shown {down_shown}, heart {down_card}; on its page {down_page}")
            s8, _ = like(fay, ("s", d3u))
            g3 = skribl_of(p3g)
            vis = db("select visibility from skribl_posts where public_id = ?", (g3 or "",))
            s9, _ = like(fay, ("s", g3))
            check("a drawing kept unlisted, and a post's own drawing asked as a drawing (in the gallery, too), take no"
                  " likes (404)",
                  s8 == 404 and s9 == 404 and vis == [("public",)] and likes_on(("s", d3u)) == [] and likes_on(("s", g3)) == [],
                  f"{s8} {s9} (its drawing {vis})")
            s10, j10 = like(fay, ("p", p3), raw={})
            s11, j11 = like(fay, ("p", p3), raw={"liked": "yes"})
            check("a like that is not a yes or a no is refused (400), nothing kept",
                  s10 == 400 and s11 == 400 and likes_on(("p", p3)) == [], f"{s10} {j10}; {s11} {j11}")
            c = lim.client()
            c.get(f"/p/{p3}")
            codes = [c.post_json(f"/p/{p3}/like", {"liked": i % 2 == 0})[0] for i in range(120)]
            s12, j12 = c.post_json(f"/p/{p3}/like", {"liked": True})
            check("likes are limited a person: 120 an hour, likes and taking back alike, then 429 (limited), nothing kept",
                  codes.count(200) == 120 and s12 == 429 and isinstance(j12, dict) and j12.get("error") == "limited"
                  and all(k[0] != "lim" for k in likes_on(("p", p3))),
                  f"{codes.count(200)} answered 200, then {s12} {j12}")
            ctx, pg = browser_as(b, fay)
            go(pg, f"/p/{p3}")
            block(eli, "fay")
            sel = PAGE_HEART
            tap_heart(pg, sel, after=700)
            back = pg.evaluate(HEART, sel)
            said = pg.evaluate(said_where.WORDS)   # the page's own line in view, else the toast (harness/said.py)
            close_ctx(ctx, pg)
            check("refused in the page (blocked after it opened), the heart goes back and the page says why, kindly",
                  back and back["pressed"] == "false" and back["n"] is None
                  and said == "That isn’t here anymore. Reload the page to see what’s new." and likes_on(("p", p3)) == [],
                  f"{back and (back['pressed'], back['n'])}; said {said!r}")
            # REFUSED WHILE THE COUNT IS STILL FADING IN (main's run after
            # #972: the heart went back and its "1" stayed). The count fades
            # in over 0.2s; a refusal landing inside that used to start the
            # fade out, and the fade in's end cancelled it with every other
            # animation on the count, so the count was never taken away. The
            # refusal is held here to land 60, 110 and 160 ms after the tap.
            stuck = {}
            for ms in (60, 110, 160):
                ctx, pg = browser_as(b, lim)
                go(pg, f"/p/{p3}")

                def holding(wait):
                    def held(route):
                        time.sleep(wait / 1000)
                        route.fulfill(status=404, content_type="application/json", body='{"error": "gone"}')
                    return held
                pg.route("**/like", holding(ms))
                tap_heart(pg, sel, after=1200)
                h = pg.evaluate(HEART, sel)
                stuck[ms] = [h and h["pressed"], h and h["n"]]
                close_ctx(ctx, pg)
            check("refused while its count is still fading in (60, 110 and 160 ms after the tap), the heart goes back"
                  " and no count stays", all(v == ["false", None] for v in stuck.values()), json.dumps(stuck))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(3, exc)

    # ------------------------------------------------------------------ 4
    if part(4, "counted by the viewer: a block either way, and anybody taken down, neither shown nor counted"):
        try:
            joy = someone(b, "joy", "Joy Marsh")
            kim = someone(b, "kim", "Kim Ford")
            lee = someone(b, "lee", "Lee Hart")
            moe = someone(b, "moe", "Moe Quinn")
            nia = someone(b, "nia", "Nia Shaw")
            oli = someone(b, "oli", "Oli West")
            p4 = make_post(joy, "Section 4, Joy's")
            for who in (kim, lee, moe):
                like(who, ("p", p4))

            def n_for(who):
                ctx, pg = browser_as(b, who)
                go(pg, "/")
                h1 = pg.evaluate(HEART, card(p4) + " .lk-heart")
                go(pg, f"/p/{p4}")
                h2 = pg.evaluate(HEART, PAGE_HEART)
                by = pg.evaluate(BY)
                close_ctx(ctx, pg)
                return (h1 and h1["n"], h2 and h2["n"], by and by["words"])

            block(nia, "kim")
            seen_nia, seen_oli = n_for(nia), n_for(oli)
            check("a like by somebody the viewer blocked is neither shown nor counted for them, on Home's card and the"
                  " post's page; everybody else counts it",
                  seen_nia[:2] == ("2", "2") and seen_oli[:2] == ("3", "3"), f"nia {seen_nia}; oli {seen_oli}")
            block(moe, "nia")
            seen_nia2 = n_for(nia)
            check("a like by somebody who blocked the viewer, the same",
                  seen_nia2[:2] == ("1", "1"), f"nia {seen_nia2}")
            db_write("update social_people set taken_down_at = datetime('now') where handle_key = 'lee'")
            seen_oli2 = n_for(oli)
            anon_n = re.search(r'class="lk-n">(\d+)<', Client().get(f"/p/{p4}")[1])
            check("a like by somebody taken down counts for nobody, signed out included",
                  seen_oli2[:2] == ("2", "2") and anon_n and anon_n.group(1) == "2",
                  f"oli {seen_oli2}; signed out {anon_n and anon_n.group(1)}")
            block(joy, "kim")
            seen_jo = n_for(joy)
            check("its maker's count and 'Liked by…' leave out the same people (a block, a takedown)",
                  seen_jo == ("1", "1", "Liked by Moe"), f"joy {seen_jo}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(4, exc)

    # ------------------------------------------------------------------ 5
    if part(5, "each like keeps its moment: where the replay was while it played, on the drawing's clock"):
        try:
            pat = someone(b, "pat", "Pat Lin")
            quin = someone(b, "quin", "Quin Roy")
            rui = someone(b, "rui", "Rui Sol")
            sid_ = someone(b, "sid", "Sid Kerr")
            # Six seconds of drawing, so a tap lands well inside it.
            long_ = drawing(n=200, seed=5, step=30)
            p5 = make_post(pat, "Section 5, Pat's slow one", payload=long_)
            p5b = make_post(pat, "Section 5, Pat's second", payload=long_)
            sel = PAGE_HEART
            ctx, pg = browser_as(b, quin)
            go(pg, f"/p/{p5}", wait=0)
            pg.wait_for_function("() => { const art = document.querySelector('.post-page > .post-art');"
                                 " const p = art && window.SkriblInline && SkriblInline.mount(art)[0];"
                                 " return !!p && p.playhead().playing && p.playhead().ms > 600; }", timeout=15000)
            before = pg.evaluate(PLAYHEAD)
            pg.locator(sel).tap()
            after = pg.evaluate(PLAYHEAD)
            pg.wait_for_timeout(700)
            kept = likes_on(("p", p5))
            at = kept[0][1] if kept else None
            check("tapped while the post's drawing plays on its page, the like keeps where the replay was: between the"
                  " playhead read just before the tap and just after",
                  before and after and before["playing"] and at is not None and before["ms"] - 1 <= at <= after["ms"] + 1,
                  f"before {before}, kept {at}, after {after}")
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, rui)
            go(pg, f"/p/{p5b}", wait=0)
            pg.wait_for_function("() => { const art = document.querySelector('.post-page > .post-art');"
                                 " const p = art && window.SkriblInline && SkriblInline.mount(art)[0];"
                                 " return !!p && p.state().loaded; }", timeout=15000)
            pg.evaluate("() => { const p = SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0];"
                        " p.seek(0); p.setRate(4); window.__t0 = performance.now(); p.play(); }")
            pg.wait_for_timeout(400)
            before4, wall = pg.evaluate("() => [(" + PLAYHEAD + ")(), performance.now() - window.__t0]")
            pg.locator(sel).tap()
            after4 = pg.evaluate(PLAYHEAD)
            pg.wait_for_timeout(700)
            kept4 = likes_on(("p", p5b))
            at4 = kept4[0][1] if kept4 else None
            check("watched at 4x, the moment is the drawing's, not the watcher's: between the reads either side of the"
                  " tap, and well past the time spent watching",
                  at4 is not None and before4 and after4 and before4["ms"] - 1 <= at4 <= after4["ms"] + 1
                  and at4 >= 2 * wall,
                  f"before {before4} ({round(wall)} ms watched), kept {at4}, after {after4}")
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, sid_)
            go(pg, "/")
            pg.locator(card(p5) + " .lk-heart").scroll_into_view_if_needed()
            tap_heart(pg, card(p5) + " .lk-heart")
            still_at = [k for k in likes_on(("p", p5)) if k[0] == "sid"]
            go(pg, f"/p/{p5b}", wait=0)
            pg.wait_for_function("() => { const art = document.querySelector('.post-page > .post-art');"
                                 " const p = art && window.SkriblInline && SkriblInline.mount(art)[0];"
                                 " return !!p && p.playhead().playing && p.playhead().ms > 300; }", timeout=15000)
            pg.evaluate("() => SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0].pause()")
            paused = pg.evaluate(PLAYHEAD)
            tap_heart(pg, sel)
            paused_at = [k for k in likes_on(("p", p5b)) if k[0] == "sid"]
            close_ctx(ctx, pg)
            check("tapped while it is still (Home's card before Play) or paused, a like keeps no moment, and counts all"
                  " the same",
                  still_at == [("sid", None)] and paused and not paused["playing"] and paused["ms"] > 0
                  and paused_at == [("sid", None)] and len(likes_on(("p", p5))) == 2,
                  f"still {still_at}; paused at {paused} kept {paused_at}")
            ups = []
            for raw, want in ((-5, None), (10 ** 12, None), ("1200", None), (True, None), (1234.6, 1235), (0, 0),
                              (24 * 3600 * 1000, 24 * 3600 * 1000), (24 * 3600 * 1000 + 1, None)):
                like(sid_, ("p", p5), liked=False)
                like(sid_, ("p", p5), raw={"liked": True, "at_ms": raw})
                got = [k[1] for k in likes_on(("p", p5)) if k[0] == "sid"]
                ups.append((raw, want, got))
            check("the site keeps only a moment it can: a whole number of ms from 0 to a day (rounded); anything else is"
                  " no moment, the like kept all the same",
                  all(got == [want] for _, want, got in ups), json.dumps(ups))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(5, exc)

    # ------------------------------------------------------------------ 6
    if part(6, "kind, never jumpy: the heart draws and fills, fades back; the count fades, the heart's button grows round it"):
        try:
            rae = someone(b, "rae", "Rae Oaks")
            sam = someone(b, "sam", "Sam Pike")
            tam = someone(b, "tam", "Tam Gray")
            p6 = make_post(rae, "Section 6, Rae's")
            p6z = make_post(rae, "Section 6, Rae's, nobody's yet")
            p6r = make_post(rae, "Section 6, Rae's, for Reduce Motion")
            like(tam, ("p", p6))
            like(tam, ("p", p6r))
            sel = PAGE_HEART

            def frames(pg, ms=900):
                pg.locator(sel).scroll_into_view_if_needed()
                pg.wait_for_timeout(200)
                pg.evaluate(HSAMPLE, [sel, ms])
                pg.wait_for_timeout(60)
                pg.locator(sel).tap()
                pg.wait_for_timeout(ms + 200)
                return pg.evaluate("() => window.__hf")

            ctx, pg = browser_as(b, sam)
            go(pg, f"/p/{p6}")
            fs = frames(pg)
            offs = [f["off"] for f in fs]
            # (A step is judged for a frame of ordinary length, by the frames' own clock, and a glide by the time it took, where a hop is one frame: a page held up
            #  had carried 0.418 of the line in one read, and main's lanes were red of it, Dec 30.)
            steps = [abs(q["off"] - p["off"]) * 16.7 / max(16.7, q["ts"] - p["ts"]) for p, q in zip(fs, fs[1:])]

            def took(key):
                first, last = fs[0][key], fs[-1][key]
                left = max((f["ts"] for f in fs if abs(f[key] - first) <= 0.02), default=0)
                return min((f["ts"] for f in fs if f["ts"] > left and abs(f[key] - last) <= 0.02), default=left) - left
            took = {k: round(took(k)) for k in ("off", "fill", "line")} if len(fs) > 2 else {}
            end = fs[-1] if fs else {}
            check("liked, the blush line draws itself round over many frames (none carries a third of it), the blush"
                  " fills behind it and the grey line fades under it; the heart's box never grows or moves",
                  took.get("off", 0) > 130 and max(steps or [1]) <= 0.34 and took["fill"] > 60 and took["line"] > 60
                  and end.get("off") == 0 and end.get("fill") == 1 and end.get("line") == 0 and end.get("ink") == 1
                  and all(spread(fs, k) < 0.5 for k in ("x", "y", "w", "h")),
                  f"{len(fs)} frames: drawing on {len([o for o in offs if 0.02 < o < 0.98])}, biggest {round(max(steps or [0]), 3)}; ms taken {took};"
                  f" box moved {[spread(fs, k) for k in ('x', 'y', 'w', 'h')]}")
            fs = frames(pg)
            moving = [f for f in fs if 0.03 < f["ink"] < 0.97]
            gone_at = next((f["t"] for f in fs if f["ink"] < 0.01 and f["fill"] < 0.01 and f["line"] > 0.99), None)
            start_at = next((f["t"] for f in fs if f["ink"] < 0.99), None)
            check("taken back, the blush and its line fade in about a fifth of a second, nothing un-drawing (the line"
                  " whole while it fades), and the grey line comes back; the box never moves",
                  len(moving) >= 3 and all(f["off"] < 0.01 for f in fs if f["ink"] > 0.05)
                  and faded([f["fill"] for f in fs]) >= 3 and faded([f["line"] for f in fs]) >= 3
                  and gone_at is not None and start_at is not None and gone_at - start_at <= 450
                  and all(spread(fs, k) < 0.5 for k in ("x", "y", "w", "h")),
                  f"fading on {len(moving)} frames, un-drawn while showing {[f['off'] for f in fs if f['ink'] > 0.05 and f['off'] >= 0.01][:3]};"
                  f" gone in {gone_at and start_at is not None and gone_at - start_at} ms")
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, sam, reduced=True)
            go(pg, f"/p/{p6r}")
            fs = frames(pg)
            shown = [f for f in fs if f["ink"] > 0.03]
            check("under Reduce Motion nothing draws: the blush line is whole from its first frame and fades in where it"
                  " sits, the box never moving",
                  faded([f["ink"] for f in fs]) >= 2 and shown and all(f["dash"] == "none" or f["off"] < 0.01 for f in shown)
                  and fs[-1]["ink"] == 1 and all(spread(fs, k) < 0.5 for k in ("x", "y", "w", "h")),
                  f"fading in on {faded([f['ink'] for f in fs])} frames; dash {shown and shown[0]['dash']} off {shown and shown[0]['off']}")
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, sam)
            go(pg, f"/p/{p6z}")
            # A CHECK THAT COULD NOT SEE LOOKS AGAIN (verify_socialfollow's HELD, and why). The row's glide is
            # a fifth of a second: a runner that paints nothing for longer than a tenth shows it in three frames
            # with one long step, and a glide that was right reads as a hop (the branch's first run with the
            # site's suites on PostgreSQL, Dec 23, postgresql 9/10: "Share {'frames': 3, 'step': 8.45, 'way':
            # 11.55}", a PostgreSQL busy beside the browser; 114/114 here on both engines). The like and its
            # taking back leave the post as it was, so the pair is read again, three times at the most, and the
            # last is judged as it stands. A glide that IS cut loses no frames, and is red the first time.
            for look6 in (1, 2, 3):
                fs = frames(pg)
                fs2 = frames(pg)
                gap6 = max([q["t"] - p_["t"] for one in (fs, fs2) for p_, q in zip(one, one[1:])] or [0])
                if gap6 <= 100:
                    break
                print(f"  (the count's glide, look {look6}: the browser painted nothing for {gap6} ms"
                      f"{', looking again' if look6 < 3 else ''})")
            g = glide_of([f["sw"] for f in fs], [f["ts"] for f in fs])
            ns = [f["n"] for f in fs if f["n"] is not None]
            g2 = glide_of([f["sw"] for f in fs2], [f["ts"] for f in fs2])
            ns2 = [f["n"] for f in fs2 if f["n"] is not None]
            first_move = next((i for i, f in enumerate(fs2) if abs(f["sw"] - fs2[0]["sw"]) > 0.3), None)
            first_fade = next((i for i, f in enumerate(fs2) if f["n"] is not None and f["n"] < 0.97), None)
            check("a count that comes fades in, and the heart's button grows to hold it, Share and the rest of the row"
                  " moving along over many frames (none carries half the way), the heart itself never moving; one that"
                  " goes fades first, then the row comes back the same way",
                  faded(ns) >= 2 and g["way"] >= 6 and g["frames"] >= 4 and g["step"] <= 0.5 * g["way"]
                  and faded(ns2) >= 2 and g2["way"] >= 6 and g2["frames"] >= 4 and g2["step"] <= 0.5 * g2["way"]
                  and first_fade is not None and first_move is not None and first_fade < first_move
                  and spread(fs + fs2, "x") < 0.5,
                  f"comes: fading {faded(ns)}, Share {g}; goes: fading {faded(ns2)}, Share {g2},"
                  f" fade from frame {first_fade}, room from {first_move}; the heart moved {spread(fs + fs2, 'x')}")
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, tam, reduced=True)
            go(pg, f"/p/{p6z}")
            fs = frames(pg)
            ns = [f["n"] for f in fs if f["n"] is not None]
            gr = glide_of([f["sw"] for f in fs])
            close_ctx(ctx, pg)
            check("under Reduce Motion a count that comes fades in, and nothing glides: the button takes its width at once",
                  faded(ns) >= 2 and gr["way"] >= 6 and gr["frames"] == 1,
                  f"fading {faded(ns)}; Share {gr}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(6, exc)

    # ------------------------------------------------------------------ 7
    if part(7, "signed out: the heart is there; a tap raises the sheet that says how; Sign in comes back"):
        try:
            tia = someone(b, "tia", "Tia Ruiz")
            uma = someone(b, "uma", "Uma Vale")
            vee = someone(b, "vee", "Vee Ames")
            p7 = make_post(tia, "Section 7, Tia's")
            d7 = make_drawing(tia, "Section 7, Tia's drawing", seed=71)
            like(vee, ("p", p7))
            ctx, pg = browser_as(b, None)
            go(pg, f"/p/{p7}")
            sel = PAGE_HEART
            h = pg.evaluate(HEART, sel)
            check("signed out, the heart is there with its count, not pressed, and it asks for a sheet",
                  h and h["pressed"] == "false" and h["n"] == "1" and h["out"] and h["like"] is None and h["hit"],
                  f"{h and (h['pressed'], h['n'], h['out'], h['hit'])}")
            pg.locator(sel).tap()
            pg.wait_for_timeout(600)
            o = pg.evaluate(OUT)
            check("a tap raises the small sheet, in a sheet's paper: 'Like this drawing?', 'Sign in, and a tap on the"
                  " heart lets Tia know you like it.', Not now and Sign in",
                  o and o["open"] and o["role"] == "dialog" and o["paper"] == SHEET_PAPER["light"]
                  and o["title"] == "Like this drawing?"
                  and o["lede"] == "Sign in, and a tap on the heart lets Tia know you like it."
                  and o["acts"] == ["Not now", "Sign in"],
                  json.dumps(o))
            pg.locator("#likeOutSheet .post-sheet-acts [data-make-close]").tap()
            pg.wait_for_timeout(700)
            o2 = pg.evaluate(OUT)
            back = pg.evaluate("() => document.activeElement && document.activeElement.classList.contains('lk-heart')")
            check("Not now puts it away and gives the heart its focus back; nothing is liked",
                  o2 and not o2["open"] and back and len(likes_on(("p", p7))) == 1, f"open {o2 and o2['open']}, focus on the heart {back}")
            check("Sign in goes to signing in, with this page to come back to",
                  o and o["href"] == f"/signin?next=/p/{p7}", f"{o and o['href']}")
            go(pg, f"/b/{d7}")
            pg.locator(sel).tap()
            pg.wait_for_timeout(600)
            od = pg.evaluate(OUT)
            close_ctx(ctx, pg)
            check("on a drawing's own page too, naming its maker, and coming back to it",
                  od and od["open"] and od["lede"] == "Sign in, and a tap on the heart lets Tia know you like it."
                  and od["href"] == f"/signin?next=/b/{d7}", json.dumps(od))
            # Uma, signed out in her own browser (her passkey is in it), taps the
            # heart, then Sign in, then her passkey.
            upg = uma.pg
            upg.goto(BASE + "/you")
            with upg.expect_navigation(timeout=15000):
                upg.click("form[action$='/signout'] button", timeout=5000)
            go(upg, f"/p/{p7}")
            upg.locator(sel).tap()
            upg.wait_for_timeout(600)
            tap_to(upg, upg.locator("#likeOutSheet .post-sheet-acts a"))
            try:
                with upg.expect_navigation(timeout=20000):
                    upg.click("[data-passkey=signin]", timeout=5000)
                ready(upg)
            except Exception:  # noqa: BLE001 -- not landing is the row's red
                pass
            upg.wait_for_timeout(1200)
            landed = urllib.parse.urlparse(upg.url).path
            hu = upg.evaluate(HEART, sel)
            check("signed in from there, they land on the same page, and the heart waits: not pressed, nothing liked for"
                  " them",
                  landed == f"/p/{p7}" and hu and hu["pressed"] == "false" and hu["like"]
                  and all(k[0] != "uma" for k in likes_on(("p", p7))),
                  f"landed {landed}; heart {hu and (hu['pressed'], hu['like'])}; kept {likes_on(('p', p7))}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(7, exc)

    # ------------------------------------------------------------------ 8
    if part(8, "'Liked by…', the maker's alone, the others only: its words, faces and sheet; nobody else is shown who"):
        try:
            vic = someone(b, "vic", "Vic Bryn")
            likers = [someone(b, h, n) for h, n in (("wes", "Wes Abel"), ("xia", "Xia Chen"), ("yan", "Yan Dray"),
                                                    ("zed", "Zed Eck"), ("abe", "Abe Finch"))]
            faces = {who.handle: give_face(who, 80 + i) for i, who in enumerate(likers)}
            p8 = make_post(vic, "Section 8, Vic's")
            p8z = make_post(vic, "Section 8, Vic's, nobody's yet")
            moments = {"wes": 6000, "xia": None, "yan": 72500, "zed": 3723000, "abe": 0}
            said = []
            ctx, pg = browser_as(b, vic)
            for who in likers:
                like(who, ("p", p8), at=moments[who.handle])
                db_write("update social_likes set created_at = datetime('now', ?) where person_id ="
                         " (select id from social_people where handle_key = ?)",
                         (f"-{10 - len(said)} minutes", who.handle))
                go(pg, f"/p/{p8}")
                by = pg.evaluate(BY)
                said.append(by and by["words"])
            check("its maker sees 'Liked by…' under the time-and-plays line, newest first: 'Liked by Wes', 'Liked by Xia"
                  " and Wes', 'Liked by Yan, Xia and Wes', then two names and how many more",
                  said == ["Liked by Wes", "Liked by Xia and Wes", "Liked by Yan, Xia and Wes",
                           "Liked by Zed, Yan and 2 others", "Liked by Abe, Zed and 3 others"], json.dumps(said))
            by = pg.evaluate(BY)
            m = pg.evaluate(META)
            check("the newest three faces, theirs, and the whole line one target (44px tall, painted) under the line,"
                  " opening a sheet",
                  by and by["faces"] == [f"/s/{faces[h]}/poster" for h in ("abe", "zed", "yan")] and by["h"] >= 44
                  and by["hit"] and by["popup"] == "dialog" and by["id"] == "liked" and m and by["top"] >= m["bottom"],
                  json.dumps(by))
            pg.locator("[data-like-by]").tap()
            pg.wait_for_timeout(700)
            sh = pg.evaluate(SHEET)
            want = [("Abe Finch", "@abe", "0:00"), ("Zed Eck", "@zed", "1:02:03"), ("Yan Dray", "@yan", "1:12"),
                    ("Xia Chen", "@xia", None), ("Wes Abel", "@wes", "0:06")]
            check("the sheet of who, Make's own (its paper, the people on one card): 'Liked by', newest first, each with"
                  " their face, name, @handle and when, and the moment their heart landed where one was kept, its dot"
                  " the heart's blush; 'Only you can see who liked it.'",
                  sh and sh["open"] and sh["role"] == "dialog" and sh["paper"] == SHEET_PAPER["light"]
                  and sh["card"] == ROW_BG["light"] and sh["title"] == "Liked by"
                  and [(r["name"], r["handle"], r["at"]) for r in sh["rows"]] == want
                  and all(r["when"] for r in sh["rows"]) and all((r["dot"] == HEART_INK["light"]) == (r["at"] is not None) for r in sh["rows"])
                  and [r["face"] for r in sh["rows"]] == [f"/s/{faces[h]}/poster" for h in ("abe", "zed", "yan", "xia", "wes")]
                  and sh["note"] == "Only you can see who liked it.",
                  json.dumps(sh)[:600])
            tap_to(pg, pg.locator("#likeSheet .lk-row").first)
            check("a row opens their page", urllib.parse.urlparse(pg.url).path == "/@abe", pg.url)
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, likers[0])
            go(pg, f"/p/{p8}")
            html = pg.content()
            other = pg.evaluate("() => ({ by: !!document.querySelector('[data-like-by]'), sheet: !!document.getElementById('likeSheet') })")
            close_ctx(ctx, pg)
            check("the instrument: a name is found where a person could read it, and not where its letters sit inside a key",
                  readable("Xia", "<b>Liked by Xia and Wes</b>") and readable("Xia", '"name": "Xia Chen"') and readable("@xia", '<a href="/@xia">')
                  and readable("Xia", "Liked by Yan, Xia and Wes") and not readable("Xia", 'content="q7XiaB0_kPz"')
                  and not readable("Xia", "/s/Xia4kd9Qz_w/poster") and not readable("Xia", 'nonce="a-Xia-b"'),
                  "in words, in a quoted name, in a link: found; inside a token, an id and a nonce: not")
            names = [n for n in ("@xia", "@yan", "@zed", "@abe", "Xia", "Yan Dray", "Zed Eck", "Abe Finch") if readable(n, html)]
            check("nobody else is shown who: on a liker's own view there is no 'Liked by…', no sheet of who, and none of"
                  " the others' names or handles anywhere in the page",
                  not other["by"] and not other["sheet"] and not names, f"{other}; names in the page {names}")
            ctx, pg = browser_as(b, vic)
            go(pg, f"/p/{p8}")
            sel = PAGE_HEART
            tap_heart(pg, sel)
            by1 = pg.evaluate(BY)
            pg.locator("[data-like-by]").tap()
            pg.wait_for_timeout(600)
            rows1 = [r["handle"] for r in (pg.evaluate(SHEET) or {}).get("rows", [])]
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(500)
            tap_heart(pg, sel)
            by2 = pg.evaluate(BY)
            rows2 = [r["handle"] for r in (pg.evaluate(SHEET) or {}).get("rows", [])]
            check("its maker's own like leaves the line as it was, the others only (\"Liked by Abe, Zed and 3 others\","
                  " their faces, none of the maker's: the owner's A, Nov 14, the filled heart says it), and their row"
                  " is in the sheet at once; taken back, their row goes and the line stays the same, with no reload",
                  by1 and by1["words"] == "Liked by Abe, Zed and 3 others"
                  and by1["faces"] == [f"/s/{faces[h]}/poster" for h in ("abe", "zed", "yan")] and rows1[:1] == ["@vic"]
                  and by2 and by2["words"] == "Liked by Abe, Zed and 3 others" and "@vic" not in rows2,
                  f"{by1 and by1['words']} {by1 and by1['faces']} {rows1[:2]}; {by2 and by2['words']} {rows2[:2]}")
            go(pg, f"/p/{p8z}")
            none_yet = pg.evaluate(BY)
            pg.locator(sel).scroll_into_view_if_needed()
            pg.evaluate(BSAMPLE, 900)
            tap_heart(pg, sel, after=1100)
            bf = pg.evaluate("() => window.__bf")
            alone = pg.evaluate(BY)
            still_ = glide_of([f["acts"] for f in bf if f["acts"] is not None])
            liked_ = pg.evaluate("(s) => document.querySelector(s).getAttribute('aria-pressed')", sel)
            go(pg, f"/p/{p8z}")
            alone_later = pg.evaluate(BY)
            check("when its maker is the only one who liked it there is no line at all, before and after a reload, and"
                  " their like moves nothing under it: the filled heart says it",
                  none_yet is None and alone is None and alone_later is None and liked_ == "true"
                  and still_["way"] == 0 and still_["frames"] == 0,
                  f"before {none_yet}; after {alone and alone['words']}; reloaded {alone_later and alone_later['words']};"
                  f" heart pressed {liked_}; under it {still_}")
            # THE LINE'S ROOM: somebody else's like comes while the maker looks;
            # their own tap (taking theirs back) answers with the line as it
            # now stands, which opens; then theirs goes, and the maker's tap
            # (liking again) closes it.
            like(likers[0], ("p", p8z))
            pg.evaluate(BSAMPLE, 900)
            tap_heart(pg, sel, after=1100)
            bf = pg.evaluate("() => window.__bf")
            came = pg.evaluate(BY)
            hs = [f["h"] for f in bf if f.get("there")]
            acts = glide_of([f["acts"] for f in bf if f["acts"] is not None])
            check("when somebody else's like came meanwhile, the maker's own tap brings the line, the others only"
                  " ('Liked by Wes'), its room opening over many frames (what is under it glides down, never in one frame)",
                  came and came["words"] == "Liked by Wes" and len(set(round(x) for x in hs)) >= 4
                  and acts["way"] >= 30 and acts["frames"] >= 4 and acts["step"] <= 0.5 * acts["way"],
                  f"after {came and came['words']}; heights {len(set(round(x) for x in hs))}; under it {acts}")
            like(likers[0], ("p", p8z), liked=False)
            pg.evaluate(BSAMPLE, 900)
            tap_heart(pg, sel, after=1100)
            bf = pg.evaluate("() => window.__bf")
            acts2 = glide_of([f["acts"] for f in bf if f["acts"] is not None])
            went = pg.evaluate(BY)
            close_ctx(ctx, pg)
            check("and when theirs went, the maker's tap closes the line's room the same way and the line is gone",
                  went is None and acts2["way"] >= 30 and acts2["frames"] >= 4 and acts2["step"] <= 0.5 * acts2["way"],
                  f"after {went}; under it {acts2}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(8, exc)

    # ------------------------------------------------------------------ 9
    if part(9, "Activity: a like is a row; likes never light the dot; grouped; Earlier one a post; the landing"):
        try:
            nell = someone(b, "nell", "Nell Ward")
            otto = someone(b, "otto", "Otto Lund")
            piet = someone(b, "piet", "Piet Mol")
            rosa = someone(b, "rosa", "Rosa Vidal")
            sven = someone(b, "sven", "Sven Aho")
            fo, fp, fr = give_face(otto, 91), give_face(piet, 92), give_face(rosa, 93)
            p9a = make_post(nell, "Section 9, Nell's first")
            p9b = make_post(nell, "Section 9, Nell's second")
            d9 = make_drawing(nell, "Section 9, Nell's drawing", seed=94)
            ctx, pg = browser_as(b, nell)
            go(pg, "/activity")       # nothing yet: seen from now
            like(otto, ("p", p9a))
            go(pg, "/")
            bell = pg.evaluate(DOT, "a.top-bell")
            close_ctx(ctx, pg)
            dctx, dpg = browser_as(b, nell, screen="desk")
            go(dpg, "/")
            rail = dpg.evaluate(DOT, "nav.nav a.tab-activity")
            close_ctx(dctx, dpg)
            check("a like never lights the bell's dot: with only a like new, no dot on a phone's bell nor a desk's rail",
                  bell is False and rail is False, f"bell {bell}, rail {rail}")
            ctx, pg = browser_as(b, nell)
            go(pg, "/activity")
            secs = pg.evaluate(ROWS)
            new = next((s["rows"] for s in secs if s["sec"] == "New"), [])
            r0 = new[0] if new else {}
            check("it waits in Activity under New, with its own dot: 'Otto liked your post', when, their face wearing a"
                  " small liked heart (painted), the post's small picture, and no words of its own",
                  len(new) == 1 and r0.get("say") == "Otto liked your post" and r0.get("isNew")
                  and r0.get("mark") == HEART_INK["light"] and r0.get("when") and r0.get("faces") == [f"/s/{fo}/poster"]
                  and r0.get("badge") and r0["badge"]["painted"] and r0["badge"]["ink"] == HEART_INK["light"]
                  and r0["badge"]["fill"] == BLUSH and r0["badge"]["inkOp"] == 1 and r0["badge"]["fillOp"] == 1
                  and f"/s/{skribl_of(p9a)}/poster" in (r0.get("pic") or "") and r0.get("peek") is None,
                  json.dumps(r0)[:400])
            check("the row opens the post at 'Liked by…' (#liked)", r0.get("href") == f"/p/{p9a}#liked", r0.get("href"))
            like(piet, ("p", p9a))
            like(rosa, ("p", p9a))
            like(sven, ("p", p9b))
            go(pg, "/activity")
            secs = pg.evaluate(ROWS)
            new = next((s["rows"] for s in secs if s["sec"] == "New"), [])
            earlier = next((s["rows"] for s in secs if s["sec"] == "Earlier"), [])
            ra = next((r for r in new if r["href"].startswith(f"/p/{p9a}")), {})
            check("several since you last looked on one post are one row, the newest face in front ('Rosa and Piet liked"
                  " your post'); another post its own row; what came before under Earlier",
                  ra.get("say") == "Rosa and Piet liked your post" and ra.get("front") == f"/s/{fr}/poster"
                  and sorted(ra.get("faces") or []) == sorted([f"/s/{fr}/poster", f"/s/{fp}/poster"])
                  and any(r["say"] == "Sven liked your post" for r in new)
                  and [r["say"] for r in earlier] == ["Otto liked your post"],
                  f"new {[r['say'] for r in new]} front {ra.get('front')}; earlier {[r['say'] for r in earlier]}")
            like(nell, ("p", p9a))
            go(pg, "/activity")
            secs = pg.evaluate(ROWS)
            new = next((s["rows"] for s in secs if s["sec"] == "New"), [])
            earlier = next((s["rows"] for s in secs if s["sec"] == "Earlier"), [])
            check("a like says no words, so Earlier keeps likes one row a post too ('Rosa and 2 others liked your post');"
                  " and you never see yourself, your own like on your own post in no row and no count",
                  [r["say"] for r in earlier if r["href"].startswith(f"/p/{p9a}#liked")] == ["Rosa and 2 others liked your post"]
                  and not any("Nell" in r["say"] for r in new + earlier) and not any(r["href"].startswith(f"/p/{p9a}#liked") for r in new),
                  f"new {[r['say'] for r in new]}; earlier {[r['say'] for r in earlier]}")
            block(nell, "sven")
            like(otto, ("s", d9))
            go(pg, "/activity")
            secs = pg.evaluate(ROWS)
            every = [r for s in secs for r in s["rows"]]
            dr = next((r for r in every if r["href"].startswith(f"/b/{d9}")), {})
            check("somebody hidden from you is in no row: blocked, Sven's like is gone from the list",
                  not any("Sven" in r["say"] for r in every), json.dumps([r["say"] for r in every]))
            check("a like on a drawing shown outside a post is a row too, opening its own page at 'Liked by…'",
                  dr.get("say") == "Otto liked your post" and dr.get("href") == f"/b/{d9}#liked"
                  and f"/s/{d9}/poster" in (dr.get("pic") or ""), json.dumps(dr)[:300])
            c = piet.client()
            c.get(f"/p/{p9b}")
            c.post_json(f"/p/{p9b}/comments", {"words": "Section 9, Piet says something"})
            go(pg, "/")
            lit = pg.evaluate(DOT, "a.top-bell")
            close_ctx(ctx, pg)
            check("comments still light the dot: something said is new", lit is True, f"bell {lit}")
            ctx, pg = browser_as(b, nell, init=LANDING)
            go(pg, "/activity")
            row = pg.locator("a.act-row", has_text="liked your post").first
            href = row.get_attribute("href")
            tap_to(pg, row)
            try:
                ready(pg)
            except Exception:  # noqa: BLE001
                pass
            pg.wait_for_function("() => window.__lfDone === true", timeout=20000)
            lf = pg.evaluate("() => window.__lf")
            vh = pg.evaluate("() => innerHeight")
            close_ctx(ctx, pg)
            landed = [f for f in lf if f.get("landed")]
            ops = [f["op"] for f in landed]
            # Where it sits while its tint fades (the page's own jump to the
            # address's #liked, as it arrives, is the browser's, not a motion).
            tops = [f["top"] for f in landed if 0.03 < f["op"] < 0.97]
            check("a like row lands on the post with 'Liked by…' in view, glowing in the note's tint, then the tint fades"
                  " over many frames where it sits, nothing moving",
                  href and href.endswith("#liked") and landed and landed[0]["bg"] == TINT["light"]
                  and faded(ops) >= 8 and ops[-1] < 0.05 and tops and 0 <= tops[-1] and landed[-1]["bottom"] <= vh
                  and spread([{"t": t} for t in tops], "t") < 0.5,
                  f"{href}; landed {len(landed)} frames, tint {landed and landed[0]['bg']}, fading {faded(ops)},"
                  f" last {ops and ops[-1]}; at {tops and tops[-1]} of {vh}, moved {spread([{'t': t} for t in tops], 't')}")
            ctx, pg = browser_as(b, nell, reduced=True, init=LANDING)
            go(pg, f"/p/{p9a}#liked", wait=300)
            pg.wait_for_function("() => window.__lfDone === true", timeout=20000)
            lf = pg.evaluate("() => window.__lf")
            close_ctx(ctx, pg)
            landed = [f for f in lf if f.get("landed")]
            tops = [f["top"] for f in landed if 0.03 < f["op"] < 0.97]
            check("under Reduce Motion it lands the same: the tint fades where it sits, nothing moving",
                  landed and faded([f["op"] for f in landed]) >= 8 and tops and spread([{"t": t} for t in tops], "t") < 0.5
                  and 0 <= tops[-1] and landed[-1]["bottom"] <= 874,
                  f"fading {faded([f['op'] for f in landed])}; moved {spread([{'t': t} for t in tops], 't')}")
            # WITH NO LINE TO LAND ON (the owner's A, Nov 14: the line names the
            # others, and when its maker is the only one who liked it there is
            # none): a like row opened after that like went (Activity read a
            # moment before) lands on the post's heart, the page's #liked then,
            # in view where the line would be.
            p9c = make_post(nell, "Section 9, Nell's third")
            like(nell, ("p", p9c))
            like(otto, ("p", p9c))
            ctx, pg = browser_as(b, nell)
            go(pg, "/activity")
            row = pg.locator(f'a.act-row[href="/p/{p9c}#liked"]').first
            like(otto, ("p", p9c), liked=False)
            tap_to(pg, row)
            try:
                ready(pg)
            except Exception:  # noqa: BLE001
                pass
            pg.wait_for_timeout(800)
            hl = pg.evaluate("""() => { const t = document.querySelector(':target'), h = document.querySelector('.post-page > .post-row .lk-heart');
              const r = h ? h.getBoundingClientRect() : null, bar = document.querySelector('.post-page .ans-bar');
              const at = r ? document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) : null;
              return { at: location.pathname + location.hash, heart: !!t && t === h, target: t ? (t.className || t.tagName) : null,
                       line: !!document.querySelector('[data-like-by]'), pressed: h ? h.getAttribute('aria-pressed') : null,
                       y: Math.round(scrollY), top: r ? Math.round(r.top) : null, bottom: r ? Math.round(r.bottom) : null, vh: innerHeight,
                       painted: !!at && !!h && h.contains(at), bar: bar ? Math.round(bar.getBoundingClientRect().top) : null }; }""")
            close_ctx(ctx, pg)
            # IN VIEW IS WHAT IS ASKED, NOT THAT THE PAGE SCROLLED: since the Calm
            # Post Page (Nov 20) a post with nothing under it fits one screen, so
            # there is nothing to scroll (the page was long enough to need it until
            # then, and the row asked for a scroll). The heart painted where it
            # stands, on the screen and above a phone's answer bar.
            check("with no line to land on (its maker the only one who liked it, the other like gone since Activity was"
                  " read), a like row lands on the post's heart: the page's #liked, in view (painted where it stands, on"
                  " the screen and above the answer bar at its foot), the filled heart saying it",
                  hl["at"] == f"/p/{p9c}#liked" and hl["heart"] and not hl["line"] and hl["pressed"] == "true"
                  and hl["painted"] and hl["top"] is not None and 0 <= hl["top"] and hl["bar"] is not None
                  and hl["bottom"] <= hl["bar"] <= hl["vh"],
                  json.dumps(hl))
            ctx, pg = browser_as(b, nell, screen="desk")
            go(pg, "/activity")
            sub = pg.evaluate("() => document.querySelector('.act-head .page-sub').textContent")
            close_ctx(ctx, pg)
            fresh = someone(b, "wren", "Wren Ash")
            ctx, pg = browser_as(b, fresh)
            go(pg, "/activity")
            empty = pg.evaluate("() => (document.querySelector('.act-empty-words') || {}).textContent")
            close_ctx(ctx, pg)
            # Since follows (the follow mock, Nov 13) the same lines say follows too,
            # since reposts (the reposts mock, Nov 14) reposts, and since mentions
            # (the mentions mock, Nov 15) mentions.
            check("Activity's words say likes (and, since Nov 19, draw-backs): 'Who followed you, liked or reposted your"
                  " posts, said something on them or drew back on them, and who replied to you or mentioned you.', and with"
                  " nothing yet 'When someone follows you, likes or reposts your post, says something on it, draws back on"
                  " it, replies to you or mentions you, you’ll see it here.'",
                  sub == "Who followed you, liked or reposted your posts, said something on them or drew back on them, and who replied to you or mentioned you."
                  and empty == "When someone follows you, likes or reposts your post, says something on it, draws back on it, replies to you or mentions you, you’ll see it here.",
                  f"{sub!r}; {empty!r}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(9, exc)

    # ------------------------------------------------------------------ 10
    if part(10, "deleting takes the likes, in code: a post, a drawing, an account"):
        try:
            ora = someone(b, "ora", "Ora Penn")
            pip = someone(b, "pip", "Pip Rand")
            p10 = make_post(ora, "Section 10, Ora's")
            d10 = make_drawing(ora, "Section 10, Ora's drawing", seed=101)
            like(pip, ("p", p10))
            like(ora, ("p", p10))
            like(pip, ("s", d10))
            c = ora.client()
            c.get(f"/p/{p10}")
            sd, _ = c.post_json(f"/p/{p10}/delete", {})
            c.get(f"/b/{d10}")
            sdd, _ = c.post_json(f"/b/{d10}/delete", {})
            check("a post deleted through its ⋯ goes with its likes, and a drawing deleted from its own page with its"
                  " likes (a drawing's likes have no cascade under them: only the code takes them)",
                  sd == 200 and sdd == 200 and db("select count(*) from social_likes l join social_people p on"
                                                   " p.id = l.owner_id where p.handle_key = 'ora'") == [(0,)],
                  f"{sd} {sdd}; left {db('select post_id, drawing_id from social_likes where owner_id = (select id from social_people where handle_key = ?)', ('ora',))}")
            qua = someone(b, "qua", "Qua Senn")
            rex = someone(b, "rex", "Rex Tam")
            p10b = make_post(rex, "Section 10, Rex's")
            p10c = make_post(qua, "Section 10, Qua's")
            like(qua, ("p", p10b))
            like(rex, ("p", p10c))
            # its passkey shown first, as the site asks before an account goes (harness/proving.py)
            proving.prove(qua.pg, BASE)
            c = qua.client()
            c.get("/you/delete")
            st, _ = c.post_form("/you/delete", {"confirm": "qua"})
            left = db("select count(*) from social_likes l where l.person_id not in (select id from social_people)"
                      " or l.owner_id not in (select id from social_people)")
            check("an account deleted goes with its likes and every like on what it made",
                  st == 200 and left == [(0,)] and likes_on(("p", p10b)) == [], f"{st}; left {left}")
            # With the cascade off, on a copy: the code alone.
            sly = someone(b, "sly", "Sly Uhl")
            tex = someone(b, "tex", "Tex Vo")
            p10d = make_post(sly, "Section 10, Sly's")
            p10f = make_post(sly, "Section 10, Sly's second")
            p10e = make_post(tex, "Section 10, Tex's")
            d10t = make_drawing(tex, "Section 10, Tex's drawing", seed=102)
            like(tex, ("p", p10d))
            like(sly, ("p", p10d))
            like(sly, ("p", p10e), at=600)
            like(tex, ("p", p10e))
            like(tex, ("p", p10f), at=900)  # theirs, on what somebody else made
            like(sly, ("s", d10t))       # on what they made that no post takes with it
            copy = os.path.join(TMP, "probe.db")
            src = OWN.connect()
            dst = sqlite3.connect(copy)
            src.backup(dst)
            src.close()
            dst.close()
            home_as = "; ".join(f"{c['name']}={c['value']}" for c in sly.ctx.cookies(BASE))
            probe = subprocess.run([sys.executable, "-c", PROBE, p10d, "tex", home_as], cwd=ROOT, capture_output=True, text=True,
                                   timeout=180, env=dict(ENV, DATABASE_URL=f"sqlite:///{copy}", SKRIBL_SQLITE_FOREIGN_KEYS="0"))
            try:
                out = json.loads(probe.stdout.strip().splitlines()[-1])
            except Exception:  # noqa: BLE001
                out = {"err": (probe.stderr or probe.stdout)[-600:]}
            PROBED = out
            check("with SQLite's cascade off (SKRIBL_SQLITE_FOREIGN_KEYS=0, on a copy) a post goes with its likes, by"
                  " the code (posts.drop_post)",
                  out.get("fk") == 0 and out.get("post") and out["post"][0] == 2 and out["post"][1] == 0,
                  json.dumps({k: v for k, v in out.items() if k != "plans"})[:400])
            check("...and an account with its likes (one on somebody else's post) and every like on what it made (one on"
                  " a drawing no post takes with it), by the code (accounts.delete_person)",
                  out.get("person") and out["person"][0] >= 2 and out["person"][1] >= 2 and out["person"][2:] == [0, 0],
                  json.dumps(out.get("person") or out.get("err")))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(10, exc)

    # ------------------------------------------------------------------ 11
    if part(11, "the data: the chain on a populated database; one like a person a thing; the reads on their indexes"):
        try:
            mdb = os.path.join(TMP, "chain-likes.db")
            # The chain's head before likes (its migration's down_revision), and
            # the likes' own migration.
            BEFORE, LIKES = "c276c1445bc1", "a81c5c4dde3a"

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
            con.execute("insert into social_posts (id, public_id, person_id, words, skribl_id, created_at)"
                        " values (10, 'P1', 1, 'hi', 'S1', ?)", (then,))
            con.commit()
            con.close()
            # Up to the likes' own migration first: what it adds is read there,
            # and what the chain added since (the map's step 4) after it.
            up2 = chain("upgrade", LIKES)
            idx = {r[0]: r[1] for r in at("select name, sql from sqlite_master where type = 'index' and tbl_name = 'social_likes'")}
            cols = [r[1] for r in at("pragma table_info(social_likes)")]
            sql = (at("select sql from sqlite_master where name = 'social_likes'") or [[""]])[0][0] or ""
            check("the site's chain on a database with people and posts in it adds social_likes (who, on a post or a"
                  " drawing, whose, when in the replay, when), its five indexes and its CHECK, touching nothing else",
                  up1.returncode == 0 and up2.returncode == 0
                  and cols == ["id", "post_id", "drawing_id", "owner_id", "person_id", "at_ms", "created_at"]
                  and set(idx) == {"ix_social_likes_person_post", "ix_social_likes_person_drawing", "ix_social_likes_post_created",
                                   "ix_social_likes_drawing_created", "ix_social_likes_owner_created"}
                  and "UNIQUE" in (idx.get("ix_social_likes_person_post") or "") and "UNIQUE" in (idx.get("ix_social_likes_person_drawing") or "")
                  and "ck_social_likes_on_one" in sql and at("select count(*) from social_posts") == [(1,)],
                  f"up {up1.returncode}/{up2.returncode} {up2.stderr.strip().splitlines()[-1:] if up2.returncode else ''};"
                  f" cols {cols}; indexes {sorted(idx)}")
            con = sqlite3.connect(mdb)
            errs = []
            for vals in ((1, 10, None), (1, 10, None), (2, 10, "S9"), (2, None, None)):
                try:
                    con.execute("insert into social_likes (person_id, post_id, drawing_id, owner_id, created_at)"
                                " values (?, ?, ?, 1, ?)", vals + (then,))
                    errs.append("kept")
                except owndb.IntegrityError as e:
                    errs.append(str(e).split(":")[0])
            con.rollback()
            con.close()
            check("one like a person a thing (a second is refused), and a like is on exactly one thing (both, or neither,"
                  " refused)", errs == ["kept", "UNIQUE constraint failed", "CHECK constraint failed", "CHECK constraint failed"],
                  json.dumps(errs))
            up3 = chain("upgrade", "head")
            idx3 = {r[0] for r in at("select name from sqlite_master where type = 'index' and tbl_name = 'social_likes'")}
            check("...and up to the chain's head three indexes more: who liked, newest first (a profile's Likes tab, the"
                  " map's step 4), and for likes on comments (the comment thread, step 2) once a person a comment, and a"
                  " comment's likes newest first; the likes and every post kept",
                  up3.returncode == 0 and idx3 == set(idx) | {"ix_social_likes_person_created", "ix_social_likes_person_comment",
                                                              "ix_social_likes_comment_created"}
                  and at("select count(*) from social_posts") == [(1,)],
                  f"up {up3.returncode} {up3.stderr.strip().splitlines()[-1:] if up3.returncode else ''}; indexes {sorted(idx3)}")
            # ON A COMMENT (the comment thread, step 2): its column, the CHECK's third kind, and going down refusing
            # while one is there.
            con = sqlite3.connect(mdb)
            con.execute("insert into social_comments (id, public_id, post_id, owner_id, person_id, words, created_at)"
                        " values (100, 'C1', 10, 1, 1, 'hey', ?)", (then,))
            con.commit()
            c_errs = []
            for vals in ((2, None, None, 100), (2, None, None, 100), (1, 10, None, 100), (1, None, None, None)):
                try:
                    con.execute("insert into social_likes (person_id, post_id, drawing_id, comment_id, owner_id, created_at)"
                                " values (?, ?, ?, ?, 1, ?)", vals + (then,))
                    con.commit()
                    c_errs.append("kept")
                except owndb.IntegrityError as e:
                    con.rollback()
                    c_errs.append(str(e).split(":")[0])
            con.close()
            held = chain("downgrade", "3b76663f9417")
            whole = (at("select count(*) from social_likes where comment_id is not null") == [(1,)]
                     and not at("select 1 from sqlite_master where name like '_alembic_tmp%'"))
            con = sqlite3.connect(mdb)
            con.execute("delete from social_likes where comment_id is not null")
            con.execute("delete from social_comments")
            con.commit()
            con.close()
            check("...a like on a comment: one a person a comment, on exactly one thing (a comment and a post together, or"
                  " nothing, refused); and the chain refuses to go down while one is there, saying so, the table whole",
                  c_errs == ["kept", "UNIQUE constraint failed", "CHECK constraint failed", "CHECK constraint failed"]
                  and held.returncode != 0 and "stay at 5beec18dc5fe" in (held.stderr or "") and whole,
                  f"{c_errs}; down {held.returncode} {(held.stderr or '').strip().splitlines()[-1:]}; whole {whole}")
            # THE EYE (Nov 14): the head's posts carry the site's flag for a
            # drawing hidden from the Gallery; a post there before is in it.
            post_cols3 = [r[1] for r in at("pragma table_info(social_posts)")]
            hid3 = at("select public_id, gallery_hidden_at from social_posts") if "gallery_hidden_at" in post_cols3 else None
            check("...and its posts gain the eye's column (gallery_hidden_at, the eye on your own Gallery tab), every post"
                  " kept and in the Gallery (none hidden)",
                  # (the eye's column after taken_down_at; the reposts' columns, Nov 14, after it)
                  up3.returncode == 0 and "gallery_hidden_at" in post_cols3
                  and post_cols3[post_cols3.index("gallery_hidden_at") - 1] == "taken_down_at" and hid3 == [("P1", None)],
                  f"columns {post_cols3}; {hid3}")
            down = chain("downgrade", BEFORE)
            gone = at("select name from sqlite_master where tbl_name = 'social_likes'")
            post_cols4 = [r[1] for r in at("pragma table_info(social_posts)")]
            check("taken back down, the chain drops the table and its indexes, and the eye's column, every post kept",
                  down.returncode == 0 and gone == [] and at("select public_id from social_posts") == [("P1",)]
                  and "gallery_hidden_at" not in post_cols4,
                  f"down {down.returncode} {down.stderr.strip().splitlines()[-1:] if down.returncode else ''}; left {gone};"
                  f" posts' columns {post_cols4}")
            out = locals().get("PROBED") or {}
            if not out:
                ova = someone(b, "ova", "Ova Ruhr")
                pex = someone(b, "pex", "Pex Iles")
                p11 = make_post(ova, "Section 11, Ova's")
                like(pex, ("p", p11), at=600)
                like(ova, ("p", p11))
                for i in range(6):
                    make_post(ova, f"Section 11, Ova's {i}")
                make_drawing(ova, "Section 11, Ova's drawing", seed=111)
                copy = os.path.join(TMP, "probe11.db")
                src = OWN.connect()
                dst = sqlite3.connect(copy)
                src.backup(dst)
                src.close()
                dst.close()
                home_as = "; ".join(f"{c['name']}={c['value']}" for c in ova.ctx.cookies(BASE))
                probe = subprocess.run([sys.executable, "-c", PROBE, p11, "pex", home_as], cwd=ROOT, capture_output=True, text=True,
                                       timeout=180, env=dict(ENV, DATABASE_URL=f"sqlite:///{copy}", SKRIBL_SQLITE_FOREIGN_KEYS="0"))
                try:
                    out = json.loads(probe.stdout.strip().splitlines()[-1])
                except Exception:  # noqa: BLE001
                    out = {"err": (probe.stderr or probe.stdout)[-600:]}
            plans = out.get("plans") or {}
            check("the reads, as the code sends them, are searches on their own indexes (SQLite's own plan): a page's"
                  " counts and who liked one by the thing, Activity's by whose and when (since you last looked, and"
                  " before)",
                  any("ix_social_likes_post_created (post_id=?)" in s for s in plans.get("stats", []))
                  and any("ix_social_likes_post_created (post_id=?)" in s for s in plans.get("who", []))
                  and any("ix_social_likes_owner_created (owner_id=? AND created_at>?)" in s for s in plans.get("activity", []))
                  and any("ix_social_likes_owner_created (owner_id=? AND created_at<?)" in s for s in plans.get("activity", []))
                  and not any(s.startswith("SCAN social_likes") for v in plans.values() for s in v),
                  json.dumps(plans or out.get("err"))[:600])
            check("Home's feed asks for its cards' likes in one grouped read, their moments for the dots with it: a page"
                  " of posts, Ova's drawing shown from the Pad not among them (Home is posts only), cards with dots"
                  " among them",
                  out.get("reads") == ["SELECT"] and (out.get("cards") or 0) >= 5 and out.get("kinds") == ["p"]
                  and (out.get("marked") or 0) >= 1,
                  json.dumps({k: out.get(k) for k in ("reads", "cards", "kinds", "marked", "err")})[:400])
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(11, exc)

    # ------------------------------------------------------------------ 12
    if part(12, "words and marks: every page with likes, phone and desk, light and dark"):
        try:
            una = someone(b, "una", "Una Bell")
            vid = someone(b, "vid", "Vid Cruz")
            wyn = someone(b, "wyn", "Wyn Dale")
            give_face(vid, 121)
            p12 = make_post(una, "Section 12, Una's")
            p12b = make_post(vid, "Section 12, Vid's")
            make_post(wyn, "Section 12, Wyn's, nobody's yet")
            like(vid, ("p", p12), at=4200)
            like(wyn, ("p", p12))
            like(una, ("p", p12))
            like(una, ("p", p12b))
            lows, smalls, fields, marks, read, tints, sits = [], [], [], [], 0, [], []
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    tag = f"{screen}/{scheme}"
                    got = []
                    ctx, pg = browser_as(b, una, screen=screen, scheme=scheme)
                    go(pg, "/")
                    pg.locator(card(p12b)).scroll_into_view_if_needed()
                    pg.wait_for_timeout(200)
                    got.append(("Home", pg.evaluate(READ)))
                    marks += [(tag, "Home", m) for m in pg.evaluate(MARKS)]
                    # The heart sits as built on this screen too (the census
                    # above leaves Skribl's line to Skribl's suites): read
                    # after it, so its scroll moves nothing it reads.
                    to_middle(pg, card(p12b) + " .post-row")
                    sits.append((tag, "Home's card", pg.evaluate(ROW, card(p12b)), CARD_ROW))
                    go(pg, f"/p/{p12}#liked", wait=200)
                    tints.append((tag, pg.evaluate(LK_TINT)))
                    pg.wait_for_timeout(3000)
                    got.append(("a post's page", pg.evaluate(READ)))
                    marks += [(tag, "post", m) for m in pg.evaluate(MARKS)]
                    to_middle(pg, ".post-page > .post-row")
                    sits.append((tag, "a post's page", pg.evaluate(ROW, ".post-page"), PAGE_ROW))
                    pg.locator("[data-like-by]").click()
                    pg.wait_for_timeout(700)
                    got.append(("the sheet of who", pg.evaluate(READ, "#likeSheet")))
                    marks += [(tag, "sheet", m) for m in pg.evaluate(MARKS) if m["what"] == "sheet dot"]
                    go(pg, "/activity")
                    got.append(("Activity", pg.evaluate(READ)))
                    marks += [(tag, "Activity", m) for m in pg.evaluate(MARKS)]
                    close_ctx(ctx, pg)
                    ctx, pg = browser_as(b, None, screen=screen, scheme=scheme)
                    go(pg, f"/p/{p12}")
                    pg.locator(PAGE_HEART).click()
                    pg.wait_for_timeout(700)
                    got.append(("the signed-out sheet", pg.evaluate(READ, "#likeOutSheet")))
                    marks += [(tag, "signed out", m) for m in pg.evaluate(MARKS)]
                    close_ctx(ctx, pg)
                    for where, r in got:
                        read += r["read"]
                        lows += [f"{tag} {where}: {x}" for x in r["low"]]
                        smalls += [f"{tag} {where}: {x}" for x in r["small"]]
                        fields += [f"{tag} {where}: {x}" for x in r["fields"]]
                    check(f"every word at 4.5:1 or more on what is painted behind it, {tag}: Home, a post's page with"
                          " 'Liked by…' (landed), its sheet, Activity with likes, the signed-out sheet",
                          all(r["read"] > 0 for _, r in got) and not any(r["low"] for _, r in got),
                          f"read {[(w, r['read'], r['lowest']) for w, r in got]}; low {[x for _, r in got for x in r['low']][:3]}")
            check("every target 44px or more and no text field under 16px, on all of them",
                  not smalls and not fields, f"small {smalls[:4]}; fields {fields[:3]}")
            off = [f"{t} {w}: {told(rw)}" for t, w, rw, kids in sits if not placed(rw, kids)]
            check("the heart sits as built on every screen, light and dark, on Home's card and a post's page: in the row"
                  " after the comments, their ink and middle, 44px to a finger where a press lands, 14px after them on"
                  " a post's page, 6px or more in a card's row spread across the column",
                  len(sits) == 8 and not off, f"{len(sits)} read; off {off[:2]}")
            kinds = {m["what"] for _, _, m in marks}
            weak = [(t, w, m) for t, w, m in marks if m["k"] < (4.5 if m.get("word") else 3)]
            lines = [m["k"] for _, _, m in marks if not m.get("word")]
            counts = [m["k"] for _, _, m in marks if m.get("word")]
            check("the heart's marks at 3:1 or more on their ground, light and dark: its line on the card or the page,"
                  " empty and liked; Activity's small heart; the sheet's dot; and the heart's count, a"
                  " word, at 4.5:1",
                  {"card empty", "card liked", "page empty", "page liked", "badge liked", "sheet dot", "count"} <= kinds
                  and not weak,
                  f"kinds {sorted(kinds)}; under {weak[:3]}; lowest mark {min(lines, default=None)}, lowest count"
                  f" {min(counts, default=None)}")
            check("a landed 'Liked by…' reads 4.5:1 or more on the note's tint, its names and its words, light and dark",
                  len(tints) == 4 and all(t and t["words"] >= 4.5 and t["name"] and t["name"] >= 4.5 for _, t in tints),
                  json.dumps(tints))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(12, exc)

    # ------------------------------------------------------------------ 14
    if part(14, "the dots on the line: a like's moment, where the line puts it; doubles redder; nobody hidden; Home's card"):
        try:
            mae = someone(b, "mae", "Mae Orr")
            sky = someone(b, "sky", "Sky Lund")
            ted = someone(b, "ted", "Ted Rowe")
            by = {h: someone(b, h, n) for h, n in (("fen", "Fen Ash"), ("gil", "Gil Hart"), ("hux", "Hux Bell"),
                                                   ("ike", "Ike Dorn"), ("jem", "Jem Ford"), ("kai", "Kai Lowe"),
                                                   ("lux", "Lux Penn"), ("ned", "Ned Quay"), ("oda", "Oda Reis"),
                                                   ("pia", "Pia Sand"), ("rio", "Rio Tate"))}
            # Sixteen seconds of drawing, and its moments: one alone at 0:05 and
            # 0:09, two together at 0:12, three at 0:14; Ned's with none; and
            # three by people Sky is not shown: Oda (Sky blocked), Pia (blocked
            # Sky) and Rio (taken down).
            p14 = make_post(mae, "Section 14, Mae's", payload=drawing(n=400, step=40))
            p14d = make_post(mae, "Section 14, Mae's, taken down", payload=drawing(n=400, step=40, seed=3))
            # The same drawing, liked as often by the same people, with no
            # moments: a line that never had a dot, to measure against.
            p14n = make_post(mae, "Section 14, Mae's, no moments", payload=drawing(n=400, step=40))
            moments = {"fen": 5000, "gil": 9000, "hux": 12000, "ike": 12000, "jem": 14000, "kai": 14000,
                       "lux": 14000, "ned": None, "oda": 3000, "pia": 7000, "rio": 10500}
            for h, at in moments.items():
                like(by[h], ("p", p14), at=at)
                like(by[h], ("p", p14d), at=at)
                like(by[h], ("p", p14n))
            block(sky, "oda")
            block(by["pia"], "sky")
            db_write("update social_people set taken_down_at = datetime('now') where handle_key = 'rio'")
            db_write("update social_posts set taken_down_at = datetime('now') where public_id = ?", (p14d,))
            SKY_SEES = [(5000, "1"), (9000, "1"), (12000, "2"), (14000, "3")]
            seen = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    tag = f"{screen}/{scheme}"
                    ctx, pg = browser_as(b, sky, screen=screen, scheme=scheme)
                    go(pg, f"/p/{p14}", wait=0)
                    pg.wait_for_function(PLAYER_LOADED, timeout=15000)
                    pg.evaluate("() => SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0].pause()")
                    pg.locator(".post-page > .post-art .skribl-inline-line").scroll_into_view_if_needed()
                    pg.wait_for_timeout(400)
                    page_ = pg.evaluate(DOTS, ".post-page > .post-art")
                    heads = []
                    for at, _ in SKY_SEES:
                        pg.evaluate("(ms) => SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0].seek(ms)", at)
                        pg.wait_for_timeout(60)
                        heads.append(pg.evaluate(DOTS, ".post-page > .post-art")["head"])
                    page_px = dot_pixels(pg, ".post-page > .post-art")
                    go(pg, "/")
                    # On a card the line waits until the drawing is played
                    # (the calm card, Nov 13): played and paused, it is open.
                    pg.locator(card(p14) + " .skribl-inline").scroll_into_view_if_needed()
                    pg.evaluate("(s) => SkriblInline.mount(document.querySelector(s))[0].toggle()", card(p14) + " .post-art")
                    pg.wait_for_timeout(800)
                    pg.evaluate("(s) => { const p = SkriblInline.mount(document.querySelector(s))[0];"
                                " if (p.state().state === 'playing') p.toggle(); }", card(p14) + " .post-art")
                    pg.locator(card(p14) + " .skribl-inline-line").scroll_into_view_if_needed()
                    pg.wait_for_timeout(400)
                    card_ = pg.evaluate(DOTS, card(p14))
                    card_px = dot_pixels(pg, card(p14))
                    close_ctx(ctx, pg)
                    seen[tag] = {"page": page_, "heads": heads, "page_px": page_px, "card": card_, "card_px": card_px}
            ph = seen["phone/light"]
            want = [round(at / ph["page"]["play"] * ph["page"]["w"], 2) for at, _ in SKY_SEES]
            check("on a post's page, one small dot a like at its moment, 6px, on the drawing's line itself (the quiet"
                  " one, since Jan 2), where the line puts that moment (where its own dot is at it):"
                  " a phone and a desk alike",
                  all(len(s["page"]["dots"]) == 4 and all(d["w"] == 6 and d["h"] == 6 and abs(d["above"] + 10) < 0.6
                                                          for d in s["page"]["dots"])
                      and all(h is not None and abs(d["x"] - h) < 0.6 for d, h in zip(s["page"]["dots"], s["heads"]))
                      for s in seen.values())
                  and all(abs(d["x"] - x) < 0.6 for d, x in zip(ph["page"]["dots"], want)),
                  json.dumps({t: [[d["x"] for d in s["page"]["dots"]], s["heads"]] for t, s in seen.items()})[:700])
            check("likes that land together are one dot, the same size, a step redder: two, then three or more; never"
                  " bigger and never a number",
                  all([d["n"] for d in s[k]["dots"]] == [n for _, n in SKY_SEES] and not any(d["words"] for d in s[k]["dots"])
                      for s in seen.values() for k in ("page", "card")),
                  json.dumps({t: [d["n"] for d in s["page"]["dots"]] for t, s in seen.items()}))
            weak = [(t, k, p) for t, s in seen.items() for k in ("page_px", "card_px") for p in s[k] if p["k"] < 3]
            inks = {t: [d["bg"] for d in s["page"]["dots"]] + [d["bg"] for d in s["card"]["dots"]] for t, s in seen.items()}
            check("the colours, (b): on light #e64a78, #e33157 and #d11a32, on dark #ff6f91, #ff4d78 and #ff2d5f, one,"
                  " two and three or more; each 3:1 or more against what is painted behind it, read off the screen's"
                  " pixels, on a post's page and Home's card, a phone and a desk",
                  all(inks[t] == [DOT_INK[t.split("/")[1]][i] for i in (0, 0, 1, 2)] * 2 for t in seen)
                  and all(len(s["page_px"]) == 4 and len(s["card_px"]) == 4 for s in seen.values()) and not weak,
                  json.dumps({"read": {t: {k[:4]: {n: min(p["k"] for p in s[k] if p["n"] == n) for n in "123"
                                                   if any(p["n"] == n for p in s[k])} for k in ("page_px", "card_px")}
                                       for t, s in seen.items()},
                              "inks": {t: sorted(set(v)) for t, v in inks.items()}, "under": weak[:3]}))
            cw = seen["phone/light"]["card"]
            check("Home's card shows the same dots on its line once played (it waits until then), where its own line"
                  " puts each moment",
                  [d["n"] for d in cw["dots"]] == [n for _, n in SKY_SEES]
                  and all(abs(d["x"] - at / cw["play"] * cw["w"]) < 0.6 for d, (at, _) in zip(cw["dots"], SKY_SEES))
                  and json.loads(cw["marks"] or "[]") == json.loads(ph["page"]["marks"] or "[]"),
                  json.dumps({"card": [d["x"] for d in cw["dots"]], "w": cw["w"], "marks": cw["marks"]}))
            sent = json.loads(ph["page"]["marks"] or "[]")
            ctx, pg = browser_as(b, ted)
            go(pg, f"/p/{p14}")
            ted_sees = pg.evaluate(DOTS, ".post-page > .post-art")
            ted_n = pg.evaluate(HEART, PAGE_HEART)
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, sky)
            go(pg, f"/p/{p14}")
            sky_n = pg.evaluate(HEART, PAGE_HEART)
            close_ctx(ctx, pg)
            check("a like with no moment has no dot, and nobody hidden from the viewer has one, as they have no count:"
                  " not Ned's (no moment), Oda's (Sky blocked her), Pia's (she blocked Sky) or Rio's (taken down);"
                  " somebody else is shown Oda's and Pia's, never Rio's",
                  sent == [{"ms": 5000, "n": 1}, {"ms": 9000, "n": 1}, {"ms": 12000, "n": 2}, {"ms": 14000, "n": 3}]
                  and sky_n and sky_n["n"] == "8"
                  and [d["x"] for d in ted_sees["dots"]] and len(ted_sees["dots"]) == 6
                  and json.loads(ted_sees["marks"]) == [{"ms": 3000, "n": 1}, {"ms": 5000, "n": 1}, {"ms": 7000, "n": 1},
                                                        {"ms": 9000, "n": 1}, {"ms": 12000, "n": 2}, {"ms": 14000, "n": 3}]
                  and ted_n and ted_n["n"] == "10",
                  json.dumps({"sky": sent, "sky_count": sky_n and sky_n["n"], "ted": ted_sees["marks"],
                              "ted_count": ted_n and ted_n["n"]}))
            check("dots say where, never who: the page sends each moment and how many and nothing more, and no dot"
                  " carries a word",
                  all(set(m) == {"ms", "n"} for m in sent) and not any(d["words"] for d in ph["page"]["dots"])
                  and not any(h in (ph["page"]["marks"] or "") for h in ("fen", "gil", "hux", "Fen", "Gil")),
                  ph["page"]["marks"])
            ctx, pg = browser_as(b, mae)
            go(pg, "/")
            down_card = pg.evaluate(DOTS, card(p14d))
            go(pg, f"/p/{p14d}")
            down_page = pg.evaluate(DOTS, ".post-page > .post-art")
            close_ctx(ctx, pg)
            check("nothing taken down has dots: its maker's own card and page send no moments and show none",
                  down_card and down_page and not down_card["marks"] and not down_page["marks"]
                  and down_card["dots"] == [] and down_page["dots"] == [],
                  json.dumps({"card": down_card and down_card["marks"], "page": down_page and down_page["marks"]}))
            # YOUR OWN DOT: Ugo likes it while it plays (a dot where he tapped,
            # fading in), takes it back (fading out), and likes it while it is
            # still (no dot).
            ugo = someone(b, "ugo", "Ugo Vane")
            ctx, pg = browser_as(b, ugo)
            go(pg, f"/p/{p14}", wait=0)
            pg.wait_for_function(PLAYER_LOADED, timeout=15000)
            pg.evaluate("() => { const p = SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0];"
                        " p.pause(); p.seek(6000); p.play(); }")
            pg.wait_for_timeout(300)
            pg.evaluate(DOT_OPS, ".post-page > .post-art")
            tap_heart(pg, PAGE_HEART, after=500)
            came = pg.evaluate("() => window.__do")
            kept = [k[1] for k in likes_on(("p", p14)) if k[0] == "ugo"]
            mine = pg.evaluate(DOTS, ".post-page > .post-art")
            pg.evaluate("() => SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0].pause()")
            pg.evaluate(DOT_OPS, ".post-page > .post-art")
            tap_heart(pg, PAGE_HEART, after=500)
            went = pg.evaluate("() => window.__do")
            after = pg.evaluate(DOTS, ".post-page > .post-art")
            tap_heart(pg, PAGE_HEART, after=500)
            still = pg.evaluate(DOTS, ".post-page > .post-art")
            close_ctx(ctx, pg)
            mx = round(kept[0] / mine["play"] * mine["w"], 2) if kept and kept[0] is not None else None
            new = [d for d in mine["dots"] if mx is not None and abs(d["x"] - mx) < 0.6]
            check("your own like moves your dot with your heart: liked while it plays, a dot comes where you tapped,"
                  " fading in; taken back, it fades out and is gone; liked while it is still, no dot",
                  kept and kept[0] is not None and 6000 < kept[0] < 7500 and len(mine["dots"]) == 7 and len(new) == 1
                  and faded(came.get("new", [])) >= 2 and faded(went.get("gone", [])) >= 2
                  and len(after["dots"]) == 6 and len(still["dots"]) == 6,
                  json.dumps({"kept": kept, "dots": [d["x"] for d in mine["dots"]], "want": mx, "in": came.get("new", [])[:8],
                              "out": went.get("gone", [])[:8], "then": len(after["dots"]), "still": len(still["dots"])}))
            # A DOT TAKES NO TAP: a finger where one is painted lands on the
            # line it is on, which shows the drawing there.
            ctx, pg = browser_as(b, sky)
            go(pg, f"/p/{p14}", wait=0)
            pg.wait_for_function(PLAYER_LOADED, timeout=15000)
            pg.evaluate("() => SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0].pause()")
            pg.locator(".post-page > .post-art .skribl-inline-line").scroll_into_view_if_needed()
            pg.wait_for_timeout(300)
            dd = pg.evaluate(DOTS, ".post-page > .post-art")
            d2 = dd["dots"][1] if len(dd["dots"]) > 1 else None
            if d2:
                pg.touchscreen.tap(d2["cx"], d2["cy"])
                pg.wait_for_timeout(400)
            at2 = pg.evaluate(PLAYHEAD)
            # NOTHING ELSE MOVES: the line with its dots, the same drawing's
            # line that never had one (as many likes, none with a moment), and
            # the first line again once its dots are taken away.
            before_ = pg.evaluate(LINE_BOXES, ".post-page > .post-art")
            pg.evaluate("() => SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0].marks([])")
            pg.wait_for_timeout(400)
            without = pg.evaluate(LINE_BOXES, ".post-page > .post-art")
            gone = pg.evaluate(DOTS, ".post-page > .post-art")
            go(pg, f"/p/{p14n}", wait=0)
            pg.wait_for_function(PLAYER_LOADED, timeout=15000)
            pg.evaluate("() => SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0].pause()")
            pg.locator(".post-page > .post-art .skribl-inline-line").scroll_into_view_if_needed()
            pg.wait_for_timeout(300)
            never = pg.evaluate(LINE_BOXES, ".post-page > .post-art")
            never_dots = pg.evaluate(DOTS, ".post-page > .post-art")
            never_n = pg.evaluate(HEART, PAGE_HEART)
            close_ctx(ctx, pg)
            check("a dot takes no tap: a finger where it is painted lands on the line it is on, which shows the"
                  " drawing at that moment",
                  d2 and all(d["bar"] for d in dd["dots"]) and at2 and not at2["playing"]
                  and abs(at2["ms"] - 9000) < 0.02 * dd["play"] + 60,
                  json.dumps({"dot": d2, "then": at2}))
            check("nothing else moves for the dots: the drawing, the line, the heart, the scrubber, mute and loop and the"
                  " words under them are where they are on the same drawing's line that never had a dot (as many"
                  " likes, none with a moment), and where they were once its dots are taken away",
                  gone["dots"] == [] and before_ == without and never_dots["dots"] == [] and not never_dots["marks"]
                  and never_n and never_n["n"] == "8" and before_ == never,
                  json.dumps({"with": before_, "never": never, "taken": without})[:700])
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(14, exc)

    # ------------------------------------------------------------------ 15
    if part(15, "the hearts that rise: from each dot as the replay reaches it, kind; a glow under Reduce Motion; calm"):
        try:
            via = someone(b, "via", "Via Wolde")
            wim = someone(b, "wim", "Wim Xu")
            xan = someone(b, "xan", "Xan Young")
            yul = someone(b, "yul", "Yul Zane")
            zoe = someone(b, "zoe", "Zoe Abbott")
            p15 = make_post(via, "Section 15, Via's", payload=drawing(n=400, step=40))
            like(wim, ("p", p15), at=5000)
            like(xan, ("p", p15), at=9000)
            like(yul, ("p", p15), at=12000)
            like(zoe, ("p", p15), at=12000)
            like(via, ("p", p15), at=12000)
            sel = ".post-page > .post-art"
            glides, colours, stays = {}, {}, {}
            for scheme in ("light", "dark"):
                ctx, pg = browser_as(b, wim, scheme=scheme)
                go(pg, f"/p/{p15}", wait=0)
                pg.wait_for_function(PLAYER_LOADED, timeout=15000)
                pg.evaluate("() => SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0].pause()")
                pg.locator(sel + " .skribl-inline-line").scroll_into_view_if_needed()
                pg.wait_for_timeout(300)
                dots = pg.evaluate(DOTS, sel)
                pg.evaluate(RISE, [sel, 1600])
                pg.evaluate("() => { const p = SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0];"
                            " p.seek(4600); p.setRate(1); p.play(); }")
                pg.wait_for_timeout(700)
                peak = pg.evaluate(RISE_PAINT, sel)
                shot = Image.open(io.BytesIO(pg.screenshot())).convert("RGB") if peak else None
                pg.wait_for_timeout(1100)
                fs, times = pg.evaluate("() => [window.__rf, window.__rt]")
                pg.evaluate("() => SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0].pause()")
                after = pg.evaluate(DOTS, sel)
                close_ctx(ctx, pg)
                d5 = dots["dots"][0] if dots["dots"] else None
                glides[scheme] = rise_of([f for f in fs if f["c"] == "lk-rise"], d5, times)
                stays[scheme] = bool(d5) and [(d["x"], d["n"], d["op"]) for d in after["dots"]] == [
                    (d["x"], d["n"], d["op"]) for d in dots["dots"]]
                paper = px(shot, peak["paper"][0], peak["paper"][1]) if peak else None
                ground = px(shot, d5["cx"] + 12, d5["cy"] - 7) if d5 else None      # (the page, between the line it sits on and the drawing)
                colours[scheme] = {"ink": peak and peak["ink"], "fill": peak and peak["fill"], "paper": paper,
                                   "page": ground, "on the paper": ratio_over(peak and peak["ink"], 1, paper),
                                   "on the page": ratio_over(peak and peak["ink"], 1, ground)}
            check("as the replay reaches a dot, a small heart rises from it: from the dot, fading in as it starts (never"
                  " whole on its first frame), about 30px up over many frames (no frame carries a quarter of the way),"
                  " never growing, gone in about a second; the dot stays, light and dark",
                  all(g["ok"] for g in glides.values()) and all(stays.values()), json.dumps({"glides": glides, "stays": stays}))
            check("the heart wears the deeper blush in both themes (its line #e64a78, his blush inside): at full strength"
                  " 3:1 or more on the drawing's paper it crosses and on the page where it starts, read off the screen",
                  all(c["ink"] == "rgb(230, 74, 120)" and c["fill"] == "rgb(255, 111, 145)" and c["on the paper"] >= 3
                      and c["on the page"] >= 3 for c in colours.values()), json.dumps(colours))
            # ONE HEART FROM A REDDER DOT; and under Reduce Motion, a glow.
            ctx, pg = browser_as(b, wim)
            go(pg, f"/p/{p15}", wait=0)
            pg.wait_for_function(PLAYER_LOADED, timeout=15000)
            pg.evaluate("() => SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0].pause()")
            pg.locator(sel + " .skribl-inline-line").scroll_into_view_if_needed()
            pg.evaluate(RISE, [sel, 1500])
            pg.evaluate("() => { const p = SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0];"
                        " p.seek(11700); p.play(); }")
            pg.wait_for_timeout(1700)
            fs = pg.evaluate("() => window.__rf")
            pg.evaluate("() => SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0].pause()")
            close_ctx(ctx, pg)
            check("a redder dot (three at 0:12) sends up one heart", len({f["k"] for f in fs if f["c"] == "lk-rise"}) == 1,
                  f"{len({f['k'] for f in fs if f['c'] == 'lk-rise'})} hearts")
            ctx, pg = browser_as(b, wim, reduced=True)
            go(pg, f"/p/{p15}")
            pg.evaluate("() => SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0].play()")
            pg.wait_for_function(PLAYER_LOADED, timeout=15000)
            pg.evaluate("() => SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0].pause()")
            pg.locator(sel + " .skribl-inline-line").scroll_into_view_if_needed()
            pg.wait_for_timeout(300)
            dots = pg.evaluate(DOTS, sel)
            pg.evaluate(RISE, [sel, 1600])
            pg.evaluate("() => { const p = SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0];"
                        " p.seek(4600); p.play(); }")
            pg.wait_for_timeout(1800)
            fs = pg.evaluate("() => window.__rf")
            pg.evaluate("() => SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0].pause()")
            close_ctx(ctx, pg)
            gl = [f for f in fs if f["c"] == "lk-glow"]
            d5 = dots["dots"][0] if dots["dots"] else {}
            ops = [f["o"] for f in gl]
            check("under Reduce Motion nothing rises: the dot glows a moment, a halo of its own colour round it fading in"
                  " and out where it sits, 0px moved, and no heart",
                  gl and not [f for f in fs if f["c"] == "lk-rise"] and spread(gl, "x") < 0.01 and spread(gl, "y") < 0.01
                  and abs(gl[0]["x"] - d5.get("cx", -9)) < 0.6 and abs(gl[0]["y"] - d5.get("cy", -9)) < 0.6
                  and faded(ops) >= 8 and 0.2 < max(ops) <= 0.4 and gl[0]["bg"] == d5.get("bg"),
                  json.dumps({"frames": len(gl), "moved": [spread(gl, "x"), spread(gl, "y")] if gl else None,
                              "most": max(ops) if ops else None, "bg": gl and gl[0]["bg"], "dot": d5.get("bg")}))
            # NO BURST ON A SCRUB: a drag across every dot and back while it
            # plays, then on from where it was let go.
            ctx, pg = browser_as(b, wim)
            go(pg, f"/p/{p15}", wait=0)
            pg.wait_for_function(PLAYER_LOADED, timeout=15000)
            pg.evaluate("() => { const p = SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0];"
                        " p.seek(500); p.play(); }")
            pg.locator(sel + " .skribl-inline-line").scroll_into_view_if_needed()
            pg.wait_for_timeout(200)
            sb = pg.evaluate("(s) => { const r = document.querySelector(s + ' .skribl-inline-scrub').getBoundingClientRect();"
                             " return [r.left, r.top + r.height / 2, r.width]; }", sel)
            dots = pg.evaluate(DOTS, sel)
            pg.evaluate(RISE, [sel, 4200])
            t_drag = pg.evaluate("() => performance.now()")
            pg.mouse.move(sb[0] + 2, sb[1])
            pg.mouse.down()
            for k in range(36):
                f = k / 35 if k < 24 else 1 - (k - 23) / 12 * 0.55
                pg.mouse.move(sb[0] + 2 + (sb[2] - 4) * f, sb[1])
                pg.wait_for_timeout(16)
            pg.mouse.up()
            t_up = pg.evaluate("() => performance.now()")
            pg.wait_for_timeout(3300)
            fs = pg.evaluate("() => window.__rf")
            pg.evaluate("() => SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0].pause()")
            close_ctx(ctx, pg)
            starts = {}
            for f in fs:
                if f["c"] == "lk-rise" and f["k"] not in starts:
                    starts[f["k"]] = f
            during = [s for s in starts.values() if s["T"] <= t_up + 20]
            later = [s for s in starts.values() if s["T"] > t_up + 20]
            d9 = next((d for d in dots["dots"] if abs(d["x"] - 9000 / dots["play"] * dots["w"]) < 1), None)
            check("no burst on a scrub: a finger dragged across every dot and back while it plays sends up no heart;"
                  " let go, it plays on from there, and the next dot it reaches sends one",
                  not during and len(later) == 1 and d9 and abs(later[0]["x"] - d9["cx"]) < 1.5,
                  json.dumps({"during": len(during), "after": [round(s["x"], 1) for s in later], "next": d9 and d9["cx"]}))
            # CALM AT 16x: a busy drawing, forty likes over thirty seconds (the
            # likes kept straight into the site's rows, by people kept the same
            # way: what the line shows is under test, not the liking).
            pz = make_post(via, "Section 15, Via's busy one", payload=drawing(n=750, step=40, seed=7))
            pid = db("select id, person_id from social_posts where public_id = ?", (pz,))[0]
            for i in range(40):
                h = f"bz{i:02d}"
                db_write("insert into social_people (public_id, handle, handle_key, display_name, user_handle, is_admin,"
                         " session_gen, age_confirmed_at, created_at) values (?, ?, ?, ?, ?, false, 1, datetime('now'),"
                         " datetime('now'))", ("site:" + h, h, h, "Busy " + h, secrets.token_bytes(32)))
                at = 400 + i * 730 + (i % 5) * 37
                db_write("insert into social_likes (post_id, owner_id, person_id, at_ms, created_at) values (?, ?,"
                         " (select id from social_people where handle_key = ?), ?, datetime('now'))", (pid[0], pid[1], h, at))
            ctx, pg = browser_as(b, wim)
            go(pg, f"/p/{pz}", wait=0)
            pg.wait_for_function(PLAYER_LOADED, timeout=15000)
            pg.evaluate("() => SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0].pause()")
            pg.locator(sel + " .skribl-inline-line").scroll_into_view_if_needed()
            pg.wait_for_timeout(300)
            busy = pg.evaluate(DOTS, sel)
            pg.evaluate(RISE, [sel, 3600])
            pg.evaluate("() => { window.__mk = []; document.addEventListener('skribl:mark', (e) => {"
                        " const r = e.target.getBoundingClientRect(); window.__mk.push([performance.now(), r.left + r.width / 2]); });"
                        " const p = SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0];"
                        " p.setLoop(true); p.seek(0); p.setRate(16); p.play(); }")
            pg.wait_for_timeout(3700)
            fs, times = pg.evaluate("() => [window.__rf, window.__rt]")
            mk = pg.evaluate("() => window.__mk")
            pg.evaluate("() => SkriblInline.mount(document.querySelector('.post-page > .post-art'))[0].pause()")
            close_ctx(ctx, pg)
            rs = {}
            for f in fs:
                if f["c"] == "lk-rise":
                    rs.setdefault(f["k"], []).append(f)
            # WHEN EACH SET OUT: in the frame before the first that shows it (its
            # dot is reached in a frame's own work, and it is there in the next).
            # One frame held up is not hearts too close, nor one that is late.
            was = {k: max((t for t in times if t < v[0]["ts"]), default=v[0]["ts"]) for k, v in rs.items()}
            born = sorted(was.values())
            gaps = [q - p for p, q in zip(born, born[1:])]
            air = max((len({f["k"] for f in fs if f["c"] == "lk-rise" and f["T"] == T}) for T in {f["T"] for f in fs}), default=0)
            # NEVER LATE, judged by the playhead itself: each heart starts at a
            # dot, and on its first frame the playhead is at that dot or just
            # past it: by three frames of the playhead's travel at 16x, worked
            # out from this line's width and the piece's length (about 3px when
            # the heart took room on the line; the line is wider since Nov 13),
            # and by as much more as that first frame was late.
            # Not by the events: a host can send one again, late. (The busy
            # piece's last like is 3% before its end, so no heart is born as the
            # playhead comes round.)
            behind = [round(v[0]["head"] - v[0]["x"], 2) for v in rs.values() if v[0]["head"] is not None]
            at_dot = all(any(abs(v[0]["x"] - d["cx"]) < 1 for d in busy["dots"]) for v in rs.values())
            per_frame = busy["w"] / (busy["play"] / 16) * (1000 / 60) if busy.get("play") else 1
            late = [max(1.0, (v[0]["ts"] - was[k]) / (1000 / 60)) for k, v in rs.items() if v[0]["head"] is not None]
            fresh = at_dot and len(behind) == len(rs) and all(0 <= d <= (2 + n) * max(1, per_frame)
                                                              for d, n in zip(behind, late))
            check("calm at 16x: on a busy drawing (40 likes, %d dots) the playhead reaches dots by the dozen, and at"
                  " most three hearts are in the air, each a third of a second or more after the one before, each"
                  " rising from a dot just reached (never late)" % len(busy["dots"]),
                  len(busy["dots"]) >= 30 and len(mk) >= 40 and len(rs) >= 6 and air <= 3 and min(gaps or [0]) >= 320
                  and fresh,
                  json.dumps({"dots": len(busy["dots"]), "reached": len(mk), "hearts": len(rs), "most in the air": air,
                              "closest": round(min(gaps or [0])), "fresh": fresh, "behind the playhead": behind,
                              "a frame's travel": round(per_frame, 2), "longest first frame": round(max(late or [0]), 1)}))
            # NOTHING ELSE MOVES on Home's card while a heart rises from its line,
            # and a heart takes no tap: one on the drawing where it is pauses it.
            ctx, pg = browser_as(b, wim)
            go(pg, "/")
            c15 = card(p15)
            pg.locator(c15 + " .skribl-inline-line").scroll_into_view_if_needed()
            pg.wait_for_timeout(300)
            pg.evaluate("(s) => { const p = SkriblInline.mount(document.querySelector(s))[0]; p.play(); }", c15)
            pg.wait_for_function("(s) => SkriblInline.mount(document.querySelector(s))[0].state().loaded", arg=c15,
                                 timeout=15000)
            pg.evaluate("(s) => { const p = SkriblInline.mount(document.querySelector(s))[0]; p.pause(); }", c15)
            # The card's line waits until its first play, then glides open:
            # read once it has.
            pg.wait_for_function("(s) => !document.querySelector(s + ' .skribl-inline-line').className.match(/is-(waiting|opening)/)",
                                 arg=c15, timeout=5000)
            pg.wait_for_timeout(200)
            pg.evaluate(CARD_FRAMES, [c15, 1300])
            pg.evaluate(RISE, [c15, 1300])
            pg.evaluate("(s) => { const p = SkriblInline.mount(document.querySelector(s))[0]; p.seek(4700); p.play(); }", c15)
            pg.wait_for_timeout(700)
            mid = pg.evaluate("(s) => { const h = document.querySelector(s + ' .lk-rise'); if (!h) return null;"
                              " const r = h.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2,"
                              " at = document.elementFromPoint(x, y);"
                              " return { x, y, heart: !!at && !!at.closest('.lk-rise'), over: y < document.querySelector(s + ' .skribl-inline').getBoundingClientRect().bottom }; }", c15)
            pg.wait_for_timeout(700)
            cf = pg.evaluate("() => window.__cf")
            fs = pg.evaluate("() => window.__rf")
            # A finger on a heart while it rises (a third of a second into it):
            # the drawing under it takes the tap and pauses.
            pg.evaluate("(s) => { const p = SkriblInline.mount(document.querySelector(s))[0]; p.seek(4700); p.play(); }", c15)
            pg.wait_for_timeout(650)
            here = pg.evaluate("(s) => { const h = document.querySelector(s + ' .lk-rise'); if (!h) return null;"
                               " const r = h.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", c15)
            if here:
                pg.touchscreen.tap(here[0], here[1])
                pg.wait_for_timeout(300)
            paused = pg.evaluate("(s) => SkriblInline.mount(document.querySelector(s))[0].playhead()", c15)
            nav = urllib.parse.urlparse(pg.url).path
            close_ctx(ctx, pg)
            parts = sorted(cf[0]["boxes"]) if cf else []
            moved = {k: max(abs(f["boxes"][k][i] - cf[0]["boxes"][k][i]) for f in cf for i in range(4)) for k in parts}
            check("nothing else on the card moves while a heart rises from its line: its head, words, drawing, heart,"
                  " scrubber, line and row keep their boxes, frame by frame",
                  cf and len(cf) > 20 and {f["k"] for f in fs if f["c"] == "lk-rise"} and parts
                  and all(v < 0.01 for v in moved.values()),
                  json.dumps({"frames": len(cf or []), "hearts": len({f["k"] for f in fs if f["c"] == "lk-rise"}), "moved": moved}))
            check("a heart takes no tap: one on the drawing where a heart is rising lands on the drawing, which pauses",
                  mid and not mid["heart"] and mid["over"] and here and paused and not paused["playing"] and nav == "/",
                  json.dumps({"at": mid, "tapped": here, "then": paused, "page": nav}))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(15, exc)

    # ------------------------------------------------------------------ 16
    if part(16, "on a comment: the heart in every comment's row, liked and counted; who may; Activity; deleting"):
        try:
            gale = someone(b, "gale", "Gale Moss")      # the post's
            cleo = someone(b, "cleo", "Cleo Park")      # the comment's
            dax = someone(b, "dax", "Dax Hill")         # likes it
            fen = someone(b, "fen", "Fen Ito")          # replies, and likes it too
            hux = someone(b, "hux", "Hux Bell")         # likes it too
            post = make_post(gale, "Section 16, a post with a conversation", payload=drawing(n=400, seed=161))
            c1 = say_on(cleo, post, "Section 16, Cleo's comment")
            r1 = say_on(fen, post, "Section 16, Fen's reply", answer_to=c1)
            ROW_C = f"#c-{c1} > .cm-main .cm-acts"
            pg = dax.pg
            go(pg, f"/p/{post}", wait=900)      # the post's own drawing plays by itself here
            to_middle(pg, ROW_C)
            kids = pg.evaluate(CM_ROW, ROW_C)
            h0 = pg.evaluate(HEART, ROW_C + " .lk-heart")
            m0 = pg.evaluate(POST_MARKS)
            tap_heart(pg, ROW_C + " .lk-heart")
            h1 = pg.evaluate(HEART, ROW_C + " .lk-heart")
            m1 = pg.evaluate(POST_MARKS)
            kept = likes_on_c(c1)
            post_likes = likes_on(("p", post))
            go(pg, f"/p/{post}", wait=600)
            h2 = pg.evaluate(HEART, ROW_C + " .lk-heart")
            check("ON A COMMENT (the comment thread, step 2): the heart in its row, before ⋯ (step 3's repost between it and"
                  " Reply), 44px to a finger,"
                  " the row's ink; empty and named \"Like\", no number at none; a tap likes it (\"Liked, 1 like\"), kept as"
                  " Dax's on Cleo's comment (whose: hers), no moment, the post's own likes untouched; no dot on the post's"
                  " line though its drawing played as the heart was tapped; still so after a reload",
                  kids == ["reply", "repost", "heart", "more"] and h0 and h0["h"] >= 44 and h0["w"] >= 44 and h0["hit"]
                  and h0["pressed"] == "false" and h0["label"] == "Like" and not h0["digits"]
                  and h0["color"] == pg.evaluate("(s) => getComputedStyle(document.querySelector(s)).color", ROW_C + " [data-cm-answer]")
                  and h1 and h1["pressed"] == "true" and h1["n"] == "1" and h1["label"] == "Liked, 1 like"
                  and kept == [("dax", "cleo", None, None, None)] and post_likes == []
                  and m0 and m0["playing"] and m1 and m1["marks"] == m0["marks"]
                  and h2 and h2["pressed"] == "true" and h2["n"] == "1",
                  f"row {kids}; before {h0 and {k: h0[k] for k in ('w', 'h', 'pressed', 'label', 'n')}};"
                  f" after {h1 and {k: h1[k] for k in ('pressed', 'label', 'n')}}; kept {kept}; the post's {post_likes};"
                  f" its line {m0} -> {m1}; reloaded {h2 and {k: h2[k] for k in ('pressed', 'n')}}")
            tap_heart(pg, ROW_C + " .lk-heart")
            h3 = pg.evaluate(HEART, ROW_C + " .lk-heart")
            check("the same tap takes it back: empty, no number, nothing kept",
                  h3 and h3["pressed"] == "false" and h3["n"] is None and likes_on_c(c1) == [],
                  f"{h3 and {k: h3[k] for k in ('pressed', 'n')}}; kept {likes_on_c(c1)}")
            # COUNTED BY THE VIEWER: Fen's and Hux's, then Hux blocked.
            like_c(fen, c1)
            like_c(hux, c1)
            go(pg, f"/p/{post}", wait=500)
            two = pg.evaluate(HEART, ROW_C + " .lk-heart")
            block(dax, "hux")
            go(pg, f"/p/{post}", wait=500)
            one = pg.evaluate(HEART, ROW_C + " .lk-heart")
            dc = dax.client()
            dc.get("/")
            dc.post_json("/@hux/unblock", {})
            check("counted by the viewer: Fen's and Hux's are \"2 likes\" to Dax; with Hux blocked, \"1 like\"",
                  two and two["n"] == "2" and one and one["n"] == "1", f"{two and two['n']} then {one and one['n']}")
            # ON A COMMENT'S OWN PAGE: its heart in its row (Reply, the heart, ⋯), and its replies' in theirs.
            go(pg, f"/c/{c1}", wait=600)
            prow = pg.evaluate(CM_ROW, "[data-cm-subject] > .cm-row")
            tap_heart(pg, "[data-cm-subject] > .cm-row .lk-heart")
            ph = pg.evaluate(HEART, "[data-cm-subject] > .cm-row .lk-heart")
            tap_heart(pg, f"#c-{r1} > .cm-main .cm-acts .lk-heart")
            rh = pg.evaluate(HEART, f"#c-{r1} > .cm-main .cm-acts .lk-heart")
            check("on a comment's own page its heart is in its row (Reply, Repost, the heart, ⋯) and its replies' in theirs: Dax's"
                  " like makes Cleo's 3 there, and Fen's reply's 1, each kept",
                  prow == ["reply", "repost", "heart", "more"] and ph and ph["pressed"] == "true" and ph["n"] == "3"
                  and rh and rh["pressed"] == "true" and rh["n"] == "1"
                  and [k[0] for k in likes_on_c(c1)] == ["fen", "hux", "dax"] and likes_on_c(r1) == [("dax", "fen", None, None, None)],
                  f"row {prow}; its heart {ph and ph['n']}; the reply's {rh and rh['n']}; kept {likes_on_c(c1)} {likes_on_c(r1)}")
            # SIGNED OUT: "Like this comment?", then the post's own "Like this drawing?".
            nctx, npg = browser_as(b, None)
            go(npg, f"/p/{post}", wait=500)
            to_middle(npg, ROW_C)
            npg.locator(ROW_C + " .lk-heart").first.tap(timeout=5000)
            npg.wait_for_timeout(500)
            o1 = npg.evaluate(OUT)
            npg.keyboard.press("Escape")
            npg.wait_for_timeout(500)
            to_middle(npg, PAGE_HEART)
            npg.locator(PAGE_HEART).first.tap(timeout=5000)
            npg.wait_for_timeout(500)
            o2 = npg.evaluate(OUT)
            close_ctx(nctx, npg)
            check("signed out, a comment's heart raises \"Like this comment?\", naming its author (\"…lets Cleo know you like"
                  " it\"); the post's own heart then still says \"Like this drawing?\", naming the post's maker",
                  o1 and o1["open"] and o1["title"] == "Like this comment?" and "lets Cleo know" in o1["lede"]
                  and o2 and o2["open"] and o2["title"] == "Like this drawing?" and "lets Gale know" in o2["lede"],
                  f"{o1 and (o1['title'], o1['lede'])}; {o2 and (o2['title'], o2['lede'])}")
            # WHO MAY: a place, a comment hidden from you, one taken down, no token, a body that is no yes or no.
            c2 = say_on(cleo, post, "Section 16, Cleo's, to be a place")
            say_on(fen, post, "Section 16, under it", answer_to=c2)
            cc = cleo.client()
            cc.get(f"/p/{post}")
            placed = cc.post_json(f"/c/{c2}/delete", {})[0]
            c3 = say_on(hux, post, "Section 16, Hux's, to be taken down")
            db_write("update social_comments set taken_down_at = datetime('now') where public_id = ?", (c3,))
            c4 = say_on(fen, post, "Section 16, Fen's other")
            block(fen, "dax")
            refused = {"a place": like_c(dax, c2)[0], "taken down": like_c(dax, c3)[0],
                       "its author's own, taken down": like_c(hux, c3)[0], "hidden (a block)": like_c(dax, c4)[0],
                       "no token": like_c(gale, c1, token="")[0], "no yes or no": like_c(gale, c1, raw={"liked": "yes"})[0],
                       "signed out": like_c(None, c1)[0]}
            fc = fen.client()
            fc.get("/")
            fc.post_json("/@dax/unblock", {})
            check("who may: a place (nobody's), a comment taken down (its author's own too, as a post's maker's), one by"
                  " somebody who blocked you are gone (404); no token (403), no yes or no (400), signed out (401); nothing"
                  " kept",
                  placed == 200 and refused == {"a place": 404, "taken down": 404, "its author's own, taken down": 404,
                                                "hidden (a block)": 404, "no token": 403, "no yes or no": 400,
                                                "signed out": 401}
                  and likes_on_c(c2) == [] and likes_on_c(c3) == [] and likes_on_c(c4) == [],
                  f"{refused}; the place made {placed}")
            # ACTIVITY: Cleo's comment's likes one row; Fen's reply's its own; a like never lights the dot.
            db_write("update social_people set activity_seen_at = datetime('now', '-1 hour') where handle_key in ('cleo', 'fen')")
            cpg = cleo.pg
            go(cpg, "/activity", wait=500)
            crow = [r for s_ in cpg.evaluate(ROWS) for r in s_["rows"] if "liked your comment" in r["say"]]
            fpg = fen.pg
            go(fpg, "/", wait=400)
            fdot = fpg.evaluate(DOT, ".top-bell")
            go(fpg, "/activity", wait=500)
            frow = [r for s_ in fpg.evaluate(ROWS) for r in s_["rows"] if "liked your comment" in r["say"]]
            check("Activity: Cleo's comment's likes are one row, \"Dax and 2 others liked your comment\" (the newest face in"
                  " front wearing the heart), her comment's words under it, opening it where it shows (#c-<id>); Fen's"
                  " reply's its own, \"Dax liked your comment\", opening Cleo's comment's page, where the reply is; a"
                  " like never lights the bell's dot",
                  [r["say"] for r in crow] == ["Dax and 2 others liked your comment"]
                  and crow[0]["peek"] == "“Section 16, Cleo's comment”" and crow[0]["href"] == f"/p/{post}#c-{c1}"
                  and crow[0]["badge"] and crow[0]["badge"]["painted"]
                  and [r["say"] for r in frow] == ["Dax liked your comment"] and frow[0]["href"] == f"/c/{c1}#c-{r1}"
                  and fdot is False,
                  f"Cleo's {[(r['say'], r['peek'], r['href']) for r in crow]}; Fen's {[(r['say'], r['href']) for r in frow]};"
                  f" Fen's bell {fdot}")
            # NO DOT TO FADE: Activity's own page fades the dot (a desk's rail) only
            # where one was lit, and a like on a comment lit none.
            db_write("update social_people set activity_seen_at = datetime('now', '-1 hour') where handle_key = 'fen'")
            dctx, dpg = browser_as(b, fen, screen="desk")
            go(dpg, "/activity", wait=300)
            rail = dpg.evaluate(DOT, "nav.nav a.tab-activity")
            close_ctx(dctx, dpg)
            check("with only a like on their comment new, Activity's own page on a desk shows no dot fading on its rail"
                  " (it fades only one that was lit)", rail is False, f"the rail's dot: {rail}")
            # QUIET FOR SOMEBODY MUTED: Cleo mutes Hux.
            cc.get("/")
            cc.post_json("/@hux/mute", {})
            go(cpg, "/activity", wait=500)
            quiet = [r["say"] for s_ in cpg.evaluate(ROWS) for r in s_["rows"] if "liked your comment" in r["say"]]
            cc.post_json("/@hux/unmute", {})
            check("quiet for somebody muted: Cleo muted Hux, and her row says \"Dax and Fen liked your comment\"",
                  quiet == ["Dax and Fen liked your comment"], f"{quiet}")
            # DELETING TAKES THEM, IN CODE: Cleo's comment deleted keeps its place (Fen's reply under it): its likes go,
            # the reply's stay.
            cc.get(f"/p/{post}")
            went = cc.post_json(f"/c/{c1}/delete", {})
            check("deleting a comment takes its likes, a place's too (nobody's, nothing to like): Cleo's, deleted with Fen's"
                  " reply under it, keeps its place and none of its three likes; the reply keeps its own",
                  went[0] == 200 and (went[1] or {}).get("place") is True and likes_on_c(c1) == []
                  and likes_on_c(r1) == [("dax", "fen", None, None, None)],
                  f"{went}; left {likes_on_c(c1)}; the reply's {likes_on_c(r1)}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(16, exc)

    # ------------------------------------------------------------------ 13
    if part(17, "past a page (the outside review's B04): 205 likes, the newest 200 and Load more under them; a tap brings"
                " the other 5, their times said; the button goes; nobody twice"):
        try:
            una = someone(b, "una", "Una Hale")
            p17 = make_post(una, "Section 17, Una's, liked by 205")
            uid = db("select id from social_people where handle = 'una'")[0][0]
            pid17 = db("select id from social_posts where public_id = ?", (p17,))[0][0]
            con = OWN.connect()
            try:
                for i in range(205):
                    # i minutes after the oldest, the oldest five hours ago: the times say "4h", in your own time.
                    when = (datetime.now(timezone.utc) - timedelta(minutes=300 - i)).strftime("%Y-%m-%d %H:%M:%S.%f")
                    h = f"lk{i:03d}"
                    row = con.execute("insert into social_people (public_id, handle, handle_key, display_name, user_handle,"
                                      " is_admin, session_gen, age_confirmed_at, created_at) values (?, ?, ?, ?, ?, false, 1, ?, ?)",
                                      ("site:" + h, h, h, f"Liker {i}", os.urandom(32), when, when))
                    con.execute("insert into social_likes (person_id, post_id, owner_id, created_at) values (?, ?, ?, ?)",
                                (row.lastrowid, pid17, uid, when))
                con.commit()
            finally:
                con.close()
            ctx, pg = browser_as(b, una)
            go(pg, f"/p/{p17}")
            pg.locator("[data-like-by]").tap()
            pg.wait_for_timeout(800)
            READ = """() => { const l = document.querySelector('#likeSheet [data-like-who]');
              const rows = [...l.querySelectorAll('.lk-row')].map(a => a.getAttribute('href'));
              const more = l.querySelector('[data-like-next]'), r = more && more.getBoundingClientRect();
              return { rows, more: !!more, h: r ? r.height : 0, words: more ? more.textContent.trim() : '',
                       last: [...l.querySelectorAll('.lk-row time')].slice(-5).map(t => t.textContent.trim()) }; }"""
            got = pg.evaluate(READ)
            check("205 likes: the maker's sheet shows the newest 200, and the site's own Load more under them (44px)",
                  len(got["rows"]) == 200 and got["more"] and got["h"] >= 44 and got["words"] == "Load more",
                  {k: (len(v) if k == "rows" else v) for k, v in got.items() if k != "last"})
            pg.evaluate("() => { const l = document.querySelector('#likeSheet [data-like-who]'); l.scrollTop = l.scrollHeight; }")
            pg.wait_for_timeout(300)
            pg.locator("#likeSheet [data-like-next]").tap()
            gone = True
            try:
                pg.wait_for_function("() => !document.querySelector('#likeSheet [data-like-next]')", timeout=8000)
            except Exception:  # noqa: BLE001 -- a wait that never comes true is a red row
                gone = False
            after = pg.evaluate(READ)
            want = [f"/@lk{i:03d}" for i in range(204, -1, -1)]
            check("...a tap brings the other 5 under them: all 205, newest first, nobody twice; the button goes at the"
                  " end; the new rows' times said in your own time (\"4h\")",
                  gone and after["rows"] == want and not after["more"]
                  and all(re.fullmatch(r"\d+h", t) for t in after["last"]),
                  {"rows": len(after["rows"]), "in order": after["rows"] == want, "button gone": not after["more"],
                   "last times": after["last"]})
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(17, exc)

    if part(13, "no page errors, no console errors and no CSP violations"):
        try:
            for who in list(_people.values()):
                ERRS.extend(f"csp: {v}" for v in who.csp())
            check("no page errors, no console errors and no CSP violations, in every browser the suite opened",
                  not ERRS, f"{len(ERRS)}: {ERRS[:4]}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(13, exc)
    b.close()

bad = [(n, d) for ok, n, d in results if not ok]
print("\n" + "=" * 62)
print(f"{len(results) - len(bad)}/{len(results)} passed"
      + (("  FAILURES: " + "; ".join(n for n, _ in bad)) if bad else ""))
sys.exit(1 if bad else 0)
