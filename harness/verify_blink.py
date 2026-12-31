"""A FACE THAT BLINKS (moving profile pictures: one of three ways shown to the owner on Dec 31; docs/SOCIAL-SITE.md section 174), on the site as people
use it: the demo's own server, people signed in with passkeys, a finger on the glass.

  1. THE ROW, in Your face, and its step: there once there is a face, and only when its own file has come; the face, large, a pen in its own inks as wide as its
     lines, the paper last; nothing to press until something is drawn; every part of it within reach on a small phone, one on its side and a computer.
  2. WHAT GOES: an eye drawn closed over an open one takes that one's place, ring and all, and nothing else: not the brow, the cheek, the head or the other eye.
     Undo gives it back, dot for dot. A line that touches nothing takes nothing's place; the paper's own colour paints anything out. A painted face's eye, with
     nothing painted under it, takes the colour round it, as a lid is, and leaves no hole.
  3. KEPT, BESIDE THE FACE: the face is not posted again and not a byte of it changes; the page comes back and says so.
  4. IT BLINKS: it draws itself first, as ever; then a lid comes down, the lashes on its edge, and goes up, and what is left is the very picture there was. By a
     clock that is held, every frame read.
  5. A FINGER ON IT shuts its eyes for as long as it is there; one that goes on to scroll the page is let go; a mouse the same; on your own page a tap is still
     the way to Your face.
  6. WHERE IT DOES NOT: no motion wanted, drawings that start with a tap, a small face, out of sight; and a page with no such face asks for nothing.
  7. THE FACE CHANGES: one only added to takes its closed eyes along, moved with it; a new one starts with them open; another pace draws it again, and then it
     blinks; stopped, it stops, and what was drawn is there still.
  8. REFUSED: what is not one, for another face, with no token, by nobody; one that did not arrive says why, the lines still there.
  9. SOMEBODY ANSWERING A REPORT sees all of it, and can take it off alone; an account that goes takes it along.
 10. ITS FILE LOST ON THE WAY: the face draws itself and rests; and no page, console or CSP errors anywhere.

BLINK_PART=<n>[,<m>] runs those sections only (calibration). BLINK_ENGINE=webkit asks another engine, where the finger is a mouse.
"""
import hashlib
import hmac
import importlib.util
import json
import math
import os
import re
import sys
import tempfile
import threading
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "harness"), str(ROOT / "harness" / "tools")]

from assertions import make_check  # noqa: E402
import owndb  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence a face blinks.")
    raise SystemExit(77)
import clockfilm  # noqa: E402

OWN = owndb.fresh(os.path.join(tempfile.mkdtemp(prefix="blink-"), "site.db"))
os.environ.update({"DATABASE_URL": OWN.url, "SECRET_KEY": "harness-blink-suite", "SKRIBL_CSRF_PROTECT": "1", "SKRIBL_RATE_MAX_POSTS": "1000000",
                   "SKRIBL_RATE_MAX_ATTEMPTS": "1000000", "SKRIBL_SOCIAL_HOME_HOSTS": "localhost", "BLOOBY_LOCK": "0"})
for _k in ("SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_SOCIAL"):
    os.environ.pop(_k, None)

from sqlalchemy import event  # noqa: E402
from werkzeug.serving import make_server  # noqa: E402
from app import app, db as orm  # noqa: E402
import social.security as security  # noqa: E402
from social.accounts import delete_person  # noqa: E402
from social.models import Person, new_person_id, utcnow  # noqa: E402

LIMITS = dict(security.LIMITS)
for _bucket in LIMITS:
    security.LIMITS[_bucket] = (10 ** 9, LIMITS[_bucket][1])
with app.app_context():
    orm.create_all()
SRV = make_server("127.0.0.1", 0, app, threaded=True)
threading.Thread(target=SRV.serve_forever, daemon=True).start()
BASE = f"http://localhost:{SRV.server_port}"
import logging  # noqa: E402
logging.getLogger("werkzeug").setLevel(logging.ERROR)

PART = os.environ.get("BLINK_PART", "")
ENGINE = os.environ.get("BLINK_ENGINE", "chromium")
results = []
check = make_check(results, with_detail=True)
PHONE = dict(viewport={"width": 402, "height": 812}, device_scale_factor=1, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1280, "height": 860}, device_scale_factor=1)
ERRS = []
WATCH = ("document.addEventListener('securitypolicyviolation', e => (window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));"
         "try { sessionStorage.setItem('blooby.splash.launch', '1'); localStorage.setItem('blooby.splash.v1', '1'); } catch (e) {}")


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nBLINK {n} — {label}")
    return True


def stopped(n, exc):
    """A section that cannot go on is a red row of its own, never a stop."""
    said_ = str(exc).splitlines()[0][:200] if str(exc) else ""
    check(f"section {n} ran to its end", False, f"{type(exc).__name__}: {said_}")


def db(sql, args=()):
    con = OWN.connect()
    try:
        cur = con.execute(sql, args)
        out = cur.fetchall() if sql.lstrip().lower().startswith("select") else []
        con.commit()
        return out
    finally:
        con.close()


class Someone:
    """Somebody on the site: signed in by the site's own cookie, asked for with no browser."""

    def __init__(self, handle, name, admin=False):
        with app.app_context():
            p = Person(public_id=new_person_id(), handle=handle, handle_key=handle, display_name=name, user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow(), is_admin=admin)
            orm.session.add(p)
            orm.session.commit()
            self.id, self.public_id, self.handle = p.id, p.public_id, handle
        self.sid = "blink-" + self.public_id[-12:]
        with app.test_request_context("/"):
            self.cookie = security.site().serializer.dumps({"s": self.sid, "p": self.public_id, "g": 1})
            self.token = security._b64(hmac.new(security.site().key, ("csrf|" + self.sid).encode(), hashlib.sha256).digest())
        self.c = app.test_client()
        self.c.set_cookie(security.COOKIE, self.cookie, domain="localhost")

    def api(self, method, path, body=None, token=True):
        r = self.c.open(path, method=method, json=body, headers={security.CSRF_HEADER: self.token} if token else {}, base_url=BASE)
        return [r.status_code, r.get_json(silent=True)]


def browser_as(b, who, screen="phone", scheme="light", reduced=False, init=None):
    ctx = b.new_context(color_scheme=scheme, **(PHONE if screen == "phone" else DESK), **({"reduced_motion": "reduce"} if reduced else {}))
    ctx.set_default_timeout(15000)
    ctx.add_init_script(WATCH)
    if init:
        ctx.add_init_script(init)
    if who:
        ctx.add_cookies([{"name": security.COOKIE, "value": who.cookie, "url": BASE}])
    pg = ctx.new_page()
    tag = f"{screen}/{scheme}{' reduced' if reduced else ''} as {who.handle if who else 'nobody'}"
    pg.on("pageerror", lambda e: ERRS.append(f"{tag} pageerror: {e} @ {pg.url}"))
    pg.on("console", lambda m: ERRS.append(f"{tag} console {m.type}: {m.text[:160]}") if m.type == "error" and "Failed to load resource" not in m.text else None)
    return ctx, pg


def close_ctx(ctx, pg):
    try:
        ERRS.extend(f"csp: {v}" for v in pg.evaluate("() => window.__csp || []"))
    except Exception:  # noqa: BLE001 -- a page on its way somewhere
        pass
    ctx.close()


def go(pg, path, wait=500):
    pg.goto(BASE + path)
    pg.wait_for_timeout(wait)


def tap(pg, sel):
    loc = pg.locator(sel).first
    (loc.tap if pg.viewport_size["width"] < 640 else loc.click)(force=True, timeout=5000)


INK, PURPLE, PINK, PAPER = "#1f1b2e", "#7c5cff", "#ff9db4", "#f6f2ea"


def ring(cx, cy, r, n=30, turns=1.05):
    return [(cx + r * math.cos(6.2832 * turns * i / n - 1.5), cy + r * math.sin(6.2832 * turns * i / n - 1.5)) for i in range(n + 1)]


