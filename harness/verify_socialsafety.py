"""Safety on the Skribl site (phase 1, piece 5: report and block, your Reports
and what taking something down does, and the rules; docs/SOCIAL-SITE.md
"Built: piece 5, report and block", "Built: piece 5, your Reports" and "Built:
piece 5, the rules"), through the demo's own server, with Chromium's virtual
authenticator for the site's people.

  1. REPORT SOMEBODY: a profile's ⋯ (never your own; Block only signed in),
     Report @them with a person's own reasons, in order; into the site's queue
     (whose, the reason, the note, who sent it), once per reporter; signed
     out, Report alone, and the report names no sender.
  2. REPORT A POST OR A DRAWING: the post sheet's Report sends the Gallery's
     reasons and "A child's safety" to the site's own queue; a drawing shown
     outside a post is reported as a drawing.
  3. REPORT GUARDS: the token, the closed sets, a note too long or hidden,
     your own, gone; the limit.
  4. BLOCK, BOTH WAYS AND QUIETLY: from a profile's ⋯ and from a post's ⋯,
     asked once; then neither sees the other on Home or on a post's or a
     drawing's page; the blocker's Home says so; the blocker finds the
     profile saying so, with Unblock; the one blocked meets nobody; and a
     follow between them ends, both ways, and cannot begin again (follows).
  5. AND ON SKRIBL'S OWN PAGES: its listing (/gallery's),
     a profile's skribls, a drawing's link page, its payload and its card;
     anybody else, and the author, as before. (The site's own Gallery of
     everyone, Explore since the map's step 3, leaves a blocked person out in
     its own query: section 4; a post or a person taken down: 11 and 12.)
  6. UNBLOCK: Settings lists the people you blocked, newest first, each with
     Unblock, which comes back saying so; only the blocker lifts a block.
  7. BLOCK GUARDS, and deleting an account: its blocks go, the reports that
     name it stay, naming nobody.
  8. SKRIBL'S OWN REPORT: the Gallery's sheet offers "A child's safety", and
     the operator's queue lists those first, with a word about the law.
  9. THE NEW SCREENS: every word at 4.5:1 on what is painted behind it, every
     target 44px, every text field 16px: phone and desk, light and dark.
 10. YOUR REPORTS: an admin's alone (the same 404 for anybody else); a card
     per thing, a child's safety first (its picture blurred and its words
     hidden until Open it, Keep it only then, a word about the law), then the
     newest; what and whose, each reason, what reporters wrote and who they
     are; Skribl's own reports on the same card.
 11. TAKE IT DOWN, OR KEEP IT: Keep it closes, hiding nothing; Take it down
     hides a post or a drawing from everybody else at once, withholds it in
     Skribl, keeps a copy and closes its reports; its maker sees the note.
 12. A PERSON TAKEN DOWN: nobody to everybody else, on the site's pages and
     Skribl's; they see their own with the note, and share nothing new.
 13. SKRIBL'S SEAMS: list_reports and close_reports, exported, documented,
     ordered, naming nobody, taking nothing down.
 14. THE REPORTS PAGE AND THE NOTES: words at 4.5:1, targets 44px; phone and
     desk, light and dark.
 15. THE RULES: Terms, Privacy and Community rules, three pages anybody can
     read, each a draft, each with the pills to the others; Terms in the
     mock's own words; Join and Settings link all three.
 16. THE RULES PAGES AND JOIN: words at 4.5:1, targets 44px; phone and desk,
     light and dark.
 17. NO PAGE ERRORS, NO CONSOLE ERRORS AND NO CSP VIOLATIONS (run last).
  0. THE PHONE'S OWN STOPWATCH ON RUNNING BLOOBY (run first, before anything
     has been tapped): tap to painted, by page, totals only. What is a count
     and what the page is told of them; the empty words, then the figures; a
     real tap on a touch phone, counted once, by the kind of its page and
     never which; what is not counted (a reload, Back, an address typed, a
     desk); the address's guards; and Privacy's line for it.

SOCIALSAFETY_PART=<n>[,<m>] runs those sections only (calibration); a section
makes the people it needs (the first person a run makes is its admin, so a
section that needs one asks for the admin first). Every row was shown red by
breaking one part and green as built: DECISIONS.md, "Report and block at
/social", "Your Reports at /social" and "The rules, in plain words".
"""
import base64  # noqa: F401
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
import urllib.parse  # noqa: F401
import urllib.request
from http.cookiejar import CookieJar
from pathlib import Path

from assertions import make_check

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
PART = os.environ.get("SOCIALSAFETY_PART", "")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nSOCIALSAFETY {n} — {label}")
    return True


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence report and block work.")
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
TMP = tempfile.mkdtemp(prefix="socialsafety-")
DB = os.path.join(TMP, "site.db")
OWN = owndb.fresh(DB)
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=OWN.url, SECRET_KEY="verify-socialsafety-" + secrets.token_hex(8),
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
    return f"10.{60 + _addr[0] // 250}.{_addr[0] % 250}.7"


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


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **kw):
        return None


class Client:
    """The site's own requests, without a browser, as a signed-in person."""

    def __init__(self, cookies=None, xff=None, origin=BASE):
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()), _NoRedirect())
        self.xff = xff or address()
        self.origin = origin
        self.token = None
        self.cookie_header = "; ".join(f"{c['name']}={c['value']}" for c in (cookies or []))

    def _req(self, method, path, body=None, headers=None, raw=None):
        h = {"X-Forwarded-For": self.xff}
        if self.cookie_header:
            h["Cookie"] = self.cookie_header
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            h["Content-Type"] = "application/json"
        if raw is not None:
            data = raw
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

    def post_json(self, path, body, token=True, raw=None):
        h = {"X-Social-CSRF": self.token} if token is True else ({"X-Social-CSRF": token} if token else {})
        st, text = self._req("POST", path, body=body, headers=h, raw=raw)
        try:
            return st, json.loads(text)
        except ValueError:
            return st, text


class Person:
    """One browser with its own passkey, from an address of its own."""

    def __init__(self, b, screen="phone", scheme="light", reduced=False):
        self.xff = address()
        kw = {"reduced_motion": "reduce"} if reduced else {}
        self.ctx = b.new_context(color_scheme=scheme, extra_http_headers={"X-Forwarded-For": self.xff},
                                 **(PHONE if screen == "phone" else DESK), **kw)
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


def browser_as(b, who, screen="phone", scheme="light", reduced=False):
    kw = {"reduced_motion": "reduce"} if reduced else {}
    ctx = b.new_context(color_scheme=scheme, extra_http_headers={"X-Forwarded-For": who.xff if who else address()},
                        **(PHONE if screen == "phone" else DESK), **kw)
    ctx.add_init_script(WATCH)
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


def member(b, handle, name, **kw):
    """Somebody who joined through an invite (the first through the first
    invite code), signed in, in a browser of their own."""
    p = Person(b, **kw)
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


def someone(b, handle, name, **kw):
    return _people.get(handle) or member(b, handle, name, **kw)


def admin(b):
    """The run's admin: the first person it made (the site makes its first
    person its admin), or Mira when it has made nobody yet. A section that
    needs one asks for it first, so a run of any sections has one."""
    got = db("select handle from social_people where is_admin order by id limit 1")
    if got:
        return _people[got[0][0]]
    return someone(b, "mira", "Mira Okafor")



def make_post(who, words, gallery=False, seed=0, art=False):
    """A post as the composer sends one: (status, answer). `art`: art instead,
    `words` its title (the Gallery holds art alone since the art posts
    plan's step 3)."""
    c = who.client()
    c.get("/")
    body = drawing(seed=seed)
    if gallery:
        body["visibility"] = "public"
    said = {"art": True, "title": words} if art else {"words": words}
    return c.post_json("/posts", {**said, "payload": body})


