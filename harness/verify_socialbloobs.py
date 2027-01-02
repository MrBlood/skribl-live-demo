#!/usr/bin/env python3
"""Search finds what a Bloob says (FUTURE.md 6az, step 5), seen and pressed: Search's Bloobs (_people.html bloob_row, social.css .fb-*), and the post a row
opens, on those words (lib/twosides.js, `bloob_at`; lib/bloobwatch.js spot; social/static/posts.js).

On the site itself, in a browser, people signed in. The words are written by the Pad's own editor first, in each style, so what is lit is what a person would
have written. Who finds what, and that words just for their maker are found by nobody else, is verify_findbloob.py's.

  1. the section: where it is, a row's own sizes and words, on a phone and a desk, in light and in dark, and on the narrowest phone.
  2. typed: it comes and goes with the rest of what is found, and what is said where there is nothing.
  3. a row pressed: the post opens on its words, whole, and the ones that were looked for are lit, on their ink, in every style and across a line's end.
  4. how long they are lit; the drawing plays by itself the first time it is turned back to.
  5. a song: the line that was found is in view.
  6. words in plain letters; no motion wanted; a drawing wrapped in paper; words that do not come; words that are not for whoever is looking.
  7. See all and Load more; a keyboard; the search as it was on the way back, and among the recent ones.
  8. no page error, and nothing the page's own policy refused.

SOCIALBLOOBS_ONLY=<n>[,<m>] runs those parts (calibration). SOCIALBLOOBS_ENGINE=webkit asks another engine.
"""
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
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "harness")]

from assertions import make_check  # noqa: E402
import waits  # noqa: E402
import owndb  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence that a Bloob can be found.")
    raise SystemExit(77)
from PIL import Image  # noqa: E402

OWN = owndb.fresh(os.path.join(tempfile.mkdtemp(prefix="skribl-socialbloobs-"), "words.db"))
os.environ.update({"DATABASE_URL": OWN.url, "SECRET_KEY": "harness-socialbloobs-suite", "SKRIBL_CSRF_PROTECT": "1", "SKRIBL_RATE_MAX_POSTS": "1000000",
                   "SKRIBL_RATE_MAX_ATTEMPTS": "1000000", "SKRIBL_SOCIAL_HOME_HOSTS": "localhost", "BLOOBY_LOCK": "0"})
for _k in ("SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_SOCIAL_BLOOBS"):
    os.environ.pop(_k, None)

from werkzeug.serving import make_server  # noqa: E402
from app import app, db  # noqa: E402
import social.security as security  # noqa: E402
from social.models import Person, new_person_id, utcnow  # noqa: E402

for _bucket in list(security.LIMITS):
    security.LIMITS[_bucket] = (10 ** 9, security.LIMITS[_bucket][1])
with app.app_context():
    db.create_all()
SRV = make_server("127.0.0.1", 0, app, threaded=True)
threading.Thread(target=SRV.serve_forever, daemon=True).start()
BASE = f"http://localhost:{SRV.server_port}"
import logging  # noqa: E402
logging.getLogger("werkzeug").setLevel(logging.ERROR)

ONLY = set(filter(None, os.environ.get("SOCIALBLOOBS_ONLY", "").split(",")))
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
            said = traceback.format_exc()
            check(f"part {n} came to its end", False, " ".join(re.findall(r"verify_socialbloobs\.py\", line (\d+)", said)) + " " + said[-500:])
    return run


def person(handle, name):
    with app.app_context():
        p = Person(public_id=new_person_id(), handle=handle, handle_key=handle, display_name=name, user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow())
        db.session.add(p)
        db.session.commit()
        return p.id, p.public_id


mira, juno = person("mira", "Mira Lopez"), person("juno", "Juno Park")


def cookie(who):
    with app.test_request_context("/"):
        return security.site().serializer.dumps({"s": "looks-" + who[1][-12:], "p": who[1], "g": 1})


def post_as(who, body):
    c, sid = app.test_client(), "looks-" + who[1][-12:]
    with app.test_request_context("/"):
        h = {security.CSRF_HEADER: security._b64(hmac.new(security.site().key, ("csrf|" + sid).encode(), hashlib.sha256).digest())}
    c.set_cookie(security.COOKIE, cookie(who), domain="localhost")
    a = c.post("/posts", json=body, headers=h, base_url=BASE).get_json()
    assert a and a.get("ok"), a
    return a["post"]


