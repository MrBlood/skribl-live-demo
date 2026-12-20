"""Watching, your own replay settings (N4: the owner's "All yes, build it",
Dec 19, to its mock; DECISIONS.md, "Watching, your own replay settings"),
through the demo's own server, with Chromium's virtual authenticator for the
site's people.

  1. THE PANEL: on Settings, under Moving on your page and above Your
     passkeys, "Watching" with three rows in the mock's words and order
     (Drawings start at: Artist's pick, Fit, As drawn; Sound: Off, On;
     Playing by themselves: As they open, When I tap), each Moving's own
     pieces (the one pill, its line), the first of each pressed to start;
     every choice 44px tall and its words inside it, phone (touch) and desk.
  2. A TAP IS THE CHANGE, KEPT WITH THE ACCOUNT: each choice saves (the
     column, the first kept as nothing), the line says it, <html> says it at
     once, and a new page in another browser of the same person opens on it;
     a choice not on the list, a row not on the list, no token or nobody
     signed in is refused and changes nothing; a refused tap puts the pill
     back and says why.
  3. <HTML> SAYS THEM ON EVERY PAGE, and only what is not the default:
     Home, a post's page, BloobToob and Settings; nothing for somebody signed
     out, nor for somebody who picked nothing.
  4. WHERE A DRAWING STARTS: an artist's As drawn on a long drawing starts
     at Fit for whoever picked Fit, and an artist's Fit starts as drawn for
     whoever picked As drawn, on Home's card and on the post's page (the
     player's rate and its line); nothing picked, the artist's; a Flip keeps
     its own pace whatever was picked; BloobToob's own Fit (a long drawing
     with no pick) gives way to As drawn.
  5. SOUND: On starts every player unmuted, Off (nothing picked) muted; a
     mute in the tab is the viewer's latest word over On.
  6. PLAYING BY THEMSELVES: as they open, a post's page and BloobToob play;
     When I tap, both wait at the start with the play button, and a tap
     plays; under Reduce Motion BloobToob waits too (the owner's "All yes"
     to the mock's third question).
  8. AND THE REST THAT STARTS BY ITSELF: a new letter, a drawn answer a page
     opens at (#c-), and a face that draws itself once on a person's page
     each start as they open, and each waits (the face rests finished) for
     whoever picked When I tap.
  7. NO PAGE ERRORS, NO CONSOLE ERRORS AND NO CSP VIOLATIONS (run last).

SOCIALWATCHING_PART=<n>[,<m>] runs those sections only (calibration). Every
row was shown red by breaking its part: DECISIONS.md says how.
"""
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
import urllib.request
from http.cookiejar import CookieJar
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
from assertions import make_check  # noqa: E402

PART = os.environ.get("SOCIALWATCHING_PART", "")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nSOCIALWATCHING {n} — {label}")
    return True


def stopped(n, exc):
    check(f"section {n} ran to its end", False, str(exc).splitlines()[0][:200] if str(exc) else repr(exc))


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence Watching works.")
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
TMP = tempfile.mkdtemp(prefix="socialwatching-")
DB = os.path.join(TMP, "site.db")
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=f"sqlite:///{DB}", SECRET_KEY="verify-socialwatching-" + secrets.token_hex(8),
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
    return f"10.{170 + _addr[0] // 250}.{_addr[0] % 250}.9"


def db(sql, args=()):
    con = sqlite3.connect(DB, timeout=10)
    try:
        return con.execute(sql, args).fetchall()
    finally:
        con.close()


def cli(*args):
    out = subprocess.run([sys.executable, "-m", "flask", "--app", "app", "social", *args, "--base", BASE],
                         cwd=ROOT, env=ENV, capture_output=True, text=True, timeout=120)
    return out.stdout.strip().splitlines()[-1] if out.returncode == 0 else None


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **kw):
        return None


