#!/usr/bin/env python3
"""THE PEN, one of the ways a drawing's words can come once its maker's name is touched (lib/pen.js; skribl/bloobs.py COMES; the owner's yes of Dec 28, and
"I like it quieter" of Dec 31). What is any way's is verify_ways.py's, and what is any name's verify_signed.py's.

  1. on a paper: it begins as the drawing that was there; a small nib comes down where the words begin and is there at every frame until the last of them, its
     tip where the ink ends, never a jump, and nowhere there is nothing to write; what is written stays written; about as fast as they are read, whether two
     words or two hundred; and it lands on the words themselves.
  2. on any drawing: a photo, dark paper, a tall one: the nib is seen on it, and the name reads all the way.
  3. touched on the way nothing is unwritten: it all goes together, at once, and the drawing is as it was; touched twice, it goes on from where it was. And so
     from the words, which come back whole.
  4. in full screen, and left on its way, with nothing left behind.
  5. no motion wanted; and as a drawing is signed the pen is seen for a moment where it would begin, with never a word, and the drawing hardly stirs.
  6. the page a link opens; words with letters no hand here has; more of them than their paper holds; and ones held half way through being written.
  7. the Post sheet: a small picture of it, shown as it is pressed, kept, and posted.
  8. no page error.

PEN_ONLY=<n>[,<m>] runs those parts (calibration). PEN_ENGINE=webkit asks another engine.
"""
import io
import json
import math
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]

from PIL import ImageChops, ImageFilter  # noqa: E402

from namesite import (Asks, BASE, DESK, HOUSE, Image, NIGHT, OWN, PHONE, POEM, Pen, Rows, See, TALL, WIDE, at_scale, contrast, drawing, held, landing, line,  # noqa: E402
                      on, owner, photo, post, rgb, shade, sync_playwright, unlike, waits)
import browsing  # noqa: E402

rows = Rows("PEN", __file__)
part, check = rows.part, rows.check
mine = rows.engine == "chromium"
PILL = (.36, .34, .64, .66)      # (its Play, in the middle, which steps aside)
INKS = "() => { const e = T.querySelector('.edge path'); return [getComputedStyle(T).color, getComputedStyle(e).stroke]; }"
# THE NIB AS IT IS PAINTED, at every frame: where its tip is, in px of its paper, and how much of it is let through. (It is a path of its own, filled once a
# frame, its tip 14.4 of its own units down it.)
NIBS = """window.NIBS = []; (() => { const F = CanvasRenderingContext2D.prototype.fill; CanvasRenderingContext2D.prototype.fill = function (p) {
  if (p instanceof Path2D && this.canvas.closest && this.canvas.closest('.skribl-lift')) { const m = this.getTransform(), k = this.canvas.width / this.canvas.closest('.skribl-lift').parentNode.clientWidth; NIBS.push([(m.c * 14.4 + m.e) / k, (m.d * 14.4 + m.f) / k, this.globalAlpha * (+this.canvas.style.opacity || 0)]); }
  return F.apply(this, arguments); }; })();"""
WATCHED = dict(before=lambda s: s.ctx.add_init_script(NIBS))
# The box all that is written lies in, and where it is begun and where it ends, in px of the paper there is to see.
WHERE = """() => { const c = W.box.getBoundingClientRect(), p = W.view.firstElementChild.getBoundingClientRect(), L = W.laid, k = p.width / L.page[0], x = p.left - c.left, y = p.top - c.top, S = L.strokes, a = S[0].pts[0], z = S[S.length - 1].pts; let l = 1e9, t = 1e9, r = 0, b = 0;
  S.forEach((q) => q.pts.forEach((o) => { l = Math.min(l, o.x); t = Math.min(t, o.y); r = Math.max(r, o.x); b = Math.max(b, o.y); })); const e = z[z.length - 1];
  return { box: [l * k + x, t * k + y, r * k + x, b * k + y], from: [a.x * k + x, a.y * k + y], to: [e.x * k + x, e.y * k + y], cap: L.cap * k }; }"""
