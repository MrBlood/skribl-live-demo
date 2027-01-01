"""A SITE OF ITS OWN, AND SOMEBODY ON IT IN A BROWSER, for the suites about a maker's name and the words behind it (verify_signed.py, verify_ways.py, verify_tide.py):
two people, drawings made to be looked at, words written by the Pad itself, a page whose frames can be held, and a flight heard at each of them.

  Rows(prefix, suite)      its parts and its rows;  .part(n), .check, .end(n)
  Asks(who)                the site asked with no browser
  See(b, who, **k)         somebody in one: .home, .page, .toob, .link, .end, .press, .shot, .run(js) with `T` the name, `E` its paper, `W` its words...
  Pen(b)                   the Pad's own hand: .write(text, look, size, ground) -> the words as a post keeps them
  post(words, bloob, ...)  a post of somebody's, and its drawing's address
"""
import base64
import hashlib
import hmac
import io
import json
import os
import pathlib
import re
import sys
import time
import tempfile
import threading

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "harness")]

from assertions import make_check  # noqa: E402
import owndb  # noqa: E402
import waits  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
    from PIL import Image, ImageChops, ImageDraw
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence that a maker's name brings a drawing's words.")
    raise SystemExit(77)

OWN = owndb.fresh(os.path.join(tempfile.mkdtemp(prefix="skribl-signed-"), "names.db"))
os.environ.update({"DATABASE_URL": OWN.url, "SECRET_KEY": "harness-signed-suite", "SKRIBL_CSRF_PROTECT": "1", "SKRIBL_RATE_MAX_POSTS": "1000000",
                   "SKRIBL_RATE_MAX_ATTEMPTS": "1000000", "SKRIBL_SOCIAL_HOME_HOSTS": "localhost", "BLOOBY_LOCK": "0"})
for _k in ("SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_SOCIAL_BLOOBS"):
    os.environ.pop(_k, None)

import sqlalchemy as sa  # noqa: E402
from werkzeug.serving import make_server  # noqa: E402
from app import app, db  # noqa: E402
import social.security as security  # noqa: E402
import social.signature as signature  # noqa: E402
from social.models import Follow, Person, Post, new_person_id, utcnow  # noqa: E402

for _bucket in list(security.LIMITS):
    security.LIMITS[_bucket] = (10 ** 9, security.LIMITS[_bucket][1])
with app.app_context():
    db.create_all()
SRV = make_server("127.0.0.1", 0, app, threaded=True)
threading.Thread(target=SRV.serve_forever, daemon=True).start()
BASE = f"http://localhost:{SRV.server_port}"
import logging  # noqa: E402
logging.getLogger("werkzeug").setLevel(logging.ERROR)

ERRS = []


class Rows:
    """A suite's rows, in parts: <prefix>_ONLY=<n>[,<m>] runs those alone (calibration); <prefix>_ENGINE asks another engine."""
    def __init__(self, prefix, suite):
        self.only = set(filter(None, os.environ.get(prefix + "_ONLY", "").split(",")))
        self.engine = os.environ.get(prefix + "_ENGINE", "chromium")
        self.suite, self.results = suite, []
        self.check = make_check(self.results, with_detail=True)

    def part(self, n):
        """Run what follows, if it is asked for. What stops it is a red row of its own, and the others go on."""
        def run(f):
            if self.only and str(n) not in self.only:
                return
            print(f"\n{n}")
            try:
                f()
            except Exception:  # noqa: BLE001 -- said as a row
                import traceback
                at = [f"{f.lineno}: {f.line}" for f in traceback.extract_tb(sys.exc_info()[2]) if f.filename == self.suite]
                self.check(f"part {n} came to its end", False, " < ".join(reversed(at))[:700] + " | " + traceback.format_exc().strip().splitlines()[-1][:300])
        return run

    def end(self, n):
        """The last part, no error on any page; then how it went."""
        if not self.only or str(n) in self.only:
            print(f"\n{n}")
            self.check("no page error, no error on the console, and nothing the page's own policy refused", not ERRS, "; ".join(ERRS)[:900])
        SRV.shutdown()
        fails = [r for r in self.results if not r[0]]
        print("\n" + "=" * 62)
        print(f"{len(self.results) - len(fails)}/{len(self.results)} passed" + ("  FAILURES: " + ", ".join(r[1] for r in fails) if fails else ""))
        raise SystemExit(1 if fails else 0)


