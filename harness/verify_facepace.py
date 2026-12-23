"""HOW FAST YOUR PROFILE PICTURE DRAWS (the owner, Dec 21: "Also add choose how
fast your profile pic draws"; "Real time could be a long time.  A few choices, but
longest should be 4 or 5 seconds right?"; and to 2, 3 or 5 seconds, everybody
starting at 3, "Your picks!"), on the site as people use it: the demo's own server
and three people signed in with passkeys (docs/SOCIAL-SITE.md section 149).

  1. THE ROW, in Your face, under the face it is about: three choices in the
     site's one pill, 3 lit where nothing was picked, its line saying so; a
     finger's size, whole on one line each, inside the sheet, on a phone, a
     narrow phone and a desk, light and dark, and its words readable. Not there
     before there is a face, nor among the first steps' doors.
  2. A TAP IS THE CHANGE: the pill moves, the line says it, and the face above
     draws again in that many seconds, with the drawing it already has (nothing
     fetched); kept with the account (where everybody starts is kept as none), lit
     when the sheet is opened again and on another device.
  3. A VISITOR SEES IT DRAW IN THAT TIME, a face drawn in one second and one
     drawn in a minute alike; a face nobody set takes three.
  4. REDUCE MOTION: a tap is kept, and nothing moves or is fetched.
  5. REFUSED: anything but the three, no token, nobody signed in; and one that
     did not reach the account goes back to what is kept and says why.
  6. No page, console or CSP errors.

PACE_PART=<n>[,<m>] runs those sections only.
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
PART = os.environ.get("PACE_PART", "")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nPACE {n} — {label}")
    return True


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence a drawing is kept.")
    raise SystemExit(77)
try:
    import webauthn  # noqa: F401  -- the site's own dependency (constraints.txt)
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc} (pip install -r constraints.txt --require-hashes)")
    raise SystemExit(77)
import artdraw  # noqa: E402


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ---- the demo's own server, with what the site's people need -------------------
TMP = tempfile.mkdtemp(prefix="facepace-")
DB = os.path.join(TMP, "site.db")
OWN = owndb.fresh(DB)
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=OWN.url, SECRET_KEY="verify-facepace-" + secrets.token_hex(8),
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


def tap(pg, sel):
    """A finger on a phone, a click on a desk; aria-disabled is pressed too."""
    loc = pg.locator(sel).first
    if pg.viewport_size["width"] < 640:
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


# How long the face in `sel` takes to draw, in ms. `pace`: all of it by the player's own clock, how far it had got against how
# long it had been going, the last time it was seen drawing. `took`: from the first look that found it drawing to the first
# that found it done. `held`: the longest the page was held meanwhile, between two looks or two frames. A drawing ends on a
# frame, so that is how late its end can be with its pace as it should be: a runner that held one frame for 1.3 s read a face
# of 2 seconds as 3.3 (main after #1468), and the stopwatch was all this had.
TOOK = """([sel, ms]) => new Promise(res => { const f = document.querySelector(sel), t0 = performance.now(); let a = null, p0 = 0, pace = null, held = 0, was = 0, last = null, on = true;
  const done = (v) => { on = false; res(v); };
  (function frame(t) { if (t != null) { if (a !== null && last !== null) held = Math.max(held, t - last); last = t; } if (on) requestAnimationFrame(frame); })();
  (function look() { const e = f && f.querySelector('.skribl-inline'), s = e && e._skriblInline ? e._skriblInline.state() : null, now = performance.now();
    if (a !== null) held = Math.max(held, now - was);
    was = now;
    if (s && s.state === 'playing') { if (a === null) { a = now; p0 = s.elapsedMs; } else if (s.elapsedMs > p0) pace = (now - a) * s.totalMs / (s.elapsedMs - p0); }
    if (a !== null && s.state !== 'playing') return done({ took: Math.round(now - a), pace: pace === null ? null : Math.round(pace), held: Math.round(held) });
    if (now - t0 > ms) return done({ took: a === null ? null : -1, pace: pace === null ? null : Math.round(pace), held: Math.round(held) });
    setTimeout(look, 12); })(); })"""


def in_time(v, secs):
    """All of it in `secs` by its own clock, and done by then: no sooner, and no later than its frames let it be."""
    return v["took"] is not None and v["pace"] is not None and abs(v["pace"] - secs * 1000) <= 50 and -200 <= v["took"] - secs * 1000 <= 200 + v["held"]


ROW = """() => { const row = document.querySelector('#faceSheet [data-face-pace]'); if (!row) return null;
  const sheet = row.closest('.make-sheet').getBoundingClientRect(), r = row.getBoundingClientRect(), pill = row.querySelector('.theme-pill'), sw = row.querySelector('[data-pace-switch]');
  const lit = sw.querySelector('[aria-pressed=true]'), p = pill.getBoundingClientRect(), l = lit ? lit.getBoundingClientRect() : { left: 0, width: 0 };
  const face = document.querySelector('#faceSheet .face-lead').getBoundingClientRect(), ways = document.querySelector('#faceSheet .face-ways').getBoundingClientRect();
  return { words: [...sw.querySelectorAll('button')].map(b => b.textContent.trim()), lit: lit ? lit.textContent.trim() : null, says: row.querySelector('[data-pace-say]').textContent.trim(),
    head: row.querySelector('.who-head').textContent.trim(), tall: Math.min(...[...sw.querySelectorAll('button')].map(b => b.getBoundingClientRect().height)),
    whole: [...sw.querySelectorAll('button')].every(b => b.scrollWidth <= b.clientWidth + 0.5 && b.getClientRects().length === 1),
    inside: r.left >= sheet.left - 0.5 && r.right <= sheet.right + 0.5 && sw.scrollWidth <= sw.clientWidth + 1, tint: getComputedStyle(pill).opacity === '1' && Math.abs(p.left - l.left) < 1 && Math.abs(p.width - l.width) < 1,
    between: face.bottom <= r.top + 0.5 && r.bottom <= ways.top + 0.5, wide: document.documentElement.scrollWidth <= innerWidth }; }"""
LUM = """() => { const rgb = (c) => { const m = c.match(/[\\d.]+/g).map(Number); return m.length > 3 ? m : [m[0], m[1], m[2], 1]; };
  // A see-through colour is what it lands on: each laid over the one under it.
  const over = (top, under) => { const t = rgb(top); return `rgb(${[0, 1, 2].map(i => t[i] * t[3] + rgb(under)[i] * (1 - t[3])).join(',')})`; };
  const L = (c) => { const m = rgb(c), f = v => { v /= 255; return v <= .04045 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(m[0]) + .7152 * f(m[1]) + .0722 * f(m[2]); };
  const cr = (a, b) => { a = L(a); b = L(b); return (Math.max(a, b) + .05) / (Math.min(a, b) + .05); };
  const row = document.querySelector('#faceSheet [data-face-pace]'), sw = row.querySelector('[data-pace-switch]'), c = (e, p) => getComputedStyle(e)[p];
  const sheet = c(row.closest('.make-sheet'), 'backgroundColor'), card = over(c(row, 'backgroundColor'), sheet), well = over(c(sw, 'backgroundColor'), card), chip = over(c(sw.querySelector('.theme-pill'), 'backgroundColor'), well);
  const off = sw.querySelector('[aria-pressed=false]'), on = sw.querySelector('[aria-pressed=true]');
  return { head: cr(c(row.querySelector('.who-head'), 'color'), card), says: cr(c(row.querySelector('[data-pace-say]'), 'color'), card),
           off: cr(c(off, 'color'), well), on: cr(c(on, 'color'), chip) }; }"""


def a_face(secs, n=90):
    """A face's drawing, taking `secs` to draw: a circle and a smile."""
    pts = []
    for i in range(n):
        a = i / (n - 30) * 6.283 if i < n - 30 else None
        x, y = (353 + 250 * math.cos(a), 353 + 250 * math.sin(a)) if a is not None else (263 + (i - n + 30) * 6, 430 + 40 * math.sin((i - n + 30) / 29 * 3.1416))
        pts.append({"x": round(x, 2), "y": round(y, 2), "color": "#1f1b2e", "size": 14, "t": round(i * secs * 1000 / (n - 1)), **({"start": True} if i in (0, n - 30) else {})})
    return {"version": 2, "schemaVersion": 2, "playbackMode": "replay", "title": "", "pauseMode": "natural", "canvasSize": {"cssWidth": 707, "cssHeight": 707},
            "frames": [{"strokes": pts, "strokeGroups": [n - 30, 30], "background": {"color": "#f6f2ea"}}]}


def kept(handle):
    return db("select face_secs from social_people where handle = ?", (handle,))[0][0]


def rise(pg):
    """Your face, up and still."""
    pg.evaluate("() => document.querySelector('button[data-face-sheet]').click()")
    pg.wait_for_function("() => document.getElementById('faceSheet').classList.contains('is-open')", timeout=6000)
    pg.wait_for_timeout(500)


def pick(pg, secs):
    tap(pg, f'#faceSheet [data-pace-switch] [data-choice="{secs}"]')


with sync_playwright() as p:
    b = p.chromium.launch()
    juno, ben, nia = someone(b, "juno", "Juno Vale"), someone(b, "ben", "Ben Ode"), someone(b, "nia", "Nia Osei")
    juno.api("POST", "/you/face", {"payload": a_face(7.5)})

    # ------------------------------------------------------------------ 1
    if part(1, "the row, in Your face"):
        try:
            seen, reads = {}, {}
            for name, size, scheme in (("phone", {"width": 402, "height": 874}, "light"), ("phone, dark", {"width": 402, "height": 874}, "dark"),
                                       ("narrow phone", {"width": 320, "height": 640}, "light"), ("desk", {"width": 1280, "height": 860}, "light")):
                ctx, pg = browser_as(b, juno, screen="desk" if name == "desk" else "phone", scheme=scheme, reduced=True)
                pg.set_viewport_size(size)
                go(pg, "/@juno")
                rise(pg)
                seen[name], reads[name] = pg.evaluate(ROW), pg.evaluate(LUM)
                close_ctx(ctx, pg)
            want = {"words": ["2 seconds", "3 seconds", "5 seconds"], "lit": "3 seconds", "head": "Draws in", "says": "Everyone who opens your profile sees it draw in 3 seconds."}
            check("three choices in the one pill under the face, 3 seconds lit and said where nothing was picked, its tint where it belongs",
                  all(all(v[k] == w for k, w in want.items()) and v["tint"] and v["between"] for v in seen.values()), str(seen["phone"]))
            check("...a finger's size, each whole on its own line, inside the sheet, on a phone, a narrow one and a desk, light and dark",
                  all(v["tall"] >= 44 and v["whole"] and v["inside"] and v["wide"] for v in seen.values()), str({k: (v["tall"], v["whole"], v["inside"], v["wide"]) for k, v in seen.items()}))
            check("...and its words read against what is under them: 4.5 to 1 and up, light and dark", all(min(v.values()) >= 4.5 for v in reads.values()),
                  str({k: {a: round(c, 1) for a, c in v.items()} for k, v in reads.items() if k.startswith("phone")}))
            ctx, pg = browser_as(b, nia)
            go(pg, "/@nia")
            pg.evaluate("() => { const o = document.querySelector('button[data-face-sheet]'); if (o) o.click(); }")
            pg.wait_for_timeout(700)
            none = pg.evaluate("() => [!!document.getElementById('faceSheet'), !!document.querySelector('[data-face-pace]')]")
            close_ctx(ctx, pg)
            check("with no face yet there is nothing to choose", none == [True, False], str(none))
        except Exception as exc:  # noqa: BLE001
            stopped(1, exc)

    # ------------------------------------------------------------------ 2
    if part(2, "a tap is the change"):
        try:
            ctx, pg = browser_as(b, juno)
            gets = []
            pg.on("request", lambda r: gets.append(r.url) if r.method == "GET" and "/api/skribls/" in r.url else None)
            go(pg, "/@juno", wait=200)
            rise(pg)
            pg.wait_for_timeout(3600)
            before, rows = len(gets), {}
            for s in (5, 2, 3):
                pick(pg, s)
                took = pg.evaluate(TOOK, ["#faceSheet [data-face-lead]", 8000])
                r = pg.evaluate(ROW)
                rows[s] = {"took": took, "lit": r["lit"], "tint": r["tint"], "says": r["says"], "kept": kept("juno")}
            check("a tap moves the pill, says it, and draws the face again in that many seconds (within a fifth of one)",
                  all(in_time(v["took"], s) and v["lit"] == f"{s} seconds" and v["tint"] and f"in {s} seconds" in v["says"] for s, v in rows.items()), str(rows))
            check("...with the drawing it already has: nothing is fetched again", before >= 1 and len(gets) == before, f"{before} before, {len(gets)} after")
            check("...and is kept with the account, 5 and 2 as they are, 3, where everybody starts, as none", [rows[s]["kept"] for s in (5, 2, 3)] == [5, 2, None], str(rows))
            pick(pg, 5)
            pg.wait_for_timeout(500)
            pg.reload()
            pg.wait_for_timeout(300)
            rise(pg)
            here = pg.evaluate(ROW)["lit"]
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, juno, screen="desk", reduced=True)
            go(pg, "/@juno")
            rise(pg)
            there = pg.evaluate(ROW)["lit"]
            close_ctx(ctx, pg)
            check("picked, it is lit after a reload and on another device", here == there == "5 seconds", f"here {here}, there {there}")
        except Exception as exc:  # noqa: BLE001
            stopped(2, exc)

    # ------------------------------------------------------------------ 3
    if part(3, "a visitor sees it draw in that time"):
        try:
            seen = {}
            for drawn, secs in ((1, 5), (60, 2), (60, None)):
                nia.api("POST", "/you/face", {"payload": a_face(drawn)})
                nia.api("POST", "/you/face-pace", {"secs": secs or 3})
                ctx, pg = browser_as(b, ben)
                pg.goto(BASE + "/@nia")
                seen[(drawn, secs)] = pg.evaluate(TOOK, [".prof-face .skribl-face", 9000])
                close_ctx(ctx, pg)
            check("a face drawn in a second set to 5 takes five; one drawn in a minute set to 2 takes two, and three where nobody set it (within a fifth of a second)",
                  all(in_time(v, s or 3) for (d, s), v in seen.items()), str(seen))
        except Exception as exc:  # noqa: BLE001
            stopped(3, exc)

    # ------------------------------------------------------------------ 4
    if part(4, "Reduce Motion"):
        try:
            ctx, pg = browser_as(b, juno, reduced=True)
            gets = []
            pg.on("request", lambda r: gets.append(r.url) if r.method == "GET" and "/api/skribls/" in r.url else None)
            go(pg, "/@juno")
            rise(pg)
            pick(pg, 2)
            pg.wait_for_timeout(900)
            still = pg.evaluate("() => { const f = document.querySelector('#faceSheet [data-face-lead] [data-skribl-face]'); return { live: f.classList.contains('is-live'), play: f.getAttribute('data-play') }; }")
            r = pg.evaluate(ROW)
            check("under Reduce Motion a tap is kept, and the face stays still: nothing plays, nothing is fetched",
                  r["lit"] == "2 seconds" and r["tint"] and kept("juno") == 2 and not still["live"] and not gets, f"{r['lit']}, kept {kept('juno')}, {still}, {len(gets)} fetched")
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(4, exc)

    # ------------------------------------------------------------------ 5
    if part(5, "refused, and not reached"):
        try:
            juno.api("POST", "/you/face-pace", {"secs": 5})
            said = {str(v): juno.api("POST", "/you/face-pace", {"secs": v})[0] for v in (1, 4, 10, 0, -3, "5", 2.5, True, None, [2])}
            bare = juno.api("POST", "/you/face-pace", {"secs": 2}, token=False)[0]
            ctx = b.new_context(extra_http_headers={"X-Forwarded-For": address()})
            pg = ctx.new_page()
            pg.goto(BASE + "/signin")
            out = pg.evaluate("""async () => { const m = document.querySelector('meta[name=social-csrf]'); const r = await fetch('/you/face-pace', { method: 'POST', credentials: 'same-origin',
              headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': m ? m.content : '' }, body: JSON.stringify({ secs: 2 }) }); return r.status; }""")
            ctx.close()
            check("anything but 2, 3 or 5 is refused (400), no token (403), nobody signed in (401 or 403), and what is kept stays",
                  all(v == 400 for v in said.values()) and bare == 403 and out in (401, 403) and kept("juno") == 5, f"{said}; no token {bare}; signed out {out}; kept {kept('juno')}")
            ctx, pg = browser_as(b, juno)
            go(pg, "/@juno")
            rise(pg)
            pg.route("**/you/face-pace", lambda r: r.abort())
            pick(pg, 2)
            pg.wait_for_function("() => { const s = document.querySelector('#faceSheet [data-step=doors] [data-face-say]'); return s && !s.hidden && s.textContent.trim(); }", timeout=5000)
            pg.wait_for_timeout(500)
            r = pg.evaluate(ROW)
            why = pg.evaluate("() => document.querySelector('#faceSheet [data-step=doors] [data-face-say]').textContent.trim()")
            pg.unroute("**/you/face-pace")
            pick(pg, 3)
            pg.wait_for_timeout(700)
            after = pg.evaluate("() => { const s = document.querySelector('#faceSheet [data-step=doors] [data-face-say]'); return s.hidden || !s.textContent.trim(); }")
            check("one that did not reach the account goes back to what is kept and says why; the next tap clears it and is kept",
                  r["lit"] == "5 seconds" and r["tint"] and "connection" in why and after and kept("juno") is None, f"{r['lit']}, {why!r}; then kept {kept('juno')}, cleared {after}")
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(5, exc)

    # ------------------------------------------------------------------ 6
    if part(6, "no page errors, no console errors, no CSP violations"):
        for who in list(_people.values()):
            try:
                ERRS.extend(f"csp: {v}" for v in who.pg.evaluate("() => window.__csp || []"))
            except Exception:
                pass
        check("no page errors, no console errors and no CSP violations on any of it", not ERRS, "; ".join(ERRS[:4]))

    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1][:60] for r in bad)))
sys.exit(1 if bad else 0)
