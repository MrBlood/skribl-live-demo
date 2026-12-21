#!/usr/bin/env python3
"""Edit post (the owner's "all yes, build it", Dec 9, to the Edit post mock;
DECISIONS.md, "Edit post, built"; docs/SOCIAL-SITE.md, "Edit post"), through
the demo's own server, with Chromium's virtual authenticator for the site's
people and the owner's two-hands switch on.

  1. SAVING (posts.post_edit; skribl/creation.py replace_post): a post's
     words changed, "edited" set, its time kept, its drawing untouched;
     refused for somebody else's post, without the page's token, signed out,
     words past the limit, nothing left; its mentions as its words say now,
     somebody named before keeping their time, somebody named newly told;
     its drawing changed: a new version with an id of its own, the version
     before naming it and emptied, its date and plays with the new one, the
     old link page, drawing and picture sending people on, the newest alone
     listed; the post deleted, every version goes; an art post's title
     changed with its drawing, never alone; a draw-back keeps the drawing it
     answered (the version before kept whole and served as it was, its link
     page sending people on); a draw-back's own drawing not this edit's, its
     words are; the photo a drawing already has kept by its address, with
     the new version's own row, and somebody else's address refused.
  2. THE ⋯ AND MAKE: Edit post first in your own post's menu, none in
     somebody else's, the menu inside the phone and scrolling to Delete post
     (since Copy drawing link it no longer fits, #1273); Make as Edit post (its title, Save,
     its words and drawing, Edit drawing and Wrap it again, no Remove, no tools,
     no who line); put away unsaved, what Make held put back; Edit drawing with
     every line, a line added, saved with new words; Wrap it again opening the
     editor's own Post sheet.
  3. ART IN THE PAD AND FLIP: Save with a check, the drawing with every line;
     the sheet without the pill, its head and line, the title as posted, Save
     changes with a check; saved to its page, "edited"; the draw-back line;
     Flip's art in Flip with every page.
  4. UNDO REACHES THE POSTED LINES: the Pad (Undo ready as the drawing opens,
     Redo, the line undone out of what is saved); Flip (a page's lines).
  5. POST AGAIN: your own drawing's repost sheet (Repost, Quote, Post again);
     Make with a copy attached; posted, a new post with a new drawing, the
     first's lines and picture, the first as it was; never somebody else's,
     never a draw-back (no row, the copy refused).
  6. THE LIBRARY'S EDIT (Skribl on its own, at the demo's name): Edit first in
     a row whose key this browser holds, the Library's line saying change;
     the editor that made it on it (?edit=), every line there, Undo reaching
     them, Save with a check; the sheet a change (its head, "Its link stays
     the same.", the title, no gallery tick, Save changes); saved, back in the
     Library on the newest version with its key, the old link sending people
     on; the key still taking it down, every version. Never by account: a
     drawing Blooby's post holds refused, its author signed in; the
     signed-in Library with no Edit; a key that does not fit told before
     anybody draws (nothing laid, nothing sent); and where a host says its
     post holds a drawing (HOSTED, a process of its own), its key refused
     too, 409.
  7. "EDITED", A LITTLE NOTE (the owner's "A lilac, build it", Dec 10): on
     an art post's head, a post's head and a post's own date line, light and
     dark on a touch phone, the word alone (the dot before it outside) on
     the site's note lilac with violet words, read as painted: 4.5:1 and
     more on it, 1.08:1 and more from the page, a pill 6px each side;
     nothing moving (a head and a date line as tall as one not edited, the
     time where it was, as many lines, the pill the word's box and 1px);
     a post never edited saying nothing of it.
  9. NO PAGE ERRORS, NO CONSOLE ERRORS AND NO CSP VIOLATIONS (run last).

EDITPOST_PART=<n>[,<m>] runs those sections only (calibration). Every row was
shown red by breaking one part and green as built: DECISIONS.md, "Edit post,
built" and "Edit post, part two".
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
PART = os.environ.get("EDITPOST_PART", "")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nEDITPOST {n} — {label}")
    return True


def stopped(n, exc):
    """A section whose steps could not go on (a control not there, a page that
    never came) says so as a red row, and the run goes on to the next."""
    check(f"section {n} ran to its end", False, str(exc).splitlines()[0][:200] if str(exc) else repr(exc))


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence Edit post works.")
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
TMP = tempfile.mkdtemp(prefix="editpost-")
DB = os.path.join(TMP, "site.db")
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=f"sqlite:///{DB}", SECRET_KEY="verify-editpost-" + secrets.token_hex(8),
           SKRIBL_CSRF_PROTECT="1", SKRIBL_SOCIAL_FIRST_INVITE=FIRST, SKRIBL_STAND_IN="0",
           SKRIBL_TRUSTED_PROXIES="1", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000",
           # THE SITE'S OWN ADDRESS (section 9), as blooby.app is: 127.0.0.1 here. Every other section asks at
           # localhost, which keeps the demo's name.
           # A DRAW-BACK KEEPS THE DRAWING IT ANSWERED: two hands on, so a draw-back names the version it
           # answered (social_posts.drawn_on_skribl_id), as the owner's switch does on the live site.
           SKRIBL_SOCIAL_TWO_HANDS="1",
           # THE SITE'S OWN ADDRESS, as blooby.app is: 127.0.0.1 here; every other request asks at localhost.
           # Unlocked: the lock is verify_lock's (app.py, _site_lock).
           SKRIBL_SOCIAL_HOME_HOSTS="127.0.0.1", BLOOBY_LOCK="0")
for k in ("SKRIBL_SOCIAL", "SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_DEMO_IDENTITY",
          "SKRIBL_DEMO_LOGIN_KEY", "SKRIBL_SOCIAL_HOSTS", "SKRIBL_SQLITE_FOREIGN_KEYS", "SKRIBL_MEDIA_BACKEND"):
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
    con = sqlite3.connect(DB, timeout=10)
    try:
        return con.execute(sql, args).fetchall()
    finally:
        con.close()


def db_write(sql, args=()):
    con = sqlite3.connect(DB, timeout=10)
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
    link = (BASE + "/social/join#" + FIRST) if not db("select id from social_people limit 1") else cli("invite")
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
    c.get("/social/")
    st, j = c.post_json("/social/posts", {"words": words, "payload": payload or drawing(seed=seed)})
    return j.get("post") if st == 200 and isinstance(j, dict) else None


def make_drawing(who, title, seed=0, vis="public"):
    """A drawing from the Pad (shown in the gallery when public): its skribl's public id, or None."""
    who.pg.goto(BASE + "/social/")
    st, sid = who.pg.evaluate(PAD, [title, vis, seed])
    return sid if st == 201 else None


def page_of(on):
    kind, oid = on
    return f"/social/{'p' if kind == 'p' else 'b'}/{oid}"


def block(who, handle):
    c = who.client()
    c.get("/social/")
    return c.post_json(f"/social/@{handle}/block", {})[0]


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

# ---- what this suite reads and sends ------------------------------------------------
HOME = BASE.replace("localhost", "127.0.0.1")   # the site's own address for the run, as blooby.app


def png_data(color=(124, 92, 255), size=(8, 8)):
    """A small real PNG as a data URL, a photo's shape."""
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, "PNG")
    return "data:image/png;base64," + __import__("base64").b64encode(buf.getvalue()).decode()


def with_photo(d, data):
    d = json.loads(json.dumps(d))
    d["frames"][0]["photo"] = {"data": data, "fit": "cover", "opacity": 1}
    return d


def poster_of(post_or_sid, small=False):
    return f"/s/{post_or_sid}/poster" + ("?w=s" if small else "")


def edit(who, post, body, token=None):
    """Edit post's Save, as the site's pages send it: (status, answer)."""
    c = who.client()
    c.get("/social/")
    return c.post_json(f"/social/p/{post}/edit", body, token=token)


def edit_info(who, post):
    c = who.client()
    c.get("/social/")
    st, text = c._req("GET", f"/social/p/{post}/edit")
    try:
        return st, json.loads(text)
    except ValueError:
        return st, text


def post_row(post):
    got = db("select words, skribl_id, edited_at, created_at, title, undrawable, drawn_on_skribl_id"
             " from social_posts where public_id = ?", (post or "",))
    return dict(zip(("words", "skribl", "edited", "created", "title", "undrawable", "on"), got[0])) if got else None


def sk_row(sid):
    got = db("select public_id, replaced_by, payload_json, created_at, views_total, visibility, title, id"
             " from skribl_posts where public_id = ?", (sid or "",))
    if not got:
        return None
    r = dict(zip(("id", "replaced_by", "payload", "created", "views", "visibility", "title", "row"), got[0]))
    try:
        r["payload"] = json.loads(r["payload"]) if isinstance(r["payload"], str) else r["payload"]
    except ValueError:
        pass
    return r


def raw(path, who=None, base=BASE):
    """A GET that does not follow a redirect: (status, Location, body)."""
    h = {"X-Forwarded-For": who.xff if who else address()}
    if who:
        h["Cookie"] = "; ".join(f"{c['name']}={c['value']}" for c in who.ctx.cookies(BASE))
    op = urllib.request.build_opener(_NoRedirect())
    try:
        with op.open(urllib.request.Request(base + path, headers=h), timeout=30) as r:
            return r.status, r.headers.get("Location") or "", r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Location") or "", e.read()


def mentions_of(post):
    return sorted(db("select p.handle, m.created_at from social_mentions m join social_people p on p.id = m.person_id"
                     " join social_posts s on s.id = m.post_id where s.public_id = ?", (post or "",)))


def lines(k=4, n=12, seed=0):
    """A drawing of `k` lines, `n` points each, as the Pad's Add hands one back: one group a line."""
    pts, groups = [], []
    for g in range(k):
        for i in range(n):
            pts.append({"x": round(150 + g * 120 + i * 6, 1), "y": round(200 + math.sin((i + seed + g) / 3) * 40, 1),
                        "color": "#7c5cff", "size": 7, "t": (g * n + i) * 30, "start": i == 0})
        groups.append(n)
    return {"version": 2, "schemaVersion": 2, "playbackMode": "replay",
            "canvasSize": {"cssWidth": 816, "cssHeight": 612},
            "frames": [{"strokes": pts, "strokeGroups": groups, "background": {"color": "#f6f2ea"}}]}