def arc(x0, x1, y, d, n=16):
    return [(x0 + (x1 - x0) * i / n, y + d * math.sin(math.pi * i / n)) for i in range(n + 1)]


#: A face, a line at a time: 0 head, 1 brow, 2 eye, 3 pupil, 4 brow, 5 eye, 6 pupil, 7 nose, 8 smile, 9 and 10 cheeks.
FACE = [(INK, 14, ring(353, 353, 300, 60)), (INK, 10, arc(190, 290, 262, -14)), (INK, 9, ring(240, 330, 34)), (PURPLE, 16, ring(240, 332, 7, 12, 2)),
        (INK, 10, arc(417, 517, 262, -14)), (INK, 9, ring(467, 330, 34)), (PURPLE, 16, ring(467, 332, 7, 12, 2)), (INK, 8, [(353, 360), (345, 410), (362, 416)]),
        (INK, 11, arc(270, 437, 480, 42)), (PINK, 20, ring(196, 440, 14, 16, 2)), (PINK, 20, ring(511, 440, 14, 16, 2))]


def a_face(lines=FACE, side=707, ms=6):
    pts, t = [], 0
    for ink, w, p in lines:
        for i, (x, y) in enumerate(p):
            t += ms
            pts.append({"x": round(x, 1), "y": round(y, 1), "color": ink, "size": w, "t": t, **({"start": True} if not i else {})})
    return {"version": 2, "schemaVersion": 2, "playbackMode": "replay", "pauseMode": "natural", "canvasSize": {"cssWidth": side, "cssHeight": side},
            "frames": [{"strokes": pts, "strokeGroups": [len(p) for _, _, p in lines], "background": {"color": PAPER}}]}


def said(lines, gone):
    """What is kept of lines [(ink, w, points)]: blink.py's own."""
    out = []
    for ink, w, p in lines:
        at, row = [0, 0, 0], [ink]
        for x, y in p:
            v = [round(x * 10), round(y * 10), round(w * 10)]
            row += [a - z for a, z in zip(v, at)]
            at = v
        out.append(row)
    return {"lines": out, "gone": gone}


SHUT = [(INK, 9, arc(200, 280, 338, 20)), (INK, 9, arc(427, 507, 338, 20))]
KEPT = "select face_id, lines, taken_down_at from social_blinks where person_id = (select id from social_people where handle = ?) order by id"


def face_of(handle):
    return db("select face_id from social_people where handle = ?", (handle,))[0][0]


def set_face(who, lines=FACE):
    st, j = who.api("POST", "/you/face", {"payload": a_face(lines)})
    assert st == 200, f"no face: {st} {j}"
    return j["face"]


def let_blink(who):
    st, j = who.api("POST", "/you/face-blink", {"face": face_of(who.handle), "blink": said(SHUT, [2, 3, 5, 6])})
    assert st == 200, f"no blink: {st} {j}"


class Finger:
    """A finger on the glass; in an engine that has none to lend, a mouse."""

    def __init__(self, pg):
        self.pg, self.cdp = pg, pg.context.new_cdp_session(pg) if ENGINE == "chromium" else None

    def down(self, x, y):
        if not self.cdp:
            self.pg.mouse.move(x, y)
            return self.pg.mouse.down()
        self.cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y, "id": 1}]})

    def to(self, x, y):
        if not self.cdp:
            return self.pg.mouse.move(x, y)
        self.cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x, "y": y, "id": 1}]})

    def up(self):
        if not self.cdp:
            return self.pg.mouse.up()
        self.cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})

    def line(self, pts):
        self.down(*pts[0])
        for q in pts[1:]:
            self.to(*q)
            self.pg.wait_for_timeout(6)
        self.up()


def rise(pg):
    """Your face, up and still, its row there."""
    pg.evaluate("() => document.querySelector('button[data-face-sheet]').click()")
    pg.wait_for_function("() => document.getElementById('faceSheet').classList.contains('is-open')", timeout=6000)
    pg.wait_for_timeout(450)


def step(pg):
    """The step the eyes are drawn on, up, still and painted."""
    rise(pg)
    pg.evaluate("() => document.querySelector('[data-face-blink]').click()")
    pg.wait_for_function("() => !document.querySelector('[data-step=blink]').hidden", timeout=9000)
    pg.wait_for_function("() => { const c = document.querySelector('[data-blink-face]'), d = c.width && c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; d && i < d.length; i += 64) n += d[i] > 200; return n > 500; }", timeout=9000)
    pg.wait_for_timeout(500)


def on_stage(pg, pts):
    r = pg.locator("[data-blink-stage]").bounding_box()
    return [(r["x"] + r["width"] * x / 707, r["y"] + r["height"] * y / 707) for x, y in pts]


# What is painted on the stage in a part of the face: a hash of it, and how much of it is the pupil's purple, the ink and the paper.
STAGE = """([x0, y0, x1, y1]) => { const c = document.querySelector('[data-blink-face]'), k = c.width / 707, o = document.createElement('canvas'); o.width = Math.round((x1 - x0) * k); o.height = Math.round((y1 - y0) * k);
  const g = o.getContext('2d', { willReadFrequently: true }); g.drawImage(c, -x0 * k, -y0 * k); const bare = g.getImageData(0, 0, o.width, o.height).data; g.drawImage(document.querySelector('[data-blink-ink]'), -x0 * k, -y0 * k); const d = g.getImageData(0, 0, o.width, o.height).data;
  let h = 0, purple = 0, ink = 0, was = 0; for (let i = 0; i < d.length; i += 4) { h = (h * 31 + bare[i] + bare[i + 1] * 3 + bare[i + 2] * 7) | 0; purple += d[i + 2] > 200 && d[i] < 160; ink += d[i] < 90 && d[i + 2] < 90; was += bare[i] < 90 && bare[i + 2] < 90; } const n = d.length / 4; return { hash: h, purple: +(purple / n).toFixed(4), ink: +(ink / n).toFixed(4), bare: +(was / n).toFixed(4) }; }"""
LEFT, RIGHT, BROW, CHEEK = [196, 286, 284, 374], [423, 286, 511, 374], [180, 236, 300, 272], [170, 414, 222, 466]
#: The page's own face as its player has it: its canvas, whole, as a hash; and its two eyes.
EYES = """() => { const f = document.querySelector('.prof-face [data-skribl-face]'), c = f.querySelector('.skribl-inline-canvas'), k = c.width / 707, g = c.getContext('2d');
  const read = (x0, y0, x1, y1) => { const w = Math.round((x1 - x0) * k), h = Math.round((y1 - y0) * k), d = g.getImageData(Math.round(x0 * k), Math.round(y0 * k), w, h).data; let purple = 0, top = -1, ink = []; for (let y = 0; y < h; y++) { let n = 0; for (let x = 0; x < w; x++) { const i = (y * w + x) * 4; purple += d[i + 2] > 200 && d[i] < 160; n += d[i] < 90 && d[i + 2] < 90; } ink.push(n); if (n && top < 0) top = y; } const cols = new Set(); for (let y = Math.max(0, top); top >= 0 && y < Math.min(h, top + 13 * k); y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4; if (d[i] < 90 && d[i + 2] < 90) cols.add(x); }
    return { purple, top: top < 0 ? null : +(y0 + top / k).toFixed(1), across: Math.round(cols.size / k), ink: ink.reduce((a, b) => a + b, 0) }; };
  const all = g.getImageData(0, 0, c.width, c.height).data; let h = 0; for (let i = 0; i < all.length; i += 1) h = (h * 31 + all[i]) | 0; const s = f._skriblBlink && f._skriblBlink.state();
  return { all: h, left: read(196, 286, 284, 374), right: read(423, 286, 511, 374), s: s ? { mode: s.mode, down: +s.down.toFixed(3), held: s.held, ready: s.ready, seen: s.seen, places: s.places } : null }; }"""