WIDE = (816, 612)


def drawing(size=WIDE, ground="#f6f2ea"):
    w, h = size
    under = {"background": {"color": ground}}
    pts = [{"x": w * (.2 + .012 * i), "y": h * (.5 + .25 * (-1) ** j * (i / 50 - .5) ** 2 * 4), "t": j * 700 + i * 12, "p": .6, "color": "#7c5cff", "size": 6, "start": not i} for j in (0, 1) for i in range(50)]
    return {"frames": [{"strokes": pts, "strokeGroups": [50, 50], **under}], **under, "canvasSize": {"cssWidth": w, "cssHeight": h}, "playbackMode": "replay", "version": 2, "schemaVersion": 2}


def post(kept, who="all", by=mira, words="", title=None):
    """A post with `kept` on its drawing's back; its address."""
    return post_as(by, {"payload": {**drawing(), "bloob": {**kept, "for": who}}, **({"art": True, "title": title} if title else {"words": words})})


POEM = "Turn left where the moss begins.\nThe door is never locked.\nShe hears you on the path\nand puts the kettle on."
STORY = "It was the summer the well went dry and my grandmother, who had never once in her life asked anybody for a thing, walked down the hill to the kingfisher and asked the river for a drink, and it gave her one, and she drank it standing up."
SONG = "\n".join(f"Line {i} of a song" for i in range(1, 31)) + "\nand then a goldfinch\n" + "\n".join(f"Line {i} of a song" for i in range(32, 41))
LOOKS = {"skribl": {"style": "skribl"}, "print": {"style": "print", "align": "center"}, "script": {"style": "script"}, "blooby": {"style": "blooby", "size": .07}, "round": {"style": "print", "rim": {"line": 6, "edge": "#ff48b0"}}}
PHONE = dict(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1280, "height": 860}, device_scale_factor=1)
QUIET = "try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); localStorage.setItem('blooby.splash.v1', '1'); } catch (e) {}"
WATCH = "document.addEventListener('securitypolicyviolation', (e) => (window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));"
# A row as it is painted.
ROWS = """() => [...document.querySelectorAll('.fb-row')].map((e) => { const r = (q) => { const x = e.querySelector(q); if (!x) return null; const b = x.getBoundingClientRect(), c = getComputedStyle(x); return { l: b.left, t: b.top, w: b.width, h: b.height, size: c.fontSize, color: c.color, back: c.backgroundColor, text: x.innerText }; };
  const a = e.querySelector('a').getBoundingClientRect(), m = e.querySelector('mark'), ml = m && m.getClientRects()[0], line = e.querySelector('.fb-line').getBoundingClientRect(), plate = e.querySelector('.gal-plate').getBoundingClientRect(), mid = document.elementFromPoint(a.left + a.width / 2, a.top + a.height / 2);
  return { row: [a.left, a.top, a.width, a.height], line: r('.fb-line'), by: r('.fb-by'), title: r('.fb-by > i'), mine: r('.fb-mine'), pic: r('.fb-pic'), plate: [plate.width, plate.height], mark: r('mark'), seen: !m || ml.top >= line.top - 2 && ml.bottom <= line.bottom + 3, on: !!mid && e.contains(mid),
    label: e.querySelector('a').getAttribute('aria-label'), links: e.querySelectorAll('a, button').length, img: e.querySelector('img').getAttribute('alt') }; })"""
# Where a post's words are and what is lit of them.
AT = "const T = document.querySelector('.post-page [data-skribl-name]'), E = T && T.nextElementSibling, W = T && T._two && T._two.words(), P = W && W.player;"
STATE = "() => { " + AT + """ if (!T) return null; const v = W && W.view.getBoundingClientRect(), L = E._skriblInline;
  return { side: T._two && T._two.side(), moving: !!E.querySelector('.skribl-lift'), words: P ? P.state().state : null, drawing: L.state().state, ms: Math.round(L.state().elapsedMs), plain: !!(W && W.box.classList.contains('is-plain-words')), said: W && W.box.querySelector('.bw-said').textContent.slice(0, 60),
    lit: [...document.querySelectorAll('.skribl-words-lit')].map((e) => { const r = e.getBoundingClientRect(); return [r.left - v.left, r.top - v.top, r.width, r.height]; }), view: v && [v.width, v.height], at: W && W.view.scrollTop }; }"""
