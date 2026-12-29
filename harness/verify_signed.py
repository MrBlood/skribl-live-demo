#!/usr/bin/env python3
"""A maker's name on a drawing that has words, in place of its paper's two tabs (the signature, Dec 28; social/signature.py, skribl_inline's `signed`,
lib/signedname.js, lib/inklift.js, signed.css): touched, the drawing's own lines become its words, and touched again they go back.

On the site itself, in a browser, people signed in. What the words are once they are up, and who may read them, is verify_bloobread.py's; this is the name,
and how one side becomes the other.

  1. who has names: the site's admin, once they have picked them in Settings, and nobody else; everybody's page is as it was.
  2. whose name it is: their first name as it is now, in the Skribl hand, whatever letters it has.
  3. where it stands: in the corner of its paper, on any drawing and any screen, clear of what says how long it took, with a finger's room.
  4. its ink, on any paper and on a photo.
  5. touched: from what was there, to the words where they lie, and back to what was there; the page under it does not move.
  6. touched on the way, and again and again.
  7. which lines fly: what there is to see, in the order it was drawn; none of what was rubbed out; and where there is no line, out of the name.
  8. the name is the last thing the pen does; and the ink stirs, once.
  9. no motion wanted.
 10. full screen, BloobToob, a wrapped one, a Flip, a page opened on its words.
 11. the page a drawing's link opens.
 12. words, a drawing and files that are slow, or do not come.
 13. no page error, and nothing the page's own policy refused.

SIGNED_ONLY=<n>[,<m>] runs those parts (calibration). SIGNED_ENGINE=webkit asks another engine.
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
import tempfile
import threading

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "harness")]

from assertions import make_check  # noqa: E402
import waits  # noqa: E402
import owndb  # noqa: E402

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

ONLY = set(filter(None, os.environ.get("SIGNED_ONLY", "").split(",")))
ENGINE = os.environ.get("SIGNED_ENGINE", "chromium")
results = []
check = make_check(results, with_detail=True)
ERRS = []


def part(n):
    """Run what follows, if it is asked for. What stops it is a red row of its own, and the others go on."""
    def run(f):
        if ONLY and str(n) not in ONLY:
            return
        print(f"\n{n}")
        try:
            f()
        except Exception:  # noqa: BLE001 -- said as a row
            import traceback
            at = [f"{f.lineno}: {f.line}" for f in traceback.extract_tb(sys.exc_info()[2]) if f.filename == __file__][1:]
            check(f"part {n} came to its end", False, " < ".join(reversed(at))[:700] + " | " + traceback.format_exc().strip().splitlines()[-1][:300])
    return run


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
    """The site asked with no browser. `names`: with the pick a browser keeps."""
    def __init__(self, who=None, names=False):
        self.c, self.h = app.test_client(), {}
        if who:
            sid = "names-" + who[1][-12:]
            with app.test_request_context("/"):
                self.h = {security.CSRF_HEADER: security._b64(hmac.new(security.site().key, ("csrf|" + sid).encode(), hashlib.sha256).digest())}
            self.c.set_cookie(security.COOKIE, cookie(who), domain="localhost")
        if names:
            self.c.set_cookie(signature.TRY_COOKIE, "names", domain="localhost")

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
    a = Asks(who).post("/posts", {"words": words, "payload": p})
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


class See:
    """Somebody on the site, in a browser of their own: the owner, with names, unless it is said."""
    def __init__(self, b, who=owner, names=True, before=None, **kw):
        self.ctx = b.new_context(**{**DESK, **kw})
        self.ctx.set_default_timeout(15000)
        self.ctx.set_default_navigation_timeout(60000)
        self.touch = bool(kw.get("has_touch"))
        self.ctx.add_init_script(QUIET + WATCH + HELD + HEAR)
        if who:
            self.ctx.add_cookies([{"name": security.COOKIE, "value": cookie(who), "url": BASE}])
        if names:
            self.ctx.add_cookies([{"name": signature.TRY_COOKIE, "value": "names", "url": BASE}])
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


rgb = lambda s: [float(v) for v in re.findall(r"[\d.]+", s or "")[:3]]  # noqa: E731
near = lambda a, b_, by=1: abs(a - b_) <= by  # noqa: E731
# Where the name is, and all it could be in the way of; `hit`, what a finger in the middle of it, and at each end of it, comes down on.
STAND = """() => { const n = T.querySelector('svg').getBoundingClientRect(), f = E.getBoundingClientRect(), a = getComputedStyle(T, '::after'), r = T.getBoundingClientRect(), v = (e) => { const c = e && e.getClientRects()[0]; return c && c.width && getComputedStyle(e).visibility !== 'hidden' && +getComputedStyle(e).opacity > .05 ? c : null; };
  const veil = E.querySelector('.skribl-inline-veil'), pill = E.classList.contains('is-says') && v(veil && (veil.querySelector('.skribl-inline-play') || veil.firstElementChild)), ends = [...E.querySelectorAll('.db-end.is-up button')].map(v).filter(Boolean);
  const over = (c) => c && Math.min(c.right, n.right) - Math.max(c.left, n.left) > 0 && Math.min(c.bottom, n.bottom) - Math.max(c.top, n.top) > 0, hit = (x) => T.contains(document.elementFromPoint(n.left + n.width * x, n.top + n.height * .5));
  return { in: [n.left - f.left, f.right - n.right, n.top - f.top, f.bottom - n.bottom].map((x) => +x.toFixed(1)), wide: +(n.width / f.width).toFixed(3), high: +n.height.toFixed(1), reach: [r.width - parseFloat(a.left) - parseFloat(a.right), r.height - parseFloat(a.top) - parseFloat(a.bottom)].map(Math.round),
    pill: pill && [pill.left, pill.right].map((x) => Math.round(x - f.left)), clash: !!over(pill) || ends.some(over), ends: ends.length, hit: [.15, .5, .85].map(hit), up: T._two.side() }; }"""

# How much ink is in the air where each of the writing's own dots goes.
DOTS = """() => { const o = LIFTS[LIFTS.length - 1], c = E.querySelector('.skribl-lift').lastElementChild, k = c.width / o.size[0], g = c.getContext('2d');
  return o.words.strokes.filter((q) => { let l = 0; for (let i = 1; i < q.pts.length; i++) l += Math.hypot(q.pts[i].x - q.pts[i - 1].x, q.pts[i].y - q.pts[i - 1].y); return l < 3; })
    .map((q) => g.getImageData(Math.round(q.pts[0].x * k), Math.round(q.pts[0].y * k), 1, 1).data[3]); }"""


def well(z, small=False):
    """A name that stands as it should."""
    return min(z["in"]) >= 0 and z["in"][1] <= 26 and z["in"][3] <= 22 and z["wide"] <= .465 and not z["clash"] and z["hit"] == [True] * 3 and (small or min(z["reach"]) >= 44)


with sync_playwright() as pw:
    b = getattr(pw, ENGINE).launch()

    # WRITTEN BY THE PAD ITSELF, on each paper it is read on.
    pen = See(b, juno, names=False)
    pen.pg.goto(BASE + "/skribl-pad")
    pen.pg.wait_for_function(waits.EDITOR_UP)

    def write(text, look, size=WIDE, ground=PAPER):
        pen.pg.evaluate("(p) => { window.skriblSide && skriblSide('skribl', true); loadSkribl(p); }", {k: v for k, v in drawing(size=size, ground=ground).items() if not k.startswith("thumb")})
        pen.pg.wait_for_timeout(150)
        pen.pg.evaluate("() => skriblSide('bloob')")
        pen.pg.wait_for_function("() => !!window.SkriblSides && SkriblSides.side() === 'bloob' && !SkriblSides.moving()")
        pen.pg.evaluate("() => { SkriblSides.words.start(); SkriblSides.words.field.select(); }")
        pen.pg.keyboard.insert_text(text)
        pen.pg.wait_for_function("(t) => (bloob.kept() || {}).text === t", arg=text)
        kept = pen.pg.evaluate("async (l) => { if (l) await SkriblSides.words.look(l); await new Promise((ok) => setTimeout(ok, 350)); const b = bloob.kept(), as = await SkriblSides.writing(); return { v: 1, text: b.text, look: b.look, as }; }", look)
        assert kept["as"] and kept["text"] == text, str(kept)[:200]
        return kept

    poem = write(POEM, {"style": "script", "size": .058})
    tall_poem = write("You can let go\nof almost\nanything.", {"style": "skribl", "size": .085}, TALL)
    bare = {k: v for k, v in poem.items() if k != "as"}
    A, a_sid = post("Come round.", poem)

    @part(1)
    def _():
        N, _n = post("Nothing on its back.")
        n = lambda who, path, names=True: [Asks(who, names).page(path).count(x) for x in ('data-skribl-name="', 'data-skribl-two="')]  # noqa: E731
        say = {k: n(*v) for k, v in {"the owner": (owner, "/p/" + A), "not picked": (owner, "/p/" + A, False), "somebody else": (juno, "/p/" + A), "nobody": (None, "/p/" + A), "none on its back": (owner, "/p/" + N)}.items()}
        check("a drawing with words has its maker's name for the site's admin once they have picked it, in the two tabs' place; everybody else has the tabs, whatever their browser says, and a drawing with none has neither",
              say == {"the owner": [1, 0], "not picked": [0, 1], "somebody else": [0, 1], "nobody": [0, 1], "none on its back": [0, 0]}, json.dumps(say))
        feeds = [n(owner, p) for p in ("/?feed=everyone", "/bloobtoob?show=everyone&start=" + A, "/s/" + a_sid)] + [n(juno, "/s/" + a_sid), n(None, "/s/" + a_sid)]
        check("...on Home, in BloobToob, and on the page its link opens", feeds == [[1, 0]] * 3 + [[0, 1]] * 2, json.dumps(feeds))
        k = Asks(owner)
        got = [k.ask("/you/watching", {"which": "signed", "to": "names"})]
        up = n(owner, "/p/" + A, False), k.page("/p/" + A).count('data-skribl-name="')
        got.append(k.ask("/you/watching", {"which": "signed", "to": "tabs"}))
        back = k.page("/p/" + A).count('data-skribl-name="')
        others = [Asks(juno).ask("/you/watching", {"which": "signed", "to": "names"}).status_code, k.ask("/you/watching", {"which": "signed", "to": "both"}).status_code, k.ask("/you/watching", {"which": "signed", "to": None}).status_code]
        check("...it is picked in Settings, on the browser it is picked in, and put back there; nobody else can pick it, and nothing else can be picked", [r.status_code for r in got] == [200, 200] and up == ([0, 1], 1) and back == 0 and others == [400] * 3
              and "HttpOnly" in got[0].headers["Set-Cookie"], json.dumps([up, back, others, got[0].headers.get("Set-Cookie")]))
        rows = [Asks(who).page("/you").count('data-wt-switch="signed"') for who in (owner, juno)]
        s = See(b, names=False)
        s.pg.goto(BASE + "/you")
        s.pg.locator('[data-wt-switch="signed"] [data-choice="names"]').click()
        s.pg.wait_for_function("() => document.querySelector('[data-wt-switch=signed] [data-choice=names]').getAttribute('aria-pressed') === 'true'")
        s.pg.wait_for_load_state("networkidle")
        said = s.pg.locator('[data-wt-switch="signed"] + [data-wt-say]').text_content()
        s.page(A)
        names = s.pg.locator("[data-skribl-name]").count()
        s.pg.goto(BASE + "/you")
        on = s.pg.locator('[data-wt-switch="signed"] [data-choice="names"]').get_attribute("aria-pressed")
        s.pg.locator('[data-wt-switch="signed"] [data-choice="tabs"]').click()
        s.pg.wait_for_load_state("networkidle")
        s.pg.goto(BASE + "/p/" + A)
        s.pg.wait_for_selector("[data-skribl-two]:not([hidden])")
        check("...the row is on the owner's own Settings and on nobody else's; a press is the change, it says what it does, and it is there when they come back", rows == [1, 0] and names == 1 and "Only you" in said and on == "true" and s.pg.locator("[data-skribl-name]").count() == 0, json.dumps([rows, names, said, on]))
        s.close()
        mine = {"signed.css", "signedname.js", "inklift.js", "papertabs.css", "papertabs.js", "twosides.js", "bloobwatch.js"}
        files = {}
        for name, who, names_, pid in (("a name", owner, True, A), ("two tabs", juno, False, A), ("no words", owner, True, N)):
            s = See(b, who, names=names_)
            s.pg.goto(BASE + "/p/" + pid)
            s.pg.wait_for_function("() => document.querySelector('.post-page [data-skribl-inline]')._skriblInline")
            s.pg.wait_for_timeout(700)
            files[name] = sorted(mine & set(s.files))
            s.close()
        check("a page with a name on it brings the name's three files with the words' own; one with the tabs brings none of the three, and one with no words nothing at all",
              files["a name"] == sorted(mine) and files["two tabs"] == sorted(mine - {"signed.css", "signedname.js", "inklift.js"}) and files["no words"] == [], json.dumps(files))
        t = Asks(owner, True).page("/p/" + A)
        check("...and what it says is not in the page: the words come from their own address, as ever", "moss begins" not in t and "never locked" not in t)

    @part(2)
    def _():
        def shown(name, handle="x1", who=None):
            """What a page draws of somebody called `name`: what it says, how many paths, and their picture."""
            with app.app_context():
                p = Person(handle=handle, display_name=name)
            with app.test_request_context("/", headers={"Cookie": f"{security.COOKIE}={cookie(owner)}; {signature.TRY_COOKIE}=names"}):
                return signature.signature_of(p)
        got = {n_: shown(n_, "th_park") for n_ in ("Juno Park", "José", "ÉMILIE", "Zoë B.", "Dr. Ana Ruiz", "Ольга", "李雷", "Theo ☂", "x")}
        says = {k: v["say"] for k, v in got.items()}
        check("it is their first name, as the site calls them in a sentence", says == {"Juno Park": "Juno", "José": "José", "ÉMILIE": "ÉMILIE", "Zoë B.": "Zoë", "Dr. Ana Ruiz": "Dr. Ana Ruiz", "Ольга": "Ольга", "李雷": "李雷", "Theo ☂": "Theo", "x": "x"}, json.dumps(says, ensure_ascii=False))
        by_handle = shown("th_park", "th_park")["d"]
        check("...in the Skribl hand, whatever accents it has; in letters no hand here has, it is their @handle that is written, and their name that is said", all(got[k]["d"] == by_handle for k in ("Ольга", "李雷")) and all(got[k]["d"] != by_handle for k in ("José", "ÉMILIE", "Zoë B.", "Theo ☂"))
              and got["José"]["d"] != shown("Jose")["d"], json.dumps({k: len(v["d"]) for k, v in got.items()}, ensure_ascii=False))
        spare, hand = signature._hand("print")[0], signature._hand("skribl")[0]
        tops = lambda lines: max(p[1] for r in lines for p in r)  # noqa: E731
        made = {c: signature._letter(c, False) for c in "áéóúýàèòùäëöüÿãñõç" + "ÁÉÑÜÇ"}
        check("...an accent over the hand's own letter, a capital's as high as a capital needs it, and Print's where the hand has neither",
              all(v and v != spare.get(c) for c, v in made.items()) and tops(made["É"]) > tops(hand["E"]) + .05 and tops(made["é"]) > tops(hand["e"]) + .05 and signature._letter("å", False) == spare["å"], json.dumps({c: len(v or []) for c, v in made.items()}, ensure_ascii=False))
        sizes = {k: (v["wide"], v["high"], sum(len(d) for d, _w in v["d"])) for k, v in got.items()}
        check("...a few lines of it, light enough for every card on a page", all(s_[2] < 2600 for s_ in sizes.values()) and sizes["Dr. Ana Ruiz"][0] <= signature.WIDEST + 30, json.dumps(sizes, ensure_ascii=False))
        m = re.search(r'<button type="button" class="skribl-name".*?</svg>', Asks(owner, True).page("/p/" + A), re.S).group(0)
        check("...lines and never letters on the page: a button that says what it does, and nothing in it for a reader to spell", 'aria-label="Read what Juno wrote"' in m and "<text" not in m and 'aria-hidden="true"' in m and "Juno" not in re.sub(r'\w[\w-]*="[^"]*"', "", m), m[:260])
        with app.app_context():
            p = db.session.get(Person, juno[0])
            p.display_name = "June Park"
            db.session.commit()
        now = Asks(owner, True).page("/p/" + A)
        with app.app_context():
            db.session.get(Person, juno[0]).display_name = "Juno Park"
            db.session.commit()
        check("...as it is now, and not as it was when they posted", "Read what June wrote" in now)

    @part(3)
    def _():
        T_, _t = post("A tall one.", tall_poem, size=TALL)
        Q_, _q = post("A square.", poem, size=SQUARE)
        with app.app_context():
            long_ = Person(public_id=new_person_id(), handle="wilhelmina", handle_key="wilhelmina", display_name="Wilhelmina Fitzgerald", user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow())
            db.session.add(long_)
            db.session.commit()
            wil = long_.id, long_.public_id
        W_, _w = post("A long name on a tall one.", tall_poem, who=wil, size=TALL)
        saw, bad = {}, {}
        for name, kw in (("own", PHONE), ("small", {**PHONE, "viewport": {"width": 320, "height": 568}}), ("side", {**PHONE, "viewport": {"width": 874, "height": 402}}), ("small side", {**PHONE, "viewport": {"width": 568, "height": 320}}), ("desk", DESK)):
            s = See(b, **kw)
            for pid, shape in ((A, "wide"), (T_, "tall"), (Q_, "square"), (W_, "a long name")):
                for where in ("home", "page"):
                    getattr(s, where)(pid)
                    if where == "page":
                        s.end()
                    s.run("() => T.scrollIntoView({ block: 'center' })")
                    s.pg.wait_for_timeout(250)
                    z = saw[f"{name} {where} {shape}"] = s.run(STAND)
                    if not well(z, small=name.startswith("small") and shape in ("tall", "a long name")):
                        bad[f"{name} {where} {shape}"] = z
            s.close()
        check("it stands in the corner of its paper at the bottom right, whole, on any shape and any screen, no wider than its share however long it is, and nothing lies over it", not bad, json.dumps(bad or list(saw.items())[:3]))
        pills = {k: z["pill"] for k, z in saw.items() if "home" in k}
        check("...clear of what says how long it took to draw, which steps to the other end, and stands over it where the paper has no room for the two", all(p and p[0] < 24 for p in pills.values()), json.dumps(pills))
        s = See(b, **PHONE).page(A)
        s.pg.wait_for_selector(".post-page .db-end.is-up button")
        s.pg.wait_for_timeout(300)
        z = s.run(STAND)
        check("...and of what a finished drawing offers", z["ends"] >= 1 and well(z), json.dumps(z))
        s.close()
        # What a page puts where its maker put it.
        s = See(b, **PHONE)
        s.pg.route("**/p/" + A, lambda r: r.fulfill(response=(got := r.fetch()), body=got.text().replace('data-wide="', 'data-place="0.2 0.12" data-wide="', 1)))
        s.page(A).end()
        z = s.run("() => { const n = T.getBoundingClientRect(), f = E.getBoundingClientRect(); return [(n.left + n.width / 2 - f.left) / f.width, (n.top + n.height / 2 - f.top) / f.height, E.classList.contains('name-left'), E.style.getPropertyValue('--name-room')]; }")
        s.close()
        check("...or where its maker put it, and up there it asks no room of anything at the foot", near(z[0], .2, .02) and near(z[1], .12, .02) and z[2] is False and z[3] == "0.0px", json.dumps(z))
        s = See(b, **PHONE).page(A).end()
        at = []
        for w_ in (375, 430, 402):
            s.pg.set_viewport_size({"width": w_, "height": 812})
            waits.sized(s.pg, w_, 812)
            s.pg.wait_for_timeout(120)
            at.append(s.run(STAND)["in"])
        s.close()
        check("...and it is there again when the page is another width", all(0 <= a[1] <= 26 and 0 <= a[3] <= 22 for a in at), json.dumps(at))

    @part(4)
    def _():
        D_, _d = post("A dark one.", poem, ground=NIGHT, lines=[(("#f4efe6" if c == INK else c), w, p, m) for c, w, p, m in HOUSE])
        F_, _f = post("A photo.", poem, photo=photo(), lines=[line("#fff4e3", (.2, .3), (.4, .2), (.6, .34))])
        G_, _g = post("A grey one.", poem, photo=photo((128, 128, 130)), lines=[line("#fff4e3", (.2, .3), (.4, .2), (.6, .34))])
        P_, _p = post("A pale one.", poem, photo=photo((210, 200, 186)), lines=[line(INK, (.2, .3), (.4, .2), (.6, .34))])
        saw = {}
        for light in ("light", "dark"):
            for name, pid in (("paper", A), ("dark paper", D_), ("a dark photo", F_), ("a grey photo", G_), ("a pale photo", P_)):
                s = See(b, color_scheme=light, **PHONE).home(pid)
                s.until("T.style.getPropertyValue('--name-edge') && E.querySelector('.skribl-inline-poster').complete")
                s.pg.wait_for_timeout(400)
                rest = s.run("() => [getComputedStyle(T).color, T.style.getPropertyValue('--name-edge')]")
                s.press("bloob")
                s.pg.wait_for_timeout(350)
                up = s.run("() => [getComputedStyle(T).color, T.style.getPropertyValue('--name-edge')]")
                saw[f"{light}, {name}"] = [round(contrast(rgb(x[0]), rgb(x[1])), 1) for x in (rest, up)] + [rest[1], up[1]]
                s.close()
        check("its ink reads on whatever it stands on, 4.5 to 1 or more against the hair of ground round it, as its drawing rests and as its words are up, on the light page and the dark", all(min(v[:2]) >= 4.5 for v in saw.values()), json.dumps(saw))
        check("...on bare paper that hair is the paper itself, and nobody sees it", all(rgb(saw[f"{x}, paper"][i]) == [246, 242, 234] for x in ("light", "dark") for i in (2, 3)) and rgb(saw["light, dark paper"][2]) == [23, 19, 31], json.dumps({k: v for k, v in saw.items() if "paper" in k}))
        check("...and once its words are up it is as it is on that paper, whatever it wore on a photo", all(saw[f"{x}, {p}"][1] == saw[f"{x}, paper"][1] for x in ("light", "dark") for p in ("a dark photo", "a grey photo", "a pale photo")), json.dumps(saw))
        one = [line(INK, (.2, .3), (.4, .2), (.6, .34))]
        C_, _c = post("Dark in the corner.", poem, photo=photo((214, 206, 194), (34, 26, 22)), lines=one)
        L_, _l = post("Light in the corner.", poem, photo=photo((40, 30, 26), (226, 220, 210)), lines=one)
        at = {}
        s = See(b, **PHONE)
        for name, pid in (("dark", C_), ("light", L_), ("dark, come back to", C_), ("light, come back to", L_)):      # (the second time its still is there before the name is)
            s.home(pid)
            s.until("T.style.getPropertyValue('--name-edge') && E.querySelector('.skribl-inline-poster').complete")
            s.pg.wait_for_timeout(400)
            at[name] = s.run("() => [getComputedStyle(T).color, T.style.getPropertyValue('--name-edge')]")
        s.close()
        # A photo as light as it is dark, its still a shade lighter than it is: what the name wears as it is met, it wears stopped on the way, and after its words.
        near_ = post("Neither one nor the other.", poem, photo=photo((141, 141, 141)), lines=one, more=still(one, WIDE, PAPER, photo((148, 148, 148))))[0]
        s = See(b, **PHONE).home(near_)
        s.until("T.style.getPropertyValue('--name-edge') && E.querySelector('.skribl-inline-poster').complete")
        s.pg.wait_for_timeout(300)
        kept = [s.run("() => getComputedStyle(T).color")]
        s.run("() => L.play()")
        s.until("L.state().state === 'playing' && L.state().elapsedMs > 200")
        s.run("() => L.pause()")
        s.until("!T.classList.contains('is-away') && !E.querySelector('.skribl-lift')")
        s.pg.wait_for_timeout(300)
        kept.append(s.run("() => getComputedStyle(T).color"))
        s.press("bloob").press("skribl")
        s.pg.wait_for_timeout(500)
        kept.append(s.run("() => getComputedStyle(T).color"))
        s.close()
        check("...and on one as light as it is dark the ink it has is the ink it keeps", len(set(kept)) == 1, json.dumps(kept))
        check("...read where it stands and nowhere else, whether the still was there before it or came after", all(rgb(v[0]) == ([217, 204, 255] if k.startswith("dark") else [93, 60, 224]) for k, v in at.items()) and at["dark"] == at["dark, come back to"] and at["light"] == at["light, come back to"], json.dumps(at))
        s = See(b, **PHONE).home(F_)
        s.press("bloob")
        s.pg.wait_for_timeout(350)
        im = s.shot()
        darkest = min(contrast(c, (31, 27, 46)) for _n, c in im.crop((0, round(im.height * .8), round(im.width * .6), im.height)).getcolors(1 << 24))
        s.close()
        check("a photo steps back into pale violet, never grey: the darkest of it still has the words' own ink at 7 to 1", darkest >= 7, json.dumps(darkest))

    @part(5)
    def _():
        F_, f_sid = post("A photo.", poem, photo=photo(), lines=[line("#fff4e3", (.2, .3), (.4, .2), (.6, .34)), line("#fff4e3", (.3, .6), (.5, .7), (.7, .6))])
        for name, kw, where, pid, sid in (("a phone's Home", PHONE, "home", A, a_sid), ("a desk's post", DESK, "page", A, a_sid), ("a photo on Home", PHONE, "home", F_, f_sid)):
            s = getattr(See(b, **kw), where)(pid)
            if where == "page":
                s.end()
                s.pg.wait_for_timeout(1200)
            s.pg.wait_for_timeout(250)
            around = "() => { const c = T.closest('.post-card, .post-page'), r = c.querySelector('.post-row').getBoundingClientRect(), f = E.getBoundingClientRect(); return [r.top, f.top, f.left, f.width, f.height].map((x) => +x.toFixed(2)); }"
            leave = (0, .55, 1, 1) if where == "home" else (.3, .3, .7, .75)      # (what stands on the drawing alone steps aside: its pill, its Play)
            was, page, asked = s.shot(), s.run(around), [a for a in s.asked if "bloob" in a]
            s.pg.evaluate("() => { HOLD = true; }")
            s.press()
            s.until("!!E.querySelector('.skribl-lift')")
            s.pg.wait_for_timeout(260)
            first, s0 = s.shot(), s.pg.evaluate("() => S[S.length - 1][1]")
            mid = None
            for _i in range(400):
                s.pg.evaluate("() => frame(16)")
                now = s.pg.evaluate("() => S[S.length - 1][1]")
                if mid is None and now > .45:
                    s.pg.wait_for_timeout(30)
                    mid = s.shot()
                    ink = s.run("() => { const c = E.querySelector('.skribl-lift').lastElementChild, d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 90) n++; return +(n * 100 / (c.width * c.height)).toFixed(2); }")
                if now > .997:
                    break
            s.pg.wait_for_timeout(320)
            last, up = s.shot(), s.run(around)
            dots = s.run(DOTS)
            s.pg.evaluate("() => letGo()")
            s.lands("bloob")
            s.pg.wait_for_timeout(320)
            there, on = s.shot(), s.run("() => [!W.box.hidden, W.box.querySelector('.bw-said').textContent, T.getAttribute('aria-label'), P.state().state, E.querySelectorAll('.skribl-lift').length]")
            over = s.run("() => [...E.querySelectorAll(':scope > .skribl-inline-veil, :scope > .db-end')].map((e) => getComputedStyle(e).visibility === 'hidden' || !e.getClientRects().length ? 0 : +getComputedStyle(e).opacity)")
            top = s.run("() => { const f = E.getBoundingClientRect(); return [[.5, .5], [.12, .9], [.5, .88], [.3, .3]].map(([x, y]) => { const e = document.elementFromPoint(f.left + f.width * x, f.top + f.height * y); return !!e && W.box.contains(e); }); }")
            # (On Home it is lifted off its still, which here is this file's own drawing of it: the same lines, their edges a hair apart.)
            check(f"{name}: touched, it begins as the drawing that was there", s0 == 0 and unlike(was, first, leave=leave) < (.8 if where == "home" else .2), json.dumps([s0, unlike(was, first, leave=leave)]))
            check("...its lines are in the air on the way, and what is there is neither the one nor the other", ink > .25 and unlike(was, mid) > 1.5 and unlike(there, mid) > 1.5, json.dumps([ink, unlike(was, mid), unlike(there, mid)]))
            check("...they come down on the words themselves, where they lie", unlike(last, there) < .9 and unlike(was, there) > 3, json.dumps([unlike(last, there), unlike(was, there)]))
            check("...every full stop and every dot of an i with them, and none that comes after", len(dots) >= 5 and min(dots) > 150, json.dumps(dots))
            check("...which are there whole, to be read, and said once to whoever hears a page; the name says the way back", on == [True, POEM, "Back to the drawing", "idle", 0], json.dumps(on))
            check("...with nothing of the drawing's own on top of them, its Play or how long it took, to be touched or to be seen", top == [True] * 4 and all(v < .02 for v in over), json.dumps([top, over]))
            check("...and nothing on the page has moved for it", all(near(x, y, .3) for x, y in zip(page, up)), json.dumps([page, up]))
            check("...the words asked for once, as the finger comes down and not before", where == "page" or (asked == [] and [a for a in s.asked if "bloob" in a] == [f"/s/{sid}/bloob.json"]), json.dumps(s.asked))
            s.press("skribl")
            s.pg.wait_for_timeout(420)
            back = s.shot()
            z = s.run("() => [W.box.hidden, T.getAttribute('aria-label'), L.state().state, L.state().elapsedMs === L.state().totalMs, E.querySelectorAll('.skribl-words-trace, .skribl-lift').length, E.classList.contains('is-worded')]")
            check("...touched again they go back, and the drawing is there as it was, to the pixel, with nothing left behind", unlike(was, back) < .02 and z[:2] == [True, "Read what Juno wrote"] and z[4:] == [0, False] and (where == "home" or z[3]), json.dumps([unlike(was, back), z]))
            s.close()
        s = See(b, **PHONE).page(A).end()
        s.pg.wait_for_timeout(1300)
        s.pg.evaluate("() => { S.length = 0; }")
        s.press("bloob")
        f = s.pg.evaluate("() => S")
        steps = [(y[1] - x[1]) / max(1, (y[0] - x[0]) / 16.7) for x, y in zip(f, f[1:])]
        check("it goes there smoothly: never back on its way, and no step of an ordinary frame more than a twentieth of it", len(f) > 20 and all(y[1] >= x[1] for x, y in zip(f, f[1:])) and max(steps) < .05 and near(f[-1][0] - f[0][0], 1750, 420), json.dumps([len(f), round(max(steps), 4), round(f[-1][0] - f[0][0])]))
        s.run("() => { P.setRate(16); }")
        s.run("() => { const r = E.getBoundingClientRect(); document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 3).click(); }")
        s.until("P.state().state === 'playing' || P.state().elapsedMs >= P.state().totalMs")
        s.until("P.state().state !== 'playing'")
        check("a tap on the words writes them out, as ever, and they are still up", s.run("() => T._two.side()") == "bloob")
        # Held half way through being written, they go back as they are, and come again as far as they had got.
        s.run("() => { P.seek(P.state().totalMs * .4); }")
        s.pg.wait_for_timeout(250)
        half = s.shot()
        s.pg.evaluate("() => { HOLD = true; }")
        s.press()
        s.until("!!E.querySelector('.skribl-lift')")
        s.pg.wait_for_timeout(250)
        out = s.shot()
        s.pg.evaluate("() => letGo()")
        s.lands("skribl")
        s.press("bloob")
        s.pg.wait_for_timeout(350)
        again = s.shot()
        check("words held half way through being written go back as far as they had got, and are there so when they come again", unlike(half, out) < .9 and unlike(half, again) < .02 and unlike(half, there) > 1.5, json.dumps([unlike(half, out), unlike(half, again), unlike(half, there)]))
        s.close()

    @part(6)
    def _():
        # A MACHINE THAT IS SLOW ALL ALONG, and one that hiccups: held frames, each as long as it is told.
        s = See(b, **PHONE).page(A).end()
        s.pg.evaluate("() => { HOLD = true; }")
        s.press()
        s.until("!!E.querySelector('.skribl-lift')")
        n = s.run("() => { let n = 0; while (E.querySelector('.skribl-lift') && T._two.side() !== 'bloob' && n < 200) { frame(200); n++; } return n; }")
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.pg.evaluate("() => { HOLD = true; }")
        s.press()
        s.until("!!E.querySelector('.skribl-lift')")
        hop = s.run("() => { for (let i = 0; i < 30; i++) frame(16); const a = S[S.length - 1][1]; frame(700); const b = S[S.length - 1][1]; frame(16); return [a - b, b - S[S.length - 1][1]]; }")
        s.pg.evaluate("() => letGo()")
        s.lands("skribl")
        s.close()
        check("on a machine that is slow all along it takes the time it takes, in fewer steps; and one long frame is no jump", 8 <= n <= 14 and 0 < hop[0] < .06 and 0 < hop[1] < .03, json.dumps([n, hop]))
        s = See(b, **PHONE).page(A)
        s.run("() => { L.setRate(.25); L.seek(600); }")
        s.until("!T.classList.contains('is-away')")
        s.pg.wait_for_timeout(500)
        s.run("() => L.play()")
        s.until("T.classList.contains('is-away')")
        s.run("() => L.pause()")
        s.until("!T.classList.contains('is-away')")
        put = s.run("() => Math.round(L.state().elapsedMs)")
        s.pg.evaluate("() => { S.length = 0; document.addEventListener('skribl:turned', (e) => (window.H = window.H || []).push(e.detail.side)); }")
        s.press()
        s.pg.wait_for_function("() => S.length && S[S.length - 1][1] > .3")
        s.press("skribl")
        f = s.pg.evaluate("() => S.map((x) => x[1])")
        top = f.index(max(f))
        jump = max(abs(y - x) for x, y in zip(f, f[1:]))
        z = s.run("() => [Math.round(L.state().elapsedMs), W.box.hidden, E.classList.contains('is-worded'), E.getAttribute('role') !== null, T.getAttribute('aria-label')]")
        check("touched again on the way it turns round where it is and goes back, with no jump", .3 < f[top] < .75 and all(y <= x + 1e-6 for x, y in zip(f[top:], f[top + 1:])) and jump < .12 and s.pg.evaluate("() => window.H || []") == [], json.dumps([round(f[top], 3), round(jump, 3), len(f)]))
        check("...and the drawing is where it was left, its own button again", z == [put, True, False, True, "Read what Juno wrote"], json.dumps([put, z]))
        ends = []
        for n in (2, 3, 4, 5):
            s.run("(n) => { for (let i = 0; i < n; i++) setTimeout(() => T.click(), i * 70); }", n)
            s.pg.wait_for_timeout(420)
            s.until("!E.querySelector('.skribl-lift')")
            want = "bloob" if (n % 2) != (len(ends) and ends[-1][1] == "bloob") else "skribl"
            ends.append([want, s.run("() => T._two.side()"), s.run("() => W.box.hidden"), s.run("() => [E.getAttribute('role'), E.querySelectorAll('.is-words').length]")])
        check("touched two, three, four, five times in a third of a second, it ends on the side that was asked for last, whole", all(e[0] == e[1] and e[2] == (e[1] == "skribl") and (e[3][0] is None) == (e[1] == "bloob") and e[3][1] == 1 for e in ends), json.dumps(ends))
        s.close()
        s = See(b, **PHONE).page(A)
        s.run("() => { L.setRate(.25); }")
        s.until("L.state().state === 'playing' && L.state().elapsedMs > 300")
        s.run("() => T.click()")      # (nobody can touch it while it is away, with a finger or a key: this asks for what a Flip's does, which never is)
        s.lands("bloob")
        paused = s.run("() => [L.state().state, Math.round(L.state().elapsedMs)]")
        s.press("skribl")
        s.pg.wait_for_timeout(250)
        on = s.run("() => [L.state().state, Math.round(L.state().elapsedMs), T.classList.contains('is-away')]")
        check("a drawing that was playing waits where it was while its words are up, and goes on from there", paused[0] == "paused" and on[0] == "playing" and paused[1] <= on[1] < paused[1] + 500 and on[2] is True, json.dumps([paused, on]))
        s.close()

    @part(7)
    def _():
        given = "() => { const o = LIFTS[LIFTS.length - 1]; return o.lines.map((l) => [l.color, l.pts.length]); }"
        # How much of a colour there is in the air a little way in, before any of it has turned to ink.
        COLOUR = """(want) => { const c = E.querySelector('.skribl-lift').lastElementChild, d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0;
          for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200 && Math.abs(d[i] - want[0]) + Math.abs(d[i + 1] - want[1]) + Math.abs(d[i + 2] - want[2]) < 60) n++; return n; }"""

        def early(s, at=.03):
            s.pg.evaluate("() => { HOLD = true; }")
            s.press()
            s.until("!!E.querySelector('.skribl-lift')")
            for _i in range(200):
                s.pg.evaluate("() => frame(16)")
                if s.pg.evaluate("() => S[S.length - 1][1]") > at:
                    break

        gone = [line(RED, (.1, .15), (.9, .15), size=9), line(RED, (.05, .15), (.95, .15), size=40, erase=True)]
        R_, _r = post("Rubbed out.", poem, lines=[*gone, *HOUSE])
        s = See(b, **PHONE).page(R_).end()
        early(s)
        got, red, ink = s.pg.evaluate(given), s.run(COLOUR, [224, 0, 0]), s.run(COLOUR, [31, 27, 46])
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.close()
        check("every line of ink is there to fly, in the order it was drawn, and what was rubbed out never comes back to do it", [g[0] for g in got] == [RED, INK, INK, VIOLET, VIOLET, INK] and red == 0 and ink > 400, json.dumps([got, red, ink]))
        s = See(b, **PHONE).home(R_)
        early(s)
        rest = [s.run(COLOUR, [224, 0, 0]), s.run(COLOUR, [31, 27, 46]), s.pg.evaluate("() => { const p = LIFTS[0].picture; return [p.of.nodeName, Math.round(p.w / p.h * 100)]; }")]
        s.close()
        check("...asked of the still it rests on too, where nobody has watched it", rest[0] == 0 and rest[1] > 400 and rest[2] == ["IMG", 133], json.dumps(rest))
        s = See(b, **PHONE).page(A)
        s.run("() => L.load().then(() => { L.seek(L.state().totalMs * .45); })")
        s.until("!T.classList.contains('is-away')")
        early(s)
        part_ = s.pg.evaluate(given)
        s.close()
        check("a drawing stopped half way lifts what has been drawn, and no line that is still to come", 1 <= len(part_) < len(HOUSE) and part_[0][0] == INK, json.dumps(part_))
        many = [line(INK if i % 9 else VIOLET, (.04 + .9 * (i % 40) / 40, .06 + .84 * (i // 40) / 20), (.05 + .9 * (i % 40) / 40, .09 + .84 * (i // 40) / 20), size=3) for i in range(700)]
        M_, _m = post("Seven hundred lines.", poem, lines=many)
        s = See(b, **PHONE).page(M_)
        s.end()
        early(s, .012)
        flew = s.run("() => { const c = E.querySelector('.skribl-lift').lastElementChild, x = document.createElement('canvas'); x.width = 160; x.height = 120; const g = x.getContext('2d', { willReadFrequently: true }); g.drawImage(c, 0, 0, 160, 120); const d = g.getImageData(0, 0, 160, 120).data; let rows = 0; for (let y = 0; y < 120; y += 6) { let n = 0; for (let i = y * 160 * 4; i < (y + 6) * 160 * 4; i += 4) if (d[i + 3] > 40) n++; if (n) rows++; } return rows; }")
        n = s.pg.evaluate("() => LIFTS[LIFTS.length - 1].lines.length")
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.close()
        check("a very long drawing sends some from its first minute to its last, all over the paper, and they come to its words", n == 700 and flew >= 14, json.dumps([n, flew]))
        B_, _b = post("Just a photo.", poem, photo=photo(), lines=[])
        s = See(b, **PHONE).home(B_)
        early(s, .2)
        z = s.run("""() => { const c = E.querySelector('.skribl-lift').lastElementChild, d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data, n = T.querySelector('svg').getBoundingClientRect(), f = E.getBoundingClientRect(); let x = 0, y = 0, m = 0;
          for (let i = 3; i < d.length; i += 4) if (d[i] > 120) { const p = (i - 3) / 4; x += p % c.width; y += Math.floor(p / c.width); m++; }
          return [LIFTS[0].lines.length, m, x / m / c.width, y / m / c.height, (n.left + n.width / 2 - f.left) / f.width, (n.top + n.height / 2 - f.top) / f.height]; }""")
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.press("skribl")
        s.close()
        check("where nothing is drawn, a photo alone, the ink runs out of the name and into the words, and back", z[0] == 0 and z[1] > 60 and z[2] > .3, json.dumps(z))

    @part(8)
    def _():
        s = See(b, **PHONE)
        s.pg.add_init_script("window.AWAY = []; document.addEventListener('DOMContentLoaded', () => { new MutationObserver(() => { const t = document.querySelector('[data-skribl-name]'), e = t && t.nextElementSibling; if (t && !t.hidden) { const x = [e.classList.contains('is-playing'), t.classList.contains('is-away')]; if (String(x) !== String(AWAY[AWAY.length - 1])) AWAY.push(x); } }).observe(document.body, { subtree: true, attributes: true, attributeFilter: ['class', 'hidden'] }); });")
        s.page(A)
        s.until("L.state().state === 'playing' && L.state().elapsedMs > 400")
        z = s.run("() => [T.classList.contains('is-away'), getComputedStyle(T).opacity, getComputedStyle(T).pointerEvents]")
        s.pg.wait_for_timeout(260)
        try:
            s.until("+getComputedStyle(T).opacity === 0", timeout=2500)      # (a slow machine begins it late)
        except Exception:  # noqa: BLE001 -- the row says so
            pass
        z.append(s.run("() => +getComputedStyle(T).opacity"))
        z.append(s.run("() => { T.focus(); return [getComputedStyle(T).visibility, document.activeElement === T]; }"))
        s.run("() => L.pause()")
        s.until("!T.classList.contains('is-away')")
        held = s.run("() => T.getAnimations({ subtree: true }).length")
        check("while a drawing draws itself nobody has signed it: no name, and nothing there to touch, or to come to with a key", z[0] and z[2] == "none" and z[3] == 0 and z[4] == ["hidden", False], json.dumps(z))
        check("...stopped on the way it is written there too", held > 3, json.dumps(held))
        s.run("() => { L.setRate(4); L.play(); }")
        s.until("T.classList.contains('is-away')")
        s.until("L.state().state !== 'playing' && !T.classList.contains('is-away')")
        wrote = s.run("() => { const a = T.getAnimations({ subtree: true }).filter((x) => x.effect.target.nodeName === 'path'); return [a.length, Math.max(...a.map((x) => x.effect.getComputedTiming().endTime))]; }")
        check("...and as it ends it is signed, a line after another, in about a second", wrote[0] > 3 and 600 < wrote[1] < 1300, json.dumps(wrote))
        s.until("S.length > 3 && !E.querySelector('.skribl-lift')")
        f = s.pg.evaluate("() => S.map((x) => x[1])")
        check("...then the first of its lines lift a little and lie down again, to say that there is more", 0.05 < max(f) < .1 and f[-1] < .02 and s.run("() => [T._two.side(), E.querySelectorAll('.skribl-lift').length, L.state().state]")[:2] == ["skribl", 0], json.dumps([round(max(f), 3), len(f)]))
        s.pg.evaluate("() => { S.length = 0; }")
        s.run("() => { L.seek(0); L.play(); }")
        s.until("T.classList.contains('is-away')")
        s.until("L.state().state !== 'playing' && !T.classList.contains('is-away')")
        s.pg.wait_for_timeout(1500)
        check("...once: watched again, it is only signed", s.pg.evaluate("() => S.length") == 0)
        s.close()
        # Touched while it stirs, it goes on from there.
        s = See(b, **PHONE).page(A)
        s.run("() => L.setRate(8)")
        s.pg.wait_for_function("() => S.length > 6 && S[S.length - 1][1] > .03")
        s.press("bloob")
        f = s.pg.evaluate("() => S.map((x) => x[1])")
        check("touched while it stirs, they go on from where they are", max(abs(y - x) for x, y in zip(f, f[1:])) < .12 and f[-1] > .9 and s.pg.evaluate("() => LIFTS.length") == 1, json.dumps([len(f), round(max(abs(y - x) for x, y in zip(f, f[1:])), 3), s.pg.evaluate("() => LIFTS.length")]))
        s.close()

    @part(9)
    def _():
        s = See(b, reduced_motion="reduce", **PHONE).page(A)
        s.end(calm=False)
        s.pg.wait_for_timeout(1200)
        s.press("bloob")
        up = s.run("() => [LIFTS.length, W.box.hidden, !!E.querySelector('.skribl-words-trace'), T.getAttribute('aria-label')]")
        s.press("skribl")
        down = s.run("() => [LIFTS.length, W.box.hidden, T.getAttribute('aria-label')]")
        s.close()
        check("where no motion is wanted nothing flies, stirs or writes itself: one side gives way to the other", up == [0, False, True, "Back to the drawing"] and down == [0, True, "Read what Juno wrote"], json.dumps([up, down]))

    @part(10)
    def _():
        T_, _t = post("A tall one.", tall_poem, size=TALL)
        s = See(b, **PHONE).page(T_)
        s.pg.locator(".post-page .skribl-inline-full").first.tap()
        s.until("E.classList.contains('is-immersive')")
        s.end()
        s.pg.wait_for_timeout(500)
        full = """() => { const n = T.querySelector('svg').getBoundingClientRect(), f = E.getBoundingClientRect(), st = T.closest('.skribl-post-stage'), bar = st.querySelector('.player-bar').getBoundingClientRect(), p = st.querySelector('.player-progress').getBoundingClientRect(), t = document.elementFromPoint(n.left + n.width / 2, n.top + n.height / 2);
          return { over: p.top - n.bottom, foot: f.bottom - n.bottom, right: f.right - n.right, asleep: st.classList.contains('chrome-asleep'), hit: T.contains(t), paper: [f.left, f.top, f.width, f.height].map(Math.round), page: [innerWidth, innerHeight] }; }"""
        s.run("() => { const c = T.closest('.skribl-post-stage').classList, t = setInterval(() => c.remove('chrome-asleep'), 20); setTimeout(() => clearInterval(t), 900); }")
        s.pg.wait_for_timeout(500)
        awake = s.run(full)
        s.pg.wait_for_timeout(500)
        s.run("() => { T.closest('.skribl-post-stage').classList.add('chrome-asleep'); }")
        s.pg.wait_for_timeout(500)
        asleep = s.run(full)
        s.run("() => { T.closest('.skribl-post-stage').classList.remove('chrome-asleep'); }")
        s.press("bloob")
        s.pg.wait_for_timeout(300)
        words = s.run("() => { const w = W.box.getBoundingClientRect(), f = E.getBoundingClientRect(); return [w.left - f.left, w.top - f.top, w.width - f.width, w.height - f.height].map((x) => Math.abs(x) < 1).join(); }")
        check("in full screen it stands over the controls while they are up, to be touched, and goes down to its corner as they step back", awake["over"] >= 2 and awake["hit"] and not awake["asleep"] and asleep["foot"] <= 22 and asleep["right"] <= 26 and asleep["foot"] >= 0, json.dumps([awake, asleep]))
        check("...its drawing as big as the screen lets it be, and its words over it and no more", words == "true,true,true,true" and near(awake["paper"][2] / awake["paper"][3], TALL[0] / TALL[1], .01) and (awake["paper"][2] >= awake["page"][0] - 1 or awake["paper"][3] >= awake["page"][1] - 1), json.dumps([words, awake["paper"], awake["page"]]))
        s.press("skribl")
        s.run("() => E.dispatchEvent(new CustomEvent('skribl:leavefull', { bubbles: true }))")
        s.until("!E.classList.contains('is-immersive')")
        s.pg.wait_for_timeout(250)
        z = s.run(STAND)
        s.close()
        check("...and is in its corner on the page again once that is left", well(z), json.dumps(z))
        s = See(b, **PHONE).toob(A)
        s.until("L.state().state === 'playing' || L.state().elapsedMs > 0")
        s.end()
        s.pg.wait_for_timeout(300)
        z = s.run(STAND)
        s.press("bloob")
        y = s.run("() => [W.box.hidden, T._two.side()]")
        s.close()
        check("in BloobToob it is signed as it ends, and touched its words come", well(z) and y == [False, "bloob"], json.dumps([z, y]))
        w, h = WIDE
        pages = [{"strokes": [{"x": w * (.2 + .012 * i), "y": h * (.2 + .1 * n), "t": i * 12, "color": VIOLET, "size": 6, "start": not i} for i in range(50)], "strokeGroups": [50], "background": {"color": PAPER}} for n in range(6)]
        a = Asks(juno).post("/posts", {"words": "Six pages.", "payload": {"version": 2, "schemaVersion": 2, "playbackMode": "flip", "fps": 2, "frames": pages, "canvasSize": {"cssWidth": w, "cssHeight": h}, "bloob": {**poem, "for": "all"}}})
        assert a and a.get("bloob") == "all", a
        s = See(b, **PHONE).page(a["post"])
        s.until("L.state().kind === 'flip' && L.state().state === 'playing' && L.state().elapsedMs > 1200")
        z = [s.run("() => T.classList.contains('is-away')")]
        s.press("bloob")
        z += [s.run("() => [L.state().state, LIFTS[LIFTS.length - 1].lines.length]"), s.run("() => Math.round(L.state().elapsedMs)")]
        s.press("skribl")
        s.pg.wait_for_timeout(200)
        z += [s.run("() => L.state().state")]
        s.close()
        check("a Flip goes round, so it is always signed; touched it stops where it is, that page's lines become the words, and it goes on after", z[0] is False and z[1][0] == "paused" and z[1][1] == 1 and z[3] == "playing", json.dumps(z))
        cloth = Image.new("RGB", (816, 612), "#e6defc")
        X_, _x = post("Wrapped.", poem, more={"wrap": {"paper": {"see": 0}}, "wrapPaper": url(cloth)})
        saw = {}
        for late in (False, True):
            s = See(b, **PHONE)
            held = []
            if late:
                s.pg.route("**/poster*", lambda r: held.append(r))
            s.page(X_, ready=False)
            s.pg.wait_for_function("() => { const t = document.querySelector('[data-skribl-name]'); return t && t._two; }")
            s.pg.wait_for_timeout(900)
            hid = "() => { const t = document.querySelector('[data-skribl-name]'); return [t.nextElementSibling.classList.contains('is-wrapped'), t.hidden]; }"
            z = [s.pg.evaluate(hid)]
            for r in held:
                r.continue_()
            s.pg.wait_for_timeout(400)
            z.append(s.pg.evaluate(hid))
            s.pg.locator(".post-page .skribl-inline.is-wrapped").first.tap()
            s.pg.wait_for_function("() => !document.querySelector('[data-skribl-name]').hidden")
            s.end()
            s.press("bloob")
            z.append(s.run("() => [LIFTS.length > 0, W.box.querySelector('.bw-said').textContent === %s]" % json.dumps(POEM)))
            saw["its still late" if late else "as it is"] = z
            s.close()
        check("one in its wrapping paper gives nothing away until it is opened, its still come or not; then it draws itself and is signed as any other", all(z == [[True, True], [True, True], [True, True]] for z in saw.values()), json.dumps(saw))
        at = POEM.index("never")
        s = See(b, **PHONE).page(A, more=f"?bloob={at}-{at + 5}")
        s.lands("bloob")
        z = s.run("() => [W.box.querySelectorAll('.skribl-words-lit').length, LIFTS.length, LIFTS[0].lines.length]")
        s.press("skribl")
        s.until("L.state().state === 'playing'")
        s.close()
        check("a page opened on its words (a search found a line of them) has its drawing first, whose lines become them, those that were looked for lit; and it plays once it is turned back to", z == [1, 1, len(HOUSE)], json.dumps(z))

    @part(11)
    def _():
        # ITS PAPER'S CORNERS, wherever it is watched: cut round, and what is there is the page's, as its ink flies too.
        cut = {}
        for where, go in (("a post", lambda s: s.page(A).end(calm=False)), ("Home", lambda s: s.home(A).end(calm=False)), ("BloobToob", lambda s: s.toob(A).end(calm=False)), ("a link", lambda s: s.link(a_sid))):
            for screen, kw in (("phone", PHONE), ("desk", DESK)):
                s = go(See(b, **kw))
                s.pg.wait_for_timeout(500)
                s.run("() => { const p = document.getElementById('playerPlayBtn'); if (p && p.getAttribute('aria-label') === 'Pause') p.click(); }")
                s.until("!T.classList.contains('is-away') && !E.querySelector('.skribl-lift')")
                s.pg.wait_for_timeout(300)

                def ends():
                    im = s.shot()
                    return [im.getpixel(p) for p in ((2, 2), (im.width - 3, 2), (2, im.height - 3), (im.width - 3, im.height - 3))]
                was = ends()
                s.pg.evaluate("() => { HOLD = true; }")
                s.press()
                s.until("!!E.querySelector('.skribl-lift')")
                s.pg.evaluate("() => { for (let i = 0; i < 40; i++) frame(16); }")
                s.pg.wait_for_timeout(120)
                far = max(abs(x - y) for p, q in zip(was, ends()) for x, y in zip(p, q))
                s.pg.evaluate("() => letGo()")
                s.lands("bloob")
                cut[f"{where}, {screen}"] = [far, max(abs(x - y) for p, q in zip(was, ends()) for x, y in zip(p, q))]
                s.close()
        check("the paper's round corners are the page's all the while, wherever it is: as its ink flies, and with its words up", all(max(v) <= 12 for v in cut.values()), json.dumps(cut))
        # (A drawing with a long rest in it, so its line says a second thing under the first, "long pauses skipped", and its words' own does not.)
        R_, r_sid = post("With a rest in it.", poem, rest=9000)
        s = See(b, **PHONE).link(r_sid)
        s.pg.wait_for_timeout(900)
        s.run("() => { const p = document.getElementById('playerPlayBtn'); if (p.getAttribute('aria-label') === 'Pause') p.click(); }")
        s.until("!T.classList.contains('is-away')")
        s.pg.wait_for_timeout(500)
        box = "() => { const w = document.querySelector('.canvas-wrap').getBoundingClientRect(), p = document.getElementById('playerPlayBtn').getBoundingClientRect(); return [w.left, w.top, w.width, w.height, p.top].map((x) => +x.toFixed(1)); }"
        z, was, here = s.run("() => { const n = T.querySelector('svg').getBoundingClientRect(), f = E.getBoundingClientRect(); return [f.right - n.right, f.bottom - n.bottom, T.contains(document.elementFromPoint(n.left + n.width / 2, n.top + n.height / 2))]; }"), s.shot(), s.pg.evaluate(box)
        s.press("bloob")
        s.pg.wait_for_timeout(250)
        up = s.run("() => [W.box.querySelector('.bw-said').textContent, W.box.hidden, LIFTS[0].lines.length, LIFTS[0].picture.of.nodeName]")
        # What there is to see of the drawing here is this page's to put together: its ink has to be in it, or no line of it is there to fly.
        there_ = s.pg.evaluate("() => { const c = LIFTS[0].picture.of, d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let ink = 0, violet = 0; for (let i = 0; i < d.length; i += 4) { if (d[i] + d[i + 1] + d[i + 2] < 150) ink++; else if (d[i + 2] > 230 && d[i] < 150) violet++; } return [ink, violet]; }")
        there = s.pg.evaluate(box)
        s.pg.locator("#playerPlayBtn").tap()
        s.until("P.state().state === 'playing'")
        s.pg.locator("#playerPlayBtn").tap()
        s.press("skribl")
        s.pg.wait_for_timeout(450)
        back = unlike(was, s.shot())
        s.close()
        check("on the page a drawing's link opens it stands in the same corner, touched the drawing's lines become its words, and the page's own controls are theirs", 0 <= z[0] <= 26 and 0 <= z[1] <= 22 and z[2] and up == [POEM, False, len(HOUSE), "CANVAS"] and min(there_) > 1500, json.dumps([z, up, there_]))
        check("...nothing on the page moves as they come, and the drawing is there again after", all(near(x, y, .6) for x, y in zip(here, there)) and back < .1, json.dumps([here, there, back]))
        w, h = WIDE
        pages = [{"strokes": [{"x": w * (.2 + .012 * i), "y": h * (.2 + .1 * n), "t": i * 12, "color": VIOLET, "size": 6, "start": not i} for i in range(50)], "strokeGroups": [50], "background": {"color": PAPER}} for n in range(6)]
        a = Asks(juno).post("/posts", {"words": "Six pages.", "payload": {"version": 2, "schemaVersion": 2, "playbackMode": "flip", "fps": 2, "frames": pages, "canvasSize": {"cssWidth": w, "cssHeight": h}, "bloob": {**poem, "for": "all"}}})
        s = See(b, **PHONE).link(OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (a["post"],)).fetchone()[0], flip=True)
        s.pg.wait_for_timeout(600)
        s.pg.locator("#playerPlayBtn").tap()
        s.pg.wait_for_function("() => document.getElementById('playerPlayBtn').getAttribute('aria-label') === 'Pause'")
        s.pg.wait_for_timeout(700)
        z = [s.run("() => [T.classList.contains('is-away'), getComputedStyle(T).visibility]")]
        s.press("bloob")
        z.append(s.run("() => W.box.hidden"))
        s.close()
        check("...a Flip's name is there while it goes round, here too", z == [[False, "visible"], False], json.dumps(z))
        s = See(b, juno, names=False, **PHONE)
        s.pg.goto(BASE + "/s/" + r_sid)
        s.pg.wait_for_function("() => { const t = document.querySelector('[data-skribl-two]'); return t && t._two && !t.hidden && !t.getAnimations().length && typeof strokes !== 'undefined' && strokes.length; }")
        s.pg.wait_for_timeout(500)
        two = [s.pg.evaluate(box)]
        s.pg.locator('[data-skribl-two] > [data-side="bloob"]').tap()
        s.pg.wait_for_function("() => document.querySelector('[data-skribl-two]')._two.side() === 'bloob' && !document.querySelector('.mode-move')")
        two.append(s.pg.evaluate(box))
        s.close()
        said = Asks(juno).page("/s/" + r_sid)
        check("...nor with the two tabs, as everybody has them: the paper is the size it was, and what is under it where it was", all(near(x, y, .6) for x, y in zip(*two)) and '"drawn"' in said, json.dumps(two))
        row = "() => { const r = document.querySelector('.post-page .post-row').getBoundingClientRect(), l = [...document.querySelectorAll('.post-page .post-art .skribl-inline-line')].filter((e) => !e.hidden)[0]; return [+r.top.toFixed(1), l.innerText.includes('long pauses skipped')]; }"
        hops = {}
        for name, who, names_, way in (("a name", owner, True, "[data-skribl-name]"), ("two tabs", juno, False, '[data-side="bloob"]')):
            s = See(b, who, names=names_, **PHONE)
            s.pg.goto(BASE + "/p/" + R_)
            s.pg.wait_for_function("() => { const e = document.querySelector('.post-page [data-skribl-inline]'), t = e && e.previousElementSibling; return t && t._two && !t.hidden && e._skriblInline.state().loaded; }")
            s.pg.evaluate("() => { document.querySelector('.post-page [data-skribl-inline]')._skriblInline.seek(1e9); }")
            s.pg.wait_for_timeout(900)
            z = [s.pg.evaluate(row)]
            s.pg.locator(".post-page " + way).first.tap()
            s.pg.wait_for_function("() => document.querySelector('.post-page [data-skribl-inline]').previousElementSibling._two.side() === 'bloob'")
            s.pg.wait_for_timeout(300)
            hops[name] = [*z, s.pg.evaluate(row)]
            s.close()
        check("...and on a post what is under it stays where it was, with either, though only the drawing's line says a second thing", all(z[0][0] == z[1][0] and z[0][1] and not z[1][1] for z in hops.values()), json.dumps(hops))

    @part(12)
    def _():
        down = {"on": True}
        s = See(b, **PHONE)
        s.pg.route("**/bloob.json", lambda r: r.abort() if down["on"] else r.continue_())
        s.home(A)
        s.press("bloob")
        z = [s.run("() => W.box.textContent.includes('Check your connection')"), s.run("() => LIFTS.length")]
        s.press("skribl")
        down["on"] = False
        s.press("bloob")
        z.append(s.run("() => W.box.querySelector('.bw-said').textContent"))
        s.close()
        check("words that do not come say so on the paper; turned back and touched again, they are asked for again", z == [True, 0, POEM], json.dumps(z))
        C_, _c = post("In plain letters.", bare)
        s = See(b, **PHONE).home(C_)
        s.press("bloob")
        z = s.run("() => [LIFTS.length, W.box.querySelector('.bw-plain').textContent, getComputedStyle(W.box).backgroundColor]")
        s.press("skribl")
        s.close()
        check("words whose writing was not kept come in plain letters, one side giving way to the other", z == [0, POEM, "rgb(246, 242, 234)"], json.dumps(z))
        s = See(b, **PHONE)
        held = []
        s.pg.route("**/api/skribls/**", lambda r: held.append(r))
        s.home(A)
        s.press()
        s.pg.wait_for_timeout(500)
        busy = s.run("() => [T.getAttribute('aria-busy'), T._two.side(), E.querySelectorAll('.skribl-lift').length]")
        for r in held:
            r.continue_()
        s.lands("bloob")
        n = s.run("() => LIFTS[0].lines.length")
        s.press("skribl")
        s.pg.wait_for_timeout(300)
        plain = s.run("() => [E.querySelector('.skribl-inline-canvas').hidden, L.state().state, T.getAttribute('aria-busy')]")
        s.close()
        check("a drawing that is slow to come is waited for, and the name says so; its lines are the ones that fly", busy == ["true", "skribl", 0] and n == len(HOUSE), json.dumps([busy, n]))
        check("...and put back it rests on its still, never on a bare page", plain == [True, "idle", None], json.dumps(plain))
        s = See(b, **PHONE)
        held = []
        s.pg.route("**/api/skribls/**", lambda r: held.append(r))
        s.home(A)
        s.press("bloob")
        z = s.run("() => [LIFTS[0].lines.length, W.box.hidden]")
        for r in held:
            r.continue_()
        s.close()
        check("...but not for ever: the words come all the same, out of the name", z == [0, False], json.dumps(z))
        lost = {}
        for name in ("signedname.js", "inklift.js", "bloobwatch.js", "signed.css"):
            s = See(b, **PHONE)
            s.pg.route(f"**/{name}*", lambda r: r.abort())
            s.pg.goto(BASE + "/p/" + A)
            s.q = ".post-page"
            s.pg.wait_for_function("() => { const e = document.querySelector('.post-page [data-skribl-inline]'); return e && e._skriblInline && e._skriblInline.state().elapsedMs > 0; }")
            s.pg.wait_for_timeout(700)
            z = [s.pg.evaluate("() => { const t = document.querySelector('[data-skribl-name]'); return !t.hidden && !!t._two; }")]
            if z[0]:
                s.run("() => { L.seek(1e9); }")
                s.pg.wait_for_timeout(300)
                s.run("() => T.click()")
                s.until("T._two.side() === 'bloob' && !E.querySelector('.skribl-lift')")
                z.append(s.run("() => W.box.querySelector('.bw-said').textContent"))
                s.run("() => T.click()")
                s.until("T._two.side() === 'skribl' && !E.querySelector('.skribl-lift')")
            lost[name] = z
            s.close()
        check("a file that does not come loses nothing that matters: with no file of the name's there is no name and the drawing plays; with any other, the words come still", lost["signedname.js"] == [False] and all(v == [True, POEM] for k, v in lost.items() if k != "signedname.js"), json.dumps(lost))

    pen.close()
    b.close()

if not ONLY or "13" in ONLY:
    print("\n13")
    check("no page error, no error on the console, and nothing the page's own policy refused", not ERRS, "; ".join(ERRS)[:900])

SRV.shutdown()
fails = [r for r in results if not r[0]]
print("\n" + "=" * 62)
print(f"{len(results) - len(fails)}/{len(results)} passed" + ("  FAILURES: " + ", ".join(r[1] for r in fails) if fails else ""))
raise SystemExit(1 if fails else 0)
