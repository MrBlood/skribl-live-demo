"""A BLOOB POSTED: on its own, or in front of a drawing (FUTURE.md 6az, the second piece; the owner, Dec 31: "a bloob should post without art behind it. Also, you should be able
to post bloob first, with art behind it. Either way.").

   1. WHAT IS KEPT (skribl/bloobs.py front_of): alone, in front, or the drawing in front; never one just for its maker; told to whoever lists posts, and no word of one that is not.
   2. ON ITS OWN, FROM THE PAD: Post is there once something is written; the sheet asks nothing about a drawing; it is posted as tall as its words need, whatever the window.
   3. WHICH SIDE IS IN FRONT: the one begun first, until the round button says otherwise; the paper turns over and is never seen from behind; kept with the piece.
   4. MET ON HOME: already written, nothing of it fetched; a tap writes it out; its maker's name goes to the drawing, each way it can come.
   5. WHERE A POST PLAYS BY ITSELF (its own page, BloobToob) the words do; the page a link opens has them written, as it has a drawing drawn, and its Play writes them out; and
      with no motion wanted they stand written.
   6. ONE THAT GOES PAST ITS PAPER fades at its foot, and is all there once it is written.
   7. FOUND BY A SEARCH: its letters are lit, and nothing plays.
   8. A WEAK SIGNAL: words that did not come are asked for again; Add waits for the files that write them; a picture is never of nothing.
   9. THE OTHER PLACES A POST IS MET: a quote, a tile, a link's picture, the Studio.
  10. CHANGED, AND POSTED AGAIN: it opens on the side in front, its paper still its words' own; Make says what it holds. And one begun signed out is there when they have come in.
  11. FLIP, the same.
  12. no page error, and nothing the page's own policy refused.

A site of its own (harness/namesite.py), and nearly every post on it made by the editors themselves. BLOOBFRONT_ONLY=<n>[,<m>] runs those parts; BLOOBFRONT_ENGINE=webkit asks another engine.
"""
import base64
import io
import json
import math
import re

from namesite import (app, Asks, BASE, cookie, DESK, drawing, ERRS, Held, Image, juno, line, OWN, owner, PHONE, photo, Pen, post, Rows, See, still, sync_playwright, TALL, VIOLET, WIDE)  # noqa: F401
import skribl.bloobs as bloobs
import social.security as security
from skribl import describe_posts, list_drafts
from skribl.drafts import get_draft

R = Rows("BLOOBFRONT", __file__)
part, check = R.part, R.check
DOOR, PAD, FLIP = "/skribl-pad?side=bloob", "/skribl-pad", "/flip"
POEM = "The hill remembers\neveryone who sat on it\nand watched the moon."
SAID = "The hill remembers everyone who sat on it and watched the moon."
SIX = POEM + "\nAnd then it slept,\nits grass still warm\nwhere we had been."
TEN = SIX + "\nAnd the dark came down\nlike somebody's coat\nlaid over our knees,\nand nobody spoke."
LONG = "\n".join(f"Line {i} of a long one" for i in range(1, 27))
STILL = dict(PHONE, reduced_motion="reduce")

# `q` the post: `E` its paper, `W` its words, `P` their player, `L` the drawing's, `T` its maker's name.
AT = """const E = document.querySelector(q + ' .skribl-inline[data-skribl-id]') || document.querySelector('.canvas-wrap'), W = E && E.querySelector('.skribl-inline.is-words'), P = W && W._skriblInline, L = E && E._skriblInline,
  T = [...document.querySelectorAll(q + ' [data-skribl-name]')].find((e) => e.getClientRects().length), pill = E && E.querySelector('.skribl-inline-play');"""
STATE = """() => ({ up: !!W && !W.hidden, words: P ? P.state().state : null, at: P ? Math.round(P.state().elapsedMs) : 0, drawing: L ? L.state().state : null, says: pill ? pill.textContent.trim() : '', veil: pill ? +getComputedStyle(pill.parentElement).opacity : 0,
  label: E.getAttribute('aria-label') || '', name: T ? T.getAttribute('aria-label') : null, line: (() => { const l = [...document.querySelectorAll(q + ' .skribl-inline-line, ' + q + ' .skribl-inline-say, ' + q + ' #playerLine')].find((e) => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden'), m = l && (l.querySelector('.own-made') || l); return m ? m.textContent.trim() : ''; })() })"""


def ask(s, js, *a):
    return s.pg.evaluate("([q, ...a]) => { " + AT + " return (" + js + ")(...a); }", [s.q, *a])


def until(s, js, **kw):
    s.pg.wait_for_function("(q) => { " + AT + " return " + js + "; }", arg=s.q, polling=40, **kw)


def comes(s, js, ms=5000):
    """Whether it does, for a row that says so itself."""
    try:
        return until(s, js, timeout=ms) is None
    except Exception:  # noqa: BLE001 -- it did not
        return False


