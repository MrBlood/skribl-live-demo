#!/usr/bin/env python3
"""THE LAMP, the last of the six ways a drawing's words can come once its maker's name is touched (FUTURE.md 6az; the owner's yes of Dec 28; lib/lamp.js).
A light comes on behind the paper, the drawing is faint in it, and the words write themselves over the drawing. Touched again the light goes down, and they with it.

  1. on light paper: it begins as the drawing that was there and goes back to it, to the pixel; the light goes out from the middle to the edges, with no edge of its
     own and never a jump; the drawing is faint in it and still there; the words are written in their order, and only where it is light already; it lands on them.
  2. on every paper: the words read, and the name does all the way; the light is the paper's own, warm on a light one, its own colour on a dark one that has one, violet
     on one that has none; a photo is a slide on it, in its own colours and none of them dirty.
  3. turned round on the way, once and twice, and by an impatient finger: it goes down from where it was, and nothing of it is left.
  4. with the whole screen: one light, behind the paper and past it, with no edge of the paper to be seen in it; turned on its side; left on its way.
  5. where no motion is wanted; and the moment after it is signed.
  6. on the page a link opens; words held half way through being written; more of them than their paper holds.
  7. the Post sheet: a small picture of it, shown as it is pressed, kept, and posted.
  8. no page error.

LAMP_ONLY=<n>[,<m>] runs those parts (calibration). LAMP_ENGINE=webkit asks another engine.
"""
import colorsys
import io
import json
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]

from namesite import (Asks, BASE, DESK, HOUSE, Image, NIGHT, OWN, PHONE, POEM, Pen, Rows, See, TALL, WIDE, at_scale, contrast, drawing, held, landing, light, line,  # noqa: E402
                      on, owner, photo, post, rgb, shade, sync_playwright, unlike, waits)
import browsing  # noqa: E402

rows = Rows("LAMP", __file__)
part, check = rows.part, rows.check
mine = rows.engine == "chromium"
PILL = (.36, .34, .64, .66)      # (its Play, in the middle, which steps aside)
INKS = "() => { const e = T.querySelector('.edge path'); return [getComputedStyle(T).color, getComputedStyle(e).stroke]; }"
# Where the words are, in shares of the paper there is to see; and every ink in them.
WHERE = """() => { const c = W.box.getBoundingClientRect(), p = W.view.firstElementChild.getBoundingClientRect(), L = W.laid, k = p.width / L.page[0], x = p.left - c.left, y = p.top - c.top; let l = 1e9, t = 1e9, r = 0, b = 0;
  L.strokes.forEach((q) => q.pts.forEach((o) => { l = Math.min(l, o.x); t = Math.min(t, o.y); r = Math.max(r, o.x); b = Math.max(b, o.y); }));
  return { box: [(l * k + x) / c.width, (t * k + y) / c.height, (r * k + x) / c.width, (b * k + y) / c.height], inks: [...new Set(L.strokes.map((q) => q.color))] }; }"""
# What it is made on, while it is: how many canvases there are with anything in them, and how many dots of them.
ROOM = "() => { const all = [...document.querySelectorAll('.skribl-lift canvas, .skribl-words-trace, .skribl-post-stage > canvas')]; return [all.length, all.reduce((n, c) => n + c.width * c.height, 0)]; }"
NAME = "() => { const r = T.querySelector('svg').getBoundingClientRect(); return [r.left / innerWidth, r.top / innerHeight, r.right / innerWidth, r.bottom / innerHeight]; }"
dot = lambda im, x, y: im.getpixel((min(im.width - 1, round(x * im.width)), min(im.height - 1, round(y * im.height))))[:3]      # noqa: E731
grey = lambda c: sum(c) / 3      # noqa: E731
hue = lambda c: colorsys.rgb_to_hls(*[v / 255 for v in c])      # noqa: E731
turned = lambda a, b_: min(abs(a - b_), 1 - abs(a - b_)) * 360      # noqa: E731


