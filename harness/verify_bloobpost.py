#!/usr/bin/env python3
"""A drawing's own words, its Bloob, from a post's own editors to the post (FUTURE.md 6az, step 3 c; _skribl_bloob_keep.html, lib/postsheet.js ITS BLOOB,
lib/papertabs.js, lib/bloobwatch.js on, lib/composehost.js, social/static/compose.js has).

On the site itself, in a browser, people signed in, its switch for it on (social/compose.py takes_bloobs). What the server does with the words is
verify_postbloob.py's; the typing is verify_bloob.py's; the Pad's own two sides and Flip's are verify_padbloob.py's and verify_flipbloob.py's.

  1. where the paper has its back inside a post, and where it has not: Make's Pad and Flip, a saved draft, the other editor from the menu; not a
     draw-back, a comment, a letter, a face; and nowhere at all with the switch off.
  2. the Post sheet's choice: there when there are words, "Goes with it" first, kept with the piece once it is made.
  3. read over: the picture's own two tabs, the glide, the ink, the long ones, a tall paper, and files that do not come.
  4. posted, as art and in a post with words of its own, for everybody and just for its maker; and nothing let go of here until the answer says it is kept.
  5. from the Pad's own page, and released from the Studio.
  6. a post changed after: its words open again as they were, are changed, taken out, or left alone.
  7. Your hand, from a post: over the editor, and back to the words.
  8. a phone's keyboard, which a frame is told nothing of.
  9. put away and come back to: a piece of only words, over a post, is there again.
 10. all of it in Flip.
 11. no page error, and nothing the page's own policy refused.
 12. between two things: asked for twice, slow, changed meanwhile, closed on its way, and a page's words that never came.
 13. Make's own line for them, while the post is being written: that they go with it, or are just for its maker; its Change, at the very choice; none where
     there are no words; and in an edit.

BLOOBPOST_ONLY=<n>[,<m>] runs those parts (calibration).
"""
import contextlib
import io
import hashlib
import hmac
import json
import os
import pathlib
import re
import sys
import tempfile
import threading
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "harness")]

from assertions import make_check  # noqa: E402
import browsing  # noqa: E402
import waits  # noqa: E402
import owndb  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence that a drawing's words go in its post.")
    raise SystemExit(77)

OWN = owndb.fresh(os.path.join(tempfile.mkdtemp(prefix="skribl-bloobpost-"), "words.db"))
os.environ.update({"DATABASE_URL": OWN.url, "SECRET_KEY": "harness-bloobpost-suite", "SKRIBL_CSRF_PROTECT": "1", "SKRIBL_RATE_MAX_POSTS": "1000000",
                   "SKRIBL_RATE_MAX_ATTEMPTS": "1000000", "SKRIBL_SOCIAL_HOME_HOSTS": "localhost", "BLOOBY_LOCK": "0"})
for _k in ("SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_SOCIAL_BLOOBS"):
    os.environ.pop(_k, None)

from flask import request  # noqa: E402
from werkzeug.serving import make_server  # noqa: E402
from app import app, db  # noqa: E402
import skribl  # noqa: E402
import skribl.bloobs as bloobs  # noqa: E402
import skribl.drafts as drafts  # noqa: E402
import nameless  # noqa: E402
import social.security as security  # noqa: E402
from social.models import Follow, Person, new_person_id, utcnow  # noqa: E402

for _bucket in list(security.LIMITS):
    security.LIMITS[_bucket] = (10 ** 9, security.LIMITS[_bucket][1])
with app.app_context():
    db.create_all()
ANSWERS = []


@app.after_request
def _heard(resp):
    """What the site answered a post, kept here: a page that goes on to the post takes the browser's own copy of it with it.
    KEPT ONCE IT HAS GONE OUT. This hears an answer before the site's own commit does (the last to ask to hear is the first that does), so a row that
    looked at once found no post there yet: a red on one lane of Dec 28, made to happen here by a commit held up for a second."""
    if request.method == "POST" and re.search(r"/posts$|/p/[^/]+/edit$", request.path):
        said = resp.get_json(silent=True)
        resp.call_on_close(lambda: ANSWERS.append(said))
    return resp


SRV = make_server("127.0.0.1", 0, app, threaded=True)
threading.Thread(target=SRV.serve_forever, daemon=True).start()
BASE = f"http://localhost:{SRV.server_port}"
import logging  # noqa: E402
logging.getLogger("werkzeug").setLevel(logging.ERROR)


def switch(on):
    app.config["SKRIBL_SOCIAL_BLOOBS"] = "1" if on else "0"


ONLY = set(filter(None, os.environ.get("BLOOBPOST_ONLY", "").split(",")))
results = []
check = make_check(results, with_detail=True)
ERRS = []


def part(n, tabs=False):
    """Run what follows, if it is asked for. What stops it is a red row of its own, and the others go on. `tabs`: on a site that names nobody, whose Post
    sheet has the paper's two tabs on its picture where this one's has the name of whoever is posting (verify_ways.py, verify_nameplace.py)."""
    def run(f):
        if ONLY and str(n) not in ONLY:
            return
        print(f"\n{n}")
        switch(True)
        try:
            with nameless.host() if tabs else contextlib.nullcontext():
                f()
        except Exception as e:  # noqa: BLE001 -- said as a row
            import traceback
            at = [f"{x.lineno}: {x.line}" for x in traceback.extract_tb(e.__traceback__) if x.filename == __file__]      # (its own line, never the driver's)
            check(f"part {n} came to its end", False, f"{at[-1] if at else ''} | {str(e)[:400]}")
    return run


def person(handle, name, **kw):
    with app.app_context():
        p = Person(public_id=new_person_id(), handle=handle, handle_key=handle, display_name=name, user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow(), **kw)
        db.session.add(p)
        db.session.commit()
        return p.id, p.public_id


mira, juno, ada = (person(*x) for x in (("mira", "Mira"), ("juno", "Juno"), ("ada", "Ada")))
with app.app_context():
    db.session.add_all([Follow(follower_id=mira[0], followed_id=juno[0]), Follow(follower_id=juno[0], followed_id=mira[0])])      # (friends)
    db.session.commit()


def cookie(who):
    with app.test_request_context("/"):
        return security.site().serializer.dumps({"s": "words-" + who[1][-12:], "p": who[1], "g": 1})


DESK = dict(viewport={"width": 1280, "height": 860}, device_scale_factor=1)
PHONE = dict(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True)
QUIET = "try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}"
WATCH = "document.addEventListener('securitypolicyviolation', (e) => (window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));"
POEM = "Nobody asked the heron.\nShe came with the river"
LONG = "\n".join(f"Line {i} of a song that goes on" for i in range(1, 41))
TURNED = "(to) => !!window.SkriblSides && SkriblSides.side() === to && !SkriblSides.moving()"


class See:
    """Somebody on the site, in a browser of their own, and the editor open over its page."""
    def __init__(self, b, who=mira, before=None, ctx=None, **kw):
        self.ctx = ctx or b.new_context(**(kw or DESK))
        self.ctx.set_default_timeout(15000)
        self.ctx.set_default_navigation_timeout(60000)
        if ctx is None:
            self.ctx.add_init_script(QUIET + WATCH)
            if who:
                self.ctx.add_cookies([{"name": security.COOKIE, "value": cookie(who), "url": BASE}])
        self.pg = self.ctx.new_page()
        self.pg.on("pageerror", lambda e: ERRS.append(f"{e} @ {self.pg.url}"[:300]))
        self.pg.on("console", lambda m: ERRS.append(f"console: {m.text[:200]} @ {self.pg.url}") if m.type == "error" and "Failed to load resource" not in m.text else None)
        if before:
            before(self)
        self.fr = None

    def go(self, path="/"):
        self.pg.goto(BASE + path)
        self.pg.wait_for_function("() => !!window.SocialComposer")
        return self

    def frame(self, box):
        """The editor over the page, once it is up."""
        self.pg.wait_for_selector(f"#{box}.is-open.is-ready", timeout=40000)
        self.fr = self.pg.query_selector(f"#{box} .facepad-frame").content_frame()
        self.fr.wait_for_function(waits.EDITOR_UP)
        return self.fr

    def make(self, kind="pad", path=None):
        """Make, and Draw or Flip in it."""
        if path or not self.pg.url.startswith(BASE):
            self.go(path or "/explore")
        self.pg.evaluate("() => { if (!SocialComposer.isOpen()) SocialComposer.open(null); }")
        self.pg.click(f'[data-compose-open="{kind}"]')
        return self.frame("composeFlip" if kind == "flip" else "composePad")

    def line(self, x=.3, y=.4, done=True):
        r = self.fr.query_selector(".canvas-wrap, .flip-wrap").bounding_box()
        m = self.pg.mouse
        m.move(r["x"] + r["width"] * x, r["y"] + r["height"] * y)
        m.down()
        for i in range(12):
            m.move(r["x"] + r["width"] * (x + .02 * i), r["y"] + r["height"] * (y + .01 * (i % 4)))
        m.up()
        if done and self.fr.query_selector("#recordBtn"):
            self.fr.click("#recordBtn")

    def turn(self, to="bloob"):
        self.fr.click(f'#sidePill [data-side="{to}"]')
        self.fr.wait_for_function(TURNED, arg=to)

    def write(self, text=POEM, back=True):
        """Words typed on the back, and the paper turned to the drawing again."""
        self.turn()
        self.fr.evaluate("() => { SkriblSides.words.start(); SkriblSides.words.field.select(); }")      # (in place of what is there)
        self.pg.keyboard.insert_text(text)
        self.fr.wait_for_function("(t) => (bloob.kept() || {}).text === t", arg=text)
        if back:
            self.turn("skribl")

    def sheet(self):
        """The Post sheet, up and still."""
        self.fr.evaluate("() => document.getElementById('postBtn').click()")
        self.fr.wait_for_selector("#postOverlay.open")
        self.pg.wait_for_timeout(420)

    def choose(self, who):
        browsing.post_row(self.fr, "words")
        self.fr.click(f'#postItsBloobSeg [data-who="{who}"]')

    def words(self):
        return self.fr.evaluate("() => { const b = bloob.kept(); return b && b.text; }")

    def posted(self, press):
        """Press what posts; the request's body, and its answer."""
        n = len(ANSWERS)
        with self.pg.expect_request(lambda r: re.search(r"/posts$|/p/[^/]+/edit$", r.url) and r.method == "POST") as got:
            press()
        for _ in range(200):
            if len(ANSWERS) > n:
                break
            self.pg.wait_for_timeout(50)
        return json.loads(got.value.post_data), ANSWERS[-1]

    def ask(self, path):
        return self.pg.evaluate("async (p) => { const r = await fetch(p, { credentials: 'same-origin' }); return [r.status, await r.json().catch(() => null)]; }", path)

    def close(self):
        try:
            ERRS.extend("refused: " + v for v in self.pg.evaluate("() => window.__csp || []"))
        except Exception:  # noqa: BLE001 -- a page on its way somewhere
            pass
        self.ctx.close()