def person(handle, name, admin=False):
    with app.app_context():
        p = Person(public_id=new_person_id(), handle=handle, handle_key=handle, display_name=name, user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow(), is_admin=admin)
        db.session.add(p)
        db.session.commit()
        return p.id, p.public_id


owner, juno = person("mr_bloob", "Mr. Bloob", admin=True), person("juno", "Juno Park")
with app.app_context():
    db.session.add(Follow(follower_id=owner[0], followed_id=juno[0]))
    db.session.commit()


def cookie(who):
    with app.test_request_context("/"):
        return security.site().serializer.dumps({"s": "names-" + who[1][-12:], "p": who[1], "g": 1})


class Asks:
    """The site asked with no browser."""
    def __init__(self, who=None):
        self.c, self.h = app.test_client(), {}
        if who:
            sid = "names-" + who[1][-12:]
            with app.test_request_context("/"):
                self.h = {security.CSRF_HEADER: security._b64(hmac.new(security.site().key, ("csrf|" + sid).encode(), hashlib.sha256).digest())}
            self.c.set_cookie(security.COOKIE, cookie(who), domain="localhost")

    def page(self, path):
        return self.c.get(path, base_url=BASE).get_data(as_text=True)

    def ask(self, path, body):
        return self.c.post(path, json=body, headers=self.h, base_url=BASE)

    def post(self, path, body):
        return self.ask(path, body).get_json()


WIDE, TALL, SQUARE = (816, 612), (531, 944), (612, 612)
PAPER, NIGHT = "#f6f2ea", "#17131f"
INK, VIOLET, RED = "#1f1b2e", "#7c5cff", "#e00000"


def line(col, *pts, size=7, **more):
    """A line through `pts`, in shares of the paper, a point every fiftieth of the way."""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        out += [(x0 + (x1 - x0) * i / 24, y0 + (y1 - y0) * i / 24) for i in range(24)]
    return col, size, [*out, pts[-1]], more


HOUSE = [line(INK, (.06, .78), (.94, .78)), line(INK, (.3, .78), (.3, .5), (.46, .3), (.62, .5), (.62, .78)), line(VIOLET, (.68, .5), (.78, .38), (.88, .5)), line(VIOLET, (.08, .5), (.18, .36), (.27, .5)), line(INK, (.42, .78), (.42, .62), (.5, .62), (.5, .78), size=5)]


def drawing(lines=HOUSE, size=WIDE, ground=PAPER, photo=None, pace=9, rest=0):
    w, h = size
    pts, groups, t = [], [], 0
    for col, wide, at, more in lines:
        for i, (x, y) in enumerate(at):
            pts.append({"x": round(x * w, 1), "y": round(y * h, 1), "t": t, "color": col, "size": wide, **({"start": True, **more} if not i else {}), **({"erase": True} if more.get("erase") else {})})
            t += pace
        groups.append(len(at))
        t += 120 if len(groups) != 2 else 120 + rest
    under = {"background": {"color": ground}}
    frame = {"strokes": pts, "strokeGroups": groups, **under, **({"photo": photo} if photo else {})}
    return {"frames": [frame], **under, "canvasSize": {"cssWidth": w, "cssHeight": h}, "playbackMode": "replay", "version": 2, "schemaVersion": 2, **still(lines, size, ground, photo)}


def url(im, kind="PNG"):
    b_ = io.BytesIO()
    im.save(b_, kind)
    return f"data:image/{kind.lower()};base64," + base64.b64encode(b_.getvalue()).decode()