def ink(im, box=None):
    """How much of a picture is ink, in thousandths: what is nearly black."""
    g = (im.crop([round(v * s) for v, s in zip(box, (im.width, im.height) * 2)]) if box else im).convert("L")
    return round(sum(g.histogram()[:90]) * 1000 / (g.width * g.height), 2)


def told(s):
    """What the name is told it stands on, which the hair round its letters is, and what is there without it: how far apart they are."""
    hair, (l_, t, r, b_) = rgb(s.run(INKS)[1]), s.run(NAME)
    s.run("() => { T.style.visibility = 'hidden'; }")
    s.pg.wait_for_timeout(80)
    im = Image.open(io.BytesIO(s.pg.screenshot())).convert("RGB")
    s.run("() => { T.style.visibility = ''; }")
    at = [dot(im, l_ + (r - l_) * u, t + (b_ - t) * v) for u in (.05, .35, .65, .95) for v in (.1, .5, .9)]
    return round(max(abs(hair[n] - sum(c[n] for c in at) / len(at)) for n in range(3)), 1)


with sync_playwright() as pw:
    b = getattr(pw, rows.engine).launch()
    pen = Pen(b)
    poem = {**pen.write(POEM, {"style": "script", "size": .058}), "comes": "lamp"}
    A, a_sid = post("The lamp.", poem)
    see = lambda **kw: See(b, **{**PHONE, **kw})  # noqa: E731

    @part(1)
    def _():
        s = see().page(A).end()
        s.pg.wait_for_timeout(300)
        was = s.shot()
        s.press("bloob")
        s.pg.wait_for_timeout(300)
        there, at = s.shot(), s.run(WHERE)
        s.press("skribl")
        s.pg.wait_for_timeout(300)
        back = unlike(was, s.shot())
        begins = {}
        for scale in (2, 3, 1.25):
            fine, own = at_scale(pw, scale, rows.engine)
            s1 = See(fine, **own).page(A).end()
            s1.pg.wait_for_timeout(300)
            rest = s1.shot()
            held(s1, 0)
            start = s1.shot()
            begins[str(scale)] = [unlike(rest, start, leave=PILL), shade(rest, start, leave=PILL)]
            s1.pg.evaluate("() => letGo()")
            s1.close()
            fine.close()
        check("it begins as the drawing that was there, and goes back to it, to the pixel", all(v[0] < (.1 if mine else .5) and v[1] < (.4 if mine else .7) for v in begins.values()) and back < .05, json.dumps([begins, back]))
        # THE LIGHT GOING OUT: bare paper at five places, from by the middle to a corner, a frame in three.
        PLACES = ((.5, .22), (.68, .2), (.82, .16), (.93, .1), (.985, .03))
        held(s, 0)
        lit, soft, wrote, faint = [], [], [], []
        for _k in range(70):
            im = s.shot()
            lit.append([grey(dot(im, *p)) for p in PLACES])
            wrote.append(ink(im, at["box"]))
            # (along a line of bare paper from the middle to the side, how far it is from one place to the next: a light with an edge has a cliff in it)
            row = [grey(dot(im, .5 + k * .0125, .1)) for k in range(39)]
            soft.append(max(abs(p - q) for p, q in zip(row, row[1:])))
            on(s, 48)
            if not s.run("() => !!E.querySelector('.skribl-lift')"):
                break
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.pg.wait_for_timeout(300)
        end = s.shot()
        # When each place had come a third of its way; and the most any of them went in three frames.
        when = [next(k for k, v in enumerate(lit) if abs(v[n] - lit[0][n]) >= abs(lit[-1][n] - lit[0][n]) / 3 and abs(v[n] - lit[0][n]) > 1) for n in range(3)]
        steps = max(abs(p - q) for a, c in zip(lit, lit[1:]) for p, q in zip(a, c))
        check("the light goes out from the middle: by the middle first and the corner last, with no edge to it, and never a jump; and it and the words are three seconds and a little", when == sorted(when) and when[0] < when[2] and max(soft) < 3 and steps < 16 and 62 <= len(lit) <= 70, json.dumps([when, round(max(soft), 1), round(steps, 1), len(lit)]))
        mid, corner = dot(end, .5, .2), dot(end, .985, .03)
        check("...on light paper it is the paper's own, lighter in the middle, and a little warm by its corners", min(mid) > 240 and corner[0] - corner[2] > 40 and corner[0] > 236, json.dumps([mid, corner]))
        first = next(k for k, v in enumerate(wrote) if k > 12 and v > wrote[12] + .8)
        check("...the words are written once it is light there, one after another to the last, and stay written", 15 <= first <= 24 and all(q >= p - (.5 if mine else .05 * p) for p, q in zip(wrote[first:], wrote[first + 1:])) and wrote[first + 4] < .45 * wrote[-1] and wrote[-1] > 20,
              json.dumps([first, wrote]))
        # (one of the house's own lines, where no word is)
        line_ = [min((dot(im, .2, .76 + k * .002) for k in range(16)), key=grey) for im in (was, end)] + [dot(end, .2, .72)]
        check("...the drawing is faint in it, and still there", contrast(line_[0], dot(was, .2, .72)) > 10 and 1.12 < contrast(line_[1], line_[2]) < 1.9, json.dumps([line_, round(contrast(line_[1], line_[2]), 2)]))
        z = [shade(there, end)]
        s.close()
        # (A browser that is itself at that scale: one told to imitate it rounds the edge of every letter another way.)
        fine, own = at_scale(pw, 2, rows.engine)
        s = See(fine, **own).page(A).end()
        s.press("bloob")
        s.pg.wait_for_timeout(300)
        there = s.shot()
        s.press("skribl")
        held(s, 3180)
        dips = landing(s, there, 36)
        s.pg.wait_for_timeout(300)
        z = [dips, unlike(there, s.shot()), s.run("() => E.querySelectorAll('.skribl-words-trace').length"), *z]
        s.close()
        fine.close()
        check("it lands on the words themselves, the light still on, and nothing goes out or lights up as it does", max(dips) < (.15 if mine else 1.2) and z[1] < .05 and z[2] == 1 and z[3] < .1, json.dumps(z))

    @part(2)
    def _():
        peaks = lambda col: [line(col, (.1, .7), (.3, .3), (.5, .7), (.7, .3), (.9, .7), size=12)]      # noqa: E731
        PAPERS = {"cream": {}, "white": dict(ground="#ffffff"), "pink": dict(ground="#ffd7e6"), "violet": dict(ground="#7c5cff", lines=peaks("#ffffff")), "navy": dict(ground="#2b4a8f", lines=peaks("#ffd766")), "night": dict(ground=NIGHT, lines=peaks("#fff4d6")),
                  "a tall one": dict(size=TALL), "a brown photo": dict(photo=photo()), "a blue photo": dict(photo=photo((120, 170, 225))), "a photo on night": dict(photo=photo(), ground=NIGHT)}
        reads, names, lit, stands = {}, {}, {}, {}
        for name, kw in PAPERS.items():
            g = kw.get("ground")
            pid, _s = post("The lamp on " + name, {**(pen.write(POEM, {"style": "script", "size": .058}, kw.get("size", WIDE), g) if g else pen.write(POEM, {"style": "script", "size": .058}, kw.get("size", WIDE))), "comes": "lamp"}, **kw)
            s = see().page(pid).end()
            s.pg.wait_for_timeout(200)
            was = s.shot()
            held(s, 16)
            least = 99
            for _k in range(9):
                on(s, 90 if _k < 6 else 600)
                s.pg.wait_for_timeout(190)      # (its ink has turned)
                if not s.run("() => !!E.querySelector('.skribl-lift')"):
                    break
                least = min(least, contrast(*[rgb(v) for v in s.run(INKS)]))
            s.pg.evaluate("() => letGo()")
            s.lands("bloob")
            s.pg.wait_for_timeout(300)
            end, at = s.shot(), s.run(WHERE)
            s.run("() => { W.view.style.visibility = 'hidden'; }")      # (what they lie on, without them: the light, and the drawing in it)
            s.pg.wait_for_timeout(60)
            bare = s.shot()
            stands[name] = told(s)
            s.close()
            l_, t, r, b_ = at["box"]
            ground = [dot(bare, l_ + (r - l_) * i / 24, t + (b_ - t) * j / 14) for i in range(25) for j in range(15)]
            inks = [rgb(s1.evaluate("(c) => { const e = document.createElement('i'); e.style.color = c; document.body.append(e); const v = getComputedStyle(e).color; e.remove(); return v; }", v)) for s1 in (pen.pg,) for v in at["inks"][:4]]
            reads[name] = round(min(contrast(c, v) for c in ground for v in inks), 1)
            names[name] = round(least, 1)
            lit[name] = [dot(was, .5, .1), dot(end, .5, .1), dot(end, .97, .05), dot(bare, .5, .42)]
        check("the words read on every paper, 4.5 to 1 or more wherever they are, and so does the name all the way there", min(reads.values()) >= 4.5 and min(names.values()) >= 4.5, json.dumps([reads, names]))
        # (On a violet neither light nor dark its hair is lighter than the paper, with the lamp or without, so that its ink reads.)
        check("...and is told what is really under it: the hair round its letters is the light there, and nobody sees it", max(v for k, v in stands.items() if k != "violet") < 14, json.dumps(stands))
        h = {k: [hue(c) for c in v] for k, v in lit.items()}
        z = {"cream is warm by its corner": lit["cream"][2][0] - lit["cream"][2][2], "pink is pink": turned(h["pink"][1][0], h["pink"][0][0]), "navy is blue": turned(h["navy"][3][0], h["navy"][0][0]), "navy is lit": h["navy"][3][1] - h["navy"][0][1], "navy's corners are not": hue(lit["navy"][2])[1] - h["navy"][0][1],
             "violet is violet": turned(h["violet"][1][0], h["violet"][0][0]), "night has a violet light": [turned(h["night"][1][0], hue((124, 92, 255))[0]), h["night"][1][2]], "night is lit": h["night"][1][1] - h["night"][0][1]}
        check("the light is the paper's own: warm on cream, pink on pink, blue on navy; and on a paper with no colour of its own, violet",
              z["cream is warm by its corner"] > 40 and z["pink is pink"] < 25 and z["navy is blue"] < 12 and z["navy is lit"] > .045 and z["navy's corners are not"] < -.06 and z["violet is violet"] < 25 and z["night has a violet light"][0] < 14 and z["night has a violet light"][1] > .25 and z["night is lit"] > .1,
              json.dumps({k: [round(x, 2) for x in v] if isinstance(v, list) else round(v, 2) for k, v in z.items()}))
        # (a photo's own colour, lighter and no greyer: as far from grey as it was light enough to be)
        br, bl = lit["a brown photo"], lit["a blue photo"]
        z = [turned(hue(br[1])[0], hue(br[0])[0]), round(hue(br[1])[1], 2), round(hue(br[1])[2], 2), turned(hue(bl[1])[0], hue(bl[0])[0]), round(hue(bl[1])[1], 2), round(hue(bl[1])[2], 2)]
        check("...a photo is a slide on it: its own colours with the light through them, a brown table's as clean as a blue sky's", z[0] < 20 and z[1] > .8 and z[2] > .35 and z[3] < 20 and z[4] > .8 and z[5] > .35, json.dumps(z))

    @part(3)
    def _():
        s = see().page(A).end()
        s.pg.wait_for_timeout(200)
        was = s.shot()
        s.press("bloob")
        s.pg.wait_for_timeout(300)
        there, at = s.shot(), s.run(WHERE)
        s.press("skribl")
        held(s, 2000)
        so_far = ink(s.shot(), at["box"])
        s.press()
        inks, n = [], 0
        while s.run("() => !!E.querySelector('.skribl-lift')") and n < 60:
            on(s, 48)
            n += 1
            inks.append(ink(s.shot(), at["box"]))
            if s.run("() => S[S.length - 1][1]") == 0:
                break
        s.pg.evaluate("() => letGo()")
        s.lands("skribl")
        s.pg.wait_for_timeout(300)
        z = [so_far, n * 48, unlike(was, s.shot())]
        # (the words have gone before the drawing is back in its own ink: how little there was of either, at the least)
        check("touched while it writes, all of it goes down with the light, in under a second, and the drawing is as it was", so_far > 8 and 200 < z[1] < 1000 and z[2] < .05 and min(inks) < .2 * so_far and all(q < p + .6 for p, q in zip(inks[:5], inks[1:5])), json.dumps([z, inks]))
        held(s, 1500)
        far = s.run("() => S[S.length - 1][1]")
        s.press()
        on(s, 96)
        less = s.run("() => S[S.length - 1][1]")
        s.press()
        on(s, 32)
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.pg.wait_for_timeout(300)
        z = [round(far, 3), round(less, 3), unlike(there, s.shot())]
        check("...touched twice, it goes on to the end from where it was", less < far and z[2] < .05, json.dumps(z))
        s.press("skribl")
        for _k in range(7):      # (a finger that cannot wait)
            s.pg.locator("[data-skribl-name]").first.tap()
            s.pg.wait_for_timeout(110)
        s.until("!E.querySelector('.skribl-lift')", timeout=9000)
        side = s.run("() => T._two.side()")
        s.pg.wait_for_timeout(300)
        z = [side, unlike(there if side == "bloob" else was, s.shot()), s.run(ROOM)[0]]
        s.close()
        check("...and after seven touches in a second it is whole on one side or the other, with nothing of it left over", z[1] < .05 and z[2] == (1 if side == "bloob" else 0), json.dumps(z))

    @part(4)
    def _():
        for name, kw, look in (("a phone, light", PHONE, {}), ("a phone, night", PHONE, dict(ground=NIGHT, lines=[line("#fff4d6", (.1, .7), (.3, .3), (.5, .7), (.7, .3), (.9, .7), size=10)])), ("a desk, a tall one", {**DESK, "is_mobile": False, "has_touch": False}, dict(size=TALL))):
            pid = A if not look else post("The lamp, " + name, {**(pen.write(POEM, {"style": "script", "size": .058}, look.get("size", WIDE), look["ground"]) if "ground" in look else pen.write("You can let go\nof almost\nanything.", {"style": "skribl", "size": .085}, TALL)), "comes": "lamp"}, **look)[0]
            # (A phone in a hand has no way to hand one thing the screen but the page's own, as an iPhone: and it is turned on its side.)
            s = see(**kw, **(dict(before=lambda s_: s_.ctx.add_init_script("delete Element.prototype.requestFullscreen; delete Element.prototype.webkitRequestFullscreen;")) if kw is PHONE else {})).page(pid).end()
            browsing.full_ready(s.pg)
            s.pg.locator(".post-page [aria-label*='ull screen']").first.click()
            s.until("E.classList.contains('is-immersive')")
            s.pg.wait_for_timeout(700)

            def seam():
                """Over the paper's own edges, a few px either side: the most one is from the other, past what the light itself goes in as far."""
                q = s.run("() => { const r = E.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom, innerWidth, innerHeight]; }")
                im = Image.open(io.BytesIO(s.pg.screenshot())).convert("RGB")
                k, worst = im.width / q[4], 0
                over = [((.1 + .1 * n) * (q[2] - q[0]) + q[0], y, 0, 1) for n in range(8) for y in (q[1], q[3]) if 8 < y < q[5] - 8] + [(x, (.1 + .1 * n) * (q[3] - q[1]) + q[1], 1, 0) for n in range(8) for x in (q[0], q[2]) if 8 < x < q[4] - 8]
                for x, y, i, j in over:
                    a = [im.getpixel((round((x + i * d) * k), round((y + j * d) * k))) for d in (-6, -2, 2, 6)]
                    worst = max(worst, max(abs(a[2][c] - a[1][c]) - max(abs(a[1][c] - a[0][c]), abs(a[3][c] - a[2][c])) for c in range(3)))
                return worst, len(over)
            held(s, 0)
            seams, t = [], 0
            for m in (240, 480, 720, 1000):
                on(s, m - t)
                t = m
                seams.append(seam()[0])
            s.pg.evaluate("() => letGo()")
            s.lands("bloob")
            s.pg.wait_for_timeout(400)
            w, n = seam()
            far = s.run("() => { const c = E.closest('.skribl-post-stage')._lamp; return !!c && c.width > 300; }")
            far = [far, told(s)]
            check(f"with the whole screen it is one light, behind the paper and past it, and no edge of the paper is seen in it; and its maker's name is told what is there ({name})", n >= 8 and max(seams) <= 3 and w <= 3 and far[0] and far[1] < 14, json.dumps([seams, w, n, far]))
            if kw is PHONE:
                s.pg.set_viewport_size({"width": 812, "height": 402})
                s.pg.wait_for_timeout(700)
                w, n = seam()
                check("...turned on its side with the words up, it is made again for where they are", n >= 8 and w <= 4, json.dumps([w, n]))
                s.pg.set_viewport_size({"width": 402, "height": 812})
                s.pg.wait_for_timeout(700)
            s.press("skribl")
            s.pg.wait_for_timeout(300)
            left = s.run("() => [!!E.closest('.skribl-post-stage')._lamp, E.closest('.skribl-post-stage').querySelectorAll(':scope > canvas[aria-hidden]').length]")
            held(s, 700)
            s.run("() => E.dispatchEvent(new CustomEvent('skribl:leavefull', { bubbles: true }))")
            s.until("!E.classList.contains('is-immersive')")
            s.pg.evaluate("() => letGo()")
            s.lands("bloob")
            s.pg.wait_for_timeout(400)
            gone, here = s.shot(), s.run("() => !!E.closest('.skribl-post-stage')._lamp")
            s.press("skribl")
            s.press("bloob")
            s.pg.wait_for_timeout(300)
            z = [left, here, unlike(gone, s.shot())]
            s.close()
            check("...gone with it as it goes down, and with the whole screen where it is left on its way; and it ends on the paper in the page as it would have there", left == [False, 0] and not here and z[2] < 1.2, json.dumps(z))

    @part(5)
    def _():
        s = see(reduced_motion="reduce").page(A)
        s.run("() => L.load().then(() => L.seek(1e9))")
        s.pg.wait_for_timeout(300)
        was = s.shot()
        s.press()
        s.until("T._two.side() === 'bloob'")
        s.pg.wait_for_timeout(400)
        up = s.shot()
        z = [s.run("() => E.querySelectorAll('.skribl-lift').length"), ink(up) > 5, grey(dot(up, .5, .2)) > grey(dot(was, .5, .2)) + 4]
        s.press("skribl")
        s.pg.wait_for_timeout(400)
        z.append(unlike(was, s.shot()))
        s.close()
        check("where no motion is wanted nothing goes out: the light is on and the words are there, and the drawing again", z[0] == 0 and z[1] and z[2] and z[3] < .1, json.dumps(z))
        s = see().page(A)
        s.run("() => L.load().then(() => { L.seek(1e9); HOLD = true; })")      # (its frames held before it stirs: a moment after it is signed)
        s.until("!!E.querySelector('.skribl-lift')", timeout=6000)
        s.run("() => E.querySelectorAll('.skribl-inline-veil').forEach((e) => e.style.setProperty('visibility', 'hidden', 'important'))")
        start = on(s, 16).shot()
        ims = [on(s, 96).shot() for _k in range(15)]
        s.pg.evaluate("() => letGo()")
        s.until("!E.querySelector('.skribl-lift')")
        s.pg.wait_for_timeout(200)
        end = s.shot()
        s.pg.wait_for_timeout(300)
        over_ = [unlike(end, s.shot()), s.run("() => E.querySelectorAll('.skribl-lift').length")]
        s.close()
        mids, ends = [grey(dot(im, .5, .2)) - grey(dot(start, .5, .2)) for im in ims], [abs(grey(dot(im, .985, .03)) - grey(dot(start, .985, .03))) for im in ims]
        z = [round(max(mids), 1), round(max(ends), 1), round(mids[-1], 1), round(max(ink(im) for im in ims) - ink(start), 2), *over_]
        check("as it is signed the light is seen for a moment in the middle, and goes, with never a word of it", 1 < z[0] < 9 and z[1] < 2 and abs(z[2]) < 1.5 and z[3] < .5 and z[4] < .05 and z[5] == 0, json.dumps(z))

    @part(6)
    def _():
        s = see().link(a_sid)
        s.pg.wait_for_timeout(400)
        s.run("() => { const b_ = document.getElementById('playerPlayBtn'); if (b_.getAttribute('aria-label') === 'Pause') b_.click(); }")
        s.pg.wait_for_timeout(500)
        was = s.shot()
        s.press("bloob")
        s.pg.wait_for_timeout(300)
        up = s.shot()
        z = [round(grey(dot(up, .5, .2)) - grey(dot(was, .5, .2)), 1), ink(up) > 5]
        s.press("skribl")
        s.pg.wait_for_timeout(400)
        z.append(unlike(was, s.shot()))
        s.close()
        check("on the page a link opens too, there and back", z[0] > 3 and z[1] and z[2] < .3, json.dumps(z))
        # (What stands round the paper there takes its tone from what the paper says it is: on a dark one the light is a dark light.)
        _p, sid = post("The lamp on a dark page", {**pen.write(POEM, {"style": "script", "size": .058}, WIDE, NIGHT), "comes": "lamp"}, ground=NIGHT, lines=[line("#fff4d6", (.1, .9), (.5, .84), (.9, .9), size=8)])
        s = see().link(sid)
        s.pg.wait_for_timeout(400)
        s.run("() => { const b_ = document.getElementById('playerPlayBtn'); if (b_.getAttribute('aria-label') === 'Pause') b_.click(); }")
        s.pg.wait_for_timeout(500)
        plain = rgb(s.run("() => getComputedStyle(E).backgroundColor"))
        s.press("bloob")
        s.pg.wait_for_timeout(300)
        said, seen = rgb(s.run("() => getComputedStyle(E).backgroundColor")), dot(s.shot(), .5, .2)
        s.press("skribl")
        s.pg.wait_for_timeout(300)
        z = [plain, said, seen, rgb(s.run("() => getComputedStyle(E).backgroundColor"))]
        s.close()
        check("...and the paper there says what it is with the light behind it, a dark one a dark light", max(abs(p - q) for p, q in zip(said, seen)) < 30 and grey(said) < 120 and z[3] == plain, json.dumps(z))
        MORE = "\n".join(f"Line {n} of a long letter home." for n in range(1, 19))
        pid, _s = post("more", {**pen.write(MORE, {"style": "script", "size": .08}), "comes": "lamp"})
        s = see().page(pid).end()
        s.press("bloob")
        s.pg.wait_for_timeout(300)
        there = s.shot()
        s.press("skribl")
        held(s, 3180)
        dips = landing(s, there, 60)
        s.pg.wait_for_timeout(300)
        z = [max(dips), unlike(there, s.shot()), s.run("() => W.laid.tall > W.laid.page[1] + 1")]
        s.close()
        check("...of more words than their paper holds it writes those there are to see, and lands on them", z[2] and z[0] < 1.2 and z[1] < .1, json.dumps(z))
        s = see().page(A).end()
        s.press("bloob")
        s.run("() => { P.setRate(4); P.play(); }")
        s.until("P.state().elapsedMs > P.state().totalMs * .45")
        s.run("() => P.pause()")
        s.pg.wait_for_timeout(300)
        half = s.shot()
        s.press("skribl")
        s.pg.wait_for_timeout(200)
        held(s, 3180)
        dips = landing(s, half, 60)
        s.pg.wait_for_timeout(300)
        z = [max(dips), unlike(half, s.shot())]
        s.close()
        check("...and words held half way through being written are written as far as they had got", z[0] < 1.2 and z[1] < .1, json.dumps(z))

    @part(7)
    def _():
        payload = {k: v for k, v in drawing(HOUSE).items() if not k.startswith("thumb")}
        s = See(b, **PHONE)
        s.pg.goto(BASE + "/skribl-pad")
        s.pg.wait_for_function(waits.EDITOR_UP)
        s.pg.evaluate("(p) => { loadSkribl(p); }", {**payload, "bloob": {k: v for k, v in poem.items() if k not in ("as", "comes")}})
        s.pg.wait_for_function("() => (window.bloob || bloob).kept()")
        s.pg.locator("#postBtn").tap()
        s.pg.wait_for_function("() => { const n = document.getElementById('postName'); return n && !n.hidden && n.getBoundingClientRect().width > 0; }")
        s.pg.wait_for_function("() => [...document.querySelectorAll('#postComes .post-comes-pic')].every((e) => e.firstElementChild)")
        browsing.post_row(s.pg, "comes")
        s.pg.wait_for_timeout(500)
        t = s.pg.locator('#postComes [data-comes="lamp"]')
        t.scroll_into_view_if_needed()
        s.pg.wait_for_timeout(400)
        tile = Image.open(io.BytesIO(s.pg.locator('#postComes [data-comes="lamp"] .post-comes-pic').screenshot())).convert("RGB")
        other = Image.open(io.BytesIO(s.pg.locator('#postComes [data-comes="pen"] .post-comes-pic').screenshot())).convert("RGB")
        says, lit = t.text_content().strip(), [light(tile), light(other)]
        t.tap()
        s.pg.wait_for_function("() => !!document.querySelector('#postPreview .skribl-lift')")
        s.pg.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.querySelector('#postPreview .skribl-lift')", timeout=20000)
        s.pg.wait_for_timeout(300)
        z = [lit, says, s.pg.evaluate("() => (window.bloob || bloob).comes()"), s.pg.evaluate("() => document.querySelector('#postComes [data-hint]').textContent"), s.pg.evaluate("() => document.querySelector('#postChoice-comes .post-choice-says').textContent.trim()"),
             s.pg.evaluate("() => document.querySelectorAll('#postPreview .skribl-words-trace').length")]
        check("the Post sheet has a small picture of it, its light on; pressed, it is shown, and is what is kept, and its button says so in a word", lit[0] > lit[1] + 3 and z[1] == "Lamp" and z[2] == "lamp" and "behind the paper" in z[3] and z[4] == "Lamp" and z[5] == 1, json.dumps(z))
        s.pg.locator("#postSubmitBtn").tap()
        s.pg.wait_for_url("**/p/**", timeout=20000)
        pid = s.pg.url.split("/p/")[1].split("#")[0].split("?")[0]
        s.close()
        sid = OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (pid,)).fetchone()[0]
        got = (Asks(owner).c.get(f"/s/{sid}/bloob.json", base_url=BASE).get_json() or {}).get("comes")
        check("...and posted, that is how they come", got == "lamp", json.dumps(got))

    pen.close()
    b.close()

rows.end(8)
