#!/usr/bin/env python3
"""WHERE A MAKER'S NAME STANDS on a drawing that has words (skribl/bloobs.py place_of; lib/postname.js, lib/signedname.js; the owner's "All yes", Dec 29): at the
bottom right, or in the quietest corner where something is there already, or wherever its maker slid it as they posted.

  1. what is kept of it, and what is not a place; told to a card, a link's page and its maker's editor; where its column is not there yet.
  2. on the Post sheet it starts at the bottom right, and where the drawing or its words are there, in the quietest corner; and that goes with the post.
  3. slid by a finger and by a mouse: it is under it all the way, and never off the paper; the sheet stays where it is; a touch is still a touch.
  4. kept with the drawing: the sheet closed and opened again, the editor opened again; and by the arrow keys.
  5. on the post, on Home and on a link it stands where it was put, and the pill that says how long it took steps out of its way.
  6. that it slides is said once, ever, in the sheet and on the name, which slides a little to show it; and gone at whatever is pressed next.
  7. no page error.

NAMEPLACE_ONLY=<n>[,<m>] runs those parts (calibration). NAMEPLACE_ENGINE=webkit asks another engine.
"""
import base64
import io
import json
import pathlib
import re
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]

from namesite import (Asks, BASE, INK, Image, OWN, PHONE, POEM, Pen, Rows, See, STAND, VIOLET, app, db, drawing, juno, line, owner, post, sa,  # noqa: E402
                      sync_playwright, waits)
import browsing  # noqa: E402
from skribl import bloobs  # noqa: E402

rows = Rows("NAMEPLACE", __file__)
part, check = rows.part, rows.check
DESK = dict(viewport={"width": 900, "height": 860})
# Where a name is on a page: `data-place`, as each says it.
told = lambda html: re.findall(r'data-skribl-name="[^"]*"[^>]*?data-place="([^"]*)"', html)  # noqa: E731
named = lambda html: html.count("data-skribl-name=")  # noqa: E731
BARE = [line(INK, (.3, .2), (.5, .16), (.62, .24))]                            # (nothing near any corner)
FOOT = [line(INK, (.6, .78), (.8, .86), (.98, .8), (.7, .94), (.97, .96))]     # (across the bottom right)
BOTH = FOOT + [line(VIOLET, (.02, .8), (.2, .9), (.36, .82), (.06, .95))]      # (and the bottom left)

# On the Post sheet: how far across and down the room it has the name is, and by how much it is off the paper, if it is.
AT = """() => { const n = document.getElementById('postName'), f = document.getElementById('postPreview').getBoundingClientRect(), r = n.getBoundingClientRect(), W = n.offsetWidth, H = n.offsetHeight, w = f.width - W - 6, h = f.height - H - 4;
  return { at: [(r.left - f.left - 3) / w, (r.top - f.top - 2) / h].map((v) => Math.round(v * 1000) / 1000), off: Math.round(Math.max(f.left - r.left, f.top - r.top, r.right - f.right, r.bottom - f.bottom) * 10) / 10, kept: (window.bloob || bloob).place(), mid: [r.left + r.width / 2, r.top + r.height / 2], frame: [f.left, f.top, f.width, f.height] }; }"""


def busy():
    """A picture with something everywhere in it."""
    im = Image.effect_noise((320, 240), 90).convert("RGB")
    o = io.BytesIO()
    im.save(o, "PNG")
    return o.getvalue()