class Client:
    """The site's own requests, without a browser, as a signed-in person (or nobody)."""

    def __init__(self, cookies=None, xff=None):
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()), _NoRedirect())
        self.xff = xff or address()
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
        if method == "POST":
            h["Origin"] = BASE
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

    def post_json(self, path, body, token=True):
        h = {"X-Social-CSRF": self.token} if token is True and self.token else {}
        st, text = self._req("POST", path, body=body, headers=h)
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
        cdp = self.ctx.new_cdp_session(self.pg)
        cdp.send("WebAuthn.enable")
        cdp.send("WebAuthn.addVirtualAuthenticator", {"options": {
            "protocol": "ctap2", "transport": "internal", "hasResidentKey": True, "hasUserVerification": True,
            "isUserVerified": True, "automaticPresenceSimulation": True}})
        self.handle = None

    def client(self):
        return Client(cookies=self.ctx.cookies(BASE), xff=self.xff)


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
    return p


def browser_as(b, who, screen="phone", reduced=False):
    kw = {"reduced_motion": "reduce"} if reduced else {}
    ctx = b.new_context(extra_http_headers={"X-Forwarded-For": who.xff if who else address()},
                        **(PHONE if screen == "phone" else DESK), **kw)
    ctx.add_init_script(WATCH)
    if who:
        ctx.add_cookies([{k: v for k, v in c.items() if k in ("name", "value", "domain", "path", "httpOnly",
                                                             "sameSite", "secure", "expires")}
                         for c in who.ctx.cookies(BASE)])
    pg = ctx.new_page()
    tag = f"{screen}{' reduced' if reduced else ''} as {who.handle if who else 'nobody'}"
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


def ready(pg):
    pg.wait_for_function("() => document.readyState === 'complete' && !!window.SocialSheet", timeout=15000)


def go(pg, path, wait=300):
    r = pg.goto(BASE + path)
    ready(pg)
    pg.wait_for_timeout(wait)
    return r.status if r else None


def drawing(n=40, gap=30, flip=False, speed=None):
    """A drawing as the Pad's Add hands one back (or a Flip's): `gap` ms
    between points, each a short one (the player skips long pauses), so
    2,600 points 30ms apart took 78 seconds to draw."""
    pts = [{"x": round(408 + math.cos(i / 9) * (30 + (i % 80) * 3), 1),
            "y": round(306 + math.sin(i / 9) * (30 + (i % 80) * 3), 1),
            "color": "#7c5cff", "size": 6 + (i % 4), "t": i * gap, "start": i == 0} for i in range(n)]
    body = {"version": 2, "schemaVersion": 2, "playbackMode": "flip" if flip else "replay",
            "canvasSize": {"cssWidth": 816, "cssHeight": 612},
            "frames": [{"strokes": pts, "strokeGroups": [len(pts)], "background": {"color": "#f6f2ea"}}]}
    if flip:
        body["fps"] = 12
        body["frames"].append({"strokes": [dict(p, x=p["x"] + 20) for p in pts], "strokeGroups": [len(pts)],
                               "background": {"color": "#f6f2ea"}})
    if speed is not None:
        body["playSpeed"] = speed
    return body


def make_post(who, words, **kw):
    c = who.client()
    c.get("/social/")
    st, got = c.post_json("/social/posts", {"words": words, "payload": drawing(**kw)})
    if st not in (200, 201) or not isinstance(got, dict):
        raise RuntimeError(f"posting answered {st}: {str(got)[:200]}")
    return got


def post_path(got):
    for k in ("url", "post_url"):
        if isinstance(got.get(k), str):
            return got[k].replace(BASE, "")
    pid = got.get("post") if isinstance(got.get("post"), str) else (got.get("post") or {}).get("id") or got.get("id")
    return f"/social/p/{pid}"


def set_watch(who, which, to):
    c = who.client()
    c.get("/social/you")
    return c.post_json("/social/you/watching", {"which": which, "to": to})


