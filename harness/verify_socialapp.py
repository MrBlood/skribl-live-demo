#!/usr/bin/env python3
"""Blooby on the Home Screen (the owner, Nov 15: "Let's do the home icon so I
can get full screen on my iPhone", then "All yes" to the Home Screen mock;
the map's step 7, docs/SOCIAL-SITE.md), through the demo's own server, with
Chromium's virtual authenticator for the site's people.

  1. THE MANIFEST: /social/manifest.webmanifest, application/manifest+json:
     Blooby (its name and short name), opening on Home (start_url and id),
     standalone, the site's dark ground; its scope the folder the site and
     Skribl's pages share, with Home, a post's page, the Pad, Flip and the
     Library inside it; each icon fetched, a PNG of the size it says, the
     site's own. shared_folder() itself, on mounts of other shapes.
  2. EVERY PAGE OF THE SITE'S LINKS IT, with the site's own touch icon and
     page icon, and both theme-color metas say SITE_GROUND; Skribl's pages
     keep Skribl's manifest and icons.
  3. THE ICON IS BLOOBY.APP'S (the owner's pick, Nov 13): the site's three
     files read pixel by pixel against the filed pictures (docs/brand/
     blooby-app-icon-*.png), the lilac at every corner, no star, his ink 0.82
     of the side; blooby.py names the fill and the files. The sign-in page,
     joining, recovery, two kind pages (nobody there, a post not there) and
     Activity's empty state show it.
  4. WHO SEES WHICH ROW: an iPhone in a tab, Add to Home Screen in the ☰
     right under Settings (Sign in, signed out); an iPad that says it is a
     Mac, the same; opened from the Home Screen (navigator.standalone, or the
     standalone display), Reload in its place (on an iPhone, under Settings and
     Skribl on your Home Screen); a desk, neither; Android,
     neither until Chrome offers its install, then the row, which asks Chrome
     once, keeps Chrome's own bar away, and goes once installed. Under Add to
     Home Screen on an iPhone or an iPad, Skribl on your Home Screen (round
     nine), and in Blooby's own Home Screen app on an iPhone under Settings
     (the cohesion review's sixth decision; its card is 19), nowhere else:
     Skribl's own icon in small, light and dark, and in a tab a tap opens the
     Pad with Skribl's own steps up, the address asking nothing.
  5. THE STEPS: the row lets the ☰ go down and the steps rise, gliding (read
     on every frame; under Reduce Motion, still); the words (the title,
     Blooby, "Opens full screen, like an app", iOS 26's three steps, "More"
     for a screen reader, the sign-in note, Got it) and the site's icon;
     focus on Got it, back on the ☰ after Got it, Esc or the scrim; Reload
     reloads the page.
  6. CONTRAST AND SIZES, light and dark, read off the paint: the ☰ with the
     row, and every word on the steps, at 4.5:1 and more; the row as tall as
     Settings, the steps' rows 56px, Got it 44px and more, every target 44px.
  7. THE PAD'S AND FLIP'S STEPS SAY iOS 26's TOO (their one shared partial):
     ⋯ (a screen reader's "More") then Share; Open as Web App; the banner's
     line the same.
  8. THE SPLASH (the owner, Nov 15: "make a splash screen load first and show
     blooby ... Fall the same way and compress then pop back the exact same
     way", on the dark ground "with no stars", then Blooby jumping, "All yes,
     B with the stage spotlight"; and its dark opening, Dec 5: "the word
     "blooby." draws the word, then the light goes on revealing blooby
     standing there. He jumps and lands. The pink blush period after the word
     blooby winks."): its pictures, the site's hello and his strip, the last
     pose without its sparks, the lamp's light on the top of him in every
     pose; never in a browser tab, his strip never downloaded there; in the
     app, over the page from the first paint, the night ground and the bar
     the same; read on every frame, the dark while the word draws itself and
     its period falls, then the lamp warming up, then its light coming up with
     him in it, once the pictures are here; his jump (he stands first; the
     floor, the top, the poses in order, his shadow, and it glides); the
     period's wink as he lands, and a later launch's blink; his outline
     against the light at every pose; the stage painted with a speckle too
     fine to see (the owner, Dec 5: "What's going on with the spotlight?", of
     stripes on their iPhone): no row of the light or the night one shade from
     side to side, on a phone at 3x and a desk, the light the owner drew in
     the icon's lilac, painted again when the screen turns, and gone with the
     splash; once a launch; a later launch quicker; a tap lets it go; the
     light coming up on him still under Reduce Motion; never held for a
     picture that does not come; the page's own drawing waits for it; it fades
     out on several frames and the bar comes back; the word and its period
     read off the paint.
  9. THE APP'S TOP EDGE (the owner, Nov 15, from the Home Screen app: "the
     top bar is fuzzy on top"): in the app, every page's top 6px are its own
     ground over whatever scrolls under them, light and dark, so iOS 26 lays
     no glass blur there; never in a tab; under the sheets' scrims; out of
     the header's buttons' way.
  11. HOW IT WORKS (the owner's "All yes", Nov 19: "first row on a phone,
     above Settings on a desktop, and there for visitors too", opening
     "Blooby's own short page, with Pad's and Flip's help at the bottom").
     THE DOOR: the ☰'s first row, with its mark, as tall as the others,
     opening /social/how, for a visitor too; on a desk a tab in the rail
     above Settings (above Sign in before that), lit on its own page; a
     phone's bar keeps its five. THE PAGE: its head and three parts, nothing
     past the screen. THE EXAMPLES: three of Skribl's in-post player, each a
     drawing from its file, their boxes the drawings' shape before the
     drawings come (nothing moves); each play button says what the files
     say (the cat's own time; the draw-back's two hands, read off both
     files; the Flip's pages), the draw-back's file being that cat and then
     an answer; the first draws itself as the page opens and the others
     wait, none under Reduce Motion; a tap plays one and stops another; when
     the files do not come, one line says so and Try again brings them.
     PEOPLE OFTEN ASK: four rows, a tap going where it is done (the composer
     here; Home's Everyone; your profile); a visitor reads the same four
     with nothing to tap, and a line with Sign in. THE DRAWING TOOLS: signed
     in, the Pad or Flip inside a post with its own How it works showing,
     only the editor seen, its × back on the page, asked again without a
     reload; a visitor the same since Dec 9 (their Make is the member's: the
     cohesion review's third decision; the editor's own page until then).
     EVERY WORD at 4.5:1,
     every row 44px and more, phone and desk, light and dark.
  12. THE BAR STAYS AT THE SCREEN'S FOOT (the owner, Nov 21, from the Home
     Screen app: "When I scroll the bottom menu scrolls too?"). An iPhone's
     own fault: after its keyboard has been up it can go on taking the foot
     of the screen for covered, and everything pinned rides the page
     (social.js has the story). THIS BOX HAS NO IPHONE ENGINE, so the fault
     is stood in for (a visual viewport left short of the window, or offset
     in it, with nothing being typed) and what is read is what the page
     does: on a healthy phone, nothing; stuck, one pixel of scroll and back,
     ending where it was; three times at the most for one spell, and a
     keyboard going, or the phone stuck differently, is a new spell; once
     put right, once; never while words
     are typed, with the page pinched larger, with a finger down, on a desk,
     or on a page that cannot scroll. Read in a browser tab since Nov 27:
     in the Home Screen app the page scrolls in its own frame (16), the
     window never, so nothing is asked there (a row). And the keyboard is
     put away before the app changes page: as Post is pressed, as a form
     really goes, as the page goes; a search that stays on its page keeps
     its keyboard. Whether an iPhone then measures again is the owner's
     phone's to say.
  13. A HELD FINGER SELECTS NO CONTROL (the owner's iPhone, Nov 22: a finger
     held by Make brought up the text-selection handles; a phone's bar keeps
     its names in a pixel). Home on a phone and a desk with a post of words,
     and Make's composer open: the top bar, the bar, a post's row of actions,
     every button, switch and tab, and every word in one, take no selection
     (as a phone applies it: a word's own, or its nearest ancestor's that is
     not auto); a post's words and every field still select; and the rule
     takes the press-and-hold callout too, read from the stylesheet.
  14. A PRESS THAT SHOWS (the owner's "All yes", Nov 22, to Four Looks' 4,
     A): held with the browser's own :active, each kind of button dips to
     94% and a tenth darker, gliding there in the Pad's 0.18s (read on every
     frame); under Reduce Motion it only dims; a button's own fade is kept
     beside the glide; on a desk a pointer brightens the purple Post.
  15. THE CHOSEN WORD, A STEP BOLDER, ITS ROOM KEPT (Four Looks' 11, A):
     Home's pill, the Gallery's two and Settings' Light | Dark | System,
     light and dark, a phone and a desk: the chosen word 700 and the rest
     600; every option keeps the room its own word needs in bold (each
     label forced to 700, no box grows); the room is never read.
  17. A NAME ON EVERY ICON, ON A DESK (round eight's B, Dec 8): Skribl's own
     tip in Blooby's lilac, each icon the mock's table names saying its name
     when rested on (light and dark; 12px, 8px off it, centred, painted,
     nothing at 0.2s), its words 4.5:1 and more on the lilac; a title the
     site had said in the same tip; a key's focus at once; never on a phone.
  18. A CARD ON EVERY ICON (round eight's B): the Pad's own card with Blooby's
     cards, every one the table's words; on a desk, light and dark, rested on
     the pen, its tip first and at two seconds its card (How it works' own
     draw-back drawing itself, More, "Move away to close", 300px, its arrow
     on the pen, the pen ringed); on a phone, held, the heart's card and the
     bar's (Got it; the lift presses nothing; a tap still likes); its words
     4.5:1 and more; More to How it works; the editors' switch off, no card.
  19. SKRIBL ON YOUR HOME SCREEN, FROM BLOOBY'S OWN APP (the cohesion review's
     sixth decision, A): the row lets the ☰ go and its card rise, the page
     staying Home, focus on Copy link; its words as mocked; measured as
     mocked (Copy link 50px, Got it 44px, 10px apart, the icon 60px); Copy
     link copies the Pad's "add me" address whole and says "Link copied."
     with the buttons held still, refused the link to copy by hand; Got it
     puts it away, focus back on the ☰; its words 4.5:1, light and dark.
  10. NO PAGE ERRORS, NO CONSOLE ERRORS AND NO CSP VIOLATIONS (run last).

SOCIALAPP_PART=<n>[,<m>] runs those sections only (calibration); a section
makes the people it needs. Every row was shown red by breaking one part and
green as built: DECISIONS.md, "Blooby on the Home Screen" (and for 19, "The
Skribl row in Blooby's app, built").
"""
import ast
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
from pathlib import Path

from assertions import make_check
from PIL import Image, ImageChops, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
sys.path.insert(0, str(ROOT))
PART = os.environ.get("SOCIALAPP_PART", "")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nSOCIALAPP {n} — {label}")
    return True


def stopped(n, exc):
    """A section whose steps could not go on says so as a red row, and the run goes on."""
    check(f"section {n} ran to its end", False, str(exc).splitlines()[0][:200] if str(exc) else repr(exc))


try:
    from playwright.sync_api import TimeoutError as PWTimeout, sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence the Home Screen app works.")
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
TMP = tempfile.mkdtemp(prefix="socialapp-")
DB = os.path.join(TMP, "site.db")
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=f"sqlite:///{DB}", SECRET_KEY="verify-socialapp-" + secrets.token_hex(8),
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

# THE DEVICES. A phone is a touch phone (WORKING-AGREEMENTS), 402x874 as the
# owner's; an iPhone says so in its user agent, as Safari's does.
IPHONE_UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) "
             "Version/18.0 Mobile/15E148 Safari/604.1")
MAC_UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) "
          "Version/18.0 Safari/605.1.15")
ANDROID_UA = ("Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) "
              "Chrome/130.0.0.0 Mobile Safari/537.36")
PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=1, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1280, "height": 860}, device_scale_factor=1)
# Opened from the Home Screen: iOS says navigator.standalone; elsewhere the
# standalone display mode answers matchMedia.
STANDALONE = "Object.defineProperty(navigator, 'standalone', { value: true, configurable: true });"
DISPLAY_STANDALONE = """(() => { const real = window.matchMedia.bind(window);
  window.matchMedia = q => /display-mode:\\s*standalone/.test(q) ? { matches: true, media: q, addEventListener() {}, removeEventListener() {} } : real(q); })();"""
# The splash has been, this launch (splash-boot.js): the rows about the ☰ in
# the app are not about the splash, which section 8 reads.
SPLASHED = "try { sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}"
# iPadOS says it is a Mac; a Mac with a touch screen is an iPad.
IPAD = ("Object.defineProperty(navigator, 'platform', { value: 'MacIntel', configurable: true });"
        "Object.defineProperty(navigator, 'maxTouchPoints', { value: 5, configurable: true });")
ERRS = []
WATCH = ("document.addEventListener('securitypolicyviolation', e => "
         "(window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));")
_addr = [0]


def address():
    _addr[0] += 1
    return f"10.{140 + _addr[0] // 250}.{_addr[0] % 250}.9"


def get(path):
    """(status, headers, body bytes) of a GET with no cookies."""
    req = urllib.request.Request(BASE + path, headers={"X-Forwarded-For": address()})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()


def cli(*args):
    out = subprocess.run([sys.executable, "-m", "flask", "--app", "app", "social", *args, "--base", BASE],
                         cwd=ROOT, env=ENV, capture_output=True, text=True, timeout=120)
    return out.stdout.strip().splitlines()[-1] if out.returncode == 0 else None


def db(sql, args=()):
    con = sqlite3.connect(DB, timeout=10)
    try:
        return con.execute(sql, args).fetchall()
    finally:
        con.close()


class Person:
    """One browser with its own passkey, from an address of its own."""

    def __init__(self, b):
        self.xff = address()
        self.ctx = b.new_context(extra_http_headers={"X-Forwarded-For": self.xff}, **PHONE)
        self.ctx.add_init_script(WATCH)
        self.pg = self.ctx.new_page()
        self.pg.on("pageerror", lambda e: ERRS.append(f"member pageerror: {e} @ {self.pg.url}"))
        cdp = self.ctx.new_cdp_session(self.pg)
        cdp.send("WebAuthn.enable")
        cdp.send("WebAuthn.addVirtualAuthenticator", {"options": {
            "protocol": "ctap2", "transport": "internal", "hasResidentKey": True, "hasUserVerification": True,
            "isUserVerified": True, "automaticPresenceSimulation": True}})
        self.handle = None


_people = {}


def member(b, handle, name):
    """Somebody who joined through an invite (the first through the first invite code), signed in."""
    if handle in _people:
        return _people[handle]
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


def browser_as(b, who=None, screen="phone", scheme="light", ua=None, init=(), reduced=False, scale=None):
    """A fresh browser as WHO (their cookies) or nobody, on a phone or a desk (SCALE: its pixels to a point)."""
    kw = dict(PHONE if screen == "phone" else DESK)
    if scale:
        kw["device_scale_factor"] = scale
    if ua:
        kw["user_agent"] = ua
    if reduced:
        kw["reduced_motion"] = "reduce"
    ctx = b.new_context(color_scheme=scheme, extra_http_headers={"X-Forwarded-For": who.xff if who else address()}, **kw)
    ctx.add_init_script(WATCH)
    for s in init:
        ctx.add_init_script(s)
    if who:
        ctx.add_cookies([{k: v for k, v in c.items() if k in ("name", "value", "domain", "path", "httpOnly",
                                                             "sameSite", "secure", "expires")}
                         for c in who.ctx.cookies(BASE)])
    pg = ctx.new_page()
    tag = f"{screen}/{scheme} as {who.handle if who else 'nobody'}"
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


def go(pg, path, wait=400):
    r = pg.goto(BASE + path)
    pg.wait_for_function("() => document.readyState === 'complete' && !!window.SocialSheet", timeout=15000)
    pg.wait_for_timeout(wait)
    return r.status if r else None


def open_menu(pg):
    pg.click("[data-site-menu]")
    pg.wait_for_function("() => document.getElementById('siteMenu').classList.contains('is-open')", timeout=5000)
    pg.wait_for_timeout(450)


# What the ☰ shows: its rows in order, which of the two are showing, and each painted.
ROWS = r"""() => { const m = document.getElementById('siteMenu'), add = document.getElementById('siteAddHome'),
    rel = document.getElementById('siteReload'), sk = document.getElementById('siteAddSkribl');
  const rows = [...m.querySelectorAll('.post-acts > .post-act, .post-acts > form > .post-act')].filter(e => e.getClientRects().length);
  const painted = e => { if (!e || !e.getClientRects().length) return false; const r = e.getBoundingClientRect();
    const c = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!c && (c === e || e.contains(c)); };
  return { rows: rows.map(e => e.textContent.trim()), add: !!add && !add.hidden, reload: !!rel && !rel.hidden,
           addPainted: painted(add), reloadPainted: painted(rel), open: m.classList.contains('is-open'),
           skribl: !!sk && !sk.hidden, skriblPainted: painted(sk) }; }"""

# THE CENSUS OF WORDS AND TARGETS (verify_sociallikes' READ, as verify_socialreposts reads it).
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
  const out = { read: 0, low: [], small: [], lowest: 99, each: {} };
  const root = document.querySelector(sel);
  if (!root) return null;
  root.querySelectorAll('*').forEach(e => {
    if (!e.getClientRects().length || e.closest('[hidden]')) return;
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (!own) return;
    const r = e.getBoundingClientRect();
    if (r.width < 2 || r.height < 2 || r.bottom < 0 || r.top > innerHeight) return;
    const c = document.elementFromPoint(Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), Math.min(innerHeight - 1, Math.max(0, r.top + r.height / 2)));
    if (!c || !(c === e || e.contains(c) || c.contains(e))) return;
    let op = 1; for (let n = e; n && n !== document.documentElement; n = n.parentElement) op *= +getComputedStyle(n).opacity;
    const fg = rgba(getComputedStyle(e).color); fg[3] *= op;
    const g = ground(e), col = over(fg, g), k = ratio(col, g);
    out.read++;
    out.each[e.textContent.trim().slice(0, 28)] = Math.round(k * 100) / 100;
    if (k < out.lowest) out.lowest = Math.round(k * 100) / 100;
    if (k < 4.5) out.low.push((e.className || e.tagName) + ' "' + e.textContent.trim().slice(0, 30) + '" ' + k.toFixed(2));
  });
  root.querySelectorAll('a[href], button').forEach(e => {
    if (!e.getClientRects().length || e.closest('[hidden]') || e.matches('[data-make-close]:not(button)')) return;
    const r = e.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight) return;
    if (r.width < 44 || r.height < 44) out.small.push((e.className || e.tagName) + ' "' + (e.textContent || '').trim().slice(0, 20) + '" ' + Math.round(r.width) + 'x' + Math.round(r.height));
  });
  return out; }"""


def site_ground():
    """social.SITE_GROUND, read from the source (the one place the two grounds live)."""
    src = (ROOT / "social" / "__init__.py").read_text(encoding="utf-8")
    m = re.search(r"^SITE_GROUND = (\{[^}]*\})", src, re.M)
    return ast.literal_eval(m.group(1)) if m else None


def ink_box(im, cut=90):
    """His dark ink's box in a picture (his outline is the only ink that dark)."""
    return im.convert("L").point(lambda v: 255 if v < cut else 0).getbbox()


def png_of(url_path):
    st, hdr, raw = get(url_path)
    try:
        im = Image.open(io.BytesIO(raw))
        im.load()
    except Exception:
        im = None
    return st, (hdr.get("Content-Type") if hdr else None), im


