#!/usr/bin/env python3
"""Finding people on the Skribl site (the map, part two, item 5; docs/SOCIAL-SITE.md
section 17; the owner's "All yes" on the finding-people mock, Nov 15), through
the demo's own server, with Chromium's virtual authenticator for the site's
people.

  1. THE GALLERY'S BOX FINDS PEOPLE: its words ("Search people and drawings",
     its placeholder and its name to a screen reader; 16px, 44px tall); with
     a search, People first (up to three, the people you follow first, "See
     all" when there are more), then Drawings and the tiles, phone and desk;
     no search, the Gallery as it was; the pills change the drawings alone.
  2. A PERSON'S ROW: 64px, the face 44, the name 17px 600 in the first ink,
     the @handle 15px in the second, Follow 44px tall and one width with
     either word, each painted where it stands, phone and desk, light and
     dark; your own row has no Follow.
  3. A TAP: anywhere on a row but Follow opens their page (the face, the name,
     the row's ground; a touch, a click); Follow follows and the page stays,
     Following asks once ("Unfollow Pam?") and Unfollow ends it; signed out,
     Follow asks to sign in, coming back to the search as it is.
  4. WHO IS FOUND: any word of a name, never the middle of one; an @handle's
     start; case, a leading @ and accents put aside; the people you follow
     first; nobody a block hides either way, nobody taken down, signed out
     too; a mute changes nothing.
  5. SEE ALL: the people alone (?who=people), twenty a page; walked to its
     end with Load more, everybody once, none missed, in order; Load more in
     place; the address shareable and the back button kind; a new search
     there, and an emptied box keeping its rows.
  6. NAMES CHANGED: found by their new words at once, never by their old.
  7. THE PEOPLE WHO WERE HERE FIRST: `flask social words`, counted, written,
     and again writing nothing.
  8. THE READS on their indexes (SQLite's own plan), and the same few a page
     whether a search finds three people or twenty-two.
  9. KIND: a search's People part fades out and back with the tiles, changed
     only unseen, read on every frame; the page does not scroll.
 10. CONTRAST AND TARGETS: the mock's own figures (the name 16.58 / 16.56,
     the @handle 6.98 / 10.12, the headings 16.58 / 16.56 on the page
     ground; 16.86 and 7.10 in light before the page went lilac, Nov 27),
     read off the paint too; every word at 4.5:1, every target 44px, the
     box 16px.
 12. SEARCH OF ITS OWN, ITS PLACE (the owner's "Yes to all", Nov 22, to
     round two of the "Blooby and Search" mock): a phone's bar Home, Gallery,
     Make, Search, You, one width each, Make's round in the very middle; a
     desk's rail with Search right under the Gallery (signed in, under
     BloobToob's tab, which is under the Gallery: Dec 19); Search lit on its own
     page alone, its magnifier's line heavier there; a keyboard takes the
     places in the order seen, phone and desk, signed in and out.
 13. SEARCH'S PAGE: the Gallery's box, the ☰ and the bell; nothing searched
     yet, one quiet line; typed, what the Gallery's box finds, See all its
     own; the words searched with the keyboard's Search and a person opened
     kept on the phone, newest first, an × each (named, 44px), Clear all, ten
     at most, a face's picture not to be had the empty circle, each person's own
     list; a recent search searches again in place; an emptied box brings
     the list back; storage refused, nothing
     breaks; the list and what is found trade places only unseen, read on
     every frame; every word 4.5:1, every target 44px, the box 16px.
 14. SEARCH FINDS POSTS OF WORDS (B13: the owner's "Yes to all", Dec 18, to
     its mock's A): between People and the drawings, "Posts", two of Home's
     own cards, newest first, and See all, its own page of every one with
     Load more; a post with a drawing a tile, never a card; nothing taken
     down, nobody muted or across a block; typed in the box, the Posts come
     with the People part; a card's ⋯ as on Home; See all People's own small
     violet words, the heading People's; on a phone a row of drawings still
     on the first screen; the Gallery is art, as it was; signed out the same.
 11. NO PAGE ERRORS, NO CONSOLE ERRORS AND NO CSP VIOLATIONS (run last, after
     12, 13 and 14).

SOCIALSEARCH_PART=<n>[,<m>] runs those sections only (calibration); a section
makes the people it needs. Every row was shown red by breaking one part and
green as built: DECISIONS.md, "Finding people".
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
PART = os.environ.get("SOCIALSEARCH_PART", "")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nSOCIALSEARCH {n} — {label}")
    return True


def stopped(n, exc):
    """A section whose steps could not go on (a control not there, a page that
    never came) says so as a red row, and the run goes on to the next."""
    check(f"section {n} ran to its end", False, str(exc).splitlines()[0][:200] if str(exc) else repr(exc))


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence finding people works.")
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
TMP = tempfile.mkdtemp(prefix="socialsearch-")
DB = os.path.join(TMP, "site.db")
OWN = owndb.fresh(DB)
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=OWN.url, SECRET_KEY="verify-socialsearch-" + secrets.token_hex(8),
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
    return f"10.{150 + _addr[0] // 250}.{_addr[0] % 250}.9"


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


def words_cli(*args):
    """`flask social words` on this suite's database: (exit code, what it said)."""
    out = subprocess.run([sys.executable, "-m", "flask", "--app", "app", "social", "words", *args],
                         cwd=ROOT, env=ENV, capture_output=True, text=True, timeout=180)
    said = (out.stdout.strip().splitlines() or [""])[-1] if out.returncode == 0 else (out.stderr.strip() or out.stdout)[-300:]
    return out.returncode, said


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
                return r.status, r.read().decode("utf-8", "replace"), dict(r.headers)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace"), dict(e.headers)

    def get(self, path):
        st, text, _ = self._req("GET", path)
        m = re.search(r'<meta name="social-csrf" content="([^"]+)"', text)
        if m:
            self.token = m.group(1)
        return st, text

    def get_json(self, path):
        st, text, headers = self._req("GET", path, headers={"Accept": "application/json"})
        try:
            return st, json.loads(text), headers
        except ValueError:
            return st, text, headers

    def post_json(self, path, body, token=None):
        st, text, _ = self._req("POST", path, body=body,
                                headers={"X-Social-CSRF": self.token or "" if token is None else token})
        try:
            return st, json.loads(text)
        except ValueError:
            return st, text

    def post_form(self, path, form):
        return self._req("POST", path, form=dict(form, csrf=self.token or ""))[:2]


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


def make_post(who, words, seed=0, art=False):
    """A post as the composer sends one: its public id, or None. `art`: art
    instead (its title for its words): since the art posts plan's step 3 the
    Gallery holds art alone, and Search every drawing."""
    c = who.client()
    c.get("/")
    body = {"art": True, "title": words} if art else {"words": words}
    st, j = c.post_json("/posts", {**body, "payload": drawing(seed=seed)})
    return j.get("post") if st == 200 and isinstance(j, dict) else None


def act(who, path, body=None):
    c = who.client()
    c.get("/")
    return c.post_json(path, body if body is not None else {})[0]


def follow(who, handle, on=True):
    return act(who, f"/@{handle}/follow", {"following": on})


def block(who, handle):
    return act(who, f"/@{handle}/block")


def mute(who, handle):
    return act(who, f"/@{handle}/mute")


def ready(pg):
    """The page and its deferred scripts (they have all run once it is complete)."""
    pg.wait_for_function("() => document.readyState === 'complete' && !!window.SocialSheet", timeout=15000)


def go(pg, path, wait=300):
    r = pg.goto(BASE + path)
    ready(pg)
    pg.wait_for_timeout(wait)
    return r.status if r else None


def press(pg, loc):
    """A finger on a phone (a touch phone taps), a click on a desk."""
    if isinstance(loc, str):
        loc = pg.locator(loc).first
    if pg.evaluate("() => matchMedia('(pointer: coarse)').matches"):
        loc.tap(timeout=5000)
    else:
        loc.click(timeout=5000)


def press_at(pg, x, y):
    if pg.evaluate("() => matchMedia('(pointer: coarse)').matches"):
        pg.touchscreen.tap(x, y)
    else:
        pg.mouse.click(x, y)


def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])