def art_post(who, title, payload=None, seed=0):
    """An art post as the Post sheet sends one: (status, answer)."""
    c = who.client()
    c.get("/social/")
    body = {"art": True, "payload": payload or drawing(seed=seed)}
    if title is not None:
        body["title"] = title
    return c.post_json("/social/posts", body)


# WHERE MEDIA ARE KEPT APART (SKRIBL_MEDIA_BACKEND=local here; R2 on the live site's plan), a drawing names
# its photo by address, and a change sends that address back (creation._carried_media). Checked in a process
# of its own, on a database and a store of its own, with no site in between: on SQLite the site's own reads
# hold the lock the store's claim commits under (verify_socialdrawback's STORE says the same).
STORE = r"""
import base64, io, json, sys
import sqlalchemy as sa
from PIL import Image
from app import app, db
from skribl import create_post, replace_post, SkriblRejected
def png(c):
    b = io.BytesIO(); Image.new("RGB", (8, 8), c).save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
def drawing(n):
    pts = [{"x": 100 + i * 5, "y": 200, "color": "#7c5cff", "size": 6, "t": i * 30, "start": i == 0} for i in range(n)]
    return {"version": 2, "schemaVersion": 2, "playbackMode": "replay", "canvasSize": {"cssWidth": 816, "cssHeight": 612},
            "frames": [{"strokes": pts, "strokeGroups": [n], "background": {"color": "#f6f2ea"}}]}
def photo(p, d):
    p = json.loads(json.dumps(p)); p["frames"][0]["photo"] = {"data": d, "fit": "cover"}; return p
def row(pid):
    r = db.session.execute(sa.text("select id, payload_json from skribl_posts where public_id = :p"), {"p": pid}).first()
    return (r[0], json.loads(r[1]) if isinstance(r[1], str) else r[1]) if r else (None, None)
def rows(rid):
    return db.session.execute(sa.text("select count(*) from skribl_post_media where post_id = :i"), {"i": rid}).scalar()
out = {}
with app.app_context():
    db.create_all()
    with app.test_request_context("/"):
        # Committed between each, so the store's claim (its own connection) never waits on this one's lock.
        a = create_post(photo(drawing(30), png((124, 92, 255))), author_id="site:kit")
        db.session.commit()
        other = create_post(photo(drawing(30), png((240, 80, 80))), author_id="site:ana")
        db.session.commit()
        aid, ap = row(a.public_id)
        out["address"] = ap["frames"][0]["photo"]["data"]
        ours = row(other.public_id)[1]["frames"][0]["photo"]["data"]
        db.session.commit()
        made = replace_post(a.public_id, photo(drawing(44), out["address"]), author_id="site:kit")
        db.session.commit()
        nid, np_ = row(made.public_id)
        out["newest"] = made.public_id
        out["kept"] = np_["frames"][0]["photo"]["data"]
        out["rows"] = [rows(nid), rows(aid)]
        store = app.blueprints["skribl"].skribl_media_store
        key = db.session.execute(sa.text("select media_key from skribl_post_media where post_id = :i"), {"i": nid}).scalar()
        got = store.read(key)
        out["bytes"] = bool(got and got[0])
        db.session.commit()
        try:
            replace_post(made.public_id, photo(drawing(20), ours), author_id="site:kit")
            db.session.commit()
            out["foreign"] = "taken"
        except SkriblRejected:
            db.session.rollback()
            out["foreign"] = "refused"
        out["after_foreign"] = db.session.execute(sa.text("select public_id from skribl_posts where replaced_by is null"
                                                          " and user_id = 'site:kit'")).scalar()
        # SKRIBL'S OWN LISTING (its Gallery, a feed): a public drawing changed, the newest alone listed.
        pub = create_post(dict(drawing(25), visibility="public", title="Public cat"), author_id="site:kit")
        db.session.commit()
        pub2 = replace_post(pub.public_id, dict(drawing(31), title="Public cat"), author_id="site:kit")
        db.session.commit()
        from skribl import list_public_posts
        listed = [i["id"] if isinstance(i, dict) else getattr(i, "public_id", None) for i in list_public_posts(limit=50)[0]]
        api = app.test_client().get("/api/skribls?limit=50").get_json() or {}
        out["listed"] = {"old": pub.public_id, "new": pub2.public_id, "feed": listed,
                         "api": [i.get("id") for i in api.get("items", [])]}
print(json.dumps(out))
"""


# HOSTED: what Skribl's own edit answers where a HOST says its post holds a drawing (set_source_resolver, as
# examples/host_app installs one; the demo's site does not, and needs none: its drawings are made with an account,
# so they have no key). Run in a process of its own, on a database of its own, with the resolver installed there.
HOSTED = r"""
import json, re
import sqlalchemy as sa
from app import app, db
from skribl import create_post
from skribl.models import set_source_resolver
def drawing(n):
    pts = [{"x": 100 + i * 5, "y": 200, "color": "#7c5cff", "size": 6, "t": i * 30, "start": i == 0} for i in range(n)]
    return {"version": 2, "schemaVersion": 2, "playbackMode": "replay", "canvasSize": {"cssWidth": 816, "cssHeight": 612},
            "frames": [{"strokes": pts, "strokeGroups": [n], "background": {"color": "#f6f2ea"}}]}
out = {}
with app.app_context():
    db.create_all()
    with app.test_request_context("/"):
        held = create_post(dict(drawing(20), title="Held"))
        db.session.commit()
        free = create_post(dict(drawing(20), title="Free"))
        db.session.commit()
    set_source_resolver(lambda ids: {i: "/posts/1" for i in ids if i == held.public_id}, app=app)
    c = app.test_client()
    page = c.get("/skribl-pad").get_data(as_text=True)
    m = re.search(r'SKRIBL_CSRF_TOKEN = "([^"]+)"', page)
    h = {"X-Skribl-CSRF": m.group(1) if m else ""}
    def asked(pid, key):
        return c.get(f"/api/skribls/{pid}?for=edit", headers={"X-Skribl-Delete-Token": key}).get_json() or {}
    a, f, w = asked(held.public_id, held.delete_token), asked(free.public_id, free.delete_token), asked(free.public_id, "k" * 43)
    out["asked"] = [a.get("changeHere"), a.get("changeWhere"), f.get("changeHere"), w.get("changeHere")]
    r = c.put(f"/api/skribls/{held.public_id}", json={"payload": drawing(30), "deleteToken": held.delete_token}, headers=h)
    out["held"] = [r.status_code, (r.get_json() or {}).get("error")]
    r = c.put(f"/api/skribls/{free.public_id}", json={"payload": drawing(30), "deleteToken": free.delete_token}, headers=h)
    out["free"] = [r.status_code, (r.get_json() or {}).get("id")]
    out["held_row"] = db.session.execute(sa.text("select replaced_by from skribl_posts where public_id = :p"),
                                         {"p": held.public_id}).scalar()
print(json.dumps(out))
"""


def hosted_probe():
    """HOSTED, run on its own database: what it found."""
    d = tempfile.mkdtemp(prefix="hosted-", dir=TMP)
    env = dict(ENV, DATABASE_URL=f"sqlite:///{os.path.join(d, 'hosted.db')}")
    r = subprocess.run([sys.executable, "-c", HOSTED], cwd=ROOT, env=env, capture_output=True, text=True, timeout=180)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {"error": (r.stderr or r.stdout)[-600:]}


def store_probe():
    """STORE, run on its own database and store: what it found."""
    d = tempfile.mkdtemp(prefix="store-", dir=TMP)
    env = dict(ENV, DATABASE_URL=f"sqlite:///{os.path.join(d, 'store.db')}", SKRIBL_MEDIA_BACKEND="local",
               SKRIBL_MEDIA_ROOT=os.path.join(d, "media"))
    r = subprocess.run([sys.executable, "-c", STORE], cwd=ROOT, env=env, capture_output=True, text=True, timeout=180)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {"error": (r.stderr or r.stdout)[-600:]}


def strokes_of(payload):
    fr = (payload or {}).get("frames") or [{}]
    return len((fr[0] or {}).get("strokes") or [])


# ---- the screens ------------------------------------------------------------------
FLIPDOC = json.loads((ROOT / "skribl/static/help/demos/flip-bounce.json").read_text())
FLIPDOC.pop("thumbnail", None)


def press(pg, sel):
    """A finger on a phone (a touch phone taps), a click on a desk."""
    loc = pg.locator(sel).first
    if pg.evaluate("() => matchMedia('(pointer: coarse)').matches"):
        loc.tap(timeout=5000)
    else:
        loc.click(timeout=5000)


def open_menu(pg):
    """The post's own ⋯, on its page."""
    press(pg, ".post-page button[aria-controls=postSheet]")
    pg.wait_for_function("() => !document.getElementById('postSheet').hidden", timeout=10000)
    pg.wait_for_timeout(600)


ROWS = r"""() => [...document.querySelectorAll('#postSheet .post-act')].filter(e => e.getClientRects().length)
  .map(e => ((e.querySelector('b') || e).textContent || '').trim().split('\n')[0].trim())"""


def make_open(pg):
    pg.evaluate("""() => { const b = [...document.querySelectorAll('[data-make]')].find(e => e.getClientRects().length
      && getComputedStyle(e).visibility !== 'hidden'); b.click(); }""")
    pg.wait_for_function("() => { const w = document.getElementById('composeSheet'); return !!w && !w.hidden; }", timeout=15000)
    pg.wait_for_timeout(700)


def editing_open(pg, drawing_=True):
    """Make, opened by Edit post, its drawing there when it has one."""
    pg.wait_for_function("() => { const w = document.getElementById('composeSheet');"
                         " return !!w && !w.hidden && w.classList.contains('is-editing'); }", timeout=15000)
    if drawing_:
        pg.wait_for_function("() => !document.querySelector('#composeSheet [data-compose-draft]').hidden", timeout=15000)
    pg.wait_for_timeout(700)


def frame_of(pg, box):
    fe = pg.wait_for_selector(box + " .facepad-frame", state="attached", timeout=15000)
    pg.wait_for_function("(s) => { const o = document.querySelector(s); return !o.hidden && o.classList.contains('is-ready'); }",
                         arg=box, timeout=30000)
    return fe, fe.content_frame()


