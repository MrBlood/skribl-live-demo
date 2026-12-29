#!/usr/bin/env python3
"""THE SITE, LOCKED (the owner, Dec 18: "Can we make it so no one can see
anything if they go to blooby app or the render site. I want it to only be a
splash screen for everyone but me.", then "All yes" to the lock mock's four
picks; DECISIONS.md, "The site, locked"), on a real server: social/lock.py
and app.py, _site_lock.

 1. THE SWITCH. Where the site has an address of its own
    (SKRIBL_SOCIAL_HOME_HOSTS) the lock is on by itself; BLOOBY_LOCK=0 opens
    it (the site's Home, at the top); BLOOBY_LOCK=1 locks an app with no such
    address at every address, sending nobody anywhere; neither, nothing is
    locked.
 2. SIGNED OUT, AT THE SITE'S ADDRESS. Every page (the site's, a post's, a
    person's, a drawing's link and its picture, the Pad, Flip, Skribl's
    Library and Gallery, joining, an admin's Invites, the stand-in at /host,
    a missing page, and the addresses some of them had before the site was at
    the top, Dec 21) is the splash: 200, the lock page, nothing of anybody's
    in it, no-store, noindex. The front page alone may be listed, as "coming
    soon" (the owner, Dec 18): no noindex, the homepage's title, "Coming
    soon." and the homepage's description, its canonical address the public
    one, the preview's tags the same, Blooby's icon. The API, a .json and a
    post are 403 {"error": "locked"}.
 3. WHAT STAYS OPEN, for anybody: the sign-in page and its passkey ceremony,
    the lost-passkey link's page, the health check, the files (the site's,
    Skribl's), both apps' manifests and service workers, signing out, and
    /favicon.ico, Blooby's icon itself (locked or not); and the old address
    of each page among them, which goes on to it.
 4. A MEMBER, SIGNED IN, sees the splash too, and the API refuses them;
    nothing of theirs is gone (their row is there).
 5. THE OWNER (the site's admin), signed in, sees the site as it is: Home,
    their page, a post, the Pad, a drawing's link, the API, the stand-in.
    Everything they are answered past the lock is private and varies by the
    cookie, a drawing's share card told public by the app included; what is
    everybody's (a file) keeps its own long cache.
 6. THE RENDER ADDRESS (any other): every GET sends everyone to the site's
    address, the same path and query, the owner's cookie or none; /healthz
    answers there; a post is refused there.
 7. THE OWNER SIGNS IN UNDER THE LOCK: signed out, the splash; the sign-in
    page's passkey, and Home. And the way back in for a lost passkey: a
    one-time link (the site's CLI) on a new device, its passkey made, and
    Home. And in the Home Screen app, signed out: the splash's own Sign in,
    the passkey, and Home.
 8. THE SPLASH RESTS, on a phone and a desk: the first time's show plays
    (the word, the lamp, Blooby's jump), the line waits while it plays, then
    it rests on its last frame and "Coming soon." comes up, 4.5:1 or more on
    the purple it is painted on (8.2:1 as mocked); a tap or a key never lets
    it go. Under Reduce Motion it rests still, the light on him in his last
    pose; a show that cannot play (a picture missing) rests the same way.
    In a browser's tab no Sign in anywhere (B, as chosen); in the Home Screen
    app (the owner's "Yes" to C there), the mock's small Sign in at the top
    right, waiting while the show plays, then up with the line: 600 15px,
    44px, 11:1 on the night as painted, nothing over it, opening the sign-in
    page.
    With no script, the night and the line at once. The splash is an
    image named Blooby; the line is words a screen reader reads. A link's
    preview: the name alone (title, og:title), no description and no picture.
 9. No page errors, no console errors and no CSP violations.

A server of its own on a fresh database: first with BLOOBY_LOCK=0, where the
owner (the first person, the admin) and a member join and the owner posts;
then the same database with the lock on by itself. The site's address is
localhost, the Render address 127.0.0.1. LOCK_PART=<n>[,<m>] runs those
sections only.
"""
import html
import io
import json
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
PART = os.environ.get("LOCK_PART", "")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nLOCK {n} — {label}")
    return True


def stopped(n, exc):
    check(f"section {n} ran to its end", False, str(exc).splitlines()[0][:200] if str(exc) else repr(exc))


try:
    from PIL import Image, ImageChops
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence the lock works.")
    raise SystemExit(77)
try:
    import webauthn  # noqa: F401  -- the site's own dependency (constraints.txt)
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc} (pip install -r constraints.txt --require-hashes)")
    raise SystemExit(77)

sys.path.insert(0, str(ROOT))
from social.brand import current as brand_now  # noqa: E402

NAME = brand_now().app_name
HOME_TITLE = brand_now().home_title
LISTED = "Coming soon. " + brand_now().home_description
SITE = brand_now().public_website
ICON = (ROOT / "social" / "static" / "blooby-icon-192.png").read_bytes()


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ---- a server of its own -----------------------------------------------------------
TMP = tempfile.mkdtemp(prefix="lock-")
DB = os.path.join(TMP, "site.db")
OWN = owndb.fresh(DB)
PORT = free_port()
BASE = f"http://localhost:{PORT}"
RENDER = f"http://127.0.0.1:{PORT}"           # the same server at another address: the Render one
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=OWN.url, SECRET_KEY="verify-lock-" + secrets.token_hex(8),
           SKRIBL_CSRF_PROTECT="1", SKRIBL_SOCIAL_FIRST_INVITE=FIRST,
           SKRIBL_TRUSTED_PROXIES="1", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000",
           SKRIBL_SOCIAL_HOME_HOSTS="localhost")
