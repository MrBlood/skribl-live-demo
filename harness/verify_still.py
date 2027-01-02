#!/usr/bin/env python3
"""STILL WATER, one of the ways a drawing's words can come once its maker's name is touched (lib/still.js; skribl/bloobs.py COMES; the owner's yes of Dec 28).
What is any way's (kept and told, a file that does not come, words written out again, more of them than their paper holds) is verify_ways.py's, and what is
any name's verify_signed.py's.

  1. on a paper: it begins as the drawing that was there, to the pixel; rings go out from the name, never back and never a jump; the drawing sways under them
     and nowhere else; the ink is as black under the water as on paper; it calms on the words' own paper, and nothing flickers as it lands; and back again.
  2. on any drawing: a photo, dark paper, a tall one: what is outside the rings is as it was; no grey on dark paper; the name reads all the way.
  3. touched on the way, the rings go back into the name: from the drawing, and from the words.
  4. in full screen the rings go on round the paper, with no seam at its edge; and nothing of them is left behind.
  5. no motion wanted; and its ink's first stir: one drop's rings, and never a word.
  6. the page a link opens; and a browser with no chip to ask, where nothing sways and all the rest is there. What it had of the chip is given back.
  7. the Post sheet: a small picture of it, in sight in its row, shown as it is pressed, kept, and posted.
  8. no page error.

STILL_ONLY=<n>[,<m>] runs those parts (calibration). STILL_ENGINE=webkit asks another engine.
"""
import io
import json
import math
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]

from PIL import ImageChops  # noqa: E402

from namesite import (Asks, BASE, HOUSE, Image, NIGHT, OWN, PHONE, POEM, Pen, Rows, See, TALL, WIDE, at_scale, contrast, drawing, held, landing, light, line,  # noqa: E402
                      on as step, owner, photo, post, rgb, shade, sync_playwright, unlike, waits)
import browsing  # noqa: E402

rows = Rows("STILL", __file__)
part, check = rows.part, rows.check
mine = rows.engine == "chromium"      # (another engine is only told its scale: at_scale)
DESK = dict(viewport={"width": 900, "height": 620})
NAME, PILL = (.7, .8, 1, 1), (.36, .34, .64, .66)      # (its Play, in the middle, which steps aside)
AT = "() => { const n = T.querySelector('svg').getBoundingClientRect(), f = E.getBoundingClientRect(); return [(n.left + n.width / 2 - f.left) / f.width, (n.top + n.height / 2 - f.top) / f.height]; }"
INKS = "() => { const e = T.querySelector('.edge path'); return [getComputedStyle(T).color, getComputedStyle(e).stroke]; }"


def reach(was, im, at, by=5):
    """How far out from the name `at` there is water, 1 the furthest corner: what has changed from what it `was`, its Play gone (bare), and is violet, a line or a tint."""
    w = 120
    h = round(w * was.height / was.width)
    d, c = ImageChops.difference(was.resize((w, h)), im.resize((w, h))).convert("L").load(), im.convert("RGB").resize((w, h)).load()
    cx, cy = at[0] * w, at[1] * h
    far = math.hypot(max(cx, w - cx), max(cy, h - cy))
    return round(max([math.hypot(x + .5 - cx, y + .5 - cy) for x in range(w) for y in range(h) if d[x, y] > by and c[x, y][2] - c[x, y][1] > 7] or [0]) / far, 3)


def bare(s):
    """Nothing over its drawing but the name: its Play, which steps aside as a flight begins, is not the water's."""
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
    """A flight held at its first moment, its own picture up: a few frames on, where there is nothing to see of the water yet. (Another engine puts it up later than
    it is asked for, and what was there before it is a hair other.)"""
    held(s, 0)
    s.pg.wait_for_timeout(120)
    return on(s, 80)


def pale(im):
    """What share of a picture is as light as the words' paper."""
    return round(sum(im.convert("L").resize((120, round(120 * im.height / im.width))).histogram()[208:]) / (120 * round(120 * im.height / im.width)), 3)


