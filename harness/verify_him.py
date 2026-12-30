#!/usr/bin/env python3
"""BLOOBY, WHERE HE TURNS UP AND STAYS A WHILE.

The owner, Dec 30, of "The end of Home" on the page "Where Blooby turns up": "I like Blooby at the end of home but Blooby cannot have legs", then a Yes to him
standing on his own line, one arm at his side and one up, waving. social/static/him.js, backlight.js; brand/him.webp (harness/tools/blooby.py parts).

  1. HE IS HIS OWN STROKES. Every piece of him is where him.js says it is in his one picture, whole, with clear paper round it; and there is nothing in a shoe.
  2. HIS PLACE. After the last of the people you follow, over the words, once; on nobody's Everyone, and nowhere for somebody who follows nobody. His picture is
     asked for when he is near and not before, once; and nothing on the page moves as he comes.
  3. THERE. On a phone and a desk, by day and in the dark: he is whole at every moment of his wave and his tapping, nothing of him cut off, over the words and
     not on them; and in the dark there is a light behind him, on which his line is dark (3 to 1 at the least), and none by day.
  4. ALIVE IN SIGHT, AND ONLY THERE. In sight he waves, blinks and looks about; out of sight nothing of him runs. With no motion wanted he stands there, still.
  5. BROUGHT BY LOAD MORE he comes as he does on a page that has him from the start; and his picture never coming, he is no gap in the page.

A practice site of its own (harness/namesite.py). HIM_ONLY=<n>[,<m>] runs those parts alone.
"""
import io
import json
import pathlib
import re

from namesite import BASE, DESK, PHONE, Follow, Rows, See, app, contrast, db, juno, owner, person, post, sync_playwright
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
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
        want = {"body", "wave0", "wave1", "wave2", "rest", "smile", "eyes", "shut", "glad", "shoeL", "shoeR", "line"}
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
        order = s.pg.evaluate("() => [...document.querySelector('[data-feed]').children].map((e) => e.classList.contains('post-card') ? 'post' : e.className.split(' ').pop())")
        n = s.pg.evaluate("() => document.querySelectorAll('[data-him]').length")
        words = s.pg.evaluate("() => { const c = document.querySelector('.fo-caught'); return [c.firstElementChild.getAttribute('data-him'), c.textContent.replace(/\\s+/g, ' ').trim(), c.firstElementChild.getAttribute('aria-hidden')]; }")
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
        back = s.pg.evaluate("() => document.querySelectorAll('[data-him]').length")
        s.close()
        lone = See(b, CAS, **PHONE)
        lone.pg.goto(BASE + END)
        show(lone, "following")
        kind = lone.pg.evaluate("() => [document.querySelectorAll('.fo-none').length, document.querySelectorAll('[data-him]').length]")
        lone.close()
        check("...and nowhere on Everyone, nor for somebody who follows nobody; the pill back on Following brings him back", every == 0 and back == 1 and kind == [1, 0], json.dumps([every, back, kind]))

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

    b.close()

R.end(6)