def line_in(pg, fe, fr):
    """A line drawn on the editor's canvas with the pointer, as a person draws one."""
    r = fr.evaluate("() => { const b = document.querySelector('#canvas, #pad').getBoundingClientRect();"
                    " return { x: b.x, y: b.y, w: b.width, h: b.height }; }")
    fb = fe.bounding_box()
    x0, y0 = fb["x"] + r["x"] + r["w"] * 0.2, fb["y"] + r["y"] + r["h"] * 0.25
    pg.mouse.move(x0, y0)
    pg.mouse.down()
    for k in range(1, 18):
        pg.mouse.move(x0 + k * r["w"] * 0.025, y0 + math.sin(k / 3) * 12)
        pg.wait_for_timeout(16)
    pg.mouse.up()
    pg.wait_for_timeout(300)


MAKE2 = r"""() => { const w = document.getElementById('composeSheet'), q = s => w.querySelector(s);
  const seen = e => !!e && !e.hidden && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden';
  const t = q('[data-compose-editing]');
  return { title: seen(t) ? t.textContent.trim() : null, save: q('[data-compose-post]').textContent.trim(),
           cancel: seen(q('[data-compose-cancel]')), words: q('[data-compose-words]').value,
           drawing: seen(q('[data-compose-draft]')), edit: seen(q('[data-compose-edit]')), wrap: seen(q('[data-compose-wrap]')),
           remove: seen(q('[data-compose-remove]')), tools: [...w.querySelectorAll('[data-compose-open], [data-compose-yours]')].filter(seen).length,
           who: seen(q('[data-compose-who]')),
           titleSize: seen(t) ? [getComputedStyle(t).fontSize, getComputedStyle(t).fontWeight] : null,
           top: Math.round(q('.cmp-top').getBoundingClientRect().height) }; }"""

SHEET3 = r"""() => { const d = document, seg = d.getElementById('postAs'), t = d.getElementById('postTitleInput');
  const seen = e => !!e && !e.hidden && e.getClientRects().length > 0;
  const icon = d.getElementById('postSubmitIcon'), path = icon && icon.querySelector('path');
  return { open: !d.getElementById('postOverlay').hidden, pill: seen(seg),
           head: (d.querySelector('#postSheet .export-head .post-head-words') || {}).textContent,
           line: (d.getElementById('postSub') || {}).textContent, title: t ? t.value : null, titleShown: seen(t),
           button: (d.getElementById('postSubmitLabel') || {}).textContent,
           check: !!(path && (path.getAttribute('d') || '').indexOf('M5 12.5') === 0),
           top: (d.querySelector('#postBtn .btn-label') || {}).textContent,
           topCheck: !!d.querySelector('#postBtn path[d^="M5 12.5"]') }; }"""


# "EDITED", A LITTLE NOTE (section 7): the two tokens as this page resolves them, and what a line holds.
TINT7 = r"""() => { const s = document.createElement('span');
  s.style.setProperty('background-color', 'var(--tint)'); s.style.setProperty('color', 'var(--accent-ink)');
  document.body.appendChild(s); const cs = getComputedStyle(s);
  const out = { bg: cs.backgroundColor, ink: cs.color }; s.remove(); return out; }"""

NOTE7 = r"""sel => { const box = document.querySelector(sel), meta = box.matches('.post-meta');
  const line = meta ? box : box.querySelector('.post-head .post-sub'), held = meta ? box : box.querySelector('.post-head');
  const time = line.querySelector('time'), ed = line.querySelector('.post-edited'), note = line.querySelector('.edited-note');
  // LINES ARE COUNTED BY THE WORDS' OWN BOXES, never an element's: the note's padding stands 1px above its words
  const ends = [], tw = document.createTreeWalker(line, NodeFilter.SHOW_TEXT);
  for (let n = tw.nextNode(); n; n = tw.nextNode()) {
    if (!n.textContent.trim()) continue;
    const r = document.createRange(); r.selectNodeContents(n);
    for (const q of r.getClientRects()) if (q.width > 0.5) ends.push(q.bottom);
  }
  ends.sort((a, c) => a - c);
  const hb = held.getBoundingClientRect(), tb = time.getBoundingClientRect();
  const nb = note ? note.getClientRects()[0] : null, eb = ed ? ed.getBoundingClientRect() : null;
  const cs = note ? getComputedStyle(note) : null;
  return { boxH: hb.height, timeTop: tb.top - hb.top, timeH: tb.height,
           lines: ends.filter((v, i) => i === 0 || v - ends[i - 1] > 6).length,
           text: ed ? ed.textContent : null, noteText: note ? note.textContent : null,
           before: note && note.previousSibling ? note.previousSibling.textContent : null,
           note: nb ? { x: nb.x, y: nb.y, w: nb.width, h: nb.height } : null,
           ed: eb ? { x: eb.x, y: eb.y, w: eb.width, h: eb.height } : null,
           bg: cs ? cs.backgroundColor : null, ink: cs ? cs.color : null,
           radius: cs ? parseFloat(cs.borderTopLeftRadius) : null,
           padL: cs ? cs.paddingLeft : null, padR: cs ? cs.paddingRight : null }; }"""


def rgb_of(css):
    """'rgb(231, 224, 255)' as (231, 224, 255)."""
    return tuple(int(round(float(v))) for v in re.findall(r"[\d.]+", css or "")[:3])


def contrast(a, b):
    """WCAG's contrast of two painted colours."""
    def lum(c):
        ch = [v / 255 for v in c]
        ch = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in ch]
        return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2]
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


