#!/usr/bin/env python3
"""THE WIND, one of the ways a drawing's words can come once its maker's name is touched (lib/wind.js; skribl/bloobs.py COMES; the owner's yes of Dec 28).
What is any way's (kept and told, a file that does not come, words written out again, more of them than their paper holds) is verify_ways.py's, and what is
any name's verify_signed.py's.

  1. on a paper: it begins as the drawing that was there, to the pixel; it leans before it goes, its head further than its foot; everything goes with the wind
     and nothing against it; it settles on the words' own paper, and nothing flickers as it lands; and back again, leaning the other way.
  2. on any drawing: a photo comes off in strands, in its own colours, and is the words' paper; dark paper, a tall one; the name reads all the way.
  3. touched on the way, and again: it turns where it is; from the drawing, and from the words.
  4. in full screen it blows across the whole glass, with no seam at the paper's edge; and nothing of it is left behind.
  5. no motion wanted; and its ink's first stir: the drawing leans in a breath of it and stands again, and never a word.
  6. the page a link opens; what is asked of the screen's chip: nothing for lines alone; for a photo what it had is given back; and with none to ask the photo
     goes all the same. A dot the pen tapped goes with the rest.
  7. the Post sheet: a small picture of it, shown as it is pressed, kept, and posted.
  8. no page error.

WIND_ONLY=<n>[,<m>] runs those parts (calibration). WIND_ENGINE=webkit asks another engine.
"""
import io
import json
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]

from PIL import ImageChops  # noqa: E402

from namesite import (Asks, BASE, HOUSE, INK, Image, NIGHT, OWN, PHONE, POEM, Pen, RED, Rows, See, TALL, VIOLET, WIDE, at_scale, contrast, drawing, held, landing,  # noqa: E402
                      line, on as step, owner, photo, post, rgb, shade, sync_playwright, unlike, waits)
import browsing  # noqa: E402

rows = Rows("WIND", __file__)
part, check = rows.part, rows.check
mine = rows.engine == "chromium"      # (another engine is only told its scale: at_scale)
DESK = dict(viewport={"width": 900, "height": 620})
PILL = (.36, .34, .64, .66)      # (its Play, in the middle, which steps aside)
PAPER_RGB, NIGHT_RGB = (246, 242, 234), (23, 19, 31)
INKS = "() => { const e = T.querySelector('.edge path'); return [getComputedStyle(T).color, getComputedStyle(e).stroke]; }"
MS = 2600      # (how long it takes there)


def bare(s):
    """Nothing over its drawing but the name: its Play, which steps aside as a flight begins, is not the wind's."""
    s.run("() => E.querySelectorAll('.skribl-inline-veil').forEach((e) => e.style.setProperty('visibility', 'hidden', 'important'))")
    s.pg.wait_for_timeout(60)
    return s


def on(s, ms):
    """The flight `ms` on; and, for an engine that shows a chip's canvas a frame later than it is painted, the same moment painted once more."""
    step(s, ms)
    if not mine:
        for _ in range(2):
            s.pg.evaluate("() => frame(0)")
            s.pg.wait_for_timeout(60)
    return s


def begun(s):
    """A flight held at its first moment."""
    held(s, 0)
    s.pg.wait_for_timeout(120)
    return s


def ink(im, paper=PAPER_RGB, box=(0, 0, 1, 1), name=(.68, .8, 1, 1), by=60):
    """Every dot of a small copy of the picture that is not its paper, as shares of it: [(x, y, colour)...]; the name's corner is not asked about."""
    w = 240
    h = round(w * im.height / im.width)
    c = im.convert("RGB").resize((w, h), Image.LANCZOS).load()
    return [(x / w, y / h, c[x, y]) for x in range(round(box[0] * w) + 2, round(box[2] * w) - 2) for y in range(round(box[1] * h) + 2, round(box[3] * h) - 2)
            if not (name[0] <= x / w and name[1] <= y / h) and sum(abs(p - q) for p, q in zip(c[x, y], paper)) > by]


def flows(a, b_, most=9):
    """How far across what is in the air went between two pictures of one flight, in hundredths of the paper: the shift that lays the one's threads on the
    other's best, wave on wave, its two edges joined (what goes off the one side comes in on the other). None where there is hardly any."""
    n = 240
    p, q = ({(round(x * n), round(y * n)) for x, y, _c in ink(im)} for im in (a, b_))
    if min(len(p), len(q)) < 90:
        return None
    r = round(most * n / 100)
    fit = {d: sum(((x + d) % n, y) in q for x, y in p) for d in range(-r, r + 1)}
    return round(max(fit, key=lambda d: (fit[d], -abs(d))) * 100 / n, 1)


