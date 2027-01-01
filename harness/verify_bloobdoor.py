"""A BLOOB'S OWN DOOR: Make's third, beside Draw and Flip, and the paper that opens on its words' side, ready to write (FUTURE.md 6az, "WHERE ONE IS BEGUN"; the
owner's "Yes, a third door in Make", Dec 31, and their yes to its pictures).

   1. WHO HAS IT: the site's admin alone for now (social/compose.py bloob_door), in Make and the Studio; nobody where a post takes no words.
   2. THREE DOORS OF ONE SIZE, on a phone, a narrow one and a computer, each its mark, its name and what it does on one line; and the one left where somebody
      draws back is as it was.
   3. ITS FIRST FRAME IS ITS LAST, dot for dot: the paper, the pill at Bloob and the words' own tools, with every script held back, light and dark, phone and
      desk (_skribl_words_first.html is a copy of what lib/bloobside.js makes, and this holds the two together).
   4. TYPED BEFORE ANY FILE HAS COME: it shows, in the middle of the paper; the finger stays in the field as the ink comes; nothing typed is lost, not a letter
      of what was typed across the change.
   5. THE PAGE GONE BEFORE THEY CAME: what was typed is in the field at the next open, of the same door alone.
   6. ONE OF ITS FILES DOES NOT COME WITH THE PAGE: asked for again, it goes on with what was typed; not to be had, the page says so and the words stay.
   7. "WRITE ANYTHING" stands where "Draw anything" does on the other side, goes to mist and never shows again after; what is left is the place the writing
      begins; a letter typed takes it at once; New says it again, and stays on the words' side. "Draw anything" waits to be turned to.
   8. THE DOORS IN EVERY ORDER: one paper, turned to the side whose door was pressed; words alone are never turned to an empty drawing; a reload loses nothing.
   9. Which door is open, and what the editor is called, is said for somebody who can't see it.
  10. NOWHERE ELSE: not a byte of it on the Pad's own page, nor on one with no other side.
  11. A SIDE IS FOR THE ONE PRESS THAT ASKED FOR IT: a saved drawing opened after is on its drawing; and a door pressed while the other's paper is still coming is the
      one that is answered.

A site of its own (harness/namesite.py). BLOOBDOOR_ONLY=<n>[,<m>] runs those parts; BLOOBDOOR_ENGINE=webkit asks another engine.
"""
import io
import json
import re
import sys

from namesite import BASE, DESK, PHONE, Asks, ERRS, Image, ImageChops, Rows, See, app, drawing, juno, owner, post, sync_playwright  # noqa: F401
import browsing

R = Rows("BLOOBDOOR", __file__)
part, check = R.part, R.check
POEM = "The hill remembers\neveryone who sat on it"
WORDS, DRAWN = "/skribl-pad?compose=1&bloob=1&side=bloob", "/skribl-pad?compose=1&bloob=1"
NIGHT = dict(color_scheme="dark")
DESK2 = dict(DESK, device_scale_factor=2)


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


SCRIPTS = lambda u: ".js" in u and not any(k in u for k in ("chromefit", "canvassizes"))      # noqa: E731 -- (all but the two the page lays itself out with)
UP = "() => document.documentElement.classList.contains('skribl-fit') && performance.getEntriesByName('first-contentful-paint').length > 0"
HERE = "() => !!window.SkriblSides && !!(window.__skriblBoot && window.__skriblBoot.pad)"
STATE = """() => ({ side: window.SkriblSides ? SkriblSides.side() : 'none yet', words: (document.querySelector('.bl-field') || {}).value || '', lines: strokeGroups.length, kept: (bloob.kept() || {}).text || '' })"""


def opened(b, path=WORDS, hold=None, never=False, who=None, **kw):
    s = See(b, who=who, **kw)
    held = Held(s.pg, hold, never) if hold else None
    s.pg.goto(BASE + path, wait_until="commit")
    s.pg.wait_for_function(UP, polling=30)
    s.pg.wait_for_timeout(200)
    return s, held


def shot(s, clip=None):
    return Image.open(io.BytesIO(s.pg.screenshot(**({"clip": clip} if clip else {})))).convert("RGB")


def apart(a, b_, over=14):
    d = ImageChops.difference(a, b_).convert("L").point(lambda v: 255 if v > over else 0)
    return d.histogram()[255], d.getbbox()


def tap(s, sel="#bloobPaper"):
    r = s.pg.evaluate("(q) => { const r = document.querySelector(q).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", sel)
    (s.pg.touchscreen.tap if s.touch else s.pg.mouse.click)(*r)
    s.pg.wait_for_timeout(120)