# The ink inside a box of the words' paper, and how far it reaches either side along that line: [left, right] in px of the paper, or null.
INK = "([x, y, w, h]) => { " + AT + """ const c = W.box.querySelector('.skribl-inline-canvas'), k = c.width / c.getBoundingClientRect().width, top = c.getBoundingClientRect().top - W.view.getBoundingClientRect().top, g = document.createElement('canvas'); g.width = c.width; g.height = Math.round(h * k);
  const q = g.getContext('2d', { willReadFrequently: true }); q.fillStyle = 'rgb(246, 242, 234)'; q.fillRect(0, 0, g.width, g.height); q.drawImage(c, 0, -Math.round((y - top) * k)); const d = q.getImageData(0, 0, g.width, g.height).data, col = (i) => { for (let j = 0; j < g.height; j++) { const n = (j * g.width + i) * 4; if (Math.abs(d[n] - 246) + Math.abs(d[n + 1] - 242) + Math.abs(d[n + 2] - 234) > 150) return true; } return false; };
  let a = null, b = null; for (let i = Math.max(0, Math.round(x * k)); i < Math.min(g.width, (x + w) * k); i++) if (col(i)) { if (a === null) a = i; b = i; } return a === null ? null : [a / k, b / k]; }"""


def units(t):
    """How long a text is to a browser."""
    return len(t.encode("utf-16-le")) // 2