def stands(im, y, near, z):
    """Where the line that stands near `near` is at the height `y`, across, in the paper's own px: the middle of what is dark there."""
    c, w = im.convert("L"), im.width
    dark = [x for x in range(round((near - .06) * w), round((near + .06) * w)) if c.getpixel((x, round(y * im.height))) < 160]
    return sum(dark) / len(dark) / z if dark else None


def beside(was, im, by=.035):
    """How much ink there is anywhere but where the drawing's was, or near it: what a breath of wind may not bring."""
    had = {(round(x / by), round(y / by)) for x, y, _c in ink(was)}
    near_ = {(x + i, y + j) for x, y in had for i in (-1, 0, 1) for j in (-1, 0, 1)}
    return sum((round(x / by), round(y / by)) not in near_ for x, y, _c in ink(im))


def goes_on(sides, most=8):
    """How far along an edge what is on the far side of it has to be moved to go on from what is on the near one, in dots: none, where the two are one picture."""
    def cost(d):
        return sum(abs(p - q) for near_, far_ in sides for p, q in zip(near_[most:-most], far_[most + d:]))
    return min(range(-most, most + 1), key=lambda d: (cost(d), abs(d)))


def bareness(im):
    """What share of a picture is as light as the words' paper."""
    h = round(120 * im.height / im.width)
    return round(sum(im.convert("L").resize((120, h)).histogram()[208:]) / (120 * h), 3)


WORDS_BOX = "() => { const c = W.box.getBoundingClientRect(), p = W.view.firstElementChild.getBoundingClientRect(), L = W.laid, k = p.width / L.page[0]; let l = 1e9, t = 1e9, r = 0, b = 0; L.strokes.forEach((q) => q.pts.forEach((p_) => { l = Math.min(l, p_.x); t = Math.min(t, p_.y); r = Math.max(r, p_.x); b = Math.max(b, p_.y); })); return [(l * k + p.left - c.left) / c.width - .03, (t * k + p.top - c.top) / c.height - .04, (r * k + p.left - c.left) / c.width + .03, (b * k + p.top - c.top) / c.height + .04]; }"
CHIP = "window.CHIPS = []; HTMLCanvasElement.prototype.getContext = ((G) => function (k, ...a) { if (!String(k).startsWith('webgl')) return G.call(this, k, ...a); const c = %s; if (c) CHIPS.push(c); return c; })(HTMLCanvasElement.prototype.getContext);"