def paper(s, hide=""):
    """The paper as it is painted, `hide` some of what stands on it."""
    if hide:
        s.pg.evaluate("(h) => { const e = document.createElement('style'); e.id = 'hid'; e.textContent = h + ' { visibility: hidden !important; }'; document.head.appendChild(e); }", hide)
    r = ask(s, "() => { const r = E.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    im = Image.open(io.BytesIO(s.pg.screenshot(clip={"x": r[0], "y": r[1], "width": r[2], "height": r[3]}))).convert("L")
    if hide:
        s.pg.evaluate("() => document.getElementById('hid').remove()")
    return im


def dark(im, box=None, under=90):
    """How many dots of a picture are the words' own ink; `box`, in shares of it."""
    if box:
        im = im.crop([round(v * (im.height if i % 2 else im.width)) for i, v in enumerate(box)])
    return sum(im.histogram()[:under])


# ---- Somebody at an editor of their own ----------------------------------------------

UP = "() => !!(window.__skriblBoot && (window.__skriblBoot.pad || window.__skriblBoot.flip))"


class At(See):
    def go(self, path=DOOR, sides=True):
        self.pg.goto(BASE + path)
        self.pg.wait_for_function(UP)
        if sides:
            self.pg.evaluate("() => skriblLoadSides().then(() => 1)")
        return self

    def write(self, text):
        self.pg.evaluate("() => { SkriblSides.words.start(); SkriblSides.words.field.select(); }")
        self.pg.keyboard.insert_text(text)
        self.pg.wait_for_function("(t) => ((bloob.kept() || {}).text || '') === t", arg=text)
        self.pg.evaluate("() => document.activeElement && document.activeElement.blur()")
        return self

    def turn(self, side):
        self.pg.evaluate("(s) => skriblSide(s)", side)
        self.pg.wait_for_function("(s) => SkriblSides.side() === s && !SkriblSides.moving()", arg=side)
        return self

    def draw(self, high=0.7):
        r = self.pg.evaluate("() => { const r = (document.getElementById('canvas') || document.getElementById('pad')).getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
        at = lambda x, y: (r[0] + x * r[2], r[1] + y * r[3])      # noqa: E731
        self.pg.mouse.move(*at(.08, high))
        self.pg.mouse.down()
        for i in range(1, 19):
            self.pg.mouse.move(*at(.08 + .84 * i / 18, high - .22 * math.sin(i / 18 * math.pi)), steps=2)
        self.pg.mouse.up()
        self.pg.wait_for_function("() => (typeof strokes !== 'undefined' && strokes.length > 4) || (typeof frames !== 'undefined' && frames.some((f) => f.strokes.length))")
        self.pg.evaluate("() => { const d = document.getElementById('recordBtn'); if (d && document.body.classList.contains('recording')) d.click(); }")
        self.pg.wait_for_timeout(120)
        return self

    def sheet(self):
        """Its Post sheet, up, and everything on it here."""
        self.pg.evaluate("() => document.getElementById('postBtn').click()")
        self.pg.wait_for_function("""() => { const o = document.getElementById('postOverlay'), n = document.getElementById('postName'); return !o.hidden && !document.getElementById('postSheet').getAnimations().length
          && document.getElementById('postPreviewImg').complete && (bloob.alone() || !bloob.kept() || n && !n.hidden && (bloob.front() !== 'bloob' || !document.querySelector('.post-words').hidden)); }""")
        self.pg.wait_for_timeout(260)
        return self

    def over(self):
        """The round button, and the paper landed."""
        self.pg.evaluate("() => document.getElementById('postOver').click()")
        self.pg.wait_for_function("() => !document.getElementById('postPreview').getAnimations().length && !document.getElementById('postOver').hasAttribute('aria-busy') && document.querySelector('.post-words').hidden === (bloob.front() !== 'bloob')")
        self.pg.wait_for_timeout(60)
        return self

    def posted(self, title):
        self.pg.evaluate("(t) => { const i = document.getElementById('postTitleInput'); i.value = t; i.dispatchEvent(new Event('input', { bubbles: true })); }", title)
        self.pg.evaluate("() => document.getElementById('postSubmitBtn').click()")
        self.pg.wait_for_url("**/p/**")
        return self.pg.url.split("/p/")[1].split("?")[0].split("#")[0]


def kept(pid):
    """What the site has of a post's words: which side is in front, for whom, where the paper ends, and what of it is the editor's."""
    with app.app_context():
        sid = OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (pid,)).fetchone()[0]
        d = describe_posts([sid], viewer_id=owner[1])[sid]
        row = OWN.connect().execute("select b.front, b.who from skribl_post_bloobs b join skribl_posts p on p.id = b.post_id where p.public_id = ?", (sid,)).fetchone()
    return {"id": sid, "front": row[0] if row else None, "who": row[1] if row else None, "told": d["front"], "says": d["says"], "size": [d["canvas_w"], d["canvas_h"]], "sk": d}


with sync_playwright() as pw:
    b = getattr(pw, R.engine).launch()
    MADE = {}

    def made(kind):
        """A post made by the editor itself, once: alone, front, back, evening, six (six lines, on a paper of their own that was drawn on after), full (drawn on a computer first, then six
        lines put in front, which its square paper has room for over its foot only if they stand higher), long, flip."""
        if kind in MADE:
            return MADE[kind]
        s = At(b, juno, **(DESK if kind == "full" else PHONE))
        if kind in ("alone", "long"):
            s.go().write(LONG if kind == "long" else POEM)
        elif kind == "flip":
            s.go(FLIP).turn("bloob").write(POEM)
        elif kind in ("back", "full"):
            s.go(PAD).draw().turn("bloob").write(SIX if kind == "full" else POEM)
        else:
            s.go().write(SIX if kind == "six" else POEM).turn("skribl").draw()
        s.sheet()
        if kind == "full":
            s.over()
        if kind == "evening":
            s.pg.evaluate("() => { document.getElementById('postChoice-comes').click(); document.querySelector('[data-comes=evening]').click(); }")
            s.pg.wait_for_function("() => bloob.comes() === 'evening' && !document.querySelector('.post-words').hidden && !document.querySelector('.skribl-lift') && !document.getElementById('postName').classList.contains('is-away')")
            s.pg.wait_for_timeout(400)
        MADE[kind] = s.posted("A hill, " + kind)
        s.ctx.close()
        return MADE[kind]

    @part(1)
    def _():
        pen = Pen(b)
        w = pen.write(POEM, {"style": "skribl"})
        pen.close()
        NONE, LINES = dict(lines=[]), {}
        two = lambda *ink: {"playbackMode": "flip", "fps": 6, "frames": [dict(drawing(lines=i)["frames"][0]) for i in ink]}      # noqa: E731
        hill = [line(VIOLET, (.1, .7), (.5, .4), (.9, .7))]
        got = {}
        for n, front, kw in (("nothing said", None, NONE), ("the drawing said", "skribl", NONE), ("an empty Flip", "bloob", dict(NONE, more=two([], []))),
                             ("said so", "bloob", LINES), ("not said", None, LINES), ("the drawing, said", "skribl", LINES), ("nonsense said", "sideways", LINES),
                             ("a photo and no line", "bloob", dict(NONE, photo=photo())), ("a Flip's second page", "bloob", dict(NONE, more=two([], hill)))):
            pid, sid = post("One", {**w, **({"front": front} if front else {})}, **kw)
            k = kept(pid)
            got[n] = [k["front"], k["told"]]
        check("a Bloob posts with nothing drawn behind it, and is kept as alone, whatever was said of it; an empty Flip's too",
              [got[n] for n in ("nothing said", "the drawing said", "an empty Flip")] == [["alone", "alone"]] * 3, json.dumps(got))
        check("...in front of a drawing only where its maker said so; what nobody has heard of says nothing",
              [got[n][0] for n in ("said so", "not said", "the drawing, said", "nonsense said")] == ["bloob", None, None, None], json.dumps(got))
        check("...and a photo is a drawing behind it, and so is a line on any page of a Flip", [got[n][0] for n in ("a photo and no line", "a Flip's second page")] == ["bloob", "bloob"], json.dumps(got))

        p = {**drawing(), "bloob": {**w, "for": "me", "front": "bloob"}}
        a = Asks(juno).post("/posts", {"words": "Mine", "payload": p})
        k = kept(a["post"])
        with app.app_context():
            hers = describe_posts([k["id"]], viewer_id=juno[1])[k["id"]]
        check("words just for their maker are in front of nobody, whoever asks, and nobody is told how they begin", k["front"] is None and k["who"] == "me" and k["told"] is None and hers["front"] is None and hers["bloob"] == "me" and not k["says"] and not hers["says"], json.dumps([k["front"], k["told"], hers["front"], hers["bloob"]]))

        more = " ".join(f"word{i}" for i in range(120))
        long_, _ = post("Long", {**w, "text": more, "front": "bloob"})
        back, sid = post("Behind", {**w, "text": "A secret until it is turned", "as": None})
        k, h = kept(long_), kept(back)
        page = Asks(owner).page("/p/" + back)
        check("a page that lists posts is told how one in front begins, on one line, no longer than it is said aloud; and of one that is not in front, not a word",
              k["says"].startswith("word0 word1 ") and k["says"].endswith("\u2026") and 200 < len(k["says"]) <= bloobs.SAID + 1 and "\n" not in k["says"] and h["says"] is None and "A secret" not in page, json.dumps([k["says"][-40:], len(k["says"]), h["says"], "A secret" in page]))

        # Where the column has not come yet (a deploy between its code and its migration).
        was = bloobs._keeps
        try:
            bloobs._keeps = lambda c: c != "front" and was(c)
            pid, sid = post("Before the column", {**w, "front": "bloob"})
            k = kept(pid)
            with app.app_context():
                mine = bloobs.read_bloob(sid, viewer_id=juno[1])
            page = Asks(owner).page("/p/" + pid)
        finally:
            bloobs._keeps = was
        check("where the site's table has no such column yet, a post with words is made and read as ever, its drawing in front", k["told"] is None and k["front"] is None and k["who"] == "all" and mine["front"] == "skribl" and "data-front" not in page and "data-skribl-name" in page, json.dumps([k["told"], k["who"], mine.get("front")]))

        pid, sid = post("To change", {**w, "front": "bloob"})
        one = Asks(juno).post(f"/p/{pid}/edit", {"payload": drawing()})
        a_ = kept(pid)
        Asks(juno).post(f"/p/{pid}/edit", {"payload": {**drawing(), "bloob": {**w, "for": "all", "front": "skribl"}}})
        b_ = kept(pid)
        Asks(juno).post(f"/p/{pid}/edit", {"payload": {**drawing(lines=[]), "bloob": {**w, "for": "all"}}})
        c_ = kept(pid)
        check("a change that says nothing of the words leaves them in front; one that does puts them where it says; and one whose drawing is gone is its words alone", one.get("ok") and [x["front"] for x in (a_, b_, c_)] == ["bloob", None, "alone"], json.dumps([one, a_["front"], b_["front"], c_["front"]]))

        alone, _ = post("On its own", dict(w), lines=[])
        front, _ = post("In front", {**w, "front": "bloob"})
        t = {n: re.search(r'<article[^>]*data-post="%s".*?</article>' % p_, Asks(owner).page("/?feed=everyone"), re.S).group(0) for n, p_ in (("alone", alone), ("front", front))}
        has = {n: ["data-skribl-name" in x, "data-skribl-words" in x, bool(re.search(r"data-skribl-name[^>]*\sdata-front[\s>]", x)), "db-pen" in x, "writes itself" in x] for n, x in t.items()}
        check("its card: alone, no name to turn it over, and it says it writes itself; in front of a drawing, its maker's name; and on both the pen to draw back with", has == {"alone": [False, True, False, True, True], "front": [True, False, True, True, True]}, json.dumps(has))

    LOOK = """() => { const q = (s) => document.querySelector(s), seen = (e) => !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden', i = q('#postPreviewImg'), f = q('#postFoot').getBoundingClientRect(), s = q('#postSheet').getBoundingClientRect(), last = [...document.querySelectorAll('#postSheet .post-field')].filter(seen).map((e) => e.getBoundingClientRect().bottom).sort((a, b) => b - a)[0];
      return { rows: ['#postTitleInput', '#postOver', '#postItsBloob', '#postComes', '.post-tell', '.post-speed', '.post-plays', '#postWrap', '#postName'].filter((x) => seen(q(x))), choices: [...document.querySelectorAll('.post-choice')].filter(seen).length, src: i.src, shape: i.naturalWidth / i.naturalHeight, frame: q('#postPreview').clientWidth / q('#postPreview').clientHeight,
        slack: f.top - last, hidden: q('#postSheet').scrollHeight - q('#postSheet').clientHeight, top: s.top, foot: innerHeight - s.bottom }; }"""

    def pic(src):
        import base64
        return Image.open(io.BytesIO(base64.b64decode(src.split(",")[1]))).convert("L")

    @part(2)
    def _():
        s = At(b, juno, **PHONE).go()
        on = lambda: s.pg.evaluate("() => { const b = document.getElementById('postBtn'); return !b.disabled && !b.hasAttribute('data-waiting') && getComputedStyle(b).pointerEvents !== 'none'; }")      # noqa: E731
        a = on()
        s.write(POEM)
        c = on()
        s.pg.evaluate("() => { SkriblSides.words.start(); SkriblSides.words.field.select(); }")
        s.pg.keyboard.press("Delete")
        s.pg.wait_for_function("() => !bloob.kept()")
        d = on()
        check("on the Pad's own page Post is off with nothing written, on once something is, and off again when it is all gone", [a, c, d] == [False, True, False], json.dumps([a, c, d]))
        s.write(POEM).sheet()
        x = s.pg.evaluate(LOOK)
        im = pic(x["src"])
        check("its sheet asks for a title and nothing of a drawing: no speed, no plays, no side in front, no way to come, nobody to keep it from, nothing to describe, no paper to wrap it", x["rows"] == ["#postTitleInput"] and x["choices"] == 0, json.dumps({k: v for k, v in x.items() if k != "src"}))
        check("...it is only as tall as that, and all of it in sight", 0 <= x["slack"] <= 44 and x["hidden"] <= 1 and x["foot"] <= 1 and x["top"] > 200, json.dumps({k: v for k, v in x.items() if k != "src"}))
        check("...and its picture is the words on their paper, in its shape", dark(im) > 900 and abs(x["shape"] - x["frame"]) < .02 and dark(im, (0, 0, 1, .12)) == 0, json.dumps([dark(im), x["shape"], x["frame"]]))
        MADE["alone"] = s.posted("A hill, alone")
        s.ctx.close()
        sizes = {"a phone": kept(MADE["alone"])["size"]}
        # A window there is hardly any room in, and a computer; and words that do not fit the paper they were written on.
        for n, kw, text in (("a low window", dict(PHONE, viewport={"width": 402, "height": 520}), TEN), ("a tall one", PHONE, TEN), ("a computer", DESK, SIX)):
            s = At(b, juno, **kw).go().write(text)
            s.pg.wait_for_timeout(700)
            seen = s.pg.evaluate("() => { const v = document.querySelector('#bloobPaper .bl-view'); return v.scrollHeight - v.clientHeight; }")
            pid = s.sheet().posted("Lines, " + n)
            sizes[n] = kept(pid)["size"] + [seen]
            s.ctx.close()
        tall = {n: v[1] / v[0] for n, v in sizes.items()}
        check("it is posted as tall as its words ask, whatever the window they were written in had room for", sizes["a low window"][2] > 20 and sizes["a tall one"][2] <= 1 and abs(tall["a low window"] - tall["a tall one"]) < .01 and tall["a tall one"] > tall["a phone"] + .05 and .4 < tall["a computer"] < 1.2, json.dumps([sizes, tall]))
        sid = kept(MADE["alone"])["id"]
        with app.test_client() as c:
            body = c.get(f"/api/skribls/{sid}", base_url=BASE).get_json()
        p = body.get("skribl") or body.get("payload") or body
        check("...and the drawing it goes with says so, and whose paper it is", p["canvasSize"]["cssHeight"] == sizes["a phone"][1] and p.get("grows") == 1 and "bloob" not in p, json.dumps([p["canvasSize"], p.get("grows"), sorted(p)[:30]]))
        # Inside a post.
        s = See(b, juno, **PHONE)
        s.pg.goto(BASE + "/skribl-pad?compose=1&bloob=1&side=bloob")
        s.pg.wait_for_function(UP)
        s.pg.evaluate("() => skriblLoadSides().then(() => 1)")
        said = lambda: s.pg.evaluate("() => { document.getElementById('postBtn').click(); const t = document.getElementById('toast') || document.querySelector('.toast'); return [(t && t.textContent || '').trim(), document.getElementById('postOverlay').hidden]; }")      # noqa: E731
        a = said()
        s.pg.evaluate("() => skriblSide('skribl')")
        s.pg.wait_for_function("() => SkriblSides.side() === 'skribl' && !SkriblSides.moving()")
        c = said()
        check("inside a post, Add with nothing there says what is missing, of the side that is up", a == ["Write something first, then Add", True] and c == ["Draw something first, then Add", True], json.dumps([a, c]))
        s.ctx.close()

    SIDE = """() => { const q = (s) => document.querySelector(s), o = q('#postOver'), r = (e) => { const c = e.getBoundingClientRect(); return [c.left, c.top, c.right, c.bottom]; }, v = (e) => !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== 'hidden';
      return { front: bloob.front(), button: v(o), says: v(o) ? o.querySelector('b').textContent : null, label: v(o) ? o.getAttribute('aria-label') : null, words: !!q('.post-words') && !q('.post-words').hidden, name: v(q('#postName')) ? q('#postName').getAttribute('aria-label') : null,
        at: v(o) ? r(o.firstElementChild) : null, pic: r(q('#postPreview')), wide: document.documentElement.clientWidth, appear: (q('#postComesLabel') || {}).textContent, hint: q('#postItsBloobHint').textContent, wrap: v(q('#postChoice-wrap')), kept: (bloob.kept() || {}).front || null }; }"""

    @part(3)
    def _():
        got = {}
        for where, kw in (("a phone", PHONE), ("a computer", DESK)):
            s = At(b, juno, **kw).go().write(POEM).turn("skribl").draw().sheet()
            x = s.pg.evaluate(SIDE)
            got[where] = x
            check(f"{where}: words begun first are in front, and so the sheet has them, on the drawing that is behind them",
                  x["front"] == "bloob" and x["button"] and x["says"] == "Bloob" and x["words"] and x["name"] == "See what Juno drew" and x["kept"] is None, json.dumps(x))
            o, p = x["at"], x["pic"]
            check(f"{where}: ...the button is round, a finger's size, beside the picture and over none of it, and both are whole", abs((o[2] - o[0]) - (o[3] - o[1])) < 1 and o[2] - o[0] >= 44 and o[2] <= p[0] and o[0] >= 0 and p[2] <= x["wide"] and p[2] - p[0] > 150, json.dumps([o, p]))
            # THE PAPER TURNED OVER, each half of it held, and looked at from its beginning to its end.
            t = s.pg.evaluate("""async () => { const f = document.getElementById('postPreview'), w = document.querySelector('.post-words'), out = [], wait = (p) => new Promise((ok) => (function go() { const v = p(); if (v) ok(v); else setTimeout(go, 4); })());
              document.getElementById('postOver').click();
              for (let half = 0; half < 2; half++) { const a = await wait(() => f.getAnimations().find((x) => !x.__seen)); a.__seen = true; a.pause(); const end = a.effect.getComputedTiming().endTime;
                for (let k = 0; k <= 10; k++) { a.currentTime = end * k / 10.01; out.push([half, new DOMMatrix(getComputedStyle(f).transform).m11, w.hidden]); }
                a.finish(); }
              await wait(() => !f.getAnimations().length); out.push([2, new DOMMatrix(getComputedStyle(f).transform).m11, w.hidden]); return out; }""")
            y = s.pg.evaluate(SIDE)
            m = [[v[1] for v in t if v[0] == h] for h in (0, 1)]
            check(f"{where}: pressed, the paper turns over: it is never seen from behind, and one side gives way to the other on its edge",
                  min(m[0] + m[1]) >= -.001 and m[0] == sorted(m[0], reverse=True) and m[1] == sorted(m[1]) and m[0][0] > .99 and m[0][-1] < .05 and m[1][0] < .05 and m[1][-1] > .99 and abs(t[-1][1] - 1) < .001
                  and [{v[2] for v in t if v[0] == h} for h in (0, 1, 2)] == [{False}, {True}, {True}], json.dumps([[round(v, 2) for v in x] for x in m] + [t[-1]]))
            check(f"{where}: ...and then the drawing is in front, and everything on the sheet says so", y["front"] == "skribl" and y["says"] == "Drawing" and not y["words"] and y["kept"] == "skribl" and y["name"] == "Read what Juno wrote" and x["label"] != y["label"]
                  and x["appear"].startswith("Your drawing appears") and y["appear"].startswith("Words appear") and "first" in x["hint"] and "first" not in y["hint"], json.dumps([y, x["appear"], x["hint"]]))
            if where == "a phone":
                s.pg.evaluate("() => SkriblPostSheet.current.close()")
                s.pg.wait_for_timeout(1500)
                s.pg.reload()
                s.pg.wait_for_function(UP)
                s.pg.wait_for_function("() => !!bloob.kept() && strokes.length > 4")
                z = s.pg.evaluate("() => [bloob.front(), bloob.kept().front]")
                check("what was picked is kept with the piece, and is there when the page is opened again", z == ["skribl", "skribl"], json.dumps(z))
            s.ctx.close()
        s = At(b, juno, **PHONE).go(PAD).draw().turn("bloob").write(POEM).sheet()
        x = s.pg.evaluate(SIDE)
        check("a drawing begun first is in front, as every drawing was, and its words are its back", x["front"] == "skribl" and x["says"] == "Drawing" and not x["words"] and x["name"] == "Read what Juno wrote", json.dumps(x))
        was = x["wrap"]
        s.over()
        y = s.pg.evaluate(SIDE)
        s.pg.evaluate("() => document.querySelector('#postItsBloobSeg [data-who=me]').click()")
        s.pg.wait_for_function("() => document.querySelector('.post-words').hidden && !document.getElementById('postPreview').getAnimations().length && !document.getElementById('postOver').getAnimations().length")
        z = s.pg.evaluate(SIDE)
        s.pg.evaluate("() => document.querySelector('#postItsBloobSeg [data-who=all]').click()")
        s.pg.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.getElementById('postPreview').getAnimations().length")
        w_ = s.pg.evaluate(SIDE)
        check("its words put in front, nothing wraps what shows before Play; the drawing in front again, it can be", y["front"] == "bloob" and y["words"] and was and not y["wrap"] and not w_["wrap"], json.dumps([was, y["wrap"], w_["wrap"]]))
        check("just for its maker, they are in front of nobody: the paper is turned back, and nothing asks which side; for everybody again, they are where they were", z["front"] == "skribl" and not z["button"] and not z["words"] and w_["front"] == "bloob" and w_["button"] and w_["words"], json.dumps([z, w_]))
        s.ctx.close()
        s = At(b, juno, **PHONE).go().write(POEM).turn("skribl").draw().sheet()      # (a wide paper: what the button's place is kept out of)
        pics = [s.pg.evaluate(SIDE)]
        for who in ("me", "all"):
            s.pg.evaluate("(w) => document.querySelector('#postItsBloobSeg [data-who=' + w + ']').click()", who)
            s.pg.wait_for_function("(h) => document.querySelector('.post-words').hidden === h && !document.getElementById('postPreview').getAnimations().length && !document.getElementById('postOver').getAnimations().length", arg=who == "me")
            pics.append(s.pg.evaluate(SIDE))
        check("...and the picture stays where it is through all of that, the button's place beside it", [x["button"] for x in pics] == [True, False, True] and pics[0]["pic"] == pics[1]["pic"] == pics[2]["pic"], json.dumps([[x["button"], x["pic"]] for x in pics]))
        # IN THE EVENING the picture is the night to its very edge and round its corners: the day's, under it, showed as a light hair there (three dots to a px, as an iPhone has them).
        v = At(b, juno, **{**PHONE, "device_scale_factor": 3}, color_scheme="dark").go()
        v.pg.evaluate("() => { const e = [...document.querySelectorAll('[data-bg]')].find((e) => /f6f2ea/i.test(e.getAttribute('data-bg'))); if (e) e.click(); else bgColor = '#f6f2ea'; }")
        v.write(POEM).turn("skribl").draw().sheet()
        v.pg.evaluate("() => { document.getElementById('postChoice-comes').click(); document.querySelector('[data-comes=evening]').click(); }")
        v.pg.wait_for_function("() => bloob.comes() === 'evening' && !document.querySelector('.post-words').hidden && !document.querySelector('.skribl-lift') && !document.getElementById('postName').classList.contains('is-away')")
        v.pg.wait_for_timeout(500)
        r = v.pg.evaluate("() => { document.getElementById('postName').style.visibility = 'hidden'; const c = document.getElementById('postPreview').getBoundingClientRect(); return [c.left, c.top, c.width, c.height, bgColor]; }")
        im = Image.open(io.BytesIO(v.pg.screenshot(clip={"x": r[0], "y": r[1], "width": r[2], "height": r[3]}))).convert("L")
        m, mid = 22 * 3, dark(im, (.2, .1, .8, .9), 75)      # (a corner is 15px round)
        corners = [sum(im.crop((x, y, x + m, y + m)).histogram()[75:]) for x, y in ((0, 0), (0, im.height - m), (im.width - m, im.height - m))]      # (a star stands in the fourth)
        check("in the evening its picture is the night to its edge, and no light hair of the day goes round its corners", r[4].lower() == "#f6f2ea" and mid > 9000 and sum(corners) == 0, json.dumps([r[4], mid, corners]))
        v.ctx.close()
        # JUST FOR THEIR MAKER, AND THEN THE DRAWING IS GONE: they are all there is to post, and that is said.
        s.pg.evaluate("() => { document.querySelector('#postItsBloobSeg [data-who=me]').click(); SkriblPostSheet.current.close(); }")
        s.pg.wait_for_timeout(700)
        was = s.pg.evaluate("() => bloob.who()")
        s.pg.evaluate("() => { window.__kept = strokes.slice(); strokes.length = 0; hasContent = false; }")
        s.sheet()
        m = s.pg.evaluate("() => { const l = document.getElementById('postBloobWas'); return [bloob.alone(), bloob.who(), l.getClientRects().length > 0, l.textContent]; }")
        s.pg.evaluate("() => { SkriblPostSheet.current.close(); strokes.push(...window.__kept); hasContent = true; }")
        s.pg.wait_for_timeout(700)
        s.sheet()
        n = s.pg.evaluate("() => { const l = document.getElementById('postBloobWas'), w = [l.getClientRects().length > 0, bloob.who()]; document.querySelector('#postItsBloobSeg [data-who=all]').click(); return w; }")
        s.pg.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.getElementById('postPreview').getAnimations().length")
        check("words kept just for their maker, with their drawing taken away, are not posted for everybody without a word: the sheet says it", was == "me" and m[:3] == [True, "all", True] and "just for you" in m[3] and n == [False, "me"], json.dumps([was, m, n]))
        MADE["back front"] = s.posted("A hill, its words put in front")
        s.ctx.close()
        check("...and that is how it is posted", kept(MADE["back front"])["front"] == "bloob", json.dumps(kept(MADE["back front"])["front"]))

    def home(kind, **kw):
        s = See(b, owner, **{**PHONE, **kw})
        s.home(made(kind), ready=False)
        until(s, "E && E.querySelector('img') && E.querySelector('img').complete && E.querySelector('img').naturalWidth > 0")
        s.pg.wait_for_timeout(200)
        return s

    def tap(s):
        r = ask(s, "() => { const r = E.getBoundingClientRect(); return [r.left + r.width / 2, r.top + Math.min(60, r.height / 3)]; }")
        (s.pg.touchscreen.tap if s.touch else s.pg.mouse.click)(*r)

    PILL = "() => { const r = pill.getBoundingClientRect(), e = E.getBoundingClientRect(); return [(r.left - e.left) / e.width, (r.top - e.top) / e.height, (r.right - e.left) / e.width, (r.bottom - e.top) / e.height]; }"

    @part(4)
    def _():
        for kind, what in (("alone", "on its own"), ("front", "in front"), ("six", "six lines, in front"), ("full", "on a paper they fill"), ("back front", "put in front of a tall drawing")):
            if kind == "back front" and kind not in MADE:
                continue
            s = home(kind)
            a = ask(s, STATE)
            im, at = paper(s, ".skribl-inline-veil, .skribl-name"), ask(s, PILL)
            check(f"{what}: on Home it is already written, and says it writes itself, where there is none of its words", a["says"] == "writes itself" and a["veil"] == 1 and not a["up"] and dark(im) > 900 and dark(im, at) == 0 and 0 < at[0] and at[2] < 1 and at[3] < 1, json.dumps([a, dark(im), dark(im, at), at]))
            if kind in ("alone", "front"):
                check(f"{what}: ...heard as it is read, and then what a press does", a["label"] == f"{SAID} Play Juno’s Bloob", a["label"])
                check(f"{what}: ...and nothing of it has been asked for yet", not s.asked, json.dumps(s.asked))
            if kind == "alone":
                tap(s)
                until(s, "P && P.state().state === 'playing' && P.state().elapsedMs > 500")
                c = ask(s, STATE)
                early = dark(paper(s))
                check("a tap writes it out, from nothing, and its line says how long it was written in", c["up"] and early < dark(im) / 3 and c["line"].startswith("Written in ") and c["drawing"] == "idle", json.dumps([c, early]))
                with s.pg.expect_request(lambda r: r.method == "POST" and "/like" in r.url) as sent:
                    s.pg.evaluate("(q) => document.querySelector(q + ' .lk-heart').click()", s.q)
                h, now = sent.value.post_data_json or {}, ask(s, STATE)["at"]
                s.pg.wait_for_timeout(200)
                dots = ask(s, "() => P.marks()")
                check("...and a heart given as it is written is given at that moment of it, its dot on that line", isinstance(h.get("at_ms"), (int, float)) and c["at"] - 5 <= h["at_ms"] <= now + 5 and len(dots) == 1 and dots[0]["ms"] == h["at_ms"], json.dumps([h, c["at"], now, dots]))
            if kind in ("alone", "six", "full"):
                if kind != "alone":
                    tap(s)
                    until(s, "P && P.state().state === 'playing'")
                ask(s, "() => P.seek(1e9)")
                until(s, "P.state().state !== 'playing'")
                s.pg.wait_for_timeout(300)
                end = dark(paper(s, ".skribl-inline-veil, .skribl-name"))
                check(f"{what}: ...and written, it is there as it was met, every dot of it where its picture had it", abs(end / dark(im) - 1) < .12 and (kind != "alone" or not ask(s, "() => !!T")), json.dumps([dark(im), end]))
            if kind == "front":
                tap(s)
                until(s, "P && P.state().state === 'playing'")
                away = ask(s, "() => T.classList.contains('is-away')")
                ask(s, "() => P.seek(1e9)")
                until(s, "P.state().state !== 'playing' && !T.classList.contains('is-away') && !T.getAnimations({ subtree: true }).length")
                check("in front of a drawing its maker's name steps aside while it is written, and is written last", away, json.dumps(ask(s, STATE)))
                ask(s, "() => T.click()")
                until(s, "W.hidden && !E.querySelector('.skribl-lift')")
                s.pg.wait_for_timeout(300)
                c = ask(s, STATE)
                check("the name goes to the drawing that was behind it, which is called what it is, and plays", c["name"] == "Read what Juno wrote" and "Juno’s drawing" in c["label"] and c["label"].endswith("Play"), json.dumps(c))
                tap(s)
                until(s, "L.state().state === 'playing'")
                check("...and a tap on that draws it", ask(s, STATE)["words"] != "playing", json.dumps(ask(s, STATE)))
            s.close()
        # Straight to the drawing, from a card nobody has played; and in the evening, whose ground is the night's.
        for kind in ("front", "evening"):
            s = home(kind)
            g = ask(s, "() => E.classList.contains('is-says-dark')")
            ask(s, "() => T.click()")
            s.pg.wait_for_timeout(90)
            mid = ask(s, STATE)
            until(s, "W && W.hidden && !E.querySelector('.skribl-lift')")
            s.pg.wait_for_timeout(420)
            a = ask(s, STATE)
            h = ask(s, "() => E.classList.contains('is-says-dark')")
            check(f"{kind}: the name alone takes a card that is at rest to its drawing, whose button says how long it was drawn in, and not before that button is out of sight",
                  a["says"].startswith("drawn in ") and a["veil"] == 1 and mid["says"] in ("writes itself", "") , json.dumps([mid, a]))
            if kind == "evening":
                check("...and the button's glass is the night's over the night, and the day's over the drawing", g and not h, json.dumps([g, h]))
            s.close()
        # A PAPER'S EDGE IS WHAT IS ON IT, on a dark page at night: no light frame round the sky, at rest, as it is written, or where a drawing in front is turned to its words.
        def rim(s, over=150):
            im = paper(s, ".skribl-name")
            e = Image.new("L", im.size, 0)
            e.paste(im)
            n = max(2, round(3 * im.width / ask(s, "() => E.getBoundingClientRect().width")))
            e.paste(0, (n, n, im.width - n, im.height - n))
            return sum(e.histogram()[over:])
        s = home("evening", color_scheme="dark")
        a = rim(s)
        tap(s)
        until(s, "P && P.state().state === 'playing'")
        s.pg.wait_for_timeout(500)
        c = rim(s)
        s.close()
        pen = Pen(b)
        pid, _sid = post("Night on the other side", {**pen.write(POEM, {"style": "skribl"}), "comes": "evening"})
        pen.close()
        s = See(b, owner, **PHONE, color_scheme="dark").home(pid)
        until(s, "E && E.querySelector('img') && E.querySelector('img').complete && T")
        d = rim(s)
        s.press("bloob")
        s.pg.wait_for_timeout(700)
        e = rim(s)
        check("...at night its paper's edge is the night's: no light frame round it, at rest, as it is written, or where its drawing is in front", a < 9 and c < 9 and e < 9 and d > 900, json.dumps([a, c, e, d]))
        s.close()

    @part(5)
    def _():
        for kind in ("alone", "front"):
            pid, sid = made(kind), kept(made(kind))["id"]
            for where, kw in (("its own page", {}), ("BloobToob", {}), ("a link's page", {})):
                s = See(b, owner, **PHONE)
                s.pg.goto(BASE + {"its own page": "/p/" + pid, "BloobToob": "/watch?show=everyone&start=" + pid, "a link's page": "/s/" + sid}[where])
                s.q = {"its own page": ".post-page", "BloobToob": f'.wt-slide .post-card[data-post="{pid}"]', "a link's page": "body"}[where]
                if where == "a link's page":
                    until(s, "P && !W.hidden")
                    s.pg.wait_for_timeout(300)
                    a = ask(s, STATE)
                    check(f"{kind}, {where}: it is there written, as a drawing's has the drawing", a["up"] and a["words"] == "idle" and dark(paper(s)) > 900, json.dumps(a))
                    s.pg.evaluate("() => document.getElementById('playerPlayBtn').click()")
                until(s, "P && P.state().state === 'playing' && P.state().elapsedMs > 300")
                a = ask(s, STATE)
                check(f"{kind}, {where}: it writes itself, and the drawing behind it does not stir", a["up"] and a["words"] == "playing" and a["drawing"] in (None, "idle") and a["line"].startswith("Written in") and (a["name"] is None) == (kind == "alone"), json.dumps(a))
                s.close()
        for kind in ("alone", "front"):
            pid, sid = made(kind), kept(made(kind))["id"]
            s = See(b, owner, **STILL)
            s.pg.goto(BASE + "/p/" + pid)
            s.q = ".post-page"
            until(s, "E && E.querySelector('img') && E.querySelector('img').complete")
            s.pg.wait_for_timeout(700)
            a = ask(s, STATE)
            lines = s.pg.evaluate("() => [...document.querySelectorAll('.post-page .skribl-inline-line')].filter((e) => e.getClientRects().length).map((e) => [getComputedStyle(e).visibility, e.getBoundingClientRect().height > 20, [...e.querySelectorAll('*')].filter((x) => x.getClientRects().length && getComputedStyle(x).visibility !== 'hidden').length])")
            check(f"{kind}: no motion wanted, its own page has it written, and nothing under it is said of the drawing", not a["up"] and a["says"] == "writes itself" and lines == [["hidden", True, 0]], json.dumps([a, lines]))
            tap(s)
            until(s, "P && P.state().state === 'playing'")
            check("...and a tap writes it all the same", ask(s, STATE)["line"].startswith("Written in"), json.dumps(ask(s, STATE)))
            s.close()
            s = See(b, owner, **STILL)
            s.q = "body"
            s.pg.goto(BASE + "/s/" + sid)
            until(s, "P && !W.hidden")
            s.pg.wait_for_timeout(200)
            a = ask(s, STATE)
            check(f"{kind}: ...and so has a link's page, its words there to be read and not a picture of them", a["up"] and a["words"] == "idle" and a["drawing"] in (None, "idle") and s.pg.evaluate("() => !document.getElementById('playerFront') && document.querySelector('.skribl-words-lines').textContent.startsWith('The hill remembers')"), json.dumps(a))
            s.close()

    @part(6)
    def _():
        s = home("long")
        im, at = paper(s, ".skribl-inline-veil, .skribl-name"), ask(s, PILL)
        r = ask(s, "() => { const r = E.getBoundingClientRect(); return [r.width, r.height]; }")
        rows = [dark(im, (0, y / 40, 1, (y + 1) / 40)) for y in range(40)]
        full = sorted(rows[4:28])[len(rows[4:28]) // 2:]
        under = dark(im, (0, at[1], 1, 1))
        check("one that goes on past its paper is 9:16 at the tallest, and goes to nothing at its foot, where the button is", abs(r[1] / r[0] - 16 / 9) < .01 and under == 0 and min(full) > 20 and dark(im, (0, .6, 1, .75)) > 200, json.dumps([r, under, rows]))
        tap(s)
        until(s, "P && P.state().state === 'playing'")
        ask(s, "() => P.seek(1e9)")
        until(s, "P.state().state !== 'playing' && !P.state().racing")      # (so many words are written in over a few frames)
        z = ask(s, "() => { const v = W.querySelector('.skribl-words-view'); v.scrollTop = v.scrollHeight; return [v.scrollHeight - v.clientHeight, W.querySelector('.skribl-words-lines').textContent.includes('Line 26 of a long one')]; }")
        s.pg.wait_for_timeout(200)
        check("...written, it is all there to scroll to, its last line as dark as its first", z[0] > 100 and z[1] and dark(paper(s, ".skribl-inline-veil"), (0, .78, 1, .97)) > 150, json.dumps([z, dark(paper(s), (0, .78, 1, .97))]))
        s.close()

    @part(7)
    def _():
        i = LONG.index("Line 24")
        for kind, at in (("alone", "4-8"), ("full", "19-27"), ("long", f"{i}-{i + 7}")):
            s = See(b, owner, **PHONE)
            s.pg.goto(BASE + f"/p/{made(kind)}?bloob={at}")
            s.q = ".post-page"
            until(s, "W && !W.hidden")
            s.pg.wait_for_timeout(500)
            a = ask(s, STATE)
            lit = ask(s, "() => { const e = E.getBoundingClientRect(); return [...W.querySelectorAll('.skribl-words-lit')].map((x) => x.getBoundingClientRect()).map((r) => [(r.left - e.left) / e.width, (r.top - e.top) / e.height, (r.right - e.left) / e.width, (r.bottom - e.top) / e.height]); }")
            im = paper(s)
            # (How far what is lit stands from the line it is on, in capitals: lib/twosides.js light lays it 1.4 of them over that line.)
            off = ask(s, "() => { const L = E.previousElementSibling._two.words().laid, y = parseFloat(W.querySelector('.skribl-words-lit').style.top) / 100 * L.tall + 1.4 * L.cap; return Math.min(...L.lines.map((l) => Math.abs(l.y - y))) / L.cap; }")
            check(f"{kind}: opened from a search, what was found is lit where its ink is, in sight, and nothing plays", a["up"] and a["words"] == "idle" and len(lit) == 1 and 0 <= lit[0][1] and lit[0][3] <= 1 and dark(im, lit[0]) > 30 and off < .05, json.dumps([a["words"], lit, lit and dark(im, lit[0]), round(off, 3)]))
            s.close()

    @part(8)
    def _():
        s = See(b, owner, **PHONE)
        held = Held(s.pg, re.compile(r"bloob\.json"), never=True)
        s.home(made("front"), ready=False)
        until(s, "E && E.querySelector('img') && E.querySelector('img').complete")
        tap(s)
        until(s, "E.classList.contains('is-retry')")
        im = paper(s, ".skribl-inline-veil, .skribl-name")
        a = ask(s, STATE)
        held.shut = False
        tap(s)
        until(s, "P && P.state().state === 'playing'")
        check("its words did not come: it is there to be read all the same, and says to tap again; tapped again, it is written", dark(im) > 900 and "again" in a["label"] and not a["up"] and not ask(s, "() => E.classList.contains('is-retry')"), json.dumps([dark(im), a]))
        s.close()

        # A link's page, its Play pressed while they are on their way.
        s = See(b, owner, **PHONE)
        held = Held(s.pg, re.compile(r"bloob\.json"))
        s.pg.goto(BASE + "/s/" + kept(made("front"))["id"])
        s.q = "body"
        s.pg.wait_for_function("() => typeof strokes !== 'undefined' && strokes.length > 0 && document.getElementById('playerPlayBtn').getClientRects().length && !document.body.classList.contains('player-pending')")
        s.pg.wait_for_timeout(300)
        s.pg.evaluate("() => document.getElementById('playerPlayBtn').click()")
        s.pg.wait_for_timeout(700)
        still_ = s.pg.evaluate("() => [document.getElementById('playerPlayBtn').getAttribute('aria-label'), +document.getElementById('playerProgress').getAttribute('aria-valuenow'), !!document.getElementById('playerFront')]")
        held.go()
        check("a link's Play pressed before its words have come is kept for them, and the drawing under their picture does not stir", comes(s, "P && P.state().state === 'playing'") and still_ == ["Play", 0, True], json.dumps(still_))
        s.close()

        LATE = re.compile(r"/(editor_bloob|lib/bloob|lib/bloobside|lib/textlook)\.js")
        s = At(b, juno, **PHONE)
        held = Held(s.pg, LATE, never=True)
        s.pg.goto(BASE + "/skribl-pad?compose=1&bloob=1&side=bloob")
        s.pg.wait_for_selector(".bl-early .bl-field")
        s.pg.wait_for_function("() => window.__skriblBoot && window.__skriblBoot.pad && document.getElementById('postBtn').hasAttribute('data-waiting')")
        s.pg.evaluate("() => document.querySelector('.bl-field').focus()")
        s.pg.keyboard.insert_text(POEM)
        s.pg.evaluate("() => document.getElementById('postBtn').click()")
        s.pg.wait_for_function("() => /didn.t reach us/.test(document.body.innerText)")
        shut = s.pg.evaluate("() => document.getElementById('postOverlay').hidden")
        held.shut = False
        s.pg.evaluate("() => document.getElementById('postBtn').click()")
        s.pg.wait_for_function("() => !document.getElementById('postOverlay').hidden")
        s.pg.wait_for_function("() => !!window.SkriblSides && bloob.written()")
        s.pg.wait_for_timeout(300)
        x = s.pg.evaluate(LOOK)
        check("written before the files that write it have come: Add says they did not reach us, and nothing else; pressed once they can, its sheet comes up by itself, the words on it",
              shut and dark(pic(x["src"])) > 900 and s.pg.evaluate("() => bloob.kept().text") == POEM, json.dumps([shut, dark(pic(x["src"]))]))
        # How they are written cannot be had at all: a picture of them in plain letters, never of an empty paper.
        y = s.pg.evaluate("() => { const S = window.SkriblSides; window.SkriblSides = null; const c = bloob.seen(600); window.SkriblSides = S; return [c.toDataURL(), c.width, c.height, !!c.plain]; }")
        check("...and where they can't be had its picture has the words in plain letters, never an empty paper", dark(pic(y[0])) > 900 and y[3] and y[1] == 600, json.dumps([dark(pic(y[0])), y[1:]]))
        s.ctx.close()
        ERRS[:] = [e for e in ERRS if "the words' side did not come" not in e]      # (said where this asked for it)

    @part(9)
    def _():
        front, alone = made("front"), made("alone")
        for pid in (front, alone):
            Asks(owner).post("/posts", {"words": "This one.", "quote": pid})
        t = Asks(owner).page("/?feed=everyone")
        cards = re.findall(r'class="qt-card".*?</a>', t, re.S)
        check("quoted, its small picture says it writes itself, and is heard as its words", len(cards) == 2 and all("writes itself" in c and "drawn in" not in c and SAID in c for c in cards), json.dumps([re.sub(r"<[^>]+>|\s+", " ", c)[:200] for c in cards]))
        t = Asks(owner).page("/@juno/gallery")
        tiles = {n: (re.search(r'<a class="gal-tile[^>]*data-post="%s"[^>]*>.*?</a>' % p, t, re.S) or re.search(r"()", "")).group(0) for n, p in (("front", front), ("alone", alone))}
        label = {n: (re.search(r'aria-label="([^"]*)"', x) or [None, ""])[1] for n, x in tiles.items()}
        check("its tile is named by its title and its words, and says nothing of how a drawing behind it was made", all(SAID in v and "drawn in" not in v and " in purple" not in v for v in label.values()) and not any(re.search(r"\d+ sec", x) for x in tiles.values()), json.dumps(label))
        k = kept(front)
        head = Asks(None).page("/s/" + k["id"]).split("</head>")[0]
        page = Asks(owner).page("/p/" + front).split("</head>")[0]
        check("...and the picture a link of it unfurls with is called its words", f'og:image:alt" content="{SAID.replace(chr(39), "&#39;")}' in head and SAID in page, json.dumps(re.findall(r'image:alt" content="([^"]*)"', head + page)))
        with app.test_client() as c:
            ims = {w: Image.open(io.BytesIO(c.get(f"/s/{k['id']}/poster" + w, base_url=BASE, follow_redirects=True).data)).convert("L") for w in ("", "?w=s", "?w=l")}
        # (Their ink, and not the drawing's violet: how much is dark of what lies well inside the paper, in thousandths; a card has it in its middle, on a ground of its own.)
        IN = {"": (.25, .08, .75, .7), "?w=s": (.25, .08, .75, .7), "?w=l": (.05, .08, .95, .8)}
        ink = {w: round(1000 * dark(i, IN[w], 75) / (i.width * i.height * (IN[w][2] - IN[w][0]) * (IN[w][3] - IN[w][1])), 1) for w, i in ims.items()}
        check("every picture of it, the card, the small one and the sharp one, is of its words", all(30 < v < 250 for v in ink.values()), json.dumps([ink, {w: i.size for w, i in ims.items()}]))
        # A TILE IS ANOTHER SHAPE THAN ITS PICTURE, and what shows round one in the evening is its sky, not the day's paper (and its blur, smoke): the page's own, as the way paints it.
        tile = f'.gal-tile[data-post="{made("evening")}"]'
        s = See(b, owner, **PHONE)
        s.pg.goto(BASE + "/explore")
        s.pg.wait_for_selector(tile + " img")
        s.pg.evaluate("(q) => document.querySelector(q).scrollIntoView({ block: 'center' })", tile)
        s.pg.wait_for_function("(q) => [...document.querySelectorAll(q)].every((i) => i.complete && i.naturalWidth)", arg=tile + " img")
        s.pg.wait_for_timeout(300)
        r = s.pg.evaluate("(q) => { const c = document.querySelector(q).getBoundingClientRect(); return [c.left, c.top, c.width, c.height]; }", tile + " .gal-pic")
        im = Image.open(io.BytesIO(s.pg.screenshot(clip={"x": r[0], "y": r[1], "width": r[2], "height": r[3]}))).convert("L")
        # (Each row of dots from its edge in, five px of it: the first two may be the page's, where a tile stands between two dots.)
        strips = [[round(sum(k * n for k, n in enumerate(im.crop((round(im.width * .2), y, round(im.width * .8), y + 1)).histogram())) / (round(im.width * .8) - round(im.width * .2))) for y in ys]
                  for ys in (range(10), range(im.height - 1, im.height - 11, -1))]
        s.home(made("evening"))
        s.press("skribl")      # (its way's file is here then)
        sky = s.pg.evaluate("() => SkriblWays.evening.edge(1, [246, 242, 234])")
        told = kept(made("evening"))["sk"]["picture_ground"]
        s.close()
        check("its tile in the Gallery is the night to the edge, over it and under it: what it stands on is the way's own last sky, to the color", max(strips[0][2:] + strips[1][2:]) < 75 and told == sky.replace(", ", ",") and kept(front)["sk"]["picture_ground"] is None, json.dumps([strips, told, sky]))
        # (Any other's is its paper, were its drawing made on a photo: a drawing keeps its photo at its sides, and this is a picture of words.)
        con, told = OWN.connect(), []
        for on in (True, False):
            con.execute("update skribl_posts set on_photo = ? where public_id = ?", (on, kept(front)["id"]))
            con.commit()
            k = kept(front)["sk"]
            told.append([k["on_photo"], k["picture_ground"], k["ground"]])
        check("...and round any other in front it is its paper, were its drawing on a photo, and never a blurred copy of its words", told == [[False, None, "#f6f2ea"]] * 2, json.dumps(told))
        # A LIVE ONE IS THE NIGHT OR THE DAY BY ITSELF: its box is told of its drawing's own ground, and not of what its picture stands on. So are the small tiles of who drew back on it.
        s = See(b, owner, **PHONE).page(made("evening"), ready=False)
        s.until("T && !T.hidden")
        s.press("skribl")
        s.pg.wait_for_timeout(500)
        edge = s.run("() => [getComputedStyle(E).backgroundImage, getComputedStyle(E.parentNode).getPropertyValue('--plate-ground').trim()]")
        s.close()
        answer = Asks(owner).post("/posts", {"words": "", "payload": drawing(size=kept(made("evening"))["size"]), "draw_back": made("evening")})
        tiles = re.findall(r'class="db-ti"([^>]*)>', Asks(owner).page("/?feed=everyone").split(f'data-post="{made("evening")}"')[1].split("</article>")[0])
        check("...while the box of one that can turn to day is told of its drawing's own: on its page, with its drawing up, its edge is the day's, and so are the tiles of who drew back on it", edge == ["none", "#f6f2ea"] and len(tiles) == 1 and "#f6f2ea" in tiles[0], json.dumps([edge, tiles, answer]))
        # THE STUDIO: one that is only words, in progress, is its words; and is let out from there.
        s = At(b, owner, **PHONE).go()
        s.write("The kettle sings\nand nobody hurries it.")
        s.pg.wait_for_function("() => window.SkriblSavedDrafts && SkriblSavedDrafts.current && SkriblSavedDrafts.current()")
        s.pg.goto(BASE + "/studio")
        s.pg.wait_for_selector(".st-easel .st-board")
        s.pg.wait_for_timeout(900)
        r = s.pg.evaluate("() => { const r = document.querySelector('.st-easel .st-board').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
        im = Image.open(io.BytesIO(s.pg.screenshot(clip={"x": r[0], "y": r[1], "width": r[2], "height": r[3]}))).convert("L")
        check("in the Studio, a piece that is only words so far is its words, and no empty paper with a button to play it", dark(im) > 600 and s.pg.evaluate("() => getComputedStyle(document.querySelector('.st-easel .skribl-inline')).visibility") == "hidden", json.dumps([dark(im)]))
        # ...and is called one: by the name it has until it is given another, and by what goes on with it. A piece that is drawn is as it was, and one shown from its tile too.
        words = s.pg.evaluate("() => { const e = document.querySelector('.st-easel'), k = e.querySelector('.st-acts .btn-primary'); return [e.querySelector('.st-ttl').textContent, k.innerText.trim(), k.getAttribute('aria-label')]; }")
        q = At(b, owner, **PHONE).go(PAD).draw()      # (a browser of their own: this one's Pad has the words on it still)
        q.pg.wait_for_function("() => window.SkriblSavedDrafts && SkriblSavedDrafts.current && SkriblSavedDrafts.current()")
        q.ctx.close()
        s.pg.goto(BASE + "/studio")
        s.pg.wait_for_selector(".st-easel .st-board")
        lines = s.pg.evaluate("() => { const e = document.querySelector('.st-easel'), k = e.querySelector('.st-acts .btn-primary'); return [e.querySelector('.st-ttl').textContent, k.innerText.trim(), k.getAttribute('aria-label')]; }")
        with app.app_context():
            fine = {d["title"].split(" ")[0]: Image.open(io.BytesIO(base64.b64decode(d["thumbnail"].split(",")[1]))).size[0] for d in list_drafts(owner[1])[:2]}
        check("...its picture fine enough to be read where it stands large, and a drawing's as small as ever, since a drawing plays there", fine == {"Bloob": 800, "Drawing": 240}, json.dumps(fine))
        tile = s.pg.evaluate("() => { const t = [...document.querySelectorAll('[data-keep-label]')].find((e) => /^Keep writing/.test(e.getAttribute('data-keep-label'))); if (t) t.click(); return !!t; }")
        s.pg.wait_for_function("() => [...document.querySelectorAll('[data-work-keep]')].some((e) => e.getClientRects().length)")
        sheet_ = s.pg.evaluate("() => [...document.querySelectorAll('[data-work-keep]')].find((e) => e.getClientRects().length).innerText.trim()")
        check("...and is called one: its name until it has another, and Keep writing, on the easel and from its tile; what is drawn says Keep drawing",
              words[0].startswith("Bloob \u00b7 ") and words[1] == sheet_ == "Keep writing" and words[2].startswith("Keep writing Bloob") and tile and lines[0].startswith("Drawing \u00b7 ") and lines[1] == "Keep drawing", json.dumps([words, lines, tile, sheet_]))
        # As many words as a paper takes, in the smallest letters: its picture is not what a piece is refused for.
        q = At(b, owner, **PHONE).go()
        q.write(" ".join(["The kettle sings and nobody hurries it."] * 130)[:4990])
        q.pg.evaluate("() => { const r = document.querySelector('#blSize input[type=range]'); r.value = r.min; ['input', 'change'].forEach((k) => r.dispatchEvent(new Event(k, { bubbles: true }))); }")
        q.pg.wait_for_function("() => bloob.small().height > 1200")
        q.pg.wait_for_function("() => window.SkriblSavedDrafts && SkriblSavedDrafts.current && SkriblSavedDrafts.current()")
        q.pg.wait_for_timeout(2500)
        with app.app_context():
            most = [d for d in list_drafts(owner[1]) if len((get_draft(owner[1], d["id"])["payload"].get("bloob") or {"text": ""})["text"]) > 4900]
        check("...and a paper full of the smallest letters is kept too, its picture no heavier than a piece may have", len(most) == 1 and len(most[0]["thumbnail"]) < 100_000, json.dumps([len(most), [len(d["thumbnail"] or "") for d in most]]))
        q.ctx.close()
        s.pg.goto(BASE + s.pg.evaluate("() => [...document.querySelectorAll('[data-work-release]')].find((e) => e.getClientRects().length).getAttribute('href')"))
        s.pg.wait_for_function("() => !document.getElementById('postOverlay').hidden && !!window.SkriblSides && bloob.alone()")
        s.pg.wait_for_timeout(700)
        pid = s.posted("A kettle")
        check("...and released from there it is posted on its own", kept(pid)["front"] == "alone", json.dumps(kept(pid)["front"]))
        s.ctx.close()
        a = Asks(juno).post(f"/p/{made('evening')}/studio", {})
        MADE.pop("evening")
        with app.app_context():
            d = get_draft(juno[1], list_drafts(juno[1])[0]["id"])["payload"]["bloob"]
        check("taken back to the Studio, one in front is in front there too, and comes as it came", a.get("ok") and [d.get("front"), d.get("comes")] == ["bloob", "evening"], json.dumps([a, {k: v for k, v in d.items() if k != "look"}]))

    FRAME = "#composePad iframe"

    def frame(s):
        s.pg.wait_for_selector(FRAME, state="attached")
        fr = s.pg.query_selector(FRAME).content_frame()
        fr.wait_for_function(UP)
        fr.wait_for_function("() => !!window.SkriblSides && !!bloob.kept()")
        return fr

    def menu(s, sheet, act):
        s.pg.evaluate("(q) => document.querySelector(q).click()", sheet)
        s.pg.wait_for_function("(a) => [...document.querySelectorAll(a)].some((e) => e.getClientRects().length)", arg=act)
        s.pg.evaluate("(a) => [...document.querySelectorAll(a)].find((e) => e.getClientRects().length).click()", act)

    @part(10)
    def _():
        for kind in ("front", "alone"):
            was = kept(made(kind))
            s = See(b, juno, **PHONE)
            s.pg.goto(BASE + "/p/" + made(kind))
            menu(s, ".post-page button[aria-controls=postSheet]", "[data-act=edit]")
            fr = frame(s)
            fr.wait_for_function("() => SkriblSides.side() === 'bloob' && !SkriblSides.moving()")
            a = fr.evaluate("() => ({ front: bloob.front(), own: bloob.own(), grows: bloob.grows(), tall: authoredH, lines: strokes.length, text: bloob.kept().text })")
            check(f"{kind}: Edit post opens on its words, and its paper is whose it was", a["front"] == "bloob" and a["text"] == POEM and (a["own"], a["grows"], a["lines"] == 0) == ((True, 1, True) if kind == "alone" else (False, 0, False)), json.dumps(a))
            fr.evaluate("() => { const f = SkriblSides.words.field; SkriblSides.words.start(); f.setSelectionRange(f.value.length, f.value.length); }")
            s.pg.keyboard.insert_text("\nAnd then it slept,\nand so did we.")
            fr.wait_for_function("() => /so did we/.test(bloob.kept().text)")
            fr.evaluate("() => { document.activeElement.blur(); document.getElementById('postBtn').click(); }")
            fr.wait_for_function("() => !document.getElementById('postOverlay').hidden && !document.getElementById('postSheet').getAnimations().length")
            s.pg.wait_for_timeout(500)
            fr.evaluate("() => document.getElementById('postSubmitBtn').click()")
            s.pg.wait_for_function("() => document.getElementById('composePad').hidden")
            now = kept(made(kind))
            check(f"{kind}: ...saved, it is as it was, with what was written, its paper as tall as that asks", now["front"] == was["front"] and "so did we" in now["says"] and ((now["size"][1] > was["size"][1]) == (kind == "alone")), json.dumps([was["size"], now["size"], now["front"], now["says"]]))
            s.close()
        # ITS MENU CALLS IT WHAT IT IS, and offers nothing of a drawing that is not there.
        rows = {}
        for kind in ("alone", "front", "back"):
            s = See(b, juno, **PHONE)
            s.pg.goto(BASE + "/p/" + made(kind))
            s.pg.evaluate("() => document.querySelector('.post-page button[aria-controls=postSheet]').click()")
            s.pg.wait_for_function("() => { const e = document.querySelector('#postSheet [data-act=copy-art]'); return !!e && e.getClientRects().length > 0; }")
            rows[kind] = s.pg.evaluate("() => { const t = (q) => { const e = document.querySelector('#postSheet [data-act=' + q + ']'); return e && e.getClientRects().length ? e.querySelector('.mu-words').innerText.replace(/\\s+/g, ' ').trim() : null; }; return [t('edit'), !!t('describe'), t('copy-art')]; }")
            s.pg.evaluate("() => document.querySelector('#postSheet [data-act=copy-art]').click()")
            s.pg.wait_for_function("() => /copied|copy/i.test((document.querySelector('#postSheet [data-post-say]') || {}).textContent || '') || /Copied/.test(document.querySelector('#postSheet [data-act=copy-art]').textContent)")
            s.close()
        ALL = "Edit post Change the drawing, words or wrap. Hearts and comments stay."
        check("its menu calls it a Bloob, and offers nothing of a drawing that is not there; one with its drawing in front is a drawing's, as ever",
              rows == {"alone": ["Edit post Change your words. Hearts and comments stay.", False, "Copy Bloob link Just the Bloob, writing itself full screen."],
                       "front": [ALL, True, "Copy Bloob link Just the Bloob, writing itself full screen."], "back": [ALL, True, "Copy drawing link Just the drawing, playing full screen."]}, json.dumps(rows))
        # WHAT IT IS MADE OF, CHANGED: one that was alone, drawn behind, has a drawing behind it; the drawing taken away again, it is alone.
        pid, seen = made("alone"), []
        for what in ("drawn", "taken away"):
            s = See(b, juno, **PHONE)
            s.pg.goto(BASE + "/p/" + pid)
            menu(s, ".post-page button[aria-controls=postSheet]", "[data-act=edit]")
            fr = frame(s)
            fr.evaluate("() => skriblSide('skribl')")
            fr.wait_for_function("() => SkriblSides.side() === 'skribl' && !SkriblSides.moving()")
            if what == "drawn":
                r = fr.evaluate("() => { const r = document.getElementById('canvas').getBoundingClientRect(), f = frameElement.getBoundingClientRect(); return [f.left + r.left, f.top + r.top, r.width, r.height]; }")
                s.pg.mouse.move(r[0] + .1 * r[2], r[1] + .7 * r[3])
                s.pg.mouse.down()
                for i in range(1, 15):
                    s.pg.mouse.move(r[0] + (.1 + .056 * i) * r[2], r[1] + (.7 - .2 * math.sin(i / 14 * math.pi)) * r[3], steps=2)
                s.pg.mouse.up()
                fr.wait_for_function("() => strokes.length > 4")
                fr.evaluate("() => { const d = document.getElementById('recordBtn'); if (d && document.body.classList.contains('recording')) d.click(); }")
            else:
                for _i in range(20):
                    if not fr.evaluate("() => strokes.length"):
                        break
                    fr.evaluate("() => document.getElementById('undoBtn').click()")
                    s.pg.wait_for_timeout(150)
                fr.wait_for_function("() => bloob.alone()")
            fr.evaluate("() => document.getElementById('postBtn').click()")
            fr.wait_for_function("() => !document.getElementById('postOverlay').hidden && !document.getElementById('postSheet').getAnimations().length")
            s.pg.wait_for_timeout(500)
            fr.evaluate("() => document.getElementById('postSubmitBtn').click()")
            s.pg.wait_for_function("() => document.getElementById('composePad').hidden")      # (saved, the Pad is put away; asking the database meanwhile kept it from being written to)
            seen.append(kept(pid)["front"])
            s.close()
        check("drawn behind, one that was on its own is in front of a drawing; its drawing taken away, it is on its own again", seen == ["bloob", "alone"], json.dumps(seen))
        for kind in ("front", "alone"):
            s = See(b, juno, **PHONE)
            s.pg.goto(BASE + "/p/" + made(kind))
            menu(s, ".post-page .rp-btn", "[data-rp=again]")
            s.pg.wait_for_function("() => !document.querySelector('[data-compose-draft]').hidden && document.querySelector('#composeDraft')._skriblInline")
            s.pg.wait_for_timeout(900)
            m = s.pg.evaluate("""() => { const v = (q) => { const e = document.querySelector(q); return !!e && e.getClientRects().length > 0; }, P = document.querySelector('#composeDraft')._skriblInline;
              return { edit: document.querySelector('[data-compose-edit]').innerText.trim(), wrap: v('[data-compose-wrap]'), who: v('[data-compose-who]'), its: v('[data-compose-its]') ? document.querySelector('[data-compose-its-words]').textContent : null, total: Math.round(P.state().totalMs), state: P.state().state }; }""")
            want = {"edit": "Edit Bloob", "wrap": False, "who": True, "its": "Its words are in front" if kind == "front" else None}      # (who can draw back: asked of both, verify_bloobback)
            check(f"{kind}: posted again, Make has it writing itself, and says of it what there is to say", {k: m[k] for k in want} == want and m["total"] > 4000, json.dumps(m))
            s.close()
        back = made("back")
        s = See(b, juno, **PHONE)
        s.pg.goto(BASE + "/p/" + back)
        menu(s, ".post-page .rp-btn", "[data-rp=again]")
        s.pg.wait_for_function("() => !document.querySelector('[data-compose-draft]').hidden && document.querySelector('#composeDraft')._skriblInline")
        s.pg.wait_for_timeout(600)
        m = s.pg.evaluate("() => [document.querySelector('[data-compose-edit]').innerText.trim(), document.querySelector('[data-compose-its-words]').textContent, Math.round(document.querySelector('#composeDraft')._skriblInline.state().totalMs)]")
        check("one with its drawing in front is a drawing there, as it was", m[0] == "Edit drawing" and m[1] == "Its words go with it" and m[2] < 4000, json.dumps(m))
        s.close()

        # SIGNED OUT, from Home's own button, on a page that has had nothing to do with words yet: what writes them comes as it is asked for.
        s = See(b, None, **PHONE)
        s.pg.goto(BASE + "/")
        s.pg.evaluate("() => document.querySelector('.hello .cta [data-make]').click()")
        s.pg.wait_for_function("() => document.querySelector('#composeSheet').classList.contains('is-open') && !document.querySelector('#composeSheet .make-sheet').getAnimations().length")
        s.pg.evaluate("() => [...document.querySelectorAll('#composeSheet [data-compose-open=bloob]')].find((e) => e.getClientRects().length).click()")
        s.pg.wait_for_selector(FRAME, state="attached")
        fr = s.pg.query_selector(FRAME).content_frame()
        fr.wait_for_function(UP)
        fr.wait_for_function("() => !!window.SkriblSides && SkriblSides.side() === 'bloob'")
        fr.evaluate("() => { SkriblSides.words.start(); }")
        s.pg.keyboard.insert_text(POEM)
        fr.wait_for_function("(t) => ((bloob.kept() || {}).text || '') === t", arg=POEM)
        fr.evaluate("() => { document.activeElement.blur(); document.getElementById('postBtn').click(); }")
        fr.wait_for_function("() => !document.getElementById('postOverlay').hidden && !document.getElementById('postSheet').getAnimations().length")
        fr.evaluate("() => document.querySelector('#postAs button[data-as=post]').click()")
        fr.evaluate("() => document.getElementById('postSubmitBtn').click()")
        HAS = "() => { const e = document.querySelector('#composeDraft'), P = e && e._skriblInline; return !document.querySelector('[data-compose-draft]').hidden && !!P && (P.state().totalMs > 0 || e.classList.contains('is-failed')); }"
        s.pg.wait_for_function(HAS)
        m = s.pg.evaluate("() => { const e = document.querySelector('#composeDraft'); return [e._skriblInline.state().state, e.classList.contains('is-failed'), document.querySelector('[data-compose-edit]').innerText.trim(), SkriblBloobWatch !== undefined]; }")
        check("signed out, a Bloob written from Home is in Make, writing itself", m == ["playing", False, "Edit Bloob", True], json.dumps(m))
        # ...finished, its button is under the words, in the room their paper leaves there.
        s.pg.evaluate("() => document.querySelector('#composeDraft')._skriblInline.seek(1e9)")
        s.pg.wait_for_function("() => { const P = document.querySelector('#composeDraft')._skriblInline.state(); return P.state !== 'playing' && !P.racing; }")
        s.pg.wait_for_function("() => document.getElementById('composePad').hidden && +getComputedStyle(document.querySelector('#composeDraft .skribl-inline-veil')).opacity > .99")      # (and the Pad gone from over it)
        r = s.pg.evaluate("() => { const r = (q) => { const c = document.querySelector(q).getBoundingClientRect(); return [c.left, c.top, c.right, c.bottom]; }; return [r('#composeDraft'), r('#composeDraft .skribl-inline-play')]; }")
        s.pg.evaluate("() => { document.querySelector('#composeDraft .skribl-inline-veil').style.visibility = 'hidden'; }")
        im = Image.open(io.BytesIO(s.pg.screenshot(clip={"x": r[0][0], "y": r[0][1], "width": r[0][2] - r[0][0], "height": r[0][3] - r[0][1]}))).convert("L")
        box = [(v - r[0][i % 2]) / (r[0][2 + i % 2] - r[0][i % 2]) for i, v in enumerate(r[1])]
        check("...its button under them, and never on one", dark(im) > 900 and dark(im, box) == 0 and min(box) > 0 and max(box) < 1 and r[1][2] - r[1][0] >= 44, json.dumps([dark(im), dark(im, box), r]))
        s.pg.evaluate("() => document.querySelector('#composeSheet [data-compose-post]').click()")
        s.pg.wait_for_function("() => document.getElementById('composeOutSheet').classList.contains('is-open')")
        m = s.pg.evaluate("() => [document.getElementById('composeOutTitle').textContent, document.querySelector('#composeOutSheet [data-compose-signin]').getAttribute('href')]")
        check("...Post asks them in, by its own name", m[0] == "Post your Bloob?" and m[1].endswith("make%3Dkept"), json.dumps(m))
        s.ctx.add_cookies([{"name": security.COOKIE, "value": cookie(juno), "url": BASE}])
        s.pg.goto(BASE + "/?make=kept")
        s.pg.wait_for_function(HAS)
        m = s.pg.evaluate("() => { const e = document.querySelector('#composeDraft'); return [document.querySelector('#composeSheet').classList.contains('is-open'), document.querySelector('[data-compose-edit]').innerText.trim(), e.classList.contains('is-failed'), e._skriblInline.state().totalMs > 4000]; }")
        check("...and it is there when they have come in", m == [True, "Edit Bloob", False, True], json.dumps(m))
        s.close()

    @part(11)
    def _():
        s = At(b, juno, **PHONE).go(FLIP)
        on = lambda: s.pg.evaluate("() => !document.getElementById('postBtn').disabled")      # noqa: E731
        a = on()
        s.turn("bloob").write(POEM)
        c = on()
        s.sheet()
        x = s.pg.evaluate(LOOK)
        check("in Flip words alone are something to post too, and its sheet is the same", [a, c] == [False, True] and x["rows"] == ["#postTitleInput"] and dark(pic(x["src"])) > 900, json.dumps([a, c, x["rows"], dark(pic(x["src"]))]))
        MADE["flip"] = s.posted("A hill, flip")
        s.ctx.close()
        s = home("flip")
        a = ask(s, STATE)
        im, at = paper(s, ".skribl-inline-veil"), ask(s, PILL)
        tap(s)
        until(s, "P && P.state().state === 'playing'")
        check("...posted, it is met and written out as any is", kept(MADE["flip"])["front"] == "alone" and a["says"] == "writes itself" and dark(im) > 900 and dark(im, at) == 0, json.dumps([a, dark(im), dark(im, at)]))
        s.close()
        s = At(b, juno, **DESK).go(FLIP).draw().turn("bloob").write(POEM).sheet().over()
        x = s.pg.evaluate(SIDE)
        pid = s.posted("A Flip with its words in front")
        check("...and in front of a flip's pages, by the same button", x["front"] == "bloob" and x["says"] == "Bloob" and kept(pid)["front"] == "bloob", json.dumps([x, kept(pid)["front"]]))
        s.ctx.close()

    b.close()
    R.end(12)