with sync_playwright() as p:
    b = getattr(p, R.engine).launch(args=["--disable-lcd-text"] if R.engine == "chromium" else [])

    @part(1)
    def _():
        def has(who, path="/"):
            t = Asks(who).page(path)
            return ['data-compose-open="bloob"' in t or "side=bloob" in t, "make-three" in t, "It plays back the way you drew it." in t]
        seen = {"the admin": has(owner), "a member": has(juno), "signed out": has(None), "the admin's Studio": has(owner, "/studio"), "a member's Studio": has(juno, "/studio")}
        yes, no = [True, True, False], [False, False, True]
        check("Make has a Bloob's door for the site's admin, in Make and in the Studio, and for nobody else: everybody else's two doors say what they said",
              seen == {"the admin": yes, "a member": no, "signed out": no, "the admin's Studio": yes, "a member's Studio": no}, json.dumps(seen))
        got = {}
        try:
            for said in ("1", "0"):
                app.config["SKRIBL_SOCIAL_BLOOB_DOOR"] = said
                got[said] = [has(w)[0] for w in (owner, juno, None)]
            app.config.update(SKRIBL_SOCIAL_BLOOB_DOOR="1", SKRIBL_SOCIAL_BLOOBS="0")
            got["no words in a post"] = [has(w)[0] for w in (owner, juno, None)]
        finally:
            app.config.pop("SKRIBL_SOCIAL_BLOOB_DOOR"), app.config.pop("SKRIBL_SOCIAL_BLOOBS", None)
        ahead = {n: re.search(r'data-files="([^"]+)"', Asks(w).page("/")).group(1).replace("&amp;", "&") for n, w in (("the admin", owner), ("a member", juno))}
        lists = {n: {u.split("?")[0] for u in Asks(owner).page(a).split("\n")} for n, a in ahead.items()}
        words = {"/static/skribl/" + f for f in ("bloob.css", "editor_bloob.js", "lib/bloob.js", "lib/bloobside.js", "lib/bloobwatch.js", "lib/textlook.js")}
        check("...the words' files come ahead with the Pad's, for whoever has the door (the app's splash, a finger on Make), beside every one that Draw asks for; nobody else is sent them",
              "side=bloob" in ahead["the admin"] and "side=" not in ahead["a member"] and lists["the admin"] - lists["a member"] == words and lists["a member"] < lists["the admin"], json.dumps([ahead, sorted(lists["the admin"] - lists["a member"])]))
        check("...everybody's once it is said so, nobody's once it is said not, and nobody's where a post takes no words", got == {"1": [True] * 3, "0": [False] * 3, "no words in a post": [False] * 3}, json.dumps(got))

    DOORS = """() => [...document.querySelectorAll('.cmp-doors .make-door')].filter(e => e.getClientRects().length).map(e => { const r = e.getBoundingClientRect(), q = e.querySelector('.make-words > span'), n = e.querySelector('b'), i = e.querySelector('.make-ic').getBoundingClientRect(), R = document.createRange(); R.selectNodeContents(q);
      return { name: n.textContent, says: q.textContent, box: [r.left, r.top, r.width, r.height].map(v => +v.toFixed(1)), lines: new Set([...R.getClientRects()].map(c => Math.round(c.top))).size, fits: q.scrollWidth <= q.clientWidth + 1 && R.getBoundingClientRect().width <= r.width, under: n.getBoundingClientRect().top >= i.bottom - 1, row: (p => [p.left, p.right])(e.parentElement.getBoundingClientRect()), mark: e.querySelectorAll('svg').length }; })"""

    def make(s):
        s.pg.evaluate("() => [...document.querySelectorAll('[data-make]')].filter(e => e.getClientRects().length)[0].click()")
        s.pg.wait_for_function("() => document.querySelector('#composeSheet.is-open') && !document.querySelector('#composeSheet .make-sheet').getAnimations().length")

    @part(2)
    def _():
        for where, kw in (("a phone", PHONE), ("a narrow phone", dict(PHONE, viewport={"width": 320, "height": 640})), ("a computer", DESK2)):
            s = See(b, **kw)
            s.pg.goto(BASE + "/")
            make(s)
            d = s.pg.evaluate(DOORS)
            same = lambda i: max(x["box"][i] for x in d) - min(x["box"][i] for x in d) <= 1      # noqa: E731
            check(f"{where}: three doors of one size in one row, each its mark over its name and what it does",
                  [x["name"] for x in d] == ["Draw", "Flip", "Bloob"] and [x["says"] for x in d] == ["It plays back.", "It moves.", "It writes itself."] and same(1) and same(2) and same(3)
                  and all(x["fits"] and x["under"] and x["mark"] == 1 and x["box"][3] >= 100 for x in d) and (where == "a narrow phone" or all(x["lines"] == 1 for x in d)), json.dumps(d))
            s.ctx.close()
        for where, kw in (("a phone", PHONE), ("a computer", DESK2)):
            s = See(b, who=juno, **kw)
            s.pg.goto(BASE + "/")
            make(s)
            d = s.pg.evaluate(DOORS)
            check(f"{where}: a member's two are as they were, side by side, one size, with what they said",
                  [x["name"] for x in d] == ["Draw", "Flip"] and [x["says"] for x in d] == ["It plays back the way you drew it.", "A flip book: draw page by page, and it moves."]
                  and all(abs(d[0]["box"][i] - d[1]["box"][i]) <= 1 for i in (1, 2, 3)) and d[1]["box"][0] >= d[0]["box"][0] + d[0]["box"][2] and all(x["fits"] for x in d)
                  and abs(d[0]["box"][0] - d[0]["row"][0]) <= 1 and abs(d[1]["box"][0] + d[1]["box"][2] - d[1]["row"][1]) <= 1, json.dumps(d))
            s.ctx.close()
        pid, _sid = post("A house", who=juno)
        s = See(b, **PHONE)
        s.home(pid, ready=False)
        s.pg.evaluate("(q) => document.querySelector(q + ' .db-pen').click()", s.q)
        s.pg.wait_for_function("() => document.querySelector('#composePad.is-ready')", timeout=30000)
        s.pg.evaluate("() => { const f = document.querySelector('#composePad iframe').contentWindow; f.document.getElementById('composeCloseBtn').click(); }")
        s.pg.wait_for_function("() => document.getElementById('composePad').hidden && document.querySelector('#composeSheet.is-open')", timeout=8000)
        d = s.pg.evaluate(DOORS)
        check("drawing back on somebody the one door left is Draw, across the row, its name beside its mark as it was", len(d) == 1 and d[0]["name"] == "Draw" and not d[0]["under"] and d[0]["box"][2] > 300, json.dumps(d))
        s.ctx.close()

    @part(3)
    def _():
        CLIPS = """() => { const r = (q) => { const c = document.querySelector(q).getBoundingClientRect(); return { x: c.left, y: c.top, width: c.width, height: c.height }; }, p = r('#bloobPaper'), g = r('#sidePill');
          return { paper: p, 'the pill': { x: g.x - 3, y: g.y - 3, width: g.width + 6, height: g.height + 6 }, 'what is under it': { x: 0, y: p.y + p.height + 2, width: innerWidth, height: innerHeight - p.y - p.height - 2 } }; }"""
        for path, which in ((WORDS, "in a post"), ("/skribl-pad?side=bloob", "on its own page")):
            for theme in ("light", "dark"):
                for where, kw in (("a phone", PHONE), ("a desk", DESK2)):
                    s, held = opened(b, path, SCRIPTS, color_scheme=theme, **kw)
                    hide = "() => { const s = document.createElement('style'); s.textContent = '.bl-caret, .autosave-status { visibility: hidden !important } textarea { caret-color: transparent !important }'; document.head.append(s); }"
                    s.pg.evaluate(hide)
                    clips = s.pg.evaluate(CLIPS)
                    was = {k: shot(s, c) for k, c in clips.items()}
                    held.go()
                    s.pg.wait_for_function(HERE, polling=30, timeout=40000)
                    s.pg.wait_for_timeout(350)
                    now, moved = {k: shot(s, c) for k, c in clips.items()}, s.pg.evaluate(CLIPS) != clips
                    off = {k: apart(was[k], now[k]) for k in clips}
                    gray = was["paper"].convert("L").resize((400, 400))
                    ground = gray.getpixel((20, 120))
                    ink = sum(gray.histogram()[v] for v in range(256) if abs(v - ground) > 40)
                    check(f"{which}, {theme}, {where}: the first frame is the words' side itself, dot for dot: its paper saying Write anything, the pill at Bloob, its tools",
                          not moved and all(n <= 4 for n, _ in off.values()) and ink > 60, json.dumps({k: v for k, v in off.items()}) + f"; {ink} dots of writing")
                    s.ctx.close()
        # The template's copy beside what the two scripts make where there is none: every part, every tool's picture, its name and its tip.
        TELL = """() => { const say = (e, d) => { const a = [...e.attributes].filter((x) => !['style', 'data-tip', 'title'].includes(x.name) && !(e.className === 'bl-field' && x.name === 'aria-label')).map((x) => x.name + '=' + x.value).sort().join(' '), tip = e.getAttribute('data-tip') || e.getAttribute('title');
          return [' '.repeat(d) + e.tagName.toLowerCase() + ' ' + a + ' / ' + (tip || '') + ' / ' + (e.children.length ? '' : e.textContent.trim()), ...[...e.children].filter((c) => !c.classList.contains('bl-quiet')).flatMap((c) => say(c, d + 1))]; };
          return [...say(document.getElementById('bloobDock'), 0), ...say(document.getElementById('bloobPaper'), 0)]; }"""
        ways = []
        for path in ("/skribl-pad?side=bloob", "/skribl-pad"):
            s, _h = opened(b, path, **PHONE)
            s.pg.evaluate("() => skriblSide('bloob', true)")
            s.pg.wait_for_function(HERE, timeout=40000)
            s.pg.wait_for_function("() => SkriblSides.side() === 'bloob' && !SkriblSides.moving() && !document.querySelector('.bl-was, .bl-early')")
            ways.append(s.pg.evaluate(TELL))
            s.ctx.close()
        apart_ = [x for x in ways[0] if x not in ways[1]] + [x for x in ways[1] if x not in ways[0]]
        check("...and it is what the pill brings, part for part: every tool, its picture, its name and its tip (but the field's name and the quiet words, which say what a paper begun on them is for)",
              ways[0] == ways[1] and len(ways[0]) > 30, json.dumps([len(w) for w in ways] + apart_[:6]))

    @part(4)
    def _():
        for where, kw in (("a phone", PHONE), ("a desk", DESK2)):
            s, held = opened(b, WORDS, SCRIPTS, **kw)
            if s.touch:
                tap(s)
            s.pg.keyboard.type(POEM, delay=10)
            s.pg.wait_for_timeout(200)
            pap = s.pg.evaluate("() => { const c = document.querySelector('#bloobPaper').getBoundingClientRect(); return { x: c.left, y: c.top, width: c.width, height: c.height }; }")
            im = shot(s, pap).convert("L")
            g = im.getpixel((30, im.height // 2))
            box = im.point(lambda v: 255 if abs(v - g) > 60 else 0).crop((8, 8, im.width - 8, im.height - 8)).getbbox()
            mid = box and (box[1] + box[3]) / 2 + 8
            early = s.pg.evaluate("() => [document.activeElement.className, !!window.SkriblSides, getComputedStyle(document.querySelector('.bl-quiet')).opacity]")
            check(f"{where}: typed before any file has come, it shows at once, in the middle of the paper, and “Write anything” has stepped aside",
                  bool(box) and abs(mid - im.height / 2) < im.height * .03 and early[:2] == ["bl-field", False] and float(early[2]) < .05, json.dumps([box, im.size, early]))
            held.go()
            s.pg.keyboard.type(" and watched the moon, all night long", delay=25)
            s.pg.wait_for_function(HERE, polling=30, timeout=40000)
            s.pg.keyboard.type(".", delay=10)
            s.pg.wait_for_function("() => !document.querySelector('.bl-was') && !document.querySelector('.bl-early')")
            s.pg.wait_for_timeout(300)
            z = s.pg.evaluate("() => [document.activeElement.className, document.querySelector('.bl-field').value, bloob.kept().text, document.querySelector('.bl-field').selectionStart, document.querySelectorAll('.bl-field').length, document.querySelectorAll('.bl-dock').length, localStorage.getItem('skribl_early_words:pad'), getComputedStyle(document.querySelector('.bl-field')).color]")
            whole = POEM + " and watched the moon, all night long."
            tiles = s.pg.evaluate("() => [...document.querySelectorAll('.bl-tile')].reduce((n, c) => n + [...c.getContext('2d').getImageData(0, 0, c.width, c.height).data].filter((v, i) => i % 4 === 3 && v > 128).length, 0)")
            check(f"{where}: ...the ink takes over under the finger: not a letter of what was typed across it lost, the field the same one and still held, and kept with the drawing",
                  z[:6] == ["bl-field", whole, whole, len(whole), 1, 1] and z[6] is None and z[7].replace(" ", "").endswith(",0)") and tiles > 2000, json.dumps([*z, tiles]))
            s.ctx.close()

    @part(5)
    def _():
        s, held = opened(b, "/skribl-pad?side=bloob", SCRIPTS, **PHONE)
        tap(s)
        s.pg.keyboard.type("Typed too soon", delay=10)
        s.pg.wait_for_timeout(100)
        s.pg.goto("about:blank")
        held.shut = False
        s.pg.goto(BASE + DRAWN)
        s.pg.wait_for_function("() => !!(window.__skriblBoot && window.__skriblBoot.pad)")
        other = s.pg.evaluate("() => [(document.querySelector('.bl-field') || {}).value || '', localStorage.getItem('skribl_early_words:pad')]")
        s.pg.goto(BASE + "/skribl-pad?side=bloob")
        s.pg.wait_for_function(HERE, timeout=40000)
        s.pg.wait_for_timeout(300)
        got = s.pg.evaluate(STATE)
        check("the page gone before its files had come: what was typed is there at the next open of the same door, kept with the drawing, and at no other",
              other == ["", "Typed too soon"] and got["words"] == got["kept"] == "Typed too soon" and got["side"] == "bloob", json.dumps([other, got]))
        s.ctx.close()

    @part(6)
    def _():
        s = See(b, who=None, **PHONE)
        lost = Held(s.pg, "**/lib/bloobside.js*", never=True)
        s.pg.goto(BASE + "/skribl-pad?side=bloob", wait_until="commit")
        s.pg.wait_for_function(UP, polling=30)
        tap(s)
        s.pg.keyboard.type("Still here", delay=10)
        s.pg.wait_for_function("() => /didn.t reach us/.test(document.body.innerText)", timeout=15000)
        a = s.pg.evaluate("() => [document.querySelector('.bl-field').value, localStorage.getItem('skribl_early_words:pad'), !!window.SkriblSides]")
        lost.shut = False
        s.pg.evaluate("() => skriblSide('bloob')")
        s.pg.wait_for_function(HERE, timeout=40000)
        s.pg.wait_for_timeout(300)
        z = s.pg.evaluate(STATE)
        check("a file of its own that cannot come: asked for again by the page itself, and then it says so, and what was typed stays in the field and is kept for the next open",
              a == ["Still here", "Still here", False] and lost.seen >= 2, json.dumps([a, lost.seen]))
        check("...and once it comes, a press on the pill goes on with it", z["words"] == z["kept"] == "Still here" and z["side"] == "bloob", json.dumps(z))
        ERRS[:] = [e for e in ERRS if "did not come" not in e]
        s.ctx.close()

    @part(7)
    def _():
        MID = "(q) => { const r = document.querySelector(q).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2, r.height].map(v => +v.toFixed(1)); }"
        s, _h = opened(b, WORDS, **PHONE)
        s.pg.wait_for_function(HERE, timeout=40000)
        here = s.pg.evaluate(MID, ".bl-quiet svg")
        # From the moment it is mist: at every frame, whether its own line is on the screen, and how much of it.
        s.pg.evaluate("""() => { window.SAW = []; const q = document.querySelector('.bl-quiet'), g = q.querySelector('path'); (function go() { const o = +getComputedStyle(q).opacity, on = g.getClientRects().length && o > .02; SAW.push([on ? +(g.getAttribute('d').length * o).toFixed(0) : 0, !!q.querySelector('.canvas-empty-mist')]); requestAnimationFrame(go); })(); }""")
        s.pg.wait_for_function("() => SAW.some(x => x[1]) && !document.querySelector('.bl-quiet .canvas-empty-mist')", timeout=15000)
        s.pg.wait_for_timeout(500)
        saw = s.pg.evaluate("() => SAW")
        first = next(i for i, x in enumerate(saw) if x[1])
        last = max(i for i, x in enumerate(saw) if x[1])
        after = [x[0] for x in saw[last + 1:]]
        waits_ = s.pg.evaluate("() => { const c = document.querySelector('.bl-caret'), r = c.getBoundingClientRect(), p = document.getElementById('bloobPaper').getBoundingClientRect(); return [c.classList.contains('on'), document.activeElement === document.body, +((r.top + r.height / 2 - p.top) / p.height).toFixed(2), +((r.left - p.left) / p.width).toFixed(2)]; }")
        check("“Write anything” goes to mist, and once it has gone is never on the paper again", first > 0 and saw[0][0] > 500 and saw[last][0] < saw[0][0] * .2 and max(after) == 0 and len(after) > 10, json.dumps([saw[0], saw[last], len(saw), max(after, default=None), len(after)]))
        check("...and what is left on a phone is the place the writing begins, coming and going by itself, with nobody's finger in the field", waits_[:2] == [True, True] and .44 < waits_[2] < .56 and waits_[3] < .15, json.dumps(waits_))
        s.pg.evaluate("() => SkriblSides.turn('skribl')")
        s.pg.wait_for_function("() => SkriblSides.side() === 'skribl' && !SkriblSides.moving()")
        s.pg.wait_for_timeout(150)
        there = s.pg.evaluate(MID, "#canvasEmptyHint svg")
        on = s.pg.evaluate("() => [document.querySelector('#canvasEmptyHint svg').getAttribute('data-state'), getComputedStyle(document.getElementById('canvasEmptyHint')).opacity]")
        check("...it stood where “Draw anything” does on the other side, which has waited to be turned to", abs(here[0] - there[0]) <= 1 and abs(here[1] - there[1]) <= 1 and on == ["done", "1"], json.dumps([here, there, on]))
        s.pg.wait_for_function("() => document.querySelector('#canvasEmptyHint').classList.contains('is-gone')", timeout=12000)
        s.ctx.close()

        s, _h = opened(b, WORDS, **DESK2)
        s.pg.wait_for_function(HERE, timeout=40000)
        s.pg.keyboard.type("O", delay=5)
        s.pg.wait_for_timeout(420)
        typed = s.pg.evaluate("() => [document.activeElement.className, +getComputedStyle(document.querySelector('.bl-quiet')).opacity, document.querySelector('.bl-field').value]")
        s.pg.keyboard.press("Backspace")
        s.pg.wait_for_timeout(400)
        rubbed = s.pg.evaluate("() => +getComputedStyle(document.querySelector('.bl-quiet')).opacity")
        check("on a desk the caret is there to write at; a letter typed takes the words at once, and rubbed out again it leaves the paper bare", typed[0] == "bl-field" and typed[1] < .05 and typed[2] == "O" and rubbed < .05, json.dumps([typed, rubbed]))
        new = []
        for more in ("nce", "Twice"):
            s.pg.evaluate("() => SkriblSides.words.start()")
            s.pg.keyboard.type(more, delay=5)
            s.pg.wait_for_timeout(100)
            s.pg.evaluate("() => resetAll()")
            s.pg.wait_for_timeout(500)
            new.append(s.pg.evaluate("() => [SkriblSides.side(), document.querySelector('.bl-field').value, +getComputedStyle(document.querySelector('.bl-quiet')).opacity, bloob.kept()]"))
        check("New there begins another on the side that is up, and says it again; and so does the next", new == [["bloob", "", 1, None]] * 2, json.dumps(new))
        s.ctx.close()

        s, _h = opened(b, WORDS, reduced_motion="reduce", **PHONE)
        s.pg.wait_for_function(HERE, timeout=40000)
        s.pg.wait_for_function("() => +getComputedStyle(document.querySelector('.bl-quiet')).opacity < .02", timeout=9000)
        check("with no motion wanted they fade, and no mist is made", s.pg.evaluate("() => !document.querySelector('.canvas-empty-mist') && document.querySelector('.bl-caret').classList.contains('on')"))
        s.ctx.close()

    def frame(s):
        return next(f for f in s.pg.frames if "compose=1" in f.url)

    def settled(s):
        s.pg.wait_for_function("() => document.querySelector('#composePad.is-open.is-ready')", timeout=30000)
        f = frame(s)
        f.wait_for_function("() => !!(window.__skriblBoot && window.__skriblBoot.pad) && !(window.SkriblSides && SkriblSides.moving())")
        f.wait_for_timeout(450)
        return f

    def press_(s, which):
        s.pg.evaluate("(k) => document.querySelector('[data-compose-open=' + k + ']').click()", which)

    def door_(s, which):
        press_(s, which)
        return settled(s)

    def shut_(s):
        frame(s).evaluate("() => document.getElementById('composeCloseBtn').click()")
        s.pg.wait_for_function("() => document.getElementById('composePad').hidden")

    @part(8)
    def _():
        for where, kw in (("a phone", PHONE), ("a desk", DESK2)):
            s = See(b, **kw)
            s.pg.goto(BASE + "/")
            make(s)

            door, shut = (lambda which: door_(s, which)), (lambda: shut_(s))      # noqa: E731

            def at(f):
                return [*f.evaluate(STATE).values()][:3]
            said = []
            f = door("bloob"); said.append(at(f)); shut()                                                  # noqa: E702
            f = door("pad"); said.append(at(f)); shut()                                                    # noqa: E702
            f = door("bloob"); f.evaluate("() => SkriblSides.words.start()"); s.pg.keyboard.type("One two", delay=8); f.wait_for_timeout(300); said.append(at(f)); shut()      # noqa: E702
            f = door("pad"); said.append(at(f)); shut()                                                    # noqa: E702
            f = door("bloob")
            f.evaluate("() => SkriblSides.turn('skribl')")
            f.wait_for_function("() => SkriblSides.side() === 'skribl' && !SkriblSides.moving()")
            r = s.pg.evaluate("() => { const o = document.querySelector('#composePad iframe').getBoundingClientRect(), c = document.querySelector('#composePad iframe').contentDocument.getElementById('canvas').getBoundingClientRect(); return [o.left + c.left, o.top + c.top, c.width, c.height]; }")
            s.pg.mouse.move(r[0] + r[2] * .2, r[1] + r[3] * .3)
            s.pg.mouse.down()
            for i in range(14):
                s.pg.mouse.move(r[0] + r[2] * (.2 + i * .04), r[1] + r[3] * (.3 + .01 * (i % 4)))
            s.pg.mouse.up()
            f.wait_for_timeout(300)
            shut()
            f = door("bloob"); said.append(at(f)); shut()                                                  # noqa: E702
            f = door("pad"); said.append(at(f))                                                            # noqa: E702
            f.wait_for_timeout(1600)
            shut()
            want = [["bloob", "", 0], ["skribl", "", 0], ["bloob", "One two", 0], ["bloob", "One two", 0], ["bloob", "One two", 1], ["skribl", "One two", 1]]
            check(f"{where}: one paper, and the door pressed says which side of it is up: a Bloob its words', Draw the drawing's, but never an empty drawing over words alone", said == want, json.dumps(said))
            back = []
            for which in ("bloob", "pad"):
                s.pg.reload()
                make(s)
                f = door(which)
                f.wait_for_timeout(500)
                g = f.evaluate(STATE)
                back.append([g["side"] if which == "bloob" else f.evaluate("() => document.body.classList.contains('on-bloob')"), g["kept"], g["lines"]])
                f.wait_for_timeout(1200)
                shut()
            check(f"{where}: ...the page gone and come back to, both are there, by either door", back == [["bloob", "One two", 1], [False, "One two", 1]], json.dumps(back))
            s.ctx.close()

    @part(11)
    def _():
        # A side is for the one press that asked for it: a saved drawing opened after the Bloob's door is on its drawing, and is not called a paper to write on.
        s = See(b, **PHONE)
        s.pg.goto(BASE + "/skribl-pad")
        s.pg.wait_for_timeout(300)
        kept = s.pg.evaluate("""async (payload) => { await fetch('/api/drafts', { credentials: 'same-origin' });
          const tok = (document.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || '';
          const r = await fetch('/api/drafts', { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': decodeURIComponent(tok) }, body: JSON.stringify({ kind: 'pad', title: 'A hill', payload }) });
          return (await r.json()).id; }""", drawing())
        s.pg.goto(BASE + "/")
        make(s)
        said = s.pg.evaluate("""() => ['bloob', ''].map((has) => { const f = document.createElement('iframe'), h = SkriblComposeHost.create({ frame: f, src: '/pad?compose=1', bloob: !!has }), at = () => f.getAttribute('src'), out = [];
          h.side('bloob'); h.open(); out.push(at()); h.openDraft('d1'); out.push(at()); h.clear(); h.open(); out.push(at()); h.destroy(); return out; })""")
        check("to any host: a side is for the one opening it was said before, never for a draft's after it; and a host that takes no words has no side to ask for",
              said == [["/pad?compose=1&bloob=1&side=bloob", "/pad?compose=1&bloob=1&draft=d1", "/pad?compose=1&bloob=1"], ["/pad?compose=1", "/pad?compose=1&draft=d1", "/pad?compose=1"]], json.dumps(said))
        door_(s, "bloob")
        shut_(s)
        s.pg.evaluate("() => document.querySelector('#composeSheet [data-compose-yours]').click()")
        s.pg.wait_for_selector(f"#composeSheet [data-pick-draft='{kept}']")
        s.pg.evaluate("(id) => document.querySelector(`#composeSheet [data-pick-draft='${id}']`).click()", kept)
        f = settled(s)
        f.wait_for_function("() => strokeGroups.length > 0", timeout=30000)
        f.wait_for_timeout(300)
        got = [*f.evaluate("() => [document.body.classList.contains('on-bloob'), (bloob.kept() || {}).text || '']"), "side=" in f.url, s.pg.evaluate("() => document.querySelector('#composePad .facepad-sheet').getAttribute('aria-label')")]
        check("a saved drawing opened after the Bloob's door is on its drawing, and the editor is called what it always was", got == [False, "", False, "Draw for your post"], json.dumps(got))
        s.ctx.close()
        # One door pressed, put away before it has come, and the other pressed: the last one is the one that is answered.
        got = {}
        for first, then in (("bloob", "pad"), ("pad", "bloob")):
            s = See(b, **PHONE)
            s.pg.goto(BASE + "/")
            make(s)
            held = Held(s.pg, lambda u: ".js" in u)
            press_(s, first)
            s.pg.wait_for_function("() => document.querySelector('#composePad.is-open')")
            s.pg.wait_for_timeout(400)
            soon = s.pg.evaluate("() => document.querySelector('#composePad').classList.contains('is-ready')")
            s.pg.evaluate("() => document.querySelector('#composePad .facepad-scrim').click()")
            s.pg.wait_for_function("() => document.getElementById('composePad').hidden")
            press_(s, then)
            held.go()
            f = settled(s)
            got[first + ", then " + then] = [soon, len(held.asked), f.evaluate("() => document.body.classList.contains('on-bloob')")]
            s.ctx.close()
        check("one door pressed, put away before its paper has come, and the other pressed: it comes up on the side of the last one", got == {"bloob, then pad": [False, 0, False], "pad, then bloob": [False, 0, True]}, json.dumps(got))

    @part(9)
    def _():
        s = See(b, **PHONE)
        s.pg.goto(BASE + "/")
        make(s)
        seen = []
        SAYS = "() => [document.querySelector('#composePad .facepad-sheet').getAttribute('aria-label'), document.querySelector('#composePad .facepad-wait').textContent, ...[...document.querySelectorAll('[data-compose-open]')].map(e => e.getAttribute('aria-expanded'))]"
        for which in ("bloob", "pad"):
            s.pg.evaluate("(k) => document.querySelector('[data-compose-open=' + k + ']').click()", which)
            seen.append(s.pg.evaluate(SAYS))
            s.pg.wait_for_function("() => document.querySelector('#composePad.is-ready')", timeout=30000)
            next(f for f in s.pg.frames if "compose=1" in f.url).evaluate("() => document.getElementById('composeCloseBtn').click()")
            s.pg.wait_for_function("() => document.getElementById('composePad').hidden")
        seen.append(s.pg.evaluate(SAYS)[2:])
        check("the editor is called what it was opened for, and the door that was pressed, and no other, says that it is open",
              seen == [["Write for your post", "Opening your paper…", "false", "false", "true"], ["Draw for your post", "Opening the Pad…", "true", "false", "false"], ["false"] * 3], json.dumps(seen, ensure_ascii=False))
        field = Asks(None).page(WORDS)
        check("its field is named, its picture of two words is not read aloud twice", 'aria-label="Your Bloob. Write anything."' in field and re.search(r'class="bl-quiet is-hand" aria-hidden="true"', field) is not None, "")
        s.ctx.close()

    @part(10)
    def _():
        ask = Asks(None)
        plain = [ask.page(u) for u in ("/skribl-pad", DRAWN, "/flip")]
        check("nothing of it is on the Pad's own page, in a post's Pad that opens to draw, or in Flip", not any(k in t for t in plain for k in ('id="bloobPaper"', 'id="bloobDock"', 'id="bloobCss"', "SkriblEarlyWords", "bl-early")), "")
        one = {u: ask.page(u) for u in ("/skribl-pad?compose=1&side=bloob", "/skribl-pad?compose=1&bloob=1&side=bloob&lines=1", "/skribl-pad?compose=1&face=1&bloob=1&side=bloob", "/skribl-pad?letters=1&side=bloob", "/skribl-pad?compose=1&paper=1&bloob=1&side=bloob")}
        check("...nor where the paper has no other side: a host that takes no words, a comment, a face, Your hand, a wrapping paper", not any('id="bloobPaper"' in t or "on-bloob" in t.split("<body", 1)[1][:200] for t in one.values()), json.dumps({k: 'id="bloobPaper"' in t for k, t in one.items()}))

    R.end(12)