def still(lines, size, ground, photo):
    """What a post rests on: the drawing, finished."""
    w = 1600 if size[0] >= size[1] else 900
    im = Image.new("RGB", (w, round(w * size[1] / size[0])), ground)
    if photo:
        im = Image.open(io.BytesIO(base64.b64decode(photo["data"].split(",")[1]))).convert("RGB").resize(im.size)
    base, d = im.copy(), ImageDraw.Draw(im)
    for col, wide, at, more in lines:
        k = im.width / size[0]
        for (x0, y0), (x1, y1) in zip(at, at[1:]):
            a, b_, r = (x0 * im.width, y0 * im.height), (x1 * im.width, y1 * im.height), wide * k / 2
            if more.get("erase"):
                box = [round(v) for v in (min(a[0], b_[0]) - r, min(a[1], b_[1]) - r, max(a[0], b_[0]) + r, max(a[1], b_[1]) + r)]
                im.paste(base.crop(box), box[:2])
                continue
            d.line([a, b_], fill=col, width=round(2 * r))
            d.ellipse([b_[0] - r, b_[1] - r, b_[0] + r, b_[1] + r], fill=col)
    card = Image.new("RGB", (1200, 630), "#ffffff")
    s = min(1092 / size[0], 492 / size[1])
    small = im.resize((round(size[0] * s), round(size[1] * s)))
    card.paste(small, (round((1200 - small.width) / 2), round((546 - small.height) / 2)))
    return {"thumbnail": url(card), "thumbnailLarge": url(im)}


def photo(col=(96, 52, 28), corner=None):
    """A dark table, its grain a little lighter: every colour there is but the site's own. `corner`: another where a name stands."""
    im = Image.new("RGB", (816, 612), col)
    d = ImageDraw.Draw(im)
    for y in range(0, 612, 9):
        d.line([(0, y), (816, y + 40)], fill=tuple(min(255, v + 34) for v in col), width=3)
    if corner:
        d.rectangle([600, 480, 816, 612], fill=corner)
    return {"data": url(im, "JPEG"), "name": "t.jpg", "fit": "cover", "offset": {"x": .5, "y": .5}, "zoom": 1, "opacity": 1, "blur": 0}


def post(words, bloob=None, who=juno, more=None, **kw):
    """A post of somebody's; its address, and its drawing's."""
    p = {**drawing(**kw), **(more or {})}
    if bloob:
        p["bloob"] = {**bloob, "for": "all"}
    for _ in range(4):      # (the rig's SQLite answers "resting" where two write in one instant, as a page left open keeps its draft; the live site's takes both)
        a = Asks(who).post("/posts", {"words": words, "payload": p})
        if (a or {}).get("error") != "resting":
            break
        time.sleep(.4)
    assert a and a.get("ok"), a
    return a["post"], OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (a["post"],)).fetchone()[0]


POEM = "Turn left where the moss begins.\nThe door is never locked.\nShe hears you on the path."
DESK = dict(viewport={"width": 1280, "height": 860}, device_scale_factor=1)
PHONE = dict(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True)
QUIET = "try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}"
WATCH = "document.addEventListener('securitypolicyviolation', (e) => (window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));"
# A PAGE WHOSE FRAMES CAN BE HELD (window.HOLD = true): what asks for the next one waits for frame(ms), which gives each its turn, that much later. So any
# moment of a flight can be looked at, whatever this machine is doing.
HELD = """(() => { const R = window.requestAnimationFrame.bind(window), C = window.cancelAnimationFrame.bind(window), q = new Map(); let n = 1e9, now = 0; window.HOLD = false;
  window.requestAnimationFrame = (f) => window.HOLD ? (q.set(++n, f), n) : R(f); window.cancelAnimationFrame = (i) => { if (!q.delete(i)) C(i); };
  window.frame = (ms) => { now = (now || performance.now()) + ms; const all = [...q.values()]; q.clear(); all.forEach((f) => f(now)); return q.size; };
  window.letGo = () => { window.HOLD = false; const all = [...q.values()]; q.clear(); all.forEach((f) => R(f)); now = 0; }; })();"""
# How far each lift has come, at each of its frames, and what it was given: heard from the moment the file is there.
HEAR = """window.LIFTS = []; window.S = []; Object.defineProperty(window, 'SkriblInkLift', { configurable: true, get: () => undefined, set: (I) => { const M = I.make;
  I.make = (o) => { LIFTS.push(o); const on = o.on; o.on = (s) => { S.push([document.timeline.currentTime, s]); on && on(s); }; return M(o); };
  Object.defineProperty(window, 'SkriblInkLift', { configurable: true, writable: true, value: I }); } });"""