READ = """(sel) => {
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
  const SKRIBLS = '.skribl-inline, .skribl-inline-line, #skriblGallery, .skribl-face';
  const out = { read: 0, low: [], small: [], fields: [], lowest: 99 };
  const roots = [...document.querySelectorAll(sel || 'main, header.top, nav.nav')];
  roots.forEach(root => root.querySelectorAll('*').forEach(e => {
    if (!e.getClientRects().length || e.closest('[hidden], .words, .sr, ' + SKRIBLS)) return;
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (!own) return;
    const r = e.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) return;
    const c = document.elementFromPoint(Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), Math.min(innerHeight - 1, Math.max(0, r.top + r.height / 2)));
    if (!c || !(c === e || e.contains(c) || c.contains(e))) return;
    const g = ground(e), col = over(rgba(getComputedStyle(e).color), g), k = ratio(col, g);
    out.read++;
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


PAD = """async ([title, vis, seed, card]) => {
  await fetch('/api/skribls?limit=1', { credentials: 'same-origin' });
  const tok = (document.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || '';
  const pts = Array.from({ length: 30 }, (_, i) => ({ x: 300 + i * 6, y: 300 + Math.sin((i + seed) / 3) * 60,
    color: '#7c5cff', size: 8, t: i * 30, start: i === 0 }));
  const r = await fetch('/api/skribls', { method: 'POST', credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': decodeURIComponent(tok) },
    body: JSON.stringify(Object.assign({ title, visibility: vis, version: 2, schemaVersion: 2, playbackMode: 'replay',
      canvasSize: { cssWidth: 816, cssHeight: 612 }, frames: [{ strokes: pts, strokeGroups: [pts.length] }] },
      card ? { thumbnail: (() => { const c = document.createElement('canvas'); c.width = 1200; c.height = 630;
        const g = c.getContext('2d'); g.fillStyle = '#7c5cff'; g.fillRect(0, 0, 1200, 630); return c.toDataURL('image/png'); })() } : {})) });
  const j = await r.json().catch(() => ({})); return [r.status, j.id || null]; }"""
CARDS = "() => [...document.querySelectorAll('.post-card')].map(c => c.getAttribute('data-handle'))"
OPEN = "(id) => document.getElementById(id).classList.contains('is-open')"
ACTS = "(s) => [...document.querySelectorAll(s + ' .post-act')].filter(b => !b.hidden).map(b => (b.querySelector('.mu-words b') || b).textContent.trim())"
REASONS = "(s) => [...document.querySelectorAll(s + ' input[name=reason]')].map(i => [i.value, i.closest('label').textContent.trim()])"
PERSON_REASONS = [["fake", "Spam or a fake account"], ["abuse", "Abusive or hateful"],
                  ["impersonation", "Pretending to be someone"], ["under13", "Under 13"],
                  ["child_safety", "A child’s safety"], ["other", "Something else"]]
POST_REASONS = [["spam", "Spam or misleading"], ["abuse", "Abusive or hateful"],
                ["copyright", "Copies someone else’s work"], ["child_safety", "A child’s safety"],
                ["other", "Something else"]]
THANKS = "Thanks. The people who run this site will look at it."


def pad(who, title, vis="public", seed=0, card=False):
    """A drawing posted from the Pad on its own page (not a post), as `who`;
    with a share card (a real picture) when `card`."""
    who.pg.goto(BASE + "/")
    return who.pg.evaluate(PAD, [title, vis, seed, card])


def skribl_report(b, public_id, reason, note=None):
    """A report sent the way a signed-out visitor sends one from a Gallery
    card of Skribl's (its own /gallery's: the site's first visit held them
    until Nov 14, a profile's skribls until the map's step 4) or a drawing's
    link page: through Skribl's own report route, into Skribl's queue (not
    the site's). Its HTTP status."""
    ctx, pg = browser_as(b, None)
    try:
        pg.goto(BASE + "/gallery")
        pg.wait_for_timeout(500)
        return pg.evaluate("""async ([id, reason, note]) => { await fetch('/api/skribls?limit=1', { credentials: 'same-origin' });
          const tok = decodeURIComponent((document.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || '');
          const r = await fetch('/api/skribls/' + id + '/report', { method: 'POST', credentials: 'same-origin',
            headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': tok },
            body: JSON.stringify(note ? { reason, note } : { reason }) }); return r.status; }""", [public_id, reason, note])
    finally:
        close_ctx(ctx, pg)


def home(pg):
    pg.goto(BASE + "/")
    pg.wait_for_timeout(600)
    return pg.evaluate(CARDS)


def gallery_of(c, sort="new", key="handle"):
    """The Gallery of everyone (Explore) walked to its end with Load more, as
    `c` (a Client) sees it: each tile's maker's handle, or its post (key
    "post"; a drawing shown outside a post by its skribl, since the Gallery is
    every skribl, Nov 14), in order."""
    out, nxt = [], None
    for _ in range(40):
        _, text = c._req("GET", "/explore/more?sort=" + sort + ("&before=" + urllib.parse.quote(nxt) if nxt else ""))
        try:
            j = json.loads(text)
        except ValueError:
            break
        for pid, h in re.findall(r'<a class="gal-tile" href="/[pb]/([^"]+)"[^>]*data-handle="([^"]+)"', j.get("html", "")):
            out.append(h if key == "handle" else pid)
        nxt = j.get("next")
        if not nxt:
            break
    return out


def on_home(pg, post):
    """Whether one post's card is on this person's Home (by its id: a
    person's other posts are not this one)."""
    pg.goto(BASE + "/")
    pg.wait_for_timeout(600)
    return pg.evaluate("(id) => !!document.querySelector('.post-card[data-post=\"' + id + '\"]')", post)


def pid_of(handle):
    got = db("select id, public_id from social_people where handle_key = ?", (handle.lower(),))
    return got[0] if got else (None, None)


def status(pg, path):
    r = pg.goto(BASE + path)
    pg.wait_for_timeout(300)
    return r.status if r else None


def card_of(pg, path):
    """What a drawing's card route gives this person: its picture, or the
    blank canvas it falls back to (it never 404s), by where it lands."""
    r = pg.goto(BASE + path)
    pg.wait_for_timeout(200)
    return "blank" if pg.url.endswith("poster-blank.svg") else ("picture" if r and r.status == 200 else r and r.status)


def api(pg, path):
    """A GET from inside the page, as its person: (status, json or None)."""
    return pg.evaluate("""async (u) => { const r = await fetch(u, { credentials: 'same-origin' });
      let j = null; try { j = await r.json(); } catch (e) {} return [r.status, j]; }""", path)


with sync_playwright() as p:
    b = p.chromium.launch()

    # ------------------------------------------------------------------ 0
    if part(0, "the phone's own stopwatch on Running Blooby: tap to painted, by page, totals only (first, before any tap)"):
        # THE COUNTING, by itself (social/running.py): what is a count, and what the page is told of them.
        import importlib
        if str(Path(__file__).resolve().parents[1]) not in sys.path:
            sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        running = importlib.import_module("social.running")
        t0 = 1000000.0
        running.PHONE.clear()
        nan, inf = float("nan"), float("inf")
        refused = [running.note_phone(*x, now=t0) for x in (
            ("home", "soon", 1, 2), ("home", None, 1, 2), ("home", -1, 10, 20), ("home", 0, 30, 20), ("home", 0, 0, 0),
            ("home", 0, 10, 60001), ("home", 15001, 10, 20), ("home", nan, 1, 2), ("home", 0, inf, inf))]
        kept = [running.note_phone("home", 100, 210, 700, now=t0 - 30), running.note_phone("post", 160, 320, 960, now=t0 - 20),
                running.note_phone("home", 120, 260, 880, now=t0 - 10), running.note_phone("nowhere/@mira", 0, 90, 400, now=t0 - 5),
                running.note_phone("home", 300, 500, 5000, now=t0 - 3700)]      # over an hour old: not read
        told = running.phone(now=t0) or {}
        told = {k: (round(v, 3) if isinstance(v, float) else [(a, round(m, 3), n) for a, m, n in v] if isinstance(v, list) else v)
                for k, v in told.items()}
        want = {"n": 4, "mid": 1.0, "slow": 1.12, "lead": 0.12, "trip": 0.26, "draw": 0.62,
                "pages": [("home", 1.0, 2), ("other", 0.4, 1), ("post", 1.12, 1)]}
        gone = running.phone(now=t0 + 3601)
        running.PHONE.clear()
        check("a count is three numbers in their bounds and the kind of a page, or it is not kept; the page is told the last hour's:"
              " how many, the middle and the slowest from tap to painted, where the middle's time went, and each kind's own middle,"
              " a kind it does not know as other pages",
              refused == [False] * 9 and kept == [True] * 5 and told == want and gone is None,
              f"refused {refused}; kept {kept}; told {told}; an hour and a second later {gone}")

        # THE PAD AND FLIP ARE KINDS OF THEIR OWN, and the row names four kinds at the most: the most tapped, with the
        # slowest always among them (the Pad is tapped less than Home, and it is the one to chase).
        for k, times, s_ in (("home", 3, 700), ("post", 3, 900), ("explore", 2, 800), ("you", 2, 850), ("pad", 1, 5200), ("flip", 1, 4100)):
            for _ in range(times):
                running.note_phone(k, 100, 200, s_, now=t0 - 10)
        six = [(a, round(m, 3), n) for a, m, n in (running.phone(now=t0) or {}).get("pages", [])]
        running.PHONE.clear()
        for k, times, s_ in (("home", 3, 700), ("pad", 2, 5200), ("post", 2, 900), ("explore", 1, 800), ("you", 1, 850)):
            for _ in range(times):
                running.note_phone(k, 100, 200, s_, now=t0 - 10)
        five = [(a, round(m, 3), n) for a, m, n in (running.phone(now=t0) or {}).get("pages", [])]
        running.PHONE.clear()
        check("the Pad and Flip are kinds of their own, in Running Blooby's own words for them; and of the kinds tapped it names four"
              " at the most, the most tapped first, with the slowest always among them: the last of the four where it would not"
              " have been, and where it already is, nothing moves",
              six == [("home", 0.8, 3), ("post", 1.0, 3), ("explore", 0.9, 2), ("pad", 5.3, 1)]
              and five == [("home", 0.8, 3), ("pad", 5.3, 2), ("post", 1.0, 2), ("explore", 0.9, 1)]
              and running.PAGES.get("pad") == "the Pad" and running.PAGES.get("flip") == "Flip",
              f"six kinds tapped: {six}; five, the slowest second: {five}; its words {running.PAGES.get('pad')!r}, {running.PAGES.get('flip')!r}")

        mira = admin(b)
        pg = mira.pg
        HEALTH = """() => [...document.querySelectorAll('[aria-labelledby=runHealth] .key')].map(r =>
            [r.querySelector('.key-name').textContent.trim(), r.querySelector('.key-meta').textContent.trim().replace(/\\s+/g, ' ')])"""
        pg.goto(BASE + "/running")
        pg.wait_for_timeout(400)
        empty = pg.evaluate(HEALTH)
        check("Running Blooby, before any tap: under how quickly pages answer, one quiet row says no taps were timed, what is kept"
              " and for how long, and that nothing of who tapped is",
              len(empty) == 3 and empty[2] == ["No taps timed in the last hour",
                                              "A phone’s own count, from a tap to its page showing, is kept for an hour, and nothing of who tapped."],
              f"{empty}")

        # WHAT TAKES UP THE ROOM (the owner, Jan 1, of a card that had only its total: "How can I tell what takes up most of the room?").
        ROOM = """() => { const c = document.querySelector('[aria-labelledby=runRoom]'), box = (e) => e.getBoundingClientRect();
          return { total: c.querySelector('.key-name').textContent, over: document.documentElement.scrollWidth - innerWidth,
                   rows: [...c.querySelectorAll('.room li')].map((li) => { const t = li.querySelector('i'), f = parseFloat(getComputedStyle(t, '::before').width);
                     return { what: li.querySelector('b').textContent, mb: li.querySelector('span').textContent, share: f / box(t).width, px: f,
                              said: parseFloat(t.style.getPropertyValue('--w')), apart: box(li.querySelector('span')).left - box(li.querySelector('b')).right,
                              left: box(t).left - box(li).left }; }) }; }"""
        rooms = pg.evaluate(ROOM)
        rs = rooms["rows"]
        shares = [r["said"] for r in rs]
        check("Running Blooby says what takes up the room under how much there is: each kind of thing, the most of it first and"
              " everything else last, all of it the whole, each with how much and a bar that is its share",
              len(rs) >= 2 and rs[-1]["what"] == "Everything else" and shares[:-1] == sorted(shares[:-1], reverse=True)
              and abs(sum(shares) - 100) < 0.6 and all(re.match(r"^\d+(\.\d)? MB$", r["mb"]) for r in rs)
              and any("rawings" in r["what"] for r in rs) and all(r["px"] <= 4.5 or abs(100 * r["share"] - r["said"]) < 0.6 for r in rs)
              and rooms["over"] <= 0 and all(r["apart"] >= 8 and abs(r["left"]) < 0.6 for r in rs), json.dumps(rooms))

        # THREE COUNTS, as a phone's page sends them.
        c = mira.client()
        c.get("/")
        three = [c.post_json("/pace", {"page": k, "lead": a, "first": f_, "shown": s_})[0]
                 for k, a, f_, s_ in (("home", 100, 210, 700), ("post", 160, 320, 960), ("home", 120, 260, 880))]
        pg.goto(BASE + "/running")
        pg.wait_for_timeout(400)
        said = pg.evaluate(HEALTH)
        check("...and with three taps counted it says what a phone shows: the middle from tap to painted, the kinds of page tapped"
              " most with their own, the slowest and how many; and in a row of its own where that time goes",
              three == [204] * 3 and len(said) == 4
              and said[2] == ["On a phone, a tap shows its page in about 1.0 s",
                              "Home 1.0 s · a post 1.1 s. The slowest took 1.1 s, of 3 taps in the last hour."]
              and said[3] == ["Where that time goes",
                              "0.1 s before the page is asked for, 0.3 s until it starts to arrive, 0.6 s for the phone to draw it."],
              f"sent {three}; {said[2:]}")

        # A REAL TAP, on a touch phone: Home's bar to the Gallery. The page it opens counts it once, when it is idle.
        sent, answers = [], []
        pg.on("request", lambda r: sent.append((r.method, r.post_data)) if urllib.parse.urlparse(r.url).path == "/pace" else None)
        pg.on("response", lambda r: answers.append(r.status) if urllib.parse.urlparse(r.url).path == "/pace" else None)

        def counted(act, most=7000):
            """How many counts `act` sends within `most` ms of it (a page counts once it is idle, four seconds at the most)."""
            del sent[:]
            del answers[:]
            act()
            pg.wait_for_load_state("load")
            pg.wait_for_timeout(most)
            return list(sent)

        pg.goto(BASE + "/")
        pg.wait_for_timeout(600)
        word = pg.evaluate("() => { const m = document.querySelector('meta[name=social-pace]'); return m ? [m.content, m.dataset.page] : null; }")
        coarse = pg.evaluate("() => matchMedia('(pointer: coarse)').matches")

        del sent[:]
        del answers[:]
        with pg.expect_navigation(wait_until="load", timeout=20000):
            pg.click("nav.nav a.tab[href$='/explore']")
        deadline = time.time() + 9
        while not answers and time.time() < deadline:
            pg.wait_for_timeout(200)
        pg.wait_for_timeout(600)          # and no second one
        got = list(sent)
        took = list(answers)
        # ...and its tap is spent: the same address typed straight after is no tap.
        same = counted(lambda: pg.goto(BASE + "/explore"), most=5500)
        body = {}
        try:
            body = json.loads(got[0][1]) if got else {}
        except (TypeError, ValueError):
            body = {}
        check("a tap on a touch phone is counted by the page it opens, once, when the phone is idle: the kind of page (the Gallery's"
              " own word for itself), and three numbers, from the tap until the page was asked for, until its first byte, until it"
              " was painted; nothing else is sent, and the site takes it",
              coarse and word == ["/pace", "home"] and len(got) == 1 and got[0][0] == "POST" and sorted(body) == ["first", "lead", "page", "shown"]
              and body.get("page") == "explore" and 0 <= body.get("lead", -1) <= 5000
              and 0 <= body.get("first", -1) <= body.get("shown", -1) <= 30000 and body.get("shown", 0) > 0 and took == [204]
              and same == [],
              f"a finger's screen {coarse}; Home's word {word}; sent {got}; answered {took}; the same address typed after it {same}")
        pg.goto(BASE + "/running")
        pg.wait_for_timeout(400)
        after = pg.evaluate(HEALTH)
        check("...and Running Blooby counts it with the rest: four taps, the Gallery among the kinds",
              len(after) == 4 and after[2][1].endswith("of 4 taps in the last hour.") and "the Gallery " in after[2][1],
              f"{after[2:]}")

        # WHAT IS NOT COUNTED: an address typed, a page reloaded (even with a tap just made on it that went
        # nowhere: Home's own tab, on Home), Back; and a desk.
        pg.goto(BASE + "/")
        pg.wait_for_timeout(600)
        typed = counted(lambda: pg.goto(BASE + "/explore"), most=5500)
        pg.goto(BASE + "/")
        pg.wait_for_timeout(600)
        pg.click("nav.nav a.tab[data-tab-home]")
        pg.wait_for_timeout(300)
        again = counted(lambda: pg.reload(), most=5500)
        # ...nor is that tap another page's: an address typed straight after it is no tap either.
        pg.click("nav.nav a.tab[data-tab-home]")
        pg.wait_for_timeout(300)
        elsewhere = counted(lambda: pg.goto(BASE + "/explore"), most=5500)
        pg.goto(BASE + "/explore")
        pg.wait_for_timeout(400)
        back = counted(lambda: pg.go_back(), most=5500)
        dctx, dpg = browser_as(b, mira, screen="desk")
        desk_sent = []
        dpg.on("request", lambda r: desk_sent.append(r.method) if urllib.parse.urlparse(r.url).path == "/pace" else None)
        dpg.goto(BASE + "/")
        dpg.wait_for_timeout(600)
        with dpg.expect_navigation(wait_until="load", timeout=20000):
            dpg.click("nav.nav a.tab[href$='/explore']")
        dpg.wait_for_timeout(5500)
        close_ctx(dctx, dpg)
        check("never counted: an address typed, a page reloaded, a page come back to, a page that some other page's tap did not"
              " open; nor anything on a desk, where no finger taps",
              typed == [] and again == [] and elsewhere == [] and back == [] and desk_sent == [],
              f"typed {typed}; reloaded {again}; after a tap that went nowhere {elsewhere}; Back {back}; a desk {desk_sent}")

        # A BROWSER THAT HAS NOT BEEN TOLD YET WHEN IT PAINTED (it is told a moment after, and a page can be up and
        # idle first: one run in two here): the page waits to be told, and counts then.
        lctx, lpg = browser_as(b, mira, screen="phone")
        lctx.add_init_script("""(() => { const real = performance.getEntriesByName.bind(performance);
            performance.getEntriesByName = (n, ...rest) => n === 'first-contentful-paint' ? [] : real(n, ...rest); })()""")
        late_sent = []
        lpg.on("request", lambda r: late_sent.append(r.post_data) if urllib.parse.urlparse(r.url).path == "/pace" else None)
        lpg.goto(BASE + "/")
        lpg.wait_for_timeout(600)
        with lpg.expect_navigation(wait_until="load", timeout=20000):
            lpg.click("nav.nav a.tab[href$='/explore']")
        deadline = time.time() + 9
        while not late_sent and time.time() < deadline:
            lpg.wait_for_timeout(200)
        close_ctx(lctx, lpg)
        check("a page asked when it was painted before the browser has been told waits to be told, and counts then, once",
              len(late_sent) == 1 and '"page":"explore"' in (late_sent[0] or ""), f"{late_sent}")

        # THE PAD AND FLIP, OPENED OVER A PAGE (social.js padOver). No page is opened, so the page that is left counts
        # the tap, to the editor's own ready, as the kind `pad` or `flip`. A new editor alone: one already in the frame
        # comes up at once, and that is no wait. Never if the page was out of sight in the wait; never on a desk.
        OPEN_MAKE = "() => [...document.querySelectorAll('[data-make]')].find(m => m.getClientRects().length).click()"
        SHEET_UP = "() => document.getElementById('composeSheet').classList.contains('is-open')"
        ED_UP = ("() => { const w = [...document.querySelectorAll('.facepad')].find(e => !e.hidden);"
                 " return !!w && w.classList.contains('is-ready') && w.classList.contains('is-open'); }")
        ED_GONE = "() => ![...document.querySelectorAll('.facepad')].some(e => !e.hidden)"
        FRAME_OWN = """() => { const f = [...document.querySelectorAll('.facepad')].find(e => !e.hidden).querySelector('.facepad-frame');
            const p = f.contentWindow.performance, n = p.getEntriesByType('navigation')[0];
            return { src: f.src, first: Math.round(n.responseStart), now: Math.round(p.now()), type: n.type }; }"""
        BLINK = """() => { Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' });
            document.dispatchEvent(new Event('visibilitychange'));
            delete document.visibilityState;
            document.dispatchEvent(new Event('visibilitychange'));
            return document.visibilityState; }"""

        def over(page, which, between=None):
            """Make's Draw or Flip on `page`: back once that editor is up and has said it is ready."""
            if not page.evaluate(SHEET_UP):
                page.evaluate(OPEN_MAKE)
                page.wait_for_function(SHEET_UP, timeout=8000)
                page.wait_for_timeout(500)
            page.click(f"#composeSheet [data-compose-open={which}]")
            said = between() if between else None
            page.wait_for_function(ED_UP, timeout=60000)
            return said

        def away(page):
            """The editor's own ×: put away with nothing drawn."""
            src = page.evaluate(FRAME_OWN)["src"]
            fr = next(f for f in page.frames if f.url == src)
            fr.click("#composeCloseBtn")
            page.wait_for_function(ED_GONE, timeout=8000)
            page.wait_for_timeout(300)

        def heard(page, most=4000):
            """The counts sent so far, once one has been answered or `most` ms have gone, and half a second more."""
            deadline = time.time() + most / 1000.0
            while not answers and time.time() < deadline:
                page.wait_for_timeout(100)
            page.wait_for_timeout(500)
            return list(sent), list(answers)

        def body_of(rows):
            try:
                return json.loads(rows[0][1]) if rows else {}
            except (TypeError, ValueError):
                return {}

        pg.goto(BASE + "/")
        pg.wait_for_timeout(600)
        del sent[:]
        del answers[:]
        over(pg, "pad")
        pad_sent, pad_took = heard(pg)
        pad_body, pad_own = body_of(pad_sent), pg.evaluate(FRAME_OWN)
        away(pg)
        del sent[:]
        del answers[:]
        over(pg, "pad")                     # the same editor, already in the frame: up at once
        pg.wait_for_timeout(2500)
        pad_again = list(sent)
        away(pg)
        check("the Pad opened over a page on a touch phone is counted by that page, once, as the editor says it is ready: the kind"
              " is `pad`, with three numbers, from the tap until the editor was asked for, until its first byte (the frame's own"
              " record of its open), until it was ready; nothing else is sent, and the site takes it. Opened again from the same"
              " page it is there at once, and that is no count",
              len(pad_sent) == 1 and pad_sent[0][0] == "POST" and sorted(pad_body) == ["first", "lead", "page", "shown"]
              and pad_body.get("page") == "pad" and 0 <= pad_body.get("lead", -1) <= 3000 and pad_own["type"] == "navigate"
              and pad_body.get("first") == pad_own["first"] and pad_own["first"] < pad_body.get("shown", -1) <= pad_own["now"]
              and pad_took == [204] and pad_again == [],
              f"sent {pad_sent}; answered {pad_took}; the frame's own record {pad_own}; opened again {pad_again}")

        del sent[:]
        del answers[:]
        over(pg, "flip")
        flip_sent, flip_took = heard(pg)
        flip_body, flip_own = body_of(flip_sent), pg.evaluate(FRAME_OWN)
        away(pg)
        check("...and Flip, opened over the same page, is a count of its own kind, `flip`, from its own frame's record",
              len(flip_sent) == 1 and flip_body.get("page") == "flip" and 0 <= flip_body.get("lead", -1) <= 3000
              and flip_body.get("first") == flip_own["first"] and flip_own["first"] < flip_body.get("shown", -1) <= flip_own["now"]
              and flip_took == [204] and flip_own["src"] != pad_own["src"],
              f"sent {flip_sent}; answered {flip_took}; the frame's own record {flip_own}")

        pg.goto(BASE + "/running")
        pg.wait_for_timeout(400)
        with_eds = pg.evaluate(HEALTH)
        check("...and Running Blooby names them with the pages, in its own words, among the kinds a tap opened",
              len(with_eds) == 4 and with_eds[2][1].endswith("of 7 taps in the last hour.") and "the Pad " in with_eds[2][1]
              and "Flip " in with_eds[2][1],
              f"{with_eds[2:]}")

        # NOT COUNTED: a page that went out of sight while the editor was coming (a phone locked, another app);
        # and a desk, where no finger taps.
        pg.goto(BASE + "/explore")
        pg.wait_for_timeout(600)
        del sent[:]
        del answers[:]
        seen_again = over(pg, "pad", between=lambda: pg.evaluate(BLINK))
        pg.wait_for_timeout(2500)
        unseen_sent, unseen_own = list(sent), pg.evaluate(FRAME_OWN)
        away(pg)
        dctx, dpg = browser_as(b, mira, screen="desk")
        desk_eds = []
        dpg.on("request", lambda r: desk_eds.append(r.method) if urllib.parse.urlparse(r.url).path == "/pace" else None)
        dpg.goto(BASE + "/")
        dpg.wait_for_timeout(600)
        over(dpg, "pad")
        dpg.wait_for_timeout(2500)
        desk_up = dpg.evaluate(ED_UP)
        close_ctx(dctx, dpg)
        check("never counted: an editor that came while the page was out of sight for a moment (it is a new editor, on a page that"
              " had none, and in sight again by the time it is ready); nor one opened on a desk",
              unseen_sent == [] and seen_again == "visible" and unseen_own["type"] == "navigate" and desk_eds == [] and desk_up,
              f"out of sight for a moment: sent {unseen_sent}, in sight again {seen_again!r}, its frame {unseen_own};"
              f" a desk: sent {desk_eds}, its editor up {desk_up}")

        # THE ADDRESS takes a count as the site takes any change, and only a count.
        ok_st = c.post_json("/pace", {"page": "home", "lead": 100, "first": 210, "shown": 700})[0]
        no_token = c.post_json("/pace", {"page": "home", "lead": 100, "first": 210, "shown": 700}, token=False)[0]
        other = Client(cookies=mira.ctx.cookies(BASE), xff=mira.xff, origin="https://elsewhere.example")
        other.token = c.token
        foreign = other.post_json("/pace", {"page": "home", "lead": 100, "first": 210, "shown": 700})[0]
        late_first = c.post_json("/pace", {"page": "home", "lead": 0, "first": 900, "shown": 700})[0]
        not_a_count = c.post_json("/pace", None, raw=b"tap")[0]
        too_long = c.post_json("/pace", None, raw=b'{"page":"' + b"x" * 600 + b'","lead":1,"first":2,"shown":3}')[0]
        reads = c.get("/pace")[0]
        check("the address takes a count only as the site takes any change (this browser's token, from the site's own page), and only"
              " a count: one is taken (204); with no token, or from another site's page, refused (403); a first byte after the paint,"
              " a body that is no count, or one past 512 bytes, 400; and it is nothing to read",
              ok_st == 204 and no_token == 403 and foreign == 403 and late_first == 400 and not_a_count == 400 and too_long == 400
              and reads in (404, 405),
              f"a count {ok_st}; no token {no_token}; another site's {foreign}; first after shown {late_first}; not a count {not_a_count};"
              f" too long {too_long}; a GET {reads}")
        # A FLOOD FILLS NOTHING: six hundred a minute at the most, whoever sends them, and no table is written.
        # THE RULE IS A MINUTE'S, AND THE MINUTE MOVES (main red after #1532, and not of it: "the first 429 at 593 of
        # 640; before it [204], after [204, 429]"). The counts this section sent before the flood are in the same
        # minute's room, which is why the first refusal comes a little before the six hundredth; and each of them
        # leaves that room as it turns a minute old. This row asked that EVERY count after the first refusal be
        # refused, which holds only while none of the earlier ones turns a minute old before the flood has ended: on a
        # runner slow enough to put the flood a minute after them, a few more were taken, as the limit is built to
        # take them. So the row holds the rule itself: never more than six hundred taken inside a minute, and one
        # taken after the first refusal only in the room an earlier count left.
        rows_before = db("select count(*) from social_rate_events")[0][0]
        flood, sent_at = [], []
        for _ in range(640):
            sent_at.append(time.monotonic())
            flood.append(c.post_json("/pace", {"page": "home", "lead": 1, "first": 2, "shown": 3})[0])
        rows_after = db("select count(*) from social_rate_events")[0][0]
        first_no = flood.index(429) if 429 in flood else None
        took = [at for at, st in zip(sent_at, flood) if st == 204]
        # A count is taken as its answer is made, a moment after it was sent: so 601 taken, the first and the last
        # sent under a minute apart, is more than six hundred in a minute whichever way the moments fell.
        crowded = [i for i in range(600, len(took)) if took[i] - took[i - 600] < 59.0]
        late = flood[first_no:].count(204) if first_no is not None else 0
        lasted = sent_at[-1] - sent_at[0]
        check("a flood fills nothing: no more than six hundred counts are taken in any minute, whoever sends them. The first told"
              " to wait (429) comes by the six hundred and first, every count before it having been taken; after it one is taken"
              " only in the room left by a count from before the flood as that turns a minute old, so no more of them than"
              " there were; and nothing is written to the site's tables for any of them",
              first_no is not None and 500 <= first_no <= 600 and set(flood) == {204, 429} and set(flood[:first_no]) == {204}
              and not crowded and (late <= 600 - first_no or lasted >= 59.0) and rows_after == rows_before,
              f"the first 429 at {first_no} of 640, in {lasted:.1f} s; answers {sorted(set(flood))}; taken after the first refusal {late}"
              f" (the room earlier counts could leave: {600 - (first_no or 0)}); 601 taken inside a minute {len(crowded)} times;"
              f" rate rows {rows_before} -> {rows_after}")

        st, text = Client().get("/privacy")
        check("Privacy says so, in plain words: what the phone tells, the kind of page and never which, never who, and how long it is kept",
              st == 200 and "your phone tells us how long a page took to show after you tapped, and what kind of page it was, like Home"
              " or a post: never which one, and never that it was you. Each count is kept for an hour." in text, f"{st}")

    # ------------------------------------------------------------------ 1
    if part(1, "report somebody: a profile's ⋯, a person's own reasons, into the site's queue"):
        mira = someone(b, "mira", "Mira Okafor")
        juno = someone(b, "juno", "Juno Park")
        pg = mira.pg
        pg.goto(BASE + "/@mira")
        pg.wait_for_timeout(600)
        own_more = pg.evaluate("() => !!document.querySelector('[data-person-menu]')")
        pg.goto(BASE + "/@juno")
        pg.wait_for_function("() => !!window.SocialSafety", timeout=15000)
        pg.click("[data-person-menu]")
        pg.wait_for_function(OPEN, arg="personSheet", timeout=10000)
        sheet = pg.evaluate(ACTS, "#personSheet")
        pg.click("#personSheet [data-safety=report-person]")
        pg.wait_for_function(OPEN, arg="personReportSheet", timeout=10000)
        title = pg.evaluate("() => document.getElementById('personReportTitle').textContent")
        reasons = pg.evaluate(REASONS, "#personReportSheet")
        # NOTHING IS PICKED FOR THEM (the Bluesky diagnostic, Nov 28): a quick
        # Send used to file the first reason; it says what is missing.
        first = pg.evaluate("() => (document.querySelector('#personReportSheet input[name=reason]:checked') || {}).value || null")
        pg.click("#personReportSheet [data-safety-send]")
        pg.wait_for_timeout(500)
        unpicked = pg.evaluate("() => document.querySelector('#personReportSheet [data-safety-say]').textContent")
        unpicked_rows = db("select count(*) from social_reports where kind = 'person'")[0][0]
        pg.check("#personReportSheet input[value=impersonation]")
        pg.fill("#personReportNote", "Says she is me")
        # A script's click: had the empty Send gone through, its button would
        # be hidden now, and the rows below say so rather than a click waiting.
        pg.evaluate("() => document.querySelector('#personReportSheet [data-safety-send]').click()")
        pg.wait_for_function("() => { const t = (document.querySelector('#personReportSheet [data-safety-say]') || {}).textContent || '';"
                             " return t.length > 12 && t !== 'Pick a reason first.' && t !== 'Sending…'; }", timeout=10000)
        said = pg.evaluate("() => document.querySelector('#personReportSheet [data-safety-say]').textContent")
        done = pg.evaluate("() => document.querySelector('#personReportSheet .post-sheet-acts [data-make-close]').textContent")
        mid, _ = pid_of("mira")
        jid, jpub = pid_of("juno")
        rows = db("select kind, target, about_id, reason, note, reporter_id, state from social_reports where kind = 'person'")
        check("a profile's ⋯ (never on your own) offers Report @them and, signed in, Block @them (after Mute @them,"
              " first: mutes); Report @them rises with a person's own reasons, in order, none picked for them",
              not own_more and sheet == ["Mute @juno", "Report @juno", "Block @juno"] and title == "Report @juno"
              and reasons == PERSON_REASONS and first is None,
              f"own ⋯ {own_more}; sheet {sheet}; title {title!r}; reasons {reasons}; picked {first}")
        check("Send with no reason picked says so (\"Pick a reason first.\") and files nothing",
              unpicked == "Pick a reason first." and unpicked_rows == 0, f"{unpicked!r}; {unpicked_rows} row(s)")
        c = mira.client()
        c.get("/@juno")
        again = c.post_json("/report", {"kind": "person", "target": "juno", "reason": "abuse", "note": None})[0]
        rows2 = db("select count(*) from social_reports where kind = 'person' and target = ?", (jpub,))[0][0]
        check("it lands in the site's queue: about them (their public id), the reason and the note, who sent it,"
              " open; it says thanks; a second report of them by the same person writes nothing more",
              rows == [("person", jpub, jid, "impersonation", "Says she is me", mid, "open")]
              and said == THANKS and done == "Done" and again == 202 and rows2 == 1,
              f"rows {rows}; said {said!r}; button {done!r}; again {again}, {rows2} row(s)")
        nctx, npg = browser_as(b, None)
        npg.goto(BASE + "/@juno")
        npg.wait_for_function("() => !!window.SocialSafety", timeout=15000)
        npg.click("[data-person-menu]")
        npg.wait_for_function(OPEN, arg="personSheet", timeout=10000)
        nsheet = npg.evaluate(ACTS, "#personSheet")
        npg.click("#personSheet [data-safety=report-person]")
        npg.wait_for_function(OPEN, arg="personReportSheet", timeout=10000)
        npg.check("#personReportSheet input[value=fake]")
        npg.click("#personReportSheet [data-safety-send]")
        npg.wait_for_timeout(1200)
        nsaid = npg.evaluate("() => document.querySelector('#personReportSheet [data-safety-say]').textContent")
        close_ctx(nctx, npg)
        anon = db("select reason, reporter_id from social_reports where kind = 'person' and target = ? and reporter_id is null",
                  (jpub,))
        check("signed out, the ⋯ offers Report alone, and the report lands naming nobody as its sender",
              nsheet == ["Report @juno"] and nsaid == THANKS and anon == [("fake", None)],
              f"sheet {nsheet}; said {nsaid!r}; rows {anon}")
        # EVERY REPORT SHEET, AS DRAWN: none starts with a reason ticked (a
        # person's, a post's, a comment's, Skribl's own Gallery's; a letter's
        # template, whose page needs two who follow each other, read as source).
        st1, j1 = make_post(juno, "Section 1, a post to report", seed=11)
        p1 = j1.get("post") if isinstance(j1, dict) else None
        drawn = {}
        for path, sheets in (("/@juno", ("personReportSheet",)),
                             (f"/p/{p1}", ("reportSheet", "commentReportSheet")),
                             ("/gallery", ("reportSheet",))):
            pg.goto(BASE + path)
            pg.wait_for_timeout(400)
            for sid in sheets:
                drawn[(path, sid)] = pg.evaluate(
                    "s => { const e = document.getElementById(s); return e ? [e.querySelectorAll('input[name=reason]').length,"
                    " e.querySelectorAll('input[name=reason][checked], input[name=reason]:checked').length] : null }", sid)
        letter_src = (ROOT / "social/templates/social/letters_with.html").read_text()
        letter_ticked = re.search(r'name="reason"[^>]*(checked)', letter_src)
        check("no report sheet starts with a reason ticked: a person's, a post's, a comment's, Skribl's own Gallery's"
              " (as drawn), and a letter's (its template)",
              bool(p1) and all(v and v[0] >= 4 and v[1] == 0 for v in drawn.values()) and not letter_ticked,
              f"{drawn}; letter ticked {bool(letter_ticked)}")

    # ------------------------------------------------------------------ 2
    if part(2, "report a post or a drawing: the Gallery's reasons and a child's safety, into the site's queue"):
        mira = someone(b, "mira", "Mira Okafor")
        juno = someone(b, "juno", "Juno Park")
        st, j = make_post(juno, "Section 2, a post", seed=21)
        post = j.get("post") if isinstance(j, dict) else None
        st_d, shown = pad(juno, "Section 2, a drawing", "public", 22)
        pg = mira.pg
        pg.goto(BASE + f"/p/{post}")
        pg.wait_for_function("() => !!window.SocialSheet && document.readyState === 'complete'", timeout=15000)
        pg.click("[data-post-menu] >> visible=true")
        pg.wait_for_function(OPEN, arg="postSheet", timeout=10000)
        acts = pg.evaluate(ACTS, "#postSheet")
        pg.click("#postSheet [data-act=report]")
        pg.wait_for_function(OPEN, arg="reportSheet", timeout=10000)
        reasons = pg.evaluate(REASONS, "#reportSheet")
        pg.check("#reportSheet input[value=child_safety]")
        pg.fill("#reportNote", "Not something for here")
        pg.click("#reportSheet [data-report-send]")
        pg.wait_for_function("() => (document.querySelector('#reportSheet [data-report-say]') || {}).textContent.length > 12",
                             timeout=10000)
        said = pg.evaluate("() => document.querySelector('#reportSheet [data-report-say]').textContent")
        jid, _ = pid_of("juno")
        mid, _ = pid_of("mira")
        prow = db("select kind, about_id, reason, note, reporter_id from social_reports where target = ?", (post,))
        pg.goto(BASE + f"/b/{shown}")
        pg.wait_for_function("() => !!window.SocialSheet && document.readyState === 'complete'", timeout=15000)
        pg.click("[data-post-menu] >> visible=true")
        pg.wait_for_function(OPEN, arg="postSheet", timeout=10000)
        pg.click("#postSheet [data-act=report]")
        pg.wait_for_function(OPEN, arg="reportSheet", timeout=10000)
        pg.check("#reportSheet input[value=spam]")
        pg.click("#reportSheet [data-report-send]")
        pg.wait_for_timeout(1200)
        drow = db("select kind, about_id, reason from social_reports where target = ?", (shown,))
        sk_queue = db("select count(*) from skribl_reports")[0][0]
        check("somebody else's post's ⋯ says Bookmark (bookmarks), Copy link, Copy drawing link, Share…, Quiet this post"
              " (quiet), Mute @them"
              " (mutes), Report this post and Block @them;"
              " Report sends the Gallery's reasons and A child's safety, in order, into the site's own queue (the post,"
              " whose it is, the reason, the note, who sent it), and says thanks; Skribl's own queue is not asked",
              st == 200 and acts == ["Bookmark", "Copy link", "Copy drawing link", "Share…", "Quiet this post", "Mute @juno",
                                     "Report this post", "Block @juno"]
              and reasons == POST_REASONS and said == THANKS
              and prow == [("post", jid, "child_safety", "Not something for here", mid)] and sk_queue == 0,
              f"post {st}; sheet {acts}; reasons {reasons}; said {said!r}; row {prow}; Skribl's queue {sk_queue}")
        check("a drawing shown outside a post is reported as a drawing (its skribl's address), from its own page's ⋯",
              st_d == 201 and drow == [("drawing", jid, "spam")], f"drawing {st_d}; row {drow}")

    # ------------------------------------------------------------------ 3
    if part(3, "report guards: the token, the closed sets, the note, your own, gone, a block, the limit"):
        mira = someone(b, "mira", "Mira Okafor")
        juno = someone(b, "juno", "Juno Park")
        st, j = make_post(juno, "Section 3, a post", seed=31)
        post = j.get("post") if isinstance(j, dict) else None
        st2, j2 = make_post(mira, "Section 3, mine", seed=32)
        mine = j2.get("post") if isinstance(j2, dict) else None
        c = mira.client()
        c.get("/")
        base = {"kind": "post", "target": post, "reason": "spam", "note": None}
        ans = {
            "no token": c.post_json("/report", base, token=False)[0],
            "a kind not in the set": c.post_json("/report", dict(base, kind="everything"))[0],
            "a reason not in the set": c.post_json("/report", dict(base, reason="fake"))[0],
            "a person's reason for a post": c.post_json("/report", dict(base, reason="under13"))[0],
            "a note too long": c.post_json("/report", dict(base, note="x" * 301))[1],
            "a hidden character": c.post_json("/report", dict(base, note="hello‮world"))[1],
            "your own post": c.post_json("/report", dict(base, target=mine))[0],
            "yourself": c.post_json("/report", {"kind": "person", "target": "mira", "reason": "fake"})[0],
            "a post not there": c.post_json("/report", dict(base, target="nothinghere"))[0],
            "nobody by that name": c.post_json("/report", {"kind": "person", "target": "nobodyhere", "reason": "fake"})[0],
        }
        n = db("select count(*) from social_reports where target in (?, ?)", (post, mine))[0][0]
        check("a report is refused kindly without the page's token (403), with a kind or reason not in its set (400),"
              " a note too long or with a hidden character (400, each its own words), for your own post or yourself,"
              " or for something not there (404); nothing is written",
              ans == {"no token": 403, "a kind not in the set": 400, "a reason not in the set": 400,
                      "a person's reason for a post": 400, "a note too long": {"error": "note_long"},
                      "a hidden character": {"error": "note_chars"}, "your own post": 404, "yourself": 404,
                      "a post not there": 404, "nobody by that name": 404} and n == 0,
              f"{ans}; rows {n}")
        theo = someone(b, "theo", "Theo Lind")
        tc = theo.client()
        tc.get("/")
        got = [tc.post_json("/report", {"kind": "person", "target": "juno", "reason": "fake"})[0] for _ in range(31)]
        check("reports are limited per person (30 an hour): the 31st is refused kindly (429), the 30 before it taken",
              got[:30] == [202] * 30 and got[30] == 429, f"{got.count(202)} taken, then {got[30:]}")

    # ------------------------------------------------------------------ 4
    if part(4, "block: both ways and quietly, from a profile's ⋯ and from a post's ⋯"):
        ada = someone(b, "ada", "Ada Quist")
        ben = someone(b, "ben", "Ben Reyes")
        st1, j1 = make_post(ada, "Section 4, Ada's post", seed=41)
        ada_post = j1.get("post")
        st2, ada_d = pad(ada, "Section 4, Ada's drawing", "public", 42)
        st3, j3 = make_post(ben, "Section 4, Ben's post", seed=43)
        ben_post = j3.get("post")
        st4, ben_d = pad(ben, "Section 4, Ben's drawing", "public", 44)
        before = (home(ada.pg).count("ben"), home(ben.pg).count("ada"))
        # FOLLOWS: each follows the other before the block.
        aid, _ = pid_of("ada")
        nid, _ = pid_of("ben")
        pair = ("select count(*) from social_follows where (follower_id = ? and followed_id = ?)"
                " or (follower_id = ? and followed_id = ?)")
        for x, y in ((ada, "ben"), (ben, "ada")):
            fc = x.client()
            fc.get(f"/@{y}")
            fc.post_json(f"/@{y}/follow", {"following": True})
        followed = db(pair, (aid, nid, nid, aid))
        pg = ada.pg
        pg.goto(BASE + "/@ben")
        pg.wait_for_function("() => !!window.SocialSafety", timeout=15000)
        pg.click("[data-person-menu]")
        pg.wait_for_function(OPEN, arg="personSheet", timeout=10000)
        pg.click("#personSheet [data-safety=block]")
        pg.wait_for_function(OPEN, arg="blockSheet", timeout=10000)
        ask = pg.evaluate("""() => ({ title: document.getElementById('blockTitle').textContent,
          lede: document.querySelector('#blockSheet .post-lede').textContent,
          go: document.querySelector('#blockSheet [data-safety-block]').textContent })""")
        with pg.expect_navigation(timeout=20000):
            pg.click("#blockSheet [data-safety-block]")
        pg.wait_for_timeout(800)
        prof = pg.evaluate("""() => ({ at: location.pathname, note: (document.querySelector('.prof-blocked') || {}).textContent,
          unblock: !!document.querySelector('form[data-unblock] button'),
          skribls: !!document.querySelector('[data-prof-tabs], [data-prof-panel], .post-card, .gal-tile'),
          more: !!document.querySelector('[data-person-menu]') })""")
        rows = db("select blocker_id, blocked_id from social_blocks")
        aid, _ = pid_of("ada")
        nid, _ = pid_of("ben")
        check("Block @them is asked once, in its own words (both ways, quietly, undone in Settings); then their profile"
              " says you blocked them, with Unblock, and shows nothing they made (no tabs, no card, no tile)",
              ask == {"title": "Block @ben?",
                      "lede": "You won’t see each other’s posts or drawings, and they can’t see your profile. They aren’t"
                              " told. You can unblock them in Settings.", "go": "Block"}
              and prof["at"] == "/@ben"
              and prof["note"] == "You blocked @ben. You won’t see each other’s posts or drawings, and they can’t see your profile."
              and prof["unblock"] and not prof["skribls"] and not prof["more"] and rows == [(aid, nid)],
              f"asked {ask}; profile {prof}; rows {rows}")
        left = db(pair, (aid, nid, nid, aid))
        again = []
        for x, y in ((ada, "ben"), (ben, "ada")):
            fc = x.client()
            fc.get("/")
            again.append(fc.post_json(f"/@{y}/follow", {"following": True})[0])
        check("a block ends a follow between them, both ways (each followed the other; neither does now), and neither"
              " can follow the other while it stands (follows)",
              followed == [(2,)] and left == [(0,)] and again == [404, 404] and db(pair, (aid, nid, nid, aid)) == [(0,)],
              f"before {followed}; after {left}; again {again}")
        after = {"ada's home": home(ada.pg), "ben's home": home(ben.pg)}
        pages = {"ada at ben's post": status(ada.pg, f"/p/{ben_post}"),
                 "ada at ben's drawing": status(ada.pg, f"/b/{ben_d}"),
                 "ben at ada's post": status(ben.pg, f"/p/{ada_post}"),
                 "ben at ada's drawing": status(ben.pg, f"/b/{ada_d}"),
                 "ben at ada's profile": status(ben.pg, "/@ada")}
        nobody = ben.pg.evaluate("() => document.title")
        check("then neither sees the other on Home (before, each sees the other's post there, and not their drawing"
              " shown outside a post: Home is posts only), nor their post's page or drawing's page (gone, as a deleted"
              " one is); to the one blocked, the blocker's profile is nobody's",
              before == (1, 1) and "ben" not in after["ada's home"] and "ada" not in after["ben's home"]
              and pages == {"ada at ben's post": 404, "ada at ben's drawing": 404, "ben at ada's post": 404,
                            "ben at ada's drawing": 404, "ben at ada's profile": 404}
              and nobody.startswith("Nobody here"),
              f"before {before}; after {after}; pages {pages}; title {nobody!r}")
        gal = {"ada": gallery_of(ada.client()), "ben": gallery_of(ben.client()), "ada hot": gallery_of(ada.client(), "hot"),
               "ben hot": gallery_of(ben.client(), "hot"), "signed out": gallery_of(Client())}
        check("...and the Gallery of everyone (Explore) leaves the other out, their posts and their drawings shown"
              " outside a post (every skribl, since Nov 14), both ways, New and Hot alike, in its own reads, while"
              " somebody else sees both",
              "ben" not in gal["ada"] and "ada" not in gal["ben"] and "ben" not in gal["ada hot"]
              and "ada" not in gal["ben hot"] and {"ada", "ben"} <= set(gal["signed out"]),
              json.dumps({k: [v.count("ada"), v.count("ben"), len(v)] for k, v in gal.items()}))
        cyd = someone(b, "cyd", "Cyd Mbeki")
        st5, j5 = make_post(ben, "Section 4, Ben again", seed=45)
        cpg = cyd.pg
        cpg.goto(BASE + "/")
        cpg.wait_for_function("() => !!window.SocialSafety && !!window.SocialSheet", timeout=15000)
        card = f".post-card[data-post='{j5.get('post')}']"
        cpg.click(f"{card} [data-post-menu]")
        cpg.wait_for_function(OPEN, arg="postSheet", timeout=10000)
        cacts = cpg.evaluate(ACTS, "#postSheet")
        cpg.click("#postSheet [data-act=block]")
        cpg.wait_for_function(OPEN, arg="blockSheet", timeout=10000)
        ctitle = cpg.evaluate("() => document.getElementById('blockTitle').textContent")
        with cpg.expect_navigation(timeout=20000):
            cpg.click("#blockSheet [data-safety-block]")
        cpg.wait_for_timeout(800)
        cafter = cpg.evaluate("""() => ({ url: location.pathname + location.search, note: (document.querySelector('.note') || {}).textContent,
          cards: [...document.querySelectorAll('.post-card')].map(c => c.getAttribute('data-handle')) })""")
        check("from a post's ⋯ on Home: Block @them, asked once; then Home says so and holds nothing of theirs",
              cacts == ["Bookmark", "Copy link", "Copy drawing link", "Share…", "Quiet this post", "Mute @ben",
                        "Report this post", "Block @ben"]
              and ctitle == "Block @ben?"
              and cafter["url"] == "/?note=blocked"
              and cafter["note"] == "Blocked. You won’t see each other’s posts or drawings. You can unblock them in Settings."
              and "ben" not in cafter["cards"],
              f"sheet {cacts}; title {ctitle!r}; after {cafter}")

    # ------------------------------------------------------------------ 5
    if part(5, "and on Skribl's own pages: its listings, a drawing's link page, payload and card"):
        ada = someone(b, "ada", "Ada Quist")
        ben = someone(b, "ben", "Ben Reyes")
        aid, apub = pid_of("ada")
        nid, bpub = pid_of("ben")
        if not db("select 1 from social_blocks where blocker_id = ? and blocked_id = ?", (aid, nid)):
            c = ada.client()
            c.get("/@ben")
            c.post_json("/@ben/block", {})
        st, ben_d = pad(ben, "Section 5, Ben's drawing", "public", 51, card=True)
        st2, ada_d = pad(ada, "Section 5, Ada's drawing", "public", 52)
        ada.pg.goto(BASE + "/explore")
        ada.pg.wait_for_timeout(500)
        a_list = [i["id"] for i in (api(ada.pg, "/api/skribls?limit=100")[1] or {}).get("items", [])]
        a_by = (api(ada.pg, f"/api/skribls?limit=100&user_id={bpub}")[1] or {}).get("items", [])
        ben.pg.goto(BASE + "/explore")
        ben.pg.wait_for_timeout(500)
        b_list = [i["id"] for i in (api(ben.pg, "/api/skribls?limit=100")[1] or {}).get("items", [])]
        b_own = [i["id"] for i in (api(ben.pg, f"/api/skribls?limit=100&user_id={bpub}")[1] or {}).get("items", [])]
        links = {"ada: ben's link page": status(ada.pg, f"/s/{ben_d}"),
                 "ada: ben's payload": api(ada.pg, f"/api/skribls/{ben_d}")[0],
                 "ada: ben's card": card_of(ada.pg, f"/s/{ben_d}/poster"),
                 "ben: ada's link page": status(ben.pg, f"/s/{ada_d}"),
                 "ben: ada's payload": api(ben.pg, f"/api/skribls/{ada_d}")[0],
                 "ben: his own": status(ben.pg, f"/s/{ben_d}"),
                 "ben: his own card": card_of(ben.pg, f"/s/{ben_d}/poster")}
        # THE FILTER, NOT ONLY THE POLICY. Skribl's listing gives the policy the
        # last word: a row it refuses is dropped and the page refilled from the
        # rows after it, and the log says once to install a feed filter. So the
        # listing alone reads the same without the filter; the log does not.
        warned = "the listing held posts the visibility policy refuses" in open(LOG).read()
        nctx, npg = browser_as(b, None)
        npg.goto(BASE + "/explore")
        npg.wait_for_timeout(400)
        n_list = [i["id"] for i in (api(npg, "/api/skribls?limit=100")[1] or {}).get("items", [])]
        n_page = status(npg, f"/s/{ben_d}")
        close_ctx(nctx, npg)
        check("on Skribl's own pages too: its listing (/gallery's) and a profile's skribls leave out the other's drawings, both"
              " ways, in the listing's own query (the feed filter: Skribl never has to drop and refill a page); their link"
              " page and payload are not there for them (404) and their card is the blank canvas; the author still has"
              " their own, card and all",
              st == 201 and st2 == 201 and ben_d not in a_list and a_by == [] and ada_d not in b_list and not warned
              and ben_d in b_own
              and links == {"ada: ben's link page": 404, "ada: ben's payload": 404, "ada: ben's card": "blank",
                            "ben: ada's link page": 404, "ben: ada's payload": 404, "ben: his own": 200,
                            "ben: his own card": "picture"},
              f"ada lists ben's {ben_d in a_list}, by ben {len(a_by)}; ben lists ada's {ada_d in b_list}, his own {ben_d in b_own};"
              f" refill warning in the log {warned};"
              f" {links}")
        check("...and for anybody else nothing changes: signed out, both drawings are listed and open",
              ben_d in n_list and ada_d in n_list and n_page == 200, f"listed {ben_d in n_list}/{ada_d in n_list}; page {n_page}")

    # ------------------------------------------------------------------ 6
    if part(6, "unblock: Settings lists who you blocked, each with Unblock; then all is as before"):
        eve = someone(b, "eve", "Eve Sato")
        fay = someone(b, "fay", "Fay Imre")
        gus = someone(b, "gus", "Gus Oyelaran")
        st, j = make_post(fay, "Section 6, Fay's post", seed=61)
        fay_post = j.get("post")
        c = eve.client()
        c.get("/")
        c.post_json("/@fay/block", {})
        time.sleep(0.05)
        c.post_json("/@gus/block", {})
        pg = eve.pg
        pg.goto(BASE + "/you/people")
        pg.wait_for_timeout(600)
        listed = pg.evaluate("() => [...document.querySelectorAll('.blocked-row')].map(r => r.querySelector('.blocked-who').innerText.replace(/\\s+/g, ' ').trim())")
        said = pg.evaluate("() => { const t = document.getElementById('blockedTitle'); return t ? t.nextElementSibling.textContent : null; }")
        with pg.expect_navigation(timeout=15000):
            pg.click(".blocked-row:has-text('@fay') button")
        back = pg.evaluate("() => ({ url: location.pathname + location.search, note: (document.querySelector('.note') || {}).textContent,"
                           " rows: document.querySelectorAll('.blocked-row').length })")
        again = {"eve's home has fay": "fay" in home(eve.pg), "fay at eve": status(fay.pg, "/@eve"),
                 "eve at fay's post": status(eve.pg, f"/p/{fay_post}")}
        check("Settings lists the people you blocked, newest first, each with Unblock, in the mock's words; Unblock comes"
              " back to Settings saying so, and they see each other again",
              listed == ["Gus Oyelaran @gus", "Fay Imre @fay"] and said == "You and they don’t see each other. They aren’t told."
              and back["url"] == "/you/people?note=unblocked"
              and back["note"] == "Unblocked. You’ll see each other’s posts and drawings again." and back["rows"] == 1
              and again == {"eve's home has fay": True, "fay at eve": 200, "eve at fay's post": 200},
              f"listed {listed}; said {said!r}; back {back}; again {again}")
        gc = gus.client()
        gc.get("/")
        lift = gc.post_json("/@eve/unblock", {})
        still = db("select count(*) from social_blocks b join social_people p on p.id = b.blocked_id where p.handle = 'gus'")[0][0]
        gus_at = status(gus.pg, "/@eve")
        # Recorded, never a stop: a block already gone leaves no Unblock to press.
        lifted, stopped = None, None
        try:
            pg.goto(BASE + "/@gus")
            pg.wait_for_function("() => !!document.querySelector('form[data-unblock]')", timeout=10000)
            pg.wait_for_timeout(300)
            pg.click("form[data-unblock] button")
            pg.wait_for_function("() => !document.querySelector('.prof-blocked')", timeout=15000)
        except Exception as exc:  # noqa: BLE001
            stopped = str(exc).splitlines()[0][:80]
        lifted = db("select count(*) from social_blocks b join social_people p on p.id = b.blocked_id where p.handle = 'gus'")[0][0]
        check("only the blocker lifts a block: the one blocked asking changes nothing; on the blocked profile,"
              " Unblock lifts it in place",
              lift[0] == 200 and still == 1 and gus_at == 404 and lifted == 0 and stopped is None,
              f"gus asks {lift}; still {still}; gus at eve {gus_at}; after eve's Unblock {lifted}; stopped {stopped}")

    # ------------------------------------------------------------------ 7
    if part(7, "block guards; deleting an account takes its blocks and leaves the reports that name it"):
        hal = someone(b, "hal", "Hal Brandt")
        ivy = someone(b, "ivy", "Ivy Novak")
        c = hal.client()
        c.get("/")
        nc = Client()
        nc.get("/@ivy")              # a profile carries the page's token for anybody
        ans = {"no token": c.post_json("/@ivy/block", {}, token=False)[0],
               "signed out": nc.post_json("/@ivy/block", {})[0],
               "yourself": c.post_json("/@hal/block", {})[0],
               "nobody by that name": c.post_json("/@nobodyhere/block", {})[0],
               "once": c.post_json("/@ivy/block", {})[0],
               "twice": c.post_json("/@ivy/block", {})[0]}
        hid, _ = pid_of("hal")
        iid, ipub = pid_of("ivy")
        n = db("select count(*) from social_blocks where blocker_id = ?", (hid,))[0][0]
        check("a block is refused without the page's token (403), signed out (401), for yourself or nobody by that"
              " name (404); twice is still one",
              ans == {"no token": 403, "signed out": 401, "yourself": 404, "nobody by that name": 404, "once": 200,
                      "twice": 200} and n == 1, f"{ans}; rows {n}")
        got = [c.post_json("/@ivy/unblock", {})[0] for _ in range(60)]
        # The four tries above that reached the limit (yourself, nobody, once,
        # twice) are counted; the one without a token never got that far.
        check("blocks and unblocks are limited per person (60 an hour, the four tries above among them): the 61st is"
              " refused kindly (429)",
              429 in got and got.index(429) == 56 and set(got[:56]) == {200},
              f"{got.count(200)} taken, first refused at {got.index(429) if 429 in got else None}")
        ivc = ivy.client()
        ivc.get("/")
        # Ivy reports Hal first: once a block stands, he is not hers to report.
        ivc.post_json("/report", {"kind": "person", "target": "hal", "reason": "abuse"})
        ivc.post_json("/@hal/block", {})
        mc = someone(b, "mira", "Mira Okafor").client()
        mc.get("/@ivy")
        mc.post_json("/report", {"kind": "person", "target": "ivy", "reason": "abuse"})
        ivy.pg.goto(BASE + "/you/delete")
        ivy.pg.wait_for_timeout(400)
        ivy.pg.fill("input[name=confirm]", "ivy")
        with ivy.pg.expect_navigation(timeout=15000):
            ivy.pg.click("form button[type=submit].btn-danger, form button[type=submit]")
        blocks = db("select count(*) from social_blocks where blocker_id = ? or blocked_id = ?", (iid, iid))[0][0]
        about = db("select about_id from social_reports where target = ?", (ipub,))
        sent = db("select reporter_id from social_reports where kind = 'person' and reason = 'abuse' and about_id = ?", (hid,))
        check("deleting an account takes its blocks, both ways; a report about them stays, naming nobody, and so does"
              " one they sent",
              blocks == 0 and about == [(None,)] and sent == [(None,)], f"blocks {blocks}; about {about}; sent {sent}")

    # ------------------------------------------------------------------ 8
    if part(8, "Skribl's own report: the Gallery's sheet offers a child's safety, its queue lists those first"):
        joy = someone(b, "joy", "Joy Lindqvist")
        st, d1 = pad(joy, "Section 8, reported for spam", "public", 81)
        st2, d2 = pad(joy, "Section 8, reported for a child's safety", "public", 82)
        # Skribl's Gallery section, its report sheet among its parts: on its
        # own /gallery since the site's first visit became the Gallery's six
        # newest (Nov 14), the last page of the site that held it.
        nctx, npg = browser_as(b, None)
        npg.goto(BASE + "/gallery")
        npg.wait_for_timeout(1200)
        gal = npg.evaluate(REASONS, "#reportSheet")
        rep = npg.evaluate("""async ([a, b2]) => { await fetch('/api/skribls?limit=1', { credentials: 'same-origin' });
          const tok = decodeURIComponent((document.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || '');
          const go = (id, reason) => fetch('/api/skribls/' + id + '/report', { method: 'POST', credentials: 'same-origin',
            headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': tok }, body: JSON.stringify({ reason }) }).then(r => r.status);
          return [await go(a, 'spam'), await go(a, 'abuse'), await go(b2, 'child_safety')]; }""", [d1, d2])
        close_ctx(nctx, npg)
        q = subprocess.run([sys.executable, "-m", "skribl.takedown", "--reports"], cwd=ROOT, env=ENV,
                           capture_output=True, text=True, timeout=120)
        lines = [ln for ln in q.stdout.splitlines() if ln.startswith("  ")]
        order = [ln.split()[0] for ln in lines if ln.strip().split()[0] in (d1, d2)]
        law = [ln for ln in lines if "CHILD'S SAFETY" in ln]
        check("the Gallery section's own report sheet (Skribl's, on its /gallery) offers A child's safety among its reasons; its route takes it; and"
              " the operator's queue lists a child's safety first, before a drawing reported more often, with a word"
              " about the law",
              ["child_safety", "A child's safety"] in gal and rep == [202, 202, 202] and q.returncode == 0
              and order[:2] == [d2, d1] and len(law) == 1 and "NCMEC" in law[0],
              f"reasons {gal}; sent {rep}; queue order {order}; {law}; exit {q.returncode}")

    # ------------------------------------------------------------------ 9
    if part(9, "the new screens: words at 4.5:1, targets 44px, text fields 16px; phone and desk, light and dark"):
        mira = someone(b, "mira", "Mira Okafor")
        juno = someone(b, "juno", "Juno Park")
        kai = someone(b, "kai", "Kai Ferro")
        kc = mira.client()
        kc.get("/")
        kc.post_json("/@kai/block", {})
        seen = {}
        for screen in ("phone", "desk"):
            for scheme in ("light", "dark"):
                cctx, cpg = browser_as(b, mira, screen=screen, scheme=scheme)
                cpg.goto(BASE + "/@juno")
                cpg.wait_for_function("() => !!window.SocialSafety", timeout=15000)
                cpg.click("[data-person-menu]")
                cpg.wait_for_function(OPEN, arg="personSheet", timeout=10000)
                cpg.wait_for_timeout(450)
                seen[(screen, scheme, "person ⋯")] = cpg.evaluate(READ, "#personSheet")
                cpg.click("#personSheet [data-safety=report-person]")
                cpg.wait_for_function(OPEN, arg="personReportSheet", timeout=10000)
                cpg.wait_for_timeout(450)
                seen[(screen, scheme, "report a person")] = cpg.evaluate(READ, "#personReportSheet")
                cpg.keyboard.press("Escape")
                cpg.wait_for_timeout(450)
                cpg.click("[data-person-menu]")
                cpg.wait_for_function(OPEN, arg="personSheet", timeout=10000)
                cpg.click("#personSheet [data-safety=block]")
                cpg.wait_for_function(OPEN, arg="blockSheet", timeout=10000)
                cpg.wait_for_timeout(450)
                seen[(screen, scheme, "block")] = cpg.evaluate(READ, "#blockSheet")
                cpg.goto(BASE + "/@kai")
                cpg.wait_for_timeout(700)
                seen[(screen, scheme, "blocked profile")] = cpg.evaluate(READ, "main")
                cpg.goto(BASE + "/you/people")
                cpg.wait_for_timeout(600)
                cpg.evaluate("() => document.getElementById('blockedTitle').scrollIntoView({ block: 'center' })")
                cpg.wait_for_timeout(300)
                seen[(screen, scheme, "settings")] = cpg.evaluate(READ, "main")
                close_ctx(cctx, cpg)
        low = [(k, v["low"]) for k, v in seen.items() if v["low"]]
        small = [(k, v["small"]) for k, v in seen.items() if v["small"]]
        fields = [(k, v["fields"]) for k, v in seen.items() if v["fields"]]
        lowest = min((v["lowest"], " ".join(k)) for k, v in seen.items())
        floors = all(v["read"] >= 2 for v in seen.values())
        check("every word on a person's ⋯, Report @them, Block @them?, a profile you blocked and Settings' Blocked reads at"
              " 4.5:1 or more on what is painted behind it, every control is 44px or more each way, every text field"
              " 16px: phone and desk, light and dark",
              not low and not small and not fields and floors,
              f"{sum(v['read'] for v in seen.values())} read, the lowest {lowest}; under 4.5: {low[:3]}; small: {small[:3]};"
              f" fields: {fields[:3]}; each {[(' '.join(k), v['read']) for k, v in seen.items()]}")

    # ------------------------------------------------------------------ 10
    if part(10, "your Reports: an admin's, a card per thing, a child's safety first"):
        # THE QUEUE STARTS EMPTY: what earlier sections reported is answered
        # first, the site's and Skribl's, so the page holds this section's
        # cards and Settings counts them (a whole run left seven open).
        con = OWN.connect()
        try:
            con.execute("update social_reports set state = 'kept' where state = 'open'")
            con.execute("update skribl_reports set state = 'closed' where state = 'open'")
            con.commit()
        finally:
            con.close()
        mira = admin(b)
        lee = someone(b, "lee", "Lee Varga")
        ora = someone(b, "ora", "Ora Quinn")
        st, j = make_post(lee, "Section 10, Lee's post", seed=101)
        lee_post = j.get("post")
        st_d, lee_d = pad(lee, "Section 10, Lee's drawing", "public", 102, card=True)
        oc = ora.client()
        oc.get("/")
        # The oldest first: a child's safety must lead the page for its reason,
        # not for being the newest.
        sent = [oc.post_json("/report", {"kind": "drawing", "target": lee_d, "reason": "child_safety"})[0]]
        sent.append(skribl_report(b, lee_d, "spam", "From a Gallery card"))
        nc = Client()
        nc.get(f"/p/{lee_post}")         # a post's page carries the page's token for anybody
        sent.append(nc.post_json("/report", {"kind": "post", "target": lee_post, "reason": "abuse"})[0])
        time.sleep(0.05)
        sent.append(oc.post_json("/report", {"kind": "post", "target": lee_post, "reason": "abuse", "note": "Mean words"})[0])
        time.sleep(0.05)
        sent.append(oc.post_json("/report", {"kind": "person", "target": "lee", "reason": "impersonation"})[0])
        nctx, npg = browser_as(b, None)
        anon = status(npg, "/reports")
        anon_run = status(npg, "/running")
        close_ctx(nctx, npg)
        not_admin = status(ora.pg, "/reports")
        not_admin_run = status(ora.pg, "/running")
        status(ora.pg, "/you")
        ora_panel = ora.pg.evaluate("() => !!document.querySelector('.set-list a[href$=\"/running\"]')")
        pg = mira.pg
        pg.goto(BASE + "/you")
        pg.wait_for_timeout(500)
        # RUNNING BLOOBY (FUTURE.md 6ay, 19; the mock's B, Dec 20): Settings
        # gives an admin one row in the place of Reports' and Invites', and
        # says what needs them there; its page holds both.
        panel = pg.evaluate("() => { const t = document.querySelector('.set-list a[href$=\"/running\"] [data-set-line]'); return t ? t.textContent : null; }")
        old_panels = pg.evaluate("() => !!(document.getElementById('repTitle') || document.getElementById('invTitle'))")
        run_st = status(pg, "/running")
        run_row = pg.evaluate("""() => { const r = document.querySelector('[aria-labelledby=runNeeds] .key'); if (!r) return null;
            const a = r.querySelector('a.btn'); return { name: r.querySelector('.key-name').textContent.trim(),
            go: a && a.textContent.trim(), href: a && new URL(a.href).pathname }; }""")
        # HOW QUICKLY PAGES ANSWER, measured as they are answered (pages this
        # suite asked for already): a figure, never "No pages asked for".
        pace_row = pg.evaluate("""() => [...document.querySelectorAll('[aria-labelledby=runHealth] .key-name')]
            .map(e => e.textContent.trim()).find(t => t.startsWith('Pages') || t.startsWith('No pages')) || null""")
        pg.goto(BASE + "/reports")
        pg.wait_for_timeout(800)
        # What is painted: a blur is a computed filter, a control is one with a box.
        CARD = """c => ({ kind: c.dataset.kind,
          child: c.classList.contains('is-child'), tag: (c.querySelector('.rep-tag') || {}).textContent || null,
          why: [...c.querySelectorAll('.rep-why')].map(e => e.textContent), meta: c.querySelector('.rep-meta').textContent.split(' · ')[0],
          who: c.querySelector('.rep-who').innerText, notes: [...c.querySelectorAll('.rep-note')].map(n => n.innerText),
          by: c.querySelector('.rep-by').innerText,
          veiled: [...c.querySelectorAll('*')].filter(e => getComputedStyle(e).filter.includes('blur')).length,
          words: [...c.querySelectorAll('.rep-words')].filter(e => e.getClientRects().length > 0).map(e => e.textContent),
          link: !!c.querySelector('.rep-open') && c.querySelector('.rep-open').getClientRects().length > 0,
          keep: c.querySelector('form[action$=keep] button').getClientRects().length > 0,
          open: !!c.querySelector('[data-unveil]') && c.querySelector('[data-unveil]').getClientRects().length > 0,
          law: (c.querySelector('.rep-law') || {}).textContent || null })"""
        cards = pg.evaluate(f"() => [...document.querySelectorAll('[data-rep]')].map({CARD})")
        check("Your Reports is an admin's: anybody else, signed in or not, meets the same 404 as a page that is not there;"
              " Settings tells an admin how many wait, in Running Blooby's panel",
              sent == [202] * 5 and anon == 404 and not_admin == 404
              and panel == "3 reports open" and old_panels is False,
              f"sent {sent}; signed out {anon}; not an admin {not_admin}; panel {panel!r}; Reports' or Invites' own panel still: {old_panels}")
        check("Running Blooby is an admin's too: anybody else, signed in or not, meets the 404 and no row in Settings;"
              " its page says the same count first, See taking you to Your Reports",
              run_st == 200 and anon_run == 404 and not_admin_run == 404 and ora_panel is False
              and run_row == {"name": "3 reports open", "go": "See", "href": "/reports"},
              f"admin {run_st}; signed out {anon_run}; not an admin {not_admin_run}, panel {ora_panel}; first row {run_row}")
        check("Running Blooby says how quickly pages answer, from the pages it has answered: a figure in seconds",
              bool(pace_row) and re.fullmatch(r"Pages answer in (under 0\.1 s|about \d+\.\d s)", pace_row) is not None,
              f"{pace_row!r}")
        want0 = {"kind": "drawing", "child": True, "tag": "A child’s safety", "why": ["Spam or misleading"],
                 "meta": "2 reports", "who": "Lee Varga @lee · a drawing", "notes": ["Somebody wrote: From a Gallery card"],
                 "by": "Reported by Ora Quinn, somebody through Skribl's own report", "veiled": 1, "words": ["Hidden until you open it."],
                 "link": False, "keep": False, "open": True}
        LAW = ("Look before anything else. Taking it down hides it at once and keeps a copy; the lawyer will say what"
               " the law asks of you next.")
        c0 = dict(cards[0]) if cards else {}
        law = c0.pop("law", None)
        opened = None
        if cards and cards[0]["open"]:
            pg.click("[data-rep] [data-unveil]")
            pg.wait_for_timeout(300)
            got = pg.evaluate(f"() => ({CARD})(document.querySelector('[data-rep]'))")
            opened = {k: got[k] for k in ("veiled", "words", "link", "keep", "open")}
        check("a card per thing: a child's safety first, ringed, its picture blurred and its words hidden until Open it,"
              " Keep it only once opened, a word about the law; then the newest; each says what and whose, each reason and how many, what"
              " reporters wrote and who they are (seen only here), Skribl's own reports of a drawing on its card",
              c0 == want0 and law == LAW
              and opened == {"veiled": 0, "words": ["“Section 10, Lee's drawing”"], "link": True, "keep": True, "open": False}
              and [(c["kind"], c["why"], c["meta"], c["who"], c["words"], c["notes"], c["by"], c["keep"], c["link"])
                   for c in cards[1:]]
              == [("person", ["Pretending to be someone"], "1 report", "Lee Varga @lee · a profile", [], [],
                   "Reported by Ora Quinn", True, True),
                  ("post", ["Abusive or hateful ×2"], "2 reports", "Lee Varga @lee · a post", ["“Section 10, Lee's post”"],
                   ["Ora Quinn wrote: Mean words"], "Reported by Ora Quinn, somebody signed out", True, True)],
              f"{cards}; law {law!r}; opened {opened}")

    # ------------------------------------------------------------------ 11
    if part(11, "take it down, or keep it: what changes, for whom, and that a copy is kept"):
        mira = admin(b)
        lee = someone(b, "lee", "Lee Varga")
        ora = someone(b, "ora", "Ora Quinn")
        # Art, so that it is on the Gallery (art alone since the art posts plan's step 3) until it is taken down.
        st, j = make_post(lee, "Section 11, Lee's art", seed=111, art=True)
        lee_post = j.get("post")
        lee_sk = db("select skribl_id from social_posts where public_id = ?", (lee_post,))[0][0]
        st_d, lee_d = pad(lee, "Section 11, Lee's drawing", "public", 112, card=True)
        oc = ora.client()
        oc.get("/")
        oc.post_json("/report", {"kind": "post", "target": lee_post, "reason": "abuse"})
        oc.post_json("/report", {"kind": "person", "target": "lee", "reason": "fake"})
        oc.post_json("/report", {"kind": "drawing", "target": lee_d, "reason": "child_safety"})
        on_skribl = [skribl_report(b, lee_sk, "abuse"), skribl_report(b, lee_d, "spam")]
        pg = mira.pg

        def skribl_states(public_id):
            return db("select r.state from skribl_reports r join skribl_posts p on p.id = r.post_id"
                      " where p.public_id = ?", (public_id,))

        def answer(kind, target, how):
            pg.goto(BASE + "/reports")
            pg.wait_for_timeout(500)
            card = f"[data-rep][data-kind='{kind}'][data-target='{target}']"
            if how == "down" and pg.evaluate("(s) => !!document.querySelector(s + ' [data-unveil]')", card):
                pg.click(f"{card} [data-unveil]")
                pg.wait_for_timeout(200)
            with pg.expect_navigation(timeout=15000):
                pg.click(f"{card} form[action$={how if how == 'keep' else 'down'}] button")
            return pg.evaluate("() => (document.querySelector('.note') || {}).textContent")

        lee_pub = pid_of("lee")[1]
        kept = answer("person", lee_pub, "keep")
        kept_rows = db("select state, handled_by_id is not null from social_reports where kind = 'person' and target = ?", (lee_pub,))
        check("Keep it closes a thing's reports, saying who answered and when, and hides nothing",
              kept == "Kept. Its reports are closed." and kept_rows and all(r == ("kept", 1) for r in kept_rows)
              and status(ora.pg, "/@lee") == 200, f"said {kept!r}; rows {kept_rows}")
        before = on_home(ora.pg, lee_post)
        gal_before = lee_post in gallery_of(ora.client(), key="post")
        down = answer("post", lee_post, "down")
        rows = db("select state from social_reports where kind = 'post' and target = ?", (lee_post,))
        seen = {"on ora's home before": before, "on ora's home": on_home(ora.pg, lee_post),
                "ora at the post": status(ora.pg, f"/p/{lee_post}"),
                "ora at its drawing's link": status(ora.pg, f"/s/{lee_sk}"),
                "kept": bool(db("select 1 from social_posts where public_id = ?", (lee_post,))),
                "withheld": db("select visibility from skribl_posts where public_id = ?", (lee_sk,))[0][0],
                "skribl's report": skribl_states(lee_sk)}
        lpg = lee.pg
        lpg.goto(BASE + "/")
        lpg.wait_for_timeout(600)
        lee_home = lpg.evaluate("(id) => { const c = document.querySelector('.post-card[data-post=\"' + id + '\"]'); return c ? (c.querySelector('.post-down') || {}).textContent || '' : null; }", lee_post)
        lpg.goto(BASE + f"/p/{lee_post}")
        lpg.wait_for_timeout(500)
        lee_page = lpg.evaluate("() => (document.querySelector('.post-down') || {}).textContent || ''")
        NOTE = "Taken down: it broke the rules. Only you can see it."
        check("Take it down hides a post from everybody else at once (Home, its page, its drawing's link page), withholds its"
              " drawing in Skribl, keeps a copy, and closes its reports; its maker sees it, on Home and on its page, saying"
              " Taken down: it broke the rules",
              down == "Taken down. It’s hidden for everybody, and a copy is kept." and rows == [("taken_down",)]
              and seen == {"on ora's home before": True, "on ora's home": False, "ora at the post": 404,
                           "ora at its drawing's link": 404, "kept": True, "withheld": "withheld",
                           "skribl's report": [("closed",)]} and lee_home == NOTE and lee_page == NOTE,
              f"said {down!r}; rows {rows}; {seen}; lee's home {lee_home!r}; page {lee_page!r}")
        gal_after = {"ora": lee_post in gallery_of(ora.client(), key="post"),
                     "ora hot": lee_post in gallery_of(ora.client(), "hot", key="post"),
                     "signed out": lee_post in gallery_of(Client(), key="post"),
                     "lee": lee_post in gallery_of(lee.client(), key="post")}
        check("...and it leaves the Gallery of everyone (Explore), for everybody, its maker too (the Gallery is the"
              " site's public wall: they see it, with the note, on Home and its page), New and Hot alike",
              gal_before and gal_after == {"ora": False, "ora hot": False, "signed out": False, "lee": False},
              f"before {gal_before}; after {gal_after}")
        dn = answer("drawing", lee_d, "down")
        sk_rows = skribl_states(lee_d)
        left = pg.evaluate("(ts) => ts.filter(t => document.querySelector('[data-rep][data-target=\"' + t + '\"]'))",
                           [lee_post, lee_d, lee_pub])
        lpg.goto(BASE + f"/b/{lee_d}")
        lpg.wait_for_timeout(500)
        lee_d_page = lpg.evaluate("() => (document.querySelector('.post-down') || {}).textContent || ''")
        check("a drawing reported for a child's safety, opened and taken down, is withheld in Skribl and gone for everybody"
              " else; its maker sees the note on its page; what Skribl's report took (a Gallery card's) is closed with it, and nothing answered"
              " stays on Your Reports",
              dn.startswith("Taken down.") and db("select visibility from skribl_posts where public_id = ?", (lee_d,))[0][0] == "withheld"
              and status(ora.pg, f"/b/{lee_d}") == 404 and lee_d_page == NOTE
              and db("select state from social_reports where target = ?", (lee_d,)) == [("taken_down",)]
              and sk_rows == [("closed",)] and on_skribl == [202, 202] and left == [],
              f"said {dn!r}; Skribl's reports {on_skribl}, now {sk_rows}; still on Your Reports {left};"
              f" page {lee_d_page!r}")
        mc = mira.client()
        mc.get("/reports")
        oc.get("/")
        guard = {"no token": mc._req("POST", "/reports/down", body=None, headers={})[0],
                 "not an admin": oc._req("POST", "/reports/keep", body=None,
                                         headers={"X-Social-CSRF": oc.token or ""})[0]}
        check("its answers need an admin (anybody else: 404) and the page's token (403)",
              guard == {"no token": 403, "not an admin": 404}, f"{guard}")

    # ------------------------------------------------------------------ 12
    if part(12, "a person taken down: nobody to everybody else; they see their own, and share nothing new"):
        mira = admin(b)
        ora = someone(b, "ora", "Ora Quinn")
        zoe = someone(b, "zoe", "Zoe Brand")
        st, j = make_post(zoe, "Section 12, Zoe's post", seed=121)
        zoe_post = j.get("post")
        st_d, zoe_d = pad(zoe, "Section 12, Zoe's drawing", "public", 122)
        z_before = "zoe" in gallery_of(ora.client())
        oc = ora.client()
        oc.get("/")
        oc.post_json("/report", {"kind": "person", "target": "zoe", "reason": "fake"})
        zpub = pid_of("zoe")[1]
        pg = mira.pg
        pg.goto(BASE + "/reports")
        pg.wait_for_timeout(500)
        with pg.expect_navigation(timeout=15000):
            pg.click(f"[data-rep][data-kind='person'][data-target='{zpub}'] form[action$=down] button")
        nctx, npg = browser_as(b, None)
        npg.goto(BASE + "/explore")
        npg.wait_for_timeout(400)
        others = {"ora: profile": status(ora.pg, "/@zoe"), "ora: post": status(ora.pg, f"/p/{zoe_post}"),
                  "ora: drawing": status(ora.pg, f"/b/{zoe_d}"), "ora: home": "zoe" in home(ora.pg),
                  "signed out: listing": zoe_d in [i["id"] for i in (api(npg, "/api/skribls?limit=100")[1] or {}).get("items", [])],
                  "signed out: link page": status(npg, f"/s/{zoe_d}")}
        close_ctx(nctx, npg)
        zpg = zoe.pg
        zpg.goto(BASE + "/@zoe")
        zpg.wait_for_timeout(500)
        own = zpg.evaluate("() => (document.querySelector('.prof-down') || {}).textContent || ''")
        posted = make_post(zoe, "Section 12, after", seed=123)
        words = zpg.evaluate("() => { const w = document.querySelector('[data-word=taken_down]'); return w ? w.textContent : null; }") \
            if zpg.goto(BASE + "/") else None
        check("taken down, a person is nobody to everybody else: their profile, posts and drawings, on the site's pages and"
              " Skribl's, signed in or out",
              others == {"ora: profile": 404, "ora: post": 404, "ora: drawing": 404, "ora: home": False,
                         "signed out: listing": False, "signed out: link page": 404}, f"{others}")
        z_gal = {"ora": "zoe" in gallery_of(ora.client()), "ora hot": "zoe" in gallery_of(ora.client(), "hot"),
                 "signed out": "zoe" in gallery_of(Client()), "zoe": "zoe" in gallery_of(zoe.client())}
        check("...and nothing of theirs is in the Gallery of everyone (Explore), their post nor their drawing shown"
              " outside a post, for anybody, them too, New and Hot alike",
              bool(zoe_post) and z_before and z_gal == {"ora": False, "ora hot": False, "signed out": False, "zoe": False},
              f"before {z_before}; after {z_gal}")
        check("they can still sign in and see their own, with the note, and nothing new is shared from the account"
              " (refused kindly, in its own words)",
              own == "Your profile was taken down: it broke the rules. Only you can see it, and what you made."
              and posted == (403, {"error": "taken_down"})
              and words == "Your account was taken down, so nothing new can be shared from it.",
              f"own {own!r}; posted {posted}; words {words!r}")

    # ------------------------------------------------------------------ 13
    if part(13, "Skribl's seams for a host's own reports page: list_reports and close_reports"):
        import ast as _ast
        init = (ROOT / "skribl" / "__init__.py").read_text(encoding="utf-8")
        public = next((_ast.literal_eval(n.value) for n in _ast.parse(init).body if isinstance(n, _ast.Assign)
                       and any(getattr(t, "id", None) == "__all__" for t in n.targets)), [])
        guide = (ROOT / "docs" / "INTEGRATION.md").read_text(encoding="utf-8")
        check("Skribl exports list_reports and close_reports and docs/INTEGRATION.md documents them",
              {"list_reports", "close_reports"} <= set(public) and "## Your own reports page" in guide
              and "list_reports(" in guide and "close_reports(" in guide, f"exported {[n for n in public if 'report' in n]}")
        kim = someone(b, "kim", "Kim Ito")
        st1, a = pad(kim, "Section 13, reported twice", "public", 131)
        st2, c = pad(kim, "Section 13, a child's safety", "public", 132)
        st3, d = pad(kim, "Section 13, to close", "public", 133)
        nctx, npg = browser_as(b, None)
        npg.goto(BASE + "/explore")
        npg.wait_for_timeout(400)
        npg.evaluate("""async ([a, c, d]) => { await fetch('/api/skribls?limit=1', { credentials: 'same-origin' });
          const tok = decodeURIComponent((document.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || '');
          const go = (id, reason, note) => fetch('/api/skribls/' + id + '/report', { method: 'POST', credentials: 'same-origin',
            headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': tok }, body: JSON.stringify({ reason, note }) });
          await go(a, 'spam', 'once'); await go(c, 'child_safety', null); await go(d, 'other', null); }""", [a, c, d])
        close_ctx(nctx, npg)
        con = OWN.connect()     # a second reporter for `a`, as Skribl's queue would hold one
        try:
            con.execute("insert into skribl_reports (post_id, reason, note, reporter_hash, state, created_at)"
                        " select post_id, 'abuse', null, substr(reporter_hash, 1, 62) || '-2', 'open', created_at from skribl_reports"
                        " where post_id = (select id from skribl_posts where public_id = ?)", (a,))
            con.commit()
        finally:
            con.close()
        probe = subprocess.run([sys.executable, "-c", (
            "import json; from app import create_app; import skribl; app = create_app()\n"
            "with app.app_context():\n"
            "    got = skribl.list_reports(limit=500)\n"
            f"    closed = skribl.close_reports({d!r}); none = skribl.close_reports('nothinghere')\n"
            "    skribl.models.session().commit()\n"
            "    print(json.dumps({'got': got, 'closed': closed, 'none': none}))")],
            cwd=ROOT, env=ENV, capture_output=True, text=True, timeout=120)
        try:
            out = json.loads(probe.stdout.strip().splitlines()[-1])
        except Exception:  # noqa: BLE001
            out = {"got": [], "closed": None, "none": None, "err": (probe.stderr or probe.stdout)[-300:]}
        mine = [g for g in out["got"] if g["id"] in (a, c, d)]
        order = [g["id"] for g in mine]
        ga = next((g for g in mine if g["id"] == a), {})
        still = db("select r.state from skribl_reports r join skribl_posts p on p.id = r.post_id where p.public_id = ?", (d,))
        vis = db("select visibility from skribl_posts where public_id = ?", (d,))[0][0]
        check("list_reports gives a group per drawing, a child's safety first and then the most reported, with its reasons,"
              " notes, count and times, naming nobody; close_reports closes one drawing's reports, takes nothing down,"
              " and answers 0 for none",
              order == [c, a, d] and ga.get("count") == 2 and ga.get("reasons") == {"spam": 1, "abuse": 1}
              and ga.get("notes") == ["once"] and ga.get("child_safety") is False and ga.get("first") and ga.get("latest")
              and not any("reporter" in k for g in mine for k in g)
              and next((g for g in mine if g["id"] == c), {}).get("child_safety") is True
              and out["closed"] == 1 and out["none"] == 0 and still == [("closed",)] and vis == "public",
              f"order {order} want {[c, a, d]}; a {ga}; closed {out.get('closed')}, none {out.get('none')}; d now {still} {vis};"
              f" {out.get('err', '')}")

    # ------------------------------------------------------------------ 14
    if part(14, "the Reports page and the notes: words at 4.5:1, targets 44px; phone and desk, light and dark"):
        mira = admin(b)
        lee = someone(b, "lee", "Lee Varga")
        ora = someone(b, "ora", "Ora Quinn")
        st, j = make_post(lee, "Section 14, Lee's post", seed=141)
        lee_post = j.get("post")
        st_d, lee_d = pad(lee, "Section 14, Lee's drawing", "public", 142, card=True)
        oc = ora.client()
        oc.get("/")
        oc.post_json("/report", {"kind": "drawing", "target": lee_d, "reason": "child_safety", "note": "Please look"})
        oc.post_json("/report", {"kind": "post", "target": lee_post, "reason": "spam", "note": "Again and again"})
        seen = {}
        for screen in ("phone", "desk"):
            for scheme in ("light", "dark"):
                cctx, cpg = browser_as(b, mira, screen=screen, scheme=scheme)
                cpg.goto(BASE + "/reports")
                cpg.wait_for_timeout(700)
                seen[(screen, scheme, "reports")] = cpg.evaluate(READ, "main")
                cpg.goto(BASE + "/you")
                cpg.wait_for_timeout(500)
                cpg.evaluate("() => document.querySelector('.set-list a[href$=\"/running\"]').scrollIntoView({ block: 'center' })")
                cpg.wait_for_timeout(300)
                seen[(screen, scheme, "settings")] = cpg.evaluate(READ, "main")
                cpg.goto(BASE + "/running")
                cpg.wait_for_timeout(500)
                seen[(screen, scheme, "running")] = cpg.evaluate(READ, "main")
                close_ctx(cctx, cpg)
        con = OWN.connect()
        try:
            con.execute("update social_posts set taken_down_at = '2026-01-01 00:00:00' where public_id = ?", (lee_post,))
            con.commit()
        finally:
            con.close()
        for screen in ("phone", "desk"):
            for scheme in ("light", "dark"):
                cctx, cpg = browser_as(b, lee, screen=screen, scheme=scheme)
                cpg.goto(BASE + f"/p/{lee_post}")
                cpg.wait_for_timeout(700)
                seen[(screen, scheme, "a post taken down")] = cpg.evaluate(READ, "main")
                close_ctx(cctx, cpg)
        con = OWN.connect()
        try:
            con.execute("update social_posts set taken_down_at = null where public_id = ?", (lee_post,))
            con.commit()
        finally:
            con.close()
        low = [(k, v["low"]) for k, v in seen.items() if v["low"]]
        small = [(k, v["small"]) for k, v in seen.items() if v["small"]]
        lowest = min((v["lowest"], " ".join(k)) for k, v in seen.items())
        check("every word on Your Reports (a child's safety's card among them), Settings' Running Blooby, its page and a post its maker sees"
              " taken down reads at 4.5:1 or more on what is painted behind it, and every control is 44px or more each way:"
              " phone and desk, light and dark",
              not low and not small and all(v["read"] >= 3 for v in seen.values()),
              f"{sum(v['read'] for v in seen.values())} read, the lowest {lowest}; under 4.5: {low[:3]}; small: {small[:3]};"
              f" each {[(' '.join(k), v['read']) for k, v in seen.items()]}")

    # ------------------------------------------------------------------ 15
    if part(15, "the rules: three pages anybody can read, each a draft, each linking the others; Join and Settings link them"):
        mira = admin(b)
        PILLS = "() => [...document.querySelectorAll('.legal-nav a')].map(a => [a.textContent, new URL(a.href).pathname, a.getAttribute('aria-current')])"
        HEADS = "() => [...document.querySelectorAll('.legal h2')].map(h => h.textContent)"
        RULES = [("/terms", "Terms"), ("/privacy", "Privacy"), ("/rules", "Community rules")]
        WANT_HEADS = {
            "Terms": ["Your drawings are yours", "Who can join", "Be kind", "When something is reported"],
            "Privacy": ["What we keep", "What we don’t do", "Who sees what", "When you leave"],
            "Community rules": ["Be kind", "Keep children safe", "Be yourself", "Share what you made", "If something breaks the rules"]}
        DRAFT = "A draft, in plain words. A lawyer reads it before Blooby opens to everyone."
        nctx, npg = browser_as(b, None)
        pages = {}
        for path, name in RULES:
            st = status(npg, path)
            npg.wait_for_timeout(200)
            pages[name] = {"status": st, "h1": npg.evaluate("() => (document.querySelector('h1') || {}).textContent"),
                           "draft": npg.evaluate("() => (document.querySelector('.legal-draft') || {}).textContent"),
                           "pills": npg.evaluate(PILLS), "heads": npg.evaluate(HEADS)}
        close_ctx(nctx, npg)
        pills_ok = all(p["pills"] == [[n, path, "page" if n == name else None] for path, n in RULES]
                       for name, p in pages.items())
        check("the rules are three pages anybody can read, signed out too, each a draft in plain words, each with the"
              " pills to the others (its own marked), Terms in the mock's own words",
              all(p["status"] == 200 and p["h1"] == name and p["draft"] == DRAFT and p["heads"] == WANT_HEADS[name]
                  for name, p in pages.items()) and pills_ok,
              f"{pages}")
        FOOT = "() => [...document.querySelectorAll('.legal-foot a')].filter(a => a.getClientRects().length).map(a => [a.textContent, new URL(a.href).pathname])"
        jctx, jpg = browser_as(b, None)
        jpg.goto(cli("invite"))
        jpg.wait_for_timeout(600)
        joined = jpg.evaluate(FOOT)
        close_ctx(jctx, jpg)
        pg = mira.pg
        pg.goto(BASE + "/you")
        pg.wait_for_timeout(500)
        settings = pg.evaluate(FOOT)
        want = [[n, path] for path, n in RULES] + [["Report a problem", "/problems"]]      # (and where to say that something went wrong, Dec 29)
        check("Join (from an invite) and Settings each link all three, and Report a problem, at their foot", joined == want and settings == want,
              f"join {joined}; settings {settings}")

    # ------------------------------------------------------------------ 16
    if part(16, "the rules pages: words at 4.5:1, targets 44px; phone and desk, light and dark"):
        seen = {}
        for screen in ("phone", "desk"):
            for scheme in ("light", "dark"):
                cctx, cpg = browser_as(b, None, screen=screen, scheme=scheme)
                for path in ("/terms", "/privacy", "/rules"):
                    cpg.goto(BASE + path)
                    cpg.wait_for_timeout(400)
                    seen[(screen, scheme, path.rsplit("/", 1)[1])] = cpg.evaluate(READ, "main")
                cpg.goto(cli("invite"))
                cpg.wait_for_timeout(600)
                # Where a person meets it: on a desk Join's card runs past the
                # first screen since it says what joining agrees to (Nov 12),
                # and the reader reads only what is on screen.
                cpg.evaluate("() => { const f = document.querySelector('.link-ok .legal-foot'); if (f) f.scrollIntoView({ block: 'center' }); }")
                cpg.wait_for_timeout(200)
                seen[(screen, scheme, "join's rules")] = cpg.evaluate(READ, ".legal-foot")
                close_ctx(cctx, cpg)
        low = [(k, v["low"]) for k, v in seen.items() if v["low"]]
        small = [(k, v["small"]) for k, v in seen.items() if v["small"]]
        lowest = min((v["lowest"], " ".join(k)) for k, v in seen.items())
        check("every word on the three rules pages and in Join's rules row reads at 4.5:1 or more on what is"
              " painted behind it, and every control is 44px or more each way: phone and desk, light and dark",
              not low and not small and all(v["read"] >= 3 for v in seen.values()),
              f"{sum(v['read'] for v in seen.values())} read, the lowest {lowest}; under 4.5: {low[:3]}; small: {small[:3]};"
              f" each {[(' '.join(k), v['read']) for k, v in seen.items()]}")

    # ------------------------------------------------------------------ 17
    if part(17, "no page errors, no console errors and no CSP violations"):
        for who in list(_people.values()):
            ERRS.extend(f"csp: {v}" for v in who.csp())
        check("no page errors, no console errors and no CSP violations, in every browser the suite opened",
              not ERRS, f"{len(ERRS)}: {ERRS[:4]}")
    b.close()

bad = [(n, d) for ok, n, d in results if not ok]
print("\n" + "=" * 62)
print(f"{len(results) - len(bad)}/{len(results)} passed"
      + (("  FAILURES: " + "; ".join(n for n, _ in bad)) if bad else ""))
sys.exit(1 if bad else 0)
