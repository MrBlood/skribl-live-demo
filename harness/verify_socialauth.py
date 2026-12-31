#!/usr/bin/env python3
"""Sign-in at /social: invite-only, with passkeys (docs/SOCIAL-SITE.md, phase 1,
piece 2; the owner's "all yes", Nov 10).

Through the demo's own app (app.py), booted here with what sign-in needs:
CSRF on (the site's people post from the Pad as themselves only then), a
first-invite code, the demo's stand-in identity with its key, and one trusted
proxy, so each section speaks from an address of its own (X-Forwarded-For)
and no section spends another's limits. Driven at http://localhost:<port>,
never 127.0.0.1: a passkey cannot belong to an IP address. Passkeys are made
and used by Chromium's own virtual authenticator (CDP WebAuthn), resident
keys and user verification on, as Face ID or Windows Hello would be.

   1. THE FIRST PERSON: SKRIBL_SOCIAL_FIRST_INVITE lets the first person in,
      as an admin, while the site has nobody, and never again; the code is
      in no log and no table (its hash is).
   2. JOIN: an invite link (from the CLI); 13 or older asked for kindly and
      required by the server; the handle's rules; a passkey made; signed in,
      You in the bar and on the rail (leading to their profile, piece 3).
   3. LINKS THAT DO NOT WORK: used, run out, revoked, never made: one kind
      card for all, one answer from the server.
   4. SIGN OUT, SIGN IN: nothing typed; the sign count stored and checked;
      user verification required; a new session id at sign-in.
   5. ONE SKRIBL, SHARED: the Pad posts as the signed-in person (the listing
      and the Gallery name them); signed out, the demo identity still works.
   6. INVITES ARE AN ADMIN'S: a join link and a recovery link, shown once;
      to anybody else the page is a 404 no different from a missing page.
   7. A RECOVERY LINK adds a passkey to the account it was made for, once.
   8. PASSKEYS ON YOU: rename; remove one, never the last; never another's.
   9. SIGN OUT EVERYWHERE ends another browser's session, and a copied cookie.
  10. DELETE MY ACCOUNT: what goes and what stays said first; the handle typed
      to confirm; the person, their passkeys and invites really gone.
  11. LIMITS: sign-ins, joins, link checks per address, and tries per invite,
      answer 429 past the limit.
  12. A STATE-CHANGING REQUEST WITHOUT THE TOKEN, or from another origin, is
      refused, and changes nothing.
  13. THE COOKIE: HttpOnly, SameSite=Lax, path /, Secure over HTTPS, 30 days,
      signed.
  14. THE SITE'S OWN MIGRATION CHAIN: empty to head on SQLite with its own
      version table (its posts with the eye's column since Nov 14, one plain
      ALTER TABLE on PostgreSQL, read offline; its bookmarks since Nov 14, a
      table and its indexes alone, read offline too; its reposts' table and
      columns; its mentions since Nov 15, a table and its indexes and the
      names' index, read offline too), Skribl's chain
      untouched in either order, no drift;
      gunicorn (as Render starts it) runs it, and one that fails is logged
      and the demo serves on.
  15. THE NEW SCREENS: every word at 4.5:1 on what is painted behind it,
      every target 44px, every text field 16px, phone and desk, light and dark.
  16. NO PAGE ERRORS AND NO CSP VIOLATIONS on any of it.
  21. YOUR SIGNED-IN DEVICES (N7, Dec 20): a row a sign-in, named from the
      browser's words, its days in its own zone; Settings' Signed in lists
      them; one signed out from another, never another's; signing out here
      ends every copy; a sign-in from before the list, last here moving on,
      30 days listed, swept after; everywhere and deleting take them all.
  22. IT IS YOU, SHOWN ONCE MORE (the security pass of Dec 24, S1): a passkey
      added or removed, the account deleted and an admin's sign-in link each
      ask that this browser showed one of the person's own passkeys within
      five minutes; a sign-in counts for its first five; ten minutes on, each
      door asks and nothing changes; somebody else's passkey proves nothing;
      the note is that browser's alone and runs out; in the page the press
      shows the passkey first and then goes as it always did; with the phone
      in somebody else's hands nothing goes (social/passkeys.py proved).

The layers (the site imports nothing of Skribl's but its documented names, and
Skribl never imports the site) stay verify_social's, section 8.

SOCIALAUTH_PART=<n>[,<m>] runs those sections only (calibration); a section
makes the people it needs. Every row was shown red by breaking one part and
green as built: DECISIONS.md, "Sign-in at /social".
"""
import base64
import hashlib
import hmac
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
import urllib.request
from http.cookiejar import CookieJar
from pathlib import Path

from assertions import make_check

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
PART = os.environ.get("SOCIALAUTH_PART", "")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nSOCIALAUTH {n} — {label}")
    return True


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence sign-in works.")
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


# ---- the demo's own server, with what sign-in needs ---------------------------
TMP = tempfile.mkdtemp(prefix="socialauth-")
DB = os.path.join(TMP, "site.db")
OWN = owndb.fresh(DB)
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
FIRST = "first-" + secrets.token_urlsafe(18)
DEMO_KEY = "demo-key-" + secrets.token_urlsafe(12)
ENV = dict(os.environ, DATABASE_URL=OWN.url, SECRET_KEY="verify-socialauth-" + secrets.token_hex(8),
           SKRIBL_CSRF_PROTECT="1", SKRIBL_SOCIAL_FIRST_INVITE=FIRST, SKRIBL_STAND_IN="0",
           SKRIBL_TRUSTED_PROXIES="1", SKRIBL_DEMO_IDENTITY="demo-owner", SKRIBL_DEMO_LOGIN_KEY=DEMO_KEY,
           SKRIBL_DEMO_IDENTITY_NAME="Demo Owner", SKRIBL_DEMO_INSECURE_COOKIE="1",
           SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000",
           # The site's own address, so a passkey from any other is refused
           # (section 18). Every other section is at localhost, as before.
           SKRIBL_SOCIAL_HOSTS="localhost")
for k in ("SKRIBL_SOCIAL", "SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES"):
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
ERRS = []          # page errors, console errors and CSP violations, from every page
WATCH = ("document.addEventListener('securitypolicyviolation', e => "
         "(window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));")
_addr = [0]


def address():
    """An address of its own, for one browser or one client: X-Forwarded-For."""
    _addr[0] += 1
    return f"10.{20 + _addr[0] // 250}.{_addr[0] % 250}.7"


# ---- the database and the CLI, as an operator has them -------------------------

def db(sql, args=(), write=False):
    con = OWN.connect()
    try:
        cur = con.execute(sql, args)
        rows = cur.fetchall()
        if write:
            con.commit()
        return rows
    finally:
        con.close()


def cli(*args):
    """`flask --app app social ...`, as from Render's shell: the last line it printed."""
    out = subprocess.run([sys.executable, "-m", "flask", "--app", "app", "social", *args, "--base", BASE],
                         cwd=ROOT, env=ENV, capture_output=True, text=True, timeout=120)
    if out.returncode:
        return None, (out.stderr or out.stdout).strip()[-300:]
    return out.stdout.strip().splitlines()[-1], out.stderr


def code_of(link):
    return link.split("#", 1)[1] if link and "#" in link else ""


def hashed(code):
    return hashlib.sha256(("invite|" + code).encode()).hexdigest()


# ---- a client without a browser (limits, tokens, cookie flags) ----------------

class Client:
    def __init__(self, xff=None, origin=BASE):
        self.jar = CookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar),
                                              _NoRedirect())
        self.xff = xff or address()
        self.origin = origin
        self.token = None

    def _req(self, method, path, body=None, headers=None, form=None):
        h = {"X-Forwarded-For": self.xff}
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
            with self.op.open(req, timeout=20) as r:
                return r.status, r.headers, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.headers, e.read().decode("utf-8", "replace")

    def get(self, path, headers=None):
        st, hd, text = self._req("GET", path, headers=headers)
        m = re.search(r'<meta name="social-csrf" content="([^"]+)"', text)
        if m:
            self.token = m.group(1)
        return st, hd, text

    def post(self, path, body=None, token=True, headers=None, form=None):
        h = dict(headers or {})
        if token and body is not None:
            h["X-Social-CSRF"] = self.token if token is True else token
        st, hd, text = self._req("POST", path, body=body, headers=h, form=form)
        try:
            return st, json.loads(text)
        except ValueError:
            return st, text

    def cookie(self, name="social_session"):
        return next((c for c in self.jar if c.name == name), None)

    def post_chunked(self, path, body):
        """A JSON post that declares no length (Transfer-Encoding: chunked):
        only what is read can tell how big it is."""
        raw = json.dumps(body).encode()
        h = {"X-Forwarded-For": self.xff, "Content-Type": "application/json", "Origin": self.origin,
             "X-Social-CSRF": self.token}
        req = urllib.request.Request(BASE + path, data=iter([raw[i:i + 8192] for i in range(0, len(raw), 8192)]),
                                     method="POST", headers=h)
        try:
            with self.op.open(req, timeout=20) as r:
                return r.status
        except urllib.error.HTTPError as e:
            return e.code


import urllib.parse  # noqa: E402


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **kw):
        return None


# ---- a browser with a passkey -------------------------------------------------

class Person:
    """One browser (a context, one page, its own virtual authenticator), from
    an address of its own."""

    def __init__(self, b, screen="phone", scheme="light", uv=True, **extra):
        self.xff = address()
        opts = dict(PHONE if screen == "phone" else DESK)
        opts.update(extra)          # a browser's own words and zone (section 21: user_agent, timezone_id)
        self.ctx = b.new_context(color_scheme=scheme, extra_http_headers={"X-Forwarded-For": self.xff}, **opts)
        self.ctx.add_init_script(WATCH)
        self.pg = self.ctx.new_page()
        tag = f"{screen}/{scheme}"
        self.pg.on("pageerror", lambda e: ERRS.append(f"{tag} pageerror: {e}"))
        self.pg.on("console", lambda m: ERRS.append(f"{tag} console {m.type}: {m.text[:160]}")
                   if m.type == "error" and "Failed to load resource" not in m.text else None)
        self.cdp = self.ctx.new_cdp_session(self.pg)
        self.cdp.send("WebAuthn.enable")
        self.aid = self.cdp.send("WebAuthn.addVirtualAuthenticator", {"options": {
            "protocol": "ctap2", "transport": "internal", "hasResidentKey": True,
            "hasUserVerification": True, "isUserVerified": uv,
            "automaticPresenceSimulation": True}})["authenticatorId"]
        self.handle = None

    def creds(self):
        return self.cdp.send("WebAuthn.getCredentials", {"authenticatorId": self.aid})["credentials"]

    def csp(self):
        try:
            return self.pg.evaluate("() => window.__csp || []")
        except Exception:
            return []

    def close(self):
        ERRS.extend(f"csp: {v}" for v in self.csp())
        self.ctx.close()

    def who(self):
        """The handle signed in here, as /you says it, or None."""
        r = self.ctx.request.get(BASE + "/you", max_redirects=0)
        if r.status != 200:
            return None
        m = re.search(r'<p class="page-sub">@([A-Za-z0-9_]+)</p>', r.text())
        return m.group(1) if m else None

    def cookie(self):
        return next((c for c in self.ctx.cookies(BASE) if c["name"] == "social_session"), None)


def session_data(cookie_value):
    """What the site's signed cookie carries (its payload is readable; its
    signature is what makes it the site's). itsdangerous marks a compressed
    payload with a leading dot."""
    import zlib
    try:
        packed = cookie_value.startswith(".")
        payload = cookie_value.lstrip(".").split(".")[0]
        raw = base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4))
        return json.loads(zlib.decompress(raw) if packed else raw)
    except Exception:
        return None


def pw_cookie(c):
    """A cookie Playwright read, in the shape it takes one back."""
    return {k: v for k, v in c.items() if k in ("name", "value", "domain", "path", "httpOnly", "sameSite",
                                                "secure", "expires")}


def link_state(pg):
    """A link page, once its code has been checked."""
    try:
        pg.wait_for_function("() => { const c = document.querySelector('[data-link]');"
                             " return !!c && !c.classList.contains('is-checking'); }", timeout=15000)
    except Exception:
        pass
    return pg.evaluate("""() => { const c = document.querySelector('[data-link]'); if (!c) return null;
        const ok = c.querySelector('[data-link-ok]'), gone = c.querySelector('[data-link-gone]');
        const first = c.querySelector('[data-link-first]'), who = c.querySelector('[data-link-handle]');
        return { ok: !!ok && !ok.hidden, gone: !!gone && !gone.hidden, first: !!first && !first.hidden,
                 handle: who ? who.textContent : null, checking: c.classList.contains('is-checking'),
                 words: gone && !gone.hidden ? gone.innerText.replace(/\\s+/g, ' ').trim() : '' }; }""")


SETTLED = """([start, sel]) => { try {
  if (location.pathname !== start) return true;
  const btn = document.querySelector(sel); if (!btn || btn.disabled) return false;
  return [...document.querySelectorAll('[data-err], [data-say], [data-link-gone]')].some(e => !e.hidden && e.textContent.trim());
} catch (e) { return false; } }"""


def press(p, sel, start):
    """Press a passkey button and wait for it to land somewhere or say why not."""
    p.pg.click(sel)
    try:
        p.pg.wait_for_function(SETTLED, arg=[start, sel], timeout=20000)
    except Exception:
        pass
    p.pg.wait_for_timeout(250)
    try:
        said = p.pg.evaluate("""() => ({ path: location.pathname,
            errs: Object.fromEntries([...document.querySelectorAll('[data-err]')].filter(e => !e.hidden)
                  .map(e => [e.getAttribute('data-err'), e.textContent.trim()])),
            say: [...document.querySelectorAll('[data-say]')].filter(e => !e.hidden).map(e => e.textContent.trim()).join(' ') })""")
    except Exception:
        said = {"path": None, "errs": {}, "say": ""}
    return said


def join(p, link, name, handle, age=True):
    p.pg.goto(link)
    state = link_state(p.pg)
    if not state or not state["ok"]:
        return {"path": None, "state": state, "errs": {}, "say": ""}
    p.pg.fill("#joinName", name)
    p.pg.fill("#joinHandle", handle)
    if age:
        p.pg.check("#joinAge")
    said = press(p, "form[data-passkey] button[type=submit]", "/join")
    said["state"] = state
    # JOINING LANDS ON THE FIRST STEPS (the owner's "All yes", Nov 29: first.py), signed in.
    if said["path"] == "/first":
        p.handle = handle
    return said


def signin(p):
    p.pg.goto(BASE + "/signin")
    return press(p, "[data-passkey=signin]", "/signin")


def text_of(pg, sel):
    """The first `sel`'s words, or "" when the page has none: a page that is
    not the one expected must read as a red row, not stop the suite."""
    try:
        loc = pg.locator(sel)
        return loc.first.text_content(timeout=3000) if loc.count() else ""
    except Exception:
        return ""


def sign_out_here(p, everywhere=False):
    """Press Settings' Sign out (its list's own; or Signed in's Sign out everywhere) and land wherever the site
    sends: a sign-out that does not happen shows red in its own row, rather
    than stopping the suite while it waits for a page that never comes."""
    p.pg.goto(BASE + "/you" + ("/signed-in" if everywhere else ""))
    sel = "form[action$='/signout" + ("/everywhere" if everywhere else "") + "'] button"
    try:
        with p.pg.expect_navigation(timeout=15000):
            p.pg.click(sel, timeout=5000)
    except Exception:
        pass
    try:
        p.pg.wait_for_load_state()
    except Exception:
        pass
    return p.pg.url


def new_member(b, handle, name=None, **kw):
    """Somebody who joined through a CLI-made invite, signed in, in a browser of their own."""
    link, _ = cli("invite")
    p = Person(b, **kw)
    said = join(p, link, name or handle.title(), handle)
    return p, said


_admin = {}


def admin(b):
    """The site's admin: the first person, made through the first invite while
    nobody is here (section 1 does it with its rows; a section run alone does
    it here), or a member made an admin in the table where somebody already is."""
    if "p" in _admin:
        return _admin["p"]
    p = Person(b)
    if not db("select id from social_people limit 1"):
        said = join(p, BASE + "/join#" + FIRST, "Mira Okafor", "mira")
    else:
        link, _ = cli("invite")
        said = join(p, link, "Admin Person", "admin_" + secrets.token_hex(3))
        db("update social_people set is_admin = true where handle_key = ?", (p.handle.lower(),), write=True)
    _admin["p"] = p
    _admin["said"] = said
    return p


def options(c, path, body):
    return c.post(path, body)


# ---- what is painted: the words, the targets, the fields ------------------------
READ = """() => {
  const rgba = s => { const m = (s.match(/[\\d.]+/g) || []).map(Number); return m.length >= 3 ? [m[0], m[1], m[2], m.length > 3 ? m[3] : 1] : null; };
  const lum = c => { const v = c.slice(0, 3).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
                     return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const ground = e => { const layers = [];
    for (let n = e; n; n = n.parentElement) { const b = rgba(getComputedStyle(n).backgroundColor);
      if (b && b[3] > 0) { layers.push(b); if (b[3] >= 1) break; } }
    let g = [255, 255, 255];
    for (let i = layers.length - 1; i >= 0; i--) { const l = layers[i]; g = [0, 1, 2].map(k => l[k] * l[3] + g[k] * (1 - l[3])); }
    return g; };
  // The site's own words and controls: Skribl's player and Gallery section
  // inside a page keep their own (verify_inline, verify_gallery).
  // Skribl's own parts keep their own (its player's box and its line under it: verify_inline's),
  // as verify_socialposts reads them; Home holds drawings since the site's people's show there.
  const SKRIBLS = '.skribl-inline, .skribl-inline-line, #skriblGallery';
  const out = { read: 0, low: [], small: [], fields: [], rings: [], ats: 0, lowest: 99, where: location.pathname };
  const roots = [...document.querySelectorAll('main, header.top, nav.nav')];
  roots.forEach(root => root.querySelectorAll('*').forEach(e => {
    if (!e.getClientRects().length || e.closest('[hidden], .words, .sr, ' + SKRIBLS)) return;
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (!own) return;
    const r = e.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) return;
    const c = document.elementFromPoint(Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), Math.min(innerHeight - 1, Math.max(0, r.top + r.height / 2)));
    if (!c || !(c === e || e.contains(c) || c.contains(e))) return;
    const st = getComputedStyle(e);
    if (+st.opacity === 0) return;
    const k = ratio(rgba(st.color), ground(e));
    out.read++; out.lowest = Math.min(out.lowest, Math.round(k * 100) / 100);
    if (k < 4.5) out.low.push((e.className || e.tagName) + ' "' + e.textContent.trim().slice(0, 24) + '" ' + k.toFixed(2));
  }));
  // A pill's option (Home's Following | Everyone: follows) is 36px to see and
  // 44px to a finger, by its band: it counts when a press at its middle and
  // 21px above and below lands on it.
  document.querySelectorAll('a[href], button, summary, label.check, input:not([type=hidden]):not([type=checkbox])').forEach(e => {
    if (!e.getClientRects().length || e.closest('[hidden], .words, #makeSheet, ' + SKRIBLS)) return;
    if (e.matches('input') && e.closest('.at')) { const a = e.closest('.at').getBoundingClientRect();
      if (a.height < 44) out.small.push('field ' + (e.id || e.name) + ' ' + Math.round(a.height)); }
    else { const r = e.getBoundingClientRect();
      if (e.matches('.fo-seg > button')) { const mid = r.left + r.width / 2, hit = d => { const x = document.elementFromPoint(mid, r.top + r.height / 2 + d); return !!x && (x === e || e.contains(x)); }; if (r.width >= 44 && hit(0) && hit(-21) && hit(21)) return; }
      if (r.width < 44 || r.height < 44) out.small.push((e.className || e.tagName) + ' "' + (e.textContent || e.value || '').trim().slice(0, 20) + '" ' + Math.round(r.width) + 'x' + Math.round(r.height)); }
  });
  document.querySelectorAll('input[type=text], input:not([type]), textarea, select').forEach(e => {
    if (!e.getClientRects().length) return;
    const fs = parseFloat(getComputedStyle(e).fontSize); if (fs < 16) out.fields.push((e.id || e.name) + ' ' + fs + 'px');
  });
  // AN @ FIELD IS ONE BOX: the @ box wears the field's ring, and the handle's
  // own input inside it none (it showed as a second line inside the box).
  document.querySelectorAll('.at input').forEach(e => {
    if (!e.getClientRects().length) return;
    out.ats++;
    const sh = getComputedStyle(e).boxShadow; if (sh && sh !== 'none') out.rings.push((e.id || e.name) + ' ' + sh);
  });
  return out; }"""