# `q` the post, `T` the name on it, `E` its paper, `W` its words once they came, `L` the drawing's player, `P` the words'.
AT = "const T = [...document.querySelectorAll(q + ' [data-skribl-name]')].filter((e) => e.getClientRects().length || !e.offsetParent)[0], E = T && T.nextElementSibling, W = T && T._two && T._two.words(), P = W && W.player, L = E && E._skriblInline;"

# Where the name is, and all it could be in the way of; `hit`, what a finger in the middle of it, and at each end of it, comes down on.
STAND = """() => { const n = T.querySelector('svg').getBoundingClientRect(), f = E.getBoundingClientRect(), a = getComputedStyle(T, '::after'), r = T.getBoundingClientRect(), v = (e) => { const c = e && e.getClientRects()[0]; return c && c.width && getComputedStyle(e).visibility !== 'hidden' && +getComputedStyle(e).opacity > .05 ? c : null; };
  const veil = E.querySelector('.skribl-inline-veil'), pill = E.classList.contains('is-says') && v(veil && (veil.querySelector('.skribl-inline-play') || veil.firstElementChild)), ends = [...E.querySelectorAll('.db-end.is-up button')].map(v).filter(Boolean);
  const over = (c) => c && Math.min(c.right, n.right) - Math.max(c.left, n.left) > 0 && Math.min(c.bottom, n.bottom) - Math.max(c.top, n.top) > 0, hit = (x) => T.contains(document.elementFromPoint(n.left + n.width * x, n.top + n.height * .5));
  return { in: [n.left - f.left, f.right - n.right, n.top - f.top, f.bottom - n.bottom].map((x) => +x.toFixed(1)), wide: +(n.width / f.width).toFixed(3), high: +n.height.toFixed(1), reach: [r.width - parseFloat(a.left) - parseFloat(a.right), r.height - parseFloat(a.top) - parseFloat(a.bottom)].map(Math.round),
    pill: pill && [pill.left, pill.right].map((x) => Math.round(x - f.left)), clash: !!over(pill) || ends.some(over), ends: ends.length, hit: [.15, .5, .85].map(hit), up: T._two.side() }; }"""


class Held:
    """Files held back by a switch (`shut`): whatever asks for one waits until it is let go, however often it is asked for. `never`: refused instead."""
    def __init__(self, pg, which, never=False):
        self.shut, self.never, self.asked, self.seen = True, never, [], 0
        pg.route(which, self.hear)

    def hear(self, r):
        self.seen += 1
        if not self.shut:
            r.continue_()
        elif self.never:
            r.abort()
        else:
            self.asked.append(r)

    def go(self):
        self.shut, waiting, self.asked = False, self.asked, []
        for r in waiting:
            r.continue_()