class Sheet:
    """The Pad's Post sheet over a drawing with words, as somebody who has names meets it."""
    def __init__(self, b, lines=BARE, bloob=None, path="/skribl-pad", tips=False, watch=None, before=None, **kw):
        self.s = See(b, **kw)
        self.pg = self.s.pg
        if not tips:      # (what is said once has been, so nothing stands over the sheet but what a row asks for)
            self.s.ctx.add_init_script("try { localStorage.setItem('skribl_hints_off_v1', '1'); } catch (e) {}")
        if watch:
            self.s.ctx.add_init_script("document.addEventListener('DOMContentLoaded', " + watch + ");")
        self.pg.goto(BASE + path)
        self.pg.wait_for_function(waits.EDITOR_UP)
        payload = {k: v for k, v in drawing(lines).items() if not k.startswith("thumb")}
        if "/flip" in path:
            self.pg.evaluate("(p) => { applyFlipDraftObject(p); }", {**payload, "playbackMode": "flip", "fps": 4, "frames": [payload["frames"][0]] * 2, "bloob": bloob})
        else:
            self.pg.evaluate("(p) => { loadSkribl(p); }", {**payload, "bloob": bloob})
        self.pg.wait_for_function("() => (window.bloob || bloob).kept()")
        if before:
            self.pg.evaluate(*before)
        self.open()

    def open(self):
        self.pg.locator("#postBtn").click()
        self.pg.wait_for_function("() => { const n = document.getElementById('postName'); return n && !n.hidden && n.getBoundingClientRect().width > 0; }")
        self.pg.wait_for_function("() => [...document.querySelectorAll('#postComes .post-comes-pic')].every((e) => e.firstElementChild)")
        self.pg.wait_for_timeout(650)      # (it has gone to its corner)
        # ...and its sheet has risen: a desk's comes up from 0.97 of its size.
        self.pg.wait_for_function("() => { const t = getComputedStyle(document.getElementById('postSheet')).transform; return t === 'none' || /^matrix\\(1, 0, 0, 1, 0, -?0(\\.0\\d*)?\\)$/.test(t); }")
        return self

    def shut(self):
        self.pg.evaluate("() => { const o = document.getElementById('postOverlay'); (document.getElementById('postCancelBtn') || o.querySelector('[data-close], .menu-handle')).click(); }")
        self.pg.wait_for_function("() => !document.getElementById('postOverlay').classList.contains('open')")
        self.pg.wait_for_timeout(500)
        return self

    def at(self):
        return self.pg.evaluate(AT)

    def slide(self, x, y, touch=True, steps=8, drop=True, rest=120, flick=False):
        """Its middle taken hold of and carried to that place on the paper, in shares of it; where it was at each step, against the finger. A `flick` is as
        fast as a finger goes, and lifted while it is still going."""
        z = self.at()
        a, f = z["mid"], z["frame"]
        to = [f[0] + f[2] * x, f[1] + f[3] * y]
        way = [(a[0] + (to[0] - a[0]) * k / steps, a[1] + (to[1] - a[1]) * k / steps) for k in range(steps + 1)]
        gap = []
        cdp = self.s.ctx.new_cdp_session(self.pg) if touch else None
        for k, (px, py) in enumerate(way):
            if touch:
                cdp.send("Input.dispatchTouchEvent", {"type": "touchMove" if k else "touchStart", "touchPoints": [{"x": px, "y": py}]})
            else:
                self.pg.mouse.move(px, py)
                if not k:
                    self.pg.mouse.down()
            if flick:
                continue
            self.pg.evaluate("() => new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(ok)))")      # (a finger's moves come with the frames)
            m = self.at()["mid"]
            gap.append(max(abs(m[0] - px), abs(m[1] - py)) if k > 1 else 0)
        if drop:
            cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []}) if touch else self.pg.mouse.up()
        self.pg.wait_for_timeout(rest)
        return [round(g, 1) for g in gap]

    def post(self):
        self.pg.locator("#postSubmitBtn").click()
        self.pg.wait_for_url("**/p/**", timeout=20000)
        pid = self.pg.url.split("/p/")[1].split("#")[0].split("?")[0]
        return pid, OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (pid,)).fetchone()[0]


# The same place on a post, wherever it is shown: `data-place`, and where that puts it, in shares of the paper.
ON = "() => { const n = T.getBoundingClientRect(), f = E.getBoundingClientRect(); return [T.getAttribute('data-place'), Math.round((n.left + n.width / 2 - f.left) / f.width * 100) / 100, Math.round((n.top + n.height / 2 - f.top) / f.height * 100) / 100]; }"

