#!/usr/bin/env python3
"""BLOOBY LEAPS AS A DRAWING GOES UP.

The owner, Dec 30: "I like it with the blooby jumping when the post goes through", and a Yes to two of the eight moments on the page "Where Blooby turns up":
"It's posted" (he leaps out from behind the drawing, his arms in the air, and it begins to draw itself as he drops back) and "Your very first drawing" (a big
one). And of him: never fingers, never legs, his shoes his own black line and nothing in them. social/static/leap.js, backlight.js; posts.py leaps().

  1. WHEN. Posted from the Pad by its own button, the page that comes has him, once: the address loses the note that asked for him, and read again he is not
     there. Every way a drawing goes up asks for him; words by themselves don't. Nobody else is shown him, nor its maker once it is not new.
  2. WHERE. On a phone and on a desk, by day and in the dark, the drawing wide or tall, an ordinary one and somebody's very first: held at his highest he is
     whole, in the window, over the edge he leapt from, and NOT ONE DOT of the drawing is any different for him. The very first is a big one where there is room
     for it, and twice where there isn't. A finger goes through him. AND THE PAGE IS NO WIDER FOR HIM, OR FOR HIS LIGHT, at any moment (it was, by 4px, on a phone
     in the dark, and the bar at its foot jumped 9px down and back).
  3. HIS SHOES, AND HIS LIGHT. There is nothing in a shoe: what is behind him shows in it. In the dark there is a light behind him, on before he comes, and his
     line is dark on it all the way round him, his shoes' too (3 to 1 at the least); by day there is none. It is behind the words at the drawing's head too: a
     name long enough to reach it is as bright as it was.
  4. IN ORDER, AND NOTHING WAITS FOR HIM. The drawing is at rest until he drops back, then draws itself; one to be signed is asked for after him; and with his
     picture never coming, the drawing plays all the same, in under two seconds, and nothing of him is left.
  6. AND ONLY AT A MOMENT (the owner, the same evening: "things that we do a lot we don't want Blooby showing up repeatedly.  He should be sparse, but well placed
     at unique moments"): their very first drawing, their first flip, their first draw-back, and the first after a month away. Every other goes up by itself.
  5. A GLIDE, NOT A HOP: under way two frames after it begins, and no step of it further than its frame was long. With no motion wanted he only comes and goes,
     as a fade, and stands still between.

A practice site of its own (harness/namesite.py). LEAP_ONLY=<n>[,<m>] runs those parts alone.
"""
import io
import json
import pathlib
from datetime import timedelta

from namesite import (BASE, DESK, ERRS, PHONE, TALL, WIDE, Asks, Pen, Post, Rows, See, app, contrast, db, drawing, juno, owner, person, sa, sync_playwright, utcnow)
from PIL import Image, ImageChops
import waits

ROOT = pathlib.Path(__file__).resolve().parents[1]
R = Rows("LEAP", __file__)
check = R.check
STRIP = Image.open(ROOT / "social/static/brand/blooby-splash-jump.webp").convert("RGBA")
NOTE = "?note=posted"

# HE CAN BE HELD: whatever moves in his window is stopped as it is made, and what would put him away waits, so that any moment of it can be looked at (at(ms)).
HELD_HIM = """(() => { const A = Element.prototype.animate, T = window.setTimeout; let his = false; window.HIS = [];
  Element.prototype.animate = function (...a) { const an = A.apply(this, a); if (this.closest && this.closest('.leap')) { his = true; an.pause(); HIS.push(an); } return an; };
  window.setTimeout = (f, ms, ...r) => T(f, his && (f.name === 'done' || f.name === 'end') ? 1e8 : ms, ...r);
  window.at = (t) => HIS.forEach((a) => { a.currentTime = t; }); })();"""
# WHAT HAPPENED, at every frame: the frame's own time, his place and how much of him is there, how far the drawing has got, and whether anything is being asked.
SEEN = """(() => { window.SEEN = []; (function look(t) { const l = document.querySelector('.leap:not([hidden])'), h = l && l.querySelector('.leap-him'), r = h && h.getBoundingClientRect(), p = document.querySelector('.post-page [data-skribl-inline]'), s = document.getElementById('signSheet');
  SEEN.push({ t, top: r ? r.top : null, over: r ? (l.getBoundingClientRect().bottom - r.top) / r.height : 0, high: r ? r.height : 0, there: l ? +getComputedStyle(l).opacity : 0, drawn: p && p._skriblInline ? p._skriblInline.state().elapsedMs : 0, asked: !!(s && !s.hidden) }); requestAnimationFrame(look); })(document.timeline.currentTime || 0); })();"""