for k in ("SKRIBL_SOCIAL", "SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_DEMO_IDENTITY",
          "SKRIBL_DEMO_LOGIN_KEY", "SKRIBL_SOCIAL_HOSTS", "SKRIBL_SQLITE_FOREIGN_KEYS", "SKRIBL_STAND_IN",
          "SKRIBL_SOCIAL_MOVED_HOSTS", "BLOOBY_LOCK", "SKRIBL_PUBLIC_MEDIA_CACHE"):
    ENV.pop(k, None)
subprocess.run([sys.executable, "-c", "from app import app, db; app.app_context().push(); db.create_all()"],
               cwd=ROOT, env=ENV, check=True, capture_output=True, timeout=120)
SERVER = [None]


def serve(**extra):
    """The server, (re)started with these settings over the same database."""
    stop()
    env = dict(ENV, **extra)
    log = open(os.path.join(TMP, f"server-{len(os.listdir(TMP))}.log"), "w")
    SERVER[0] = (subprocess.Popen([sys.executable, "-m", "flask", "--app", "app", "run", "--port", str(PORT),
                                   "--no-reload"], cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT), log)
    for _ in range(160):
        try:
            with urllib.request.urlopen(BASE + "/healthz", timeout=2) as r:
                if r.status == 200:
                    return env
        except Exception:
            time.sleep(0.25)
    print(f"server on {PORT} did not answer; {open(log.name).read()[-800:]}")
    raise SystemExit(1)


def stop():
    if SERVER[0] is None:
        return
    proc, log = SERVER[0]
    proc.terminate()
    try:
        proc.wait(10)
    except subprocess.TimeoutExpired:
        proc.kill()
    log.close()
    SERVER[0] = None


import atexit  # noqa: E402
atexit.register(stop)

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


def cli(*args):
    out = subprocess.run([sys.executable, "-m", "flask", "--app", "app", "social", *args, "--base", BASE],
                         cwd=ROOT, env=dict(ENV, BLOOBY_LOCK="0"), capture_output=True, text=True, timeout=120)
    return out.stdout.strip().splitlines()[-1] if out.returncode == 0 else None


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **kw):
        return None


_plain = urllib.request.build_opener(_NoRedirect())


def ask(url, method="GET", cookie=None, body=None, headers=None):
    """One request, no redirect followed: (status, headers, text)."""
    h = {"X-Forwarded-For": address()}
    if cookie:
        h["Cookie"] = cookie
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        h["Content-Type"] = "application/json"
        h["Origin"] = url.split("/", 3)[0] + "//" + url.split("/", 3)[2]
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with _plain.open(req, timeout=60) as r:
            return r.status, r.headers, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read().decode("utf-8", "replace")


def is_lock(text):
    """Whether a page is the lock's own (its <html> says the splash rests)."""
    return bool(re.search(r'<html lang="en" class="[^"]*\bis-splash-rest\b', text)) and "Coming soon." in text


def unseen(headers):
    return headers.get("Cache-Control") == "no-store" and headers.get("X-Robots-Tag") == "noindex, nofollow"


def locked_json(st, text):
    try:
        return st == 403 and json.loads(text) == {"error": "locked"}
    except ValueError:
        return False


class Person:
    """One browser with its own passkey, from an address of its own."""

    def __init__(self, b):
        self.xff = address()
        self.ctx = b.new_context(extra_http_headers={"X-Forwarded-For": self.xff}, **DESK)
        self.ctx.add_init_script(WATCH)
        self.pg = self.ctx.new_page()
        tag = "a person's own browser"
        self.pg.on("pageerror", lambda e: ERRS.append(f"{tag} pageerror: {e} @ {self.pg.url}"))
        self.pg.on("console", lambda m: ERRS.append(f"{tag} console {m.type}: {m.text[:160]}")
                   if m.type == "error" and "Failed to load resource" not in m.text else None)
        cdp = self.ctx.new_cdp_session(self.pg)
        cdp.send("WebAuthn.enable")
        cdp.send("WebAuthn.addVirtualAuthenticator", {"options": {
            "protocol": "ctap2", "transport": "internal", "hasResidentKey": True, "hasUserVerification": True,
            "isUserVerified": True, "automaticPresenceSimulation": True}})
        self.handle = None

    def cookie(self):
        return "; ".join(f"{c['name']}={c['value']}" for c in self.ctx.cookies(BASE))


def join(b, link, handle, name):
    p = Person(b)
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
    return p


def browser(b, screen="phone", reduced=False, js=True, cookies=None, app=False):
    kw = {"reduced_motion": "reduce"} if reduced else {}
    ctx = b.new_context(color_scheme="dark", java_script_enabled=js,
                        extra_http_headers={"X-Forwarded-For": address()},
                        **(PHONE if screen == "phone" else DESK), **kw)
    ctx.add_init_script(WATCH)
    if app:
        ctx.add_init_script(APP)
    if cookies:
        ctx.add_cookies(cookies)
    pg = ctx.new_page()
    tag = f"{screen}{' reduced' if reduced else ''}"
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