with sync_playwright() as p:
    b = p.chromium.launch()
    kit = someone(b, "kit", "Kit Park")
    ana = someone(b, "ana", "Ana Ruiz")
    ben = someone(b, "ben", "Ben Ito")

    # ------------------------------------------------------------------ 1
    if part(1, "saving: words, mentions, a drawing's new version, a draw-back's, media"):
        try:
            # WORDS, CHANGED
            post = make_post(kit, "First day with the new pens.", seed=1)
            before = post_row(post)
            st, j = edit(kit, post, {"words": "First day with the new pens. Be kind."})
            after = post_row(post)
            check("a post's words, changed: saved, \"edited\" set, its time kept, its drawing untouched",
                  st == 200 and j.get("ok") and j.get("edited") is True
                  and after["words"] == "First day with the new pens. Be kind." and after["edited"]
                  and after["created"] == before["created"] and after["skribl"] == before["skribl"]
                  and not before["edited"],
                  f"{st} {j} {before} -> {after}")
            st_same, j_same = edit(kit, post, {"words": "First day with the new pens. Be kind."})
            check("the same words again change nothing (nothing new to say edited for)",
                  st_same == 200 and j_same.get("edited") is False and post_row(post)["edited"] == after["edited"],
                  f"{st_same} {j_same}")
            # REFUSED
            st_other, j_other = edit(ana, post, {"words": "Mine now"})
            c = kit.client()
            c.get("/social/")
            st_tok, _ = c.post_json(f"/social/p/{post}/edit", {"words": "No token"}, token="")
            st_out, _ = Client().post_json(f"/social/p/{post}/edit", {"words": "Nobody"})
            st_long, j_long = edit(kit, post, {"words": "x" * 600})
            c2 = kit.client()
            c2.get("/social/")
            st_w, j_w = c2.post_json("/social/posts", {"words": "Words alone, for now."})
            words_only = j_w.get("post") if isinstance(j_w, dict) else None
            st_empty, j_empty = edit(kit, words_only, {"words": "   "})
            st_info_other, _ = edit_info(ana, post)
            check("refused, nothing changed: somebody else's post (as gone), without the page's token, signed out,"
                  " words past the limit, and a post of words left with nothing; its edit info yours alone",
                  st_other == 404 and j_other.get("error") == "gone" and st_tok == 403 and st_out in (401, 403)
                  and st_long == 400 and st_empty == 400 and j_empty.get("error") == "empty"
                  and st_info_other == 404 and post_row(post)["words"] == "First day with the new pens. Be kind."
                  and post_row(words_only)["words"] == "Words alone, for now.",
                  f"other {st_other} {j_other}; token {st_tok}; out {st_out}; long {st_long} {j_long}; "
                  f"empty {st_empty} {j_empty}; info {st_info_other}")
            # MENTIONS, AS THE WORDS SAY NOW
            st_m, j_m = c2.post_json("/social/posts", {"words": "Drawn with @ana today."})
            mpost = j_m.get("post")
            first = mentions_of(mpost)
            time.sleep(1.1)
            edit(kit, mpost, {"words": "Drawn with @ana and @ben today."})
            second = mentions_of(mpost)
            edit(kit, mpost, {"words": "Drawn with @ben today."})
            third = mentions_of(mpost)
            ana_t = dict(first).get("ana")
            check("its mentions as its words say now: somebody named before keeps their row and its time, somebody"
                  " named newly gets one at the edit, somebody no longer named loses theirs",
                  [h for h, _ in first] == ["ana"] and [h for h, _ in second] == ["ana", "ben"]
                  and dict(second)["ana"] == ana_t and dict(second)["ben"] > ana_t and [h for h, _ in third] == ["ben"]
                  and dict(third)["ben"] == dict(second)["ben"],
                  f"{first} -> {second} -> {third}")
            # A DRAWING, CHANGED: A NEW VERSION
            old_sid = post_row(post)["skribl"]
            raw(f"/api/skribls/{old_sid}", who=ben)            # a play, counted
            old_before = sk_row(old_sid)
            st_d, j_d = edit(kit, post, {"payload": dict(drawing(n=55, seed=7), thumbnail=png_data((40, 160, 90), (120, 63)))})
            new_sid = post_row(post)["skribl"]
            old_after, new = sk_row(old_sid), sk_row(new_sid)
            check("its drawing changed: a new version with an id of its own, the version before naming it and"
                  " emptied (nothing names it), the post on the new one, \"edited\"",
                  st_d == 200 and new_sid and new_sid != old_sid and old_after and old_after["replaced_by"] == new_sid
                  and old_after["payload"] == {} and strokes_of(new["payload"]) == 55 and post_row(post)["edited"],
                  f"{st_d} {j_d} old {old_after and {k: old_after[k] for k in ('replaced_by', 'payload')}} new {new_sid}")
            check("the same drawing: its date, its plays and who may see it with the new version",
                  new["created"] == old_before["created"] and new["views"] == old_before["views"] >= 1
                  and new["visibility"] == old_before["visibility"],
                  f"before {old_before['created']} {old_before['views']} {old_before['visibility']}; "
                  f"new {new['created']} {new['views']} {new['visibility']}")
            pg_st, pg_loc, _ = raw(f"/s/{old_sid}")
            api_st, api_loc, _ = raw(f"/api/skribls/{old_sid}?for=wrap", who=kit)
            pic_st, pic_loc, _ = raw(poster_of(old_sid, small=True))
            new_pic, _, _ = raw(poster_of(new_sid))
            check("an old link sends people on: its page, its drawing and its picture to the newest's (a picture's"
                  " address the newest's own, never one a browser kept)",
                  pg_st == 302 and pg_loc.endswith(f"/s/{new_sid}") and api_st == 302
                  and api_loc.endswith(f"/api/skribls/{new_sid}?for=wrap") and pic_st == 302
                  and pic_loc.endswith(f"/s/{new_sid}/poster?w=s") and new_pic == 200,
                  f"page {pg_st} {pg_loc}; api {api_st} {api_loc}; picture {pic_st} {pic_loc}; new picture {new_pic}")
            # THE NEWEST ALONE, LISTED: Ana's art, in the site's Gallery at its own address
            st_a, j_a = art_post(ana, "Moon cat", seed=3)
            art = j_a.get("post")
            a0 = post_row(art)["skribl"]
            st_ae, j_ae = edit(ana, art, {"payload": drawing(n=48, seed=9), "title": "Moon cat at night"})
            a1 = post_row(art)["skribl"]
            st_l, _, body_l = raw("/api/skribls?limit=50", who=ana, base=HOME)
            listed = [i.get("id") for i in json.loads(body_l or b"{}").get("items", [])] if st_l == 200 else None
            check("the newest alone is listed (the site's Gallery at its own address): the art's new version, never"
                  " the one before",
                  st_ae == 200 and listed is not None and a1 in listed and a0 not in listed,
                  f"{st_ae} {j_ae}; listed {listed}; old {a0} new {a1}")
            check("an art post's title changed with its drawing: the post's and its drawing's in Skribl; never"
                  " alone (its drawing's title is kept with the drawing)",
                  post_row(art)["title"] == "Moon cat at night" and sk_row(a1)["title"] == "Moon cat at night"
                  and edit(ana, art, {"title": "Just a title"})[0] == 400
                  and post_row(art)["title"] == "Moon cat at night",
                  f"{post_row(art)} {sk_row(a1) and sk_row(a1)['title']}")
            # A DRAW-BACK KEEPS THE DRAWING IT ANSWERED
            cb = ben.client()
            cb.get("/social/")
            st_db, j_db = cb.post_json("/social/posts", {"words": "", "draw_back": art, "payload": drawing(n=20, seed=11)})
            back = j_db.get("post") if isinstance(j_db, dict) else None
            answered = post_row(back)["on"] if back else None
            st_ae2, j_ae2 = edit(ana, art, {"payload": drawing(n=61, seed=13), "title": "Moon cat at night"})
            a2 = post_row(art)["skribl"]
            kept = sk_row(a1)
            k_api, k_loc, k_body = raw(f"/api/skribls/{a1}", who=ben)
            k_page, k_page_loc, _ = raw(f"/s/{a1}")
            kept_strokes = strokes_of(json.loads(k_body or b"{}").get("skribl")) if k_api == 200 else None
            check("a draw-back keeps the drawing it answered: the version before kept whole beside the new, served"
                  " as it was; its link page sends people on to the newest",
                  st_db == 200 and answered == a1 and st_ae2 == 200 and a2 != a1 and post_row(back)["on"] == a1
                  and kept["replaced_by"] == a2 and strokes_of(kept["payload"]) == 48 and k_api == 200
                  and kept_strokes == 48 and k_page == 302 and k_page_loc.endswith(f"/s/{a2}"),
                  f"draw-back {st_db} {j_db} on {answered}; edit {st_ae2} {j_ae2}; kept {kept and kept['replaced_by']}"
                  f" {kept and strokes_of(kept['payload'])}; api {k_api} {kept_strokes}; page {k_page} {k_page_loc}")
            st_bd, j_bd = edit(ben, back, {"payload": drawing(n=20, seed=15)})
            st_bw, j_bw = edit(ben, back, {"words": "Gave it a hat"})
            check("a draw-back's own drawing is not this edit's (drawn over somebody else's); its words are",
                  st_bd == 400 and j_bd.get("error") == "drawback_drawing" and st_bw == 200
                  and post_row(back)["words"] == "Gave it a hat" and post_row(back)["on"] == a1,
                  f"{st_bd} {j_bd}; {st_bw} {j_bw}")
            # A PHOTO, KEPT: through the site, as the live site keeps media (in the drawing), the photo comes
            # back as the editor loaded it; where media are kept apart, by its address (store_probe, below).
            ppost = make_post(kit, "On a photo", payload=with_photo(drawing(seed=17), png_data()))
            p0 = post_row(ppost)["skribl"]
            got = json.loads(raw(f"/api/skribls/{p0}?for=edit", who=kit)[2] or b"{}").get("skribl") or {}
            photo0 = ((got.get("frames") or [{}])[0].get("photo") or {}).get("data")
            st_pe, j_pe = edit(kit, ppost, {"payload": with_photo(drawing(n=33, seed=19), photo0)})
            p1 = post_row(ppost)["skribl"]
            p1row = sk_row(p1)
            photo1 = ((p1row["payload"].get("frames") or [{}])[0].get("photo") or {}).get("data") if p1row else None
            check("the photo a drawing already has comes back with its change (kept in the drawing, as on the live"
                  " site)", st_pe == 200 and p1 != p0 and isinstance(photo0, str) and photo1 == photo0,
                  f"{st_pe} {j_pe}; {str(photo0)[:40]!r} -> {str(photo1)[:40]!r}")
            probe = store_probe()
            check("where media are kept apart, the photo comes back by its address: the new version holds it with a"
                  " row of its own, the version before emptied of it, the bytes still there; somebody else's"
                  " address refused, nothing changed",
                  probe.get("address") and not str(probe.get("address")).startswith("data:")
                  and probe.get("kept") == probe.get("address") and probe.get("rows") == [1, 0]
                  and probe.get("bytes") is True and probe.get("foreign") == "refused"
                  and probe.get("after_foreign") == probe.get("newest"), json.dumps(probe)[:600])
            lst = probe.get("listed") or {}
            check("Skribl's own listings (its Gallery's, a feed's) hold the newest version alone, never the one before",
                  lst.get("new") and lst["new"] in (lst.get("api") or []) and lst["old"] not in (lst.get("api") or [])
                  and lst["new"] in (lst.get("feed") or []) and lst["old"] not in (lst.get("feed") or []),
                  json.dumps(lst)[:500])
            # DELETED, EVERY VERSION GOES
            cdel = kit.client()
            cdel.get("/social/")
            st_x, _ = cdel.post_json(f"/social/p/{post}/delete", {})
            check("the post deleted: every version of its drawing goes",
                  st_x == 200 and sk_row(old_sid) is None and sk_row(new_sid) is None,
                  f"{st_x} old {sk_row(old_sid)} new {sk_row(new_sid) and sk_row(new_sid)['id']}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(1, exc)


    # ------------------------------------------------------------------ 2
    if part(2, "the ⋯'s Edit post, and Make as Edit post"):
        try:
            post2 = make_post(kit, "A cat at the window.", seed=31)
            ctx, pg = browser_as(b, kit, "phone", "light")
            go(pg, "/social/")
            make_open(pg)
            pg.fill("#composeSheet [data-compose-words]", "My own post, half written")
            pg.wait_for_timeout(700)
            press(pg, "#composeSheet [data-compose-cancel]")
            pg.wait_for_timeout(800)
            go(pg, f"/social/p/{post2}")
            open_menu(pg)
            rows = pg.evaluate(ROWS)
            # THE MENU ON THE PHONE. It fitted when Edit post came in (843px of 874, 7 to spare); Copy drawing
            # link (#1273, the owner's yes to the link mock) is a row of two lines, and since then your own post's
            # ⋯ scrolls within itself to Delete post (908 in its 850 in CI's face). What a person has is what is
            # read: the sheet inside the screen, and Delete post painted once a person has scrolled the sheet to
            # its end. SCROLLED AS A PERSON DOES, with the wheel over it: a script's scrollTo moves a box that
            # does not scroll for anybody (overflow hidden), and read that way this row stayed green on it.
            fit = pg.evaluate(r"""() => {
              const s = document.querySelector('#postSheet .make-sheet'), r = s.getBoundingClientRect();
              return { scroll: s.scrollHeight, box: s.clientHeight, top: Math.round(r.top), bottom: Math.round(r.bottom),
                       screen: innerHeight, x: r.left + r.width / 2, y: Math.max(r.top, 0) + Math.min(r.height, innerHeight) / 2 }; }""")
            pg.mouse.move(fit["x"], fit["y"])
            pg.mouse.wheel(0, 2400)
            pg.wait_for_timeout(700)
            fit.update(pg.evaluate(r"""() => {
              const s = document.querySelector('#postSheet .make-sheet'), d = s.querySelector('[data-act=delete]');
              const q = d && d.getBoundingClientRect();
              const hit = q && q.height ? document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2) : null;
              const out = { scrolled: Math.round(s.scrollTop), deletePainted: !!(hit && d.contains(hit)) };
              s.scrollTo({ top: 0, behavior: 'instant' });
              return out; }"""))
            for k in ("x", "y"):
                fit.pop(k, None)
            say_ = pg.evaluate("() => { const s = document.querySelector('#postSheet [data-act=edit] .mu-say'); return s && s.textContent; }")
            check("your own post's ⋯: Edit post first, saying what it changes and what stays; no Wrap it again (it is"
                  " inside the edit); the menu inside the phone, scrolling within itself to Delete post",
                  rows[:1] == ["Edit post"] and "Wrap it again" not in rows and rows[-1:] == ["Delete post"]
                  and fit["top"] >= 0 and fit["bottom"] <= fit["screen"] and fit["deletePainted"]
                  and say_ == "Change the drawing, words or wrap. Hearts and comments stay.",
                  f"{rows} {json.dumps(fit)} {say_!r}")
            ctx2, pg2 = browser_as(b, ana, "phone", "light")
            go(pg2, f"/social/p/{post2}")
            open_menu(pg2)
            rows2 = pg2.evaluate(ROWS)
            close_ctx(ctx2, pg2)
            check("somebody else's post has no Edit post", "Edit post" not in rows2 and len(rows2) > 2, rows2)
            press(pg, "#postSheet [data-act=edit]")
            editing_open(pg)
            st2 = pg.evaluate(MAKE2)
            check("Make as Edit post: Cancel, \"Edit post\" (17px, 600) between it and Save; its words; its drawing with"
                  " Edit drawing and Wrap it again, no Remove; no Draw, Flip or Yours; no who-can-draw-back line; its top"
                  " as tall as before",
                  st2["title"] == "Edit post" and st2["save"] == "Save" and st2["cancel"] and st2["words"] == "A cat at the window."
                  and st2["drawing"] and st2["edit"] and st2["wrap"] and not st2["remove"] and st2["tools"] == 0
                  and not st2["who"] and st2["titleSize"] == ["17px", "600"] and st2["top"] == 64, json.dumps(st2))
            press(pg, "#composeSheet [data-compose-cancel]")
            pg.wait_for_timeout(1000)
            make_open(pg)
            back2 = pg.evaluate("() => [document.querySelector('#composeSheet [data-compose-words]').value,"
                                " document.getElementById('composeSheet').classList.contains('is-editing'),"
                                " document.querySelector('[data-compose-post]').textContent.trim(),"
                                " [...document.querySelectorAll('#composeSheet [data-compose-open]')].filter(e => !e.hidden).length]")
            check("put away unsaved: the post as it was, and what Make held for a post of your own is back (its words,"
                  " Post, Draw and Flip)",
                  back2 == ["My own post, half written", False, "Post", 2] and post_row(post2)["words"] == "A cat at the window."
                  and not post_row(post2)["edited"], f"{back2} {post_row(post2)}")
            press(pg, "#composeSheet [data-compose-cancel]")
            pg.wait_for_timeout(800)
            # EDIT DRAWING: every line there; a line added; Add; new words; Save
            sid0 = post_row(post2)["skribl"]
            n0 = strokes_of(sk_row(sid0)["payload"])
            open_menu(pg)
            press(pg, "#postSheet [data-act=edit]")
            editing_open(pg)
            press(pg, "#composeSheet [data-compose-edit]")
            fe, fr = frame_of(pg, "#composePad")
            fr.wait_for_function("() => typeof strokes !== 'undefined' && strokes.length > 0", timeout=15000)
            loaded = fr.evaluate("() => strokes.length")
            fr.evaluate("() => { const k = document.getElementById('addTakePill'); if (k) k.click(); }")
            pg.wait_for_timeout(400)
            line_in(pg, fe, fr)
            if fr.evaluate("() => typeof recording !== 'undefined' && !!recording"):
                fr.click("#recordBtn")
                pg.wait_for_timeout(400)
            grew = fr.evaluate("() => strokes.length")
            fr.click("#postBtn")
            fr.wait_for_function("() => !document.getElementById('postOverlay').hidden", timeout=10000)
            pg.wait_for_timeout(500)
            fr.click("#postSubmitBtn")
            pg.wait_for_function("() => document.getElementById('composePad').hidden || !document.getElementById('composePad').classList.contains('is-open')",
                                 timeout=15000)
            pg.wait_for_timeout(900)
            pg.fill("#composeSheet [data-compose-words]", "A cat at the window, at night.")
            with pg.expect_navigation(timeout=30000):
                press(pg, "#composeSheet [data-compose-post]")
            ready(pg)
            pg.wait_for_timeout(600)
            meta = pg.evaluate("() => (document.querySelector('.post-page .post-meta') || {}).textContent || ''")
            sid1 = post_row(post2)["skribl"]
            check("Edit drawing: the drawing in its editor with every line; a line added after them, brought back by Add;"
                  " saved with new words: the post's own page, its words, \"edited\" by its time, its drawing's newest"
                  " version",
                  loaded == n0 and grew > loaded and post_row(post2)["words"] == "A cat at the window, at night."
                  and sid1 != sid0 and strokes_of(sk_row(sid1)["payload"]) > n0 and "edited" in meta
                  and pg.url.rstrip("/").endswith(f"/social/p/{post2}"),
                  f"posted {n0} loaded {loaded} grew {grew}; {sid0} -> {sid1}; meta {meta!r}; {pg.url}")
            # WRAP IT AGAIN, INSIDE THE EDIT
            open_menu(pg)
            press(pg, "#postSheet [data-act=edit]")
            editing_open(pg)
            press(pg, "#composeSheet [data-compose-wrap]")
            fe, fr = frame_of(pg, "#composePad")
            try:
                fr.wait_for_function("() => !document.getElementById('postOverlay').hidden", timeout=15000)
            except Exception:  # noqa: BLE001 -- the sheet never opened: read as the row below
                pass
            pg.wait_for_timeout(600)
            wrap2 = fr.evaluate("() => { const w = document.getElementById('postWrap'); return [!document.getElementById('postOverlay').hidden"
                                " && !!w && !w.hidden && w.getClientRects().length > 0, (document.getElementById('postSubmitLabel') || {}).textContent]; }")
            check("Wrap it again, inside the edit: the editor that made it opens on its own Post sheet, the Wrap row there,"
                  " and Add to post brings it back to the edit", wrap2[0] is True and "Add" in (wrap2[1] or ""), wrap2)
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(2, exc)

    # ------------------------------------------------------------------ 3
    if part(3, "editing art in the Pad and in Flip"):
        try:
            st3, j3 = art_post(ana, "Moon cat", seed=41)
            art3 = j3.get("post")
            s0 = post_row(art3)["skribl"]
            n0 = strokes_of(sk_row(s0)["payload"])
            ctx, pg = browser_as(b, ana, "phone", "light")
            go(pg, f"/social/p/{art3}")
            open_menu(pg)
            press(pg, "#postSheet [data-act=edit]")
            fe, fr = frame_of(pg, "#composePad")
            fr.wait_for_function("() => typeof strokes !== 'undefined' && strokes.length > 0", timeout=15000)
            pg.wait_for_timeout(500)
            loaded = fr.evaluate("() => strokes.length")
            top = fr.evaluate(SHEET3)
            check("Edit post on art: the Pad over the page, the drawing with every line, Save on its button with a check",
                  loaded == n0 and top["top"].strip() == "Save" and top["topCheck"], f"posted {n0} loaded {loaded}; {top}")
            fr.evaluate("() => { const k = document.getElementById('addTakePill'); if (k) k.click(); }")
            pg.wait_for_timeout(400)
            line_in(pg, fe, fr)
            if fr.evaluate("() => typeof recording !== 'undefined' && !!recording"):
                fr.click("#recordBtn")
                pg.wait_for_timeout(400)
            fr.click("#postBtn")
            fr.wait_for_function("() => !document.getElementById('postOverlay').hidden", timeout=10000)
            pg.wait_for_timeout(700)
            sh = fr.evaluate(SHEET3)
            check("its sheet: no pill, \"Save your changes\" and what stays, the title as it was posted, Save changes with"
                  " a check",
                  sh["open"] and not sh["pill"] and sh["head"] == "Save your changes"
                  and sh["line"] == "It stays where it is, with its hearts and comments." and sh["titleShown"]
                  and sh["title"] == "Moon cat" and sh["button"] == "Save changes" and sh["check"], json.dumps(sh))
            fr.fill("#postTitleInput", "Moon cat, at night")
            with pg.expect_navigation(timeout=30000):
                fr.click("#postSubmitBtn")
            ready(pg)
            pg.wait_for_timeout(600)
            s1 = post_row(art3)["skribl"]
            meta = pg.evaluate("() => (document.querySelector('.post-page .post-meta') || {}).textContent || ''")
            head = pg.evaluate("() => (document.querySelector('.post-page .art-title') || {}).textContent || ''")
            check("saved: the art's own page, its new title, \"edited\" by its time, the drawing's newest version with the"
                  " line after the others",
                  s1 != s0 and strokes_of(sk_row(s1)["payload"]) > n0 and post_row(art3)["title"] == "Moon cat, at night"
                  and "Moon cat, at night" in head and "edited" in meta, f"{s0} -> {s1}; {head!r} {meta!r}")
            # WITH A DRAW-BACK ON IT, THE LINE SAYS IT KEEPS WHAT IT ANSWERED
            cb = ben.client()
            cb.get("/social/")
            cb.post_json("/social/posts", {"words": "", "draw_back": art3, "payload": drawing(n=20, seed=43)})
            go(pg, f"/social/p/{art3}")
            open_menu(pg)
            press(pg, "#postSheet [data-act=edit]")
            fe, fr = frame_of(pg, "#composePad")
            fr.wait_for_function("() => typeof strokes !== 'undefined' && strokes.length > 0", timeout=15000)
            pg.wait_for_timeout(500)
            fr.click("#postBtn")
            fr.wait_for_function("() => !document.getElementById('postOverlay').hidden", timeout=10000)
            pg.wait_for_timeout(500)
            line3 = fr.evaluate("() => (document.getElementById('postSub') || {}).textContent")
            check("with a draw-back on it, the sheet says the draw-back keeps the drawing it answered",
                  line3 == "It stays where it is, with its hearts and comments. A draw-back keeps the drawing it answered.",
                  repr(line3))
            close_ctx(ctx, pg)
            # FLIP
            stf, jf = art_post(ana, "Bounce", payload=FLIPDOC)
            flip3 = jf.get("post")
            pages = len(FLIPDOC.get("frames") or [])
            ctx, pg = browser_as(b, ana, "phone", "light")
            go(pg, f"/social/p/{flip3}")
            open_menu(pg)
            press(pg, "#postSheet [data-act=edit]")
            fe, fr = frame_of(pg, "#composeFlip")
            fr.wait_for_function("(n) => typeof frames !== 'undefined' && frames.length === n", arg=pages, timeout=20000)
            pg.wait_for_timeout(700)
            topf = fr.evaluate(SHEET3)
            fr.click("#postBtn")
            fr.wait_for_function("() => !document.getElementById('postOverlay').hidden", timeout=10000)
            pg.wait_for_timeout(600)
            shf = fr.evaluate(SHEET3)
            check("Flip the same: a Flip's art opens in Flip with every page, Save with a check, its sheet saying so with"
                  " its title",
                  stf == 200 and topf["top"].strip() == "Save" and topf["topCheck"] and shf["head"] == "Save your changes"
                  and shf["title"] == "Bounce" and shf["button"] == "Save changes" and not shf["pill"],
                  f"{stf} pages {pages}; {topf['top']!r} {topf['topCheck']}; {json.dumps(shf)}")
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(3, exc)

    # ------------------------------------------------------------------ 4
    if part(4, "Undo reaches the posted lines, the Pad and Flip"):
        try:
            post4 = make_post(kit, "Four lines, one of them a stray.", payload=lines(4, 12, seed=51))
            ctx, pg = browser_as(b, kit, "phone", "light")
            go(pg, f"/social/p/{post4}")
            open_menu(pg)
            press(pg, "#postSheet [data-act=edit]")
            editing_open(pg)
            press(pg, "#composeSheet [data-compose-edit]")
            fe, fr = frame_of(pg, "#composePad")
            fr.wait_for_function("() => typeof strokeGroups !== 'undefined' && strokeGroups.length === 4", timeout=15000)
            pg.wait_for_timeout(600)
            HIST = "() => [strokeGroups.length, strokes.length, !document.getElementById('undoBtn').disabled, undoStack.length]"

            def tap(sel):
                # A button that cannot be pressed (Undo with nothing to undo is disabled) is the row's to say.
                try:
                    fr.click(sel, timeout=4000)
                    return True
                except Exception:  # noqa: BLE001
                    return False
            at_load = fr.evaluate(HIST)
            pressed4 = [tap("#undoBtn")]
            pg.wait_for_timeout(400)
            one_back = fr.evaluate(HIST)
            pressed4.append(tap("#redoBtn"))
            pg.wait_for_timeout(400)
            redone = fr.evaluate(HIST)
            pressed4.append(tap("#undoBtn"))
            pg.wait_for_timeout(400)
            fr.click("#postBtn")
            fr.wait_for_function("() => !document.getElementById('postOverlay').hidden", timeout=10000)
            pg.wait_for_timeout(500)
            fr.click("#postSubmitBtn")
            pg.wait_for_function("() => document.getElementById('composePad').hidden || !document.getElementById('composePad').classList.contains('is-open')",
                                 timeout=15000)
            pg.wait_for_timeout(800)
            with pg.expect_navigation(timeout=30000):
                press(pg, "#composeSheet [data-compose-post]")
            ready(pg)
            kept4 = sk_row(post_row(post4)["skribl"])["payload"]
            fr0 = (kept4.get("frames") or [{}])[0]
            check("the Pad: Undo reaches the lines it was posted with (ready as the drawing opens), Redo puts one back,"
                  " and the line undone is out of the drawing that is saved, so out of its replay",
                  all(pressed4) and at_load[0] == 4 and at_load[2] and at_load[3] >= 4 and one_back[:2] == [3, 36]
                  and redone[:2] == [4, 48]
                  and len(fr0.get("strokeGroups") or []) == 3 and len(fr0.get("strokes") or []) == 36,
                  f"pressed {pressed4}; load {at_load} undo {one_back} redo {redone}; saved {len(fr0.get('strokeGroups') or [])}"
                  f" lines, {len(fr0.get('strokes') or [])} points")
            close_ctx(ctx, pg)
            # FLIP: a page's lines undo as they were posted
            stf, jf = art_post(ana, "Bounce again", payload=FLIPDOC)
            flip4 = jf.get("post")
            ctx, pg = browser_as(b, ana, "phone", "light")
            go(pg, f"/social/p/{flip4}")
            open_menu(pg)
            press(pg, "#postSheet [data-act=edit]")
            fe, fr = frame_of(pg, "#composeFlip")
            fr.wait_for_function("() => typeof frames !== 'undefined' && frames.length === 10", timeout=20000)
            pg.wait_for_timeout(800)
            PAGE = "() => [idx, frames[idx].strokeGroups.length, frames[idx].strokes.length]"
            before4 = fr.evaluate(PAGE)
            fr.click("#undo")
            pg.wait_for_timeout(400)
            after4 = fr.evaluate(PAGE)
            fr.click("#postBtn")
            fr.wait_for_function("() => !document.getElementById('postOverlay').hidden", timeout=10000)
            pg.wait_for_timeout(500)
            with pg.expect_navigation(timeout=30000):
                fr.click("#postSubmitBtn")
            ready(pg)
            keptf = sk_row(post_row(flip4)["skribl"])["payload"]
            page = (keptf.get("frames") or [])[before4[0]] if before4 else {}
            check("Flip: Undo reaches a page's posted lines, and the line undone is out of the Flip that is saved",
                  stf == 200 and after4[1] == before4[1] - 1 and len(page.get("strokeGroups") or []) == before4[1] - 1,
                  f"page {before4} -> {after4}; saved {len(page.get('strokeGroups') or [])}")
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(4, exc)

    # ------------------------------------------------------------------ 5
    if part(5, "Post again: a copy of your drawing in a new post"):
        try:
            RP = r"""() => [...document.querySelectorAll('#repostSheet .rp-act')].filter(e => e.getClientRects().length)
              .map(e => (e.querySelector('b') || e).textContent.trim())"""
            orig5 = make_post(kit, "The first one.", payload=dict(lines(3, 14, seed=61), thumbnail=png_data((200, 120, 40), (120, 63)),
                                                               thumbnailLarge=png_data((40, 120, 200), (160, 120))))
            o5 = post_row(orig5)
            ctx, pg = browser_as(b, kit, "phone", "light")
            go(pg, f"/social/p/{orig5}")
            press(pg, ".post-page [data-repost-menu]")
            pg.wait_for_function("() => !document.getElementById('repostSheet').hidden", timeout=10000)
            pg.wait_for_timeout(500)
            mine5 = pg.evaluate(RP)
            say5 = pg.evaluate("() => { const r = document.querySelector('#repostSheet [data-rp=again] .mu-say'); return r && r.textContent; }")
            st5, new5, n5, why5 = {}, None, {}, None
            try:
                press(pg, "#repostSheet [data-rp=again]")
                pg.wait_for_function("() => { const w = document.getElementById('composeSheet'); return !!w && !w.hidden"
                                     " && !w.querySelector('[data-compose-draft]').hidden; }", timeout=15000)
                pg.wait_for_timeout(700)
                st5 = pg.evaluate(MAKE2)
                pg.fill("#composeSheet [data-compose-words]", "The same cat, again.")
                with pg.expect_navigation(timeout=30000):
                    press(pg, "#composeSheet [data-compose-post]")
                ready(pg)
                pg.wait_for_timeout(500)
                new5 = pg.url.rstrip("/").rsplit("/", 1)[-1]
                n5 = post_row(new5) or {}
            except Exception as exc:  # noqa: BLE001 -- no Post again to press is the rows' to say; the rest still runs
                why5 = f"{type(exc).__name__}: {str(exc)[:120]}"
            copy = sk_row(n5.get("skribl")) or {}
            first = sk_row(o5["skribl"]) or {}
            pic_new = raw(poster_of(n5.get("skribl") or "x"))
            pic_old = raw(poster_of(o5["skribl"]))
            # Its sharp one too (the owner, Dec 13: "The resolution on the feed
            # images is poor"): the copy rests on the first's (posts.post_again's
            # `large`, compose.js again()).
            sharp_new = raw(poster_of(n5.get("skribl") or "x") + "?w=l")
            sharp_old = raw(poster_of(o5["skribl"]) + "?w=l")
            check("your own drawing's repost sheet: Repost, Quote, then Post again (\"A copy in a new post. Change it first"
                  " if you like.\"); it opens Make with a copy attached (Edit drawing and Remove, no words yet)",
                  mine5 == ["Repost", "Quote", "Post again"] and say5 == "A copy in a new post. Change it first if you like."
                  and st5.get("drawing") and st5.get("edit") and st5.get("remove") and st5.get("words") == ""
                  and st5.get("save") == "Post",
                  f"{mine5} {say5!r} {json.dumps(st5)} {why5 or ''}")
            check("posted: a new post with a new drawing, the copy's lines the first's and its picture the first's; the"
                  " first post as it was",
                  new5 and new5 != orig5 and n5.get("skribl") and n5["skribl"] != o5["skribl"] and n5.get("words") == "The same cat, again."
                  and strokes_of(copy.get("payload")) == strokes_of(first.get("payload")) == 42
                  and pic_new[0] == 200 and pic_new[2] == pic_old[2] and post_row(orig5)["skribl"] == o5["skribl"]
                  and not post_row(orig5)["edited"],
                  f"new {new5} {n5}; copy {strokes_of(copy.get('payload'))} first {strokes_of(first.get('payload'))};"
                  f" pictures {pic_new[0]} same {pic_new[2] == pic_old[2]}")
            check("...and its sharp one the first's: the copy rests on the same sharp picture (/s/<id>/poster?w=l)",
                  sharp_old[0] == 200 and sharp_new[0] == 200 and sharp_new[2] == sharp_old[2],
                  f"first {sharp_old[0]} {sharp_old[1]!r}; copy {sharp_new[0]} {sharp_new[1]!r}; same {sharp_new[2] == sharp_old[2]}")
            close_ctx(ctx, pg)
            # NEVER SOMEBODY ELSE'S, NEVER A DRAW-BACK
            ctx, pg = browser_as(b, ana, "phone", "light")
            go(pg, f"/social/p/{orig5}")
            press(pg, ".post-page [data-repost-menu]")
            pg.wait_for_function("() => !document.getElementById('repostSheet').hidden", timeout=10000)
            pg.wait_for_timeout(400)
            theirs5 = pg.evaluate(RP)
            close_ctx(ctx, pg)
            cb = ben.client()
            cb.get("/social/")
            _, jb = cb.post_json("/social/posts", {"words": "", "draw_back": orig5, "payload": drawing(n=20, seed=63)})
            back5 = jb.get("post") if isinstance(jb, dict) else None
            ctx, pg = browser_as(b, ben, "phone", "light")
            go(pg, f"/social/p/{back5}")
            press(pg, ".post-page [data-repost-menu]")
            pg.wait_for_function("() => !document.getElementById('repostSheet').hidden", timeout=10000)
            pg.wait_for_timeout(400)
            backs5 = pg.evaluate(RP)
            close_ctx(ctx, pg)
            st_o, _ = edit_info(ana, orig5)
            c5 = ben.client()
            c5.get("/social/")
            st_b, _, _ = raw(f"/social/p/{back5}/again", who=ben)
            st_a, _, _ = raw(f"/social/p/{orig5}/again", who=ana)
            check("never on somebody else's drawing, nor on a draw-back (it holds somebody else's lines too): no row, and"
                  " the copy refused",
                  "Post again" not in theirs5 and "Post again" not in backs5 and back5 and st_b == 404 and st_a == 404,
                  f"theirs {theirs5}; draw-back {backs5}; again: draw-back {st_b}, somebody else's {st_a}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(5, exc)

    # ------------------------------------------------------------------ 6
    if part(6, "the Library's Edit: Skribl on its own, the link kept"):
        try:
            POST6 = r"""async ([d, title]) => {
              await fetch('/api/skribls?limit=1', { credentials: 'same-origin' });
              const tok = (document.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || '';
              const r = await fetch('/api/skribls', { method: 'POST', credentials: 'same-origin',
                headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': decodeURIComponent(tok) },
                body: JSON.stringify(Object.assign({}, d, { title, visibility: 'unlisted' })) });
              const j = await r.json().catch(() => ({}));
              if (j.id && window.SkriblPosted) window.SkriblPosted.add({ id: j.id, url: j.url, kind: d.playbackMode === 'flip' ? 'flip' : 'pad',
                pages: (d.frames || []).length || 1, title, tok: j.deleteToken || null, visibility: 'unlisted' });
              return [r.status, j.id || null, j.deleteToken || null]; }"""
            ctx = b.new_context(**DESK, extra_http_headers={"X-Forwarded-For": address()})
            ctx.add_init_script(WATCH)
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: ERRS.append(f"library pageerror: {e} @ {pg.url}"))
            pg.goto(BASE + "/skribl-pad")
            pg.wait_for_function("() => !!window.SkriblPosted", timeout=20000)
            st6, sid6, key6 = pg.evaluate(POST6, [dict(lines(3, 14, seed=71), thumbnail=png_data((90, 60, 200), (120, 63))), "Three lines"])
            row6, bio6, went6, top6, sheet6, back6, listed6, new6 = [], "", "", [], {}, "", [], None
            old_page, new_row, why6 = (None, None, None), {}, None
            try:
                pg.goto(BASE + "/library")
                pg.wait_for_selector(".posted-row .posted-edit", timeout=20000)
                pg.wait_for_timeout(600)
                row6 = pg.evaluate("""() => [...document.querySelector('.posted-row .posted-actions').children]
                  .filter(e => e.getClientRects().length).map(e => e.textContent.trim())""")
                bio6 = pg.evaluate("() => (document.getElementById('whoBio') || {}).textContent.replace(/\\s+/g, ' ').trim()")
                with pg.expect_navigation(timeout=20000):
                    pg.click(".posted-row .posted-edit")
                went6 = pg.url
                pg.wait_for_function("() => typeof strokeGroups !== 'undefined' && strokeGroups.length === 3", timeout=20000)
                pg.wait_for_timeout(800)
                top6 = pg.evaluate("""() => { const b = document.getElementById('postBtn');
                  return [(b.querySelector('.btn-label') || {}).textContent.trim(), !!b.querySelector('path[d^="M5 12.5"]'),
                          !document.getElementById('undoBtn').disabled]; }""")
                pg.evaluate("() => { const k = document.getElementById('addTakePill'); if (k) k.click(); }")
                pg.wait_for_timeout(400)
                r = pg.evaluate("() => { const b = document.querySelector('#canvas').getBoundingClientRect(); return { x: b.x, y: b.y, w: b.width, h: b.height }; }")
                pg.mouse.move(r["x"] + r["w"] * 0.3, r["y"] + r["h"] * 0.7)
                pg.mouse.down()
                for k in range(1, 16):
                    pg.mouse.move(r["x"] + r["w"] * (0.3 + k * 0.02), r["y"] + r["h"] * 0.7 + math.sin(k / 2) * 10)
                    pg.wait_for_timeout(16)
                pg.mouse.up()
                pg.wait_for_timeout(300)
                if pg.evaluate("() => typeof recording !== 'undefined' && !!recording"):
                    pg.click("#recordBtn")
                    pg.wait_for_timeout(400)
                pg.click("#postBtn")
                pg.wait_for_function("() => !document.getElementById('postOverlay').hidden", timeout=10000)
                pg.wait_for_timeout(600)
                sheet6 = pg.evaluate("""() => { const d = document, t = d.getElementById('postTitleInput'), tick = d.getElementById('postPublicInput');
                  const seen = e => !!e && e.getClientRects().length > 0;
                  return { head: (d.querySelector('#postSheet .export-head .post-head-words') || {}).textContent,
                           sub: (d.getElementById('postSub') || {}).textContent, title: t && t.value,
                           tick: seen(tick && tick.closest('.post-check')), button: (d.getElementById('postSubmitLabel') || {}).textContent,
                           check: !!d.querySelector('#postSubmitIcon path[d^="M5 12.5"]') }; }""")
                with pg.expect_navigation(timeout=30000):
                    pg.click("#postSubmitBtn")
                pg.wait_for_timeout(1500)
                back6 = pg.url
                listed6 = pg.evaluate("() => (window.SkriblPosted ? window.SkriblPosted.list() : []).map(e => [e.id, !!e.tok, e.title])")
                new6 = listed6[0][0] if listed6 else None
                old_page = raw(f"/s/{sid6}")
                new_row = sk_row(new6) or {}
            except Exception as exc:  # noqa: BLE001 -- no Edit to press is the rows' to say; the rest still runs
                why6 = f"{type(exc).__name__}: {str(exc)[:120]}"
            check("the Library's rows say Edit first where this browser holds the drawing's key, and its line says change;"
                  " Edit opens the editor that made it on it (?edit=), every line there, Undo reaching them, Save with a check",
                  st6 == 201 and row6[:1] == ["Edit"] and "change" in bio6 and f"edit={sid6}" in went6
                  and top6 == ["Save", True, True],
                  f"{st6} row {row6} bio {bio6!r} went {went6} top {top6} {why6 or ''}")
            check("its sheet is a change: \"Save your changes\", \"Its link stays the same.\", the title as posted, no gallery"
                  " tick, Save changes with a check",
                  sheet6.get("head") == "Save your changes" and sheet6.get("sub") == "Its link stays the same."
                  and sheet6.get("title") == "Three lines" and sheet6.get("tick") is False
                  and sheet6.get("button") == "Save changes" and sheet6.get("check"), json.dumps(sheet6))
            check("saved: back in the Library, its row naming the newest version with its key; the old link sends people on;"
                  " the new version has the line after the others",
                  back6.rstrip("/").endswith("/library") and new6 and new6 != sid6 and listed6[0][1]
                  and old_page[0] == 302 and (old_page[1] or "").endswith(f"/s/{new6}")
                  and strokes_of(new_row.get("payload")) > 42,
                  f"back {back6}; listed {listed6}; old page {old_page[:2]}; strokes {strokes_of(new_row.get('payload'))}")
            dele = pg.evaluate("""async ([id, key]) => { const tok = (document.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || '';
              const r = await fetch('/api/skribls/' + id, { method: 'DELETE', credentials: 'same-origin',
                headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': decodeURIComponent(tok) }, body: JSON.stringify({ deleteToken: key }) });
              return r.status; }""", [new6, key6]) if new6 else None
            check("its key still takes it down, every version with it",
                  dele in (200, 204) and sk_row(new6) is None and sk_row(sid6) is None, f"{dele} {sk_row(new6)} {sk_row(sid6)}")
            ctx.close()
            # A DRAWING MADE WITH AN ACCOUNT IS ITS HOST'S TO CHANGE: never here by being signed in as its author,
            # because Blooby's post holding it has to follow it to its new id, and only Blooby writes that.
            post6 = make_post(kit, "Mine, in a post.", seed=73)
            held6 = post_row(post6)["skribl"]
            # Skribl's token as a person's browser holds it: from one of Skribl's pages. The client below
            # sends the browser's cookies as they stand, and until #1435 a Skribl file the site's pages
            # load had set one in passing; a file sets none now (DECISIONS.md, "Skribl's files set no cookie").
            kit.pg.goto(BASE + "/skribl-pad")
            ck = kit.client()
            ck.get("/skribl-pad")
            m6 = re.search(r'SKRIBL_CSRF_TOKEN = "([^"]+)"', ck._req("GET", "/skribl-pad")[1] or "")
            st_h, txt_h = ck._req("PUT", f"/api/skribls/{held6}", body={"payload": drawing(n=20, seed=75)},
                                  headers={"X-Skribl-CSRF": m6.group(1) if m6 else ""})
            check("a drawing Blooby's post holds is never changed here, its author signed in or not (made with an account,"
                  " it has no key): refused, and it stays as it was, the post still naming it",
                  st_h == 404 and bool(held6) and (sk_row(held6) or {}).get("replaced_by", "gone") is None
                  and post_row(post6)["skribl"] == held6,
                  f"{st_h} {str(txt_h)[:160]}; row {(sk_row(held6) or {}).get('replaced_by', 'gone')}")
            # SIGNED IN, THE LIBRARY IS THE HOST'S LISTING: its rows are yours by account, so none says Edit.
            own6 = make_drawing(kit, "Kit's own, in the gallery", seed=79, vis="public")
            ctx, pg = browser_as(b, kit, "desk", "light")
            pg.goto(BASE + "/library")
            pg.wait_for_selector(".posted-row", timeout=20000)
            pg.wait_for_timeout(600)
            host6 = pg.evaluate("""() => [...document.querySelectorAll('.posted-row')].map(r => [
              (r.querySelector('.posted-title') || {}).textContent || '', !!r.querySelector('.posted-edit'),
              [...r.querySelectorAll('.posted-actions > *')].filter(e => e.getClientRects().length).map(e => e.textContent.trim())])""")
            close_ctx(ctx, pg)
            check("signed in, the Library lists your drawings by account, and none says Edit: a drawing made with an account"
                  " is changed where it lives (on Blooby, Edit post)",
                  bool(own6) and any("Kit's own" in t for t, _, _ in host6) and not any(e for _, e, _ in host6),
                  json.dumps(host6)[:300])
            # A KEY THAT DOES NOT FIT (an account's drawing kept in this browser's list with the key the editor minted
            # to post it, which the server never kept): the editor says so as it opens and goes back, before anybody
            # draws; nothing is sent.
            ctx = b.new_context(**DESK, extra_http_headers={"X-Forwarded-For": address()})
            ctx.add_init_script(WATCH)
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: ERRS.append(f"library pageerror: {e} @ {pg.url}"))
            puts6 = []
            pg.on("request", lambda r: puts6.append(r.url) if r.method == "PUT" else None)
            pg.goto(BASE + "/skribl-pad")
            pg.wait_for_function("() => !!window.SkriblPosted", timeout=20000)
            pg.evaluate("""([id]) => window.SkriblPosted.add({ id, url: '/s/' + id, kind: 'pad', pages: 1,
              title: 'Kit\u2019s own', tok: 'k'.repeat(43), visibility: 'public' })""", [own6])
            said6, pressed6 = "", None
            try:
                pg.goto(BASE + "/library")
                pg.wait_for_selector(".posted-row .posted-edit", timeout=20000)
                with pg.expect_navigation(timeout=20000):
                    pg.click(".posted-row .posted-edit")
                pressed6 = True
            except Exception as exc:  # noqa: BLE001 -- no Edit to press is the row's to say; the host's still runs
                pressed6 = f"{type(exc).__name__}: {str(exc)[:100]}"
            try:
                # The Pad's own toast, read as it is shown (the words are the module's, lib/reedit.js).
                pg.wait_for_function("() => /changed here/.test((document.getElementById('toast') || {}).textContent || '')",
                                     timeout=10000)
                said6 = pg.evaluate("() => document.getElementById('toast').textContent.trim()")
            except Exception:  # noqa: BLE001 -- not said is the red row below
                pass
            drawn6 = pg.evaluate("() => typeof strokeGroups !== 'undefined' ? strokeGroups.length : -1")
            try:
                pg.wait_for_url(re.compile(r".*/library$"), timeout=10000)
            except Exception:  # noqa: BLE001 -- not gone back is the red row below
                pass
            back6b = pg.url
            ctx.close()
            check("opened on a drawing whose key does not fit, the editor says so before anybody draws (\"This drawing"
                  " can\u2019t be changed here. It\u2019s still just as you posted it.\") and goes back; nothing laid, nothing sent",
                  said6 == "This drawing can\u2019t be changed here. It\u2019s still just as you posted it."
                  and pressed6 is True and drawn6 == 0 and back6b.rstrip("/").endswith("/library") and not puts6,
                  f"pressed {pressed6}; said {said6!r} drawn {drawn6} back {back6b} puts {puts6}")
            # WHERE A HOST SAYS ITS POST HOLDS IT (set_source_resolver), even its key is refused.
            hp = hosted_probe()
            check("where a host says its post holds a drawing, its key is refused too (409, saying so) and the editor is told"
                  " first (changeHere false, changeWhere post); one no post holds is changed with its key, and a key that"
                  " does not fit is told no",
                  hp.get("asked") == [False, "post", True, False] and (hp.get("held") or [None])[0] == 409
                  and "post" in str((hp.get("held") or [None, ""])[1]) and hp.get("held_row") is None
                  and (hp.get("free") or [None])[0] == 200,
                  json.dumps(hp)[:400])
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(6, exc)

    # ------------------------------------------------------------------ 7
    if part(7, "\"edited\", a little note: the word alone on the note lilac, nothing moving"):
        try:
            # Ana's own, newest first on her Home: a post edited (its words saved again, as section 1 saves
            # them) and one left as it is, then the same two as art, the edited one marked in its row
            # (the art's save is section 3's; here what is read is the note alone).
            e_post = make_post(ana, "A quiet line, about to change.", seed=71)
            st7, _ = edit(ana, e_post, {"words": "A quiet line, changed."})
            n_post = make_post(ana, "A quiet line, left as it is.", seed=72)
            c7 = ana.client()
            c7.get("/social/")
            arts7 = []
            for t7, sd7 in (("Note cat", 73), ("Plain cat", 74)):
                s7, j7 = c7.post_json("/social/posts", {"art": True, "title": t7, "payload": drawing(seed=sd7)})
                arts7.append(j7.get("post") if s7 == 200 and isinstance(j7, dict) else None)
            e_art, n_art = arts7
            db_write("update social_posts set edited_at = created_at where public_id = ?", (e_art or "",))
            seen7, notes7, plain7 = {}, [], []
            for scheme in ("light", "dark"):
                ctx, pg = browser_as(b, ana, "phone", scheme)
                want = None
                for where, path, sel in (("art", "/social/", card(e_art)), ("art, not edited", None, card(n_art)),
                                         ("post", None, card(e_post)), ("post, not edited", None, card(n_post)),
                                         ("page", f"/social/p/{e_post}", ".post-page .post-meta"),
                                         ("page, not edited", f"/social/p/{n_post}", ".post-page .post-meta")):
                    if path:
                        go(pg, path, wait=500)
                        want = pg.evaluate(TINT7)
                    pg.evaluate("s => document.querySelector(s).scrollIntoView({ block: 'center' })", sel)
                    pg.wait_for_timeout(250)
                    m7 = pg.evaluate(NOTE7, sel)
                    shot7 = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
                    m7["want"] = want
                    if m7.get("note"):
                        nb7, eb7 = m7["note"], m7["ed"]
                        m7["ground"] = shot7.getpixel((round(nb7["x"] + 2.5), round(nb7["y"] + nb7["h"] / 2)))
                        m7["page"] = shot7.getpixel((round(eb7["x"] + 1.5), round(eb7["y"] + eb7["h"] / 2)))
                    seen7[(scheme, where)] = m7
                close_ctx(ctx, pg)
            for scheme in ("light", "dark"):
                bad7 = []
                for where in ("art", "post", "page"):
                    m7 = seen7[(scheme, where)]
                    if not m7.get("note"):
                        bad7.append(f"{where}: no note ({m7.get('text')!r})")
                        continue
                    want_bg, want_ink = rgb_of(m7["want"]["bg"]), rgb_of(m7["want"]["ink"])
                    ink7, ground7, page7 = rgb_of(m7["ink"]), tuple(m7["ground"]), tuple(m7["page"])
                    words7, apart7 = contrast(ink7, ground7), contrast(ground7, page7)
                    notes7.append(f"{scheme} {where}: {words7:.2f}:1 on it, {apart7:.2f}:1 from the page")
                    if m7["noteText"] != "edited" or m7["before"] != " · " or m7["text"] != " · edited":
                        bad7.append(f"{where}: the words {m7['before']!r}+{m7['noteText']!r} ({m7['text']!r})")
                    if rgb_of(m7["bg"]) != want_bg or ink7 != want_ink:
                        bad7.append(f"{where}: wears {m7['bg']} / {m7['ink']}, the tokens {m7['want']}")
                    if max(abs(a - c) for a, c in zip(ground7, want_bg)) > 2:
                        bad7.append(f"{where}: painted {ground7}, --tint {want_bg}")
                    if words7 < 4.5 or apart7 < 1.08:
                        bad7.append(f"{where}: {words7:.2f}:1 on it, {apart7:.2f}:1 from the page")
                    if m7["radius"] < m7["note"]["h"] / 2 or m7["padL"] != "6px" or m7["padR"] != "6px":
                        bad7.append(f"{where}: radius {m7['radius']} on {m7['note']['h']:.2f}, padding {m7['padL']} {m7['padR']}")
                check(f"\"edited\" is the word alone on the note lilac ({scheme}, a touch phone): on an art post's head,"
                      " a post's head and a post's own date line, the dot before it outside; the site's --tint with"
                      " words in --accent-ink, the lilac painted so; the words 4.5:1 or more on it and the lilac"
                      " 1.08:1 or more from the page, as painted; a pill, 6px each side",
                      st7 == 200 and not bad7, f"{bad7 or [n for n in notes7 if n.startswith(scheme)]}")
            moved7 = []
            for scheme in ("light", "dark"):
                for kind, a7, z7 in (("art", "art", "art, not edited"), ("post", "post", "post, not edited"),
                                     ("page", "page", "page, not edited")):
                    e7, n7 = seen7[(scheme, a7)], seen7[(scheme, z7)]
                    if abs(e7["boxH"] - n7["boxH"]) > 0.01 or abs(e7["timeTop"] - n7["timeTop"]) > 0.01 \
                            or e7["lines"] != n7["lines"] or (e7.get("note") and abs(e7["note"]["h"] - e7["timeH"] - 2) > 0.05):
                        moved7.append(f"{scheme} {kind}: box {e7['boxH']:.2f}/{n7['boxH']:.2f} time {e7['timeTop']:.2f}/"
                                      f"{n7['timeTop']:.2f} lines {e7['lines']}/{n7['lines']} note {e7.get('note')} time {e7['timeH']}")
            check("nothing moves for it: an edited post's head, art or not, is as tall as one not edited, its time"
                  " where theirs is, on as many lines; a post's own date line as tall as one not edited's; the pill"
                  " the word's own box and 1px (light and dark, a touch phone)",
                  bool(seen7) and not moved7, f"{moved7 or 'level'}")
            for scheme in ("light", "dark"):
                for where in ("art, not edited", "post, not edited", "page, not edited"):
                    if seen7[(scheme, where)].get("text") is not None or seen7[(scheme, where)].get("note"):
                        plain7.append(f"{scheme} {where}")
            check("a post never edited says nothing of it: no \"edited\" and no note, on a head, art or not, or on"
                  " its own date line", not plain7, f"{plain7}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(7, exc)

    # ------------------------------------------------------------------ 9
    if part(9, "no page errors, no console errors and no CSP violations"):
        try:
            for who in list(_people.values()):
                ERRS.extend(f"csp: {v}" for v in who.csp())
            check("no page errors, no console errors and no CSP violations, in every browser the suite opened",
                  not ERRS, f"{len(ERRS)}: {ERRS[:4]}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(9, exc)
    b.close()

bad = [(n, d) for ok, n, d in results if not ok]
print("\n" + "=" * 62)
print(f"{len(results) - len(bad)}/{len(results)} passed"
      + (("  FAILURES: " + "; ".join(n for n, _ in bad)) if bad else ""))
sys.exit(1 if bad else 0)