with sync_playwright() as pw:
    b = getattr(pw, rows.engine).launch()
    pen = Pen(b)
    poem = pen.write(POEM, {"style": "script", "size": .058})
    long_ = pen.write("Short.\n" + "\n".join(["and a line that goes from one side to the other"] * 9), {"style": "print", "size": .062})
    mine = {k: v for k, v in poem.items() if k != "as"}

    @part(1)
    def _():
        A, a = post("Slid.", {**poem, "place": [0, 1]})
        B, b_ = post("Where it was.", poem)
        C, c = post("At the bottom right, said.", {**poem, "place": [1, 1]})
        o = Asks(owner)
        kept = {k: OWN.connect().execute("select place from skribl_post_bloobs b join skribl_posts p on p.id = b.post_id where p.public_id = ?", (i,)).fetchone()[0] for k, i in (("slid", a), ("not", b_), ("said", c))}
        check("where it was slid to is kept with the words, the bottom right too where somebody put it there; and nothing where nobody did", kept == {"slid": "0 1", "not": None, "said": "1 1"}, json.dumps(kept))
        bad = {}
        for name, v in (("a word", "0 1"), ("three", [0, 1, 1]), ("off the paper", [0, 1.2]), ("under it", [-0.1, 0]), ("true and false", [True, False]), ("nothing", []), ("a map", {"0": 0})):
            bad[name] = bloobs.check_bloob({**{k: w for k, w in poem.items()}, "place": v})["place"]
        fine = [bloobs.check_bloob({**poem, "place": v})["place"] for v in ([0.12345678, 0.5], [0, 0], [1, 0.25])]
        check("...and what is not a place is none", set(bad.values()) == {None} and fine == ["0.1235 0.5", "0 0", "1 0.25"], json.dumps([bad, fine]))
        t = {"a post": o.page("/p/" + A), "its link": o.page("/s/" + a), "a profile": o.page("/@juno"), "Home": o.page("/?feed=everyone")}
        z = {k: [told(v), named(v)] for k, v in t.items()}
        check("...a card, a post and a link are told of it, and say nothing for one that nobody moved", z["a post"][0] == ["0 1"] and z["its link"][0] == ["0 1"] and z["a profile"][0] == ["1 1", "0 1"] and z["Home"][0] == ["1 1", "0 1"] and z["Home"][1] == 3
              and told(o.page("/p/" + B)) == [] and named(o.page("/p/" + B)) == 1, json.dumps(z))
        me = Asks(juno).c.get(f"/s/{a}/bloob.json", base_url=BASE).get_json()
        other = Asks(owner).c.get(f"/s/{a}/bloob.json", base_url=BASE).get_json()
        edit = Asks(juno).c.get(f"/api/skribls/{a}?for=edit", base_url=BASE).get_json() or {}
        check("...its maker has it back, to open again; anybody else is told it by the page and not by the words", me.get("place") == [0, 1] and "place" not in other and (edit.get("skribl") or {}).get("bloob", {}).get("place") == [0, 1], json.dumps([me.get("place"), sorted(other), sorted((edit.get("skribl") or {}).get("bloob") or [])]))
        # A SITE WHOSE REVISION HAS NOT RUN: the table without the column.
        import skribl.describing as describing
        with app.app_context():
            engine = db.engine
        asked, kept_ = [], bloobs.places_ready
        hear = lambda _c, _cur, sql, *_a: asked.append(sql) if "skribl_post_bloobs" in sql else None  # noqa: E731
        sa.event.listen(engine, "before_cursor_execute", hear)
        try:
            bloobs.places_ready = describing.places_ready = lambda: False
            D, d = post("Before it.", {**poem, "place": [0, 0]})
            pages = [named(o.page("/p/" + D)), told(o.page("/p/" + D)), named(o.page("/s/" + d)), (Asks(juno).c.get(f"/s/{d}/bloob.json", base_url=BASE).get_json() or {}).get("text") == POEM]
        finally:
            bloobs.places_ready = describing.places_ready = kept_
            sa.event.remove(engine, "before_cursor_execute", hear)
        names_it = [q for q in asked if re.search(r"\bplace\b", re.sub(r"NULL AS \w+", "", q))]
        check("where the column is not there yet nothing asks for it: the words are kept and read, and the name is at the bottom right", pages == [1, [], 1, True] and not names_it and len(asked) >= 4, json.dumps([pages, len(asked), names_it[:1]]))

    @part(2)
    def _():
        got = {}
        for name, lines, words in (("clear", BARE, mine), ("something at the bottom right", FOOT, mine), ("and at the bottom left", BOTH, mine), ("words down to its foot", BARE, {k: v for k, v in long_.items() if k != "as"})):
            s = Sheet(b, lines, words, **PHONE)
            z = s.at()
            got[name] = z["at"] + [z["off"], z["kept"]]
            if name == "something at the bottom right":
                pid, _sid = s.post()
                got["posted"] = told(Asks(owner).page("/p/" + pid))
            s.s.close()
        check("it starts at the bottom right; where the drawing is there already, or its words will be, in the quietest corner of the paper, and nobody has moved it", got["clear"][:2] == [1, 1] and got["something at the bottom right"][:2] == [0, 1] and got["and at the bottom left"][:2] == [1, 0]
              and got["words down to its foot"][:2] == [1, 0] and all(v[2] <= 0 and v[3] is None for k, v in got.items() if k != "posted"), json.dumps(got))
        check("...and that is where it stands on the post", got["posted"] == ["0 1"], json.dumps(got["posted"]))
        s = Sheet(b, BARE, mine, path="/flip", **PHONE)
        z = s.at()
        s.s.close()
        check("...in Flip the same", z["at"] == [1, 1] and z["off"] <= 0, json.dumps(z["at"]))
        # OF THE FINISHED DRAWING, whatever the picture there shows before Play: an earlier moment of it, or a wrapping paper.
        noise = "data:image/png;base64," + base64.b64encode(busy()).decode()
        got = {}
        for name, js in (("an earlier moment", "() => { wrapAt = strokeGroups[0]; }"),
                         ("a wrapping paper", "(u) => Promise.resolve(SkriblWrapPaper.fresh({ picture: u, drawing: { version: 2, frames: [{ strokes: [] }] } }))")):
            s = Sheet(b, BARE + FOOT, mine, before=(js, noise), **PHONE)
            got[name] = s.at()["at"] + [s.pg.evaluate("() => Object.keys(serializeSkribl().wrap || {})")]
            s.s.close()
        check("...and it is the finished drawing's corner, where the picture there is of an earlier moment or of a wrapping paper", got["an earlier moment"][:2] == [0, 1] and got["a wrapping paper"][:2] == [0, 1] and got["an earlier moment"][2] and "paper" in got["a wrapping paper"][2], json.dumps(got))
        # NOTHING PRESSED ON THE SHEET MOVES IT.
        s = Sheet(b, BARE + FOOT, mine, **PHONE)
        was = s.at()["at"]
        s.pg.evaluate("() => { window.WH = []; (function look() { const r = document.getElementById('postName').getBoundingClientRect(), f = document.getElementById('postPreview').getBoundingClientRect(); if (r.width) WH.push(Math.round((r.left - f.left) * 10) / 10); if (WH.length < 2000) requestAnimationFrame(look); })(); }")
        pressed = []
        for sel in ('#postItsBloobSeg [data-who="me"]', '#postItsBloobSeg [data-who="all"]', "#postWrapBack", "#postWrapOn"):
            browsing.post_row(s.pg, "words" if "Bloob" in sel else "wrap")
            e = s.pg.locator(sel)
            if e.count() and e.is_visible():
                e.scroll_into_view_if_needed()
                e.click()
                pressed.append(sel)
                s.pg.wait_for_timeout(350)
        s.shut().open()
        s.pg.evaluate("() => { document.getElementById('postSheet').scrollTop = 0; }")      # (the presses had scrolled it)
        lefts = s.pg.evaluate("() => [Math.min(...WH), Math.max(...WH), WH.length]")
        check("...and nothing pressed there moves it, nor the sheet closed and opened again", len(pressed) == 4 and s.at()["at"] == was == [0, 1] and lefts[1] - lefts[0] < 1 and lefts[2] > 30, json.dumps([pressed, was, s.at()["at"], lefts]))
        # SLID TO THE BOTTOM RIGHT, over what is drawn there: that is where it is wanted, on the post and in its editor after.
        s.slide(1.06, 1.4) if rows.engine == "chromium" else s.slide(1.06, 1.4, False)
        pid, sid = s.post()
        s.s.close()
        back = (Asks(owner).c.get(f"/api/skribls/{sid}?for=edit", base_url=BASE).get_json().get("skribl") or {}).get("bloob", {}).get("place")
        check("...slid to the bottom right over what is drawn there, it is kept there, and is there when the drawing is opened again", told(Asks(owner).page("/p/" + pid)) == ["1 1"] and back == [1, 1], json.dumps([told(Asks(owner).page("/p/" + pid)), back]))

    @part(3)
    def _():
        for name, kw, touch in (("a finger", PHONE, True), ("a mouse", DESK, False)):
            if rows.engine != "chromium" and touch:
                continue      # (a finger that goes along is Chromium's to make here)
            s = Sheet(b, BARE, mine, **kw)
            SHEET = "() => { const q = document.getElementById('postSheet') || document.querySelector('#postOverlay .menu-sheet'), r = q.getBoundingClientRect(), c = document.getElementById('postSheet'); return [Math.round(r.top), c.scrollTop, document.querySelector('#postOverlay').classList.contains('open')]; }"
            was = s.pg.evaluate(SHEET)
            gap = s.slide(.3, .62, touch)
            mid = s.at()
            up = s.pg.evaluate("() => !document.querySelector('.post-words').hidden || !!document.querySelector('#postPreview .skribl-lift')")
            check(f"{name}: slid, it is under it all the way, and stands where it is let go", max(gap) <= 2 and abs(mid["mid"][0] - mid["frame"][0] - mid["frame"][2] * .3) < 2.5 and abs(mid["mid"][1] - mid["frame"][1] - mid["frame"][3] * .62) < 2.5 and mid["kept"] == mid["at"] or max(gap) <= 2 and mid["kept"] and max(abs(p - q) for p, q in zip(mid["kept"], mid["at"])) < .01, json.dumps([gap, mid]))
            s.slide(1.06, 1.4, touch)      # (as far as the glass goes)
            z = [s.at()]
            now = [s.pg.evaluate(SHEET)]
            s.slide(-.1, -.4, touch)
            z.append(s.at())
            now.append(s.pg.evaluate(SHEET))
            up = up or s.pg.evaluate("() => !document.querySelector('.post-words').hidden || !!document.querySelector('#postPreview .skribl-lift')")
            check("...the sheet under it stays where it is, open, carried up or down; and a slide is no touch: its words have not come", now == [was, was] and not up, json.dumps([was, now, up]))
            check("...carried off the paper it stops at its edge, whole", z[0]["at"] == [1, 1] and z[1]["at"] == [0, 0] and z[0]["off"] <= 0 and z[1]["off"] <= 0, json.dumps([[q["at"], q["off"]] for q in z]))
            m = s.at()["mid"]
            (s.pg.touchscreen.tap if touch else s.pg.mouse.click)(*m)
            s.pg.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.querySelector('#postPreview .skribl-lift')", timeout=15000)
            s.pg.wait_for_timeout(200)
            back = lambda: (s.pg.evaluate("() => document.getElementById('postName').click()"), s.pg.wait_for_function("() => document.querySelector('.post-words').hidden", timeout=15000), s.pg.wait_for_timeout(120))  # noqa: E731
            back()
            # AT ONCE AFTER A SLIDE: a quarter of a second in which Chrome gives a tap no click (it is the stopping of a scroll to it).
            soon = []
            for k in range(5):
                s.slide(.3 if k % 2 else .6, .5, touch, steps=5, rest=0, flick=True)
                m = s.at()["mid"]
                (s.pg.touchscreen.tap if touch else s.pg.mouse.click)(*m)
                s.pg.wait_for_timeout(500)
                soon.append(s.pg.evaluate("() => !document.querySelector('.post-words').hidden || !!document.querySelector('#postPreview .skribl-lift') || document.getElementById('postName').matches('[aria-busy]')"))
                s.pg.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.querySelector('#postPreview .skribl-lift')", timeout=15000) if soon[-1] else None
                back() if soon[-1] else None
            check("...and touched where it stands, its words come, once for one touch; at once after a slide too", soon == [True] * 5, json.dumps(soon))
            m = s.at()["mid"]
            (s.pg.touchscreen.tap if touch else s.pg.mouse.click)(*m)
            s.pg.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.querySelector('#postPreview .skribl-lift')", timeout=15000)
            s.slide(.5, .9, touch)
            z = [s.at()["at"], s.pg.evaluate("() => !document.querySelector('.post-words').hidden")]
            check("...it is slid over them too, and they stay", abs(z[0][1] - 1) < .12 and .3 < z[0][0] < .7 and z[1], json.dumps(z))
            s.s.close()

    @part(4)
    def _():
        near = lambda p, q: max(abs(x - y) for x, y in zip(p, q)) < .012  # noqa: E731
        # ON A DESK, whose sheet comes up from 0.97 of its size: where it was put, and as big as it was, the sheet opened again. (Until Dec 29 it measured itself on the way
        # up: .845 .262 was shown at .805 .239 and a thirtieth smaller, and what was kept and posted was right all along. A phone's sheet only slides, so the row below never saw it.)
        s = Sheet(b, FOOT, mine, **DESK)
        s.slide(.75, .3, touch=False)
        SIZE = "() => { const n = document.getElementById('postName').getBoundingClientRect(), f = document.getElementById('postPreview').getBoundingClientRect(); return Math.round(n.width / f.width * 10000) / 10000; }"
        z = [s.at()["at"], s.pg.evaluate(SIZE)]
        s.shut().open()
        z += [s.at()["at"], s.pg.evaluate(SIZE)]
        s.s.close()
        check("on a desk, whose sheet grows as it comes up: opened again, it stands to the px where it was put, and is as big as it was", max(abs(x - y) for x, y in zip(z[0], z[2])) < .004 and abs(z[1] - z[3]) < .0015, json.dumps(z))
        touch = rows.engine == "chromium"
        s = Sheet(b, FOOT, mine, **(PHONE if touch else DESK))
        auto = s.at()
        s.slide(.75, .3, touch)
        z = [auto["at"], auto["kept"], s.at()["at"]]
        s.shut().open()
        z.append(s.at()["at"])
        s.pg.wait_for_function("() => { const d = JSON.parse(localStorage.getItem('skribl_autosave_v1') || 'null'); return d && d.bloob && d.bloob.place; }", timeout=9000)
        s.pg.goto(BASE + "/skribl-pad")
        s.pg.wait_for_function(waits.EDITOR_UP)
        s.pg.wait_for_function("() => (window.bloob || bloob).kept()")
        s.open()
        z.append(s.at()["at"])
        check("slid, it is kept with the drawing: the sheet closed and opened again, and the Pad opened again, it stands where it was put, not in the corner it was given", z[0] == [0, 1] and z[1] is None and near(z[2], z[3]) and near(z[2], z[4]) and not near(z[2], z[0]), json.dumps(z))
        s.pg.locator("#postName").focus()
        was = s.at()["at"]
        for k in ("ArrowLeft", "ArrowLeft", "ArrowDown"):
            s.pg.keyboard.press(k)
        s.pg.wait_for_timeout(80)
        z = [was, s.at()["at"], s.at()["kept"], s.pg.evaluate("() => document.activeElement.id")]
        check("...and the arrow keys move it, a little at a time", abs(z[0][0] - z[1][0] - .08) < .01 and abs(z[1][1] - z[0][1] - .04) < .01 and near(z[1], z[2]) and z[3] == "postName", json.dumps(z))
        kept = s.pg.evaluate("() => { const B = window.bloob || bloob, w = B.kept(); B.typed({ text: w.text + ' Always.', look: w.look }); return [B.place(), B.kept().place]; }")
        check("...the words typed again, it stands where it stood", near(kept[0], z[1]) and kept[0] == kept[1], json.dumps(kept))
        pid, sid = s.post()
        s.s.close()
        t = told(Asks(owner).page("/p/" + pid))
        check("...and posted, that is where it stands", len(t) == 1 and near([float(v) for v in t[0].split(" ")], z[1]), json.dumps([t, z[1]]))

    @part(5)
    def _():
        A, a = post("Over here.", {**poem, "place": [0.2, 0.3]})
        B, _b = post("At the bottom left.", {**poem, "place": [0, 1]})
        saw = {}
        for name, go in (("a post", lambda s: s.page(A).end()), ("Home", lambda s: s.home(A)), ("a link", lambda s: s.link(a))):
            s = See(b, **PHONE)
            go(s)
            s.pg.wait_for_timeout(350)
            saw[name] = s.run(ON)
            s.close()
        check("on a post, on Home and on a link it stands in the one place", all(v[0] == "0.2 0.3" for v in saw.values()) and max(v[1] for v in saw.values()) - min(v[1] for v in saw.values()) < .05 and max(v[2] for v in saw.values()) - min(v[2] for v in saw.values()) < .05
              and max(v[1] for v in saw.values()) < .42 and max(v[2] for v in saw.values()) < .42, json.dumps(saw))
        s = See(b, **PHONE).home(B)
        s.pg.wait_for_timeout(300)
        z = s.run(STAND)
        s.press("bloob").press("skribl").close()
        s = See(b, **PHONE).page(B)
        s.pg.wait_for_selector(".post-page .db-end.is-up button")
        s.pg.wait_for_timeout(300)
        y = s.run(STAND)
        s.close()
        check("...at the bottom left, what says how long it took, and what offers to draw back, have stepped to the other end, and the name is touched there as anywhere", z["in"][0] <= 12 and z["in"][3] <= 22 and z["pill"] and z["pill"][0] > 358 / 3 and not z["clash"] and z["hit"] == [True] * 3 and y["ends"] >= 1 and not y["clash"], json.dumps([z, y]))

    @part(6)
    def _():
        SAID = "() => { const h = document.querySelector('.skribl-hint'), n = document.getElementById('postName').getBoundingClientRect(); if (!h || h.hidden || +getComputedStyle(h).opacity < .99) return null; const r = h.getBoundingClientRect(), a = getComputedStyle(h, '::after'), q = h.querySelector('.skribl-hint-text'), z = q.getBoundingClientRect(); h.style.pointerEvents = 'auto'; const top = document.elementFromPoint(z.left + z.width / 2, z.top + z.height / 2); h.style.pointerEvents = ''; return { says: q.textContent, seen: h.contains(top), in: [r.left, innerWidth - r.right, innerHeight - r.bottom].map(Math.round), under: Math.round(r.top - n.bottom), on: Math.round(r.left + parseFloat(a.left) + parseFloat(a.width) / 2 - (n.left + n.width / 2)) }; }"  # noqa: E731
        MOVES = "() => { window.MV = []; new MutationObserver(() => { const h = document.querySelector('.skribl-hint'); if (h && !h.hidden && !MV.length) { const n = document.getElementById('postName'), x = n.getBoundingClientRect().left; MV.push(0); (function look() { MV.push(Math.round((n.getBoundingClientRect().left - x) * 10) / 10); if (MV.length < 160) requestAnimationFrame(look); })(); } }).observe(document.documentElement, { subtree: true, childList: true, attributes: true, attributeFilter: ['hidden', 'class'] }); }"
        got = {}
        for name, lines, kw in (("a phone", BARE, PHONE), ("at the other end", FOOT, PHONE), ("held still", BARE, dict(PHONE, reduced_motion="reduce")), ("a desk", BARE, DESK)):
            s = Sheet(b, lines, mine, tips=True, watch=MOVES, **kw)
            s.pg.wait_for_function(SAID, timeout=4000)
            s.pg.wait_for_function("() => MV.length >= 160", timeout=9000)      # (the name has slid and is back)
            z = s.pg.evaluate(SAID)
            z["slides"] = s.pg.evaluate("() => [Math.min(...MV), Math.max(...MV), MV[MV.length - 1]]")
            got[name] = z
            if name == "a phone":
                # (In the middle of what it says, whatever of the sheet's is there: a field, or one of its buttons.)
                x, y, under = s.pg.evaluate("() => { const h = document.querySelector('.skribl-hint'), r = h.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2; for (const e of document.elementsFromPoint(x, y)) { const f = !h.contains(e) && e.closest('input, button, textarea'); if (f) { window.UNDER = f; return [x, y, f.nodeName]; } } return [x, y, null]; }")
                (s.pg.touchscreen.tap if kw is PHONE else s.pg.mouse.click)(x, y)
                s.pg.wait_for_function("() => { const h = document.querySelector('.skribl-hint'); return !h || h.hidden; }", timeout=2000)
                focus = s.pg.evaluate("() => document.activeElement === window.UNDER")
                s.shut().open()
                s.pg.wait_for_timeout(500)
                again = s.pg.evaluate(SAID)
            s.s.close()
        good = all(v["says"] == "Slide your name anywhere on it." and v["seen"] and min(v["in"]) >= 14 and 8 <= v["under"] <= 14 and abs(v["on"]) <= 2 for v in got.values())
        check("that it slides is said in the sheet, over what is there, its arrow on the name", good, json.dumps(got))
        # A MACHINE HELD UP AS THE SHEET RISES (red once on main, Dec 29: the arrow 3px off on a desk): its rise stands still a while half way, frame after
        # frame the same, and goes on.
        HELD_UP = "() => { const s = document.getElementById('postSheet'), o = document.getElementById('postOverlay'); new MutationObserver(() => { const a = !window.__held && o.classList.contains('open') && s.getAnimations().filter((x) => x.transitionProperty === 'transform')[0]; if (!a) return; window.__held = 1; a.pause(); a.currentTime = 60; setTimeout(() => { a.play(); window.__held = 2; }, 500); }).observe(o, { attributes: true }); }"
        late = {}
        for name, kw in (("a desk", DESK), ("a phone", PHONE)):
            s = Sheet(b, BARE, mine, tips=True, watch=HELD_UP, **kw)
            s.pg.wait_for_function(SAID, timeout=6000)
            s.pg.wait_for_timeout(1600)      # (the name has slid and is back)
            late[name] = {k: v for k, v in s.pg.evaluate(SAID).items() if k in ("under", "on")}
            late[name]["held"] = s.pg.evaluate("() => window.__held || 0")
            s.s.close()
        check("...on a machine held up half way through the sheet's rise too: the arrow is on the name where it comes to stand", all(v["held"] == 2 and abs(v["on"]) <= 2 and 8 <= v["under"] <= 14 for v in late.values()), json.dumps(late))
        check("...the name slides a little and back as it is said, towards the paper's middle; and not where motion is held still", got["a phone"]["slides"][0] < -15 and got["at the other end"]["slides"][1] > 15 and got["held still"]["slides"] == [0, 0, 0] and all(abs(v["slides"][2]) < .6 for v in got.values()), json.dumps({k: v["slides"] for k, v in got.items()}))
        check("...a press goes through it to what is under it, and puts it away; and it is not said again", under is not None and focus is True and again is None, json.dumps([under, focus, again]))

    pen.close()
    b.close()

rows.end(7)