# A drawing posted from the Pad on its own page, as the Pad posts it: Skribl's
# API, as the person signed in, its own token from its own cookie.
PAD = """async ([title, seed]) => {
  await fetch('/api/skribls?limit=1', { credentials: 'same-origin' });
  const tok = (document.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || '';
  const pts = Array.from({ length: 30 }, (_, i) => ({ x: 300 + i * 6, y: 300 + Math.sin((i + seed) / 3) * 60,
    color: '#7c5cff', size: 8, t: i * 30, start: i === 0 }));
  const card = document.createElement('canvas'); card.width = 1200; card.height = 630;
  const cx = card.getContext('2d'); cx.fillStyle = '#f6f2ea'; cx.fillRect(0, 0, 1200, 630);
  cx.strokeStyle = '#7c5cff'; cx.lineWidth = 12; cx.beginPath();
  pts.forEach((q, i) => (i ? cx.lineTo(q.x + 200, q.y) : cx.moveTo(q.x + 200, q.y))); cx.stroke();
  const r = await fetch('/api/skribls', { method: 'POST', credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': decodeURIComponent(tok) },
    body: JSON.stringify({ title, visibility: 'public', version: 2, schemaVersion: 2, playbackMode: 'replay',
      canvasSize: { cssWidth: 816, cssHeight: 612 }, thumbnail: card.toDataURL('image/png'),
      frames: [{ strokes: pts, strokeGroups: [pts.length] }] }) });
  const j = await r.json().catch(() => ({})); return [r.status, j.id || null]; }"""
# A post of words, as Home's composer sends one.
POST = """async (words) => {
  const tok = document.querySelector('meta[name="social-csrf"]').content;
  const r = await fetch('/posts', { method: 'POST', credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': tok }, body: JSON.stringify({ words }) });
  const j = await r.json().catch(() => ({})); return [r.status, j.post || null]; }"""

# What the painted ground is under the line: its pixels read off a screenshot, just above the line's words.
LINE_READ = """() => {
  const l = document.querySelector('.lock-line'), r = l.getBoundingClientRect(), cs = getComputedStyle(l);
  const range = document.createRange(); range.selectNodeContents(l); const t = range.getBoundingClientRect();
  return { box: [r.left, r.top, r.width, r.height], text: [t.left, t.top, t.width, t.height], color: cs.color,
           opacity: cs.opacity, size: cs.fontSize, weight: cs.fontWeight, words: l.textContent.trim() };
}"""
STATE = """() => { const s = document.getElementById('bloobySplash'), cs = getComputedStyle(s);
  return { html: document.documentElement.className, splash: s.className, display: cs.display, opacity: cs.opacity,
           line: getComputedStyle(document.querySelector('.lock-line')).opacity,
           pose: (() => { const i = s.querySelector('.splash-jump img'); return i ? getComputedStyle(i).transform : ''; })(),
           img: (() => { const i = s.querySelector('.splash-jump img'); return !!(i && i.complete && i.naturalWidth); })() }; }"""
# The Home Screen app, as iOS says it (navigator.standalone), before any of the page's scripts run.
APP = "Object.defineProperty(Navigator.prototype, 'standalone', { get: () => true, configurable: true });"
# The lock's Sign in as it is painted, and what a finger at its middle reaches.
SIGNIN = """() => { const a = document.querySelector('.lock-signin'), cs = getComputedStyle(a), r = a.getBoundingClientRect();
  const range = document.createRange(); range.selectNodeContents(a); const t = range.getBoundingClientRect();
  const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
  return { display: cs.display, visibility: cs.visibility, opacity: cs.opacity, words: a.textContent.trim(),
           size: cs.fontSize, weight: cs.fontWeight, color: cs.color, box: [r.left, r.top, r.width, r.height],
           text: [t.left, t.top, t.width, t.height], right: innerWidth - r.right, hit: !!hit && (hit === a || a.contains(hit)),
           app: document.documentElement.classList.contains('is-app'), href: a.getAttribute('href') }; }"""
# Which of his seven poses shows: the strip's shift, against its own width (the seventh, his last: -6/7).
POSE = """() => { const i = document.querySelector('.splash-jump img');
  return new DOMMatrix(getComputedStyle(i).transform).m41 / i.offsetWidth; }"""


