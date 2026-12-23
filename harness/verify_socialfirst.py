"""The first steps on the Skribl site (social/first.py, first.html, first.js;
the owner's "All yes", Nov 29, to the first-steps mock's A; DECISIONS.md,
"First steps"), through the demo's own server, with Chromium's virtual
authenticator for the site's people.

  1. JOINING LANDS ON THE FIRST STEPS: three screens (your face, three
     artists, Blooby); "Hi Nell.", the line, the face sheet's own doors
     (Draw your face, Trace a photo, Use one you made), Not now; the site's
     top and bar step aside; the dots say which step, the one you're on a
     filled pill and the rest rings; no Back on the first.
  2. THREE ARTISTS: the month's most drawn back on (draw-backs older than 30
     days, on your own drawing, or by somebody taken down don't count; never
     Blooby, nor anybody taken down), most first, a different three for each
     person who joins (three of them picked by the person's own id, the same
     three on a reload); each with the drawing of theirs most drawn back on.
  3. MOVING, read on every frame: Not now glides step 1 out and step 2 in
     (each fades over several frames, never a jump), the address says
     ?step=2 and focus is on its title; Back (the arrow, and the browser's)
     goes to the step before, Forward on again; under Reduce Motion one
     takes the other's place where it stands; every step is its own address
     without the script.
  4. THE DRAWINGS PLAY ONE AFTER ANOTHER: the artists' from the top, each as
     the one before ends; a step left stops its own; under Reduce Motion none
     starts; one wrapped in paper (Wrap it again, by its artist) waits for a
     tap, and the next plays in its place.
  5. BLOOBY'S OWN ACCOUNT: made once, by the site (his handle, no passkey,
     his line), with one post, his card, whose drawing rests on the card the
     Pad paints (its still), and can be drawn back on; step 3 plays it and
     its Draw back is the site's own pen on it; his face is the Home Screen
     icon, on a card in the feed and on his page.
  6. THE HELLO, THROUGH THE REAL PAD: Draw back opens the composer and the
     Pad on his card; drawn and posted, it lands on Home, which says
     "Welcome to Blooby." once (the address loses the note: a reload says
     nothing); the hello is a draw-back on his card; Not now ends the same.
  7. YOUR FACE, THROUGH THE REAL PAD: Draw your face opens the Pad's face
     mode over the steps; drawn and kept, it lands on the next screen, the
     artists (?step=1, the face's step gone with a face: the screen read, not
     its number), the face kept;
     Trace a photo opens the photo picker and Use one you made raises Your
     face on its picker, from doors outside the sheet.
  8. WHO SEES WHICH: signed out, Home; somebody with a face starts at the
     artists; with no artist to show, the face and Blooby.
  9. NO PAGE ERRORS, NO CONSOLE ERRORS AND NO CSP VIOLATIONS (run last).

SOCIALFIRST_PART=<n>[,<m>] runs those sections only (calibration). Every row
was shown red by breaking one part and green as built: DECISIONS.md, "First
steps", and "Wrap, step 3, third part: a card opens the same way" for the
wrapped one in 4.
"""
import base64
import json
import math
import os
import random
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
PART = os.environ.get("SOCIALFIRST_PART", "")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nSOCIALFIRST {n} — {label}")
    return True


def stopped(n, exc):
    """A section whose steps could not go on says so as a red row, and the run goes on."""
    check(f"section {n} ran to its end", False, str(exc).splitlines()[0][:200] if str(exc) else repr(exc))


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence the first steps work.")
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
TMP = tempfile.mkdtemp(prefix="socialfirst-")
DB = os.path.join(TMP, "site.db")
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=f"sqlite:///{DB}", SECRET_KEY="verify-socialfirst-" + secrets.token_hex(8),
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

# A PHONE IS A TOUCH PHONE (WORKING-AGREEMENTS): is_mobile and has_touch, the owner's 402 x 874.
PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=1, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1280, "height": 800}, device_scale_factor=1)
ERRS = []
WATCH = ("document.addEventListener('securitypolicyviolation', e => "
         "(window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));")
_addr = [0]


def address():
    _addr[0] += 1
    return f"10.{170 + _addr[0] // 250}.{_addr[0] % 250}.9"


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


def drawing(n=20, seed=0, size=(816, 612), step=30):
    """A small drawing, as the Pad's Add hands one back: `n` points `step` ms apart (n=20: about 0.6 s to play)."""
    pts = [{"x": round(408 + math.cos((i + seed) / 5) * (30 + i * 6), 1),
            "y": round(306 + math.sin((i + seed) / 5) * (30 + i * 6), 1),
            "color": "#7c5cff", "size": 6 + (i % 4), "t": i * step, "start": i == 0} for i in range(n)]
    return {"version": 2, "schemaVersion": 2, "playbackMode": "replay",
            "canvasSize": {"cssWidth": size[0], "cssHeight": size[1]},
            "frames": [{"strokes": pts, "strokeGroups": [len(pts)], "background": {"color": "#f6f2ea"}}]}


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
        self.landed = None

    def client(self):
        return Client(cookies=self.ctx.cookies(BASE), xff=self.xff)

    def csp(self):
        try:
            return self.pg.evaluate("() => window.__csp || []")
        except Exception:
            return []


def browser_as(b, who, screen="phone", scheme="light", reduced=False, scripts=True):
    kw = {"reduced_motion": "reduce"} if reduced else {}
    ctx = b.new_context(color_scheme=scheme, extra_http_headers={"X-Forwarded-For": who.xff if who else address()},
                        java_script_enabled=scripts, **(PHONE if screen == "phone" else DESK), **kw)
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