# From here to the end of its flight a frame at a time, and what each had: how long it was, in ms, and the nib at every one of them. (`till`, a share of it: no
# further than there. What it does as it lands is a real animation's time, so whoever looks at that gets there with the frames still held: namesite.py landing.)
FLY = "(step, till = 2) => { let n = 0, out = []; while (E.querySelector('.skribl-lift') && T._two.side() !== 'bloob' && n < 2500 && !(n && S[S.length - 1][1] >= till)) { NIBS.length = 0; frame(step); n++; out.push(NIBS.length ? NIBS[NIBS.length - 1] : null); } return { ms: n * step, all: out }; }"


def violet(im, dark=False):
    """The nib in a picture: the box of what is its own deep violet, or its pale one on dark paper; None, none of it."""
    want = (217, 204, 255) if dark else (59, 38, 150)
    m = None
    for band, v, by in zip(im.convert("RGB").split(), want, (24, 24, 34)):
        b_ = band.point([255 if abs(q - v) <= by else 0 for q in range(256)])
        m = b_ if m is None else ImageChops.darker(m, b_)
    return m.filter(ImageFilter.MinFilter(3)).getbbox()


def dark(im, box=None):
    """How much of a picture is ink: in thousandths."""
    g = (im.crop(box) if box else im).convert("L")
    return round(sum(g.histogram()[:90]) * 1000 / (g.width * g.height), 2)