RESTS = "() => { const f = document.querySelector('.prof-face [data-skribl-face]'), s = f && f._skriblBlink && f._skriblBlink.state(); return !!s && s.ready && s.mode === 'rest'; }"
#: ...and it is `m` now ('shut', 'rest').
IS = "(m) => document.querySelector('.prof-face [data-skribl-face]')._skriblBlink.state().mode === m"
DRAWN = "() => { const f = document.querySelector('.prof-face [data-skribl-face]'), p = f && f._skriblPlayer && f._skriblPlayer.state(); return !!p && p.loaded && p.state !== 'playing' && p.elapsedMs >= p.totalMs; }"


def settled(pg):
    """A face that has drawn itself and blinked its first; and, its chance being even, one that does not again for five seconds of its own."""
    pg.evaluate("() => { Math.random = () => 0.5; }")
    pg.wait_for_function("() => { const f = document.querySelector('.prof-face [data-skribl-face]'), s = f && f._skriblBlink && f._skriblBlink.state(); return !!s && s.ready && ['down', 'shut', 'up'].includes(s.mode); }", timeout=20000)
    pg.wait_for_function(IS, arg="rest", timeout=9000)


def asked(pg):
    """The addresses a page asks for from here on."""
    out = []
    pg.on("request", lambda r: out.append(r.url))
    return out


