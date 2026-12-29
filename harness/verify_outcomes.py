#!/usr/bin/env python3
"""A button tells its outcome, where the person who pressed it can see it.

THE OWNER, Dec 25, 2026, with a picture of their own post's ⋯ on their phone:
"When you click copy link or copy drawing link it should say copied somewhere.
If you click a button it should tell you its outcome unless it's a link."

It was said, in a line at the very foot of that menu, under Delete: about 390px
below the bottom of the owner's screen. No check had ever asked where. And a
practice Blooby pressed button by button that evening found the same line
holding what did not go: Edit post with no signal, and the three "Who can…"
pills.

Driven through the demo's own server in the owner's phone's own frame
(harness/tools/ownphone.py: 402 by 812, the home bar's 34px kept at the foot),
by a finger:

  1. A LINK COPIED SAYS SO IN ITS OWN ROW (the owner's pick, B, the same
     evening: "Copied", in the violet ink, the menu staying where it is): a
     post's and its drawing's, on Home and on its own page, yours and
     somebody's; a comment's; Share… where the browser has no share sheet; the
     Studio's player, on its button, and a released piece's menu. The
     clipboard holds the right address, the words are painted on the glass,
     nothing beside them moves, and two seconds on the row is itself again.
     One says it at a time: the one on the clipboard.
  2. WHERE THE BROWSER WON'T COPY, the menu stays and says the link itself, in
     view wherever the menu is scrolled, in one place, over nothing.
  3. WITH NO SIGNAL, each row of your own post's ⋯ says it did not go, in view.
  4. EVERY BUTTON of every ⋯ (your post's, somebody's, a comment's of each, a
     person's, a piece of work's, a released piece's, a letter's) and one of
     each kind on the site's pages, pressed on a page of its own: it says
     something painted on the glass, or opens something, or goes somewhere, or
     it or the page changes. A menu that only goes away has told nobody
     anything.
  5. THE INSTRUMENT, shown a button that does nothing and one whose words land
     off the glass, says so of both.

What it does not press: signing out (it would end the walk), the player's own
small bar (verify_inline), and inside the Pad and Flip.

OUTCOMES_PART=<n>[,<m>] runs those sections only.
"""
import json
import math
import os
import re
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from http.cookiejar import CookieJar
from pathlib import Path

import owndb
from assertions import make_check

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
sys.path.insert(0, str(ROOT / "harness" / "tools"))
import ownphone  # noqa: E402

ONLY = {x.strip() for x in os.environ.get("OUTCOMES_PART", "").split(",") if x.strip()}
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if ONLY and str(n) not in ONLY:
        return False
    print(f"\nOUTCOMES {n} — {label}")
    return True


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence that a button tells its outcome.")
    raise SystemExit(77)
try:
    import webauthn  # noqa: F401  -- the site's own dependency (constraints.txt)
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc} (pip install -r constraints.txt --require-hashes)")
    raise SystemExit(77)


# ---- the demo's own server, with what the site's people need -------------------
def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


TMP = tempfile.mkdtemp(prefix="outcomes-")
OWN = owndb.fresh(os.path.join(TMP, "site.db"))
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=OWN.url, SECRET_KEY="verify-outcomes-" + secrets.token_hex(8),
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
    except Exception:  # noqa: BLE001 -- not up yet
        time.sleep(0.25)
else:
    print(f"server on {PORT} did not answer; {open(LOG).read()[-800:]}")
    raise SystemExit(1)

_addr = [0]


def address():
    _addr[0] += 1
    return f"10.{190 + _addr[0] // 250}.{_addr[0] % 250}.9"


def cli(*args):
    out = subprocess.run([sys.executable, "-m", "flask", "--app", "app", "social", *args, "--base", BASE],
                         cwd=ROOT, env=ENV, capture_output=True, text=True, timeout=120)
    return out.stdout.strip().splitlines()[-1] if out.returncode == 0 else None


def drawing(seed=0, n=40):
    pts = [{"x": round(408 + math.cos((i + seed) / 9) * (30 + i * 3), 1), "y": round(306 + math.sin((i + seed) / 9) * (30 + i * 3), 1),
            "color": "#7c5cff", "size": 6 + (i % 4), "t": i * 30, "start": i == 0} for i in range(n)]
    return {"version": 2, "schemaVersion": 2, "playbackMode": "replay", "canvasSize": {"cssWidth": 816, "cssHeight": 612},
            "frames": [{"strokes": pts, "strokeGroups": [len(pts)], "background": {"color": "#f6f2ea"}}]}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **kw):
        return None


