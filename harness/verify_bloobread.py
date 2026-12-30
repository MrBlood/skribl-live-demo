#!/usr/bin/env python3
"""A drawing's own words, its Bloob, read where the drawing is watched (FUTURE.md 6az, step 4; lib/twosides.js, lib/bloobwatch.js lay, papertabs.css,
_skribl_inline_player.html `bloob`, describing.py `bloob`, social/static/watch.js).

WITH THE PAPER'S OWN TWO TABS, as a host that names nobody has them (nameless.py): on Blooby a maker's name stands in their place, and how a side is turned
there is verify_signed.py's and verify_ways.py's. What is on the paper once it is turned is one code for both, and it is held here.

On the site itself, in a browser, people signed in. The words are written by the Pad's own editor first, in every style, so what is read is what a
person would have written. How they get into a post is verify_bloobpost.py's; what the server lets anybody have of them is verify_postbloob.py's.

  1. who is told: two tabs for whoever may read them and for nobody else, and the words in no page and in no drawing.
  2. where the tabs stand: on the paper's edge, in its colour, nothing between a tab and its paper on any screen, and the room theirs from the first paint.
  3. on Home: there whole, nothing on top of them, a tap writes them out, and the card is the height it was.
  4. on a post's own page: they write themselves, as its drawing draws itself; turned back, each goes on from where it was left.
  5. they stay words: chosen and copied as they were typed, said once to whoever hears a page, and reached with a keyboard.
  6. a song: the rest of it under the paper's foot, the line being written in view, and a hand on it is not fought.
  7. every style's ink is the ink it was written in.
  8. full screen, a phone's and a desk's.
  9. BloobToob.
 10. words that do not come, that are gone, or whose writing was not kept; and a file that does not come.
 11. no motion wanted; a wrapped drawing; the page's other light; another width.
 12. the page a drawing's link opens (lib/linksides.js), whose own controls are the side's that is up.
 13. no page error, and nothing the page's own policy refused.
 14. a Flip's, one for all its pages: the same, wherever it is watched.

BLOOBREAD_ONLY=<n>[,<m>] runs those parts (calibration). BLOOBREAD_ENGINE=webkit asks another engine.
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
import struct
import tempfile
import threading
import wave

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "harness")]

from assertions import make_check  # noqa: E402
import waits  # noqa: E402
import owndb  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence that a drawing's words can be read.")
    raise SystemExit(77)
from PIL import Image  # noqa: E402

OWN = owndb.fresh(os.path.join(tempfile.mkdtemp(prefix="skribl-bloobread-"), "words.db"))
os.environ.update({"DATABASE_URL": OWN.url, "SECRET_KEY": "harness-bloobread-suite", "SKRIBL_CSRF_PROTECT": "1", "SKRIBL_RATE_MAX_POSTS": "1000000",
                   "SKRIBL_RATE_MAX_ATTEMPTS": "1000000", "SKRIBL_SOCIAL_HOME_HOSTS": "localhost", "BLOOBY_LOCK": "0"})
for _k in ("SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_SOCIAL_BLOOBS"):
    os.environ.pop(_k, None)

from werkzeug.serving import make_server  # noqa: E402
from app import app, db  # noqa: E402
import skribl  # noqa: E402
import nameless  # noqa: E402
import social.security as security  # noqa: E402
from social.models import Follow, Person, new_person_id, utcnow  # noqa: E402

for _bucket in list(security.LIMITS):
    security.LIMITS[_bucket] = (10 ** 9, security.LIMITS[_bucket][1])
nameless.on()
with app.app_context():
    db.create_all()
SRV = make_server("127.0.0.1", 0, app, threaded=True)
threading.Thread(target=SRV.serve_forever, daemon=True).start()
BASE = f"http://localhost:{SRV.server_port}"
import logging  # noqa: E402
logging.getLogger("werkzeug").setLevel(logging.ERROR)

ONLY = set(filter(None, os.environ.get("BLOOBREAD_ONLY", "").split(",")))
ENGINE = os.environ.get("BLOOBREAD_ENGINE", "chromium")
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
        except Exception as e:  # noqa: BLE001 -- said as a row
            import traceback
            check(f"part {n} came to its end", False, traceback.format_exc()[-900:] or repr(e))
    return run


def person(handle, name):
    with app.app_context():
        p = Person(public_id=new_person_id(), handle=handle, handle_key=handle, display_name=name, user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow())
        db.session.add(p)
        db.session.commit()
        return p.id, p.public_id


mira, juno = person("mira", "Mira"), person("juno", "Juno")
with app.app_context():
    db.session.add(Follow(follower_id=juno[0], followed_id=mira[0]))
    db.session.commit()


def cookie(who):
    with app.test_request_context("/"):
        return security.site().serializer.dumps({"s": "reads-" + who[1][-12:], "p": who[1], "g": 1})


class Asks:
    """The site asked with no browser."""
    def __init__(self, who=None):
        self.c, self.h = app.test_client(), {}
        if who:
            sid = "reads-" + who[1][-12:]
            with app.test_request_context("/"):
                self.h = {security.CSRF_HEADER: security._b64(hmac.new(security.site().key, ("csrf|" + sid).encode(), hashlib.sha256).digest())}
            self.c.set_cookie(security.COOKIE, cookie(who), domain="localhost")

    def page(self, path):
        return self.c.get(path, base_url=BASE).get_data(as_text=True)

    def post(self, path, body):
        return self.c.post(path, json=body, headers=self.h, base_url=BASE).get_json()


MIRA, JUNO, NOBODY = Asks(mira), Asks(juno), Asks()
#: A drawing of a second and a bit, on the paper most are on: two arcs, so it is there to see.
WIDE, TALL = (816, 612), (531, 944)


def tone(secs=1.0, rate=8000):
    b_ = io.BytesIO()
    with wave.open(b_, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"".join(struct.pack("<h", 6000 if i // 20 % 2 else -6000) for i in range(int(secs * rate))))
    return "data:audio/wav;base64," + base64.b64encode(b_.getvalue()).decode()


def drawing(size=WIDE, ground="#f6f2ea", song=False):
    w, h = size
    under = {"background": {"color": ground}} if ground else {}
    if song:
        under["music"] = {"data": tone(), "name": "a.wav", "start": 0, "end": 1, "duration": 1}
    pts = [{"x": w * (.2 + .012 * i), "y": h * (.5 + .25 * (-1) ** j * (i / 50 - .5) ** 2 * 4), "t": j * 700 + i * 12, "p": .6, "color": "#7c5cff", "size": 6, "start": not i} for j in (0, 1) for i in range(50)]
    return {"frames": [{"strokes": pts, "strokeGroups": [50, 50], **under}], **under,
            "canvasSize": {"cssWidth": w, "cssHeight": h}, "playbackMode": "replay", "version": 2, "schemaVersion": 2}


def post(words="", bloob=None, who="all", size=WIDE, **more):
    """A post of Mira's; its address, and its drawing's."""
    p = drawing(size, **more)
    if bloob:
        p["bloob"] = {**bloob, "for": who}
    for _ in range(4):      # (the rig's SQLite answers "resting" where two write in one instant, as a page left open keeps its draft; the live site's takes both)
        a = MIRA.post("/posts", {"words": words, "payload": p})
        if (a or {}).get("error") != "resting":
            break
        time.sleep(.4)
    assert a and a.get("ok") and (not bloob or a.get("bloob") == who), a
    return a["post"], OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (a["post"],)).fetchone()[0]


POEM = "Moss asleep on the warm stone, and nobody told him that the world was his.\n\nHe had it already."
SONG = "\n".join(f"Line {i} of a song that goes on" for i in range(1, 41))
STYLES = {"skribl": {"style": "skribl"}, "print": {"style": "print", "align": "center"}, "script": {"style": "script", "size": .06},
          "blooby": {"style": "blooby", "size": .07}, "round": {"style": "print", "rim": {"line": 6, "edge": "#ff48b0"}}}
TWO = "[data-skribl-two]"
DESK = dict(viewport={"width": 1280, "height": 860}, device_scale_factor=1)
PHONE = dict(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True)
QUIET = "try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}"
WATCH = "document.addEventListener('securitypolicyviolation', (e) => (window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));"
# Where a post's two sides are: `q` the post, `T` its tabs, `E` its paper, `W` its words once they came.
AT = "const T = document.querySelector(q + ' [data-skribl-two]'), E = T && T.nextElementSibling, W = T && T._two && T._two.words(), P = W && W.player;"
SIDE = "([q, to]) => { " + AT + " return !!(T && T._two && T._two.side() === to && !T.querySelector('.mode-move')); }"
LOOK = "(q) => { " + AT + """ const f = E.getBoundingClientRect(), c = T.closest('.post-card, .post-page').getBoundingClientRect(), s = P && P.state(), L = E._skriblInline;
  const line = [...T.closest('.post-art').querySelectorAll('.skribl-inline-line')].filter((e) => !e.hidden && e.getBoundingClientRect().height > 4)[0];
  return { side: T._two.side(), card: +c.height.toFixed(2), top: +f.top.toFixed(2), words: W ? !W.box.hidden : false, state: s && s.state, ms: s && Math.round(s.elapsedMs), total: s && Math.round(s.totalMs), drawing: L.state().state, dms: Math.round(L.state().elapsedMs),
    says: line ? line.querySelector('.rl-text, .skribl-inline-say').textContent.replace(/long pauses skipped.*/, '').replace(/\\s+/g, ' ').trim() : null, over: W ? W.view.scrollHeight - W.view.clientHeight : 0, at: W ? W.view.scrollTop : 0, url: location.pathname }; }"""
# How many of the words' own pixels are ink: a sixteenth of them, read from the canvas itself.
INK = "(q) => { " + AT + """ const c = W.box.querySelector('canvas'), x = document.createElement('canvas'); x.width = c.width >> 2; x.height = c.height >> 2; const g = x.getContext('2d', { willReadFrequently: true });
  g.imageSmoothingEnabled = false; g.drawImage(c, 0, 0, x.width, x.height); const d = g.getImageData(0, 0, x.width, x.height).data; let n = 0; for (let i = 0; i < d.length; i += 4) if (Math.abs(d[i] - 246) + Math.abs(d[i + 1] - 242) + Math.abs(d[i + 2] - 234) > 90) n++; return n; }"""


class See:
    """Somebody on the site, in a browser of their own."""
    def __init__(self, b, who=juno, before=None, **kw):
        self.ctx = b.new_context(**{**DESK, **kw})
        self.ctx.set_default_timeout(15000)
        self.ctx.set_default_navigation_timeout(60000)
        self.touch = bool(kw.get("has_touch"))
        self.ctx.add_init_script(QUIET + WATCH)
        if who:
            self.ctx.add_cookies([{"name": security.COOKIE, "value": cookie(who), "url": BASE}])
        self.pg = self.ctx.new_page()
        self.asked, self.files = [], []
        self.pg.on("request", lambda r: self.asked.append(r.url.split(BASE)[-1]) if "bloob.json" in r.url else self.files.append(r.url.split("/")[-1].split("?")[0]) if r.resource_type in ("script", "stylesheet") else None)
        self.pg.on("pageerror", lambda e: ERRS.append(f"{e} @ {self.pg.url}"[:300]))
        self.pg.on("console", lambda m: ERRS.append(f"console: {m.text[:200]} @ {self.pg.url}") if m.type == "error" and "Failed to load resource" not in m.text else None)
        if before:
            before(self)
        self.q = None

    def home(self, pid):
        self.pg.goto(BASE + "/?feed=everyone")
        self.q = f'.post-card[data-post="{pid}"]'
        self.ready()
        self.pg.evaluate("(q) => document.querySelector(q).scrollIntoView({ block: 'center' })", self.q)
        self.pg.wait_for_timeout(250)
        return self

    def page(self, pid):
        self.pg.goto(BASE + "/p/" + pid)
        self.q = ".post-page"
        return self.ready()

    def toob(self, pid):
        self.pg.goto(BASE + "/watch?show=everyone&start=" + pid)
        self.q = f'.wt-slide .post-card[data-post="{pid}"]'
        return self.ready()

    def ready(self):
        self.pg.wait_for_function("(q) => { const t = document.querySelector(q + ' [data-skribl-two]'); return !!(t && t._two && !t.hidden && !t.getAnimations().length); }", arg=self.q)
        return self

    def press(self, side, wait=True):
        t = self.pg.locator(f'{self.q} {TWO} > [data-side="{side}"]').first
        (t.tap if self.touch else t.click)()
        if wait:
            self.pg.wait_for_function(SIDE, arg=[self.q, side])
        return self

    def tap(self, x=.5, y=.8):
        """A finger on the paper."""
        r = self.pg.evaluate("(q) => { " + AT + " const r = E.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }", self.q)
        (self.pg.touchscreen.tap if self.touch else self.pg.mouse.click)(r[0] + r[2] * x, r[1] + r[3] * y)

    def look(self):
        return self.pg.evaluate(LOOK, self.q)

    def ink(self):
        return self.pg.evaluate(INK, self.q)

    def run(self, js, *a):
        return self.pg.evaluate("([q, ...a]) => { " + AT + " return (" + js + ")(...a); }", [self.q, *a])

    def until(self, js, **kw):
        self.pg.wait_for_function("(q) => { " + AT + " return " + js + "; }", arg=self.q, **kw)

    def shot(self):
        return Image.open(io.BytesIO(self.pg.screenshot())).convert("RGB")

    def close(self):
        try:
            ERRS.extend("refused: " + v for v in self.pg.evaluate("() => window.__csp || []"))
        except Exception:  # noqa: BLE001 -- a page on its way somewhere
            pass
        self.ctx.close()


def contrast(a, b):
    def lum(c):
        v = [x / 255 for x in c]
        v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
        return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)


rgb = lambda s: [float(v) for v in re.findall(r"[\d.]+", s or "")[:3]]  # noqa: E731
near = lambda a, b, by=1: abs(a - b) <= by  # noqa: E731

with sync_playwright() as pw:
    b = getattr(pw, ENGINE).launch()

    # WRITTEN BY THE PAD ITSELF, each of them, on each paper it is read on.
    pen = See(b, mira)
    pen.pg.goto(BASE + "/skribl-pad")
    pen.pg.wait_for_function(waits.EDITOR_UP)

    def write(text, look=None, size=WIDE):
        pen.pg.evaluate("(p) => { window.skriblSide && skriblSide('skribl', true); loadSkribl(p); }", drawing(size))
        pen.pg.wait_for_timeout(150)
        pen.pg.evaluate("() => skriblSide('bloob')")
        pen.pg.wait_for_function("() => !!window.SkriblSides && SkriblSides.side() === 'bloob' && !SkriblSides.moving()")
        pen.pg.evaluate("() => { SkriblSides.words.start(); SkriblSides.words.field.select(); }")
        pen.pg.keyboard.insert_text(text)
        pen.pg.wait_for_function("(t) => (bloob.kept() || {}).text === t", arg=text)
        kept = pen.pg.evaluate("async (l) => { if (l) await SkriblSides.words.look(l); await new Promise((ok) => setTimeout(ok, 350)); const b = bloob.kept(), as = await SkriblSides.writing(); return { v: 1, text: b.text, look: b.look, as }; }", look)
        assert kept["as"] and kept["text"] == text, str(kept)[:200]
        return kept

    poem = write(POEM, {"style": "skribl"})
    bare = {k: v for k, v in poem.items() if k != "as"}
    A, a_sid = post("Down at the weir, first thing, and it was worth the walk.", poem)
    N, n_sid = post("Down at the weir, first thing, and it was worth the walk.")

    @part(1)
    def _():
        M, m_sid = post("Somebody's own.", {**bare, "text": "Only mine to read"}, "me")
        D, d_sid = post("In plain letters.", bare)
        n = lambda who, path: Asks(who).page(path).count("data-skribl-two=")  # noqa: E731
        say = {name: [n(who, "/p/" + p) for p in (A, M, N, D)] for name, who in (("mira", mira), ("juno", juno), ("nobody", None))}
        check("a post's paper has two tabs for whoever may read what is on its back, and for nobody else: just for me, its maker alone sees that there is anything there",
              say == {"mira": [1, 1, 0, 1], "juno": [1, 0, 0, 1], "nobody": [1, 0, 0, 1]}, json.dumps(say))
        feeds = [n(who, path) for path in ("/?feed=everyone", "/bloobtoob?show=everyone&start=" + D) for who in (mira, juno)]
        check("...on Home and in BloobToob as well", feeds == [3, 2, 3, 2], json.dumps(feeds))
        still = [Asks(juno).page(path) for path in ("/gallery", "/explore", "/@mira")]
        check("...a small picture says nothing of it, in the Gallery or anywhere (the owner's word)", still[0].count("data-skribl-two=") == 0 and "Bloob," not in still[0], str(len(still[0])))
        everywhere = [Asks(who).page(path) for who in (mira, juno, None) for path in ("/p/" + A, "/p/" + M, "/?feed=everyone", f"/api/skribls/{a_sid}", f"/api/skribls/{m_sid}", f"/s/{a_sid}", f"/s/{m_sid}")]
        found = [i for i, t in enumerate(everywhere) if "warm stone" in t or "Only mine" in t]
        check("the words are in no page and in no drawing, for anybody: they come from their own address, which asks who is asking", not found and all(len(t) > 40 for t in everywhere), json.dumps(found))
        with app.app_context():
            who = [{k: v["bloob"] for k, v in skribl.describe_posts([a_sid, m_sid, n_sid], viewer_id=v).items()} for v in (mira[1], juno[1], None)]
        with app.app_context():
            sharp = [v["sharp"] for v in skribl.describe_posts([a_sid, m_sid, n_sid]).values()]
        s = See(b, mira).page(M)
        s.press("bloob")
        own_ = s.run("() => W.box.textContent.includes('Only mine to read')")
        s.close()
        s = See(b, mira)
        s.pg.goto(BASE + "/s/" + m_sid)
        s.q = "body"
        s.pg.wait_for_function("() => { const t = document.querySelector('[data-skribl-two]'); return t && t._two && !t.hidden; }")
        s.press("bloob")
        check("...who turns it over, on its post and on its link's page, and reads them", own_ and s.run("() => W.box.textContent.includes('Only mine to read')"), json.dumps(own_))
        s.close()
        check("...and nothing else it says of a post is any different for it", sharp == [False] * 3, json.dumps(sharp))
        check("a host is told which posts have some for this viewer, and for whom they are, never what they say", who[0] == {a_sid: "all", m_sid: "me", n_sid: None} and who[1] == who[2] == {a_sid: "all", m_sid: None, n_sid: None}, json.dumps(who))
        with app.test_request_context("/"):
            from flask import render_template_string
            made = [render_template_string("{% from 'skribl/_skribl_inline_player.html' import skribl_inline %}{{ skribl_inline('x', canvas_w=8, canvas_h=6" + more + ") }}") for more in ("", ", bloob=none", ", bloob='all', line=false", ", bloob='all'")]
        check("...and a box with no words on its back is the box it always was, to the byte, as is one with no line under it", made[0] == made[1] and "data-skribl-two" not in made[2] and "papertabs" not in made[2] and "data-skribl-two" in made[3], json.dumps([len(m) for m in made]))

    @part(2)
    def _():
        def seams(s):
            """What is between each of the two and the paper, as painted: anything darker than both."""
            k = s.pg.evaluate("() => devicePixelRatio")
            g = s.run("() => ({ y: E.getBoundingClientRect().top, at: [...T.children].filter((c) => c.matches('.mode-side')).map((c) => { const r = c.getBoundingClientRect(); return [r.left + r.width / 2 - 20, c.classList.contains('on')]; }) })")
            im, bad = s.shot(), []
            for x, on in g["at"]:
                col = [im.getpixel((int(x * k), round(g["y"] * k) + d)) for d in range(int(-4 * k), int(3 * k))]
                bad += [c for c in col if (sum(abs(c[j] - col[-1][j]) for j in range(3)) > 14 if on else sum(c) < min(sum(col[0]), sum(col[-1])) - 150)]
            return bad
        bad = {}
        for scheme in ("light", "dark"):
            for k in (1, 2, 3):
                kw = {**PHONE, "device_scale_factor": 3} if k == 3 else {**DESK, "device_scale_factor": k}
                s = See(b, color_scheme=scheme, **kw)
                for where in (s.home, s.page):
                    where(A)
                    x = seams(s)
                    if x:
                        bad[f"{scheme} {k} {where.__name__}"] = x[:3]
                s.close()
        s = See(b, **{**PHONE, "device_scale_factor": 3}).home(A)
        whole = []
        for by in (.37, .62, 0):
            s.pg.evaluate("([q, by]) => { document.querySelector(q).style.marginTop = by + 'px'; dispatchEvent(new Event('resize')); }", [s.q, by])
            s.pg.wait_for_timeout(120)
            whole.append([s.run("() => { const y = E.getBoundingClientRect().top + scrollY; return +(y - Math.round(y)).toFixed(3); }"), len(seams(s))])
        s.close()
        check("...the paper on a whole pixel wherever the words over it end, as an iPhone needs of a picture that moves", all(abs(x[0]) < .03 and not x[1] for x in whole), json.dumps(whole))
        check("each tab stands on its paper with nothing between them, light and dark, at one, two and three pixels a point, on a card whose words end on a fraction of one", not bad, json.dumps(bad))
        s = See(b, **PHONE).home(A)
        g = s.run("""() => { const r = T.getBoundingClientRect(), f = E.getBoundingClientRect(), S = [...T.children].filter((c) => c.matches('.mode-side')), c = (e) => getComputedStyle(e);
          return { tab: [r.left, r.right, r.bottom], paper: [f.left, f.right, f.top], words: S.map((x) => x.textContent.trim()), wide: S.map((x) => x.offsetWidth), pressed: S.map((x) => x.getAttribute('aria-pressed')), names: S.map((x) => x.getAttribute('aria-label')),
            ink: S.map((x) => c(x).color), on: c(S[0].querySelector('.ms-join')).fill, off: c(S[1].querySelector('.ms-body')).fill, ground: c(E).backgroundColor,
            comes: c(T).animationName, over: S.map((x) => { const q = x.getBoundingClientRect(); return document.elementFromPoint(q.left + q.width / 2, q.top - 6) === x; }), line: T.closest('.post-card').querySelector('.post-words, .post-head').getBoundingClientRect().bottom, whole: f.top }; }""")
        r2 = [contrast(rgb(g["ink"][0]), rgb(g["on"])), contrast(rgb(g["ink"][1]), rgb(g["off"]))]
        check("Skribl and Bloob, one width, in the paper's middle; the drawing's is up, in the paper's own colour, and both words read (7 and 4.5 to 1 or more)",
              g["words"] == ["Skribl", "Bloob"] and g["names"] == [None, "Bloob, the words on the back of the drawing"] and g["wide"][0] == g["wide"][1] and near(sum(g["tab"][:2]), sum(g["paper"][:2]), 1.5) and near(g["paper"][2] - g["tab"][2], .5, .06) and g["on"] == g["ground"] and g["pressed"] == ["true", "false"]
              and r2[0] >= 7 and r2[1] >= 4.5, json.dumps([g, r2]))
        check("...a finger has them from eight pixels over their heads, the words of the post over them are clear of them, and they come up gently", all(g["over"]) and g["tab"][2] - 28 >= g["line"] - .5 and g["comes"] == "two-come", json.dumps(g))
        high = [s.pg.evaluate("(q) => document.querySelector(q).getBoundingClientRect().height", f'.post-card[data-post="{p}"]') for p in (A, N)]
        s.close()
        U, u_sid = post("Nobody knows its ground.", bare, ground=None)
        dark = []
        for p in (A, U):
            s = See(b, color_scheme="dark").home(p)
            dark.append(s.run("() => { const S = [...T.children].filter((c) => c.matches('.mode-side')), c = (e) => getComputedStyle(e); return [c(S[0]).color, c(S[0].querySelector('.ms-join')).fill, c(E).backgroundColor, c(S[1]).color, c(S[1].querySelector('.ms-body')).fill]; }"))
            s.close()
        r3 = [min(contrast(rgb(d[0]), rgb(d[1])), contrast(rgb(d[3]), rgb(d[4]))) for d in dark]
        check("...on the dark page as on the light, and where a drawing's ground is not known the tab is its box's own colour", all(rgb(d[1]) == rgb(d[2]) for d in dark) and dark[0][1] != dark[1][1] and min(r3) >= 4.5, json.dumps([dark, r3]))
        s = See(b)
        s.pg.goto(BASE + "/p/" + N)
        s.pg.wait_for_function("() => { const p = document.querySelector('.post-page [data-skribl-inline]')._skriblInline; return p && p.state().elapsedMs > 0; }")
        mine = {"papertabs.css", "papertabs.js", "twosides.js", "bloobwatch.js", "linksides.js"}
        none = sorted(mine & set(s.files))
        s.close()
        s = See(b).page(A)
        some = sorted(mine & set(s.files))
        s.close()
        check("a page of drawings with nothing on their backs is asked for nothing of it", none == [] and some == ["bloobwatch.js", "papertabs.css", "papertabs.js", "twosides.js"], json.dumps([none, some]))
        tops = []
        for js in (True, False):
            for p in (A, N):
                s = See(b, java_script_enabled=js, **PHONE) if js else None
                ctx = s.ctx if s else b.new_context(java_script_enabled=False, **PHONE)
                if not s:
                    ctx.add_cookies([{"name": security.COOKIE, "value": cookie(juno), "url": BASE}])
                pg = s.pg if s else ctx.new_page()
                pg.goto(BASE + "/p/" + p)
                pg.wait_for_timeout(500)
                tops.append(pg.locator(".post-page .post-art .skribl-inline").first.bounding_box()["y"])
                ctx.close()
        check("a card on Home is 26px taller for them and a post's drawing 22 lower on a phone, as they were drawn; and that room is there before any script, so nothing moves when they come",
              near(high[0] - high[1], 26) and near(tops[0] - tops[1], 22) and near(tops[2], tops[0], .75) and near(tops[3], tops[1], .75), json.dumps([high, tops]))

        # ON A PAPER HARDLY WIDER THAN THEY ARE: a tall drawing on a phone on its side, a small phone, and the owner's own on a link's page.
        thin, bad_ = post("A tall one.", write(POEM, {"style": "print"}, TALL), size=TALL), {}
        EDGE_ = "(q) => { const t = [...document.querySelectorAll(q + ' [data-skribl-two]')].filter((e) => e.getClientRects().length)[0], e = t.nextElementSibling, a = t.getBoundingClientRect(), f = e.getBoundingClientRect(), r = parseFloat(getComputedStyle(e).borderTopLeftRadius); return { paper: +f.width.toFixed(1), tall: +f.height.toFixed(1), left: +(a.left - f.left).toFixed(1), right: +(f.right - a.right).toFixed(1), round: r, big: +(a.width / t.offsetWidth).toFixed(3), foot: +(f.top - a.bottom).toFixed(1), all: innerHeight }; }"
        saw = {}
        for name, (vw, vh) in (("side", (874, 402)), ("small", (320, 568)), ("own", (402, 812))):
            s = See(b, **{**PHONE, "viewport": {"width": vw, "height": vh}})
            for place in ("page", "home", "toob", "link"):
                if place == "link":
                    s.pg.goto(BASE + "/s/" + thin[1])
                    s.q = "body"
                    s.pg.wait_for_function("() => { const t = document.querySelector('[data-skribl-two]'); return t && t._two && !t.hidden && !t.getAnimations().length; }")
                    s.pg.wait_for_timeout(250)
                else:
                    getattr(s, place)(thin[0])
                z = saw[f"{name} {place}"] = s.pg.evaluate(EDGE_, s.q)
                ok_ = min(z["left"], z["right"]) >= z["round"] - .6 and (z["big"] == 1 or z["left"] >= 9.4) if z["paper"] >= 122 else z["big"] == .6
                if not ok_ or z["round"] < 10 or (place == "toob" and z["tall"] > max(66.5, vh - 335.5)) or not -1.1 <= z["foot"] <= 1.1 or (place in ("page", "home") and not near(z["paper"] / z["tall"], TALL[0] / TALL[1], .02)):
                    bad_[f"{name} {place}"] = z
            s.close()
        # ...in a face wider than any here, THERE FROM THE FIRST, as a phone's own is. (It came as the page was done loading, and on a machine whose last file was slow the
        # tabs had been measured by then, in the ordinary face: 207 where it is 243, main red after #1620. Made to happen with one file held back, the suite untouched.)
        WIDE = "new MutationObserver((_, o) => { if (!document.head) return; o.disconnect(); const e = document.createElement('style'); e.textContent = '.mode-side { letter-spacing: 3px !important; }'; document.head.appendChild(e); }).observe(document, { childList: true, subtree: true })"
        s = See(b, before=lambda x: x.pg.add_init_script(WIDE), **{**PHONE, "viewport": {"width": 874, "height": 402}}).page(thin[0])
        s.pg.wait_for_timeout(250)
        z = saw["side page, a wide face"] = s.pg.evaluate(EDGE_, s.q)
        if z["big"] != 1 or z["paper"] < 210 or min(z["left"], z["right"]) < z["round"] - .6:
            bad_["wide face"] = z
        s.close()
        check("...on a paper hardly wider than they are, they stand on the straight of its edge: it is as wide as they ask where a page lets it be, its corners no rounder than they leave them, and they are smaller where nothing else will do",
              not bad_ and saw["own link"]["big"] == 1 and saw["side page"]["big"] == 1, json.dumps(bad_ or saw))

    @part(3)
    def _():
        s = See(b, **PHONE).home(A)
        was, asked = s.look(), len(s.asked)
        s.pg.evaluate("""(q) => { const T = document.querySelector(q + ' [data-skribl-two]'); window.G = []; new MutationObserver(() => { const m = T.querySelector('.mode-move'); if (!m || window.G.length) return; window.G.push(0);
          requestAnimationFrame(() => requestAnimationFrame(() => { const w = T._two.words(); window.G = [m.getAnimations().length, w.box.getAnimations().length, T.nextElementSibling.firstElementChild.getAnimations().length]; })); }).observe(T, { childList: true }); }""", s.q)
        s.pg.evaluate("(q) => { const t = document.querySelector(q + ' [data-skribl-two] > [data-side=bloob]'); t.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true })); }", s.q)
        s.pg.wait_for_timeout(80)
        ahead = len(s.asked)
        s.press("bloob")
        now, moved, whole = s.look(), s.pg.evaluate("() => window.G"), s.ink()
        now["on"] = s.run("() => [...T.querySelectorAll('.mode-side.on')].map((x) => x.dataset.side).join()")
        check("on Home the words are asked for as a finger comes down on their tab, once, and never before", asked == 0 and ahead == 1 and len(s.asked) == 1 and s.asked[0].endswith(f"/s/{a_sid}/bloob.json"), json.dumps(s.asked))
        check("...the paper's own tab glides to the word pressed, the drawing going aside with it and the words coming, all under way two frames on", moved == [1, 1, 1], json.dumps(moved))
        check("...and there they are, whole and still, as the drawing was: the card the height it was, its post not opened", now["words"] and now["state"] == "idle" and whole > 900 and now["card"] == was["card"] and now["top"] == was["top"] and now["url"] == "/" and now["says"] is None and now["over"] == 0 and now["on"] == "bloob", json.dumps([was, now, whole]))
        wide = []
        for w_ in (320, 360, 375, 390, 393, 412, 430, 402):
            s.pg.set_viewport_size({"width": w_, "height": 812})
            s.pg.wait_for_function("(w) => innerWidth === w", arg=w_)
            s.pg.wait_for_timeout(60)
            wide.append(s.look()["over"])
        check("...and a poem that is all on its paper has nothing to push, on any phone", wide == [0] * 8, json.dumps(wide))
        s.pg.evaluate("(q) => document.querySelector(q).scrollIntoView({ block: 'center' })", s.q)
        s.pg.wait_for_timeout(150)
        on = s.run("() => { const r = E.getBoundingClientRect(), hit = [[.5, .93], [.5, .5], [.1, .1], [.9, .9]].map(([x, y]) => document.elementFromPoint(r.left + r.width * x, r.top + r.height * y)); return hit.map((e) => !!e.closest('.is-words') && !e.closest('button')); }")
        check("...nothing lies on them: no Play, where a drawing has its own", on == [True] * 4, json.dumps(on))
        s.tap()
        s.until("P.state().state === 'playing' && P.state().elapsedMs > 500")
        t, part_ = s.look(), s.ink()
        check("a tap writes them out, from the first letter, and the line under the paper opens and says so: written in so many seconds, and the speed", t["ms"] < 2500 and 20 < part_ < whole * .6 and re.match(r"Written in \d+ sec ?· ?watching at 1×$", t["says"] or "") and t["card"] > was["card"], json.dumps([t, part_, whole]))
        s.pg.wait_for_timeout(500)
        open_ = s.look()["card"]
        s.tap()
        s.pg.wait_for_timeout(120)
        held = s.look()
        s.run("() => P.setRate(16)")
        s.tap()
        s.until("P.state().state !== 'playing'")
        done, full = s.look(), s.ink()
        check("...another tap holds them, another goes on, and at the end they are whole again with nothing on them", held["state"] == "paused" and abs(full - whole) <= whole * .02 and s.run("() => !W.box.querySelector('.db-end') && !E.querySelector('.db-end')") and done["url"] == "/", json.dumps([held, done, whole, full]))
        s.press("skribl")
        back = s.look()
        check("turned back the drawing is there, and its line is open too, so the card stays the height it had become", back["side"] == "skribl" and not back["words"] and near(back["card"], open_, 1.5) and (back["says"] or "").startswith("Drawn in"), json.dumps([open_, back]))
        s.tap()
        s.until("E._skriblInline.state().state === 'playing'")
        check("...and plays at a tap, as ever", True)
        s.close()

    @part(4)
    def _():
        plays = lambda: OWN.connect().execute("select count(*) from skribl_views v join skribl_posts p on p.id = v.post_id where p.public_id = ?", (a_sid,)).fetchone()[0]  # noqa: E731
        s = See(b).page(A)
        s.until("E._skriblInline.state().state === 'playing' || E._skriblInline.state().elapsedMs > 0")
        s.pg.evaluate("() => { window.H = []; document.addEventListener('skribl:ended', (e) => H.push(e.target.className)); document.addEventListener('skribl:turned', (e) => H.push(e.detail.side)); }")
        s.pg.wait_for_timeout(900)
        n, ahead = plays(), len(s.asked)
        s.pg.evaluate("(q) => { " + AT + " window.F = []; T.addEventListener('click', () => { requestAnimationFrame(function go() { const w = T._two.words(); if (w && !w.box.hidden) F.push([T._two.side(), Math.round(w.player.state().elapsedMs), w.player.state().state, w.row.getAnimations().length]); if (w && !w.box.hidden && window.CAME === undefined) { const c = w.box.querySelector('canvas'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 0; i < d.length; i += 16) if (d[i] < 120) n++; window.CAME = n; } if (F.length < 45) requestAnimationFrame(go); }); }); }", s.q)
        s.press("bloob")
        first = s.ink()
        put = s.look()["dms"]
        s.until("P.state().state === 'playing' && P.state().elapsedMs > 1200")
        frames, half = s.pg.evaluate("() => F"), s.ink()
        z = s.look()
        check("the drawing waits where it was as its words are written for the first time", z["drawing"] == "paused" and z["dms"] == put > 200, json.dumps([put, z]))
        coming = [f for f in frames if f[0] == "skribl"]
        came = s.pg.evaluate("() => CAME")      # (one pixel in four: the first touch of the pen is all there may be of them)
        check("where a drawing draws itself, its words write themselves: asked for ahead of the press, the paper comes clean, and they begin once it is there",
              came <= 12 and ahead == 1 and len(s.asked) == 1 and len(coming) > 5 and all(f[1] == 0 for f in coming) and first < half and s.look()["state"] == "playing" and coming[2][3] == 1, json.dumps([came, ahead, len(s.asked), frames[:3], frames[-2:], first, half]))
        check("...said under the paper as a drawing's is", re.match(r"Written in \d+ sec ?· ?watching at 1×$", s.look()["says"] or ""), json.dumps(s.look()))
        s.run("() => P.setRate(16)")
        s.until("P.state().state !== 'playing'")
        s.pg.wait_for_timeout(200)
        heard = s.pg.evaluate("() => H")
        check("...their end is theirs: nothing on the page takes it for the drawing's, and no play is counted for reading", "skribl-inline" not in " ".join(h for h in heard if "is-words" in h) and heard.count("bloob") == 1 and plays() == n and s.run("() => !W.box.querySelector('.db-end')"), json.dumps([heard, plays(), n]))
        s.press("skribl")
        s.run("() => { E._skriblInline.setRate(.25); E._skriblInline.seek(200); E._skriblInline.play(); }")
        s.pg.wait_for_timeout(300)
        s.press("bloob")
        left = s.look()
        s.pg.wait_for_timeout(500)
        check("turned over again they are as they were left, whole, and the drawing waits where it was", left["state"] != "playing" and s.look()["ms"] == left["ms"] and left["drawing"] == "paused" and s.look()["dms"] == left["dms"], json.dumps([left, s.look()]))
        s.press("skribl")
        s.pg.wait_for_timeout(250)
        again = s.look()
        check("...and goes on from there, since it was playing", again["drawing"] == "playing" and again["dms"] >= left["dms"], json.dumps([left, again]))
        # Turned from side to side while each is going on: neither loses its place to the other, however often.
        s.run("() => { P.setRate(1); P.seek(3000); }")
        s.press("bloob")
        s.run("() => P.play()")
        s.pg.wait_for_timeout(300)
        went = []
        for side in ("skribl", "bloob", "skribl", "bloob"):
            before_ = s.look()
            s.press(side)
            s.pg.wait_for_timeout(250)
            z = s.look()
            went.append([side, near(z["dms"], before_["dms"], 260), z["dms"] >= before_["dms"], 3000 < before_["ms"] <= z["ms"] < before_["ms"] + 700, z["drawing"], z["state"]])
        check("...and turned to and fro while each is going, neither loses its place", all(w[1:4] == [True] * 3 and w[4:] == (["playing", "paused"] if w[0] == "skribl" else ["paused", "playing"]) for w in went), json.dumps(went))
        ends = []
        s.pg.evaluate("(q) => { const T = document.querySelector(q + ' [data-skribl-two]'); window.MOST = 0; new MutationObserver(() => { MOST = Math.max(MOST, T.querySelectorAll('.mode-move').length); }).observe(T, { childList: true }); }", s.q)
        for seq in ([1, 0, 1], [0, 1, 0], [1, 0]):
            s.run("(seq) => { const p = T.querySelectorAll(':scope > .mode-side'); seq.forEach((k, i) => setTimeout(() => p[k].click(), i * 60)); }", seq)
            s.pg.wait_for_timeout(1700)
            z = s.look()
            ends.append([seq[-1], z["side"], z["words"], s.run("() => [...T.querySelectorAll(':scope > .mode-side')].map((x) => x.getAttribute('aria-pressed')).join()")])
        check("pressed three times in a tenth of a second, or twice, it ends on the last one asked for, one glide at a time", all(e[1:] == (["bloob", True, "false,true"] if e[0] else ["skribl", False, "true,false"]) for e in ends) and s.pg.evaluate("() => MOST") == 1, json.dumps([ends, s.pg.evaluate("() => MOST")]))
        s.close()
        # Its bar is the player's own: pointed at, they are written as far as that.
        s = See(b).page(A)
        s.pg.wait_for_selector(".post-page .db-end.is-up")
        s.pg.wait_for_timeout(300)
        at = s.run("() => { const r = E.querySelector('.db-end button').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
        s.press("bloob")
        s.pg.wait_for_timeout(60)
        im = s.shot()
        pill = [im.getpixel((int(at[0] + d), int(at[1]) + e)) for d in range(-50, 51, 5) for e in (-14, 0, 14)]
        check("what a drawing says at its end is not over its words", not [c for c in pill if min(c) > 250], json.dumps([at, pill[:6]]))
        s.run("() => P.pause()")
        r = s.run("() => { const q = W.row.querySelector('.skribl-inline-scrub').getBoundingClientRect(); return [q.left, q.top, q.width, q.height]; }")
        s.pg.mouse.click(r[0] + r[2] * .5, r[1] + r[3] / 2)
        s.pg.wait_for_timeout(200)
        z = s.look()
        check("their bar is a drawing's bar: pressed half way along, half of them are written", .4 < z["ms"] / z["total"] < .6 and s.ink() > 300, json.dumps(z))
        s.close()

    @part(5)
    def _():
        s = See(b).home(A)
        s.press("bloob")
        got = s.run("""() => { const into = W.box.querySelector('.skribl-words-lines'), L = [...into.querySelectorAll('.skribl-words-line')], copy = (a, i, b, j) => { getSelection().setBaseAndExtent(a.firstChild, i, b.firstChild, j); const d = new DataTransfer(), e = new ClipboardEvent('copy', { clipboardData: d, bubbles: true, cancelable: true }); into.dispatchEvent(e); return [d.getData('text/plain'), e.defaultPrevented]; };
          const last = L[L.length - 1]; const all = copy(L[0], 0, last, last.textContent.length), some = copy(L[0], 5, L[1], 4), back = copy(L[1], 4, L[0], 5); getSelection().removeAllRanges(); return { all, some, back, lines: L.map((e) => e.textContent), seen: getComputedStyle(L[0]).color, pick: getComputedStyle(L[0]).webkitUserSelect, hidden: into.getAttribute('aria-hidden'), said: W.box.querySelector('.bw-said').textContent }; }""")
        n = POEM.index(got["lines"][1])
        check("chosen and copied they are what was typed, its own line breaks and none where a line only ran out of paper, whichever end the choosing began", got["all"] == [POEM, True] and got["some"] == [POEM[5:n + 4], True] and got["back"] == got["some"] and len(got["lines"]) >= 4 and got["pick"] == "text", json.dumps(got))
        check("...said once, whole, to whoever hears the page, and the copy laid over the ink is neither seen nor said again", got["said"] == POEM and got["hidden"] == "true" and got["seen"].endswith(", 0)"), json.dumps(got))
        lie = s.run("""() => [...W.box.querySelectorAll('.skribl-words-line')].map((e, i) => { const r = e.getBoundingClientRect(), f = W.view.firstElementChild.getBoundingClientRect(), L = W.laid.lines[i], k = f.width / W.laid.page[0]; return L.wide ? [r.left - f.left - L.x * k, r.width - L.wide * k, (r.top - f.top) / k - L.y, (r.bottom - f.top) / k - L.y] : null; }).filter(Boolean)""")
        cap = poem["as"]["cap"]
        check("...and each line of it lies on its own ink, as wide as it is", all(abs(x[0]) < 1 and abs(x[1]) < 2 and -2.4 * cap < x[2] < -.7 * cap and 0 < x[3] < 1.2 * cap for x in lie) and len(lie) >= 3, json.dumps([[round(v, 2) for v in x] for x in lie]))
        r = s.run("() => { const q = W.box.querySelector('.skribl-words-line').getBoundingClientRect(); return [q.left, q.top, q.width, q.height]; }")
        s.pg.mouse.move(r[0] + 4, r[1] + r[3] / 2)
        s.pg.mouse.down()
        s.pg.mouse.move(r[0] + r[2] * .6, r[1] + r[3] / 2, steps=8)
        s.pg.mouse.up()
        s.pg.wait_for_timeout(120)
        z = [s.pg.evaluate("() => String(getSelection())"), s.look()["state"]]
        moved_ = s.look()
        check("...a drag that chooses some is not a tap on the paper, nor a finger on the drawing under it", len(z[0]) > 5 and POEM.startswith(z[0].strip()[:6]) and z[1] == "idle" and moved_["ms"] == 0 and moved_["dms"] == 0, json.dumps([z, moved_]))
        took = []
        for _ in range(2):
            s.tap(.8, .92)
            s.pg.wait_for_timeout(150)
            took.append([s.pg.evaluate("() => String(getSelection())"), s.look()["state"]])
        s.run("() => P.pause()")
        s.run("() => { const r = document.createRange(), l = W.box.querySelector('.skribl-words-line').firstChild; r.setStart(l, 0); r.setEnd(l, 4); getSelection().removeAllRanges(); getSelection().addRange(r); W.box.querySelector('.skribl-words-play').focus(); }")
        for go in (lambda: s.pg.keyboard.press("Enter"), lambda: s.run("() => W.box.querySelector('.skribl-words-play').click()")):
            go()
            s.pg.wait_for_timeout(150)
            took.append([s.pg.evaluate("() => String(getSelection())"), s.look()["state"]])
            s.run("() => P.pause()")
        # An iPhone's tap, which lets go of nothing by itself.
        s.run("() => { W.box.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, pointerType: 'touch' })); W.box.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, detail: 1 })); }")
        took.append([s.pg.evaluate("() => String(getSelection())"), s.look()["state"]])
        check("...a tap with some of them chosen lets go of them and does no more, the next is a tap on the paper, and a key pressed on their button is the button's, as is a screen reader's",
              [t_[1] for t_ in took] == ["idle", "playing", "playing", "playing", "paused"] and [bool(t_[0]) for t_ in took] == [False, False, True, True, False], json.dumps(took))
        may = s.run("() => [W.box.querySelector('canvas'), W.box, W.box.querySelector('.skribl-words-line')].map((e) => { const c = getComputedStyle(e); return c.webkitUserSelect || c.userSelect; })")
        check("...the words can be chosen, and the ink under them never", may == ["none", "none", "text"], json.dumps(may))
        s.pg.evaluate("() => getSelection().removeAllRanges()")
        role = s.run("() => [E.getAttribute('role'), E.getAttribute('tabindex'), E.getAttribute('aria-label'), [...E.children].filter((c) => c !== W.box).every((c) => c.inert), W.box.getAttribute('role'), W.box.getAttribute('aria-label')]")
        s.run("() => T.querySelector('[data-side=bloob]').focus()")
        s.pg.keyboard.press("Tab")
        at = s.run("() => [document.activeElement.className, document.activeElement.textContent, getComputedStyle(W.box).outlineStyle, scrollY]")
        s.pg.keyboard.press("Space")
        s.until("P.state().state === 'playing'")
        s.pg.wait_for_timeout(200)
        going = s.run("() => [document.activeElement.textContent, P.state().state, E._skriblInline.state().state, scrollY]")
        s.pg.keyboard.press("Enter")
        s.pg.wait_for_timeout(150)
        held = s.run("() => [document.activeElement.textContent, P.state().state]")
        check("with them up the drawing's own button is out of reach and out of hearing, and the paper is named for what is on it", role[:4] == [None, None, None, True] and role[4:] == ["group", "Bloob, the words on the back of the drawing"], json.dumps(role))
        check("...and a keyboard goes from their tab to one that writes them out, its ring on the paper, and holds them with the next key; the page does not move", at[0] == "skribl-words-play" and at[1] == "Write it out" and at[2] == "solid" and going == ["Pause", "playing", "idle", at[3]] and held == ["Write it out", "paused"], json.dumps([at, going, held]))
        s.press("skribl")
        check("...and back on the drawing it has its button again", s.run("() => [E.getAttribute('role'), E.getAttribute('tabindex'), /\\bPlay\\b/.test(E.getAttribute('aria-label') || ''), [...E.children].some((c) => c.inert)]") == ["button", "0", True, False])
        s.close()

    @part(6)
    def _():
        L, l_sid = post("A song.", write(SONG, {"style": "skribl"}, TALL), size=TALL)
        s = See(b, **PHONE).home(L)
        s.press("bloob")
        z = s.look()
        c = s.run("() => [P.el.querySelector('canvas').width * P.el.querySelector('canvas').height, W.laid.strokes.reduce((n, x) => n + x.pts.length, 0), W.box.querySelectorAll('.skribl-words-line').length, P.state().copies]")
        check("a song is all there, from its first line, the rest under the paper's foot to push up, in a picture a phone will draw", z["over"] > 300 and z["at"] == 0 and c[0] <= 12.1e6 and c[2] >= 40 and c[1] < 40 * len(SONG) and c[3] == 0, json.dumps([z, c]))
        s.run("() => { W.view.scrollTop = 200; }")
        check("...pushed up it stays", near(s.look()["at"], 200))
        # (Read once everything of that frame is done: what moves the paper has its turn in it too.)
        PEN = """(held) => { window.V = []; P.setRate(16); P.play(); for (const t = performance.now(); performance.now() - t < held * .6;); requestAnimationFrame(() => { window.V0 = W.view.scrollTop; }); requestAnimationFrame(function go() { const ms = P.state().elapsedMs, L = W.laid.lines, k = W.view.firstElementChild.clientWidth / W.laid.page[0]; let n = 0; for (let i = 0; i < L.length && L[i].from <= ms; i++) n = i;
          setTimeout(() => V.push([ms, L[n].y * k - W.view.scrollTop, W.view.clientHeight, W.view.scrollTop]), 0); for (const t = performance.now(); performance.now() - t < held;); if (P.state().state === 'playing') requestAnimationFrame(go); }); }"""
        s.run(PEN, 0)
        s.until("P.state().state !== 'playing'", timeout=60000)
        v = s.pg.evaluate("() => V")
        out = [x for x in v if not -4 <= x[1] <= x[2] + 8]
        hops = max((abs(q[3] - p[3]) for p, q in zip(v[3:], v[4:]) if q[0] > p[0]), default=0)
        check("written, it begins at the first line and the one being written is always in view, the paper going up under it with no hop, at sixteen times the pace", len(v) > 40 and not out and v[-1][3] > z["over"] * .8 and hops < v[0][2] * .5, json.dumps([len(v), out[:3], hops, v[-1]]))
        s.run("() => { W.view.scrollTop = 200; }")
        s.run(PEN, 130)
        s.until("P.state().state !== 'playing'", timeout=60000)
        v = s.pg.evaluate("() => V")
        out = [x for x in v if not -4 <= x[1] <= x[2] + 8]
        check("...and on a phone that draws seven a second, from the first line again in the first of them, and never lost", len(v) > 40 and not out and v[-1][3] > z["over"] * .8 and s.pg.evaluate("() => V0") == 0, json.dumps([len(v), out[:4], v[:2], v[-1], s.pg.evaluate("() => V0")]))
        s.run("() => { P.setRate(1); P.seek(P.state().totalMs * .5); P.play(); }")
        s.pg.wait_for_timeout(400)
        low = s.look()["at"]
        r = s.run("() => { const q = E.getBoundingClientRect(); return [q.left + q.width / 2, q.top + q.height / 2]; }")
        s.run("() => { W.view.dispatchEvent(new Event('touchmove', { bubbles: true })); W.view.scrollTop = 0; }")
        s.pg.wait_for_timeout(700)
        z = s.look()
        s.run("() => { P.pause(); P.seek(P.state().totalMs * .6); P.play(); }")
        s.pg.wait_for_timeout(400)
        y = s.look()
        check("...and a hand that has pushed it is not fought: it stays where it was put while they are written on, until they are written again", low > 300 and z["state"] == "playing" and z["at"] == 0 and y["at"] > 300, json.dumps([low, z, r, y]))
        s.close()
        s = See(b).home(L)
        s.press("bloob")
        r = s.run("() => { const q = E.getBoundingClientRect(); return [q.left + q.width / 2, q.top + q.height / 2, scrollY]; }")
        s.pg.mouse.move(r[0], r[1])
        s.pg.mouse.wheel(0, 240)
        s.pg.wait_for_timeout(500)
        z = [s.look()["at"], s.run("() => scrollY") - r[2]]
        check("...and a wheel over them pushes them, not the page", z[0] > 100 and z[1] == 0, json.dumps(z))
        s.close()
        F, f_sid = post("Nearly all a paper holds.", write("\n".join([SONG] * 4)[:4900], {"style": "print"}, TALL), size=TALL)
        s = See(b, **{**PHONE, "device_scale_factor": 3}).home(F)
        s.press("bloob")
        c = s.run("() => { const c = P.el.querySelector('canvas'); return [c.width * c.height, W.view.scrollHeight / W.view.clientHeight]; }")
        check("a paper written nearly full is in one picture still, no bigger than a phone will draw at all", 9e6 < c[0] <= 12.1e6 and c[1] > 10, json.dumps(c))
        s.close()
        E_, e_sid = post("A cat.", write("First line\nMoss \U0001f408", {"style": "print"}))
        s = See(b).home(E_)
        s.press("bloob")
        z = s.run("() => [...W.box.querySelectorAll('.skribl-words-type')].map((e) => { const r = e.getBoundingClientRect(), f = E.getBoundingClientRect(); return [e.textContent, getComputedStyle(e).visibility, getComputedStyle(e).color, r.left > f.left && r.right < f.right && r.top > f.top && r.bottom < f.bottom, r.width > 6]; })")
        ends = s.run("() => [W.box.querySelectorAll('.skribl-words-line')[1], W.box.querySelector('.skribl-words-type')].map((e) => e.getBoundingClientRect().right)")
        hit = s.run("() => { const r = W.box.querySelector('.skribl-words-type').getBoundingClientRect(); return document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2).className; }")
        s.run("() => { P.play(); }")
        s.until("P.state().elapsedMs > 150")
        h = s.run("() => [getComputedStyle(W.box.querySelector('.skribl-words-type')).visibility, W.laid.lines[1].from, P.state().elapsedMs]")
        s.until("P.state().state !== 'playing'", timeout=30000)
        s.pg.wait_for_timeout(80)
        d = s.run("() => getComputedStyle(W.box.querySelector('.skribl-words-type')).visibility")
        check("a character no lettering has is there in the phone's own face, where it was typed, and comes with its line as they are written", len(z) == 1 and z[0][0] == "\U0001f408" and z[0][1] == "visible" and not z[0][2].endswith(", 0)") and z[0][3] and z[0][4] and h[0] == "hidden" and h[2] < h[1] and d == "visible" and near(*ends, 4) and hit == "skribl-words-line", json.dumps([z, h, d, ends, hit]))
        s.close()

    @part(7)
    def _():
        bad, some = {}, {}
        for name, look in STYLES.items():
            w = write("Moss, asleep. He had it all!", look)
            pid, sid = post(name, w)
            s = See(b, reduced_motion="reduce").page(pid)
            s.press("bloob")
            s.pg.wait_for_timeout(200)
            d = s.run("""() => { const c = W.box.querySelector('canvas'), k = c.width / W.laid.page[0], o = document.createElement('canvas'); o.width = c.width; o.height = c.height; const x = o.getContext('2d', { willReadFrequently: true });
              x.fillStyle = '#f6f2ea'; x.fillRect(0, 0, o.width, o.height); x.scale(k, k); return fetch(T.getAttribute('data-skribl-two')).then((r) => r.json()).then((b) => { if (!b.as) return null; SkriblBloobWatch.paint(x, SkriblBloobWatch.lay(b.as), -1, Infinity);
                const p = x.getImageData(0, 0, o.width, o.height).data, q = document.createElement('canvas'); q.width = o.width; q.height = o.height; const y = q.getContext('2d', { willReadFrequently: true }); y.drawImage(c, 0, 0); const e = y.getImageData(0, 0, o.width, o.height).data;
                let ink = 0, off = 0; for (let i = 0; i < p.length; i += 4) { if (Math.abs(p[i] - 246) + Math.abs(p[i + 1] - 242) + Math.abs(p[i + 2] - 234) > 90) ink++; if (Math.abs(p[i] - e[i]) + Math.abs(p[i + 1] - e[i + 1]) + Math.abs(p[i + 2] - e[i + 2]) > 240) off++; } return [ink, off, W.laid.strokes.length]; }); }""")
            some[name] = d
            if not d or d[0] < 700 or d[1] > d[0] * .03:
                bad[name] = d
            s.close()
        check("in every style, and with an outline, what is read is the ink it was written in, to three in a hundred at most (an edge's)", not bad and len(some) == 5, json.dumps(some))

    @part(8)
    def _():
        for name, kw in (("a phone", PHONE), ("a desk", {**DESK, "color_scheme": "dark"})):
            T_, _s = post("Up high.", write(POEM, {"style": "print"}, TALL), size=TALL)
            s = See(b, **kw).page(T_)
            s.until("E._skriblInline.state().loaded")
            t = s.pg.locator(s.q + " .post-art .skribl-inline-line:not([hidden]) .skribl-inline-full")
            (t.tap if s.touch else t.click)()
            s.pg.wait_for_function("() => !!document.querySelector('.skribl-inline.is-immersive')")
            s.pg.wait_for_timeout(500)
            g = s.run("""() => { const r = (e) => { const q = e.getBoundingClientRect(); return [q.left, q.top, q.right, q.bottom]; }, w = document.querySelector('.fb-who'), f = E.getBoundingClientRect(); return { paper: r(E), tab: r(T), who: r(w), ratio: f.width / f.height, screen: [innerWidth, innerHeight],
              ground: getComputedStyle(E.parentNode).backgroundColor, page: getComputedStyle(document.body).backgroundColor, own: getComputedStyle(E).backgroundColor }; }""")
            meets = not (g["who"][2] <= g["tab"][0] or g["who"][3] <= g["tab"][1] or g["who"][0] >= g["tab"][2])
            check(f"in {name}'s full screen the paper is a paper still: whole, its tabs on it and on the screen, clear of whose it is, on the page's own ground", g["tab"][1] >= 0 and 0 <= g["paper"][1] - g["tab"][3] <= 1 and g["paper"][3] <= g["screen"][1] + .5 and g["paper"][2] <= g["screen"][0] + .5
                  and near(g["ratio"], TALL[0] / TALL[1], .01) and not meets and g["ground"] == g["page"] != g["own"] and (g["paper"][2] - g["paper"][0] >= g["screen"][0] - 1 if s.touch else g["paper"][3] - g["paper"][1] > g["screen"][1] * .9), json.dumps(g))
            s.press("bloob")
            s.until("P.state().state === 'playing' && P.state().elapsedMs > 300")
            s.pg.wait_for_timeout(300)
            band = "() => { const q = document.querySelector('.player-bar'), v = (e) => { const r = e.getBoundingClientRect(), h = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!h && (e === h || e.contains(h)); }; return { play: q.querySelector('.primary').getAttribute('aria-label'), seen: v(q.querySelector('.primary')), says: q.querySelector('.rl-text').textContent.replace(/long pauses skipped.*/, '').replace(/\\s+/g, ' ').trim(), dur: q.querySelector('.player-time > span:last-child').textContent, ink: getComputedStyle(q.querySelector('.player-time > span')).color, n: q.querySelectorAll('.player-progress').length }; }"
            p = s.pg.evaluate(band)
            total = s.look()["total"]
            g["ground"] = s.run("() => getComputedStyle(E.parentNode).backgroundColor")
            check("...turned over there its own controls are the words': over them, in ink that reads on the ground it is on, and pressed they hold them", g["ground"] == g["page"] and p["play"] == "Pause" and p["seen"] and p["says"].startswith("Written in") and p["n"] == 1 and near(sum(int(v) * m for v, m in zip(p["dur"].split(":"), (60, 1))), total / 1000, 1.01)
                  and contrast(rgb(p["ink"]), rgb(g["own"] if s.touch else g["ground"])) >= 4.5, json.dumps([p, total, g["ground"]]))
            s.pg.locator(".player-bar .primary").click()
            s.pg.wait_for_timeout(150)
            held = s.look()
            r = s.pg.locator(".player-bar .player-progress").bounding_box()
            s.pg.mouse.click(r["x"] + r["width"] * .75, r["y"] + r["height"] / 2)
            s.pg.wait_for_timeout(250)
            z = s.look()
            check("...as is its bar", held["state"] == "paused" and .65 < z["ms"] / z["total"] < .85, json.dumps([held, z]))
            s.pg.locator(".player-btn.full-exit").click()
            s.pg.wait_for_function("() => !document.querySelector('.skribl-inline.is-immersive')")
            s.pg.wait_for_timeout(300)
            z = s.look()
            line = s.run("() => [W.row.hidden, !!W.row.querySelector('.rl-strip, svg, canvas'), document.querySelectorAll('.player-bar .player-progress').length, T.getBoundingClientRect().bottom - E.getBoundingClientRect().top]")
            check("...left, the post is on its words with its own line under it again", z["side"] == "bloob" and (z["says"] or "").startswith("Written in") and not line[0] and line[1] and -1 <= line[3] <= 0, json.dumps([z, line]))
            own = s.run("(at) => { P.seek(P.state().totalMs * at); const h = W.row.querySelector('.rl-head').getBoundingClientRect(), b = W.row.querySelector('.skribl-inline-scrub').getBoundingClientRect(); return (h.left + h.width / 2 - b.left) / b.width; }", .25)
            check("...which moves with them again", near(own, .25, .03), json.dumps(own))
            t = s.pg.locator(s.q + " .post-art .skribl-inline-line:not([hidden]) .skribl-inline-full")
            (t.tap if s.touch else t.click)()
            s.pg.wait_for_function("() => !!document.querySelector('.skribl-inline.is-immersive')")
            s.pg.wait_for_timeout(300)
            if s.touch:
                s.run("() => P.play()")
                s.pg.wait_for_function("() => !!document.querySelector('.chrome-asleep')", timeout=9000)
                r_ = s.pg.locator(s.q + " " + TWO + ' > [data-side="skribl"]').first.bounding_box()
                cdp = s.ctx.new_cdp_session(s.pg) if ENGINE == "chromium" else None
                if cdp:      # (a finger, and what the page is while it is down)
                    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": r_["x"] + r_["width"] / 2, "y": r_["y"] + r_["height"] / 2}]})
                    s.pg.wait_for_timeout(60)
                    lie_ = s.pg.evaluate("() => !!document.querySelector('.chrome-asleep')")
                    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
                    s.pg.wait_for_timeout(120)      # (as the paper sets out)
                    up_ = s.pg.evaluate("() => !document.querySelector('.chrome-asleep')")
                    s.pg.wait_for_function(SIDE, arg=[s.q, "skribl"])
                else:
                    s.press("skribl")
                    lie_ = up_ = True
                s.press("bloob")
                s.pg.wait_for_function("() => /^Written in/.test(document.querySelector('.player-bar .rl-text').textContent.trim())", timeout=1500)      # (the controls are its own the frame after it lands)
                check("...the tabs do not step back with the controls, so a finger's first press on one turns the paper over; the controls come back once it has, not under it", lie_ and up_, json.dumps([lie_, up_]))
                s.run("() => { P.seek(0); P.play(); }")
                s.pg.wait_for_function("() => !!document.querySelector('.chrome-asleep')", timeout=9000)
                s.tap(.5, .5)
                s.pg.wait_for_timeout(150)
                one_ = [s.look()["state"], s.pg.evaluate("() => !document.querySelector('.chrome-asleep')")]
                s.tap(.5, .5)
                s.pg.wait_for_timeout(150)
                check("...a finger's first tap on the paper there only brings them back, and the next holds the words, as on any drawing", one_ == ["playing", True] and s.look()["state"] == "paused", json.dumps([one_, s.look()["state"]]))
            check("...and gone to from the words' line it opens on them, the drawing left as it was", s.look()["side"] == "bloob" and s.pg.evaluate(band)["says"].startswith("Written in") and s.look()["drawing"] != "playing", json.dumps([s.look(), s.pg.evaluate(band)]))
            s.close()

        s = See(b, **PHONE).home(A)
        s.press("bloob")
        s.run("() => P.setRate(.25)")
        s.tap()
        s.until("P.state().state === 'playing' && !W.row.getAnimations({ subtree: true }).length && W.row.getBoundingClientRect().height > 50")
        s.run("() => W.row.querySelector('.skribl-inline-full').click()")
        s.pg.wait_for_function("() => !!document.querySelector('.skribl-inline.is-immersive')")
        s.pg.wait_for_timeout(500)
        z = s.look()
        check("from a card on Home whose drawing nobody has played, the words go on being written in full screen, and the drawing under them is left alone", z["state"] == "playing" and z["drawing"] == "idle" and not s.run("() => E._skriblInline.state().loaded"), json.dumps(z))
        m = s.run("() => { const f = E.getBoundingClientRect(); return [(f.top + f.bottom) / 2 - innerHeight / 2, f.width - innerWidth]; }")
        check("...and a wide paper is in the screen's middle, where a drawing alone would be", abs(m[0]) <= 1.5 and abs(m[1]) <= 1, json.dumps(m))
        s.close()

    @part(9)
    def _():
        B_, b_sid = post("One more.", write("Two words", {"style": "print"}))
        s = See(b, **PHONE).toob(B_)
        s.until("E._skriblInline.state().elapsedMs > 0")
        s.pg.wait_for_function("() => { const h = document.querySelector('[data-wt-hint]'); return h && !h.hidden; }")
        s.press("bloob")
        s.until("P.state().state === 'playing'")
        hint = s.pg.evaluate("() => document.querySelector('[data-wt-hint]').hidden")
        s.tap()
        s.pg.wait_for_timeout(200)
        held = s.look()
        s.tap()
        s.until("P.state().state === 'playing'")
        s.pg.wait_for_function("() => !document.querySelector('[data-wt-hint]').hidden")
        end = s.look()
        check("in BloobToob they write themselves, a tap holds them and another goes on, and once they are written it says how to go to the next, as after a drawing", hint and held["state"] == "paused" and held["drawing"] != "playing" and end["state"] != "playing", json.dumps([hint, held, end]))
        s.run("() => { P.setRate(2); P.seek(0); P.play(); }")
        s.pg.keyboard.press("ArrowDown")
        s.pg.wait_for_function("(q) => { const n = document.querySelector('.wt-slide.is-on [data-skribl-inline]'); return n && !document.querySelector(q).closest('.wt-slide').classList.contains('is-on') && n._skriblInline.state().state === 'playing'; }", arg=s.q)
        gone = s.look()
        rate = s.pg.evaluate("() => document.querySelector('.wt-slide.is-on [data-skribl-inline]')._skriblInline.rate()")
        s.pg.keyboard.press("ArrowUp")
        s.until("Math.abs(T.closest('.wt-slide').getBoundingClientRect().top) < 1 && P.state().state === 'playing'")
        z = s.look()
        check("...gone past they stop, the pace somebody chose for them goes on to the next, and come back to they are written again", gone["state"] != "playing" and rate == 2 and z["side"] == "bloob" and z["ms"] < 1500 and z["drawing"] != "playing", json.dumps([gone, rate, z]))
        s.run("() => P.setRate(4)")
        s.press("skribl")
        s.pg.wait_for_timeout(80)
        p1 = s.run("() => E._skriblInline.rate()")
        s.run("() => E._skriblInline.setRate(.5)")
        s.press("bloob")
        s.pg.wait_for_timeout(80)
        p2 = s.run("() => P.rate()")
        check("...and the pace somebody chose goes from one side of a paper to the other", [p1, p2] == [4, .5], json.dumps([p1, p2]))
        room = s.run("() => { const f = E.getBoundingClientRect(), t = T.getBoundingClientRect(), h = document.querySelector('.wt-top, .wt-head, [data-wt-chip]'); return [t.top, h ? h.getBoundingClientRect().bottom : 0, f.bottom, f.width / f.height]; }")
        check("...its tabs are clear of what stands over them", room[0] >= room[1] - .5 and near(room[3], WIDE[0] / WIDE[1], .02), json.dumps(room))
        s.close()
        S_, _x = post("Narrow.", write("Tall", {"style": "print"}, TALL), size=TALL)
        s = See(b, **PHONE).toob(S_)
        s.pg.wait_for_selector(s.q + " .db-end.is-up")
        s.pg.wait_for_timeout(350)
        g = s.run("() => { const f = E.getBoundingClientRect(); return [...E.querySelectorAll('.db-end button')].map((x) => { const r = x.getBoundingClientRect(); return [r.left - f.left, f.right - r.right, f.bottom - r.bottom, r.top - f.top]; }); }")
        check("...and a tall drawing, narrower for them, has what is said at its end whole inside it", len(g) == 2 and all(min(x) >= 4 for x in g), json.dumps(g))
        fits = "() => { const c = T.closest('.post-card').getBoundingClientRect(), f = E.getBoundingClientRect(), h = T.closest('.post-card').querySelector('.post-head').getBoundingClientRect(), k = document.querySelector('[data-wt-chip]').getBoundingClientRect(); return [T.getBoundingClientRect().top - k.bottom, h.top - f.bottom, f.width / f.height]; }"
        one = s.run(fits)
        s.pg.evaluate("(q) => { const d = document.createElement('div'); d.className = 'db-peek'; d.style.height = '44px'; document.querySelector(q).append(d); }", s.q)
        s.pg.wait_for_timeout(200)
        two = s.run(fits)
        check("...and stands whole between what is over it and whose it is, with friends' answers under its words or without", all(x[0] >= -.5 and x[1] >= 0 and near(x[2], TALL[0] / TALL[1], .01) for x in (one, two)), json.dumps([one, two]))
        s.close()

    @part(10)
    def _():
        s = See(b).home(A)
        down = {"on": True}
        s.pg.route("**/bloob.json", lambda r: r.abort() if down["on"] else r.continue_())
        s.press("bloob")
        z = s.run("() => [W.box.textContent.includes('Check your connection and try again.'), W.player, getComputedStyle(W.row).visibility === 'hidden', document.elementFromPoint(E.getBoundingClientRect().left + 40, E.getBoundingClientRect().top + 40).className]")
        down["on"] = False
        s.press("skribl")
        s.press("bloob")
        w = s.look()
        check("words that do not reach somebody say so on the paper that was turned, and the next press asks again and has them", z[0] and z[1] is None and w["words"] and w["state"] == "idle" and s.ink() > 900, json.dumps([z, w]))
        s.close()
        s = See(b).home(A)
        s.pg.evaluate("(q) => { const T = document.querySelector(q + ' [data-skribl-two]'); window.MOST = 0; new MutationObserver(() => { MOST = Math.max(MOST, T.querySelectorAll('.mode-move').length); }).observe(T, { childList: true }); }", s.q)
        s.pg.evaluate("() => { const f = window.fetch; window.fetch = function (u) { return /bloob/.test(u) ? new Promise((ok) => setTimeout(ok, 450)).then(() => f.apply(window, arguments)) : f.apply(window, arguments); }; }")
        s.press("bloob", wait=False)
        s.pg.wait_for_timeout(300)
        busy = s.run("() => T.querySelector('[data-side=bloob]').getAttribute('aria-busy')")
        s.press("skribl", wait=False)
        s.pg.wait_for_timeout(1500)
        z = s.look()
        z["busy"] = s.run("() => T.querySelector('[data-side=bloob]').getAttribute('aria-busy')")
        z["turned"] = s.pg.evaluate("() => MOST")
        s.press("bloob")
        check("...slow to come, their tab says so meanwhile; turned back to the drawing before they are here it stays there, and they are there at the next press", busy == "true" and z["busy"] is None and z["turned"] == 0 and z["side"] == "skribl" and not z["words"] and s.look()["words"], json.dumps([busy, z]))
        s.close()
        G, g_sid = post("Going.", poem)
        s = See(b).home(G)
        MIRA.post(f"/p/{G}/edit", {"payload": {**drawing(), "bloob": None}})
        s.press("bloob")
        z = s.run("() => W.box.querySelector('.bw-plain').textContent")
        n = len(s.asked)
        s.press("skribl")
        s.press("bloob")
        check("...taken off the post while its page was open, it says there is nothing there anymore, and asks again at the next press", z == "There\u2019s nothing on the back anymore." and n in (1, 2) and len(s.asked) == 2 * n, json.dumps([z, n, len(s.asked)]))      # (its old address goes on to its newest: two requests an asking)
        s.close()
        P_, p_sid = post("Plain.", bare)
        s = See(b, color_scheme="dark").home(P_)
        was = s.look()["card"]
        s.press("bloob")
        z = s.run("() => { const p = W.box.querySelector('.bw-plain'), c = getComputedStyle(p); return { text: p.textContent, ink: c.color, pre: c.whiteSpace, size: parseFloat(c.fontSize), pick: c.userSelect, player: W.player, press: W.box.querySelector('.skribl-words-play').hidden, up: E._skriblInline.up() }; }")
        s.tap()
        s.pg.wait_for_timeout(150)
        n = s.look()
        check("words whose writing was not kept are there to read in plain letters, dark on the paper and as they were typed, with nothing to play", z["text"] == POEM and contrast(rgb(z["ink"]), (246, 242, 234)) >= 7 and z["pre"] == "pre-wrap" and z["size"] >= 14 and z["player"] is None and z["press"] and z["up"] is None
              and n["drawing"] == "idle" and n["card"] == was and n["url"] == "/", json.dumps([z, n]))
        s.close()
        s = See(b).page(P_)
        was = s.run("() => T.closest('.post-art').getBoundingClientRect().height")
        s.press("bloob")
        z = s.run("() => [getComputedStyle(W.row).visibility, W.row.getBoundingClientRect().height, T.closest('.post-art').getBoundingClientRect().height]")
        check("...and on its own page the room its bar would have stays, with nothing in it, so nothing under it moves", z[0] == "hidden" and near(z[2], was, 1.5), json.dumps([was, z]))
        s.close()
        hold = lambda x: x.pg.route("**/lib/twosides.js*", lambda r: r.abort())  # noqa: E731
        s = See(b, before=hold)
        s.pg.goto(BASE + "/p/" + A)
        s.pg.wait_for_function("() => { const p = document.querySelector('.post-page [data-skribl-inline]')._skriblInline; return p && p.state().elapsedMs > 0; }")
        s.pg.wait_for_timeout(400)
        z = s.pg.evaluate("() => { const t = document.querySelector('.post-page [data-skribl-two]'); return [t.hidden, getComputedStyle(t).display, document.querySelector('.post-page [data-skribl-inline]')._skriblInline.state().loaded]; }")
        check("...and where the file that turns the paper does not come there are no tabs to press for nothing, and the drawing plays as ever", z == [True, "none", True], json.dumps(z))
        s.close()

    @part(11)
    def _():
        s = See(b, reduced_motion="reduce").page(A)
        s.pg.evaluate("(q) => { " + AT + " window.M = 0; new MutationObserver((l) => l.forEach((m) => m.addedNodes.forEach((n) => { if (n.className === 'mode-move') M++; }))).observe(T, { childList: true }); }", s.q)
        s.press("bloob")
        z = s.look()
        s.press("skribl")
        s.tap()
        s.until("E._skriblInline.state().state === 'playing'")
        s.press("bloob")
        s.pg.wait_for_timeout(200)
        z2 = s.look()
        t2 = See(b, reduced_motion="reduce").page(A)
        t2.tap()
        t2.until("E._skriblInline.state().state === 'playing'")
        t2.press("bloob")
        t2.pg.wait_for_timeout(250)
        z3 = t2.look()
        t2.close()
        check("...even where the drawing was played there by hand: only a press writes them out", z3["state"] == "idle" and z2["state"] == "idle", json.dumps([z2, z3]))
        check("where no motion is wanted the paper is simply on its other side, and they are there whole", s.pg.evaluate("() => M") == 0 and z["state"] == "idle" and z["words"] and s.ink() > 900, json.dumps(z))
        s.close()
        # A WRAPPED ONE SHOWS ITS PAPER FIRST: the box as it is while it is wrapped, before the file that would show the tabs has come.
        gate = threading.Event()
        s = See(b, before=lambda x: x.pg.route("**/lib/twosides.js*", lambda r: (x.wrap(), r.continue_())) if hasattr(x, "wrap") else None)
        gate.set()
        s.pg.goto(BASE + "/?feed=everyone")
        s.q = f'.post-card[data-post="{A}"]'
        s.ready()
        z = s.pg.evaluate("""async (q) => { const t = document.querySelector(q + ' [data-skribl-two]'), e = t.nextElementSibling, c = t.cloneNode(true), f = e.cloneNode(true), l = e.nextElementSibling.cloneNode(true); c.hidden = true; c._two = null; f.classList.add('is-wrapped'); f.style.top = '';
          const host = document.createElement('div'); host.className = 'post-art'; host.append(c, f, l); document.querySelector(q).append(host); SkriblTwoSides.card(f, e._skriblInline, c, l); const was = c.hidden; f.classList.remove('is-wrapped'); await new Promise((ok) => setTimeout(ok, 60)); const now = c.hidden; host.remove(); return [was, now]; }""", s.q)
        check("a drawing wrapped in paper has no tabs until it is opened, and has them then", z == [True, False], json.dumps(z))
        s.close()
        s = See(b).home(A)
        g = lambda: s.run("() => { const r = T.getBoundingClientRect(), f = E.getBoundingClientRect(); return [getComputedStyle(T).getPropertyValue('--tab-line'), +(f.top - r.bottom).toFixed(2), +((r.left + r.right - f.left - f.right) / 2).toFixed(2), getComputedStyle(E).boxShadow]; }")  # noqa: E731
        one = g()
        s.pg.evaluate("() => document.documentElement.setAttribute('data-theme', 'dark')")
        s.pg.wait_for_timeout(400)
        two = g()
        s.pg.set_viewport_size({"width": 700, "height": 860})
        s.pg.wait_for_function("() => innerWidth === 700")
        s.pg.wait_for_timeout(300)
        three = g()
        # ...and a width that is the page's own doing, no window's: the words still lie on their ink.
        s.press("bloob")
        s.run("() => { T.closest('.post-art').style.width = '61%'; }")
        s.pg.wait_for_timeout(250)
        four = g()
        lie = s.run("() => [...W.box.querySelectorAll('.skribl-words-line')].map((e, i) => { const L = W.laid.lines[i], k = W.view.firstElementChild.clientWidth / W.laid.page[0]; return L.wide ? Math.abs(e.getBoundingClientRect().width - L.wide * k) : 0; })")
        check("...and where the page itself gives the drawing another width, the tabs are in its middle and each line on its ink", 0 <= four[1] <= 1.05 and abs(four[2]) <= 1 and max(lie) < 2, json.dumps([four, lie]))
        check("the page's other light, or another width: the tabs are on their paper still, and wear its line", one[0] != two[0] and two[0].strip() in two[3] and all(0 <= x[1] <= 1.05 and abs(x[2]) <= 1 for x in (one, two, three)), json.dumps([one, two, three]))
        s.close()

    @part(14)
    def _():
        w, h = WIDE
        pages = [{"strokes": [{"x": w * (.2 + .012 * i), "y": h * (.2 + .1 * n), "t": i * 12, "p": .6, "color": "#7c5cff", "size": 6, "start": not i} for i in range(50)], "strokeGroups": [50], "baseSnapshot": None, "background": {"color": "#f6f2ea"}, "photo": None, "music": None} for n in range(8)]
        a = MIRA.post("/posts", {"words": "Eight pages.", "payload": {"version": 2, "schemaVersion": 2, "playbackMode": "flip", "fps": 2, "frames": pages, "canvasSize": {"cssWidth": w, "cssHeight": h}, "bloob": {**poem, "for": "all"}}})
        assert a and a.get("bloob") == "all", a
        F_ = a["post"]
        f_sid = OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (F_,)).fetchone()[0]
        s = See(b).page(F_)
        s.until("E._skriblInline.state().kind === 'flip' && E._skriblInline.state().state === 'playing' && E._skriblInline.state().elapsedMs > 700")
        one = s.look()
        s.press("bloob")
        s.until("P.state().state === 'playing' && P.state().elapsedMs > 600")
        two = s.look()
        s.press("skribl")
        s.pg.wait_for_timeout(200)
        thr = s.look()
        check("a Flip's words write themselves on its post, its pages waiting on the one they were at; turned back they go on from it, and the line is each side's own", one["says"].startswith("8 pages") and two["says"].startswith("Written in") and two["drawing"] == "paused" and 700 < two["dms"] < 2400
              and thr["drawing"] == "playing" and two["dms"] <= thr["dms"] < two["dms"] + 900 and thr["says"].startswith("8 pages"), json.dumps([one, two, thr]))
        s.close()
        s = See(b, **PHONE).home(F_)
        s.press("bloob")
        home = [s.look()["words"], s.look()["state"], s.ink() > 700]
        s.close()
        s = See(b, **PHONE).toob(F_)
        s.press("bloob")
        s.until("P.state().state === 'playing'")
        s.close()
        s = See(b)
        s.pg.goto(BASE + "/s/" + f_sid)
        s.pg.wait_for_function("() => { const t = document.querySelector('[data-skribl-two]'); return t && t._two && !t.hidden; }")
        s.q = "body"
        say = "() => [...document.querySelectorAll('.rl-text')].filter((e) => e.getClientRects().length).map((e) => e.textContent.replace(/\\s+/g, ' ').trim().slice(0, 12))"
        far = "() => parseFloat(document.getElementById('playerProgressFill').style.width)"
        s.pg.click("#playerPlayBtn")
        s.pg.wait_for_timeout(1200)
        lk = [s.pg.evaluate(say)]
        s.press("bloob")
        s.until("P.state().state === 'playing' && P.state().elapsedMs > 300")
        at = s.pg.evaluate(far)
        lk.append(s.pg.evaluate(say))
        s.press("skribl")
        s.pg.wait_for_timeout(300)
        lk += [s.pg.evaluate(say), at, s.pg.evaluate(far), s.pg.evaluate("() => document.getElementById('playerPlayBtn').getAttribute('aria-label')")]
        check("...as they do on Home, in BloobToob and on the page its link opens", home == [True, "idle", True] and lk[0] == lk[2] != lk[1] and lk[1][0].startswith("Written") and 5 < lk[3] <= lk[4] and lk[5] == "Pause", json.dumps([home, lk]))
        s.close()

    @part(12)
    def _():
        M, m_sid = post("Somebody's own.", poem, "me")
        page = lambda who, sid: Asks(who).c.get(f"/s/{sid}", base_url=BASE)  # noqa: E731
        t = {n: [page(w, x).get_data(as_text=True).count("data-skribl-two=") for x in (a_sid, m_sid, n_sid)] for n, w in (("mira", mira), ("juno", juno), ("nobody", None))}
        plain = page(None, n_sid).get_data(as_text=True)
        check("a drawing's link opens with the two tabs for whoever may read what is on its back, and for nobody else; a page that is one person's is kept by nobody",
              t == {"mira": [1, 1, 0], "juno": [1, 0, 0], "nobody": [1, 0, 0]} and page(mira, m_sid).headers.get("Cache-Control") == "private, no-store" and page(None, a_sid).status_code == 200, json.dumps(t))
        check("...and a drawing with none has the page it always had: no tab, no file, no room", not [w for w in ("papertabs", "twosides", "linksides", "has-two", "mode-pair", "is-words") if w in plain], str(len(plain)))
        LINK = """() => { const T = document.querySelector('[data-skribl-two]'), W = T && T._two && T._two.words(), P = W && W.player, id = (n) => document.getElementById('player' + n), v = (e) => e.getClientRects().length > 0, r = (e) => { const q = e.getBoundingClientRect(); return [q.left, q.top, q.right, q.bottom].map((x) => +x.toFixed(1)); };
          return { side: T && T._two && T._two.side(), tab: T && r(T), paper: r(document.querySelector('.canvas-wrap')), box: W && v(W.box) ? r(W.box) : null, words: P && { state: P.state().state, ms: Math.round(P.state().elapsedMs), total: Math.round(P.state().totalMs), loop: P.looping() },
            play: id('PlayBtn').getAttribute('aria-label'), loop: id('LoopBtn').getAttribute('aria-pressed'), off: [id('PlayBtn'), id('RestartBtn'), id('LoopBtn')].map((b) => b.disabled), bars: [...document.querySelectorAll('.player-progress')].filter(v).map((e) => e.id || 'words'),
            says: [...document.querySelectorAll('.rl-text')].filter(v).map((e) => e.textContent.replace(/long pauses.*/, '').replace(/\\s+/g, ' ').trim()), times: [...document.querySelectorAll('.player-time')].filter(v).map((e) => [...e.children].map((x) => x.textContent)), tall: document.documentElement.scrollHeight - innerHeight }; }"""

        def link(sid, before=None, **kw):
            s = See(b, who=None, before=before, **kw)
            s.pg.goto(f"{BASE}/s/{sid}")
            s.pg.wait_for_function("() => document.body.classList.contains('player-ready')")
            s.q = "body"
            return s
        tops, laid = [], []
        for sid in (a_sid, n_sid):
            for kw in (PHONE, DESK):
                s = link(sid, **kw)
                s.pg.wait_for_timeout(300)
                z = s.pg.evaluate(LINK)
                laid.append(s.pg.evaluate("() => { const r = (q) => document.querySelector(q).getBoundingClientRect(), a = r('#playerProgress'), b = r('.player-time'), c = r('#playerLine'), d = r('.player-controls'); return [a.width, b.top - a.top, c.top - a.top, d.top - a.top].map((v) => +v.toFixed(1)); }"))
                home = s.pg.evaluate("() => { const h = document.querySelector('.player-home'); return h ? h.getBoundingClientRect().bottom : 0; }")
                tops.append([z["paper"][1], z["tall"], z["tab"] and round(z["paper"][1] - z["tab"][3], 1), z["tab"] and round(sum(z["tab"][::2]) - sum(z["paper"][::2]), 1), z["tab"] and round(z["tab"][1] - home, 1)])
                s.close()
        check("...the tabs stand on the paper's edge in its middle, in room of their own over it, and the page is no taller than its screen", all(x[0] - y[0] >= 10 for x, y in zip(tops[:2], tops[2:])) and all(x[1] <= 0 for x in tops) and all(x[2] == 0 and abs(x[3]) <= 1 for x in tops[:2]) and tops[0][4] >= 0, json.dumps(tops))
        check("...what is under the paper stands as it does on any drawing's page", laid[:2] == laid[2:], json.dumps(laid))
        # Nothing between a tab and its paper, and the paper's own line round it, whichever side is up.
        off = {}
        for scheme in ("light", "dark"):
            for k in (1, 2):
                s = link(a_sid, color_scheme=scheme, **{**DESK, "device_scale_factor": k})
                s.pg.wait_for_function("() => { const t = document.querySelector('[data-skribl-two]'); return t._two && !t.getAnimations().length && document.querySelector('.canvas-wrap').classList.contains('light-bg') && !document.querySelector('.canvas-wrap').getAnimations().length && !document.querySelector('.player-poster'); }")
                s.pg.wait_for_timeout(60)
                edge = []
                for side in ("skribl", "bloob"):
                    if side == "bloob":
                        s.press("bloob")
                        s.pg.wait_for_timeout(150)
                    r = s.pg.evaluate("() => { const f = document.querySelector('.canvas-wrap').getBoundingClientRect(); return [f.left, f.top, f.height, [...document.querySelectorAll('[data-skribl-two] > .mode-side')].map((c) => { const q = c.getBoundingClientRect(); return [q.left + q.width / 2 - 20, c.classList.contains('on')]; })]; }")
                    im = s.shot()
                    for x, on in r[3]:
                        col = [im.getpixel((int(x * k), round(r[1] * k) + d)) for d in range(int(-4 * k), int(4 * k))]
                        bad_ = [c for c in col if (sum(abs(c[j] - col[-1][j]) for j in range(3)) > 14 if on else sum(c) < min(sum(col[0]), sum(col[-1])) - 150)]
                        if bad_:
                            off[f"{scheme} {k} {side} {'on' if on else 'off'}"] = bad_[:3]
                    edge.append(im.getpixel((round(r[0] * k), round((r[1] + r[2] / 2) * k))))
                if sum(abs(p - q) for p, q in zip(*edge)) > 12:
                    off[f"{scheme} {k} edge"] = edge
                s.close()
        check("...with nothing between a tab and its paper, and the paper's own line round it whichever side is up", not off, json.dumps(off))
        s = link(a_sid)
        s.pg.wait_for_function("() => document.querySelector('[data-skribl-two]')._two")
        s.press("bloob")
        z = s.pg.evaluate(LINK)
        check("pressed before anybody has played it, the words are there whole, and what is under the paper is theirs: one bar, one line, their own time, nothing to hold",
              z["words"]["state"] == "idle" and z["bars"] == ["words"] and len(z["says"]) == 1 and z["says"][0].startswith("Written in") and z["play"] == "Play" and z["times"][0][0] == "0:00" and z["times"][0][1] != "0:00" and z["box"] == z["paper"] and s.ink() > 700, json.dumps(z))
        s.pg.click("#playerPlayBtn")
        s.until("P.state().elapsedMs > 600")
        a = s.pg.evaluate(LINK)
        a["icon"] = s.pg.evaluate("() => document.querySelectorAll('#playerPlayBtn rect').length")
        a["pen"] = s.run("() => { const n = W.box.querySelector('.skribl-inline-nib'), c = getComputedStyle(n), r = n.getBoundingClientRect(), f = document.querySelector('.canvas-wrap').getBoundingClientRect(); return [c.position, +c.opacity > 0, r.width > 3, r.left > f.left && r.right < f.right && r.top > f.top && r.bottom < f.bottom]; }")
        s.pg.click("#playerPlayBtn")
        s.pg.wait_for_timeout(200)
        h = s.pg.evaluate(LINK)
        a["held"] = s.pg.evaluate("() => document.querySelectorAll('#playerPlayBtn rect').length")
        s.pg.click("#playerRestartBtn")
        s.pg.wait_for_timeout(200)
        g = s.pg.evaluate(LINK)
        s.pg.click("#playerLoopBtn")
        s.pg.wait_for_timeout(80)
        lp = s.pg.evaluate(LINK)
        check("...the page's own Play writes them, the pen's dot at the line, and holds them, Restart begins them again, and Loop is theirs", a["pen"] == ["absolute", True, True, True] and [a["icon"], a["held"]] == [2, 0] and a["play"] == "Pause" and a["words"]["state"] == "playing" and h["play"] == "Play" and h["words"]["state"] == "paused" and g["words"]["state"] == "playing" and g["words"]["ms"] < h["words"]["ms"] and lp["words"]["loop"] and lp["loop"] == "true", json.dumps([a, h, g, lp]))
        r = s.pg.locator(".two-line .player-progress:visible").bounding_box()
        s.pg.mouse.click(r["x"] + r["width"] * .5, r["y"] + r["height"] / 2)
        s.pg.wait_for_timeout(200)
        c = s.pg.evaluate(LINK)
        s.press("skribl")
        s.pg.wait_for_timeout(120)
        d = s.pg.evaluate(LINK)
        check("...as is the bar; and turned back every one of them is the drawing's again, as it was", .4 < c["words"]["ms"] / c["words"]["total"] < .62 and d["bars"] == ["playerProgress"] and d["says"][0].startswith("Drawn in") and d["loop"] == "false" and d["play"] == "Play" and d["box"] is None and d["off"] == [False] * 3, json.dumps([c, d]))
        s.close()
        s = link(a_sid)
        s.pg.wait_for_function("() => document.querySelector('[data-skribl-two]')._two")
        far = "() => parseFloat(document.getElementById('playerProgressFill').style.width)"
        s.pg.click("#playerPlayBtn")
        s.pg.wait_for_timeout(250)
        one = s.pg.evaluate(LINK)
        s.press("bloob")
        f1 = s.pg.evaluate(far)
        s.pg.wait_for_timeout(300)
        two, f2 = s.pg.evaluate(LINK), s.pg.evaluate(far)
        s.press("skribl")
        s.pg.wait_for_timeout(200)
        thr = s.pg.evaluate(LINK)
        check("turned over while the drawing plays, it is held and the words write themselves; turned back it goes on", one["play"] == "Pause" and two["side"] == "bloob" and two["words"]["state"] == "playing" and f1 == f2 and 0 < f1 < 95 and thr["side"] == "skribl" and (thr["play"] == "Pause" or s.pg.evaluate(far) > f2), json.dumps([one, two, thr, f1, f2]))
        s.close()
        Q, q_sid = post("With a song.", poem, song=True)
        s = link(q_sid)
        s.pg.wait_for_function("() => document.querySelector('[data-skribl-two]')._two")
        quiet = "() => document.getElementById('playerMuteBtn').getClientRects().length > 0"
        m = [s.pg.evaluate(quiet)]
        for side in ("bloob", "skribl"):
            s.press(side)
            m.append(s.pg.evaluate(quiet))
        check("...a drawing's song has its button, and its words, which have none, have not", m == [True, False, True], json.dumps(m))
        s.close()
        for name, kw in (("a phone", PHONE), ("a desk", DESK)):
            s = link(a_sid, **kw)
            s.pg.wait_for_function("() => document.querySelector('[data-skribl-two]')._two")
            s.press("bloob")
            s.pg.click("#playerPlayBtn")
            s.pg.click("#playerFullBtn")
            s.pg.wait_for_timeout(700)
            z = s.pg.evaluate(LINK)
            w, h_ = z["paper"][2], z["paper"][3]
            hit = s.pg.evaluate("() => { const r = document.getElementById('playerFullExit').getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!e && !!e.closest('#playerFullExit') && !e.closest('[inert]'); }")
            im, k_, mid_ = s.shot(), kw["device_scale_factor"], (z["box"][1] + z["box"][3]) / 2
            line_ = [im.getpixel((int(z["box"][0] * k_) + d, int(mid_ * k_))) for d in (1, 12)]
            s.pg.click("#playerFullExit")
            s.pg.wait_for_timeout(600)
            y = s.pg.evaluate(LINK)
            check(f"in {name}'s full screen the words are as big as the screen lets the drawing be, being written still, the controls theirs, and the way out is not under them; left, the tabs are on the paper", z["words"]["state"] == "playing" and z["play"] == "Pause" and hit
                  and near((z["box"][2] - z["box"][0]) / (z["box"][3] - z["box"][1]), WIDE[0] / WIDE[1], .02) and (near(z["box"][2] - z["box"][0], w, 1.5) or near(z["box"][3] - z["box"][1], h_, 1.5)) and y["side"] == "bloob" and y["box"] == y["paper"] and y["tab"][3] == y["paper"][1], json.dumps([z, y, hit]))
            check(f"...with no line down its side in {name}'s, as a drawing has none there", sum(abs(p - q) for p, q in zip(*line_)) <= 6, json.dumps(line_))
            s.close()
        # Wrapped in paper: the page says so of a post that is, and is told so here of one that is not, since what is asked then is when the tabs come.
        wrap_, wrap_sid = post("Wrapped.", poem)
        with app.app_context():
            from skribl.models import SkriblPost, SkriblPostPaper
            db.session.add(SkriblPostPaper(post_id=db.session.query(SkriblPost.id).filter_by(public_id=wrap_sid).scalar(), picture="data:image/png;base64,iVBORw0KGgo="))
            db.session.commit()
        says = [" data-wrapped" in page(None, x).get_data(as_text=True) for x in (wrap_sid, a_sid)]
        check("the page of a drawing wrapped in paper says so to what stands its tabs", says == [True, False], json.dumps(says))
        def wrapped(x):
            def go(route):
                r = route.fetch()
                route.fulfill(response=r, body=r.text().replace(" data-files=", " data-wrapped data-files=", 1))
            x.pg.route(f"**/s/{a_sid}", go)
        s = link(a_sid, before=wrapped)
        s.pg.wait_for_timeout(300)
        was = s.pg.evaluate("() => document.querySelector('[data-skribl-two]').hidden")
        s.pg.click("#playerPlayBtn")
        s.pg.wait_for_timeout(300)
        check("one wrapped in paper has its tabs once it is opened", was is True and s.pg.evaluate("() => document.querySelector('[data-skribl-two]').hidden") is False, json.dumps(was))
        s.close()
        # The files its words are played with do not come: it says so, and the next press has them.
        down = {"on": True}
        s = link(a_sid, before=lambda x: x.pg.route("**/lib/bloobwatch.js*", lambda r: r.abort() if down["on"] else r.continue_()))
        s.pg.wait_for_function("() => document.querySelector('[data-skribl-two]')._two")
        s.press("bloob")
        z = [s.pg.evaluate(LINK), s.run("() => W.box.textContent.includes('Check your connection')")]
        down["on"] = False
        s.press("skribl")
        z.append(s.pg.evaluate(LINK)["off"])
        s.press("bloob")
        y = s.pg.evaluate(LINK)
        check("...and where what plays them does not come it says so on the paper, with nothing to press for nothing, and the next press asks again", z[1] and z[0]["off"] == [True] * 3 and z[2] == [False] * 3 and y["words"] and y["off"] == [False] * 3 and y["says"][0].startswith("Written in"), json.dumps([z, y]))
        s.close()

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