with sync_playwright() as p_:
    b = p_.chromium.launch()

    # ------------------------------------------------------------------ 1
    if part(1, "the first person: the first invite, while nobody is here, makes an admin, once"):
        nobody = not db("select id from social_people limit 1")
        stranger = Person(b)
        stranger.pg.goto(BASE + "/join#" + "x" * len(FIRST))
        wrong = link_state(stranger.pg)
        stranger.pg.goto(BASE + "/join#" + FIRST)
        right = link_state(stranger.pg)
        check("with nobody here, the first-invite code opens the join form, saying this account will look after the"
              " site; a code that is not it gets the kind card that the link does not work",
              nobody and right and right["ok"] and right["first"] and not right["gone"]
              and wrong and wrong["gone"] and not wrong["ok"],
              f"nobody {nobody}; the code {right}; another {wrong}")
        stranger.close()
        owner = admin(b)
        said = _admin.get("said") or {}
        made = owner.creds()
        # BLOOBY'S OWN ACCOUNT (first.py) is made by the site when the first person comes through the first steps:
        # never an admin, nobody's join.
        rows = db("select handle, is_admin, display_name from social_people where handle_key != 'blooby'")
        his = db("select is_admin from social_people where handle_key = 'blooby'")
        inv = owner.ctx.request.get(BASE + "/invites", max_redirects=0)
        bar = owner.pg.evaluate("() => [...document.querySelectorAll('nav.nav > a, nav.nav > button')]"
                                ".map(e => e.querySelector('.tab-name') ? e.querySelector('.tab-name').textContent.trim() : e.getAttribute('aria-label'))")
        check("joining with it makes the first person an admin: a resident passkey for this address made with the"
              " person verified, signed in on the first steps, You in the bar, and Invites theirs to open",
              said.get("path") == "/first" and len(made) == 1 and made[0]["isResidentCredential"]
              and made[0]["rpId"] == "localhost" and rows == [("mira", 1, "Mira Okafor")] and his in ([], [(0,)])
              and inv.status == 200 and bar[-1:] == ["You"] and owner.who() == "mira",
              f"landed {said.get('path')} {said.get('say')!r}; credentials {[(c['rpId'], c['isResidentCredential']) for c in made]};"
              f" people {rows}; invites {inv.status}; bar {bar}")
        late = Person(b)
        late.pg.goto(BASE + "/join#" + FIRST)
        again = link_state(late.pg)
        c = Client()
        c.get("/signin")
        st_check, j_check = c.post("/join/check", {"code": FIRST})
        st_opt, j_opt = c.post("/join/options", {"code": FIRST, "name": "Late", "handle": "late_one", "age13": True})
        check("never again: once somebody is here the code is a link that does not work, in a new browser too"
              " (the check answers 404, a join begun with it 410), and nobody else is made",
              again and again["gone"] and not again["ok"] and st_check == 404 and st_opt == 410
              and len(db("select id from social_people where handle_key != 'blooby'")) == 1,
              f"page {again}; check {st_check} {j_check}; options {st_opt} {j_opt}")
        late.close()
        spent = db("select kind, used_at is not null, used_by_id from social_invites where code_hash = ?", (hashed(FIRST),))
        raw = OWN.raw()      # the sqlite file itself, or every row of every table on PostgreSQL
        logged = open(LOG, encoding="utf-8", errors="replace").read()
        check("the code is in no table and no log line: its SHA-256 is the spent invite's, used by the first person",
              len(spent) == 1 and spent[0][0] == "join" and spent[0][1] == 1 and FIRST.encode() not in raw
              and FIRST not in logged,
              f"spent rows {spent}; in the database {FIRST.encode() in raw}; in the log {FIRST in logged}")

    # ------------------------------------------------------------------ 2
    if part(2, "join with an invite: 13 or older, the handle's rules, a passkey, signed in"):
        owner = admin(b)
        link, said_cli = cli("invite")
        check("`flask social invite` prints a whole join link on the address it is given, its code after the #",
              bool(link) and link.startswith(BASE + "/join#") and len(code_of(link)) >= 20,
              f"{link!r} {said_cli[-120:] if said_cli else ''}")
        p = Person(b)
        young = join(p, link, "Sam Young", "sam_young", age=False)
        check("the page asks kindly for 13 or older before any passkey is made, and makes none without it",
              young.get("path") == "/join" and "13" in young["errs"].get("age13", "")
              and "welcome to look around" in young["errs"].get("age13", "") and not p.creds(),
              f"{young}; credentials {len(p.creds())}")
        c = Client()
        c.get("/signin")
        code = code_of(link)
        st_age, j_age = c.post("/join/options", {"code": code, "name": "Sam", "handle": "sam_young", "age13": False})
        st_bad, j_bad = c.post("/join/options", {"code": code, "name": "Sam", "handle": "9lives", "age13": True})
        st_res, j_res = c.post("/join/options", {"code": code, "name": "Sam", "handle": "Admin", "age13": True})
        st_tak, j_tak = c.post("/join/options", {"code": code, "name": "Sam", "handle": "MIRA", "age13": True})
        st_nam, j_nam = c.post("/join/options", {"code": code, "name": "‮evil", "handle": "sam_ok", "age13": True})
        fields = lambda j: (j or {}).get("fields", {}) if isinstance(j, dict) else {}
        check("the server has the last word: no 13-or-older, a handle that does not start with a letter, one kept"
              " for the site, one taken however it is written, a name with an invisible control: each refused",
              st_age == 400 and fields(j_age).get("age13") == "age"
              and st_bad == 400 and fields(j_bad).get("handle") == "handle_shape"
              and st_res == 400 and fields(j_res).get("handle") == "handle_reserved"
              and st_tak == 400 and fields(j_tak).get("handle") == "handle_taken"
              and st_nam == 400 and fields(j_nam).get("name") == "name_chars",
              f"age {st_age} {j_age}; shape {st_bad} {j_bad}; reserved {st_res} {j_res}; taken {st_tak} {j_tak}; name {st_nam} {j_nam}")
        p.pg.goto(link)
        link_state(p.pg)
        p.pg.fill("#joinName", "Sam Young")
        p.pg.fill("#joinHandle", "Mira")
        p.pg.check("#joinAge")
        taken = press(p, "form[data-passkey] button[type=submit]", "/join")
        check("a handle somebody has is said under its field, kindly, with the handle in it",
              "@Mira" in taken["errs"].get("handle", "") and "Try another" in taken["errs"].get("handle", ""),
              str(taken))
        good = join(p, link, "Sam Young", "sam_young")
        made = p.creds()
        bar = p.pg.evaluate("() => [...document.querySelectorAll('nav.nav > a, nav.nav > button')].map(e => (e.querySelector('.tab-name') || e).textContent.trim())")
        spent = db("select i.used_at is not null, p.handle from social_invites i join social_people p on p.id = i.used_by_id"
                   " where i.code_hash = ?", (hashed(code),))
        check("a good join makes a resident passkey with the person verified, signs in on the first steps with You in"
              " the bar, and spends the invite on them",
              good.get("path") == "/first" and len(made) == 1 and made[0]["isResidentCredential"]
              and bar[-1:] == ["You"] and p.who() == "sam_young" and spent == [(1, "sam_young")],
              f"{good}; credentials {len(made)}; bar {bar}; spent {spent}")
        # WHAT JOINING AGREES TO (the owner's "all yes" to A, Nov 12): the line
        # on Join, painted, in its words, just above the rules' row; and the
        # row of somebody who joined keeps which Terms (rules.TERMS_VERSION,
        # read from the module, never typed here) and when they pressed Join.
        TERMS_VERSION = re.search(r'^TERMS_VERSION = "([^"]+)"', (ROOT / "social" / "rules.py").read_text(encoding="utf-8"),
                                  re.M).group(1)
        agreed = db("select terms_version, terms_agreed_at is not null from social_people where handle_key = ?",
                    ("sam_young",))
        fresh, _ = cli("invite")
        q = Person(b)
        q.pg.goto(fresh)
        link_state(q.pg)
        line = q.pg.evaluate("""() => { const p = document.querySelector('.link-ok p.legal-agree'), n = document.querySelector('.link-ok .legal-foot');
            if (!p || !n || !p.getClientRects().length) return null;
            const r = p.getBoundingClientRect(), f = n.getBoundingClientRect();
            const at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
            return { words: p.textContent.trim(), painted: !!at && (at === p || p.contains(at)),
                     gap: Math.round((f.top - r.bottom) * 10) / 10, px: parseFloat(getComputedStyle(p).fontSize) }; }""")
        q.close()
        check("Join says what joining agrees to, just above the rules (\"Joining means you agree to the Terms and the"
              " Community rules. Privacy says what we keep.\"), and the person's row keeps which Terms and when",
              bool(line) and line["painted"] and line["px"] >= 14 and 0 <= line["gap"] <= 8
              and line["words"] == "Joining means you agree to the Terms and the Community rules. Privacy says what we keep."
              and agreed == [(TERMS_VERSION, 1)],
              f"line {line}; row {agreed} (Terms {TERMS_VERSION})")
        desk = Person(b, screen="desk")
        desk.ctx.add_cookies([pw_cookie(p.cookie())])
        desk.pg.goto(BASE + "/")
        rail = desk.pg.evaluate("""() => { const y = document.querySelector('nav.nav .tab-you'); if (!y) return null;
            const r = y.getBoundingClientRect(), n = document.querySelector('nav.nav').getBoundingClientRect();
            return { who: y.querySelector('.tab-who') ? y.querySelector('.tab-who').innerText.replace(/\\s+/g, ' ').trim() : null,
                     foot: Math.round(n.bottom - r.bottom), href: y.getAttribute('href') }; }""")
        # You leads to the person's own profile since piece 3 (the account
        # page is its gear's, Settings); verify_socialprofile holds the rest.
        check("on a desk the rail's foot is You: the person's name and @handle, leading to their profile",
              bool(rail) and rail["who"] == "Sam Young @sam_young" and rail["href"] == "/@sam_young"
              and rail["foot"] < 60, str(rail))
        desk.close()
        nonadmin = p.ctx.request.get(BASE + "/invites", max_redirects=0)
        check("somebody who joined by invite is not an admin: Invites is a 404 to them",
              nonadmin.status == 404, str(nonadmin.status))
        _admin["member"] = p

    # ------------------------------------------------------------------ 3
    if part(3, "links that do not work: one kind card, one answer, whatever the reason"):
        owner = admin(b)
        used, _ = cli("invite")
        u = Person(b)
        join(u, used, "Used Once", "used_once")
        expired, _ = cli("invite")
        revoked, _ = cli("invite")
        owner.pg.goto(BASE + "/invites")
        rid = db("select public_id from social_invites where code_hash = ?", (hashed(code_of(revoked)),))[0][0]
        owner.pg.click(f"form[action$='/invites/{rid}/revoke'] button")
        owner.pg.wait_for_load_state()
        # Run out AFTER Invites was read: reading it deletes links that ran out
        # unused, and a deleted link is the never-made case, not this one.
        db("update social_invites set expires_at = '2020-01-01 00:00:00.000000' where code_hash = ?",
           (hashed(code_of(expired)),), write=True)
        ran_out = db("select count(*) from social_invites where code_hash = ? and used_at is null",
                     (hashed(code_of(expired)),))[0][0]
        never = BASE + "/join#" + secrets.token_urlsafe(16)
        rec_used, _ = cli("recover", "used_once")
        rv = Person(b)
        rv.pg.goto(rec_used)
        link_state(rv.pg)
        press(rv, "[data-passkey=recover]", "/recover")
        rv.close()
        seen, answers = {}, {}
        look = Person(b)
        c = Client()
        c.get("/signin")
        for name, link in (("used", used), ("expired", expired), ("revoked", revoked), ("never made", never),
                           ("recovery used", rec_used)):
            look.pg.goto(BASE + "/signin")
            look.pg.goto(link)
            seen[name] = link_state(look.pg)
            path = "/recover/check" if "/recover" in link else "/join/check"
            answers[name] = c.post(path, {"code": code_of(link)})
        words = {s["words"] for s in seen.values() if s}
        check("used, run out, revoked, never made, and a spent recovery link: each shows the one kind card"
              " (\"This link doesn't work anymore\", ask for a new one, Look around, Sign in), never the form",
              ran_out == 1 and all(s and s["gone"] and not s["ok"] for s in seen.values()) and len(words) == 1
              and "doesn’t work anymore" in next(iter(words)) and "Ask whoever sent it for a new one" in next(iter(words))
              and "Look around Blooby" in next(iter(words)),
              "; ".join(f"{k}: {v}" for k, v in seen.items())[:600])
        check("and the server answers each the same, 404 {\"error\": \"gone\"}: nothing tells a used code from one never made",
              all(st == 404 and j == {"error": "gone"} for st, j in answers.values()),
              str(answers))
        st_o, j_o = c.post("/join/options", {"code": code_of(used), "name": "Again", "handle": "again_x", "age13": True})
        check("a join begun on a spent invite is refused (410), and no person is made",
              st_o == 410 and not db("select id from social_people where handle_key = 'again_x'"), f"{st_o} {j_o}")
        # NO LINK AT ALL (the owner's yes to the four small fixes, Dec 11): the join page opened bare was told
        # "doesn't work anymore", about a link they never had. Now the truth, kindly, in the invites' own words.
        look.pg.goto(BASE + "/signin")
        look.pg.goto(BASE + "/join")
        link_state(look.pg)
        bare = look.pg.evaluate("""() => { const n = document.querySelector('[data-link-none]'), g = document.querySelector('[data-link-gone]'),
            ok = document.querySelector('[data-link-ok]'), c = document.querySelector('[data-link]');
            return { none: !!n && !n.hidden, gone: !!g && !g.hidden, ok: !!ok && !ok.hidden,
                     words: n && !n.hidden ? n.innerText.replace(/\\s+/g, ' ').trim() : '', named: c && c.getAttribute('aria-labelledby'),
                     links: n ? [...n.querySelectorAll('a')].map(a => [a.textContent.trim(), new URL(a.href).pathname]) : [] }; }""")
        check("the join page opened with no link at all says Blooby is invite-only for now, that a friend on Blooby"
              " can send one, and that looking around and making a drawing are for everyone; Look around and Sign in;"
              " never \"doesn't work anymore\", never the form",
              bare["none"] and not bare["gone"] and not bare["ok"] and bare["named"] == "noneTitle"
              and bare["words"].startswith("Blooby is invite-only for now A friend on Blooby can send you a link.")
              and "Looking around is for everyone, and so is making a drawing." in bare["words"]
              and bare["links"] == [["Look around Blooby", "/"], ["Sign in", "/signin"]],
              json.dumps(bare))
        look.close()
        u.close()

    # ------------------------------------------------------------------ 4
    if part(4, "sign out, and sign in with the passkey: nothing typed"):
        p, said = new_member(b, "nadia")
        before = p.cookie()
        sign_out_here(p)
        note = text_of(p.pg, ".note")
        # The sign-in page gives a signed-out browser a session id of its own
        # (its form's token is bound to it); the person is what must be gone.
        held = session_data((p.cookie() or {}).get("value", "")) or {}
        p.pg.goto(BASE + "/")
        bar = p.pg.evaluate("() => [...document.querySelectorAll('nav.nav > a, nav.nav > button')].map(e => (e.querySelector('.tab-name') || e).textContent.trim())")
        was = session_data(before["value"]) if before else {}
        check("Sign out (a button) ends this browser's sign-in: the cookie no longer carries the person, the page"
              " says so kindly, the bar says Sign in, and You sends to the sign-in page",
              said.get("path") == "/first" and (was or {}).get("p", "").startswith("site:") and "p" not in held
              and held.get("s") != (was or {}).get("s") and "signed out" in note
              and bar[-1:] == ["Sign in"] and p.who() is None,
              f"joined {said.get('path')}; cookie before {was} after {held}; note {note!r}; bar {bar}")
        p.pg.goto(BASE + "/signin")
        # THE SITE SAYS ITS OWN NAME (Nov 12: after the site became Blooby, two
        # places it names itself still said Skribl): sign-in's heading, signed
        # out, and the Invites line on Settings, for whoever runs the site.
        title = text_of(p.pg, "#siTitle").strip()
        boss = admin(b)
        boss.pg.goto(BASE + "/you")
        running = text_of(boss.pg, ".set-list a[href$='/running'] b").strip()
        boss.pg.goto(BASE + "/running")
        invites = (boss.pg.evaluate("""() => { const r = [...document.querySelectorAll('[aria-labelledby=runNeeds] .key')]
            .find(k => k.querySelector('a.btn') && new URL(k.querySelector('a.btn').href).pathname === '/invites');
            return r ? r.querySelector('.key-meta').textContent : ''; }""") or "").strip()
        check("where the site names itself it says Blooby, never Skribl: sign-in's heading, Settings' Running Blooby and its"
              " Invites line",
              title == "Sign in to Blooby" and running == "Running Blooby" and invites.startswith("Blooby is invite-only")
              and "Skribl" not in title + running + invites,
              f"heading {title!r}; row {running!r}; invites {invites!r}")
        pre = session_data((p.cookie() or {}).get("value", ""))
        pre_token = p.pg.get_attribute("meta[name=social-csrf]", "content")
        back = signin(p)
        post = session_data((p.cookie() or {}).get("value", ""))
        stored = db("select k.sign_count from social_passkeys k join social_people p on p.id = k.person_id where p.handle_key = 'nadia'")
        auth = p.creds()[0]["signCount"]
        check("Sign in with a passkey, nothing typed (the passkey says whose it is): signed in on Home, and the sign"
              " count stored is the authenticator's, which went up",
              back.get("path") == "/" and p.who() == "nadia" and stored == [(auth,)] and auth >= 2,
              f"{back}; stored {stored}; authenticator {auth}")
        replay = p.ctx.request.post(BASE + "/signout/everywhere", form={"csrf": pre_token},
                                    headers={"Origin": BASE}, max_redirects=0)
        check("signing in made a new session id (no fixation): the cookie's id is not the one from before, and a"
              " token from before no longer works (403, still signed in)",
              bool(pre and post) and pre.get("s") != post.get("s") and post.get("p", "").startswith("site:")
              and replay.status == 403 and p.who() == "nadia",
              f"before {pre and pre.get('s')}; after {post and post.get('s')}; old token {replay.status}")
        db("update social_passkeys set sign_count = 100000 where person_id = (select id from social_people where handle_key = 'nadia')", write=True)
        sign_out_here(p)
        cloned = signin(p)
        check("an authenticator whose count did not go up (a copied key) is refused, kindly, and nobody is signed in",
              cloned.get("path") == "/signin" and "didn’t check out" in cloned["say"] and p.who() is None,
              str(cloned))
        db("update social_passkeys set sign_count = 0 where person_id = (select id from social_people where handle_key = 'nadia')", write=True)
        # USER VERIFICATION IS REQUIRED BY THE SERVER, not only asked of the
        # browser: the page's own options are made to ask for less, and an
        # authenticator that does not verify the person answers them.
        lazy = Person(b, uv=False)
        lazy.cdp.send("WebAuthn.addCredential", {"authenticatorId": lazy.aid, "credential": {
            k: v for k, v in p.creds()[0].items() if k in ("credentialId", "isResidentCredential", "rpId",
                                                             "privateKey", "userHandle", "signCount")}})
        lazy.pg.add_init_script("""(() => { const get = navigator.credentials.get.bind(navigator.credentials);
            navigator.credentials.get = (o) => { if (o && o.publicKey) o.publicKey.userVerification = 'discouraged'; return get(o); }; })();""")
        unverified = signin(lazy)
        check("a passkey answered without the person verified (no Face ID, no PIN) is refused by the server",
              unverified.get("path") == "/signin" and lazy.who() is None and "didn’t check out" in unverified["say"],
              str(unverified))
        lazy.close()
        # SOMEBODY WITH NO PASSKEY HERE YET (the owner's first evening, Nov
        # 10: an invite code taken for a passkey, Sign in pressed, and the
        # phone with nothing to offer). The words say where joining starts.
        stranger = Person(b)
        nothing = signin(stranger)
        check("Sign in with no passkey here yet says where joining starts: \"Haven’t joined yet? Open the invite"
              " link you were sent.\"",
              nothing.get("path") == "/signin" and stranger.who() is None and not stranger.creds()
              and "Haven’t joined yet? Open the invite link you were sent." in nothing["say"],
              str(nothing))
        stranger.close()
        p.close()

    # ------------------------------------------------------------------ 5
    if part(5, "one Skribl, shared: the Pad posts as the signed-in person; the demo identity still works"):
        import browsing  # noqa: E402

        def draw(pg):
            box = pg.locator("#canvas").bounding_box()
            cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
            pg.mouse.move(cx - 100, cy)
            pg.mouse.down()
            for i in range(30):
                pg.mouse.move(cx - 100 + i * 7, cy + (i % 5) * 6)
                pg.wait_for_timeout(15)
            pg.mouse.up()
            pg.wait_for_timeout(400)

        def pad_post(ctx, title):
            """A drawing posted through the Pad's own Post sheet, ticked for the
            Gallery, by whoever `ctx`'s cookies say is signed in. A fresh
            browser carrying those cookies: the Pad keeps a draft of the last
            drawing, and a stroke over a kept drawing starts no new take."""
            fresh = b.new_context(**DESK, extra_http_headers={"X-Forwarded-For": address()})
            fresh.add_cookies([pw_cookie(c) for c in ctx.cookies(BASE)])
            try:
                return _pad_post(fresh, title)
            finally:
                fresh.close()

        def _pad_post(ctx, title):
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: ERRS.append(f"pad pageerror: {e}"))
            browsing.goto(pg, BASE, "/skribl-pad")
            pg.evaluate("() => { try { localStorage.clear(); } catch (e) {} if (window.SkriblHints) window.SkriblHints.hide(); }")
            draw(pg)
            pg.click("#recordBtn")
            pg.wait_for_timeout(400)
            pg.click("#postBtn")
            pg.wait_for_timeout(500)
            pg.fill("#postTitleInput", title)
            if pg.evaluate("() => !!document.getElementById('postPublicInput')"):
                pg.click(".post-check")
            got = browsing.submit_post(pg)
            pg.close()
            return got

        def flip_post(ctx, title):
            """The same through Flip's own Post sheet (Pad and Flip move together)."""
            fresh = b.new_context(**DESK, extra_http_headers={"X-Forwarded-For": address()})
            fresh.add_cookies([pw_cookie(c) for c in ctx.cookies(BASE)])
            pg = fresh.new_page()
            pg.on("pageerror", lambda e: ERRS.append(f"flip pageerror: {e}"))
            try:
                browsing.goto(pg, BASE, "/flip")
                pg.evaluate("() => { try { localStorage.clear(); } catch (e) {} if (window.SkriblHints) window.SkriblHints.hide(); }")
                box = pg.locator("#pad").bounding_box()
                cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
                pg.mouse.move(cx - 100, cy)
                pg.mouse.down()
                for i in range(30):
                    pg.mouse.move(cx - 100 + i * 7, cy + (i % 5) * 6)
                    pg.wait_for_timeout(15)
                pg.mouse.up()
                pg.wait_for_timeout(400)
                pg.click("#postBtn")
                pg.wait_for_timeout(500)
                pg.fill("#postTitleInput", title)
                if pg.evaluate("() => !!document.getElementById('postPublicInput')"):
                    pg.click("#postSheet .post-check")
                with pg.expect_response(lambda r: r.request.method == "POST"
                                        and r.url.split("?")[0].endswith("/api/skribls"), timeout=20000) as got:
                    pg.click("#postSubmitBtn")
                return got.value.status
            except Exception as exc:
                return f"no post: {str(exc).splitlines()[0][:120]}"
            finally:
                fresh.close()

        def listed(title):
            with urllib.request.urlopen(BASE + "/api/skribls?limit=50", timeout=20) as r:
                items = json.loads(r.read().decode())["items"]
            return next((i for i in items if i.get("title") == title), None)

        p, _ = new_member(b, "priya", "Priya Raman", screen="desk")
        tag = secrets.token_hex(3)
        got = pad_post(p.ctx, "Priya's skribl " + tag)
        item = listed("Priya's skribl " + tag)
        pid = db("select public_id from social_people where handle_key = 'priya'")[0][0]
        author = (item or {}).get("author") or {}
        check("signed in to the site, the Pad's own Post sheet posts as the person: Skribl's listing names them,"
              " their public id (site:...) as the author, with their handle and name",
              got.get("status") == 201 and author.get("id") == pid and pid.startswith("site:")
              and author.get("username") == "priya" and author.get("display_name") == "Priya Raman",
              f"post {got.get('status')} {got.get('label')!r}; author {author}; person {pid}")
        flipped = flip_post(p.ctx, "Priya's flip " + tag)
        f_author = ((listed("Priya's flip " + tag) or {}).get("author") or {})
        check("and Flip's own Post sheet posts as them too (Pad and Flip move together)",
              flipped == 201 and f_author.get("id") == pid and f_author.get("username") == "priya",
              f"post {flipped}; author {f_author}")
        # A Gallery card of Skribl's own, signed out: on Skribl's /gallery, the
        # one page that shows them since the site's first visit became the
        # Gallery's six newest (Nov 14; Explore's were until the map's step 3,
        # her own page's until its step 4). The site's author resolver names
        # its people on every page of this app.
        oc = b.new_context(**DESK, extra_http_headers={"X-Forwarded-For": address()})
        g = oc.new_page()
        g.goto(BASE + "/gallery")
        try:
            g.wait_for_function("(t) => [...document.querySelectorAll('#skriblGallery .tile')].some(x => x.textContent.includes(t))",
                                arg="Priya's skribl " + tag, timeout=15000)
        except Exception:
            pass
        card = g.evaluate("""(t) => { const tile = [...document.querySelectorAll('#skriblGallery .tile')].find(x => x.textContent.includes(t));
            return tile ? (tile.querySelector('.tauth') || tile).innerText.replace(/\\s+/g, ' ').trim() : null; }""",
                          "Priya's skribl " + tag)
        check("and a Gallery card of Skribl's (its own /gallery's) says who drew it: their name and @handle",
              bool(card) and "Priya Raman" in card and "@priya" in card, str(card))
        oc.close()
        sign_out_here(p)
        anon = pad_post(p.ctx, "Nobody's skribl " + tag)
        a_item = listed("Nobody's skribl " + tag)
        demo = b.new_context(**DESK, extra_http_headers={"X-Forwarded-For": address()})
        dpg = demo.new_page()
        dpg.goto(BASE + "/demo-login")
        dpg.fill("#key", DEMO_KEY)
        dpg.click("form[action='/demo-login'] button")
        dpg.wait_for_load_state()
        dgot = pad_post(demo, "Demo's skribl " + tag)
        d_item = listed("Demo's skribl " + tag)
        check("signed out of the site, the demo's own identity still works (its key posted at /demo-login, its"
              " posts its own), and with nobody signed in at all a post is nobody's",
              anon.get("status") == 201 and a_item is not None and (a_item.get("author") or {}).get("id") is None
              and dgot.get("status") == 201 and ((d_item or {}).get("author") or {}).get("id") == "demo-owner"
              and ((d_item or {}).get("author") or {}).get("display_name") == "Demo Owner",
              f"signed out {anon.get('status')} {(a_item or {}).get('author')}; demo {dgot.get('status')} {(d_item or {}).get('author')}")
        demo.close()
        p.close()

    # ------------------------------------------------------------------ 6
    if part(6, "invites are an admin's: a join link and a recovery link, shown once; a 404 to anybody else"):
        owner = admin(b)
        if "member" not in _admin:
            _admin["member"], _ = new_member(b, "sam_young", "Sam Young")
        member = _admin["member"]
        owner.pg.goto(BASE + "/invites")
        owner.pg.click("form[action$='/invites'] button[type=submit]")
        owner.pg.wait_for_load_state()
        join_link = owner.pg.input_value("[data-made-link]")
        listed_join = owner.pg.evaluate("() => [...document.querySelectorAll('.links .key-name')].map(e => e.textContent.trim())")
        owner.pg.goto(BASE + "/invites")
        owner.pg.fill("#recHandle", "@" + member.handle)
        # THE PRESS BRINGS ITS PAGE A MOMENT LATER (the passkey is shown first, section 22; passkey.js data-prove):
        # the page the press brings is waited for, by name, here and at each of the doors below.
        with owner.pg.expect_navigation(timeout=20000):
            owner.pg.click("form[action$='/invites/recover'] button[type=submit]")
        owner.pg.wait_for_load_state()
        rec_link = owner.pg.input_value("[data-made-link]")
        rec_title = text_of(owner.pg, "#madeTitle")
        listed_rec = owner.pg.evaluate("() => [...document.querySelectorAll('.links .key-name')].map(e => e.textContent.trim())")
        owner.pg.goto(BASE + "/invites")
        shown_again = owner.pg.evaluate("(c) => document.body.innerHTML.includes(c)", code_of(rec_link))
        rows = db("select kind, julianday(expires_at) - julianday(created_at), for_person_id is not null from social_invites"
                  " where code_hash in (?, ?)", (hashed(code_of(join_link)), hashed(code_of(rec_link))))
        check("an admin makes a join link (once, 14 days) and a recovery link for a named person (once, an hour):"
              " each shown once, its code after the #, listed as waiting, never shown again",
              join_link.startswith(BASE + "/join#") and rec_link.startswith(BASE + "/recover#")
              and f"@{member.handle}" in rec_title and "Invite link" in listed_join
              and f"Sign-in link for @{member.handle}" in listed_rec and not shown_again
              and sorted((k, round(d * 24, 2), f) for k, d, f in rows) == [("join", 336.0, 0), ("recover", 1.0, 1)],
              f"join {join_link[:60]}; recovery {rec_link[:60]} {rec_title!r}; waiting {listed_rec}; again {shown_again}; rows {rows}")
        _admin["rec_link"] = rec_link
        owner.pg.fill("#recHandle", "nobody_here")
        with owner.pg.expect_navigation(timeout=20000):
            owner.pg.click("form[action$='/invites/recover'] button[type=submit]")
        owner.pg.wait_for_load_state()
        unknown = text_of(owner.pg, ".note")
        check("a recovery link for a handle nobody has makes nothing, and says so kindly",
              "No one has the handle @nobody_here" in unknown and not owner.pg.locator("[data-made-link]").count(),
              unknown)

        #: What a browser says when a person goes somewhere: the site answers
        #: that with its kind page for a wrong address (since Nov 21), and a
        #: script's ask (the two rows above it) with the bare 404 as before.
        BROWSER = {"Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"}

        def same_as_missing(req, token):
            """Invites asked for, beside a page that is not there: status,
            words and headers (all but the date and the length). A BROWSER'S
            ASK TOO, and Your reports with it: there both are the site's kind
            page, each drawn with a nonce of its own (in its one inline
            script and in its policy's header), so each answer's own nonce
            is read off its header and taken out of both before they are
            laid side by side. Nothing else is taken out."""
            out = []
            for method, hidden, missing in (("GET", "/invites", "/no-such-page"),
                                            ("POST", "/invites", "/no-such-page"),
                                            ("POST", "/invites/recover", "/no-such/page"),
                                            ("GET, as a browser", "/invites", "/no-such-page"),
                                            ("GET, as a browser", "/reports", "/no-such/page")):
                if method == "GET":
                    a, m = req.get(BASE + hidden, max_redirects=0), req.get(BASE + missing, max_redirects=0)
                elif method == "GET, as a browser":
                    a = req.get(BASE + hidden, headers=BROWSER, max_redirects=0)
                    m = req.get(BASE + missing, headers=BROWSER, max_redirects=0)
                else:
                    form = {"csrf": token, "handle": "sam_young"}
                    a = req.post(BASE + hidden, form=form, headers={"Origin": BASE}, max_redirects=0)
                    m = req.post(BASE + missing, form=form, headers={"Origin": BASE}, max_redirects=0)
                sides = []
                for r in (a, m):
                    heads = {k: v for k, v in r.headers.items() if k not in ("date", "set-cookie", "content-length")}
                    words = r.text()
                    nonce = re.search(r"'nonce-([^']+)'", heads.get("content-security-policy", ""))
                    if nonce:
                        words = words.replace(nonce.group(1), "(its nonce)")
                        heads = {k: v.replace(nonce.group(1), "(its nonce)") for k, v in heads.items()}
                    sides.append((words, heads))
                (wa, ha), (wm, hm) = sides
                # the page is asked for by name where a browser asks, and is not there where a script does
                drawn = ("si-card" in wa and "That page isn’t here" in wa) == (method == "GET, as a browser")
                out.append((method, hidden, a.status, m.status, wa == wm and drawn, ha == hm,
                            sorted(k for k in set(ha) | set(hm) if ha.get(k) != hm.get(k))))
            return out

        member.pg.goto(BASE + "/you")
        member_token = member.pg.get_attribute("meta[name=social-csrf]", "content")
        stranger = Person(b)
        stranger.pg.goto(BASE + "/signin")
        stranger_token = stranger.pg.get_attribute("meta[name=social-csrf]", "content")
        as_member = same_as_missing(member.ctx.request, member_token)
        as_stranger = same_as_missing(stranger.ctx.request, stranger_token)
        stranger.close()
        ok = all(a == 404 and m == 404 and body and heads for _, _, a, m, body, heads, _ in as_member + as_stranger)
        check("to a member and to somebody signed out, Invites (the page and both of its forms) is a 404 the same as"
              " a page that is not there: the same status, the same words, the same headers; and gone to in a browser,"
              " Invites and Your reports are the wrong address's own kind page, word for word and header for header",
              ok and bool(member_token), f"member {as_member}; signed out {as_stranger}")
        made_by = db("select count(*) from social_invites where created_by_id = (select id from social_people where handle_key = ?)",
                     (member.handle.lower(),))[0][0]
        check("and nothing was made by them", made_by == 0, str(made_by))

    # ------------------------------------------------------------------ 7
    if part(7, "a recovery link adds a passkey to the account it was made for, once"):
        owner = admin(b)
        target, _ = new_member(b, "rosa", "Rosa Lima")
        before = {h: n for h, n in db("select p.handle, count(k.id) from social_people p left join social_passkeys k"
                                       " on k.person_id = p.id group by p.id")}
        link, _ = cli("recover", "rosa")
        check("`flask social recover HANDLE` prints a recovery link for that person (for the admin who lost every"
              " passkey: Render's shell)", bool(link) and link.startswith(BASE + "/recover#"), str(link))
        fresh = Person(b)
        fresh.pg.goto(link)
        st = link_state(fresh.pg)
        got = press(fresh, "[data-passkey=recover]", "/recover")
        after = {h: n for h, n in db("select p.handle, count(k.id) from social_people p left join social_passkeys k"
                                      " on k.person_id = p.id group by p.id")}
        handle_bytes = db("select user_handle from social_people where handle_key = 'rosa'")[0][0]
        made = fresh.creds()
        check("in a browser with no passkey, the link names whose account it is for, makes a passkey there, and signs"
              " in as them: Rosa has one more, nobody else has any more, and the new passkey carries her account's handle",
              st and st["ok"] and st["handle"] == "@rosa" and got.get("path") == "/you/passkeys" and fresh.who() == "rosa"
              and after["rosa"] == before["rosa"] + 1
              and all(after[h] == n for h, n in before.items() if h != "rosa")
              and len(made) == 1 and base64.b64decode(made[0]["userHandle"]) == handle_bytes,
              f"page {st}; landed {got}; before {before}; after {after}")
        again = Person(b)
        again.pg.goto(link)
        spent = link_state(again.pg)
        check("the recovery link is spent: opened again, it is the kind card", spent and spent["gone"], str(spent))
        again.close()
        sign_out_here(fresh)
        back = signin(fresh)
        check("and the new passkey signs Rosa in on its own", back.get("path") == "/" and fresh.who() == "rosa",
              str(back))
        _admin["rosa"] = (target, fresh)

    # ------------------------------------------------------------------ 8
    if part(8, "passkeys on You: rename, remove one but never the last, never another's"):
        if "rosa" not in _admin:
            target, _ = new_member(b, "rosa", "Rosa Lima")
            link, _ = cli("recover", "rosa")
            fresh = Person(b)
            fresh.pg.goto(link)
            link_state(fresh.pg)
            press(fresh, "[data-passkey=recover]", "/recover")
            _admin["rosa"] = (target, fresh)
        target, fresh = _admin["rosa"]
        pg = target.pg
        pg.goto(BASE + "/you/passkeys")
        # Your passkeys' own list: Signing out's devices wear the same rows (N7).
        names = pg.evaluate("() => [...document.querySelectorAll('ul.keys:not(.devices) .key-name')].map(e => e.textContent.trim())")
        pg.click(".key:first-child .key-more summary >> text=Rename")
        pg.fill(".key:first-child .key-form input[name=nickname]", "Rosa's phone")
        pg.click(".key:first-child .key-form button[type=submit]")
        pg.wait_for_url("**/you/passkeys?note=renamed")
        renamed = pg.evaluate("() => [...document.querySelectorAll('ul.keys:not(.devices) .key-name')].map(e => e.textContent.trim())")
        check("a passkey is renamed in place, and the list says the new name",
              len(names) == 2 and renamed[0] == "Rosa's phone", f"{names} -> {renamed}")
        others = db("select k.public_id from social_passkeys k join social_people p on p.id = k.person_id where p.handle_key != 'rosa' limit 1")
        if not others:
            kai, _ = new_member(b, "kai", "Kai Lee")
            kai.close()
            others = db("select k.public_id from social_passkeys k join social_people p on p.id = k.person_id where p.handle_key = 'kai'")
        token = pg.get_attribute("meta[name=social-csrf]", "content")
        if others:
            foreign = pg.request.post(BASE + f"/you/passkeys/{others[0][0]}/remove", form={"csrf": token},
                                      headers={"Origin": BASE}, max_redirects=0)
            still = db("select count(*) from social_passkeys where public_id = ?", (others[0][0],))[0][0]
        else:
            foreign, still = None, None
        check("another person's passkey cannot be removed from your page: 404, and it stays",
              foreign is not None and foreign.status == 404 and still == 1, f"{foreign and foreign.status} {still}")
        second = db("select k.public_id, k.credential_id from social_passkeys k join social_people p on p.id = k.person_id"
                    " where p.handle_key = 'rosa' order by k.id desc limit 1")[0]
        pg.click(f".key:has(form[action$='/{second[0]}/remove']) .key-more summary >> text=Remove")
        pg.click(f"form[action$='/{second[0]}/remove'] button[type=submit]")
        pg.wait_for_url("**/you/passkeys?note=removed")
        left = db("select count(*) from social_passkeys k join social_people p on p.id = k.person_id where p.handle_key = 'rosa'")[0][0]
        sign_out_here(fresh)
        gone = signin(fresh)
        check("one of two is removed: gone from the list and the table, and that passkey no longer signs anybody in"
              " (the page says the passkey is not on an account here anymore)",
              left == 1 and gone.get("path") == "/signin" and "isn’t on an account here anymore" in gone["say"]
              and fresh.who() is None, f"left {left}; signing in with it: {gone}")
        pg.goto(BASE + "/you/passkeys")
        last = pg.evaluate("() => ({ remove: document.querySelectorAll('form[action$=\"/remove\"]').length,"
                           " note: (document.querySelector('.key-last') || {}).textContent || '' })")
        only = db("select k.public_id from social_passkeys k join social_people p on p.id = k.person_id where p.handle_key = 'rosa'")[0][0]
        token = pg.get_attribute("meta[name=social-csrf]", "content")
        forced = pg.request.post(BASE + f"/you/passkeys/{only}/remove", form={"csrf": token},
                                 headers={"Origin": BASE}, max_redirects=0)
        kept = db("select count(*) from social_passkeys where public_id = ?", (only,))[0][0]
        check("the last passkey stays: it has no Remove, the page says why, and a remove sent anyway is turned away"
              " with that note, the passkey kept",
              last["remove"] == 0 and "only passkey" in last["note"] and forced.status == 303
              and "note=last" in forced.headers.get("location", "") and kept == 1,
              f"{last}; forced {forced.status} {forced.headers.get('location')}; kept {kept}")
        fresh.close()

    # ------------------------------------------------------------------ 9
    if part(9, "sign out everywhere ends another browser's session, and a copied cookie"):
        a, _ = new_member(b, "theo", "Theo Lind")
        # Another browser, signed in by its own passkey ceremony: the same
        # passkey, as a synced one would be on a second device.
        bee = Person(b, screen="desk")
        bee.cdp.send("WebAuthn.addCredential", {"authenticatorId": bee.aid, "credential": {
            k: v for k, v in a.creds()[0].items() if k in ("credentialId", "isResidentCredential", "rpId",
                                                             "privateKey", "userHandle", "signCount")}})
        both = signin(bee)
        copied = dict(a.cookie())
        drafts_before = bee.ctx.request.get(BASE + "/api/drafts")
        sign_out_here(a, everywhere=True)
        note = text_of(a.pg, ".note")
        bee.pg.goto(BASE + "/you")
        bee_at = bee.pg.url
        drafts_after = bee.ctx.request.get(BASE + "/api/drafts")
        thief = b.new_context(**DESK, extra_http_headers={"X-Forwarded-For": address()})
        thief.add_cookies([pw_cookie(copied)])
        stolen = thief.request.get(BASE + "/you", max_redirects=0)
        check("Sign out everywhere, pressed in one browser, signs out that browser (it says so) and another browser"
              " signed in by its own passkey, on the site and to Skribl (its drafts list answers 401 now), and a cookie"
              " copied before it is nobody's",
              both.get("path") == "/" and drafts_before.status == 200 and "everywhere" in note
              and "/signin" in bee_at and drafts_after.status == 401 and stolen.status == 303
              and a.who() is None,
              f"B signed in {both.get('path')}; drafts before {drafts_before.status} after {drafts_after.status};"
              f" note {note!r}; B now {bee_at}; copied cookie {stolen.status}")
        thief.close()
        bee.close()
        a.close()

    # ------------------------------------------------------------------ 10
    if part(10, "delete my account: what goes said first, a copy offered; really gone, drafts and drawings too"):
        owner = admin(b)
        p, _ = new_member(b, "zoe", "Zoe Park")
        pid = db("select id, public_id from social_people where handle_key = 'zoe'")[0]
        # An admin, so there are invite links of theirs to see go with them.
        db("update social_people set is_admin = true where id = ?", (pid[0],), write=True)
        p.pg.goto(BASE + "/invites")
        p.pg.click("form[action$='/invites'] button[type=submit]")
        p.pg.wait_for_load_state()
        made = p.pg.input_value("[data-made-link]")
        link, _ = cli("recover", "zoe")
        # WHAT SKRIBL KEEPS FOR HER GOES TOO (B: the owner's "All yes", Dec 16):
        # a draft in her Studio, a drawing in no post shown to everybody, one
        # kept private, and a paper she drew and kept, each through Skribl's own
        # API as the editors save them; the admin's own drawing stays.
        drawn = {"version": 2, "schemaVersion": 2, "playbackMode": "replay",
                 "canvasSize": {"cssWidth": 816, "cssHeight": 612},
                 "frames": [{"strokes": [{"x": 300 + i * 8, "y": 300 + (i % 7) * 9, "color": "#7c5cff", "size": 8,
                                          "t": i * 30, "start": i == 0} for i in range(30)], "strokeGroups": [30]}]}

        def keep(who, path, body):
            who.ctx.request.get(BASE + "/api/skribls?limit=1")
            tok = next((c["value"] for c in who.ctx.cookies(BASE) if c["name"] == "skribl_csrf"), "")
            return who.ctx.request.post(BASE + path, data=json.dumps(body),
                                        headers={"Content-Type": "application/json", "X-Skribl-CSRF": tok}).status
        paper = p.pg.evaluate("""() => { const c = document.createElement('canvas'); c.width = 400; c.height = 300;
          const x = c.getContext('2d'); x.fillStyle = '#fc8'; x.fillRect(0, 0, 400, 300);
          const t = document.createElement('canvas'); t.width = 80; t.height = 60; t.getContext('2d').drawImage(c, 0, 0, 80, 60);
          return { picture: c.toDataURL('image/jpeg', 0.9), thumbnail: t.toDataURL('image/jpeg', 0.8) }; }""")
        ivy, _ = new_member(b, "ivy", "Ivy Moss")
        kept = [keep(p, "/api/drafts", {"kind": "pad", "title": "Zoe's draft", "payload": drawn}),
                keep(p, "/api/skribls", dict(drawn, title="Zoe's, shown", visibility="public")),
                keep(p, "/api/skribls", dict(drawn, title="Zoe's, kept private", visibility="private")),
                keep(p, "/api/papers", paper),
                keep(ivy, "/api/skribls", dict(drawn, title="Ivy's own", visibility="public")),
                keep(ivy, "/api/drafts", {"kind": "pad", "title": "Ivy's draft", "payload": drawn})]
        zoe_id = pid[1]
        ivy_id = db("select public_id from social_people where handle_key = 'ivy'")[0][0]
        check("(setup) Zoe's draft, her two drawings in no post (one shown, one private) and her kept paper, and"
              " Ivy's own drawing and draft, each saved through Skribl's own API",
              kept == [201, 201, 201, 201, 201, 201], str(kept))
        p.pg.goto(BASE + "/you/delete")
        page = p.pg.evaluate("() => document.querySelector('main').innerText.replace(/\\s+/g, ' ')")
        studio = p.pg.evaluate("() => [...document.querySelectorAll('main a.btn')].filter(a =>"
                               " a.textContent.trim() === 'Open your Studio').map(a => a.getAttribute('href'))")
        check("the confirm says what goes (the account, its name and handle, its passkeys, the invite links made, her"
              " drafts in the Studio and her drawings in no post, each counted, the private one too) and offers a"
              " copy first, in the Studio (B: the owner's \"All yes\", Dec 16)",
              "Your account: your name, Zoe Park, and your handle, @zoe" in page and "Your passkeys (1)" in page
              and "invite links you made that nobody has used yet (1)" in page
              and "Your drafts in the Studio (1)" in page and "Your drawings that aren’t in a post (2)" in page
              and "Want a copy of something first?" in page
              and "Open it in your Studio and export it from the Pad before you go. Nothing of yours is left behind."
              in page and studio == ["/studio"] and "stay" not in page, f"{studio} {page[:600]}")
        p.pg.fill("#delConfirm", "zoey")
        with p.pg.expect_navigation(timeout=20000):
            p.pg.click("form[action$='/you/delete'] button[type=submit]")
        p.pg.wait_for_load_state()
        wrong = text_of(p.pg, ".err")
        still = db("select count(*) from social_people where id = ?", (pid[0],))[0][0]
        check("a handle typed wrong deletes nothing and says what to type, kindly",
              "Type @zoe to confirm" in wrong and still == 1, f"{wrong!r} {still}")
        p.pg.fill("#delConfirm", "@zoe")
        with p.pg.expect_navigation(timeout=20000):
            p.pg.click("form[action$='/you/delete'] button[type=submit]")
        p.pg.wait_for_load_state()
        title = text_of(p.pg, "h1")
        left = {t: db(f"select count(*) from {t} where {w}", a)[0][0] for t, w, a in (
            ("social_people", "id = ?", (pid[0],)),
            ("social_passkeys", "person_id = ?", (pid[0],)),
            ("social_invites", "created_by_id = ? or for_person_id = ? or used_by_id = ?", (pid[0],) * 3),
            ("social_challenges", "person_id = ?", (pid[0],)))}
        skribl_left = {t: db(f"select count(*) from {t} where user_id = ?", (zoe_id,))[0][0]
                       for t in ("skribl_drafts", "skribl_posts", "skribl_papers")}
        ivys = [db(f"select count(*) from {t} where user_id = ?", (ivy_id,))[0][0] for t in ("skribl_posts", "skribl_drafts")]
        check("...and they go with her: her draft, both drawings in no post (the private one too) and her kept paper"
              " are gone from Skribl's tables; Ivy's own drawing and draft stay",
              all(v == 0 for v in skribl_left.values()) and ivys == [1, 1], f"left {skribl_left}; Ivy's {ivys}")
        ivy.close()
        p.pg.goto(BASE + "/signin")
        after = signin(p)
        dead = Person(b)
        dead.pg.goto(made)
        dead_link = link_state(dead.pg)
        dead.close()
        check("the right handle deletes for real: the person, their passkey, the invite they came in by, the links"
              " they made and the recovery link for them are gone from the tables; their passkey signs nobody in, and"
              " the link they made no longer works",
              "deleted" in title and all(v == 0 for v in left.values()) and after.get("path") == "/signin"
              and "isn’t on an account here anymore" in after["say"] and p.who() is None
              and dead_link and dead_link["gone"],
              f"{title!r}; left {left}; signing in {after}; their invite {dead_link}")
        p.close()

    # ------------------------------------------------------------------ 11
    if part(11, "limits: sign-ins, joins and link checks per address; tries per invite"):
        def burst(path, body_fn, n, xff=None):
            c = Client(xff=xff)
            c.get("/signin")
            codes = [c.post(path, body_fn(i))[0] for i in range(n)]
            return codes
        s = burst("/signin/options", lambda i: {}, 31)
        other = burst("/signin/options", lambda i: {}, 1)
        check("sign-ins begun from one address: 30 in an hour, then 429; another address is not held up",
              s[:30] == [200] * 30 and s[30] == 429 and other == [200], f"{s[25:]} other {other}")
        j = burst("/join/options", lambda i: {"code": secrets.token_urlsafe(16), "name": "x", "handle": "xyz_abc", "age13": True}, 21)
        check("joins begun from one address: 20 in an hour (each a link that does not work: 410), then 429",
              j[:20] == [410] * 20 and j[20] == 429, str(j[15:]))
        look = burst("/join/check", lambda i: {"code": secrets.token_urlsafe(16)}, 61)
        check("links checked from one address: 60 in an hour, then 429 (guessing codes is slow, and they are 128 bits)",
              look[:60] == [404] * 60 and look[60] == 429, str(look[55:]))
        link, _ = cli("invite")
        code = code_of(link)
        tries = []
        for i in range(13):
            c = Client()
            c.get("/signin")
            tries.append(c.post("/join/check", {"code": code})[0])
        check("one invite tried from thirteen addresses: 12 in an hour, then 429, wherever the tries come from",
              tries[:12] == [200] * 12 and tries[12] == 429, str(tries))
        lim = Person(b)
        lim.pg.goto(BASE + "/signin")
        tok = lim.pg.get_attribute("meta[name=social-csrf]", "content")
        for _ in range(30):
            lim.ctx.request.post(BASE + "/signin/options", data="{}", headers={
                "Content-Type": "application/json", "X-Social-CSRF": tok, "Origin": BASE})
        held = press(lim, "[data-passkey=signin]", "/signin")
        check("and past it, the page says so kindly (wait a little), and no passkey is asked for",
              held.get("path") == "/signin" and "Wait a little" in held["say"], str(held))
        lim.close()

    # ------------------------------------------------------------------ 12
    if part(12, "a state-changing request without the token, or from another origin, is refused"):
        c = Client()
        c.get("/signin")
        other = Client()
        other.get("/signin")
        none = c.post("/signin/options", {}, token=False)
        theirs = c.post("/signin/options", {}, token=other.token)
        c.origin = "https://evil.example"
        foreign = c.post("/signin/options", {})
        c.origin = None
        cross = c.post("/signin/options", {}, headers={"Sec-Fetch-Site": "cross-site"})
        c.origin = BASE
        right = c.post("/signin/options", {})
        check("the passkey ceremonies refuse a post with no token, with another browser's token, from another"
              " origin, or that a browser says is cross-site (403 {\"error\": \"stale\"}); with this page's token"
              " and origin it is answered",
              none[0] == 403 and none[1] == {"error": "stale"} and theirs[0] == 403 and foreign[0] == 403
              and cross[0] == 403 and right[0] == 200 and "options" in right[1],
              f"none {none}; theirs {theirs[0]}; foreign {foreign[0]}; cross-site {cross[0]}; right {right[0]}")
        p, _ = new_member(b, "omar", "Omar Haddad")
        gen = db("select session_gen from social_people where handle_key = 'omar'")[0][0]
        keys = db("select count(*) from social_passkeys k join social_people p on p.id = k.person_id where p.handle_key = 'omar'")[0][0]
        kid = db("select k.public_id from social_passkeys k join social_people p on p.id = k.person_id where p.handle_key = 'omar'")[0][0]
        outs = {}
        for path, form in (("/signout/everywhere", {}), ("/you/delete", {"confirm": "omar"}),
                           (f"/you/passkeys/{kid}/rename", {"nickname": "hijacked"})):
            r = p.ctx.request.post(BASE + path, form=form, headers={"Origin": BASE}, max_redirects=0)
            outs[path] = (r.status, "didn’t go through" in r.text())
        p.pg.goto(BASE + "/you")
        good_token = p.pg.get_attribute("meta[name=social-csrf]", "content")
        r = p.ctx.request.post(BASE + "/signout/everywhere", form={"csrf": good_token},
                               headers={"Origin": "https://evil.example"}, max_redirects=0)
        outs["everywhere, this page's token, another origin"] = (r.status, "didn’t go through" in r.text())
        # WHATEVER A BODY SAYS IS ANSWERED, NEVER A 500: a number for a name,
        # a list for a handle, no answer or the wrong shape of one where a
        # passkey's answer goes, and more than the site takes at all.
        m = Client()
        m.get("/signin")
        link, _ = cli("invite")
        odd = {}
        odd["name and handle not text"] = m.post("/join/options", {"code": code_of(link), "name": 5,
                                                                           "handle": ["x"], "age13": True})
        m.post("/signin/options", {})
        odd["no answer"] = m.post("/signin/verify", {"credential": None})
        m.post("/signin/options", {})
        odd["an answer that is a string"] = m.post("/signin/verify", {"credential": "x"})
        m.post("/join/options", {"code": code_of(link), "name": "Odd", "handle": "odd_one", "age13": True})
        odd["a list for a new passkey"] = m.post("/join/verify", {"code": code_of(link), "credential": [1, 2]})
        m.post("/join/options", {"code": code_of(link), "name": "Odd", "handle": "odd_one", "age13": True})
        odd["no new passkey"] = m.post("/join/verify", {"code": code_of(link)})
        odd["65 KiB"] = m.post("/signin/options", {"pad": "x" * (65 * 1024)})
        # Saying no length (chunked), a body is read only to 64 KiB, as a
        # WSGI server cuts it there: a good invite's code sent past that is
        # never read, so it does not count (the check answers as for no code).
        odd["a good code past 64 KiB, no length said"] = (
            m.post_chunked("/join/check", {"pad": "x" * (65 * 1024), "code": code_of(link)}), None)
        odd["the same code, short"] = m.post("/join/check", {"code": code_of(link)})
        want = {"name and handle not text": (400, {"name": "name_empty", "handle": "handle_shape"}),
                "no answer": (400, "failed"), "an answer that is a string": (400, "failed"),
                "a list for a new passkey": (400, "failed"), "no new passkey": (400, "failed"), "65 KiB": (413, None),
                "a good code past 64 KiB, no length said": (404, None), "the same code, short": (200, None)}
        got = {k: (st, (j.get("fields") or j.get("error")) if isinstance(j, dict) else None) for k, (st, j) in odd.items()}
        check("whatever a body says is answered, never a 500: a number for a name and a list for a handle are"
              " field messages, an answer missing or the wrong shape is refused (400); past 64 KiB a body is refused"
              " by the length it says (413), or, saying none, read no further (a good code past it does not count)",
              got == want, str(got))
        check("the site's forms (sign out everywhere, delete my account, rename) without the token, or from another"
              " origin, are refused with the kind page, and change nothing",
              all(st == 403 and kind for st, kind in outs.values())
              and db("select session_gen from social_people where handle_key = 'omar'")[0][0] == gen
              and db("select nickname from social_passkeys where public_id = ?", (kid,))[0][0] != "hijacked"
              and keys == 1 and p.who() == "omar", str(outs))
        p.close()

    # ------------------------------------------------------------------ 13
    if part(13, "the cookie: HttpOnly, SameSite=Lax, path /, Secure over HTTPS, 30 days, signed"):
        c = Client()
        st, heads, _ = c._req("GET", "/signin")
        plain = heads.get("Set-Cookie", "")
        st, heads2, _ = Client()._req("GET", "/signin", headers={"X-Forwarded-Proto": "https"})
        tls = heads2.get("Set-Cookie", "")
        flags = lambda s: {x.strip().split("=")[0].lower() for x in s.split(";")[1:]}
        check("its cookie is social_session, HttpOnly, SameSite=Lax, path /; not Secure over plain http (a local"
              " run), Secure where the page came over HTTPS (Render says so in X-Forwarded-Proto)",
              plain.startswith("social_session=") and {"httponly", "path"} <= flags(plain)
              and "samesite=lax" in plain.lower() and "path=/" in plain.lower() and "secure" not in flags(plain)
              and "secure" in flags(tls) and "httponly" in flags(tls),
              f"http: {plain[-90:]}; https: {tls[-90:]}")
        p, _ = new_member(b, "lena", "Lena Berg")
        ck = p.cookie()
        days = (ck["expires"] - time.time()) / 86400 if ck else 0
        data = session_data(ck["value"]) if ck else None
        # A FORGERY THAT ONLY ITS SIGNATURE CAN STOP: this cookie's signature
        # under a payload naming somebody else (the admin), with their own
        # current generation, so nothing but the signature is wrong.
        boss = admin(b)
        other = db("select public_id, session_gen from social_people where handle_key = ?", (boss.handle.lower(),))[0]
        bad = dict(ck)
        bad["value"] = base64.urlsafe_b64encode(json.dumps({"s": data["s"], "p": other[0], "g": other[1]},
                                                           separators=(",", ":")).encode()).rstrip(b"=").decode() \
            + "." + ck["value"].split(".", 1)[1]
        forged = b.new_context(**DESK, extra_http_headers={"X-Forwarded-For": address()})
        forged.add_cookies([pw_cookie(bad)])
        f = forged.request.get(BASE + "/you", max_redirects=0)
        forged.close()
        check("signed in, it lasts 30 days, HttpOnly and Lax in the browser too, and it is signed: one rewritten to"
              " name somebody else (with their own generation) signs nobody in",
              ck is not None and ck["httpOnly"] and ck["sameSite"] == "Lax" and 29.5 < days < 30.5
              and data and data.get("p", "").startswith("site:") and f.status == 303,
              f"{ck and {k: ck[k] for k in ('httpOnly', 'sameSite', 'secure', 'path')}}; {days:.1f} days; payload {data}; forged {f.status}")
        p.close()

    # ------------------------------------------------------------------ 14
    if part(14, "the site's own migration chain, and the deploy that runs it"):
        def alembic(dbfile, *args, ini=True):
            env = dict(os.environ, DATABASE_URL=f"sqlite:///{dbfile}")
            cmd = [sys.executable, "-m", "alembic"] + (["-c", "social/alembic.ini"] if ini else []) + list(args)
            return subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, timeout=180)

        def tables(dbfile):
            con = sqlite3.connect(dbfile)
            names = {r[0] for r in con.execute("select name from sqlite_master where type='table'")}
            idx = {r[0] for r in con.execute("select name from sqlite_master where type='index' and name like 'ix_social%'")}
            stamps = {}
            for t in ("alembic_version", "social_alembic_version"):
                if t in names:
                    stamps[t] = [r[0] for r in con.execute(f"select version_num from {t}")]
            con.close()
            return names, idx, stamps

        heads = subprocess.run([sys.executable, "-m", "alembic", "-c", "social/alembic.ini", "heads"], cwd=ROOT,
                               capture_output=True, text=True, timeout=60).stdout.split()[0]
        skribl_head = subprocess.run([sys.executable, "-m", "alembic", "heads"], cwd=ROOT,
                                     capture_output=True, text=True, timeout=60).stdout.split()[0]
        d1 = os.path.join(TMP, "chain-empty.db")
        r1 = alembic(d1, "upgrade", "head")
        names, idx, stamps = tables(d1)
        want = {"social_people", "social_passkeys", "social_invites", "social_challenges", "social_rate_events",
                "social_posts",                          # posts: piece 4
                "social_blocks", "social_reports",       # report and block: piece 5
                "social_comments",                       # comments: phase 2
                "social_likes",                          # likes: phase 2
                "social_bookmarks",                      # bookmarks: the map, part two
                "social_reposts",                        # reposts: the map, part two
                "social_mentions",                       # mentions: the map, part two
                "social_people_words",                   # finding people: the map, part two
                "social_follows",                        # follows: phase 2
                "social_mutes",                          # mutes: phase 2
                "social_push_subscriptions",             # push notifications: the map, part two
                "social_pins",                           # pin this post (Nov 25)
                "social_two_hands",                      # draw back, two hands (Nov 25)
                "social_quiet_posts",                    # quiet this post (Nov 28)
                "social_letters",                        # drawn letters (Nov 26)
                "social_answer_tiles",                   # the answers line's tiles (Draw-backs on Home, Nov 29)
                "social_way_back_asks",                  # a way back in for a lost passkey (B02, Dec 16)
                "social_signins",                        # your signed-in devices (N7, Dec 20)
                "social_signatures",                     # your name as you signed it (the signature, Dec 28)
                "social_blinks",                         # what you drew over your face for it to blink (Dec 31)
                "social_problems"}                       # a problem somebody told us about (Dec 29)
        want_idx = {"ix_social_people_public_id", "ix_social_people_handle_key", "ix_social_people_user_handle",
                    "ix_social_passkeys_credential_id", "ix_social_passkeys_public_id", "ix_social_passkeys_person_id",
                    "ix_social_invites_code_hash", "ix_social_invites_public_id", "ix_social_invites_expires_at",
                    "ix_social_invites_for_person_id", "ix_social_invites_created_by_id", "ix_social_invites_used_by_id",
                    "ix_social_challenges_sid_purpose", "ix_social_challenges_expires_at",
                    "ix_social_rate_bucket_key_time", "ix_social_rate_created_at",
                    "ix_social_posts_public_id", "ix_social_posts_created", "ix_social_posts_person_created",
                    "ix_social_posts_skribl_id",
                    # quote posts: a post's quotes, a drawing's, and quotes of what a person made, newest first
                    "ix_social_posts_quoted_post_id", "ix_social_posts_quoted_drawing_id",
                    "ix_social_posts_quoted_owner_created",
                    "ix_social_blocks_pair", "ix_social_blocks_blocked_id",
                    "ix_social_reports_public_id", "ix_social_reports_once", "ix_social_reports_state_created",
                    "ix_social_reports_about_id", "ix_social_reports_reporter_id", "ix_social_reports_handled_by_id",
                    "ix_social_comments_public_id", "ix_social_comments_post_created",
                    "ix_social_comments_parent_created", "ix_social_comments_person_id",
                    "ix_social_comments_skribl_id",
                    # comments on every drawing: a drawing's newest first, and whose it is
                    "ix_social_comments_drawing_created",
                    # Activity (notifications): whose, newest first (the owner's own index
                    # folded into it), and whom an answer answers, newest first
                    "ix_social_comments_owner_created", "ix_social_comments_to_created",
                    # the comment thread: a reply's own replies, oldest first
                    "ix_social_comments_answers_created",
                    # likes: once a person a thing, a thing's newest first, whose newest first,
                    # and who liked, newest first (a profile's Likes tab, the map's step 4)
                    "ix_social_likes_person_post", "ix_social_likes_person_drawing", "ix_social_likes_post_created",
                    "ix_social_likes_drawing_created", "ix_social_likes_owner_created", "ix_social_likes_person_created",
                    # likes on comments (the comment thread, step 2): once a person a comment, a comment's newest first
                    "ix_social_likes_person_comment", "ix_social_likes_comment_created",
                    # a comment reposted, quoted and kept (the comment thread, step 3): once a person a
                    # comment, a comment's reposts, its quotes, its bookmarks
                    "ix_social_reposts_person_comment", "ix_social_reposts_comment_id",
                    "ix_social_posts_quoted_comment_id", "ix_social_bookmarks_person_comment",
                    "ix_social_bookmarks_comment_id",
                    # bookmarks: once a person a thing, yours newest first, a post's, a drawing's, whose
                    "ix_social_bookmarks_person_post", "ix_social_bookmarks_person_drawing",
                    "ix_social_bookmarks_person_created", "ix_social_bookmarks_post_id", "ix_social_bookmarks_drawing_id",
                    "ix_social_bookmarks_owner_id",
                    # reposts: once a person a post, a person's newest first, a post's, whose newest first
                    "ix_social_reposts_person_post", "ix_social_reposts_person_created", "ix_social_reposts_post_id",
                    "ix_social_reposts_owner_created",
                    # mentions: once a person a post or a comment, theirs newest first, a post's, a
                    # comment's, by whom, whose; and the people's names in small letters (the list)
                    "ix_social_mentions_person_post", "ix_social_mentions_person_comment",
                    "ix_social_mentions_person_created", "ix_social_mentions_post_id", "ix_social_mentions_comment_id",
                    "ix_social_mentions_by_id", "ix_social_mentions_owner_id", "ix_social_people_name_key",
                    # finding people: every way in order, then whose; a person's own, once each
                    "ix_social_people_words_key", "ix_social_people_words_person",
                    # follows: one row a pair, and newest first both ways
                    "ix_social_follows_pair", "ix_social_follows_follower_created", "ix_social_follows_followed_created",
                    # mutes: one row a pair, whose newest first, and whom
                    "ix_social_mutes_pair", "ix_social_mutes_muter_created", "ix_social_mutes_muted_id",
                    # push notifications: one device once, a person's devices
                    "ix_social_push_subscriptions_endpoint", "ix_social_push_subscriptions_person_id",
                    # draw back (Nov 19): a post's draw-backs, and draw-backs on what a person made, newest first
                    "ix_social_posts_drawn_on_id", "ix_social_posts_drawn_on_owner_created",
                    # pin this post (Nov 25): one a person, and a post's
                    "ix_social_pins_person_id", "ix_social_pins_post_id",
                    # drawn letters (Nov 26): one id once, to a person and from a person newest first,
                    # a drawing's letter, a letter's write-backs
                    "ix_social_letters_public_id", "ix_social_letters_recipient_created",
                    "ix_social_letters_sender_created", "ix_social_letters_skribl_id",
                    "ix_social_letters_written_on_id",
                    # quiet this post (Nov 28): once a person a post, and a post's; a post's own key (Nov 28)
                    "ix_social_quiet_posts_person_post", "ix_social_quiet_posts_post_id", "ix_social_posts_person_client_key",
                    # a way back in (B02, Dec 16): an ask's own id, one open ask a person, the oldest let go
                    "ix_social_way_back_asks_public_id", "ix_social_way_back_asks_person_id",
                    "ix_social_way_back_asks_created_at",
                    # your signed-in devices (N7, Dec 20): a sign-in's own id, its mark, a person's
                    "ix_social_signins_public_id", "ix_social_signins_mark", "ix_social_signins_person_id",
                    # a name as somebody signed it (Dec 28): somebody's, the newest last
                    "ix_social_signatures_person",
                    # what somebody drew over their face (Dec 31): somebody's, the newest last
                    "ix_social_blinks_person",
                    # a problem told (Dec 29): its own id, what is open, whose it is and who saw to it
                    "ix_social_problems_public_id", "ix_social_problems_open", "ix_social_problems_person_id",
                    "ix_social_problems_done_by_id"}
        check("on an empty SQLite file the site's chain builds its twenty-seven tables with every index, stamps its own"
              " version table (social_alembic_version) at its head, and touches nothing of Skribl's",
              r1.returncode == 0 and names == want | {"social_alembic_version"} and want_idx <= idx
              and stamps == {"social_alembic_version": [heads]},
              f"exit {r1.returncode} {r1.stderr.strip().splitlines()[-1:] if r1.returncode else ''}; tables {sorted(names)};"
              f" missing indexes {sorted(want_idx - idx)}; stamps {stamps}")
        # THE EYE (the owner's "Yes, the eye in view", Nov 14): a post's drawing
        # hidden from the Gallery by the site's own flag on the post.
        con = sqlite3.connect(d1)
        post_cols = {r[1]: (r[2], r[3]) for r in con.execute("pragma table_info(social_posts)")}
        con.close()
        check("...its posts with the eye's column: social_posts.gallery_hidden_at, a time, nullable (a post's drawing"
              " hidden from the Gallery by its maker; none, in it)",
              post_cols.get("gallery_hidden_at") == ("DATETIME", 0), f"{post_cols}")
        # ...AND ITS POSTGRESQL DDL, READ OFFLINE (the live site's database):
        # its own migration, one plain ALTER TABLE adding the column, nullable,
        # with no default, so a deploy rewrites no row and waits on nothing;
        # and dropping it going down.
        def offline(*args):
            return subprocess.run([sys.executable, "-m", "alembic", "-c", "social/alembic.ini", *args, "--sql"], cwd=ROOT,
                                  env=dict(os.environ, DATABASE_URL="postgresql://nobody:nothing@localhost/none"),
                                  capture_output=True, text=True, timeout=180)

        def statements(sql):
            """The statements a migration's offline SQL runs, its comments, its
            transaction and the chain's own stamp aside."""
            code = "\n".join(ln for ln in sql.splitlines() if not ln.strip().startswith("--"))
            return [" ".join(s.split()) for s in code.split(";") if s.strip()
                    and not re.match(r"\s*(BEGIN|COMMIT|UPDATE social_alembic_version)\b", s)]
        eye_up, eye_down = offline("upgrade", "e3fc16c00d16:9b1e6c3d5a72"), offline("downgrade", "9b1e6c3d5a72:e3fc16c00d16")
        su, sd = statements(eye_up.stdout), statements(eye_down.stdout)
        check("...its PostgreSQL DDL, read offline, is one plain ALTER TABLE: the column added nullable with no default"
              " (no row rewritten, nothing held), and dropped going down; nothing else",
              eye_up.returncode == 0 and eye_down.returncode == 0
              and su == ["ALTER TABLE social_posts ADD COLUMN gallery_hidden_at TIMESTAMP WITH TIME ZONE"]
              and sd == ["ALTER TABLE social_posts DROP COLUMN gallery_hidden_at"],
              f"up {eye_up.returncode} {su}; down {eye_down.returncode} {sd}")
        # ...AND THE BOOKMARKS' (the owner's "All yes", Nov 14): a table and its
        # indexes, nothing else read or written, so a deploy waits on no data
        # (the house lesson, v309); and dropped going down.
        bm_up, bm_down = offline("upgrade", "9b1e6c3d5a72:224902330f2a"), offline("downgrade", "224902330f2a:9b1e6c3d5a72")
        bu, bd = statements(bm_up.stdout), statements(bm_down.stdout)
        made = [s.split(" (")[0] for s in bu]
        check("...and its bookmarks' PostgreSQL DDL, read offline, is the table and its six indexes alone (no row of any"
              " table read or written, nothing to wait on), and they are dropped going down",
              bm_up.returncode == 0 and bm_down.returncode == 0
              and made == ["CREATE TABLE social_bookmarks", "CREATE UNIQUE INDEX ix_social_bookmarks_person_post ON social_bookmarks",
                           "CREATE UNIQUE INDEX ix_social_bookmarks_person_drawing ON social_bookmarks",
                           "CREATE INDEX ix_social_bookmarks_person_created ON social_bookmarks",
                           "CREATE INDEX ix_social_bookmarks_post_id ON social_bookmarks",
                           "CREATE INDEX ix_social_bookmarks_drawing_id ON social_bookmarks",
                           "CREATE INDEX ix_social_bookmarks_owner_id ON social_bookmarks"]
              and len(bd) == 7 and bd[-1] == "DROP TABLE social_bookmarks"
              and all(s.startswith("DROP INDEX ix_social_bookmarks_") for s in bd[:-1]),
              f"up {bm_up.returncode} {made}; down {bm_down.returncode} {bd}")
        # ...AND THE REPOSTS' (the owner's "All yes", Nov 14): the table and its
        # four indexes; the posts' four columns added (one with a constant
        # default, which PostgreSQL keeps in its catalogue), skribl_id's NOT
        # NULL dropped, the four constraints NOT VALID (nothing scanned under
        # the lock), three indexes; no row of any table read or written; and
        # all of it dropped going down (the one read going down, whether a
        # quote of words alone is there, is not asked offline).
        rp_up, rp_down = offline("upgrade", "224902330f2a:3e7b508ff939"), offline("downgrade", "3e7b508ff939:224902330f2a")
        ru, rd = statements(rp_up.stdout), statements(rp_down.stdout)
        made_rp = [s.split(" (")[0] for s in ru]
        want_rp = ["CREATE TABLE social_reposts",
                   "CREATE UNIQUE INDEX ix_social_reposts_person_post ON social_reposts",
                   "CREATE INDEX ix_social_reposts_person_created ON social_reposts",
                   "CREATE INDEX ix_social_reposts_post_id ON social_reposts",
                   "CREATE INDEX ix_social_reposts_owner_created ON social_reposts",
                   "ALTER TABLE social_posts ADD COLUMN is_quote BOOLEAN DEFAULT false NOT NULL",
                   "ALTER TABLE social_posts ADD COLUMN quoted_post_id BIGINT",
                   "ALTER TABLE social_posts ADD COLUMN quoted_drawing_id VARCHAR(32)",
                   "ALTER TABLE social_posts ADD COLUMN quoted_owner_id BIGINT",
                   "ALTER TABLE social_posts ALTER COLUMN skribl_id DROP NOT NULL",
                   "ALTER TABLE social_posts ADD CONSTRAINT fk_social_posts_quoted_post_id FOREIGN KEY(quoted_post_id)"
                   " REFERENCES social_posts",
                   "ALTER TABLE social_posts ADD CONSTRAINT fk_social_posts_quoted_owner_id FOREIGN KEY(quoted_owner_id)"
                   " REFERENCES social_people",
                   "ALTER TABLE social_posts ADD CONSTRAINT ck_social_posts_drawn_or_quote CHECK",
                   "ALTER TABLE social_posts ADD CONSTRAINT ck_social_posts_quotes_one CHECK",
                   "CREATE INDEX ix_social_posts_quoted_post_id ON social_posts",
                   "CREATE INDEX ix_social_posts_quoted_drawing_id ON social_posts",
                   "CREATE INDEX ix_social_posts_quoted_owner_created ON social_posts"]
        check("...and its reposts' PostgreSQL DDL, read offline, is the table with its four indexes, the posts' four"
              " columns and three indexes, skribl_id's NOT NULL dropped and the four constraints NOT VALID (no row of"
              " any table read or written, nothing scanned under the lock), and all of it dropped going down",
              rp_up.returncode == 0 and rp_down.returncode == 0 and made_rp == want_rp
              and all(s.endswith("NOT VALID") for s in ru if "ADD CONSTRAINT" in s)
              and not any(s.split()[0] in ("INSERT", "UPDATE", "DELETE", "SELECT") for s in ru + rd)
              and rd[-1] == "DROP TABLE social_reposts" and "ALTER TABLE social_posts ALTER COLUMN skribl_id SET NOT NULL" in rd
              and sum(s.startswith("DROP INDEX ix_social_") for s in rd) == 7
              and sum(s.startswith("ALTER TABLE social_posts DROP COLUMN") for s in rd) == 4,
              f"up {rp_up.returncode} {made_rp}; down {rp_down.returncode} {rd}")
        # ...AND THE MENTIONS' (the owner's "All yes", Nov 15): a new table with
        # its CHECK and its seven indexes, and one index on the people's names
        # in small letters (the list under an @); no row of any table read or
        # written, no ALTER of a table there is (so nothing there is scanned
        # under its lock: a new table holds no row to check its CHECK or its
        # keys against); and all of it dropped going down.
        mn_up, mn_down = offline("upgrade", "3e7b508ff939:6dc6c4054756"), offline("downgrade", "6dc6c4054756:3e7b508ff939")
        mu, md = statements(mn_up.stdout), statements(mn_down.stdout)
        made_mn = [s.split(" (")[0] for s in mu]
        want_mn = ["CREATE TABLE social_mentions",
                   "CREATE UNIQUE INDEX ix_social_mentions_person_post ON social_mentions",
                   "CREATE UNIQUE INDEX ix_social_mentions_person_comment ON social_mentions",
                   "CREATE INDEX ix_social_mentions_person_created ON social_mentions",
                   "CREATE INDEX ix_social_mentions_post_id ON social_mentions",
                   "CREATE INDEX ix_social_mentions_comment_id ON social_mentions",
                   "CREATE INDEX ix_social_mentions_by_id ON social_mentions",
                   "CREATE INDEX ix_social_mentions_owner_id ON social_mentions",
                   "CREATE INDEX ix_social_people_name_key ON social_people"]
        check("...and its mentions' PostgreSQL DDL, read offline, is the new table with its CHECK and seven indexes,"
              " and the people's names' index (lower(display_name)): no row of any table read or written, no table"
              " there altered; and all of it dropped going down",
              mn_up.returncode == 0 and mn_down.returncode == 0 and made_mn == want_mn
              and "CONSTRAINT ck_social_mentions_on_one CHECK" in mu[0] and "lower(display_name)" in mu[-1]
              and not any(s.split()[0] in ("INSERT", "UPDATE", "DELETE", "SELECT", "ALTER") for s in mu + md)
              and md[-1] == "DROP TABLE social_mentions" and len(md) == 9
              and all(s.startswith("DROP INDEX ix_social_") for s in md[:-1]),
              f"up {mn_up.returncode} {made_mn}; down {mn_down.returncode} {md}")
        # ...AND FINDING PEOPLE'S (the owner's "All yes", Nov 15): a new table of
        # the ways people are found and its two indexes, the key in the "C"
        # collation (a search's range exact, in byte order, as on SQLite); no
        # row of any table read or written (the people already there are given
        # theirs in code, people.fill: the deploy's row below), no table there
        # altered; and all of it dropped going down.
        fp_up, fp_down = offline("upgrade", "6dc6c4054756:e8f5594cb16f"), offline("downgrade", "e8f5594cb16f:6dc6c4054756")
        fu, fd = statements(fp_up.stdout), statements(fp_down.stdout)
        made_fp = [s.split(" (")[0] for s in fu]
        check("...and finding people's PostgreSQL DDL, read offline, is the new table (its key in the \"C\" collation)"
              " and its two indexes: no row of any table read or written, no table there altered; and all of it dropped"
              " going down",
              fp_up.returncode == 0 and fp_down.returncode == 0
              and made_fp == ["CREATE TABLE social_people_words",
                              "CREATE INDEX ix_social_people_words_key ON social_people_words",
                              "CREATE UNIQUE INDEX ix_social_people_words_person ON social_people_words"]
              and 'word_key VARCHAR(64) COLLATE "C" NOT NULL' in fu[0]
              and not any(s.split()[0] in ("INSERT", "UPDATE", "DELETE", "SELECT", "ALTER") for s in fu + fd)
              and fd == ["DROP INDEX ix_social_people_words_person", "DROP INDEX ix_social_people_words_key",
                         "DROP TABLE social_people_words"],
              f"up {fp_up.returncode} {made_fp} {fu[:1]}; down {fp_down.returncode} {fd}")
        # ...AND POSTS OF WORDS ALONE'S (the owner's "I like your pick", Nov 16,
        # to A on the words-only mock): one CHECK made wider, a drawing, a
        # quote or words, the old one dropped and the new added NOT VALID (no
        # row read or written, nothing scanned under the lock); and the old one
        # back going down (the one read going down, whether a post of words
        # alone is there, is not asked offline).
        wo_up, wo_down = offline("upgrade", "e8f5594cb16f:7db36bfedef0"), offline("downgrade", "7db36bfedef0:e8f5594cb16f")
        wu, wd = statements(wo_up.stdout), statements(wo_down.stdout)
        check("...and posts of words alone's PostgreSQL DDL, read offline, is one CHECK made wider (a drawing, a quote or"
              " words), the old one dropped and the new added NOT VALID: no row of any table read or written; and the old"
              " one back going down",
              wo_up.returncode == 0 and wo_down.returncode == 0
              and wu == ["ALTER TABLE social_posts DROP CONSTRAINT ck_social_posts_drawn_or_quote",
                         "ALTER TABLE social_posts ADD CONSTRAINT ck_social_posts_drawn_quoted_or_said CHECK (skribl_id IS NOT NULL"
                         " OR is_quote OR words <> '') NOT VALID"]
              and wd == ["ALTER TABLE social_posts DROP CONSTRAINT ck_social_posts_drawn_quoted_or_said",
                         "ALTER TABLE social_posts ADD CONSTRAINT ck_social_posts_drawn_or_quote CHECK (skribl_id IS NOT NULL"
                         " OR is_quote) NOT VALID"],
              f"up {wo_up.returncode} {wu}; down {wo_down.returncode} {wd}")
        # ...AND THE COMMENT THREAD'S (the owner's yes, Nov 17; step 1): a reply
        # keeps the reply it answers, and a comment deleted with replies under
        # it keeps its place (gone, nobody's). Columns added nullable with no
        # default, person_id let be nothing, a foreign key, a CHECK NOT VALID and
        # an index; no row of any table read or written (the replies already
        # there stay empty, answering their comment, as the code reads them:
        # v309's lesson); all of it undone going down.
        th_up, th_down = offline("upgrade", "7db36bfedef0:3b76663f9417"), offline("downgrade", "3b76663f9417:7db36bfedef0")
        tu, td = statements(th_up.stdout), statements(th_down.stdout)
        check("...and the comment thread's PostgreSQL DDL, read offline, is two columns added nullable with no default"
              " (the reply it answers, and a place's gone), person_id let be nothing (a place is nobody's), the foreign"
              " key, the CHECK (somebody's or a place) added NOT VALID and the index: no row of any table read or"
              " written; and all of it undone going down (the one read going down, whether a place is there, is not"
              " asked offline)",
              th_up.returncode == 0 and th_down.returncode == 0
              and tu == ["ALTER TABLE social_comments ADD COLUMN answers_id BIGINT",
                         "ALTER TABLE social_comments ADD COLUMN gone VARCHAR(8)",
                         "ALTER TABLE social_comments ALTER COLUMN person_id DROP NOT NULL",
                         "ALTER TABLE social_comments ADD CONSTRAINT fk_social_comments_answers_id FOREIGN KEY(answers_id)"
                         " REFERENCES social_comments (id) ON DELETE CASCADE",
                         "ALTER TABLE social_comments ADD CONSTRAINT ck_social_comments_someones CHECK (person_id IS NOT NULL"
                         " OR gone IS NOT NULL) NOT VALID",
                         "CREATE INDEX ix_social_comments_answers_created ON social_comments (answers_id, created_at)"]
              and td == ["DROP INDEX ix_social_comments_answers_created",
                         "ALTER TABLE social_comments DROP CONSTRAINT ck_social_comments_someones",
                         "ALTER TABLE social_comments DROP CONSTRAINT fk_social_comments_answers_id",
                         "ALTER TABLE social_comments ALTER COLUMN person_id SET NOT NULL",
                         "ALTER TABLE social_comments DROP COLUMN gone",
                         "ALTER TABLE social_comments DROP COLUMN answers_id"],
              f"up {th_up.returncode} {tu}; down {th_down.returncode} {td}")
        # ...AND THE COMMENT THREAD'S STEP 2 (likes on comments): a column added
        # nullable with no default, its foreign key, the CHECK swapped for one
        # with a third kind (added NOT VALID: nothing scanned under the lock)
        # and two indexes; no row read or written; all of it undone going down,
        # the old CHECK back.
        cl_up, cl_down = offline("upgrade", "3b76663f9417:5beec18dc5fe"), offline("downgrade", "5beec18dc5fe:3b76663f9417")
        cu, cd = statements(cl_up.stdout), statements(cl_down.stdout)
        on_one = ("CHECK ((CASE WHEN post_id IS NULL THEN 0 ELSE 1 END + CASE WHEN drawing_id IS NULL THEN 0 ELSE 1 END"
                  " + CASE WHEN comment_id IS NULL THEN 0 ELSE 1 END) = 1)")
        check("...and step 2's (likes on comments) PostgreSQL DDL, read offline, is a column added nullable with no default"
              " (the comment it is on), its foreign key, the CHECK swapped for a post, a drawing or a comment (added NOT"
              " VALID) and two indexes: no row of any table read or written; and all of it undone going down, the old"
              " CHECK back (the one read going down, whether a like on a comment is there, is not asked offline)",
              cl_up.returncode == 0 and cl_down.returncode == 0
              and cu == ["ALTER TABLE social_likes ADD COLUMN comment_id BIGINT",
                         "ALTER TABLE social_likes ADD CONSTRAINT fk_social_likes_comment_id FOREIGN KEY(comment_id)"
                         " REFERENCES social_comments (id) ON DELETE CASCADE",
                         "ALTER TABLE social_likes DROP CONSTRAINT ck_social_likes_on_one",
                         "ALTER TABLE social_likes ADD CONSTRAINT ck_social_likes_on_one " + on_one + " NOT VALID",
                         "CREATE UNIQUE INDEX ix_social_likes_person_comment ON social_likes (person_id, comment_id)",
                         "CREATE INDEX ix_social_likes_comment_created ON social_likes (comment_id, created_at)"]
              and cd == ["DROP INDEX ix_social_likes_comment_created",
                         "DROP INDEX ix_social_likes_person_comment",
                         "ALTER TABLE social_likes DROP CONSTRAINT ck_social_likes_on_one",
                         "ALTER TABLE social_likes ADD CONSTRAINT ck_social_likes_on_one CHECK ((post_id IS NOT NULL AND"
                         " drawing_id IS NULL) OR (post_id IS NULL AND drawing_id IS NOT NULL))",
                         "ALTER TABLE social_likes DROP CONSTRAINT fk_social_likes_comment_id",
                         "ALTER TABLE social_likes DROP COLUMN comment_id"],
              f"up {cl_up.returncode} {cu}; down {cl_down.returncode} {cd}")
        # ...AND STEP 3'S (repost, quote and bookmark a comment): on the reposts a
        # column added nullable with no default, post_id let be nothing, the
        # foreign key, a CHECK (a post or a comment) added NOT VALID and two
        # indexes; on the posts the quoted comment's column (no foreign key: a
        # cycle), the quote CHECK swapped for one with a third kind (NOT VALID)
        # and its index; on the bookmarks a column, its foreign key, the CHECK
        # swapped (NOT VALID) and two indexes. No row read or written; all of it
        # undone going down, the old CHECKs back.
        cr_up, cr_down = offline("upgrade", "5beec18dc5fe:36a8b352b347"), offline("downgrade", "36a8b352b347:5beec18dc5fe")
        ru, rd = statements(cr_up.stdout), statements(cr_down.stdout)
        three = lambda a, b_, c, op: (f"CHECK ((CASE WHEN {a} IS NULL THEN 0 ELSE 1 END + CASE WHEN {b_} IS NULL THEN 0 ELSE 1 END"
                                      f" + CASE WHEN {c} IS NULL THEN 0 ELSE 1 END) {op})")
        check("...and step 3's (repost, quote and bookmark a comment) PostgreSQL DDL, read offline: the reposts' comment"
              " column added nullable with no default, post_id let be nothing, its foreign key, a post or a comment"
              " (NOT VALID) and two indexes; the posts' quoted comment column (no foreign key), the quote CHECK widened"
              " to three (NOT VALID) and its index; the bookmarks' comment column, its foreign key, the CHECK widened"
              " (NOT VALID) and two indexes: no row of any table read or written; and all of it undone going down, the"
              " old CHECKs back (the one read going down, whether any is there, is not asked offline)",
              cr_up.returncode == 0 and cr_down.returncode == 0
              and ru == ["ALTER TABLE social_reposts ADD COLUMN comment_id BIGINT",
                         "ALTER TABLE social_reposts ALTER COLUMN post_id DROP NOT NULL",
                         "ALTER TABLE social_reposts ADD CONSTRAINT fk_social_reposts_comment_id FOREIGN KEY(comment_id)"
                         " REFERENCES social_comments (id) ON DELETE CASCADE",
                         "ALTER TABLE social_reposts ADD CONSTRAINT ck_social_reposts_on_one CHECK ((post_id IS NULL) <>"
                         " (comment_id IS NULL)) NOT VALID",
                         "CREATE UNIQUE INDEX ix_social_reposts_person_comment ON social_reposts (person_id, comment_id)",
                         "CREATE INDEX ix_social_reposts_comment_id ON social_reposts (comment_id)",
                         "ALTER TABLE social_posts ADD COLUMN quoted_comment_id BIGINT",
                         "ALTER TABLE social_posts DROP CONSTRAINT ck_social_posts_quotes_one",
                         "ALTER TABLE social_posts ADD CONSTRAINT ck_social_posts_quotes_one "
                         + three("quoted_post_id", "quoted_drawing_id", "quoted_comment_id", "<= 1") + " NOT VALID",
                         "CREATE INDEX ix_social_posts_quoted_comment_id ON social_posts (quoted_comment_id)",
                         "ALTER TABLE social_bookmarks ADD COLUMN comment_id BIGINT",
                         "ALTER TABLE social_bookmarks ADD CONSTRAINT fk_social_bookmarks_comment_id FOREIGN KEY(comment_id)"
                         " REFERENCES social_comments (id) ON DELETE CASCADE",
                         "ALTER TABLE social_bookmarks DROP CONSTRAINT ck_social_bookmarks_on_one",
                         "ALTER TABLE social_bookmarks ADD CONSTRAINT ck_social_bookmarks_on_one "
                         + three("post_id", "drawing_id", "comment_id", "= 1") + " NOT VALID",
                         "CREATE UNIQUE INDEX ix_social_bookmarks_person_comment ON social_bookmarks (person_id, comment_id)",
                         "CREATE INDEX ix_social_bookmarks_comment_id ON social_bookmarks (comment_id)"]
              and rd == ["DROP INDEX ix_social_bookmarks_comment_id",
                         "DROP INDEX ix_social_bookmarks_person_comment",
                         "ALTER TABLE social_bookmarks DROP CONSTRAINT ck_social_bookmarks_on_one",
                         "ALTER TABLE social_bookmarks ADD CONSTRAINT ck_social_bookmarks_on_one CHECK ((post_id IS NOT NULL"
                         " AND drawing_id IS NULL) OR (post_id IS NULL AND drawing_id IS NOT NULL))",
                         "ALTER TABLE social_bookmarks DROP CONSTRAINT fk_social_bookmarks_comment_id",
                         "ALTER TABLE social_bookmarks DROP COLUMN comment_id",
                         "DROP INDEX ix_social_posts_quoted_comment_id",
                         "ALTER TABLE social_posts DROP CONSTRAINT ck_social_posts_quotes_one",
                         "ALTER TABLE social_posts ADD CONSTRAINT ck_social_posts_quotes_one CHECK (quoted_post_id IS NULL"
                         " OR quoted_drawing_id IS NULL)",
                         "ALTER TABLE social_posts DROP COLUMN quoted_comment_id",
                         "DROP INDEX ix_social_reposts_comment_id",
                         "DROP INDEX ix_social_reposts_person_comment",
                         "ALTER TABLE social_reposts DROP CONSTRAINT ck_social_reposts_on_one",
                         "ALTER TABLE social_reposts DROP CONSTRAINT fk_social_reposts_comment_id",
                         "ALTER TABLE social_reposts ALTER COLUMN post_id SET NOT NULL",
                         "ALTER TABLE social_reposts DROP COLUMN comment_id"],
              f"up {cr_up.returncode} {ru}; down {cr_down.returncode} {rd}")
        # ...and on SQLite, a chain with posts in it: up, every post kept and a
        # post of words alone taken (a post of nothing still refused); back
        # down refused while one is there, saying so before it changes
        # anything (the table whole, nothing half done); without it, down, and
        # the old rule back.
        wdb = os.path.join(TMP, "chain-words.db")
        w1 = alembic(wdb, "upgrade", "e8f5594cb16f")
        con = sqlite3.connect(wdb)
        con.execute("insert into social_people (id, public_id, handle, handle_key, display_name, user_handle, is_admin,"
                    " session_gen, age_confirmed_at, created_at) values (1, 'site:wo', 'wo', 'wo', 'Wo', x'00', 0, 1,"
                    " '2026-11-01 10:00:00.000000', '2026-11-01 10:00:00.000000')")
        con.execute("insert into social_posts (public_id, person_id, words, skribl_id, created_at) values"
                    " ('drawn000001', 1, 'drawn', 'sk1', '2026-11-02 10:00:00.000000')")
        con.commit()
        con.close()
        w2 = alembic(wdb, "upgrade", "7db36bfedef0")
        con = sqlite3.connect(wdb)
        took, nothing = True, False
        try:
            con.execute("insert into social_posts (public_id, person_id, words, skribl_id, created_at) values"
                        " ('words000001', 1, 'just words', null, '2026-11-03 10:00:00.000000')")
        except owndb.IntegrityError:
            took = False
        try:
            con.execute("insert into social_posts (public_id, person_id, words, skribl_id, created_at) values"
                        " ('empty000001', 1, '', null, '2026-11-03 10:00:00.000000')")
        except owndb.IntegrityError:
            nothing = True
        con.commit()
        wsql = con.execute("select sql from sqlite_master where name = 'social_posts'").fetchone()[0]
        con.close()
        w3 = alembic(wdb, "downgrade", "e8f5594cb16f")
        con = sqlite3.connect(wdb)
        whole_w = (con.execute("select count(*) from social_posts").fetchone()[0] == 2
                   and not con.execute("select 1 from sqlite_master where name like '_alembic_tmp%'").fetchone())
        con.execute("delete from social_posts where public_id = 'words000001'")
        con.commit()
        con.close()
        w4 = alembic(wdb, "downgrade", "e8f5594cb16f")
        con = sqlite3.connect(wdb)
        old_back = False
        try:
            con.execute("insert into social_posts (public_id, person_id, words, skribl_id, created_at) values"
                        " ('words000002', 1, 'words again', null, '2026-11-04 10:00:00.000000')")
        except owndb.IntegrityError:
            old_back = True
        kept = con.execute("select public_id from social_posts").fetchall()
        con.close()
        check("...and on SQLite with posts in it: up, the drawn post kept, a post of words alone taken and a post of"
              " nothing still refused; back down refused while a post of words alone is there, saying so before it"
              " changes anything (the table whole); without it, down, the old rule back and the drawn post kept",
              w1.returncode == 0 and w2.returncode == 0 and took and nothing
              and "ck_social_posts_drawn_quoted_or_said" in wsql and "ck_social_posts_drawn_or_quote" not in wsql
              and w3.returncode != 0 and "posts of words alone" in w3.stderr and whole_w
              and w4.returncode == 0 and old_back and kept == [("drawn000001",)],
              f"up {w1.returncode}/{w2.returncode}; took {took}, nothing refused {nothing}; down blocked {w3.returncode}"
              f" whole {whole_w}; down {w4.returncode} {w4.stderr.strip().splitlines()[-1:]}; old back {old_back}; kept {kept}")
        d2 = os.path.join(TMP, "chain-both-a.db")
        a1, a2 = alembic(d2, "upgrade", "head", ini=False), alembic(d2, "upgrade", "head")
        d3 = os.path.join(TMP, "chain-both-b.db")
        b1, b2 = alembic(d3, "upgrade", "head"), alembic(d3, "upgrade", "head", ini=False)
        n2, _, s2 = tables(d2)
        n3, _, s3 = tables(d3)
        both = {"alembic_version": [skribl_head], "social_alembic_version": [heads]}
        check("beside Skribl's chain on one file, in either order: each chain stamps its own table at its own head,"
              " and every table of both is there",
              all(r.returncode == 0 for r in (a1, a2, b1, b2)) and s2 == both and s3 == both
              and want <= n2 and "skribl_posts" in n2 and want <= n3 and "skribl_posts" in n3,
              f"Skribl first {s2}; site first {s3}")
        chk = alembic(d1, "check")
        down = alembic(d2, "downgrade", "base")
        n4, _, s4 = tables(d2)
        check("no drift: Alembic finds nothing the models have that the chain has not (alembic check), and the site's"
              " chain taken back to base removes only the site's tables, Skribl's untouched",
              chk.returncode == 0 and "No new upgrade operations detected" in (chk.stdout + chk.stderr)
              and down.returncode == 0 and not (want & n4) and "skribl_posts" in n4
              and s4 == {"alembic_version": [skribl_head], "social_alembic_version": []},
              f"check {chk.returncode} {(chk.stdout + chk.stderr).strip().splitlines()[-1:]}; after downgrade {s4}")

        def gunicorn(dbfile):
            glog = os.path.join(TMP, "gunicorn-" + os.path.basename(dbfile) + ".log")
            env = dict(os.environ, DATABASE_URL=f"sqlite:///{dbfile}", SKRIBL_ALLOW_EPHEMERAL_SECRET="1",
                       SKRIBL_STAND_IN="0", SKRIBL_CSRF_PROTECT="1")
            env.pop("SKRIBL_SOCIAL", None)
            with open(glog, "w") as fh:
                g = subprocess.Popen([sys.executable, "-m", "gunicorn", "-b", "127.0.0.1:0", "--no-control-socket",
                                      "--log-level", "info", "app:app"], cwd=ROOT, env=env, stdout=fh,
                                     stderr=subprocess.STDOUT)
            port, text = None, ""
            try:
                for _ in range(240):
                    text = open(glog).read()
                    m = re.search(r"Listening at: http://127\.0\.0\.1:(\d+)", text)
                    if m:
                        port = m.group(1)
                    if port and "stripped and compressed before the first visitor" in text:
                        break
                    if g.poll() is not None:
                        break
                    time.sleep(0.5)
                got = {}
                if port and g.poll() is None:
                    gb = f"http://127.0.0.1:{port}"
                    for path in ("/skribl-pad", "/", "/signin"):
                        try:
                            with urllib.request.urlopen(gb + path, timeout=60) as r:
                                got[path] = r.status
                        except urllib.error.HTTPError as e:
                            got[path] = e.code
                    gc = Client()
                    gc.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(gc.jar), _NoRedirect())
                    req = urllib.request.Request(gb + "/signin", headers={"Host": f"localhost:{port}"})
                    with gc.op.open(req, timeout=60) as r:
                        tok = re.search(r'name="social-csrf" content="([^"]+)"', r.read().decode()).group(1)
                    req = urllib.request.Request(gb + "/signin/options", data=b"{}", method="POST",
                                                 headers={"Host": f"localhost:{port}", "Origin": f"http://localhost:{port}",
                                                          "Content-Type": "application/json", "X-Social-CSRF": tok})
                    try:
                        with gc.op.open(req, timeout=60) as r:
                            got["options"] = (r.status, json.loads(r.read().decode()).get("error"))
                    except urllib.error.HTTPError as e:
                        got["options"] = (e.code, json.loads(e.read().decode()).get("error"))
                return got, open(glog).read()
            finally:
                g.terminate()
                try:
                    g.wait(15)
                except subprocess.TimeoutExpired:
                    g.kill()

        d5 = os.path.join(TMP, "deploy-ok.db")
        # A SITE WITH PEOPLE ALREADY (finding people): the chain as it stood
        # before finding people, and somebody who joined then, with no ways of
        # being found yet.
        pre5 = alembic(d5, "upgrade", "6dc6c4054756")
        con = sqlite3.connect(d5)
        con.execute("insert into social_people (public_id, handle, handle_key, display_name, user_handle, is_admin,"
                    " session_gen, age_confirmed_at, created_at) values ('site:adaold', 'adaold', 'adaold', 'Ada Old', x'01',"
                    " 0, 1, '2026-11-01 10:00:00.000000', '2026-11-01 10:00:00.000000')")
        con.commit()
        con.close()
        got_ok, log_ok = gunicorn(d5)
        n5, _, s5 = tables(d5)
        check("gunicorn, started as Render starts it (`gunicorn app:app`, its conf read by name), brings the site's"
              " tables up to date once before any worker, says so, and serves: the Pad, the site, a sign-in begun",
              "social: the site's tables are up to date" in log_ok and want <= n5
              and s5.get("social_alembic_version") == [heads]
              and got_ok.get("/skribl-pad") == 200 and got_ok.get("/signin") == 200
              and (got_ok.get("options") or (0,))[0] == 200,
              f"served {got_ok}; stamps {s5}; log: {[l for l in log_ok.splitlines() if 'social:' in l][:2]}")
        con = sqlite3.connect(d5)
        ways5 = sorted(r[0] for r in con.execute("select w.word_key from social_people_words w join social_people p on"
                                                 " p.id = w.person_id where p.handle_key = 'adaold'"))
        con.close()
        said5 = [ln for ln in log_ok.splitlines() if "ways of being found" in ln]
        check("...and, right after the chain and before any worker, it gives the people already there their ways of"
              " being found (finding people: `flask social words --write`): Ada Old, there before it, has hers (\"ada"
              " old\", \"old\", her @adaold), and the log says so",
              pre5.returncode == 0 and ways5 == ["ada old", "adaold", "old"] and len(said5) == 1
              and "words: 1 person given their ways of being found; 0 left" in said5[0],
              f"pre {pre5.returncode}; ways {ways5}; said {said5}")
        d6 = os.path.join(TMP, "deploy-bad.db")
        con = sqlite3.connect(d6)
        con.execute("create table social_alembic_version (version_num varchar(32) not null primary key)")
        con.execute("insert into social_alembic_version values ('deadbeef0000')")
        con.commit()
        con.close()
        got_bad, log_bad = gunicorn(d6)
        said = next((l for l in log_bad.splitlines() if "could not be brought up to date" in l), "")
        check("a site chain that fails does not take the demo down: it is logged loudly (alembic's own words, no"
              " database address), the Pad and the site's pages are served, and a sign-in begun is a kind 503 (resting)",
              bool(said) and "deadbeef0000" in said and d6 not in log_bad and got_bad.get("/skribl-pad") == 200
              and got_bad.get("/") == 200 and got_bad.get("options") == (503, "resting"),
              f"served {got_bad}; said {said[-200:]!r}")
        spec = __import__("importlib.util").util.spec_from_file_location("gconf_probe", ROOT / "gunicorn.conf.py")
        gconf = __import__("importlib.util").util.module_from_spec(spec)
        spec.loader.exec_module(gconf)
        blanked = gconf._blank_addresses("FAILED: could not connect to postgresql://skribl:hunter2-secret@db.internal:5432/x now")
        check("and a database address in alembic's words never reaches the log: its password is blanked with it",
              "hunter2" not in blanked and "<database address>" in blanked, blanked)

    # ------------------------------------------------------------------ 15
    if part(15, "the new screens: words at 4.5:1, targets 44px, text fields 16px; phone and desk, light and dark"):
        owner = admin(b)
        if "member" not in _admin:
            _admin["member"], _ = new_member(b, "sam_young", "Sam Young")
        member_handle = _admin["member"].handle
        # Somebody asking for a way back in (B02), so Invites lists the ask;
        # let go at the end, as nothing after this section expects one.
        asker = Client()
        asker.get("/signin")
        asker.post("/signin/ask", {"handle": member_handle, "note": "New phone. It’s Sam, from the drawing class."})
        looks = {}
        for screen in ("phone", "desk"):
            for scheme in ("light", "dark"):
                v = Person(b, screen=screen, scheme=scheme)
                # Signed out: sign-in (with a note), a join page with its
                # fields' messages showing, a link that does not work, the
                # kind pages.
                v.pg.goto(BASE + "/signin?out=all")
                v.pg.wait_for_timeout(400)
                looks[(screen, scheme, "signin")] = v.pg.evaluate(READ)
                # Its sheet for a way back in, open (B02): its words, its two
                # fields and its buttons.
                v.pg.click("[data-ask]")
                v.pg.wait_for_timeout(700)
                looks[(screen, scheme, "ask")] = v.pg.evaluate(READ)
                link, _ = cli("invite")
                v.pg.goto(link)
                link_state(v.pg)
                v.pg.fill("#joinHandle", "9")
                v.pg.click("form[data-passkey] button[type=submit]")
                v.pg.wait_for_timeout(300)
                looks[(screen, scheme, "join")] = v.pg.evaluate(READ)
                v.pg.goto(BASE + "/join#" + secrets.token_urlsafe(16))
                link_state(v.pg)
                looks[(screen, scheme, "gone")] = v.pg.evaluate(READ)
                rec, _ = cli("recover", member_handle)
                v.pg.goto(rec)
                link_state(v.pg)
                looks[(screen, scheme, "recover")] = v.pg.evaluate(READ)
                v.pg.goto(BASE + "/")
                v.pg.wait_for_timeout(400)
                looks[(screen, scheme, "home, signed out")] = v.pg.evaluate(READ)
                # A form sent without its token: the kind page that says so.
                # Sent by script, so nothing waits for where it lands unless
                # asked: the read waits for that page (main red after #1060,
                # PostgreSQL's lane: the kind page came after the read had
                # begun, and "Execution context was destroyed").
                with v.pg.expect_navigation(wait_until="load", timeout=30000):
                    v.pg.evaluate("() => { const f = document.createElement('form'); f.method = 'post';"
                                  " f.action = '/signout/everywhere'; document.body.appendChild(f); f.submit(); }")
                v.pg.wait_for_timeout(200)
                looks[(screen, scheme, "stale")] = v.pg.evaluate(READ)
                v.close()
                # Signed in as the admin: You (a note, a rename open, a
                # remove open), Invites (a link just made, the waiting list),
                # the delete confirm with a wrong handle.
                w = Person(b, screen=screen, scheme=scheme)
                w.ctx.add_cookies([pw_cookie(owner.cookie())])
                w.pg.goto(BASE + "/you/passkeys?note=added")
                w.pg.wait_for_timeout(300)
                w.pg.evaluate("() => document.querySelectorAll('.key-more').forEach(d => d.open = true)")
                looks[(screen, scheme, "you")] = w.pg.evaluate(READ)
                w.pg.goto(BASE + "/invites")
                w.pg.click("form[action$='/invites'] button[type=submit]")
                w.pg.wait_for_load_state()
                looks[(screen, scheme, "invites")] = w.pg.evaluate(READ)
                w.pg.goto(BASE + "/you/delete")
                w.pg.fill("#delConfirm", "not-it")
                with w.pg.expect_navigation(timeout=20000):
                    w.pg.click("form[action$='/you/delete'] button[type=submit]")
                w.pg.wait_for_load_state()
                looks[(screen, scheme, "delete")] = w.pg.evaluate(READ)
                w.pg.goto(BASE + "/")
                w.pg.wait_for_timeout(400)
                looks[(screen, scheme, "home, signed in")] = w.pg.evaluate(READ)
                w.close()
        looks = {k: v for k, v in looks.items() if v}
        low = [f"{k[0]} {k[1]} {k[2]}: {x}" for k, v in looks.items() for x in v["low"]]
        reads = sum(v["read"] for v in looks.values())
        lowest = min(((v["lowest"], " ".join(k)) for k, v in looks.items()), default=(0, "nothing"))
        check("every word on sign-in (its ask for a way back in open too), join (its messages showing), a recovery link,"
              " a link that does not work, You, Invites (somebody asking for a way back in), the delete confirm and the"
              " signed-in frame reads at 4.5:1 or more on what is painted behind it",
              reads >= 400 and not low, f"{reads} read, the lowest {lowest}; under 4.5: {low[:5]}")
        small = [f"{k[0]} {k[1]} {k[2]}: {x}" for k, v in looks.items() for x in v["small"]]
        check("every link, button, toggle and field on them is 44px or more each way (phone and desk)",
              not small, "; ".join(small[:6]))
        fields = [f"{k[0]} {k[2]}: {x}" for k, v in looks.items() for x in v["fields"]]
        counted = sum(1 for k in looks if k[2] in ("join", "invites", "delete", "you", "ask"))
        check("every text field is 16px or more, so a phone never magnifies the page on a tap",
              not fields and counted >= 12, "; ".join(fields[:6]))
        rings = [f"{k[0]} {k[1]} {k[2]}: {x}" for k, v in looks.items() for x in v["rings"]]
        ats = {k[2]: v["ats"] for k, v in looks.items() if v["ats"]}
        check("an @ field is one box: the handle's own input wears no ring inside the @ box's (join, Invites, the"
              " delete confirm, the ask for a way back in; it showed as a second line inside the box), phone and desk,"
              " light and dark",
              not rings and {"join", "invites", "delete", "ask"} <= set(ats), f"{json.dumps(ats)}; rings: {rings[:4]}")
        staled = {f"{k[0]} {k[1]}": v.get("where") for k, v in looks.items() if k[2] == "stale"}
        check("...and the form sent without its token is read where it lands, on the kind page at its own address,"
              " never the page it was sent from (phone and desk, light and dark)",
              len(staled) == 4 and all(w == "/signout/everywhere" for w in staled.values()), json.dumps(staled))
        db("delete from social_way_back_asks", write=True)

    # ------------------------------------------------------------------ 16
    # ------------------------------------------------------------------ 17
    if part(17, "a limit is never passed, not even by tries at the very same instant"):
        # The site's limiter, in a process of its own on this suite's
        # database: twelve tries at once against a limit of five, then one at
        # a time. A pause is held where a try is first written (RateEvent's
        # insert), which in the old order, counted and then written, was the
        # gap two tries at once could both pass through (the review of piece
        # 2; DECISIONS, "Where things stand, Nov 10").
        probe = r"""
import json, sys, threading, time
sys.path.insert(0, %r)
from app import app
from social import security as sec
from social.models import RateEvent
import sqlalchemy as sa
sec.LIMITS["probe"] = (5, 3600)
t = RateEvent.__table__
first = t.insert
def held(*a, **k):
    time.sleep(0.05)
    return first(*a, **k)
t.insert = held
N = 12
gate = threading.Barrier(N)
got = []
def one():
    with app.app_context():
        gate.wait()
        try:
            got.append(sec.over("probe", "one-address"))
        except Exception as exc:
            got.append("error: " + type(exc).__name__ + ": " + str(exc).splitlines()[0][:80])
ts = [threading.Thread(target=one) for _ in range(N)]
for x in ts: x.start()
for x in ts: x.join()
def rows():
    with app.app_context():
        with sec.site().engine().connect() as c:
            return c.execute(sa.select(sa.func.count()).select_from(t).where(t.c.bucket == "probe")).scalar()
burst_rows = rows()
after = []
with app.app_context():
    for _ in range(8):
        after.append(sec.over("probe", "one-address"))
print("PROBE " + json.dumps({"burst": got, "burst_rows": burst_rows, "after": after, "rows": rows()}))
""" % str(ROOT)
        out = subprocess.run([sys.executable, "-c", probe], cwd=ROOT, env=ENV, capture_output=True, text=True, timeout=180)
        line = next((x for x in out.stdout.splitlines() if x.startswith("PROBE ")), None)
        got = json.loads(line[6:]) if line else {}
        let = (got.get("burst") or []).count(False)
        after = got.get("after") or []
        more = after.count(False)
        check("a limit is never passed, not even by twelve tries at the very same instant: of twelve at once against a"
              " limit of five, five at most are let through, and only those are counted; then one at a time, the rest"
              " of the five are, and no more",
              bool(got) and len(got["burst"]) == 12 and all(isinstance(x, bool) for x in got["burst"])
              and let <= 5 and got["burst_rows"] == let and let + more == 5
              and after == [False] * more + [True] * (8 - more) and got["rows"] == 5,
              f"{got or (out.stdout[-300:] + out.stderr[-600:])}")

    # ------------------------------------------------------------------ 18
    if part(18, "a passkey is made and used only at the site's own address"):
        other = f"elsewhere.test:{PORT}"
        far = Client(origin=f"http://{other}")
        far.get("/signin", headers={"Host": other})
        st_far, body_far = far.post("/signin/options", {}, headers={"Host": other})[:2]
        home = Client()
        home.get("/signin")
        st_home, body_home = home.post("/signin/options", {})[:2]
        jfar = body_far if isinstance(body_far, dict) else {}
        jhome = body_home if isinstance(body_home, dict) else {}
        check("a passkey is begun only at the site's own address (SKRIBL_SOCIAL_HOSTS): from another, no ceremony,"
              " and the page is told so (its own words); at its own, as ever",
              st_far == 400 and jfar.get("error") == "elsewhere" and "options" not in jfar
              and st_home == 200 and bool(jhome.get("options"))
              and ((jhome.get("options") or {}).get("rpId") in (None, "localhost")),
              f"elsewhere {st_far} {str(jfar)[:120]}; home {st_home} {str(jhome)[:120]}")

    # ------------------------------------------------------------------ 19
    if part(19, "a member's three invites: the card, a link shown once, the join page naming them, taken back, never past three"):
        # The owner's A, three each (Dec 11; DECISIONS.md, "Bringing a friend"):
        # Invite a friend first on a member's Settings; the owner's own link,
        # once, 14 days; the join page saying who sent it; Take back; three
        # held at most (a link waiting, or one somebody joined with); every one
        # on the owner's Invites, any unused one taken back there; a member
        # taken down, their links stopped.
        owner = admin(b)
        theo, _ = new_member(b, "theo19", "Theo Lane")
        kit, _ = new_member(b, "kit19", "Kit Moreno")
        CARD = """() => { const c = document.querySelector('.inv-panel'); if (!c) return null;
            return { title: c.querySelector('h2').textContent.trim(),
                     subs: [...c.querySelectorAll('.panel-sub')].map(p => p.textContent.replace(/\\s+/g, ' ').trim()),
                     link: (c.querySelector('[data-made-link]') || {}).value || null,
                     waiting: [...c.querySelectorAll('.inv-waiting .link-row')].map(r => r.querySelector('form').getAttribute('action')),
                     button: !!c.querySelector('form[action$="/you/invite"] button') }; }"""

        def tap(pg, sel):
            """Press `sel` and wait for the page it brings; False where there is
            nothing to press: a page that is not the one expected is a red row,
            never a stopped section."""
            try:
                if not pg.locator(sel).count():
                    return False
                with pg.expect_navigation(timeout=20000):
                    pg.click(sel, timeout=5000)
                pg.wait_for_load_state()
                return True
            except Exception:
                return False

        def card(p):
            p.pg.goto(BASE + "/you/invite")
            p.pg.wait_for_load_state()
            return p.pg.evaluate(CARD)

        def make(p):
            p.pg.goto(BASE + "/you/invite")
            if not tap(p.pg, "form[action$='/you/invite'] button[type=submit]"):
                return None
            return p.pg.evaluate(CARD)

        def theo_links():
            return db("select i.public_id, i.used_at is not null from social_invites i join social_people p"
                      " on p.id = i.created_by_id where p.handle_key = 'theo19' and i.kind = 'join'")

        def check_code(code):
            c = Client()
            c.get("/join")
            st, j = c.post("/join/check", {"code": code})
            return st, (j if isinstance(j, dict) else {})

        def first_row(p):
            p.pg.goto(BASE + "/you")
            return p.pg.evaluate("() => { const a = document.querySelector('.set-list a.set-row'); return [a.querySelector('b').textContent.trim(),"
                                 " a.querySelector('.how-words > span').textContent.trim(), new URL(a.href).pathname]; }")

        c0 = card(theo)
        owner_card = card(owner)
        owner_at = owner.pg.url.replace(BASE, "")
        rows0 = [first_row(theo), first_row(owner)[0]]
        check("a member's Settings begins with Invite a friend, its row saying how many they have to give; in its place, three"
              " invites, the same link as the owner's, saying it is from them, and Make an invite link; the site's owner has"
              " Invites instead, no such row, and that address is Invites' for them",
              rows0 == [["Invite a friend", "You have 3 to give", "/you/invite"], "Notifications"] and owner_at == "/invites"
              and bool(c0) and c0["title"] == "Invite a friend"
              and c0["subs"] == ["You have 3 invites. Each link works once, for 14 days, and says it’s from you."]
              and c0["button"] and not c0["link"] and not c0["waiting"] and owner_card is None,
              json.dumps({"theo": c0, "owner": owner_card, "at": owner_at, "rows": rows0}))

        m1 = make(theo)
        link1 = (m1 or {}).get("link") or ""
        row1 = db("select kind, julianday(expires_at) - julianday(created_at) from social_invites where code_hash = ?",
                  (hashed(code_of(link1)),))
        again = card(theo)
        owner.pg.goto(BASE + "/invites")
        listed = owner.pg.evaluate("() => [...document.querySelectorAll('.links .key-name')].map(e => e.textContent.trim())")
        check("Make an invite link: the link shown once, in the card, its code after the #; two left and the one"
              " waiting, with Take back; kept as a join link for 14 days; not shown again; on the owner's Invites"
              " as \"Invite link from @theo19\"",
              link1.startswith(BASE + "/join#") and m1["subs"][1].startswith("You have 2 invites.")
              and len(m1["waiting"]) == 1 and [(k, round(d * 24, 2)) for k, d in row1] == [("join", 336.0)]
              and again and not again["link"] and code_of(link1) not in theo.pg.content()
              and "Invite link from @theo19" in listed,
              json.dumps({"made": m1, "row": row1, "again": again, "listed": listed}))

        stranger = Person(b)
        stranger.pg.goto(link1)
        st1 = link_state(stranger.pg)
        by1 = stranger.pg.evaluate("""() => { const b = document.querySelector('[data-link-by]'), i = document.querySelector('[data-link-invited]');
            return { shown: !!b && !b.hidden, words: b ? b.textContent.replace(/\\s+/g, ' ').trim() : null, invited: !!i && !i.hidden }; }""")
        cli_link, _ = cli("invite")
        stranger.pg.goto(cli_link)
        link_state(stranger.pg)
        by_cli = stranger.pg.evaluate("() => { const b = document.querySelector('[data-link-by]'); return !!b && !b.hidden; }")
        check("the join page names who sent it, over the welcome (\"Theo Lane invited you.\"), and the lede no longer"
              " says \"You're invited.\"; a link made at the command line names nobody",
              bool(st1) and st1["ok"] and by1["shown"] and by1["words"] == "Theo Lane invited you."
              and not by1["invited"] and by_cli is False,
              json.dumps({"state": st1, "by": by1, "cli named": by_cli}))
        stranger.close()

        lou = Person(b)
        said = join(lou, link1, "Lou Grant", "lou19")
        c2 = card(theo)
        check("Lou joins with it: Theo still has two to give, and his card says \"Lou Grant joined with one of"
              " yours\"",
              said.get("path") == "/first" and c2 and c2["subs"][0].startswith("You have 2 invites.")
              and any(s.startswith("Lou Grant joined with one of yours,") for s in c2["subs"]) and not c2["waiting"],
              json.dumps({"joined": said.get("path"), "card": c2}))

        m2 = make(theo)
        code2 = code_of((m2 or {}).get("link") or "")
        tapped_back = tap(theo.pg, ".inv-waiting .link-row form button")
        note = text_of(theo.pg, ".note")
        c3 = theo.pg.evaluate(CARD)
        st_back, j_back = check_code(code2)
        check("Take back: the link stops working (the check's one answer for a link that does not work), it is said"
              " kindly, and the invite is his to give again (two)",
              tapped_back and st_back == 404 and "Taken back." in note and c3 and c3["subs"][0].startswith("You have 2 invites.")
              and not c3["waiting"],
              json.dumps({"check": [st_back, j_back], "note": note, "card": c3}))

        made = [make(theo), make(theo)]
        full = card(theo)
        theo.pg.goto(BASE + "/you/invite")
        token = theo.pg.evaluate("() => (document.querySelector('form[action$=\"/you/invite\"] input[name=csrf]')"
                                 " || document.querySelector('input[name=csrf]')).value")
        r = theo.ctx.request.post(BASE + "/you/invite", form={"csrf": token},
                                  headers={"Origin": BASE, "X-Forwarded-For": theo.xff}, max_redirects=0)
        held_rows = theo_links()
        check("three at most: with one used and two waiting, the card says all three are given and offers no button;"
              " asked anyway, nothing is made and it says so",
              full and not full["button"] and full["subs"][0].startswith("You’ve given all three of your invites.")
              and len(full["waiting"]) == 2 and r.status == 303 and "note=no_invites" in (r.headers.get("location") or "")
              and len(held_rows) == 3,
              json.dumps({"card": full, "asked": [r.status, r.headers.get("location")], "held": held_rows}))

        waiting_ids = [a.rsplit("/", 2)[-2] for a in (full or {}).get("waiting", [])]
        kit.pg.goto(BASE + "/you")
        ktoken = kit.pg.evaluate("() => document.querySelector('input[name=csrf]').value")
        rk = kit.ctx.request.post(BASE + f"/you/invite/{waiting_ids[0]}/back" if waiting_ids else BASE + "/you",
                                  form={"csrf": ktoken}, headers={"Origin": BASE, "X-Forwarded-For": kit.xff}, max_redirects=0)
        kept = len(theo_links())
        owner.pg.goto(BASE + "/invites")
        revoked = bool(waiting_ids) and tap(owner.pg, f"form[action$='/invites/{waiting_ids[0]}/revoke'] button")
        after_owner = card(theo)
        codes = [code_of((m or {}).get("link") or "") for m in made]
        gone = [check_code(c)[0] for c in codes]
        check("another member cannot take back Theo's link (nothing goes); the owner can, from Invites: it stops"
              " working, and Theo has one to give again",
              len(waiting_ids) == 2 and kept == 3 and revoked and after_owner and after_owner["subs"][0].startswith("You have 1 invite.")
              and sorted(gone) == [200, 404],
              json.dumps({"kit": rk.status, "kept": kept, "revoked": revoked, "card": after_owner, "checks": gone}))

        live = next((c for c, g in zip(codes, gone) if g == 200), "")
        db("update social_people set taken_down_at = ? where handle_key = 'theo19'", ("2026-01-01 00:00:00",), write=True)
        st_down, _ = check_code(live)
        theo.pg.goto(BASE + "/you/invite")
        n_before = len(theo_links())
        r2 = theo.ctx.request.post(BASE + "/you/invite", form={"csrf": token},
                                   headers={"Origin": BASE, "X-Forwarded-For": theo.xff}, max_redirects=0)
        n_after = len(theo_links())
        db("update social_people set taken_down_at = null where handle_key = 'theo19'", write=True)
        st_up, _ = check_code(live)
        check("a member taken down loses theirs: their waiting link stops working and they make no new one; the"
              " takedown undone, the link works again",
              st_down == 404 and n_after == n_before and st_up == 200,
              json.dumps({"down": st_down, "made while down": n_after - n_before, "undone": st_up}))

        # TWO AT THE VERY SAME INSTANT, at the edge (one left): never past three.
        import threading
        cookie = "; ".join(f"{c['name']}={c['value']}" for c in theo.ctx.cookies(BASE))
        theo.pg.goto(BASE + "/you/invite")
        t2 = theo.pg.evaluate("() => document.querySelector('input[name=csrf]').value")
        gate = threading.Barrier(2)
        codes_got = []

        def at_once():
            req = urllib.request.Request(BASE + "/you/invite", data=urllib.parse.urlencode({"csrf": t2}).encode(),
                                         method="POST", headers={"Cookie": cookie, "Origin": BASE, "X-Forwarded-For": theo.xff,
                                                                 "Content-Type": "application/x-www-form-urlencoded"})
            gate.wait()
            try:
                with urllib.request.build_opener(_NoRedirect()).open(req, timeout=30) as resp:
                    codes_got.append(resp.status)
            except urllib.error.HTTPError as e:
                codes_got.append(e.code)
        ts = [threading.Thread(target=at_once) for _ in range(2)]
        for x in ts:
            x.start()
        for x in ts:
            x.join()
        check("two made at the very same instant with one left: never past three held, and neither answered with the"
              " resting page (the reads end before the write: a double tap's second is never \"database is locked\")",
              len(theo_links()) <= 3 and len(codes_got) == 2 and all(c_ in (200, 303) for c_ in codes_got),
              json.dumps({"answers": codes_got, "held": len(theo_links())}))
        for p_ in (theo, kit, lou):
            p_.close()

    # ------------------------------------------------------------------ 20
    if part(20, "a way back in for a lost passkey: asked from Sign in, the same answer for any handle; an admin makes"
                " the link or lets it go"):
        # The review's B02, A (the owner's "All yes", Dec 16; DECISIONS.md, "A
        # way back in for a lost passkey"): "Lost them all? Ask for a one-time
        # link" on Sign in, a sheet for a handle and what helps an admin know
        # it is them, Asked whatever the handle; an admin's Invites lists the
        # asks, Make a sign-in link or Not now; Settings says how many; three
        # an hour from one address, one open ask a person; back in, or gone,
        # an ask goes with them. No bell, no push.
        owner = admin(b)
        ana, _ = new_member(b, "ana20", "Ana Ruiz")
        bo, _ = new_member(b, "bo20", "Bo Lind")
        ana_id = db("select id from social_people where handle_key = 'ana20'")[0][0]
        bo_id = db("select id from social_people where handle_key = 'bo20'")[0][0]

        def asks():
            return db("select p.handle, a.note from social_way_back_asks a join social_people p on p.id = a.person_id"
                      " order by a.id")

        def links(pid):
            return db("select count(*) from social_invites where kind = 'recover' and for_person_id = ?"
                      " and used_at is null", (pid,))[0][0]

        def press_on(pg, sel):
            """Press `sel` and wait for the page it brings; nothing there to
            press is a red row below, never a stopped section."""
            try:
                if not pg.locator(sel).count():
                    return False
                with pg.expect_navigation(timeout=20000):
                    pg.click(sel, timeout=5000)
                pg.wait_for_load_state()
                return True
            except Exception:
                return False
        db("delete from social_way_back_asks", write=True)
        v = Person(b, screen="phone")
        v.pg.goto(BASE + "/signin")
        v.pg.wait_for_timeout(400)
        line = v.pg.evaluate("""() => { const p = document.querySelector('.si-lost'), x = p && p.querySelector('[data-ask]');
            if (!x) return null; const r = x.getBoundingClientRect();
            return { words: p.textContent.replace(/\\s+/g, ' ').trim(), w: Math.round(r.width), h: Math.round(r.height),
                     before: p.previousElementSibling.textContent.trim() }; }""")
        v.pg.click("[data-ask]")
        v.pg.wait_for_timeout(700)
        # WHAT IS PAINTED, never what is marked: a row's own display beats the
        # hidden attribute (the sheet's Done showed under Send, and its fields
        # stayed once Asked, under a check that read the attribute).
        SHEET = """() => { const s = document.getElementById('askSheet'), t = s && s.querySelector('#askTitle');
            const shown = e => e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden';
            return { open: !!s && !s.hidden && s.classList.contains('is-open'), title: t && t.textContent.trim(),
                     lede: s && s.querySelector('.post-lede').textContent.trim(),
                     fields: s ? [...s.querySelectorAll('input, textarea')].filter(e => e.type !== 'hidden' && shown(e))
                                  .map(e => [e.id, parseFloat(getComputedStyle(e).fontSize)]) : [],
                     parts: s ? [...s.querySelectorAll('[data-ask-part]')].filter(shown).length : -1,
                     buttons: s ? [...s.querySelectorAll('.post-sheet-acts button')].filter(shown).map(e => e.textContent.trim()) : [],
                     focus: document.activeElement && document.activeElement.id }; }"""
        sheet = v.pg.evaluate(SHEET)
        check("Sign in says, under how a new phone signs in: \"Lost them all? Ask for a one-time link\", the button 44px"
              " or more; it raises its sheet (\"Ask for a one-time link\", who makes it and how it works), the handle"
              " ready to type, its two fields 16px or more, Cancel and Send",
              bool(line) and line["words"] == "Lost them all? Ask for a one-time link" and line["h"] >= 44
              and line["before"] == "Choose Sign in with a passkey, and your browser can use the phone your passkey is on."
              and sheet["open"] and sheet["title"] == "Ask for a one-time link"
              and sheet["lede"].startswith("One of Blooby’s admins makes it, and gets it to you the way you already know")
              and [f for f, _ in sheet["fields"]] == ["askHandle", "askNote"] and all(fs >= 16 for _, fs in sheet["fields"])
              and sheet["buttons"] == ["Cancel", "Send"] and sheet["focus"] == "askHandle", json.dumps([line, sheet]))
        v.pg.fill("#askHandle", "ana20")
        v.pg.fill("#askNote", "New phone. It’s Ana, from the drawing class.")
        press_on(v.pg, "[data-ask-send]")
        try:
            v.pg.wait_for_function("() => document.querySelector('#askTitle').textContent.trim() === 'Asked'", timeout=10000)
        except Exception:
            pass
        sent = v.pg.evaluate(SHEET)
        kept = asks()
        check("Send asks: the sheet says Asked (\"Keep an eye out: one of Blooby’s admins will get a one-time link to you\"),"
              " its fields gone and Done in their place; the ask is kept once, for Ana, with what she wrote",
              sent["title"] == "Asked" and sent["lede"].startswith("Keep an eye out: one of Blooby’s admins will get a")
              and sent["fields"] == [] and sent["parts"] == 0 and sent["buttons"] == ["Done"]
              and sent["focus"] != "askHandle"
              and kept == [("ana20", "New phone. It’s Ana, from the drawing class.")], json.dumps([sent, kept]))
        v.close()
        c = Client()
        c.get("/signin")
        nobody = c.post("/signin/ask", {"handle": "nobody_here_20", "note": "hello"})
        again = c.post("/signin/ask", {"handle": "@ana20", "note": "a second note"})
        bare = c.post("/signin/ask", {"handle": "", "note": ""})
        check("the same answer for any handle, so no answer says who has one: asked, for a handle nobody has (nothing"
              " kept) and for Ana again (her open ask stays as it was, what she wrote too); no handle at all is asked for",
              nobody == (200, {"asked": True}) and again == (200, {"asked": True}) and asks() == kept
              and bare[0] == 400 and (bare[1] or {}).get("error") == "handle", json.dumps([nobody, again, bare]))
        limited = c.post("/signin/ask", {"handle": "bo20", "note": ""})
        d = Client()
        d.get("/signin")
        fine = d.post("/signin/ask", {"handle": "bo20", "note": "Bo here"})
        check("three asks an hour from one address, then 429 and nothing kept; another address is not held up",
              limited[0] == 429 and fine == (200, {"asked": True}) and [h for h, _ in asks()] == ["ana20", "bo20"],
              json.dumps([limited[0], fine, asks()]))
        owner.pg.goto(BASE + "/you")
        owner.pg.wait_for_load_state()
        said = (text_of(owner.pg, ".set-list a[href$='/running'] [data-set-line]") or "").strip()
        bo.pg.goto(BASE + "/you")
        bo.pg.wait_for_load_state()
        members = bo.pg.evaluate("() => document.body.innerText.includes('asking for a way back in')")
        owner.pg.goto(BASE + "/invites")
        owner.pg.wait_for_load_state()
        listed = owner.pg.evaluate("""() => { const s = document.querySelector('[aria-labelledby=askListTitle]'); if (!s) return null;
            const panels = [...document.querySelectorAll('.acct > section.panel')];
            return { first: panels.indexOf(s) === 0, title: s.querySelector('h2').textContent.trim(),
                     sub: s.querySelector('.panel-sub').textContent.trim(),
                     rows: [...s.querySelectorAll('.ask-row')].map(r => [r.querySelector('.key-name').textContent.trim(),
                            r.querySelector('.key-meta').textContent.replace(/\\s+/g, ' ').trim(),
                            [...r.querySelectorAll('button')].map(x => x.textContent.trim())]) }; }""")
        check("an admin's Invites says who is asking first: \"Asking for a way back in\", to send the link the way they"
              " already reach them, never to an address in an ask; newest first, each their name and handle, when, what"
              " they wrote, then Not now and Make a sign-in link. Their Settings' Running Blooby says \"2 asking for a way back in\";"
              " a member's says nothing of it",
              said == "2 asking for a way back in" and members is False
              and bool(listed) and listed["first"] and listed["title"] == "Asking for a way back in"
              and listed["sub"] == "Make their sign-in link, then send it the way you already reach them: never to an"
                                   " address written in an ask."
              and listed["rows"] == [["Bo Lind · @bo20", "Asked just now · “Bo here”", ["Not now", "Make a sign-in link"]],
                                     ["Ana Ruiz · @ana20", "Asked just now · “New phone. It’s Ana, from the drawing class.”",
                                      ["Not now", "Make a sign-in link"]]],
              json.dumps([said, members, listed]))
        before = links(ana_id)
        press_on(owner.pg, ".ask-row:has-text('@ana20') form[action$='/link'] button")
        made = owner.pg.evaluate("() => ({ title: (document.querySelector('#madeTitle') || {}).textContent || null,"
                                 " link: (document.querySelector('[data-made-link]') || {}).value || null })")
        if not press_on(owner.pg, ".ask-row:has-text('@bo20') form[action$='/not-now'] button"):
            owner.pg.goto(BASE + "/invites")
        gone_panel = owner.pg.locator("[aria-labelledby=askListTitle]").count()
        check("Make a sign-in link makes Ana's (\"Here’s the sign-in link for @ana20\", shown once) and her ask goes; Not"
              " now lets Bo's go with nothing made; with none left, no heading is left over nothing",
              made["title"] == "Here’s the sign-in link for @ana20" and "/recover#" in (made["link"] or "")
              and links(ana_id) == before + 1 and links(bo_id) == 0 and asks() == [] and gone_panel == 0,
              json.dumps([made, links(ana_id), links(bo_id), asks(), gone_panel]))
        e = Client()
        e.get("/signin")
        e.post("/signin/ask", {"handle": "bo20", "note": ""})
        had = len(asks())
        sign_out_here(bo)
        back = signin(bo)
        check("back in by a passkey, an ask of theirs goes by itself (Bo asked again, then signed in)",
              had == 1 and back.get("path") == "/" and asks() == [], json.dumps([had, back, asks()]))
        e.post("/signin/ask", {"handle": "ana20", "note": ""})
        had = len(asks())
        ana.pg.goto(BASE + "/you/delete")
        ana.pg.fill("#delConfirm", "@ana20")
        with ana.pg.expect_navigation(timeout=20000):
            ana.pg.click("form[action$='/you/delete'] button[type=submit]")
        ana.pg.wait_for_load_state()
        check("...and with them: an ask of theirs goes with their account", had == 1 and asks() == [],
              json.dumps([had, asks()]))
        # SAID BY THE CODE, NOT LEFT TO THE CASCADE: on a copy of the database,
        # with SQLite's cascade off (SKRIBL_SQLITE_FOREIGN_KEYS=0, the
        # documented opt-out), deleting Bo takes the ask he made again.
        e.post("/signin/ask", {"handle": "bo20", "note": ""})
        copy = os.path.join(TMP, "asks-copy.db")
        src, dst = OWN.connect(), sqlite3.connect(copy)
        src.backup(dst)
        src.close()
        dst.close()
        PROBE = r"""
import json, sys
from app import create_app, db
import sqlalchemy as sa
app = create_app()
with app.app_context():
    from social.models import Person, WayBackAsk
    from social.accounts import delete_person
    fk = db.session.execute(sa.text("PRAGMA foreign_keys")).scalar()
    pid = db.session.execute(sa.select(Person.id).where(Person.handle_key == sys.argv[1])).scalar_one()
    n = lambda: db.session.execute(sa.select(sa.func.count()).select_from(WayBackAsk)
                                   .where(WayBackAsk.person_id == pid)).scalar()
    before = n()
    delete_person(db.session, pid)
    db.session.commit()
    print(json.dumps({"fk": fk, "asks": [before, n()]}))
"""
        probe = subprocess.run([sys.executable, "-c", PROBE, "bo20"], cwd=ROOT, capture_output=True, text=True,
                               timeout=120, env=dict(ENV, DATABASE_URL=f"sqlite:///{copy}", SKRIBL_SQLITE_FOREIGN_KEYS="0"))
        try:
            said = json.loads(probe.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            said = {"exit": probe.returncode, "err": probe.stderr.strip()[-300:]}
        check("...said by the code, never left to the cascade: with SQLite's cascade off, deleting Bo takes his ask",
              said.get("fk") == 0 and said.get("asks") == [1, 0], json.dumps(said))
        for p_ in (ana, bo):
            p_.close()

    # ------------------------------------------------------------------ 21
    if part(21, "your signed-in devices (N7): each listed in Signing out with its own days, one signed out from another"):
        from datetime import date, datetime, timedelta, timezone

        from itsdangerous import TimestampSigner, URLSafeTimedSerializer
        sys.path.insert(0, str(ROOT))
        from social.signins import describe, name_of
        IPHONE = ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko)"
                  " Version/18.1 Mobile/15E148 Safari/604.1")
        IPHONE_APP = ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko)"
                      " Mobile/15E148")
        MAC = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko)"
               " Version/18.1 Safari/605.1.15")
        WIN = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0"
        EDGE = WIN + " Safari/537.36 Edg/131.0.0.0"
        ANDROID = ("Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko)"
                   " Chrome/131.0.0.0 Mobile Safari/537.36")

        # (a) THE NAMES, from what a browser says of itself (signins.describe),
        # read in this process: an app's own browser before the browsers its
        # words borrow, Edge and Opera before Chrome, all before Safari.
        table = [
            (IPHONE, None, "phone", "iPhone · Safari"),
            (IPHONE_APP, None, "phone", "iPhone · Home Screen app"),          # a Home Screen app names no browser
            (IPHONE, {"app": True}, "phone", "iPhone · Home Screen app"),     # ...and its page says it is one
            (IPHONE_APP, {"app": False, "ipad": False}, "phone", "iPhone"),   # an app's own browser: unknown
            (IPHONE.replace("Version/18.1", "CriOS/131.0.6778.73"), None, "phone", "iPhone · Chrome"),
            (IPHONE.replace("Version/18.1", "FxiOS/133.0"), None, "phone", "iPhone · Firefox"),
            (IPHONE.replace("Version/18.1", "GSA/345.0"), None, "phone", "iPhone · Google app"),
            (IPHONE_APP + " Instagram 360.0.0", None, "phone", "iPhone · Instagram"),
            (MAC, {"ipad": True}, "tablet", "iPad · Safari"),                 # Safari on an iPad says Mac
            (MAC, None, "computer", "Mac · Safari"),
            (ANDROID, None, "phone", "Android phone · Chrome"),
            (ANDROID.replace(" Mobile", ""), None, "tablet", "Android tablet · Chrome"),
            (ANDROID.replace("Chrome/131.0.0.0", "SamsungBrowser/26.0 Chrome/131.0.0.0"), None, "phone",
             "Android phone · Samsung Internet"),
            (EDGE, None, "computer", "Windows computer · Edge"),
            (WIN + " Safari/537.36", None, "computer", "Windows computer · Chrome"),
            (WIN + " Safari/537.36 OPR/115.0.0.0", None, "computer", "Windows computer · Opera"),
            ("Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0", None, "computer",
             "Windows computer · Firefox"),
            ("Mozilla/5.0 (X11; CrOS x86_64 14541.0.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0"
             " Safari/537.36", None, "computer", "Chromebook · Chrome"),
            ("Mozilla/5.0 (X11; Linux x86_64; rv:133.0) Gecko/20100101 Firefox/133.0", None, "computer",
             "Linux computer · Firefox"),
            ("curl/8.5.0", None, "computer", "Phone or computer"),
            ("", None, "computer", "Phone or computer"),
        ]
        named = [(describe(ua, h)[0], name_of(*describe(ua, h)[1:])) for ua, h, _, _ in table]
        want_named = [(k, n) for _, _, k, n in table]
        check("a sign-in is named from what its browser says of itself: iPhone, iPad (that says Mac, as its page tells),"
              " Android phone or tablet, Mac, Windows computer, Chromebook, Linux computer; Safari, Chrome, Edge,"
              " Firefox, Opera, Samsung Internet, an app's own browser by its name, and the Home Screen app",
              named == want_named,
              "; ".join(f"{g} not {w}" for g, w in zip(named, want_named) if g != w))

        def panel(pg):
            """Settings' Signed in as drawn: the line under its title, each
            row's name, its line, whether it is this device's and its button,
            what it asks, and the panel's wide buttons."""
            pg.goto(BASE + "/you/signed-in")
            return pg.evaluate("""() => { const t = document.getElementById('outTitle'); if (!t) return null;
              const s = t.closest('section'), sub = s.querySelector(':scope > .panel-sub');
              const one = (e, q) => { const x = e.querySelector(q); return x ? x.textContent.trim() : null; };
              return { sub: sub ? sub.textContent.trim() : null,
                rows: [...s.querySelectorAll('ul.devices > li.key')].map(li => ({
                  name: one(li, '.key-name'), meta: one(li, '.key-meta'), here: li.hasAttribute('data-here'),
                  button: one(li, 'summary'), label: li.querySelector('summary') ? li.querySelector('summary').getAttribute('aria-label') : null,
                  ask: one(li, '.key-form p'), go: one(li, '.key-form button'),
                  icon: li.querySelector('.key-ic svg') ? li.querySelector('.key-ic svg').innerHTML.slice(0, 24) : null })),
                wide: [...s.querySelectorAll(':scope > form button')].map(b => b.textContent.trim()) }; }""")

        def rows_of(handle):
            return db("select s.public_id, s.kind, s.device, s.browser, s.signed_in_on, s.seen_on, s.ended, s.mark"
                      " from social_signins s join social_people p on p.id = s.person_id where p.handle_key = ?"
                      " order by s.id", (handle,))

        def local_day(z):
            return (datetime.now(timezone.utc) - timedelta(minutes=z)).date() if z is not None else \
                datetime.now(timezone.utc).date()

        def said_day(d, today):
            d = d if isinstance(d, date) else date.fromisoformat(d)
            if d >= today:
                return "today"
            if d == today - timedelta(days=1):
                return "yesterday"
            w = f"{d:%b} {d.day}"
            return w if d.year == today.year else f"{w}, {d.year}"

        # (b) A JOIN ON AN IPHONE, in a zone whose day is not UTC's right now
        # (so a day kept in UTC would read wrong): one row, its days its own.
        far = ("Pacific/Kiritimati", -840) if datetime.now(timezone.utc).hour >= 11 else ("Pacific/Pago_Pago", 660)
        link, _ = cli("invite")
        ph = Person(b, user_agent=IPHONE, timezone_id=far[0])
        joined = join(ph, link, "Nell Vance", "nell")
        z = (session_data((ph.cookie() or {}).get("value", "")) or {}).get("z")
        mine = rows_of("nell")
        cols = OWN.columns("social_signins")
        check(f"joining on an iPhone ({far[0]}, {far[1]:+d} minutes from UTC) makes one row: phone, iPhone, Safari,"
              " signed in and last here on its own day, not UTC's; its cookie carries its offset (z), and the row"
              " keeps nothing else: no browser's words, no address, no time of day",
              joined.get("path") == "/first" and z == far[1] and len(mine) == 1
              and mine[0][1:7] == ("phone", "iPhone", "Safari", str(local_day(far[1])), str(local_day(far[1])), 0)
              and local_day(far[1]) != datetime.now(timezone.utc).date()
              and cols == ["id", "public_id", "person_id", "mark", "kind", "device", "browser", "signed_in_on",
                           "seen_on", "ended"],
              f"joined {joined.get('path')}; z {z}; rows {[r[:7] for r in mine]}; columns {cols}")
        one = panel(ph.pg)
        check("Settings' Signed in lists it: \"You’re signed in on this phone only.\", iPhone · Safari, \"This phone ·"
              " signed in today\", no button on its own row, and the wide buttons say Sign out of this phone and Sign"
              " out everywhere",
              one and one["sub"] == "You’re signed in on this phone only." and len(one["rows"]) == 1
              and one["rows"][0]["name"] == "iPhone · Safari" and one["rows"][0]["meta"] == "This phone · signed in today"
              and one["rows"][0]["here"] and one["rows"][0]["button"] is None
              and one["wide"] == ["Sign out of this phone", "Sign out everywhere"],
              json.dumps(one))

        # (c) A SECOND DEVICE: a Windows computer signed in by its own passkey
        # ceremony (the same passkey, as a synced one would be).
        def device(owner, ua, screen="desk", **kw):
            """Another of Nell's devices, in the phone's zone, signed in with
            her passkey: a count past the one the site holds, or it is
            refused as a copied key (section 4)."""
            d = Person(b, screen=screen, user_agent=ua, timezone_id=far[0], **kw)
            cred = {k: v for k, v in owner.creds()[0].items() if k in ("credentialId", "isResidentCredential", "rpId",
                                                                       "privateKey", "userHandle")}
            cred["signCount"] = (db("select max(k.sign_count) from social_passkeys k join social_people p"
                                    " on p.id = k.person_id where p.handle_key = 'nell'")[0][0] or 0) + 5
            d.cdp.send("WebAuthn.addCredential", {"authenticatorId": d.aid, "credential": cred})
            return d, signin(d)
        pc, at = device(ph, EDGE)
        two = panel(ph.pg)
        pcs = panel(pc.pg)
        check("a second device listed on both: on the phone \"You’re signed in on these 2.\", this phone first and the"
              " Windows computer · Edge \"Signed in today\" with a Sign out; on the computer, \"This computer · signed"
              " in today\" and Sign out of this computer, the iPhone with its Sign out",
              at.get("path") == "/" and two and two["sub"] == "You’re signed in on these 2."
              and [(r["name"], r["meta"], r["here"], r["button"]) for r in two["rows"]]
              == [("iPhone · Safari", "This phone · signed in today", True, None),
                  ("Windows computer · Edge", "Signed in today", False, "Sign out")]
              and pcs and [(r["name"], r["here"], r["button"]) for r in pcs["rows"]]
              == [("Windows computer · Edge", True, None), ("iPhone · Safari", False, "Sign out")]
              and pcs["rows"][0]["meta"] == "This computer · signed in today"
              and pcs["wide"] == ["Sign out of this computer", "Sign out everywhere"],
              f"computer {at.get('path')}; phone {json.dumps(two)}; computer {json.dumps(pcs)}")
        other = two["rows"][1] if two and len(two["rows"]) > 1 else {}
        check("its Sign out says which (\"Sign out of the Windows computer, Edge\") and asks once: \"Sign out of the"
              " Windows computer? Coming back there takes your passkey.\", Sign out there",
              other.get("label") == "Sign out of the Windows computer, Edge"
              and other.get("ask") == "Sign out of the Windows computer? Coming back there takes your passkey."
              and other.get("go") == "Sign out there", json.dumps(other))

        # (d) SIGNED OUT FROM THE PHONE: the computer's next page is signed
        # out, on the site and to Skribl; its nudges go, the phone's stay.
        ph_mark, pc_mark = rows_of("nell")[0][7], rows_of("nell")[1][7]
        for ep, mk in (("https://push.example/pc", pc_mark), ("https://push.example/ph", ph_mark)):
            db("insert into social_push_subscriptions (person_id, endpoint, p256dh, auth, gen, browser, replies, mentions,"
               " likes, follows, reposts, letters, badge, created_at) select id, ?, 'k', 'a', session_gen, ?, true, true, false, false,"
               " false, true, true, '2026-12-20 00:00:00' from social_people where handle_key = 'nell'", (ep, mk), write=True)
        drafts_before = pc.ctx.request.get(BASE + "/api/drafts").status
        ph.pg.goto(BASE + "/you/signed-in")
        ph.pg.click("ul.devices li.key:not([data-here]) summary")
        with ph.pg.expect_navigation(timeout=15000):
            ph.pg.click("ul.devices li.key:not([data-here]) form button[type=submit]")
        note = text_of(ph.pg, ".note")
        pc.pg.goto(BASE + "/you")
        pc_at = pc.pg.url
        drafts_after = pc.ctx.request.get(BASE + "/api/drafts").status
        after = rows_of("nell")
        check("Sign out there signs the computer out: Settings says \"Signed out there. Coming back takes your"
              " passkey.\", the computer's next page is the sign-in page and Skribl's drafts answer it 401, its row is"
              " ended, and the phone is still signed in",
              note == "Signed out there. Coming back takes your passkey." and "/signin" in pc_at
              and drafts_before == 200 and drafts_after == 401 and [r[6] for r in after] == [0, 1]
              and ph.who() == "nell" and pc.who() is None,
              f"note {note!r}; computer at {pc_at}; drafts {drafts_before} then {drafts_after}; ended {[r[6] for r in after]}")
        pushes = db("select endpoint from social_push_subscriptions where endpoint like 'https://push.example/%'"
                    " order by endpoint")
        check("...and takes the computer's nudges with it (they carry its mark), leaving the phone's",
              pushes == [("https://push.example/ph",)], str(pushes))
        gone = panel(ph.pg)
        check("...and the list has only this phone again", gone and [r["name"] for r in gone["rows"]] == ["iPhone · Safari"]
              and gone["sub"] == "You’re signed in on this phone only.", json.dumps(gone))

        # (e) NEVER ANOTHER'S: a row of somebody else's, posted with my own
        # page's token, signs nobody out.
        ivo, _ = new_member(b, "ivo", "Ivo Brandt")
        ivo_row = rows_of("ivo")[0][0]
        tok = ph.pg.get_attribute("meta[name=social-csrf]", "content")
        r_other = ph.ctx.request.post(BASE + f"/signins/{ivo_row}/out", form={"csrf": tok},
                                      headers={"Origin": BASE}, max_redirects=0)
        r_bare = ph.ctx.request.post(BASE + f"/signins/{ivo_row}/out", form={"csrf": "nope"},
                                     headers={"Origin": BASE}, max_redirects=0)
        check("a row of somebody else's, posted from my own Settings with its token, signs nobody out (back to Settings,"
              " their row live, they still signed in); without the token the form is refused (403)",
              r_other.status == 303 and rows_of("ivo")[0][6] == 0 and ivo.who() == "ivo" and r_bare.status == 403,
              f"theirs {r_other.status}, row ended {rows_of('ivo')[0][6]}, they are {ivo.who()}; no token {r_bare.status}")

        # (f) SIGNING OUT HERE ENDS ITS ROW: a copy of the cookie taken before
        # is nobody's too (before N7 it stayed good until Sign out everywhere).
        copied = dict(ivo.cookie())
        sign_out_here(ivo)
        thief = b.new_context(**DESK, extra_http_headers={"X-Forwarded-For": address()})
        thief.add_cookies([pw_cookie(copied)])
        stolen = thief.request.get(BASE + "/you", max_redirects=0)
        thief.close()
        check("Sign out here ends this sign-in's row, so a copy of its cookie taken before is nobody's (sent to sign in)",
              [r[6] for r in rows_of("ivo")] == [1] and stolen.status == 303, f"rows {rows_of('ivo')}; copy {stolen.status}")

        # (g) A SIGN-IN FROM BEFORE THE LIST: a cookie the site signed three
        # days ago with no row (and no z) is given one on its next page, its
        # day the cookie's own; signed out from another device, it stays out.
        key = hmac.new(ENV["SECRET_KEY"].encode(), b"skribl site: sessions, tokens and limits", hashlib.sha256).digest()

        class Then(TimestampSigner):
            def get_timestamp(self):
                return int(time.time()) - 3 * 86400
        pid_gen = db("select public_id, session_gen from social_people where handle_key = 'nell'")[0]
        old = URLSafeTimedSerializer(key, salt="social-session", signer=Then).dumps(
            {"s": base64.urlsafe_b64encode(secrets.token_bytes(16)).rstrip(b"=").decode(), "p": pid_gen[0], "g": pid_gen[1]})
        was = Person(b, screen="desk", user_agent=MAC)
        was.ctx.add_cookies([{"name": "social_session", "value": old, "domain": "localhost", "path": "/",
                              "httpOnly": True, "sameSite": "Lax"}])
        before_rows = len(rows_of("nell"))
        then = panel(was.pg)
        made = rows_of("nell")
        utc_then = (datetime.now(timezone.utc) - timedelta(days=3)).date()
        check("a sign-in from before the list (its cookie signed three days ago, no row, no offset) is given one on its"
              " next page: Mac · Safari, signed in on its cookie's own day, last here today; its own Settings says"
              " \"This computer · signed in <that day>\"",
              len(made) == before_rows + 1 and made[-1][1:7] == ("computer", "Mac", "Safari", str(utc_then),
                                                                  str(datetime.now(timezone.utc).date()), 0)
              and then and then["rows"] and then["rows"][0]["here"]
              and then["rows"][0]["meta"] == f"This computer · signed in {said_day(utc_then, datetime.now(timezone.utc).date())}",
              f"rows {[r[1:7] for r in made]}; its panel {json.dumps(then)}")
        seen = panel(ph.pg)
        mac = next((r for r in (seen or {}).get("rows", []) if r["name"] == "Mac · Safari"), {})
        today_ph = local_day(far[1])
        check("...and the phone lists it: \"Signed in <that day> · last here today\", read on the phone's own day",
              mac.get("meta") == f"Signed in {said_day(utc_then, today_ph)} · last here {said_day(datetime.now(timezone.utc).date(), today_ph)}",
              json.dumps(mac))
        ph.pg.goto(BASE + "/you/signed-in")
        ph.pg.click("ul.devices li.key:not([data-here]) summary")
        with ph.pg.expect_navigation(timeout=15000):
            ph.pg.click("ul.devices li.key:not([data-here]) form button[type=submit]")
        out1 = was.ctx.request.get(BASE + "/you", max_redirects=0).status
        again = was.ctx.request.get(BASE + "/you", max_redirects=0).status
        check("...signed out from the phone, it is out, and stays out: its ended row is not made again",
              out1 == 303 and again == 303 and len(rows_of("nell")) == len(made) and rows_of("nell")[-1][6] == 1,
              f"{out1} {again}; rows {[r[1:7] for r in rows_of('nell')]}")
        was.close()

        # (h) LAST HERE MOVES ON, once a day: a device last seen two days ago
        # is today's on its next page.
        pc2, _ = device(ph, EDGE)
        pc2_id = rows_of("nell")[-1][0]
        db("update social_signins set signed_in_on = ?, seen_on = ? where public_id = ?",
           (str(utc_then), str(utc_then + timedelta(days=1)), pc2_id), write=True)
        mid = panel(ph.pg)
        pc2.pg.goto(BASE + "/")
        moved = db("select seen_on from social_signins where public_id = ?", (pc2_id,))[0][0]
        late = panel(ph.pg)
        row_mid = next((r for r in (mid or {}).get("rows", []) if r["name"] == "Windows computer · Edge"), {})
        row_late = next((r for r in (late or {}).get("rows", []) if r["name"] == "Windows computer · Edge"), {})
        check("a device last here two days ago says so (\"last here <that day>\"), and its next page makes it today's",
              row_mid.get("meta") == f"Signed in {said_day(utc_then, today_ph)} · last here {said_day(utc_then + timedelta(days=1), today_ph)}"
              and moved == str(today_ph) and row_late.get("meta", "").endswith("· last here today"),
              f"before {row_mid.get('meta')!r}; seen_on {moved}; after {row_late.get('meta')!r}")

        # (i) AS LONG AS ITS COOKIE LASTS: a row signed in 32 days ago is not
        # listed (31 would be, read from a day behind UTC's); one 40 days ago
        # is swept at the next sign-in, the 32 kept.
        for days, tag in ((32, "r32"), (40, "r40")):
            d0 = str(datetime.now(timezone.utc).date() - timedelta(days=days))
            db("insert into social_signins (public_id, person_id, mark, kind, device, browser, signed_in_on, seen_on, ended)"
               " select ?, id, ?, 'computer', 'Mac', 'Safari', ?, ?, false from social_people where handle_key = 'nell'",
               (tag, "mark-" + tag, d0, d0), write=True)
        listed = panel(ph.pg)
        pc3, _ = device(ph, EDGE)
        left = {r[0] for r in rows_of("nell")}
        check("a sign-in is listed as long as its cookie lasts (30 days): one 32 days old is not, and one 40 days old is"
              " swept at the next sign-in while the 32's row waits out its two days",
              listed and not any(r["name"] == "Mac · Safari" for r in listed["rows"])
              and "r32" in left and "r40" not in left,
              f"listed {[r['name'] for r in (listed or {}).get('rows', [])]}; rows {sorted(left)}")

        # (k) DELETING AN ACCOUNT takes its rows in code: with SQLite's cascade
        # off, on a copy.
        copy = os.path.join(TMP, "signins-cascade-off.db")
        src, dst = OWN.connect(), sqlite3.connect(copy)
        src.backup(dst)
        src.close()
        dst.close()
        PROBE21 = r"""
import json, sys
from app import create_app, db
import sqlalchemy as sa
app = create_app()
with app.app_context():
    from social.models import Person, SignIn
    from social.accounts import delete_person
    fk = db.session.execute(sa.text("PRAGMA foreign_keys")).scalar()
    who = db.session.execute(sa.select(Person).where(Person.handle_key == sys.argv[1])).scalar_one()
    n = lambda w: db.session.execute(sa.select(sa.func.count()).select_from(SignIn).where(w)).scalar()
    had, others = n(SignIn.person_id == who.id), n(SignIn.person_id != who.id)
    pid = who.id
    delete_person(db.session, pid)
    db.session.commit()
    print(json.dumps({"fk": fk, "had": had, "left": n(SignIn.person_id == pid), "others": others,
                      "kept": n(SignIn.person_id != pid)}))
"""
        probe = subprocess.run([sys.executable, "-c", PROBE21, "ivo"], cwd=ROOT, capture_output=True, text=True,
                               timeout=120, env=dict(ENV, DATABASE_URL=f"sqlite:///{copy}", SKRIBL_SQLITE_FOREIGN_KEYS="0"))
        try:
            said = json.loads(probe.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            said = {"exit": probe.returncode, "err": probe.stderr.strip()[-300:]}
        check("deleting an account takes its sign-ins in code (SQLite's cascade off, on a copy), and leaves everybody"
              " else's", said.get("fk") == 0 and said.get("had", 0) >= 1 and said.get("left") == 0
              and said.get("others", 0) >= 1 and said.get("kept") == said.get("others"), json.dumps(said))
        # (j) SIGN OUT EVERYWHERE deletes every row of theirs.
        sign_out_here(ph, everywhere=True)
        check("Sign out everywhere deletes every row of theirs (their generation moved on: no cookie needs one)",
              rows_of("nell") == [] and ph.who() is None and pc3.who() is None, str(rows_of("nell")))

        for p_ in (ph, pc, pc2, pc3, ivo):
            p_.close()

    if part(22, "it is you, shown once more: a passkey added or removed, the account deleted, an admin's sign-in link"):
        # THE SECURITY PASS OF DEC 24 (S1; the owner's yes that day): a sign-in lasts thirty days, and on a phone
        # left unlocked anybody holding it could add a passkey of their own and keep the account. Those doors ask
        # that this browser showed one of the person's own passkeys within five minutes (social/passkeys.py
        # proved): its sign-in counts, and after that the page asks once more (passkey.js: a form that says
        # data-prove, and Add a passkey).
        import hashlib as _hashlib
        import hmac as _hmac
        from itsdangerous import TimestampSigner, URLSafeTimedSerializer
        SAYS = "That needs your passkey first, so we know it’s you. Nothing changed."

        def aged(p, minutes=10):
            """p's sign-in made `minutes` old: its own cookie, signed again as of then with the site's key."""
            class _Then(TimestampSigner):
                def get_timestamp(self):
                    return int(time.time()) - minutes * 60
            key = _hmac.new(ENV["SECRET_KEY"].encode(), b"skribl site: sessions, tokens and limits", _hashlib.sha256).digest()
            c = p.cookie()
            value = URLSafeTimedSerializer(key, salt="social-session", signer=_Then).dumps(session_data(c["value"]))
            p.ctx.add_cookies([dict(pw_cookie(c), value=value)])

        def door(p, path, **kw):
            """A door asked with the page's own token and nothing else: (status, where it sends, its words)."""
            tok = p.pg.get_attribute("meta[name=social-csrf]", "content")
            if "json" in kw:
                r = p.pg.request.post(BASE + path, data=json.dumps(kw["json"]), max_redirects=0,
                                      headers={"Origin": BASE, "Content-Type": "application/json", "X-Social-CSRF": tok})
            else:
                r = p.pg.request.post(BASE + path, form=dict(kw.get("form") or {}, csrf=tok), headers={"Origin": BASE}, max_redirects=0)
            try:
                body = r.json()
            except Exception:
                body = r.text()
            return r.status, r.headers.get("location", ""), body

        def says_why(body, cls):
            """Whether a page's answer says the sentence as its own line (delete's .err, Invites' .note). NOT the
            sentence anywhere in it: each of these pages carries it among the words its script may say, so "in the
            page" was true of a page that said nothing (two breaks stayed green on it)."""
            return bool(re.search(r'<p class="%s" role="status">%s</p>' % (cls, re.escape(SAYS)), str(body)))

        def keys_of(handle):
            return [r[0] for r in db("select k.public_id from social_passkeys k join social_people p on p.id = k.person_id"
                                     " where p.handle_key = ? order by k.id", (handle,))]

        def notes(p):
            return db("select count(*) from social_challenges where purpose = 'proved' and person_id ="
                      " (select id from social_people where handle_key = ?)", (p.handle.lower(),))[0][0]

        vera, _ = new_member(b, "vera", "Vera Lind")
        boss = admin(b)
        vera.pg.goto(BASE + "/you/passkeys")
        fresh_says = door(vera, "/you/prove/options", json={})
        fresh_add = door(vera, "/you/passkeys/options", json={})
        check("a sign-in is proof for its first five minutes: asked whether it must show its passkey it is told no"
              " ({\"proved\": true}), and Add a passkey gets its challenge",
              fresh_says[0] == 200 and fresh_says[2] == {"proved": True} and fresh_add[0] == 200 and "options" in fresh_add[2],
              f"{fresh_says[0]} {fresh_says[2]}; add {fresh_add[0]} {list(fresh_add[2]) if isinstance(fresh_add[2], dict) else fresh_add[2][:80]}")

        # A second passkey for Vera (a recovery link, in a browser of its own), so one can be removed.
        link22, _ = cli("recover", "vera")
        other = Person(b)
        other.pg.goto(link22)
        link_state(other.pg)
        press(other, "[data-passkey=recover]", "/recover")
        other.handle = "vera"
        two = keys_of("vera")

        # TEN MINUTES ON, EVERY DOOR ASKS, and nothing changes.
        aged(vera)
        aged(boss)
        vera.pg.goto(BASE + "/you/passkeys")
        boss.pg.goto(BASE + "/invites")
        people0 = db("select count(*) from social_people")[0][0]
        links0 = db("select count(*) from social_invites where kind = 'recover'")[0][0]
        d_add = door(vera, "/you/passkeys/options", json={})
        d_rem = door(vera, f"/you/passkeys/{two[-1]}/remove")
        d_del = door(vera, "/you/delete", form={"confirm": "vera"})
        d_link = door(boss, "/invites/recover", form={"handle": "vera"})
        # ...and the link somebody asked for from Sign in (B02), which is made at another address.
        db("delete from social_way_back_asks", write=True)
        asker22 = Client()
        asker22.get("/signin")
        asker22.post("/signin/ask", {"handle": "vera", "note": "New phone."})
        ask22 = db("select public_id from social_way_back_asks")
        d_ask = door(boss, f"/invites/asks/{ask22[0][0]}/link") if ask22 else (None, "", "no ask was kept")
        after = {"keys": keys_of("vera") == two, "people": db("select count(*) from social_people")[0][0] == people0,
                 "links": db("select count(*) from social_invites where kind = 'recover'")[0][0] == links0,
                 "the ask": db("select count(*) from social_way_back_asks")[0][0] == 1}
        db("delete from social_way_back_asks", write=True)
        check("ten minutes after signing in, each door asks for the passkey first and nothing changes: Add a passkey"
              " (403, \"prove\"), a passkey's Remove (back to Settings, its note), Delete my account with the right handle"
              " typed (403, the page saying why), and an admin's sign-in link for somebody, from Help someone back in"
              " and for an ask from Sign in alike (403, the page saying why; the ask still waiting)",
              d_add[0] == 403 and d_add[2] == {"error": "prove"}
              and d_rem[0] == 303 and d_rem[1].endswith("/you/passkeys?note=prove")
              and d_del[0] == 403 and says_why(d_del[2], "err") and "Delete your account?" in str(d_del[2])
              and d_link[0] == 403 and says_why(d_link[2], "note") and d_ask[0] == 403 and says_why(d_ask[2], "note")
              and all(after.values()),
              json.dumps({"add": [d_add[0], d_add[2]], "remove": d_rem[:2], "delete": [d_del[0], says_why(d_del[2], "err")],
                          "an admin's link": [d_link[0], says_why(d_link[2], "note")], "for an ask": [d_ask[0], says_why(d_ask[2], "note")],
                          "nothing changed": after}))
        vera.pg.goto(BASE + "/you/passkeys?note=prove")
        check("...and Settings says so in one kind line: \"" + SAYS + "\"",
              SAYS in text_of(vera.pg, "p.note"), text_of(vera.pg, "p.note"))

        # SOMEBODY ELSE'S PASSKEY SAYS NOTHING OF THIS PERSON: Vera's challenge, signed by the admin's passkey.
        vera.pg.goto(BASE + "/you/passkeys")
        st_o, _, opt = door(vera, "/you/prove/options", json={})
        signed = boss.pg.evaluate(r"""async (o) => {
          const buf = (s) => { s = String(s).replace(/-/g, '+').replace(/_/g, '/'); while (s.length % 4) s += '=';
            const bin = atob(s), out = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i); return out.buffer; };
          const b64 = (b) => { const u = new Uint8Array(b); let s = ''; for (let i = 0; i < u.length; i++) s += String.fromCharCode(u[i]);
            return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); };
          const c = await navigator.credentials.get({ publicKey: { challenge: buf(o.challenge), rpId: o.rpId, userVerification: 'required', allowCredentials: [] } });
          const r = c.response;
          return { id: c.id, rawId: b64(c.rawId), type: c.type, clientExtensionResults: {}, response: { clientDataJSON: b64(r.clientDataJSON),
            authenticatorData: b64(r.authenticatorData), signature: b64(r.signature), userHandle: r.userHandle ? b64(r.userHandle) : null } }; }""",
                                (opt or {}).get("options") or {}) if st_o == 200 and isinstance(opt, dict) and opt.get("options") else None
        wrong = door(vera, "/you/prove/verify", json={"credential": signed}) if signed else (None, "", "no challenge")
        mine_only = [c.get("id") for c in ((opt or {}).get("options") or {}).get("allowCredentials", [])] if isinstance(opt, dict) else []
        check("the challenge names her own passkeys alone, and somebody else's passkey, however good, proves nothing of"
              " her: refused (400), no note kept, the door still asks",
              st_o == 200 and len(mine_only) == 2 and wrong[0] == 400 and notes(vera) == 0
              and door(vera, "/you/passkeys/options", json={})[0] == 403,
              f"options {st_o}, her passkeys named {len(mine_only)}; another's answer: {wrong[0]} {wrong[2]}; notes {notes(vera)}")

        # IN THE PAGE: Remove shows her passkey first (the browser's own prompt), then goes as it always did.
        vera.pg.goto(BASE + "/you/passkeys")
        first_key = two[0]
        vera.pg.click(f".key:has(form[action$='/{two[-1]}/remove']) .key-more summary >> text=Remove")
        with vera.pg.expect_navigation(timeout=20000):
            vera.pg.click(f"form[action$='/{two[-1]}/remove'] button[type=submit]")
        removed = {"at": vera.pg.url.replace(BASE, ""), "keys": keys_of("vera"), "notes": notes(vera)}
        again = door(vera, "/you/prove/options", json={})
        check("in the page, Remove passkey shows her passkey first and then goes as it always did: removed, a note of the"
              " showing kept for this browser, and for five minutes no door asks again",
              removed["at"] == "/you/passkeys?note=removed" and removed["keys"] == [first_key] and removed["notes"] == 1
              and again[2] == {"proved": True}, json.dumps(dict(removed, **{"asked again": again[2]})))

        # ...AND THE NOTE IS THIS PERSON'S: the same browser's note, were it somebody else's, proves nothing of her.
        db("update social_challenges set person_id = (select id from social_people where handle_key <> 'vera' order by id limit 1)"
           " where purpose = 'proved'", write=True)
        vera.pg.goto(BASE + "/you/passkeys")
        not_hers = door(vera, "/you/passkeys/options", json={})
        check("...a note kept on this browser for somebody else proves nothing of her: the door asks",
              not_hers[0] == 403 and not_hers[2] == {"error": "prove"}, f"{not_hers[0]} {not_hers[2]}")

        # ...AND THE NOTE IS THIS BROWSER'S ALONE, AND RUNS OUT.
        aged(other)
        other.pg.goto(BASE + "/you/passkeys")
        elsewhere = door(other, "/you/passkeys/options", json={})
        db("update social_challenges set expires_at = ? where purpose = 'proved'", ("2000-01-01 00:00:00",), write=True)
        vera.pg.goto(BASE + "/you/passkeys")
        run_out = door(vera, "/you/passkeys/options", json={})
        check("...the note is that browser's alone (her other browser, signed in ten minutes ago with a passkey that is"
              " gone now, is still asked), and once it has run out the door asks again",
              elsewhere[0] in (401, 403) and run_out[0] == 403 and run_out[2] == {"error": "prove"},
              f"her other browser: {elsewhere[0]} {elsewhere[2]}; run out: {run_out[0]} {run_out[2]}")

        # THE PAGE'S OWN WORD FOR A DOOR THAT ASKED (passkey.js why): should the showing run out between the page's
        # two asks (told "shown" here, the site knowing better), Add a passkey says the one sentence under itself.
        vera.pg.goto(BASE + "/you/passkeys")
        vera.pg.route("**/you/prove/options", lambda route: route.fulfill(status=200, content_type="application/json", body='{"proved": true}'))
        told22 = press(vera, "[data-passkey=add]", "/you/passkeys")
        vera.pg.unroute("**/you/prove/options")
        check("...and should the showing have run out between the page's two asks, Add a passkey says that one sentence"
              " under itself, and no passkey is added",
              told22.get("say") == SAYS and keys_of("vera") == [first_key], f"said {told22.get('say')!r}; her passkeys {len(keys_of('vera'))}")

        # ADD A PASSKEY, in the page: hers first, then the new one. Her own device first, which holds one of hers
        # already and makes no second: its press shows her passkey (the note is kept) and then says so. Then a
        # security key (a second authenticator in her browser, the only one that answers a touch while it is
        # made): the new passkey is on it, and nothing is asked again inside the five minutes.
        vera.pg.goto(BASE + "/you/passkeys")
        same_device = press(vera, "[data-passkey=add]", "/you/passkeys")
        shown_first = notes(vera)
        key2 = vera.cdp.send("WebAuthn.addVirtualAuthenticator", {"options": {
            "protocol": "ctap2", "transport": "usb", "hasResidentKey": True, "hasUserVerification": True,
            "isUserVerified": True, "automaticPresenceSimulation": True}})["authenticatorId"]
        vera.cdp.send("WebAuthn.setAutomaticPresenceSimulation", {"authenticatorId": vera.aid, "enabled": False})
        vera.pg.goto(BASE + "/you/passkeys")
        added = press(vera, "[data-passkey=add]", "/you/passkeys")
        on_key = vera.cdp.send("WebAuthn.getCredentials", {"authenticatorId": key2})["credentials"]
        vera.cdp.send("WebAuthn.setAutomaticPresenceSimulation", {"authenticatorId": key2, "enabled": False})
        vera.cdp.send("WebAuthn.setAutomaticPresenceSimulation", {"authenticatorId": vera.aid, "enabled": True})
        check("Add a passkey, ten minutes on: the press shows her passkey first (a note of it kept), and on the device"
              " that already holds one of hers the browser then says so; with a security key the new one is made on"
              " it, nothing asked again inside the five minutes",
              same_device.get("say") == "This phone or computer already has a passkey for your account." and shown_first == 1
              and vera.pg.url.replace(BASE, "") == "/you/passkeys?note=added" and len(keys_of("vera")) == 2 and len(on_key) == 1,
              f"her own device: {same_device.get('say')!r}, notes {shown_first}; with a key: {vera.pg.url.replace(BASE, '')},"
              f" her passkeys {len(keys_of('vera'))}, on the key {len(on_key)}, said {added.get('say')!r}")

        # THE NEW PASSKEY'S ANSWER IS ASKED TOO (where the passkey is added): made on a security key while her
        # sign-in was fresh, sent ten minutes on.
        wren, _ = new_member(b, "wren", "Wren Abel")
        wkey = wren.cdp.send("WebAuthn.addVirtualAuthenticator", {"options": {
            "protocol": "ctap2", "transport": "usb", "hasResidentKey": True, "hasUserVerification": True,
            "isUserVerified": True, "automaticPresenceSimulation": True}})["authenticatorId"]
        wren.cdp.send("WebAuthn.setAutomaticPresenceSimulation", {"authenticatorId": wren.aid, "enabled": False})
        wren.pg.goto(BASE + "/you/passkeys")
        made22b = wren.pg.evaluate(r"""async () => { const tok = document.querySelector('meta[name="social-csrf"]').content;
          const buf = (s) => { s = String(s).replace(/-/g, '+').replace(/_/g, '/'); while (s.length % 4) s += '=';
            const bin = atob(s), out = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i); return out.buffer; };
          const b64 = (b) => { const u = new Uint8Array(b); let s = ''; for (let i = 0; i < u.length; i++) s += String.fromCharCode(u[i]);
            return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); };
          const r = await fetch('/you/passkeys/options', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': tok }, body: '{}' });
          const j = await r.json(); if (!j.options) return { stopped: 'options ' + r.status + ' ' + JSON.stringify(j) };
          const o = j.options, pk = Object.assign({}, o, { challenge: buf(o.challenge), user: { id: buf(o.user.id), name: o.user.name, displayName: o.user.displayName },
            excludeCredentials: (o.excludeCredentials || []).map(c => Object.assign({}, c, { id: buf(c.id) })) });
          let c; try { c = await navigator.credentials.create({ publicKey: pk }); } catch (e) { return { stopped: 'create ' + e.name }; }
          const a = c.response;
          window.__made22 = { id: c.id, rawId: b64(c.rawId), type: c.type, clientExtensionResults: {}, response: { clientDataJSON: b64(a.clientDataJSON),
            attestationObject: b64(a.attestationObject), transports: a.getTransports ? a.getTransports() : [] } };
          return { made: true }; }""")
        aged(wren)
        late = wren.pg.evaluate("""async () => { const tok = document.querySelector('meta[name="social-csrf"]').content;
          const r = await fetch('/you/passkeys/verify', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': tok },
            body: JSON.stringify({ credential: window.__made22 }) }); let j = {}; try { j = await r.json(); } catch (e) {} return [r.status, j]; }""") if made22b.get("made") else [None, made22b]
        check("...and the new passkey's own answer is asked the same as it comes in: made while her sign-in was fresh and"
              " sent ten minutes on, it is refused (403, \"prove\") and no passkey is added",
              made22b.get("made") is True and late == [403, {"error": "prove"}] and len(keys_of("wren")) == 1,
              f"made {made22b}; sent late: {late}; her passkeys {len(keys_of('wren'))}")
        wren.close()

        # NOT HERS TO SHOW: the phone in somebody else's hands (the browser's own check of who is holding it fails).
        db("update social_challenges set expires_at = ? where purpose = 'proved'", ("2000-01-01 00:00:00",), write=True)
        vera.cdp.send("WebAuthn.setUserVerified", {"authenticatorId": vera.aid, "isUserVerified": False})
        vera.pg.goto(BASE + "/you/passkeys")
        newest = keys_of("vera")[-1]
        vera.pg.click(f".key:has(form[action$='/{newest}/remove']) .key-more summary >> text=Remove")
        vera.pg.click(f"form[action$='/{newest}/remove'] button[type=submit]")
        try:
            vera.pg.wait_for_function("(k) => { const f = document.querySelector(\"form[action$='/\" + k + \"/remove']\"), s = f && f.querySelector('[data-say]');"
                                      " return !!s && !s.hidden && !/Waiting/.test(s.textContent); }", arg=newest, timeout=15000)
        except Exception:  # noqa: BLE001 -- a line that never came is the row's red
            pass
        held_say = text_of(vera.pg, f"form[action$='/{newest}/remove'] [data-say]").strip()
        vera.cdp.send("WebAuthn.setUserVerified", {"authenticatorId": vera.aid, "isUserVerified": True})
        check("with the phone in somebody else's hands (the passkey's own check of who holds it not passed), Remove says"
              " a plain line under itself and nothing goes: the page stays, the passkey stays",
              vera.pg.url.replace(BASE, "") == "/you/passkeys" and len(keys_of("vera")) == 2 and held_say != ""
              and held_say in ("No passkey was picked. Try again when you’re ready.", "That passkey didn’t check out. Try again?"),
              f"at {vera.pg.url.replace(BASE, '')}; said {held_say!r}; her passkeys {len(keys_of('vera'))}")

        # AN ADMIN'S SIGN-IN LINK, in the page: the admin's own passkey first.
        boss.pg.goto(BASE + "/invites")
        boss.pg.fill("#recHandle", "vera")
        with boss.pg.expect_navigation(timeout=20000):
            boss.pg.click("form[action$='/invites/recover'] button[type=submit]")
        made22 = text_of(boss.pg, "#madeTitle")
        check("Help someone back in, ten minutes on, in the page: the admin's passkey first, then the link is made as it"
              " always was",
              "sign-in link for @vera" in made22, made22)

        # DELETE MY ACCOUNT, in the page: the wrong handle is told as it was; the right one, her passkey first, and it goes.
        db("update social_challenges set expires_at = ? where purpose = 'proved'", ("2000-01-01 00:00:00",), write=True)
        vera.pg.goto(BASE + "/you/delete")
        vera.pg.fill("input[name=confirm]", "vera")
        with vera.pg.expect_navigation(timeout=20000):
            vera.pg.click("form[action$='/you/delete'] button[type=submit]")
        gone22 = db("select count(*) from social_people where handle_key = 'vera'")[0][0]
        check("Delete my account, ten minutes on, in the page: her handle typed, her passkey first, and the account goes",
              gone22 == 0 and vera.who() is None, f"rows left {gone22}; signed in as {vera.who()}")
        other.close()
        vera.close()

    if part(16, "no page errors, no console errors, no CSP violations"):
        check("no page errors, console errors or CSP violations on the site's sign-in pages, through every"
              " ceremony above (a refused request's own status line aside)",
              not ERRS, "; ".join(ERRS[:4]))
    b.close()

passed = sum(1 for r in results if r[0])
bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{passed}/{len(results)} passed" + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
