#!/usr/bin/env python3
"""BLOOBY, WHERE HE TURNS UP AND STAYS A WHILE.

The owner, Dec 30, of "The end of Home" on the page "Where Blooby turns up": "I like Blooby at the end of home but Blooby cannot have legs", then a Yes to him
standing on his own line, one arm at his side and one up, waving. social/static/him.js, backlight.js; brand/him.webp (harness/tools/blooby.py parts). And the same
morning a Yes to "An empty place": "he looks over the button and has a look around. Go near him with a finger, and he ducks."

  1. HE IS HIS OWN STROKES. Every piece of him is where him.js says it is in his one picture, whole, with clear paper round it; and there is nothing in a shoe.
  2. HIS PLACE. After the last of the people you follow, over the words, once; on nobody's Everyone, and nowhere for somebody who follows nobody. His picture is
     asked for when he is near and not before, once; and nothing on the page moves as he comes. AND NOW AND THEN (the owner, that evening: "He should be sparse, but
     well placed at unique moments"): met there, he is not there again for a week, and the small tick is, as it was before him.
  3. THERE. On a phone and a desk, by day and in the dark: he is whole at every moment of his wave and his tapping, nothing of him cut off, over the words and
     not on them; and in the dark there is a light behind him, on which his line is dark (3 to 1 at the least), and none by day.
  4. ALIVE IN SIGHT, AND ONLY THERE. In sight he waves, blinks and looks about; out of sight nothing of him runs. With no motion wanted he stands there, still.
  5. BROUGHT BY LOAD MORE he comes as he does on a page that has him from the start; and his picture never coming, he is no gap in the page.
  6. AN EMPTY PLACE. Nothing in Activity, no letters yet, a new Studio, each on a phone and a desk: he is there and his small picture isn't, the page no taller; over
     the button where there is one and over his own line where there is none; and once there is something there, neither he nor his files are.
  7. ALL HE DOES THERE, read at every step of a clock of its own ("ho hum nothing here ... Not sad but a little expectant"; "Tapping the button. That's good"): first his
     eyes and no hand, then all of his face, his mouth level, his hands on it; he taps it with one, three times, looks aside, blinks once, looks up, sighs, and taps again,
     and there he stays. Nothing of him is seen under the edge but his hands, none of him is cut off or reaches the words, and he never hops.
  8. BEHIND THE BUTTON: a press on his hand is the button's. A finger near him, and he ducks and comes again; one that is not near him is nothing to him; a mouse he
     waits for until it has gone.
  9. IN THE DARK a light comes up behind him and goes as he does, and his line is dark on it all the way round; by day there is none.
  10. WITH NO MOTION WANTED he is up, his hands on it, still, and a finger near him changes nothing. His picture never coming, the words and the button are as if he
     had no place there. The page put away and come back to, he comes again as he came.
  11. THE FIRST DRAW-BACK ON YOU, ONCE. The very first time somebody draws back on you, Activity has a card for it in its row's place, with what they said; opened
     again it is a row as any other. Of two that came before you looked, the first. Never a second one, nor one after another that was since taken down, hidden,
     or by somebody muted; nor your own on yours.
  12. HELD UP. The drawing whole in his hands, whatever its shape, a hand at each of its top corners, under the words and over the card's foot; he comes up with it as
     one glide, holds it still, and blinks with happy eyes, twice and then a long one; in the dark his line is dark on the light behind him, and the words are as
     clear as they were. A press anywhere on the card opens it. With no motion wanted he is there, still; with his picture or theirs not coming, the words are.

A practice site of its own (harness/namesite.py). HIM_ONLY=<n>[,<m>] runs those parts alone.
"""
import io
import json
import pathlib
import re
import sys

from namesite import (BASE, DESK, HOUSE, PHONE, SQUARE, TALL, WIDE, Asks, Follow, Post, Rows, See, app, contrast, db, drawing, juno, line, owner, person, post, sa, sync_playwright, utcnow)
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness/tools"))
from clockfilm import CLOCK  # noqa: E402

R = Rows("HIM", __file__)
check = R.check
SHEET = Image.open(ROOT / "social/static/brand/him.webp").convert("RGBA")
PARTS = {k: [int(v) for v in at.split(",")] for k, at in re.findall(r"(\w+): \[([-\d, ]+)\]", re.search(r"^  var PARTS = \{(.*)\};$", (ROOT / "social/static/him.js").read_text(), re.M).group(1))}
END = "/"      # (Home opens on Following for somebody who follows anybody)
BOX = "(q) => { const e = document.querySelector(q), r = e && e.getBoundingClientRect(); return r && [r.left, r.top, r.width, r.height]; }"
# EVERY TIME HE IS PAINTED: counted, and whether any of him touches the edge of his canvas then.
PAINTS = """(() => { window.PAINTS = 0; window.CUT = []; const D = CanvasRenderingContext2D.prototype.drawImage, C = CanvasRenderingContext2D.prototype.clearRect;
  CanvasRenderingContext2D.prototype.clearRect = function (...a) { if (this.canvas.className === 'him') { PAINTS++; const c = this.canvas; queueMicrotask(() => { const g = c.getContext('2d'), w = c.width, h = c.height, ink = (x, y, a, b) => { const d = g.getImageData(x, y, a, b).data; for (let i = 3; i < d.length; i += 4) if (d[i] > 12) return true; return false; };
    if (ink(0, 0, w, 1) || ink(0, h - 1, w, 1) || ink(0, 0, 1, h) || ink(w - 1, 0, 1, h)) CUT.push(PAINTS); }); } return C.apply(this, a); }; })();"""


def shot(s):
    return Image.open(io.BytesIO(s.pg.screenshot())).convert("RGB")


def to_end(s, at=.5):
    s.pg.evaluate("(at) => window.scrollTo(0, document.querySelector('.fo-caught').getBoundingClientRect().top + scrollY - innerHeight * at)", at)


def there(s):
    s.pg.wait_for_function("() => document.querySelector('.fo-him canvas.him')", polling=40)
    s.pg.wait_for_timeout(120)