class Person:
    """Somebody who joined through an invite, with a passkey of their own; and their requests without a browser."""

    def __init__(self, b, handle, name):
        self.handle, self.xff, self.token = handle, address(), None
        self.ctx = b.new_context(extra_http_headers={"X-Forwarded-For": self.xff}, viewport={"width": 402, "height": 874})
        pg = self.ctx.new_page()
        cdp = self.ctx.new_cdp_session(pg)
        cdp.send("WebAuthn.enable")
        cdp.send("WebAuthn.addVirtualAuthenticator", {"options": {
            "protocol": "ctap2", "transport": "internal", "hasResidentKey": True, "hasUserVerification": True,
            "isUserVerified": True, "automaticPresenceSimulation": True}})
        pg.goto((BASE + "/join#" + FIRST) if not PEOPLE else cli("invite"))
        pg.wait_for_function("() => { const c = document.querySelector('[data-link]'); return !!c && !c.classList.contains('is-checking'); }", timeout=15000)
        pg.fill("#joinName", name)
        pg.fill("#joinHandle", handle)
        pg.check("#joinAge")
        with pg.expect_navigation(timeout=20000):
            pg.click("form[data-passkey] button[type=submit]")
        PEOPLE[handle] = self
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()), _NoRedirect())

    def ask(self, path, body=None):
        h = {"X-Forwarded-For": self.xff, "Cookie": "; ".join(f"{c['name']}={c['value']}" for c in self.ctx.cookies(BASE))}
        if body is not None:
            h.update({"Content-Type": "application/json", "Origin": BASE, "X-Social-CSRF": self.token or ""})
        req = urllib.request.Request(BASE + path, data=None if body is None else json.dumps(body).encode(), headers=h, method="GET" if body is None else "POST")
        try:
            with self.op.open(req, timeout=60) as r:
                st, text = r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            st, text = e.code, e.read().decode("utf-8", "replace")
        if body is None:
            m = re.search(r'<meta name="social-csrf" content="([^"]+)"', text)
            self.token = m.group(1) if m else self.token
            return st, text
        try:
            return st, json.loads(text)
        except ValueError:
            return st, text

    def send(self, path, body, key=None):
        self.ask("/")
        st, j = self.ask(path, body)
        if st != 200:
            print(f"  ({self.handle} {path}: {st} {str(j)[:160]})")
        return j.get(key) if st == 200 and key and isinstance(j, dict) else st

    def draft(self, title, payload):
        """A piece of work kept in the Studio, as the editors' Save keeps one."""
        self.ctx.request.get(BASE + "/api/skribls?limit=1")
        tok = next((c["value"] for c in self.ctx.cookies(BASE) if c["name"] == "skribl_csrf"), "")
        r = self.ctx.request.post(BASE + "/api/drafts", data=json.dumps({"kind": "pad", "title": title, "payload": payload, "thumbnail": None}),
                                  headers={"Content-Type": "application/json", "X-Skribl-CSRF": tok})
        return r.json().get("id") if r.ok else None


PEOPLE = {}

# ---- the instrument: what a press told, and whether it was on the glass --------
NOSHARE = "Object.defineProperty(Navigator.prototype, 'share', { value: undefined, configurable: true, writable: true });"
# Every line that speaks, with its words and whether they are PAINTED (their first and last rows both: what is at
# those points is the line itself; a toast lets a tap through, so it is told to take one while it is asked). Every
# sheet that is up. The page's own words, without the sheets' and the toast's.
LOOK = """() => {
  const mu = document.querySelector('.mu-toast'); if (mu) mu.style.pointerEvents = 'auto';
  const on = (el) => { const r = document.createRange(); r.selectNodeContents(el); const q = r.getBoundingClientRect(); if (q.width < 2 || q.height < 4) return false;
    return [q.top + 2, q.bottom - 2].every(y => { const at = document.elementFromPoint(q.left + q.width / 2, y); return !!at && (at === el || el.contains(at)); }); };
  const says = [...document.querySelectorAll('[role=status], [role=alert], [aria-live]')].filter(e => !e.hidden && !e.closest('.sr') && e.getClientRects().length && e.textContent.trim())
    .map(e => { const w = e.querySelector('.mu-toast-words') || e, t = e.closest('.mu-toast') || e; return [w.textContent.replace(/\\s+/g, ' ').trim(), +getComputedStyle(t).opacity > 0.5 && on(w)]; });
  if (mu) mu.style.pointerEvents = '';
  const up = [...document.querySelectorAll('.make.is-open, .st-view.is-open, [role=dialog]')].filter(e => e.getClientRects().length && !e.closest('[hidden]')).map(e => e.id || e.getAttribute('aria-labelledby') || e.className);
  const main = document.querySelector('main') || document.body;
  return { says, up, url: location.pathname + location.search, words: main.innerText.replace(/\\s+/g, ' ') }; }"""