def ratio(a, b):
    x, y = lum(a), lum(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


def off_paint(pg, box, ground_pt):
    """The most different pixel inside `box` against the ground at a point
    beside it (its own ground, painted), and that ground."""
    if not box:
        return None
    png = pg.screenshot(scale="device")
    im = Image.open(io.BytesIO(png)).convert("RGB")
    k = im.width / pg.viewport_size["width"]
    gpx = im.getpixel((int(ground_pt[0] * k), int(ground_pt[1] * k)))
    x0, y0, w, h = [int(v * k) for v in box]
    best = max((ratio(im.getpixel((x, y)), gpx) for x in range(x0, x0 + max(1, w)) for y in range(y0, y0 + max(1, h))
                if 0 <= x < im.width and 0 <= y < im.height), default=1)
    return {"ground": gpx, "best": round(best, 2)}


_extra = [0]


def person_row(handle, name):
    """Somebody written straight into the site's table (no passkey, never
    signed in), as the people who joined before finding people are: no ways
    of being found until `flask social words` gives them theirs. Their id."""
    con = OWN.connect()
    try:
        _extra[0] += 1
        cur = con.execute("insert into social_people (public_id, handle, handle_key, display_name, user_handle,"
                          " is_admin, session_gen, age_confirmed_at, created_at) values (?, ?, ?, ?, ?, false, 1,"
                          " strftime('%Y-%m-%d %H:%M:%f000', 'now'), strftime('%Y-%m-%d %H:%M:%f000', 'now'))",
                          (f"site:fp{_extra[0]:05d}{secrets.token_hex(4)}", handle, handle.lower(), name,
                           secrets.token_bytes(32)))
        con.commit()
        return cur.lastrowid
    finally:
        con.close()


def ensure_row(handle, name):
    got = db("select id from social_people where handle_key = ?", (handle.lower(),))
    return got[0][0] if got else person_row(handle, name)


# THE PEOPLE EVERY SECTION IS READ AGAINST, written straight into the table and
# then given their ways of being found by the site's own fill: "pa" finds
# Theo Park (a member, whom Mira follows) and these three; "xa" Xan Duvall by
# his first word and Ana Xavier (Mira follows her) by her last; Max Box has
# "ax" only in the middle of words; Zoë Ångström wears accents; Xia (Mira
# blocked her) and Xu (who blocked Mira) and Xee (taken down) start with x;
# Quill (Mira muted him); and "kiwi" finds twenty-two for Mira: Kiwi 07 (she
# follows him) first, Kiwi Kiwi (two words that both start with it, so twice
# in the index), Kiwi 01 to 20 but 07, 13 (blocked) and 17 (taken down), two
# called Kiwi Twin (one word for both: who joined first first, the 20th and
# 21st rows, either side of a page's end), and Rae Fruit by his @kiwifan.
ROWS = ([("pam", "Pam Lee"), ("pazr", "Paz Ruiz"), ("patti", "Patti Sun"),
         ("xduv", "Xan Duvall"), ("anax", "Ana Xavier"), ("maxbox", "Max Box"), ("zoea", "Zoë Ångström"),
         ("xiab", "Xia Block"), ("xublk", "Xu Blocker"), ("xeed", "Xee Down"), ("qmute", "Quill Mute"),
         ("kk2", "Kiwi Kiwi")]
        + [(f"kiwi{i:02d}", f"Kiwi {i:02d}") for i in range(1, 21)]
        + [("kiwitwa", "Kiwi Twin"), ("kiwitwb", "Kiwi Twin"), ("kiwifan", "Rae Fruit")])
KIWI = (["kiwi07", "kk2"] + [f"kiwi{i:02d}" for i in range(1, 21) if i not in (7, 13, 17)]
        + ["kiwitwa", "kiwitwb", "kiwifan"])
W = {}


def world(b):
    """The people above, made once, whichever section runs first: Mira (who
    looks), Theo Park and Jorge Rivas join; the rest are written straight
    into the table and filled; Mira follows, blocks and mutes; Theo posts,
    words and a drawing, then art (the Gallery's, since the art posts plan's
    step 3: found by his name)."""
    if W:
        return W
    mira = someone(b, "mira", "Mira Lopez")
    theo = someone(b, "theo", "Theo Park")
    jorge = someone(b, "jrivas", "Jorge Rivas")
    for h, n in ROWS:
        ensure_row(h, n)
    W["fill"] = words_cli("--write")
    for h in ("theo", "anax", "kiwi07"):
        follow(mira, h)
    for h in ("xiab", "kiwi13"):
        block(mira, h)
    db_write("insert into social_blocks (blocker_id, blocked_id, created_at) select x.id, y.id,"
             " strftime('%Y-%m-%d %H:%M:%f000', 'now') from social_people x, social_people y"
             " where x.handle_key = 'xublk' and y.handle_key = 'mira'")
    db_write("update social_people set taken_down_at = strftime('%Y-%m-%d %H:%M:%f000', 'now')"
             " where handle_key in ('xeed', 'kiwi17')")
    mute(mira, "qmute")
    W["post"] = make_post(theo, "Park bench, drawn on the spot", seed=11)
    W["art"] = make_post(theo, "Window plants", seed=12, art=True)
    W.update(mira=mira, theo=theo, jorge=jorge)
    return W


def rows_of(html):
    """The people in a page's (or an answer's) rows, in order: [(handle, what
    their Follow is: "follow", "following", "out" (signed out) or None (your
    own row))]."""
    out = []
    for li in re.findall(r'<li class="fp-row">(.*?)</li>', html or "", re.S):
        h = re.search(r'<a class="fp-who" href="/@([^"]+)"', li)
        btn = re.search(r'<button class="btn fo-btn( is-following)?"[^>]*?(data-follow-out)?[ >]', li)
        state = None
        if btn:
            state = "out" if "data-follow-out" in li else ("following" if btn.group(1) else "follow")
        out.append(("@" + h.group(1) if h else None, state))
    return out


def found(client, q, pages=False):
    """Who See all finds for `q`, walked to its end with Load more, as the
    page's own script asks: [handle, ...] (and the pages' sizes and the
    cursors, with `pages`)."""
    got, sizes, cursors = [], [], []
    st, j, _ = client.get_json("/explore/more?who=people&q=" + urllib.parse.quote(q))
    while isinstance(j, dict) and st == 200:
        rows = [h for h, _ in rows_of(j.get("html"))]
        got += rows
        sizes.append(len(rows))
        if not j.get("next") or len(sizes) > 20:
            break
        cursors.append(j["next"])
        st, j, _ = client.get_json("/explore/more?who=people&q=" + urllib.parse.quote(q)
                                   + "&before=" + urllib.parse.quote(j["next"]))
    return (got, sizes, cursors) if pages else got


def search_box(pg, words):
    """`words` typed into the Gallery's box, key by key, and the search's answer
    waited for (the swap faded back)."""
    pg.fill("[data-gal-q]", "")
    pg.focus("[data-gal-q]")
    pg.keyboard.type(words, delay=30)
    pg.wait_for_timeout(450)
    try:
        pg.wait_for_function("() => { const s = document.querySelector('[data-gal-swap]'); return !s.classList.contains('is-out')"
                             " && getComputedStyle(s).opacity === '1'; }", timeout=8000)
    except Exception:  # noqa: BLE001 -- a search that never comes back is its row's own red
        pass
    pg.wait_for_timeout(300)


# THE PEOPLE PART AND WHAT IS AROUND IT, where each is on the screen.
LAYOUT = r"""() => { const s = document.querySelector('[data-gal-swap]'); if (!s) return null;
  const y = e => e ? Math.round(e.getBoundingClientRect().top + scrollY) : null;
  const heads = [...s.querySelectorAll('h2')].map(h => [h.textContent.trim(), h.classList.contains('sr') ? 'sr' : 'seen', y(h)]);
  const rows = [...s.querySelectorAll('.fp-row')].map(li => [(li.querySelector('.fp-words span') || {}).textContent, y(li)]);
  const all = s.querySelector('.fp-all a'), tile = s.querySelector('.gal-tile'), q = document.querySelector('[data-gal-q]');
  const qr = q && q.getBoundingClientRect();
  return { heads, rows, all: all ? [all.textContent.replace(/\s+/g, ' ').trim(), all.getAttribute('href'), y(all)] : null,
           tile: y(tile), tiles: s.querySelectorAll('.gal-tile').length, title: document.title,
           h1: (document.querySelector('.page-title') || {}).textContent,
           pills: !!document.querySelector('[data-gal-pick]'),
           box: q ? [q.type, q.getAttribute('aria-label'), q.placeholder, parseFloat(getComputedStyle(q).fontSize), Math.round(qr.height), q.value] : null,
           more: (() => { const m = s.querySelector('[data-gal-next]'); return m ? !m.hidden : null; })(),
           none: [...s.querySelectorAll('[data-gal-none]')].filter(n => !n.hidden).map(n => n.getAttribute('data-gal-none')),
           path: location.pathname + location.search }; }"""

# A PERSON'S ROW, as it is laid out and painted: its height, the face, the
# name's and the @handle's sizes, weights and inks (against the page's own
# tokens, probed), Follow's size (and its width with the other word), and
# whether each is painted where it stands. The PAGE is scrolled to the row,
# never the row into view: scrollIntoView scrolls every box around it, even
# one that clips it, and so un-clipped a row (the calibration's first red
# that stayed green).
ROW = r"""(i) => { const li = document.querySelectorAll('.fp-row')[i]; if (!li) return null;
  scrollTo(0, Math.max(0, li.getBoundingClientRect().top + scrollY - innerHeight / 2));
  const probe = c => { const e = document.createElement('i'); e.style.color = c; document.body.append(e);
    const v = getComputedStyle(e).color; e.remove(); return v; };
  const r = li.getBoundingClientRect(), a = li.querySelector('.fp-who'), f = li.querySelector('.face-ring');
  const n = li.querySelector('.fp-words b'), h = li.querySelector('.fp-words span'), btn = li.querySelector('.fo-btn');
  const at = e => { if (!e) return null; const q = e.getBoundingClientRect(), x = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2);
    return !!x && (x === e || e.contains(x)); };
  const fr = f.getBoundingClientRect(), nr = n.getBoundingClientRect(), hr = h.getBoundingClientRect(), ar = a.getBoundingClientRect();
  const rule = parseFloat(getComputedStyle(li).borderTopWidth) || 0;
  let bw = null;
  if (btn) { const w0 = btn.getBoundingClientRect().width; btn.classList.toggle('is-following');
    const w1 = btn.getBoundingClientRect().width; btn.classList.toggle('is-following'); bw = [Math.round(w0 * 10) / 10, Math.round(w1 * 10) / 10]; }
  const ns = getComputedStyle(n), hs = getComputedStyle(h);
  return { h: Math.round(r.height * 10) / 10, w: Math.round(r.width), face: [Math.round(fr.width), Math.round(fr.height), getComputedStyle(f).borderRadius],
           name: [ns.fontSize, ns.fontWeight, ns.color === probe('var(--ink)'), n.textContent],
           handle: [hs.fontSize, hs.fontWeight, hs.color === probe('var(--ink-2)'), h.textContent],
           btn: btn ? [Math.round(btn.getBoundingClientRect().height), bw] : null,
           link: [Math.round(ar.height + rule), Math.round(ar.left - r.left)], rule, wordsEnd: Math.round(Math.max(nr.right, hr.right)),
           btnStart: btn ? Math.round(btn.getBoundingClientRect().left) : null,
           painted: { face: at(f), name: at(n), handle: at(h), btn: btn ? at(btn) : null } }; }"""

# Every word under `sel` at 4.5:1 on what is painted behind it; every target
# 44px; every text field 16px (verify_socialfollow's READ: a word at opacity 0,
# the Follow button's other word, is not painted, so not read; a pill's button
# is a 44px target where a tap 21px above and below its middle lands on it).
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
  roots.forEach(root => [root, ...root.querySelectorAll('*')].forEach(e => {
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

# A word's own ink against what it sits on, the mock's way (fp_mock.py's
# CONTRAST): its colour against the first painted ground up its parents.
CALC = r"""(sel) => { const el = document.querySelector(sel); if (!el) return null;
  scrollTo(0, Math.max(0, el.getBoundingClientRect().top + scrollY - innerHeight / 2));
  const rgb = s => s.match(/[\d.]+/g).slice(0, 3).map(Number);
  const lum = c => { const v = c.map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
                     return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  let bg = el, b = 'rgba(0, 0, 0, 0)'; while (bg && (b = getComputedStyle(bg).backgroundColor) && /rgba\(.*, 0\)$/.test(b)) bg = bg.parentElement;
  const f = rgb(getComputedStyle(el).color), k = rgb(b), L1 = lum(f), L2 = lum(k);
  const r = el.getBoundingClientRect(), t = document.createRange(); t.selectNodeContents(el); const g = t.getBoundingClientRect();
  return { ratio: Math.round(100 * (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05)) / 100, ink: getComputedStyle(el).color, ground: b,
           box: [g.left, g.top, g.width, g.height], beside: [Math.max(1, r.left - 4), r.top + r.height / 2] }; }"""


with sync_playwright() as p:
    b = p.chromium.launch()

    # ------------------------------------------------------------------ 1
    if part(1, "the Gallery's box finds people: its words; People first, up to three, See all, then Drawings;"
               " no search as before; the pills change the drawings alone"):
        try:
            w = world(b)
            mira = w["mira"]
            lay = {}
            for screen in ("phone", "desk"):
                ctx, pg = browser_as(b, mira, screen, "light")
                go(pg, "/explore?q=pa", wait=500)
                lay[(screen, "pa")] = pg.evaluate(LAYOUT)
                go(pg, "/explore", wait=500)
                lay[(screen, "none")] = pg.evaluate(LAYOUT)
                go(pg, "/explore?q=pa&show=following", wait=500)
                lay[(screen, "pills")] = pg.evaluate(LAYOUT)
                go(pg, "/explore?q=pa&sort=moving", wait=500)
                lay[(screen, "moving")] = pg.evaluate(LAYOUT)
                close_ctx(ctx, pg)
            boxes = {" ".join(k): v and v["box"] for k, v in lay.items()}
            check("the Gallery's box says \"Search people and drawings\", its placeholder and its name to a screen"
                  " reader alike, 16px or more and 44px tall, phone and desk",
                  all(v and v[:3] == ["search", "Search people and drawings", "Search people and drawings"]
                      and v[3] >= 16 and v[4] >= 44 for v in boxes.values()), json.dumps(boxes))
            three = ["@theo", "@pam", "@patti"]
            order = {}
            for screen in ("phone", "desk"):
                v = lay[(screen, "pa")] or {}
                hs = v.get("heads") or []
                ys = ([hs[0][2]] if hs else []) + [r[1] for r in v.get("rows") or []] + ([v["all"][2]] if v.get("all") else []) \
                    + ([hs[1][2]] if len(hs) > 1 else []) + [v.get("tile")]
                order[screen] = {"heads": [h[:2] for h in hs], "rows": [r[0] for r in v.get("rows") or []],
                                 "all": (v.get("all") or [None, None])[:2], "tiles": v.get("tiles"),
                                 "down": all(isinstance(a, int) and isinstance(c, int) and a < c for a, c in zip(ys, ys[1:]))
                                 and len(ys) == 7}
            check("with a search, People comes first: its heading, up to three people (Theo Park first, whom Mira"
                  " follows, then Pam Lee and Patti Sun), \"See all\" since there are more (to the people alone,"
                  " ?q=pa&who=people), then the \"Drawings\" heading and the tiles, top to bottom, phone and desk",
                  all(o["heads"] == [["People", "seen"], ["Drawings", "seen"]] and o["rows"] == three
                      and o["all"] == ["See all people›", "/explore?q=pa&who=people"] and o["tiles"] >= 1
                      and o["down"] for o in order.values()) and len(order) == 2, json.dumps(order))
            plain = {s: lay[(s, "none")] for s in ("phone", "desk")}
            check("no search, the Gallery as it was: no People, no \"See all\", the drawings' heading for a screen"
                  " reader alone, then the tiles",
                  all(v and v["heads"] == [["Drawings", "sr", v["heads"][0][2]]] and not v["rows"] and not v["all"]
                      and v["tiles"] >= 1 for v in plain.values()), json.dumps(plain))
            pills = {f"{s} {k}": [r[0] for r in (lay[(s, k)] or {}).get("rows") or []] for s in ("phone", "desk") for k in ("pills", "moving")}
            check("the one slider changes the drawings alone: at Following and at Moving, People is the same three,"
                  " followed first",
                  all(v == three for v in pills.values()), json.dumps(pills))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(1, exc)

    # ------------------------------------------------------------------ 2
    if part(2, "a person's row: 64px, the face 44, the name 17px 600, the @handle 15px, Follow 44px tall and one"
               " width; painted where it stands; your own row has no Follow"):
        try:
            w = world(b)
            mira = w["mira"]
            rows = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    ctx, pg = browser_as(b, mira, screen, scheme)
                    go(pg, "/explore?q=pa", wait=500)
                    rows[(screen, scheme)] = [pg.evaluate(ROW, i) for i in range(3)]
                    go(pg, "/explore?q=mira", wait=500)
                    rows[(screen, scheme, "mine")] = [pg.evaluate(ROW, 0), pg.evaluate("() => document.querySelectorAll('.fp-row').length")]
                    close_ctx(ctx, pg)
            ok = {}
            for k, rs in rows.items():
                if len(k) == 3:
                    continue
                ok[" ".join(k)] = all(r and r["h"] == 64 and r["face"] == [44, 44, "50%"]
                                      and r["name"][:3] == ["17px", "600", True] and r["handle"][:3] == ["15px", "400", True]
                                      and r["btn"] and r["btn"][0] == 44 and r["btn"][1][0] == r["btn"][1][1]
                                      and r["link"] == [64, 0] and r["wordsEnd"] <= r["btnStart"] for r in rs)
            check("each row 64px: the face 44px round, the name 17px 600 in the first ink, the @handle 15px in the"
                  " second, the row's link its whole height (under the card's 1px rule between two rows) from its"
                  " start, the words ending before Follow, and Follow"
                  " 44px tall and one width with \"Follow\" and \"Following\" (both words in one cell, as on a"
                  " profile); phone and desk, light and dark",
                  len(ok) == 4 and all(ok.values()), json.dumps({"ok": ok, "first": rows.get(("phone", "light"), [None])[0]})[:900])
            painted = {" ".join(k): [r and r["painted"] for r in rs] for k, rs in rows.items() if len(k) == 2}
            check("...each painted where it stands: the face, the name, the @handle and Follow are what is under their"
                  " own middles, on every row",
                  len(painted) == 4 and all(p and all(p.values()) for v in painted.values() for p in v), json.dumps(painted)[:700])
            mine = {" ".join(k[:2]): rs for k, rs in rows.items() if len(k) == 3}
            check("your own row has no Follow, as your own page has none: Mira finds herself (\"mira\"), her row 64px"
                  " and one link, nothing at its end",
                  len(mine) == 4 and all(v[1] == 1 and v[0] and v[0]["btn"] is None and v[0]["h"] == 64
                                          and v[0]["handle"][3] == "@mira" for v in mine.values()),
                  json.dumps({k: [v[1], v[0] and v[0]["btn"], v[0] and v[0]["h"]] for k, v in mine.items()}))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(2, exc)

    # ------------------------------------------------------------------ 3
    if part(3, "a tap: anywhere on a row but Follow opens their page; Follow follows and the page stays; Following"
               " asks once; signed out, Follow asks to sign in"):
        try:
            w = world(b)
            mira = w["mira"]
            opened = {}
            for screen in ("phone", "desk"):
                ctx, pg = browser_as(b, mira, screen, "light")
                for where in ("face", "name", "ground"):
                    go(pg, "/explore?q=pa", wait=400)
                    pt = pg.evaluate("""(where) => { const li = document.querySelectorAll('.fp-row')[1]; li.scrollIntoView({ block: 'center' });
                      const f = li.querySelector('.face-ring').getBoundingClientRect(), n = li.querySelector('.fp-words b').getBoundingClientRect(),
                            w = li.querySelector('.fp-words').getBoundingClientRect(), b = li.querySelector('.fo-btn').getBoundingClientRect(),
                            r = li.getBoundingClientRect();
                      if (where === 'face') return [f.left + f.width / 2, f.top + f.height / 2];
                      if (where === 'name') return [n.left + n.width / 2, n.top + n.height / 2];
                      return [(w.right + b.left) / 2, r.top + r.height / 2]; }""", where)
                    try:
                        with pg.expect_navigation(timeout=6000):
                            press_at(pg, pt[0], pt[1])
                        pg.wait_for_timeout(200)
                    except Exception:  # noqa: BLE001 -- staying put is the row's own red
                        pass
                    opened[f"{screen} {where}"] = urllib.parse.urlparse(pg.url).path
                close_ctx(ctx, pg)
            check("a tap anywhere on a row but Follow opens their page: on the face, on the name, on the row's ground"
                  " between the words and Follow (a touch on a phone, a click on a desk)",
                  len(opened) == 6 and all(v == "/@pam" for v in opened.values()), json.dumps(opened))
            # FOLLOW, AS ON THEIR PAGE: the second row's (Pam's) Follow, on a phone.
            fo = {}
            ctx, pg = browser_as(b, mira, "phone", "light")
            go(pg, "/explore?q=pa", wait=500)
            btn = pg.locator(".fp-row").nth(1).locator(".fo-btn")
            before = db("select count(*) from social_follows f join social_people a on a.id = f.follower_id join social_people"
                        " o on o.id = f.followed_id where a.handle_key = 'mira' and o.handle_key = 'pam' and f.ended_at is null")[0][0]
            press(pg, btn)
            pg.wait_for_timeout(900)
            fo["after"] = pg.evaluate("""() => [...document.querySelectorAll('.fp-row')].map(li => { const b = li.querySelector('.fo-btn');
              return [li.querySelector('.fp-words span').textContent, b ? b.classList.contains('is-following') : null, b ? b.getAttribute('aria-label') : null]; })""")
            fo["path"] = urllib.parse.urlparse(pg.url).path + "?" + urllib.parse.urlparse(pg.url).query
            fo["db"] = db("select count(*) from social_follows f join social_people a on a.id = f.follower_id join social_people"
                          " o on o.id = f.followed_id where a.handle_key = 'mira' and o.handle_key = 'pam' and f.ended_at is null")[0][0]
            # Each row read where its steps end, so a tap that reaches the wrong
            # Follow is this row's red, not a later step's stop.
            check("a tap on Follow follows them and the page stays: Pam's button turns to Following (\"Following Pam"
                  " Lee\"), the others as they were, the site keeps it, the address the same",
                  before == 0 and fo["db"] == 1 and fo["path"] == "/explore?q=pa"
                  and fo["after"] == [["@theo", True, "Following Theo Park"], ["@pam", True, "Following Pam Lee"],
                                      ["@patti", False, "Follow Patti Sun"]], json.dumps(fo))
            try:
                if pg.evaluate("() => !!document.querySelector('#unfollowSheet.is-open')"):
                    pg.keyboard.press("Escape")
                    pg.wait_for_timeout(500)
                press(pg, btn)
                pg.wait_for_timeout(600)
                fo["sheet"] = pg.evaluate("""() => { const w = document.getElementById('unfollowSheet');
                  return w ? [w.classList.contains('is-open'), (w.querySelector('.make-title') || {}).textContent, (w.querySelector('.post-lede') || {}).textContent] : null; }""")
                press(pg, "#unfollowSheet [data-unfollow]")
                pg.wait_for_timeout(900)
                fo["back"] = pg.evaluate("() => { const b = document.querySelectorAll('.fp-row')[1].querySelector('.fo-btn'); return [b.classList.contains('is-following'), b.getAttribute('aria-label')]; }")
            except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is this row's own red
                fo["stopped"] = str(exc).splitlines()[0][:160]
            fo["db2"] = db("select count(*) from social_follows f join social_people a on a.id = f.follower_id join social_people"
                           " o on o.id = f.followed_id where a.handle_key = 'mira' and o.handle_key = 'pam' and f.ended_at is null")[0][0]
            close_ctx(ctx, pg)
            check("a tap on Following asks once, the sheet naming the row's person (\"Unfollow Pam?\", \"You’ll still"
                  " see Pam’s posts under Everyone. They aren’t told.\"), and Unfollow ends it, the button back to Follow",
                  fo.get("sheet") and fo["sheet"][0] and fo["sheet"][1] == "Unfollow Pam?"
                  and fo["sheet"][2] == "You’ll still see Pam’s posts under Everyone. They aren’t told."
                  and fo.get("back") == [False, "Follow Pam Lee"] and fo["db2"] == 0, json.dumps(fo))
            # SIGNED OUT: a search typed in the box, then Follow.
            ctx, pg = browser_as(b, None, "phone", "light")
            go(pg, "/explore", wait=400)
            search_box(pg, "pa")
            out = {"rows": [h for h, _ in rows_of(pg.evaluate("() => document.querySelector('[data-gal-swap]').innerHTML"))]}
            press(pg, pg.locator(".fp-row").nth(0).locator(".fo-btn"))
            pg.wait_for_timeout(600)
            out["sheet"] = pg.evaluate("""() => { const w = document.getElementById('followOutSheet'); if (!w) return null;
              const a = w.querySelector('.post-sheet-acts a'); return [w.classList.contains('is-open'), (w.querySelector('.make-title') || {}).textContent,
              (w.querySelector('.post-lede') || {}).textContent, a ? a.getAttribute('href') : null]; }""")
            out["kept"] = db("select count(*) from social_follows f join social_people o on o.id = f.followed_id where o.handle_key = 'pam'"
                             " and f.ended_at is null")[0][0]
            close_ctx(ctx, pg)
            check("signed out, the search finds people too, and Follow raises \"Follow Pam?\" (\"Sign in, and Pam’s new"
                  " posts show first on your Home.\"), Sign in coming back to the search as it is now"
                  " (next=/explore?q=pa, typed after the page came); nothing followed",
                  out["rows"] == ["@pam", "@theo", "@patti"] and out["sheet"] and out["sheet"][0]
                  and out["sheet"][1] == "Follow Pam?" and out["sheet"][2] == "Sign in, and Pam’s new posts show first on your Home."
                  and out["sheet"][3] == "/signin?next=" + urllib.parse.quote("/explore?q=pa", safe="")
                  and out["kept"] == 0, json.dumps(out))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(3, exc)

    # ------------------------------------------------------------------ 4
    if part(4, "who is found: any word of a name, never mid-word; an @handle's start; case, @ and accents put aside;"
               " the people you follow first; nobody a block hides, nobody taken down; a mute changes nothing"):
        try:
            w = world(b)
            mc = w["mira"].client()
            anon = Client()
            got = {q: found(mc, q) for q in ("xa", "box", "theo pa", "ax", "ar", "x", "qui")}
            nobody = {q: found(anon, q) for q in ("xa", "xdu", "@xduv", "@XDU", "XAN", "zoe", "angst", "Ång", "x")}
            check("any word of a name: \"xa\" finds Ana Xavier by her last word and Xan Duvall by his first, \"box\" Max"
                  " Box, \"theo pa\" Theo Park; never the middle of a word: \"ax\" and \"ar\" find nobody (Max Box, Theo"
                  " Park and @anax hold them only inside a word)",
                  got["xa"] == ["@anax", "@xduv"] and got["box"] == ["@maxbox"] and got["theo pa"] == ["@theo"]
                  and got["ax"] == [] and got["ar"] == [], json.dumps(got))
            check("an @handle's start (\"xdu\", \"@xduv\": Xan Duvall), case and a leading @ put aside (\"@XDU\","
                  " \"XAN\"), and accents (\"zoe\", \"angst\" and \"Ång\" find Zoë Ångström)",
                  all(nobody[q] == ["@xduv"] for q in ("xdu", "@xduv", "@XDU", "XAN"))
                  and all(nobody[q] == ["@zoea"] for q in ("zoe", "angst", "Ång")), json.dumps(nobody))
            check("the people Mira follows first: \"xa\" gives Ana Xavier (followed) before Xan Duvall, though Xan's"
                  " word comes first, as it does for somebody signed out",
                  got["xa"] == ["@anax", "@xduv"] and nobody["xa"] == ["@xduv", "@anax"], json.dumps([got["xa"], nobody["xa"]]))
            check("nobody a block hides, either way, and nobody taken down: \"x\" gives Mira Ana Xavier and Xan Duvall"
                  " alone (not Xia, whom she blocked, Xu, who blocked her, or Xee, taken down); signed out, Xia and Xu"
                  " are there (a block is between two people), and Xee still not",
                  got["x"] == ["@anax", "@xduv"] and nobody["x"] == ["@xduv", "@anax", "@xiab", "@xublk"],
                  json.dumps([got["x"], nobody["x"]]))
            check("a mute changes nothing here: Quill, whom Mira muted, is found (\"qui\"): their page stays open to"
                  " her, as it always has", got["qui"] == ["@qmute"], json.dumps(got["qui"]))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(4, exc)

    # ------------------------------------------------------------------ 5
    if part(5, "See all: the people alone, twenty a page; walked to its end, everybody once, none missed, in order;"
               " Load more in place; the address and the back button; a new search there"):
        try:
            w = world(b)
            mira = w["mira"]
            ctx, pg = browser_as(b, mira, "desk", "light")
            # The search typed into the Gallery's box, as a person types it: its
            # address follows it (replaced, not a new step back).
            go(pg, "/explore", wait=500)
            search_box(pg, "kiwi")
            first = pg.evaluate(LAYOUT)
            with pg.expect_navigation(timeout=8000):
                pg.click(".fp-all a")
            ready(pg)
            pg.wait_for_timeout(400)
            alone = pg.evaluate(LAYOUT)
            check("See all is this page asked for the people alone (?q=kiwi&who=people): its heading \"People\", the"
                  " box holding the search, no pills (they change drawings), the first twenty and Load more",
                  first and [r[0] for r in first["rows"]] == ["@kiwi07", "@kk2", "@kiwi01"]
                  and alone and alone["path"] == "/explore?q=kiwi&who=people" and alone["h1"] == "People"
                  and alone["title"] == "People \u2014 Blooby" and alone["box"][5] == "kiwi" and alone["pills"] is False
                  and len(alone["rows"]) == 20 and alone["more"] is True and not alone["tiles"],
                  json.dumps({"first": first and first["rows"], "alone": alone and {k: alone[k] for k in
                              ("path", "h1", "title", "pills", "more")}, "n": alone and len(alone["rows"])}))
            # LOAD MORE, IN PLACE.
            pg.evaluate("() => document.querySelector('[data-gal-next]').scrollIntoView({ block: 'center' })")
            pg.wait_for_timeout(300)
            tops0 = pg.evaluate("() => [...document.querySelectorAll('.fp-row')].map(li => Math.round(li.getBoundingClientRect().top + scrollY))")
            y0 = pg.evaluate("() => scrollY")
            pg.click("[data-gal-next]")
            try:
                pg.wait_for_function("() => document.querySelectorAll('.fp-row').length > 20", timeout=8000)
            except Exception:  # noqa: BLE001 -- rows that never come after the twenty are this row's own red
                pass
            pg.wait_for_timeout(400)
            tops1 = pg.evaluate("() => [...document.querySelectorAll('.fp-row')].map(li => Math.round(li.getBoundingClientRect().top + scrollY))")
            after = pg.evaluate(LAYOUT)
            y1 = pg.evaluate("() => scrollY")
            check("Load more brings the next rows in place: the twenty already there do not move, the page stays where"
                  " it was, the two more follow them, and the button goes (there are no more)",
                  tops1[:20] == tops0 and len(tops1) == 22 and len(tops0) == 20 and tops1[20] > tops0[-1] and y1 == y0
                  and after["more"] is False and [r[0] for r in after["rows"]][20:] == ["@kiwitwb", "@kiwifan"],
                  json.dumps({"same": tops1[:20] == tops0, "n": len(tops1), "more": after["more"], "y": [y0, y1],
                              "tops": [tops0[-1:], tops1[19:]], "last": [r[0] for r in after["rows"]][18:]}))
            # THE BACK BUTTON: to the Gallery's search as it was left.
            pg.go_back()
            ready(pg)
            pg.wait_for_timeout(500)
            back = pg.evaluate(LAYOUT)
            check("the back button goes back to the Gallery's search as it was left, typed: ?q=kiwi, the box holding"
                  " it, People (Kiwi 07 first) and then Drawings",
                  back and back["path"] == "/explore?q=kiwi" and back["box"][5] == "kiwi"
                  and [r[0] for r in back["rows"]] == ["@kiwi07", "@kk2", "@kiwi01"] and back["heads"][1][:2] == ["Drawings", "seen"],
                  json.dumps(back and {k: back[k] for k in ("path", "rows", "heads")}))
            # A NEW SEARCH ON SEE ALL, and an emptied box.
            go(pg, "/explore?q=kiwi&who=people", wait=400)
            search_box(pg, "kiwi t")
            twins = pg.evaluate(LAYOUT)
            pg.fill("[data-gal-q]", "")
            pg.keyboard.press("Enter")
            pg.wait_for_timeout(900)
            emptied = pg.evaluate(LAYOUT)
            close_ctx(ctx, pg)
            check("a new search on See all brings its own rows and its own address (\"kiwi t\": the two Kiwi Twins);"
                  " an emptied box keeps the rows it has (nothing to find), and the address with them",
                  twins and [r[0] for r in twins["rows"]] == ["@kiwitwa", "@kiwitwb"]
                  and twins["path"] == "/explore?q=kiwi%20t&who=people" and twins["more"] is False
                  and emptied and [r[0] for r in emptied["rows"]] == ["@kiwitwa", "@kiwitwb"]
                  and emptied["path"] == twins["path"] and not emptied["tiles"],
                  json.dumps({"twins": twins and [twins["rows"], twins["path"]],
                              "emptied": emptied and [emptied["rows"], emptied["path"], emptied["tiles"]]}))
            # WALKED TO ITS END, as the page's own Load more asks.
            walked, sizes, cursors = found(mira.client(), "kiwi", pages=True)
            people_there = {r[0] for r in db("select handle_key from social_people where handle_key like 'kiwi%' or handle_key = 'kk2'")}
            check("walked to its end with Load more (twenty, then two), every person \"kiwi\" finds, once each, none"
                  " missed: Kiwi 07 first (Mira follows him), Kiwi Kiwi (two of his words start with it, shown once),"
                  " then by the word that found them, the two Kiwi Twins either side of the page's end, Rae Fruit by"
                  " his @kiwifan; never Kiwi 13 (blocked) or 17 (taken down); every one of them in the site's table",
                  ["@" + h for h in KIWI] == walked and sizes == [20, 2] and len(set(walked)) == len(walked)
                  and set(KIWI) <= people_there and all(len(c) <= 400 and not re.search(r"\d{3,}", c) for c in cursors),
                  json.dumps({"got": walked, "sizes": sizes, "cursors": cursors}))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(5, exc)

    # ------------------------------------------------------------------ 6
    if part(6, "a name changed is found by its new words at once, never by its old"):
        try:
            w = world(b)
            jorge, mc = w["jorge"], w["mira"].client()
            before = {q: found(mc, q) for q in ("jorge", "rivas", "jri")}
            jc = jorge.client()
            jc.get("/you/edit")
            st, _ = jc.post_form("/you/edit", {"name": "Lola Brooks", "bio": ""})
            after = {q: found(mc, q) for q in ("jorge", "rivas", "jri", "brooks", "lola")}
            check("a name changed in Edit profile is found by its new words at once and never by its old: Jorge Rivas,"
                  " now Lola Brooks, is found by \"brooks\" and \"lola\", and by \"jorge\" and \"rivas\" no more; her"
                  " @handle still finds her",
                  before == {"jorge": ["@jrivas"], "rivas": ["@jrivas"], "jri": ["@jrivas"]} and st == 303
                  and after == {"jorge": [], "rivas": [], "jri": ["@jrivas"], "brooks": ["@jrivas"], "lola": ["@jrivas"]},
                  json.dumps({"before": before, "status": st, "after": after}))
            # A WAY KEPT FROM AN OLD NAME (written straight in, as a stale row would be) finds nobody.
            db_write("insert into social_people_words (person_id, word_key) select id, 'ivan stale' from social_people"
                     " where handle_key = 'jrivas'")
            stale = {q: found(mc, q) for q in ("ivan", "ivan stale")}
            check("...and a key that is not one of her ways now (written straight into the table, as one kept from an"
                  " old name would be) finds nobody: a search shows a person only by their name and handle as they are",
                  stale == {"ivan": [], "ivan stale": []}, json.dumps(stale))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(6, exc)

    # ------------------------------------------------------------------ 7
    if part(7, "the people who were here first: `flask social words` counts them, gives them theirs, and again"
               " writes nothing"):
        try:
            w = world(b)
            mc = w["mira"].client()
            for h, n in (("yash", "Yarrow Ash"), ("boyarrow", "Bo Yarrow"), ("yyarrow", "Yan Yarrow")):
                ensure_row(h, n)
            unseen = found(mc, "yarrow")
            dry = words_cli()
            wrote = words_cli("--write")
            seen = found(mc, "yarrow")
            n_words = db("select count(*) from social_people_words")[0][0]
            again = words_cli("--write")
            n_again = db("select count(*) from social_people_words")[0][0]
            check("people written straight into the site's table, as those who joined before finding people are, are"
                  " found by nobody; `flask social words` says how many have no ways yet (3), and with --write gives"
                  " them theirs: then \"yarrow\" finds all three, by a first word and by later ones",
                  w["fill"][0] == 0 and unseen == [] and dry == (0, "words: 3 people have no ways of being found yet (run it"
                                                                     " with --write to give them theirs)")
                  and wrote == (0, "words: 3 people given their ways of being found; 0 left")
                  and seen == ["@boyarrow", "@yyarrow", "@yash"],
                  json.dumps({"world": w["fill"], "unseen": unseen, "dry": dry, "wrote": wrote, "seen": seen}))
            check("run again, it writes nothing and changes nothing: nobody is without theirs (the ways read exactly"
                  " as they were)", again == (0, "words: 0 people given their ways of being found; 0 left") and n_again == n_words,
                  json.dumps({"again": again, "rows": [n_words, n_again]}))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(7, exc)

    # ------------------------------------------------------------------ 8
    # The reads as the code sends them, planned by SQLite; and how many reads of
    # the people's ways each page makes (cookies: a signed-in viewer's).
    READS = r"""
import json, sys
from app import create_app, db
import sqlalchemy as sa
from sqlalchemy import event
app = create_app()
with app.app_context():
    from social.models import Person
    from social import people as P
    me = db.session.execute(sa.select(Person).where(Person.handle_key == sys.argv[1])).scalar_one()
    rec = []
    def keep(conn, cursor, statement, params, context, executemany):
        if statement.lstrip().upper().startswith("SELECT"):
            rec.append((statement, params))
    event.listen(db.engine, "before_cursor_execute", keep)
    calls = {}
    with app.test_request_context("/explore"):
        for name, call in (("the people you follow", lambda: P.followed(me, "kiwi")),
                           ("everybody else", lambda: P.others(me, "kiwi")),
                           ("signed out", lambda: P.others(None, "kiwi"))):
            rec.clear()
            call()
            calls[name] = [(st, pr) for st, pr in rec if "social_blocks" not in st]
    event.remove(db.engine, "before_cursor_execute", keep)
    conn = db.session.connection()
    plans = {name: [r[3] for st, params in sent for r in conn.exec_driver_sql("EXPLAIN QUERY PLAN " + st, params).fetchall()]
             for name, sent in calls.items()}
    seen = []
    def count(conn, cursor, statement, *a):
        if "social_people_words" in statement:
            seen.append(" ".join(statement.split())[:80])
    client = app.test_client(use_cookies=False)
    h = {"Cookie": sys.argv[2], "X-Forwarded-For": "10.250.1.5"}
    pages = {}
    nxt = None
    for name, path in (("the Gallery, pa", "/explore?q=pa"), ("the Gallery, kiwi", "/explore?q=kiwi"),
                       ("See all, kiwi", "/explore?q=kiwi&who=people"),
                       ("Load more, kiwi", "/explore/more?q=kiwi&who=people&before="),
                       ("a search typed, kiwi", "/explore/more?q=kiwi")):
        if path.endswith("before="):
            first = client.get("/explore/more?q=kiwi&who=people", headers=h).get_json()
            path += first["next"]
        seen.clear()
        event.listen(db.engine, "before_cursor_execute", count)
        r = client.get(path, headers=h)
        event.remove(db.engine, "before_cursor_execute", count)
        body = r.get_data(as_text=True)
        if r.is_json:
            body = (r.get_json().get("html") or "") + (r.get_json().get("people") or "")
        pages[name] = [len(seen), body.count('class="fp-row"'), r.status_code]
    print(json.dumps({"plans": plans, "sent": {k: len(v) for k, v in calls.items()}, "pages": pages}))
"""

    if part(8, "the reads on their indexes (SQLite's own plan), and the same few a page whether a search finds three"
               " people or twenty-two"):
        try:
            w = world(b)
            cookie = "; ".join(f"{c_['name']}={c_['value']}" for c_ in w["mira"].ctx.cookies(BASE))
            out = subprocess.run([sys.executable, "-c", READS, "mira", cookie], cwd=ROOT,
                                 env=OWN.as_sqlite(ENV, os.path.join(TMP, "plans.db")), capture_output=True,   # SQLite's own plan
                                 text=True, timeout=180)
            got = json.loads(out.stdout.strip().splitlines()[-1]) if out.returncode == 0 and out.stdout.strip() else {"err": out.stderr[-600:]}
            plans = got.get("plans", {})
            on = {"the people you follow": ["ix_social_follows_", "ix_social_people_words_person"],
                  "everybody else": ["ix_social_people_words_key", "ix_social_follows_pair"],
                  "signed out": ["ix_social_people_words_key"]}
            missing = {k: [ix for ix in v if not any(ix in line for line in plans.get(k, []))] for k, v in on.items()}
            scans = {k: [line for line in v if re.match(r"SCAN (social_people|social_people_words|social_follows)\b", line)]
                     for k, v in plans.items()}
            check("the reads on their indexes (SQLite's own plan): the people you follow through your follows and each"
                  " one's ways (ix_social_people_words_person); everybody else on the ways' own index"
                  " (ix_social_people_words_key), whom you follow asked of the pair's; never a scan of the people, the"
                  " ways or the follows",
                  len(plans) == 3 and not any(missing.values()) and not any(scans.values())
                  and got.get("sent") == {"the people you follow": 1, "everybody else": 1, "signed out": 1},
                  json.dumps({"missing": missing, "scans": scans, "sent": got.get("sent"), "plans": plans,
                              "err": got.get("err")})[:1200])
            pages = got.get("pages", {})
            check("the same few reads a page whether a search finds three people or twenty-two: the Gallery with"
                  " People (\"pa\", \"kiwi\"), See all's first twenty, its Load more, and a search typed in the box each"
                  " read the people's ways twice at most",
                  len(pages) == 5 and all(v[0] <= 2 and v[2] == 200 for v in pages.values())
                  and pages["the Gallery, pa"][0] == pages["the Gallery, kiwi"][0] and pages["See all, kiwi"][1] == 20
                  and pages["Load more, kiwi"][1] == 2 and pages["the Gallery, kiwi"][1] == 3
                  and pages["a search typed, kiwi"][1] == 3,
                  json.dumps(pages))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(8, exc)

    # ------------------------------------------------------------------ 9
    # Every frame from now for `ms`, into window.__fpFrames: [time, the swap's
    # opacity, the People part's first person (or none), the page's scroll].
    # (A frame's time is its own, not when the check's turn came.)
    FRAMES = r"""(ms) => { const s = document.querySelector('[data-gal-swap]'); let t0 = null; window.__fpFrames = [];
      requestAnimationFrame(function f(t) { if (t0 === null) t0 = t; const r = s.querySelector('.fp-row .fp-words span');
        window.__fpFrames.push([Math.round(t - t0), +getComputedStyle(s).opacity, r ? r.textContent : null, scrollY]);
        if (t - t0 < ms) requestAnimationFrame(f); }); }"""

    if part(9, "kind: a search's People part fades out and back with the tiles, changed only unseen, on every frame;"
               " the page does not scroll"):
        try:
            w = world(b)
            seen = {}
            for screen in ("phone", "desk"):
                ctx, pg = browser_as(b, w["mira"], screen, "light")
                go(pg, "/explore", wait=500)
                pg.focus("[data-gal-q]")
                pg.wait_for_timeout(200)
                y0 = pg.evaluate("() => scrollY")
                pg.evaluate(FRAMES, 2200)
                pg.keyboard.type("kiwi", delay=25)
                pg.wait_for_timeout(2300)
                seen[screen] = (y0, pg.evaluate("() => window.__fpFrames"))
                close_ctx(ctx, pg)
            res = {}
            for screen, (y0, fr) in seen.items():
                came = next((i for i, f in enumerate(fr) if f[2] == "@kiwi07"), None)
                out_ = [f[1] for f in fr[:came]] if came is not None else []
                back_ = [f[1] for f in fr[came:]] if came is not None else []
                # (A page held up in the middle of it shows fewer of its frames, and the fade has taken its time all the same.)
                whole = max((i for i, o in enumerate(out_) if o >= 0.98), default=None)
                gone = fr[whole:came + 1] if came is not None and whole is not None else []
                held = max((b_[0] - a_[0] for a_, b_ in zip(gone, gone[1:])), default=0)
                res[screen] = {"came_at": fr[came][1] if came is not None else None,
                               "fading": sum(1 for o in out_ if 0.02 < o < 0.98), "took": gone[-1][0] - gone[0][0] if gone else 0, "held": held, "rising": sum(1 for o in back_ if 0.02 < o < 0.98),
                               "ends": back_[-1] if back_ else None, "scroll": sorted({f[3] for f in fr}), "at": y0}
            check("a search typed in the box: the tiles and the People part fade out together over several frames, the"
                  " people change only once they cannot be seen (under 5% when Kiwi 07 first shows), and fade back up"
                  " over several frames to whole; the page does not scroll (phone and desk)",
                  len(res) == 2 and all(r["came_at"] is not None and r["came_at"] < 0.05 and (r["fading"] >= 2 or r["held"] > 40 and r["took"] >= 80)
                                        and r["rising"] >= 2 and r["ends"] == 1 and r["scroll"] == [r["at"]] for r in res.values()),
                  json.dumps(res))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(9, exc)

    # ------------------------------------------------------------------ 10
    if part(10, "contrast and targets: the mock's own figures, off the paint too; every word at 4.5:1, every target"
                " 44px, the box 16px"):
        try:
            w = world(b)
            calcs, paints, reads, lows, smalls, fields = {}, {}, {}, [], [], []
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    tag = f"{screen} {scheme}"
                    for who, path, name in ((w["mira"], "/explore?q=pa", "the Gallery, signed in"),
                                            (None, "/explore?q=pa", "the Gallery, signed out"),
                                            (w["mira"], "/explore?q=kiwi&who=people", "See all")):
                        ctx, pg = browser_as(b, who, screen, scheme)
                        go(pg, path, wait=500)
                        if name == "the Gallery, signed in":
                            for part_, sel in (("name", ".fp-row .fp-words b"), ("handle", ".fp-row .fp-words span"),
                                               ("people", "#fpPeople"), ("drawings", ".fp-box h2.fp-sec:not(#fpPeople)")):
                                c_ = pg.evaluate(CALC, sel)
                                calcs[(tag, part_)] = c_ and c_["ratio"]
                                paints[(tag, part_)] = off_paint(pg, c_ and c_["box"], c_ and c_["beside"])
                            pg.evaluate("() => scrollTo(0, 0)")
                            pg.wait_for_timeout(150)
                        got = pg.evaluate(READ, "main")
                        reads[(tag, name)] = [got["read"], got["lowest"]]
                        lows += [f"{tag} {name}: {x}" for x in got["low"]]
                        smalls += [f"{tag} {name}: {x}" for x in got["small"]]
                        fields += [f"{tag} {name}: {x}" for x in got["fields"]]
                        pg.evaluate("() => { const m = document.querySelector('[data-gal-next]'); if (m && !m.hidden) m.scrollIntoView({ block: 'center' }); }")
                        pg.wait_for_timeout(150)
                        got = pg.evaluate(READ, "main")
                        smalls += [f"{tag} {name} (lower): {x}" for x in got["small"]]
                        lows += [f"{tag} {name} (lower): {x}" for x in got["low"]]
                        close_ctx(ctx, pg)
            # The page went lilac on Nov 27 (#f7f5fa, the owner's "Go for it"): the light figures the mock had on
            # #f6f8fa (16.86 and 7.10) are 16.58 and 6.98 on it.
            mock = {"light": {"name": 16.58, "handle": 6.98, "people": 16.58, "drawings": 16.58},
                    "dark": {"name": 16.56, "handle": 10.12, "people": 16.56, "drawings": 16.56}}
            off = {" ".join(k): v for k, v in calcs.items() if v != mock[k[0].split()[1]][k[1]]}
            check("the mock's own figures, phone and desk: the name 16.58:1 light and 16.56:1 dark on the page's"
                  " ground, the @handle 6.98 and 10.12, the \"People\" and \"Drawings\" headings 16.58 and 16.56",
                  len(calcs) == 16 and not off, json.dumps({"off": off, "all": {" ".join(k): v for k, v in calcs.items()}})[:700])
            check("...and read off the paint: the name, the @handle and both headings 4.5:1 or more against the ground"
                  " beside them, phone and desk, light and dark",
                  len(paints) == 16 and all(v and v["best"] >= 4.5 for v in paints.values()),
                  json.dumps({" ".join(k): v and v["best"] for k, v in paints.items()}))
            check("every word on the Gallery with its People (signed in and out) and on See all at 4.5:1 or more on what"
                  " is painted behind it, every target 44px or more (a row's link, Follow, See all, Load more), the box"
                  " 16px or more; phone and desk, light and dark",
                  len(reads) == 12 and all(v[0] >= 10 for v in reads.values()) and not lows and not smalls and not fields,
                  f"low {lows[:4]}; small {smalls[:4]}; fields {fields[:3]}; read {json.dumps({' / '.join(k): v for k, v in reads.items()})[:400]}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(10, exc)

    # ------------------------------------------------------------------ 12
    # SEARCH OF ITS OWN, ITS PLACE (the owner's "Yes to all", Nov 22, to round two of the "Blooby and Search" mock).
    # The places shown, in the order SEEN (a phone's bar left to right, a desk's rail top to bottom), each with its
    # link, whether it is the page you are on, where its icon's middle is, whether it is painted where it stands,
    # and the magnifier's line; and the order a KEYBOARD takes them in, read by Tab from the first.
    PLACES12 = r"""() => { const vis = [...document.querySelectorAll('nav.nav > a, nav.nav > button')]
        .filter(e => e.getClientRects().length && !e.classList.contains('brand'));
      const name = e => { const n = e.querySelector('.tab-name'); return (n && n.firstChild ? n.firstChild.textContent : e.textContent).trim(); };
      const desk = innerWidth >= 900;
      const seen = vis.slice().sort((a, b) => { const p = a.getBoundingClientRect(), q = b.getBoundingClientRect();
                                                return desk ? p.top - q.top : p.left - q.left; });
      return { dom: vis.map(name), seen: seen.map(e => { const r = e.getBoundingClientRect(), ic = e.querySelector('.tab-ic svg, .tab-ic .face-ring');
          const i = ic && ic.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
          const lens = e.querySelector('svg.ic-find');
          return { name: name(e), href: e.getAttribute('href'), current: e.getAttribute('aria-current'),
                   left: Math.round(r.left * 10) / 10, top: Math.round(r.top * 10) / 10, bottom: Math.round(r.bottom * 10) / 10,
                   w: Math.round(r.width * 10) / 10, icx: i ? Math.round((i.left + i.width / 2) * 10) / 10 : null,
                   hit: !!at && (at === e || e.contains(at)), lens: lens ? +lens.getAttribute('stroke-width') : null }; }),
        vw: innerWidth }; }"""
    TABS12 = r"""(n) => { const first = [...document.querySelectorAll('nav.nav > .tab')].find(e => e.getClientRects().length);
      first.focus(); return n; }"""
    FOCUSED12 = r"""() => { const e = document.activeElement; if (!e || !e.closest('nav.nav')) return null;
      const n = e.querySelector('.tab-name'); return (n && n.firstChild ? n.firstChild.textContent : e.textContent).trim(); }"""

    if part(12, "Search of its own, its place: five in a phone's bar, Make in the middle; a desk's rail with Search"
                " under the Gallery; lit on its own page alone; a keyboard takes them in the order seen"):
        try:
            w = world(b)
            got12 = {}
            for screen in ("phone", "desk"):
                for who in (w["mira"], None):
                    ctx, pg = browser_as(b, who, screen, "light")
                    for path in ("/", "/search"):
                        go(pg, path, wait=500)
                        v = pg.evaluate(PLACES12)
                        pg.evaluate(TABS12, 0)
                        keys = [pg.evaluate(FOCUSED12)]
                        for _ in range(len(v["seen"]) - 1):
                            pg.keyboard.press("Tab")
                            keys.append(pg.evaluate(FOCUSED12))
                        v["keys"] = keys
                        got12[(screen, "in" if who else "out", path)] = v
                    close_ctx(ctx, pg)
            want = {("phone", "in"): ["Home", "Gallery", "Make", "Search", "You"],
                    ("phone", "out"): ["Home", "Gallery", "Make", "Search", "Sign in"],
                    # Signed in, BloobToob's tab under the Gallery (Dec 19; the top-bar mock showed what is under it one row down)
                    ("desk", "in"): ["Home", "Gallery", "BloobToob", "Search", "Activity", "Letters", "Make", "How it works", "Settings", "You"],
                    ("desk", "out"): ["Home", "Gallery", "Search", "Make", "How it works", "Sign in"]}
            names = {" ".join(k): [x["name"] for x in v["seen"]] for k, v in got12.items()}
            check("the places, in the order seen: a phone's bar Home, Gallery, Make, Search, You (Sign in before you"
                  " sign in); a desk's rail Home, Gallery, BloobToob, Search, Activity, Letters, Make, How it works, Settings, You"
                  " (Search under the Gallery, BloobToob between them once you are signed in, since Dec 19; Make the big button"
                  " below); on Home and on Search",
                  len(got12) == 8 and all(names[" ".join(k)] == want[k[:2]] for k in got12), json.dumps(names))
            bar = {}
            for k, v in got12.items():
                if k[0] != "phone":
                    continue
                ws = [x["w"] for x in v["seen"]]
                make = next((x for x in v["seen"] if x["name"] == "Make"), {})
                bar[" ".join(k)] = {"w": sorted(set(ws)), "make": make.get("icx"), "mid": v["vw"] / 2,
                                    "hit": all(x["hit"] for x in v["seen"])}
            check("a phone's five places are one width each, the bar's room in five (77.2px of a 402px phone), Make's"
                  " purple round in the very middle of the screen (201), each painted where it stands",
                  len(bar) == 4 and all(len(x["w"]) == 1 and abs(x["w"][0] - (402 - 16) / 5) <= 0.1
                                        and x["make"] is not None and abs(x["make"] - x["mid"]) <= 0.5 and x["hit"]
                                        for x in bar.values()), json.dumps(bar))
            lit = {}
            for k, v in got12.items():
                s_ = next((x for x in v["seen"] if x["name"] == "Search"), None)
                lit[" ".join(k)] = {"href": s_ and s_["href"], "lens": s_ and s_["lens"],
                                    "current": [x["name"] for x in v["seen"] if x["current"] == "page"]}
            check("Search's place leads to /search, and is the place lit on its own page alone (its magnifier's"
                  " line heavier there, 2.9 to the 2.1 it is drawn in elsewhere); on Home, Home is lit and Search is not",
                  len(lit) == 8 and all(x["href"] == "/search" for x in lit.values())
                  and all((x["current"] == ["Search"] and x["lens"] == 2.9) if k.endswith("/search")
                          else (x["current"] == ["Home"] and x["lens"] == 2.1) for k, x in lit.items()),
                  json.dumps(lit))
            rail = {}
            for k, v in got12.items():
                if k[0] != "desk":
                    continue
                # Signed in, BloobToob's tab stands between them (Dec 19): each the rail's own 4px from the next.
                order = ["Gallery", "BloobToob", "Search"] if k[1] == "in" else ["Gallery", "Search"]
                got = [next((x for x in v["seen"] if x["name"] == n), None) for n in order]
                rail[" ".join(k)] = ([round(z["top"] - a["bottom"], 1) for a, z in zip(got, got[1:])]
                                     if all(got) else None)
            check("on a desk's rail Search sits right under the Gallery, the rail's own 4px between them; signed in,"
                  " BloobToob's tab between them (Dec 19), 4px from each",
                  len(rail) == 4 and all(x and all(g == 4 for g in x) for x in rail.values()), json.dumps(rail))
            keys = {" ".join(k): v["keys"] for k, v in got12.items()}
            check("a keyboard takes the places in the order they are seen, phone and desk, signed in and out (one Search"
                  " link shown at each width, each where it is read; CSS order would move the picture and not the focus)",
                  len(keys) == 8 and all(v["keys"] == [x["name"] for x in v["seen"]] for v in got12.values()),
                  json.dumps(keys))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(12, exc)

    # ------------------------------------------------------------------ 13
    # SEARCH'S PAGE: the box and what it finds; before a search, the recent searches (search.js), kept on the phone.
    PAGE13 = r"""() => { const q = document.querySelector('[data-gal-q]'), qr = q && q.getBoundingClientRect();
      const rec = document.querySelector('[data-recent]'), none = document.querySelector('[data-recent-none]');
      const painted = e => { if (!e || !e.getClientRects().length) return false; const r = e.getBoundingClientRect();
        const x = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!x && (x === e || e.contains(x)); };
      const rows = [...document.querySelectorAll('[data-recent-list] > li')].map(li => {
        const r = li.getBoundingClientRect(), x = li.querySelector('.rs-x'), xr = x.getBoundingClientRect(), a = li.querySelector('a');
        const ring = li.querySelector('.face-ring');
        return { words: [...li.querySelectorAll('.fp-words b, .fp-words span')].map(e => e.textContent).join(' '),
                 href: a.getAttribute('href'), h: Math.round(r.height), x: [Math.round(xr.width), Math.round(xr.height)],
                 label: x.getAttribute('aria-label'), xHit: painted(x),
                 face: ring ? (ring.querySelector('.skribl-face img') ? 'picture' : ring.querySelector('.face-blank') ? 'circle' : 'none') : null,
                 weight: getComputedStyle(li.querySelector('.fp-words b')).fontWeight }; });
      const clear = document.querySelector('[data-recent-clear]'), cr = clear && clear.getBoundingClientRect();
      return { title: document.title, h1: (document.querySelector('.page-title') || {}).textContent,
               box: q ? [q.type, q.getAttribute('aria-label'), q.placeholder, parseFloat(getComputedStyle(q).fontSize), Math.round(qr.height), q.value] : null,
               pills: !!document.querySelector('[data-gal-pick]'),
               top: [!!document.querySelector('.top-menu') && painted(document.querySelector('.top-menu')),
                     !!document.querySelector('.top-bell') && painted(document.querySelector('.top-bell'))],
               recent: !!rec && !rec.hidden, rows, clear: clear && !rec.hidden ? [clear.textContent.replace(/\s+/g, ' ').trim(), Math.round(cr.height), painted(clear)] : null,
               none: none && !none.hidden ? [none.textContent.trim(), painted(none)] : null,
               people: [...document.querySelectorAll('[data-fp-box] .fp-row .fp-words span')].map(e => e.textContent.trim()),
               all: (() => { const a = document.querySelector('[data-fp-box] .fp-all a'); return a ? a.getAttribute('href') : null; })(),
               tiles: [...document.querySelectorAll('[data-gal-grid] .gal-tile')].map(t => t.getAttribute('href')),
               nones: [...document.querySelectorAll('[data-gal-none]')].filter(n => !n.hidden).map(n => n.getAttribute('data-gal-none')),
               key: (document.querySelector('[data-gal-swap]') || {}).getAttribute ? document.querySelector('[data-gal-swap]').getAttribute('data-recent-key') : null,
               said: (document.querySelector('[data-recent-said]') || {}).textContent || '',
               path: location.pathname + location.search, stay: !!window.__stay }; }"""
    KEPT13 = "(k) => { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch (e) { return 'refused'; } }"
    # Every frame: the part that fades, how seen it is, and whether the recent searches are in it or the people found.
    FRAMES13 = r"""(ms) => { window.__rsFrames = []; const t0 = performance.now();
      (function f() { const s = document.querySelector('[data-gal-swap]'), r = document.querySelector('[data-recent]');
        window.__rsFrames.push([Math.round(performance.now() - t0), Math.round(+getComputedStyle(s).opacity * 1000) / 1000, !r.hidden,
                                document.querySelectorAll('[data-fp-box] .fp-row').length]);
        if (performance.now() - t0 < ms) requestAnimationFrame(f); })(); }"""
    REFUSE13 = ("Object.defineProperty(window, 'localStorage', { configurable: true, get() { throw new DOMException('refused',"
                " 'SecurityError'); } });")

    def rest13(pg):
        """The part that fades back to whole after a search, a pick of a recent one, or an emptied box."""
        pg.wait_for_timeout(450)
        try:
            pg.wait_for_function("() => { const s = document.querySelector('[data-gal-swap]'); return !s.classList.contains('is-out')"
                                 " && getComputedStyle(s).opacity === '1'; }", timeout=8000)
        except Exception:  # noqa: BLE001 -- one that never comes back is its row's own red
            pass
        pg.wait_for_timeout(250)

    if part(13, "Search's page: the box, what it finds as the Gallery finds it and posts' drawings too; before a search the quiet line, then the"
                " recent searches (newest first, an × each, Clear all, ten at most, kept on the phone for each person);"
                " changed only unseen; every word 4.5:1, every target 44px"):
        try:
            w = world(b)
            mira = w["mira"]
            KEY = "blooby.search.v1.mira"
            ctx, pg = browser_as(b, mira, "phone", "light")
            go(pg, "/search", wait=500)
            first = pg.evaluate(PAGE13)
            check("Search, nothing searched yet: its title and heading Search, the Gallery's box in Search's words"
                  " (\"Search people, posts and drawings\": B13, section 14; 16px or more, 44px tall,"
                  " empty), no pills, the ☰ and the bell at its top as the Gallery has; under the box one quiet line,"
                  " \"Find people, posts and drawings.\", painted; no Recent, no tiles, no \"nothing matches\" words; the"
                  " list kept under this person's own name",
                  first["title"] == "Search \u2014 Blooby" and first["h1"] == "Search" and first["box"]
                  and first["box"][:3] == ["search", "Search people, posts and drawings", "Search people, posts and drawings"]
                  and first["box"][3] >= 16 and first["box"][4] >= 44 and first["box"][5] == "" and not first["pills"]
                  and first["top"] == [True, True] and first["none"] == ["Find people, posts and drawings.", True]
                  and not first["recent"] and not first["tiles"] and not first["nones"] and first["key"] == KEY,
                  json.dumps(first))
            search_box(pg, "pa")
            typed = pg.evaluate(PAGE13)
            go(pg, "/explore?q=pa", wait=500)
            gallery = pg.evaluate(PAGE13)
            go(pg, "/search?q=pa", wait=500)
            art13, post13 = f"/p/{w['art']}", f"/p/{w['post']}"
            check("typed (\"pa\", key by key): the people the Gallery's box finds, in its order (Theo Park first, whom"
                  " Mira follows), See all to Search's own people alone, then every drawing found: the art the"
                  " Gallery's box finds and, beside it, a post's drawing, which the Gallery (art alone) does not hold;"
                  " the address says the search; the quiet line gone",
                  typed["people"] == ["@theo", "@pam", "@patti"] and typed["people"] == gallery["people"]
                  and typed["all"] == "/search?q=pa&who=people" and gallery["tiles"]
                  and all(t in typed["tiles"] for t in gallery["tiles"]) and art13 in gallery["tiles"]
                  and post13 in typed["tiles"] and post13 not in gallery["tiles"]
                  and typed["path"] == "/search?q=pa" and typed["none"] is None and not typed["recent"],
                  json.dumps({"search": {k: typed[k] for k in ("people", "all", "tiles", "path", "none", "recent")},
                              "gallery": {k: gallery[k] for k in ("people", "all", "tiles")}}))
            # Kept: words searched with the keyboard's Search, and a person opened from what was found.
            pg.focus("[data-gal-q]")
            pg.keyboard.press("End")
            pg.keyboard.press("Enter")
            pg.wait_for_timeout(300)
            after_enter = pg.evaluate(KEPT13, KEY)
            with pg.expect_navigation(timeout=15000):
                press(pg, pg.locator("[data-fp-box] .fp-row .fp-who", has_text="@pam").first)
            pg.wait_for_function("() => document.readyState === 'complete'", timeout=15000)
            opened = [pg.evaluate("() => location.pathname"), pg.evaluate(KEPT13, KEY)]
            go(pg, "/search", wait=500)
            back = pg.evaluate(PAGE13)
            check("kept on the phone: the words searched with the keyboard's Search (\"pa\"), then Pam Lee opened from"
                  " what was found goes to the top; back on Search, Recent shows them newest first (Pam Lee, her face"
                  " and @handle, a link to her page; then \"pa\" in a name's size but not its weight), an × on each"
                  " named for what it takes away, 44px and painted; Clear all, 44px tall; no quiet line",
                  after_enter == [{"t": "q", "q": "pa"}] and opened[0] == "/@pam"
                  and [r.get("t") + ":" + (r.get("h") or r.get("q")) for r in (opened[1] or [])] == ["p:pam", "q:pa"]
                  and back["recent"] and [r["words"] for r in back["rows"]] == ["Pam Lee @pam", "pa"]
                  and back["rows"][0]["href"] == "/@pam" and back["rows"][0]["face"] in ("picture", "circle")
                  and back["rows"][1]["href"] == "/search?q=pa" and back["rows"][1]["weight"] == "400"
                  and back["rows"][0]["weight"] == "600"
                  and [r["label"] for r in back["rows"]] == ["Remove Pam Lee from recent searches", "Remove “pa” from recent searches"]
                  and all(r["x"] == [44, 44] and r["xHit"] and r["h"] >= 64 for r in back["rows"])
                  and back["clear"] and back["clear"][0] == "Clear all recent searches" and back["clear"][1] >= 44 and back["clear"][2]
                  and back["none"] is None,
                  json.dumps({"enter": after_enter, "opened": opened, "back": {k: back[k] for k in ("recent", "rows", "clear", "none")}}))
            # A recent search searches again, in place; an emptied box brings the list back.
            pg.evaluate("() => { window.__stay = 1; }")
            press(pg, pg.locator("[data-recent-list] li a.rs-go").first)
            rest13(pg)
            again = pg.evaluate(PAGE13)
            kept_again = pg.evaluate(KEPT13, KEY)
            pg.fill("[data-gal-q]", "")
            pg.dispatch_event("[data-gal-q]", "input")
            rest13(pg)
            emptied = pg.evaluate(PAGE13)
            check("a recent search tapped searches again here, in place (the page never leaves): the box says it, the"
                  " address says it, the people found show, and it goes back to the top of the list; the box emptied,"
                  " the list is back and what was found is gone",
                  again["stay"] and again["box"][5] == "pa" and again["path"] == "/search?q=pa"
                  and again["people"] == ["@theo", "@pam", "@patti"] and not again["recent"]
                  and [r.get("h") or r.get("q") for r in (kept_again or [])] == ["pa", "pam"]
                  and emptied["stay"] and emptied["recent"] and [r["words"] for r in emptied["rows"]] == ["pa", "Pam Lee @pam"]
                  and not emptied["people"] and not emptied["tiles"] and emptied["path"] == "/search" and not emptied["nones"],
                  json.dumps({"again": {k: again[k] for k in ("stay", "box", "path", "people", "recent")}, "kept": kept_again,
                              "emptied": {k: emptied[k] for k in ("stay", "recent", "rows", "people", "tiles", "path", "nones")}}))
            # An × takes one away; Clear all the rest.
            press(pg, "[data-recent-list] li:first-child .rs-x")
            pg.wait_for_timeout(250)
            one = [pg.evaluate(PAGE13), pg.evaluate(KEPT13, KEY)]
            press(pg, "[data-recent-clear]")
            pg.wait_for_timeout(250)
            cleared = [pg.evaluate(PAGE13), pg.evaluate(KEPT13, KEY)]
            check("an × takes its row away, from the screen and the phone, and a screen reader hears what went; Clear"
                  " all takes the rest, says so, and the quiet line is back",
                  [r["words"] for r in one[0]["rows"]] == ["Pam Lee @pam"] and [r.get("h") for r in (one[1] or [])] == ["pam"]
                  and one[0]["said"] == "“pa” is off your recent searches."
                  and not cleared[0]["recent"] and cleared[1] == [] and cleared[0]["none"] == ["Find people, posts and drawings.", True]
                  and cleared[0]["said"] == "Your recent searches are cleared.",
                  json.dumps({"one": [one[0]["rows"], one[1], one[0]["said"]], "cleared": [cleared[0]["recent"], cleared[1],
                                                                                         cleared[0]["none"], cleared[0]["said"]]}))
            # Ten at most, newest first.
            for i in range(1, 13):
                pg.fill("[data-gal-q]", f"word {i:02d}")
                pg.keyboard.press("Enter")
            pg.wait_for_timeout(300)
            ten = pg.evaluate(KEPT13, KEY)
            pg.fill("[data-gal-q]", "")
            pg.dispatch_event("[data-gal-q]", "input")
            rest13(pg)
            shown_ten = [r["words"] for r in pg.evaluate(PAGE13)["rows"]]
            check("ten at most, newest first: twelve searched, the ten newest kept and shown, word 12 first",
                  [r.get("q") for r in (ten or [])] == [f"word {i:02d}" for i in range(12, 2, -1)]
                  and shown_ten == [f"word {i:02d}" for i in range(12, 2, -1)], json.dumps({"kept": ten, "shown": shown_ten}))
            # A face whose picture cannot be had (a phone offline; here an address with nothing there): the empty
            # circle. (A face gone from the site is never this: its address answers with Skribl's blank paper.)
            pg.evaluate("(k) => localStorage.setItem(k, JSON.stringify([{ t: 'p', h: 'pam', n: 'Pam Lee', u: '/@pam',"
                        " f: '/static/skribl/no-such-face.png', v: {} }]))", KEY)
            go(pg, "/search", wait=900)
            gone_face = pg.evaluate(PAGE13)["rows"]
            check("a recent person whose face picture cannot be had (a phone offline) shows the empty circle, never a"
                  " broken picture", [r["face"] for r in gone_face] == ["circle"], json.dumps(gone_face))
            close_ctx(ctx, pg)
            # Each person's own: nobody's list is not Mira's, and the Gallery has none.
            ctx, pg = browser_as(b, None, "phone", "light")
            go(pg, "/search", wait=500)
            nobody = pg.evaluate(PAGE13)
            go(pg, "/explore", wait=500)
            search_box(pg, "pa")
            pg.fill("[data-gal-q]", "")
            pg.dispatch_event("[data-gal-q]", "input")
            rest13(pg)
            gal_empty = pg.evaluate(PAGE13)
            close_ctx(ctx, pg)
            check("each person's own list: signed out the page keeps nobody's (its own key), and shows the quiet line;"
                  " the Gallery is as it was, no recent searches there, and its emptied box brings its art back",
                  nobody["key"] == "blooby.search.v1" and nobody["none"] == ["Find people, posts and drawings.", True]
                  and not nobody["recent"] and gal_empty["key"] is None and not gal_empty["recent"] and gal_empty["none"] is None
                  and len(gal_empty["tiles"]) >= 1 and gal_empty["path"] == "/explore",
                  json.dumps({"nobody": {k: nobody[k] for k in ("key", "none", "recent")},
                              "gallery": {k: gal_empty[k] for k in ("key", "recent", "none", "path")} | {"tiles": len(gal_empty["tiles"])}}))
            # A phone that keeps nothing (storage refused): the quiet line, and searching works.
            ERR0 = len(ERRS)
            ctx, pg = browser_as(b, mira, "phone", "light", init=REFUSE13)
            go(pg, "/search", wait=500)
            refused = pg.evaluate(PAGE13)
            search_box(pg, "pa")
            pg.keyboard.press("Enter")
            pg.wait_for_timeout(300)
            refused_typed = pg.evaluate(PAGE13)
            close_ctx(ctx, pg)
            check("a phone that keeps nothing (storage refused, as a private window can): the quiet line, the search finds"
                  " the same people, nothing breaks",
                  refused["none"] == ["Find people, posts and drawings.", True] and not refused["recent"]
                  and refused_typed["people"] == ["@theo", "@pam", "@patti"] and len(ERRS) == ERR0,
                  json.dumps({"refused": refused["none"], "people": refused_typed["people"], "errors": ERRS[ERR0:][:3]}))
            # Kind: the list and what is found trade places only while the part that fades cannot be seen.
            kind = {}
            for screen in ("phone", "desk"):
                ctx, pg = browser_as(b, mira, screen, "light")
                go(pg, "/search", wait=400)
                pg.evaluate("(k) => localStorage.setItem(k, JSON.stringify([{ t: 'q', q: 'kiwi' }, { t: 'q', q: 'pa' }]))", KEY)
                go(pg, "/search", wait=500)
                pg.focus("[data-gal-q]")
                pg.evaluate(FRAMES13, 2400)
                pg.keyboard.type("pa", delay=25)
                pg.wait_for_timeout(2500)
                went = pg.evaluate("() => window.__rsFrames")
                pg.evaluate(FRAMES13, 2400)
                pg.fill("[data-gal-q]", "")
                pg.dispatch_event("[data-gal-q]", "input")
                pg.wait_for_timeout(2500)
                came = pg.evaluate("() => window.__rsFrames")
                close_ctx(ctx, pg)
                gone_at = next((f for f in went if not f[2]), None)
                found_at = next((f for f in went if f[3] > 0), None)
                back_at = next((f for f in came if f[2]), None)
                kind[screen] = {"list gone": gone_at and gone_at[1], "people in": found_at and found_at[1],
                                "list back": back_at and back_at[1], "ends": [went[-1][1:], came[-1][1:]],
                                "fading": sum(1 for f in went if 0.02 < f[1] < 0.98), "rising": sum(1 for f in came if 0.02 < f[1] < 0.98)}
            check("kind, never jumpy: the recent searches go, and the people found come, only while the part that fades"
                  " cannot be seen (under 5%), and the list comes back the same way when the box is emptied; each fades"
                  " over several frames to whole (phone and desk)",
                  len(kind) == 2 and all(k["list gone"] is not None and k["list gone"] < 0.05 and k["people in"] is not None
                                         and k["people in"] < 0.05 and k["list back"] is not None and k["list back"] < 0.05
                                         and k["fading"] >= 2 and k["rising"] >= 2 and k["ends"][0][0] == 1 and k["ends"][1][0] == 1
                                         for k in kind.values()), json.dumps(kind))
            # Every word 4.5:1, every target 44px, the box 16px: the quiet line, the list, what is found.
            lows, smalls, fields, reads = [], [], [], {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    ctx, pg = browser_as(b, mira, screen, scheme)
                    go(pg, "/search", wait=400)
                    pg.evaluate("(k) => localStorage.removeItem(k)", KEY)
                    for name, setup in (("the quiet line", None), ("the list", "list"), ("what is found", "pa")):
                        if setup == "list":
                            pg.evaluate("(k) => localStorage.setItem(k, JSON.stringify([{ t: 'p', h: 'pam', n: 'Pam Lee', u: '/@pam' },"
                                        " { t: 'q', q: 'a cat sleeping' }]))", KEY)
                        go(pg, "/search" + ("?q=pa" if setup == "pa" else ""), wait=500)
                        got = pg.evaluate(READ, "main")
                        tag = f"{screen} {scheme} {name}"
                        reads[tag] = [got["read"], got["lowest"]]
                        lows += [f"{tag}: {x}" for x in got["low"]]
                        smalls += [f"{tag}: {x}" for x in got["small"]]
                        fields += [f"{tag}: {x}" for x in got["fields"]]
                    close_ctx(ctx, pg)
            check("every word on Search at 4.5:1 or more on what is painted behind it, every target 44px or more (an"
                  " ×, Clear all, a recent row, See all), the box 16px or more: the quiet line, the list and what is"
                  " found, phone and desk, light and dark",
                  len(reads) == 12 and all(v[0] >= 2 for v in reads.values()) and not lows and not smalls and not fields,
                  f"low {lows[:4]}; small {smalls[:4]}; fields {fields[:3]}; read {json.dumps(reads)[:500]}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(13, exc)

    # ------------------------------------------------------------------ 11
    if part(14, "Search finds posts of words: \"Posts\" between People and the drawings, two of Home's own cards and See"
                " all, its own page with Load more; every rule; the Gallery unchanged"):
        # SEARCH FINDS POSTS OF WORDS (B13: the owner's "Yes to all", Dec 18, to its mock's A; DECISIONS.md, "Search
        # finds posts of words"). Its own people and its own word, "zephyr", nobody else's.
        try:
            ana = someone(b, "ana14", "Ana Ruiz")
            kip = someone(b, "kip14", "Kip Moss")
            lu = someone(b, "lu14", "Lu Pine")
            nat = someone(b, "nat14", "Nat Vale")
            zed = someone(b, "zephlane", "Zephyr Lane")
            mo = someone(b, "mo14", "Mo Field")
            oz = someone(b, "oz14", "Oz Brook")

            def words14(who, words, **more):
                c = who.client()
                c.get("/")
                st, j = c.post_json("/posts", {"words": words, **more})
                return j.get("post") if st == 200 and isinstance(j, dict) else None

            older = [words14(kip, f"Zephyr note {i}") for i in range(21)]
            drawn = make_post(kip, "A zephyr, drawn")                          # a drawing: a tile, never a card
            down = words14(kip, "Zephyr, taken down")
            db_write("update social_posts set taken_down_at = CURRENT_TIMESTAMP where public_id = ?", (down,))
            muted = words14(mo, "Zephyr from Mo")
            blocked = words14(oz, "Zephyr from Oz")
            by_name = words14(zed, "Good morning, everyone")                   # found by its maker's name
            lu_post = words14(lu, "Any zephyr fans here?")
            quoted = words14(lu, "A zephyr worth quoting", quote=drawn)         # a quote of words: no drawing of its own
            nat_post = words14(nat, "Zephyr at dawn")
            ref = {"mute": mute(ana, "mo14"), "block": block(oz, "ana14")}
            want_all = [nat_post, quoted, lu_post, by_name] + older[::-1]

            SEC14 = """() => { const box = document.querySelector('[data-fp-box]'); if (!box) return null;
              const kids = [...box.children].map(e => e.matches('.fp-people') ? 'people' : e.matches('.sp-box') ? 'posts'
                : e.matches('h2') ? 'h2:' + e.textContent.trim() + (e.classList.contains('sr') ? ' (unseen)' : '') : e.tagName);
              const sec = box.querySelector('.sp-box'), all = sec && sec.querySelector('.sp-all a');
              return { order: kids, head: sec ? sec.querySelector('.fp-sec').textContent.trim() : null,
                       cards: sec ? [...sec.querySelectorAll('.sp-list > .post-card')].map(c => c.getAttribute('data-post')) : [],
                       all: all ? [all.textContent.replace(/\\s+/g, ' ').trim(), all.getAttribute('href')] : null,
                       tiles: [...document.querySelectorAll('[data-gal-grid] [data-post]')].map(t => t.getAttribute('data-post')),
                       box: (document.querySelector('[data-gal-q]') || {}).placeholder || null,
                       nones: [...document.querySelectorAll('[data-gal-none]')].filter(n => !n.hidden).map(n => n.getAttribute('data-gal-none')) }; }"""
            ctx, pg = browser_as(b, ana)
            go(pg, "/search?q=zephyr", wait=600)
            sec = pg.evaluate(SEC14)
            close_ctx(ctx, pg)
            check("Search \"zephyr\": People, then \"Posts\" with two of Home's own cards, the newest first (Nat's, then"
                  " Lu's quote), and See all (more than two match), then the drawings' heading; the drawn post a tile"
                  " among the drawings, never a card; nothing taken down, nobody she muted, nobody across a block",
                  all(older) and sec is not None
                  and sec["order"] == ["people", "posts", "h2:Drawings"] and sec["head"] == "Posts"
                  and sec["cards"] == [nat_post, quoted]
                  and sec["all"] == ["See all posts›", "/search?q=zephyr&who=posts"]
                  and drawn in sec["tiles"] and not {down, muted, blocked} & set(sec["cards"] + sec["tiles"])
                  and ref == {"mute": 200, "block": 200},
                  json.dumps({"section": sec, "ref": ref, "want": want_all[:3]}))
            # SEE ALL, its own page: every one, newest first, twenty, then Load more.
            ctx, pg = browser_as(b, ana)
            go(pg, "/search?q=zephyr&who=posts", wait=600)
            ALL14 = """() => ({ title: document.title, h1: (document.querySelector('.page-title') || {}).textContent,
              top: (document.querySelector('.top-title') || {}).textContent, back: (document.querySelector('.top-back') || {}).getAttribute && document.querySelector('.top-back').getAttribute('href'),
              who: (document.querySelector('[data-gal-find] input[name="who"]') || {}).value || null,
              cards: [...document.querySelectorAll('[data-gal-grid] > .post-card')].map(c => c.getAttribute('data-post')),
              feed: !!document.querySelector('.feed[data-gal-grid]'),
              more: (b => b && !b.hidden)(document.querySelector('[data-gal-next]')) })"""
            first = pg.evaluate(ALL14)
            press(pg, "[data-gal-next]")
            pg.wait_for_function("() => document.querySelectorAll('[data-gal-grid] > .post-card').length > 20", timeout=10000)
            pg.wait_for_timeout(400)
            after = pg.evaluate(ALL14)
            close_ctx(ctx, pg)
            check("See all, its own page: \"Posts\" at its top with the way back to the search, the box keeping to"
                  " posts, Home's own list of cards: twenty, newest first, then Load more brings the rest in order",
                  first["title"] == "Posts \u2014 Blooby" and first["h1"] == "Posts" and first["top"] == "Posts"
                  and first["back"] == "/search?q=zephyr" and first["who"] == "posts" and first["feed"]
                  and first["cards"] == want_all[:20] and first["more"]
                  and after["cards"] == want_all and not after["more"],
                  json.dumps({"first": dict(first, cards=len(first["cards"])), "after": dict(after, cards=len(after["cards"])),
                              "want": len(want_all), "order ok": first["cards"] == want_all[:20]}))
            # TYPED IN THE BOX: the Posts come with the People part; two alone, no See all; no drawings, said kindly.
            q1 = words14(lu, "A quokka on the road")
            q2 = words14(nat, "Quokka smiles")
            ctx, pg = browser_as(b, ana)
            go(pg, "/search", wait=500)
            search_box(pg, "quokka")
            typed = pg.evaluate(SEC14)
            press(pg, pg.locator(".sp-list > .post-card [data-post-menu]").first)
            pg.wait_for_timeout(700)
            sheet = pg.evaluate("() => { const w = document.getElementById('postSheet'); return !!w && w.classList.contains('is-open'); }")
            close_ctx(ctx, pg)
            check("typed in the box, the Posts come with the People part: two cards, newest first, and no See all at two;"
                  " no drawings match, said so of the drawings (\"No drawings match that.\"), never \"Nothing matches\";"
                  " and a card's ⋯ opens its sheet, as on Home",
                  typed is not None and typed["cards"] == [q2, q1] and typed["all"] is None
                  and typed["order"] == ["posts", "h2:Drawings"]
                  and typed["nones"] == ["search-people"] and sheet is True,
                  json.dumps({"typed": typed, "sheet": sheet}))
            # THE GALLERY IS ART, as it was: no Posts there, and its box keeps its words. Signed out, Search the same.
            ctx, pg = browser_as(b, ana)
            go(pg, "/explore?q=zephyr", wait=600)
            gal = pg.evaluate(SEC14)
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, None)
            go(pg, "/search?q=zephyr", wait=600)
            out = pg.evaluate(SEC14)
            close_ctx(ctx, pg)
            check("the Gallery is art, as it was: no Posts on its search, its box \"Search people and drawings\"; signed out,"
                  " Search's Posts the same two newest, its box \"Search people, posts and drawings\"",
                  gal is not None and "posts" not in gal["order"] and gal["box"] == "Search people and drawings"
                  and out is not None and out["cards"] == [nat_post, quoted] and out["box"] == "Search people, posts and drawings",
                  json.dumps({"gallery": gal, "signed out": out}))
            # ITS LOOK, as mocked: See all People's own, the heading People's, the cards 10px apart; on a phone a row
            # of drawings still starts on the first screen.
            LOOK14 = """() => { const a = document.querySelector('.sp-all a'), h = document.querySelector('.sp-box .fp-sec'),
                ph = document.querySelector('.fp-people .fp-sec'), cs = [...document.querySelectorAll('.sp-list > .post-card')],
                g = document.querySelector('[data-gal-grid]');
              const lum = (c) => { const v = c.slice(0, 3).map(x => x / 255).map(x => x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
              const rgb = (s) => (s.match(/[\\d.]+/g) || []).map(Number).slice(0, 4);
              const ground = (e) => { for (let x = e; x; x = x.parentElement) { const b = rgb(getComputedStyle(x).backgroundColor); if (b.length >= 3 && (b.length < 4 || b[3] > 0.9)) return b; } return [255, 255, 255]; };
              const ratio = (x, y) => { const p = lum(x), q = lum(y); return Math.round(((Math.max(p, q) + 0.05) / (Math.min(p, q) + 0.05)) * 100) / 100; };
              if (!a || !h || !ph || cs.length < 2) return null;
              const r = a.getBoundingClientRect(), s = getComputedStyle(a), hs = getComputedStyle(h), ps = getComputedStyle(ph);
              const pa = document.querySelector('.fp-people .fp-all a'), pas = pa && getComputedStyle(pa);
              return { all: { type: s.fontSize + ' ' + s.fontWeight, color: s.color, h: Math.round(r.height), contrast: ratio(rgb(s.color), ground(a)),
                              inside: r.right <= innerWidth + 0.5 },
                       people_all: pas ? pas.fontSize + ' ' + pas.fontWeight + ' ' + pas.color : null,
                       head: hs.fontSize + ' ' + hs.fontWeight + ' ' + hs.color, people_head: ps.fontSize + ' ' + ps.fontWeight + ' ' + ps.color,
                       gap: Math.round(cs[1].getBoundingClientRect().top - cs[0].getBoundingClientRect().bottom),
                       grid: Math.round(g.getBoundingClientRect().top + scrollY), screen: innerHeight,
                       wide: document.documentElement.scrollWidth <= innerWidth }; }"""
            # The mock's case: the two newest are a line of words each (a quote brings its drawing, and is taller).
            words14(lu, "Zephyr, a line")
            words14(nat, "Zephyr, another")
            looks = {}
            for screen, scheme in (("phone", "light"), ("phone", "dark"), ("desk", "light")):
                ctx, pg = browser_as(b, ana, screen, scheme)
                go(pg, "/search?q=zephyr", wait=600)
                looks[f"{screen}/{scheme}"] = pg.evaluate(LOOK14)
                close_ctx(ctx, pg)
            check("its look, as mocked: See all People's own small violet words (16px, 600), 44px, inside the screen,"
                  " 4.5:1 or more (7.6 and 9.9 as mocked); \"Posts\" People's own heading; the two cards 10px apart;"
                  " on a phone a row of drawings still starts on the first screen; nothing wider than the screen",
                  all(v and v["all"]["type"] == "16px 600" and v["all"]["h"] >= 44 and v["all"]["inside"]
                      and v["all"]["contrast"] >= 4.5
                      and v["head"] == v["people_head"] and v["gap"] == 10 and v["wide"] for v in looks.values())
                  and looks["phone/light"]["grid"] < looks["phone/light"]["screen"],
                  json.dumps(looks))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(14, exc)

    if part(11, "no page errors, no console errors and no CSP violations"):
        try:
            for who in list(_people.values()):
                ERRS.extend(f"csp: {v}" for v in who.csp())
            check("no page errors, no console errors and no CSP violations, in every browser the suite opened",
                  not ERRS, f"{len(ERRS)}: {ERRS[:4]}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(11, exc)

    b.close()

bad = [(n, d) for ok, n, d in results if not ok]
print("\n" + "=" * 62)
print(f"{len(results) - len(bad)}/{len(results)} passed"
      + (("  FAILURES: " + "; ".join(n for n, _ in bad)) if bad else ""))
sys.exit(1 if bad else 0)