PANEL_READ = """() => {
  const p = document.querySelector('[data-watching]');
  if (!p) return null;
  const sections = [...document.querySelectorAll('main section.panel, section.panel')];
  const i = sections.indexOf(p);
  const before = sections[i - 1], after = sections[i + 1];
  return {
    title: p.querySelector('.panel-title').textContent.trim(),
    before: before && before.querySelector('.panel-title') ? before.querySelector('.panel-title').textContent.trim() : '',
    after: after && after.querySelector('.panel-title') ? after.querySelector('.panel-title').textContent.trim() : '',
    rows: [...p.querySelectorAll('.who-block')].map(b => {
      const sw = b.querySelector('.theme-switch');
      return {
        head: b.querySelector('.who-head').textContent.trim(),
        choices: [...sw.querySelectorAll('button')].map(x => x.textContent.trim()),
        pressed: [...sw.querySelectorAll('button[aria-pressed=true]')].map(x => x.textContent.trim()),
        heights: [...sw.querySelectorAll('button')].map(x => Math.round(x.getBoundingClientRect().height)),
        fit: [...sw.querySelectorAll('button')].every(x => x.scrollWidth <= x.clientWidth + 0.5),
        pill: (() => { const pl = sw.querySelector('.theme-pill').getBoundingClientRect(),
                             on = sw.querySelector('button[aria-pressed=true]').getBoundingClientRect();
                       return Math.abs(pl.left - on.left) < 1 && Math.abs(pl.width - on.width) < 1; })(),
        moving: !!b.closest('.mv-panel') && sw.classList.contains('who-switch'),
        say: b.querySelector('.who-say').textContent.trim(),
      };
    }),
  };
}"""

HTML_SAYS = "() => ['start', 'sound', 'self'].map(k => document.documentElement.getAttribute('data-watch-' + k))"

PLAYER = """(sel) => {
  const box = document.querySelector(sel);
  if (!box || !window.SkriblInline) return null;
  const pl = window.SkriblInline.find(box.getAttribute('data-skribl-id'));
  if (!pl) return null;
  const line = box.closest('article, .post-page, .wt-slide, section, body').querySelector('.skribl-inline-say');
  return { rate: pl.rate(), state: pl.state().state, muted: box.classList.contains('is-muted'),
           line: line ? line.textContent.replace(/\\s+/g, ' ').trim() : '' };
}"""


def player(pg, sel, wait_ms=8000):
    """The player in `sel` once it is made (a card's starts from what the
    listing says; its drawing is fetched only when it plays)."""
    pg.wait_for_function("(sel) => { const b = document.querySelector(sel); return !!b && !!window.SkriblInline"
                         " && !!window.SkriblInline.find(b.getAttribute('data-skribl-id')); }",
                         arg=sel, timeout=wait_ms)
    return pg.evaluate(PLAYER, sel)


def card_sel(pid):
    return f'.post-card[data-post="{pid}"] [data-skribl-inline]'


PAGE_SEL = ".post-page .post-art [data-skribl-inline], .post-page [data-skribl-inline]"