SELF = """(n) => { const b = document.querySelector('[data-press="' + n + '"]'); return b && [b.textContent.replace(/\\s+/g, ' ').trim(),
  b.getAttribute('aria-pressed'), b.getAttribute('aria-checked'), b.getAttribute('aria-label'), b.className, b.disabled].join('|'); }"""
# The buttons somebody could press: numbered, each with its kind (its data- names), so one of each kind is pressed on a page.
MARK = """(root) => { let n = 0; const out = [];
  (root ? document.querySelector(root) : document).querySelectorAll('button, [role=button]:not(a), summary').forEach(b => {
    if (!b.checkVisibility({ opacityProperty: true, visibilityProperty: true }) || b.disabled || b.closest('[hidden], [inert]')) return;
    if (b.closest('.skribl-inline') && !b.matches('.skribl-inline')) return;                    // the player's own bar
    if ((b.hasAttribute('data-choice') || b.hasAttribute('data-bold')) && b.getAttribute('aria-pressed') === 'true') return;     // what is chosen already
    if (/Sign out/.test(b.textContent)) return;
    b.setAttribute('data-press', ++n);
    out.push([n, (b.getAttribute('aria-label') || b.textContent).replace(/\\s+/g, ' ').trim().slice(0, 44),
              [...b.attributes].filter(a => a.name.startsWith('data-') && !/^data-(press|tip|was|lc-)/.test(a.name)).map(a => a.name + (/-act$|^data-(rp|choice)$/.test(a.name) ? '=' + a.value : '')).sort().join(' ') + '.' + String(b.className).split(' ')[0]]); });
  return out; }"""


def phone(b, who, scheme="light", init=None):
    """`who`'s phone, as Blooby's app frames a page on it."""
    ctx = b.new_context(color_scheme=scheme, permissions=["clipboard-read", "clipboard-write"],
                        extra_http_headers={"X-Forwarded-For": who.xff}, **dict(ownphone.SCREEN, device_scale_factor=1))
    ownphone.dress(ctx)
    ctx.add_init_script(NOSHARE)
    if init:
        ctx.add_init_script(init)
    ctx.add_cookies([{k: v for k, v in c.items() if k in ("name", "value", "domain", "path", "httpOnly", "sameSite", "secure", "expires")}
                     for c in who.ctx.cookies(BASE)])
    pg = ctx.new_page()
    pg.set_default_timeout(6000)
    pg.errs = []
    pg.on("pageerror", lambda e: pg.errs.append(f"{pg.at}: {e} {(e.stack or '').splitlines()[1:2]}"[:300]))
    pg.at = ""
    ownphone.frame(pg)
    return ctx, pg


def still(pg, sel, ms=1500):
    """Until `sel` has stopped where it is (a sheet rising, a page scrolled to it)."""
    pg.evaluate("""([s, ms]) => new Promise(done => { const t0 = performance.now(); let was = '', n = 0; const go = () => { const e = document.querySelector(s), r = e && e.getBoundingClientRect(),
      now = r ? r.top + ',' + r.left : 'none'; n = now === was ? n + 1 : 0; was = now; if (n >= 4 || performance.now() - t0 > ms) done(); else requestAnimationFrame(go); }; go(); })""", [sel, ms])


def open_menu(pg, path, doors):
    """`path`, and each of `doors` pressed in turn: a list of (what to press, the sheet it raises)."""
    pg.goto(BASE + path, wait_until="load")
    pg.wait_for_function("() => document.readyState === 'complete' && !!window.SocialSheet", timeout=15000)
    pg.wait_for_timeout(200)
    for sel, sheet in doors:
        b = pg.locator(sel).first
        b.scroll_into_view_if_needed()
        still(pg, sel)
        b.tap()
        pg.wait_for_function("(s) => { const e = document.querySelector(s); return !!e && e.classList.contains('is-open') && e.getClientRects().length > 0; }", arg=sheet, timeout=8000)
        still(pg, sheet + " [role=dialog]")