with sync_playwright() as p:
    b = getattr(p, ENGINE).launch()
    juno, ben, nia = Someone("juno", "Juno Vale", admin=True), Someone("ben", "Ben Ode"), Someone("nia", "Nia Osei")
    set_face(juno)
    set_face(ben)

    # ------------------------------------------------------------------ 1
    if part(1, "the row, and its step"):
        try:
            seen = {}
            for name, size, scheme in (("phone", (402, 812), "light"), ("dark", (402, 812), "dark"), ("small", (320, 568), "light"), ("on its side", (740, 360), "light"), ("desk", (1280, 860), "light")):
                ctx, pg = browser_as(b, juno, screen="desk" if name == "desk" else "phone", scheme=scheme, reduced=True)
                pg.set_viewport_size({"width": size[0], "height": size[1]})
                go(pg, "/@juno")
                rise(pg)
                v = pg.evaluate("""() => { const d = document.querySelector('[data-face-blink]'), r = d.getBoundingClientRect(), s = d.closest('.make-sheet'), q = s.getBoundingClientRect(), i = d.querySelector('svg').getBoundingClientRect(); return { words: [...d.querySelectorAll('b, b + span')].map((e) => e.textContent.trim()).join(' '), tall: Math.round(r.height), top: Math.round(q.top), icon: [Math.round(i.width), d.querySelectorAll('svg path').length],
                  under: d.previousElementSibling.hasAttribute('data-face-pace') && d.nextElementSibling.classList.contains('face-ways'), reach: q.top >= 0 && (s.scrollHeight <= s.clientHeight + 1 || getComputedStyle(s).overflowY === 'auto'), wide: document.documentElement.scrollWidth <= innerWidth }; }""")
                pg.evaluate("() => document.querySelector('[data-face-blink]').click()")
                pg.wait_for_function("() => !document.querySelector('[data-step=blink]').hidden", timeout=9000)
                pg.wait_for_timeout(700)
                v["step"] = pg.evaluate("""() => { const s = document.querySelector('.face-card'), q = s.getBoundingClientRect(), st = document.querySelector('[data-blink-stage]').getBoundingClientRect(), u = document.querySelector('[data-blink-use]'), ds = [...document.querySelectorAll('[data-ink]')], r = ds.map((d) => d.getBoundingClientRect()), un = document.querySelector('.blink-undo').getBoundingClientRect();
                  const full = s.scrollHeight - s.clientHeight; s.scrollTop = full; const ub = u.getBoundingClientRect(); s.scrollTop = 0; return { top: Math.round(q.top), stage: [Math.round(st.width), Math.round(st.height)], inside: st.left >= q.left && st.right <= q.right, use: [u.disabled, ub.bottom <= innerHeight + .5 && ub.top >= 0], undo: document.querySelector('.blink-undo').disabled,
                    stop: getComputedStyle(document.querySelector('[data-blink-stop]')).display, inks: ds.map((d) => d.dataset.ink), lit: ds.filter((d) => d.getAttribute('aria-pressed') === 'true').map((d) => d.dataset.ink), row: r.every((a) => Math.abs(a.top - r[0].top) < 1 && a.height >= 44 && a.width >= 30) && Math.abs(un.top - r[0].top) < 2 && r[0].left >= q.left && un.right <= q.right, title: document.getElementById('faceBlinkTitle').textContent }; }""")
                seen[name] = v
                close_ctx(ctx, pg)
            a = seen["phone"]
            check("Your face has a row more, under how fast it draws: Let it blink, a finger tall, a closed eye its mark", all(v["words"] == "Let it blink Draw your eyes once more, closed." and v["tall"] >= 60 and v["under"] and v["icon"][1] == 4 for v in seen.values()), json.dumps(seen["phone"]))
            check("...and the sheet stays inside every screen, one that is taller scrolling within itself", all(v["reach"] and v["wide"] and v["top"] >= 20 for v in seen.values()), json.dumps({k: [v["top"], v["reach"], v["wide"]] for k, v in seen.items()}))
            check("its step: the face, large and round; its own inks, the darkest first and lit, the paper it is on last; nothing to press until something is drawn, and nothing to stop",
                  all(v["step"]["inks"][0] == INK and v["step"]["inks"][-1] == PAPER and set(v["step"]["inks"]) == {INK, PURPLE, PINK, PAPER} and v["step"]["lit"] == [INK] and v["step"]["use"][0] and v["step"]["undo"] and v["step"]["stop"] == "none" for v in seen.values()) and a["step"]["stage"] == [340, 340], json.dumps(a["step"]))
            check("...all of it within reach, the inks in one row with Undo, on a small phone, one on its side and a computer", all(v["step"]["use"][1] and v["step"]["row"] and v["step"]["inside"] and v["step"]["top"] >= 20 and v["step"]["stage"][0] == v["step"]["stage"][1] >= 200 for v in seen.values()),
                  json.dumps({k: [v["step"]["stage"][0], v["step"]["use"][1], v["step"]["row"], v["step"]["top"]] for k, v in seen.items()}))
            ctx, pg = browser_as(b, nia)
            go(pg, "/@nia")
            none = pg.evaluate("() => [!!document.getElementById('faceSheet'), !!document.querySelector('[data-face-blink]'), !!document.querySelector('[data-step=blink]')]")
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, juno)
            pg.route("**/blink.js*", lambda r: r.abort())
            go(pg, "/@juno")
            rise(pg)
            lost = pg.evaluate("() => [getComputedStyle(document.querySelector('[data-face-blink]')).display, document.querySelectorAll('#faceSheet .face-ways .make-door').length]")
            close_ctx(ctx, pg)
            check("with no face there is no such row; and where its own file did not come it is not there either, the rest as it was", none == [True, False, False] and lost == ["none", 3], f"{none} {lost}")
        except Exception as exc:  # noqa: BLE001
            stopped(1, exc)

    # ------------------------------------------------------------------ 2
    if part(2, "what goes, and what does not"):
        try:
            ctx, pg = browser_as(b, juno)
            go(pg, "/@juno", wait=3800)
            step(pg)
            f = Finger(pg)
            read = lambda: {k: pg.evaluate(STAGE, box) for k, box in (("left", LEFT), ("right", RIGHT), ("brow", BROW), ("cheek", CHEEK), ("all", [0, 0, 707, 707]))}  # noqa: E731
            was = read()
            f.line(on_stage(pg, SHUT[0][2]))
            pg.wait_for_timeout(700)
            one, use = read(), pg.evaluate("() => [document.querySelector('[data-blink-use]').disabled, document.querySelector('.blink-undo').disabled]")
            check("drawn closed over an open eye, the open one goes, its ring and its pupil, and the line stays",
                  was["left"]["purple"] > 0.01 and one["left"]["purple"] == 0 and one["left"]["bare"] == 0 and 0.03 < one["left"]["ink"] < was["left"]["ink"], json.dumps([was["left"], one["left"]]))
            check("...and nothing else does: not the brow over it, the cheek under it, nor the other eye", all(was[k]["hash"] == one[k]["hash"] for k in ("right", "brow", "cheek")), json.dumps({k: [was[k]["hash"], one[k]["hash"]] for k in ("right", "brow", "cheek")}))
            check("...and now it can be kept, or taken back", use == [False, False], str(use))
            tap(pg, ".blink-undo")
            pg.wait_for_timeout(700)
            back = read()
            check("Undo gives the open eye back, dot for dot, and takes the line", back["all"]["hash"] == was["all"]["hash"] and back["left"] == was["left"], json.dumps([was["left"], back["left"]]))
            f.line(on_stage(pg, SHUT[0][2]))
            f.line(on_stage(pg, SHUT[1][2]))
            f.line(on_stage(pg, arc(300, 406, 610, 10)))      # (under the smile, touching nothing)
            pg.wait_for_timeout(700)
            both = read()
            gone = pg.evaluate("() => { const S = SkriblFaceFrame, d = [...document.querySelectorAll('[data-skribl-face]')].find((f) => f._skriblDrawing)._skriblDrawing; return [S.under(d, [{ p: [{ x: 300, y: 610, w: 9 }, { x: 350, y: 620, w: 9 }, { x: 406, y: 610, w: 9 }] }]), S.under(d, [{ p: [{ x: 240, y: 332, w: 16 }] }])]; }")
            check("both eyes, one after the other; and a line that touches nothing takes nothing's place, nor does a dot", both["left"]["bare"] == both["right"]["bare"] == 0 and both["cheek"]["hash"] == was["cheek"]["hash"] and both["brow"]["hash"] == was["brow"]["hash"] and gone == [[], []], json.dumps([both["left"], both["right"], gone]))
            for _ in range(3):
                tap(pg, ".blink-undo")
            tap(pg, f'[data-ink="{PAPER}"]')
            pg.evaluate("() => { const s = document.querySelector('[data-blink-pen]'); s.value = 860; s.dispatchEvent(new Event('input', { bubbles: true })); }")
            f.line(on_stage(pg, arc(262, 445, 480, 42)))
            pg.wait_for_timeout(700)
            mouth = pg.evaluate(STAGE, [262, 466, 445, 540])
            # HAIR ROUND MORE THAN HALF OF A PAINTED EYE, over it and down its sides, and cheek under it: its lid is no hair.
            bow = lambda r, a0, a1: [(240 + r * math.cos(math.radians(a0 + (a1 - a0) * i / 24)), 330 + r * math.sin(math.radians(a0 + (a1 - a0) * i / 24))) for i in range(25)]  # noqa: E731
            set_face(ben, [("#ffe3d3", 60, bow(62, -10, 190)), (PURPLE, 70, bow(76, 168, 372)), ("#ffffff", 30, ring(240, 330, 16, 16, 1.1)), (INK, 9, ring(240, 330, 34)), (INK, 9, ring(467, 330, 34))])
            c2, p2 = browser_as(b, ben)
            go(p2, "/@ben", wait=3800)
            step(p2)
            Finger(p2).line(on_stage(p2, arc(204, 276, 342, 16)))
            p2.wait_for_timeout(900)
            lid = p2.evaluate("() => { const c = document.querySelector('[data-blink-face]'), k = c.width / 707, d = c.getContext('2d').getImageData(Math.round(240 * k), Math.round(322 * k), 1, 1).data; return [d[0], d[1], d[2]]; }")
            close_ctx(c2, p2)
            check("under a fringe a painted eye's lid is the colour of the skin, not of the hair", lid == [255, 227, 211], str(lid))
            # A PAINTED FACE: fur round an eye and none under it, and a pupil half over its edge (the pug's).
            fur = "#fbe1c0"
            set_face(ben, [(fur, 60, ring(240, 330, 62, 40, 1.1)), (fur, 60, ring(467, 330, 62, 40, 1.1)), ("#ffffff", 30, ring(240, 330, 16, 16, 1.1)), (INK, 9, ring(240, 330, 34)), (INK, 18, ring(270, 306, 5, 10, 1.5)),
                           ("#ffffff", 30, ring(467, 330, 16, 16, 1.1)), (INK, 9, ring(467, 330, 34))])
            c2, p2 = browser_as(b, ben)
            go(p2, "/@ben", wait=3800)
            step(p2)
            COL = "([x, y]) => { const c = document.querySelector('[data-blink-face]'), k = c.width / 707, d = c.getContext('2d').getImageData(Math.round(x * k), Math.round(y * k), 1, 1).data; return [d[0], d[1], d[2], d[3]]; }"
            spots = [(240, 312), (240, 330), (270, 306), (216, 322)]
            open_ = [p2.evaluate(COL, q) for q in spots]
            Finger(p2).line(on_stage(p2, arc(204, 276, 342, 16)))
            p2.wait_for_timeout(900)
            shut_ = [p2.evaluate(COL, q) for q in spots]
            with p2.expect_navigation(timeout=15000):
                tap(p2, "[data-blink-use]")
            p2.wait_for_function(RESTS, timeout=20000)
            went = json.loads(db(KEPT, ("ben",))[0][1])["gone"]
            q = p2.locator(".prof-face").bounding_box()
            Finger(p2).down(q["x"] + 50, q["y"] + 90)
            p2.wait_for_timeout(400)
            lid = p2.evaluate("() => { const c = document.querySelector('.prof-face .skribl-inline-canvas'), k = c.width / 707, d = c.getContext('2d').getImageData(Math.round(240 * k), Math.round(318 * k), 1, 1).data; return [d[0], d[1], d[2], d[3]]; }")
            close_ctx(c2, p2)
            near = lambda v: all(abs(a - z) <= 6 for a, z in zip(v, (251, 225, 192, 255)))  # noqa: E731
            check("a painted eye with nothing painted under it takes the colour of the fur round it, its pupil at the edge too, and leaves no hole", not any(near(v) for v in open_) and all(near(v) for v in shut_) and went == [[2, fur], [3, fur], [4, fur]], json.dumps([open_, shut_, went]))
            check("...and so it is on the page, under a finger", near(lid), str(lid))
            check("in the paper's own colour, with a broad pen, a smile is painted out", mouth["ink"] == 0 and was["left"]["hash"] == pg.evaluate(STAGE, LEFT)["hash"], json.dumps(mouth))
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(2, exc)

    # ------------------------------------------------------------------ 3
    if part(3, "kept, beside the face"):
        try:
            ctx, pg = browser_as(b, juno)
            face = face_of("juno")
            whole = lambda: db("select payload from skribl_posts where public_id = ?", (face,))[0][0]  # noqa: E731
            n_posts = lambda: db("select count(*) from skribl_posts")[0][0]  # noqa: E731
            try:
                before = (whole(), n_posts())
            except Exception:  # noqa: BLE001 (a table by another name: ask what Skribl answers)
                before = None
            got = pg.request.get(f"{BASE}/api/skribls/{face}").json()["skribl"]
            go(pg, "/@juno", wait=3800)
            step(pg)
            f, sent = Finger(pg), []
            pg.on("request", lambda r: sent.append((r.method, urllib.parse.urlsplit(r.url).path)) if r.method == "POST" else None)
            f.line(on_stage(pg, SHUT[0][2]))
            pg.wait_for_timeout(500)
            one = pg.evaluate(STAGE, LEFT)
            go(pg, "/@juno", wait=3800)      # (the page gone, as a phone lets one go, before it was kept)
            step(pg)
            f = Finger(pg)
            lost = [pg.evaluate(STAGE, LEFT), pg.evaluate("() => document.querySelector('[data-blink-use]').disabled"), len(db(KEPT, ("juno",))), [x for x in sent if "blink" in x[1]]]
            f.line(on_stage(pg, SHUT[1][2]))
            pg.wait_for_timeout(300)
            with pg.expect_navigation(timeout=15000):
                tap(pg, "[data-blink-use]")
            pg.wait_for_function(RESTS, timeout=20000)
            after_ = pg.evaluate("() => localStorage.getItem('blooby.blink.v1')")
            check("a line drawn and not kept is there again when the page has gone and come back, on this device alone; kept, nothing of it is left there",
                  lost[1:] == [False, 0, []] and [lost[0][k] for k in ("hash", "purple", "bare")] == [one[k] for k in ("hash", "purple", "bare")] and one["purple"] == 0 and abs(lost[0]["ink"] - one["ink"]) < 0.004 and after_ is None, json.dumps([one, lost, after_]))
            note, at = pg.evaluate("() => (document.querySelector('.note') || {}).textContent || ''"), urllib.parse.urlsplit(pg.url)
            rows = db(KEPT, ("juno",))
            kept = json.loads(rows[0][1]) if rows else {}
            now = pg.request.get(f"{BASE}/api/skribls/{face}").json()["skribl"]
            check("Let it blink keeps the two lines, and which of the face's go for them, in one press", len(rows) == 1 and rows[0][0] == face and rows[0][2] is None and len(kept["lines"]) == 2 and kept["gone"] == [2, 3, 5, 6] and [x for x in sent if "face" in x[1]] == [("POST", "/you/face-blink")],
                  json.dumps([len(rows), kept.get("gone"), [len(r) for r in kept.get("lines", [])], sent]))
            check("...the face itself not posted again, nor a byte of it changed", face_of("juno") == face and now["frames"] == got["frames"] and (before is None or before == (whole(), n_posts())), f"{face} {face_of('juno')}")
            check("...and your page comes back, says so, and has it", at.path == "/@juno" and note.startswith("That’s you, blinking.") and pg.evaluate(EYES)["s"]["places"] is not None, f"{at.path} {note!r}")
            rise(pg)
            row = pg.evaluate("() => [...document.querySelectorAll('[data-face-blink] b, [data-face-blink] b + span')].map((e) => e.textContent.trim()).join(' ')")
            pg.evaluate("() => document.querySelector('[data-face-blink]').click()")
            pg.wait_for_timeout(1200)
            again = [pg.evaluate(STAGE, LEFT), pg.evaluate("() => [getComputedStyle(document.querySelector('[data-blink-stop]')).display !== 'none', document.querySelector('[data-blink-use]').disabled]")]
            check("the row says it does now, and its step has the lines on it, to be drawn again or stopped", row == "It blinks Draw the closed eyes again, or stop it." and again[0]["purple"] == 0 and again[0]["bare"] == 0 and again[0]["ink"] > 0.03 and again[1] == [True, False], json.dumps([row, again]))
            close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(3, exc)
    let_blink(juno)

    # ------------------------------------------------------------------ 4
    if part(4, "it blinks"):
        try:
            for screen, scheme in (("phone", "light"), ("desk", "dark")):
                ctx, pg = browser_as(b, ben, screen=screen, scheme=scheme, init=clockfilm.CLOCK)
                held = {}
                pg.route("**/api/skribls/*", lambda r: held.setdefault("r", r) if "go" not in held and "?" not in r.request.url else r.continue_())
                go(pg, "/@juno", wait=1200)
                early = pg.evaluate("() => { const f = document.querySelector('.prof-face [data-skribl-face]'); return [f.dataset.skriblBlink.length > 40, !!f._skriblBlink]; }")
                pg.evaluate("() => { let s = 5; Math.random = () => (s = (s * 16807) % 2147483647) / 2147483647; CLOCK.hold(); }")
                held["go"] = 1
                held["r"].continue_()
                pg.wait_for_timeout(700)
                pg.evaluate("() => CLOCK.step(17)")
                pg.wait_for_function("() => !!document.querySelector('.prof-face [data-skribl-face]')._skriblPlayer", timeout=9000)
                pg.wait_for_function("() => !!window.SkriblFaceBlink", timeout=9000)
                rows, t = [], 0.0
                while t < 9000 and not (len([1 for a, z in zip(rows, rows[1:]) if a[1]["s"]["down"] == 1 and z[1]["s"]["down"] < 1]) >= 1 and rows[-1][1]["s"]["mode"] == "rest"):
                    pg.evaluate("() => CLOCK.step(1000 / 60)")
                    t += 1000 / 60
                    s = pg.evaluate("() => { const f = document.querySelector('.prof-face [data-skribl-face]'), s = f._skriblBlink && f._skriblBlink.state(), p = f._skriblPlayer.state(); return [p.state === 'playing' || p.elapsedMs < p.totalMs, s ? s.mode : null]; }")
                    if not s[0] and s[1]:
                        rows.append((round(t), pg.evaluate(EYES)))
                    if s[1] == "rest" and not rows[-1][1]["s"]["ready"]:
                        pg.wait_for_timeout(30)
                still_ = next(r for r in rows if r[1]["s"]["mode"] == "rest")[1]
                downs, shut = [r for r in rows if 0 < r[1]["s"]["down"] < 1], [r for r in rows if r[1]["s"]["down"] == 1]
                first = [r for r in downs if r[0] < shut[0][0]]
                last = [r for r in downs if r[0] > shut[-1][0]]
                check(f"{screen}: it draws itself first, eyes open, and once it has it blinks: down in some 80 ms, shut a moment, up in 135",
                      early == [True, False] and 3 <= len(first) <= 6 and 40 <= shut[-1][0] - shut[0][0] <= 110 and 6 <= len(last) <= 10 and 450 <= first[0][0] - rows[0][0] <= 1100, json.dumps([early, len(first), len(shut), len(last), first[0][0] - rows[0][0]]))
                lids = [r[1]["left"]["top"] for r in first]
                part_way = [r[1]["left"]["across"] for r in downs if 0.12 < r[1]["s"]["down"] < 0.6]      # (lower, they are where they were drawn)
                check(f"{screen}: ...with the line of the lashes on its edge, right across the eye, half shut as shut", len(part_way) >= 2 and min(part_way) >= 70, json.dumps(part_way))
                check(f"{screen}: ...a lid that comes down from the top of each eye, never back up on the way; both at once", all(z >= a - 0.6 for a, z in zip(lids, lids[1:])) and lids[-1] - still_["left"]["top"] > 20 and all(r[1]["left"]["ink"] > 0 and abs(r[1]["left"]["top"] - r[1]["right"]["top"]) < 3 for r in downs),
                      json.dumps([still_["left"]["top"], lids]))
                check(f"{screen}: ...shut, there is nothing of the open eye", all(r[1]["left"]["purple"] == r[1]["right"]["purple"] == 0 for r in shut) and still_["left"]["purple"] > 50, json.dumps([still_["left"], shut[0][1]["left"]]))
                check(f"{screen}: ...and what is left when it has is the very picture there was, every dot", rows[-1][1]["all"] == still_["all"] and shut[0][1]["all"] != still_["all"], json.dumps([still_["all"], rows[-1][1]["all"]]))
                close_ctx(ctx, pg)
        except Exception as exc:  # noqa: BLE001
            stopped(4, exc)

    # ------------------------------------------------------------------ 5
    if part(5, "a finger on it"):
        try:
            ctx, pg = browser_as(b, ben)
            go(pg, "/@juno")
            settled(pg)
            pg.evaluate("() => { const s = document.createElement('div'); s.style.height = '1500px'; document.querySelector('.prof-page').appendChild(s); }")      # (a page long enough to scroll)
            f, r = Finger(pg), pg.locator(".prof-face").bounding_box()
            x, y = r["x"] + r["width"] / 2, r["y"] + r["height"] * 0.7
            pg.evaluate("""() => { const b = document.querySelector('.prof-face [data-skribl-face]')._skriblBlink; window.__lags = [];
              addEventListener('pointerdown', () => { const t0 = performance.now(); (function look() { if (b.state().mode === 'shut') window.__lags.push(Math.round(performance.now() - t0)); else if (performance.now() - t0 < 5000) setTimeout(look, 4); })(); }); }""")
            open_ = pg.evaluate(EYES)
            f.down(x, y)
            pg.wait_for_function(IS, arg="shut", timeout=9000)
            a = pg.evaluate(EYES)
            pg.wait_for_timeout(1500)      # (longer than any blink of its own)
            z = pg.evaluate(EYES)
            f.up()
            pg.wait_for_function(IS, arg="rest", timeout=9000)
            after = pg.evaluate(EYES)
            lags = pg.evaluate("() => window.__lags")
            check("a finger kept on a face shuts its eyes for as long as it is there, and they open when it goes, every dot as it was", a["left"]["purple"] == z["left"]["purple"] == 0 and a["s"]["held"] and z["s"]["mode"] == "shut" and after["all"] == open_["all"], json.dumps([a["s"], z["s"]["mode"], after["all"] == open_["all"], "shut after, ms", lags]))
            f.down(x, y)
            pg.wait_for_timeout(200)
            if ENGINE == "chromium":
                for k in range(1, 14):
                    f.to(x, y - 14 * k)
                    pg.wait_for_timeout(16)
            else:      # (a mouse scrolls nothing: the page is told as an engine tells it, and is scrolled)
                pg.evaluate("() => { window.dispatchEvent(new PointerEvent('pointercancel', { bubbles: true })); window.scrollBy(0, 182); }")
                pg.wait_for_timeout(300)
            f.up() if ENGINE == "chromium" else None
            pg.wait_for_timeout(700)
            gone = pg.evaluate("() => { const t = document.scrollingElement.scrollTop || document.body.scrollTop; return [t, document.querySelector('.prof-face [data-skribl-face]')._skriblBlink.state()]; }")
            check("a finger that goes on to scroll the page scrolls it, and the face is let go", gone[0] > 60 and not gone[1]["held"] and gone[1]["mode"] in ("rest", "up"), json.dumps(gone))
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, ben, screen="desk")
            go(pg, "/@juno")
            settled(pg)
            r = pg.locator(".prof-face").bounding_box()
            pg.evaluate("() => { const f = document.querySelector('.prof-face [data-skribl-face]')._skriblBlink; window.__seen = []; (function look() { const s = f.state(); window.__seen.push([s.mode, s.down]); window.__look = requestAnimationFrame(look); })(); }")
            pg.mouse.move(r["x"] + 60, r["y"] + 120)
            try:      # (its own next is five seconds off)
                pg.wait_for_function("() => window.__seen.some((s) => s[1] > .9) && window.__seen[window.__seen.length - 1][0] === 'rest'", timeout=3000)
                pg.wait_for_timeout(700)
            except Exception:  # noqa: BLE001 -- nothing came: the row says so
                pass
            hello = [q[0] for q in pg.evaluate("() => { cancelAnimationFrame(window.__look); return window.__seen; }")]
            check("a mouse that comes to it is blinked at, once, and it rests again", hello[-1] == "rest" and len([1 for a, z in zip(["rest"] + hello, hello) if a == "rest" and z != "rest"]) == 1, json.dumps([hello[:3], hello[-3:], len(hello)]))
            pg.mouse.down()
            pg.wait_for_function(IS, arg="shut", timeout=9000)
            pg.wait_for_timeout(700)
            m = pg.evaluate(EYES)
            pg.mouse.up()
            pg.wait_for_function(IS, arg="rest", timeout=9000)
            up_ = pg.evaluate(EYES)
            close_ctx(ctx, pg)
            check("...and a mouse kept down the same", m["left"]["purple"] == 0 and m["s"]["mode"] == "shut" and up_["left"]["purple"] > 50, json.dumps([m["s"], up_["left"]]))
            ctx, pg = browser_as(b, juno)
            go(pg, "/@juno")
            pg.wait_for_function(RESTS, timeout=20000)
            r = pg.locator(".prof-face").bounding_box()
            f = Finger(pg)
            f.down(r["x"] + 50, r["y"] + 40)
            pg.wait_for_timeout(180)
            mid = pg.evaluate(EYES)["s"]["held"]
            f.up()
            try:
                pg.wait_for_function("() => document.getElementById('faceSheet').classList.contains('is-open')", timeout=6000)
                sheet = True
            except Exception:  # noqa: BLE001 -- it never came: the row says so
                sheet = False
            close_ctx(ctx, pg)
            check("on your own page your face shuts its eyes under your finger too, and a tap on it is still the way to Your face", mid and sheet, f"held {mid}, sheet {sheet}")
        except Exception as exc:  # noqa: BLE001
            stopped(5, exc)

    # ------------------------------------------------------------------ 6
    if part(6, "where it does not"):
        try:
            MINE = "() => { const f = document.querySelector('.prof-face [data-skribl-face]'); return [!!f._skriblBlink, !!window.SkriblFaceBlink]; }"
            out = {}
            ctx, pg = browser_as(b, ben, reduced=True)
            urls = asked(pg)
            go(pg, "/@juno", wait=2500)
            out["no motion"] = (pg.evaluate(MINE), any("faceblink" in u for u in urls))
            close_ctx(ctx, pg)
            ben.api("POST", "/you/watching", {"which": "self", "to": "tap"})
            ctx, pg = browser_as(b, ben)
            urls = asked(pg)
            go(pg, "/@juno", wait=2500)
            out["with a tap"] = (pg.evaluate(MINE), any("faceblink" in u for u in urls))
            close_ctx(ctx, pg)
            ben.api("POST", "/you/watching", {"which": "self", "to": "open"})
            check("where no motion is wanted, and for somebody whose drawings start with a tap, it rests as it did, and its file is not asked for", all(v == ([False, False], False) for v in out.values()), json.dumps(out))
            juno.api("POST", "/posts", {"words": "Hello from Juno."})
            set_face(ben)      # (a new one: its eyes are open)
            ctx, pg = browser_as(b, nia)
            urls = asked(pg)
            go(pg, "/?tab=everyone", wait=1500)
            home = pg.evaluate("() => [document.querySelectorAll('[data-skribl-face]').length, document.querySelectorAll('[data-skribl-blink]').length]")
            go(pg, "/@ben", wait=2500)
            theirs = pg.evaluate("() => document.querySelectorAll('[data-skribl-blink]').length")
            close_ctx(ctx, pg)
            check("a small face stays still, and a page with no face that blinks asks for nothing more than it did", home[0] >= 1 and home[1] == 0 and theirs == 0 and not any("faceblink" in u or "/blink.js" in u for u in urls), json.dumps([home, theirs, [u for u in urls if "blink" in u]]))
            ctx, pg = browser_as(b, ben)
            go(pg, "/@juno")
            pg.wait_for_function(RESTS, timeout=20000)
            pg.evaluate("() => { const s = document.createElement('div'); s.style.height = '3000px'; document.querySelector('main, #main, body').appendChild(s); }")
            pg.evaluate("() => { window.scrollTo(0, 2400); document.body.scrollTop = 2400; }")
            pg.wait_for_function("() => !document.querySelector('.prof-face [data-skribl-face]')._skriblBlink.state().seen", timeout=9000)
            pg.evaluate("() => { window.__b = 0; const f = document.querySelector('.prof-face [data-skribl-face]')._skriblBlink; window.__t = setInterval(() => { if (f.state().down > 0) window.__b++; }, 20); }")
            pg.wait_for_timeout(8200)
            away = pg.evaluate("() => window.__b")
            pg.evaluate("() => { window.scrollTo(0, 0); document.body.scrollTop = 0; }")
            pg.wait_for_function("() => window.__b > 0", timeout=9000)
            check("out of sight it does nothing at all, and is itself again when it is back", away == 0, f"{away} looks found it blinking")
            pg.evaluate("() => { clearInterval(window.__t); window.__f = document.querySelector('.prof-face [data-skribl-face]'); window.__f.remove(); }")
            try:
                pg.wait_for_function("() => window.__f._skriblBlink.state().mode === 'off'", timeout=5000)
                off = True
            except Exception:  # noqa: BLE001 -- it goes on: the row says so
                off = False
            close_ctx(ctx, pg)
            check("taken off the page it stops for good, with nothing of it left listening", off, "")
        except Exception as exc:  # noqa: BLE001
            stopped(6, exc)

    # ------------------------------------------------------------------ 7
    if part(7, "the face changes"):
        try:
            let_blink(juno)
            ctx, pg = browser_as(b, juno)
            go(pg, "/@juno")
            pg.wait_for_function(RESTS, timeout=20000)
            rise(pg)
            pg.evaluate("() => document.querySelector('[data-face-edit]').click()")
            pg.wait_for_selector("#facePad.is-ready", timeout=30000)
            fr = next(f for f in pg.frames if "face=1" in f.url)
            fr.wait_for_function("() => window.strokes && strokes.length > 100 || (typeof strokes !== 'undefined' && strokes.length > 100)", timeout=20000)
            fr.locator("button", has_text="Keep drawing").first.click(timeout=9000)
            pg.wait_for_timeout(500)
            box = fr.locator("#canvas").bounding_box()
            Finger(pg).line([(box["x"] + box["width"] * (0.25 + 0.5 * i / 16), box["y"] + box["height"] * (0.13 - 0.03 * math.sin(math.pi * i / 16))) for i in range(17)])      # (a hat's brim)
            pg.wait_for_timeout(500)
            fr.evaluate("() => { if (typeof recording !== 'undefined' && recording) document.getElementById('recordBtn').click(); }")
            pg.wait_for_timeout(400)
            fr.evaluate("() => document.getElementById('postBtn').click()")
            pg.wait_for_timeout(900)
            fr.evaluate("() => document.getElementById('postSubmitBtn').click()")
            pg.wait_for_function("() => { const s = document.querySelector('#faceSheet [data-step=place]'); return !!s && !s.hidden && document.getElementById('faceSheet').classList.contains('is-open'); }", timeout=20000)
            pg.wait_for_timeout(600)
            pg.evaluate("() => { const s = document.querySelector('[data-face-size]'); s.value = String(+s.value - 160); s.dispatchEvent(new Event('input', { bubbles: true })); }")
            was = face_of("juno")
            with pg.expect_navigation(timeout=30000):
                pg.evaluate("() => document.querySelector('[data-face-use]').click()")
            pg.wait_for_function(RESTS, timeout=25000)
            now, rows = face_of("juno"), db(KEPT, ("juno",))
            pl = pg.evaluate("() => { const f = document.querySelector('.prof-face [data-skribl-face]'), s = f._skriblDrawing.frames[0].strokes; let n = -1, at = [1e9, 1e9, -1e9, -1e9]; s.forEach((q, i) => { if (q.start || !i) n++; if (n === 2) at = [Math.min(at[0], q.x), Math.min(at[1], q.y), Math.max(at[2], q.x), Math.max(at[3], q.y)]; }); return { eye: at.map(Math.round), lines: n + 1, places: f._skriblBlink.state().places }; }")
            eye, on = pl["eye"], pl["places"][0]
            check("a face only added to takes its closed eyes along, moved and sized as it was, over the same eyes", now != was and len(rows) == 1 and rows[0][0] == now and json.loads(rows[0][1])["gone"] == [2, 3, 5, 6] and pl["lines"] == 12 and abs((on[0] + on[2]) / 2 - (eye[0] + eye[2]) / 2) < 6 and on[2] - on[0] < 82 and on[1] <= eye[1],
                  json.dumps([now != was, [r[0] == now for r in rows], json.loads(rows[0][1])["gone"] if rows else None, pl]))
            rise(pg)
            pg.wait_for_function("() => { const f = document.querySelector('[data-face-lead] [data-skribl-face]'); return f && f._skriblBlink && f._skriblBlink.state().mode === 'rest'; }", timeout=20000)
            tap(pg, '#faceSheet [data-pace-switch] [data-choice="2"]')
            pg.wait_for_timeout(300)
            mid = pg.evaluate("() => { const f = document.querySelector('[data-face-lead] [data-skribl-face]'); return [f._skriblBlink.state().mode, f._skriblPlayer.state().state]; }")
            pg.wait_for_function("() => document.querySelector('[data-face-lead] [data-skribl-face]')._skriblBlink.state().mode !== 'wait'", timeout=9000)
            check("drawn again at another pace, it waits until it has drawn itself, and then it blinks", mid == ["wait", "playing"], str(mid))
            pg.evaluate("() => document.querySelector('[data-face-blink]').click()")
            pg.wait_for_function("() => !document.querySelector('[data-step=blink]').hidden", timeout=9000)
            pg.wait_for_timeout(600)
            tap(pg, "[data-blink-stop]")
            pg.wait_for_function("() => !document.querySelector('[data-step=doors]').hidden", timeout=9000)
            pg.wait_for_timeout(500)
            told = pg.evaluate("() => ({ say: document.querySelector('[data-step=doors] [data-face-say]').textContent, row: document.querySelector('[data-face-blink]').textContent.replace(/\\s+/g, ' ').trim(), alive: [...document.querySelectorAll('[data-skribl-face]')].filter((f) => f._skriblBlink && f._skriblBlink.state().mode !== 'off').length })")
            left = db(KEPT, ("juno",))
            pg.evaluate("() => document.querySelector('[data-face-blink]').click()")
            pg.wait_for_timeout(900)
            lines = pg.evaluate("() => [document.querySelector('[data-blink-use]').disabled, getComputedStyle(document.querySelector('[data-blink-stop]')).display]")
            check("stopped, it stops at once and everywhere on the page, and says so; the lines are there still, to be used again", left == [] and told["say"] == "Its eyes stay open now." and told["row"].startswith("Let it blink") and told["alive"] == 0 and lines == [False, "none"], json.dumps([len(left), told, lines]))
            back = []
            for seed in (None, "n.over = 'kept since'", "n.over = ''; n.face = 'another'"):
                if seed:
                    pg.evaluate("() => { const n = JSON.parse(localStorage.getItem('blooby.blink.v1')); " + seed + "; localStorage.setItem('blooby.blink.v1', JSON.stringify(n)); }")
                go(pg, "/@juno", wait=2600)
                step(pg)
                back.append(pg.evaluate("() => document.querySelector('[data-blink-use]').disabled"))
            check("...and when the page has gone and come back; but not over eyes kept since, nor over another face", back == [False, True, True], str(back))
            close_ctx(ctx, pg)
            set_face(juno)
            let_blink(juno)
            set_face(juno, FACE[:8])
            ctx, pg = browser_as(b, ben)
            go(pg, "/@juno", wait=900)
            fresh = pg.evaluate("() => document.querySelectorAll('[data-skribl-blink]').length")
            close_ctx(ctx, pg)
            none = db(KEPT, ("juno",))
            let_blink(juno)
            db("update social_blinks set face_id = 'some-other-face'")
            ctx, pg = browser_as(b, ben)
            go(pg, "/@juno", wait=900)
            others = pg.evaluate("() => document.querySelectorAll('[data-skribl-blink]').length")
            close_ctx(ctx, pg)
            check("a new face starts with its eyes open, and eyes drawn over another face are never on this one", none == [] and fresh == 0 and others == 0, f"{none} {fresh} {others}")
            set_face(juno)
            let_blink(juno)
        except Exception as exc:  # noqa: BLE001
            stopped(7, exc)

    # ------------------------------------------------------------------ 8
    if part(8, "refused, and not arrived"):
        try:
            face, good = face_of("juno"), said(SHUT, [2, 3, 5, 6])
            bad = {"nothing": {}, "no lines": {"lines": [], "gone": []}, "a word": {"lines": "x", "gone": []}, "an ink that is not one": said([("red", 9, SHUT[0][2])], []), "a script": said([("#1f1b2e;}", 9, SHUT[0][2])], []),
                   "half a point": {"lines": [[INK, 10, 10]], "gone": []}, "a wide pen": said([(INK, 900, SHUT[0][2])], []), "far off the paper": said([(INK, 9, [(9000, 10), (9010, 20)])], []), "a fraction": {"lines": [[INK, 10.5, 10, 90]], "gone": []},
                   "too many lines": said([(INK, 9, SHUT[0][2])] * 61, []), "too many points": said([(INK, 9, [(100 + i % 400, 300) for i in range(3100)])], []), "a line that is not one": dict(good, gone=[-1]), "gone, a word": dict(good, gone="all"), "a colour that is not one": dict(good, gone=[[2, "fur"]]), "a pair that is not one": dict(good, gone=[[2]])}
            let_blink(juno)
            was = db(KEPT, ("juno",))
            spec = importlib.util.spec_from_file_location("blink_alone", ROOT / "social" / "blink.py")
            alone = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(alone)
            st = {k: juno.api("POST", "/you/face-blink", {"face": face, "blink": v})[0] for k, v in bad.items() if k in ("nothing", "a script", "too many points", "gone, a word", "a pair that is not one")}
            st["no word of it"] = juno.api("POST", "/you/face-blink", {"face": face})[0]
            let = [k for k, v in bad.items() if alone.check(v, 707, 707) is not None]
            check("what is not one is refused, and what there was stays", set(st.values()) == {400} and not let and alone.check(good, 707, 707) and not alone.check(good, None, None) and db(KEPT, ("juno",)) == was, json.dumps([st, let]))
            who = {"for another face": juno.api("POST", "/you/face-blink", {"face": face_of("ben"), "blink": good})[0], "with no face": nia.api("POST", "/you/face-blink", {"face": None, "blink": good})[0], "with no token": juno.api("POST", "/you/face-blink", {"face": face, "blink": good}, token=False)[0]}
            ctx, pg = browser_as(b, None)
            go(pg, "/signin")
            who["by nobody"] = pg.evaluate("async (b) => (await fetch('/you/face-blink', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': (document.querySelector('meta[name=\"social-csrf\"]') || {}).content || '' }, body: JSON.stringify(b) })).status", {"face": face, "blink": good})
            close_ctx(ctx, pg)
            check("...nor over a face that is not yours now, with no face, with no token, or by nobody", who == {"for another face": 409, "with no face": 409, "with no token": 403, "by nobody": 401} and db(KEPT, ("juno",)) == was, json.dumps(who))
            loud = juno.api("POST", "/you/face-blink", {"face": face, "blink": {"lines": [[INK.upper(), *good["lines"][0][1:]]], "gone": [5, 2, 2, [3, PINK]], "more": "x" * 40}})
            one = json.loads(db(KEPT, ("juno",))[0][1])
            check("what is kept is made here, not copied: one ink, each line once, and nothing it was not asked for", loud[0] == 200 and one == {"lines": [good["lines"][0]], "gone": [2, [3, PINK], 5]}, json.dumps(one)[:200])
            let_blink(juno)
            ctx, pg = browser_as(b, juno)
            go(pg, "/@juno", wait=3800)
            step(pg)
            pg.route("**/you/face-blink", lambda r: r.abort())
            tap(pg, "[data-blink-use]")
            pg.wait_for_function("() => { const s = document.querySelector('[data-step=blink] [data-face-say]'); return !s.hidden && s.textContent; }", timeout=9000)
            told = pg.evaluate("() => [document.querySelector('[data-step=blink] [data-face-say]').textContent, document.querySelector('[data-blink-use]').disabled, document.querySelector('[data-blink-back]').disabled, location.pathname]")
            ink = pg.evaluate(STAGE, LEFT)
            close_ctx(ctx, pg)
            check("one that did not arrive says so, the lines still there and the button ready", "connection" in told[0].lower() and told[1:] == [False, False, "/@juno"] and ink["ink"] > 0.03, json.dumps([told, ink]))
        except Exception as exc:  # noqa: BLE001
            stopped(8, exc)

    # ------------------------------------------------------------------ 9
    if part(9, "a report, and an account that goes"):
        try:
            set_face(ben)
            let_blink(ben)
            st = nia.api("POST", "/report", {"kind": "person", "target": "ben", "reason": "other", "note": ""})
            ctx, pg = browser_as(b, juno)
            go(pg, "/reports")
            card = pg.evaluate("() => { const c = [...document.querySelectorAll('[data-rep]')].find((x) => x.querySelector('.rep-blinks')); if (!c) return null; const s = c.querySelector('.rep-blinks svg'); return { paths: s.querySelectorAll('path').length, box: s.getAttribute('viewBox'), face: !!c.querySelector('.rep-blinks [data-skribl-face]'), says: c.querySelector('.rep-blinks').previousElementSibling.textContent, off: c.querySelector('form[action$=\"/reports/unblink\"] button').textContent }; }")
            check("somebody answering a report about a person sees what their face does, whole", st[0] in (200, 202) and card == {"paths": 2, "box": "0 0 707 707", "face": True, "says": "What their face does as it blinks:", "off": "Take it off"}, json.dumps([st[0], card]))
            with pg.expect_navigation(timeout=15000):
                pg.click("form[action$='/reports/unblink'] button")
            note, rows = pg.evaluate("() => (document.querySelector('.note') || {}).textContent || ''"), db(KEPT, ("ben",))
            go(pg, "/@ben", wait=600)
            theirs = pg.evaluate("() => document.querySelectorAll('[data-skribl-blink]').length")
            close_ctx(ctx, pg)
            check("...and takes it off alone: kept, shown to nobody, the face untouched", note.startswith("Their face keeps its eyes open now") and len(rows) == 1 and rows[0][2] is not None and theirs == 0 and face_of("ben"), f"{note!r} {len(rows)} {theirs}")
            let_blink(ben)
            told, note_ = [], lambda *a: told.append(a[2])  # noqa: E731
            with app.app_context():
                event.listen(orm.engine, "before_cursor_execute", note_)
                delete_person(orm.session, ben.id)
                orm.session.commit()
                event.remove(orm.engine, "before_cursor_execute", note_)
            check("an account that goes takes them all along, said by the code and not left to the database", any(q.lstrip().upper().startswith("DELETE FROM SOCIAL_BLINKS") for q in told) and db("select count(*) from social_blinks where person_id not in (select id from social_people)")[0][0] == 0 and db("select count(*) from social_people where handle = 'ben'")[0][0] == 0, str(db("select count(*) from social_blinks")))
        except Exception as exc:  # noqa: BLE001
            stopped(9, exc)

    # ------------------------------------------------------------------ 10
    if part(10, "its file lost on the way"):
        try:
            ctx, pg = browser_as(b, nia)
            pg.route("**/faceblink.js*", lambda r: r.abort())
            go(pg, "/@juno")
            pg.wait_for_function(DRAWN, timeout=20000)
            pg.wait_for_timeout(1500)
            v = pg.evaluate(EYES)
            close_ctx(ctx, pg)
            check("without its file the face draws itself and rests, its eyes open", v["s"] is None and v["left"]["purple"] > 50, json.dumps(v["left"]))
        except Exception as exc:  # noqa: BLE001
            stopped(10, exc)
    check("no page, console or CSP errors", not ERRS, "; ".join(ERRS[:4]))
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1][:60] for r in bad)))
sys.exit(1 if bad else 0)