with sync_playwright() as pw:
    b = getattr(pw, rows.engine).launch()
    pen = Pen(b)
    poem = pen.write(POEM, {"style": "script", "size": .058})
    blown = {**poem, "comes": "wind"}
    LONG = lambda: {**pen.write("You can let go\nof almost\nanything.", {"style": "skribl", "size": .085}, TALL), "comes": "wind"}      # noqa: E731 -- (written on the paper it is on)
    A, a_sid = post("The wind.", blown)

    @part(1)
    def _():
        first, back_ = {}, {}
        for scale in (2, 3, 1.25):
            fine, own = at_scale(pw, scale, rows.engine)
            s = See(fine, **own).page(A).end()
            s.pg.wait_for_timeout(300)
            was = s.shot()
            held(s, 0)
            start = s.shot()
            first[str(scale)] = [unlike(was, start, leave=PILL), shade(was, start, leave=PILL)]
            s.pg.evaluate("() => letGo()")
            s.lands("bloob")
            s.press("skribl")
            s.pg.wait_for_timeout(300)
            back_[str(scale)] = unlike(was, s.shot())
            s.close()
            fine.close()
        check("it begins as the drawing that was there, and goes back to it, to the pixel", all(v[0] < (.1 if mine else .5) and v[1] < (.4 if mine else .7) for v in first.values()) and max(back_.values()) < .05, json.dumps([first, back_]))
        fine, own = at_scale(pw, 2, rows.engine)
        s = See(fine, **own).page(A).end()
        s.pg.wait_for_timeout(300)
        was = begun(bare(s)).shot()
        z = was.width / s.run("() => E.clientWidth")
        HEAD, FOOT = (.4, .4), (.74, .3)      # (how far down, and where across: the slope of the house's roof, and the foot of its wall)
        lean = lambda im: [round(stands(im, y, x, z) - stands(was, y, x, z), 1) if stands(im, y, x, z) and stands(was, y, x, z) else None for y, x in (HEAD, FOOT)]  # noqa: E731
        gust = []
        for _k in range(8):
            on(s, 32)
            gust.append(lean(s.shot()))
        most = gust[-1]
        check("...it leans as the gust gets to it, before it goes: over to the right, its head further than its foot", None not in most and 3.5 < most[0] < 10 and 1 < most[1] < most[0] - .5 and all(g[0] is not None and g[0] >= -.4 for g in gust), json.dumps(gust))
        ims = [on(s, 32).shot() for _k in range(58)]      # (from a tenth of its way to eight tenths of it)
        goes = [flows(x, y) for x, y in zip(ims[12:46], ims[13:47])]
        told = [g for g in goes if g is not None]
        check("...all that is in the air goes with the wind, to the right, and nothing against it", len(told) > 24 and min(told) >= 0 and sum(g > .3 for g in told) > 20 and 1.5 < max(told) < 6, json.dumps(goes))
        mid = ims[len(ims) // 2]
        sides = [len(ink(mid, box=q)) for q in ((0, 0, .3, 1), (.7, 0, 1, 1))]
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.pg.wait_for_timeout(300)
        there = s.shot()
        check("...half way it is neither the drawing nor its words, and it is on both sides of the paper: gone off the one, coming in on the other", min(sides) > 25 and unlike(was, mid, leave=PILL) > 1.5 and unlike(there, mid) > 1.5, json.dumps([sides, unlike(was, mid, leave=PILL), unlike(there, mid)]))
        box = s.run(WORDS_BOX)
        off = [d for d in ink(there) if not (box[0] <= d[0] <= box[2] and box[1] <= d[1] <= box[3])]
        clean = [len(off), s.run("() => E.querySelectorAll('.skribl-words-trace, .skribl-lift').length"), bareness(there)]
        check("...it settles on the words' own paper, with nothing else on it", clean[0] == 0 and clean[1] == 0 and clean[2] > .9, json.dumps([clean, box]))
        s.press("skribl")
        held(s, 0)
        end = on(s, MS - 60).shot()
        dips = [unlike(there, end, 36)] + landing(s, there, 36)
        check("...nothing on it goes out, or lights up, as it lands, and the air is still by then", dips[0] < (.7 if mine else 1.8) and max(dips[1:]) < (.3 if mine else 1.4) and shade(there, end) < (.7 if mine else 1.4), json.dumps([dips, shade(there, end)]))
        # And back: the wind has turned.
        s.pg.evaluate("() => { HOLD = true; }")
        s.press()
        s.until("!!E.querySelector('.skribl-lift')")
        on(s, 640)
        back = [on(s, 32).shot() for _k in range(24)]
        goes = [g for g in (flows(x, y) for x, y in zip(back, back[1:])) if g is not None]
        on(s, 780)
        ends = [lean(on(s, 32).shot()) for _k in range(8)]
        ends = [e for e in ends if None not in e]
        s.pg.evaluate("() => letGo()")
        s.lands("skribl")
        check("...touched again the wind has turned: it all goes to the left, and the drawing leans that way as it comes to rest", len(goes) > 14 and max(goes) <= 0 and sum(g < -.3 for g in goes) > 11 and min(goes) < -1.5 and min([e[0] for e in ends] or [0]) < -2 and max([e[0] for e in ends] or [9]) < .8, json.dumps([goes, ends]))
        ms = []
        for to in ("bloob", "skribl"):
            t = s.pg.evaluate("() => performance.now()")
            s.press(to)
            ms.append(round(s.pg.evaluate("() => performance.now()") - t))
        s.close()
        fine.close()
        check("...in under three seconds, there and back", all(2300 < m < 3600 for m in ms), json.dumps(ms))

    @part(2)
    def _():
        reads, grew, colours, wears = {}, {}, None, []
        for name, kw in (("paper", {}), ("a photo", dict(photo=photo((150, 92, 52)))), ("dark paper", dict(ground=NIGHT, lines=[line("#fff4d6", (.1, .3), (.9, .3)), line("#8f7bff", (.2, .5), (.5, .4), (.8, .5))])), ("a tall one", dict(size=TALL))):
            words = LONG() if "size" in kw else {**pen.write(POEM, {"style": "script", "size": .058}, WIDE, NIGHT), "comes": "wind"} if "ground" in kw else blown
            pid, _s = post("The wind on " + name, words, **kw)
            s = See(b, **PHONE).page(pid).end()
            s.pg.wait_for_timeout(300)
            begun(s)
            was = s.shot()
            least, all_ = 99, [bareness(was)]
            if name == "a photo":
                wears.append(s.run(INKS))
            for _k in range(17):
                on(s, 160)
                s.pg.wait_for_timeout(210)      # (its ink has turned)
                if not s.run("() => !!E.querySelector('.skribl-lift')"):
                    break
                im, (own, hair) = s.shot(), s.run(INKS)
                least = min(least, contrast(rgb(own), rgb(hair)))
                if name == "a photo" and _k in (1, 3, 11):      # (an eighth of its way, and a quarter: the photo is under it still; and well past the middle, with only paper there)
                    wears.append([own, hair])
                all_.append(bareness(im))
                if name == "a photo" and _k == 6:      # (a little over two fifths of its way: the last of it, and its threads)
                    dots = [c for _x, _y, c in ink(im, by=40)]
                    colours = [len(dots), sum(c[0] > c[2] + 18 for c in dots)]
            s.pg.evaluate("() => letGo()")
            s.lands("bloob")
            reads[name], grew[name] = round(least, 1), all_
            s.close()
        check("the name reads all the way, 4.5 to 1 or more against the hair of ground round it", min(reads.values()) >= 4.5, json.dumps(reads))
        check("...in the ink it has on the photo while the photo is under it, and in the paper's once it has gone", len(wears) == 4 and wears[0] == wears[1] == wears[2] != wears[3], json.dumps(wears))
        p = grew["a photo"]
        check("...a photo is a photo until it lets go, and then it comes off in strands, never less of its paper to be seen than a moment before, and no part of it at once", p[0] < .03 and p[1] < .08 and p[-1] > .9 and all(y >= x - .03 for x, y in zip(p, p[1:])) and max(y - x for x, y in zip(p, p[1:])) < .5, json.dumps(p))
        ACROSS = [(.25 + .5 * k / 40, .3) for k in range(41)]
        G_, _g = post("A line on a photo.", blown, photo=photo((150, 92, 52)), lines=[line("#fff4e3", (.2, .3), (.8, .3), size=16)])
        s = bare(See(b, **PHONE).page(G_).end())
        s.pg.wait_for_timeout(300)
        begun(s)
        groove = []
        for _k in range(6):      # (as it lets go, and before the strands it lay on do)
            im = on(s, 64).shot()
            groove.append(sum(all(abs(p - q) < 12 for p, q in zip(im.getpixel((round(x * im.width), round(y * im.height) + 9)), PAPER_RGB)) for x, y in ACROSS))
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.close()
        check("...a line that lifts off a photo leaves the photo there, and no groove of paper", max(groove[:4]) <= 2, json.dumps(groove))
        odd = {**pen.write("Привет, Ольга.\nThe umbrella waits.", {"style": "script", "size": .058}), "comes": "wind"}
        O_, _o = post("In other letters.", odd)
        s = See(b, **PHONE).page(O_).end()
        s.pg.wait_for_timeout(300)
        s.press("bloob")
        s.pg.wait_for_timeout(300)
        there = s.shot()
        s.press("skribl")
        held(s, 0)
        on(s, MS - 40)
        almost, dips = s.shot(), landing(s, there, 60)
        s.close()
        # (Its first line, which is in them, asked alone: the other flies, and is on its way still.)
        ys = sorted({y for _x, y, _c in ink(there, by=150)})
        foot = next((y for y, z in zip(ys, ys[1:]) if z - y > .03), 1)
        have = [sum(y <= foot for _x, y, _c in ink(im, by=150)) for im in (there, almost)]
        check("...and letters no hand here has, which have no line to fly, are there as it lands and not a moment after", have[0] > 60 and have[1] > .6 * have[0] and max(dips) < 1.2, json.dumps([have, dips]))
        check("...what is in the air is in the photo's own colours", colours is not None and colours[0] > 200 and colours[1] > .8 * colours[0], json.dumps(colours))

    @part(3)
    def _():
        s = bare(See(b, **PHONE).page(A).end())
        s.pg.wait_for_timeout(200)
        was = s.shot()
        begun(s)
        on(s, 1200)
        way = []
        for _k in range(3):
            x = s.shot()
            way.append(flows(x, on(s, 48).shot()))
            s.press()
            on(s, 48)
        n = s.run("() => LIFTS.length")
        s.pg.evaluate("() => letGo()")
        s.lands("skribl")
        s.pg.wait_for_timeout(300)
        z = [way, unlike(was, s.shot()), n == s.run("() => LIFTS.length")]
        check("touched on the way it turns where it is, and again, one flight all along; and it ends as the drawing it was", None not in way and way[0] > 0 > way[1] and way[2] > 0 and z[1] < .15 and z[2], json.dumps(z))
        s.press("bloob")
        s.pg.wait_for_timeout(300)
        was = s.shot()
        held(s, 900)
        s.press()
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.pg.wait_for_timeout(300)
        z = [unlike(was, s.shot()), s.run("() => E.querySelectorAll('.skribl-lift').length")]
        s.close()
        check("...and from the words, they are the words again as they were", z[0] < .15 and z[1] == 0, json.dumps(z))

    @part(4)
    def _():
        SEAM = """() => { const st = E.closest('.skribl-post-stage'), a = st.getBoundingClientRect(), b = E.getBoundingClientRect(); return { a: [a.left, a.top, a.width, a.height], b: [b.left, b.top, b.width, b.height], air: !!st._sky, all: [...st.querySelectorAll('canvas')].filter((c) => c.parentElement === st).length }; }"""
        for name, kw, size in (("a phone, a wide one", PHONE, None), ("a desk, a tall one", DESK, TALL)):
            pid = A if size is None else post("The wind, tall.", LONG(), size=size)[0]
            s = See(b, **kw).page(pid).end()
            browsing.full_ready(s.pg)
            s.pg.locator(".post-page [aria-label*='ull screen']").first.click()
            s.until("E.classList.contains('is-immersive')")
            s.run("() => { const st = E.closest('.skribl-post-stage'); st.classList.add('chrome-asleep'); [...st.children].forEach((e) => { if (e !== E && !e.contains(E) && !e.contains(T) && e !== T) e.style.setProperty('visibility', 'hidden', 'important'); }); }")
            bare(s).pg.wait_for_timeout(500)
            shoot = lambda: Image.open(io.BytesIO(s.pg.screenshot())).convert("RGB")  # noqa: B023, E731
            begun(s)
            gaps, beyond, sides_ = [], [], []
            for _k in range(20):
                on(s, 110)
                z = s.run(SEAM)
                if not s.run("() => !!E.querySelector('.skribl-lift')"):
                    break
                im = shoot()
                k = im.width / z["a"][2]
                l_, t, w, h = z["b"]
                at = lambda x, y: im.getpixel((min(im.width - 1, max(0, round((x - z["a"][0]) * k))), min(im.height - 1, max(0, round((y - z["a"][1]) * k)))))  # noqa: B023, E731
                far = lambda p, q: max(abs(i - j) for i, j in zip(p, q))  # noqa: E731
                if size is None:      # (a thread that goes over the paper's head is there on both sides of it: a strip each side of the edge, a dot at a time)
                    pairs = [(at(x, t - 1.5), at(x, t + 1.5)) for x in range(4, round(w) - 4, 3)]
                    beyond.append(sum(far(at(x, y), PAPER_RGB) > 60 for x in range(4, round(w) - 4, 4) for y in range(round(t) - 60, round(t) - 2, 4)))
                else:
                    pairs = [(at(x - 1.5, y), at(x + 1.5, y)) for x in (l_, l_ + w) for y in range(round(t) + 6, round(t + h) - 6, 3)]
                    sides_ += [[[sum(at(x + d, y)) for y in range(round(t) + 6, round(t + h) - 6)] for d in ds] for x, ds in ((l_, (1.5, -1.5)), (l_ + w, (-1.5, 1.5)))]
                    beyond.append(sum(far(at(x, y), PAPER_RGB) > 60 for x in (*range(6, round(l_) - 4, 6), *range(round(l_ + w) + 6, round(z["a"][2]) - 6, 6)) for y in range(round(t) + 6, round(t + h) - 6, 3)))
                gaps.append(sum(far(p, q) > 90 for p, q in pairs) / len(pairs))
            s.pg.evaluate("() => letGo()")
            s.lands("bloob")
            s.pg.wait_for_timeout(300)
            left = s.run(SEAM)
            off = goes_on(sides_) if sides_ else 0
            check(f"in full screen it blows across the whole glass, with no seam at the paper ({name}), and nothing of it is left", max(gaps) < .09 and (size is None or max(beyond) > 60 and abs(off) <= 1) and not left["air"] and left["all"] == 0, json.dumps([off, [round(g, 3) for g in gaps], beyond, left["air"], left["all"]]))
            held(s, 900)
            s.run("() => E.dispatchEvent(new CustomEvent('skribl:leavefull', { bubbles: true }))")
            s.until("!E.classList.contains('is-immersive')")
            s.pg.evaluate("() => letGo()")
            s.lands("skribl")
            s.pg.wait_for_timeout(400)
            z = s.pg.evaluate("() => [...document.querySelectorAll('canvas')].filter((c) => c.parentElement && c.parentElement._sky === c).length")
            s.close()
            check("...left on its way, it ends on the paper alone", z == 0, json.dumps(z))

    @part(5)
    def _():
        s = See(b, reduced_motion="reduce", **PHONE).page(A)
        s.run("() => L.load().then(() => L.seek(1e9))")
        s.pg.wait_for_timeout(300)
        was = s.shot()
        s.run("() => { window.FLEW = 0; new MutationObserver((l) => l.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('skribl-lift')) FLEW++; }))).observe(E, { childList: true, subtree: true }); }")
        s.press()
        s.until("T._two.side() === 'bloob'")
        s.pg.wait_for_timeout(400)
        z = [s.run("() => E.querySelectorAll('.skribl-words-trace').length + FLEW"), bareness(s.shot())]
        s.press("skribl")
        s.pg.wait_for_timeout(400)
        z.append(unlike(was, s.shot()))
        s.close()
        check("where no motion is wanted there is no wind: the words are there on a clean paper, and the drawing again", z[0] == 0 and z[1] > .9 and z[2] < .1, json.dumps(z))
        fine, own = at_scale(pw, 2, rows.engine)
        s = bare(See(fine, **own).page(A))
        s.run("() => L.load().then(() => { L.seek(1e9); HOLD = true; })")      # (its frames held before it stirs: a moment after it is signed)
        s.until("!!E.querySelector('.skribl-lift')", timeout=6000)
        start = on(s, 16).shot()
        z = start.width / s.run("() => E.clientWidth")
        lean = lambda im: [round(stands(im, y, x, z) - stands(start, y, x, z), 1) if stands(im, y, x, z) else None for y, x in ((.4, .4), (.74, .3), (.42, .85))]  # noqa: E731
        moved, strange = [], 0
        for _k in range(11):
            im = on(s, 128).shot()
            moved.append(lean(im))
            strange = max(strange, beside(start, im))
        s.pg.evaluate("() => letGo()")
        s.until("!E.querySelector('.skribl-lift')")
        s.pg.wait_for_timeout(200)
        z = [moved, strange, unlike(start, s.shot(), leave=PILL), s.run("() => E.querySelectorAll('.skribl-lift').length")]
        s.close()
        fine.close()
        heads = [m[0] for m in moved if m[0] is not None]
        check("as it is signed a breath of wind goes over it, once: all of it leans, and stands again as it stood, and there is no word of it", len(heads) > 8 and 2.5 < max(heads) < 10 and max(m[2] or 0 for m in moved) > 1 and abs(heads[-1]) < .6 and strange == 0 and z[2] < .1 and z[3] == 0, json.dumps(z))

    @part(6)
    def _():
        s = See(b, **PHONE).link(a_sid)
        s.pg.wait_for_timeout(400)
        s.run("() => { const b_ = document.getElementById('playerPlayBtn'); if (b_.getAttribute('aria-label') === 'Pause') b_.click(); }")
        s.pg.wait_for_timeout(500)
        was = s.shot()
        held(s, 1200)
        x = s.shot()
        z = [flows(x, on(s, 48).shot()), unlike(was, x)]
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.pg.wait_for_timeout(400)
        z.append(bareness(s.shot()))
        s.press("skribl")
        s.pg.wait_for_timeout(400)
        z.append(unlike(was, s.shot()))
        s.close()
        check("on the page a link opens too, there and back", (z[0] or 0) > 0 and z[1] > 1.5 and z[2] > .88 and z[3] < .3, json.dumps(z))
        P_, _p = post("On a table.", blown, photo=photo((150, 92, 52)), lines=[line("#fff4e3", (.2, .3), (.5, .2), (.8, .34))])
        dot = lambda x, y: (RED, 34, [(x, y), (x + .003, y)], {})  # noqa: E731
        D_, _d = post("Two eyes.", blown, lines=[*HOUSE, dot(.2, .16), dot(.8, .16)])
        red = lambda im: sum(c[0] > 180 and c[1] < 60 for _x, _y, c in ink(im))  # noqa: E731
        got = {}
        for name, pid, how in (("lines", A, "G.call(this, k, ...a)"), ("a photo", P_, "G.call(this, k, ...a)"), ("a photo, no chip", P_, "null"), ("two dots", D_, "G.call(this, k, ...a)"), ("two dots, no chip", D_, "null")):
            s = bare(See(b, before=lambda q: q.ctx.add_init_script(CHIP % how), **PHONE).page(pid).end())  # noqa: B023
            s.pg.wait_for_timeout(300)
            rest = s.shot()
            start = begun(s).shot()
            half, late = on(s, 720).shot(), on(s, 720).shot()
            s.pg.evaluate("() => letGo()")
            s.lands("bloob")
            s.pg.wait_for_timeout(250)
            words = s.shot()
            s.press("skribl")
            s.pg.wait_for_timeout(400)
            got[name] = [s.pg.evaluate("() => [CHIPS.length, CHIPS.filter((c) => !c.isContextLost()).length]"), [bareness(x) for x in (start, half, late, words)], unlike(rest, s.shot()), [red(x) for x in (start, half, late, words)]]
            s.close()
        check("a drawing of lines alone asks nothing of the screen's chip; a photo does, and gives back what it had each time (a page may have a few at once, and no more)", got["lines"][0] == [0, 0] and got["a photo"][0][0] >= 2 and got["a photo"][0][1] == 0, json.dumps({k: v[0] for k, v in got.items()}))
        c, n = got["a photo"], got["a photo, no chip"]
        check("...and with no chip to ask, the photo goes all the same, and its words come, and it is there again after them", all(v[1][0] < .05 and v[1][1] < v[1][2] and v[1][2] > .7 and v[1][3] > .9 and v[2] < .3 for v in (c, n)), json.dumps([c, n]))
        check("a dot the pen tapped is no line to fly: it goes with what is left of the picture, and is there again at the end", all(v[3][0] > 60 and v[3][2] == v[3][3] == 0 and v[2] < .1 for v in (got["two dots"], got["two dots, no chip"])), json.dumps([got["two dots"], got["two dots, no chip"]]))

    @part(7)
    def _():
        payload = {k: v for k, v in drawing(HOUSE).items() if not k.startswith("thumb")}

        def sheet(words, **kw):
            s = See(b, **kw)
            s.pg.goto(BASE + "/skribl-pad")
            s.pg.wait_for_function(waits.EDITOR_UP)
            s.pg.evaluate("(p) => { loadSkribl(p); }", {**payload, "bloob": {k: v for k, v in words.items() if k != "as"}})
            s.pg.wait_for_function("() => (window.bloob || bloob).kept()")
            s.pg.locator("#postBtn").click()
            s.pg.wait_for_function("() => [...document.querySelectorAll('#postComes .post-comes-pic')].every((e) => e.firstElementChild)")
            browsing.post_row(s.pg, "comes")
            s.pg.wait_for_timeout(500)
            return s
        s = sheet(poem, **PHONE)
        pic = lambda sel: Image.open(io.BytesIO(s.pg.locator(sel).screenshot())).convert("RGB")  # noqa: E731
        s.pg.locator('#postComes [data-comes="wind"]').scroll_into_view_if_needed()
        s.pg.wait_for_timeout(300)
        tile = ink(pic('#postComes [data-comes="wind"] .post-comes-pic'), name=(2, 2, 2, 2))
        tall = {round(y, 1) for _x, y, _c in tile}
        far_ = unlike(pic("#postPreview").resize((180, 135)), pic('#postComes [data-comes="wind"] .post-comes-pic').resize((180, 135)))
        no_mouse = s.pg.evaluate("() => [...document.querySelectorAll('.post-comes-go')].map((e) => e.getClientRects().length)")
        s.pg.locator('#postComes [data-comes="wind"]').tap()
        s.pg.wait_for_function("() => !!document.querySelector('#postPreview .skribl-lift')")
        s.pg.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.querySelector('#postPreview .skribl-lift')", timeout=15000)
        s.pg.wait_for_timeout(300)
        z = [len(tile), len(tall), far_, s.pg.evaluate("() => (window.bloob || bloob).comes()"), s.pg.evaluate("() => document.querySelector('#postComes [data-hint]').textContent"), bareness(pic("#postPreview")), s.pg.evaluate("() => document.querySelector('#postChoice-comes .post-choice-says').textContent")]
        check("the Post sheet has a small picture of it; pressed, it is shown, and is what is kept, and its button says so", 200 < z[0] < 4000 and z[1] >= 4 and z[2] > 3 and z[3] == "wind" and "wind takes" in z[4] and z[5] > .85 and z[6] == "Wind", json.dumps(z))
        s.pg.locator("#postSubmitBtn").tap()
        s.pg.wait_for_url("**/p/**", timeout=20000)
        pid = s.pg.url.split("/p/")[1].split("#")[0].split("?")[0]
        s.close()
        sid = OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (pid,)).fetchone()[0]
        got = (Asks(owner).c.get(f"/s/{sid}/bloob.json", base_url=BASE).get_json() or {}).get("comes")
        check("...and posted, that is how they come", got == "wind", json.dumps(got))
        # A MOUSE HAS NO FINGER TO SLIDE THE ROW WITH, and on a computer there are more of them than it holds.
        s = sheet(poem, viewport={"width": 1504, "height": 744})
        SEEN = """() => { const r = document.querySelector('.post-comes-row'), a = r.getBoundingClientRect(), up = [...document.querySelectorAll('.post-comes-go')].map((e) => { const q = e.getClientRects()[0]; if (!q) return 0; const x = q.left + q.width / 2, y = q.top + q.height / 2; return e.contains(document.elementFromPoint(x, y)) && Math.min(q.width, q.height) >= 32 ? 1 : -1; });
          return [up, [...r.children].map((e) => { const q = e.getBoundingClientRect(); return +(Math.max(0, Math.min(q.right, a.right) - Math.max(q.left, a.left)) / q.width).toFixed(2); })]; }"""
        rest = s.pg.evaluate(SEEN)
        s.pg.locator('.post-comes-go[data-go="1"]').click()
        s.pg.wait_for_timeout(700)
        on_ = s.pg.evaluate(SEEN)
        s.pg.locator('.post-comes-go[data-go="-1"]').click()
        s.pg.wait_for_timeout(700)
        off = s.pg.evaluate(SEEN)
        r = s.pg.locator(".post-comes-row").bounding_box()
        s.pg.mouse.move(r["x"] + 120, r["y"] + 40)
        s.pg.mouse.wheel(0, 160)
        s.pg.wait_for_timeout(250)
        wheel = s.pg.evaluate(SEEN)
        s.pg.mouse.wheel(0, -300)
        s.pg.wait_for_timeout(250)
        away = s.pg.evaluate(SEEN)
        s.pg.locator('#postComes [data-comes="ink"]').focus()
        for _k in range(4):
            s.pg.keyboard.press("Tab")
        for _k in range(50):      # (glided to, which another engine takes longer over)
            if s.pg.evaluate(SEEN)[1][4] == 1:
                break
            s.pg.wait_for_timeout(60)
        keys = [s.pg.evaluate("() => document.activeElement.dataset.comes"), s.pg.evaluate(SEEN)[1][4]]
        saw = s.pg.evaluate("() => [document.activeElement.matches(':focus-visible'), document.querySelector('.post-comes-row').scrollLeft]") + [_k * 60]
        s.close()
        check("...a mouse has an arrow at whichever end of the row there is more, and its wheel: there and back; a finger, which slides it, has none", no_mouse == [0, 0] and rest[0] == [0, 1] and rest[1][0] == 1 and rest[1][-1] < .9 and on_[0] == [1, 0] and on_[1][-1] == 1 and off[0] == [0, 1] and off[1][0] == 1 and wheel[0] == [1, 0] and wheel[1][-1] == 1 and away[0] == [0, 1], json.dumps([no_mouse, rest, on_, off, wheel, away]))
        check("...and by the keys the row goes with whichever picture they are on, and stops at no arrow", keys == ["wind", 1], json.dumps(keys + saw))

    pen.close()
    b.close()

rows.end(8)