def told(pg, n, act=None, ms=1700):
    """The button numbered `n` pressed: what it told. {"said", "unseen", "went", "opened", "itself", "page"}; {} is a silence."""
    sel = f'[data-press="{n}"]'
    b = pg.locator(sel)
    b.scroll_into_view_if_needed()
    still(pg, sel)
    was, me = pg.evaluate(LOOK), pg.evaluate(SELF, n)
    pg.at = f"{urllib.parse.urlsplit(pg.url).path} {(me or '').split('|')[0][:40]}"      # (what was being pressed, for an error of the page's own)
    (act or b.tap)()
    said, unseen, out, t0 = set(), set(), {}, time.time()
    while time.time() - t0 < ms / 1000:
        pg.wait_for_timeout(90)
        try:
            now = pg.evaluate(LOOK)
            mine = pg.evaluate(SELF, n)
        except Exception:  # noqa: BLE001 -- the page is on its way to another
            pg.wait_for_load_state("load")
            out["went"] = urllib.parse.urlsplit(pg.url).path
            break
        had = {w for w, _ in was["says"]}
        said |= {w for w, seen in now["says"] if seen and w not in had}
        unseen |= {w for w, seen in now["says"] if not seen and w not in had}
        if now["url"] != was["url"]:
            out["went"] = now["url"]
        up = [x for x in now["up"] if x not in was["up"]]
        if up:
            out["opened"] = up[0]
        if mine is not None and mine != me:
            out["itself"] = True
        if now["words"] != was["words"]:
            out["page"] = True
        # Words still on their way in are waited for: what else has changed may be the sheet going down. "Deleting…" is not an outcome.
        if any(not w.endswith("…") for w in said) or out.get("went") or out.get("opened") or (out.get("itself") and not unseen):
            break
    said = {w for w in said if not w.endswith("…")}
    if said:
        out["said"] = sorted(said)
    if unseen - said:
        out["unseen"] = sorted(unseen - said)
    return out


def tells(got):
    """Whether somebody who pressed it knows. (Words off the glass are not known, whatever else changed.)"""
    return bool(got.get("said") or got.get("went") or got.get("opened") or ((got.get("itself") or got.get("page")) and not got.get("unseen")))


def number(pg, sel):
    return pg.evaluate("(s) => { const b = document.querySelector(s); if (!b) return 0; b.setAttribute('data-press', '900'); return 900; }", sel)


def walk(pg, name, path, doors=(), root=None, seen=None, after=None):
    """Every button in `root` (or on the page: one of each kind, `seen` kept from page to page), each on a page of its own;
    those that take the thing away last. `after`: what puts back what a press changed for the ones that follow."""
    open_menu(pg, path, doors)
    out = {}
    for n, label, kind in sorted(pg.evaluate(MARK, root), key=lambda r: bool(re.match("Delete|Remove from|Take", r[1]))):
        if seen is not None:
            if kind in seen:
                continue
            seen.add(kind)
        try:
            open_menu(pg, path, doors)
            pg.evaluate(MARK, root)
            try:
                pg.locator(f'[data-press="{n}"]').tap(trial=True, timeout=1500)
            except Exception:  # noqa: BLE001 -- not where a finger could reach it: nobody can press it either
                continue
            out[f"{n} {label} [{kind}]"] = told(pg, n)
            if after:
                after(label)
        except Exception as e:  # noqa: BLE001 -- a press that could not be made is a row that says so
            out[f"{n} {label} [{kind}]"] = {"could not be pressed": str(e).splitlines()[0][:120]}
    print(f"     {name}: {len(out)} pressed; " + "; ".join(f"{k.split(' [')[0]}: {(v.get('said') or [''])[0] or ', '.join(v) or 'NOTHING'}" for k, v in out.items())[:1500])
    return out