def ground(im, x):
    """How far down the picture the house's ground is, in the column at `x`: the middle of what is dark there, in its own px; None where there is none, or a ring lies over it."""
    c = im.convert("L")
    dark = [y for y in range(round(.7 * im.height), round(.86 * im.height)) if c.getpixel((round(x * im.width), y)) < 70]
    return sum(dark) / len(dark) if len(dark) >= im.width * .0045 else None


def black(im, box):
    """How dark the darkest of the ink is in a box of the picture: one point in a hundred of it is darker."""
    q = sorted(im.convert("L").crop([round(v * (im.width if k % 2 == 0 else im.height)) for k, v in enumerate(box)]).getdata())
    return q[len(q) // 100]


def rim(im, at, from_):
    """Where the words' paper ends and the photo goes on, along the name's own row to the left of `from_`: how violet it is between the two, at its most;
    None where there is no such place yet, or it is off the picture."""
    c, y = im.convert("RGB"), round(at[1] * im.height)
    row = [c.getpixel((x, y)) for x in range(round(from_ * im.width) - 6, 2, -1)]
    lit = 0
    for k, q in enumerate(row):
        if min(q) > 196:
            lit += 1
        else:
            to = next((j for j in range(k, min(len(row), k + 40)) if row[j][2] < 150), None) if lit >= 24 else None      # (a dozen px of paper: more than the light beside a ring)
            if to is not None:
                return max(b_ - g for _r, g, b_ in row[k - 2:to + 1])
            lit = 0
    return None


def flat(im, col, leave):
    """How much of a picture is anything but its bare ground, in a hundredth of it, but for what is in the boxes `leave` (shares of it)."""
    c, n, far = im.convert("RGB").resize((160, round(160 * im.height / im.width))), 0, 0
    for y in range(2, c.height - 2):
        for x in range(2, c.width - 2):
            if any(l_ <= x / c.width <= r and t <= y / c.height <= b_ for l_, t, r, b_ in leave):
                continue
            n += 1
            far += max(abs(p - q) for p, q in zip(c.getpixel((x, y)), col)) > 14
    return round(100 * far / n, 2)


with sync_playwright() as pw:
    b = getattr(pw, rows.engine).launch()
    pen = Pen(b)
    poem = pen.write(POEM, {"style": "script", "size": .058})
    calm = {**poem, "comes": "still"}
    LONG = lambda: {**pen.write("You can let go\nof almost\nanything.", {"style": "skribl", "size": .085}, TALL), "comes": "still"}      # noqa: E731 -- (written on the paper it is on)
    A, a_sid = post("Still water.", calm)

    @part(1)
    def _():
        first, back_ = {}, {}
        for scale in (2, 3, 1.25):
            fine, own = at_scale(pw, scale, rows.engine)
            s = See(fine, **own).page(A).end()
            s.pg.wait_for_timeout(300)
            was = s.shot()
            held(s, 0)
            start = s.shot()      # (the drawing's own picture over a canvas that is black until it has been shown: lib/still.js begin)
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
        at = bare(s).run(AT)
        was = begun(s).shot()
        z = was.width / s.run("() => E.clientWidth")
        ims = [on(s, 128).shot() for _ in range(20)]
        far = [reach(was, im, at) for im in ims]
        steps = [y - x for x, y in zip(far, far[1:next((k for k, v in enumerate(far) if v > .97), 0) + 1])]      # (from there on it calms, and there is less and less of it)
        check("...rings go out from the name to the paper's furthest corner, never back and never a jump", far[0] < .3 and max(far) > .97 and min(steps) >= -.02 and max(steps) < .2 and 5 <= len(steps) <= 15, json.dumps(far))
        # The house's ground, where there is no ring yet and where they have been: its own place in the first, and out of it in the second.
        rest = {x: ground(was, x) for x in (.12, .8, .9)}
        moved = {x: [round(abs(g - rest[x]) / z, 1) for g in (ground(im, x) for im in ims[:5]) if g is not None and rest[x] is not None] for x in rest}
        check("...the drawing sways as they pass under it, and nowhere else", max(moved[.12]) < .4 and 1.2 < max(moved[.8] + moved[.9]) < 7, json.dumps(moved))
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.pg.wait_for_timeout(300)
        there = s.shot()
        box = s.run("() => { const c = W.box.getBoundingClientRect(), p = W.view.firstElementChild.getBoundingClientRect(), L = W.laid, k = p.width / L.page[0]; let l = 1e9, t = 1e9, r = 0, b = 0; L.strokes.forEach((q) => q.pts.forEach((p_) => { l = Math.min(l, p_.x); t = Math.min(t, p_.y); r = Math.max(r, p_.x); b = Math.max(b, p_.y); })); return [(l * k + p.left - c.left) / c.width - .03, (t * k + p.top - c.top) / c.height - .04, (r * k + p.left - c.left) / c.width + .03, (b * k + p.top - c.top) / c.height + .04]; }")
        clean = [flat(there, (246, 242, 234), [box, NAME]), s.run("() => E.querySelectorAll('.skribl-words-trace, .skribl-lift').length"), pale(there)]
        check("...it calms on the words' own paper, with nothing else on it", clean[0] < .3 and clean[1] == 0 and clean[2] > .9, json.dumps([clean, box]))
        ink = [black(there, box)] + [black(im, box) for im in ims[11:18]]
        check("...and their ink is as black under the water as it is on paper", max(ink[1:]) <= ink[0] + 9, json.dumps(ink))
        s.press("skribl")
        held(s, 0)
        end = on(s, 2640).shot()
        dips = [unlike(there, end, 36)] + landing(s, there, 36)
        check("...nothing on it goes out, or lights up, as it lands, and the water is calm by then", max(dips) < (.15 if mine else 1.2) and shade(there, end) < (.5 if mine else 1.2), json.dumps([dips, shade(there, end)]))
        ms = []
        for to in ("skribl", "bloob"):
            t = s.pg.evaluate("() => performance.now()")
            s.press(to)
            ms.append(round(s.pg.evaluate("() => performance.now()") - t))
        s.close()
        fine.close()
        check("...in under three seconds, there and back", all(2500 < m < 3700 for m in ms), json.dumps(ms))

    @part(2)
    def _():
        reads, grew, kept, greys, rims = {}, {}, {}, 0, []
        for name, kw in (("paper", {}), ("a photo", dict(photo=photo((150, 120, 96)))), ("dark paper", dict(ground=NIGHT, lines=[line("#fff4d6", (.1, .3), (.9, .3))])), ("a tall one", dict(size=TALL))):
            words = LONG() if "size" in kw else {**pen.write(POEM, {"style": "script", "size": .058}, WIDE, NIGHT), "comes": "still"} if "ground" in kw else calm
            pid, _s = post("Still water on " + name, words, **kw)
            s = See(b, **PHONE).page(pid).end()
            s.pg.wait_for_timeout(300)
            begun(s)
            was = s.shot()      # (the flight's own first moment: a photo's grain is laid down again as it begins)
            least, all_, out = 99, [pale(was)], 0
            at, left = s.run(AT), s.run("() => (T.querySelector('svg').getBoundingClientRect().left - E.getBoundingClientRect().left) / E.clientWidth")
            for _k in range(17):
                on(s, 160)
                s.pg.wait_for_timeout(170)      # (its ink has turned)
                if not s.run("() => !!E.querySelector('.skribl-lift')"):
                    break
                im, (ink, hair) = s.shot(), s.run(INKS)
                least = min(least, contrast(rgb(ink), rgb(hair)))
                all_.append(pale(im))
                if name == "a photo":
                    rims.append(rim(im, at, left))
                if _k < 2:      # (the rings are not at its far end yet)
                    out = max(out, unlike(was.crop((0, 0, was.width // 6, was.height)), im.crop((0, 0, im.width // 6, im.height)), 12))
                if name == "dark paper":      # (a grey is light with no colour in it: none of the rings', all along)
                    a = im.convert("RGB").resize((90, 66))
                    greys = max(greys, sum(1 for x in range(90) for y in range(66) if (x < 60 or y < 50) and not .28 < y / 66 < .7 and 70 < max(a.getpixel((x, y))) < 205 and max(a.getpixel((x, y))) - min(a.getpixel((x, y))) < 24))
            s.pg.evaluate("() => letGo()")
            s.lands("bloob")
            reads[name], grew[name], kept[name] = round(least, 1), all_, out
            s.close()
        check("the name reads all the way, 4.5 to 1 or more against the hair of ground round it", min(reads.values()) >= 4.5, json.dumps(reads))
        p = grew["a photo"]
        check("...a photo is a photo until the third ring has come to it, and then it is the words' paper: never less of that than a moment before", p[0] < .02 and p[2] < .08 and p[-1] > .9 and all(y >= x - .02 for x, y in zip(p, p[1:])) and max(y - x for x, y in zip(p, p[1:])) < .35, json.dumps(p))
        rims = [v for v in rims if v is not None]
        check("...and where the one ends and the other begins there is a ring, never a bare edge", len(rims) >= 2 and min(rims) > 70, json.dumps(rims))
        check("...what the rings have not come to is as it was", max(kept.values()) < .1, json.dumps(kept))
        check("...and on dark paper they are violet, never grey", greys < 25, json.dumps(greys))

    @part(3)
    def _():
        s = See(b, **PHONE).page(A).end()
        s.pg.wait_for_timeout(200)
        was, at = bare(s).shot(), s.run(AT)
        start = begun(s).shot()
        up = reach(start, on(s, 560).shot(), at)
        s.press()
        a, c = reach(start, on(s, 32).shot(), at), reach(start, on(s, 288).shot(), at)
        s.press()
        d = reach(start, on(s, 256).shot(), at)
        n = s.run("() => LIFTS.length")
        s.press()
        s.pg.evaluate("() => letGo()")
        s.lands("skribl")
        s.pg.wait_for_timeout(300)
        z = [up, a, c, d, unlike(was, s.shot()), n == s.run("() => LIFTS.length")]
        check("touched on the way the rings turn where they are, and again, one drop all along; and it ends as the drawing it was", abs(a - up) < .08 and c < a - .1 and d > c + .1 and z[4] < .15 and z[5], json.dumps(z))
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
        SEAM = """() => { const st = E.closest('.skribl-post-stage'), a = st.getBoundingClientRect(), b = E.getBoundingClientRect(), n = T.querySelector('svg').getBoundingClientRect(); return { a: [a.left, a.top, a.width, a.height], b: [b.left, b.top, b.width, b.height], n: [n.left + n.width / 2, n.top + n.height / 2], sea: !!st._sky, all: [...st.querySelectorAll('canvas')].filter((c) => c.parentElement === st).length }; }"""
        for name, kw, size in (("a phone, a wide one", PHONE, None), ("a desk, a tall one", DESK, TALL)):
            pid = A if size is None else post("Still water, tall.", LONG(), size=size)[0]
            s = See(b, **kw).page(pid).end()
            browsing.full_ready(s.pg)
            s.pg.locator(".post-page [aria-label*='ull screen']").first.click()
            s.until("E.classList.contains('is-immersive')")
            s.run("() => { const st = E.closest('.skribl-post-stage'); st.classList.add('chrome-asleep'); [...st.children].forEach((e) => { if (e !== E && !e.contains(E) && !e.contains(T) && e !== T) e.style.setProperty('visibility', 'hidden', 'important'); }); }")
            bare(s).pg.wait_for_timeout(500)
            shoot = lambda: Image.open(io.BytesIO(s.pg.screenshot())).convert("RGB")  # noqa: B023, E731
            z = s.run(SEAM)
            at = [z["n"][0] / z["a"][2], z["n"][1] / z["a"][3]]
            begun(s)
            was = shoot()
            gaps, far = [], []
            for _k in range(13):
                on(s, 190)
                z = s.run(SEAM)
                if not s.run("() => !!E.querySelector('.skribl-lift')"):
                    break
                im = shoot()
                k = im.width / z["a"][2]
                px = lambda x, y: im.getpixel((min(im.width - 1, max(0, round((x - z["a"][0]) * k))), min(im.height - 1, max(0, round((y - z["a"][1]) * k)))))  # noqa: B023, E731
                l_, t, w, h = z["b"]
                if size is None:
                    pairs = [(px(l_ + w * f, t - 2), px(l_ + w * f, t + 2)) for f in (.12, .3, .5, .7, .88)] + [(px(l_ + w * f, t + h - 2), px(l_ + w * f, t + h + 2)) for f in (.12, .3, .5)]
                else:
                    pairs = [(px(x - 2, t + h * f), px(x + 2, t + h * f)) for x in (l_, l_ + w) for f in (.1, .3, .5, .7)]
                gaps += [max(abs(p - q) for p, q in zip(*x)) for x in pairs]
                far.append(reach(was, im, at))
            s.pg.evaluate("() => letGo()")
            s.lands("bloob")
            s.pg.wait_for_timeout(300)
            left = s.run(SEAM)
            gaps.sort()
            # (A ring that is just then between the two of a pair is no seam: some of them are.)
            check(f"in full screen it is one water, with no seam at the paper ({name}), and nothing of it is left", len(gaps) > 60 and gaps[int(len(gaps) * .82)] <= 6 and far[0] < .45 and max(far) > .97 and not left["sea"] and left["all"] == 0, json.dumps([gaps[int(len(gaps) * .82)], gaps[-6:], far, left["sea"], left["all"]]))
            held(s, 700)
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
        z = [s.run("() => E.querySelectorAll('.skribl-words-trace').length + FLEW"), pale(s.shot())]
        s.press("skribl")
        s.pg.wait_for_timeout(400)
        z.append(unlike(was, s.shot()))
        s.close()
        check("where no motion is wanted there is no water: the words are there on a clean paper, and the drawing again", z[0] == 0 and z[1] > .9 and z[2] < .1, json.dumps(z))
        P_, _s = post("On a table.", calm, photo=photo((150, 120, 96)))
        s = bare(See(b, **PHONE).page(P_))
        s.run("() => L.load().then(() => { L.seek(1e9); HOLD = true; })")      # (its frames held before it stirs: a moment after it is signed)
        s.until("!!E.querySelector('.skribl-lift')", timeout=6000)
        at, start = s.run(AT), on(s, 16).shot()
        ims = [on(s, 128).shot() for _ in range(11)]
        s.pg.evaluate("() => letGo()")
        s.until("!E.querySelector('.skribl-lift')")
        s.pg.wait_for_timeout(200)
        far = [reach(start, im, at) for im in ims]
        z = [far, round(max(pale(im) for im in ims) - pale(start), 3), reach(start, s.shot(), at, 40), s.run("() => E.querySelectorAll('.skribl-lift').length")]      # (a violet line of the drawing's own is a hair other once it has landed)
        s.close()
        check("as it is signed one drop falls at the name: its rings go out and are gone, never back and not as far as the paper does, and there is no word of it", far[0] < .3 and .3 < max(far) < .75 and all(y >= x - .02 for x, y in zip(far, far[1:far.index(max(far)) + 1])) and all(v < .1 for v in far[far.index(max(far)) + 1:]) and z[1] < .04 and z[2] < .1 and z[3] == 0, json.dumps(z))

    @part(6)
    def _():
        s = See(b, **PHONE).link(a_sid)
        s.pg.wait_for_timeout(400)
        s.run("() => { const b_ = document.getElementById('playerPlayBtn'); if (b_.getAttribute('aria-label') === 'Pause') b_.click(); }")
        s.pg.wait_for_timeout(500)
        was, at = s.shot(), s.run(AT)
        held(s, 560)
        z = [reach(was, s.shot(), at)]
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.pg.wait_for_timeout(400)
        z.append(pale(s.shot()))
        s.press("skribl")
        s.pg.wait_for_timeout(400)
        z.append(unlike(was, s.shot()))
        s.close()
        check("on the page a link opens too, there and back", .2 < z[0] < .97 and z[1] > .88 and z[2] < .3, json.dumps(z))
        CHIP = "window.CHIPS = []; HTMLCanvasElement.prototype.getContext = ((G) => function (k, ...a) { if (!String(k).startsWith('webgl')) return G.call(this, k, ...a); const c = %s; if (c) CHIPS.push(c); return c; })(HTMLCanvasElement.prototype.getContext);"
        got = {}
        for name, how in (("a chip", "G.call(this, k, ...a)"), ("none", "null")):
            s = See(b, before=lambda q: q.ctx.add_init_script(CHIP % how), **PHONE).page(A).end()  # noqa: B023
            s.pg.wait_for_timeout(300)
            was, at = bare(s).shot(), s.run(AT)
            z = was.width / s.run("() => E.clientWidth")
            start = begun(s).shot()
            rest = {x: g for x in (.74, .8, .86, .9) for g in [ground(start, x)] if g is not None}
            on(s, 128)
            ims = [on(s, 128).shot() for _ in range(3)]
            s.pg.evaluate("() => letGo()")
            s.lands("bloob")
            s.pg.wait_for_timeout(250)
            words = pale(s.shot())
            s.press("skribl")
            s.pg.wait_for_timeout(400)
            got[name] = [round(max(abs(g - rest[x]) for im in ims for x in rest for g in [ground(im, x)] if g is not None) / z, 1), max(reach(start, im, at) for im in ims), words, unlike(was, s.shot()), s.pg.evaluate("() => [CHIPS.length, CHIPS.filter((c) => !c.isContextLost()).length]")]
            s.close()
        c, n = got["a chip"], got["none"]
        check("with no chip to ask, nothing sways, and its rings go out and its words come all the same, and the drawing after them", c[0] > 1.2 and n[0] < .4 and n[1] > .3 and n[2] > .9 and n[3] < .1, json.dumps(got))
        check("...and what it had of the chip is given back each time (a page may have a few at once, and no more)", c[4][0] >= 2 and c[4][1] == 0, json.dumps(c[4]))

    @part(7)
    def _():
        payload = {k: v for k, v in drawing(HOUSE).items() if not k.startswith("thumb")}
        s = See(b, **PHONE)
        s.pg.goto(BASE + "/skribl-pad")
        s.pg.wait_for_function(waits.EDITOR_UP)
        s.pg.evaluate("(p) => { loadSkribl(p); }", {**payload, "bloob": {k: v for k, v in poem.items() if k != "as"}})
        s.pg.wait_for_function("() => (window.bloob || bloob).kept()")
        s.pg.locator("#postBtn").tap()
        s.pg.wait_for_function("() => { const n = document.getElementById('postName'); return n && !n.hidden && n.getBoundingClientRect().width > 0; }")
        s.pg.wait_for_function("() => [...document.querySelectorAll('#postComes .post-comes-pic')].every((e) => e.firstElementChild)")
        browsing.post_row(s.pg, "comes")
        s.pg.wait_for_timeout(500)
        IN = """() => { const r = document.querySelector('.post-comes-row').getBoundingClientRect(); return [...document.querySelectorAll('#postComes [data-comes]')].map((e) => { const q = e.getBoundingClientRect(); return +(Math.max(0, Math.min(q.right, r.right) - Math.max(q.left, r.left)) / q.width).toFixed(2); }); }"""
        pic = lambda sel: Image.open(io.BytesIO(s.pg.locator(sel).screenshot())).convert("RGB")  # noqa: E731
        first = s.pg.evaluate(IN)
        tile = pic('#postComes [data-comes="still"] .post-comes-pic')
        violet = sum(1 for p in tile.resize((94, 70)).getdata() if p[2] - p[1] > 45 and p[2] > 170)
        says = s.pg.locator('#postComes [data-comes="still"]').text_content().strip()
        # (By a finger, on as much of it as there is to see: a check's own tap would bring all of it into sight first.)
        seen = s.pg.evaluate("() => { const r = document.querySelector('.post-comes-row').getBoundingClientRect(), q = document.querySelector('#postComes [data-comes=still] .post-comes-pic').getBoundingClientRect(); return [(q.left + Math.min(q.right, r.right)) / 2, q.top + q.height / 2]; }")
        s.pg.touchscreen.tap(*seen)
        s.pg.wait_for_function("() => !!document.querySelector('#postPreview .skribl-lift')")
        s.pg.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.querySelector('#postPreview .skribl-lift')", timeout=15000)
        s.pg.wait_for_timeout(300)
        z = [violet, says, s.pg.evaluate("() => (window.bloob || bloob).comes()"), s.pg.evaluate("() => document.querySelector('#postComes [data-hint]').textContent"), pale(pic("#postPreview")), s.pg.evaluate("() => document.querySelector('#postChoice-comes .post-choice-says').textContent")]
        check("the Post sheet has a small picture of it, rings and all; pressed, it is shown, and is what is kept, and its button says so in a word", 60 < z[0] < 2600 and z[1] == "Still water" and z[2] == "still" and "ings go out" in z[3] and z[4] > .85 and z[5] == "Water", json.dumps(z))
        then = s.pg.evaluate(IN)
        check("...the row goes on past the sheet's edge, plainly, and the one that is pressed is whole in it", first[0] == 1 and .25 < next((v for v in first if v < 1), 1) < .8 and then[3] == 1 and all(v > .12 for v in then if v) and 1 <= sum(1 for v in then if 0 < v < 1) <= 2, json.dumps([first, then]))      # (in the middle of it, with some of the next at each end)
        s.pg.locator("#postSubmitBtn").tap()
        s.pg.wait_for_url("**/p/**", timeout=20000)
        pid = s.pg.url.split("/p/")[1].split("#")[0].split("?")[0]
        s.close()
        sid = OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (pid,)).fetchone()[0]
        got = (Asks(owner).c.get(f"/s/{sid}/bloob.json", base_url=BASE).get_json() or {}).get("comes")
        check("...and posted, that is how they come", got == "still", json.dumps(got))
        # Opened again it is picked already, and its row, which is not up yet, has never been anywhere.
        s = See(b, **PHONE)
        s.pg.goto(BASE + "/skribl-pad")
        s.pg.wait_for_function(waits.EDITOR_UP)
        s.pg.evaluate("(p) => { loadSkribl(p); }", {**payload, "bloob": {k: v for k, v in calm.items() if k != "as"}})
        s.pg.wait_for_function("() => (window.bloob || bloob).kept()")
        s.pg.locator("#postBtn").tap()
        s.pg.wait_for_function("() => [...document.querySelectorAll('#postComes .post-comes-pic')].every((e) => e.firstElementChild)")
        hid = s.pg.evaluate("() => document.querySelector('.post-comes-row').getClientRects().length")
        s.pg.locator("#postChoice-comes").tap()
        s.pg.wait_for_timeout(400)
        z = [hid, s.pg.evaluate(IN)]
        s.close()
        check("...a drawing opened again has it picked, and whole in its row as that comes up", z[0] == 0 and z[1][3] == 1 and z[1][0] < .8, json.dumps(z))

    pen.close()
    b.close()

rows.end(8)