def member(b, handle, name):
    """Somebody who joined through an invite (the first through the first invite code), signed in, in a browser of
    their own; where the join landed is kept (`landed`)."""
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
    p.landed = urllib.parse.urlsplit(pg.url).path + (("?" + urllib.parse.urlsplit(pg.url).query) if urllib.parse.urlsplit(pg.url).query else "")
    p.handle = handle
    _people[handle] = p
    return p


def someone(b, handle, name):
    return _people.get(handle) or member(b, handle, name)


def person(handle):
    """(id, public_id, face_id) of a person, by handle."""
    got = db("select id, public_id, face_id from social_people where handle_key = ?", (handle.lower(),))
    return got[0] if got else None


def make_post(who, words, payload=None, **extra):
    """A post as Home's composer sends one: its public id, or None."""
    c = who.client()
    c.get("/")
    body = {"words": words, **extra}
    if payload is not None:
        body["payload"] = payload
    st, j = c.post_json("/posts", body)
    return j.get("post") if st == 200 and isinstance(j, dict) else None


def draw_back(who, on, seed):
    """A draw-back on post `on`, as the composer sends one."""
    return make_post(who, f"Back on {on}", drawing(n=8, seed=seed), draw_back=on)


def post_row(public_id):
    got = db("select id, person_id, skribl_id, drawn_on_id from social_posts where public_id = ?", (public_id,))
    return got[0] if got else None


def ready(pg):
    pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(250)


def go(pg, path, wait=300):
    pg.goto(BASE + path)
    ready(pg)
    pg.wait_for_timeout(wait)


# What the steps page shows, for the step in view and the page around it.
SEEN = """() => {
  const vis = e => !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden';
  const steps = [...document.querySelectorAll('[data-fs-step]')];
  const on = steps.find(s => !s.hidden) || null;
  const t = sel => { const e = on && on.querySelector(sel); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; };
  const dots = on ? [...on.querySelectorAll('.fs-dots i')] : [];
  return { names: steps.map(s => s.getAttribute('data-fs-name')), at: on ? +on.getAttribute('data-fs-step') : null,
           shown: steps.filter(s => vis(s)).length, url: location.pathname + location.search,
           title: t('.fs-title'), line: t('.fs-line'),
           doors: on ? [...on.querySelectorAll('.fs-doors button')].map(b => (b.querySelector('b') || b).textContent.trim()) : [],
           not: t('.fs-not'), next: t('.fs-acts .btn:not(.btn-primary)'), small: t('.fs-small'),
           back: !!(on && vis(on.querySelector('.fs-back'))),
           dotsSay: on && on.querySelector('.fs-dots') ? on.querySelector('.fs-dots').getAttribute('aria-label') : null,
           dots: dots.map(d => { const c = getComputedStyle(d); return [d.classList.contains('on'), Math.round(d.getBoundingClientRect().width),
                                 c.backgroundColor, c.borderTopWidth]; }),
           top: (e => e ? getComputedStyle(e).display : null)(document.querySelector('body > header.top')),
           bar: (e => e ? getComputedStyle(e).display : null)(document.querySelector('body > nav.nav')),
           focus: document.activeElement ? (document.activeElement.className || document.activeElement.tagName) : null,
           artists: on ? [...on.querySelectorAll('.fs-person')].map(r => ({
             handle: (r.querySelector('.fs-me-words span') || {}).textContent, art: (r.querySelector('[data-skribl-id]') || {getAttribute: () => null}).getAttribute('data-skribl-id'),
             follow: !!r.querySelector('.fo-btn') })) : [],
           card: on && on.querySelector('.fs-card [data-skribl-id]') ? on.querySelector('.fs-card [data-skribl-id]').getAttribute('data-skribl-id') : null,
           pen: on && on.querySelector('[data-drawback]') ? on.querySelector('[data-drawback]').getAttribute('data-drawback') : null };
}"""

# Each step's opacity and whether it is shown, on every animation frame from a press, kept in the page.
FRAMES = """([sel, ms]) => new Promise(res => { const out = [], t0 = performance.now();
  const steps = [...document.querySelectorAll('[data-fs-step]')];
  document.querySelector(sel).click();
  (function f() { out.push(steps.map(s => s.hidden ? -1 : Math.round(+getComputedStyle(s).opacity * 100) / 100));
    if (performance.now() - t0 < ms) requestAnimationFrame(f); else res(out); })(); })"""

STATES = """() => [...document.querySelectorAll('[data-fs-step]:not([hidden]) [data-skribl-inline]')]
  .map(e => e._skriblInline ? e._skriblInline.state().state : null)"""
# Wrap it again, as a post's own menu sends it (Skribl's own PUT, its CSRF token echoed from its cookie): the card's
# picture always, and the paper's picture with a wrap in paper, both plain fills drawn here.
WRAP4 = """async ([id, wrap, paper]) => {
  await fetch('/api/skribls?limit=1', { credentials: 'same-origin' });
  const tok = (document.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || '';
  const pic = (w, h, c) => { const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
    const g = cv.getContext('2d'); g.fillStyle = c; g.fillRect(0, 0, w, h); return cv.toDataURL('image/png'); };
  const body = { wrap, thumbnail: pic(1200, 630, '#7c5cff') };
  if (paper) body.paper = pic(816, 612, '#10c060');
  const r = await fetch('/api/skribls/' + encodeURIComponent(id) + '/wrap', { method: 'PUT', credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': decodeURIComponent(tok) }, body: JSON.stringify(body) });
  return r.status; }"""
WRAPPED4 = """() => [...document.querySelectorAll('[data-fs-step]:not([hidden]) [data-skribl-inline]')]
  .map(e => e.classList.contains('is-wrapped'))"""


def expected_three(pool_ids, public_id):
    """first.three_artists' pick: three of the pool, by the person's own id, in the pool's order."""
    if len(pool_ids) <= 3:
        return list(pool_ids)
    return [pool_ids[i] for i in sorted(random.Random(public_id).sample(range(len(pool_ids)), 3))]