BOX = "(q) => { const e = document.querySelector(q), r = e && e.getBoundingClientRect(); return r && [r.left, r.top, r.width, r.height]; }"


def put(who, words="", size=WIDE, **more):
    """Something of somebody's, posted; the whole answer."""
    a = Asks(who).post("/posts", {"words": words, **({"payload": {**drawing(size=size), **more.pop("in_it", {})}} if size else {}), **more})
    assert a and a.get("ok"), a
    return a


def long_ago(who, days=40, but=None):
    """All they have posted till now (`but` one) was that many days ago: what they post next, or that one, is a moment again (posts.py AWAY_LONG)."""
    with app.app_context():
        db.session.execute(sa.update(Post).where(Post.person_id == who[0], Post.public_id != (but or "")).values(created_at=utcnow() - timedelta(days=days)))
        db.session.commit()


def flip(size=WIDE):
    """Three pages of it."""
    one = drawing(size=size)
    page = {k: v for k, v in one["frames"][0].items()}
    return {**one, "frames": [page, page, page], "playbackMode": "flip", "fps": 6}


def held(b, who, pid, **kw):
    """Its page as its maker comes to it, him made and stopped; and the moment he is highest."""
    s = See(b, who, before=lambda s: s.ctx.add_init_script(HELD_HIM), **kw)
    s.pg.goto(f"{BASE}/p/{pid}{NOTE}")
    s.pg.wait_for_function("() => window.HIS && HIS.length > 1", polling=40)
    s.pg.wait_for_function("() => [...document.images].every((i) => i.complete) && document.fonts.status === 'loaded'", polling=40)
    t = s.pg.evaluate("() => HIS.filter((a) => a.effect.target.classList.contains('leap-him')).map((a) => a.effect.getTiming()).map((t) => [t.delay, t.duration])")
    s.times, s.first_ms, s.top_ms = len(t), t[0][0], t[-1][0] + t[-1][1] * .52
    return s


def look(s, t):
    """The window at that moment of his, as painted."""
    s.pg.evaluate("(t) => at(t)", t)
    s.pg.wait_for_timeout(60)
    return Image.open(io.BytesIO(s.pg.screenshot())).convert("RGB")


def without(s):
    s.pg.evaluate("() => document.querySelectorAll('.leap').forEach((e) => { e.style.visibility = 'hidden'; })")
    s.pg.wait_for_timeout(60)
    im = Image.open(io.BytesIO(s.pg.screenshot())).convert("RGB")
    s.pg.evaluate("() => document.querySelectorAll('.leap').forEach((e) => { e.style.visibility = ''; })")
    return im


def differ(a, b_, box, by=6):
    """How many dots of `box` are not the same in the two."""
    d = ImageChops.difference(a.crop(box), b_.crop(box)).convert("L")
    return sum(d.histogram()[by:])


def shoe():
    """The middle of one of his shoes and a dot of its line, in shares of him at his highest: read off his own strip."""
    w, h = STRIP.width // 7, STRIP.height
    f = STRIP.crop((3 * w, 0, 4 * w, h))
    a = f.getchannel("A")
    foot = a.getbbox()[3]
    for y in range(foot - 14, foot - 60, -1):
        runs, x = [], 0
        while x < w:
            if a.getpixel((x, y)) > 200:
                x0 = x
                while x < w and a.getpixel((x, y)) > 200:
                    x += 1
                runs.append((x0, x))
            x += 1
        if len(runs) == 4:
            x = (runs[0][1] + runs[1][0]) // 2
            if max(a.crop((x - 5, y - 5, x + 6, y + 6)).getdata()) <= 4:      # (open, and room round it to be measured in)
                return (x / w, y / h), ((runs[0][0] + runs[0][1]) / 2 / w, y / h)
    return None