class See:
    """Somebody on the site, in a browser of their own."""
    def __init__(self, b, who=juno, **kw):
        self.ctx = b.new_context(**{**PHONE, **kw})
        self.ctx.set_default_timeout(15000)
        self.ctx.add_init_script(QUIET + WATCH)
        if who:
            self.ctx.add_cookies([{"name": security.COOKIE, "value": cookie(who), "url": BASE}])
        self.touch = kw.get("has_touch", True) if "viewport" not in kw else bool(kw.get("has_touch"))
        self.pg = self.ctx.new_page()
        self.pg.on("pageerror", lambda e: ERRS.append(f"{e} @ {self.pg.url}"[:300]))
        self.pg.on("console", lambda m: ERRS.append(f"console: {m.text[:200]} @ {self.pg.url}") if m.type == "error" and "Failed to load resource" not in m.text else None)

    def search(self, q, **kw):
        self.pg.goto(BASE + "/search?" + urllib.parse.urlencode({"q": q, **kw}), wait_until="load")
        return self

    def rows(self):
        return self.pg.evaluate(ROWS)

    def press(self, n=0):
        a = self.pg.locator(".fb-go").nth(n)
        (a.tap if self.touch else a.click)()
        self.pg.wait_for_url("**/p/**")
        return self

    def open(self, pid, text, find, wait=True):
        a = units(text[:text.index(find)])
        self.pg.goto(BASE + f"/p/{pid}?bloob={a}-{a + units(find)}", wait_until="load")
        return self.turned() if wait else self

    def turned(self, side="bloob"):
        self.pg.wait_for_function("(to) => { " + AT + " return !!(T && T._two && T._two.side() === to && !E.querySelector('.skribl-lift')); }", arg=side)
        return self

    def state(self):
        return self.pg.evaluate(STATE)

    def tab(self, side):
        """Their maker's name touched, where the other side is up."""
        t = self.pg.locator(".post-page [data-skribl-name]").first
        if self.state()["side"] != side:
            (t.tap if self.touch else t.click)()
        return self.turned(side)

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
    b = getattr(pw, os.environ.get("SOCIALBLOOBS_ENGINE", "chromium")).launch()

    # WRITTEN BY THE PAD ITSELF, each of them.
    pen = See(b, mira, **DESK)
    pen.pg.goto(BASE + "/skribl-pad")
    pen.pg.wait_for_function(waits.EDITOR_UP)

    def write(text, look=None):
        pen.pg.evaluate("(p) => { window.skriblSide && skriblSide('skribl', true); loadSkribl(p); }", drawing())
        pen.pg.wait_for_timeout(150)
        pen.pg.evaluate("() => skriblSide('bloob')")
        pen.pg.wait_for_function("() => !!window.SkriblSides && SkriblSides.side() === 'bloob' && !SkriblSides.moving()")
        pen.pg.evaluate("() => { SkriblSides.words.start(); SkriblSides.words.field.select(); }")
        pen.pg.keyboard.insert_text(text)
        pen.pg.wait_for_function("(t) => (bloob.kept() || {}).text === t", arg=text)
        kept = pen.pg.evaluate("async (l) => { if (l) await SkriblSides.words.look(l); await new Promise((ok) => setTimeout(ok, 350)); const b = bloob.kept(), as = await SkriblSides.writing(); return { v: 1, text: b.text, look: b.look, as }; }", look)
        assert kept["as"] and kept["text"] == text, str(kept)[:200]
        return kept

    poem = write(POEM, LOOKS["script"])
    H = post(poem, title="The way home")

    @part(1)
    def _():
        post(write(STORY, LOOKS["print"]), words="A long one")
        post_as(juno, {"words": "A kingfisher, and a kettle on the stove."})
        post({**write("The kingfisher and I\nkeep it between us", LOOKS["skribl"])}, "me", by=juno, title="Between us, and nobody else in the whole of this long town")
        for name, kw in (("a phone", {}), ("a desk", DESK), ("the narrowest phone", {"viewport": {"width": 320, "height": 640}, "is_mobile": True, "has_touch": True, "device_scale_factor": 2})):
            for th in ("light", "dark") if name != "the narrowest phone" else ("light",):
                s = See(b, juno, color_scheme=th, **kw).search("kingfisher")
                s.pg.wait_for_function("() => [...document.querySelectorAll('.fb-row img')].every((i) => i.complete)")
                rows = s.rows()
                z = s.pg.evaluate("() => { const t = (q) => { const e = document.querySelector(q); return e ? Math.round(e.getBoundingClientRect().top) : null; }; return { posts: t('#spPosts'), bloobs: t('#fbBloobs'), wide: document.documentElement.scrollWidth - innerWidth, page: getComputedStyle(document.body).backgroundColor, name: getComputedStyle(document.querySelector('#fbBloobs')).font === getComputedStyle(document.querySelector('#spPosts')).font }; }")
                at = f"{name} in {th}"
                check(f"on {at}: Bloobs under Posts in the same heading, a row each, newest first, and nothing past the page's side", z["posts"] < z["bloobs"] < rows[0]["row"][1] < rows[1]["row"][1] and z["name"] and z["wide"] <= 0 and len(rows) == 2 and rows[0]["mine"] is not None and rows[1]["mine"] is None, json.dumps([z, [r["row"] for r in rows]]))
                check(f"...each one link, the whole row, 76px or more to a finger, its picture whole at its start on {at}", all(r["links"] == 1 and r["on"] and r["row"][3] >= 75.5 and near(r["pic"]["w"], 72) and near(r["pic"]["h"], 72 * 486 / 650) and r["plate"][0] <= r["pic"]["w"] + .5 and r["plate"][1] <= r["pic"]["h"] + .5 and near(max(r["plate"][0] / r["pic"]["w"], r["plate"][1] / r["pic"]["h"]), 1, .03) and all(r[k]["l"] + r[k]["w"] <= r["row"][0] + r["row"][2] + .5 for k in ("line", "by")) for r in rows), json.dumps([[r["row"], r["pic"], r["plate"]] for r in rows])[:500])
                check(f"...the line at a name's size, two lines of it at most, with what was found in sight; whose it is on one line under it, on {at}", all(r["line"]["size"] == "17px" and r["line"]["h"] <= 47 and r["seen"] and r["mark"]["text"] == "kingfisher" and r["by"]["size"] == "15px" and r["by"]["h"] <= 21 and r["by"]["t"] >= r["line"]["t"] + r["line"]["h"] - 1 for r in rows) and rows[1]["line"]["h"] > 30, json.dumps([[r["line"], r["by"], r["seen"]] for r in rows])[:600])
                check(f"...hers says it is just for her, a lock before it, on one line, on {at}", rows[0]["mine"]["text"].strip() == "Just for you" and near(rows[0]["mine"]["h"], rows[1]["by"]["h"], 6) and rows[0]["mine"]["l"] + rows[0]["mine"]["w"] <= rows[0]["row"][0] + rows[0]["row"][2] + .5 and rows[0]["mine"]["w"] > 90 and rows[0]["title"]["l"] + rows[0]["title"]["w"] <= rows[0]["mine"]["l"] and rows[0]["label"].endswith("Just for you") and rows[1]["label"] == "\u201c\u2026down the hill to the kingfisher and asked the river for a drink, and it gave her one, and she drank it standing up.\u201d, on the back of Mira Lopez\u2019s drawing", json.dumps([[r["label"] for r in rows], rows[0]["title"], rows[0]["mine"], rows[0]["row"]]))
                page, r = rgb(z["page"]), rows[1]
                said = [round(contrast(rgb(r["line"]["color"]), page), 1), round(contrast(rgb(r["mark"]["color"]), rgb(r["mark"]["back"])), 1), round(contrast(rgb(r["by"]["color"]), page), 1), round(contrast(rgb(r["mark"]["back"]), page), 2)]
                check(f"...every word clear of its ground, and what is lit clear of the page, on {at}", said[0] >= 7 and said[1] >= 7 and said[2] >= 4.5 and said[3] >= 1.3, json.dumps(said))
                s.close()

    @part(2)
    def _():
        post_as(juno, {"payload": drawing(), "art": True, "title": "Moss, a study"})
        s = See(b, juno).search("")
        s.pg.wait_for_selector("[data-recent-none]:not([hidden])")
        heads = lambda: [h for h in s.pg.evaluate("() => [...document.querySelectorAll('.fp-sec')].filter((e) => e.getClientRects().length).map((e) => e.textContent)")]  # noqa: E731
        says = lambda: s.pg.evaluate("() => [...document.querySelectorAll('[data-gal-none]')].filter((e) => !e.hidden).map((e) => e.getAttribute('data-gal-none'))")  # noqa: E731
        got = {}
        for q in ("moss", "hears you", "zebra", "moss begins", ""):
            s.pg.evaluate("() => { window.__swap = new Promise((ok) => document.querySelector('[data-gal-swap]').addEventListener('gal:swap', ok, { once: true })); }")
            s.pg.fill("[data-gal-q]", q)
            s.pg.evaluate("() => window.__swap.then(() => true)")
            s.pg.wait_for_function("() => !document.querySelector('.gal-swap.is-out')")
            got[q] = [heads(), len(s.rows()), says(), s.pg.evaluate("() => location.search")]
        check("typed in the box, what drawings say on their backs comes with the rest and goes with it", got["moss"][:3] == [["Bloobs", "Drawings"], 1, []] and got["zebra"][1] == 0 and got[""][1] == 0 and got["moss begins"][3] == "?q=moss%20begins", json.dumps(got))
        check("...found by their words alone they are the drawings, and nothing says that there are none; with nothing at all it says so", got["hears you"][:3] == [["Bloobs"], 1, []] and got["moss begins"][:3] == [["Bloobs"], 1, []] and got["zebra"][0] == [] and got["zebra"][2] == ["search"], json.dumps(got))
        s.close()

    @part(3)
    def _():
        s = See(b, juno).search("moss begins")
        s.press()
        first = s.state()
        s.turned()
        s.pg.wait_for_timeout(700)
        z = s.state()
        check("a row pressed opens its post, which turns over to its words by itself: they are there whole, and neither they nor the drawing has begun to play", z["side"] == "bloob" and z["words"] == "idle" and z["drawing"] == "idle" and z["ms"] == 0 and len(z["lit"]) == 1 and s.pg.url.endswith(f"/p/{H}?bloob=20-31"), json.dumps([first, z]))
        s.close()
        # On the ink, in every style.
        for name, look in LOOKS.items():
            kept = poem if name == "script" else write(POEM, look)
            pid = H if name == "script" else post(kept, words=name)
            s = See(b, juno).open(pid, POEM, "moss")
            s.pg.wait_for_timeout(500)
            z = s.state()
            x, y, w, h = z["lit"][0]
            inside = s.pg.evaluate(INK, [x, y, w, h])
            # The ink either side of what is lit begins a letter's space away: nothing of "moss" is outside it, and nothing of its neighbours within.
            left, right = s.pg.evaluate(INK, [0, y, x, h]), s.pg.evaluate(INK, [x + w, y, z["view"][0] - x - w, h])
            pad = [round(inside[0] - x, 1), round(x + w - inside[1], 1)]
            check(f"the word that was found is lit where its ink is, to a pixel or two either side ({name})", len(z["lit"]) == 1 and all(.4 <= p <= 5 for p in pad) and (left or right) and (not left or x - left[1] > .8) and (not right or right[0] - x - w > .8) and h < 45, json.dumps([pad, z["lit"], inside, left, right]))
            s.close()
        # A part of a word, and one after what no hand has a letter for.
        text = "a \u2615\U0001f33f\u2615 b moss"
        pid = post(write(text, LOOKS["print"]), words="Coffee")
        box, ink = {}, {}
        for find in ("moss", "oss", "mos", "os", "b"):
            s = See(b, juno).open(pid, text, find)
            s.pg.wait_for_timeout(350)
            l, t, w, h = s.state()["lit"][0]
            box[find] = [round(l, 1), round(l + w, 1)]
            if find in ("moss", "b"):
                ink[find] = [round(v, 1) for v in s.pg.evaluate(INK, [l, t, w, h])]
            s.close()
        m = box["moss"]
        check("part of a word is lit and no more of it, counted past letters no hand has as a browser counts them", all(.4 <= ink[k][0] - box[k][0] <= 5 and .4 <= box[k][1] - ink[k][1] <= 5 for k in ink) and box["oss"][0] > m[0] + 8 and near(box["oss"][1], m[1]) and near(box["mos"][0], m[0]) and box["mos"][1] < m[1] - 5
              and near(box["os"][0], box["oss"][0]) and near(box["os"][1], box["mos"][1]) and box["b"][1] < m[0], json.dumps([box, ink]))
        s = See(b, juno).open(H, POEM, "never locked.\nShe hears")
        s.pg.wait_for_timeout(500)
        z = s.state()
        two = [s.pg.evaluate(INK, l) for l in z["lit"]]
        check("...found across a line's end, both its pieces are, each on its own line", len(z["lit"]) == 2 and z["lit"][1][1] > z["lit"][0][1] + z["lit"][0][3] - 3 and near(z["lit"][1][0], s.pg.evaluate(INK, [0, z["lit"][1][1], z["view"][0], z["lit"][1][3]])[0], 5) and all(two), json.dumps(z["lit"]))
        light = s.pg.evaluate("() => { const e = document.querySelector('.skribl-words-lit'), c = getComputedStyle(e), w = document.querySelector('.is-words'); return [c.backgroundColor, getComputedStyle(w).getPropertyValue('--words-chosen').trim(), c.pointerEvents]; }")
        check("...in the light chosen words have, and it takes no finger", rgb(light[0]) == rgb(light[1]) and light[2] == "none", json.dumps(light))
        s.close()

    @part(4)
    def _():
        s = See(b, juno).open(H, POEM, "moss")
        s.pg.evaluate("() => { " + AT + " const r = E.getBoundingClientRect(); window.__at = [r.left + r.width / 2, r.top + r.height * .8]; }")
        s.pg.touchscreen.tap(*s.pg.evaluate("() => window.__at"))
        s.pg.wait_for_function("() => { " + AT + " return P.state().state === 'playing'; }")
        z = s.state()
        check("a tap writes them out from the start, and what was lit is lit no more", z["words"] == "playing" and z["lit"] == [], json.dumps(z))
        s.tab("skribl")
        s.pg.wait_for_function("() => { " + AT + " return E._skriblInline.state().state === 'playing'; }")
        check("turned back to for the first time, the drawing plays by itself, as it does on its page", s.state()["drawing"] == "playing")
        s.pg.touchscreen.tap(*s.pg.evaluate("() => window.__at"))
        s.pg.wait_for_function("() => { " + AT + " return E._skriblInline.state().state === 'paused'; }")
        s.tab("bloob")
        s.tab("skribl")
        s.pg.wait_for_timeout(300)
        z = s.state()
        check("...and after that it is as it was left: held, it stays held", z["drawing"] == "paused" and z["lit"] == [], json.dumps(z))
        s.close()
        s = See(b, juno).open(H, POEM, "moss")
        s.pg.evaluate("() => { " + AT + " const o = W.row.querySelector('.own-line')._skScrub.o; o.start(); o.seek(.4); o.end(); }")      # (what a finger on their line calls: at rest it is put by, as a drawing's is, lib/quietline.js)
        s.pg.wait_for_function("() => { " + AT + " return P.playhead().ms > 100; }")
        check("gone to a place in them, they are lit no more either", s.state()["lit"] == [], json.dumps(s.state()))
        s.close()
        s = See(b, juno).open(H, POEM, "moss")
        s.tab("skribl")
        s.tab("bloob")
        z = s.state()
        check("only turned to the drawing and back, they are lit still", z["words"] == "idle" and len(z["lit"]) == 1, json.dumps(z))
        s.close()

    @part(5)
    def _():
        pid = post(write(SONG, LOOKS["print"]), words="A song")
        s = See(b, juno).open(pid, SONG, "goldfinch")
        s.pg.wait_for_timeout(500)
        z = s.state()
        y, h = z["lit"][0][1], z["lit"][0][3]
        check("found far down a song, its line is in view, with what comes before it over it", z["at"] > 300 and z["view"][1] * .2 < y < z["view"][1] * .5 and s.pg.evaluate(INK, z["lit"][0]) is not None, json.dumps([z["at"], z["lit"], z["view"]]))
        s.close()
        s = See(b, juno).open(pid, SONG, "Line 1 of a song\n")
        s.pg.wait_for_timeout(300)
        check("...and at its top, the paper is at its top", s.state()["at"] == 0)
        s.close()

    @part(6)
    def _():
        bare = {k: v for k, v in poem.items() if k != "as"}
        pid = post(bare, words="Plain")
        s = See(b, juno).open(pid, POEM, "moss begins")
        s.pg.wait_for_timeout(500)
        z = s.state()
        want = s.pg.evaluate("() => { " + AT + " const n = W.box.querySelector('.bw-plain').firstChild, r = document.createRange(), i = n.data.indexOf('moss begins'), v = W.view.getBoundingClientRect(); r.setStart(n, i); r.setEnd(n, i + 11); const q = r.getBoundingClientRect(); return [q.left - v.left, q.top - v.top, q.width, q.height]; }")
        check("words in plain letters are lit where the page has put them", z["plain"] and len(z["lit"]) == 1 and all(near(p, q, 1.5) for p, q in zip(z["lit"][0], want)), json.dumps([z["lit"], want]))
        s.pg.goto(BASE + f"/p/{pid}?bloob=0-0", wait_until="load")
        s.turned()
        z = s.state()
        check("...asked to open on them with none to light, the page does", z["side"] == "bloob" and z["lit"] == [], json.dumps(z))
        s.close()
        s = See(b, juno, reduced_motion="reduce").open(H, POEM, "moss")
        z = s.state()
        s.tab("skribl")
        s.pg.wait_for_timeout(400)
        check("with no motion wanted they are simply there, lit, and the drawing waits to be played", z["side"] == "bloob" and len(z["lit"]) == 1 and s.state()["drawing"] == "idle", json.dumps([z, s.state()]))
        s.close()
        s = See(b, juno)
        s.pg.route("**/lib/twosides.js*", lambda r: (s.pg.evaluate("() => document.querySelector('.post-page .skribl-inline').classList.add('is-wrapped')"), r.continue_()))
        s.open(H, POEM, "moss", wait=False)
        s.pg.wait_for_function("() => { " + AT + " return !!(T && T._two); }")
        s.pg.wait_for_timeout(900)
        z = s.state()
        s.pg.evaluate("() => document.querySelector('.post-page .skribl-inline').classList.remove('is-wrapped')")
        s.pg.wait_for_function("() => !document.querySelector('.post-page [data-skribl-name]').hidden")
        s.tab("bloob")
        w = s.state()
        check("one in its wrapping paper is not turned over by itself: it is opened first, and its words are lit when somebody turns to them", z["side"] == "skribl" and w["side"] == "bloob" and len(w["lit"]) == 1, json.dumps([z, w]))
        s.close()
        s = See(b, juno)
        s.pg.route("**/bloob.json", lambda r: r.abort())
        s.open(H, POEM, "moss")
        z = s.state()
        s.pg.unroute("**/bloob.json")
        s.tab("skribl")
        s.pg.wait_for_function("() => { " + AT + " return E._skriblInline.state().state === 'playing'; }")
        check("words that do not come say so on their paper, and the drawing is there, and plays", z["said"].startswith("The words didn\u2019t reach us.") and z["lit"] == [], json.dumps(z))
        s.close()
        s = See(b, juno)
        s.pg.goto(BASE + f"/p/{H}", wait_until="load")
        s.pg.wait_for_function("() => { " + AT + " return !!(T && T._two) && E._skriblInline.state().state === 'playing'; }")
        s.pg.wait_for_timeout(900)
        z = s.state()
        check("a post opened as any other opens on its drawing, which plays", z["side"] == "skribl" and z["drawing"] == "playing" and z["lit"] == [], json.dumps(z))
        s.close()
        pid = post(poem, "me", words="Kept")
        s = See(b, juno).open(pid, POEM, "moss", wait=False)
        s.pg.wait_for_function("() => document.querySelector('.post-page .skribl-inline').classList.contains('is-playing')")
        check("a post whose words are its maker's alone opens for anybody else as any post does: its drawing plays, and nothing is on its back", s.state() is None and s.pg.evaluate("() => document.querySelectorAll('[data-skribl-name], [data-skribl-two]').length") == 0)
        s.close()

    @part(7)
    def _():
        kept = {"v": 1, "text": "", "look": {}}
        made = [post({**kept, "text": f"a lapwing, the {i}th of them"}, words=f"n{i}") for i in range(23)][::-1]
        s = See(b, juno).search("lapwing")
        s.pg.locator(".sp-box .sp-all a").tap()
        s.pg.wait_for_url("**who=bloobs**")
        s.pg.wait_for_load_state("load")
        at = [len(s.rows()), s.pg.evaluate("() => document.querySelector('.top-title').textContent")]
        s.pg.locator("[data-gal-next]").tap()
        s.pg.wait_for_function("() => document.querySelectorAll('.fb-row').length > 20")
        got = s.pg.evaluate("() => [...document.querySelectorAll('.fb-go')].map((a) => a.getAttribute('href').split('?')[0].slice(3))")
        check("See all is a page of their rows under its own name, and Load more brings the rest in place, each once and in order", at == [20, "Bloobs"] and got == made and s.pg.evaluate("() => document.querySelector('[data-gal-next]').hidden"), json.dumps([at, len(got)]))
        s.pg.fill("[data-gal-q]", "a lapwing the 7th")
        s.pg.wait_for_function("() => document.querySelectorAll('.fb-row').length === 1")
        s.pg.fill("[data-gal-q]", "zebra")
        s.pg.wait_for_function("() => !document.querySelector('[data-gal-none=bloobs]').hidden")
        check("...a new search there is of them alone, and one that finds none says so", s.pg.evaluate("() => document.querySelector('[data-gal-none=bloobs]').textContent") == "No Bloob says that. Try fewer words." and "who=bloobs" in s.pg.url)
        s.close()
        s = See(b, juno, **DESK).search("lapwing the 5th")
        s.pg.focus("[data-gal-q]")
        for _i in range(6):
            s.pg.keyboard.press("Tab")
            if s.pg.evaluate("() => document.activeElement.classList.contains('fb-go')"):
                break
        ring = s.pg.evaluate("() => { const e = document.activeElement, c = getComputedStyle(e); return [e.className, c.outlineStyle, parseFloat(c.outlineWidth)]; }")
        s.pg.keyboard.press("Enter")
        s.pg.wait_for_url("**/p/**")
        s.turned()
        check("a keyboard reaches a row, sees that it has, and opens it", ring[0] == "fb-go" and ring[1] != "none" and ring[2] >= 1, json.dumps(ring))
        s.pg.go_back()
        s.pg.wait_for_url(re.compile(r"/search\?q=lapwing"))
        s.pg.wait_for_function("() => document.querySelectorAll('.fb-row').length === 1")
        s.pg.goto(BASE + "/search")
        s.pg.wait_for_selector("[data-recent]:not([hidden])")
        check("the way back is the search as it was, and the words searched are kept among the recent ones once a row of them was opened", s.pg.evaluate("() => [...document.querySelectorAll('.rs-words')].map((e) => e.textContent)") == ["lapwing the 5th"])
        s.close()

    pen.close()
    b.close()

print("\n8")
check("no page error, and nothing the page's own policy refused, in any of it", not ERRS, json.dumps(ERRS[:4]))
SRV.shutdown()
bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed" + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
sys.exit(1 if bad or not results else 0)