def pad_frame(pg, face=False, timeout=30):
    """The Pad in its overlay, once it can be drawn on (the face's, or the composer's)."""
    end = time.time() + timeout
    while time.time() < end:
        fr = next((f for f in pg.frames if ("face=1" in (f.url or "")) == face and "skribl-pad" in (f.url or "")), None)
        if fr:
            try:
                fr.wait_for_function("() => !!document.getElementById('canvas') && typeof getCanvasLogicalSize === 'function'"
                                     " && !!(window.__skriblBoot && window.__skriblBoot.pad)", timeout=1000)
                return fr
            except Exception:
                pass
        pg.wait_for_timeout(200)
    return None


def scribble(pg, frame, sel, w_logical, at=(300, 200)):
    """A few strokes on the Pad's canvas, pressed as a person presses (the top page's own coordinates)."""
    box = frame.evaluate("() => { const r = document.getElementById('canvas').getBoundingClientRect(); return [r.left, r.top, r.width]; }")
    fb = pg.locator(sel).bounding_box()
    k = box[2] / w_logical
    for i in range(3):
        x0, y0 = fb["x"] + box[0] + (at[0] + i * 40) * k, fb["y"] + box[1] + (at[1] + i * 30) * k
        pg.mouse.move(x0, y0)
        pg.mouse.down()
        for s_ in range(1, 12):
            pg.mouse.move(x0 + s_ * 4 * k, y0 + (s_ % 4) * 6 * k)
        pg.mouse.up()
        pg.wait_for_timeout(120)


# POST AS ART (the art posts plan's step 2b, round six's A): Make offers art in the editor's own Post sheet, starting
# there when nothing is written; a drawing meant for the post is added to it as a person does, choosing Add to a post.
TO_POST = ("() => { const b = document.querySelector('#postAs:not([hidden]) button[data-as=post]');"
           " if (b && !b.classList.contains('on')) b.click(); }")


def add_in_pad(pg, frame):
    """End the take, open the Pad's sheet and press its button, as a person does. Drawing back, Done
    hands the drawing straight to the composer (the owner's 2A, Dec 11: Draw back, Done, Post), with
    no sheet to press."""
    straight = frame.evaluate("() => !!(window.SkriblCompose && SkriblCompose.straight && SkriblCompose.straight())")
    if frame.evaluate("() => typeof recording !== 'undefined' && !!recording"):
        frame.click("#recordBtn", timeout=5000)
        if straight:
            pg.wait_for_function("() => !!window.SocialComposer.attached()", timeout=20000)
            return
        pg.wait_for_timeout(400)
    frame.click("#postBtn", timeout=5000)
    pg.wait_for_timeout(700)
    frame.evaluate(TO_POST)
    sub = frame.query_selector("#postSubmitBtn")
    if sub and sub.is_visible():
        sub.click()


# A toast that rises: its words, kept as they show (a MutationObserver on the page, from before it loads).
TOASTS = """window.__toasts = []; new MutationObserver(() => { const t = document.querySelector('[data-site-toasts] .mu-toast');
  const w = t && t.classList.contains('is-up') ? ((t.querySelector('[data-mute-said]') || t).textContent || '').trim() : '';
  if (w && !window.__toasts.includes(w)) window.__toasts.push(w); })
  .observe(document, { childList: true, subtree: true, characterData: true, attributes: true });"""