def sid_of(pid):
    row = pid and OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (pid,)).fetchone()
    return row[0] if row else None


def rows(sid):
    """The words kept with a drawing, and whom they are for. (An answer goes out a moment before what it did is written down: none are asked for again, for a second.)"""
    for _ in range(20):
        got = [tuple(r) for r in OWN.connect().execute("select b.text, b.who from skribl_post_bloobs b join skribl_posts p on p.id = b.post_id where p.public_id = ?", (sid,)).fetchall()]
        if got:
            break
        time.sleep(.05)
    return got


class Asks:
    """The same questions with no browser."""
    def __init__(self, who=None):
        self.c = app.test_client()
        if who:
            sid = "words-" + who[1][-12:]
            with app.test_request_context("/"):
                self.h = {security.CSRF_HEADER: security._b64(hmac.new(security.site().key, ("csrf|" + sid).encode(), hashlib.sha256).digest())}
            self.c.set_cookie(security.COOKIE, cookie(who), domain="localhost")

    def words(self, sid):
        r = self.c.get(f"/s/{sid}/bloob.json", base_url=BASE)
        return r.status_code, r.get_json(silent=True)

    def post(self, body):
        return self.c.post("/posts", json=body, headers=self.h, base_url=BASE).get_json()


def pad(**more):
    return {"frames": [{"strokes": [{"x": 40, "y": 40, "t": 0, "p": 0.5, "start": True}, {"x": 90, "y": 80, "t": 140, "p": 0.5}], "strokeGroups": [2], "background": {"color": "#f6f2ea"}}],
            "canvasSize": {"cssWidth": 300, "cssHeight": 200}, "playbackMode": "replay", "version": 2, "schemaVersion": 2, **more}


LOOK = {"style": "print", "size": 0.06, "weight": 4, "speed": 8, "ink": None, "align": "center", "his": {"line": None, "edge": None}, "rim": {"line": None, "edge": None}}
TABS = """() => { const t = document.getElementById('sidePill') || document.getElementById('modeTab'); return { two: t.id === 'sidePill', words: [...t.querySelectorAll('.sp-side')].map((x) => x.textContent.trim()),
  goes: bloob.goes, keeps: !!document.getElementById('postItsBloob'), at: location.search }; }"""


def contrast(a, b):
    def lum(c):
        v = [x / 255 for x in c]
        v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
        return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)


rgb = lambda s: [float(v) for v in re.findall(r"[\d.]+", s or "")[:3]]  # noqa: E731