def lum(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def rest_of(pg, wait=14):
    """The splash's state once the line has come up (or after `wait` seconds), and when."""
    t0 = time.time()
    while True:
        st = pg.evaluate(STATE)
        if "is-splash-playing" not in st["html"] and float(st["line"]) >= 0.999:
            return st, time.time() - t0
        if time.time() - t0 > wait:
            return st, None
        time.sleep(0.2)


with sync_playwright() as pw:
    b = pw.chromium.launch()

    # ---- before the lock: the owner and a member join, and the owner posts -----------------------------------
    serve(BLOOBY_LOCK="0")
    owner = join(b, BASE + "/join#" + FIRST, "owner", "The Owner")
    member = join(b, cli("invite"), "maya", "Maya")
    owner.pg.goto(BASE + "/")
    st_d, sid = owner.pg.evaluate(PAD, ["The lamp over the stage", 3])
    st_p, post = owner.pg.evaluate(POST, "A word before the lock")
    admins = db("select handle, is_admin from social_people order by id")
    print(f"  people: {admins}; drawing {sid} ({st_d}); post {post} ({st_p})")

    if part(1, "the switch"):
        try:
            s1, h1, t1 = ask(BASE + "/")
            s2, h2, t2 = ask(BASE + "/social/")
            check("BLOOBY_LOCK=0 opens it: the site's address is the site's Home (200, its own page, no splash"
                  " resting; at the top since Dec 21), and Home's old address goes on to it",
                  s1 == 200 and not is_lock(t1) and 'class="splash"' in t1 and s2 == 302 and h2.get("Location") == "/",
                  f"{s1} lock={is_lock(t1)} {s2} {h2.get('Location')}")
            fav = urllib.request.urlopen(BASE + "/favicon.ico", timeout=30)
            got = fav.read()
            check("unlocked too, /favicon.ico at the site's address is Blooby's icon (the waving one every page names)",
                  fav.status == 200 and fav.headers.get_content_type() == "image/png" and got == ICON,
                  f"{fav.status} {fav.headers.get_content_type()} {len(got)}")
            prog = ("import json, sys\nfrom app import app, db\napp.app_context().push(); db.create_all()\n"
                    "c = app.test_client(); out = []\n"
                    "for host in ('localhost', 'anywhere.example'):\n"
                    "    r = c.get('/', headers={'Host': host})\n"
                    "    t = r.get_data(as_text=True)\n"
                    "    out.append([host, r.status_code, 'is-splash-rest' in t and 'Coming soon.' in t,"
                    " r.headers.get('Location')])\n"
                    "print(json.dumps(out))\n")

            def in_app(extra):
                env = dict(ENV, DATABASE_URL=f"sqlite:///{os.path.join(TMP, 'switch-' + secrets.token_hex(4) + '.db')}",
                           SKRIBL_STAND_IN="0", **extra)
                for k in [k for k, v in extra.items() if v is None]:
                    env.pop(k, None)
                out = subprocess.run([sys.executable, "-c", prog], cwd=ROOT, env=env, capture_output=True,
                                     text=True, timeout=120)
                return json.loads(out.stdout.strip().splitlines()[-1]) if out.returncode == 0 else out.stderr[-300:]

            forced = in_app({"BLOOBY_LOCK": "1", "SKRIBL_SOCIAL_HOME_HOSTS": None})
            neither = in_app({"SKRIBL_SOCIAL_HOME_HOSTS": None})
            homed = in_app({})
            check("BLOOBY_LOCK=1 with no address of the site's own locks every address, sending nobody anywhere"
                  " (the splash at localhost and at any other)",
                  isinstance(forced, list) and all(r[1] == 200 and r[2] and not r[3] for r in forced),
                  json.dumps(forced))
            check("neither set: nothing locked, the site's Home at the top of any address",
                  isinstance(neither, list) and all(r[1] == 200 and not r[2] for r in neither), json.dumps(neither))
            check("SKRIBL_SOCIAL_HOME_HOSTS set and nothing else: the lock is on by itself (the splash at the site's"
                  " address, the way there from any other)",
                  isinstance(homed, list) and homed[0][1] == 200 and homed[0][2]
                  and homed[1][1] == 302 and (homed[1][3] or "").startswith("http://localhost/"), json.dumps(homed))
        except Exception as exc:  # noqa: BLE001
            stopped(1, exc)

    # ---- the lock on, by itself, over the same database --------------------------------------------------------
    # A share card told public (SKRIBL_PUBLIC_MEDIA_CACHE), so section 5 can see the lock make it private.
    serve(SKRIBL_PUBLIC_MEDIA_CACHE="1")
    PAGES = ["/explore", "/search?q=lamp", "/@owner", "/@maya", "/bloobtoob",
             f"/p/{post}", f"/s/{sid}", f"/s/{sid}/card.png", f"/s/{sid}/poster", "/skribl-pad", "/flip",
             "/library", "/gallery", "/feed", "/join", "/invites", "/studio", "/host/",
             "/host/feed", "/no-such-page", "/robots.txt"]
    #: The addresses some of those had before the site was at the top (Dec 21): the splash too, never a word of
    #: where they would have led.
    WERE = ["/social/", "/social/explore", "/social/@owner", f"/social/p/{post}", "/social/studio", "/social/join",
            "/social/flows", "/social/no-such-page"]
    PAGES += WERE
    REFUSED = [("GET", "/api/skribls", None), ("GET", f"/api/skribls/{sid}", None), ("GET", "/build.json", None),
               ("GET", f"/s/{sid}/paper.json", None), ("POST", "/api/skribls", {"title": "x"}),
               ("POST", "/posts", {"words": "x"}), ("POST", "/join/check", {"code": "x"}),
               ("POST", "/social/posts", {"words": "x"}),
               # nobody answers these, or not by this verb: the site's wrong address, which is not a page either
               ("GET", "/api/nope", None), ("GET", "/nope.json", None), ("GET", "/api/moving", None),
               ("GET", "/social/nope.json", None)]

    if part(2, "signed out, at the site's address"):
        try:
            seen = {p: ask(BASE + p) for p in PAGES}
            bad = {p: [s, unseen(h), is_lock(t)] for p, (s, h, t) in seen.items()
                   if not (s == 200 and unseen(h) and is_lock(t))}
            check(f"every page of {len(PAGES)} but the front (the site's, a post, a person, a drawing's link, its"
                  " card and poster, the Pad, Flip, Library, Gallery, joining, Invites, the Studio, the stand-in at"
                  " /host, a missing page, and the old addresses of eight of them, which say nothing of where they lead) is"
                  " the splash: 200, the lock's page, no-store and noindex", not bad,
                  json.dumps(bad)[:400])
            # THE FRONT PAGE, IN GOOGLE AS "COMING SOON" (the owner, Dec 18): listed, with the homepage's words.
            fronts = {p: ask(BASE + p) for p in ("/", "/?utm_source=x")}
            tags = {}
            for p, (fs, fh, ft) in fronts.items():
                tags[p] = {"status": fs, "lock": is_lock(ft), "cc": fh.get("Cache-Control"),
                           "xr": fh.get("X-Robots-Tag"),
                           "robots": re.findall(r'<meta name="robots"', ft),
                           "title": html.unescape((re.findall(r"<title>(.*?)</title>", ft) or [""])[0]),
                           "desc": html.unescape((re.findall(r'<meta name="description" content="([^"]*)"', ft) or [""])[0]),
                           "canonical": (re.findall(r'<link rel="canonical" href="([^"]*)"', ft) or [""])[0],
                           "og": {k: html.unescape(v) for k, v in re.findall(r'<meta property="og:(\w+)" content="([^"]*)"', ft)},
                           "tw": {k: html.unescape(v) for k, v in re.findall(r'<meta name="twitter:(\w+)" content="([^"]*)"', ft)},
                           "icon": bool(re.search(r'<link rel="icon" type="image/png" sizes="192x192" href="/social/static/blooby-icon-192\.png', ft)),
                           "told": [w for w in ("The lamp over the stage", "A word before the lock", "@owner", "Maya")
                                    if w in ft]}
            want_og = {"type": "website", "site_name": NAME, "title": HOME_TITLE, "description": LISTED, "url": SITE}
            want_tw = {"card": "summary", "title": HOME_TITLE, "description": LISTED}
            bad = {p: t for p, t in tags.items()
                   if not (t["status"] == 200 and t["lock"] and t["cc"] == "no-store" and t["xr"] is None
                           and not t["robots"] and t["title"] == HOME_TITLE and t["desc"] == LISTED
                           and t["canonical"] == SITE + "/" and t["og"] == want_og and t["tw"] == want_tw
                           and t["icon"] and not t["told"])}
            check(f"the front page alone may be listed (with a query too): the splash, no noindex anywhere, the"
                  f" homepage's title \"{HOME_TITLE}\", the description \"{LISTED[:40]}...\", its canonical address"
                  " the public one, the preview's tags the same, Blooby's icon named, nothing of anybody's", not bad,
                  json.dumps(bad if bad else tags["/"])[:600])
            told = [p for p, (_, _, t) in seen.items()
                    if any(w in t for w in ("The lamp over the stage", "A word before the lock", "@owner", "Maya"))]
            check("nothing of anybody's in it: no drawing's title, no post's words, no handle, no name", not told,
                  json.dumps(told))
            got = {f"{m} {p}": ask(BASE + p, method=m, body=bd) for m, p, bd in REFUSED}
            bad = {k: [s, t[:60]] for k, (s, h, t) in got.items() if not (locked_json(s, t) and unseen(h))}
            check("the API, a .json and a post are 403 {\"error\": \"locked\"}, no-store and noindex", not bad,
                  json.dumps(bad))
            s, h, t = ask(BASE + "/explore", method="HEAD")
            check("a HEAD of a page is the lock's too (200, no-store, noindex, no body)",
                  s == 200 and unseen(h) and t == "", f"{s} {dict(h)}")
        except Exception as exc:  # noqa: BLE001
            stopped(2, exc)

    if part(3, "what stays open"):
        try:
            s, h, t = ask(BASE + "/signin")
            check("the sign-in page is open: the site's own, with its passkey button", s == 200 and not is_lock(t)
                  and 'data-passkey="signin"' in t, f"{s} lock={is_lock(t)}")
            tok = re.search(r'<meta name="social-csrf" content="([^"]+)"', t)
            jar = h.get_all("Set-Cookie") or []
            cookie = "; ".join(c.split(";", 1)[0] for c in jar)
            s2, h2, t2 = ask(BASE + "/signin/options", method="POST", body={}, cookie=cookie,
                             headers={"X-Social-CSRF": tok.group(1) if tok else ""})
            check("its passkey ceremony is open: the challenge comes (200, options)",
                  s2 == 200 and "options" in json.loads(t2), f"{s2} {t2[:120]}")
            s3, _, t3 = ask(BASE + "/recover")
            check("the lost-passkey link's page is open", s3 == 200 and not is_lock(t3) and 'data-passkey="recover"' in t3,
                  f"{s3} lock={is_lock(t3)}")
            # THEIR OLD ADDRESSES ARE AS OPEN AS THEY ARE (Dec 21, the site at the top): the owner's own bookmark of
            # the sign-in page is the only way in while the site is locked, and a one-time link may be days old.
            olds = {p: ask(BASE + p, **kw) for p, kw in (
                ("/social/signin?next=/you", {}), ("/social/recover", {}),
                ("/social/signin/options", {"method": "POST", "body": {}}))}
            goes = {p: [s, h.get("Location")] for p, (s, h, t) in olds.items()}
            check("the old addresses of the sign-in page (what it was asked for kept), its ceremony and the"
                  " lost-passkey link go on to where they are now, for anybody", goes == {
                      "/social/signin?next=/you": [302, "/signin?next=/you"], "/social/recover": [302, "/recover"],
                      "/social/signin/options": [307, "/signin/options"]}, json.dumps(goes))
            s4, h4, t4 = ask(BASE + "/healthz")
            check("the health check answers (200, ok)", s4 == 200 and t4.startswith("ok"), f"{s4} {t4[:60]}")
            m = re.search(r'href="(/social/static/social\.css\?v=[0-9a-f]+)"', ask(BASE + "/signin")[2])
            files = {p: ask(BASE + p) for p in ([m.group(1)] if m else []) + [
                "/social/static/splash.js", "/static/skribl/styles.css", "/static/skribl/inlineplayer.js",
                "/social/manifest.webmanifest", "/manifest.webmanifest", "/social/sw.js", "/sw.js",
                # ...and the worker that answers a page with no signal (Dec 24, social/nosignal.py): a browser
                # that has it asks for a newer one at every page, whoever is signed in there now.
                "/no-signal.js"]}
            bad = {p: [s, h.get("Content-Type")] for p, (s, h, t) in files.items()
                   if s != 200 or "text/html" in (h.get("Content-Type") or "")}
            check("the files (the site's, Skribl's), both apps' manifests and service workers are open, each its own"
                  " kind", not bad and len(files) == 9, json.dumps(bad))
            cc = files[m.group(1)][1].get("Cache-Control", "") if m else ""
            check("a busted file of the site's keeps its long cache (everybody's alike)", "immutable" in cc, cc)
            fav = urllib.request.urlopen(BASE + "/favicon.ico", timeout=30)
            got = fav.read()
            check("/favicon.ico is open and is Blooby's icon, the file itself (image/png, kept a day)",
                  fav.status == 200 and fav.headers.get_content_type() == "image/png" and got == ICON
                  and "max-age=86400" in (fav.headers.get("Cache-Control") or ""),
                  f"{fav.status} {fav.headers.get_content_type()} {len(got)} {fav.headers.get('Cache-Control')}")
            s5, _, t5 = ask(BASE + "/signout", method="POST", body={})
            check("signing out is not the lock's to refuse (the site's own answer: no token, refused by the site)",
                  s5 != 200 and not locked_json(s5, t5), f"{s5} {t5[:80]}")
        except Exception as exc:  # noqa: BLE001
            stopped(3, exc)

    if part(4, "a member, signed in"):
        try:
            mc = member.cookie()
            seen = {p: ask(BASE + p, cookie=mc) for p in ("/", "/@maya", "/skribl-pad", f"/s/{sid}",
                                                         "/you")}
            bad = {p: s for p, (s, h, t) in seen.items() if not (s == 200 and is_lock(t))}
            check("signed in as a member: the splash, on their own page too", not bad, json.dumps(bad))
            s, _, t = ask(BASE + "/api/skribls", cookie=mc)
            check("and the API refuses them (403 locked)", locked_json(s, t), f"{s} {t[:60]}")
            s, h, _ = ask(BASE + "/signin", cookie=mc)
            check("the sign-in page sends somebody signed in on, to the splash", s == 303, f"{s} {h.get('Location')}")
            people = dict(db("select handle, is_admin from social_people"))
            check("nothing of theirs is gone: both people are there, the owner the one admin",
                  people.get("owner") == 1 and people.get("maya") == 0
                  and [h for h, a in people.items() if a] == ["owner"], json.dumps(people))
        except Exception as exc:  # noqa: BLE001
            stopped(4, exc)

    if part(5, "the owner, signed in"):
        try:
            oc = owner.cookie()
            seen = {p: ask(BASE + p, cookie=oc) for p in ("/", "/@owner", f"/p/{post}",
                                                         "/skribl-pad", f"/s/{sid}", "/invites", "/host/")}
            bad = {p: [s, is_lock(t)] for p, (s, h, t) in seen.items() if s != 200 or is_lock(t)}
            check("the owner sees the site as it is: Home, their page, a post, the Pad, a drawing's link, Invites,"
                  " the stand-in (200, never the splash)", not bad, json.dumps(bad))
            check("Home is Home (the composer's Make, their words on it)",
                  "data-make" in seen["/"][2] and "A word before the lock" in seen["/"][2], "")
            s, h, t = ask(BASE + "/api/skribls", cookie=oc)
            check("the API answers them (200, the drawing in it)", s == 200 and sid in t, f"{s}")
            passed = dict(seen, **{"/api/skribls": (s, h, t), f"/s/{sid}/card.png": ask(BASE + f"/s/{sid}/card.png",
                                                                                         cookie=oc)})
            card = passed[f"/s/{sid}/card.png"]
            loose = {p: [hh.get("Cache-Control"), hh.get("Vary")] for p, (_, hh, _) in passed.items()
                     if not (("private" in (hh.get("Cache-Control") or "") or "no-store" in (hh.get("Cache-Control") or ""))
                             and "public" not in (hh.get("Cache-Control") or "")
                             and "cookie" in (hh.get("Vary") or "").lower())}
            check("everything they are answered past the lock is private and varies by the cookie (no shared cache"
                  " keeps it)", not loose, json.dumps(loose))
            check("the share card the app tells public for five minutes (SKRIBL_PUBLIC_MEDIA_CACHE: public,"
                  " max-age=300) is told private past the lock, its five minutes kept",
                  card[0] == 200 and card[1].get("Cache-Control") == "private, max-age=300",
                  f"{card[0]} {card[1].get('Cache-Control')}")
        except Exception as exc:  # noqa: BLE001
            stopped(5, exc)

    if part(6, "the Render address"):
        try:
            rows = {}
            for p in ("/", "/social/", "/@owner?tab=likes&x=%20y", "/skribl-pad", f"/s/{sid}", "/host/",
                      "/favicon.ico",
                      "/static/skribl/styles.css"):
                for who, ck in (("nobody", None), ("the owner", owner.cookie())):
                    s, h, _ = ask(RENDER + p, cookie=ck)
                    rows[f"{who} {p}"] = [s, h.get("Location"), unseen(h)]
            bad = {k: v for k, v in rows.items() if not (v[0] == 302 and v[1] == BASE + k.rsplit(" ", 1)[-1] and v[2])}
            check("every GET at the Render address sends everyone to the site's address, the same path and query,"
                  " the owner's cookie or none (302)", not bad, json.dumps(bad)[:400])
            s, h, t = ask(RENDER + "/healthz")
            check("the health check answers there (200, ok, no redirect)", s == 200 and t.startswith("ok"), f"{s}")
            s, h, t = ask(RENDER + "/api/skribls", method="POST", body={"title": "x"})
            check("a post there is refused (403 locked)", locked_json(s, t), f"{s} {t[:60]}")
        except Exception as exc:  # noqa: BLE001
            stopped(6, exc)

    if part(7, "the owner signs in under the lock"):
        try:
            pg = owner.pg
            owner.ctx.clear_cookies()
            pg.goto(BASE + "/")
            first = is_lock(pg.content())
            pg.goto(BASE + "/social/signin")          # as the owner's bookmark from before Dec 21 says it
            first = first and pg.url == BASE + "/signin"
            pg.wait_for_function("() => document.readyState === 'complete'")
            with pg.expect_navigation(timeout=20000):
                pg.click('button[data-passkey="signin"]')
            pg.wait_for_load_state("load")
            check("signed out, the splash; the sign-in page, from a bookmark of its old address; its passkey, and"
                  " Home (never the splash)", first and pg.url == BASE + "/" and not is_lock(pg.content())
                  and pg.locator("[data-make]").count() > 0, f"{first} {pg.url}")
            link = cli("recover", "owner")
            fresh = Person(b)
            fresh.pg.goto(link.replace("/recover#", "/social/recover#"))     # one made before Dec 21, its code kept
            fresh.pg.wait_for_function("() => { const c = document.querySelector('[data-link]'); return !!c && !c.classList.contains('is-checking'); }",
                                       timeout=15000)
            with fresh.pg.expect_navigation(timeout=20000):
                fresh.pg.click('button[data-passkey="recover"]')
            fresh.pg.wait_for_load_state("load")
            check("a lost passkey's one-time link on a new device: its passkey made, and their Settings (never the"
                  " splash), the link one from before the site was at the top",
                  bool(link) and fresh.pg.url.endswith("/you/passkeys") and not is_lock(fresh.pg.content())
                  and fresh.pg.locator("[data-make]").count() > 0,
                  f"{link and link.split('#')[0]} {fresh.pg.url}")
            fresh.ctx.close()
            # And in the Home Screen app, signed out (a sign-in lasts 30 days; the app has no address bar).
            owner.ctx.add_init_script(APP)
            owner.ctx.clear_cookies()
            pg.goto(BASE + "/")
            _, took = rest_of(pg)
            with pg.expect_navigation(timeout=20000):
                pg.click(".lock-signin")
            pg.wait_for_function("() => document.readyState === 'complete'")
            on_signin = pg.url.split("?")[0].endswith("/signin")
            with pg.expect_navigation(timeout=20000):
                pg.click('button[data-passkey="signin"]')
            pg.wait_for_load_state("load")
            check("in the Home Screen app, signed out: the splash, its Sign in once it rests, the sign-in page, the"
                  " passkey, and Home (never the splash)", took is not None and on_signin
                  and pg.url == BASE + "/" and not is_lock(pg.content())
                  and pg.locator("[data-make]").count() > 0, f"{round(took or -1, 1)} {on_signin} {pg.url}")
        except Exception as exc:  # noqa: BLE001
            stopped(7, exc)

    if part(8, "the splash rests"):
        try:
            for screen in ("phone", "desk"):
                ctx, pg = browser(b, screen)
                pg.goto(BASE + "/")
                early = pg.evaluate(STATE)
                st, took = rest_of(pg)
                time.sleep(0.4)
                st = pg.evaluate(STATE)
                check(f"{screen}: the first time's show plays, the line waiting while it does", "is-splash-playing"
                      in early["html"] and float(early["line"]) == 0, json.dumps(early))
                pose = pg.evaluate(POSE)
                check(f"{screen}: then it rests on its last frame (the word, the lamp, the light, Blooby's last pose)"
                      f" and the line comes up", took is not None and st["display"] == "block" and st["opacity"] == "1"
                      and all(c in st["splash"] for c in ("is-on", "is-lamp", "is-lit")) and st["img"]
                      and abs(pose + 6 / 7) < 0.002, json.dumps([round(took or -1, 1), round(pose, 4), st]))
                ln = pg.evaluate(LINE_READ)
                img = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
                x0, y0, w, hgt = [round(v) for v in ln["text"]]
                ground = img.getpixel((x0 + w // 2, max(0, y0 - 6)))
                ink = tuple(int(v) for v in re.findall(r"\d+", ln["color"])[:3])
                r = ratio(ink, ground)
                check(f"{screen}: \"Coming soon.\" in the icon's lilac at 17px, 4.5:1 or more on the purple it is"
                      f" painted on (8.2:1 as mocked)", ln["words"] == "Coming soon." and ln["size"] == "17px"
                      and r >= 4.5 and abs(r - 8.2) < 0.6, f"{round(r, 2)} {ink} on {ground}")
                tab = pg.evaluate(SIGNIN)
                check(f"{screen}: in a browser's tab, no Sign in anywhere (B, as chosen)", tab["display"] == "none"
                      and not tab["app"], json.dumps(tab))
                # A tap on the word itself (a click on a desk), then two keys: the splash stays, and the word
                # stays as it rested, pixel for pixel (its player is not woken by the tap).
                word = pg.evaluate("() => { const r = document.querySelector('.splash-word').getBoundingClientRect();"
                                   " return [r.left, r.top, r.width, r.height]; }")
                box = (round(word[0]), round(word[1]), round(word[0] + word[2]), round(word[1] + word[3]))
                before = img.crop(box)
                at = (word[0] + word[2] / 2, word[1] + word[3] * 0.46)
                if screen == "phone":
                    pg.touchscreen.tap(*at)
                else:
                    pg.mouse.click(*at)
                pg.keyboard.press("Escape")
                pg.keyboard.press("Space")
                time.sleep(1.2)
                after = pg.evaluate(STATE)
                moved = ImageChops.difference(before, Image.open(io.BytesIO(pg.screenshot())).convert("RGB").crop(box)
                                              ).getbbox()
                check(f"{screen}: a tap on the word or a key never lets it go, and the word stays as it rested",
                      after["display"] == "block" and after["opacity"] == "1" and "is-splashing" in after["html"]
                      and moved is None, json.dumps([after, moved]))
                close_ctx(ctx, pg)
            ctx, pg = browser(b, "phone", app=True)
            pg.goto(BASE + "/")
            early = pg.evaluate(SIGNIN)
            _, took = rest_of(pg)
            time.sleep(0.8)
            sign = pg.evaluate(SIGNIN)
            shot = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
            tx, ty, tw, th = sign["text"]
            ground = shot.getpixel((round(tx) - 6, round(ty + th / 2)))
            ink = tuple(int(v) for v in re.findall(r"\d+", sign["color"])[:3])
            r = ratio(ink, ground)
            check("in the Home Screen app, while the show plays, its Sign in waits, out of reach of a finger and a key",
                  early["app"] and early["visibility"] == "hidden" and early["opacity"] == "0", json.dumps(early))
            check("then, with the line, the mock's C: Sign in at the top right, 600 15px in the line's lilac, 44px to"
                  " a finger, 11:1 on the night as painted, nothing over it", took is not None
                  and sign["visibility"] == "visible" and sign["opacity"] == "1" and sign["words"] == "Sign in"
                  and sign["size"] == "15px" and sign["weight"] == "600" and sign["box"][3] >= 44
                  and 10 <= sign["box"][1] <= 60 and 15.5 <= sign["right"] <= 16.5 and sign["hit"]
                  and r >= 4.5 and abs(r - 11) < 0.8, f"{round(r, 2)} {ink} on {ground} {json.dumps(sign)}")
            with pg.expect_navigation(timeout=20000):
                pg.tap(".lock-signin")
            pg.wait_for_function("() => document.readyState === 'complete'")
            check("a tap on it opens the sign-in page, its passkey button there",
                  pg.url.split("?")[0].endswith("/signin") and pg.locator('button[data-passkey="signin"]').count() == 1,
                  pg.url)
            close_ctx(ctx, pg)
            ctx, pg = browser(b, "phone", reduced=True)
            pg.goto(BASE + "/")
            st, took = rest_of(pg, wait=6)
            check("under Reduce Motion it rests still, the light on him in his last pose, and the line comes up",
                  took is not None and "is-still" in st["splash"] and "is-lit" in st["splash"], json.dumps(st))
            close_ctx(ctx, pg)
            ctx, pg = browser(b, "phone")
            pg.route("**/brand/blooby-splash-jump.webp*", lambda r: r.abort())
            pg.goto(BASE + "/")
            gone, took = rest_of(pg, wait=6)
            check("a show that cannot play (Blooby's picture never comes) rests as the still one does, the light up"
                  " and the line, never the page under it", took is not None and gone["display"] == "block"
                  and gone["opacity"] == "1" and "is-still" in gone["splash"] and "is-lit" in gone["splash"],
                  json.dumps(gone))
            pg.goto(BASE + "/explore")          # the front page is the one that says more (section 2)
            title = pg.title()
            meta = pg.evaluate("""() => ({ og: [...document.querySelectorAll('meta[property^="og:"]')].map(m => [m.getAttribute('property'), m.content]),
                desc: !!document.querySelector('meta[name="description"]'), robots: (document.querySelector('meta[name="robots"]') || {}).content,
                role: document.getElementById('bloobySplash').getAttribute('role'), label: document.getElementById('bloobySplash').getAttribute('aria-label'),
                hidden: !!document.querySelector('.lock-line').closest('[aria-hidden="true"], [role="img"]') })""")
            check(f"every other address's preview: the name alone (title and og:title \"{NAME}\"), no description"
                  " and no picture; robots noindex", title == NAME and dict(meta["og"]) == {"og:site_name": NAME, "og:title": NAME}
                  and not meta["desc"] and meta["robots"] == "noindex, nofollow", json.dumps([title, meta]))
            check("the splash is an image named for the app; the line is words a screen reader reads",
                  meta["role"] == "img" and meta["label"] == NAME and not meta["hidden"], json.dumps(meta))
            close_ctx(ctx, pg)
            ctx, pg = browser(b, "phone", js=False)
            pg.goto(BASE + "/")
            st = pg.evaluate(STATE)
            check("with no script, the night and the line at once", st["display"] == "block"
                  and float(st["line"]) == 1 and "is-splash-playing" not in st["html"], json.dumps(st))
            ctx.close()
        except Exception as exc:  # noqa: BLE001
            stopped(8, exc)

    if part(9, "no page errors, no console errors and no CSP violations"):
        check("no page errors, no console errors and no CSP violations, in every browser the suite opened",
              not ERRS, f"{len(ERRS)}: {ERRS[:4]}")
    b.close()

bad = [(n, d) for ok, n, d in results if not ok]
print("\n" + "=" * 62)
print(f"{len(results) - len(bad)}/{len(results)} passed"
      + (("  FAILURES: " + "; ".join(n for n, _ in bad)) if bad else ""))
sys.exit(1 if bad else 0)