with sync_playwright() as pw:
    b = getattr(pw, R.engine).launch()
    FEW = [post("One of hers", who=juno)[0] for _ in range(4)]
    CAS = person("cas", "Cas Reed")
    for _ in range(2):
        post("Somebody else's", who=CAS)

    @R.part(1)
    def his_strokes():
        bad = {}
        for name, (x, y, w, h, _u, _v) in PARTS.items():
            a = SHEET.crop((x, y, x + w, y + h)).getchannel("A").point(lambda v: 255 if v > 12 else 0)
            box = a.getbbox()
            if not box or box[0] < 1 or box[1] < 1 or box[2] > w - 1 or box[3] > h - 1 or box[2] - box[0] < w - 8 or box[3] - box[1] < h - 8:
                bad[name] = [box, (w, h)]
        want = {"body", "wave0", "wave1", "wave2", "rest", "smile", "hm", "eyes", "shut", "glad", "shoeL", "shoeR", "line", "hand"}
        check(f"his {len(PARTS)} pieces are where him.js says, each whole, with clear paper round it", set(PARTS) == want and not bad, json.dumps(bad))
        holes = {}
        for name in ("shoeL", "shoeR"):
            x, y, w, h = PARTS[name][:4]
            a = SHEET.crop((x, y, x + w, y + h)).getchannel("A")
            holes[name] = max(a.crop((w // 2 - 8, round(h * .42) - 6, w // 2 + 8, round(h * .42) + 6)).getdata())
        check("...and there is nothing in his shoes", max(holes.values()) <= 6, json.dumps(holes))

    @R.part(2)
    def his_place():
        s = See(b, owner, **PHONE)
        asked = []
        s.pg.on("request", lambda r: asked.append(r.url) if "/him.webp" in r.url else None)
        s.pg.goto(BASE + END)
        order = s.pg.evaluate("() => [...document.querySelector('[data-feed]').children].map((e) => e.classList.contains('post-card') ? 'post' : e.className.split(' ').filter((c) => c !== 'is-his').pop())")
        n = s.pg.evaluate("() => document.querySelectorAll('[data-him]').length")
        words = s.pg.evaluate("() => { const c = document.querySelector('.fo-caught'); const h = c.querySelector('.fo-him'); return [h.getAttribute('data-him'), c.textContent.replace(/\\s+/g, ' ').trim(), h.getAttribute('aria-hidden')]; }")
        check("after the last of the people you follow, over the words, once", order[:6] == ["post"] * 4 + ["fo-caught", "fo-fresh"] and n == 1 and words == ["home", "You’re caught up with the people you follow.", "true"], json.dumps([order, n, words]))
        early = list(asked)
        s.pg.evaluate("() => { window.Y = () => document.querySelector('.fo-fresh').getBoundingClientRect().top + scrollY; window.WAS = Y(); }")
        to_end(s)
        there(s)
        s.pg.wait_for_timeout(400)
        moved = s.pg.evaluate("() => Math.abs(Y() - WAS)")
        got = list(asked)
        far = s.pg.evaluate("() => WAS - innerHeight")
        check("his picture is asked for when he is near, once, and nothing moves as he comes", (not early or far < 700) and len(got) == 1 and moved < .5, json.dumps({"at the top": early, "in all": got, "moved": moved, "how far down": round(far)}))
        def show(who_, which):      # (Home's own pill)
            who_.pg.evaluate("() => window.scrollTo(0, 0)")
            who_.pg.locator(f"[data-home-pill] button[data-show={which}]").tap()
            who_.pg.wait_for_function("(w) => document.querySelector(`[data-home-pill] button[data-show=${w}]`).getAttribute('aria-pressed') === 'true' && !document.querySelector('[data-feed-swap]').getAnimations().length", arg=which)
            who_.pg.wait_for_timeout(500)
        show(s, "everyone")
        every = s.pg.evaluate("() => document.querySelectorAll('[data-him]').length")
        show(s, "following")
        back = s.pg.evaluate("() => document.querySelectorAll('.is-his [data-him]').length")
        s.close()
        lone = See(b, CAS, **PHONE)
        lone.pg.goto(BASE + END)
        show(lone, "following")
        kind = lone.pg.evaluate("() => [document.querySelectorAll('.fo-none').length, document.querySelectorAll('[data-him]').length]")
        lone.close()
        check("...and nowhere on Everyone, nor for somebody who follows nobody; the pill back on Following brings him back", every == 0 and back == 1 and kind == [1, 0], json.dumps([every, back, kind]))

        # NOW AND THEN: met there, the small tick is in his place until a week has gone by.
        LINE = """() => { const c = document.querySelector('.fo-caught'), t = c.querySelector('svg.ic'), h = c.querySelector('.fo-him'), p = c.querySelector('p'), on = (e) => e.getClientRects().length > 0, a = t.getBoundingClientRect(), b = p.getBoundingClientRect();
          return { his: on(h), tick: on(t), beside: on(t) && b.left - a.right, level: on(t) && Math.abs(a.top + a.bottom - b.top - b.bottom) / 2, high: Math.round(c.getBoundingClientRect().height) }; }"""
        s, seen, files = See(b, owner, **PHONE), {}, []

        def come():      # (from somewhere else, at its top: read again in place, a page is where it was)
            s.pg.goto("about:blank")
            s.pg.goto(BASE + END)
            s.pg.wait_for_timeout(300)
        s.pg.on("request", lambda r: files.append(r.url) if "/him.webp" in r.url else None)
        come()
        to_end(s)
        there(s)
        s.pg.wait_for_timeout(500)
        come()
        seen["glimpsed, and come back to"] = s.pg.evaluate(LINE)["his"]
        to_end(s)
        there(s)
        s.pg.wait_for_function("() => +localStorage.getItem('blooby.met') > 0", polling=50)
        come()
        n = len(files)
        to_end(s)
        s.pg.wait_for_timeout(700)
        line = s.pg.evaluate(LINE)
        seen["met there"] = line["his"]
        asked_for = len(files) - n
        for days in (6, 8):
            s.pg.evaluate("(d) => localStorage.setItem('blooby.met', String(Date.now() - d * 864e5))", days)
            come()
            seen[f"{days} days on"] = s.pg.evaluate(LINE)["his"]
        s.close()
        check("he is there now and then: met once, the small tick is in his place until a week has gone by; a glimpse of him is not a meeting", seen == {"glimpsed, and come back to": True, "met there": False, "6 days on": False, "8 days on": True} and asked_for == 0, json.dumps([seen, asked_for]))
        check("...and the tick is as it was before him: beside its words, level with them, and no taller than they are", line["tick"] and 8 <= line["beside"] <= 16 and line["level"] <= 1.5 and line["high"] <= 46, json.dumps(line))      # (two lines of them, in a wide face)
        # Never under anybody's eyes; and nothing kept, nothing of him.
        tall = See(b, owner, **{**PHONE, "viewport": {"width": 402, "height": 5200}})
        tall.pg.goto(BASE + END)
        tall.pg.wait_for_timeout(500)
        a = tall.pg.evaluate(LINE)
        tall.close()
        shut = See(b, owner, before=lambda s: s.ctx.add_init_script("Storage.prototype.setItem = () => { throw new Error('nothing can be kept'); };"), **PHONE)
        shut.pg.goto(BASE + END)
        to_end(shut)
        shut.pg.wait_for_timeout(500)
        c = shut.pg.evaluate(LINE)
        shut.close()
        check("with that line on the screen as the page comes it stays as it is; and where nothing can be kept he is never there", [a["his"], a["tick"], c["his"], c["tick"]] == [False, True, False, True], json.dumps([a, c]))

    @R.part(3)
    def there_whole():
        for screen, kw, k in (("a phone", PHONE, 2), ("a desk", DESK, 1)):
            for theme in ("light", "dark"):
                s = See(b, owner, before=lambda s: s.ctx.add_init_script(PAINTS), color_scheme=theme, **kw)
                s.pg.goto(BASE + END)
                to_end(s)
                there(s)
                s.pg.wait_for_timeout(5200)      # (his two waves, and his feet)
                him, words = s.pg.evaluate(BOX, ".fo-him canvas.him"), s.pg.evaluate(BOX, ".fo-caught p")
                n, cut = s.pg.evaluate("() => [PAINTS, CUT]")
                check(f"{screen}, {theme}: whole at every moment, and over the words", n > 20 and not cut and him[1] + him[3] <= words[1] + .5, json.dumps({"painted": n, "cut": cut[:5], "him": [round(v) for v in him], "words": [round(v) for v in words]}))
                s.pg.evaluate("() => { document.querySelector('.fo-him canvas.him').style.visibility = 'hidden'; }")
                behind = shot(s)
                lit = s.pg.evaluate("() => +getComputedStyle(document.querySelector('.him-light')).opacity")

                def on(part, qx, qy):      # (what is behind a dot of him: the middle of a piece's own edge)
                    x, y, w, h, u, v = PARTS[part]
                    X, Y = him[0] + (u + w / 2 * qx - 200) * .38, him[1] + (v + h / 2 * qy - 108) * .38
                    return behind.getpixel((round(X * k), round(Y * k)))
                ink = (31, 27, 46)
                at = {"over his head": on("body", .5, .004), "at his side": on("body", .99, .5), "his hand": on("rest", .03, .85), "his shoe": on("shoeL", .3, .9), "his other shoe": on("shoeR", .7, .9)}
                worst = min(at, key=lambda q: contrast(ink, at[q]))
                check(f"{screen}, {theme}: " + ("a light behind him, and his line dark on it all round" if theme == "dark" else "no light but the page's"),
                      lit == (1 if theme == "dark" else 0) and contrast(ink, at[worst]) >= 3, json.dumps({"light": lit, "least": worst, "contrast": round(contrast(ink, at[worst]), 1), "all": {q: round(contrast(ink, v), 1) for q, v in at.items()}}))
                s.close()

    @R.part(4)
    def alive():
        s = See(b, owner, before=lambda s: s.ctx.add_init_script(PAINTS), **PHONE)
        s.pg.goto(BASE + END)
        to_end(s)
        there(s)
        a = s.pg.evaluate("() => PAINTS")
        s.pg.wait_for_timeout(3000)
        on = s.pg.evaluate("() => PAINTS") - a
        s.pg.evaluate("() => window.scrollTo(0, 0)")
        s.pg.wait_for_timeout(700)
        c = s.pg.evaluate("() => PAINTS")
        s.pg.wait_for_timeout(2500)
        off = s.pg.evaluate("() => PAINTS") - c
        to_end(s)
        s.pg.wait_for_timeout(1600)
        again = s.pg.evaluate("() => PAINTS") - c
        check("in sight he waves and taps; out of sight nothing of him runs; come back to, he is at it again", on > 15 and off == 0 and again > 5, json.dumps({"in sight": on, "out of it": off, "again": again}))
        s.close()
        s = See(b, owner, before=lambda s: s.ctx.add_init_script(PAINTS), reduced_motion="reduce", **PHONE)
        s.pg.goto(BASE + END)
        to_end(s)
        there(s)
        s.pg.wait_for_timeout(300)
        n, one = s.pg.evaluate("() => PAINTS"), shot(s)
        s.pg.wait_for_timeout(2600)
        check("with no motion wanted he stands there, still", s.pg.evaluate("() => PAINTS") == n and n >= 1 and list(one.getdata()) == list(shot(s).getdata()), json.dumps({"painted": n}))
        s.close()

    @R.part(5)
    def brought_later():
        s = See(b, owner, before=lambda s: s.ctx.route("**/him.webp*", lambda r: r.abort()), **PHONE)
        s.pg.goto(BASE + END)
        to_end(s)
        s.pg.wait_for_timeout(900)
        gap = s.pg.evaluate("() => { const c = document.querySelector('.fo-caught'), p = c.querySelector('p').getBoundingClientRect(), r = c.getBoundingClientRect(); return [Math.round(p.top - r.top), document.querySelectorAll('canvas.him').length]; }")
        check("his picture never coming, he is no gap in the page: the words, and nothing over them", gap[0] <= 2 and gap[1] == 0, json.dumps(gap))
        s.close()
        many = person("ivy", "Ivy Lane")
        with app.app_context():
            db.session.add(Follow(follower_id=CAS[0], followed_id=many[0]))
            db.session.commit()
        for _ in range(22):
            post("Another", who=many)
        s = See(b, CAS, **PHONE)
        s.pg.goto(BASE + END)
        first = s.pg.evaluate("() => document.querySelectorAll('[data-him]').length")
        s.pg.locator("[data-feed-next]").click()
        s.pg.wait_for_function("() => document.querySelector('.fo-caught')", polling=40)
        to_end(s)
        there(s)
        check("brought by Load more, he comes as he does on a page that has him from the start", first == 0 and s.pg.evaluate("() => document.querySelectorAll('.fo-him canvas.him').length") == 1, str(first))
        s.close()

    # ---- AN EMPTY PLACE: somebody new (NEW), and somebody new who has a friend to write to (PAL).
    NEW, PAL, FRIEND = person("nell", "Nell Ames"), person("oren", "Oren Vale"), person("bea", "Bea Lund")
    with app.app_context():
        for x, y in ((PAL, FRIEND), (FRIEND, PAL)):
            db.session.add(Follow(follower_id=x[0], followed_id=y[0]))
        db.session.commit()
    EMPTY = (("nothing in Activity", NEW, "/activity", "button", "Make a drawing"), ("no letters, nobody to write to", NEW, "/letters", "line", None),
             ("no letters yet", PAL, "/letters", "button", "Write a letter"), ("a new Studio", NEW, "/studio", "line", None))
    # HIS ACT, read off his own canvas a step at a time: how high he is over the edge, how far across, what is under it and where, and whether he is lit.
    ACT = """([ms, steps]) => { const box = document.querySelector('.ae-him'), c = box.querySelector('canvas.him'), g = c.getContext('2d', { willReadFrequently: true }), B = box.getBoundingClientRect(), r = c.getBoundingClientRect(), W = c.width, H = c.height, k = W / r.width, edge = Math.round((B.bottom - r.top) * k), mid = (B.left + B.width / 2 - r.left) * k, said = [];
      for (let n = 0; n < steps; n++) { CLOCK.step(ms); const d = g.getImageData(0, 0, W, H).data; let top = -1, low = new Set(), side = 0, over = 0, foot = [0, 0], ink = [];
        for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (d[(y * W + x) * 4 + 3] > 40) { if (y < edge - 6 * k) { if (top < 0) top = y; over++; } else if (y > edge + 5 * k) { low.add(Math.round((x - mid) / k / 4) * 4); foot[x < mid ? 0 : 1] = Math.max(foot[x < mid ? 0 : 1], (y - edge) / k); } if (!y || !x || x === W - 1 || y === H - 1) side++; }
        // (His face, by the rows of ink in the middle of him: his eyes, how high they are and where they look, and his mouth under them.)
        const at = (y, x) => { const i = (y * W + x) * 4; return d[i + 3] > 200 && d[i] < 90 && d[i + 2] < 130; }; for (let y = Math.max(0, top) + Math.round(13 * k); top >= 0 && y < edge - 2 * k; y++) { let n = 0, sum = 0; for (let x = Math.round(mid - 19 * k); x < mid + 14 * k; x++) if (at(y, x)) { n++; sum += x; } if (n) { const last = ink[ink.length - 1]; if (last && y - last.to <= 3 * k) { last.to = y; last.n += n; last.sum += sum; } else ink.push({ from: y, to: y, n, sum }); } }
        const eyes = ink[0], mouth = ink[1];
        const xs = [...low].sort((a, b) => a - b), hands = []; xs.forEach((x) => { const h = hands[hands.length - 1]; if (h && x - h[1] <= 4) h[1] = x; else hands.push([x, x]); });
        said.push({ t: Math.round((n + 1) * ms), up: top < 0 ? 0 : +((edge - top) / k).toFixed(1), hands, side, lit: box.classList.contains('is-lit'), foot: foot.map((v) => +v.toFixed(1)), eyes: eyes ? [+((eyes.to - eyes.from) / k).toFixed(1), +((eyes.sum / eyes.n - mid) / k).toFixed(1), +(((eyes.from + eyes.to) / 2 - top) / k).toFixed(1)] : null, mouth: mouth ? +((mouth.to - mouth.from) / k).toFixed(1) : 0 }); } return said; }"""
    # (On a line there is the line itself under him, so what is there is asked with it taken away.)
    LINE = "() => { const D = CanvasRenderingContext2D.prototype.drawImage; CanvasRenderingContext2D.prototype.drawImage = function (i, x, y, ...a) { if (this.canvas.className === 'him' && x === %d && y === %d) return; return D.call(this, i, x, y, ...a); }; }" % tuple(PARTS["line"][:2])

    def empty(who, path, **kw):
        """Somebody at an empty place, its clock ours from before he comes."""
        s, wait = See(b, who, before=lambda s: s.ctx.add_init_script(CLOCK), **{**PHONE, **kw}), []
        s.pg.route("**/him.webp*", lambda r: wait.append(r))
        s.pg.goto(BASE + path, wait_until="domcontentloaded")      # (his picture, held here, may be one of those the page's load waits for)

        def till(this):      # (asked from here: a wait of the page's own would wait by the clock that is held)
            for _ in range(300):
                if this():
                    return
                s.pg.wait_for_timeout(50)
            raise AssertionError("he never came to " + path)
        till(lambda: wait)
        s.pg.evaluate("() => CLOCK.hold()")
        wait.pop().continue_()
        till(lambda: s.pg.evaluate("() => !!document.querySelector('.ae-him canvas.him')"))
        return s

    def act(s, ms, steps):
        return s.pg.evaluate(ACT, [ms, steps])

    def last(s):
        return act(s, 1, 1)[0]

    @R.part(6)
    def empty_places():
        for screen, kw in (("a phone", PHONE), ("a desk", DESK)):
            for name, who, path, kind, button in EMPTY:
                s = See(b, who, **kw)
                s.pg.goto(BASE + path)
                there_ = s.pg.evaluate("""() => { const h = [...document.querySelectorAll('[data-him]')], e = h[0], box = e && e.closest('.act-empty, .st-new'), n = e && e.nextElementSibling, r = (x) => { const q = x.getBoundingClientRect(); return [q.top, q.bottom]; };
                  return { him: h.map((x) => x.getAttribute('data-him')), hidden: e && e.getAttribute('aria-hidden'), next: n && [n.tagName, n.textContent.trim()], small: document.querySelectorAll('main .si-icon').length, room: e && r(e)[1] - r(e)[0] + parseFloat(getComputedStyle(e).marginBottom), meets: n && Math.abs(r(n)[0] - r(e)[1]), foot: Math.round(r(box)[1]) }; }""")
                files = s.pg.evaluate("() => ['him.js', 'backlight.js'].map((f) => document.querySelectorAll(`script[src*='/${f}']`).length)")
                check(f"{name}, {screen}: he is there, over " + (f"“{button}”" if button else "his own line") + ", and his small picture isn't",
                      there_["him"] == [kind] and there_["hidden"] == "true" and not there_["small"] and files == [1, 1] and (there_["next"][1] == button and there_["meets"] < .1 if button else there_["next"][0] in ("H2", "P")), json.dumps([there_, files]))
                if path != "/studio":
                    check(f"{name}, {screen}: and the page is no taller for him than it was for that", abs(there_["room"] - 82) < .1, json.dumps(there_["room"]))
                s.close()
        # ...and once there is something there, there is no place of his, and none of his files is asked for.
        full = {}
        Asks(FRIEND).ask("/@oren/follow", {"following": True})
        art = Asks(PAL).post("/posts", {"words": "", "art": True, "title": "A house", "payload": drawing()})
        assert art and art.get("ok"), art
        for name, path in (("Activity", "/activity"), ("the Studio", "/studio")):
            s = See(b, PAL, **PHONE)
            s.pg.goto(BASE + path)
            full[name] = s.pg.evaluate("() => [document.querySelectorAll('[data-him]').length, document.querySelectorAll('script[src*=\"him.js\"]').length, document.querySelectorAll('.act-row, [data-studio-released] .gal-cell').length]")
            s.close()
        check("once there is something there, he has no place there and brings no file", all(v[:2] == [0, 0] and v[2] for v in full.values()), json.dumps(full))

    @R.part(7)
    def his_act():
        for name, who, path, kind, _ in EMPTY[2:]:
            s = empty(who, path)
            if kind == "line":
                s.pg.evaluate(LINE)
            words = s.pg.evaluate("() => { const h = document.querySelector('.ae-him'), e = h.getBoundingClientRect(), up = [...document.querySelectorAll('.act-empty-words, .act-empty-title, .st-ways, .page-sub')].map((x) => x.getBoundingClientRect()).filter((r) => r.bottom <= e.bottom); return e.bottom - Math.max(...up.map((r) => r.bottom)); }")
            a = act(s, 20, 1050)      # (twenty-one seconds, fifty steps to one)
            up = [f["up"] for f in a]
            come = next(i for i, u in enumerate(up) if u > 20)
            right = next(i for i, u in enumerate(up) if u > 66)
            held = 2 if kind == "button" else 1      # (his line has the one hand: one at each end of it is a small car)
            on = next((i for i, f in enumerate(a) if len(f["hands"]) == held), None)
            check(f"{name}: he is behind it to begin with, then his eyes come over it and no hand", up[come - 1] < 20 and come * 20 > 600 and all(not f["hands"] for f in a[:right - 3]) and 48 < max(up[come:come + 60]) < 66 and right - come > 80,
                  json.dumps({"comes at": a[come]["t"], "right up at": a[right]["t"], "his eyes": up[come + 40]}))
            stays = a[right + 40:]
            check(f"{name}: then all of his face, his mouth level, and " + ("both his hands on it" if held == 2 else "the one hand on it") + "; and there he stays", right <= on <= right + 25 and all(66 < f["up"] < 90 and len(f["hands"]) == held and 0 < f["mouth"] <= 6 for f in stays),
                  json.dumps({"on it at": on and a[on]["t"], "how high": [min(f["up"] for f in stays), max(f["up"] for f in stays)], "mouth": [min(f["mouth"] for f in stays), max(f["mouth"] for f in stays)]}))
            # (A tap is that hand up off it and down again, the other where it is.)
            rest = max(f["foot"][1] for f in stays)
            taps = [f["t"] for p, f in zip(stays, stays[1:]) if f["foot"][1] < rest - 3 <= p["foot"][1]]
            rounds = [t for p, t in zip([-9999] + taps, taps) if t - p > 1500]
            each = [[t - r for t in taps if r <= t < r + 1500] for r in rounds]
            left = {f["foot"][0] for f in stays}
            check(f"{name}: he taps it with the one hand, three times and then not for a good while", len(rounds) >= 2 and all(len(e) == 3 and e[-1] < 900 for e in each[:-1]) and all(7000 < q - p < 11000 for p, q in zip(rounds, rounds[1:])) and max(left) - min(left) < 1, json.dumps({"taps at": taps, "the other hand": sorted(left)}))
            turn = [f for f in stays if rounds[0] <= f["t"] < rounds[1]] if len(rounds) > 1 else []
            shut = [f["t"] for p, f in zip(turn, turn[1:]) if f["eyes"][0] < 9 <= p["eyes"][0]]
            open_ = [f["eyes"] for f in turn if f["eyes"][0] >= 9]
            home = open_[0] if open_ else [0, 0, 0]
            check(f"{name}: between, he looks aside, blinks once, looks up, and sighs", len(shut) == 1 and max(e[1] for e in open_) - home[1] > 2.5 and home[2] - min(e[2] for e in open_) > 2.5 and 2 < up[right + 60] - min(f["up"] for f in turn) < 8,
                  json.dumps({"blinks at": shut, "eyes at home, aside, up": [home[1:], max(e[1] for e in open_) if open_ else None, min(e[2] for e in open_) if open_ else None], "sinks": round(up[right + 60] - min((f["up"] for f in turn), default=0), 1)}))
            wrong = [f for f in a if f["side"] or any(not (-48 <= q[0] and q[1] <= 48 and q[1] - q[0] <= 28) for q in f["hands"])]
            check(f"{name}: nothing of him is cut off, nothing but a round hand is under the edge, and he never reaches the words", not wrong and max(up) < words, json.dumps({"wrong": wrong[:3], "highest": max(up), "words over it": round(words, 1)}))
            car = [f["t"] for f in a if len(f["hands"]) == 2 and f["up"] < 66]
            check(f"{name}: never a hand at each side of only a little of him, and he never hops", not car and max(abs(y - x) for x, y in zip(up[come:], up[come + 1:])) < 16, json.dumps(car[:5]))
            s.close()

        s = empty(NEW, "/studio")
        line = s.pg.evaluate("""() => { const c = document.querySelector('.ae-him canvas.him'), g = c.getContext('2d'), out = []; for (let n = 0; n < 60; n++) { CLOCK.step(20); const d = g.getImageData(0, 0, c.width, c.height).data; let to = 0, top = c.height;
          for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) if (d[(y * c.width + x) * 4 + 3] > 40) { to = Math.max(to, x / c.width); top = Math.min(top, y); } out.push([+to.toFixed(3), top / c.height]); } return out; }""")
        grown = [r for r, _ in line]
        n = next(i for i, r in enumerate(grown) if r)
        whole = next(i for i, r in enumerate(grown) if r == max(grown))
        check("his own line is drawn first, from its start to its end as a pen draws it, and there is nothing of him till it is", grown[0] == 0 and whole - n >= 12 and grown == sorted(grown) and all(t > .6 for _, t in line[:whole + 8]), json.dumps({"begins": n * 20, "whole": whole * 20, "so far": grown[n:whole + 1:4]}))
        s.close()

    def right_up(s, hands=2):
        """On to where he is right up, `hands` of his on it, waiting."""
        for _ in range(60):
            a = act(s, 20, 10)
            if all(66 < f["up"] < 84 and len(f["hands"]) == hands and f["mouth"] for f in a):
                return a[-1]
        raise AssertionError(f"he is never right up with {hands} hands on it: {a[-1]}")

    AT = "([x, y]) => { const r = document.querySelector('.ae-him').getBoundingClientRect(); return [r.left + r.width / 2 + x, r.bottom + y]; }"

    @R.part(8)
    def near_him():
        s = empty(PAL, "/letters")
        right_up(s)
        x, y = s.pg.evaluate(AT, [(448 - 372) * .42, 5])
        on = s.pg.evaluate("([x, y]) => { const e = document.elementFromPoint(x, y); return e && e.closest('a, button') ? e.closest('a, button').textContent.trim() : null; }", [x, y])
        im, r = shot(s), s.pg.evaluate("() => document.querySelector('.act-empty .btn').getBoundingClientRect().toJSON()")
        dot = im.getpixel((round((x - 8.6) * 2), round(y * 2)))      # (its ring of ink, over the button's violet)
        check("his hand lies on the button, and a press on it is the button's", on == "Write a letter" and sum(dot) < 220 and y > r["top"], json.dumps([on, dot]))
        far = s.pg.evaluate(AT, [0, 220])
        s.pg.touchscreen.tap(*far)
        still_there = act(s, 20, 20)
        check("a finger that is not near him is nothing to him", min(f["up"] for f in still_there) > 66, json.dumps(far))
        s.pg.evaluate("() => document.querySelector('.act-empty .btn').addEventListener('click', (e) => e.preventDefault())")
        s.pg.touchscreen.tap(*s.pg.evaluate(AT, [40, -40]))
        a = act(s, 20, 260)
        gone = next((i for i, f in enumerate(a) if f["up"] == 0 and not f["hands"]), None)
        back = next((i for i, f in enumerate(a) if gone is not None and i > gone and f["up"] > 20), None)
        check("a finger near him, and he ducks, all of him; and comes again once it has gone", gone is not None and gone * 20 < 420 and back is not None and 1500 < (back - gone) * 20 < 3500, json.dumps({"gone after": gone and gone * 20, "again after": back and back * 20}))
        s.close()
        s = empty(PAL, "/letters", **DESK)
        right_up(s)
        s.pg.mouse.move(*s.pg.evaluate(AT, [300, 60]))
        act(s, 20, 5)
        s.pg.mouse.move(*s.pg.evaluate(AT, [30, 20]))      # (over the button, where somebody goes to press it)
        a = act(s, 20, 260)
        s.pg.mouse.move(*s.pg.evaluate(AT, [400, 200]))
        c = act(s, 20, 120)
        check("a mouse near him, and he ducks, and stays down for as long as it is there", min(f["up"] for f in a[:25]) == 0 and max(f["up"] for f in a[25:]) == 0 and max(f["up"] for f in c) > 20, json.dumps({"while it was there": max(f["up"] for f in a[25:]), "after": max(f["up"] for f in c)}))
        s.close()

    @R.part(9)
    def in_the_dark():
        for theme in ("dark", "light"):
            for name, who, path, kind, _ in EMPTY[2:]:
                s = empty(who, path, color_scheme=theme)
                # (The light's own fade is the page's, so it is let come: what is asked is where it ends.)
                before = s.pg.evaluate("() => +getComputedStyle(document.querySelector('.him-light')).opacity")
                right_up(s, 2 if kind == "button" else 1)
                s.pg.evaluate("() => { document.querySelector('.him-light').getAnimations().forEach((a) => a.finish()); }")
                on = s.pg.evaluate("() => +getComputedStyle(document.querySelector('.him-light')).opacity")
                over = shot(s)
                s.pg.evaluate("() => { document.querySelector('.ae-him canvas.him').style.visibility = 'hidden'; }")
                behind = shot(s)
                s.pg.evaluate("() => { document.querySelector('.ae-him canvas.him').style.visibility = ''; }")
                own = over.getpixel(tuple(round(v * 2) for v in s.pg.evaluate(AT, [(300 - 372) * .42, (262 - 322 - 47) * .42])))      # (his own purple, beside his eyes: nothing lies over him)
                ink, px, up = (31, 27, 46), lambda x, y: behind.getpixel(tuple(round(v * 2) for v in s.pg.evaluate(AT, [(x - 372) * .42, (y - 322 - 47) * .42]))), {}
                for where, (x, y) in {"over his head": (372, 184), "at his left": (262, 262), "at his right": (484, 262), "by his shoulder": (249, 330), "by the other": (496, 330)}.items():
                    up[where] = round(contrast(ink, px(x, y)), 1)
                s.pg.touchscreen.tap(*s.pg.evaluate(AT, [60, -40]))      # (a finger near him, and he goes)
                a = act(s, 20, 60)
                down = next(i for i, f in enumerate(a) if f["up"] == 0 and not f["hands"])
                check(f"{name}, {theme}: " + ("a light comes up behind him, his line dark on it all the way round, and it goes as he does" if theme == "dark" else "no light but the page's"),
                      before == 0 and on == (1 if theme == "dark" else 0) and min(up.values()) >= 3 and max(abs(p - q) for p, q in zip(own, (124, 92, 255))) <= 6 and a[0]["lit"] and not a[down + 10]["lit"], json.dumps({"before": before, "on": on, "contrast": up, "his own colour": own}))
                s.close()

    @R.part(10)
    def quiet_and_none():
        for name, who, path, kind, _ in EMPTY[2:]:
            s = See(b, who, before=lambda s: s.ctx.add_init_script(PAINTS), **PHONE, reduced_motion="reduce")
            s.pg.goto(BASE + path)
            s.pg.wait_for_function("() => document.querySelector('.ae-him canvas.him')", polling=40)
            s.pg.wait_for_timeout(700)
            n, one = s.pg.evaluate("() => PAINTS"), shot(s)
            s.pg.touchscreen.tap(*s.pg.evaluate(AT, [40, -40]))
            s.pg.wait_for_timeout(2400)
            up = s.pg.evaluate("() => { const c = document.querySelector('.ae-him canvas.him'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) if (d[(y * c.width + x) * 4 + 3] > 40) return (c.height - y) / c.height; return 0; }")
            check(f"{name}, no motion wanted: he is up, still, and a finger near him changes nothing", s.pg.evaluate("() => PAINTS") == n and n >= 1 and list(one.getdata()) == list(shot(s).getdata()) and up > .6, json.dumps({"painted": n, "up": round(up, 2)}))
            s.close()
            s = See(b, who, before=lambda s: s.ctx.route("**/him.webp*", lambda r: r.abort()), **PHONE)
            s.pg.goto(BASE + path)
            s.pg.wait_for_function("() => document.querySelector('.ae-him').hidden", polling=40)
            gap = s.pg.evaluate("() => { const e = document.querySelector('.ae-him'), n = e.nextElementSibling, p = e.previousElementSibling || e.parentNode.previousElementSibling, a = p && p.getBoundingClientRect(), q = n.getBoundingClientRect(); return [document.querySelectorAll('canvas.him').length, a && Math.round(q.top - a.bottom)]; }")
            check(f"{name}, his picture never coming: no gap where he would have been", gap[0] == 0 and (gap[1] is None or gap[1] <= 40), json.dumps(gap))
            s.close()
        # THE PAGE PUT AWAY AND COME BACK TO: he went down while nobody saw, and comes as he came.
        s = empty(PAL, "/letters")
        right_up(s)
        s.pg.evaluate("() => { Object.defineProperty(document, 'hidden', { configurable: true, get: () => window.AWAY }); window.AWAY = true; document.dispatchEvent(new Event('visibilitychange')); }")
        away = act(s, 20, 100)
        s.pg.evaluate("() => { window.AWAY = false; document.dispatchEvent(new Event('visibilitychange')); }")
        again = act(s, 20, 120)
        check("the page put away, nothing of him runs; come back to, he comes again as he came", max(f["up"] for f in away) == 0 and again[10]["up"] == 0 and max(f["up"] for f in again) > 45, json.dumps({"away": max(f["up"] for f in away), "again": max(f["up"] for f in again)}))
        s.close()

    # ---- THE FIRST DRAW-BACK ON YOU (activity.py _the_first)
    def back_on(pid, who, words="", **kw):
        a = Asks(who).post("/posts", {"words": words, "draw_back": pid, "payload": drawing(**kw)})
        assert a and a.get("ok"), a
        return a["post"]

    CARD = """() => { const c = document.querySelector('.act-first'); return { card: c && [c.getAttribute('href'), c.textContent.replace(/\\s+/g, ' ').trim()], rows: document.querySelectorAll('.act-row').length, new: [...document.querySelectorAll('.act-sec')].map((x) => x.textContent), backs: [...document.querySelectorAll('.act-row')].filter((x) => /drew back/.test(x.textContent)).length, him: document.querySelectorAll('[data-him]').length, files: document.querySelectorAll('script[src*="/him.js"]').length, empty: document.querySelectorAll('.act-empty').length }; }"""
    N = [0]

    def somebody_drawn_on(**kw):
        """Somebody with one drawing of their own, and theirs who drew back on it."""
        N[0] += 1
        me, them = person(f"ada{N[0]}", "Ada Voss"), person(f"kit{N[0]}", "Kit Marlow")
        pid, _ = post("Mine", who=me, **kw)
        return me, them, pid

    def activity(who, **kw):
        s = See(b, who, **{**PHONE, **kw})
        s.pg.goto(BASE + "/activity")
        got = s.pg.evaluate(CARD)
        return s, got

    @R.part(11)
    def the_first_once():
        me, them, pid = somebody_drawn_on()
        first = back_on(pid, them, "I gave it a kite")
        s, a = activity(me)
        dot = s.pg.evaluate("() => { const d = document.querySelector('.top-bell .act-dot, .tab-activity .act-dot'); return !!d; }")
        check("the first time somebody draws back on you: its own card, what they said on it, in its row's place", a["card"] == ["/p/" + first, "Kit drew back on your drawing Your first one “I gave it a kite”"] and a["backs"] == 0 and a["him"] == 1 and a["files"] == 1 and not a["empty"] and "New" not in a["new"], json.dumps([a, dot]))
        s.pg.reload()
        again = s.pg.evaluate(CARD)
        check("...once: opened again it is a row as any other, and neither he nor his files are there", again["card"] is None and again["backs"] == 1 and again["him"] == 0 and again["files"] == 0, json.dumps(again))
        s.close()
        back_on(pid, person("lou", "Lou Bright"))
        s, b2 = activity(me)
        check("a second is a row, and no card", b2["card"] is None and b2["backs"] == 2 and b2["new"][:1] == ["New"], json.dumps(b2))
        s.close()
        me, them, pid = somebody_drawn_on()
        one = back_on(pid, them)
        back_on(pid, person("max", "Max Ferro"))
        s, b2 = activity(me)
        check("two before you looked: the first of them has the card, and the other is a row under New", (b2["card"] or [None])[0] == "/p/" + one and b2["backs"] == 1 and b2["new"] == ["New"], json.dumps(b2))
        s.close()
        # ...nor is one that comes after another nobody sees now.
        for how in ("taken down", "by somebody muted", "hidden from her post"):
            me, them, pid = somebody_drawn_on()
            one = back_on(pid, them)
            with app.app_context():
                row = db.session.execute(sa.select(Post).where(Post.public_id == one)).scalar_one()
                if how == "taken down":
                    row.taken_down_at = utcnow()
                if how == "hidden from her post":
                    row.drawn_on_hidden_at = utcnow()
                db.session.commit()
            if how == "by somebody muted":
                assert Asks(me).ask(f"/@{'kit%d' % N[0]}/mute", {"muted": True}).status_code == 200
            back_on(pid, person(f"zoe{N[0]}", "Zoe Lark"))
            s, c = activity(me)
            check(f"nor is it the first after one that was since {how}", c["card"] is None and c["backs"] >= 1, json.dumps(c))
            s.close()
        me, them, pid = somebody_drawn_on()
        back_on(pid, me)
        s, c = activity(me)
        s.close()
        one = back_on(pid, them)
        s, d_ = activity(me)
        check("your own on your own is no draw-back on you: the first of somebody else's after it is", c["card"] is None and (d_["card"] or [None])[0] == "/p/" + one, json.dumps([c["card"], d_["card"]]))
        s.close()

    # HIM HOLDING IT, read off his canvas a step at a time: how high the top of him is, and where the paper is, by its own ground.
    HOLDS = """([ms, steps]) => { const c = document.querySelector('.is-holding canvas.him'), g = c.getContext('2d', { willReadFrequently: true }), W = c.width, H = c.height, k = W / c.getBoundingClientRect().width, said = [];
      for (let n = 0; n < steps; n++) { CLOCK.step(ms); const d = g.getImageData(0, 0, W, H).data; let top = H, side = 0, sum = 0;
        for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4; if (d[i + 3] > 40) { if (y < top) top = y; if (!x || x === W - 1 || !y) side++; sum = (sum * 31 + d[i] + d[i + 1] * 3 + d[i + 2] * 7) % 1000003; } }
        said.push({ t: Math.round((n + 1) * ms), top: +(top / k).toFixed(1), side, sum }); } return said; }"""

    def holding(who, **kw):
        s, wait = See(b, who, before=lambda s: s.ctx.add_init_script(CLOCK), **{**PHONE, **kw}), []
        s.pg.route("**/him.webp*", lambda r: wait.append(r))
        s.pg.goto(BASE + "/activity", wait_until="domcontentloaded")
        for _ in range(300):
            if wait:
                break
            s.pg.wait_for_timeout(50)
        s.pg.evaluate("() => CLOCK.hold()")
        wait.pop().continue_()
        for _ in range(300):
            if s.pg.evaluate("() => !!document.querySelector('.is-holding canvas.him')"):
                return s
            s.pg.wait_for_timeout(50)
        raise AssertionError("he never came to the card")

    @R.part(12)
    def held_up():
        for name, size, want in (("a wide one", WIDE, (196, 147)), ("a tall one", TALL, (123, 218)), ("a square one", SQUARE, (196, 196))):
            me, them, pid = somebody_drawn_on(size=size)
            corner = [line("#e00000", (.24, .03), (.32, .03), size=22), line("#00a040", (.92, .97), (.98, .97), size=22)]      # (his hands are on the very corners of its top, as on his icon)
            back_on(pid, them, size=size, lines=HOUSE + corner)
            s = holding(me)
            s.pg.evaluate(HOLDS, [20, 80])
            im = shot(s)
            him, words, card = (s.pg.evaluate(BOX, q) for q in (".is-holding canvas.him", ".af-say", ".act-first"))
            size_ = [int(v) for v in s.pg.evaluate("() => document.querySelector('.is-holding').getAttribute('data-him-size')").split()]
            left, top = him[0] + him[2] / 2 - size_[0] / 2, him[1] + him[3] - 18 - size_[1]
            at = lambda x, y: im.getpixel((round((left + x * size_[0]) * 2), round((top + y * size_[1]) * 2)))      # noqa: E731
            near = lambda p, q: max(abs(a - c) for a, c in zip(p, q)) < 40      # noqa: E731
            hands = [im.getpixel((round((x + d) * 2), round((top + 2) * 2))) for x, d in ((left, -4), (left + size_[0], 4))]
            check(f"{name}: whole in his hands, its own shape, both its corners there; a hand at each side of its top; under the words, over the card's foot",
                  tuple(size_) == want and near(at(.28, .03), (224, 0, 0)) and near(at(.95, .97), (0, 160, 64)) and near(at(.5, .02), (246, 242, 234)) and all(near(h_, (124, 92, 255)) or sum(h_) > 700 for h_ in hands)
                  and him[1] >= words[1] + words[3] + 10 and abs(top + size_[1] + 18 - (card[1] + card[3])) < .6, json.dumps({"size": size_, "corners": [at(.28, .03), at(.95, .97)], "hands": hands, "over him": round(him[1] - words[1] - words[3], 1), "under it": round(card[1] + card[3] - top - size_[1], 1)}))
            s.close()
        me, them, pid = somebody_drawn_on()
        back = back_on(pid, them)
        s = holding(me)
        a = s.pg.evaluate(HOLDS, [20, 420])
        up = [f["top"] for f in a]
        came = next(i for i, u in enumerate(up) if u == min(up))
        first = next(i for i, u in enumerate(up) if u < max(up))
        check("he comes up from the card's foot with it, in one glide", up[0] == max(up) and first * 20 >= 400 and 600 < (came - first) * 20 < 860 and up[:came + 1] == sorted(up[:came + 1], reverse=True) and max(x - y for x, y in zip(up[:came], up[1:came + 1])) < 24 and not any(f["side"] for f in a), json.dumps({"begins": first * 20, "there": came * 20, "step": max(x - y for x, y in zip(up[:came], up[1:came + 1]))}))
        rest = [f["sum"] for f in a[came + 1:]]
        runs = []
        for q in rest:
            if runs and runs[-1][0] == q:
                runs[-1][1] += 1
            else:
                runs.append([q, 1])
        open_ = runs[0][0]
        glad = [n * 20 for q, n in runs if q != open_]
        check("...and holds it still, but for his eyes: happy for a moment twice, and then a long one", len({q for q, _ in runs}) == 2 and len(glad) >= 3 and all(180 <= n <= 280 for n in glad[:2]) and glad[2] > 1100, json.dumps({"happy for": glad}))
        s.pg.evaluate("() => document.querySelector('.act-first').addEventListener('click', (e) => { e.preventDefault(); window.WENT = e.currentTarget.getAttribute('href'); })")
        him = s.pg.evaluate(BOX, ".is-holding canvas.him")
        s.pg.touchscreen.tap(him[0] + him[2] / 2, him[1] + him[3] * .7)
        check("a press on him, or on what he holds, opens theirs", s.pg.evaluate("() => window.WENT") == "/p/" + back, str(s.pg.evaluate("() => window.WENT")))
        s.close()
        for theme in ("light", "dark"):
            me, them, pid = somebody_drawn_on()
            back_on(pid, them, "Look")
            s = holding(me, color_scheme=theme)
            words = shot(s)
            s.pg.evaluate(HOLDS, [20, 80])
            s.pg.evaluate("() => { document.querySelector('.him-light').getAnimations().forEach((a) => a.finish()); }")
            lit = s.pg.evaluate("() => +getComputedStyle(document.querySelector('.him-light')).opacity")
            s.pg.evaluate("() => { document.querySelector('.is-holding canvas.him').style.visibility = 'hidden'; }")
            behind = shot(s)
            him, say = s.pg.evaluate(BOX, ".is-holding canvas.him"), s.pg.evaluate(BOX, ".af-say")
            mid, top = him[0] + him[2] / 2, him[1] + him[3] - 18 - 147
            px = lambda x, y: behind.getpixel((round((mid + x) * 2), round((top + y) * 2)))      # noqa: E731
            round_ = {"over his head": px(0, -100), "at his left": px(-72, -40), "at his right": px(72, -40), "by a hand": px(-118, 3), "by the other": px(118, 3)}
            worst = {q: round(contrast((31, 27, 46), v), 1) for q, v in round_.items()}
            box = tuple(round(v * 2) for v in (say[0], say[1], say[0] + say[2], say[1] + say[3]))
            inks = sorted(behind.crop(box).getdata(), key=sum)
            ink, ground = (inks[0], inks[len(inks) // 2]) if theme == "light" else (inks[-1], max(inks[:len(inks) * 3 // 4], key=sum))
            check(f"{theme}: " + ("a light behind him, his line dark on it all the way round, and the words as clear on it" if theme == "dark" else "no light but the card's"),
                  lit == (1 if theme == "dark" else 0) and min(worst.values()) >= 3 and contrast(ink, ground) >= 7 and words.size == behind.size, json.dumps({"light": lit, "round him": worst, "the words": round(contrast(ink, ground), 1)}))
            s.close()
        me, them, pid = somebody_drawn_on()
        back_on(pid, them)
        s = See(b, me, before=lambda s: s.ctx.add_init_script(PAINTS), **PHONE, reduced_motion="reduce")
        s.pg.goto(BASE + "/activity")
        s.pg.wait_for_function("() => document.querySelector('.is-holding canvas.him')", polling=40)
        s.pg.wait_for_timeout(500)
        n, one = s.pg.evaluate("() => PAINTS"), shot(s)
        s.pg.wait_for_timeout(2600)
        up = s.pg.evaluate("() => { const c = document.querySelector('.is-holding canvas.him'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) if (d[(y * c.width + x) * 4 + 3] > 40) return y / c.height; return 1; }")
        check("with no motion wanted he is there with it, still", s.pg.evaluate("() => PAINTS") == n and list(one.getdata()) == list(shot(s).getdata()) and up < .1, json.dumps({"painted": n, "top": round(up, 3)}))
        s.close()
        for what, url in (("his picture", "**/him.webp*"), ("theirs", "**/poster?w=l*")):
            me, them, pid = somebody_drawn_on()
            back = back_on(pid, them)
            s = See(b, me, before=lambda s, u=url: s.ctx.route(u, lambda r: r.abort()), **PHONE)
            s.pg.goto(BASE + "/activity")
            s.pg.wait_for_function("() => { const h = document.querySelector('.is-holding'); return h && h.hidden; }", polling=40)
            card, say = s.pg.evaluate(BOX, ".act-first"), s.pg.evaluate(BOX, ".af-say")
            check(f"{what} never coming: the card is its words, and still opens it", s.pg.evaluate("() => document.querySelector('.act-first').getAttribute('href')") == "/p/" + back and 14 <= card[1] + card[3] - say[1] - say[3] <= 22, json.dumps([card, say]))
            s.close()

    b.close()

R.end(13)