with sync_playwright() as p:
    b = p.chromium.launch()
    una, mira = Person(b, "una", "Una Reyes"), Person(b, "mira", "Mira Lopez")
    una.ask("/@mira")
    una.ask("/@mira/follow", {"following": True})
    mira.ask("/@una")
    mira.ask("/@una/follow", {"following": True})
    P1 = una.send("/posts", {"words": "A walk by the harbour", "payload": drawing(1)}, "post")
    ART = una.send("/posts", {"art": True, "title": "Lanterns", "payload": drawing(2)}, "post")
    P2 = mira.send("/posts", {"words": "Slow snail", "payload": drawing(3)}, "post")
    C1 = una.send(f"/p/{P2}/comments", {"words": "Lovely, this one"}, "comment")
    C2 = mira.send(f"/p/{P1}/comments", {"words": "I know that light"}, "comment")
    C3 = mira.send(f"/p/{P1}/comments", {"words": "And that gull"}, "comment")
    WORK = una.draft("Half a boat", drawing(4))
    L1 = mira.send("/letters", {"to": "una", "payload": drawing(5)}, "letter")
    check("the people, their posts, comments, work and letter are there", all((P1, ART, P2, C1, C2, C3, WORK, L1)), str((P1, ART, P2, C1, C2, C3, WORK, L1)))
    HOME, POST, CM = ".post-card[data-post='%s'] [data-post-menu]", ".post-page [data-post-menu]", ".cm[data-comment='%s'] [data-cm-menu]"
    MINE = [(HOME % P1, "#postSheet")]

    if part(1, "a link copied says so, in its own row"):
        # What a row is: its words, whether they are painted, their ink and its icon's; and where every row of its sheet stands.
        ROW = """(s) => { const b = document.querySelector(s), w = b.querySelector('.mu-words b') || b.querySelector('span'), ic = b.querySelector('svg'), r = document.createRange(); r.selectNodeContents(w);
          const q = r.getBoundingClientRect(), at = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2), room = b.closest('[role=dialog]') || document.querySelector('.st-view');
          const probe = document.createElement('i'); probe.style.color = 'var(--accent-ink)'; room.append(probe); const violet = getComputedStyle(probe).color; probe.remove();
          const spoken = room.querySelector('[data-copied-spoken]');
          return { words: w.textContent.trim(), painted: !!at && b.contains(at), violet: getComputedStyle(w).color === violet && getComputedStyle(ic).color === violet, spoken: spoken ? spoken.textContent : null,
                   tops: [...room.querySelectorAll('.post-act, .st-acts > *')].filter(e => e.getClientRects().length).map(e => { const x = e.getBoundingClientRect(); return [x.left, x.top, x.width, x.height].map(v => Math.round(v * 2) / 2).join(','); }).join(' '),
                   up: room.closest('.is-open') !== null }; }"""
        STUDIO = [("a.st-out[data-piece]", ".st-view")]
        places = [("your post's, on Home", "/", MINE, "#postSheet [data-act=copy]", f"/p/{P1}", "Copied", "Link copied."),
                  ("its drawing's", "/", MINE, "#postSheet [data-act=copy-art]", "/s/", "Copied", "Drawing link copied."),
                  ("somebody's post's", "/", [(HOME % P2, "#postSheet")], "#postSheet [data-act=copy]", f"/p/{P2}", "Copied", "Link copied."),
                  ("a post's own page's", f"/p/{P1}", [(POST, "#postSheet")], "#postSheet [data-act=copy]", f"/p/{P1}", "Copied", "Link copied."),
                  ("Share…, with no share sheet", "/", MINE, "#postSheet [data-act=share]", f"/p/{P1}", "Link copied", "Link copied."),
                  ("a comment's", f"/p/{P2}", [(CM % C1, "#commentSheet")], "#commentSheet [data-cm-act=copy]", C1 or "-", "Copied", "Link copied."),
                  ("a comment's Share…", f"/p/{P1}", [(CM % C2, "#commentSheet")], "#commentSheet [data-cm-act=share]", C2 or "-", "Link copied", "Link copied."),
                  ("the Studio's player", "/studio", STUDIO, ".st-view [data-studio-copy]", f"/p/{ART}", "Copied", "Link copied."),
                  ("a released piece's Share…", "/studio", STUDIO + [(".st-view [data-piece-menu]", "#studioPieceSheet")], "#studioPieceSheet [data-piece-act=share]", f"/p/{ART}", "Link copied", "Link copied.")]
        for scheme in ("light", "dark"):
            ctx, pg = phone(b, una, scheme)
            got = {}
            for name, path, doors, sel, want, words, spoken in places:
                open_menu(pg, path, doors)
                pg.evaluate("() => navigator.clipboard.writeText('nothing yet')")
                if doors is STUDIO:      # (the player grows out of its tile, and its words come once it has landed)
                    pg.wait_for_selector(".st-view-panel.is-landed", timeout=8000)
                    pg.wait_for_timeout(400)
                pg.locator(sel).scroll_into_view_if_needed()
                still(pg, sel)
                was = pg.evaluate(ROW, sel)
                t = told(pg, number(pg, sel))
                pg.wait_for_timeout(250)
                now = pg.evaluate(ROW, sel)
                clip = pg.evaluate("() => navigator.clipboard.readText()")
                pg.wait_for_timeout(2100)
                then = pg.evaluate(ROW, sel)
                row = sel.startswith("#")      # (a row of a menu wears the violet; the player's button keeps its own ink)
                ok = {"said": now["words"] == words and now["painted"] and tells(t), "violet": now["violet"] == row, "spoken": now["spoken"] == spoken, "still up": now["up"],
                      "the address": want in clip and clip.startswith(BASE), "nothing moved": now["tops"] == was["tops"], "itself again": [then["words"], then["tops"], then["violet"]] == [was["words"], was["tops"], False]}
                got[name] = "yes" if all(ok.values()) else [k for k, v in ok.items() if not v] + [t, now, clip]
            check(f"{scheme}: copied from a post, its drawing, a comment, the Studio's player, and by Share… with no share sheet: the address is on the clipboard, the row itself says"
                  " so, painted, a menu's in the violet ink and still up, nothing beside it moves, and two seconds on it is itself again", all(v == "yes" for v in got.values()), json.dumps(got, ensure_ascii=False)[:1500])
            if scheme == "dark":
                check("no page errors", not pg.errs, str(pg.errs[:3]))
                ctx.close()
                continue
            # One at a time, and a menu raised for another post finds its rows as they were.
            open_menu(pg, "/", MINE)
            NAMES = "() => ['copy', 'copy-art', 'share'].map(a => { const b = document.querySelector('#postSheet [data-act=' + a + ']'); return (b.querySelector('.mu-words b') || b.querySelector('span')).textContent.trim(); })"
            pg.locator("#postSheet [data-act=copy]").tap()
            pg.wait_for_timeout(300)
            first = pg.evaluate(NAMES)
            pg.locator("#postSheet [data-act=copy-art]").tap()
            pg.wait_for_timeout(300)
            second, clip = pg.evaluate(NAMES), pg.evaluate("() => navigator.clipboard.readText()")
            pg.locator("#postSheet [data-act=copy-art]").tap()      # pressed again: said again, for its two seconds
            pg.wait_for_timeout(1500)
            again = pg.evaluate(NAMES)
            pg.evaluate("() => document.querySelector('#postSheet .make-grip').click()")
            pg.locator(HOME % P2).first.evaluate("(e) => e.click()")
            other = pg.evaluate(NAMES)
            plain = ["Copy link", "Copy drawing link", "Share…"]
            check("one says it at a time, the one on the clipboard; pressed again it says it again; and a menu raised for another post at once has its own names",
                  first == ["Copied"] + plain[1:] and second == [plain[0], "Copied", plain[2]] and "/s/" in clip and again == second and other == plain, f"{first}, {second}, {clip}, {again}, {other}")
            ctx.close()
        # A desk's toast, which says what the other rows did: as wide as its words, and they stand in its middle.
        dctx = b.new_context(viewport={"width": 1280, "height": 800}, permissions=["clipboard-read", "clipboard-write"], extra_http_headers={"X-Forwarded-For": una.xff})
        dctx.add_cookies([{k: v for k, v in c.items() if k in ("name", "value", "domain", "path", "httpOnly", "sameSite", "secure", "expires")} for c in una.ctx.cookies(BASE)])
        q = dctx.new_page()
        q.goto(BASE + "/", wait_until="load")
        q.wait_for_function("() => !!window.SocialToast")
        q.evaluate("() => SocialToast.rise('Deleted.', { plain: true })")
        q.wait_for_timeout(700)
        ROOM = """() => { const t = document.querySelector('.mu-toast').getBoundingClientRect(), r = document.createRange(); r.selectNodeContents(document.querySelector('.mu-toast-words'));
          const w = r.getBoundingClientRect(); return [w.left - t.left, t.right - w.right].map(x => Math.round(x * 10) / 10); }"""
        room = q.evaluate(ROOM)
        check("a desk's toast with no Undo has the same room either side of its words", abs(room[0] - room[1]) <= 1.0, f"room {room}")
        # The Studio's stage on a desk.
        q.goto(BASE + "/studio", wait_until="load")
        q.locator("a.st-out[data-piece]").first.click()
        q.wait_for_selector("[data-studio-easel] [data-studio-copy]", timeout=8000)
        q.wait_for_timeout(900)
        ACTS = "() => [...document.querySelectorAll('[data-studio-easel] .st-acts > *')].map(e => { const r = e.getBoundingClientRect(); return [e.textContent.trim(), Math.round(r.left * 2) / 2, Math.round(r.width * 2) / 2]; })"
        was = q.evaluate(ACTS)
        q.locator("[data-studio-easel] [data-studio-copy]").click()
        q.wait_for_timeout(250)
        now = q.evaluate(ACTS)
        q.wait_for_timeout(2100)
        then = q.evaluate(ACTS)
        check("the Studio's stage on a desk: Copy link says Copied and keeps its width, so nothing beside it moves", [x[1:] for x in now] == [x[1:] for x in was] and "Copied" in [x[0] for x in now] and then == was,
              f"{was}, {now}, {then}")
        dctx.close()

    if part(2, "where the browser won't copy, the link itself, in view"):
        ctx, pg = phone(b, una, init="Object.defineProperty(navigator, 'clipboard', { value: { writeText: () => Promise.reject(new Error('no')), readText: () => Promise.resolve('') } });")
        got = {}
        SPOT = """(s) => { const e = document.querySelector(s), sh = e.closest('[role=dialog]'), r = e.getBoundingClientRect(), q = sh.getBoundingClientRect();
          const at = (y) => { const x = document.elementFromPoint(r.left + r.width / 2, y); return !!x && (x === e || e.contains(x)); };
          return { bottom: Math.round(r.bottom), 'to the sheet\\'s foot': [r.top + 3, r.bottom - 3, q.bottom - 4].every(at), scrolled: Math.round(sh.scrollTop), of: Math.round(sh.scrollHeight - sh.clientHeight) }; }"""
        for name, path, doors, sel, line, url in (("a post's", "/", MINE, "#postSheet [data-act=copy]", "[data-post-say]", f"/p/{P1}"),
                                                  ("a comment's", f"/p/{P2}", [(CM % C1, "#commentSheet")], "#commentSheet [data-cm-act=copy]", "[data-cm-sheet-say]", C1 or "-")):
            open_menu(pg, path, doors)
            t = told(pg, number(pg, sel))
            here = pg.evaluate(SPOT, line)
            pg.evaluate("(s) => { const sh = document.querySelector(s).closest('[role=dialog]'); sh.scrollTop = sh.scrollHeight; }", line)
            pg.wait_for_timeout(150)
            there = pg.evaluate(SPOT, line)
            got[name] = {"said": bool(t.get("said")) and url in t["said"][0], "as pressed": here, "scrolled to its end": there}
        long_ = got["a post's"]["as pressed"]
        check("the menu stays, and the link to copy is on the glass as it is pressed and with the menu scrolled to its end: in one place, on the sheet's own paper to its foot",
              all(v["said"] and v["as pressed"]["to the sheet's foot"] and v["scrolled to its end"]["to the sheet's foot"]
                  and abs(v["as pressed"]["bottom"] - v["scrolled to its end"]["bottom"]) <= 1 for v in got.values())
              and long_["scrolled"] < long_["of"] - 100, json.dumps(got))
        ctx.close()

    if part(3, "with no signal, each row says it did not go"):
        ctx, pg = phone(b, una)
        got = {}
        for sel in ("[data-act=edit]", "[data-act=bookmark]", "[data-act=pin]", "[data-act=quiet]", "[data-who-card] [data-choice=nobody]",
                    "[data-comment-by-card] [data-choice=nobody]", "[data-quote-by-card] [data-choice=nobody]"):
            open_menu(pg, "/", MINE)
            n = number(pg, "#postSheet " + sel)
            ctx.set_offline(True)
            t = told(pg, n)
            ctx.set_offline(False)
            got[sel] = t.get("said") or t
        check("Edit post, Bookmark, Pin, Quiet and the three Who can… pills, each pressed with the signal gone: each says it, on the glass",
              all(isinstance(v, list) and re.search(r"didn’t reach us|Couldn’t open it", v[0]) for v in got.values()), json.dumps(got, ensure_ascii=False))
        ctx.close()

    if part(4, "every button, pressed"):
        ctx, pg = phone(b, una)
        everything = {}

        def heard(label):
            # (What is muted, or hidden, is nowhere to press for the rows that follow.)
            if label.startswith(("Mute", "Hide from my post")):
                una.ask("/@mira")
                una.ask(*(("/@mira/unmute", {}) if label.startswith("Mute") else (f"/c/{C2}/hide", {"hidden": False})))
        for name, path, doors, root in (
                ("your post's menu", "/", MINE, "#postSheet"),
                ("somebody's post's menu", "/", [(HOME % P2, "#postSheet")], "#postSheet"),
                ("your comment's menu", f"/p/{P2}", [(CM % C1, "#commentSheet")], "#commentSheet"),
                ("somebody's comment's menu, on your post", f"/p/{P1}", [(CM % C2, "#commentSheet")], "#commentSheet"),
                ("somebody's own menu", "/@mira", [("[data-person-menu]", "#personSheet")], "#personSheet"),
                ("a piece of work's menu", "/studio", [("[data-work-menu]", "#studioWorkSheet")], "#studioWorkSheet"),
                ("a released piece's menu", "/studio", [("a.st-out[data-piece]", ".st-view"), (".st-view [data-piece-menu]", "#studioPieceSheet")], "#studioPieceSheet"),
                ("a letter's menu", "/letters/@mira", [("[data-lt-more]", "#letterSheet")], "#letterSheet")):
            try:
                for k, v in walk(pg, name, path, doors, root, after=heard).items():
                    everything[f"{name}: {k}"] = v
            except Exception as e:  # noqa: BLE001 -- a menu that did not open is a row that says so
                everything[f"{name}"] = {"did not open": str(e).splitlines()[0][:160]}
        seen = set()
        for path in ("/", f"/p/{P1}", "/@mira", "/@una", "/you", "/you/notifications", "/you/watching", "/you/posts", "/you/people", "/you/passkeys", "/you/signed-in", "/activity", "/explore", "/search", "/invites", "/letters", "/studio", "/bookmarks"):
            try:
                for k, v in walk(pg, path, path, seen=seen).items():
                    everything[f"{path}: {k}"] = v
            except Exception as e:  # noqa: BLE001
                everything[path] = {"did not open": str(e).splitlines()[0][:160]}
        quiet = {k: v for k, v in everything.items() if not tells(v)}
        check("every button of the menus, and one of each kind on the pages, tells its outcome where it can be seen", not quiet and len(everything) >= 60,
              f"{len(everything)} pressed; " + (json.dumps(quiet, ensure_ascii=False)[:1800] if quiet else "none silent, none off the glass"))
        check("no page errors on the way", not pg.errs, str(pg.errs[:3]))
        ctx.close()

    if part(5, "the instrument"):
        ctx, pg = phone(b, una)
        open_menu(pg, "/", MINE)
        PLANT = """(kind) => { const s = document.querySelector('#postSheet .post-acts'), x = document.createElement('button'); x.className = 'post-act'; x.textContent = kind; x.setAttribute('data-press', '901');
          const p = document.createElement('p'); p.setAttribute('role', 'status'); p.style.cssText = kind === 'off the glass' ? 'position:absolute;top:1400px' : ''; s.parentNode.appendChild(p);
          if (kind !== 'nothing') x.onclick = () => { p.textContent = 'Something was done.'; if (kind === 'on the glass') { p.style.cssText = 'position:fixed;top:300px;left:40px;z-index:99;background:#fff'; } };
          if (kind === 'only goes down') x.onclick = () => document.querySelector('#postSheet .make-grip').click();
          s.prepend(x); return true; }"""
        got = {}
        for kind in ("nothing", "off the glass", "only goes down", "on the glass"):
            open_menu(pg, "/", MINE)
            pg.evaluate(PLANT, kind)
            t = told(pg, 901, ms=900)
            got[kind] = [tells(t), sorted(t)]
        check("shown a button that does nothing, one whose words land off the glass and one that only puts the menu away, it calls all three a silence;"
              " and one whose words can be seen, not", [got[k][0] for k in got] == [False, False, False, True], json.dumps(got))
        ctx.close()
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{len(results) - len(bad)}/{len(results)} passed" + ("" if not bad else "  FAILURES: " + "; ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