with sync_playwright() as pw:
    b = getattr(pw, os.environ.get("BLOOBPOST_ENGINE", "chromium")).launch()

    @part(1)
    def _():
        app.config.pop("SKRIBL_SOCIAL_BLOOBS", None)      # (as the site is, nobody having said anything of it)
        s = See(b)
        fr = s.make()
        t = fr.evaluate(TABS)
        check("Make's Pad has the paper's two sides, from its first frame, and what is written there goes in the post", t["two"] and t["words"] == ["Pad", "Bloob"] and t["goes"] and t["keeps"] and "bloob=1" in t["at"], json.dumps(t))
        over = fr.evaluate("() => document.getElementById('flipBtn').getAttribute('href')")
        with s.pg.expect_event("framenavigated"):
            fr.evaluate("(u) => { location.href = u; }", over)
        fr = s.frame("composePad")
        t = fr.evaluate(TABS)
        check("...and the other editor, gone to from its menu inside the same post, and the way back", t["two"] and t["words"] == ["Flip", "Bloob"] and t["goes"] and "bloob=1" in t["at"]
              and "bloob=1" in fr.evaluate("() => document.getElementById('padBtn').getAttribute('href')"), json.dumps([over, t]))
        s.close()
        # What a splash brings ahead of the Pad is what this Pad asks for.
        with app.test_client() as c:
            page = c.get("/skribl-pad?compose=1&bloob=1", base_url=BASE).get_data(as_text=True)
            files = c.get("/skribl-pad/files?compose=1&bloob=1", base_url=BASE).get_data(as_text=True).split("\n")
        asked = See(b).go("/explore")
        named = asked.pg.evaluate("() => document.getElementById('composePad').getAttribute('data-files')")
        check("...what the page brings ahead of the Pad (its splash, a press on Make) is asked for as this Pad will ask", "bloob=1" in named and "compose=1" in named and all(f in page for f in files) and any("papertabs.js" in f for f in files), json.dumps([named, len(files)]))
        # A saved draft opened in a post, with the words it has.
        with app.app_context():
            did = drafts.save_draft(mira[1], pad(bloob={"v": 1, "at": 1798000000000, "text": POEM, "look": LOOK, "for": "me"}), kind="pad", title="The river")["id"]
            db.session.commit()
        asked.pg.evaluate("(id) => SocialComposer.draft({ id, kind: 'pad' })", did)
        fr = asked.frame("composePad")
        fr.wait_for_function("(t) => (bloob.kept() || {}).text === t", arg=POEM)
        t = fr.evaluate(TABS)
        check("...a saved draft opened in a post has both its sides, its words on theirs, and who they were for", t["two"] and t["goes"] and fr.evaluate("() => bloob.who()") == "me", json.dumps(t))
        asked.close()
        # WHERE IT HAS NOT. Each is the one tab it was, and nothing in it speaks of words.
        their = Asks(juno).post({"words": "", "art": True, "title": "Juno's", "payload": pad(), "key": "a" * 32})["post"]
        s = See(b).go(f"/p/{their}")
        s.pg.evaluate("(id) => SocialComposer.drawBack({ id, first: 'Juno' })", their)
        fr = s.frame("composePad")
        fr.wait_for_function("() => !!(window.SkriblDrawBack && SkriblDrawBack.state())")
        t = fr.evaluate(TABS)
        one = {"a draw-back": t}
        # ...and the same frame, back to a post of one's own, has its two again.
        s.pg.evaluate("() => { document.querySelector('#composePad .facepad-scrim').click(); }")
        s.pg.wait_for_function("() => !document.querySelector('#composePad.is-open')")
        s.pg.evaluate("() => SocialComposer.editor({ kind: 'pad' })")
        fr = s.frame("composePad")
        t2 = fr.evaluate(TABS)
        s.close()
        for what, q in (("a comment", "?compose=1&lines=1&into=comment&bloob=1"), ("a letter, or anything whose host says nothing of them", "?compose=1"), ("a face", "?compose=1&face=1&bloob=1"),
                        ("a wrapping paper", "?compose=1&paper=1&bloob=1"), ("a gift's tune", "?compose=1&tune=1&bloob=1")):
            c = b.new_context(**DESK)
            g = c.new_page()
            g.goto(BASE + "/skribl-pad" + q)
            g.wait_for_function(waits.EDITOR_UP)
            one[what] = g.evaluate(TABS)
            c.close()
        check("...a draw-back, a comment, a letter, a face, a wrapping paper and a tune have the one tab, and take none, even where they are asked to", all(not v["two"] and not v["goes"] and not v["keeps"] for v in one.values()) and "bloob" not in one["a draw-back"]["at"], json.dumps(one))
        check("...and Make's own Pad after a draw-back in the same frame has its two again", t2["two"] and t2["goes"], json.dumps(t2))
        switch(False)
        s = See(b).go("/explore")
        fr = s.make()
        off = fr.evaluate(TABS)
        # HOW IT WORKS says it as it is, on each page: in a post, on the Pad's own page, and where posts take none.
        HOW = r"""async () => { await skriblLoadHelp(); const p = [...document.querySelectorAll('#helpDrawer .help-pill')].find((x) => x.textContent.trim() === 'Bloob'), d = p && p.parentNode.querySelector('.help-desc').textContent;
          return d && [/Goes with it/.test(d) && /Just for me/.test(d), /doesn\u2019t carry them yet/.test(d), /in your drafts/.test(d)]; }"""
        how = [fr.evaluate(HOW)]
        switch(True)
        for path in ("/skribl-pad", "/flip"):
            s.pg.goto(BASE + path)
            s.pg.wait_for_function(waits.EDITOR_UP)
            how.append(s.pg.main_frame.evaluate(HOW))
        for kind in ("pad", "flip"):
            t_ = See(b)
            how.append(t_.make(kind).evaluate(HOW))
            t_.close()
        # A site that does not tell Skribl who is asking: nobody could read theirs again, so nobody is offered to leave any.
        skribl_bp, told = app.blueprints["skribl"], app.blueprints["skribl"].skribl_current_user_id
        skribl_bp.skribl_current_user_id = lambda: None
        t_ = See(b)
        untold = t_.make().evaluate(TABS)
        t_.close()
        skribl_bp.skribl_current_user_id = told
        check("...nor where Skribl is not told who is asking, since words just for their maker could be read by nobody there", not untold["two"] and not untold["goes"], json.dumps(untold))
        switch(False)
        s.pg.goto(BASE + "/skribl-pad")
        s.pg.wait_for_function(waits.EDITOR_UP)
        how.append(s.pg.main_frame.evaluate(HOW))
        check("How it works says what a post here does with them, in a post and on the editors' own pages, and nothing where there are none", how == [None, [True, False, True], [True, False, True], [True, False, False], [True, False, False], [False, True, True]], json.dumps(how))
        s.pg.goto(BASE + "/skribl-pad")
        s.fr = s.pg.main_frame
        s.fr.wait_for_function(waits.EDITOR_UP)
        s.line()
        s.write()
        s.sheet()
        said = s.fr.evaluate("() => { const p = document.getElementById('postBloob'); return [!!p && !p.hidden, p && p.textContent.trim(), !!document.getElementById('postTabs')]; }")
        made = s.fr.evaluate("async () => { let n = 0; const f = SkriblSides.writing; SkriblSides.writing = () => { n++; return f(); }; await bloob.ready(); return n; }")
        body, a = s.posted(lambda: s.fr.click("#postSubmitBtn"))
        check("...where nothing of how they are written is worked out for nobody", made == 0, json.dumps(made))
        check("...and with the switch off there is no second tab in a post, the Pad's own sheet says its words stay, and none are sent", not off["two"] and not off["goes"] and said[0] and said[1].startswith("Your Bloob stays with you") and not said[2]
              and "bloob" not in body["payload"] and a["ok"], json.dumps([off, said, list(body["payload"])]))
        s.close()

    @part(2)
    def _():
        ROW = """() => { const q = (s) => document.querySelector(s), r = q('#postItsBloob'), box = (e) => e.getBoundingClientRect(), ti = q('#postTitleInput').closest('.post-field');
          return { there: !r.hidden && box(r).height > 0, on: [...document.querySelectorAll('#postItsBloobSeg button')].map((x) => [x.textContent.trim(), x.getAttribute('aria-pressed')]), says: q('#postItsBloobHint').textContent.trim(), who: bloob.who(),
            after: box(r).top >= box(ti).bottom - .5, before: q('#postChoices').firstElementChild.id === 'postChoice-words' && !q('#postRoom-words').hidden, named: !!q('#postName') && !q('#postName').hidden, tall: box(q('#postItsBloobSeg')).height }; }"""
        s = See(b)
        fr = s.make()
        s.line()
        s.sheet()
        none = fr.evaluate(ROW)
        check("a drawing with nothing on its back is asked nothing about it, and its picture has no name on it", not none["there"] and not none["named"], json.dumps(none))
        fr.evaluate("() => SkriblPostSheet.current.close()")
        s.pg.wait_for_timeout(420)
        s.write()
        s.sheet()
        r = fr.evaluate(ROW)
        check("with words it is: under the title, the first of the sheet's buttons and its row up, “Goes with it” chosen, what that means under it, a finger's height; and their name is on its picture",
              r["there"] and r["after"] and r["before"] and r["on"] == [["Goes with it", "true"], ["Just for me", "false"]] and r["says"] == "Anyone who can see the drawing can read it." and r["who"] == "all" and r["named"] and r["tall"] >= 44, json.dumps(r))
        s.choose("me")
        s.pg.wait_for_timeout(450)
        r = fr.evaluate(ROW)
        ink = fr.evaluate("""() => { const ground = (e) => { for (; e; e = e.parentElement) { const c = getComputedStyle(e).backgroundColor; if (!/, 0\\)$|transparent/.test(c)) return c; } return 'rgb(255, 255, 255)'; };
          return ['#postItsBloobLabel', '#postItsBloobLabel .post-field-optional', '#postItsBloobHint'].map((q) => { const e = document.querySelector(q); return [getComputedStyle(e).color, ground(e)]; }); }""")
        check("...and “Just for me” is a press away, says what it means, and reads", r["on"] == [["Goes with it", "false"], ["Just for me", "true"]] and r["says"] == "Only you can read it. Nobody else is told it’s there." and r["who"] == "me"
              and min(contrast(rgb(a), rgb(g)) for a, g in ink) >= 4.5, json.dumps([r, ink]))
        # Kept with the piece: put away unposted, the page gone, come back to; and in the Studio.
        fr.wait_for_function("() => (JSON.parse(Object.entries(localStorage).filter(([k]) => k.startsWith('skribl_kept:')).map(([, v]) => v)[0] || '{}').at || 0) > 0")
        s.pg.wait_for_timeout(1500)
        s.pg.reload()
        fr = s.make()
        fr.wait_for_function("(t) => (bloob.kept() || {}).text === t", arg=POEM)
        s.sheet()
        r = fr.evaluate(ROW)
        check("...and it is kept with the piece: the page gone and the drawing opened again, it is still just for them", r["who"] == "me" and r["on"][1][1] == "true", json.dumps(r))
        s.close()
        s = See(b)
        s.pg.goto(BASE + "/skribl-pad")
        s.fr = s.pg.main_frame
        s.fr.wait_for_function(waits.EDITOR_UP)
        s.line()
        s.write()
        s.sheet()
        with s.pg.expect_response(lambda q: "/api/drafts" in q.url and q.request.method in ("POST", "PUT") and '"for":"me"' in (q.request.post_data or "")) as got:
            s.choose("me")
        check("...on the Pad's own page it goes to the Studio with the piece as it is chosen, so no other device of theirs has it for everybody", got.value.ok, got.value.request.post_data[-200:])
        # What is typed after keeps the choice.
        s.fr.evaluate("() => SkriblPostSheet.current.close()")
        s.pg.wait_for_timeout(420)
        s.write("Something else", back=False)
        check("...and words changed after are still for whom they were", s.fr.evaluate("() => [bloob.who(), bloob.kept().for, bloob.kept().text]") == ["me", "me", "Something else"], json.dumps(s.fr.evaluate("() => bloob.kept()")))
        s.close()

    @part(3, tabs=True)
    def _():
        SEEN = """() => { const q = (s) => document.querySelector(s), box = q('.post-words'), t = q('#postTabs'), p = q('#postPreview').getBoundingClientRect(), r = t.getBoundingClientRect(), v = box.querySelector('.bw-view');
          let ink = 0; box.querySelectorAll('canvas').forEach((c) => { const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; for (let i = 3; i < d.length; i += 4) if (d[i] > 40) ink++; });
          return { up: t.querySelector('.on').textContent.trim(), pressed: [...t.querySelectorAll('.mode-side')].map((x) => x.getAttribute('aria-pressed')), words: !box.hidden, ink, said: (box.querySelector('.bw-said, .bw-plain') || box).textContent, art: getComputedStyle(q('#postPreviewImg')).visibility,
            foot: r.bottom - p.top, mid: (r.left + r.right) / 2 - (p.left + p.right) / 2, room: (p.width - r.width) / 2, over: v ? v.scrollHeight - v.clientHeight : null, moving: !!t.querySelector('.mode-move'), wide: p.width, tall: p.height }; }"""
        DOWN = "() => !document.querySelector('.post-words').hidden && !document.querySelector('#postTabs .mode-move')"
        s = See(b)
        fr = s.make()
        s.line()
        s.write()
        s.sheet()
        a = fr.evaluate(SEEN)
        fill = fr.evaluate("() => [getComputedStyle(document.querySelector('#postTabs .on .ms-join')).fill, getComputedStyle(document.getElementById('postPreview')).backgroundColor]")
        check("the sheet's picture has the paper's own two tabs, standing on its edge in its middle, the drawing's up and in the paper's colour", a["up"] == "Skribl" and a["pressed"] == ["true", "false"] and not a["words"] and a["art"] == "visible" and -1.6 <= a["foot"] <= 0 and abs(a["mid"]) <= .6 and rgb(fill[0]) == rgb(fill[1]), json.dumps([a, fill]))
        # Whether it is under way is asked two frames after it began, in a page that reads nothing meanwhile.
        way = fr.evaluate("""() => new Promise((ok) => { document.querySelector('#postTabs [data-side="bloob"]').click(); const look = () => { const m = document.querySelector('#postTabs .mode-move'); if (!m) return requestAnimationFrame(look);
          let n = 0; const read = () => { const on = document.getElementById('postSheet').getAnimations({ subtree: true }).filter((x) => x.effect && x.effect.getTiming().duration === 480), going = on.length > 0 && on.every((x) => x.playState === 'running' && x.currentTime > 0);
            if (!going && n++ < 12 && document.querySelector('#postTabs .mode-move')) return requestAnimationFrame(read); ok([on.length, going, new Set(on.map((x) => Math.round(x.startTime))).size, n, document.getElementById('postSheet').getAnimations({ subtree: true }).map((x) => [x.playState, x.currentTime, x.effect && x.effect.getTiming().duration])]); }; requestAnimationFrame(() => requestAnimationFrame(read)); }; look(); })""")
        fr.wait_for_function(DOWN)
        c = fr.evaluate(SEEN)
        check("...pressed, the words come the way the paper turns in the editor (its own tab, both sides, one motion), and are there: written, the drawing put aside, and said to whoever hears them", way[0] >= 6 and way[1:3] == [True, 1] and c["over"] == 0 and c["up"] == "Bloob" and c["pressed"] == ["false", "true"] and c["words"]
              and c["ink"] > 400 and c["art"] == "hidden" and c["said"] == POEM, json.dumps([way, c]))
        # THE INK IS WHAT A POST WILL SHOW, and it is the editor's own: the two laid over one another at one size.
        diff = fr.evaluate("""async () => { await bloob.ready(); const as = bloob.written(), W = 600, H = Math.round(W * as.page[1] / as.page[0]), of = (draw) => { const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d'); draw(x); return x.getImageData(0, 0, W, H).data; };
          const one = of((x) => { x.scale(W / as.page[0], W / as.page[0]); SkriblBloobWatch.paint(x, SkriblBloobWatch.lay(as), 0, Infinity); }), two = of((x) => { x.scale(W / as.page[0], W / as.page[0]); SkriblSides.words.picture(x); });
          let ink = 0, off = 0; for (let i = 3; i < one.length; i += 4) { if (two[i] > 60) ink++; if (Math.abs(one[i] - two[i]) > 90) off++; } return [ink, off]; }""")
        check("...and it is the editor's own ink, painted from what the post is handed", diff[0] > 1200 and diff[1] <= diff[0] * .02, json.dumps(diff))
        fr.evaluate("() => { const q = (s) => document.querySelector('#postTabs [data-side=\"' + s + '\"]').click(); q('skribl'); setTimeout(() => q('bloob'), 60); setTimeout(() => q('skribl'), 120); }")
        fr.wait_for_function("() => document.querySelector('.post-words').hidden && !document.querySelector('#postTabs .mode-move') && document.querySelector('#postTabs .on').textContent.trim() === 'Skribl'")
        s.pg.wait_for_timeout(700)
        d = fr.evaluate(SEEN)
        check("...pressed three times in a tenth of a second it ends on the last one asked for", d["up"] == "Skribl" and not d["words"] and d["art"] == "visible", json.dumps(d))
        fr.click('#postTabs [data-side="bloob"]')
        fr.wait_for_function(DOWN)
        fr.evaluate("() => SkriblPostSheet.current.close()")
        s.pg.wait_for_timeout(450)
        s.sheet()
        d = fr.evaluate(SEEN)
        check("...and the sheet opened again is on the drawing", d["up"] == "Skribl" and not d["words"] and d["art"] == "visible", json.dumps(d))
        # A song: more than the paper holds is under its foot.
        fr.evaluate("() => SkriblPostSheet.current.close()")
        s.pg.wait_for_timeout(420)
        fr.evaluate("(t) => { const b = Object.assign({}, bloob.kept(), { text: t }); bloob.typed(b); return SkriblSides.put(b); }", LONG)
        s.sheet()
        fr.click('#postTabs [data-side="bloob"]')
        fr.wait_for_function(DOWN)
        d = fr.evaluate(SEEN)
        LAST = "() => { const v = document.querySelector('.bw-view'); v.scrollTop = v.scrollHeight; return new Promise((ok) => setTimeout(() => { const n = [...v.querySelectorAll('canvas')].sort((a, b) => parseFloat(b.style.top) - parseFloat(a.style.top)); let ink = 0; n.slice(0, 2).forEach((c) => { const x = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; for (let i = 3; i < x.length; i += 4) if (x[i] > 40) ink++; }); ok([ink, n.length]); }, 200)); }"
        end = fr.evaluate(LAST)
        check("...a song is all there, the rest of it under the paper's foot to scroll to, in no more canvases than can be seen", d["over"] > 300 and d["said"] == LONG and end[0] > 200 and end[1] <= 5, json.dumps([d["over"], end]))
        s.close()
        # A TALL PAPER, a phone's own: as wide as its two tabs, and its words as tall as words can be read.
        s = See(b, **PHONE)
        fr = s.make()
        s.line()
        s.write()
        s.sheet()
        d = fr.evaluate(SEEN)
        shape = fr.evaluate("() => { const l = getCanvasLogicalSize(); return l.width / l.height; }")
        fr.click('#postTabs [data-side="bloob"]')
        fr.wait_for_function(DOWN)
        e = fr.evaluate(SEEN)
        cap = fr.evaluate("() => { const as = bloob.written(); return as.cap * document.querySelector('.bw-view').clientWidth / as.page[0]; }")
        where = fr.evaluate("() => { const r = document.getElementById('postItsBloob').getBoundingClientRect(), f = document.getElementById('postFoot').getBoundingClientRect(); return [r.bottom, f.top]; }")
        check("...on a phone, whose paper is tall, the picture is as wide as its two tabs with a round corner each side, its words are 9px tall or more, and who they are for is in view over Post", shape < .7 and d["room"] >= 10 and e["ink"] > 400 and cap >= 9 and where[0] <= where[1], json.dumps([shape, d["room"], d["wide"], d["tall"], cap, where]))
        s.close()
        # NO MOTION WANTED, and the words' files that do not come.
        s = See(b, **dict(DESK, reduced_motion="reduce"))
        fr = s.make()
        s.line()
        s.write()
        s.sheet()
        q = fr.evaluate("async () => { await bloob.ready(); document.querySelector('#postTabs [data-side=\"bloob\"]').click(); await new Promise((ok) => setTimeout(ok, 60)); return [document.getElementById('postSheet').getAnimations({ subtree: true }).filter((x) => x.effect && x.effect.getTiming().duration === 480).length, !document.querySelector('.post-words').hidden]; }")
        check("...where no motion is wanted it is simply the other side", q == [0, True], json.dumps(q))
        s.close()
        with app.app_context():
            did = drafts.save_draft(mira[1], pad(bloob={"v": 1, "at": 1798000000000, "text": POEM, "look": LOOK}), kind="pad", title="No signal")["id"]
            db.session.commit()
        s = See(b, before=lambda z: z.ctx.route(re.compile(r"/lib/bloobwatch\.js"), lambda r: r.abort()))
        s.go("/explore").pg.evaluate("(id) => SocialComposer.draft({ id, kind: 'pad' })", did)
        fr = s.frame("composePad")
        fr.wait_for_function("(t) => (bloob.kept() || {}).text === t", arg=POEM)
        s.sheet()
        fr.click('#postTabs [data-side="bloob"]')
        fr.wait_for_function(DOWN)
        w = fr.evaluate("() => { const e = document.querySelector('.post-words'); return [e.textContent, getComputedStyle(e).color, getComputedStyle(document.getElementById('postPreview')).backgroundColor]; }")
        check("...and where the file that lays them out to be watched does not, the same", w[0].strip() == POEM and contrast(rgb(w[1]), rgb(w[2])) >= 7, json.dumps(w))
        s.ctx.close()
        s = See(b, before=lambda z: z.ctx.route(re.compile(r"/lib/bloob\.js"), lambda r: r.abort()))
        s.go("/explore").pg.evaluate("(id) => SocialComposer.draft({ id, kind: 'pad' })", did)
        fr = s.frame("composePad")
        fr.wait_for_function("(t) => (bloob.kept() || {}).text === t", arg=POEM)
        s.sheet()
        fr.click('#postTabs [data-side="bloob"]')
        fr.wait_for_function(DOWN)
        d = fr.evaluate(SEEN)
        s.choose("me")
        body, a = s.posted(lambda: fr.click("#postSubmitBtn"))
        sid = sid_of(a.get("post"))
        check("...and where the words' files do not come they are there to read in plain letters, are asked about, and are posted all the same", d["said"].strip() == POEM and d["ink"] == 0 and body["payload"]["bloob"]["text"] == POEM and "as" not in body["payload"]["bloob"] and rows(sid) == [(POEM, "me")], json.dumps([d, a, rows(sid), sorted(body["payload"]["bloob"])]))
        s.ctx.close()      # (its two missing files were said on the page, as they should be)
        ERRS[:] = [e for e in ERRS if "bloob" not in e and "did not come" not in e]

    KEPT = "() => Object.keys(localStorage).filter((k) => k.startsWith('skribl_kept:'))"

    @part(4)
    def _():
        FRIEND, STRANGER, NOBODY, MIRA = Asks(juno), Asks(ada), Asks(), Asks(mira)
        for who in ("all", "me"):
            s = See(b)
            fr = s.make()
            s.line()
            s.write()
            s.sheet()
            fr.fill("#postTitleInput", "The heron")
            if who == "me":
                s.choose("me")
            # (Kept a moment after the last change of it, and a busy machine's moment is longer: waited for by name.)
            s.pg.wait_for_function("() => Object.keys(localStorage).some((k) => k.startsWith('skribl_kept:'))")
            keep = s.pg.evaluate(KEPT)
            body, a = s.posted(lambda: fr.click("#postSubmitBtn"))
            sid = sid_of(a.get("post"))
            s.pg.wait_for_url("**/p/*")
            w = MIRA.words(sid)
            drawing = MIRA.c.get(f"/api/skribls/{sid}", base_url=BASE).get_data(as_text=True)
            check(f"art posted from the sheet has its words ({who}), as they were written: their text, their look and every letter; its maker is told so, reads them, and has the choice they made", body["art"] and body["payload"]["bloob"]["for"] == who and body["payload"]["bloob"]["text"] == POEM
                  and a["ok"] and a["bloob"] == who and rows(sid) == [(POEM, who)] and w[0] == 200 and w[1]["for"] == who and w[1]["text"] == POEM and len(w[1]["as"]["lines"]) == 2 and w[1]["look"]["style"], json.dumps([a, w])[:500])
            got = [x.words(sid)[0] for x in (FRIEND, STRANGER, NOBODY)]
            check("...anybody who sees the drawing can read them, and they are nowhere in the drawing itself" if who == "all" else "...just for its maker, a friend, a stranger and somebody signed out are told there are none, and they are nowhere in the drawing",
                  got == ([200] * 3 if who == "all" else [404] * 3) and "heron.\\nShe" not in drawing and "bloob" not in drawing, json.dumps([got, drawing[:120]]))
            check("...and once the post has them, nothing of the drawing is kept here for that door", keep and s.pg.evaluate(KEPT) == [], json.dumps([keep, s.pg.evaluate(KEPT)]))
            s.close()
        # In a post with words of its own, by way of Make: Add to a post, a line written, Post.
        s = See(b)
        fr = s.make()
        s.line()
        s.write()
        s.sheet()
        fr.click('#postAs [data-as="post"]')
        s.choose("me")
        fr.click("#postSubmitBtn")
        s.pg.wait_for_function("() => !document.querySelector('#composePad.is-open') && !!SocialComposer.attached()")
        # Opened again from Make, what comes back is the drawing with its words, and still just for them.
        s.pg.wait_for_timeout(450)
        s.pg.click("[data-compose-edit]")
        s.pg.wait_for_selector("#composePad.is-open.is-ready")
        fr.wait_for_function("(t) => (bloob.kept() || {}).text === t", arg=POEM)
        again = fr.evaluate("""() => [bloob.who(), bloob.kept().as === undefined, document.querySelector('#sidePill [aria-pressed="true"]').textContent.trim()]""")
        s.sheet()
        fr.click('#postAs [data-as="post"]')
        fr.click("#postSubmitBtn")
        s.pg.wait_for_function("() => !document.querySelector('#composePad.is-open')")
        s.pg.wait_for_timeout(450)
        s.pg.fill("#composeWords", "Down at the river")
        body, a = s.posted(lambda: s.pg.click("[data-compose-post]"))
        sid = sid_of(a["post"])
        check("in a post with words of its own too, by way of Make, opened again on the way with its words on their side", again == ["me", True, "Pad"] and body["words"] == "Down at the river" and body["payload"]["bloob"]["for"] == "me" and a["bloob"] == "me" and rows(sid) == [(POEM, "me")] and FRIEND.words(sid)[0] == 404, json.dumps([again, a]))
        s.close()
        # AN ANSWER THAT DOES NOT SAY THEY ARE KEPT: what this device has of it stays, whole, by each of the two ways.
        for way in ("art", "post"):
            s = See(b)
            fr = s.make()
            s.line()
            s.write()
            s.sheet()
            real = bloobs.bloobs_ready
            bloobs.bloobs_ready = lambda: False
            try:
                if way == "art":
                    body, a = s.posted(lambda: fr.click("#postSubmitBtn"))
                else:
                    fr.click('#postAs [data-as="post"]')
                    fr.click("#postSubmitBtn")
                    s.pg.wait_for_function("() => !!SocialComposer.attached()")
                    s.pg.wait_for_timeout(450)
                    body, a = s.posted(lambda: s.pg.click("[data-compose-post]"))
            finally:
                bloobs.bloobs_ready = real
            s.pg.wait_for_url("**/p/*")
            left = s.pg.evaluate(KEPT)
            s.go("/explore")
            fr = s.make() if way == "art" else None
            if way == "art":
                fr.wait_for_function("(t) => (bloob.kept() || {}).text === t", arg=POEM)
            have = s.words() if way == "art" else s.pg.evaluate("() => SocialComposer.attached()")
            check(f"where an answer does not say they are kept ({way}), what is kept here stays: the words are not lost to a post that could not take them", a["ok"] and "bloob" not in a and len(left) == 1 and (have == POEM if way == "art" else have), json.dumps([a, left, have]))
            s.close()

    @part(5)
    def _():
        SLOT = "() => { const d = JSON.parse(localStorage.getItem('skribl_autosave_v1') || 'null'); return [d && d.bloob ? d.bloob.text : d && 'a drawing', sessionStorage.getItem('let go')]; }"

        def own(s, path="/skribl-pad"):
            s.pg.goto(BASE + path)
            s.fr = s.pg.main_frame
            s.fr.wait_for_function(waits.EDITOR_UP)
        for kept in (True, False):
            s = See(b)
            own(s)
            t = s.fr.evaluate(TABS)
            s.line()
            s.write()
            s.sheet()
            s.choose("me")
            s.fr.evaluate("() => { const go = clearAutosave; clearAutosave = function () { sessionStorage.setItem('let go', '1'); go(); }; }")
            real = bloobs.bloobs_ready
            if not kept:
                bloobs.bloobs_ready = lambda: False
            try:
                body, a = s.posted(lambda: s.fr.click("#postSubmitBtn"))
            finally:
                bloobs.bloobs_ready = real
            s.pg.wait_for_url("**/p/*")
            sid, left = sid_of(a["post"]), s.pg.evaluate(SLOT)
            # (A page keeps what is on it as it goes, a drawing just posted and its words alike: a step back finds it.)
            if kept:
                check("on the Pad's own page the same: the choice on its sheet, the words in the post it makes, and this page then lets its copy go as it does a drawing with none", t["goes"] and a["bloob"] == "me" and rows(sid) == [(POEM, "me")] and left == [POEM, "1"], json.dumps([t, a, left]))
            else:
                check("...and where the answer does not say it has them, the copy with them is never let go of", "bloob" not in a and rows(sid) == [] and left == [POEM, None], json.dumps([a, left]))
            s.close()
        # RELEASED FROM THE STUDIO: the piece goes with its post only if the post has its words.
        for kept in (True, False):
            with app.app_context():
                did = drafts.save_draft(mira[1], pad(bloob={"v": 1, "at": 1798000000000, "text": POEM, "look": LOOK}), kind="pad", title="To release")["id"]
                db.session.commit()
            s = See(b)
            own(s, f"/skribl-pad?draft={did}&release=1")
            s.fr.wait_for_selector("#postOverlay.open")
            s.pg.wait_for_timeout(500)
            real = bloobs.bloobs_ready
            if not kept:
                bloobs.bloobs_ready = lambda: False
            try:
                body, a = s.posted(lambda: s.fr.click("#postSubmitBtn"))
            finally:
                bloobs.bloobs_ready = real
            with app.app_context():
                still = any(d["id"] == did for d in skribl.list_drafts(mira[1]))
            if kept:
                w_ = body["payload"]["bloob"].get("as") or {}
                check("...as they are written, though nobody turned the paper over here", [len(x["put"]) > 9 for x in w_.get("lines", [])] == [True, True] and w_["page"] == [300, 200], json.dumps([w_.get("page"), [x["at"] for x in w_.get("lines", [])]]))
            check("a piece released from the Studio goes, its words with it" if kept else "...and one whose words the post could not take stays in the Studio, with them", body.get("draft") == did and a["ok"] and still is not kept and (rows(sid_of(a["post"])) == [(POEM, "all")]) is kept, json.dumps([body.get("draft"), did, a, still]))
            s.close()

        # ...and where posts take none at all, one with words is not even said to be released.
        switch(False)
        with app.app_context():
            did = drafts.save_draft(mira[1], pad(bloob={"v": 1, "at": 1798000000000, "text": POEM, "look": LOOK}), kind="pad", title="To stay")["id"]
            db.session.commit()
        s = See(b)
        own(s, f"/skribl-pad?draft={did}&release=1")
        s.fr.wait_for_selector("#postOverlay.open")
        s.pg.wait_for_timeout(500)
        body, a = s.posted(lambda: s.fr.click("#postSubmitBtn"))
        with app.app_context():
            still = any(d["id"] == did for d in skribl.list_drafts(mira[1]))
        check("...nor one where no post takes any: it is in the Studio still, with its words", not body.get("draft") and "bloob" not in body["payload"] and a["ok"] and still, json.dumps([body.get("draft"), a, still]))
        s.close()

    @part(6)
    def _():
        MIRA, FRIEND = Asks(mira), Asks(juno)

        def post(who="all", art=False, text=POEM):
            a = MIRA.post({"words": "" if art else "By the river", "key": os.urandom(16).hex(), "payload": pad(bloob={"v": 1, "text": text, "look": LOOK, "for": who}), **({"art": True, "title": "Heron"} if art else {})})
            assert "post" in a, a
            return a["post"]

        def edit(s, pid):
            s.go(f"/p/{pid}").pg.evaluate("async (id) => { const r = await fetch('/p/' + id + '/edit', { credentials: 'same-origin' }); SocialComposer.edit(await r.json(), null); }", pid)
        # A post with words: Edit drawing brings the drawing back with what is on its back.
        pid = post("me")
        s = See(b)
        edit(s, pid)
        s.pg.wait_for_selector("[data-compose-edit]:visible")
        s.pg.click("[data-compose-edit]")
        fr = s.frame("composePad")
        fr.wait_for_function("(t) => (bloob.kept() || {}).text === t", arg=POEM)
        s.turn()
        look = fr.evaluate("() => { const l = SkriblSides.words.look(); return [l.style, l.align, l.size, SkriblSides.words.field.value, bloob.who()]; }")
        fr.evaluate("() => SkriblSides.words.start()")
        s.pg.keyboard.insert_text(" again")
        s.turn("skribl")
        s.sheet()
        r = fr.evaluate("() => [...document.querySelectorAll('#postItsBloobSeg button')].map((x) => x.getAttribute('aria-pressed'))")
        fr.click("#postSubmitBtn")
        s.pg.wait_for_function("() => !document.querySelector('#composePad.is-open')")
        s.pg.wait_for_timeout(450)
        body, a = s.posted(lambda: s.pg.click("[data-compose-post]"))
        sid = sid_of(pid)
        check("a post changed after: its drawing opens with its words on their side, as they looked and for whom they were; changed, the post has the new ones", look == ["print", "center", .06, POEM, "me"] and r == ["false", "true"] and a["ok"] and a["bloob"] == "me" and rows(sid) == [(POEM + " again", "me")]
              and FRIEND.words(sid)[0] == 404, json.dumps([look, r, a, rows(sid)]))
        s.close()
        # The words of the post alone changed: nothing is said of the drawing's, and they stay.
        pid = post()
        s = See(b)
        edit(s, pid)
        s.pg.wait_for_selector("[data-compose-edit]:visible")
        s.pg.fill("#composeWords", "By the river, twice")
        body, a = s.posted(lambda: s.pg.click("[data-compose-post]"))
        check("...where only the post's own words are changed, the drawing's are left alone", "payload" not in body and a["ok"] and rows(sid_of(pid)) == [(POEM, "all")], json.dumps([body, rows(sid_of(pid))]))
        s.close()
        # Art, saved where it is: its words taken out are taken out.
        pid = post(art=True)
        s = See(b)
        edit(s, pid)
        fr = s.frame("composePad")
        fr.wait_for_function("(t) => (bloob.kept() || {}).text === t", arg=POEM)
        s.turn()
        fr.evaluate("() => { const f = SkriblSides.words.field; SkriblSides.words.start(); f.select(); }")
        s.pg.keyboard.press("Delete")
        fr.wait_for_function("() => !bloob.kept()")
        s.turn("skribl")
        s.sheet()
        hid = fr.evaluate("() => document.getElementById('postItsBloob').hidden")
        body, a = s.posted(lambda: fr.click("#postSubmitBtn"))
        check("...and art whose words are taken out in its editor has none after, and says none", hid and body["payload"]["bloob"] is None and a["ok"] and "bloob" not in a and rows(sid_of(pid)) == [], json.dumps([hid, body["payload"].get("bloob", "nothing said"), a]))
        s.close()
        # Post again: a copy, with its words.
        pid = post("me")
        s = See(b)
        s.go(f"/p/{pid}").pg.evaluate("(id) => SocialComposer.again({ url: '/p/' + id + '/again' })", pid)
        s.pg.wait_for_function("() => !!SocialComposer.attached()")
        body, a = s.posted(lambda: s.pg.click("[data-compose-post]"))
        check("...and posted again, the copy has them, still just for its maker", a["post"] != pid and body["payload"]["bloob"]["for"] == "me" and rows(sid_of(a["post"])) == [(POEM, "me")] and rows(sid_of(pid)) == [(POEM, "me")], json.dumps(a))
        s.close()

        # HOW THEY WERE WRITTEN GOES BACK WITH THEM, where this page could not write them itself: the words' files do not come, and only the drawing is changed.
        s = See(b)
        fr = s.make()
        s.line()
        s.write()
        kept = fr.evaluate("async () => { await bloob.ready(); return bloob.into({}).bloob; }")
        s.close()
        pid = MIRA.post({"words": "", "key": os.urandom(16).hex(), "payload": pad(bloob=kept), "art": True, "title": "Heron"})["post"]
        s = See(b, before=lambda z: z.ctx.route(re.compile(r"/lib/bloob(side)?\.js"), lambda r: r.abort()))
        edit(s, pid)
        fr = s.frame("composePad")
        fr.wait_for_function("(t) => (bloob.kept() || {}).text === t", arg=POEM)
        here = fr.evaluate("() => 'as' in bloob.kept()")
        s.line(done=False)
        s.sheet()
        body, a = s.posted(lambda: fr.click("#postSubmitBtn"))
        got = MIRA.words(sid_of(pid))[1]
        check("...changed where the words' files never came, the post has them as they were written, and this device was never told how", here is False and a["ok"] and kept["as"]["lines"] and body["payload"]["bloob"]["as"] == kept["as"] and got["as"] == kept["as"] and got["text"] == POEM, json.dumps([here, a, list(body["payload"]["bloob"])]))
        s.ctx.close()
        ERRS[:] = [e for e in ERRS if "bloob" not in e and "did not come" not in e]

    @part(7)
    def _():
        for kind in ("pad", "flip"):
            s = See(b)
            fr = s.make(kind)
            s.line()
            s.write(back=False)
            at = fr.url
            fr.click(browsing.way_in(fr, "blstyle"))
            fr.click('#blStyles [data-style="yours"]')
            s.pg.wait_for_timeout(600)
            up = fr.evaluate("() => [SkriblHandOver.isOpen(), location.href, !!document.querySelector('#handOver iframe')]")
            fr.wait_for_selector("#handOver.is-ready")
            fr.evaluate("() => SkriblHandOver.close()")
            fr.wait_for_function("() => document.getElementById('handOver').hidden")
            back = fr.evaluate("() => [SkriblSides.side(), bloob.kept().text, (typeof frames !== 'undefined' && frames[0] && frames[0].strokes ? frames[0].strokes : strokes).length > 0, sessionStorage.getItem('skribl.bloob.hand')]")
            check(f"“Make yours” from the words in a post opens Your hand over the {kind.title()}, which stays: closed, the words are there, on their side, and so is the drawing", up == [True, at, True] and back == ["bloob", POEM, True, None], json.dumps([at, up, back]))
            s.close()

    @part(8)
    def _():
        # A keyboard stood in on the page the frame is over, as an iPhone has it: that page's visual viewport is shorter, and the frame's own says nothing.
        KEYS = """(() => { if (window !== window.top) return; const v = window.visualViewport, h = Object.getOwnPropertyDescriptor(VisualViewport.prototype, 'height').get; window.KB = 0; Object.defineProperty(v, 'height', { get: () => h.call(v) - window.KB });
          window.keysUp = (n) => { window.KB = n; v.dispatchEvent(new Event('resize')); };
          window.KT = 0; Object.defineProperty(v, 'offsetTop', { get: () => window.KT }); const real = window.scrollTo; window.scrollTo = function () { if (KT) { KT = 0; v.dispatchEvent(new Event('scroll')); } return real.apply(window, arguments); };
          window.slid = (n) => { window.KT = n; v.dispatchEvent(new Event('scroll')); };
          window.EARS = 0; const on = v.addEventListener, off = v.removeEventListener; v.addEventListener = function () { EARS++; return on.apply(v, arguments); }; v.removeEventListener = function () { EARS--; return off.apply(v, arguments); }; })()"""
        s = See(b, before=lambda z: z.pg.add_init_script(KEYS), **PHONE)
        fr = s.make()
        s.line()
        s.write(back=False)
        AT = """() => { const r = (q) => document.querySelector(q).getBoundingClientRect(), c = document.querySelector('.bl-caret').getBoundingClientRect(); return { bar: r('.header').bottom, tools: [r('#toolBar').top, r('#toolBar').bottom], paper: r('.canvas-wrap').top, caret: [c.top, c.bottom], typing: document.body.classList.contains('bl-typing'), own: visualViewport.height }; }"""
        rest = fr.evaluate(AT)
        fr.evaluate("() => SkriblSides.words.start()")
        s.pg.evaluate("() => keysUp(336)")
        fr.wait_for_function("() => document.body.classList.contains('bl-typing')")
        s.pg.wait_for_timeout(500)
        up = fr.evaluate(AT)
        check("in a post the keyboard is the page's to say, not the frame's: it comes, the bar stays with the pill in it, the tools sit on the keys and the line being written is seen", up["typing"] and up["bar"] == rest["bar"] and abs(up["tools"][1] - (812 - 336)) <= 1 and up["paper"] >= up["bar"]
              and up["caret"][0] >= up["bar"] and up["caret"][1] < up["tools"][0] and up["own"] == 812, json.dumps([rest, up]))
        # The page under it slid by the phone to show the field, as an iPhone does some lines on: put back, at once, and nothing of the editor's has moved.
        s.pg.evaluate("() => slid(403)")
        s.pg.wait_for_timeout(120)
        z = [s.pg.evaluate("() => [KT, scrollY]"), fr.evaluate(AT)]
        check("...the page under it, slid away by the phone to show the field, is put back where it was", z[0] == [0, 0] and z[1]["tools"] == up["tools"] and z[1]["paper"] == up["paper"] and z[1]["caret"] == up["caret"], json.dumps([up, z]))
        s.pg.evaluate("() => keysUp(0)")
        fr.evaluate("() => document.activeElement.blur()")
        down = None
        for _ in range(40):      # (once it has come to rest)
            s.pg.wait_for_timeout(120)
            was, down = down, fr.evaluate(AT)
            if was == down and not down["typing"]:
                break
        check("...and goes, and everything is where it was", not down["typing"] and down["tools"] == rest["tools"] and down["paper"] == rest["paper"] and down["bar"] == rest["bar"], json.dumps([rest, down]))
        # A host whose editor stands lower on its page, and is moved there after it opened: measured from where the frame is now.
        s.pg.evaluate("() => { const f = document.querySelector('#composePad .facepad-frame'); f.style.position = 'relative'; f.style.top = '40px'; }")
        fr.evaluate("() => SkriblSides.words.start()")
        s.pg.evaluate("() => keysUp(336)")
        fr.wait_for_function("() => document.body.classList.contains('bl-typing')")
        s.pg.wait_for_timeout(500)
        low = fr.evaluate(AT)
        check("...and where its frame stands lower on the page the tools are on the keys still", abs(low["tools"][1] + 40 - (812 - 336)) <= 1 and low["caret"][1] < low["tools"][0], json.dumps(low))
        s.pg.evaluate("() => keysUp(0)")
        s.pg.wait_for_timeout(300)
        # ...on a host whose page can be scrolled under its editor, and was.
        t_ = See(b, before=lambda z: z.pg.add_init_script(KEYS), **PHONE)
        t_.pg.goto(BASE + "/explore")
        t_.pg.add_style_tag(content="html, body, body.facepad-open { position: static !important; overflow: visible !important; height: auto !important; min-height: 3000px !important; }")
        t_.pg.evaluate("() => window.scrollTo(0, 240)")
        g_ = t_.make()
        t_.pg.evaluate("() => { document.documentElement.style.scrollBehavior = 'auto'; window.scrollTo(0, 240); }")
        t_.line()
        t_.write(back=False)
        g_.evaluate("() => SkriblSides.words.start()")
        t_.pg.evaluate("() => keysUp(336)")
        g_.wait_for_function("() => document.body.classList.contains('bl-typing')")
        t_.pg.wait_for_timeout(300)
        went = [t_.pg.evaluate("() => scrollY")]
        t_.pg.evaluate("() => { document.scrollingElement.scrollTop = 640; }")
        t_.pg.wait_for_timeout(200)
        went.append(t_.pg.evaluate("() => scrollY"))
        t_.pg.evaluate("() => keysUp(0)")
        g_.evaluate("() => document.activeElement.blur()")
        t_.pg.wait_for_timeout(400)
        t_.pg.evaluate("() => { document.scrollingElement.scrollTop = 640; }")
        t_.pg.wait_for_timeout(200)
        went.append(t_.pg.evaluate("() => scrollY"))
        check("...on a page that can be scrolled, back to where that page was, and it is the person's again once they have done", went == [240, 240, 640], json.dumps(went))
        t_.close()
        # ...and a tablet, on a host whose editor is smaller than its page, its keyboard up before the editor was opened: how tall it is, the page says.
        t_ = See(b, before=lambda z: z.pg.add_init_script(KEYS), viewport={"width": 1180, "height": 820}, device_scale_factor=1, is_mobile=True, has_touch=True)
        t_.pg.goto(BASE + "/explore")
        t_.pg.evaluate("() => keysUp(330)")
        t_.pg.add_style_tag(content="#composePad .facepad-frame { height: 600px !important; }")
        g_ = t_.make()
        t_.line()
        t_.write(back=False)
        g_.evaluate("() => SkriblSides.words.start()")
        t_.pg.wait_for_timeout(700)
        k_ = [g_.evaluate("() => [innerHeight, document.body.classList.contains('bl-typing'), (JSON.parse(localStorage.getItem('skribl.keys') || '{}')).h]"), t_.pg.evaluate("() => innerHeight")]
        check("...in an editor smaller than its page, the keyboard up before it was opened, the keyboard is as tall as it is", k_[0][0] < k_[1] and k_[0][1:] == [True, 330], json.dumps(k_))
        t_.close()
        # A page gone from under it is never called again.
        ears = s.pg.evaluate("() => EARS")
        s.pg.evaluate("() => { window.GONE = []; window.addEventListener('error', (e) => GONE.push(e.message)); document.querySelector('#composePad .facepad-frame').src = 'about:blank'; }")
        s.pg.wait_for_timeout(300)
        s.pg.evaluate("() => { keysUp(300); keysUp(0); }")
        gone = s.pg.evaluate("() => [GONE, EARS]")
        check("...and once the editor has gone, the page's keyboard asks nothing of it", gone[0] == [] and gone[1] == ears - 2, json.dumps([ears, gone]))
        s.close()

    @part(9)
    def _():
        s = See(b)
        fr = s.make()
        s.write("Only this, so far", back=False)
        s.pg.wait_for_timeout(1700)
        s.pg.reload()
        fr = s.make()
        fr.wait_for_function("() => (bloob.kept() || {}).text === 'Only this, so far'")
        fr.wait_for_function(TURNED, arg="bloob")
        gist = s.pg.evaluate("() => JSON.parse(Object.entries(localStorage).filter(([k]) => k.startsWith('skribl_kept:'))[0][1]).of")
        check("a piece of only words over a post is there again, on its words, the page reloaded", s.words() == "Only this, so far" and gist["r"][3] > 0 and gist["r"][4], json.dumps(gist))
        # ONE PIECE OF ONLY WORDS IN TWO TABS: changed in one, it is the same piece, and the other keeps no second one of it.
        t = See(b, ctx=s.ctx)
        gr = t.make()
        gr.wait_for_function("() => (bloob.kept() || {}).text === 'Only this, so far'")
        gr.wait_for_function(TURNED, arg="bloob")
        gr.evaluate("() => SkriblSides.words.start()")
        t.pg.keyboard.insert_text(", and more")
        t.pg.wait_for_timeout(1800)
        s.pg.evaluate("() => document.dispatchEvent(new Event('visibilitychange'))")
        fr.evaluate("() => { document.dispatchEvent(new Event('visibilitychange')); window.dispatchEvent(new PageTransitionEvent('pagehide', { persisted: true })); }")
        s.pg.wait_for_timeout(500)
        kept = s.pg.evaluate("() => Object.keys(localStorage).filter((k) => k.startsWith('skribl_kept:'))")
        check("...and open in two tabs it is one piece, its words further along in one: nothing is set aside as another drawing", len(kept) == 1, json.dumps(kept))
        t.pg.close()
        # Not in another door's.
        s.pg.evaluate("() => { document.querySelector('#composePad .facepad-scrim').click(); }")
        s.pg.wait_for_function("() => !document.querySelector('#composePad.is-open')")
        fr = s.make("flip")
        s.pg.wait_for_timeout(600)
        check("...and never in the other editor's", fr.evaluate("() => bloob.kept()") is None)
        s.close()

    @part(10, tabs=True)
    def _():
        FRIEND = Asks(juno)
        s = See(b)
        fr = s.make("flip")
        t = fr.evaluate(TABS)
        s.line()
        s.write()
        s.sheet()
        a0 = fr.evaluate("() => [!document.getElementById('postItsBloob').hidden, document.getElementById('postItsBloobHint').textContent.trim(), !document.getElementById('postTabs').hidden]")
        fr.click('#postTabs [data-side="bloob"]')
        fr.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.querySelector('#postTabs .mode-move')")
        said = fr.evaluate("() => [document.querySelector('.bw-said').textContent, document.querySelectorAll('.post-words canvas').length > 0]")
        s.choose("me")
        body, a = s.posted(lambda: fr.click("#postSubmitBtn"))
        sid = sid_of(a["post"])
        check("Flip in a post the same: its two sides, the choice on the sheet, its words read over, and in the post just for its maker", t["two"] and t["words"] == ["Flip", "Bloob"] and a0 == [True, "Anyone who can see the drawing can read it.", True] and said == [POEM, True]
              and body["payload"]["bloob"]["as"]["lines"] and a["bloob"] == "me" and rows(sid) == [(POEM, "me")] and FRIEND.words(sid)[0] == 404, json.dumps([t, a0, said, a]))
        s.close()
        # On its own page, by the host's own way; and its Draw on it is handed no words.
        s = See(b)
        s.pg.goto(BASE + "/flip")
        s.fr = s.pg.main_frame
        s.fr.wait_for_function(waits.EDITOR_UP)
        s.line()
        s.write()
        under = s.fr.evaluate("() => { const u = serializeFlip({ media: false }); return 'bloob' in u; }")
        s.sheet()
        body, a = s.posted(lambda: s.fr.click("#postSubmitBtn"))
        check("...and on Flip's own page, posted to the site", a["bloob"] == "all" and rows(sid_of(a["post"])) == [(POEM, "all")] and under, json.dumps(a))
        s.close()

    @part(12, tabs=True)
    def _():
        s = See(b, color_scheme="dark")
        fr = s.make()
        fr.evaluate("(p) => loadSkribl(p)", pad())      # (light paper, on the dark page)
        s.write()
        fr.evaluate("() => { window.N = 0; window.REAL = SkriblSides.writing; SkriblSides.writing = function () { N++; return REAL(); }; }")
        n = fr.evaluate("async () => { await Promise.all([bloob.ready(), bloob.ready()]); return N; }")
        away = fr.evaluate("() => { const p = document.querySelector('.bl-paper'); return [p.hidden, p.style.visibility]; }")
        check("(...laid out unseen, and put away again as it was)", away == [True, ""], json.dumps(away))
        PUT = "(t) => { const b = Object.assign({}, bloob.kept(), { text: t }); bloob.typed(b); return SkriblSides.put(b); }"
        fr.evaluate(PUT, "Other words now")
        none = fr.evaluate("() => bloob.written()")
        s.sheet()
        fr.wait_for_function("() => !!bloob.written()", timeout=6000)
        check("how they are written is worked out once however often it is asked, and as the sheet opens, so Post has it at once", n == 1 and none is None and fr.evaluate("() => N") == 2, json.dumps([n, none, fr.evaluate("() => N")]))
        dark = fr.evaluate("() => { const c = getComputedStyle(document.getElementById('postTitleInput')); return [document.documentElement.getAttribute('data-theme'), c.color, getComputedStyle(document.getElementById('postTabs')).color]; }")
        look = fr.evaluate("""() => { const t = document.getElementById('postTabs'), S = [...t.querySelectorAll('.mode-side')], c = (e) => getComputedStyle(e), p = document.getElementById('postPreview'); return { wide: S.map((x) => x.offsetWidth), cut: S.map((x) => (x.querySelector('.ms-line').getAttribute('d') || '').length > 40),
          ink: [c(S[0]).color, c(S[0].querySelector('.ms-join')).fill], room: [c(p).getPropertyValue('--post-wide').trim(), t.offsetWidth + 24 + 'px'] }; }""")
        check("...the two tabs are cut alike, read on the dark page, and the picture is told how wide they are", look["wide"][0] == look["wide"][1] and look["cut"] == [True, True] and contrast(*map(rgb, look["ink"])) >= 7 and look["room"][0] == look["room"][1], json.dumps([look, dark]))
        fr.evaluate("() => { const T = document.getElementById('postTabs'); window.MOST = 0; new MutationObserver(() => { MOST = Math.max(MOST, T.querySelectorAll('.mode-move').length); }).observe(T, { childList: true }); }")
        ON = "() => { const t = document.getElementById('postTabs'); return [t.querySelector('.on').textContent.trim(), !document.querySelector('.post-words').hidden, t.querySelectorAll('.mode-move').length, document.querySelectorAll('.post-words canvas').length > 0, MOST]; }"
        ends = []
        for seq in ([1, 0, 1], [0, 1, 0], [1, 0]):
            fr.evaluate("(seq) => { const p = document.querySelectorAll('#postTabs > .mode-side'); seq.forEach((k, i) => setTimeout(() => p[k].click(), i * 60)); }", seq)
            s.pg.wait_for_timeout(1700)
            ends.append(fr.evaluate(ON))
        check("...pressed twice or three times in a tenth of a second they end on the last asked for, one glide at a time, and the words' pictures are let go of once they are turned from", ends == [["Bloob", True, 0, True, 1], ["Skribl", False, 0, False, 1], ["Skribl", False, 0, False, 1]], json.dumps(ends))
        # Slow, and turned from, or the sheet put away, before they are here.
        SLOW = "(ms) => { MOST = 0; SkriblSides.writing = function () { return new Promise((ok) => setTimeout(ok, ms)).then(REAL); }; }"
        fr.evaluate(PUT, "Slow words")
        fr.evaluate(SLOW, 700)
        fr.evaluate("() => document.querySelector('#postTabs [data-side=\"bloob\"]').click()")
        s.pg.wait_for_timeout(350)
        busy = fr.evaluate("() => document.querySelector('#postTabs [data-side=\"bloob\"]').getAttribute('aria-busy')")
        fr.evaluate("() => document.querySelector('#postTabs [data-side=\"skribl\"]').click()")
        s.pg.wait_for_timeout(1100)
        one = [busy, fr.evaluate("() => document.querySelector('#postTabs [data-side=\"bloob\"]').getAttribute('aria-busy')")] + fr.evaluate(ON)
        fr.evaluate(PUT, "Slower words")
        fr.evaluate(SLOW, 700)
        fr.evaluate("() => { document.querySelector('#postTabs [data-side=\"bloob\"]').click(); setTimeout(() => SkriblPostSheet.current.close(), 100); }")
        s.pg.wait_for_timeout(1700)
        two = fr.evaluate(ON)
        s.sheet()
        s.pg.wait_for_timeout(900)
        thr = fr.evaluate(ON)
        check("...slow, their tab says so; turned from before they are here, or the sheet put away, nothing turns", one == ["true", None, "Skribl", False, 0, False, 0] and two[:4] == ["Skribl", False, 0, False] and thr[:4] == ["Skribl", False, 0, False], json.dumps([one, two, thr]))
        # Put away in the middle of the glide.
        fr.evaluate("() => { SkriblSides.writing = REAL; }")
        fr.evaluate("async () => { await bloob.ready(); document.querySelector('#postTabs [data-side=\"bloob\"]').click(); await new Promise((ok) => setTimeout(ok, 170)); window.MID = document.querySelectorAll('#postTabs .mode-move').length; SkriblPostSheet.current.close(); }")
        s.pg.wait_for_timeout(430)
        s.sheet()
        mid = [fr.evaluate("() => MID")] + fr.evaluate(ON)[:4]
        check("...put away half way over, the sheet opens again on the drawing, whole", mid == [1, "Skribl", False, 0, False] and fr.evaluate("() => getComputedStyle(document.getElementById('postPreviewImg')).visibility") == "visible", json.dumps(mid))
        # What was worked out for other words is never sent with these.
        old = fr.evaluate("async () => { await bloob.ready(); return !!bloob.written(); }")
        fr.evaluate(PUT, "These words, now")
        late = fr.evaluate("""async () => { const say = console.error; console.error = () => {}; SkriblSides.writing = () => Promise.reject(new Error('no')); await bloob.ready(); const a = bloob.into({}).bloob; console.error = say;
          SkriblSides.writing = () => new Promise(() => {}); const t = performance.now(); await bloob.ready(); const took = performance.now() - t, c = bloob.into({}).bloob; SkriblSides.writing = REAL; return [a.text, 'as' in a, took, c.text, 'as' in c]; }""")
        check("...how other words were written is never sent with these, and a post waits five seconds for it at the most", old and late[0] == late[3] == "These words, now" and late[1] is late[4] is False and 4500 < late[2] < 7000, json.dumps([old, late]))
        fr.evaluate("() => SkriblPostSheet.current.close()")
        s.pg.wait_for_timeout(420)
        fr.evaluate("() => { bloob.typed(null); return SkriblSides.put(null); }")
        s.sheet()
        gone = fr.evaluate("() => [document.getElementById('postTabs').hidden, document.getElementById('postItsBloob').hidden]")
        check("...and with the words taken off there are no tabs and nothing is asked", gone == [True, True], json.dumps(gone))
        s.close()
        # Posted the moment the sheet is up, before what is made ahead has been: they are as they were written all the same, in both editors.
        for kind in ("pad", "flip"):
            s = See(b)
            fr = s.make(kind)
            s.line()
            s.write()
            fr.evaluate(PUT, "Written a moment ago")
            fr.evaluate("() => document.getElementById('postBtn').click()")
            fr.wait_for_selector("#postOverlay.open")
            body, a = s.posted(lambda: fr.evaluate("() => document.getElementById('postSubmitBtn').click()"))
            g_ = body["payload"]["bloob"]
            check(f"...posted from the {kind.title()} the moment its sheet is up, they go as they were written", g_["text"] == "Written a moment ago" and len((g_.get("as") or {}).get("lines", [])) == 1, json.dumps([g_["text"], "as" in g_]))
            s.close()
        # Said for whom while it is on its way out: what was sent is what is said.
        s = See(b, before=lambda z: z.ctx.route("**/posts", lambda r: (time.sleep(.9), r.continue_())))
        s.pg.goto(BASE + "/skribl-pad")
        s.fr = s.pg.main_frame
        s.fr.wait_for_function(waits.EDITOR_UP)
        s.line()
        s.write()
        s.sheet()
        s.fr.evaluate("() => { window.SAID = []; document.getElementById('postSubmitBtn').click(); setTimeout(() => { document.querySelector('#postItsBloobSeg [data-who=\"me\"]').click(); }, 350); setTimeout(() => { sessionStorage.setItem('said', JSON.stringify([bloob.who(), document.querySelector('#postItsBloobSeg [data-who=\"me\"]').getAttribute('aria-pressed')])); }, 700); }")
        s.pg.wait_for_url("**/p/*")
        said = s.pg.evaluate("() => JSON.parse(sessionStorage.getItem('said'))")
        check("...and while it is on its way out the choice stands as it was sent", said == ["all", "false"], json.dumps(said))
        s.close()

    @part(13)
    def _():
        # What Make says, and whether it is seen where it says it: over who can draw back on it.
        ITS = """() => { const w = document.querySelector('[data-compose-its]'); if (!w || w.hidden) return null; const e = w.querySelector('.cmp-who'), r = e.getBoundingClientRect(), n = document.querySelector('[data-compose-who]').getBoundingClientRect();
          return [e.innerText.trim(), e.contains(document.elementFromPoint(r.left + 60, r.top + r.height / 2)), n.top >= r.bottom - 1]; }"""

        def back(s, box):
            s.pg.wait_for_function("(q) => !document.querySelector(q + '.is-open') && !!SocialComposer.attached()", arg="#" + box)
            s.pg.wait_for_timeout(450)
        for kind, box in (("pad", "composePad"), ("flip", "composeFlip")):
            s = See(b, viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True)
            fr = s.make(kind)
            s.line()
            s.write()
            s.sheet()
            fr.click('#postAs [data-as="post"]')
            fr.click("#postSubmitBtn")
            back(s, box)
            one = s.pg.evaluate(ITS)
            s.pg.click("[data-compose-its-line]")
            s.pg.wait_for_selector(f"#{box}.is-open.is-ready")
            fr.wait_for_selector("#postOverlay.open")
            fr.wait_for_function("() => document.activeElement && document.activeElement.closest('#postItsBloobSeg')")
            s.pg.wait_for_timeout(450)      # (it has risen)
            at = fr.evaluate("() => { const r = document.getElementById('postItsBloob').getBoundingClientRect(), a = document.activeElement; return [a.dataset.who, document.querySelector('#postAs [aria-pressed=\"true\"], #postAs button.on').dataset.as, r.top >= 0 && r.bottom <= document.getElementById('postSubmitBtn').getBoundingClientRect().top, bloob.kept().text]; }")
            s.choose("me")
            fr.click("#postSubmitBtn")
            back(s, box)
            two = s.pg.evaluate(ITS)
            body, a = s.posted(lambda: s.pg.click("[data-compose-post]"))
            check(f"{kind}: a post being written says that its drawing's words go with it, seen, over who can draw back; Change is at that very choice; and what is chosen is said, and is what goes",
                  one == ["Its words go with it \u00b7 Change", True, True] and at == ["all", "post", True, POEM] and two == ["Its words are just for you \u00b7 Change", True, True] and rows(sid_of(a["post"])) == [(POEM, "me")] and body["payload"]["bloob"]["for"] == "me",
                  json.dumps([one, at, two, a]))
            s.close()
        # None to say it of; then some; then taken out again.
        s = See(b)
        fr = s.make()
        s.line()
        s.sheet()
        fr.click('#postAs [data-as="post"]')
        fr.click("#postSubmitBtn")
        back(s, "composePad")
        z = [s.pg.evaluate(ITS)]
        for text in (POEM, ""):
            s.pg.click("[data-compose-edit]")
            s.pg.wait_for_selector("#composePad.is-open.is-ready")
            s.turn()
            fr.evaluate("() => { SkriblSides.words.start(); SkriblSides.words.field.select(); }")
            s.pg.keyboard.insert_text(text) if text else s.pg.keyboard.press("Delete")
            fr.wait_for_function("(t) => ((bloob.kept() || {}).text || '') === t", arg=text)
            s.turn("skribl")
            s.sheet()
            fr.click("#postSubmitBtn")
            back(s, "composePad")
            z.append(s.pg.evaluate(ITS))
        check("...a drawing with none says nothing, says it once it has some, and nothing again once they are taken out", z[0] is None and z[1] and z[1][0].startswith("Its words go with it") and z[2] is None, json.dumps(z))
        s.close()
        # Left, and come back to: said again. And one posted before, brought from Yours, is posted as it is.
        s = See(b)
        s.go("/explore").pg.evaluate("() => SocialComposer.open(null)")
        fr = s.make()
        s.line()
        s.write()
        s.sheet()
        fr.click('#postAs [data-as="post"]')
        s.choose("me")
        fr.click("#postSubmitBtn")
        back(s, "composePad")
        s.pg.wait_for_timeout(900)      # (kept a moment after)
        s.go("/explore").pg.evaluate("() => SocialComposer.open(null)")
        s.pg.wait_for_function("() => !!SocialComposer.attached()")
        s.pg.wait_for_timeout(500)
        again = s.pg.evaluate(ITS)
        s.pg.click("[data-compose-its-line]")
        fr = s.frame("composePad")
        fr.wait_for_function("() => document.activeElement && document.activeElement.closest('#postItsBloobSeg')", timeout=20000)
        at = fr.evaluate("() => [document.activeElement.dataset.who, bloob.kept().text]")
        fr.click("#postSubmitBtn")
        back(s, "composePad")
        s.pg.click("[data-compose-remove]")
        s.pg.wait_for_timeout(200)
        check("...a post left and come back to still says it, its Change has the drawing and what was chosen, and with the drawing taken out nothing is said", again and again[0].startswith("Its words are just for you") and at == ["me", POEM]
              and s.pg.evaluate(ITS) is None, json.dumps([again, at]))
        s.close()
        # An edit: what the post has, changed there.
        pid = Asks(mira).post({"words": "By the river", "key": os.urandom(16).hex(), "payload": pad(bloob={"v": 1, "text": POEM, "look": LOOK, "for": "me"})})["post"]
        s = See(b)
        s.go(f"/p/{pid}").pg.evaluate("async (id) => { const r = await fetch('/p/' + id + '/edit', { credentials: 'same-origin' }); SocialComposer.edit(await r.json(), null); }", pid)
        s.pg.wait_for_selector("[data-compose-edit]:visible")
        one = s.pg.evaluate("() => document.querySelector('[data-compose-its]').innerText.trim()")
        s.pg.click("[data-compose-its-line]")
        fr = s.frame("composePad")
        fr.wait_for_selector("#postOverlay.open")
        fr.wait_for_function("() => document.activeElement && document.activeElement.closest('#postItsBloobSeg')")
        s.choose("all")
        fr.click("#postSubmitBtn")
        s.pg.wait_for_function("() => !document.querySelector('#composePad.is-open')")
        s.pg.wait_for_timeout(450)
        two = s.pg.evaluate("() => document.querySelector('[data-compose-its]').innerText.trim()")
        body, a = s.posted(lambda: s.pg.click("[data-compose-post]"))
        check("...and in an edit it says what the post has, and Change changes it there", one.startswith("Its words are just for you") and two.startswith("Its words go with it") and a["ok"] and rows(sid_of(pid)) == [(POEM, "all")], json.dumps([one, two, a, rows(sid_of(pid))]))
        s.close()

    b.close()

if not ONLY or "11" in ONLY:
    print("\n11")
    check("no page error, no error on the console, and nothing the page's own policy refused", not ERRS, "; ".join(ERRS)[:900])

SRV.shutdown()
fails = [r for r in results if not r[0]]
print("\n" + "=" * 62)
print(f"{len(results) - len(fails)}/{len(results)} passed" + ("  FAILURES: " + ", ".join(r[1] for r in fails) if fails else ""))
raise SystemExit(1 if fails else 0)