with sync_playwright() as p:
    b = p.chromium.launch()

    # ---- the site: an admin, five artists and people who draw back on them -----------------------------------
    ada = someone(b, "ada", "Ada Admin")
    juno = someone(b, "juno", "Juno Park")
    theo = someone(b, "theo", "Theo Lind")
    ana = someone(b, "ana", "Ana Ruiz")
    bo = someone(b, "bochen", "Bo Chen")
    old = someone(b, "olddraw", "Old Draws")
    gone = someone(b, "gonedraw", "Gone Draws")
    hands = [someone(b, f"hand{i}", f"Hand {i}") for i in range(4)]
    art = {h.handle: make_post(h, f"{h.handle}'s drawing", drawing(n=32, step=50, seed=k * 7))
           for k, h in enumerate((juno, theo, ana, bo, old, gone))}
    # A second drawing for each of the first three, drawn back on less: each row shows the first.
    second = {h.handle: make_post(h, f"{h.handle}'s second", drawing(seed=90 + k)) for k, h in enumerate((juno, theo, ana))}
    plan = {"juno": 4, "theo": 3, "ana": 2, "bochen": 1, "olddraw": 4, "gonedraw": 4}
    seed = 0
    for h, n in plan.items():
        for i in range(n):
            seed += 1
            draw_back(hands[i % len(hands)], art[h], seed)
    for k, h in enumerate(second):
        draw_back(hands[k], second[h], 80 + k)
    # Ana on her own drawing, twice: counted, she would be 5 and above Theo (4).
    draw_back(ana, art["ana"], 78)
    draw_back(ana, art["ana"], 79)
    # COUNTED AS THE SITE COUNTS, for the ranking and each artist's drawing alike (an outside review, Nov 29): on
    # each second drawing, three that don't count. Theo's own three on his: counted, his second (4) would beat his
    # first (3). Three on Juno's, taken down: her second (4) ties her first and, newer, would be picked. Three on
    # Ana's that she hid from it: her second would tie her first (4, with her own two), and she would be 6, first.
    for i in range(3):
        draw_back(theo, second["theo"], 300 + i)
    gone_backs = [draw_back(hands[i], second["juno"], 310 + i) for i in range(3)]
    hid_backs = [draw_back(hands[i], second["ana"], 320 + i) for i in range(3)]
    for pid_ in gone_backs:
        db_write("update social_posts set taken_down_at = datetime('now') where public_id = ?", (pid_,))
    for pid_ in hid_backs:
        db_write("update social_posts set drawn_on_hidden_at = datetime('now') where public_id = ?", (pid_,))
    # Three on Bo's by somebody since taken down: counted, Bo would be 4, above Ana.
    gone_hand = someone(b, "gonehand", "Gone Hand")
    for i in range(3):
        draw_back(gone_hand, art["bochen"], 330 + i)
    db_write("update social_people set taken_down_at = datetime('now') where handle_key = 'gonehand'")
    # ON A DRAWING THAT CAN BE SHOWN (the reviewer's deeper pass, BUG-014): four this month on a drawing Bo hid from
    # his Gallery. Counted, Bo would be 5 and second, beside Juno, for a drawing his row can never show.
    bo_hidden = make_post(bo, "bochen's hidden one", drawing(seed=95))
    for i in range(4):
        draw_back(hands[i], bo_hidden, 340 + i)
    db_write("update social_posts set gallery_hidden_at = datetime('now') where public_id = ?", (bo_hidden,))
    # Old Draws' draw-backs are from before the month; Gone Draws is taken down.
    oid, gid = person("olddraw")[0], person("gonedraw")[0]
    db_write("update social_posts set created_at = datetime('now', '-40 days') where drawn_on_owner_id = ? and is_drawback", (oid,))
    # ...and one this month: he counts 1 (after Bo, 1, by who joined first); his four old ones counted would put him second.
    draw_back(hands[1], art["olddraw"], 91)
    db_write("update social_people set taken_down_at = datetime('now') where id = ?", (gid,))
    # The month's most drawn back on, most first (Old Draws last: one this month, after Bo's one by who joined first).
    POOL = ["juno", "theo", "ana", "bochen", "olddraw"]
    pool_ids = [person(h)[0] for h in POOL]
    # Juno 5 (4 + 1 on her second), Theo 4, Ana 3, Bo 1; Old Draws' 4 are older than the month.

    nell = someone(b, "nell", "Nell Hart")

    # ------------------------------------------------------------------ 1
    if part(1, "joining lands on the first steps: three screens, the first your face"):
        try:
            ctx, pg = browser_as(b, nell)
            go(pg, "/first", wait=600)
            s1 = pg.evaluate(SEEN)
            close_ctx(ctx, pg)
            check("joining lands on the first steps (/first), not Home",
                  nell.landed == "/first", nell.landed)
            check("three screens: your face, three artists, Blooby; the first in view, the others not",
                  s1["names"] == ["face", "artists", "blooby"] and s1["at"] == 1 and s1["shown"] == 1, json.dumps(s1))
            check("the first says \"Hi Nell.\" and \"Start with your face. Just a few lines will do.\", with the face sheet's own"
                  " doors (Draw your face, Trace a photo, Use one you made) and Not now; no Back on the first",
                  s1["title"] == "Hi Nell." and s1["line"] == "Start with your face. Just a few lines will do."
                  and s1["doors"] == ["Draw your face", "Trace a photo", "Use one you made"] and s1["not"] == "Not now"
                  and not s1["back"], json.dumps(s1))
            ring = [d for d in s1["dots"] if not d[0]]
            pill = [d for d in s1["dots"] if d[0]]
            check("the site's top and bar step aside; the dots say \"Step 1 of 3\": the step you're on a filled pill (22px), the"
                  " others rings (8px, a border and no fill; 1.5px, a whole pixel at 1x)",
                  s1["top"] == "none" and s1["bar"] == "none" and s1["dotsSay"] == "Step 1 of 3" and len(pill) == 1
                  and pill[0][1] == 22 and len(ring) == 2 and all(d[1] == 8 and float(d[3][:-2]) >= 1 and d[2] in ("rgba(0, 0, 0, 0)", "transparent")
                                                                   for d in ring),
                  json.dumps({"top": s1["top"], "bar": s1["bar"], "dots": s1["dots"], "say": s1["dotsSay"]}))
        except Exception as exc:  # noqa: BLE001
            stopped(1, exc)

    # ------------------------------------------------------------------ 2
    if part(2, "three artists: the month's most drawn back on, a different three for each person who joins"):
        try:
            nico = someone(b, "nico", "Nico Vale")
            seen2 = {}
            for who in (nell, nico):
                ctx, pg = browser_as(b, who)
                go(pg, "/first?step=2", wait=400)
                seen2[who.handle] = pg.evaluate(SEEN)
                go(pg, "/first?step=2", wait=400)
                seen2[who.handle + " again"] = pg.evaluate(SEEN)
                close_ctx(ctx, pg)
            want = {who.handle: ["@" + h for h in expected_three(POOL, person(who.handle)[1])] for who in (nell, nico)}
            got = {k: [a["handle"] for a in v["artists"]] for k, v in seen2.items()}
            check("three artists, the month's most drawn back on, most first: Juno (5), Theo (4), Ana (3; her two on her own"
                  " drawing don't count, nor three she hid from her second), Bo (1; not three by somebody since taken down,"
                  " nor four on a drawing he hid from his Gallery),"
                  " Old Draws (1: his four from before the"
                  " month don't count); never Gone Draws (taken down); each person's three picked by their own id",
                  got["nell"] == want["nell"] and got["nico"] == want["nico"], json.dumps({"got": got, "want": want}))
            check("the same three on a reload", got["nell again"] == got["nell"] and got["nico again"] == got["nico"],
                  json.dumps(got))
            rows = [a for k, v in seen2.items() if "again" not in k for a in v["artists"]]
            mains = {"@" + h: post_row(art[h])[2] for h in POOL}
            seconds = {"@" + h: post_row(second[h])[2] for h in second}
            check("each artist's drawing is theirs most drawn back on, counted as the ranking counts (the first, over a second"
                  " drawn back on once, with Theo's own three, three taken down on Juno's and three Ana hid on theirs), each"
                  " with Follow",
                  len(rows) == 6 and all(a["art"] == mains.get(a["handle"]) and a["art"] != seconds.get(a["handle"])
                                         and a["follow"] for a in rows),
                  json.dumps({"rows": rows, "mains": mains}))
        except Exception as exc:  # noqa: BLE001
            stopped(2, exc)

    # ------------------------------------------------------------------ 3
    if part(3, "moving: a glide out and in, the address, focus, Back and Forward; Reduce Motion in place; no script"):
        try:
            ctx, pg = browser_as(b, nell)
            go(pg, "/first", wait=500)
            fr3 = pg.evaluate(FRAMES, ["[data-fs-step]:not([hidden]) a[data-fs-go]", 900])
            pg.wait_for_timeout(300)
            s2 = pg.evaluate(SEEN)
            out = [f[0] for f in fr3 if f[0] >= 0]
            inn = [f[1] for f in fr3 if f[1] >= 0]
            fading = [x for x in out if 0.02 < x < 0.98]
            rising = [x for x in inn if 0.02 < x < 0.98]
            steps_ = [abs(z - a) for a, z in zip(out, out[1:])] + [abs(z - a) for a, z in zip(inn, inn[1:])]
            check("Not now glides: step 1 fades away over several frames, then step 2 fades in over several, never a jump"
                  " (no frame moves more than half the way); never both at once",
                  len(fading) >= 3 and len(rising) >= 3 and max(steps_ or [1]) <= 0.5
                  and not any(f[0] > 0.02 and f[1] > 0.02 for f in fr3),
                  json.dumps({"out": out[:14], "in": inn[:14]}))
            check("then the address says ?step=2, step 2 alone is in view, and focus is on its title, \"Watch three artists.\"",
                  s2["url"] == "/first?step=2" and s2["at"] == 2 and s2["shown"] == 1
                  and s2["title"] == "Watch three artists." and "fs-title" in (s2["focus"] or ""), json.dumps(s2))
            pg.click("[data-fs-step]:not([hidden]) .fs-back")
            pg.wait_for_timeout(700)
            back_arrow = pg.evaluate(SEEN)
            pg.go_forward()
            pg.wait_for_timeout(700)
            fwd = pg.evaluate(SEEN)
            pg.go_back()
            pg.wait_for_timeout(700)
            back_browser = pg.evaluate(SEEN)
            check("Back (the step's arrow) goes to the step before; Forward on again; the browser's Back the same",
                  back_arrow["at"] == 1 and back_arrow["url"] in ("/first", "/first?step=1")
                  and fwd["at"] == 2 and fwd["url"] == "/first?step=2"
                  and back_browser["at"] == 1, json.dumps([back_arrow["url"], fwd["url"], back_browser["url"]]))
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, nell, reduced=True)
            go(pg, "/first", wait=400)
            frr = pg.evaluate(FRAMES, ["[data-fs-step]:not([hidden]) a[data-fs-go]", 500])
            mid = [x for f in frr for x in f if 0.02 < x < 0.98]
            close_ctx(ctx, pg)
            blank = [f for f in frr if all(x <= 0.02 for x in f)]
            check("under Reduce Motion one takes the other's place where it stands: no frame part-way, none with nothing shown",
                  not mid and not blank and frr[-1][1] == 1 and frr[-1][0] == -1, json.dumps(frr[:6]))
            ctx, pg = browser_as(b, nell, scripts=False)
            go(pg, "/first", wait=200)
            pg.click("[data-fs-step]:not([hidden]) a[data-fs-go]")
            ready(pg)
            plain = pg.evaluate("() => location.pathname + location.search")
            ctx.close()
            st3, html3, _ = nell.client().get("/first?step=3")
            shown3 = re.findall(r'<section class="fs" data-fs-step="(\d)"[^>]*?( hidden)?>', html3)
            check("without the script every step is its own address: Not now is a link to ?step=2, and ?step=3 is served"
                  " with the third alone shown",
                  plain == "/first?step=2" and st3 == 200 and shown3 == [("1", " hidden"), ("2", " hidden"), ("3", "")],
                  json.dumps({"went": plain, "served": shown3}))
        except Exception as exc:  # noqa: BLE001
            stopped(3, exc)

    # ------------------------------------------------------------------ 4
    if part(4, "the drawings play one after another; a step left stops its own; Reduce Motion, none"):
        try:
            ctx, pg = browser_as(b, nell)
            pg.goto(BASE + "/first?step=2", wait_until="domcontentloaded")
            seq = []
            t0 = time.time()
            while time.time() - t0 < 9:
                seq.append(pg.evaluate(STATES))
                pg.wait_for_timeout(100)
            order = []
            for s in seq:
                on = [i for i, x in enumerate(s) if x == "playing"]
                if on and (not order or order[-1] != on[0]):
                    order.append(on[0])
            both = [s for s in seq if s.count("playing") > 1]
            # Left the moment the first starts (1.6 s each): anything still drawing 0.4 s on was left playing.
            pg.goto(BASE + "/first?step=2", wait_until="domcontentloaded")
            pg.wait_for_function("() => [...document.querySelectorAll('[data-fs-step=\"2\"] [data-skribl-inline]')]"
                                 ".some(e => e._skriblInline && e._skriblInline.state().state === 'playing')", timeout=10000)
            playing_then = pg.evaluate(STATES)
            pg.click("[data-fs-step]:not([hidden]) .fs-back")
            pg.wait_for_timeout(400)
            left = pg.evaluate("() => [...document.querySelectorAll('[data-fs-step=\"2\"] [data-skribl-inline]')].map(e => e._skriblInline ? e._skriblInline.state().state : null)")
            close_ctx(ctx, pg)
            check("the artists' drawings play one after another from the top, each as the one before ends, one at a time",
                  order[:3] == [0, 1, 2] and not both, json.dumps({"order": order, "two at once": len(both)}))
            check("the step left stops its own: back on step 1 (no drawing of its own to take over), nothing plays on step 2",
                  "playing" in playing_then and "playing" not in left, json.dumps({"as it left": playing_then, "after": left}))
            ctx, pg = browser_as(b, nell, reduced=True)
            go(pg, "/first?step=2", wait=1500)
            still = pg.evaluate(STATES)
            close_ctx(ctx, pg)
            check("under Reduce Motion none starts by itself", "playing" not in still, json.dumps(still))
            # A DRAWING WRAPPED IN PAPER WAITS FOR A TAP (Wrap, step 3; first.js): the first of Nell's three, wrapped
            # again by its artist, is passed by and the next two play in its place. Then its artist takes the paper
            # off again, so what follows sees the steps as they were.
            first4 = expected_three(POOL, person("nell")[1])[0]
            artist4 = {"juno": juno, "theo": theo, "ana": ana, "bochen": bo, "olddraw": old}[first4]
            sk4 = post_row(art[first4])[2]
            actx, apg = browser_as(b, artist4)
            go(apg, "/", wait=300)
            put_on = apg.evaluate(WRAP4, [sk4, {"paper": {"see": 0}}, True])
            ctx, pg = browser_as(b, nell)
            pg.goto(BASE + "/first?step=2", wait_until="domcontentloaded")
            seq4 = []
            t0 = time.time()
            while time.time() - t0 < 7:
                seq4.append(pg.evaluate(STATES))
                pg.wait_for_timeout(100)
            wrapped4 = pg.evaluate(WRAPPED4)
            close_ctx(ctx, pg)
            put_off = apg.evaluate(WRAP4, [sk4, None, False])
            close_ctx(actx, apg)
            order4 = []
            for s in seq4:
                on = [i for i, x in enumerate(s) if x == "playing"]
                if on and (not order4 or order4[-1] != on[0]):
                    order4.append(on[0])
            check("a drawing wrapped in paper waits for a tap: the first of the three, wrapped by its artist, is passed by"
                  " and never starts, the other two playing one after another in its place",
                  put_on == 200 and put_off == 200 and wrapped4[:1] == [True] and order4[:2] == [1, 2]
                  and all(s and s[0] == "idle" for s in seq4),
                  json.dumps({"order": order4, "wrapped": wrapped4, "put": [put_on, put_off]}))
        except Exception as exc:  # noqa: BLE001
            stopped(4, exc)

    # ------------------------------------------------------------------ 5
    if part(5, "Blooby's own account: made once, his card resting on its still, drawn back on; his face the icon"):
        try:
            ctx, pg = browser_as(b, nell)
            go(pg, "/first?step=3", wait=600)
            s5 = pg.evaluate(SEEN)
            close_ctx(ctx, pg)
            nell.client().get("/first?step=3")
            him = db("select id, public_id, display_name, bio from social_people where handle_key = 'blooby'")
            keys = db("select count(*) from social_passkeys p join social_people q on q.id = p.person_id where q.handle_key = 'blooby'")
            card = db("select id, person_id, skribl_id, words, undrawable from social_posts where public_id = 'hiblooby'")
            sk = db("select payload_json from skribl_posts where public_id = ?", (card[0][2],)) if card else []
            pay = json.loads(sk[0][0]) if sk and sk[0][0] else {}
            thumb = pay.get("thumbnail") or ""
            check("the site made Blooby's own account once (his handle, \"Blooby\", his line, no passkey: nobody signs in as"
                  " him), with one post, his card (\"Hi! Draw back to say hi.\"), which can be drawn back on",
                  len(him) == 1 and him[0][2] == "Blooby" and him[0][3] == "Hi! I’m Blooby. Draw back on my card to say hi."
                  and keys[0][0] == 0 and len(card) == 1 and card[0][1] == him[0][0] and card[0][3] == "Hi! Draw back to say hi."
                  and not card[0][4],
                  json.dumps({"him": him, "keys": keys, "card": card}))
            try:
                with urllib.request.build_opener(_NoRedirect()).open(BASE + f"/s/{card[0][2]}/poster", timeout=20) as r:
                    poster = (r.status, r.headers.get("Content-Type"))
            except urllib.error.HTTPError as e:
                poster = (e.code, e.headers.get("Location"))
            check("his card rests on its still, the card the Pad paints (not the blank one): its poster is a picture",
                  bool(re.match(r"data:image/(jpeg|png|webp);base64,", thumb if isinstance(thumb, str) else ""))
                  or (isinstance(thumb, str) and thumb.startswith("/")) , f"thumbnail {str(thumb)[:40]!r}; poster {poster}")
            check("...and its poster is served as that picture, not the blank one", poster[0] == 200 and "image" in (poster[1] or ""),
                  json.dumps(poster))
            check("step 3 says \"Say hi to Blooby.\", plays his card, and its Draw back is the site's own pen on it; \"Your hello"
                  " goes on his card, with everyone’s.\" and Not now",
                  s5["title"] == "Say hi to Blooby." and s5["card"] == card[0][2] and s5["pen"] == "hiblooby"
                  and s5["small"] == "Your hello goes on his card, with everyone’s." and s5["not"] == "Not now",
                  json.dumps(s5))
            # His card is the site's first post (made when the first person joined: every join comes through the
            # steps), so it is deep in Home by now; his page's Posts hold it as the feed's own card.
            ctx, pg = browser_as(b, nell)
            go(pg, "/@blooby", wait=500)
            on_page = pg.evaluate("() => { const i = document.querySelector('.prof-face img.face-blooby'); return i ? i.getAttribute('src') : null; }")
            on_card = pg.evaluate("() => { const c = document.querySelector('.post-card[data-post=\"hiblooby\"]');"
                                  " const i = c && c.querySelector('.post-face img.face-blooby'); return i ? i.getAttribute('src') : null; }")
            close_ctx(ctx, pg)
            check("his face is the waving Blooby (blooby.app's icon until Dec 15; the Home Screen's is Gw2 since): on his"
                  " page, and on his card (the feed's own card, in his Posts)",
                  bool(on_page) and "blooby-icon-192" in on_page and bool(on_card) and "blooby-icon-192" in on_card,
                  json.dumps({"page": on_page, "card": on_card}))
            # Five hellos on his card: as drawn back on as Juno, and made first, so a pool that let him in would
            # put him first and shift every pick.
            for i in range(5):
                draw_back(hands[i % len(hands)], "hiblooby", 200 + i)
            nico5 = someone(b, "nico", "Nico Vale")
            st5, html5, _ = nico5.client().get("/first?step=2")
            shown5 = re.findall(r'<span class="fs-me-words"><b>[^<]*</b><span>(@[^<]+)</span>', html5)
            want5 = ["@" + h for h in expected_three(POOL, person("nico")[1])]
            check("never one of the artists, however drawn back on (five hellos on his card): the three are still the"
                  " month's most drawn back without him",
                  st5 == 200 and shown5 == want5 and "@blooby" not in shown5, json.dumps({"shown": shown5, "want": want5}))
        except Exception as exc:  # noqa: BLE001
            stopped(5, exc)

    # ------------------------------------------------------------------ 6
    if part(6, "the hello, through the real Pad: drawn back on his card, posted, Home says Welcome once"):
        try:
            nia = someone(b, "nia", "Nia Moss")
            ctx, pg = browser_as(b, nia)
            pg.add_init_script(TOASTS)
            go(pg, "/first?step=3", wait=500)
            pg.click("[data-fs-step]:not([hidden]) [data-drawback]")
            fe = pg.wait_for_selector("#composePad .facepad-frame", state="attached", timeout=15000)
            pg.wait_for_function("() => document.querySelector('#composePad').classList.contains('is-ready')", timeout=30000)
            fr = fe.content_frame()
            fr.wait_for_function("() => !!window.SkriblDrawBack && !!SkriblDrawBack.state()", timeout=15000)
            pg.wait_for_timeout(400)
            scribble(pg, fr, "#composePad .facepad-frame", 816, at=(560, 420))
            add_in_pad(pg, fr)
            pg.wait_for_function("() => !!window.SocialComposer.attached()", timeout=20000)
            with pg.expect_navigation(timeout=20000):
                pg.click("[data-compose-post]")
            ready(pg)
            pg.wait_for_timeout(1200)
            landed = pg.evaluate("() => location.pathname + location.search")
            said = pg.evaluate("() => window.__toasts || []")
            hello = db("select p.public_id from social_posts p join social_people q on q.id = p.person_id"
                       " where q.handle_key = 'nia' and p.drawn_on_id = (select id from social_posts where public_id = 'hiblooby')")
            pg.reload()
            ready(pg)
            pg.wait_for_timeout(1200)
            again = pg.evaluate("() => window.__toasts || []")
            close_ctx(ctx, pg)
            check("Draw back opens the composer and the Pad on his card; drawn and posted, the hello is a draw-back on his card",
                  len(hello) == 1, json.dumps(hello))
            check("...and it lands on Home, the address without its note, which says \"Welcome to Blooby.\"",
                  landed == "/" and "Welcome to Blooby." in said, json.dumps({"landed": landed, "said": said}))
            check("once: a reload says nothing", "Welcome to Blooby." not in again, json.dumps(again))
            ctx, pg = browser_as(b, nia)
            pg.add_init_script(TOASTS)
            go(pg, "/first?step=3", wait=300)
            with pg.expect_navigation(timeout=15000):
                pg.click("[data-fs-step]:not([hidden]) .fs-not")
            ready(pg)
            pg.wait_for_timeout(1000)
            ended = [pg.evaluate("() => location.pathname + location.search"), pg.evaluate("() => window.__toasts || []")]
            close_ctx(ctx, pg)
            check("Not now on the last step ends the same: Home, \"Welcome to Blooby.\"",
                  ended[0] == "/" and "Welcome to Blooby." in ended[1], json.dumps(ended))
        except Exception as exc:  # noqa: BLE001
            stopped(6, exc)

    # ------------------------------------------------------------------ 7
    if part(7, "your face, through the real Pad, from the step's own doors; Trace a photo; Use one you made"):
        try:
            noor = someone(b, "noor", "Noor Ash")
            ctx, pg = browser_as(b, noor)
            go(pg, "/first", wait=500)
            try:
                with pg.expect_file_chooser(timeout=4000) as fc:
                    pg.click("[data-fs-step]:not([hidden]) .fs-doors [data-face-trace]")
                picker = bool(fc.value)
            except Exception:
                picker = False
            pg.click("[data-fs-step]:not([hidden]) .fs-doors [data-face-go='pick']")
            pg.wait_for_timeout(900)
            pick = pg.evaluate("""() => { const w = document.getElementById('faceSheet'); const s = w && w.querySelector('[data-step=pick]');
              return { open: !!w && !w.hidden && w.classList.contains('is-open'), pick: !!s && !s.hidden }; }""")
            check("from the step's own doors, outside the sheet: Trace a photo opens the photo picker, and Use one you made"
                  " raises Your face on its picker",
                  picker and pick["open"] and pick["pick"], json.dumps({"picker": picker, **pick}))
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(700)
            pg.click("[data-fs-step]:not([hidden]) .fs-doors [data-face-open]")
            fr = pad_frame(pg, face=True)
            if fr is None:
                raise RuntimeError("no Pad in the face's overlay")
            fr.evaluate("() => { if (window.SkriblHints) window.SkriblHints.hide(); setTool('pen'); }")
            scribble(pg, fr, "#facePad .facepad-frame", 707, at=(240, 260))
            add_in_pad(pg, fr)
            pg.wait_for_function("""() => { const w = document.getElementById('faceSheet'), s = w && w.querySelector('[data-step=place]');
              return !!s && !s.hidden && w.classList.contains('is-open'); }""", timeout=15000)
            pg.wait_for_timeout(500)
            with pg.expect_navigation(timeout=30000):
                pg.click("#faceSheet [data-face-use]")
            ready(pg)
            pg.wait_for_timeout(400)
            after = pg.evaluate(SEEN)
            close_ctx(ctx, pg)
            # The SCREEN shown, not its number (an outside review, Nov 29): a face kept takes its own step away, so
            # the next screen, the artists, is the new first; ?step=2 there was Blooby, the artists skipped.
            shown_name = after["names"][after["at"] - 1] if after["at"] and after["at"] <= len(after["names"]) else None
            check("Draw your face opens the Pad's face mode over the steps; drawn and kept, it lands on the next screen, the"
                  " artists (\"Watch three artists.\"), not past it, the face kept",
                  after["url"] == "/first?step=1" and shown_name == "artists" and after["title"] == "Watch three artists."
                  and bool(person("noor")[2]),
                  json.dumps({"url": after["url"], "at": after["at"], "screen": shown_name, "title": after["title"],
                              "face": person("noor")[2]}))
        except Exception as exc:  # noqa: BLE001
            stopped(7, exc)

    # ------------------------------------------------------------------ 8
    if part(8, "who sees which: signed out, Home; with a face, from the artists; with no artist, face and Blooby"):
        try:
            try:
                urllib.request.build_opener(_NoRedirect()).open(BASE + "/first", timeout=20)
                out8 = (200, "")
            except urllib.error.HTTPError as e:
                out8 = (e.code, e.headers.get("Location") or "")
            check("signed out, the first steps are Home", out8[0] in (302, 303) and out8[1].endswith("/"), json.dumps(out8))
            noor = someone(b, "noor", "Noor Ash")
            if not person("noor")[2]:
                db_write("update social_people set face_id = 'x', face_w = 707, face_h = 707 where handle_key = 'noor'")
            st8, html8, _ = noor.client().get("/first")
            names8 = re.findall(r'data-fs-name="(\w+)"', html8)
            check("somebody with a face starts at the artists: two steps, \"Step 1 of 2\"",
                  st8 == 200 and names8 == ["artists", "blooby"] and "Step 1 of 2" in html8, json.dumps(names8))
            ola = someone(b, "ola", "Ola Quill")
            c8 = ola.client()
            c8.get("/")
            for h in POOL:
                c8.post_json(f"/@{h}/block", {"blocked": True})
            st9, html9, _ = c8.get("/first")
            names9 = re.findall(r'data-fs-name="(\w+)"', html9)
            pia = someone(b, "pia", "Pia Lund")
            c9 = pia.client()
            c9.get("/")
            for h in ("juno", "theo"):
                c9.post_json(f"/@{h}/block", {"blocked": True})
            st10, html10, _ = c9.get("/first?step=2")
            shown10 = re.findall(r'<span class="fs-me-words"><b>[^<]*</b><span>(@[^<]+)</span>', html10)
            check("a block either way keeps an artist out of the nine, and the rest fill the three: two blocked, the other"
                  " three shown",
                  st10 == 200 and shown10 == ["@ana", "@bochen", "@olddraw"], json.dumps(shown10))
            check("with no artist to show (each blocked, a block either way), the steps are your face and Blooby",
                  st9 == 200 and names9 == ["face", "blooby"], json.dumps(names9))
            # THE HEADING COUNTS WHO IS THERE (Dec 22, an outside review: "With one or two eligible artists, the
            # heading still promises three"): one artist left, then two, as on a site's first days; three as ever.
            title_of = lambda html: [re.sub(r"\s+", " ", t).strip() for t in re.findall(r'<h1 class="fs-title"[^>]*>([^<]+)</h1>', html)]
            heads, shown = {3: title_of(html10)}, {3: len(shown10)}
            for n, handle in ((1, "quinn"), (2, "rhea")):
                few = someone(b, handle, handle.title() + " Few")
                cf = few.client()
                cf.get("/")
                for h in POOL[n:]:
                    cf.post_json(f"/@{h}/block", {"blocked": True})
                _, html_n, _ = cf.get("/first?step=2")
                heads[n] = title_of(html_n)
                shown[n] = len(re.findall(r'<span class="fs-me-words">', html_n))
            check("the artists' heading counts who is there: \"Watch an artist.\" over one, \"Watch two artists.\" over two,"
                  " \"Watch three artists.\" over three",
                  shown == {3: 3, 1: 1, 2: 2} and "Watch an artist." in heads[1] and "Watch two artists." in heads[2]
                  and "Watch three artists." in heads[3] and "Watch three artists." not in heads[1] + heads[2],
                  json.dumps({"shown": shown, "heads": heads}))
        except Exception as exc:  # noqa: BLE001
            stopped(8, exc)

    # ------------------------------------------------------------------ 9
    if part(9, "no page errors, no console errors and no CSP violations"):
        try:
            for who in list(_people.values()):
                ERRS.extend(f"csp: {v}" for v in who.csp())
            check("no page errors, no console errors and no CSP violations, in every browser the suite opened",
                  not ERRS, f"{len(ERRS)}: {ERRS[:4]}")
        except Exception as exc:  # noqa: BLE001
            stopped(9, exc)
    b.close()

bad = [(n, d) for ok, n, d in results if not ok]
print("\n" + "=" * 62)
print(f"{len(results) - len(bad)}/{len(results)} passed"
      + (("  FAILURES: " + "; ".join(n for n, _ in bad)) if bad else ""))
sys.exit(1 if bad else 0)