def outside():
    """Just outside his line, in shares of him at his highest: over the middle of his head, and at each side of his body, low enough to be under his arms."""
    w, h = STRIP.width // 7, STRIP.height
    a = STRIP.crop((3 * w, 0, 4 * w, h)).getchannel("A").point(lambda v: 255 if v > 200 else 0)
    top = next(y for y in range(h) if a.getpixel((w // 2, y)))
    y = round(h * .62)
    row = [x for x in range(w) if a.getpixel((x, y))]
    return {"over his head": (.5, (top - 5) / h), "at his left": ((row[0] - 5) / w, y / h), "at his right": ((row[-1] + 5) / w, y / h)}


OUTSIDE = outside()

with sync_playwright() as pw:
    b = getattr(pw, R.engine).launch()
    MADE = {}

    def a_drawing(size=WIDE, first=False):
        """One of juno's, or somebody new's very first; asked for once."""
        if first:
            who = person(f"new{len(MADE)}", "Nia Moss")
            MADE[f"new{len(MADE)}"] = who
            return who, put(who, size=size)["post"]
        if size not in MADE:
            for _ in range(2):      # (and it is not her first)
                MADE[size] = put(juno, size=size)["post"]
        long_ago(juno, but=MADE[size])      # (it is her first in a while, which is a moment: part 6)
        with app.app_context():
            db.session.execute(sa.update(Post).where(Post.public_id == MADE[size]).values(created_at=utcnow()))
            db.session.commit()
        return juno, MADE[size]

    if R.engine != "chromium":      # (its first page of all is a slow one, and his picture is waited for a second and a half and no more: he comes to the next)
        s = See(b, juno, **PHONE)
        s.pg.goto(f"{BASE}/p/{a_drawing()[1]}{NOTE}")
        s.pg.wait_for_timeout(2500)
        s.close()

    @R.part(1)
    def when():
        long_ago(juno)
        s = See(b, juno, before=lambda s: s.ctx.add_init_script(SEEN), **PHONE)
        s.pg.goto(BASE + "/skribl-pad")
        s.pg.wait_for_function(waits.EDITOR_UP)
        x, y, w, h = s.pg.evaluate("() => { const r = (document.getElementById('pad') || document.getElementById('canvas')).getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
        s.pg.mouse.move(x + w * .3, y + h * .3)
        s.pg.mouse.down()
        for i in range(12):
            s.pg.mouse.move(x + w * (.3 + .03 * i), y + h * (.3 + .02 * (i % 5)))
        s.pg.mouse.up()
        s.pg.evaluate("() => { if (typeof recording !== 'undefined' && recording) endRecordingTake(); }")
        s.pg.wait_for_function("() => !document.getElementById('postBtn').disabled && !document.getElementById('postBtn').hidden")
        s.pg.locator("#postBtn").tap()
        s.pg.wait_for_function("() => { const o = document.getElementById('postOverlay'); return !o.hidden && o.getAnimations({ subtree: true }).every((a) => a.playState !== 'running'); }")
        s.pg.wait_for_timeout(300)
        s.pg.locator("#postSubmitBtn").tap()
        s.pg.wait_for_url("**/p/**", timeout=20000)
        s.pg.wait_for_function("() => SEEN.some((f) => f.top !== null) && !document.querySelector('.leap')", timeout=20000)
        up = s.pg.evaluate("() => [Math.max(...SEEN.filter((f) => f.top !== null).map((f) => f.top)), Math.min(...SEEN.filter((f) => f.top !== null).map((f) => f.top)), location.search + location.hash, history.length]")
        check("posted from the Pad, by its own button: on the post's page he leaps, and is gone; and the address is the post's own again", up[0] - up[1] > 80 and up[2] == "", json.dumps(up))
        s.pg.reload()
        s.pg.wait_for_timeout(900)
        check("...and read again he isn't there, nor anything he is made of", s.pg.evaluate("() => !document.querySelector('[data-leap], script[src*=\"leap.js\"], script[src*=\"backlight.js\"]') && !window.BloobyLeap && !SEEN.some((f) => f.top !== null)"))
        s.close()

        long_ago(juno)
        mine = put(juno, "A house")
        ways = {"a drawing": mine["go"], "as art": put(juno, art=True, title="A house")["go"], "with somebody's under it": put(owner, "yours", quote=mine["post"])["go"], "a draw-back": put(owner, draw_back=mine["post"])["go"],
                "words by themselves": put(juno, "Just saying", size=None)["go"]}
        key = "a" * 32
        ways["the same one, pressed twice"] = [put(juno, "twice", key=key)["go"], put(juno, "twice", key=key)["go"]][1]
        check("every way a drawing goes up asks for him, its answer lost on the way back too; words by themselves don't",
              all(v.endswith(NOTE) for k, v in ways.items() if k != "words by themselves") and "note" not in ways["words by themselves"], json.dumps(ways))

        def him(who, pid):
            return "data-leap" in Asks(who).page(f"/p/{pid}{NOTE}")
        long_ago(juno, but=mine["post"])
        said = Asks(juno).post("/posts", {"words": "Only words"})["post"]
        got = {"its maker": him(juno, mine["post"]), "without the note": "data-leap" in Asks(juno).page("/p/" + mine["post"]), "a friend, with the same address": him(owner, mine["post"]),
               "nobody signed in": him(None, mine["post"]), "words by themselves": him(juno, said)}
        with app.app_context():
            db.session.execute(sa.update(Post).where(Post.public_id == mine["post"]).values(created_at=utcnow() - timedelta(minutes=11)))
            db.session.commit()
        got["its maker, eleven minutes on"] = him(juno, mine["post"])
        check("he is its maker's alone, and only while it is new", [k for k, v in got.items() if v] == ["its maker"], json.dumps(got))

    @R.part(2)
    def where():
        wide = {}
        for screen, kw, k in (("a phone", PHONE, 2), ("a desk", DESK, 1)):
            for theme in ("light", "dark"):
                for shape, size in (("wide", WIDE), ("tall", TALL)):
                    for first in (False, True):
                        if theme == "dark" and shape == "tall" and not first:
                            continue
                        who, pid = a_drawing(size, first)
                        s = held(b, who, pid, color_scheme=theme, **kw)
                        there, none = look(s, s.top_ms), without(s)
                        him, paper, win = (s.pg.evaluate(BOX, q) for q in (".leap-him", ".post-page [data-skribl-inline]", "body"))
                        W, H = there.width / k, there.height / k
                        on = differ(there, none, tuple(round(v * k) for v in (paper[0], max(0, paper[1]), paper[0] + paper[2], min(H, paper[1] + paper[3]))))
                        seen = differ(there, none, (0, 0, there.width, there.height)) / k / k
                        edge = him[1] + him[3]
                        touch = s.pg.evaluate("([x, y]) => { const e = document.elementFromPoint(x, y); return !!(e && e.closest('.leap')); }", [him[0] + him[2] / 2, him[1] + him[3] / 2])
                        name = f"{screen}, {theme}, {shape}" + (", the very first" if first else "")
                        wide[(screen, shape, first)] = him[2]
                        check(f"{name}: he is up, whole and in the window, not a dot of the drawing is different for him, and a finger goes through him",
                              on == 0 and seen > him[2] * him[3] * .3 and him[1] >= -1 and him[0] >= 0 and him[0] + him[2] <= W and not touch
                              and s.times == (2 if first and screen == "a phone" and shape == "tall" else 1),
                              json.dumps({"on the drawing": on, "seen": round(seen), "him": [round(v) for v in him], "paper": [round(v) for v in paper], "times": s.times, "under him": touch, "edge": round(edge)}))
                        s.close()
        # HOW WIDE THE PAGE IS, and where its bar stands, at every frame of a leap that nobody holds.
        WIDE_ = """(() => { window.WIDTHS = []; (function look() { const n = document.querySelector('nav.nav, .nav'), l = document.querySelector('.leap:not([hidden])'); if (n) WIDTHS.push([document.documentElement.scrollWidth, innerWidth, Math.round(n.getBoundingClientRect().top), !!l]); requestAnimationFrame(look); })(); })();"""
        for theme in ("light", "dark"):
            for first in (False, True):
                who, pid = a_drawing(WIDE, first)
                s = See(b, who, before=lambda s: s.ctx.add_init_script(WIDE_), color_scheme=theme, **PHONE)
                s.pg.goto(f"{BASE}/p/{pid}{NOTE}")
                s.pg.wait_for_function("() => WIDTHS.some((w) => w[3]) && !document.querySelector('.leap')", polling=40, timeout=15000)
                said = s.pg.evaluate("() => WIDTHS")
                up = [w for w in said if w[3]]
                check(f"a phone, {theme}{', the very first' if first else ''}: the page is as wide as the screen while he is there, and its bar stays where it is",
                      len(up) > 20 and {tuple(w[:2]) for w in said} == {(402, 402)} and len({w[2] for w in up}) == 1, json.dumps({"frames with him": len(up), "widths": sorted({tuple(w[:2]) for w in said}), "the bar at": sorted({w[2] for w in up})}))
                s.close()
        check("...and the very first is a big one, wherever there is room for it",
              wide[("a phone", "wide", True)] > 1.8 * wide[("a phone", "wide", False)] and wide[("a desk", "wide", True)] > 1.4 * wide[("a desk", "wide", False)], str({" ".join(map(str, k_)): round(v) for k_, v in wide.items()}))

    @R.part(3)
    def shoes_and_light():
        inside = shoe()
        check("there is nothing in his shoes: each is a line, and open in the middle", inside is not None, str(inside))
        for screen, kw, k in (("a phone", PHONE, 2), ("a desk", DESK, 1)):
            for theme in ("light", "dark"):
                for first in (False, True):
                    who, pid = a_drawing(WIDE, first)
                    s = held(b, who, pid, color_scheme=theme, **kw)
                    there = look(s, s.top_ms)
                    s.pg.evaluate("() => { document.querySelector('.leap-him').style.visibility = 'hidden'; }")
                    behind = look(s, s.top_ms)
                    s.pg.evaluate("() => { document.querySelector('.leap-him').style.visibility = ''; }")
                    him = s.pg.evaluate(BOX, ".leap-him")

                    def dot(im, q):
                        return im.getpixel((round((him[0] + q[0] * him[2]) * k), round((him[1] + q[1] * him[3]) * k)))
                    ink, ground, hole = dot(there, inside[1]), dot(behind, inside[1]), dot(there, inside[0])
                    was = dot(behind, inside[0])
                    lit = s.pg.evaluate("() => document.querySelectorAll('.leap canvas').length")
                    before = differ(look(s, s.first_ms * .8), without(s), (0, 0, there.width, there.height)) if theme == "dark" else 0
                    # (All the way round him: what is just outside the top of his head and each of his sides, read off his own strip.)
                    round_ = {w_: contrast((31, 27, 46), dot(behind, q)) for w_, q in OUTSIDE.items()}
                    name = f"{screen}, {theme}" + (", the very first" if first else "")
                    check(f"{name}: " + ("the light is on before he comes, " if theme == "dark" else "no light but the page's, ") + "what is behind him shows in his shoe, and his line is dark on it all the way round him",
                          contrast(ink, ground) >= 3 and min(round_.values()) >= 3 and max(abs(p - q) for p, q in zip(hole, was)) <= 8 and lit == (1 if theme == "dark" else 0) and (theme == "light" or before > 1500),
                          json.dumps({"line": ink, "on": ground, "contrast": round(contrast(ink, ground), 1), "round him": {w_: round(v, 1) for w_, v in round_.items()}, "in the shoe": hole, "behind it": was, "lights": lit, "lit before": before}))
                    s.close()
        long = person("marguerite_ellery", "Marguerite Ellery")
        put(long)
        long_ago(long)
        s = held(b, long, put(long)["post"], color_scheme="dark", **PHONE)
        lit = look(s, s.first_ms * .95)      # (his light is on, and he has not come)
        plain = without(s)
        w = s.pg.evaluate("""() => { const l = document.querySelector('.leap canvas').getBoundingClientRect(), d = document.createRange(), out = []; const t = document.createTreeWalker(document.querySelector('.post-page .post-head'), NodeFilter.SHOW_TEXT);
          while (t.nextNode()) { d.selectNodeContents(t.currentNode); for (const r of d.getClientRects()) { const x = Math.max(r.left, l.left + l.width * .12); if (r.right - x > 8 && r.height && getComputedStyle(t.currentNode.parentElement).visibility !== 'hidden') out.push([x, r.top, r.right, r.bottom]); } } return out; }""")
        # (The dots that are all ink: a letter's own, where nothing of what is behind it shows.)
        said = []
        for x0, y0, x1, y1 in w:
            box = [(x, y) for y in range(round(y0 * 2), round(y1 * 2)) for x in range(round(x0 * 2), round(x1 * 2))]
            full = max(sum(plain.getpixel(q)) for q in box)
            said += [(plain.getpixel(q), lit.getpixel(q)) for q in box if sum(plain.getpixel(q)) >= full - 6]
        off = max((max(abs(p - q) for p, q in zip(*two)) for two in said), default=None)
        check("in the dark his light is behind the words at the drawing's head too: a long name is as bright as it was", len(said) > 12 and off <= 8 and differ(lit, plain, (0, 0, lit.width, lit.height)) > 1500, json.dumps({"dots of ink asked": len(said), "furthest off": off, "words in it": len(w)}))
        s.close()

    def ran(s, until, ms=9000):
        s.pg.wait_for_function(until, timeout=ms, polling=40)
        return s.pg.evaluate("() => SEEN")

    @R.part(4)
    def in_order():
        for screen, kw in (("a phone", PHONE), ("a desk", DESK)):
            for theme in ("light", "dark"):
                who, pid = a_drawing()
                s = See(b, who, before=lambda s: s.ctx.add_init_script(SEEN), color_scheme=theme, **kw)
                s.pg.goto(f"{BASE}/p/{pid}{NOTE}")
                seen = ran(s, "() => SEEN.some((f) => f.drawn > 300) && !document.querySelector('.leap')")
                his = [f for f in seen if f["top"] is not None]
                high = min(his, key=lambda f: f["top"])
                began = next(f for f in seen if f["drawn"] > 0)
                check(f"{screen}, {theme}: the drawing is at rest until he drops back, and then draws itself",
                      began["t"] > high["t"] and began["t"] - his[0]["t"] < (1900 if theme == "dark" else 1300), json.dumps({"up at": round(his[0]["t"]), "highest": round(high["t"]), "draws at": round(began["t"]), "gone at": round(his[-1]["t"])}))
                s.close()
        # His picture never comes.
        who, pid = a_drawing()
        s = See(b, who, before=lambda s: (s.ctx.add_init_script(SEEN), s.ctx.route("**/blooby-splash-jump.webp*", lambda r: None)), **PHONE)
        s.pg.goto(f"{BASE}/p/{pid}{NOTE}", wait_until="domcontentloaded")
        ran(s, "() => SEEN.some((f) => f.drawn > 0)")
        got = s.pg.evaluate("() => [SEEN.some((f) => f.top !== null), document.querySelectorAll('.leap').length, SEEN.find((f) => f.drawn > 0).t]")
        check("his picture never coming, the drawing draws itself all the same, soon, and nothing of him is there", got[0] is False and got[1] == 0 and got[2] < 3200, json.dumps(got))
        s.close()
        # One with words, their first: its name is asked for once he has been.
        nia = person("nia_signs", "Nia Moss")
        words = Pen(b).write("Turn left where the moss begins.", {"style": "print", "size": .058})
        a = put(nia, in_it={"bloob": {**words, "for": "all"}})
        s = See(b, nia, before=lambda s: s.ctx.add_init_script(SEEN), **PHONE)
        s.pg.goto(BASE + a["go"])
        seen = ran(s, "() => SEEN.some((f) => f.asked)")
        his, asked = [f for f in seen if f["top"] is not None], next(f for f in seen if f["asked"])
        check("one to be signed is asked for as he drops back, not over him", a["go"].endswith(NOTE + "#sign") and bool(his) and asked["t"] > min(his, key=lambda f: f["top"])["t"], json.dumps({"go": a["go"], "asked at": round(asked["t"]), "him": len(his)}))
        s.close()

    @R.part(5)
    def a_glide():
        for screen, kw, first in (("a phone", PHONE, False), ("a phone", PHONE, True), ("a desk", DESK, False)):
            # (A machine that looked away in the middle of it, as he set out or as he went saw neither how high he got nor how: asked again then, three times at the most.)
            for _try in range(3):
                who, pid = a_drawing(WIDE, first)
                s = See(b, who, before=lambda s: s.ctx.add_init_script(SEEN), **kw)
                s.pg.goto(f"{BASE}/p/{pid}{NOTE}")
                all_ = ran(s, "() => SEEN.some((f) => f.top !== null) && !document.querySelector('.leap')")
                at = [i for i, f in enumerate(all_) if f["top"] is not None]
                seen, round_ = all_[at[0]:at[-1] + 1], all_[max(0, at[0] - 1):at[-1] + 2]
                away = max(q["t"] - p["t"] for p, q in zip(round_, round_[1:]))
                if away <= 90 or _try == 2:
                    break
                s.close()
            # (By the frames' own clock, and in shares of his height a millisecond: nothing thrown that high in that time goes faster than this.)
            steps = [(abs(q["top"] - p["top"]) / p["high"], q["t"] - p["t"]) for p, q in zip(seen, seen[1:])]
            worst = max(steps, key=lambda st: st[0] - .0075 * st[1])
            high, left, then = max(f["over"] for f in seen), seen[-1]["over"], round_[-1]["t"] - seen[-1]["t"]
            check(f"{screen}{', the very first' if first else ''}: he goes up and comes down as a thing thrown does, and never hops", len(seen) > 12 and high > .8 and worst[0] <= .0075 * max(16.7, worst[1]) + .02, json.dumps({"frames": len(seen), "worst": [round(v, 3) for v in worst], "how much of him is over the edge": round(high, 2), "longest look away": round(away), "asked": _try + 1}))
            check(f"{screen}{', the very first' if first else ''}: ...and he is down before he is taken away", left <= .0075 * max(16.7, then) + .02, json.dumps({"of him over the edge at the last": round(left, 3), "and then, in ms": round(then)}))
            s.close()
        who, pid = a_drawing()
        s = See(b, who, before=lambda s: s.ctx.add_init_script(SEEN), reduced_motion="reduce", **PHONE)
        s.pg.goto(f"{BASE}/p/{pid}{NOTE}")
        seen = [f for f in ran(s, "() => SEEN.some((f) => f.top !== null) && !document.querySelector('.leap')") if f["top"] is not None]
        tops, there = {round(f["top"], 1) for f in seen}, [f["there"] for f in seen]
        check("with no motion wanted he comes and goes as a fade, and stands still between", len(tops) == 1 and there[0] < .4 and max(there) > .98 and there[-1] < .6 and len(seen) > 30, json.dumps({"places": sorted(tops)[:4], "first, most, last": [there[0], max(there), there[-1]]}))
        s.close()

    @R.part(6)
    def at_a_moment():
        # Somebody new, and what they put up, one after another.
        wren, theirs = person("wren_leaps", "Wren Sato"), put(juno, "A house")["post"]

        def asked(a):
            t = Asks(wren).page("/p/" + a["post"] + NOTE)
            return "the big leap" if "data-leap data-first" in t else "he leaps" if "data-leap" in t else "by itself"
        got = [asked(put(wren)), asked(put(wren)), asked(put(wren, art=True, title="A house"))]
        check("their very first drawing is the big leap, and what they put up after it goes up by itself, as art too", got == ["the big leap", "by itself", "by itself"], json.dumps(got))
        got = [asked(put(wren, in_it=flip())), asked(put(wren, in_it=flip())), asked(put(wren))]
        check("their first flip he leaps for, and no other", got == ["he leaps", "by itself", "by itself"], json.dumps(got))
        got = [asked(put(wren, draw_back=theirs)), asked(put(wren, draw_back=theirs))]
        check("the first time they draw back on somebody he leaps, and no other", got == ["he leaps", "by itself"], json.dumps(got))
        long_ago(wren, 29)
        got = [asked(put(wren))]
        long_ago(wren, 31)
        got += [asked(put(wren)), asked(put(wren))]
        check("back after a month away he leaps for what they make, once; twenty-nine days is not one", got == ["by itself", "he leaps", "by itself"], json.dumps(got))
        nia = person("nia_leaps", "Nia Moss")
        first = Asks(nia).page("/p/" + put(nia, draw_back=theirs)["post"] + NOTE)
        own = Asks(nia).page("/p/" + put(nia, in_it=flip())["post"] + NOTE)
        check("somebody whose first is a draw-back has him for that, and the big leap is still their own first drawing's, a flip too", "data-leap" in first and "data-leap data-first" not in first and "data-leap data-first" in own, json.dumps(["data-leap" in first, "data-leap data-first" in first, "data-leap data-first" in own]))
        # And one that goes up by itself: nothing of him is asked for, and nothing is waited for.
        for screen, kw in (("a phone", PHONE), ("a desk", DESK)):
            a = put(wren)
            s = See(b, wren, before=lambda s: s.ctx.add_init_script(SEEN), **kw)
            s.pg.goto(BASE + a["go"])
            ran(s, "() => SEEN.some((f) => f.drawn > 300)")
            his = s.pg.evaluate("() => [SEEN.some((f) => f.top !== null), document.querySelectorAll('[data-leap], .leap, script[src*=\"leap.js\"]').length, location.search]")
            files = [f for f in s.files if "leap" in f or "splash-jump" in f]
            check(f"{screen}: one that goes up by itself draws itself as it comes, and nothing of him is asked for; the address is the post's own", his == [False, 0, ""] and not files, json.dumps([his, files]))
            s.close()

    R.part(7)(lambda: None)
    b.close()

R.end(6)