with sync_playwright() as p:
    b = p.chromium.launch()
    ana = member(b, "ana", "Ana")          # the artist
    viv = member(b, "viv", "Viv")          # the viewer
    long_drawn = make_post(ana, "Long, as drawn", n=2600, speed=1)      # 78s, the artist's As drawn
    long_fit = make_post(ana, "Long, fit", n=2600, speed="fit")        # 78s, the artist's Fit
    long_none = make_post(ana, "Long, no pick", n=2600)                  # 78s, no pick (BloobToob's own Fit)
    a_flip = make_post(ana, "A flip", flip=True)
    PID = {k: post_path(v).rsplit("/", 1)[-1] for k, v in
           (("drawn", long_drawn), ("fit", long_fit), ("none", long_none), ("flip", a_flip))}

    if part(1, "the panel: under Moving on your page, three rows in the mock's words, Moving's own pieces"):
        try:
            for screen in ("phone", "desk"):
                ctx, pg = browser_as(b, viv, screen)
                go(pg, "/social/you", 500)
                got = pg.evaluate(PANEL_READ)
                check(f"{screen}: Settings has Watching", bool(got) and got["title"] == "Watching", str(got)[:160])
                if got:
                    check(f"{screen}: between Moving on your page and Your passkeys",
                          (got["before"], got["after"]) == ("Moving on your page", "Your passkeys"),
                          f"{got['before']!r} / {got['after']!r}")
                    want = [("Drawings start at", ["Artist’s pick", "Fit", "As drawn"]),
                            ("Sound", ["Off", "On"]),
                            ("Playing by themselves", ["As they open", "When I tap"])]
                    check(f"{screen}: the three rows and their choices, in the mock's words and order",
                          [(r["head"], r["choices"]) for r in got["rows"]] == want,
                          str([(r["head"], r["choices"]) for r in got["rows"]]))
                    check(f"{screen}: the first of each pressed to start, the pill on it",
                          [r["pressed"] for r in got["rows"]] == [["Artist’s pick"], ["Off"], ["As they open"]]
                          and all(r["pill"] for r in got["rows"]), str([r["pressed"] for r in got["rows"]]))
                    check(f"{screen}: Moving's own pieces (the panel, the one pill, its line)",
                          all(r["moving"] and r["say"] for r in got["rows"]))
                    check(f"{screen}: every choice 44px tall, its words inside it",
                          all(min(r["heights"]) >= 44 and r["fit"] for r in got["rows"]),
                          str([(r["heights"], r["fit"]) for r in got["rows"]]))
                    check(f"{screen}: the lines say the start: the artist's pick, quiet, as they open",
                          got["rows"][0]["say"].startswith("Each drawing starts at the speed its artist picked")
                          and got["rows"][1]["say"].startswith("Drawings start quiet")
                          and got["rows"][2]["say"].startswith("A drawing’s own page"), str([r["say"] for r in got["rows"]]))
                close_ctx(ctx, pg)
        except Exception as exc:
            stopped(1, exc)

    if part(2, "a tap is the change, kept with the account; refusals change nothing"):
        try:
            ctx, pg = browser_as(b, viv)
            go(pg, "/social/you", 500)
            kept = []
            for which, choice, col_want in (("start", "fit", "fit"), ("sound", "on", "on"), ("self", "tap", "tap")):
                with pg.expect_response(lambda r: r.url.endswith("/social/you/watching")) as resp:
                    pg.click(f'[data-wt-switch="{which}"] button[data-choice="{choice}"]')
                ok = resp.value.status == 200
                col = db(f"select watch_{which} from social_people where handle = 'viv'")[0][0]
                says = pg.evaluate(f"() => document.documentElement.getAttribute('data-watch-{which}')")
                line = pg.evaluate(f"() => document.querySelector('[data-wt-switch=\"{which}\"]').parentNode"
                                   ".querySelector('[data-wt-say]').textContent")
                check(f"{which} → {choice}: saved ({resp.value.status}), kept as {col_want!r}, <html> says it, the line follows",
                      ok and col == col_want and says == choice and line == pg.evaluate(
                          f"() => document.querySelector('[data-wt-switch=\"{which}\"]').parentNode"
                          f".querySelector('[data-wt-say]').getAttribute('data-says-{choice}')"),
                      f"col={col!r} html={says!r}")
                kept.append(col)
            ctx2, pg2 = browser_as(b, viv, "desk")
            go(pg2, "/social/you", 500)
            got = pg2.evaluate(PANEL_READ)
            check("another browser of the same person opens on them (kept with the account)",
                  [r["pressed"] for r in got["rows"]] == [["Fit"], ["On"], ["When I tap"]]
                  and pg2.evaluate(HTML_SAYS) == ["fit", "on", "tap"], str([r["pressed"] for r in got["rows"]]))
            close_ctx(ctx2, pg2)
            # Back to the first: kept as nothing, said by nothing.
            for which, choice in (("start", "artist"), ("sound", "off"), ("self", "open")):
                with pg.expect_response(lambda r: r.url.endswith("/social/you/watching")):
                    pg.click(f'[data-wt-switch="{which}"] button[data-choice="{choice}"]')
            check("the first of each is kept as nothing, and <html> says nothing",
                  db("select watch_start, watch_sound, watch_self from social_people where handle = 'viv'")[0]
                  == (None, None, None) and pg.evaluate(HTML_SAYS) == [None, None, None])
            # Refusals.
            before = db("select watch_start, watch_sound, watch_self from social_people where handle = 'viv'")[0]
            c = viv.client()
            c.get("/social/you")
            bad = [c.post_json("/social/you/watching", body)[0] for body in
                   ({"which": "start", "to": "16"}, {"which": "speed", "to": "fit"}, {"which": "sound"},
                    {"which": "self", "to": ["tap"]}, ["start", "fit"])]
            check("a choice or a row not on the list is refused (400)", bad == [400] * 5, str(bad))
            st_tok = c.post_json("/social/you/watching", {"which": "start", "to": "fit"}, token=False)[0]
            nobody = Client()
            nobody.get("/social/")
            st_out = nobody.post_json("/social/you/watching", {"which": "start", "to": "fit"})[0]
            check("no token, or nobody signed in, is refused (403 or 401, as Moving's)",
                  st_tok == 403 and st_out in (401, 403), f"{st_tok} {st_out}")
            check("and none of it changed anything",
                  db("select watch_start, watch_sound, watch_self from social_people where handle = 'viv'")[0] == before)
            # A refused tap puts the pill back and says why.
            pg.route("**/social/you/watching", lambda r: r.fulfill(status=500, body="{}"))
            pg.click('[data-wt-switch="sound"] button[data-choice="on"]')
            pg.wait_for_timeout(600)
            back = pg.evaluate("() => ({ on: document.querySelector('[data-wt-switch=\"sound\"] button[aria-pressed=true]').dataset.choice,"
                               " fail: !document.querySelector('[data-wt-fail]').hidden,"
                               " html: document.documentElement.getAttribute('data-watch-sound') })")
            check("a refused tap: the pill back on Off, <html> back to nothing, and the panel says why",
                  back == {"on": "off", "fail": True, "html": None}, str(back))
            pg.unroute("**/social/you/watching")
            close_ctx(ctx, pg)
        except Exception as exc:
            stopped(2, exc)

    if part(3, "<html> says them on every page, and only what is not the default"):
        try:
            for which, to in (("start", "drawn"), ("sound", "on"), ("self", "tap")):
                set_watch(viv, which, to)
            ctx, pg = browser_as(b, viv)
            for path in ("/social/", f"/social/p/{PID['drawn']}", "/social/flows", "/social/you"):
                go(pg, path, 200)
                check(f"{path}: <html> says drawn, on, tap", pg.evaluate(HTML_SAYS) == ["drawn", "on", "tap"],
                      str(pg.evaluate(HTML_SAYS)))
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, ana)
            go(pg, "/social/", 200)
            check("somebody who picked nothing: <html> says nothing", pg.evaluate(HTML_SAYS) == [None, None, None])
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, None)
            go(pg, f"/social/p/{PID['drawn']}", 200)
            check("somebody signed out: <html> says nothing", pg.evaluate(HTML_SAYS) == [None, None, None])
            close_ctx(ctx, pg)
            for which, to in (("start", "artist"), ("sound", "off"), ("self", "open")):
                set_watch(viv, which, to)
        except Exception as exc:
            stopped(3, exc)

    if part(4, "where a drawing starts: the viewer's pick over the artist's, a Flip its own pace"):
        try:
            def rates(where):
                ctx, pg = browser_as(b, viv)
                out = {}
                if where == "home":
                    go(pg, "/social/?show=everyone", 600)
                    for k in ("drawn", "fit", "flip"):
                        out[k] = player(pg, card_sel(PID[k]))
                else:
                    for k in ("drawn", "fit", "flip"):
                        go(pg, f"/social/p/{PID[k]}", 600)
                        out[k] = player(pg, PAGE_SEL)
                close_ctx(ctx, pg)
                return out
            set_watch(viv, "self", "tap")      # nothing plays by itself: the rates read at rest
            for where in ("home", "page"):
                set_watch(viv, "start", "artist")
                r0 = rates(where)
                check(f"{where}, nothing picked: the artist's As drawn starts at 1×, the artist's Fit fits",
                      r0["drawn"]["rate"] == 1 and r0["fit"]["rate"] > 2, f"{r0['drawn']['rate']} {r0['fit']['rate']}")
                set_watch(viv, "start", "fit")
                r1 = rates(where)
                check(f"{where}, Fit picked: the artist's As drawn starts fitted (about 30s of 78), the line says Fit",
                      r1["drawn"]["rate"] > 2 and "watching at Fit" in r1["drawn"]["line"], f"{r1['drawn']['rate']} {r1['drawn']['line']!r}")
                check(f"{where}, Fit picked: a Flip keeps its own pace (1×, its line never Fit: a loop has no whole to fit)",
                      r1["flip"]["rate"] == 1 and "Fit" not in r1["flip"]["line"].split("long pauses")[0],
                      f"{r1['flip']['rate']} {r1['flip']['line'][:60]!r}")
                set_watch(viv, "start", "drawn")
                r2 = rates(where)
                check(f"{where}, As drawn picked: the artist's Fit starts as drawn (1×), the line says 1×",
                      r2["fit"]["rate"] == 1 and "watching at 1×" in r2["fit"]["line"], f"{r2['fit']['rate']} {r2['fit']['line']!r}")
                check(f"{where}, As drawn picked: a Flip keeps its own pace (1×)", r2["flip"]["rate"] == 1, str(r2["flip"]["rate"]))
            # BloobToob's own Fit (a long drawing with no pick) gives way to As drawn.
            set_watch(viv, "self", "open")
            for pick, fitted in (("artist", True), ("drawn", False)):
                set_watch(viv, "start", pick)
                ctx, pg = browser_as(b, viv)
                go(pg, f"/social/flows?start={PID['none']}", 1200)
                got = player(pg, f'.wt-slide .post-card[data-post="{PID["none"]}"] [data-skribl-inline]')
                check(f"BloobToob, {pick}: a long drawing with no pick plays "
                      + ("at its own Fit" if fitted else "as drawn (no Fit of BloobToob's over the viewer's)"),
                      (got["rate"] > 2) if fitted else (got["rate"] == 1), str(got["rate"]))
                close_ctx(ctx, pg)
            set_watch(viv, "start", "artist")
        except Exception as exc:
            stopped(4, exc)

    if part(5, "sound: On starts unmuted, Off muted; a mute in the tab is the latest word"):
        try:
            set_watch(viv, "self", "tap")
            for pick, muted in (("off", True), ("on", False)):
                set_watch(viv, "sound", pick)
                ctx, pg = browser_as(b, viv)
                go(pg, f"/social/p/{PID['drawn']}", 600)
                got = player(pg, PAGE_SEL)
                check(f"sound {pick}: the player starts {'muted' if muted else 'unmuted'}", got["muted"] is muted, str(got))
                if pick == "on":
                    pg.evaluate("() => sessionStorage.setItem('skribl.inline.sound', '0')")
                    go(pg, f"/social/p/{PID['fit']}", 600)
                    got = player(pg, PAGE_SEL)
                    check("sound on, then muted in this tab: the mute holds (the viewer's latest word)", got["muted"] is True)
                close_ctx(ctx, pg)
            set_watch(viv, "sound", "off")
            set_watch(viv, "self", "open")
        except Exception as exc:
            stopped(5, exc)

    if part(6, "playing by themselves: as they open, or waiting for a tap; BloobToob waits under Reduce Motion"):
        try:
            def plays(path, sel, reduced=False, tap=False):
                ctx, pg = browser_as(b, viv, reduced=reduced)
                go(pg, path, 400)
                player(pg, sel)
                pg.wait_for_timeout(2500)
                st = pg.evaluate(PLAYER, sel)["state"]
                tapped = None
                if tap:
                    pg.evaluate("(sel) => { const b = document.querySelector(sel);"
                                " window.SkriblInline.find(b.getAttribute('data-skribl-id')).play(); }", sel)
                    pg.wait_for_timeout(500)
                    tapped = pg.evaluate(PLAYER, sel)["state"]
                close_ctx(ctx, pg)
                return st, tapped
            page = f"/social/p/{PID['fit']}"
            flows = f"/social/flows?start={PID['fit']}"
            fsel = f'.wt-slide .post-card[data-post="{PID["fit"]}"] [data-skribl-inline]'
            set_watch(viv, "self", "open")
            check("as they open: a post's page plays", plays(page, PAGE_SEL)[0] == "playing")
            check("as they open: BloobToob plays", plays(flows, fsel)[0] == "playing")
            set_watch(viv, "self", "tap")
            st, tapped = plays(page, PAGE_SEL, tap=True)
            check("When I tap: a post's page waits, and plays when played", st != "playing" and tapped == "playing", f"{st} {tapped}")
            st, tapped = plays(flows, fsel, tap=True)
            check("When I tap: BloobToob waits, and plays when played", st != "playing" and tapped == "playing", f"{st} {tapped}")
            set_watch(viv, "self", "open")
            st, _ = plays(flows, fsel, reduced=True)
            check("Reduce Motion, nothing picked: BloobToob waits for a tap", st != "playing", st)
        except Exception as exc:
            stopped(6, exc)

    if part(8, "a new letter, a drawn answer opened at, a face: as they open, or waiting"):
        try:
            for a, b_ in ((ana, "viv"), (viv, "ana")):
                c = a.client()
                c.get(f"/social/@{b_}")
                c.post_json(f"/social/@{b_}/follow", {"following": True})
            c = ana.client()
            c.get("/social/")
            c.post_json("/social/you/face", {"payload": drawing(n=120)})
            c.get(f"/social/p/{PID['fit']}")
            st, j = c.post_json(f"/social/p/{PID['fit']}/comments", {"words": "Back at you", "payload": drawing(n=200)})
            cid = (j.get("comment") or {}).get("id") if isinstance(j, dict) and isinstance(j.get("comment"), dict) \
                else (j.get("comment") if isinstance(j, dict) else None)
            check("(the drawn answer is posted)", st == 200 and bool(cid), f"{st} {str(j)[:160]}")

            def letter_state(pick):
                c = ana.client()
                c.get("/social/")
                payload = dict(drawing(n=300), thumbnail="data:image/png;base64,"
                               "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")
                st, j = c.post_json("/social/letters", {"to": "viv", "payload": payload})
                set_watch(viv, "self", pick)
                ctx, pg = browser_as(b, viv)
                go(pg, "/social/letters/@ana", 300)
                sel = ".lt-sheet [data-skribl-inline]"      # a letter that plays is opened, and loses data-new
                player(pg, sel)
                pg.wait_for_timeout(1500)
                # Every letter on the page: the newest not opened is the one that draws itself.
                got = pg.evaluate("(sel) => [...document.querySelectorAll(sel)].map(b =>"
                                  " window.SkriblInline.find(b.getAttribute('data-skribl-id')).state().state)", sel)
                close_ctx(ctx, pg)
                return st, ("playing" if "playing" in got else (got[0] if got else None))

            def answer_state(pick):
                set_watch(viv, "self", pick)
                ctx, pg = browser_as(b, viv)
                go(pg, f"/social/p/{PID['fit']}#c-{cid}", 300)
                sel = f"#c-{cid} [data-skribl-inline]"
                player(pg, sel)
                pg.wait_for_timeout(1500)
                got = pg.evaluate(PLAYER, sel)
                close_ctx(ctx, pg)
                return got and got["state"]

            def face_state(pick):
                set_watch(viv, "self", pick)
                ctx, pg = browser_as(b, viv)
                go(pg, "/social/@ana", 1500)
                got = pg.evaluate("() => { const f = document.querySelector('[data-skribl-face][data-play=\"once\"]');"
                                  " return f ? { held: f.classList.contains('is-held'), live: f.classList.contains('is-live') } : null; }")
                close_ctx(ctx, pg)
                return got

            st, got = letter_state("open")
            check("as they open: a new letter draws itself", st == 200 and got == "playing", f"{st} {got}")
            st, got = letter_state("tap")
            check("When I tap: a new letter waits", st == 200 and got not in (None, "playing"), f"{st} {got}")
            got = answer_state("tap")
            check("When I tap: a drawn answer the page opens at waits", got not in (None, "playing"), str(got))
            got = answer_state("open")
            check("as they open: a drawn answer the page opens at draws itself", got == "playing", str(got))
            got = face_state("tap")
            check("When I tap: a face on a person's page rests finished (never held to draw)",
                  got == {"held": False, "live": False}, str(got))
            got = face_state("open")
            check("as they open: the face draws itself once", bool(got) and got["held"], str(got))
            set_watch(viv, "self", "open")
        except Exception as exc:
            stopped(8, exc)

    if part(7, "no page errors, no console errors and no CSP violations"):
        check("no page errors, no console errors and no CSP violations, on every page this suite opened",
              not ERRS, "; ".join(ERRS[:4]))

    b.close()

bad = [(n, d) for ok, n, d in results if not ok]
print("\n" + "=" * 62)
print(f"{len(results) - len(bad)}/{len(results)} passed"
      + (("  FAILURES: " + "; ".join(n for n, _ in bad)) if bad else ""))
sys.exit(1 if bad else 0)