with sync_playwright() as pw:
    b = pw.chromium.launch()

    # ------------------------------------------------------------------ 1
    if part(1, "the manifest: Blooby, opening on Home, standalone, its scope over the site and Skribl's pages, its icons"):
        try:
            st, hdr, raw = get("/social/manifest.webmanifest")
            ctype = (hdr.get("Content-Type") or "") if hdr else ""
            man = json.loads(raw) if st == 200 else {}
            check("/social/manifest.webmanifest answers 200 as application/manifest+json",
                  st == 200 and ctype.startswith("application/manifest+json"), f"{st} {ctype}")
            check("its name and short name are Blooby, the name under the icon (the owner's pick: blooby.app's name)",
                  man.get("name") == "Blooby" and man.get("short_name") == "Blooby", json.dumps(man)[:300])
            check("it opens on Home, the site's own (start_url and id are Home's address), standalone: full screen, no browser bar",
                  man.get("start_url") == "/social/" and man.get("id") == "/social/" and man.get("display") == "standalone",
                  f"{man.get('start_url')} {man.get('id')} {man.get('display')}")
            g = site_ground() or {}
            check("its colours are the site's dark ground, social.SITE_GROUND (the Home Screen's splash and bar)",
                  bool(g) and man.get("theme_color") == g.get("dark") and man.get("background_color") == g.get("dark"),
                  f"{man.get('theme_color')} {man.get('background_color')} {g}")
            post = None
            pages = {"Home": "/social/", "a post's page": "/social/p/abcdefghijk", "the Pad": "/skribl-pad",
                     "Flip": "/flip", "the Library": "/library", "the Gallery": "/social/explore"}
            scope = man.get("scope") or ""
            inside = {k: v.startswith(scope) for k, v in pages.items()}
            check("its scope is the folder the site and Skribl's pages share (/ here): Home, a post, the Gallery, the Pad,"
                  " Flip and the Library open inside the app, full screen, not in a browser's sheet",
                  scope == "/" and all(inside.values()), f"scope {scope!r}: {inside}")
            icons, sizes = [], {}
            for ic in man.get("icons") or []:
                s2, ct2, im = png_of(ic.get("src", ""))
                want = ic.get("sizes", "")
                icons.append((ic.get("src"), s2, ct2, im.size if im else None, want))
                sizes[want] = bool(im) and s2 == 200 and (ct2 or "").startswith("image/png") and f"{im.width}x{im.height}" == want
            check("each icon it names is fetched: a PNG of the size it says, 192 and 512, the site's own files (blooby-icon-*)",
                  set(sizes) == {"192x192", "512x512"} and all(sizes.values())
                  and all("/social/static/blooby-icon-" in (i[0] or "") for i in icons), json.dumps(icons))
            from social import shared_folder
            cases = {("/social/", "/skribl-pad"): "/", ("/app/social/", "/app/flip", "/app/library"): "/app/",
                     ("/social/", "/social/explore"): "/social/", ("/social/?next=/a/b", "/skribl-pad"): "/",
                     ("/a/b/c/", "/a/b/d"): "/a/b/", ("/skribl-pad",): "/", ("/app/flip", "/app/flip"): "/app/"}
            got = {" ".join(k): shared_folder(*k) for k in cases}
            check("shared_folder: the deepest folder its addresses share, on other mounts too (a page is not a folder;"
                  " a query is not a path)", all(got[" ".join(k)] == v for k, v in cases.items()), json.dumps(got))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(1, exc)

    # ------------------------------------------------------------------ 2
    if part(2, "every page of the site's links it, with the site's own icons; Skribl's pages keep Skribl's"):
        try:
            mira = member(b, "mira", "Mira Lopez")
            g = site_ground() or {}
            ctx, pg = browser_as(b, mira)
            heads = {}
            for name, path in (("Home", "/social/"), ("the Gallery", "/social/explore"), ("a profile", "/social/@mira"),
                               ("Activity", "/social/activity"), ("Settings", "/social/you"), ("nobody", "/social/@nosuch_person")):
                pg.goto(BASE + path)
                heads[name] = pg.evaluate("""() => ({
                  manifest: [...document.querySelectorAll('link[rel=manifest]')].map(l => l.getAttribute('href')),
                  touch: [...document.querySelectorAll('link[rel=apple-touch-icon]')].map(l => l.getAttribute('href')),
                  icon: [...document.querySelectorAll('link[rel=icon]')].map(l => l.getAttribute('href')) })""")
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b)
            for name, path in (("signed out: Home", "/social/"), ("sign in", "/social/signin")):
                pg.goto(BASE + path)
                heads[name] = pg.evaluate("""() => ({
                  manifest: [...document.querySelectorAll('link[rel=manifest]')].map(l => l.getAttribute('href')),
                  touch: [...document.querySelectorAll('link[rel=apple-touch-icon]')].map(l => l.getAttribute('href')),
                  icon: [...document.querySelectorAll('link[rel=icon]')].map(l => l.getAttribute('href')) })""")
            close_ctx(ctx, pg)
            ok = {k: v["manifest"] == ["/social/manifest.webmanifest"]
                  and len(v["touch"]) == 1 and v["touch"][0].startswith("/social/static/blooby-icon-180.png")
                  and len(v["icon"]) == 1 and v["icon"][0].startswith("/social/static/blooby-icon-192.png")
                  for k, v in heads.items()}
            check("every page of the site's, signed in and out, links the site's manifest once, its touch icon blooby-icon-180"
                  " and its page icon blooby-icon-192 (the site's own files, not Skribl's)", all(ok.values()),
                  json.dumps({k: v for k, v in heads.items() if not ok[k]} or ok)[:600])
            st, _, raw = get("/social/signin")
            metas = re.findall(r'<meta name="theme-color"[^>]*>', raw.decode("utf-8", "replace"))
            want = [f'<meta name="theme-color" content="{g.get("light")}" media="(prefers-color-scheme: light)" data-light="{g.get("light")}" data-dark="{g.get("dark")}">',
                    f'<meta name="theme-color" content="{g.get("dark")}" media="(prefers-color-scheme: dark)" data-light="{g.get("light")}" data-dark="{g.get("dark")}">']
            check("both theme-color metas, as the page is sent, say social.SITE_GROUND (#f7f5fa, #0f1218): the browser's bar"
                  " in the page's ground, from the one place the manifest's colour comes from too",
                  metas == want and g == {"light": "#f7f5fa", "dark": "#0f1218"}, json.dumps(metas))
            sk = {}
            for name, path in (("the Pad", "/skribl-pad"), ("Flip", "/flip")):
                st, _, raw = get(path)
                t = raw.decode("utf-8", "replace")
                sk[name] = {"manifest": re.findall(r'<link rel="manifest" href="([^"]+)"', t),
                            "touch": re.findall(r'<link rel="apple-touch-icon"[^>]*href="([^"]+)"', t)}
            check("Skribl's pages keep Skribl's own: the Pad and Flip link /manifest.webmanifest (Skribl, opening the Pad)"
                  " and Skribl's apple-touch-icon, not the site's",
                  all(v["manifest"] == ["/manifest.webmanifest"] and len(v["touch"]) == 1
                      and "/static/skribl/apple-touch-icon.png" in v["touch"][0] for v in sk.values()), json.dumps(sk))
            st, _, raw = get("/manifest.webmanifest")
            sman = json.loads(raw) if st == 200 else {}
            # Opening the Pad as Skribl's own app (?app=1, step 4's piece three: there it says "skribl pad"), its id the
            # Pad's own address.
            check("and Skribl's manifest is Skribl's: its name Skribl, opening the Pad as Skribl's own app (?app=1, its id"
                  " the Pad's address), its icons Skribl's",
                  sman.get("name") == "Skribl" and sman.get("start_url") == "/skribl-pad?app=1" and sman.get("id") == "/skribl-pad"
                  and all("/static/skribl/icon-" in i.get("src", "") for i in sman.get("icons", [])), json.dumps(sman)[:300])
        except Exception as exc:  # noqa: BLE001
            stopped(2, exc)

    # ------------------------------------------------------------------ 3
    if part(3, "the icon is blooby.app's: the owner's pick, read pixel by pixel; the site's pages show it"):
        try:
            import importlib
            sys.path.insert(0, str(ROOT / "harness" / "tools"))
            blooby = importlib.import_module("blooby")
            names = getattr(blooby, "SITE_ICON_SIZES", {})
            check("blooby.py draws it (site-icon): his fill 0.82 of the side, the three files the site serves",
                  getattr(blooby, "SITE_ICON_FILL", None) == 0.82
                  and names == {"blooby-icon-512.png": 512, "blooby-icon-192.png": 192, "blooby-icon-180.png": 180},
                  f"{getattr(blooby, 'SITE_ICON_FILL', None)} {names}")
            edge = tuple(int(blooby.ICON_EDGE[i:i + 2], 16) for i in (1, 3, 5))
            per = {}
            for name, px in sorted(names.items(), key=lambda kv: -kv[1]):
                mine = Image.open(ROOT / "social" / "static" / name).convert("RGB")
                filed = Image.open(ROOT / "docs" / "brand" / f"blooby-app-icon-{px}.png").convert("RGB")
                d = ImageChops.difference(mine, filed).convert("L").histogram()
                mean = sum(i * c for i, c in enumerate(d)) / max(1, sum(d))
                bm, bf = ink_box(mine), ink_box(filed)
                corners = [mine.getpixel(p) for p in ((1, 1), (px - 2, 1), (1, px - 2), (px - 2, px - 2))]
                # Where today's star is white and this icon is the lilac: beside him at mid-height, and over his
                # head toward each top corner (the star's upper points).
                probes = [mine.getpixel((round(px * x), round(px * y))) for x, y in ((0.06, 0.5), (0.94, 0.5), (0.24, 0.1), (0.5, 0.03))]
                per[px] = {"size": mine.size, "mean": round(mean, 2), "box": bm, "filed": bf,
                           "corners": all(max(abs(c[i] - edge[i]) for i in range(3)) <= 4 for c in corners),
                           "nostar": all(min(p) < 235 and p[2] > p[0] for p in probes),
                           "fill": round((bm[3] - bm[1]) / px, 3) if bm else None}
            check("the site's three files are the owner's pick: each read against the filed picture of its size"
                  " (docs/brand/blooby-app-icon-*), within 1 of 255 on average, his ink's box within 2px",
                  len(per) == 3 and all(v["size"] == (px, px) and v["mean"] <= 1.0 and v["box"] and v["filed"]
                                        and max(abs(a - c) for a, c in zip(v["box"], v["filed"])) <= 2 for px, v in per.items()),
                  json.dumps(per))
            check("the lilac at every corner (blooby.py's ICON_EDGE), no star (lilac, not white, beside him and over his"
                  " head), and his ink 0.82 of the side (0.80 to 0.84)",
                  all(v["corners"] and v["nostar"] and v["fill"] and 0.80 <= v["fill"] <= 0.84 for v in per.values()),
                  json.dumps({k: (v["corners"], v["nostar"], v["fill"]) for k, v in per.items()}))
            # The site's pages show it, in small, where they show Blooby: the sign-in page, joining (a link with no
            # code still shows its card), recovery, a kind page (nobody there), and Activity's empty state.
            fresh = member(b, "pip_new", "Pip New")
            seen = {}
            for who, name, path in ((None, "sign in", "/social/signin"), (None, "joining", "/social/join"),
                                    (None, "recovery", "/social/recover"), (None, "nobody there", "/social/@nosuch_person"),
                                    (None, "a post not there", "/social/p/abcdefghijk"),
                                    (fresh, "Activity, nothing yet", "/social/activity")):
                ctx, pg = browser_as(b, who)
                pg.goto(BASE + path)
                pg.wait_for_timeout(700)
                seen[name] = pg.evaluate("""() => { const i = document.querySelector('img.si-icon'); if (!i) return null;
                  const r = i.getBoundingClientRect(), c = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
                  return { src: i.getAttribute('src'), w: Math.round(r.width), nat: i.naturalWidth, painted: c === i }; }""")
                close_ctx(ctx, pg)
            check("where the site shows Blooby in small (sign in, joining, recovery, two kind pages, Activity's nothing yet)"
                  " it is this icon, 64px, loaded and painted (each kind page imports its card with the page's context)",
                  all(v and v["src"].startswith("/social/static/blooby-icon-180.png") and v["w"] == 64 and v["nat"] == 180
                      and v["painted"] for v in seen.values()), json.dumps(seen))
        except Exception as exc:  # noqa: BLE001
            stopped(3, exc)

    # ------------------------------------------------------------------ 4
    if part(4, "who sees which row: an iPhone in a tab, an iPad, the Home Screen app, a desk, Android"):
        try:
            mira = member(b, "mira", "Mira Lopez")
            got = {}
            for name, who, ua, init in (("iPhone, signed in", mira, IPHONE_UA, ()), ("iPhone, signed out", None, IPHONE_UA, ()),
                                        ("iPad (says Mac)", mira, MAC_UA, (IPAD,)),
                                        ("Home Screen app (iOS)", mira, IPHONE_UA, (STANDALONE, SPLASHED)),
                                        ("installed (display standalone)", mira, ANDROID_UA, (DISPLAY_STANDALONE, SPLASHED)),
                                        ("Android, no offer", mira, ANDROID_UA, ())):
                ctx, pg = browser_as(b, who, ua=ua, init=init)
                go(pg, "/social/")
                open_menu(pg)
                got[name] = pg.evaluate(ROWS)
                close_ctx(ctx, pg)
            ip, io_, ipad, app, inst, andr = (got[k] for k in ("iPhone, signed in", "iPhone, signed out", "iPad (says Mac)",
                                                                "Home Screen app (iOS)", "installed (display standalone)",
                                                                "Android, no offer"))
            check("an iPhone in a browser tab: Add to Home Screen in the ☰, right under Settings (How it works is the sheet's"
                  " first row since Nov 19, so it is the third); no Reload",
                  ip["add"] and ip["addPainted"] and not ip["reload"]
                  and ip["rows"][:3] == ["How it works", "Settings", "Add to Home Screen"], json.dumps(ip))
            check("signed out, the same row right under Sign in", io_["add"] and io_["addPainted"]
                  and io_["rows"][:3] == ["How it works", "Sign in", "Add to Home Screen"], json.dumps(io_))
            check("an iPad, which says it is a Mac with a touch screen: the same row", ipad["add"] and ipad["addPainted"],
                  json.dumps(ipad))
            check("opened from the Home Screen (navigator.standalone): Reload in its place, under Settings and Skribl on your"
                  " Home Screen (the cohesion review's sixth decision); no Add to Home Screen",
                  app["reload"] and app["reloadPainted"] and not app["add"]
                  and app["rows"][:4] == ["How it works", "Settings", "Skribl on your Home Screen", "Reload"], json.dumps(app))
            check("installed anywhere else (the standalone display mode): Reload, not Add to Home Screen",
                  inst["reload"] and not inst["add"], json.dumps(inst))
            check("Android before Chrome offers its install: neither row", not andr["add"] and not andr["reload"], json.dumps(andr))
            # SKRIBL ON YOUR HOME SCREEN (round nine): beside Add to Home Screen wherever that row is Safari's steps (an
            # iPhone or an iPad in a tab), signed in or out; and in Blooby's own Home Screen app on an iPhone, under
            # Settings (the cohesion review's sixth decision; its card is section 19's); nowhere else.
            check("Skribl on your Home Screen, right under Add to Home Screen, on an iPhone (signed in or out) and an iPad;"
                  " in Blooby's Home Screen app on an iPhone, under Settings; not in an app installed elsewhere or on Android",
                  all(v["skribl"] and v["skriblPainted"] and v["rows"][2:4] == ["Add to Home Screen", "Skribl on your Home Screen"]
                      for v in (ip, io_, ipad))
                  and app["skribl"] and app["skriblPainted"] and app["rows"][1:3] == ["Settings", "Skribl on your Home Screen"]
                  and not any(v["skribl"] for v in (inst, andr)),
                  json.dumps({k: [got[k]["skribl"], got[k]["rows"]] for k in got}))
            # A desk: the ☰ is a phone's; neither row shows (and the ☰ is not there to open).
            ctx, pg = browser_as(b, mira, screen="desk")
            go(pg, "/social/")
            desk = pg.evaluate("""() => ({ add: !document.getElementById('siteAddHome').hidden, reload: !document.getElementById('siteReload').hidden,
              menu: !!document.querySelector('[data-site-menu]') && document.querySelector('[data-site-menu]').getClientRects().length > 0 })""")
            close_ctx(ctx, pg)
            check("a desk: neither row (and no ☰ to open)", not desk["add"] and not desk["reload"] and not desk["menu"], json.dumps(desk))
            # Its icon and where it goes: Skribl's own icon in small (the row's 22px, an icon's corners), loaded and
            # painted, light and dark; a tap puts the ☰ away and opens the Pad with Skribl's own steps up.
            sk_seen = {}
            for scheme in ("light", "dark"):
                ctx, pg = browser_as(b, mira, ua=IPHONE_UA, scheme=scheme)
                go(pg, "/social/")
                open_menu(pg)
                sk_seen[scheme] = pg.evaluate("""() => { const a = document.getElementById('siteAddSkribl'), i = a && a.querySelector('img');
                  if (!i) return null; const r = i.getBoundingClientRect(), c = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
                  return { href: a.getAttribute('href'), src: i.getAttribute('src').split('?')[0], w: r.width, h: r.height,
                           round: getComputedStyle(i).borderTopLeftRadius, nat: i.naturalWidth, painted: !!c && (c === i || a.contains(c)) }; }""")
                if scheme == "light":
                    with pg.expect_navigation(timeout=20000):
                        pg.click("#siteAddSkribl")
                    pg.wait_for_function("() => document.readyState === 'complete'", timeout=20000)
                    pg.wait_for_timeout(1500)
                    sk_seen["landed"] = pg.evaluate("""() => { const s = document.getElementById('homeScreenSteps'), r = s && s.getBoundingClientRect();
                      const c = r && r.width ? document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) : null;
                      return { path: location.pathname, search: location.search, steps: !!c && s.contains(c),
                               title: (document.getElementById('homeScreenTitle') || {}).textContent }; }""")
                close_ctx(ctx, pg)
            check("...its icon is Skribl's own in small (22px, 6px corners), loaded and painted, light and dark; a tap goes to"
                  " the Pad with Skribl's steps up (\"Add Skribl to your Home Screen\"), the address asking nothing more",
                  all(v and v["href"].endswith("/skribl-pad?homescreen=1") and v["src"].endswith("/apple-touch-icon.png")
                      and v["w"] == 22 and v["h"] == 22 and v["round"] == "6px" and v["nat"] > 0 and v["painted"]
                      for v in (sk_seen.get("light"), sk_seen.get("dark")))
                  and sk_seen.get("landed") == {"path": "/skribl-pad", "search": "", "steps": True,
                                                "title": "Add Skribl to your Home Screen"},
                  json.dumps(sk_seen))
            # Android, once Chrome offers its own install: the row asks Chrome, once, and Chrome's own bar is kept away.
            ctx, pg = browser_as(b, mira, ua=ANDROID_UA)
            go(pg, "/social/")
            pg.evaluate("""() => { const e = new Event('beforeinstallprompt', { cancelable: true }); window.__asked = 0;
              e.prompt = () => { window.__asked++; return Promise.resolve(); }; window.dispatchEvent(e); window.__kept = e.defaultPrevented; }""")
            open_menu(pg)
            offered = pg.evaluate(ROWS)
            pg.click("#siteAddHome")
            pg.wait_for_timeout(500)
            after = {"asked": pg.evaluate("window.__asked"), "kept": pg.evaluate("window.__kept"),
                     "row": not pg.evaluate("document.getElementById('siteAddHome').hidden"),
                     "menu": pg.evaluate("document.getElementById('siteMenu').classList.contains('is-open')")}
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, mira, ua=ANDROID_UA)
            go(pg, "/social/")
            pg.evaluate("""() => { const e = new Event('beforeinstallprompt', { cancelable: true }); e.prompt = () => Promise.resolve();
              window.dispatchEvent(e); window.dispatchEvent(new Event('appinstalled')); }""")
            gone = pg.evaluate("document.getElementById('siteAddHome').hidden")
            close_ctx(ctx, pg)
            check("Android once Chrome offers its install: the row; a tap asks Chrome once (its own bar kept away), the ☰"
                  " goes down and the row goes; installed some other way, the row goes too",
                  offered["add"] and offered["addPainted"] and after == {"asked": 1, "kept": True, "row": False, "menu": False}
                  and gone is True, json.dumps({"offered": offered, "after": after, "gone": gone}))
        except Exception as exc:  # noqa: BLE001
            stopped(4, exc)

    # ------------------------------------------------------------------ 5
    if part(5, "the steps: rising as the ☰ goes, their words and icon, focus, and Reload"):
        try:
            mira = member(b, "mira", "Mira Lopez")
            glides = {}
            for reduced in (False, True):
                ctx, pg = browser_as(b, mira, ua=IPHONE_UA, reduced=reduced)
                go(pg, "/social/")
                open_menu(pg)
                pg.evaluate("""() => { window.__sf = []; const s = document.querySelector('#homeSteps .make-sheet'), t0 = performance.now();
                  const step = () => { const w = document.getElementById('homeSteps'), r = s.getBoundingClientRect();
                    window.__sf.push({ t: performance.now() - t0, top: r.top, shown: !w.hidden,
                      menu: document.getElementById('siteMenu').classList.contains('is-open') });
                    if (performance.now() - t0 < 1000) requestAnimationFrame(step); }; requestAnimationFrame(step); }""")
                pg.click("#siteAddHome")
                pg.wait_for_timeout(1100)
                fr = pg.evaluate("() => window.__sf")
                tops = [f["top"] for f in fr if f["shown"]]
                glides[reduced] = {"n": len(tops), "moved": round((tops[0] - tops[-1]) if tops else 0, 1),
                                   "jump": round(max((a - c for a, c in zip(tops, tops[1:])), default=0), 1),
                                   "up": all(c <= a + 0.5 for a, c in zip(tops, tops[1:])),
                                   "menuGone": not fr[-1]["menu"] if fr else False}
                if not reduced:
                    state = pg.evaluate("""() => { const w = document.getElementById('homeSteps'), s = w.querySelector('.make-sheet');
                      const t = e => e ? e.textContent.replace(/\\s+/g, ' ').trim() : null;
                      const seen = e => { const c = e.cloneNode(true); c.querySelectorAll('.home-steps-say').forEach(x => x.remove());
                                          return t(c); };
                      const img = s.querySelector('.home-steps-app img');
                      const list = s.querySelector('ol');
                      return { open: w.classList.contains('is-open'), title: t(s.querySelector('#homeStepsTitle')),
                               name: t(s.querySelector('.home-steps-app b')), line: t(s.querySelector('.home-steps-app span')),
                               steps: [...list.querySelectorAll('li > span')].map(seen), role: list.getAttribute('role'),
                               said: t(s.querySelector('.home-steps-say')),
                               dots: (s.querySelector('.home-steps-say') || {}).previousElementSibling ?
                                     s.querySelector('.home-steps-say').previousElementSibling.getAttribute('aria-hidden') : null,
                               note: t(s.querySelector('.home-steps-note')), act: t(s.querySelector('.btn-primary')),
                               focus: t(document.activeElement), labelled: s.getAttribute('aria-labelledby'),
                               icon: img ? { src: img.getAttribute('src'), nat: img.naturalWidth, w: Math.round(img.getBoundingClientRect().width) } : null }; }""")
                    check("the row lets the ☰ go down and the steps rise in its place (the ☰ closed, the steps open)",
                          state["open"] and glides[False]["menuGone"], json.dumps(state)[:300])
                    check("its words: \"Add to Home Screen\", Blooby and \"Opens full screen, like an app\", iOS 26's three"
                          " steps, the sign-in note, Got it",
                          state["title"] == "Add to Home Screen" and state["name"] == "Blooby"
                          and state["line"] == "Opens full screen, like an app"
                          and state["steps"] == ["Tap ⋯ in Safari’s bar, then Share", "Scroll down and tap Add to Home Screen",
                                                 "Keep Open as Web App on, and tap Add"]
                          and state["note"] == "Open it from your Home Screen. It may ask you to sign in once there, with your passkey."
                          and state["act"] == "Got it", json.dumps(state))
                    check("a screen reader hears a list of three, \"More\" for Safari's ⋯ (the dots hidden from it), and the"
                          " sheet's name from its title",
                          state["role"] == "list" and state["said"] == "More" and state["dots"] == "true"
                          and state["labelled"] == "homeStepsTitle", json.dumps(state))
                    check("the icon in it is the site's own, the one the Home Screen will show (blooby-icon-180, loaded, 60px)",
                          bool(state["icon"]) and state["icon"]["src"].startswith("/social/static/blooby-icon-180.png")
                          and state["icon"]["nat"] == 180 and state["icon"]["w"] == 60, json.dumps(state["icon"]))
                    check("focus is on Got it as the steps open", state["focus"] == "Got it", state["focus"])
                    # Got it, Esc and the scrim each close the steps, and focus comes back to the ☰.
                    closes = {}
                    for how in ("Got it", "Esc", "scrim"):
                        if how != "Got it":
                            open_menu(pg)
                            pg.click("#siteAddHome")
                            pg.wait_for_timeout(700)
                        if how == "Got it":
                            pg.click("#homeSteps .btn-primary")
                        elif how == "Esc":
                            pg.keyboard.press("Escape")
                        else:
                            pg.mouse.click(200, 40)
                        pg.wait_for_timeout(700)
                        closes[how] = pg.evaluate("""() => ({ hidden: document.getElementById('homeSteps').hidden,
                          focus: document.activeElement && document.activeElement.matches('[data-site-menu]') })""")
                    check("Got it, Esc and a tap outside each close the steps, and focus comes back to the ☰",
                          all(v == {"hidden": True, "focus": True} for v in closes.values()), json.dumps(closes))
                close_ctx(ctx, pg)
            g0, g1 = glides[False], glides[True]
            check("the steps rise gliding, read on every frame: from below to where they rest, only ever up, no frame more than"
                  " a fifth of the way at once; under Reduce Motion they do not move",
                  g0["n"] >= 8 and g0["up"] and g0["moved"] > 100 and g0["jump"] <= g0["moved"] / 5
                  and g1["n"] >= 2 and abs(g1["moved"]) < 1, json.dumps(glides))
            # Reload, from the Home Screen: the page comes again, from the server.
            ctx, pg = browser_as(b, mira, ua=IPHONE_UA, init=(STANDALONE, SPLASHED))
            go(pg, "/social/")
            pg.evaluate("() => { window.__before = 1; }")
            open_menu(pg)
            try:
                with pg.expect_navigation(timeout=8000):
                    pg.click("#siteReload")
                pg.wait_for_function("() => document.readyState === 'complete'", timeout=15000)
            except PWTimeout:
                pass    # no page came again: the row below says so
            again = pg.evaluate("""() => ({ before: window.__before === 1,
              type: (performance.getEntriesByType('navigation')[0] || {}).type, at: location.pathname })""")
            close_ctx(ctx, pg)
            check("from the Home Screen, Reload loads the page again (a reload, the same page)",
                  again == {"before": False, "type": "reload", "at": "/social/"}, json.dumps(again))
        except Exception as exc:  # noqa: BLE001
            stopped(5, exc)

    # ------------------------------------------------------------------ 6
    if part(6, "contrast and sizes, light and dark, read off the paint"):
        try:
            mira = member(b, "mira", "Mira Lopez")
            res = {}
            for scheme in ("light", "dark"):
                ctx, pg = browser_as(b, mira, scheme=scheme, ua=IPHONE_UA)
                go(pg, "/social/")
                open_menu(pg)
                menu = pg.evaluate(READ, "#siteMenu .make-sheet")
                hs = pg.evaluate("""() => { const r = e => Math.round(e.getBoundingClientRect().height * 10) / 10;
                  const rows = [...document.querySelectorAll('#siteMenu .post-acts > .post-act')].filter(e => e.getClientRects().length);
                  return { add: r(document.getElementById('siteAddHome')), settings: r(rows.find(e => e.textContent.trim() === 'Settings')) }; }""")
                pg.click("#siteAddHome")
                pg.wait_for_timeout(900)
                steps = pg.evaluate(READ, "#homeSteps .make-sheet")
                sz = pg.evaluate("""() => ({ rows: [...document.querySelectorAll('#homeSteps li')].map(e => Math.round(e.getBoundingClientRect().height)),
                  act: Math.round(document.querySelector('#homeSteps .btn-primary').getBoundingClientRect().height) })""")
                res[scheme] = {"menu": menu, "steps": steps, "heights": hs, "sizes": sz}
                close_ctx(ctx, pg)
            show = {s: {"menu lowest": v["menu"]["lowest"], "steps": v["steps"]["each"], "heights": v["heights"], "sizes": v["sizes"]}
                    for s, v in res.items()}
            print("      measured:", json.dumps(show))
            check("the ☰ with its new row: every word at 4.5:1 and more off the paint, light and dark, every target 44px,"
                  " the row as tall as Settings",
                  all(v["menu"]["read"] >= 5 and not v["menu"]["low"] and not v["menu"]["small"]
                      and v["heights"]["add"] == v["heights"]["settings"] >= 44 for v in res.values()), json.dumps(show)[:600])
            check("the steps: every word at 4.5:1 and more, light and dark (the numbers, the note and Got it too), every step's"
                  " row 56px and more, Got it 44px and more",
                  all(v["steps"]["read"] >= 8 and not v["steps"]["low"] and not v["steps"]["small"]
                      and len(v["sizes"]["rows"]) == 3 and min(v["sizes"]["rows"]) >= 56 and v["sizes"]["act"] >= 44
                      for v in res.values()),
                  json.dumps({s: (v["steps"]["low"], v["steps"]["small"], v["sizes"]) for s, v in res.items()}))
        except Exception as exc:  # noqa: BLE001
            stopped(6, exc)

    # ------------------------------------------------------------------ 7
    if part(7, "the Pad's and Flip's own steps say iOS 26's too"):
        try:
            said = {}
            for name, path in (("the Pad", "/skribl-pad"), ("Flip", "/flip")):
                ctx, pg = browser_as(b, None, ua=IPHONE_UA)
                pg.goto(BASE + path)
                pg.wait_for_timeout(800)
                said[name] = pg.evaluate("""() => { const t = e => e ? e.textContent.replace(/\\s+/g, ' ').trim() : null;
                  const seen = e => { const c = e.cloneNode(true); c.querySelectorAll('.vis-hidden').forEach(x => x.remove()); return t(c); };
                  const li = [...document.querySelectorAll('#homeScreenSteps .hs-list li')];
                  const sub = document.querySelector('#homeScreenBanner .hs-banner-sub');
                  return { steps: li.map(seen), more: li[0] ? t(li[0].querySelector('.vis-hidden')) : null,
                           dots: li[0] && li[0].querySelector('[aria-hidden=true]') ? t(li[0].querySelector('[aria-hidden=true]')) : null,
                           banner: sub ? seen(sub) : null }; }""")
                close_ctx(ctx, pg)
            check("the Pad's and Flip's steps say iOS 26's: ⋯ in Safari's bar, then Share; Scroll down and tap Add to Home"
                  " Screen; Keep Open as Web App on, and tap Add (\"More\" for a screen reader); the Pad's banner the same"
                  " (Flip has none)",
                  all(v["steps"] == ["Tap ⋯ in Safari’s bar, then Share", "Scroll down and tap Add to Home Screen",
                                     "Keep Open as Web App on, and tap Add"]
                      and v["more"] == "More" and v["dots"] == "⋯" for v in said.values())
                  and said["the Pad"]["banner"] == "Tap ⋯, then Share, then Add to Home Screen", json.dumps(said))
        except Exception as exc:  # noqa: BLE001
            stopped(7, exc)

    # ------------------------------------------------------------------ 8
    if part(8, "the splash: the app's first paint, its dark opening (the word, the lamp, the light on Blooby, his jump, "
               "the period's wink), kind"):
        try:
            sys.path.insert(0, str(ROOT / "harness" / "tools"))
            import importlib
            tile = importlib.import_module("blooby").ICON_TILE.lower()
            css = (ROOT / "social" / "static" / "social.css").read_text(encoding="utf-8")
            brand = re.search(r"--brand:\s*(#[0-9a-fA-F]{6})", css).group(1).lower()
            blush = re.search(r"--blooby-blush:\s*(#[0-9a-fA-F]{6})", css).group(1).lower()
            hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

            def lum(c):
                v = [x / 255 for x in c[:3]]
                v = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
                return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]

            def ratio(a, c):
                x, y = lum(a), lum(c)
                return round((max(x, y) + 0.05) / (min(x, y) + 0.05), 2)

            # ITS PICTURES, as the page names them: the word is the site's hello, Blooby his strip, and the head
            # asks for the same two.
            st, _, body = get("/social/")
            html = body.decode("utf-8")
            def named(pat):
                m = re.search(pat, html)
                return m.group(1) if m else None
            names = {"word": named(r'id="bloobySplash"[^>]*\sdata-splash="([^"?]+)'),
                     "strip": named(r'<div class="splash-jump"[^>]*><img [^>]*data-src="([^"?]+)'),
                     "boot_word": named(r'splash-boot\.js[^"]*"[^>]*\sdata-word="([^"?]+)'),
                     "boot_jump": named(r'splash-boot\.js[^"]*"[^>]*\sdata-jump="([^"?]+)')}
            hello = json.load(open(ROOT / "social" / "static" / "brand" / "blooby-hello.json"))
            inks = [sorted({q["color"].lower() for q in f["strokes"]}) for f in hello["frames"]]
            check("its pictures: the word is the site's hello (brand/blooby-hello.json: the word in the site's purple, "
                  "its period in Blooby's blush, falling as skribl's i-dot does), Blooby is his strip (brand/"
                  "blooby-splash-jump.webp), and the head asks for the same two",
                  bool(names["word"]) and names["word"].endswith("/brand/blooby-hello.json")
                  and bool(names["strip"]) and names["strip"].endswith("/brand/blooby-splash-jump.webp")
                  and names["boot_word"] == names["word"] and names["boot_jump"] == names["strip"]
                  and inks[0] == [brand] and all(k == [blush] for k in inks[1:])
                  and hello.get("under") == {"page": 0, "from": 1, "to": len(hello["frames"]) - 1},
                  json.dumps({"names": names, "inks": inks[:3]}))

            # THE HELLO'S MOMENTS, read off its file: the word is drawn over its first page's own time, then a page
            # each at its fps, the period falling and then at rest where its last page has it; splash.js adds its
            # wink's pages (or its blink's) after them.
            page = 1000 / hello["fps"]
            ts = [q["t"] for q in hello["frames"][0]["strokes"]]
            span0 = ts[-1] - ts[0]
            spot = lambda f: (round(sum(q["x"] for q in f["strokes"]) / len(f["strokes"]), 2),
                              round(sum(q["y"] for q in f["strokes"]) / len(f["strokes"]), 2), f["strokes"][0]["size"])
            rest_k = next(k for k in range(1, len(hello["frames"]))
                          if all(spot(f) == spot(hello["frames"][-1]) for f in hello["frames"][k:]))
            landed = span0 + (rest_k - 1) * page            # the period has come to rest
            added_at = span0 + (len(hello["frames"]) - 1) * page   # where the pages splash.js adds begin
            dot_x, dot_y, dot_size = spot(hello["frames"][-1])

            # HIS STRIP: seven poses on a clear ground; the last Blooby alone, arms up (the owner: "lose the little
            # motion lines on the last frame by his hand balls"), the poses at the top with their sparks.
            strip = Image.open(ROOT / "social" / "static" / "brand" / "blooby-splash-jump.webp").convert("RGBA")
            fw = strip.width // 7

            def shapes(k, q=4, cut=64):
                """Frame k's separate shapes of ink (its alpha at a quarter size, side by side counts)."""
                a = strip.crop((k * fw, 0, (k + 1) * fw, strip.height)).getchannel("A").resize((fw // q, strip.height // q))
                w, h = a.size
                px = a.load()
                seen, sizes = set(), []
                for y in range(h):
                    for x in range(w):
                        if px[x, y] > cut and (x, y) not in seen:
                            stack, c = [(x, y)], 0
                            seen.add((x, y))
                            while stack:
                                cx, cy = stack.pop()
                                c += 1
                                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                                    if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in seen and px[nx, ny] > cut:
                                        seen.add((nx, ny))
                                        stack.append((nx, ny))
                            sizes.append(c)
                return sizes
            parts = [len(shapes(k)) for k in range(7)]
            corners = [strip.getpixel((k * fw + dx, dy))[3] for k in range(7)
                       for dx, dy in ((2, 2), (fw - 3, 2), (2, strip.height - 3), (fw - 3, strip.height - 3))]
            check("his strip: seven poses side by side on a clear ground, each frame as tall as wide or near it, the last "
                  "Blooby alone with his arms up (one shape: no lines by his hands), the top of his jump with its sparks",
                  strip.width % 7 == 0 and 0.9 < fw / strip.height < 1.0 and max(corners) == 0
                  and parts[6] == 1 and parts[3] >= 3,
                  json.dumps({"size": strip.size, "shapes": parts, "corners": max(corners)}))

            # THE LAMP'S LIGHT ON HIM (the owner, Dec 5, of their picture of a figure under a lamp: "Look at the top of
            # blooby in the second image. The light effect on him?"; harness/tools/lamplight.py): in every pose some of
            # his purple is lit to lavender, and it lies on the top of him, where he faces the lamp. Calibrated: the
            # strip before the light has none in any pose, and the same light from below lies under his middle.
            spx, lit_on = strip.load(), []
            for k in range(7):
                n = lit_n = y_all = y_lit = 0
                for y in range(0, strip.height, 2):
                    for x in range(k * fw, (k + 1) * fw, 2):
                        r_, g_, b_, a_ = spx[x, y]
                        if a_ >= 250 and b_ >= 200:
                            n += 1
                            y_all += y
                            if r_ >= 180 and g_ >= 160:
                                lit_n += 1
                                y_lit += y
                lit_on.append({"share": round(lit_n / max(1, n), 3),
                               "high": round((y_lit / lit_n) / (y_all / n), 2) if lit_n and n else None})
            check("...and the lamp's light on him in every pose: some of his purple lit to lavender (1% and more), on the "
                  "top of him (its middle well above the middle of his purple: the lamp is above him)",
                  all(v["share"] >= 0.01 and v["high"] is not None and v["high"] <= 0.7 for v in lit_on), json.dumps(lit_on))

            # THE SPLASH'S OWN CLASSES, read off what splash-boot.js puts on the page (its classList.add calls).
            # The page wears others that are none of the splash's business (lib/postfull.js's skribl-postfull,
            # since #939), so a row about the splash asks about these, never the whole class list. The three it
            # has always had must be among them: a boot that stamps a class another way goes red here, not quiet.
            boot = (ROOT / "social" / "static" / "splash-boot.js").read_text(encoding="utf-8")
            SPLASH_CLS = {c for a in re.findall(r"classList\.add\(([^)]*)\)", boot) for c in re.findall(r"'([\w-]+)'", a)}
            ours = lambda cls: SPLASH_CLS & set(cls.split())

            # NEVER IN A BROWSER TAB: Home and the Gallery, signed in; not shown, and its pictures never asked for.
            mira = member(b, "mira", "Mira Lopez")
            ctx, pg = browser_as(b, mira, ua=IPHONE_UA)
            asked = []
            pg.on("request", lambda r: asked.append(r.url.split("/")[-1]) if "splash-jump" in r.url else None)
            tab = {}
            for path in ("/social/", "/social/explore"):
                pg.goto(BASE + path)
                pg.wait_for_function("() => document.readyState === 'complete'")
                pg.wait_for_timeout(300)
                tab[path] = pg.evaluate("""() => ({ cls: document.documentElement.className,
                  shown: getComputedStyle(document.getElementById('bloobySplash')).display })""")
            close_ctx(ctx, pg)
            check("never in a browser tab: no splash on Home or the Gallery, and Blooby's strip never downloaded there "
                  "(only the Home Screen app opens with one)",
                  {"is-app", "is-splashing", "is-splash-first"} <= SPLASH_CLS
                  and all(not ours(v["cls"]) and v["shown"] == "none" for v in tab.values()) and not asked,
                  json.dumps({"tab": tab, "asked": asked, "the splash's": sorted(SPLASH_CLS)}))

            # IN THE APP: from the first paint, then every frame until it has gone: the splash, the show, the lamp,
            # the light, him and his box (lift and squash), the strip's pose, his shadow, where the light is, where
            # the word has got to (its player's playhead), and the period: its blush on the word's own canvas, round
            # where it rests, its width and height against the dot's own.
            WATCH_SPLASH = """(D) => { window.__sp = []; const t0 = performance.now(); const el = document.getElementById('bloobySplash');
              const show = el.querySelector('.splash-show'), j = el.querySelector('.splash-jump'), im = j.querySelector('img'),
                    sh = el.querySelector('.splash-shadow'), beam = el.querySelector('.splash-beam'), pool = el.querySelector('.splash-pool');
              const first = { cls: document.documentElement.className, shown: getComputedStyle(el).display,
                              bar: document.querySelector('meta[name=theme-color]').content };
              const r = e => { const b = e.getBoundingClientRect(); return [b.x, b.y, b.width, b.height].map(v => Math.round(v * 10) / 10).join(','); };
              const op = s => { const e = el.querySelector(s); return e ? +getComputedStyle(e).opacity : 0; };
              const B = [1, 3, 5].map(i => parseInt(D.blush.slice(i, i + 2), 16));
              const period = () => { const c = document.querySelector('#splashBox canvas'); if (!c || !c.width) return null;
                const k = c.width / D.w, R = D.size * k, x0 = Math.max(0, Math.round((D.x - 1.2 * D.size) * k)), y0 = Math.max(0, Math.round((D.y - 1.2 * D.size) * k));
                const w = Math.min(c.width - x0, Math.round(2.4 * R)), h = Math.min(c.height - y0, Math.round(2.4 * R));
                const px = c.getContext('2d').getImageData(x0, y0, w, h).data; let a = w, b = -1, top = h, foot = -1;
                for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4; if (px[i + 3] < 128) continue;
                  if (Math.abs(px[i] - B[0]) + Math.abs(px[i + 1] - B[1]) + Math.abs(px[i + 2] - B[2]) > 90) continue;
                  if (x < a) a = x; if (x > b) b = x; if (y < top) top = y; if (y > foot) foot = y; }
                return b < 0 ? [0, 0] : [Math.round((b - a + 1) / R * 100) / 100, Math.round((foot - top + 1) / R * 100) / 100]; };
              const step = () => { const cs = getComputedStyle(el), m = new DOMMatrix(getComputedStyle(j).transform),
                  s = new DOMMatrix(getComputedStyle(im).transform), w = im.offsetWidth / 7;
                const p = (window.SkriblInline && SkriblInline.players ? SkriblInline.players() : []).find(x => x.el && x.el.id === 'splashBox');
                window.__sp.push({ t: performance.now() - t0, shown: cs.display !== 'none', o: +cs.opacity,
                  show: +getComputedStyle(show).opacity, on: el.classList.contains('is-on'), pic: im.complete && im.naturalWidth > 0,
                  lamp: op('.splash-lamp'), lit: op('.splash-lit'), him: +getComputedStyle(j).opacity,
                  lift: Math.round(m.m42 * 10) / 10, sx: m.m11, sy: m.m22, pose: w ? Math.round(-s.m41 / w) : -1,
                  shade: +getComputedStyle(sh).opacity, light: r(beam) + '|' + r(pool),
                  at: p ? Math.round(p.playhead().ms) : -1, dot: period() });
                if (performance.now() - t0 < D.until) requestAnimationFrame(step); };
              requestAnimationFrame(step); return first; }"""
            DOT = {"x": dot_x, "y": dot_y, "size": dot_size, "w": hello["canvasSize"]["cssWidth"], "blush": blush}
            # Read as the page is parsed, before any deferred script runs (Skribl's lib/theme.js among them, which
            # stamps the bar again): what the first paint shows is the head's own work.
            # The moment the show comes up, caught as it happens (from before the page's scripts run): are both its
            # pictures here then? The trace starts too late to see it: by the page's load the strip has come anyway.
            ON_AT = ("new MutationObserver((ms, ob) => { for (const m of ms) { const el = m.target; if (el.id !== 'bloobySplash' "
                     "|| !el.classList.contains('is-on')) continue; const im = el.querySelector('.splash-jump img'); "
                     "const p = (window.SkriblInline && SkriblInline.players ? SkriblInline.players() : []).find(x => x.el && x.el.id === 'splashBox'); "
                     "window.__onAt = { pic: !!im && im.complete && im.naturalWidth > 0, word: !!p && p.state().loaded }; ob.disconnect(); return; } })"
                     ".observe(document, { subtree: true, attributes: true, attributeFilter: ['class'] });")
            FIRST_PAINT = "document.addEventListener('readystatechange', () => { if (document.readyState !== 'interactive') return; const el = document.getElementById('bloobySplash'); window.__dcl = { cls: document.documentElement.className, shown: el && getComputedStyle(el).display, bar: (document.querySelector('meta[name=theme-color]') || {}).content }; });"
            # The word's ink, read off the word's own canvas (the player's, in #splashBox): the splash paints its
            # stage on canvases of its own too (splash.js stage()).
            INK = """([word, blush]) => { const c = document.querySelector('#splashBox canvas'); if (!c) return null;
              const x = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; const hx = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
              const T = hx(word), B = hx(blush); let w = 0, p = 0;
              for (let i = 0; i < x.length; i += 16) { if (x[i + 3] < 128) continue;
                const d = (a) => Math.abs(x[i] - a[0]) + Math.abs(x[i + 1] - a[1]) + Math.abs(x[i + 2] - a[2]);
                if (d(T) < 60) w++; else if (d(B) < 60) p++; }
              return [w, p]; }"""
            SEEN = "try { localStorage.setItem('blooby.splash.v1', '1'); } catch (e) {}"
            ctx, pg = browser_as(b, mira, ua=IPHONE_UA, init=(STANDALONE, FIRST_PAINT, ON_AT))
            pg.goto(BASE + "/social/")
            pg.evaluate(WATCH_SPLASH, dict(DOT, until=8000))
            # the word's moments, from when the show comes up (once its pictures are here): the dark, the word
            # drawing itself, its period falling, the period at rest; then a look once he has landed
            pg.wait_for_function("() => document.getElementById('bloobySplash').classList.contains('is-on')", timeout=6000)
            t_on = time.time()
            ink = []
            for at in (200, 800, 1600, 2150, 3000):
                pg.wait_for_timeout(max(0, at - (time.time() - t_on) * 1000))
                ink.append((at, pg.evaluate(INK, [brand, blush])))
            pg.wait_for_timeout(max(0, 5250 - (time.time() - t_on) * 1000))
            shot = pg.screenshot()
            jump_foot = pg.evaluate("() => document.querySelector('#bloobySplash .splash-jump').getBoundingClientRect().bottom")
            pg.wait_for_timeout(max(0, 7900 - (time.time() - t_on) * 1000))
            fr = pg.evaluate("() => window.__sp")
            after = pg.evaluate("""() => ({ cls: document.documentElement.className, bar: document.querySelector('meta[name=theme-color]').content,
              seen: localStorage.getItem('blooby.splash.v1'), launch: sessionStorage.getItem('blooby.splash.launch'),
              stage: document.querySelectorAll('#bloobySplash .splash-night, #bloobySplash .splash-lit, #bloobySplash .splash-lamp').length,
              painted: document.getElementById('bloobySplash').classList.contains('is-painted') })""")
            dcl = pg.evaluate("() => window.__dcl")
            on_at = pg.evaluate("() => window.__onAt || null")
            light_css = pg.evaluate("""() => { const el = document.getElementById('bloobySplash');
              return getComputedStyle(el).getPropertyValue('--splash-light').trim(); }""")
            pg.goto(BASE + "/social/explore")
            pg.wait_for_function("() => document.readyState === 'complete'")
            pg.wait_for_timeout(300)
            next_page = pg.evaluate("() => document.documentElement.className")
            close_ctx(ctx, pg)
            im = Image.open(io.BytesIO(shot)).convert("RGB")
            W, H = im.size
            top, foot = im.getpixel((8, 3)), im.getpixel((8, H - 4))
            stars = sum(1 for y in range(10, 2 * H // 3, 3) for x in list(range(0, 24, 3)) + list(range(W - 24, W, 3))
                        if sum(im.getpixel((x, y))) > 300)
            check("in the app, the first launch: over the page from the first paint (is-splashing and shown before the "
                  "page's scripts), the browser's bar in its night (#0f1218), the night ground from the dark ground at "
                  "the top to the deep purple at the foot, and no stars beside the light",
                  bool(dcl) and "is-splashing" in dcl["cls"] and dcl["shown"] == "block" and dcl["bar"] == "#0f1218"
                  and max(abs(a - c) for a, c in zip(top, (0x0f, 0x12, 0x18))) <= 6
                  and max(abs(a - c) for a, c in zip(foot, (0x2e, 0x21, 0x78))) <= 10 and stars == 0,
                  json.dumps({"dcl": dcl, "top": top, "foot": foot, "stars": stars}))

            # THE DARK OPENING (the owner, Dec 5: "the word "blooby." draws the word, then the light goes on revealing
            # blooby standing there"), read on every frame: nothing of the lamp, its light, Blooby or his shadow while
            # the word draws itself and its period falls; then the lamp's lens warms up, never a flash (several frames,
            # none more than a third at once); then, once it has begun, its light comes up the same way with him and
            # his shadow in it; and the show came up only once his strip and the word's drawing were here.
            shown = [f for f in fr if f["shown"]]
            idx = lambda pred: next((i for i, f in enumerate(shown) if pred(f)), None)
            i_lamp, i_lit = idx(lambda f: f["lamp"] > 0.002), idx(lambda f: f["lit"] > 0.002)
            i_jump = idx(lambda f: f["sx"] != 1 or f["lift"] < -0.5 or f["pose"] != 0)
            unlit = [f for f in shown if f["at"] < landed]
            darkness = max((max(f["lamp"], f["lit"], f["him"], f["shade"]) for f in unlit), default=1)
            drew = sorted({f["at"] for f in unlit if f["at"] > 0})
            glide = lambda key: (len([f for f in shown if 0.05 < f[key] < 0.95]),
                                 round(max((c[key] - a[key] for a, c in zip(shown, shown[1:])), default=1), 2))
            g_lamp, g_lit = glide("lamp"), glide("lit")
            withit = max((max(abs(f["him"] - f["lit"]), abs(f["shade"] - f["lit"])) for f in shown[:i_jump or 0]), default=1)
            check("the dark opening: in the dark the word draws itself and its period falls (nothing of the lamp, its light, "
                  "Blooby or his shadow on any frame until the period has come to rest); then the lamp's lens warms up on "
                  "several frames (none more than a third at once); then its light comes up the same way, after the lamp "
                  "began, with him and his shadow in it; and the show came up only once his strip and the word's drawing "
                  "were here",
                  bool(unlit) and darkness < 0.002 and len(drew) >= 20 and drew[-1] > 0.9 * span0
                  and i_lamp is not None and i_lit is not None and i_jump is not None and i_lamp < i_lit < i_jump
                  and shown[i_lamp]["at"] >= landed and g_lamp[0] >= 3 and g_lamp[1] <= 0.34
                  and g_lit[0] >= 4 and g_lit[1] <= 0.34 and withit <= 0.02 and on_at == {"pic": True, "word": True},
                  json.dumps({"dark until": landed, "darkest": darkness, "drawn in the dark": len(drew),
                              "lamp at": shown[i_lamp]["at"] if i_lamp is not None else None, "lamp": g_lamp, "light": g_lit,
                              "him with it": withit, "up with": on_at, "order": [i_lamp, i_lit, i_jump]}))

            # HIS JUMP, read on every frame: he stands in the light first, then leaves the floor and lands, his poses
            # in order, his shadow with him; it glides: no frame moves him faster than the jump is drawn to (1.8 px a
            # ms at its fastest); and the light stays where it is.
            jumping = [f for f in shown[max(0, (i_jump or 1) - 1):] if f["o"] > 0.99]
            lifts = [f["lift"] for f in jumping]
            poses = [f["pose"] for f in jumping]
            order = [p for i, p in enumerate(poses) if i == 0 or p != poses[i - 1]]
            fast = [(round(c["t"]), round(abs(c["lift"] - a["lift"]) / max(1, c["t"] - a["t"]), 2))
                    for a, c in zip(jumping, jumping[1:]) if abs(c["lift"] - a["lift"]) > 2.2 * (c["t"] - a["t"]) + 2]
            peak = min(lifts or [0])
            i_top = lifts.index(peak) if lifts else 0
            on_way_up = [v for v in lifts[:i_top] if -90 < v < -5]
            on_way_down = [v for v in lifts[i_top:] if -90 < v < -5]
            at_top = [f["shade"] for f in jumping if f["lift"] <= -90]
            i_up = idx(lambda f: f["lit"] >= 0.99)
            stood = round(shown[i_jump]["t"] - shown[i_up]["t"]) if i_jump is not None and i_up is not None else -1
            lights = {f["light"] for f in shown if f["lit"] > 0.99 and f["o"] > 0.99}
            check("his jump, read on every frame: he stands in the light first (150 ms and more), then crouches, leaves "
                  "the floor 96px (the top of his jump) and lands back on it, his seven poses in order and the last held "
                  "(arms up); his shadow smaller and fainter at the top and whole on the floor; it glides (several frames "
                  "between the floor and the top each way, none moving him faster than the jump is drawn to); and the "
                  "light stays where it is",
                  stood >= 150 and -97.5 <= peak <= -94.5 and abs(lifts[-1]) < 0.5 and order == [0, 1, 2, 3, 4, 5, 6]
                  and len(on_way_up) >= 6 and len(on_way_down) >= 4 and not fast
                  and bool(at_top) and max(at_top) <= 0.45 and jumping[-1]["shade"] > 0.99 and len(lights) == 1,
                  json.dumps({"stood": stood, "peak": peak, "end": lifts[-1] if lifts else None, "order": order,
                              "up": len(on_way_up), "down": len(on_way_down), "fast": fast[:4],
                              "shade_top": max(at_top or [1]), "light places": len(lights)}))

            check("...the word writes itself in the dark, the blush only once it is written (it falls), then both whole",
                  all(v is not None for _, v in ink) and ink[0][1] == [0, 0] and ink[1][1][0] > 0 and ink[1][1][1] == 0
                  and ink[2][1][0] > ink[1][1][0] and ink[2][1][1] == 0 and ink[3][1][1] > 0
                  and ink[4][1][0] >= ink[2][1][0] and ink[4][1][1] > 0, json.dumps(ink))

            # THE PERIOD'S WINK (the owner, Dec 5: "The pink blush period after the word blooby winks"), read on every
            # frame after he has landed: at rest, then skribl's own wink (squashed shut, wide: half as wide again as
            # the dot and a fifth as tall), soon after he lands, then at rest again; and held at rest, never moving,
            # from the lamp to his landing.
            i_down = (len(shown) - 1 - next((i for i, f in enumerate(reversed(shown)) if f["lift"] < -0.5), len(shown) - 1)) + 1

            def gesture(frames, i_from):
                dots = [(f["t"], f["dot"]) for f in frames[i_from:] if f["dot"] and f["dot"][0] > 0 and f["o"] > 0.99]
                if not dots:
                    return None
                shut = min(dots, key=lambda d: d[1][1])
                return {"rest": dots[0][1], "widest": max(d[1][0] for d in dots), "shut": shut[1],
                        "after landing": round(shut[0] - frames[i_from]["t"]) if i_from < len(frames) else None,
                        "last": dots[-1][1]}
            wink = gesture(shown, i_down) if i_down < len(shown) else None
            held = sorted({f["at"] for f in shown[i_lamp or 0:i_down]}) if i_lamp is not None else []
            check("...and as he lands, the period winks: at rest, then shut and wide (half as wide again as the dot, a "
                  "fifth as tall) within half a second of his landing, then at rest again; held at rest from the lamp to "
                  "his landing",
                  bool(wink) and 0.9 <= wink["rest"][0] <= 1.15 and 0.9 <= wink["rest"][1] <= 1.15 and wink["widest"] >= 1.3
                  and wink["shut"][1] <= 0.35 and 0 < wink["after landing"] <= 500
                  and 0.9 <= wink["last"][0] <= 1.15 and 0.9 <= wink["last"][1] <= 1.15
                  and bool(held) and landed <= held[0] and held[-1] < added_at,
                  json.dumps({"wink": wink, "held": [held[0], held[-1]] if held else None, "rest from": landed,
                              "added from": round(added_at)}))
            fade = [f["o"] for f in shown if f["o"] < 0.999]
            gone_at = max((f["t"] for f in shown), default=0)
            steps = [abs(a - c) for a, c in zip([1.0] + fade, fade)]
            mids = [o for o in fade if 0.05 < o < 0.95]
            check("...then it fades on several frames (no frame more than a third at once) and is gone by 7.4 s, the "
                  "bar back in the page's ground, marked seen and this launch's, its painted stage gone with it",
                  len(mids) >= 4 and (max(steps) if steps else 1) <= 0.34 and 5600 <= gone_at <= 7400
                  and not {"is-splashing", "is-splash-first"} & set(after["cls"].split()) and after["bar"] == "#f7f5fa"
                  and after["seen"] == "1" and after["launch"] == "1" and after["stage"] == 0 and not after["painted"],
                  json.dumps({"fade": [round(v, 2) for v in fade[:8]], "gone": round(gone_at), "after": after}))
            check("...once a launch: the next page in the app has none (it is the app's still: is-app, not is-splashing)",
                  ours(next_page) == {"is-app"}, next_page)

            # HELD STILL TO BE READ: a later launch, its page's clock stopped as he begins his jump, so no beat of the
            # show comes while it is read (the page's clock alone: his jump is set by hand, pose by pose).
            # His jump's own animations (splash.js's, not the light's fade on his box, which is a CSS transition).
            JUMPS = ("['.splash-jump', '.splash-jump img', '.splash-shadow'].flatMap(s => document.querySelector('#bloobySplash ' + s)"
                     ".getAnimations()).filter(a => !(window.CSSTransition && a instanceof CSSTransition))")
            FREEZE = "(ms) => { const a = " + JUMPS + "; a.forEach(x => { x.pause(); x.currentTime = ms; }); return a.length; }"
            HOLD = [266, 384, 523, 853, 974, 1151, 1220]     # each pose, held (splash.js POSES)

            def held_still(screen, scale=None):
                c2, p2 = browser_as(b, mira, screen=screen, scale=scale, ua=IPHONE_UA, init=(STANDALONE, SEEN))
                p2.clock.install()
                p2.goto(BASE + "/social/")
                p2.wait_for_function("() => " + JUMPS + ".length === 3", timeout=8000, polling=50)
                # a tenth of a second on (by then the clock has moved past now; no beat of the show falls in it),
                # in seconds, as Playwright's Python takes it
                p2.clock.pause_at((p2.evaluate("() => Date.now()") + 100) / 1000)
                return c2, p2

            # HIS OUTLINE AGAINST THE LIGHT (the owner: "you can't see his black outline"), at every pose: his dark
            # ink against what is painted just outside him (2 to 4 px out), read off two shots, the splash as it is
            # and Blooby alone on white, which says where he and his ink are. In the lamp's narrow cone the owner
            # chose (Dec 5, D in lilac), his hands at the top of his jump reach its soft edge, where the light is
            # dimmer: standing (his first pose and his last) it is as before, 4.5:1 for nearly all of it and 3:1 at
            # its faintest; in the air, nearly all of it 1.8:1 and more (DECISIONS.md, "The dark opening").
            ALONE = """(on) => { const el = document.getElementById('bloobySplash'); el.style.background = on ? '#fff' : '';
              for (const s of ['.splash-beam', '.splash-pool', '.splash-shadow', '.splash-word']) el.querySelector(s).style.visibility = on ? 'hidden' : '';
              el.querySelectorAll('.splash-night, .splash-lit, .splash-lamp').forEach(c => { c.style.visibility = on ? 'hidden' : ''; }); }"""

            def outline(s_png, w_png):
                S = Image.open(io.BytesIO(s_png)).convert("RGB")
                Wb = Image.open(io.BytesIO(w_png)).convert("RGB")
                M = ImageChops.difference(Wb, Image.new("RGB", Wb.size, (255, 255, 255))).convert("L").point(lambda v: 255 if v > 12 else 0)
                ring = ImageChops.subtract(M.filter(ImageFilter.MaxFilter(9)), M.filter(ImageFilter.MaxFilter(3)))
                inkm = ImageChops.multiply(Wb.convert("L").point(lambda v: 255 if v < 50 else 0), ring.filter(ImageFilter.MaxFilter(9)))
                sp, wd = S.load(), S.size[0]
                at = lambda m: [(i % wd, i // wd) for i, v in enumerate(m.getdata()) if v]
                cols = [sp[x, y] for x, y in at(inkm)]
                if not cols:
                    return None
                col = tuple(sorted(c[i] for c in cols)[len(cols) // 2] for i in range(3))
                rs = sorted(ratio(sp[x, y], col) for x, y in at(ring))
                return {"p10": rs[len(rs) // 10], "min": rs[0]}

            def read_poses(screen, which):
                c2, p2 = held_still(screen)
                got = {}
                for k in which:
                    p2.evaluate(FREEZE, HOLD[k])
                    p2.wait_for_timeout(40)
                    s_png = p2.screenshot()
                    p2.evaluate(ALONE, True)
                    p2.wait_for_timeout(40)
                    w_png = p2.screenshot()
                    p2.evaluate(ALONE, False)
                    got[k] = outline(s_png, w_png)
                close_ctx(c2, p2)
                return got
            phone = read_poses("phone", range(7))
            desk = read_poses("desk", (0, 3))
            standing = [phone[0], phone[6], desk[0]]
            in_air = [phone[k] for k in range(1, 6)] + [desk[3]]
            check("his outline shows against the light at every pose: his ink against what is painted just outside him; "
                  "standing (his first pose and his last), 4.5:1 and more for nearly all of it and 3:1 at its faintest; "
                  "in the air, where his hands reach the narrow cone's soft edge, 1.8:1 and more for nearly all of it; on "
                  "a phone at each of his seven poses and on a desk standing and at the top of his jump (on the night "
                  "alone it is 1.1:1)",
                  all(v and v["p10"] >= 4.5 and v["min"] >= 3.0 for v in standing)
                  and all(v and v["p10"] >= 1.8 for v in in_air),
                  json.dumps({"phone": phone, "desk": desk}))

            # THE STAGE, PAINTED (the owner, Dec 5, of stripes across the light on their iPhone: "What's going on
            # with the spotlight?"). WebKit paints a CSS gradient as it is, so each of the few dozen shades of a
            # gentle light lies flat in a band across it; splash.js paints the night, the lamp and its light itself,
            # with a speckle of about a shade, too fine to see. A stripe is a row of one shade from side to side: read
            # in the light above him (below the lamp's lens) and in the night, held at his last pose, on a phone at
            # the owner's 3x and on a desk. Calibrated: on social.css's gradients alone (put back, as a browser that
            # cannot paint sees them; read on every run, beside) a third of the light's rows here are one shade and a
            # tenth of the night's; painted with no speckle, nearly every row of the night under the stage is (the
            # light's own shape across keeps its rows from one shade, so its stripes are read on the gradients').
            UNPAINT = """() => { const el = document.getElementById('bloobySplash'); el.classList.remove('is-painted');
              el.querySelectorAll('.splash-night, .splash-lit, .splash-lamp').forEach(c => { c.style.visibility = 'hidden'; }); }"""
            STAGED = """() => { const el = document.getElementById('bloobySplash');
              return { painted: el.classList.contains('is-painted'), on: el.classList.contains('is-on'),
                canvases: [...el.querySelectorAll('.splash-night, .splash-lit, .splash-lamp')].map(c => [c.className, c.width, c.height]),
                lamp: (b => [b.x, b.y, b.width, b.height].map(v => Math.round(v * 100) / 100))(el.querySelector('.splash-lamp').getBoundingClientRect()),
                css: ['.splash-beam', '.splash-pool'].map(s => getComputedStyle(el.querySelector(s)).visibility) }; }"""
            # him, his shadow and the word put out of sight: the light alone
            LIGHT_ALONE = """() => { const el = document.getElementById('bloobySplash');
              for (const s of ['.splash-jump', '.splash-shadow', '.splash-word']) el.querySelector(s).style.visibility = 'hidden'; }"""

            def flat_rows(im, s, box):
                """The share of BOX's rows (in points) that are one shade from side to side: a stripe's rows."""
                x0, y0, x1, y1 = [round(v * s) for v in box]
                px = im.load()
                return round(sum(1 for y in range(y0, y1) if len({px[x, y] for x in range(x0, x1)}) == 1) / (y1 - y0), 3)

            def painted_for(vw, vh, s):
                """The three canvases splash.js paints for a screen VW by VH points at S pixels a point: the night at
                its pixels, the light at a point's, and the lamp round its lens (75 units down, 3.4 of its 25 by 5.6
                each way) at the screen's pixels."""
                u, cx = min(1, vh / 874), vw / 2
                x0, x1 = max(0, math.floor((cx - 85 * u) * s)), min(round(vw * s), math.ceil((cx + 85 * u) * s))
                y0, y1 = max(0, math.floor((75 - 19.04) * u * s)), math.ceil((75 + 19.04) * u * s)
                ls = min(1, s)
                return [["splash-night", round(vw * s), round(vh * s)], ["splash-lit", round(vw * ls), round(vh * ls)],
                        ["splash-lamp", x1 - x0, y1 - y0]]

            def same(got, want):
                """The canvases as painted against painted_for's: the lamp's to a pixel (its unit is read off the
                pool's laid-out width)."""
                return (len(got) == len(want) and all(g[0] == w[0] for g, w in zip(got, want)) and got[:2] == want[:2]
                        and abs(got[2][1] - want[2][1]) <= 1 and abs(got[2][2] - want[2][2]) <= 1)

            def stage_read(screen, scale):
                c2, p2 = held_still(screen, scale)
                p2.evaluate(FREEZE, HOLD[6])
                p2.wait_for_timeout(40)
                vw, vh = p2.viewport_size["width"], p2.viewport_size["height"]
                staged = p2.evaluate(STAGED)
                lit = Image.open(io.BytesIO(p2.screenshot())).convert("RGB")
                p2.evaluate(LIGHT_ALONE)
                p2.wait_for_timeout(40)
                alone = Image.open(io.BytesIO(p2.screenshot())).convert("RGB")
                p2.evaluate(UNPAINT)
                p2.wait_for_timeout(40)
                css = Image.open(io.BytesIO(p2.screenshot())).convert("RGB")
                turned = None
                if screen == "phone":
                    # turned on its side while it shows (the page's clock let go a moment: a frame to paint again in)
                    p2.set_viewport_size({"width": vh, "height": vw})
                    p2.wait_for_timeout(100)
                    p2.clock.run_for(100)
                    p2.wait_for_timeout(100)
                    turned = p2.evaluate(STAGED)
                close_ctx(c2, p2)
                u = min(1, vh / 874)
                boxes = {"the light above him": (vw / 2 - 30 * u, 95 * u, vw / 2 + 30 * u, 0.4 * vh - 110 * u),
                         "the night beside it": (8, 40 * u, 48, 0.3 * vh), "the night under the stage": (8, 0.62 * vh, 48, vh - 14)}
                return {"staged": staged, "want": painted_for(vw, vh, scale), "turned": turned,
                        "want turned": painted_for(vh, vw, scale), "alone": alone, "scale": scale, "u": u, "vw": vw, "vh": vh,
                        "flat": {k: flat_rows(lit, scale, bx) for k, bx in boxes.items()},
                        "social.css's alone": {k: flat_rows(css, scale, bx) for k, bx in boxes.items()}}
            stage = {"phone, 3x": stage_read("phone", 3), "desk": stage_read("desk", 1)}
            check("the stage is painted, with no stripes (the owner, Dec 5: \"What's going on with the spotlight?\"): the "
                  "night, the lamp and its light painted with a speckle too fine to see, social.css's gradients put away "
                  "(the night and the lamp in the screen's own pixels, the light in a pixel a point); and no row of the "
                  "light above him or of the night is one shade from side to side, on a phone at 3x and on a desk",
                  all(v["staged"]["painted"] and v["staged"]["on"] and v["staged"]["css"] == ["hidden", "hidden"]
                      and same(v["staged"]["canvases"], v["want"]) and max(v["flat"].values()) <= 0.02 for v in stage.values()),
                  json.dumps({k: {"staged": v["staged"], "want": v["want"], "flat": v["flat"],
                                  "social.css's alone": v["social.css's alone"]} for k, v in stage.items()}))

            # THE LIGHT THE OWNER DREW (Dec 5: their picture of a lamp over a stage, "There's the light source", then
            # "I like d, but the light could be more lilac", "Your pick"), read off the light alone (him, his shadow
            # and the word out of sight), at points in units of the splash: the lens the brightest, near white; under
            # it the cone white; down its body lilac (blue the most, then red, then green: lilac, not the white-blue
            # of D); at its edge violet; the pool white with a lilac rim; and narrow at the top: dark a little beside
            # the lens. Calibrated: D's own white-blue body, a cone as wide at the top as at the floor, and no lens,
            # each go red here.
            def light_at(v):
                im, s, u, cx = v["alone"], v["scale"], v["u"], v["vw"] / 2
                cy, ly = 0.4 * v["vh"] + 100 * u, 75 * u
                half = lambda t: (22 + 123 * t ** 0.7) * u
                pick = lambda x, y: im.getpixel((round(x * s), round(y * s)))
                return {"lens": pick(cx, ly), "under it": pick(cx, ly + 0.12 * (cy - ly)),
                        "its body": pick(cx, ly + 0.75 * (cy - ly)), "its edge": pick(cx + 0.95 * half(0.75), ly + 0.75 * (cy - ly)),
                        "the pool": pick(cx, cy), "its rim": pick(cx + 0.8 * 148 * u, cy),
                        "beside the lens": pick(cx + 62 * u, ly + 14 * u)}
            looks = {k: light_at(v) for k, v in stage.items()}

            def drawn(c):
                return (min(c["lens"]) >= 245 and min(c["under it"]) >= 225
                        and c["its body"][2] >= 200 and c["its body"][2] - c["its body"][0] >= 20 and c["its body"][0] - c["its body"][1] >= 5
                        and c["its edge"][2] - c["its edge"][0] >= 45 and min(c["the pool"]) >= 225
                        and c["its rim"][2] - c["its rim"][1] >= 30 and max(c["beside the lens"]) <= 120)
            check("...the light the owner drew, in the icon's lilac: the lens the brightest, near white; the cone white "
                  "under it, lilac down its body (not D's white-blue) and violet at its edge; the pool white with a lilac "
                  "rim; narrow at the top (dark a little beside the lens); and social.css's own light, for a browser that "
                  "cannot paint it, in the icon's lilac (blooby.py's ICON_TILE)",
                  all(drawn(c) for c in looks.values()) and tuple(int(v) for v in light_css.split()) == hx(tile),
                  json.dumps({"looks": looks, "social.css's": light_css, "tile": tile}))
            ph = stage["phone, 3x"]
            check("...and painted again when the screen turns while it shows (the phone on its side: the night, the light "
                  "and the lamp for the screen it is now)",
                  bool(ph["turned"]) and ph["turned"]["painted"] and same(ph["turned"]["canvases"], ph["want turned"]),
                  json.dumps({"turned": ph["turned"], "want": ph["want turned"]}))

            # A LATER LAUNCH: the word there in the dark from the start, the lamp, the light, his jump, and as he lands
            # the period blinks (the owner, Dec 5: "maybe on second film the blush period could just blink?"): shut
            # and no wider than the dot. Quicker: gone by 4.4 s.
            ctx, pg = browser_as(b, mira, ua=IPHONE_UA, init=(STANDALONE, SEEN))
            pg.goto(BASE + "/social/")
            pg.evaluate(WATCH_SPLASH, dict(DOT, until=4800))
            pg.wait_for_function("() => document.getElementById('bloobySplash').classList.contains('is-on')")
            pg.wait_for_timeout(60)
            early = pg.evaluate(INK, [brand, blush])
            pg.wait_for_timeout(4800)
            fr = pg.evaluate("() => window.__sp")
            close_ctx(ctx, pg)
            later = [f for f in fr if f["shown"]]
            gone_at = max((f["t"] for f in later), default=0)
            top_later = min((f["lift"] for f in later), default=0)
            l_down = (len(later) - 1 - next((i for i, f in enumerate(reversed(later)) if f["lift"] < -0.5), len(later) - 1)) + 1
            blink = gesture(later, l_down) if l_down < len(later) else None
            l_lamp = next((f for f in later if f["lamp"] > 0.002), None)
            check("a later launch: the word there in the dark from the start, the lamp after it, he jumps all the same "
                  "(to the top), and as he lands the period blinks: shut (a fifth as tall as the dot and less) and no "
                  "wider than it, within half a second, then at rest; gone by 4.4 s",
                  early is not None and early[0] >= 0.9 * ink[4][1][0] and bool(l_lamp) and l_lamp["at"] >= landed
                  and top_later <= -94.5 and bool(blink) and blink["widest"] <= 1.12 and blink["shut"][1] <= 0.3
                  and 0 < blink["after landing"] <= 500 and 0.9 <= blink["last"][1] <= 1.15 and gone_at <= 4400,
                  json.dumps({"early": early, "whole": ink[4][1], "top": top_later, "blink": blink, "gone": round(gone_at)}))

            # THE REPLAY LINK (the owner's "Sure", Dec 5, as the editors' hello has ?hello=again): an address with
            # ?splash=again plays the first-time show in a browser's tab, though this browser has seen it and this
            # launch has had it: the word writes itself in the dark, and the period winks as he lands; then it goes;
            # a reload plays it again; a tab is not the app (no is-app); a plain open after it, in the same tab, has
            # none; and on a desk the same.
            LAUNCHED = "try { sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}"
            CLS = "() => document.documentElement.className"
            ctx, pg = browser_as(b, None, ua=IPHONE_UA, init=(SEEN, LAUNCHED))
            pg.goto(BASE + "/social/?splash=again")
            pg.evaluate(WATCH_SPLASH, dict(DOT, until=7800))
            r_cls = pg.evaluate(CLS)
            r_ink = [None, None]
            if "is-splashing" in r_cls.split():     # no splash at all is this row's red, not the section's stop
                pg.wait_for_function("() => document.getElementById('bloobySplash').classList.contains('is-on')", timeout=6000)
                t_on = time.time()
                r_ink = []
                for at in (200, 1600):
                    pg.wait_for_timeout(max(0, at - (time.time() - t_on) * 1000))
                    r_ink.append(pg.evaluate(INK, [brand, blush]))
                pg.wait_for_timeout(max(0, 7600 - (time.time() - t_on) * 1000))
            fr = pg.evaluate("() => window.__sp")
            r_after = pg.evaluate(CLS)
            pg.reload()
            r_reload = pg.evaluate(CLS)
            pg.goto(BASE + "/social/")
            pg.wait_for_timeout(300)
            r_plain = pg.evaluate(CLS)
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, None, screen="desk", init=(SEEN,))
            pg.goto(BASE + "/social/?splash=again")
            r_desk = pg.evaluate(CLS)
            close_ctx(ctx, pg)
            replay = [f for f in fr if f["shown"]]
            r_down = (len(replay) - 1 - next((i for i, f in enumerate(reversed(replay)) if f["lift"] < -0.5), len(replay) - 1)) + 1
            r_wink = gesture(replay, r_down) if r_down < len(replay) else None
            first_show = {"is-splashing", "is-splash-first"}
            check("the replay link (the owner's \"Sure\", Dec 5): ?splash=again plays the first-time show in a browser's "
                  "tab, though seen before and had this launch (the word writes itself in the dark, and the period winks "
                  "as he lands), then goes; a reload plays it again; a tab is not the app (no is-app); a plain open after "
                  "it has none; and on a desk the same",
                  ours(r_cls) == first_show and r_ink[0] == [0, 0] and bool(r_ink[1]) and r_ink[1][0] > 0
                  and r_ink[1][1] == 0 and bool(r_wink) and r_wink["widest"] >= 1.3 and not ours(r_after)
                  and ours(r_reload) == first_show and not ours(r_plain) and ours(r_desk) == first_show,
                  json.dumps({"tab": sorted(ours(r_cls)), "ink": r_ink, "wink": r_wink, "after": sorted(ours(r_after)),
                              "reload": sorted(ours(r_reload)), "plain": sorted(ours(r_plain)), "desk": sorted(ours(r_desk))}))

            # A TAP LETS IT GO AT ONCE, fading.
            ctx, pg = browser_as(b, mira, ua=IPHONE_UA, init=(STANDALONE,))
            pg.goto(BASE + "/social/")
            pg.evaluate(WATCH_SPLASH, dict(DOT, until=1600))
            pg.wait_for_timeout(500)
            pg.touchscreen.tap(201, 437)
            pg.wait_for_timeout(1000)
            fr = pg.evaluate("() => window.__sp")
            close_ctx(ctx, pg)
            gone_at = max((f["t"] for f in fr if f["shown"]), default=0)
            fading = [f["o"] for f in fr if f["shown"] and 0.05 < f["o"] < 0.95]
            check("a tap lets it go at once: fading on several frames from the tap, gone within 0.6 s of it",
                  len(fading) >= 4 and gone_at <= 500 + 650, json.dumps({"gone": round(gone_at), "fading": len(fading)}))

            # REDUCE MOTION: the lamp and its light come up gently on Blooby still in his last pose and on the word
            # whole, then the fade.
            ctx, pg = browser_as(b, mira, ua=IPHONE_UA, init=(STANDALONE,), reduced=True)
            pg.goto(BASE + "/social/")
            pg.evaluate(WATCH_SPLASH, dict(DOT, until=2600))
            pg.wait_for_function("() => document.getElementById('bloobySplash').classList.contains('is-on')")
            pg.wait_for_timeout(150)
            a1 = pg.evaluate(INK, [brand, blush])
            pg.wait_for_timeout(300)
            a2 = pg.evaluate(INK, [brand, blush])
            pg.wait_for_timeout(1900)
            fr = pg.evaluate("() => window.__sp")
            close_ctx(ctx, pg)
            on = [f for f in fr if f["shown"] and f["on"]]
            gone_at = max((f["t"] for f in fr if f["shown"]), default=0)
            check("Reduce Motion: Blooby still in his last pose, arms up, on every frame (no lift, no squash), the lamp and "
                  "its light come up (gliding, on several frames), the word whole with its period and still (the same ink "
                  "a moment later), then the fade; gone by 2.2 s",
                  bool(on) and all(f["pose"] == 6 and f["lift"] == 0 and f["sx"] == 1 and f["sy"] == 1 for f in on)
                  and max(f["lit"] for f in on) > 0.99 and max(f["lamp"] for f in on) > 0.99
                  and len([f for f in on if 0.05 < f["lit"] < 0.95]) >= 4
                  and a1 is not None and a1 == a2 and a1[1] > 0 and a1[0] >= 0.9 * ink[4][1][0] and gone_at <= 2200,
                  json.dumps({"poses": sorted({f["pose"] for f in on}), "lifts": sorted({f["lift"] for f in on})[:4],
                              "lamp": max((f["lamp"] for f in on), default=0), "lit": max((f["lit"] for f in on), default=0),
                              "gliding": len([f for f in on if 0.05 < f["lit"] < 0.95]), "a": a1, "b": a2, "gone": round(gone_at)}))

            # NEVER HELD FOR A PICTURE THAT DOES NOT COME: the word's drawing, or Blooby's strip.
            held_for = {}
            for what, pat in (("the word's drawing", "**/brand/blooby-hello.json*"), ("his strip", "**/brand/blooby-splash-jump.webp*")):
                ctx, pg = browser_as(b, mira, ua=IPHONE_UA, init=(STANDALONE,))
                pg.route(pat, lambda route: route.fulfill(status=404, body="no"))
                pg.goto(BASE + "/social/")
                pg.evaluate(WATCH_SPLASH, dict(DOT, until=1400))
                pg.wait_for_timeout(1500)
                fr = pg.evaluate("() => window.__sp")
                close_ctx(ctx, pg)
                held_for[what] = {"gone": round(max((f["t"] for f in fr if f["shown"]), default=0)),
                                  "show": max((f["show"] for f in fr), default=0)}
            check("either picture not there (the word's drawing, his strip): it goes at once, fading (gone within 0.7 s), "
                  "never holding the page, and the show never comes up without it",
                  all(v["gone"] <= 700 and v["show"] == 0 for v in held_for.values()), json.dumps(held_for))

            # THE PAGE'S OWN DRAWING WAITS: Home's first visit draws Blooby's card, signed out, not under the splash.
            ctx, pg = browser_as(b, None, ua=IPHONE_UA, init=(STANDALONE,))
            pg.goto(BASE + "/social/")
            pg.evaluate("""() => { window.__card = []; const t0 = performance.now(); const step = () => {
                const sp = document.documentElement.classList.contains('is-splashing');
                const p = (window.SkriblInline && SkriblInline.players ? SkriblInline.players() : []).find(x => x.el && x.el.id === 'helloCard');
                window.__card.push({ t: performance.now() - t0, sp, playing: !!p && p.state().state === 'playing' });
                if (performance.now() - t0 < 8500) requestAnimationFrame(step); }; requestAnimationFrame(step); }""")
            pg.wait_for_timeout(8600)
            card = pg.evaluate("() => window.__card")
            close_ctx(ctx, pg)
            under = sum(1 for f in card if f["sp"] and f["playing"])
            later_card = any(f["playing"] for f in card if not f["sp"])
            check("the page's own drawing waits for it: Home's first visit draws Blooby's card once the splash has gone, "
                  "never under it", under == 0 and later_card, json.dumps({"under": under, "after": later_card}))

            # THE WORD UNDER THE STAGE (the owner, of 83%, 76% and 70%: "70"): its ink read off the paint below
            # Blooby's feet (his purple is the word's), its middle at 70% of the splash, all of it below the light's
            # pool.
            pool = [float(v) for v in next(f["light"] for f in reversed(shown) if f["show"] > 0.99).split("|")[1].split(",")]
            pool_foot = pool[1] + pool[3]
            B, pxs = hx(brand), im.load()
            rows = [y for y in range(int(jump_foot) + 1, H)
                    if sum(1 for x in range(0, W, 2) if sum(abs(a - c) for a, c in zip(pxs[x, y], B)) < 60) >= 3]
            word_mid = (rows[0] + rows[-1]) / 2 if rows else None
            check("the word under the stage (the owner's 70): its ink's middle at 70% of the splash, give or take 2%, and "
                  "all of it below the light's pool",
                  bool(rows) and abs(word_mid / H - 0.70) <= 0.02 and rows[0] > pool_foot,
                  json.dumps({"word": [rows[0], rows[-1]] if rows else None, "middle": round(word_mid / H * 100, 1) if rows else None,
                              "pool_foot": round(pool_foot), "his_feet": round(jump_foot)}))

            # THE WORD AND THE PERIOD, READ OFF THE PAINT, against the ground beside them at the word's own height: a big
            # word in the site's purple, 3:1 and more (the bar for large text), its period the same.
            beside = im.getpixel((8, round(word_mid if rows else H * 0.70)))
            check("the word and its period read off the paint against the ground beside them: the word (the site's purple, "
                  "a large word) 3:1 and more, the period 3:1 and more",
                  ratio(hx(brand), beside) >= 3.0 and ratio(hx(blush), beside) >= 3.0,
                  json.dumps({"ground": beside, "word": ratio(hx(brand), beside), "period": ratio(hx(blush), beside)}))
        except Exception as exc:  # noqa: BLE001
            stopped(8, exc)

    # ------------------------------------------------------------------ 9
    if part(9, "the app's top edge: the page's own ground, so iOS 26 lays no glass over it"):
        try:
            mira = member(b, "mira", "Mira Lopez")
            # Something under the top to cover: a tall red block at the head of the page, scrolled up past the top.
            UNDER = """() => { const d = document.createElement('div'); d.style.cssText = 'height:1600px;background:#ff0000';
              const m = document.querySelector('main') || document.body; m.insertBefore(d, m.firstChild); window.scrollTo(0, 300); }"""
            def top_rows(pg):
                im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
                W = im.width
                rows = [{im.getpixel((x, y)) for x in range(0, W, 7)} for y in range(0, 12)]
                return rows
            hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
            app_rows, tab_rows = {}, {}
            for scheme in ("light", "dark"):
                for path in ("/social/", "/social/explore"):
                    ctx, pg = browser_as(b, mira, scheme=scheme, ua=IPHONE_UA, init=(STANDALONE, SPLASHED))
                    go(pg, path)
                    ground = pg.evaluate("() => getComputedStyle(document.body).getPropertyValue('--page').trim()")
                    pg.evaluate(UNDER)
                    pg.wait_for_timeout(200)
                    rows = top_rows(pg)
                    app_rows[f"{scheme} {path}"] = {"ground": ground, "edge": [sorted(r) for r in rows[:6]],
                                                    "below": sorted(rows[8])[:3]}
                    close_ctx(ctx, pg)
                ctx, pg = browser_as(b, mira, scheme=scheme, ua=IPHONE_UA)
                go(pg, "/social/")
                pg.evaluate(UNDER)
                pg.wait_for_timeout(200)
                tab_rows[scheme] = [sorted(r)[:2] for r in top_rows(pg)[:6]]
                close_ctx(ctx, pg)
            red = (255, 0, 0)
            check("in the app, the top edge is the page's own ground on every page (Home, the Gallery), light and dark: "
                  "its top 6px all that ground, over the page scrolled up under it, and the page itself just below",
                  all(all(r == [hx(v["ground"])] for r in v["edge"]) and red in v["below"]
                      for v in app_rows.values()),
                  json.dumps(app_rows)[:600])
            check("a browser tab never has it: the page runs up to the top edge there",
                  all(all(red in r for r in v) for v in tab_rows.values()), json.dumps(tab_rows))

            # UNDER THE SHEETS, AND OUT OF THE HEADER'S WAY: the ☰'s scrim dims it; the ☰ takes a tap at its own top.
            ctx, pg = browser_as(b, mira, scheme="light", ua=IPHONE_UA, init=(STANDALONE, SPLASHED))
            go(pg, "/social/")
            ground = hx(pg.evaluate("() => getComputedStyle(document.body).getPropertyValue('--page').trim()"))
            hit = pg.evaluate("""() => { const m = document.querySelector('[data-site-menu]'); const r = m.getBoundingClientRect();
              const at = document.elementFromPoint(r.x + r.width / 2, r.top + 1); return { top: r.top, mine: !!at && !!at.closest('[data-site-menu]') }; }""")
            open_menu(pg)
            dim = Image.open(io.BytesIO(pg.screenshot())).convert("RGB").getpixel((201, 3))
            close_ctx(ctx, pg)
            check("...under the bar and every sheet: the ☰'s scrim dims it as it dims the page; and the header's buttons "
                  "start below it and take their taps (the ☰ at its own top edge)",
                  sum(dim) < sum(ground) - 60 and hit["top"] >= 6 and hit["mine"],
                  json.dumps({"ground": ground, "dimmed": dim, "menu": hit}))
        except Exception as exc:  # noqa: BLE001
            stopped(9, exc)

    # ------------------------------------------------------------------ 11
    # HOW IT WORKS, the site's own page and its two doors (the owner's "All
    # yes", Nov 19). The site had no door to any help: its menu's own note
    # said "No Help row until there is a Help page." What the examples say is
    # worked out HERE from the three files themselves, never copied from the
    # page: the cat's own time, the answer's own time in the draw-back's
    # file, the Flip's pages.
    if part(11, "How it works: the ☰'s first row, a tab in the rail, and the site's own page with its examples and rows"):
        try:
            mira = member(b, "mira", "Mira Lopez")
            cat_f = json.loads((ROOT / "skribl/static/help/demos/cat.json").read_text())
            back_f = json.loads((ROOT / "social/static/how/drawback.json").read_text())
            flip_f = json.loads((ROOT / "skribl/static/help/demos/flip-bounce.json").read_text())
            cat_pts, back_pts = cat_f["frames"][0]["strokes"], back_f["frames"][0]["strokes"]
            # The answer: what the file holds after the cat's points (a file
            # that is only the cat has none, and says so in its row).
            his = back_pts[len(cat_pts):] or [{"t": 0}]
            hers_s, his_s = round(cat_pts[-1]["t"] / 1000), round((his[-1]["t"] - his[0]["t"]) / 1000)
            same_cat = len(back_pts) >= len(cat_pts) and all(
                abs(a["x"] - c["x"]) < 0.01 and abs(a["y"] - c["y"]) < 0.01 and a["color"] == c["color"] for a, c in zip(cat_pts, back_pts))
            hers_end = back_pts[min(len(cat_pts), len(back_pts)) - 1]["t"]
            check("the draw-back example is a draw-back: its file holds Skribl's cat point for point, squeezed to three"
                  " seconds as the site joins one, then an answer that starts after it; and the Flip has pages",
                  same_cat and len(back_pts) > len(cat_pts) + 50 and hers_end <= 3000
                  and his[0].get("start") is True and his[0]["t"] > hers_end
                  and back_f["canvasSize"]["cssWidth"] * 3 == back_f["canvasSize"]["cssHeight"] * 4 and len(flip_f["frames"]) > 1,
                  f"the cat's {len(cat_pts)} points first: {same_cat}, of {len(back_pts)}; hers ends at {hers_end}ms, his from"
                  f" {his[0]['t']} to {his[-1]['t']}; the Flip's pages {len(flip_f['frames'])}")

            # ---- THE DOOR ---------------------------------------------------------
            door = {}
            for key, who in (("signed in", mira), ("a visitor", None)):
                ctx, pg = browser_as(b, who)
                go(pg, "/social/")
                open_menu(pg)
                door[key] = pg.evaluate("""() => { const rows = [...document.querySelectorAll('#siteMenu .post-acts > .post-act, #siteMenu .post-acts > form > .post-act')].filter(e => e.getClientRects().length);
                  const r0 = rows[0], r = r0.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
                  return { rows: rows.map(e => e.textContent.trim()), href: r0.getAttribute('href'), h: Math.round(r.height), hs: rows.map(e => Math.round(e.getBoundingClientRect().height)),
                           mark: !!r0.querySelector('svg circle') && !!r0.querySelector('svg path'), hit: !!at && r0.contains(at),
                           bar: [...document.querySelectorAll('nav.nav > .tab')].filter(e => e.getClientRects().length).map(e => e.querySelector('.tab-name').firstChild.textContent.trim()) }; }""")
                with pg.expect_navigation(timeout=15000):
                    pg.tap("#siteMenu .post-acts > .post-act")
                pg.wait_for_function("() => document.readyState === 'complete'", timeout=15000)
                door[key]["lands"] = pg.evaluate("() => [location.pathname, document.title, !!document.querySelector('[data-site-menu]')]")
                close_ctx(ctx, pg)
            check("the ☰'s first row is How it works, with its mark, as tall as the rows under it (56px), painted, to the"
                  " site's own page; signed in above Settings, a visitor above Sign in; a phone's bar keeps its five places;"
                  " the page it opens has no ☰ of its own",
                  door["signed in"]["rows"][:2] == ["How it works", "Settings"] and door["a visitor"]["rows"][:2] == ["How it works", "Sign in"]
                  and all(d["href"] == "/social/how" and d["h"] == 56 and set(d["hs"]) == {56} and d["mark"] and d["hit"]
                          and d["lands"] == ["/social/how", "How it works · Blooby", False] for d in door.values())
                  and door["signed in"]["bar"] == ["Home", "Gallery", "Make", "Search", "You"]
                  and door["a visitor"]["bar"] == ["Home", "Gallery", "Make", "Search", "Sign in"],
                  json.dumps(door))
            RAIL = """() => { const tabs = [...document.querySelectorAll('nav.nav > .tab')].filter(e => e.getClientRects().length);
              const name = e => e.querySelector('.tab-name').firstChild.textContent.trim();
              const how = document.querySelector('nav.nav .tab-how'), r = how.getBoundingClientRect(), next = how.nextElementSibling.getBoundingClientRect();
              const at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
              return { tabs: tabs.map(name), h: Math.round(r.height), href: how.getAttribute('href'), gap: Math.round(next.top - r.bottom), hit: !!at && how.contains(at),
                       here: how.getAttribute('aria-current'), filled: !!how.querySelector('svg path[fill="currentColor"]'),
                       line: (() => { const g = how.querySelector('.tab-ic > .ring'), p = g && g.getClientRects().length && g.querySelector('.ring-pen'); if (!p) return false; const L = p.getTotalLength(), m = p.getScreenCTM(), was = [g.style.pointerEvents, p.style.pointerEvents]; g.style.pointerEvents = p.style.pointerEvents = 'visiblePainted'; let n = 0; for (const f of [0.35, 0.5, 0.65]) { const q = p.getPointAtLength(L * f); if (document.elementFromPoint(m.a * q.x + m.c * q.y + m.e, m.b * q.x + m.d * q.y + m.f) === p) n++; } g.style.pointerEvents = was[0]; p.style.pointerEvents = was[1]; return n >= 2; })(),
                       wordLine: !!how.querySelector('.tab-name .pen-line'),
                       foot: Math.round(innerHeight - document.querySelector('nav.nav > .tab:last-child').getBoundingClientRect().bottom) }; }"""
            rail = {}
            for key, who in (("signed in", mira), ("a visitor", None)):
                ctx, pg = browser_as(b, who, screen="desk")
                go(pg, "/social/")
                rail[key] = pg.evaluate(RAIL)
                # By its tab where the tab is there to press; a rail without
                # one fails its own row above, and the page is gone to anyway.
                if rail[key]["hit"]:
                    with pg.expect_navigation(timeout=15000):
                        pg.click("nav.nav .tab-how")
                    pg.wait_for_function("() => document.readyState === 'complete'", timeout=15000)
                else:
                    go(pg, "/social/how")
                # Its ring is read off the paint (verify_social 2's way), so the page is let come in first: its own
                # fade (0.28s) over, and the ring drawn (0.15s, then 0.17s).
                pg.wait_for_timeout(700)
                rail[key + ", on its page"] = pg.evaluate(RAIL)
                rail[key + ", on its page"]["at"] = pg.evaluate("() => location.pathname")
                close_ctx(ctx, pg)
            check("on a desk the rail has How it works above Settings (above Sign in for a visitor), a 52px row painted and"
                  " to the page, 8px over the next as Settings is over You, the rail's foot where it was; not lit on Home",
                  rail["signed in"]["tabs"][-3:-1] == ["How it works", "Settings"] and rail["a visitor"]["tabs"][-2:] == ["How it works", "Sign in"]
                  and all(rail[k]["h"] == 52 and rail[k]["href"] == "/social/how" and rail[k]["gap"] == 8 and rail[k]["hit"]
                          and rail[k]["here"] is None and not rail[k]["filled"] and not rail[k]["line"] and rail[k]["foot"] == 20
                          for k in ("signed in", "a visitor")),
                  json.dumps({k: rail[k] for k in ("signed in", "a visitor")}))
            check("...and on its own page its place is lit, as Home's is on Home: marked the page, its mark filled and"
                  " standing in its ring, no line under its name",
                  all(rail[k]["at"] == "/social/how" and rail[k]["here"] == "page" and rail[k]["filled"] and rail[k]["line"]
                      and not rail[k]["wordLine"]
                      for k in ("signed in, on its page", "a visitor, on its page")),
                  json.dumps({k: rail[k] for k in rail if "on its page" in k}))

            # ---- THE PAGE AND ITS EXAMPLES ---------------------------------------
            PAGE = """() => { const h = document.querySelector('.how'), pics = [...document.querySelectorAll('.how-pic')];
              const players = window.SkriblInline ? SkriblInline.players() : [];
              const probe = document.createElement('i'); probe.style.cssText = 'position:fixed;left:-99px;top:0;width:1px;height:1px;background:var(--draw-wait)';
              document.body.appendChild(probe); const wait = getComputedStyle(probe).backgroundColor; probe.remove();
              return { h1: (document.querySelector('h1') || {}).textContent, h1s: document.querySelectorAll('h1').length, sub: (document.querySelector('.page-sub') || {}).textContent, wait,
                       parts: [...h.querySelectorAll('h2')].map(e => e.textContent), over: document.documentElement.scrollWidth - innerWidth,
                       ex: pics.map(p => { const b = p.querySelector('.skribl-inline'), r = p.getBoundingClientRect(), pl = b.querySelector('.skribl-inline-play'), d = b.querySelector('.skribl-inline-dur');
                         const cv = b.querySelector('canvas'); let ink = 0;
                         if (cv && cv.width) { try { const dd = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data, p0 = [dd[0], dd[1], dd[2]];
                           for (let i = 0; i < dd.length; i += 16) if (Math.abs(dd[i] - p0[0]) + Math.abs(dd[i + 1] - p0[1]) + Math.abs(dd[i + 2] - p0[2]) > 60) ink++; } catch (e) { ink = -1; } }
                         return { in: p.classList.contains('is-in'), player: b.classList.contains('skribl-inline'), w: Math.round(r.width * 10) / 10, ratio: Math.round(r.width / r.height * 1000) / 1000,
                                  says: pl ? pl.textContent.trim() : null, playing: b.classList.contains('is-playing'), ink,
                                  // its box's ground: what the box holds as --plate-ground, what it wears, what its player's box wears, what the player says it paints on
                                  ground: [p.style.getPropertyValue('--plate-ground'), getComputedStyle(p).backgroundColor, getComputedStyle(b).backgroundColor,
                                           b._skriblInline && b._skriblInline.ground ? b._skriblInline.ground() : null],
                                  chip: !!d && d.getClientRects().length > 0, cap: [...p.parentElement.querySelectorAll('.how-cap b, .how-cap span')].map(e => e.textContent) }; }),
                       players: players.length, strip: Math.round(document.querySelector('.how-strip').getBoundingClientRect().height * 10) / 10,
                       say: !document.querySelector('[data-how-say]').hidden }; }"""
            FILES = re.compile(r".*/(cat|drawback|flip-bounce)\.json.*")

            # The three files held at the door until the page has been read
            # without them (held, never slept on: a sleep here would hold the
            # reading too).
            held = []
            ctx, pg = browser_as(b, mira)
            ctx.route(FILES, lambda route: held.append(route))
            pg.goto(BASE + "/social/how")
            pg.wait_for_function("() => !!document.querySelector('.how-pic .skribl-inline') && document.readyState === 'complete'", timeout=15000)
            pg.wait_for_timeout(600)
            before = pg.evaluate(PAGE)
            before["held"] = len(held)
            for route in held:
                route.continue_()
            pg.wait_for_function("() => document.querySelectorAll('.how-pic.is-in').length === 3", timeout=20000)
            pg.wait_for_timeout(1500)
            after = pg.evaluate(PAGE)
            # A tap on the second: it plays, and the first stops.
            pg.tap("#howEx2")
            pg.wait_for_timeout(900)
            tapped = [e["playing"] for e in pg.evaluate(PAGE)["ex"]]
            close_ctx(ctx, pg)
            check("the page: one heading, \"How it works\", \"Blooby is where people talk in drawings.\", then Watch an example,"
                  " People often ask and The drawing tools; nothing past the screen",
                  after["h1"] == "How it works" and after["h1s"] == 1 and after["sub"] == "Blooby is where people talk in drawings."
                  and after["parts"] == ["Watch an example", "People often ask", "The drawing tools"] and after["over"] <= 0,
                  json.dumps({k: after[k] for k in ("h1", "h1s", "sub", "parts", "over")}))
            caps = [["A drawing", "It draws itself, the way it was made"], ["A draw-back", "Theirs, then yours on top"], ["A Flip", "Pages that move"]]
            check("the examples: three of Skribl's in-post player, 168px wide on a phone and their drawings' 4 to 3 BEFORE the"
                  " drawings come, so nothing moves when they do (the strip as tall before as after); each then a drawing on"
                  " its canvas, with what it is and one line under it; no second time label beside the play button",
                  len(before["ex"]) == 3 and before["held"] == 3 and not any(e["in"] for e in before["ex"]) and before["strip"] == after["strip"]
                  and all(e["player"] and e["w"] == 168 and abs(e["ratio"] - 4 / 3) < 0.01 for e in before["ex"] + after["ex"])
                  and all(e["in"] and e["ink"] > 20 and not e["chip"] for e in after["ex"]) and after["players"] == 3
                  and [e["cap"] for e in after["ex"]] == caps and not after["say"],
                  json.dumps({"before": [(e["in"], e["w"], e["ratio"]) for e in before["ex"]], "strip": [before["strip"], after["strip"]],
                              "after": [(e["in"], e["ink"], e["chip"], e["cap"]) for e in after["ex"]]})[:700])
            # EACH EXAMPLE'S BOX IS ITS DRAWING'S OWN PAPER TO ITS EDGE (A of "The Drawing's Edge", the owner, Nov 21).
            # An example is a file handed to the player as it is, so the page was never told its ground and the box
            # kept the waiting lilac round the picture; the box takes it from the player now (social.js SocialGround).
            rgb = lambda h: "rgb(%d, %d, %d)" % tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))  # noqa: E731
            check("each example's box is its drawing's own paper to its edge: while its file is held, the box and its"
                  " player's wear the waiting colour and hold no ground; once the drawing has come, the box holds the ground"
                  " its player says it paints (the one colour a page may use) and both wear it, not the waiting colour",
                  len(before["ex"]) == 3 and all(e["ground"][0] == "" and e["ground"][1] == e["ground"][2] == before["wait"] for e in before["ex"])
                  and all(re.fullmatch(r"#[0-9a-f]{6}", e["ground"][0] or "") and e["ground"][0] == e["ground"][3]
                          and e["ground"][1] == e["ground"][2] == rgb(e["ground"][0]) and e["ground"][1] != after["wait"] for e in after["ex"]),
                  json.dumps({"held": [e["ground"] for e in before["ex"]], "come": [e["ground"] for e in after["ex"]], "waiting": after["wait"]}))
            want_says = [f"{hers_s} sec", f"{hers_s + his_s} sec", f"{len(flip_f['frames'])} pages"]
            check(f"each play button says what its file says: the cat's own time ({want_says[0]}), the draw-back's two hands"
                  f" together ({hers_s} and {his_s}: {want_says[1]}, not the joined drawing's nine), the Flip's pages ({want_says[2]})",
                  [(e["says"] or "").replace("drawn in ", "") for e in after["ex"]] == want_says,
                  json.dumps([e["says"] for e in after["ex"]]))
            check("the first draws itself as the page opens and the others wait; a tap on the second plays it and the first"
                  " stops: one at a time",
                  [e["playing"] for e in after["ex"]] == [True, False, False] and tapped == [False, True, False],
                  json.dumps({"as it opens": [e["playing"] for e in after["ex"]], "after a tap on the second": tapped}))
            ctx, pg = browser_as(b, mira, reduced=True)
            go(pg, "/social/how")
            pg.wait_for_function("() => document.querySelectorAll('.how-pic.is-in').length === 3", timeout=20000)
            pg.wait_for_timeout(1800)
            still = pg.evaluate(PAGE)
            close_ctx(ctx, pg)
            check("under Reduce Motion none plays by itself: each rests on its finished drawing",
                  [e["playing"] for e in still["ex"]] == [False, False, False] and all(e["ink"] > 20 for e in still["ex"]),
                  json.dumps([(e["playing"], e["ink"]) for e in still["ex"]]))
            # The files do not come: one line, and Try again.
            ctx, pg = browser_as(b, mira)
            ctx.route(FILES, lambda route: route.abort())
            go(pg, "/social/how", wait=1500)
            failed = pg.evaluate("""() => { const s = document.querySelector('[data-how-say]'), bt = s.querySelector('button'), r = bt.getBoundingClientRect();
              return { shown: !s.hidden, words: s.querySelector('[role=status]').textContent.trim(), button: bt.textContent.trim(), h: Math.round(r.height),
                       in: document.querySelectorAll('.how-pic.is-in').length }; }""")
            ctx.unroute(FILES)
            mended = {}
            if failed["shown"]:
                pg.tap("[data-how-again]")
                try:
                    pg.wait_for_function("() => document.querySelectorAll('.how-pic.is-in').length === 3", timeout=20000)
                except Exception:  # noqa: BLE001 -- they never came: the row's red
                    pass
                pg.wait_for_timeout(400)
                mended = pg.evaluate("() => ({ shown: !document.querySelector('[data-how-say]').hidden, in: document.querySelectorAll('.how-pic.is-in').length })")
            close_ctx(ctx, pg)
            check("when the examples' files do not come, one line says so (\"The examples didn’t load. Check your connection,"
                  " then try again.\") with Try again, 44px; Try again brings them and the line goes",
                  failed == {"shown": True, "words": "The examples didn’t load. Check your connection, then try again.",
                             "button": "Try again", "h": 44, "in": 0} and mended == {"shown": False, "in": 3},
                  json.dumps({"failed": failed, "mended": mended}))

            # ---- PEOPLE OFTEN ASK -------------------------------------------------
            ROWS11 = """() => [...document.querySelectorAll('.how-rows')].map(sec => [...sec.querySelectorAll('.how-row')].map(r => ({
              tag: r.tagName, words: [...r.querySelectorAll('.how-words b, .how-words span')].map(e => e.textContent), href: r.getAttribute('href'),
              go: !!r.querySelector('svg'), h: Math.round(r.getBoundingClientRect().height), make: r.hasAttribute('data-make') })))"""
            ctx, pg = browser_as(b, mira)
            go(pg, "/social/how")
            rows_in = pg.evaluate(ROWS11)
            # The first row, whatever it is: Post a drawing.
            pg.evaluate("() => document.querySelector('.how-rows .how-row').scrollIntoView({ block: 'center' })")
            pg.tap(".how-rows .how-row >> nth=0")
            pg.wait_for_timeout(900)
            made = pg.evaluate("() => ({ open: SocialComposer.isOpen(), at: location.pathname, focus: document.querySelector('#composeSheet .make-sheet').contains(document.activeElement),"
                               " seen: getComputedStyle(document.querySelector('#composeSheet .make-sheet')).visibility })")
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, None)
            go(pg, "/social/how")
            rows_out = pg.evaluate(ROWS11)
            note = pg.evaluate("() => { const n = document.querySelector('.how-out'), a = n && n.querySelector('a'); return n ? [n.querySelector('span').textContent.trim(),"
                               " a.getAttribute('href'), a.textContent.trim(), Math.round(a.getBoundingClientRect().height)] : null; }")
            close_ctx(ctx, pg)
            ask = [["Post a drawing", "The pencil, then Draw"], ["Answer a drawing with a drawing", "Draw back: the pen under any drawing"],
                   ["Comment with a drawing", "The speech bubble, then Draw"], ["Draw your face", "On your profile"],
                   ["Draw someone a letter", "Write, on a friend’s page: only the two of you see it"]]
            check("People often ask, signed in: five rows, the question over its answer, each 60px and more with a chevron,"
                  " each going where it is done: Post a drawing opens the composer on this page, focus in it; the"
                  " two about answering go to Home's Everyone; Draw your face to your profile; a letter to Letters",
                  [r["words"] for r in rows_in[0]] == ask and all(r["h"] >= 60 and r["go"] for r in rows_in[0])
                  and [(r["tag"], r["href"], r["make"]) for r in rows_in[0]] == [("BUTTON", None, True), ("A", "/social/?tab=everyone", False),
                                                                             ("A", "/social/?tab=everyone", False), ("A", "/social/@mira", False),
                                                                             ("A", "/social/letters", False)]
                  and made == {"open": True, "at": "/social/how", "focus": True, "seen": "visible"},
                  json.dumps({"rows": rows_in[0], "Post a drawing": made})[:700])
            check("a visitor reads the same five as plain lines, nothing to tap and no chevron, and one line under them says"
                  " why, with Sign in beside it, a 44px button",
                  [r["words"] for r in rows_out[0]] == ask and all(r["tag"] == "DIV" and not r["go"] and r["href"] is None for r in rows_out[0])
                  and note == ["You’ll need an account for these, and Blooby is by invite for now.", "/social/signin", "Sign in", 44],
                  json.dumps({"rows": [(r["tag"], r["go"]) for r in rows_out[0]], "note": note}))
            tools = [["The Pad", "Pens, colour, music and replay speed"], ["Flip", "Pages that move"]]
            check("The drawing tools: the Pad and Flip, each a link to the editor's own address asking for its help, the same"
                  " for a visitor",
                  all([r["words"] for r in rr[1]] == tools and [(r["tag"], r["href"], r["go"]) for r in rr[1]]
                      == [("A", "/skribl-pad?help=1", True), ("A", "/flip?help=1", True)] and all(r["h"] >= 60 for r in rr[1])
                      for rr in (rows_in, rows_out)), json.dumps({"signed in": rows_in[1], "a visitor": rows_out[1]})[:600])

            # ---- THE DRAWING TOOLS, OPENED -----------------------------------------
            def editor11(pg_, path, timeout=30):
                end = time.time() + timeout
                while time.time() < end:
                    fr = next((f for f in pg_.frames if urllib.parse.urlsplit(f.url or "").path == path and "compose=1" in (f.url or "")), None)
                    if fr:
                        try:
                            fr.wait_for_function("() => !!(window.__skriblBoot && (window.__skriblBoot.pad || window.__skriblBoot.flip))", timeout=1000)
                            return fr
                        except Exception:  # noqa: BLE001 -- not up yet
                            pass
                    pg_.wait_for_timeout(200)
                return None
            HOST11 = """(kind) => { const w = document.getElementById('composeSheet'), row = document.querySelector('[data-how-editor="' + kind + '"]');
              const up = [document.getElementById('composePad'), document.getElementById('composeFlip')].find(o => !o.hidden) || null, fr = up && up.querySelector('iframe');
              const mid = document.elementFromPoint(innerWidth / 2, innerHeight / 2);
              return { at: location.pathname, sheet: SocialComposer.isOpen(), sheetSeen: !w.hidden && getComputedStyle(w.querySelector('.make-sheet')).visibility === 'visible',
                       editor: up ? up.id : null, front: !!fr && mid === fr, attached: SocialComposer.attached(),
                       focus: document.activeElement === fr ? 'the editor' : document.activeElement === row ? 'the row' : document.activeElement.tagName }; }"""
            IN11 = """() => ({ at: location.pathname + location.search, help: !document.getElementById('helpDrawer').hidden && document.getElementById('helpDrawer').classList.contains('open'),
              home: !document.getElementById('helpWatch').hidden, add: document.getElementById('postBtn').textContent.replace(/\\s+/g, ' ').trim(),
              mark: (window.__mark = window.__mark || String(Math.random())) })"""
            def opened_for(who):
                """The Pad's and Flip's rows pressed by `who` (None, a visitor): what the page and the editor say."""
                out = {}
                ctx, pg = browser_as(b, who)
                go(pg, "/social/how")
                for kind, path, wrap_id in (("pad", "/skribl-pad", "composePad"), ("flip", "/flip", "composeFlip")):
                    got = out[kind] = {"wrap": wrap_id}
                    try:
                        row = f'[data-how-editor="{kind}"]'
                        pg.evaluate("(s) => document.querySelector(s).scrollIntoView({ block: 'center' })", row)
                        pg.tap(row)
                        fr = editor11(pg, path)
                        fr.wait_for_function("() => !document.getElementById('helpDrawer').hidden && document.getElementById('helpDrawer').classList.contains('open')",
                                             timeout=15000)
                        pg.wait_for_timeout(900)
                        got["up"], got["in"] = pg.evaluate(HOST11, kind), fr.evaluate(IN11)
                        fr.evaluate("() => closeHelpDrawer()")
                        pg.wait_for_timeout(600)
                        fr.click("#composeCloseBtn")
                        pg.wait_for_timeout(1300)
                        got["after"] = pg.evaluate(HOST11, kind)
                        # Asked again: the editor is there already, so it is asked at once.
                        pg.tap(row)
                        fr.wait_for_function("() => !document.getElementById('helpDrawer').hidden && document.getElementById('helpDrawer').classList.contains('open')",
                                             timeout=15000)
                        pg.wait_for_timeout(600)
                        got["again"] = fr.evaluate(IN11)
                        fr.evaluate("() => closeHelpDrawer()")
                        pg.wait_for_timeout(600)
                        fr.click("#composeCloseBtn")
                        pg.wait_for_timeout(1300)
                    except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                        got["stopped"] = str(exc).splitlines()[0][:200]
                close_ctx(ctx, pg)
                return out
            opened = opened_for(mira)

            def tool_ok(v, at):
                u, i, a, g = v.get("up") or {}, v.get("in") or {}, v.get("after") or {}, v.get("again") or {}
                return bool(u == {"at": "/social/how", "sheet": True, "sheetSeen": False, "editor": v["wrap"], "front": True, "attached": None,
                                  "focus": "the editor"}
                            and i.get("at") == at + "?compose=1" and i.get("help") and i.get("home") and i.get("add", "").startswith("Add")
                            and a == {"at": "/social/how", "sheet": False, "sheetSeen": False, "editor": None, "front": False, "attached": None,
                                      "focus": "the row"}
                            and g.get("help") and g.get("home") and g.get("mark") == i.get("mark") and not v.get("stopped"))
            check("signed in, The Pad and Flip open that editor INSIDE A POST with its own How it works showing, on its home:"
                  " you stay on the page, only the editor is seen (the sheet under it not painted) and it holds focus, its"
                  " button Add; its × is back on the page with nothing attached, focus on the row; asked again, the same"
                  " editor (no reload) shows its help again",
                  tool_ok(opened["pad"], "/skribl-pad") and tool_ok(opened["flip"], "/flip"), json.dumps(opened)[:1200])
            # CLOSED AS IT IS READ, BACK WHERE YOU WERE (the owner, Nov 23: How it works opened from this page closed
            # into the Pad, not back to the page; "Never stranded"). Closed by its × and by Escape, the editor goes
            # as its own × sends it: back on this page, nothing attached, focus on the row. Closed by what it offers
            # to try in the editor (Ask's Show me, the little book's Draw along: each calls closeHelpDrawer from
            # inside), the editor stays, and its own × is still the way back.
            closed = {}
            ctx, pg = browser_as(b, mira)
            go(pg, "/social/how")
            for kind, path, wrap_id in (("pad", "/skribl-pad", "composePad"), ("flip", "/flip", "composeFlip")):
                got = closed[kind] = {}
                try:
                    row = f'[data-how-editor="{kind}"]'
                    help_up = ("() => !document.getElementById('helpDrawer').hidden"
                               " && document.getElementById('helpDrawer').classList.contains('open')")
                    for how in ("×", "Escape", "a thing to try"):
                        pg.evaluate("(s) => document.querySelector(s).scrollIntoView({ block: 'center' })", row)
                        pg.tap(row)
                        fr = editor11(pg, path)
                        fr.wait_for_function(help_up, timeout=15000)
                        pg.wait_for_timeout(700)
                        if how == "×":
                            fr.click("#helpClose")
                        elif how == "Escape":
                            fr.press("#helpClose", "Escape")   # a key in the drawer, where its focus is
                        else:
                            fr.evaluate("() => closeHelpDrawer()")
                        pg.wait_for_timeout(1500)
                        got[how] = pg.evaluate(HOST11, kind)
                        if how == "a thing to try":
                            fr.click("#composeCloseBtn")
                            pg.wait_for_timeout(1300)
                            got["then ×"] = pg.evaluate(HOST11, kind)
                except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                    got["stopped"] = str(exc).splitlines()[0][:200]
            close_ctx(ctx, pg)
            BACK11 = {"at": "/social/how", "sheet": False, "sheetSeen": False, "editor": None, "front": False, "attached": None,
                      "focus": "the row"}
            check("...and How it works, closed as it is read (its ×, Escape), takes the editor away with it: back on this"
                  " page, nothing attached, focus on the row; closed by something it offers to try, the editor stays, its"
                  " own × still the way back (Pad and Flip)",
                  all(not v.get("stopped") and v.get("×") == BACK11 and v.get("Escape") == BACK11
                      and (v.get("a thing to try") or {}).get("editor") == w and (v.get("a thing to try") or {}).get("front")
                      and v.get("then ×") == BACK11
                      for v, w in ((closed["pad"], "composePad"), (closed["flip"], "composeFlip"))),
                  json.dumps(closed)[:1400])
            # A VISITOR'S ROWS: since Dec 9 a visitor's Make is the member's (the cohesion review's third decision),
            # so their rows open the editor over the page as a member's do. Until then a visitor's only Pad was the
            # editor's own page, as Make's two doors were, and the rows went there.
            visited = opened_for(None)
            check("a visitor's rows do as a member's: the editor inside a post over the page, its own How it works showing,"
                  " only the editor seen; its × back on the page with nothing attached; asked again, the same editor (a"
                  " visitor's Make is the member's since Dec 9)",
                  tool_ok(visited["pad"], "/skribl-pad") and tool_ok(visited["flip"], "/flip"), json.dumps(visited)[:1200])

            # ---- EVERY WORD, EVERY ROW ---------------------------------------------
            words = {}
            for who, tag in ((mira, "signed in"), (None, "a visitor")):
                for screen in ("phone", "desk"):
                    for scheme in ("light", "dark"):
                        ctx, pg = browser_as(b, who, screen=screen, scheme=scheme, reduced=True)
                        go(pg, "/social/how")
                        pg.wait_for_function("() => document.querySelectorAll('.how-pic.is-in').length === 3", timeout=20000)
                        pg.wait_for_timeout(500)
                        top = pg.evaluate(READ, ".how")
                        pg.evaluate("() => window.scrollTo(0, document.documentElement.scrollHeight)")
                        pg.wait_for_timeout(350)
                        foot = pg.evaluate(READ, ".how")
                        words[f"{tag}, {screen}, {scheme}"] = {"read": top["read"] + foot["read"], "low": top["low"] + foot["low"],
                                                             "small": top["small"] + foot["small"], "lowest": min(top["lowest"], foot["lowest"])}
                        close_ctx(ctx, pg)
            print("      measured:", json.dumps({k: v["lowest"] for k, v in words.items()}))
            check("every word of the page at 4.5:1 and more on its ground (the head, the parts' lines, what each example is,"
                  " the rows' two lines, a visitor's note and its link), every link and button 44px and more: signed in and"
                  " a visitor, a phone and a desk, light and dark",
                  len(words) == 8 and all(v["read"] >= 20 and not v["low"] and not v["small"] for v in words.values()),
                  json.dumps({k: (v["read"], v["lowest"], v["low"][:2], v["small"][:2]) for k, v in words.items()})[:900])
        except Exception as exc:  # noqa: BLE001
            stopped(11, exc)

    # ------------------------------------------------------------------ 12
    # THE BAR STAYS AT THE SCREEN'S FOOT (the owner, Nov 21). The phone's
    # fault cannot be made here, so it is stood in for before the page's own
    # scripts run: a visual viewport that can be left SHORT of the window by
    # so many pixels or OFFSET in it, at a scale, and that can be told to come
    # right the moment the page scrolls (as the report says an iPhone does).
    # Every scroll the page asks for is written down with where it was asked
    # from. Not a phone: what these rows hold is what the page does.
    if part(12, "the bar stays at the screen's foot: a phone left thinking its keyboard is up is asked to measure again"):
        try:
            mira = member(b, "mira", "Mira Lopez")
            STUCK = """(() => { const t = new EventTarget(); let short = 0, off = 0, scale = 1, heals = false;
              const vv = { get width() { return innerWidth; }, get height() { return innerHeight - short; }, get offsetTop() { return off; },
                get offsetLeft() { return 0; }, get scale() { return scale; },
                addEventListener: (...a) => t.addEventListener(...a), removeEventListener: (...a) => t.removeEventListener(...a) };
              Object.defineProperty(window, 'visualViewport', { configurable: true, get: () => vv });
              window.__asked = [];
              const by = window.scrollBy.bind(window);
              window.scrollBy = function (x, y) { const dy = x && typeof x === 'object' ? x.top : y;
                window.__asked.push({ dy, at: Math.round(performance.now()), from: Math.round(scrollY) });
                if (heals) { short = 0; off = 0; } return by(x, y); };
              window.__vv = (o) => { if ('short' in o) short = o.short; if ('off' in o) off = o.off; if ('scale' in o) scale = o.scale;
                if ('heals' in o) heals = o.heals; t.dispatchEvent(new Event('resize')); }; })();"""
            # A page tall enough to scroll, whatever is in the feed, at a place down the page.
            TALL = """(y) => { const d = document.createElement('div'); d.style.cssText = 'height:2400px';
              (document.querySelector('main') || document.body).appendChild(d); window.scrollTo(0, y); }"""
            ASKED = "() => ({ asked: window.__asked.map(a => a.dy), at: window.__asked.map(a => a.at), from: window.__asked.map(a => a.from), y: Math.round(scrollY) })"
            FINGER = """(down) => { const t = new Touch({ identifier: 3, target: document.body, clientX: 200, clientY: 400 });
              document.body.dispatchEvent(new TouchEvent(down ? 'touchstart' : 'touchend', { touches: down ? [t] : [], targetTouches: down ? [t] : [],
                changedTouches: [t], bubbles: true, cancelable: true, view: window })); }"""
            REST = 900          # longer than three askings take (each waits 150 ms of rest, then 50 ms to come back)

            # IN A BROWSER TAB (Nov 27): in the Home Screen app the page never scrolls now (section 16, its frame),
            # so there is no page for the fault to make the bar ride, and nothing to ask; the asking stays for a tab.
            # The keyboard put away before the page changes is the app's (app=True).
            def phone(path="/social/", y=300, init=(), who=mira, app=False):
                ctx, pg = browser_as(b, who, ua=IPHONE_UA, init=((STANDALONE, SPLASHED) if app else (SPLASHED,)) + (STUCK,) + tuple(init))
                go(pg, path)
                if y is not None:
                    pg.evaluate(TALL, y)
                pg.wait_for_timeout(500)
                return ctx, pg

            def pairs(a):
                """The askings as (step, back) pairs, and whether every back came 30 to 400 ms after its step."""
                d, at = a["asked"], a["at"]
                two = [(d[i], d[i + 1]) for i in range(0, len(d) - 1, 2)]
                timely = all(30 <= at[i + 1] - at[i] <= 400 for i in range(0, len(d) - 1, 2))
                return two, timely and len(d) % 2 == 0

            # HEALTHY: nothing, whatever the page does.
            ctx, pg = phone()
            coarse = pg.evaluate("() => matchMedia('(pointer: coarse)').matches")
            pg.evaluate("() => window.scrollTo(0, 700)")
            pg.wait_for_timeout(400)
            pg.evaluate("() => { window.scrollTo(0, 300); document.querySelector('nav.nav a.tab').focus(); document.activeElement.blur(); }")
            pg.wait_for_timeout(REST)
            well = pg.evaluate(ASKED)
            check("on a healthy phone the page asks for no scroll of its own: scrolled, come to rest, focus moved and gone "
                  "(this phone is a touch phone: the rows below are read on a pointer that is a finger)",
                  coarse and well["asked"] == [] and well["y"] == 300, json.dumps({"coarse": coarse, **well}))

            # STUCK, AND NOT CURED: three askings, each a pixel and back, ending where it was; then left alone.
            pg.evaluate("() => window.__vv({ short: 336 })")
            pg.wait_for_timeout(REST + 400)
            stuck = pg.evaluate(ASKED)
            two, timely = pairs(stuck)
            check("left thinking its keyboard is up (the visual viewport 336px short of the window, nothing being typed), "
                  "the page asks the phone to measure again: one pixel of scroll and back, from where it was, ending where it was",
                  len(two) >= 1 and all(t == (-1, 1) for t in two) and timely and stuck["y"] == 300
                  and all(f in (299, 300) for f in stuck["from"]), json.dumps(stuck))
            pg.evaluate("() => window.scrollTo(0, 420)")
            pg.wait_for_timeout(REST)
            pg.evaluate("() => window.scrollTo(0, 300)")
            pg.wait_for_timeout(REST)
            left = pg.evaluate(ASKED)
            check("...three times at the most for one stuck spell: a phone this does not cure is left alone, "
                  "however the page is scrolled after",
                  len(two) == 3 and left["asked"] == stuck["asked"], json.dumps({"first": stuck["asked"], "after": left["asked"]}))
            lost = pg.evaluate("""() => { let n = 0; document.addEventListener('focusout', () => n++, { once: true });
              const a = document.querySelector('nav.nav a.tab'); a.focus({ preventScroll: true }); a.blur(); return n; }""")
            pg.wait_for_timeout(REST + 400)
            again = pg.evaluate(ASKED)
            check("...and something losing focus is a new spell (a keyboard has just gone): asked again, three times at the most",
                  lost == 1 and len(again["asked"]) == 12 and again["y"] == 300, json.dumps({"lost focus": lost, "asked": again["asked"]}))
            # STUCK DIFFERENTLY is a new spell too: short by another amount (as it is from one place in the page to the
            # next), asked again, three times at the most; and the same amount again is nothing new.
            pg.evaluate("() => window.__vv({ short: 300 })")
            pg.wait_for_timeout(REST + 400)
            shifted = pg.evaluate(ASKED)
            pg.evaluate("() => window.__vv({ short: 300 })")
            pg.wait_for_timeout(REST)
            same = pg.evaluate(ASKED)
            check("...and stuck differently is a new spell (short by another amount: the report that this works asks once for "
                  "each shift): asked again, three times at the most; the same amount said again is nothing new",
                  len(shifted["asked"]) == 18 and same["asked"] == shifted["asked"] and same["y"] == 300,
                  json.dumps({"after the shift": len(shifted["asked"]), "said again": len(same["asked"]), "y": same["y"]}))
            close_ctx(ctx, pg)

            # CURED BY THE FIRST: one asking; and every later time it sticks, asked again (four times here, one more
            # than a spell's three: a phone that has come right starts a new count).
            ctx, pg = phone()
            pg.evaluate("() => window.__vv({ short: 336, heals: true })")
            pg.wait_for_timeout(REST)
            once = pg.evaluate(ASKED)
            for short in (240, 336, 120):
                pg.evaluate("(px) => window.__vv({ short: px, heals: true })", short)
                pg.wait_for_timeout(REST)
            four = pg.evaluate(ASKED)
            check("a phone that comes right at the first is asked once (and the pixel is given back); "
                  "each later time it sticks, once again: four times, four askings",
                  once["asked"] == [-1, 1] and four["asked"] == [-1, 1] * 4 and four["y"] == 300,
                  json.dumps({"once": once["asked"], "four times": four["asked"], "y": four["y"]}))

            # ONLY ONCE THE PAGE HAS RESTED: stuck while the page is still gliding (a scroll every 60 ms), nothing is
            # asked until the glide is over.
            pg.evaluate("() => { window.__asked.length = 0; window.__vv({ short: 0, heals: false }); }")
            pg.wait_for_timeout(300)
            glide = pg.evaluate("""() => new Promise(res => { let i = 0; window.__vv({ short: 336, heals: true });
              const id = setInterval(() => { window.scrollTo(0, 300 + (++i) * 3); window.__last = performance.now();
                if (i >= 12) { clearInterval(id); setTimeout(() => res({ last: Math.round(window.__last), asked: window.__asked.map(a => a.at),
                  y: Math.round(scrollY) }), 700); } }, 60); })""")
            check("...and only once the page has rested a moment: stuck while it is still gliding, nothing is asked until "
                  "the glide is over (a scroll from the page would stop it)",
                  len(glide["asked"]) == 2 and glide["asked"][0] - glide["last"] >= 100 and glide["y"] == 336,
                  json.dumps(glide))
            close_ctx(ctx, pg)

            # OFFSET IN THE WINDOW, its height whole: stuck too. AT THE PAGE'S TOP the pixel is the other way.
            ctx, pg = phone(y=0)
            pg.evaluate("() => window.__vv({ off: 120, heals: true })")
            pg.wait_for_timeout(REST)
            off = pg.evaluate(ASKED)
            check("offset in the window with its height whole is stuck too; and at the page's top the pixel is down and back up, "
                  "ending at the top",
                  off["asked"] == [1, -1] and off["y"] == 0 and off["from"][0] == 0, json.dumps(off))
            close_ctx(ctx, pg)

            # NEVER WHILE WORDS ARE TYPED: the Gallery's search box has the keyboard, really.
            ctx, pg = phone("/social/explore")
            pg.evaluate("() => { document.querySelector('[data-gal-q]').focus({ preventScroll: true }); window.__vv({ short: 336 }); }")
            pg.wait_for_timeout(REST)
            typed = pg.evaluate("() => ({ asked: window.__asked.map(a => a.dy), on: document.activeElement.getAttribute('aria-label') })")
            pg.evaluate("() => { window.__vv({ short: 0 }); document.activeElement.blur(); }")
            pg.wait_for_timeout(REST)
            gone = pg.evaluate(ASKED)
            pg.evaluate("() => { document.querySelector('[data-gal-q]').focus({ preventScroll: true }); window.__vv({ short: 336 }); }")
            pg.wait_for_timeout(400)
            pg.evaluate("() => document.activeElement.blur()")          # the keyboard goes, and the phone stays short
            pg.wait_for_timeout(REST + 400)
            after = pg.evaluate(ASKED)
            check("never while words are being typed (the search box has focus and the keyboard is really there: the same numbers, "
                  "no scroll asked); a keyboard that goes as it should asks nothing either",
                  typed["on"] == "Search people and drawings" and typed["asked"] == [] and gone["asked"] == [],
                  json.dumps({"typing": typed, "gone": gone["asked"]}))
            check("...and when the words lose focus and the phone stays short, that is the fault: asked then",
                  len(after["asked"]) == 6 and set(after["asked"]) == {-1, 1}, json.dumps(after["asked"]))
            close_ctx(ctx, pg)

            # NEVER WITH THE PAGE PINCHED LARGER; NEVER WITH A FINGER DOWN (and then, once it lifts).
            ctx, pg = phone()
            pg.evaluate("() => window.__vv({ short: 336, scale: 1.6 })")
            pg.wait_for_timeout(REST)
            zoomed = pg.evaluate(ASKED)
            pg.evaluate("() => window.__vv({ short: 0, scale: 1 })")
            pg.wait_for_timeout(300)
            pg.evaluate(FINGER, True)
            pg.evaluate("() => window.__vv({ short: 336 })")
            pg.wait_for_timeout(REST)
            held = pg.evaluate(ASKED)
            pg.evaluate(FINGER, False)
            pg.wait_for_timeout(REST + 400)
            lifted = pg.evaluate(ASKED)
            check("never with the page pinched larger (a zoomed page is shorter honestly), and never with a finger down "
                  "(a scroll from the page would take the page from under it)",
                  zoomed["asked"] == [] and held["asked"] == [], json.dumps({"zoomed": zoomed["asked"], "held": held["asked"]}))
            check("...once the finger lifts and the page has rested, it is asked", len(lifted["asked"]) == 6, json.dumps(lifted["asked"]))
            close_ctx(ctx, pg)

            # NEVER ON A DESK (a mouse's pointer); NEVER ON A PAGE THAT CANNOT SCROLL.
            ctx, pg = browser_as(b, mira, screen="desk", init=(STUCK,))
            go(pg, "/social/")
            pg.evaluate(TALL, 300)
            pg.wait_for_timeout(400)
            fine = pg.evaluate("() => !matchMedia('(pointer: coarse)').matches")
            pg.evaluate("() => window.__vv({ short: 336 })")
            pg.wait_for_timeout(REST)
            desk = pg.evaluate(ASKED)
            close_ctx(ctx, pg)
            ctx, pg = phone("/social/you/edit", y=None)
            fits = pg.evaluate("() => document.scrollingElement.scrollHeight <= innerHeight + 1")
            pg.evaluate("() => window.__vv({ short: 336 })")
            pg.wait_for_timeout(REST)
            short_page = pg.evaluate(ASKED)
            close_ctx(ctx, pg)
            check("never on a desk (a mouse's pointer: a scrollbar makes the same numbers honestly), and never on a page that "
                  "cannot scroll (Edit profile on this phone: nothing can ride there)",
                  fine and desk["asked"] == [] and fits and short_page["asked"] == [],
                  json.dumps({"desk": desk["asked"], "fine": fine, "a page that fits": short_page["asked"], "fits": fits}))

            # IN THE APP'S FRAME NOTHING IS ASKED (section 16): the window never scrolls there, so what is pinned has no
            # page to ride, and a phone left short is not asked to scroll a page that cannot.
            ctx, pg = phone(y=None, app=True)
            pg.evaluate("""() => { const d = document.createElement('div'); d.style.cssText = 'height:2400px';
              (document.querySelector('main') || document.body).appendChild(d); document.body.scrollTop = 300; }""")
            pg.wait_for_timeout(400)
            pg.evaluate("() => window.__vv({ short: 336 })")
            pg.wait_for_timeout(REST + 400)
            framed = pg.evaluate("""() => ({ asked: window.__asked.map(a => a.dy), frame: !!(window.SocialScroll && window.SocialScroll.frame),
              body: Math.round(document.body.scrollTop), win: Math.round(scrollY) })""")
            close_ctx(ctx, pg)
            check("in the Home Screen app's frame nothing is asked (section 16: the window never scrolls there, so what is pinned "
                  "has no page to ride): left short, the frame where it was and the window at its top",
                  framed["frame"] and framed["asked"] == [] and framed["body"] == 300 and framed["win"] == 0, json.dumps(framed))

            # THE KEYBOARD IS PUT AWAY BEFORE THE APP CHANGES PAGE.
            # What happened, in order, kept where the next page can read it.
            ORDER = """(() => { if (window.top !== window) return;      // the page's own, not a frame's inside it
              const say = (w) => { try { const l = JSON.parse(sessionStorage.getItem('__order') || '[]'); l.push(w);
                sessionStorage.setItem('__order', JSON.stringify(l)); } catch (e) {} };
              window.__say = say;
              addEventListener('submit', () => say('submit'), true);
              addEventListener('pagehide', () => say('pagehide'), true);
              addEventListener('blur', (e) => { if (e.target && e.target.matches && e.target.matches('input, textarea')) say('blur ' + (e.target.id || e.target.name)); }, true); })();"""
            # 1. Post: the words lose the keyboard at the press, while the post is still on its way (the answer is
            # held back here until that has been read). PRESSED AS AN IPHONE PRESSES A BUTTON: Safari there does
            # not give a tapped button the focus, so the words keep it unless the page takes it; Chromium's own
            # click would move the focus by itself and this row would hold nothing.
            ctx, pg = phone(y=None, init=(ORDER,), app=True)
            held = []
            pg.route("**/social/posts", lambda r: held.append(r))
            new_url = pg.evaluate("() => document.getElementById('composeSheet').getAttribute('data-post-new')")
            pg.click("nav.nav [data-make]")
            pg.wait_for_function("() => document.getElementById('composeSheet').classList.contains('is-open')", timeout=5000)
            pg.wait_for_timeout(450)
            pg.click("[data-compose-words]")
            pg.keyboard.type("the bar stays down")
            before = pg.evaluate("() => document.activeElement.id")
            pg.evaluate("() => document.querySelector('[data-compose-post]').click()")
            pg.wait_for_timeout(300)
            mid = pg.evaluate("""() => ({ on: document.activeElement.id || document.activeElement.tagName, open: document.getElementById('composeSheet').classList.contains('is-open'),
                busy: document.querySelector('[data-compose-post]').getAttribute('aria-busy'), here: location.pathname,
                words: document.querySelector('[data-compose-words]').value })""")
            waiting = len(held)
            for r in held:
                r.continue_()
            try:
                pg.wait_for_url(re.compile(r"/social/p/"), timeout=15000)
            except PWTimeout:
                pass
            pg.wait_for_timeout(300)
            posted = pg.evaluate("() => ({ here: location.pathname, order: JSON.parse(sessionStorage.getItem('__order') || '[]') })")
            check("Post puts the keyboard away as it is pressed: the words had it, and while the post is still on its way "
                  "(held back: the sheet open with its words, Post busy, the page not yet changed) they have lost it; and the post goes",
                  new_url.endswith("/social/posts") and before == "composeWords" and waiting == 1 and mid["on"] != "composeWords"
                  and mid["open"] and mid["busy"] == "true" and mid["here"] == "/social/" and mid["words"] == "the bar stays down"
                  and posted["here"].startswith("/social/p/") and posted["order"][:1] == ["blur composeWords"],
                  json.dumps({"url": new_url, "before": before, "held": waiting, "mid": mid, "after": posted}))
            close_ctx(ctx, pg)

            # 2. A form that really goes (Edit profile's Save): put away as it goes, before the page does.
            ctx, pg = phone("/social/you/edit", y=None, init=(ORDER,), app=True)
            pg.click("#editName")
            pg.keyboard.type("!")
            pg.keyboard.press("Backspace")
            with pg.expect_navigation(timeout=15000):
                pg.keyboard.press("Enter")
            pg.wait_for_timeout(300)
            saved = pg.evaluate("() => JSON.parse(sessionStorage.getItem('__order') || '[]')")
            check("a form that really goes puts it away as it goes (Edit profile's Save, by the keyboard's own Go): "
                  "the name loses focus at the submit, before the page goes",
                  saved[:3] == ["submit", "blur editName", "pagehide"], json.dumps(saved))
            close_ctx(ctx, pg)

            # 3. A search that stays on its page keeps its keyboard; and a page left with a field in hand lets it go as it goes.
            ctx, pg = phone("/social/explore", y=None, init=(ORDER,), app=True)
            pg.click("[data-gal-q]")
            pg.keyboard.type("ca")
            pg.keyboard.press("Enter")
            pg.wait_for_timeout(600)
            kept = pg.evaluate("() => ({ on: document.activeElement.getAttribute('aria-label'), order: JSON.parse(sessionStorage.getItem('__order') || '[]'), here: location.pathname })")
            pg.evaluate("() => { sessionStorage.setItem('__order', '[]'); document.querySelector('[data-gal-q]').focus({ preventScroll: true }); }")
            with pg.expect_navigation(timeout=15000):
                pg.evaluate("() => { window.location.assign(document.querySelector('nav.nav a.tab').href); }")
            pg.wait_for_timeout(300)
            leaving = pg.evaluate("() => JSON.parse(sessionStorage.getItem('__order') || '[]')")
            check("a search that stays on its page keeps its keyboard (the Gallery's: its submit is its own, nothing loses focus)",
                  kept["on"] == "Search people and drawings" and kept["order"] == ["submit"] and kept["here"] == "/social/explore",
                  json.dumps(kept))
            check("...and a page left with a field still in hand lets the keyboard go as it goes",
                  leaving == ["pagehide", "blur q"], json.dumps(leaving))
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(12, exc)

    # ------------------------------------------------------------------ 13
    if part(13, "a held finger selects no control: the bars, a post's actions, every button; words and fields still select"):
        try:
            # THE OWNER'S IPHONE, NOV 22: a finger held by Make brought up the
            # text-selection handles (a phone's bar keeps its names in a
            # pixel, and the held finger found one). THE MECHANISM, NOT THE
            # WORD: the selection a word ends up with, its own user-select or,
            # where that is auto, the nearest ancestor's that is not (as a
            # phone applies it). Home on a phone and a desk, with a post of
            # words on it, then Make's composer open: the top bar, the bar, a
            # post's row of actions and every button, switch and tab, and
            # every word in one, none; a post's words still select, and every
            # field. Chromium does not compute -webkit-touch-callout, so the
            # rule is read from the stylesheet for it (verify_a11y 11f holds
            # the editors, the player and Skribl's own pages).
            HELD = """() => {
              const CONTROLS = '.top, .nav, .post-row, button, [role="button"], [role="switch"], [role="tab"]';
              const own = (e) => { const s = getComputedStyle(e); return s.userSelect || s.webkitUserSelect || 'auto'; };
              const eff = (e) => { for (let a = e; a && a.nodeType === 1; a = a.parentElement) { const v = own(a); if (v !== 'auto') return v; } return 'text'; };
              const name = (e) => e.id ? '#' + e.id : e.tagName.toLowerCase() + (e.classList.length ? '.' + [...e.classList].slice(0, 2).join('.') : '');
              const shown = (e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'; };
              const out = { controls: 0, words: 0, names: 0, read: 0, fields: 0, odd: [] };
              for (const e of document.querySelectorAll(CONTROLS)) { if (!shown(e)) continue; out.controls++;
                if (eff(e) !== 'none') out.odd.push('control ' + name(e)); }
              const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
              for (let n = tw.nextNode(); n; n = tw.nextNode()) { const p = n.parentElement;
                if (!n.textContent.trim() || !p || !p.closest(CONTROLS) || p.closest('input, textarea, [contenteditable="true"]') || !shown(p)) continue;
                out.words++; if (p.closest('.nav .tab-name')) out.names++;
                if (eff(p) !== 'none') out.odd.push('word ' + name(p) + ' "' + n.textContent.trim().slice(0, 16) + '"'); }
              for (const e of document.querySelectorAll('.post-words')) { if (!shown(e)) continue; out.read++;
                if (eff(e) === 'none') out.odd.push('a post\\'s words ' + name(e)); }
              for (const e of document.querySelectorAll('input[type="text"], input[type="search"], input:not([type]), textarea')) { if (!shown(e)) continue;
                out.fields++; if (eff(e) === 'none') out.odd.push('field ' + name(e)); }
              return out; }"""
            mira = member(b, "mira", "Mira Lopez")
            ctx, pg = browser_as(b, mira, ua=IPHONE_UA, init=(STANDALONE, SPLASHED))
            go(pg, "/social/")
            said = pg.evaluate("""async () => { const t = document.querySelector('meta[name="social-csrf"]').content;
              const r = await fetch('/social/posts', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': t },
                body: JSON.stringify({ words: 'Words to hold and copy' }) }); return r.status; }""")
            go(pg, "/social/", wait=900)
            home = pg.evaluate(HELD)
            pg.click("nav.nav .tab-make")
            pg.wait_for_timeout(900)
            making = pg.evaluate(HELD)
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, mira, screen="desk")
            go(pg, "/social/", wait=900)
            desk = pg.evaluate(HELD)
            close_ctx(ctx, pg)
            got = {"phone": home, "phone, Make open": making, "desk": desk}
            check("a held finger selects no control: on Home on a phone and a desk, and with Make's composer open, the top bar,"
                  " the bar (its names a phone keeps in a pixel among them), a post's row of actions and every button, switch"
                  " and tab, and every word in one, take no selection (the owner's iPhone: held by Make, the handles came up)",
                  said in (200, 201) and all(g["controls"] >= 6 and g["words"] >= 3 for g in got.values()) and home["names"] >= 3
                  and not any(o for g in got.values() for o in g["odd"] if not o.startswith(("a post", "field"))),
                  json.dumps({k: {kk: v for kk, v in g.items()} for k, g in got.items()})[:1500] + f"; posted {said}")
            check("...and a post's words still select, and every field does (Make's words among them)",
                  home["read"] >= 1 and desk["read"] >= 1 and making["fields"] >= 1
                  and not any(o for g in got.values() for o in g["odd"] if o.startswith(("a post", "field"))),
                  json.dumps({k: {"read": g["read"], "fields": g["fields"], "odd": [o for o in g["odd"] if o.startswith(("a post", "field"))]}
                              for k, g in got.items()}))
            # ...and the press-and-hold callout, from the stylesheet.
            css = re.sub(r"/\*.*?\*/", "", (ROOT / "social" / "static" / "social.css").read_text(encoding="utf-8"), flags=re.S)
            rules = [m.group(2) for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css)
                     if re.search(r"(^|[\s,])\.nav(\s*,|\s*$)", m.group(1).strip()) and re.search(r"(?<!-)user-select:\s*none", m.group(2))]
            check("...and the rule that takes the bar's selection takes the press-and-hold callout too (read from the stylesheet:"
                  " Chromium does not compute it)",
                  bool(rules) and all(re.search(r"-webkit-touch-callout:\s*none", r) for r in rules), json.dumps(rules)[:400])
        except Exception as exc:  # noqa: BLE001
            stopped(13, exc)

    # ------------------------------------------------------------------ 14
    if part(14, "a press that shows: a button dips to 94% and a tenth darker while held, gliding there; under Reduce"
                " Motion it only dims; a button's own fade kept; a pointer brightens the purple Post on a desk"):
        try:
            # THE OWNER'S "All yes", Nov 22, to Four Looks' 4, A (the Pad's own press). Held with the browser's own
            # :active (DevTools' forced state, as the mock held it), each kind of Blooby's button read as the page
            # computes it: its scale and filter at rest and held, and held under Reduce Motion; its transition
            # listing the glide while keeping its own (a count's colour, Follow's fill); the tap flash off; and the
            # glide read on every frame (the scale passes through values between 1 and 0.94: never a jump).
            def force(pg_, cdp_, sel, states):
                root = cdp_.send("DOM.getDocument", {"depth": 0})["root"]["nodeId"]
                nid = cdp_.send("DOM.querySelector", {"nodeId": root, "selector": sel})["nodeId"]
                cdp_.send("CSS.enable")
                cdp_.send("CSS.forcePseudoState", {"nodeId": nid, "forcedPseudoClasses": list(states)})

            READ14 = """(sel) => { const e = document.querySelector(sel); if (!e) return null; const c = getComputedStyle(e);
              return { scale: c.scale, filter: c.filter, trans: c.transitionProperty, flash: c.webkitTapHighlightColor }; }"""
            GLIDE14 = """(sel) => { const e = document.querySelector(sel); window.__p14 = []; if (!e) return; const t0 = performance.now();
              (function f() { window.__p14.push(getComputedStyle(e).scale); if (performance.now() - t0 < 600) requestAnimationFrame(f); })(); }"""
            SETTLE14 = """async () => { const t0 = performance.now(); let last = performance.now(), calm = 0;
              while (calm < 5 && performance.now() - t0 < 3000) {
                const now = await new Promise(r => requestAnimationFrame(r));
                calm = now - last < 25 ? calm + 1 : 0; last = now; } }"""
            KINDS = {"Make, in the bar": "nav.nav .tab-make", "the heart": ".post-row .lk-heart", "a repost": ".post-row .rp-btn",
                     "a post's comments": ".post-row .post-count:not(.db-pen)", "the bell": "header.top .top-bell"}
            pia = member(b, "pia", "Pia Strand")
            vik = member(b, "vik", "Vik Moss")
            held, still, glide = {}, {}, {}
            for reduced in (False, True):
                ctx, pg = browser_as(b, pia, reduced=reduced)
                cdp = ctx.new_cdp_session(pg)
                go(pg, "/social/")
                pg.evaluate("""async () => { const t = document.querySelector('meta[name="social-csrf"]').content;
                  await fetch('/social/posts', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': t },
                    body: JSON.stringify({ words: 'A post to press on' }) }); }""")
                go(pg, "/social/", wait=900)
                for name, sel in KINDS.items():
                    rest = pg.evaluate(READ14, sel)
                    # MAIN RED AFTER #1152 (run 46197549458, PostgreSQL 6/7): Make, read first and right after
                    # Home came, had one frame drawn in its 0.18s while the page was still busy (the others had
                    # eight). The glide is read once the page draws steadily (five frames in a row under 25ms),
                    # and a kind whose frames starved is read once more: a jump (no transition) has no frame
                    # between either time.
                    for _try in range(1 if reduced else 2):
                        if not reduced:
                            pg.evaluate(SETTLE14)
                            pg.evaluate(GLIDE14, sel)
                            pg.wait_for_timeout(60)
                        force(pg, cdp, sel, ["active"])
                        pg.wait_for_timeout(650)
                        frames = None if reduced else pg.evaluate("() => window.__p14")
                        down = pg.evaluate(READ14, sel)
                        force(pg, cdp, sel, [])
                        pg.wait_for_timeout(300)
                        (still if reduced else held)[name] = {"rest": rest, "held": down}
                        if frames is not None:
                            mids = sorted({float(v) for v in frames if v not in ("none", "") and 0.94 < float(v) < 1})
                            glide[name] = len(mids)
                            if len(mids) >= 2:
                                break
                if not reduced:
                    go(pg, "/social/@vik", wait=700)
                    fo = ".prof .fo-btn, .fo-btn"
                    rest = pg.evaluate(READ14, fo)
                    force(pg, cdp, fo, ["active"])
                    pg.wait_for_timeout(450)
                    held["Follow"] = {"rest": rest, "held": pg.evaluate(READ14, fo)}
                    force(pg, cdp, fo, [])
                close_ctx(ctx, pg)
            # A desk: the purple Post in the composer brightens under a pointer; a phone's never does.
            hov = {}
            for screen in ("desk", "phone"):
                ctx, pg = browser_as(b, pia, screen=screen)
                cdp = ctx.new_cdp_session(pg)
                go(pg, "/social/", wait=700)
                pg.click("nav.nav .tab-make")
                pg.wait_for_timeout(900)
                sel = "#composeSheet .btn-primary"
                force(pg, cdp, sel, ["hover"])
                pg.wait_for_timeout(300)
                hov[screen] = (pg.evaluate(READ14, sel) or {}).get("filter")
                close_ctx(ctx, pg)
            check("held, each kind of Blooby's button dips to 94% and a tenth darker (Make in the bar, the heart, a repost, a"
                  " post's comments, the bell, Follow), and at rest is as it was; the phone's own tap flash off on each",
                  len(held) == 6 and all(v["rest"] and v["rest"]["scale"] == "none" and v["rest"]["filter"] == "none"
                                         and v["held"]["scale"] == "0.94" and v["held"]["filter"] == "brightness(0.9)"
                                         and v["rest"]["flash"] == "rgba(0, 0, 0, 0)" for v in held.values()),
                  json.dumps(held)[:1500])
            check("...gliding there in the Pad's 0.18s: the scale passes through values between 1 and 0.94 on the frames"
                  " between (never a jump), for every kind",
                  len(glide) == 5 and all(n >= 2 for n in glide.values()), json.dumps(glide))
            check("...a button's own fade kept beside the glide: a repost's colour, Follow's fill and colour (the glide"
                  " listed with them, not in their place)",
                  "color" in held["a repost"]["rest"]["trans"] and "scale" in held["a repost"]["rest"]["trans"]
                  and "background-color" in held["Follow"]["rest"]["trans"] and "scale" in held["Follow"]["rest"]["trans"],
                  json.dumps({k: held[k]["rest"]["trans"] for k in ("a repost", "Follow")}))
            check("...under Reduce Motion a held button only dims: nothing moves",
                  len(still) == 5 and all(v["held"]["scale"] == "none" and v["held"]["filter"] == "brightness(0.9)"
                                          for v in still.values()), json.dumps(still)[:900])
            check("...and on a desk a pointer brightens the purple Post (as Danger and Follow brighten); a phone's never"
                  " stays lit", hov.get("desk") == "brightness(1.08)" and hov.get("phone") == "none", json.dumps(hov))
        except Exception as exc:  # noqa: BLE001
            stopped(14, exc)

    # ------------------------------------------------------------------ 15
    if part(15, "the chosen word a step bolder, its room kept: every pick-one pill on the site, light and dark, a phone"
                " and a desk"):
        try:
            # THE OWNER'S "All yes", Nov 22, to Four Looks' 11 A. Home's Following | Everyone, the Gallery's two and
            # Settings' Light | Dark | System, read as the page computes them: the chosen word at 700 and the rest at
            # 600; every option keeps the room its own word needs in bold (each label forced to 700 for one read, put
            # back before a frame: no box grows, so the choice moves and no box moves with it); and the room is
            # never part of an option's name (the accessibility tree's own name, its word alone).
            PILLS15 = """(sel) => [...document.querySelectorAll(sel)].filter(g => g.getClientRects().length).map(g => {
              const bs = [...g.querySelectorAll(':scope > button')];
              const w0 = bs.map(b => b.getBoundingClientRect().width);
              bs.forEach(b => b.style.setProperty('font-weight', '700', 'important'));
              const w7 = bs.map(b => b.getBoundingClientRect().width);
              bs.forEach(b => b.style.removeProperty('font-weight'));
              return bs.map((b, i) => ({ t: b.textContent.trim(), on: b.getAttribute('aria-pressed') === 'true',
                w: getComputedStyle(b).fontWeight, bold: b.getAttribute('data-bold'),
                grow: Math.round((w7[i] - w0[i]) * 100) / 100 })); })"""
            PAGES15 = (("/social/", ".fo-seg"), ("/social/explore", ".fo-seg"), ("/social/you", ".theme-switch"))
            pia = member(b, "pia15", "Pia Strand")
            seen15, names15 = {}, {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    ctx, pg = browser_as(b, pia, screen=screen, scheme=scheme)
                    for path, sel in PAGES15:
                        go(pg, path, wait=700)
                        seen15[f"{path} {screen} {scheme}"] = pg.evaluate(PILLS15, sel)
                        if screen == "phone" and scheme == "light":
                            # the options showing (a closed sheet's pill has no name to read): marked, then asked for
                            pg.evaluate("""(sel) => document.querySelectorAll(sel + ' > button').forEach(b => {
                              if (b.getClientRects().length && !b.closest('[hidden]')) b.setAttribute('data-ax15', ''); })""", sel)
                            cdp = ctx.new_cdp_session(pg)
                            root = cdp.send("DOM.getDocument", {"depth": 0})["root"]["nodeId"]
                            for nid in cdp.send("DOM.querySelectorAll", {"nodeId": root, "selector": sel + " > button[data-ax15]"})["nodeIds"]:
                                ax = cdp.send("Accessibility.getPartialAXTree", {"nodeId": nid, "fetchRelatives": False})["nodes"]
                                word = cdp.send("DOM.getOuterHTML", {"nodeId": nid})["outerHTML"]
                                word = re.sub(r"<[^>]+>", "", word).strip()
                                names15[f"{path} {word}"] = (ax[0].get("name") or {}).get("value") if ax else None
                    close_ctx(ctx, pg)
            opts = [(k, o) for k, gs in seen15.items() for g in gs for o in g]
            pills = {k: len(gs) for k, gs in seen15.items()}
            check("every pick-one pill on the site sets its chosen word at 700 and the rest at 600 (Home's Following |"
                  " Everyone, the Gallery's two, Settings' Light | Dark | System), light and dark, a phone and a desk",
                  bool(opts) and all(pills.values()) and all(o["w"] == ("700" if o["on"] else "600") for _, o in opts),
                  json.dumps({"pills": pills, "off": [(k, o["t"], o["on"], o["w"]) for k, o in opts
                                                      if o["w"] != ("700" if o["on"] else "600")][:8]}))
            check("...and every option keeps the room its own word needs in bold: each label forced to 700, no box grows"
                  " (a pill's options carry their word in data-bold; Settings' thirds are their own and need none)",
                  bool(opts) and all(o["grow"] <= 0.05 for _, o in opts)
                  and all(o["bold"] == o["t"] for k, o in opts if not k.startswith("/social/you")),
                  json.dumps([(k, o["t"], o["bold"], o["grow"]) for k, o in opts
                              if o["grow"] > 0.05 or (not k.startswith("/social/you") and o["bold"] != o["t"])][:8]))
            check("...and the room is never read: each option's name, as the accessibility tree has it, is its word alone",
                  bool(names15) and all(v == k.split(" ", 1)[1] for k, v in names15.items()), json.dumps(names15)[:700])
        except Exception as exc:  # noqa: BLE001
            stopped(15, exc)

    # ------------------------------------------------------------------ 16
    # THE APP'S FRAME (the owner, Nov 27: "Yes on the bottom bar"; social.css THE APP'S FRAME, social.js THE APP
    # SCROLLS IN ITS OWN FRAME). An iPhone left thinking its keyboard is up stops moving what is pinned to the
    # screen as the page scrolls: the bar stayed where the screen's foot was with the page at its top, and rode
    # the feed (Nov 21, and again Nov 27 past section 12's asking). In the Home Screen app the page now never
    # scrolls; the body does, a frame the screen's size. NO ROW HERE CAN MAKE THE iPHONE'S FAULT (no iPhone
    # engine): what is read is what makes it harmless, that the page itself never moves, and what the frame
    # must keep (the bar at the foot, Back to where you were, Home to the top, the place under a swap). The
    # owner's phone says the rest.
    if part(16, "the app's frame: the page never scrolls, the body does; the bar at the foot; Back keeps the place; Home to the top"):
        try:
            mira = member(b, "mira", "Mira Lopez")
            POST16 = """async ([words, on]) => { const t = document.querySelector('meta[name="social-csrf"]').content;
              const r = await fetch(on ? '/social/p/' + on + '/comments' : '/social/posts', { method: 'POST', credentials: 'same-origin',
                headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': t }, body: JSON.stringify({ words }) });
              return r.status; }"""
            go(mira.pg, "/social/")
            made16 = [mira.pg.evaluate(POST16, [f"Section 16, a line of the feed, number {k}. Long enough to take two lines on a phone.", None])
                      for k in range(18)]
            FRAME16 = """() => { const h = document.documentElement, b = document.body, nav = document.querySelector('body > .nav');
              const r = nav ? nav.getBoundingClientRect() : null;
              return { app: h.classList.contains('is-app'), page: getComputedStyle(h).overflowY, body: getComputedStyle(b).overflowY,
                       frameH: Math.round(b.clientHeight), tall: b.scrollHeight - b.clientHeight, inner: innerHeight,
                       win: Math.round(scrollY), y: Math.round(b.scrollTop), foot: r ? Math.round(r.bottom * 10) / 10 : null }; }"""
            # In the app (iOS's own say, and the splash already seen this launch), and in a browser tab.
            actx, apg = browser_as(b, mira, ua=IPHONE_UA, init=(STANDALONE, SPLASHED))
            go(apg, "/social/?show=everyone", wait=900)
            a_rest = apg.evaluate(FRAME16)
            apg.evaluate("() => { document.body.scrollTop = 600; }")
            apg.wait_for_timeout(300)
            a_down = apg.evaluate(FRAME16)
            tctx, tpg = browser_as(b, mira, ua=IPHONE_UA)
            go(tpg, "/social/?show=everyone", wait=900)
            tpg.evaluate("() => window.scrollTo(0, 600)")
            tpg.wait_for_timeout(300)
            t_down = tpg.evaluate(FRAME16)
            close_ctx(tctx, tpg)
            check("in the Home Screen app the page itself never scrolls and the body is its frame, the screen's height:"
                  " scrolled 600px, the frame is and the page is not, and the bar's foot is the screen's foot before and"
                  " after (so an iPhone that stops moving what is pinned has no scroll to lag behind)",
                  all(made16_ == 200 for made16_ in made16) and a_rest["app"] and a_rest["page"] == "hidden"
                  and a_rest["body"] == "auto" and a_rest["frameH"] == a_rest["inner"] and a_rest["tall"] > 600
                  and a_down["y"] == 600 and a_down["win"] == 0 and a_rest["foot"] == a_rest["inner"] and a_down["foot"] == a_down["inner"],
                  json.dumps({"posted": made16[:3], "rest": a_rest, "down": a_down}))
            check("in a browser tab nothing changes: the page scrolls as it did (600px), the body is no frame, the bar at the foot",
                  not t_down["app"] and t_down["win"] == 600 and t_down["body"] == "visible" and t_down["foot"] == t_down["inner"],
                  json.dumps(t_down))
            # BACK PUTS YOU WHERE YOU WERE: a browser keeps the window's place for Back, never a frame's; the app keeps
            # it for each address and puts it back. The browser's memory of the page (which would keep it by itself)
            # is off in a browser of this row's own, so Back loads the page again and the kept place is read. (A page
            # listening for unload turned it off before, and Chromium says so as a console error.)
            nob = pw.chromium.launch(args=["--disable-features=BackForwardCache"])
            bctx, bpg = browser_as(nob, mira, ua=IPHONE_UA, init=(STANDALONE, SPLASHED))
            go(bpg, "/social/?show=everyone", wait=900)
            bpg.evaluate("() => { document.body.scrollTop = 640; }")
            bpg.wait_for_timeout(400)
            there = bpg.evaluate("() => Math.round(document.body.scrollTop)")
            go(bpg, "/social/explore", wait=600)
            bpg.go_back(wait_until="load")
            bpg.wait_for_timeout(1600)
            back16 = bpg.evaluate("""() => ({ y: Math.round(document.body.scrollTop), win: Math.round(scrollY),
              how: (performance.getEntriesByType('navigation')[0] || {}).type, at: location.pathname + location.search })""")
            close_ctx(bctx, bpg)
            nob.close()
            check("in the app, Back puts you where you were: Home scrolled 640px in its frame, a page away and Back (loaded"
                  " again, not from the browser's memory), and the frame is at 640 again",
                  there == 640 and back16["how"] == "back_forward" and abs(back16["y"] - 640) <= 2 and back16["win"] == 0
                  and back16["at"] == "/social/?show=everyone", json.dumps({"there": there, "back": back16}))
            # HOME TAPPED ON HOME GOES TO THE TOP, gliding, and nowhere else (the page is the same page: a mark left on
            # it is still there); a tap on an iPhone's clock does this for a page that scrolls itself, never a frame.
            apg.evaluate("() => { document.body.scrollTop = 900; window.__still16 = 1; }")
            apg.wait_for_timeout(300)
            try:
                glide16 = apg.evaluate("""() => new Promise(res => { const ys = []; const a = document.querySelector('a[data-tab-home]');
                  a.click(); const t0 = performance.now();
                  (function f() { ys.push(Math.round(document.body.scrollTop)); if (performance.now() - t0 > 1600) res(ys); else requestAnimationFrame(f); })(); })""")
            except Exception as exc:  # noqa: BLE001 -- the tap went to another page: the row's red, said below
                glide16 = ["went: " + str(exc).splitlines()[0][:60]]
                apg.wait_for_load_state("load")
                apg.wait_for_timeout(600)
            home16 = apg.evaluate("() => ({ still: window.__still16 === 1, at: location.pathname, y: Math.round(document.body.scrollTop) })")
            between = sorted({y for y in glide16 if isinstance(y, int) and 0 < y < 900})
            check("in the app, Home tapped while on Home glides the frame to the top and goes nowhere else: the same page"
                  " (its mark kept), at 0, passing through the places between",
                  home16["still"] and home16["y"] == 0 and home16["at"] == "/social/" and len(between) >= 3
                  and all(isinstance(y, int) for y in glide16) and glide16 == sorted(glide16, reverse=True),
                  json.dumps({"home": home16, "frames": len(glide16), "between": between[:6]}))
            # THE PLACE UNDER A SWAP: Home's Following and Everyone change the feed while it can't be seen, the page
            # held at its height and its place (follows.js); in the frame the place is the frame's.
            apg.evaluate("() => { document.body.scrollTop = 500; }")
            apg.wait_for_timeout(300)
            pill = apg.locator("button[data-show='following']")
            swap16 = {"there": apg.evaluate("() => Math.round(document.body.scrollTop)")}
            if pill.count():
                pill.first.evaluate("b => b.click()")
                apg.wait_for_timeout(1400)
            swap16.update(apg.evaluate("() => ({ y: Math.round(document.body.scrollTop), win: Math.round(scrollY), pressed: (document.querySelector(\"button[data-show='following']\") || {}).getAttribute ? document.querySelector(\"button[data-show='following']\").getAttribute('aria-pressed') : null })"))
            close_ctx(actx, apg)
            check("in the app, Home's Following and Everyone change the feed in place: the frame where it was (500px), the"
                  " page itself still unscrolled",
                  swap16["pressed"] == "true" and abs(swap16["y"] - swap16["there"]) <= 1 and swap16["win"] == 0, json.dumps(swap16))
        except Exception as exc:  # noqa: BLE001
            stopped(16, exc)

    # ------------------------------------------------------------------ 19
    if part(19, "Skribl on your Home Screen, from Blooby's own app: its card, as mocked, Copy link, light and dark"):
        try:
            mira = member(b, "mira", "Mira Lopez")
            # Copy link's clipboard, kept for the row to read; and one that refuses (the link to copy by hand).
            CLIP = """Object.defineProperty(navigator, 'clipboard', { configurable: true, value: {
              writeText: t => { window.__copied = t; return Promise.resolve(); } } });"""
            REFUSE = """Object.defineProperty(navigator, 'clipboard', { configurable: true, value: {
              writeText: () => Promise.reject(new Error('refused')) } });"""
            CARD = r"""() => { const w = document.getElementById('skriblSteps'), s = w && w.querySelector('.make-sheet');
              if (!s) return null;
              const t = e => e ? e.textContent.replace(/\s+/g, ' ').trim() : null;
              const img = s.querySelector('.home-steps-app img'), list = s.querySelector('ol');
              const said = s.querySelector('[data-skribl-said]');
              const box = e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e);
                const p = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
                return { top: Math.round(r.top * 10) / 10, bottom: Math.round(r.bottom * 10) / 10, h: Math.round(r.height * 10) / 10,
                         w: Math.round(r.width * 10) / 10, font: c.fontSize, painted: !!p && (p === e || e.contains(p)) }; };
              const btns = [...s.querySelectorAll('button.btn')];
              return { open: w.classList.contains('is-open') && !w.hidden, title: t(s.querySelector('#skriblStepsTitle')),
                       name: t(s.querySelector('.home-steps-app b')), line: t(s.querySelector('.home-steps-app span')),
                       steps: [...list.querySelectorAll('li > span')].map(t), role: list.getAttribute('role'),
                       note: t(s.querySelector('.home-steps-note')), buttons: btns.map(t), boxes: btns.map(box),
                       said: said && !said.hidden ? t(said) : null, focus: t(document.activeElement),
                       labelled: s.getAttribute('aria-labelledby'), path: location.pathname,
                       menu: document.getElementById('siteMenu').classList.contains('is-open'),
                       icon: img ? { src: img.getAttribute('src').split('?')[0], nat: img.naturalWidth,
                                     w: Math.round(img.getBoundingClientRect().width) } : null }; }"""
            got, why19 = {}, []
            for scheme in ("light", "dark"):
                ctx, pg = browser_as(b, mira, ua=IPHONE_UA, scheme=scheme, init=(STANDALONE, SPLASHED, CLIP))
                v = got[scheme] = {"at": None, "read": None, "after": None, "copied": None, "shut": None}
                try:
                    # A row or a button that is not there to press is the rows' to say; the section goes on.
                    go(pg, "/social/")
                    open_menu(pg)
                    pg.click("#siteAddSkribl", timeout=5000)
                    pg.wait_for_timeout(900)
                    v["at"] = pg.evaluate(CARD)
                    pg.click("#skriblSteps [data-skribl-copy]", timeout=5000)
                    pg.wait_for_timeout(500)
                    v["after"] = pg.evaluate(CARD)
                    v["read"] = pg.evaluate(READ, "#skriblSteps .make-sheet")   # with "Link copied." showing
                    v["copied"] = pg.evaluate("() => window.__copied || null")
                    pg.click("#skriblSteps .btn-wide", timeout=5000)
                    pg.wait_for_timeout(700)
                    v["shut"] = pg.evaluate("""() => ({ hidden: document.getElementById('skriblSteps').hidden,
                      focus: !!document.activeElement && document.activeElement.matches('[data-site-menu]') })""")
                except Exception as exc:  # noqa: BLE001
                    why19.append(f"{scheme}: {type(exc).__name__}: {str(exc)[:100]}")
                close_ctx(ctx, pg)
            refused = None
            ctx, pg = browser_as(b, mira, ua=IPHONE_UA, init=(STANDALONE, SPLASHED, REFUSE))
            try:
                go(pg, "/social/")
                open_menu(pg)
                pg.click("#siteAddSkribl", timeout=5000)
                pg.wait_for_timeout(900)
                pg.click("#skriblSteps [data-skribl-copy]", timeout=5000)
                pg.wait_for_timeout(500)
                refused = pg.evaluate(CARD)
            except Exception as exc:  # noqa: BLE001
                why19.append(f"refused: {type(exc).__name__}: {str(exc)[:100]}")
            close_ctx(ctx, pg)
            if why19:
                print("      stopped short:", "; ".join(why19))
            lt, dk = got["light"], got["dark"]
            a = lt["at"] or {}
            check("in Blooby's app, the row lets the ☰ go down and the card rise in its place, nowhere else gone to (the"
                  " page stays Home), its name from its title, focus on Copy link",
                  all((v["at"] or {}).get("open") and not (v["at"] or {}).get("menu") and (v["at"] or {}).get("path") == "/social/"
                      for v in got.values())
                  and a.get("labelled") == "skriblStepsTitle" and a.get("focus") == "Copy link", json.dumps(a)[:400])
            check("its words, as mocked: \"Skribl on your Home Screen\", Skribl and \"The Pad and Flip, full screen, beside"
                  " Blooby\", the three steps (Copy link, Safari, Skribl's own steps there), the note, Copy link and Got it",
                  a.get("title") == "Skribl on your Home Screen" and a.get("name") == "Skribl"
                  and a.get("line") == "The Pad and Flip, full screen, beside Blooby"
                  and a.get("steps") == ["Tap Copy link, below", "Open Safari, paste it in the address bar, and go",
                                         "Skribl’s own steps open there: ⋯ More, Share, then Add to Home Screen"]
                  and a.get("role") == "list"
                  and a.get("note") == "Blooby’s app can’t add an icon itself; Safari does. Skribl keeps its own sign-in, as"
                                       " Blooby’s app does."
                  and a.get("buttons") == ["Copy link", "Got it"] and a.get("said") is None, json.dumps(a)[:600])
            bx = a.get("boxes") or [{}, {}]
            check("measured as mocked: Copy link 50px with 17px words, Got it the site's plain button 44px with 15px, as wide,"
                  " 10px under it; both painted; the icon Skribl's own, loaded, 60px",
                  len(bx) == 2 and bx[0].get("h") == 50 and bx[0].get("font") == "17px" and bx[1].get("h") == 44
                  and bx[1].get("font") == "15px" and bx[0].get("w") == bx[1].get("w")
                  and round(bx[1].get("top", 0) - bx[0].get("bottom", 0), 1) == 10 and bx[0].get("painted") and bx[1].get("painted")
                  and (a.get("icon") or {}).get("src", "").endswith("/apple-touch-icon.png") and (a.get("icon") or {}).get("nat", 0) > 0
                  and (a.get("icon") or {}).get("w") == 60, json.dumps({"boxes": bx, "icon": a.get("icon")}))
            url = BASE + "/skribl-pad?homescreen=1"
            check("Copy link copies the Pad's own \"add me\" address, whole, and says \"Link copied.\" above the two buttons,"
                  " which hold still; refused, it gives the link to copy by hand",
                  all(v["copied"] == url and (v["after"] or {}).get("said") == "Link copied."
                      and [x.get("top") for x in (v["after"] or {}).get("boxes", [])] == [x.get("top") for x in (v["at"] or {}).get("boxes", [])]
                      for v in got.values())
                  and (refused or {}).get("said") == "Here’s the link to copy: " + url,
                  json.dumps({s: [v["copied"], (v["after"] or {}).get("said")] for s, v in got.items()}) + f" refused {(refused or {}).get('said')!r}")
            check("Got it puts it away, focus back on the ☰", all(v["shut"] == {"hidden": True, "focus": True} for v in got.values()),
                  json.dumps({s: v["shut"] for s, v in got.items()}))
            print("      measured:", json.dumps({s: {"lowest": (v["read"] or {}).get("lowest"), "each": (v["read"] or {}).get("each")}
                                                 for s, v in got.items()})[:900])
            check("every word at 4.5:1 and more off the paint, \"Link copied.\" too, light and dark, every target 44px and more"
                  " (it wears the site's own steps' paper)",
                  all(v["read"] and v["read"]["read"] >= 10 and "Link copied." in v["read"]["each"] and not v["read"]["low"]
                      and not v["read"]["small"] for v in got.values()),
                  json.dumps({s: ((v["read"] or {}).get("low"), (v["read"] or {}).get("small")) for s, v in got.items()}))
        except Exception as exc:  # noqa: BLE001
            stopped(19, exc)

    # ------------------------------------------------------------------ 10
    # ------------------------------------------------------------------ 17
    # A NAME ON EVERY ICON, ON A DESK (round eight's B, the owner's "I'll say yes to all", Dec 8; social.css SKRIBL'S
    # TIP ON BLOOBY): the Pad's and Flip's own tip (lib/tooltip.js) on every site page, in Blooby's lilac, each icon
    # the mock's table names saying its name; the ones with the browser's tip before say theirs in it too; a key's
    # focus shows it at once; never on a phone.
    if part(17, "a name on every icon, on a desk: Skribl's own tip in Blooby's lilac, the table's words; never on a phone"):
        try:
            mira = member(b, "mira", "Mira Lopez")
            nora = member(b, "nora", "Nora Reyes")
            MAKE17 = """async ([body, on]) => { const t = document.querySelector('meta[name="social-csrf"]').content;
              const r = await fetch(on ? '/social/p/' + on + '/comments' : '/social/posts', { method: 'POST', credentials: 'same-origin',
                headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': t }, body: JSON.stringify(body) });
              const j = await r.json().catch(() => ({})); return [r.status, j.post || j.comment || j.id || null]; }"""
            DRAWN17 = {"version": 2, "schemaVersion": 2, "playbackMode": "replay", "canvasSize": {"cssWidth": 816, "cssHeight": 612},
                       "frames": [{"strokes": [{"x": 300 + i * 8, "y": 300 + (i % 7) * 9, "color": "#7c5cff", "size": 8,
                                                "t": i * 30, "start": i == 0} for i in range(30)], "strokeGroups": [30]}]}
            go(nora.pg, "/social/")
            st_post, post17 = nora.pg.evaluate(MAKE17, [{"words": "Section 17: a drawing to answer", "payload": DRAWN17}, None])
            st_cm, cm17 = nora.pg.evaluate(MAKE17, [{"words": "Section 17, a comment"}, post17])
            go(mira.pg, "/social/")
            st_art, art17 = mira.pg.evaluate(MAKE17, [{"art": True, "title": "Section 17 art", "payload": DRAWN17}, None])
            cm_url = db("select public_id from social_comments order by id desc limit 1")
            TIP17 = r"""async ([sel, ms]) => {
              const t = [...document.querySelectorAll(sel)].find(e => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden');
              if (!t) return { missing: sel };
              t.scrollIntoView({ block: 'center' }); await new Promise(r => setTimeout(r, 250));
              return { at: (() => { const r = t.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })() }; }"""
            READ17 = r"""(sel) => {
              const t = [...document.querySelectorAll(sel)].find(e => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden');
              const tip = document.querySelector('.skribl-tip');
              if (!tip || tip.hidden) return { shown: false };
              const lum = c => { const m = c.match(/[\d.]+/g).map(Number); return m.slice(0, 3).map(v => { v /= 255;
                return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }).reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0); };
              const ratio = (a, b) => { const x = lum(a), y = lum(b); return Math.round(100 * (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05)) / 100; };
              const r = tip.getBoundingClientRect(), q = t.getBoundingClientRect(), cs = getComputedStyle(tip);
              tip.style.pointerEvents = 'auto';
              const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
              tip.style.pointerEvents = '';
              const probe = document.createElement('span'); probe.style.background = 'var(--btn2-bg)'; document.body.appendChild(probe);
              const lilac = getComputedStyle(probe).backgroundColor; probe.remove();
              return { shown: true, words: tip.textContent, opacity: cs.opacity, painted: hit === tip,
                       gap: Math.round((r.bottom <= q.top ? q.top - r.bottom : r.top - q.bottom) * 10) / 10, above: r.bottom <= q.top,
                       centre: Math.round(((r.left + r.width / 2) - (q.left + q.width / 2)) * 10) / 10,
                       clamped: r.left <= 6.5 || r.right >= innerWidth - 6.5,
                       ground: cs.backgroundColor, lilac, ink: ratio(cs.color, cs.backgroundColor), shadow: cs.boxShadow !== 'none',
                       size: cs.fontSize }; }"""
            # What each page shows and what each icon says (the mock's table).
            SCENE17 = [
                ("/social/?show=everyone", [(".brand", "Home"), (f'.post-card[data-post="{post17}"] .post-count[data-tip="Comment"]', "Comment"),
                                            (f'.post-card[data-post="{post17}"] .rp-btn', "Repost"),
                                            (f'.post-card[data-post="{post17}"] .lk-heart', "Like"),
                                            (f'.post-card[data-post="{post17}"] .db-pen', "Draw back"),
                                            (f'.post-card[data-post="{post17}"] .post-more', "More")]),
                (f"/social/p/{post17}", [(".cm-dots", "More"), ('.cm-list .lk-heart, .cm-body .lk-heart, li .lk-heart', "Like")]),
                (f"/social/c/{cm_url[0][0] if cm_url else 'none'}", [('.cm-row .post-count[data-tip="Reply"]', "Reply"),
                                                                       ('.cm-row .post-more[data-tip="More"]', "More")]),
                ("/social/@nora", [(".fo-btn", "Follow")]),
                ("/social/@mira/gallery", [(".gal-eye", "In the Gallery")]),
            ]
            seen17, early17 = {}, {}
            for scheme in ("light", "dark"):
                ctx, pg = browser_as(b, mira, screen="desk", scheme=scheme)
                for path, icons in SCENE17:
                    go(pg, path, wait=700)
                    for sel, want in icons:
                        pg.mouse.move(2, 2)
                        pg.wait_for_timeout(150)
                        at = pg.evaluate(TIP17, [sel, 0])
                        key = f"{scheme} {path.split('?')[0]} {want}"
                        if "missing" in at:
                            seen17[key] = at
                            continue
                        pg.mouse.move(*at["at"])
                        pg.wait_for_timeout(200)
                        early17[key] = pg.evaluate(READ17, sel)["shown"]
                        pg.wait_for_timeout(450)
                        seen17[key] = dict(pg.evaluate(READ17, sel), want=want)
                close_ctx(ctx, pg)
            bad17 = {k: v for k, v in seen17.items()
                     if not (v.get("shown") and v["words"] == v["want"] and v["opacity"] == "1" and v["painted"]
                             and 7.5 <= v["gap"] <= 8.5 and (abs(v["centre"]) <= 0.6 or v["clamped"]) and v["size"] == "12px")}
            check("on a desk, light and dark, each icon the table names says its name in Skribl's own tip when rested on: the"
                  " mark (Home), a post's Comment, Repost, Like, Draw back and More, a comment's More and Like, a comment"
                  " page's Reply and More, Follow, In the Gallery; 12px, 8px off it, centred on it, painted, after the"
                  " editors' pause (nothing at 0.2s)",
                  len(seen17) == 2 * sum(len(icons) for _, icons in SCENE17) and not bad17 and not any(early17.values()),
                  json.dumps(bad17 or {"early": [k for k, v in early17.items() if v]})[:900])
            looks17 = {k: [v.get("ground"), v.get("lilac"), v.get("ink"), v.get("shadow")] for k, v in seen17.items() if v.get("shown")}
            check("...in Blooby's lilac (its second button's ground), its words 4.5:1 and more on it, light and dark, with the"
                  " one short shadow while it is up",
                  looks17 and all(v[0] == v[1] and v[2] >= 4.5 and v[3] for v in looks17.values()),
                  json.dumps({"light": next((v for k, v in looks17.items() if k.startswith("light")), None),
                              "dark": next((v for k, v in looks17.items() if k.startswith("dark")), None),
                              "off": {k: v for k, v in looks17.items() if not (v[0] == v[1] and v[2] >= 4.5 and v[3])}})[:700])
            # The ones that had the browser's tip (a drawing's Full screen and Repeat) say theirs in the same tip now,
            # and a key's focus shows a tip at once.
            ctx, pg = browser_as(b, mira, screen="desk", scheme="light")
            go(pg, f"/social/p/{post17}", wait=900)
            pg.mouse.move(2, 2)
            at = pg.evaluate(TIP17, [".skribl-inline-loop", 0])
            full17 = None
            if "at" in at:
                pg.mouse.move(*at["at"])
                pg.wait_for_timeout(700)
                full17 = dict(pg.evaluate(READ17, ".skribl-inline-loop"),
                              own=pg.evaluate("() => document.querySelector('.skribl-inline-loop').getAttribute('data-tip')"))
            pg.mouse.move(2, 2)
            pg.wait_for_timeout(200)
            keyed17 = None
            for _ in range(40):
                pg.keyboard.press("Tab")
                if pg.evaluate("() => !!(document.activeElement && document.activeElement.closest('[data-tip]'))"):
                    keyed17 = pg.evaluate("""() => { const t = document.querySelector('.skribl-tip');
                      return { tip: !!t && !t.hidden ? t.textContent : null, want: document.activeElement.closest('[data-tip]').getAttribute('data-tip') }; }""")
                    break
            close_ctx(ctx, pg)
            check("...a title the page had (a drawing's Repeat, in its own words as today) is said in the same tip now, and"
                  " a key's focus on an icon shows its tip at once",
                  bool(full17) and full17.get("shown") and full17["words"] == full17.get("own") and full17["ground"] == full17["lilac"]
                  and bool(keyed17) and keyed17["tip"] == keyed17["want"],
                  json.dumps({"repeat": full17, "keyed": keyed17}))
            # A phone: no hover, so none; a tap is a tap, and a hold shows no tip either.
            ctx, pg = browser_as(b, mira)
            go(pg, "/social/?show=everyone", wait=700)
            at = pg.evaluate(TIP17, [f'.post-card[data-post="{post17}"] .db-pen', 0])
            phone17 = {}
            if "at" in at:
                pg.mouse.move(*at["at"])
                pg.wait_for_timeout(700)
                phone17["rest"] = pg.evaluate("() => { const t = document.querySelector('.skribl-tip'); return !!t && !t.hidden; }")
            phone17["module"] = pg.evaluate("() => !!window.SkriblTooltip")
            # Standing down: it never made its bubble, and took no title to a tip of its own.
            phone17["bubble"] = pg.evaluate("() => !!document.querySelector('.skribl-tip')")
            phone17["taken"] = pg.evaluate("() => !!document.querySelector('.skribl-inline-loop[data-tip]')")
            close_ctx(ctx, pg)
            check("a phone: no tip, ever (no hover; a tip on a tap would cover what was pressed), the module there and"
                  " standing down (no bubble made, no title taken)",
                  phone17 == {"rest": False, "module": True, "bubble": False, "taken": False}, json.dumps(phone17))
            check("(setup) a post with a drawing and a comment, and art, made for it",
                  st_post == 200 and st_cm == 200 and st_art == 200 and bool(cm_url), json.dumps([st_post, st_cm, st_art]))
        except Exception as exc:  # noqa: BLE001
            stopped(17, exc)

    # ------------------------------------------------------------------ 18
    # A CARD ON EVERY ICON (round eight's B, the owner's "I'll say yes to all", Dec 8; social/cards.py, lib/learncard.js
    # in a host's hands, learncard.css, social.css SKRIBL'S CARD ON BLOOBY): the Pad's own card, with Blooby's cards
    # and the table's words; rested on two seconds on a desk, held half a second on a phone; Draw back's example plays;
    # More is How it works; the editors' Help cards switch turns them off. Automation meets the cards only when it asks
    # (window.__skriblLearnForce), as verify_learncard does.
    if part(18, "a card on every icon: the Pad's own card with Blooby's words, rested on a desk, held on a phone; one switch"):
        try:
            mira = member(b, "mira", "Mira Lopez")
            nora = member(b, "nora", "Nora Reyes")
            FORCE18 = "window.__skriblLearnForce = true;"
            MAKE18 = """async ([body, on]) => { const t = document.querySelector('meta[name="social-csrf"]').content;
              const r = await fetch(on ? '/social/p/' + on + '/comments' : '/social/posts', { method: 'POST', credentials: 'same-origin',
                headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': t }, body: JSON.stringify(body) });
              const j = await r.json().catch(() => ({})); return [r.status, j.post || null]; }"""
            DRAWN18 = {"version": 2, "schemaVersion": 2, "playbackMode": "replay", "canvasSize": {"cssWidth": 816, "cssHeight": 612},
                       "frames": [{"strokes": [{"x": 300 + i * 8, "y": 300 + (i % 7) * 9, "color": "#7c5cff", "size": 8,
                                                "t": i * 30, "start": i == 0} for i in range(30)], "strokeGroups": [30]}]}
            go(nora.pg, "/social/")
            st18, post18 = nora.pg.evaluate(MAKE18, [{"words": "Section 18: a drawing to answer", "payload": DRAWN18}, None])
            # THE TABLE'S WORDS (the mock's, as the owner said yes to them): each icon's card, its name and its sentence.
            TABLE = {
                "Draw back": "Answer it with a drawing. Theirs sits faint under your pen, and yours plays after it.",
                "Like": "Tell them you liked it.",
                "Repost": "Share it with the people who follow you, or quote it with words of your own.",
                "Comment": "Say something about it, in words.", "Reply": "Answer this comment.",
                "More": {"Bookmark it, copy its link or share it, and more.", "Mute, report or block them."},
                "Follow": "Their posts come to your Home, under Following.",
                "In the Gallery": "Show this drawing in the Gallery, or keep it to its link.",
                "Home": {"Back to Home.", "Posts from everyone or the people you follow."},
                "Full screen": "Watch it big.", "Repeat": "Play it again and again.",
                "Share": "Send someone their page.", "Back": {"Where you were.", "Back to where you were."},
                "Next": "The next drawing.", "Previous": "The one before.", "Gallery": "Art, on a wall of its own.",
                "Make": "Draw, make a Flip, or write a post.", "Search": "Find people, posts and art.", "You": "Your page.",
                "Menu": "How it works, Settings and more.", "Letters": "Drawn letters, between the two of you.",
                "Activity": "Who liked, answered or drew back on what you made."}
            CARD18 = r"""() => { const c = document.querySelector('.lc-card'); if (!c) return null;
              const lum = s => { const m = s.match(/[\d.]+/g).map(Number); return m.slice(0, 3).map(v => { v /= 255;
                return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }).reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0); };
              const ratio = (a, b) => { const x = lum(a), y = lum(b); return Math.round(100 * (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05)) / 100; };
              const r = c.getBoundingClientRect(), t = document.querySelector('.lc-target'), tr = t && t.getBoundingClientRect();
              const bg = getComputedStyle(c).backgroundColor, q = s => c.querySelector(s), ink = s => q(s) ? getComputedStyle(q(s)).color : null;
              const ok = q('.lc-ok'), tip = document.querySelector('.skribl-tip');
              const ts = t && getComputedStyle(t);
              return { name: q('.lc-t').textContent, line: q('.lc-line').textContent, more: !!q('.lc-more'), ok: !!ok,
                       hint: q('.lc-hint') ? q('.lc-hint').textContent : null, w: Math.round(r.width), pic: !!q('.lc-stage .skribl-inline'),
                       arrow: t ? Math.abs(parseFloat(c.style.getPropertyValue('--lc-ax')) - (tr.left + tr.width / 2 - r.left)) : null,
                       ring: ts ? [ts.outlineStyle, ts.outlineWidth, ts.borderTopLeftRadius] : null,
                       tip: !!tip && !tip.hidden && getComputedStyle(tip).display !== 'none',
                       focus: document.activeElement === ok,
                       ink: [ratio(ink('.lc-t'), bg), ratio(ink('.lc-line'), bg), ratio(ink('.lc-more'), bg),
                             ok ? ratio(getComputedStyle(ok).color, getComputedStyle(ok).backgroundColor) : null] }; }"""

            def held(pg, ctx, sel, ms=700):
                el = pg.query_selector(sel)
                el.scroll_into_view_if_needed()
                pg.wait_for_timeout(200)
                bx = el.bounding_box()
                cdp = ctx.new_cdp_session(pg)
                x, y = bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2
                cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
                pg.wait_for_timeout(ms)
                cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
                pg.wait_for_timeout(450)

            # 1. THE WORDS: every card the page hands Skribl, its name and its sentence the table's.
            ctx, pg = browser_as(b, mira, screen="desk", init=(FORCE18,))
            go(pg, "/social/?show=everyone", wait=700)
            host18 = pg.evaluate("() => { const e = document.getElementById('skriblLearnHost');"
                                 " return JSON.parse(e.content ? e.content.textContent : e.textContent); }")
            module18 = pg.evaluate("() => !!(window.SkriblLearnCard && SkriblLearnCard.host)")
            wrong18 = [c["name"] for c in host18["cards"]
                       if not (c["name"] in TABLE and (c["line"] in TABLE[c["name"]] if isinstance(TABLE[c["name"]], set)
                                                       else c["line"] == TABLE[c["name"]]))]
            check("every card says the table's words: its icon's name and one kind sentence, each of the table's icons with"
                  " one; More is How it works; the module takes them as a host's",
                  module18 and not wrong18 and {c["name"] for c in host18["cards"]} == set(TABLE)
                  and host18["more"] == "/social/how",
                  json.dumps({"wrong": wrong18, "names": sorted({c["name"] for c in host18["cards"]} ^ set(TABLE)),
                              "more": host18.get("more"), "host": module18}))
            # 2. A DESK: rest on the pen; the tip first, then at two seconds its card grows out of it.
            desk18 = {}
            for scheme in ("light", "dark"):
                if scheme == "dark":
                    close_ctx(ctx, pg)
                    ctx, pg = browser_as(b, mira, screen="desk", scheme="dark", init=(FORCE18,))
                    go(pg, "/social/?show=everyone", wait=700)
                pen = pg.query_selector(f'.post-card[data-post="{post18}"] .db-pen')
                pen.scroll_into_view_if_needed()
                pg.wait_for_timeout(200)
                bx = pen.bounding_box()
                pg.mouse.move(2, 2)
                pg.mouse.move(bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2)
                pg.wait_for_timeout(900)
                early = pg.evaluate("() => [!!document.querySelector('.lc-card'), (() => { const t = document.querySelector('.skribl-tip');"
                                    " return !!t && !t.hidden ? t.textContent : null; })()]")
                pg.wait_for_timeout(1500)
                card = pg.evaluate(CARD18)
                pg.wait_for_timeout(1200)
                inked = pg.evaluate("""() => { const c = document.querySelector('.lc-stage canvas'); if (!c) return 0;
                  const x = c.getContext('2d'), d = x.getImageData(0, 0, c.width, c.height).data; let n = 0;
                  for (let i = 0; i < d.length; i += 16) if (d[i + 3] > 0 && (d[i] < 200 || d[i + 1] < 200)) n++; return n; }""")
                pg.mouse.move(2, 2)
                pg.wait_for_timeout(700)
                desk18[scheme] = {"early": early, "card": card, "inked": inked,
                                  "gone": not pg.evaluate("() => !!document.querySelector('.lc-card')")}
            close_ctx(ctx, pg)
            bad18 = {k: v for k, v in desk18.items()
                     if not (v["early"] == [False, "Draw back"] and v["card"] and v["card"]["name"] == "Draw back"
                             and v["card"]["line"] == TABLE["Draw back"] and v["card"]["pic"] and v["inked"] > 50
                             and v["card"]["more"] and v["card"]["hint"] == "Move away to close" and not v["card"]["ok"]
                             and v["card"]["w"] == 300 and v["card"]["arrow"] is not None and v["card"]["arrow"] <= 1
                             and v["card"]["ring"] == ["solid", "3px", "12px"] and not v["card"]["tip"] and v["gone"])}
            check("a desk, light and dark: rested on, Draw back's pen says its name first, and at two seconds its card grows"
                  " out of it (the tip stepping aside): its name, its sentence, How it works' own draw-back drawing itself,"
                  " More, \"Move away to close\"; 300px, its arrow on the pen, the pen ringed (3px, 12px corners); moving"
                  " away puts it away",
                  len(desk18) == 2 and not bad18, json.dumps(bad18 or {k: v["card"]["ink"] for k, v in desk18.items()})[:900])
            # 3. A PHONE: hold the heart (its card, Got it, the lift no like); a quick tap still likes; the bar's Gallery.
            phone18 = {}
            for scheme in ("light", "dark"):
                ctx, pg = browser_as(b, mira, scheme=scheme, init=(FORCE18,))
                go(pg, "/social/?show=everyone", wait=700)
                sel = f'.post-card[data-post="{post18}"] .lk-heart'
                held(pg, ctx, sel)
                card = pg.evaluate(CARD18)
                pressed = pg.evaluate(f"() => document.querySelector('{sel}').getAttribute('aria-pressed')")
                back = None
                if card:
                    pg.click(".lc-ok")
                    pg.wait_for_timeout(400)
                    back = pg.evaluate(f"() => document.activeElement === document.querySelector('{sel}')")
                closed = not pg.evaluate("() => !!document.querySelector('.lc-card')")
                held(pg, ctx, '.tab[href$="/explore"]')
                bar = pg.evaluate(CARD18)
                where = urllib.parse.urlsplit(pg.url).path
                phone18[scheme] = {"card": card, "pressed": pressed, "closed": closed, "back": back, "bar": bar, "where": where}
                close_ctx(ctx, pg)
            ctx, pg = browser_as(b, mira, init=(FORCE18,))
            go(pg, "/social/?show=everyone", wait=700)
            sel = f'.post-card[data-post="{post18}"] .lk-heart'
            pg.tap(sel)
            pg.wait_for_timeout(800)
            tapped18 = {"pressed": pg.evaluate(f"() => document.querySelector('{sel}').getAttribute('aria-pressed')"),
                        "card": pg.evaluate("() => !!document.querySelector('.lc-card')")}
            pg.tap(sel)       # and back, as it was
            pg.wait_for_timeout(600)
            close_ctx(ctx, pg)
            badp = {k: v for k, v in phone18.items()
                    if not (v["card"] and v["card"]["name"] == "Like" and v["card"]["line"] == TABLE["Like"] and v["card"]["ok"]
                            and v["card"]["arrow"] <= 1 and v["pressed"] == "false" and v["closed"] and v["back"]
                            and v["bar"] and v["bar"]["name"] == "Gallery" and v["bar"]["line"] == TABLE["Gallery"]
                            and v["bar"]["arrow"] <= 1 and v["where"] == "/social/")}
            check("a phone, light and dark: held half a second, the heart's card opens over it (its name, its sentence, More"
                  " and Got it; its arrow on the heart) and the lift does not like it; Got it puts it away and gives the"
                  " heart its focus back, as the editors' cards do; held, the bar's Gallery opens its card and does not"
                  " leave Home; a quick tap still likes",
                  len(phone18) == 2 and not badp and tapped18 == {"pressed": "true", "card": False},
                  json.dumps({"bad": badp, "tap": tapped18})[:900])
            inks = {f"desk {k}": v["card"]["ink"][:3] for k, v in desk18.items() if v["card"]}
            inks.update({f"phone {k}": v["card"]["ink"] for k, v in phone18.items() if v["card"]})
            check("...its words read, light and dark: its name, its sentence and More 4.5:1 and more on the card, Got it white"
                  " on the purple 4.5:1 and more",
                  len(inks) == 4 and all(all(x is not None and x >= 4.5 for x in v) for v in inks.values()), json.dumps(inks))
            # 4. MORE is How it works; and THE SWITCH: the editors' Help cards, off, keeps every card shut.
            ctx, pg = browser_as(b, mira, init=(FORCE18,))
            go(pg, "/social/?show=everyone", wait=700)
            held(pg, ctx, f'.post-card[data-post="{post18}"] .rp-btn')
            more18 = None
            if pg.evaluate("() => !!document.querySelector('.lc-more')"):
                try:
                    with pg.expect_navigation(timeout=10000):
                        pg.click(".lc-more")
                    more18 = urllib.parse.urlsplit(pg.url).path
                except Exception:  # noqa: BLE001 -- More that goes nowhere is the row's to say
                    more18 = "nowhere"
            go(pg, "/social/?show=everyone", wait=700)
            pg.evaluate("() => localStorage.setItem('skribl.learncard.off.v1', '1')")
            go(pg, "/social/?show=everyone", wait=700)
            held(pg, ctx, f'.post-card[data-post="{post18}"] .db-pen')
            off18 = {"hold": pg.evaluate("() => !!document.querySelector('.lc-card')"),
                     "on": pg.evaluate("() => SkriblLearnCard.on()")}
            pg.evaluate("() => localStorage.removeItem('skribl.learncard.off.v1')")
            close_ctx(ctx, pg)
            check("More goes to How it works; and with the editors' Help cards off (one switch, its one key), a hold opens no"
                  " card here either",
                  more18 == "/social/how" and off18 == {"hold": False, "on": False}, json.dumps({"more": more18, "off": off18}))
            # A MOUSE KEEPS ITS OWN MENU on a link that has a card (the mark, the rail's tabs): Open in a new tab is
            # the mouse's; only a finger's long press is kept from the system's.
            ctx, pg = browser_as(b, mira, screen="desk", init=(FORCE18,))
            go(pg, "/social/?show=everyone", wait=700)
            pg.evaluate("() => { window.__cm = []; window.addEventListener('contextmenu', e => window.__cm.push(e.defaultPrevented)); }")
            pg.locator(".brand >> visible=true").first.click(button="right")
            pg.locator('.tab[href$="/explore"] >> visible=true').first.click(button="right")
            pg.wait_for_timeout(200)
            menu18 = pg.evaluate("() => window.__cm")
            pg.keyboard.press("Escape")
            close_ctx(ctx, pg)
            check("...and a mouse keeps its own menu on a link that has a card (the mark, the rail's Gallery): a right-click"
                  " is not kept from it", menu18 == [False, False], json.dumps(menu18))
            check("(setup) a post with a drawing, made for it", st18 == 200, str(st18))
        except Exception as exc:  # noqa: BLE001
            stopped(18, exc)

    if part(20, "the splash on a desk: a person's first visit to Home plays the first-time show, once; a click skips it;"
                " only on Home; never on a phone; never for automation unless it asks"):
        # THE OWNER, Dec 11: "It should show blooby with spotlight on first visit on desktop" (splash-boot.js, A PERSON'S
        # FIRST VISIT ON A DESK). A person is a browser that does not say it is automation: navigator.webdriver false,
        # stood in for here by an init script. A later visit is a new tab of the same browser (its own sessionStorage,
        # the same localStorage), so "once" is held across visits and not by the tab's own launch.
        try:
            PERSON20 = "Object.defineProperty(Navigator.prototype, 'webdriver', { get: () => false });"
            READ20 = r"""() => ({ cls: document.documentElement.className.split(/\s+/)
                .filter(c => c.startsWith('is-splash') || c === 'is-app').sort(),
              seen: localStorage.getItem('blooby.splash.v1') })"""
            FIRST20 = ["is-splash-first", "is-splashing"]
            ctx, pg = browser_as(b, None, screen="desk", scheme="dark", init=(PERSON20,))
            pg.goto(BASE + "/social/")
            first20 = pg.evaluate(READ20)
            painted20 = pg.evaluate("""() => { const s = document.getElementById('bloobySplash');
              return !!s && getComputedStyle(s).display !== 'none' && s.getBoundingClientRect().width >= innerWidth - 1; }""")
            pg.wait_for_function("() => !document.documentElement.classList.contains('is-splashing')", timeout=12000)
            after20 = pg.evaluate(READ20)
            later = ctx.new_page()
            later.goto(BASE + "/social/")
            later20 = later.evaluate(READ20)
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, None, screen="desk", init=(PERSON20,))
            pg.goto(BASE + "/social/")
            pg.wait_for_timeout(1200)
            pg.mouse.click(640, 430)
            pg.wait_for_timeout(900)
            skipped20 = pg.evaluate(READ20)
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, None, screen="desk", init=(PERSON20,))
            pg.goto(BASE + "/social/explore")
            elsewhere20 = pg.evaluate(READ20)
            pg.goto(BASE + "/social/")
            home20 = pg.evaluate(READ20)
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, None, screen="phone", init=(PERSON20,))
            pg.goto(BASE + "/social/")
            phone20 = pg.evaluate(READ20)
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, None, screen="desk")
            pg.goto(BASE + "/social/")
            bot20 = pg.evaluate(READ20)
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, None, screen="desk", init=("window.__bloobySplashDesk = true;",))
            pg.goto(BASE + "/social/")
            asked20 = pg.evaluate(READ20)
            close_ctx(ctx, pg)
            check("A PERSON'S FIRST VISIT TO HOME ON A DESK (the owner, Dec 11: \"It should show blooby with spotlight on first"
                  " visit on desktop\"): the first-time show plays over the whole window (a tab, not the app), goes by itself"
                  " and is remembered; a later visit, in a new tab of the same browser, has none",
                  first20["cls"] == FIRST20 and painted20 and after20 == {"cls": [], "seen": "1"} and later20["cls"] == [],
                  json.dumps({"first": first20, "painted": painted20, "after": after20, "later": later20}))
            check("...a click skips it, and that is remembered too", skipped20 == {"cls": [], "seen": "1"}, json.dumps(skipped20))
            check("...only on Home, so a shared link never waits behind it: a first visit to the Gallery has none, and Home"
                  " after it plays it", elsewhere20 == {"cls": [], "seen": None} and home20["cls"] == FIRST20,
                  json.dumps({"gallery": elsewhere20, "then Home": home20}))
            check("...never on a phone (a touch screen), and never for automation unless it asks (every suite's browser is a"
                  " desk's tab): window.__bloobySplashDesk asks",
                  phone20["cls"] == [] and bot20["cls"] == [] and asked20["cls"] == FIRST20,
                  json.dumps({"phone": phone20, "automation": bot20, "asked": asked20}))
        except Exception as exc:  # noqa: BLE001
            stopped(20, exc)

    if part(10, "no page errors, no console errors and no CSP violations"):
        try:
            check("no page errors, no console errors and no CSP violations, in every browser the suite opened",
                  not ERRS, f"{len(ERRS)}: {ERRS[:4]}")
        except Exception as exc:  # noqa: BLE001
            stopped(10, exc)
    b.close()

bad = [(n, d) for ok, n, d in results if not ok]
print("\n" + "=" * 62)
print(f"{len(results) - len(bad)}/{len(results)} passed"
      + (("  FAILURES: " + "; ".join(n for n, _ in bad)) if bad else ""))
sys.exit(1 if bad else 0)