class See:
    """Somebody on the site, in a browser of their own: the owner, unless it is said."""
    def __init__(self, b, who=owner, before=None, **kw):
        self.ctx = b.new_context(**(kw if kw.get("no_viewport") else {**DESK, **kw}))      # (no_viewport: a browser that is itself at its scale, at_scale)
        self.ctx.set_default_timeout(15000)
        self.ctx.set_default_navigation_timeout(60000)
        self.touch = bool(kw.get("has_touch"))
        self.ctx.add_init_script(QUIET + WATCH + HELD + HEAR)
        if who:
            self.ctx.add_cookies([{"name": security.COOKIE, "value": cookie(who), "url": BASE}])
        self.pg = self.ctx.new_page()
        self.asked, self.files = [], []
        self.pg.on("request", lambda r: self.asked.append(r.url.split(BASE)[-1]) if "bloob.json" in r.url or "/api/skribls/" in r.url else self.files.append(r.url.split("/")[-1].split("?")[0]) if r.resource_type in ("script", "stylesheet") else None)
        self.pg.on("pageerror", lambda e: ERRS.append(f"{e} @ {self.pg.url}"[:300]))
        self.pg.on("console", lambda m: ERRS.append(f"console: {m.text[:200]} @ {self.pg.url}") if m.type == "error" and "Failed to load resource" not in m.text else None)
        if before:
            before(self)
        self.q = None

    def home(self, pid, ready=True):
        self.pg.goto(BASE + "/?feed=everyone")
        self.q = f'.post-card[data-post="{pid}"]'
        if not self.pg.locator(self.q).count():      # (Home has twenty at a time, and what is posted here goes past that: it is the newest again)
            with app.app_context():
                db.session.execute(sa.update(Post).where(Post.public_id == pid).values(created_at=utcnow()))
                db.session.commit()
            self.pg.goto(BASE + "/?feed=everyone")
        if ready:
            self.ready()
        self.pg.evaluate("(q) => document.querySelector(q).scrollIntoView({ block: 'center' })", self.q)
        self.pg.wait_for_timeout(150)
        return self

    def page(self, pid, ready=True, more=""):
        self.pg.goto(BASE + "/p/" + pid + more)
        self.q = ".post-page"
        return self.ready() if ready else self

    def toob(self, pid):
        self.pg.goto(BASE + "/watch?show=everyone&start=" + pid)
        self.q = f'.wt-slide .post-card[data-post="{pid}"]'
        return self.ready()

    def link(self, sid, flip=False):
        self.pg.goto(BASE + "/s/" + sid)
        self.q = "body"
        self.ready()
        if not flip:      # (a Flip's lines are its pages')
            self.pg.wait_for_function("() => typeof strokes !== 'undefined' && strokes.length > 0")
        return self

    def ready(self):
        self.until("!!(T && T._two && !T.hidden)")
        return self

    def run(self, js, *a):
        return self.pg.evaluate("([q, ...a]) => { " + AT + " return (" + js + ")(...a); }", [self.q, *a])

    def until(self, js, **kw):
        # (Asked by the clock and not at a frame, since a page's frames may be held.)
        self.pg.wait_for_function("(q) => { " + AT + " return " + js + "; }", arg=self.q, polling=40, **kw)

    def end(self, calm=True):
        """Its drawing at its end, signed, whatever it was doing; and its ink, once it has stirred, at rest (`calm`)."""
        self.run("() => L.load().then(() => { L.seek(1e9); })")
        self.until("!T.classList.contains('is-away') && !T.getAnimations({ subtree: true }).length")
        if calm:
            self.until("LIFTS.length && !E.querySelector('.skribl-lift')")
        return self

    def press(self, to=None):
        t = self.pg.locator(f"{self.q} [data-skribl-name]").first
        (t.tap if self.touch else t.click)()
        if to:
            self.lands(to)
        return self

    def lands(self, to):
        self.until("T._two.side() === '%s' && !E.querySelector('.skribl-lift')" % to)
        return self

    def shot(self, more=0):
        """The paper, as painted, and `more` of the page round it."""
        r = self.run("() => { const r = E.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
        return Image.open(io.BytesIO(self.pg.screenshot(clip={"x": r[0] - more, "y": r[1] - more, "width": r[2] + 2 * more, "height": r[3] + 2 * more}))).convert("RGB")

    def close(self):
        try:
            ERRS.extend("refused: " + v for v in self.pg.evaluate("() => window.__csp || []"))
        except Exception:  # noqa: BLE001 -- a page on its way somewhere
            pass
        self.ctx.close()


def contrast(a, b_):
    def lum(c):
        v = [x / 255 for x in c]
        v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
        return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
    x, y = sorted((lum(a), lum(b_)), reverse=True)
    return (x + .05) / (y + .05)


def unlike(a, b_, by=48, leave=None):
    """What share of two pictures is not the same, in hundredths; `leave` a box, in shares of them, that is not asked about."""
    d = ImageChops.difference(a, b_.resize(a.size) if b_.size != a.size else b_).convert("L")
    if leave:
        ImageDraw.Draw(d).rectangle([round(leave[0] * d.width), round(leave[1] * d.height), round(leave[2] * d.width), round(leave[3] * d.height)], fill=0)
    return round(sum(d.histogram()[by:]) * 100 / (d.width * d.height), 3)


def shade(a, b_, leave=None):
    """How far apart two pictures are all over, 0 to 255, however little it is at any one place; `leave` as unlike's."""
    d = ImageChops.difference(a, b_.resize(a.size) if b_.size != a.size else b_).convert("L")
    if leave:
        ImageDraw.Draw(d).rectangle([round(leave[0] * d.width), round(leave[1] * d.height), round(leave[2] * d.width), round(leave[3] * d.height)], fill=0)
    return round(sum(k * n for k, n in enumerate(d.histogram())) / (d.width * d.height), 2)


rgb = lambda s: [float(v) for v in re.findall(r"[\d.]+", s or "")[:3]]  # noqa: E731
near = lambda a, b_, by=1: abs(a - b_) <= by  # noqa: E731


def at_scale(pw, scale, engine="chromium", wide=760, high=900):
    """A browser that IS at that many dots to a pixel, where one told to imitate it rounds as no screen does, and what See wants with it. (Another engine
    can only be told.)"""
    if engine != "chromium":
        return getattr(pw, engine).launch(), dict(viewport={"width": wide, "height": high}, device_scale_factor=scale)
    return pw.chromium.launch(args=[f"--force-device-scale-factor={scale}", f"--window-size={wide},{high}"]), dict(no_viewport=True)


class Pen:
    """THE PAD ITSELF, writing words on each paper they are read on."""
    def __init__(self, b):
        self.see = See(b, juno)
        self.pg = self.see.pg
        self.pg.goto(BASE + "/skribl-pad")
        self.pg.wait_for_function(waits.EDITOR_UP)

    def write(self, text, look, size=WIDE, ground=PAPER):
        self.pg.evaluate("(p) => { window.skriblSide && skriblSide('skribl', true); loadSkribl(p); }", {k: v for k, v in drawing(size=size, ground=ground).items() if not k.startswith("thumb")})
        self.pg.wait_for_timeout(150)
        self.pg.evaluate("() => skriblSide('bloob')")
        self.pg.wait_for_function("() => !!window.SkriblSides && SkriblSides.side() === 'bloob' && !SkriblSides.moving()")
        self.pg.evaluate("() => { SkriblSides.words.start(); SkriblSides.words.field.select(); }")
        self.pg.keyboard.insert_text(text)
        self.pg.wait_for_function("(t) => (bloob.kept() || {}).text === t", arg=text)
        kept = self.pg.evaluate("async (l) => { if (l) await SkriblSides.words.look(l); await new Promise((ok) => setTimeout(ok, 350)); const b = bloob.kept(), as = await SkriblSides.writing(); return { v: 1, text: b.text, look: b.look, as }; }", look)
        assert kept["as"] and kept["text"] == text, str(kept)[:200]
        return kept

    def close(self):
        self.see.close()


# How light a picture is all over; and a flight held by the page's own clock, `ms` on from where it was.
light = lambda im: round(sum(im.convert("L").histogram()[k] * k for k in range(256)) / (im.width * im.height), 1)  # noqa: E731


def held(s, ms):
    """The page's frames held from here, a flight begun, and it `ms` on."""
    s.pg.evaluate("() => { HOLD = true; }")
    s.press()
    s.until("!!E.querySelector('.skribl-lift')")
    return on(s, ms)


def on(s, ms):
    s.pg.evaluate("(ms) => { for (let t = 0; t < ms; t += 16) frame(16); }", ms)
    s.pg.wait_for_timeout(60)
    return s


def landing(s, there, by=60):
    """The end of a flight whose frames are held, as it comes to its words: what flew still over what it came to, going from it. That is a real animation's
    time, so it is held too, and looked at from its first moment to its last: how unlike `there` each is. (Looked at as it went, a busy machine saw a frame
    too soon, its last word half written, or was too late to see anything.)"""
    s.run("() => { for (let i = 0; i < 40 && T._two.side() !== 'bloob'; i++) frame(16); const st = E.querySelector('.skribl-lift'); if (st) st.getAnimations().forEach((a) => a.pause()); }")
    out = []
    for t in (0, 45, 90, 135):
        s.run("(t) => { const st = E.querySelector('.skribl-lift'); if (st) st.getAnimations().forEach((a) => { a.currentTime = t; }); }", t)
        s.pg.wait_for_timeout(50)
        out.append(unlike(there, s.shot(), by))
    held_ = s.run("() => !!E.querySelector('.skribl-lift')")
    s.run("() => { const st = E.querySelector('.skribl-lift'); if (st) st.getAnimations().forEach((a) => a.play()); letGo(); }")
    s.lands("bloob")
    return out if held_ else [99]