with sync_playwright() as pw:
    b = getattr(pw, rows.engine).launch()
    pen = Pen(b)
    poem = {**pen.write(POEM, {"style": "script", "size": .058}), "comes": "pen"}
    A, a_sid = post("The pen.", poem)
    see = lambda **kw: See(b, **{**WATCHED, **PHONE, **kw})  # noqa: E731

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
        held(s, 0)
        f = s.run(FLY, 16)
        nibs = [q for q in f["all"] if q and q[2] > .02]
        first, last = f["all"].index(nibs[0]), len(f["all"]) - f["all"][::-1].index(nibs[-1])
        whole = [q for q in nibs if q[2] > .98]
        l_, t, r, b_ = at["box"]
        far = max(max(l_ - x, x - r, t - y, y - b_) for x, y, _a in whole)
        check("a nib comes down where the words begin, and goes up from where they end", math.dist(whole[0][:2], at["from"]) < 14 and math.dist(whole[-1][:2], at["to"]) < 14 and first < 6, json.dumps([whole[0], at["from"], whole[-1], at["to"], first]))
        check("...it is there at every frame between the two, a dot of an i or a full stop among them", len(f["all"][first:last]) > 250 and all(q and q[0] == q[0] and q[2] > 0 for q in f["all"][first:last]) and sum(1 for q in nibs if q[2] < .98) < 40, json.dumps([first, last, sum(1 for q in f["all"][first:last] if not q), len(whole)]))
        check("...and nowhere there is nothing to be written: it never leaves the words, nor sets out across the drawing", far < 16, json.dumps([round(far, 1), at["box"]]))
        steps = [math.dist(p[:2], q[:2]) for p, q in zip(nibs, nibs[1:])]
        check("...with never a jump: from one line to the next it goes over, and along a word it does not shiver", max(steps) < 30 and sorted(steps)[len(steps) // 2] < 5, json.dumps([round(max(steps), 1), round(sorted(steps)[len(steps) // 2], 2)]))
        check("...about as fast as they are read", 4800 < f["ms"] < 6400, json.dumps(f["ms"]))
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.press("skribl")
        # What a moment of it looks like: the nib as painted, its tip at the end of the ink, and all that was written still there.
        z = was.width / s.run("() => E.clientWidth")
        held(s, 520)
        inks, sizes, tips, n = [], [], [], 0
        words = [round(v * z) for v in (l_ - 6, t - 8, r + 10, b_ + 8)]
        for _k in range(13):
            s.pg.evaluate("() => { NIBS.length = 0; }")
            one = on(s, 16).shot()
            tip = s.pg.evaluate("() => NIBS[NIBS.length - 1]")
            two = on(s, 32).shot()
            box = violet(one)
            inks.append(dark(one, words))
            if box:
                sizes.append([round((box[2] - box[0]) / z, 1), round((box[3] - box[1]) / z, 1)])
                n += box[0] / z - 12 < tip[0] < box[2] / z + 4 and box[1] / z - 4 < tip[1] < box[3] / z + 12
            # (What is black in the second and was not in the first is what was written between them, but for what the nib had lain over.)
            new = ImageChops.subtract(one.convert("L"), two.convert("L")).point([255 if v > 110 else 0 for v in range(256)]).filter(ImageFilter.MinFilter(3)).getbbox()
            if new and box:
                tips.append(round(max(0, new[0] / z - tip[0], tip[0] - new[2] / z) + max(0, new[1] / z - tip[1], tip[1] - new[3] / z), 1))
            on(s, 330)
        check("...it is painted there, a small one: as big as a pen is beside its own writing", n >= 12 and all(8 < w < 26 and 8 < h < 26 for w, h in sizes), json.dumps([n, sizes]))
        check("...its tip is where the ink ends", len(tips) >= 8 and sorted(tips)[len(tips) // 2] < 5 and sorted(tips)[len(tips) * 3 // 4] < 12, json.dumps(tips))      # (as it goes from one line to the next the ink is on the one and it is on its way to the other)
        check("...and what is written stays written, from the first of them to the last", all(q >= p - .6 for p, q in zip(inks, inks[1:])) and inks[0] < .2 * inks[-1], json.dumps(inks))
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.press("skribl")
        s.close()
        fine, own = at_scale(pw, 2, rows.engine)
        s = See(fine, **own).page(A).end()
        s.press("bloob")
        s.pg.wait_for_timeout(300)
        there = s.shot()
        s.press("skribl")
        held(s, f["ms"] - 60)
        soon = shade(there, s.shot(), leave=(.6, .5, 1, .8))      # (the nib, going)
        dips = landing(s, there, 36)
        s.pg.wait_for_timeout(300)
        end = s.shot()
        check("it lands on the words themselves, and nothing on them goes out or lights up as it does", max(dips) < (.15 if mine else 1.2) and unlike(there, end) < .05 and violet(end) is None, json.dumps([dips, unlike(there, end)]))
        z = [s.run("() => E.querySelectorAll('.skribl-words-trace').length"), round(soon, 2), shade(there, end)]
        check("...with the drawing under them all the while, a breath of itself", z[0] == 1 and z[1] < (.4 if mine else 1.2) and z[2] < .1, json.dumps(z))
        s.close()
        fine.close()
        took, out = {}, {}
        for name, text in (("two words", "Hold it."), ("dots", "It is. I did.\nThis is it. Is it?\nI will. I will..."), ("a letter", "Dear you,\nI meant to write sooner and then it was spring,\nand then it was the spring after that one.\nThe house is the same. The door still sticks.\nWe moved the piano, and nobody plays it now\nbut the cat, who does it very late at night\nand very well. Come when you can, or don't\nand write to me instead. I read them twice.")):
            # (The Skribl hand's dots are one point each, with no time of their own.)
            pid, _s = post("Long or short.", {**(pen.write(text, {"style": "script", "size": .045}, TALL) if name == "a letter" else pen.write(text, {"style": "skribl", "size": .08})), "comes": "pen"}, size=TALL if name == "a letter" else WIDE)
            s = see().page(pid).end()
            held(s, 0)
            step = 40 if name == "a letter" else 16
            f = s.run(FLY, step)
            took[name], up = f["ms"], f["all"][1:-300 // step]
            # (A canvas asked to move by what is no number does not move: a nib that did not know where a dot was stood in the paper's corner for a frame.)
            out[name] = [k for k, (p, q) in enumerate(zip(up, up[1:])) if not (p and q and q[2] > 0 and math.dist(p[:2], q[:2]) < 1.9 * step)]
            s.pg.evaluate("() => letGo()")
            s.close()
        check("...nor is it lost at a dot, which is one touch of the pen and has no time of its own", not any(out.values()), json.dumps(out))
        check("...two words take a second and a half, and a long letter no more than a quarter of a minute", 1280 < took["two words"] < 1700 and 14000 < took["a letter"] < 15200, json.dumps(took))      # (all there is of it to see would be over twenty seconds)

    @part(2)
    def _():
        reads, seen, clear, wears = {}, {}, {}, {}
        for name, kw in (("paper", {}), ("a photo", dict(photo=photo())), ("dark paper", dict(ground=NIGHT, lines=[line("#fff4d6", (.1, .3), (.9, .3))])), ("a tall one", dict(size=TALL))):
            words = {**pen.write("You can let go\nof almost\nanything.", {"style": "skribl", "size": .085}, TALL), "comes": "pen"} if "size" in kw else {**pen.write(POEM, {"style": "script", "size": .058}, WIDE, NIGHT), "comes": "pen"} if "ground" in kw else poem
            pid, _s = post("The pen on " + name, words, **kw)
            s = see().page(pid).end()
            s.pg.wait_for_timeout(200)
            held(s, 16)
            least, there = 99, []
            for _k in range(9):
                on(s, 60 if _k < 6 else 700)
                s.pg.wait_for_timeout(190)      # (its ink has turned)
                if not s.run("() => !!E.querySelector('.skribl-lift')"):
                    break
                ink, hair = s.run(INKS)
                least = min(least, contrast(rgb(ink), rgb(hair)))
                wears.setdefault(name, []).append(ink)
                # (Where the nib is and nowhere else: a name on dark paper is as pale as it.)
                im, tip = s.shot(), s.pg.evaluate("() => NIBS[NIBS.length - 1] || [0, 0]")
                z = im.width / s.run("() => E.clientWidth")
                there.append(violet(im.crop([round(max(0, v) * z) for v in (tip[0] - 4, tip[1] - 26, tip[0] + 26, tip[1] + 4)]), name == "dark paper") is not None)
            s.pg.evaluate("() => letGo()")
            s.lands("bloob")
            reads[name], seen[name], clear[name] = round(least, 1), there, s.run("() => E.querySelectorAll('.skribl-lift').length")
            s.close()
        check("the name reads all the way, 4.5 to 1 or more against the hair of ground round it", min(reads.values()) >= 4.5, json.dumps(reads))
        w = wears["a photo"]
        check("...on a photo it is in the paper's own ink as soon as the photo has made way", w[0] != w[-1] and w[-1] == wears["paper"][-1] and w.index(w[-1]) < 6, json.dumps([w[0], w[-1], w.index(w[-1])]))
        check("...and the nib is seen on any of them, a dark paper's a pale one", all(sum(v) >= 6 for v in seen.values()) and not any(clear.values()), json.dumps(seen))

    @part(3)
    def _():
        s = see().page(A).end()
        s.pg.wait_for_timeout(200)
        was = s.shot()
        s.press("bloob")
        s.pg.wait_for_timeout(250)
        there, at = s.shot(), s.run(WHERE)
        z = was.width / s.run("() => E.clientWidth")
        l_, t, r, b_ = at["box"]
        all_ = [round(v * z) for v in (l_ - 6, t - 8, r + 10, b_ + 8)]
        s.press("skribl")
        held(s, 3000)
        so_far = dark(s.shot(), all_)
        s.press()
        half = on(s, 48).shot()
        soft = dark(half, all_)
        n = s.run("() => { let n = 0; while (E.querySelector('.skribl-lift') && T._two.side() !== 'bloob' && n < 200 && !document.querySelector('.never')) { frame(16); n++; if (S.length && S[S.length - 1][1] === 0) break; } return n * 16; }")
        s.pg.evaluate("() => letGo()")
        s.lands("skribl")
        s.pg.wait_for_timeout(300)
        z_ = [so_far, soft, n, unlike(was, s.shot())]
        check("touched while it writes, nothing is unwritten: all of it goes together, in half a second at most, and the drawing is as it was", soft > .8 * so_far > 0 and 60 < n < 520 and z_[3] < .05, json.dumps(z_))
        held(s, 3000)
        far = s.pg.evaluate("() => S[S.length - 1][1]")
        s.press()
        on(s, 64)
        less = s.pg.evaluate("() => S[S.length - 1][1]")
        s.press()
        before = s.pg.evaluate("() => { NIBS.length = 0; return NIBS.length; }")
        on(s, 32)
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.pg.wait_for_timeout(300)
        z_ = [round(far, 3), round(less, 3), before, unlike(there, s.shot())]
        check("...touched twice, it goes on to the end from where it was", less < far and z_[3] < .05, json.dumps(z_))
        held(s, 0)
        nearly = unlike(was, on(s, 416).shot(), 90, leave=PILL)
        n = s.run("() => { let n = 26; while (S[S.length - 1][1] > 0 && n < 200) { frame(16); n++; } return n * 16; }")
        s.pg.evaluate("() => letGo()")
        s.lands("skribl")
        s.pg.wait_for_timeout(250)
        z_ = [n, unlike(was, s.shot())]
        s.press("bloob")
        held(s, 160)
        s.press()
        gone = unlike(there, s.shot())
        s.pg.evaluate("() => { NIBS.length = 0; }")
        z_ += [gone, unlike(there, on(s, 480).shot()), s.pg.evaluate("() => NIBS.filter((q) => q[2] > .02).length")]
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.pg.wait_for_timeout(250)
        z_.append(unlike(there, s.shot()))
        s.close()
        check("...and from the words they go in half a second, and turned back they are there again as soon, whole, and no pen writes them twice", z_[0] < 520 and z_[1] < .05 and z_[2] > 3 and z_[3] < 1 and z_[4] == 0 and z_[5] < .05, json.dumps(z_))
        check("...and the drawing is there before they have gone, never all at once as they do", nearly < 1.2, json.dumps(nearly))

    @part(4)
    def _():
        for name, kw, size in (("a phone, a wide one", PHONE, None), ("a desk, a tall one", {**DESK, "is_mobile": False, "has_touch": False}, TALL)):
            pid = A if size is None else post("The pen, tall.", {**pen.write("You can let go\nof almost\nanything.", {"style": "skribl", "size": .085}, TALL), "comes": "pen"}, size=size)[0]
            s = see(**kw).page(pid).end()
            browsing.full_ready(s.pg)
            s.pg.locator(".post-page [aria-label*='ull screen']").first.click()
            s.until("E.classList.contains('is-immersive')")
            s.pg.wait_for_timeout(500)
            held(s, 0)
            f = s.run(FLY, 32)
            whole = [q for q in f["all"] if q and q[2] > .98]
            s.pg.evaluate("() => letGo()")
            s.lands("bloob")
            at = s.run(WHERE)
            l_, t, r, b_ = at["box"]
            far = max(max(l_ - x, x - r, t - y, y - b_) for x, y, _a in whole)
            z = [len(whole), round(far, 1), math.dist(whole[0][:2], at["from"]) < 18, s.run("() => [E.querySelectorAll('.skribl-lift').length, !!E.closest('.skribl-post-stage')._sky]")]
            check(f"in full screen it writes there, as big as they are ({name}), and leaves nothing behind", z[0] > 40 and far < 22 and z[2] and z[3] == [0, False], json.dumps(z))
            s.press("skribl")
            held(s, 900)
            s.run("() => E.dispatchEvent(new CustomEvent('skribl:leavefull', { bubbles: true }))")
            s.until("!E.classList.contains('is-immersive')")
            s.pg.evaluate("() => letGo()")
            s.lands("bloob")
            s.pg.wait_for_timeout(300)
            left = s.shot()
            s.press("skribl")
            s.press("bloob")
            s.pg.wait_for_timeout(300)
            z = [unlike(left, s.shot()), s.run("() => E.querySelectorAll('.skribl-lift').length")]
            s.close()
            check("...left on its way, it ends on the paper in the page, as it would have there", z[0] < 1.2 and z[1] == 0, json.dumps(z))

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
        z = [s.pg.evaluate("() => NIBS.length"), dark(up) > 0, unlike(was, up) > 1]
        s.press("skribl")
        s.pg.wait_for_timeout(400)
        z.append(unlike(was, s.shot()))
        s.close()
        check("where no motion is wanted there is no pen: the words are there, and the drawing again", z[0] == 0 and z[1] and z[2] and z[3] < .1, json.dumps(z))
        s = see().page(A)
        s.run("() => L.load().then(() => { L.seek(1e9); HOLD = true; })")      # (its frames held before it stirs: a moment after it is signed)
        s.until("!!E.querySelector('.skribl-lift')", timeout=6000)
        s.run("() => E.querySelectorAll('.skribl-inline-veil').forEach((e) => e.style.setProperty('visibility', 'hidden', 'important'))")
        start = on(s, 16).shot()
        ims, nibs = [], []
        for _k in range(15):
            s.pg.evaluate("() => { NIBS.length = 0; }")
            ims.append(on(s, 96).shot())
            nibs.append(s.pg.evaluate("() => NIBS.length ? NIBS[NIBS.length - 1] : [0, 0, 0]"))
        s.pg.evaluate("() => letGo()")
        s.until("!E.querySelector('.skribl-lift')")
        s.pg.wait_for_timeout(200)
        end = s.shot()
        s.press("bloob")
        at = s.run(WHERE)
        z = was.width / s.run("() => E.clientWidth")
        s.press("skribl")
        s.pg.wait_for_timeout(300)
        s.run("() => E.querySelectorAll('.skribl-inline-veil').forEach((e) => e.style.setProperty('visibility', 'hidden', 'important'))")
        left = unlike(end, s.shot())
        s.close()
        tops = [q for q in nibs if q[2] > .5]
        x, y = at["from"]
        box = (x * z / was.width - .03, y * z / was.height - .09, x * z / was.width + .09, y * z / was.height + .05)
        change = max(shade(start, im, leave=box) for im in ims)
        words = max(dark(im, [round(v * z) for v in (at["box"][0] + 40, at["box"][1], at["box"][2], at["box"][3])]) - dark(start, [round(v * z) for v in (at["box"][0] + 40, at["box"][1], at["box"][2], at["box"][3])]) for im in ims)
        z_ = [[round(q[2], 2) for q in nibs], [round(math.dist(q[:2], (x, y)), 1) for q in tops], round(change, 2), round(words, 2), left]
        check("as it is signed the pen is seen for a moment where it would begin, and is gone", 2 <= len(tops) <= 12 and max(z_[1]) < 24 and nibs[-1][2] < .1, json.dumps(z_))
        check("...with never a word of it, and the drawing hardly stirs", words < .3 and change < 6 and left < .05, json.dumps(z_))

    @part(6)
    def _():
        s = see().link(a_sid)
        s.pg.wait_for_timeout(400)
        s.run("() => { const b_ = document.getElementById('playerPlayBtn'); if (b_.getAttribute('aria-label') === 'Pause') b_.click(); }")
        s.pg.wait_for_timeout(500)
        was = s.shot()
        held(s, 0)
        f = s.run(FLY, 32)
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.pg.wait_for_timeout(300)
        z = [sum(1 for q in f["all"] if q and q[2] > .98), dark(s.shot()) > 0]
        s.press("skribl")
        s.pg.wait_for_timeout(400)
        z.append(unlike(was, s.shot()))
        s.close()
        check("on the page a link opens too, there and back", z[0] > 120 and z[1] and z[2] < .3, json.dumps(z))
        got = {}
        LETTERS = "Привет, 世界. \U0001f642\nHello."      # (words read from the right are not asked: no writing of theirs is kept, and they come in plain letters, whatever the way)
        MORE = "\n".join(f"Line {n} of a long letter home." for n in range(1, 19))
        for name, text, look in (("letters no hand has", LETTERS, {"style": "script", "size": .07}), ("more than the paper holds", MORE, {"style": "script", "size": .08})):
            pid, _s = post(name, {**pen.write(text, look), "comes": "pen"})
            s = see().page(pid).end()
            s.press("bloob")
            s.pg.wait_for_timeout(300)
            there = s.shot()
            s.press("skribl")
            held(s, 0)
            f = s.run(FLY, 32, .97)
            dips = landing(s, there, 60)
            s.pg.wait_for_timeout(300)
            nibs = [q for q in f["all"] if q and q[2] > .98]
            got[name] = [f["ms"], max(dips), unlike(there, s.shot()), all(q[0] == q[0] for q in nibs), round(max(q[1] for q in nibs) - s.run("() => E.clientHeight"), 1), s.run("() => W.laid.tall > W.laid.page[1] + 1")]
            s.close()
        a, c = got["letters no hand has"], got["more than the paper holds"]
        check("letters no hand here has are there as the pen passes them, and it lands on them", a[1] < 1.2 and a[2] < .1 and a[3], json.dumps(a))
        check("...of more words than their paper holds it writes those there are to see, and nothing under its foot", c[5] and c[0] < 15200 and c[1] < 1.2 and c[2] < .1 and c[4] < 8, json.dumps(c))
        s = see().page(A).end()
        s.press("bloob")
        s.run("() => { P.setRate(4); P.play(); }")
        s.until("P.state().elapsedMs > P.state().totalMs * .45")
        s.run("() => P.pause()")
        s.pg.wait_for_timeout(300)
        half = s.shot()
        s.press("skribl")
        s.pg.wait_for_timeout(200)
        held(s, 0)
        f = s.run(FLY, 32, .97)
        dips = landing(s, half, 60)
        s.pg.wait_for_timeout(300)
        z = [f["ms"], max(dips), unlike(half, s.shot())]
        s.close()
        check("...and words held half way through being written are written as far as they had got", 2000 < z[0] < 4600 and z[1] < 1.2 and z[2] < .1, json.dumps(z))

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
        t = s.pg.locator('#postComes [data-comes="pen"]')
        t.scroll_into_view_if_needed()
        s.pg.wait_for_timeout(400)
        tile = Image.open(io.BytesIO(s.pg.locator('#postComes [data-comes="pen"] .post-comes-pic').screenshot())).convert("RGB")
        says, there = t.text_content().strip(), violet(tile)
        t.tap()
        s.pg.wait_for_function("() => !!document.querySelector('#postPreview .skribl-lift')")
        s.pg.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.querySelector('#postPreview .skribl-lift')", timeout=20000)
        s.pg.wait_for_timeout(300)
        z = [there is not None, says, s.pg.evaluate("() => (window.bloob || bloob).comes()"), s.pg.evaluate("() => document.querySelector('#postComes [data-hint]').textContent"), s.pg.evaluate("() => document.querySelector('#postChoice-comes .post-choice-says').textContent"), dark(tile) > 0]
        check("the Post sheet has a small picture of it, the pen at its work; pressed, it is shown, and is what is kept, and its button says so in a word", z[0] and z[1] == "Pen" and z[2] == "pen" and "writes your words" in z[3] and z[4] == "Pen" and z[5], json.dumps(z))
        s.pg.locator("#postSubmitBtn").tap()
        s.pg.wait_for_url("**/p/**", timeout=20000)
        pid = s.pg.url.split("/p/")[1].split("#")[0].split("?")[0]
        s.close()
        sid = OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (pid,)).fetchone()[0]
        got = (Asks(owner).c.get(f"/s/{sid}/bloob.json", base_url=BASE).get_json() or {}).get("comes")
        check("...and posted, that is how they come", got == "pen", json.dumps(got))

    pen.close()
    b.close()

rows.end(8)
