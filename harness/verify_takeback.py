#!/usr/bin/env python3
"""AN UNDO YOU CAN FEEL: a line taken back runs back the way it came, and one put back is drawn again.

The owner, Dec 31, of three ways on a page they pressed ("Shall I put Runs back on Blooby, in the Pad and Flip, with the hold?"): "Yes". DECISIONS.md, "An undo you can
feel". lib/takeback.js, brought by _skribl_vendor.html; editor_menu.js and flip.js groundTurned say when; lib/learncard.js, whose cards two buttons keep for when a
hold has nothing to do. Both editors.

  1. IT RUNS BACK along itself, from where the pen left the paper to where it first came down, and comes as it was drawn; a long line takes longer than a short one, and
     none of them long. THE DRAWING HAS CHANGED AT ONCE, whatever is still going over it. AND EVERY DOT OF EVERY FRAME IS AS IT WAS OR AS IT WILL BE: read off the screen
     of a browser that is itself that sharp, since a piece of a picture laid half a dot off would make all of it hop.
  2. WHATEVER IT IS ON, AND WHATEVER IT WAS DRAWN WITH: a grained paper, a photo, a soft photo, a dark paper; a marker, an eraser, whose ink comes back; a wash, which thins away.
  3. WHAT WENT DOWN TOGETHER GOES TOGETHER (a mirror's halves); what went down one after another goes the last of it first (a Fill). What is no line changes as it did.
  4. NOBODY WAITS FOR IT. Presses quicker than it goes take back a line each; a line begun while it is going is whole, and it is gone; so with a replay, a page turned,
     a page out of sight. Put back at once, it is all there.
  5. A FINGER KEPT ON IT GOES ON, a line after a line, quicker as it goes; lifted, it stops, and the lift is not one more, nor is the next press lost. With nothing left it
     stops there, and the papers that take Undo's place are not opened by the lift. Slid off, it stops. A mouse too. The arrow stays turned while it is held. The two buttons'
     cards open from a hold where there is nothing for one to do, and from ?.
  6. NO MOTION WANTED, nothing moves, and a hold goes on. THE FILE LOST on a weak signal: Undo and Redo are what they were, and so is a hold on them. And it is not asked for
     until the editor can be drawn on.
  7. NOTHING OF IT IS KEPT: what is saved and posted is the same to the letter.

A practice site of its own (harness/namesite.py). TAKEBACK_ONLY=<n>[,<m>] runs those parts alone; TAKEBACK_ENGINE=webkit asks another engine.
"""
import io
import json
import math
import pathlib
import sys

import waits
from namesite import BASE, DESK, PHONE, Rows, See, at_scale, juno, sync_playwright
from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))
from clockfilm import CLOCK  # noqa: E402

R = Rows("TAKEBACK", __file__)
check = R.check
MINE = R.engine == "chromium"      # (another engine is only told its scale: at_scale)
PAD, FLIP = ("the Pad", "/skribl-pad", "#canvas", "#undoBtn", "#redoBtn"), ("Flip", "/flip", "#pad", "#undo", "#redo")
MET = "try { localStorage.setItem('skribl_hints_seen_v1', JSON.stringify({ 'flip-intro': 1 })); } catch (e) {}"
# (Flip is told by its undoStroke, as the file itself tells it: namesite.py gives every page a `frame` of its own.)
INK = "() => typeof undoStroke === 'function' ? [frame().strokes.length, frame().strokeGroups.length] : [strokes.length, strokeGroups.length]"
OVER = "() => document.querySelectorAll('.take-back').length"
# The last line's points (or, `back`, the one that many before it), where they are on the screen, in its own dots from the paper's corner.
ALONG = """([q, dots, back]) => { const cv = document.querySelector(q), r = cv.getBoundingClientRect(), b = parseFloat(getComputedStyle(cv).borderTopWidth) || 0, f = typeof undoStroke === 'function' ? frame() : null, p = f ? f.strokes : strokes, g = f ? f.strokeGroups : strokeGroups;
  const k = f ? RS : cv.width / getCanvasLogicalSize().width, z = (r.width - 2 * b) / cv.width * k * dots, n = g.length - 1 - (back || 0), a = g.slice(0, n).reduce((x, y) => x + y, 0); return p.slice(a, a + g[n]).map((o) => [b * dots + o.x * z, b * dots + o.y * z]); }"""
# Which way the arrow is turned, in degrees.
TURN = "(q) => { const m = new DOMMatrix(getComputedStyle(document.querySelector(q + ' svg')).transform); return Math.round(Math.atan2(m.b, m.a) * 180 / Math.PI); }"
WAVE = [(.1 + .8 * i / 40, .55 - .16 * math.sin(i / 40 * 6.2832)) for i in range(41)]
ACROSS = [(.12, .3), (.88, .74)]
SHORT = [(.4, .5), (.47, .53)]
TIP = 130      # (the dots of a line's own round end, which are neither, at two dots to a pixel: 9 to 46 of them; and to a finer eye, up to 81)
FINE = 10 if MINE else 40


def busy():
    """A photo with something at every dot of it, so a piece of it laid wrong, or sharp where it is soft, is seen: a JPEG."""
    im = Image.new("RGB", (816, 612), "#8a5a2b")
    d = ImageDraw.Draw(im)
    for y in range(0, 612, 12):
        for x in range(0, 816, 12):
            d.rectangle([x, y, x + 5, y + 11], fill=["#f2e7c9", "#25323f", "#c84c32", "#4f8f7a"][(x // 12 * 7 + y // 12 * 3) % 4])
    out = io.BytesIO()
    im.save(out, "JPEG", quality=92)
    return out.getvalue()


def gap(a, b):
    """How far apart two pictures are, a dot at a time, by whichever colour is the furthest."""
    r, g, b_ = ImageChops.difference(a, b).split()
    return ImageChops.lighter(ImageChops.lighter(r, g), b_)


def over(m, by):
    return sum(m.histogram()[by + 1:])


with sync_playwright() as pw:
    b = getattr(pw, R.engine).launch()

    def opened(ed, br=None, more="", clock=True, before=None, **kw):
        """An editor, up, with what brings this in."""
        s = See(br or b, juno, before=lambda s: (s.ctx.add_init_script((CLOCK if clock else "") + MET + more), before and before(s)), **(kw or PHONE))
        s.name, path, s.cv, s.un, s.re = ed
        s.pg.goto(BASE + path)
        s.pg.wait_for_function(waits.EDITOR_UP, polling=50)
        if not before:
            s.pg.wait_for_function("() => !!window.SkriblTakeBack", polling=50)
        s.dots = s.pg.evaluate("() => devicePixelRatio")
        s.pg.evaluate("() => { color = '#7c5cff'; size = 9; }")
        return s

    def paper(s):
        r = s.pg.evaluate("(q) => { const r = document.querySelector(q).getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }", s.cv)
        return dict(zip(("x", "y", "width", "height"), r))

    def line(s, pts, ink="#7c5cff", size=9):
        """One line, by hand."""
        r = paper(s)
        s.pg.evaluate("([c, z]) => { color = c; size = z; }", [ink, size])
        xy = [(r["x"] + r["width"] * x, r["y"] + r["height"] * y) for x, y in pts]
        s.pg.mouse.move(*xy[0])
        s.pg.mouse.down()
        for (x0, y0), (x1, y1) in zip(xy, xy[1:]):
            n = max(1, round(math.hypot(x1 - x0, y1 - y0) / 14))
            for i in range(1, n + 1):
                s.pg.mouse.move(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)
        s.pg.mouse.up()
        s.pg.wait_for_function("() => !document.body.classList.contains('stroking')", polling=30)
        return s

    def still(s):
        """The words of an empty paper gone, and the notes a first drawing brings: nothing moves but what is asked to."""
        s.pg.mouse.move(3, 3)
        s.pg.add_style_tag(content=".autosave-status, .toast, .canvas-empty-hint, .flip-chip, .chip, .hint, .flip-brush-cursor { visibility: hidden !important; }")
        s.pg.wait_for_timeout(350)
        return s

    def shot(s):
        r = paper(s)
        return Image.open(io.BytesIO(s.pg.screenshot(clip=r, animations="allow"))).convert("RGB")

    def step(s, ms):
        s.pg.evaluate("(ms) => CLOCK.step(ms)", ms)
        s.pg.wait_for_timeout(4)

    def press(s, q):
        """By the page's own click, which every way to Undo ends in."""
        s.pg.evaluate("(q) => document.querySelector(q).click()", q)

    def goes(s, q, every=1):
        """One press, its clock ours: the pictures before it and after, one at each frame while anything is going, and what the drawing was the moment it was pressed and at the end."""
        s.pg.evaluate("() => CLOCK.hold()")
        a, frames = shot(s), []
        press(s, q)
        at_once = s.pg.evaluate("(q) => [(" + INK + ")(), document.querySelector(q).toDataURL().length]", s.cv)
        for n in range(60):
            step(s, 1000 / 60)
            if not s.pg.evaluate(OVER):
                break
            if n % every == 0:
                frames.append(shot(s))
        ms = round(n * 1000 / 60)
        for _ in range(12):
            step(s, 50)
        z = shot(s)
        return {"was": a, "is": z, "frames": frames, "ms": ms, "once": at_once, "end": s.pg.evaluate("(q) => [(" + INK + ")(), document.querySelector(q).toDataURL().length]", s.cv), "left": s.pg.evaluate(OVER)}

    def odd(g, by=40):
        """The most dots of any of its frames that are neither as they were nor as they will be."""
        return max([over(ImageChops.darker(gap(f, g["was"]), gap(f, g["is"])), by) for f in g["frames"]] or [-1])

    def walk(g, pts, up):
        """Along the line, at each frame: how much of it, from its beginning, is there; and whether it is ever there further on than where it isn't. `up`: it is coming."""
        there, away = (g["is"], g["was"]) if up else (g["was"], g["is"])
        moved, at = gap(there, away).load(), []
        w, h = there.size
        seen = [(round(x), round(y)) for x, y in pts if 1 < x < w - 1 and 1 < y < h - 1 and moved[round(x), round(y)] > 60]
        broken = 0
        for f in g["frames"]:
            a, z = gap(f, there).load(), gap(f, away).load()
            on = [a[p] < z[p] for p in seen]
            n = on.index(False) if False in on else len(on)
            broken = max(broken, sum(on[n:]))
            at.append(round(n / max(1, len(on)), 2))
        return at, broken, len(seen)

    def ordered(at, up, frames=8):
        """All the way, and never the other way."""
        q = at if up else at[::-1]
        return len(at) >= frames and all(a <= z + .001 for a, z in zip(q, q[1:])) and q[0] <= .3 and q[-1] >= .7      # (its first frame is a fifth of the way: it sets out at once)

    @R.part(1)
    def runs_back():
        for ed in (PAD, FLIP):
            for scale, th in ((2, "light"), (1.25 if MINE else 3, "dark")):      # (a px of a dot and a quarter is a desk's; an iPhone's is three)
                br, own = at_scale(pw, scale, R.engine)
                s = opened(ed, br, color_scheme=th, **own)
                still(line(line(s, ACROSS, "#ff6f91"), WAVE))
                ink, pts = s.pg.evaluate(INK), s.pg.evaluate(ALONG, [s.cv, s.dots])
                u, r = goes(s, s.un), goes(s, s.re)
                for what, g, up in (("taken back", u, False), ("put back", r, True)):
                    at, broken, n = walk(g, pts, up)
                    way = "comes from its beginning to its end, as it was drawn" if up else "goes from its end to its beginning"
                    check(f"{ed[0]}, {th}, {scale} dots to a pixel: a line {what} {way}, all of it and never the other way, in about a quarter of a second", ordered(at, up) and broken == 0 and n >= 15 and 180 <= g["ms"] <= 390 and g["left"] == 0, json.dumps([at, broken, n, g["ms"], g["left"]]))
                    tip = TIP if MINE else 1200
                    check(f"{ed[0]}, {th}, {scale} dots to a pixel, {what}: every dot of every frame is as it was or as it will be, but for the line's own tip", 0 <= odd(g) <= tip, f"{odd(g)} dots of {g['was'].size}")
                n = pts and len(pts)
                check(f"{ed[0]}, {th}: the drawing itself has changed the moment it is pressed, both ways, and no more after", u["once"] == u["end"] and r["once"] == r["end"] and u["once"][0] == [ink[0] - n, ink[1] - 1] and r["once"][0] == ink, json.dumps([ink, n, u["once"], u["end"], r["once"], r["end"]]))
                check(f"{ed[0]}, {th}: put back, it is what it was, to the dot", over(gap(u["was"], r["is"]), 12) <= (0 if MINE else 60), str(over(gap(u["was"], r["is"]), 12)))      # (another engine lays a line drawn by hand and the same line laid whole a few dots apart)
                s.pg.evaluate("() => CLOCK.step(1000)")
                s.close()
                br.close()
            s = still(line(line(opened(ed), WAVE), SHORT))
            a, z = goes(s, s.un)["ms"], goes(s, s.un)["ms"]
            s.close()
            check(f"{ed[0]}: a long line takes longer than a short one, and neither of them long", 150 <= a < z - 30 and z <= 390, f"{a} ms, {z} ms")

    @R.part(2)
    def on_anything():
        def under(s, what):
            if what == "a grained paper":
                s.pg.evaluate("() => { if (typeof setCanvasGrain === 'function') setCanvasGrain('rough'); else { bgGrain = 'rough'; render(); } }")
            elif "photo" in what:
                q = s.pg.evaluate("() => [...document.querySelectorAll('input[type=file]')].filter((e) => /image/.test(e.accept))[0].id")
                s.pg.set_input_files("#" + q, {"name": "t.jpg", "mimeType": "image/jpeg", "buffer": busy()})
                s.pg.wait_for_function("() => { const e = document.getElementById('photoBgImg'); return e ? e.style.display !== 'none' && e.naturalWidth > 0 : !!(bgImageObj && bgImageObj.complete && bgImageObj.naturalWidth); }", polling=50)
                if "soft" in what:      # (asked again till it stays: a photo just come in begins sharp)
                    s.pg.wait_for_function("() => { const e = document.getElementById('photoBlur'), b = typeof undoStroke === 'function' ? photoBlur : photoBlur_; if (b === 24) return (window.SOFT = (window.SOFT || 0) + 1) > 12; window.SOFT = 0; e.value = 24; e.dispatchEvent(new Event('input', { bubbles: true })); return false; }", polling=60)
                    s.pg.evaluate("() => { const e = document.getElementById('photoOpacity'); e.value = 55; e.dispatchEvent(new Event('input', { bubbles: true })); }")      # (and a faint one: laid twice, or sharp under itself, it would be seen)
                s.pg.evaluate("() => { if (typeof openDrawer === 'function') openDrawer(null); else closePop(); }")
            s.pg.wait_for_timeout(400)

        br, own = at_scale(pw, 2, R.engine)
        for ed in (PAD, FLIP):
            for what in ("a grained paper", "a photo", "a soft photo", "a marker", "an eraser", "a wash"):
                if what == "a soft photo" and not MINE:
                    continue      # (an iPhone can't soften a photo in a canvas: below)
                s = opened(ed, br, **own)
                under(s, what)
                # (An eraser is drawn along what it takes, and a marker along a marker's line, both of them seen through: all of the line is a thing that could be wrong.)
                if what == "a marker":
                    s.pg.evaluate("() => SkriblBrush.setBrush('marker')")
                line(s, WAVE if what in ("an eraser", "a marker") else ACROSS, "#141414" if what == "a marker" else "#ff6f91")
                if what == "a wash":
                    s.pg.evaluate("() => SkriblBrush.setBrush('watercolor')")
                elif what == "an eraser":
                    s.pg.evaluate("() => setTool('eraser')")
                line(s, WAVE, "#ffe800" if what == "a marker" else "#7c5cff", 20 if what == "a wash" else 9)
                still(s)
                if what == "a wash":
                    s.pg.wait_for_timeout(2600)
                pts = s.pg.evaluate(ALONG, [s.cv, s.dots])
                u = goes(s, s.un, 2)
                if what == "a wash":
                    s.pg.wait_for_timeout(500)
                r = goes(s, s.re, 2)
                s.close()
                (p, x, k), (q, y, _) = walk(u, pts, False), walk(r, pts, True)
                way = ordered(p, False, 6) and ordered(q, True, 6) and x == y == 0 and k >= 15
                if what == "a wash":
                    soft = [sorted(over(ImageChops.darker(gap(f, g["was"]), gap(f, g["is"])), 9) for f in g["frames"])[len(g["frames"]) // 2] for g in (u, r)]
                    check(f"{ed[0]}, {what}: it goes and comes, thinning away over its own width, with no hard end to it, and nothing is left behind", p == sorted(p, reverse=True) and q == sorted(q) and p[0] >= .5 and q[0] <= .3 and p[-1] == 0 and q[-1] == 1 and min(soft) >= 1500 and u["left"] == r["left"] == 0, json.dumps([p, q, soft]))
                    continue
                n = [odd(u, FINE), odd(r, FINE)]      # (ink seen through ink, laid wrong, is only a shade off)
                check(f"{ed[0]}, {what}: taken back it goes from its end to its beginning, put back it comes, and every dot is as it was or as it will be", way and 0 <= max(n) <= (TIP if MINE else 1500), json.dumps([p, q, [x, y, k], n]))
        # Where a canvas can't soften a photo (Safari keeps that off), the Pad shows what it can, and what is laid over it is that: whatever is shown is what is copied.
        s = opened(PAD, br, more="delete CanvasRenderingContext2D.prototype.filter;", **own)
        under(s, "a soft photo")
        still(line(line(s, ACROSS, "#ff6f91"), WAVE))
        u, r = goes(s, s.un, 2), goes(s, s.re, 2)
        s.close()
        br.close()
        check("the Pad, a soft photo where a canvas can't soften one: a line runs back, and comes, over the photo as it is shown", min(len(u["frames"]), len(r["frames"])) >= 5 and 0 <= max(odd(u, FINE), odd(r, FINE)) <= (TIP if MINE else 1500), json.dumps([len(u["frames"]), odd(u, FINE), len(r["frames"]), odd(r, FINE)]))

    @R.part(3)
    def together():
        for ed in (PAD, FLIP):
            s = opened(ed)
            s.pg.evaluate("() => { document.querySelector('#mirrorSeg [data-mirror=\"lr\"], #mirrorSeg [data-axis], #tuneMirrorRow button:nth-of-type(2)').click(); }")
            on = s.pg.evaluate("() => SkriblMirror.active()")
            still(line(s, [(.44, .3), (.12, .24), (.2, .5), (.42, .66)]))
            n, two = s.pg.evaluate(INK), [s.pg.evaluate(ALONG, [s.cv, s.dots, i]) for i in (0, 1)]
            u = goes(s, s.un)
            s.close()
            (p, x, _), (q, y, _) = (walk(u, two[i], False) for i in (0, 1))
            check(f"{ed[0]}, with the mirror on: both halves of it go together, each as far as the other at every frame", on and n[1] == 2 and u["end"][0] == [0, 0] and ordered(p, False) and x == y == 0 and max(abs(v - w) for v, w in zip(p, q)) <= .06, json.dumps([on, n, u["end"][0], p, q]))
        got = {}
        for ed in (PAD, FLIP):
            s = line(line(opened(ed), SHORT), [(.3, .1), (.36, .2)])
            s.pg.evaluate("() => { SkriblMirror.setMode('both'); document.querySelector('#flipChip, #toast') && (document.querySelector('#flipChip, #toast').textContent = ''); }")
            line(s, [(.12, .24), (.2, .44)])
            a = [s.pg.evaluate(INK)[1]]
            for q in (s.un, s.re, s.un, s.un, s.re, s.re):
                press(s, q)
                a.append(s.pg.evaluate(INK)[1])
            got[ed[0]] = [a, s.pg.evaluate("() => (document.querySelector('#flipChip') || { textContent: '' }).textContent.trim()")]
            s.close()
        check("one line is one Undo and one Redo in both, however many times the mirror drew it, and nothing is said of it", all(v == [[6, 2, 6, 2, 1, 2, 6], ""] for v in got.values()), json.dumps(got))
        s = opened(FLIP)
        ring = [(.5 + .26 * math.cos(i / 30 * 6.2832), .45 + .26 * math.sin(i / 30 * 6.2832)) for i in range(31)]
        line(s, ring)
        s.pg.evaluate("() => { setTool('fill'); color = '#ff6f91'; }")
        r = paper(s)
        s.pg.mouse.click(r["x"] + r["width"] * .5, r["y"] + r["height"] * .45)
        s.pg.wait_for_function("() => frame().strokeGroups.length > 20", polling=30)
        s.pg.evaluate("() => setTool('pen')")
        still(s)
        n, g = s.pg.evaluate(INK), goes(s, s.un)
        m = s.pg.evaluate(INK)
        s.close()
        a = gap(g["was"], g["is"]).load()
        w, h = g["was"].size
        down = [y for y in range(0, h, 4) if a[w // 2, y] > 60]
        full = []
        for f in g["frames"]:
            q = gap(f, g["was"]).load()
            here = [i for i, y in enumerate(down) if q[w // 2, y] < 40]
            full.append([max(here or [0]) + 1, len(here)])
        check("Flip, a Fill, one press: it drains from the last of it laid to the first, all in the time a long line takes", m[1] == 1 and n[1] > 20 and len(full) >= 8 and all(v[1] >= (v[0] - 1) * .9 for v in full) and all(a_[0] >= z[0] for a_, z in zip(full, full[1:])) and full[-1][0] <= len(down) * .2 and g["ms"] <= 390, json.dumps([n, m, full, len(down), g["ms"]]))
        # What is no line.
        got = {}
        for ed in (PAD, FLIP):
            s = still(line(line(opened(ed), ACROSS, "#ff6f91"), WAVE))
            s.pg.evaluate("() => { const r = typeof _recolor !== 'undefined' ? _recolor : SkriblPadRecolor; color = '#19b46b'; r.arm(); }")
            p = s.pg.evaluate(ALONG, [s.cv, 1])[12]
            r = paper(s)
            s.pg.mouse.click(r["x"] + p[0], r["y"] + p[1])
            s.pg.wait_for_timeout(700)
            inks = "() => (typeof undoStroke === 'function' ? frame().strokes : strokes).slice(-1)[0].color"
            green = s.pg.evaluate(inks)
            s.pg.evaluate("() => { const r = typeof _recolor !== 'undefined' ? _recolor : SkriblPadRecolor; r.disarm(); }")
            s.pg.mouse.move(3, 3)
            s.pg.wait_for_timeout(300)
            press(s, s.un)
            got[ed[0]] = [green, s.pg.evaluate(inks), s.pg.evaluate(OVER)]
            s.close()
        check("a colour taken back is no line: it changes as it did, and nothing runs", all(v[0].lower() == "#19b46b" and v[1].lower() == "#7c5cff" and v[2] == 0 for v in got.values()), json.dumps(got))

    @R.part(4)
    def nobody_waits():
        lines = [[(.1 + .1 * i, .25), (.16 + .1 * i, .7)] for i in range(7)]
        for ed in (PAD, FLIP):
            s = opened(ed)
            if ed is FLIP:      # (a flip of one page has nothing to play)
                s.pg.evaluate("() => { document.getElementById('addblank').click(); go(0); }")
            for p in lines:
                line(s, p)
            still(s)
            n = s.pg.evaluate(INK)[1]
            s.pg.evaluate("() => CLOCK.hold()")
            left, most = [], 0
            for _ in range(5):
                press(s, s.un)
                left.append(s.pg.evaluate(INK)[1])
                step(s, 40)
                most = max(most, s.pg.evaluate(OVER))
            for _ in range(16):
                step(s, 40)
            quick, on = shot(s), s.pg.evaluate(OVER)
            check(f"{ed[0]}: five presses in a fifth of a second take back five lines, each going in its own time, and then nothing is over the drawing", left == [n - 1 - i for i in range(5)] and most >= 3 and on == 0, json.dumps([n, left, most, on]))
            for _ in range(5):
                press(s, s.re)
                step(s, 700)
            back = s.pg.evaluate(INK)[1]
            whole = shot(s)
            for _ in range(5):
                press(s, s.un)
                step(s, 700)
            check(f"{ed[0]}: ...and it is the drawing that five slow ones leave", back == n and over(gap(quick, shot(s)), 12) == 0, str([back, over(gap(quick, shot(s)), 12)]))
            for _ in range(5):
                press(s, s.re)
                step(s, 700)
            # Taken back and put back at once.
            press(s, s.un)
            step(s, 60)
            press(s, s.re)
            step(s, 30)
            some = s.pg.evaluate(OVER)
            step(s, 700)
            check(f"{ed[0]}: put back while it was still going, it is all there", some >= 1 and s.pg.evaluate(OVER) == 0 and over(gap(whole, shot(s)), 12) == 0, str([some, over(gap(whole, shot(s)), 12)]))
            # The Pad's first Undo of a take that began on something, pressed before that picture is unpacked: a slow phone's. (Blank paper has none since Jan 1; an older drawing does.)
            if ed is PAD:
                s.close()
                s = opened(ed, more="const I = window.RealImage = window.Image; window.Image = function () { const i = new I(), at = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src'); let f = null; Object.defineProperty(i, 'onload', { get: () => f, set: (g) => { f = g; } }); Object.defineProperty(i, 'src', { get: () => at.get.call(i), set: (v) => { i.addEventListener('load', () => { window.LATE = (window.LATE || 0) + 1; (window.WAITING = window.WAITING || []).push(() => f && f.call(i)); }); at.set.call(i, v); } }); return i; };")
                s.pg.evaluate("() => { preRecordSnapshot = drawingPixels().toDataURL(); }")
                still(line(s, WAVE))
                s.pg.wait_for_function("() => (window.LATE || 0) > 0", polling=20)
                pts = s.pg.evaluate(ALONG, [s.cv, s.dots])
                s.pg.evaluate("() => CLOCK.hold()")
                a, ims = shot(s), []
                press(s, s.un)
                for i in range(30):
                    if i == 4:      # (unpacked, and the canvas painted, before a frame: as every paint has its frame's turn first)
                        s.pg.evaluate("() => { WAITING.forEach((f) => f()); WAITING = []; window.Image = RealImage; }")
                    step(s, 1000 / 60)
                    ims.append(shot(s))
                for _ in range(8):
                    step(s, 50)
                at, broken, k = walk({"was": a, "is": shot(s), "frames": ims}, pts, False)
                s.close()
                check("the Pad: its first Undo, the canvas not yet painted: the line is whole till it is, and then it runs back, with no jump", k >= 15 and broken == 0 and at[:4] == [1.0] * 4 and at[-1] == 0 and max(x - y for x, y in zip(at, at[1:])) <= .3 and len([v for v in at if 0 < v < 1]) >= 8, json.dumps([k, broken, at]))
                s = opened(ed)
                for p in lines:
                    line(s, p)
                still(s)
                s.pg.evaluate("() => CLOCK.hold()")
            # A line begun while one is going back.
            r = paper(s)
            press(s, s.un)
            step(s, 50)
            going = s.pg.evaluate(OVER)
            s.pg.mouse.move(r["x"] + r["width"] * .74, r["y"] + r["height"] * .3)
            s.pg.mouse.down()
            now = s.pg.evaluate(OVER)
            for i in range(1, 12):
                s.pg.mouse.move(r["x"] + r["width"] * (.74 - i * .05), r["y"] + r["height"] * (.3 + i * .03))
            mid = shot(s)
            s.pg.mouse.up()
            s.pg.mouse.move(3, 3)
            step(s, 600)
            check(f"{ed[0]}: a line begun while one is going back is whole from its first dot, and nothing is over it", going == 1 and now == 0 and s.pg.evaluate(INK)[1] == n and over(gap(mid, shot(s)), 90) <= 900, json.dumps([going, now, s.pg.evaluate(INK)[1], over(gap(mid, shot(s)), 90)]))
            got = {}
            for how in ("a replay", "a page out of sight") + (("another page",) if ed is FLIP else ("another drawing",)):
                press(s, s.un)
                step(s, 40)
                a = s.pg.evaluate(OVER)
                if how == "a replay":
                    s.pg.evaluate("() => { const r = document.getElementById('recordBtn'); if (r && !finishedRecording) r.click(); }")
                    s.pg.evaluate("() => document.querySelector('#playBtn, #play').click()")
                    for _ in range(5):
                        step(s, 8)
                        if s.pg.evaluate("() => playing"):
                            break
                elif how == "a page out of sight":
                    s.pg.evaluate("() => document.dispatchEvent(new Event('visibilitychange'))")
                elif how == "another page":
                    s.pg.evaluate("() => document.getElementById('addblank').click()")
                else:
                    s.pg.evaluate("() => { strokes = strokes.slice(); }")
                step(s, 17)
                got[how] = [a, s.pg.evaluate(OVER)]
                if how == "a replay":
                    s.pg.evaluate("() => { if (playing) document.querySelector('#playBtn, #play').click(); }")
                    step(s, 400)
                press(s, s.re) if how != "another page" else None
                step(s, 700)
            s.close()
            check(f"{ed[0]}: a replay, a page out of sight, {'another page' if ed is FLIP else 'another drawing on the paper'}: what was going is gone", all(v[0] >= 1 and v[1] == 0 for v in got.values()), json.dumps(got))

    @R.part(5)
    def held():
        def finger(s):
            cdp = s.ctx.new_cdp_session(s.pg)

            def touch(kind, x=0, y=0):
                cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [] if kind in ("touchEnd", "touchCancel") else [{"x": x, "y": y, "id": 1}]})
            return touch

        def middle(s, q):
            r = s.pg.evaluate("(q) => { const r = document.querySelector(q).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", q)
            return r

        rows = [[(.08 + .05 * i, .3), (.1 + .05 * i, .42)] for i in range(16)]
        n = "() => (typeof undoStroke === 'function' ? frame() : { strokeGroups }).strokeGroups.length"
        HEARD = "(q) => { window.PRESSES = []; document.querySelector(q).addEventListener('click', () => PRESSES.push(performance.now())); }"
        for ed in (PAD, FLIP):
            s = opened(ed, clock=False)
            for p in rows:
                line(s, p, size=5)
            still(s)
            if MINE:
                touch = finger(s)
                down, up = (lambda q: touch("touchStart", *middle(s, q))), (lambda: touch("touchEnd"))
            else:      # (another engine's finger is a mouse here: Playwright has no other that stays down)
                down, up = (lambda q: (s.pg.mouse.move(*middle(s, q)), s.pg.mouse.down())), (lambda: s.pg.mouse.up())
            s.pg.evaluate(HEARD, s.un)
            down(s.un)
            s.pg.wait_for_function("() => PRESSES.length >= 7", polling=20)
            turned = s.pg.evaluate(TURN, s.un)
            up()
            a = s.pg.evaluate(n)
            s.pg.wait_for_timeout(700)
            z, rest = s.pg.evaluate(n), s.pg.evaluate(TURN, s.un)
            check(f"{ed[0]}: lifted, it stops, and the lift is not one more; the arrow, turned all the while, is as it was", 16 - z <= 8 and a - z <= 1 and turned <= -20 and rest == 0, json.dumps([a, z, turned, rest]))
            (s.pg.locator(s.un).tap if s.touch else s.pg.locator(s.un).click)()
            s.pg.wait_for_timeout(200)
            check(f"{ed[0]}: and the next press is one line, not lost to the hold before it", s.pg.evaluate(n) == z - 1, json.dumps([z, s.pg.evaluate(n)]))
            down(s.re)
            s.pg.wait_for_function("() => document.querySelector('#redoBtn, #redo').disabled", polling=20)
            s.pg.wait_for_timeout(300)
            up()
            s.pg.wait_for_timeout(500)
            check(f"{ed[0]}: a finger kept on Redo puts back all there is, and stops", s.pg.evaluate(n) == 16 and s.pg.evaluate(TURN, s.re) == 0, json.dumps([s.pg.evaluate(n), s.pg.evaluate(TURN, s.re)]))
            # (A button gone grey under the finger hears no click as it is lifted: so there was none to leave out, and the next one is somebody's.)
            (s.pg.locator(s.un).tap if s.touch else s.pg.locator(s.un).click)()
            s.pg.wait_for_timeout(200)
            check(f"{ed[0]}: nor is the press after one that ended by itself", s.pg.evaluate(n) == 15, str(s.pg.evaluate(n)))
            down(s.un)
            s.pg.wait_for_function(f"() => ({n})() === 0", polling=20)
            s.pg.wait_for_timeout(500)
            up()
            s.pg.wait_for_timeout(500)
            st = s.pg.evaluate("() => { const t = document.getElementById('paperTray'), f = document.getElementById('paperBtn'); return [t.hidden, getComputedStyle(f).visibility, document.querySelectorAll('.take-back').length]; }")
            check(f"{ed[0]}: with nothing left it stops there, and the lift doesn't open the papers that are in its place", st == [True, "visible", 0] and s.pg.evaluate(n) == 0, json.dumps([st, s.pg.evaluate(n)]))
            if MINE:
                (s.pg.locator(s.re).tap if s.touch else s.pg.locator(s.re).click)()
                s.pg.wait_for_timeout(500)
                x, y = middle(s, s.re)
                touch("touchStart", x, y)
                s.pg.wait_for_function(f"() => ({n})() >= 4", polling=20)
                for i in range(1, 9):
                    touch("touchMove", x, y - i * 8)
                s.pg.wait_for_timeout(60)
                a = s.pg.evaluate(n)
                s.pg.wait_for_timeout(500)
                z = s.pg.evaluate(n)
                touch("touchEnd")
                s.pg.wait_for_timeout(300)
                check(f"{ed[0]}: slid off it, the finger has let it go", 4 <= a == z == s.pg.evaluate(n) < 16, json.dumps([a, z, s.pg.evaluate(n)]))
            s.close()
            # When it goes on, by the page's own clock, ours to hold: whatever this machine is doing.
            s = opened(ed)
            for p in rows:
                line(s, p, size=5)
            still(s)
            s.pg.evaluate("() => CLOCK.hold()")
            s.pg.evaluate(HEARD, s.un)
            t0 = s.pg.evaluate("() => performance.now()")
            s.pg.mouse.move(*middle(s, s.un))
            s.pg.mouse.down()
            for _ in range(200):
                step(s, 10)
                if len(s.pg.evaluate("() => PRESSES")) >= 8:
                    break
            t = s.pg.evaluate("(t0) => PRESSES.map((v, i) => Math.round(v - (i ? PRESSES[i - 1] : t0)))", t0)
            s.pg.mouse.up()
            left = s.pg.evaluate(n)
            s.close()
            check(f"{ed[0]}: a finger kept on Undo waits a little, then goes on, a line after a line, and quicker as it goes", len(t) == 8 and 380 <= t[0] <= 480 and max(t[1:]) <= 220 and all(x >= y for x, y in zip(t[1:], t[2:])) and t[1] - t[-1] >= 40 and t[-1] >= 80 and left == 8, json.dumps([t, left]))
            # By the page's own clock too. (By this machine's, a busy one had brought back every line there was before the mouse had slid off. Main, Jan 2.)
            s = opened(ed, **DESK)
            for p in rows:
                line(s, p, size=5)
            still(s)
            s.pg.evaluate("() => CLOCK.hold()")
            s.pg.mouse.move(*middle(s, s.un))
            s.pg.mouse.down()

            def until(far):
                for _ in range(200):
                    step(s, 10)
                    if far(s.pg.evaluate(n)):
                        break
            until(lambda left_: left_ <= 8)
            s.pg.mouse.up()
            a = s.pg.evaluate(n)
            step(s, 500)
            got = [a, s.pg.evaluate(n)]
            # (A finger that slides is the browser's own to end: it takes it for a scroll. A mouse is ours.)
            x, y = middle(s, s.re)
            s.pg.mouse.move(x, y)
            s.pg.mouse.down()
            until(lambda left_: left_ >= got[1] + 3)
            s.pg.mouse.move(x + 6, y - 64, steps=6)
            got.append(s.pg.evaluate(n))
            for _ in range(30):      # (a step at a time: its arrow sets out for home in the first of them)
                step(s, 20)
            got += [s.pg.evaluate(n), s.pg.evaluate(TURN, s.re)]
            s.pg.mouse.up()
            check(f"{ed[0]}, on a computer: a mouse kept on it goes on too, and lets go; and slid off it, it has let go before it is lifted", 16 - a >= 4 and a - got[1] <= 1 and got[2] == got[3] < 16 and got[4] == 0, json.dumps(got))
            s.close()
            # Its card.
            if not MINE:
                continue
            s = opened(ed, clock=False, more="window.__skriblLearnForce = true;")
            for p in rows[:9]:
                line(s, p, size=5)
            touch = finger(s)
            card = "() => { const c = document.querySelector('.lc-card'); return c && c.getClientRects().length ? c.querySelector('.lc-t').textContent.trim() : ''; }"
            got = {}
            for q, why in ((s.re, "Redo, grey"), (s.un, "Undo, with nine lines to take back")):
                was = s.pg.evaluate(n)
                touch("touchStart", *middle(s, q))
                s.pg.wait_for_timeout(900)
                got[why] = [s.pg.evaluate(card), was - s.pg.evaluate(n)]
                touch("touchEnd")
                s.pg.wait_for_timeout(350)
                s.pg.evaluate("() => SkriblLearnCard.close()")
                s.pg.wait_for_timeout(200)
            s.pg.evaluate("() => SkriblLearnCard.tags(true)")
            s.pg.evaluate("() => [...document.querySelectorAll('.lc-tag')].filter((e) => e.textContent.trim() === 'Undo')[0].click()")
            s.pg.wait_for_timeout(500)
            got["from its name"] = [s.pg.evaluate(card), s.pg.evaluate("() => { const c = document.querySelector('.lc-card'); return c ? c.innerText.includes('It keeps going') : false; }")]
            s.close()
            check(f"{ed[0]}: a grey one held opens its card; one that has something to do does it; and the card is under its name, saying what a hold does", got["Redo, grey"] == ["Redo", 0] and got["Undo, with nine lines to take back"][0] == "" and got["Undo, with nine lines to take back"][1] >= 2 and got["from its name"] == ["Undo", True], json.dumps(got))

    @R.part(6)
    def without():
        for ed in (PAD, FLIP):
            s = opened(ed, clock=False, **{**PHONE, "reduced_motion": "reduce"})
            for i in range(8):
                line(s, [(.1 + .08 * i, .3), (.14 + .08 * i, .5)], size=5)
            s.pg.evaluate("() => { window.RAN = 0; new MutationObserver((r) => r.forEach((q) => q.addedNodes.forEach((e) => { if (e.classList && e.classList.contains('take-back')) RAN++; }))).observe(document.body, { childList: true, subtree: true }); }")
            press(s, s.un)
            s.pg.wait_for_timeout(60)
            t = s.pg.evaluate(TURN, s.un)
            r = s.pg.evaluate("(q) => { const r = document.querySelector(q).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", s.un)
            s.pg.mouse.move(*r)
            s.pg.mouse.down()
            s.pg.wait_for_timeout(1300)
            s.pg.mouse.up()
            n = s.pg.evaluate(INK)[1]
            ran = s.pg.evaluate("() => RAN")
            s.close()
            check(f"{ed[0]}, no motion wanted: a line taken back is gone, nothing runs and nothing turns, and a hold still goes on", t == 0 and ran == 0 and n <= 4, json.dumps([t, ran, n]))
            # The file never comes.
            s = opened(ed, clock=False, more="window.__skriblLearnForce = true;", before=lambda s: s.pg.route("**/takeback.js*", lambda r: r.abort()))
            for i in range(4):
                line(s, [(.1 + .08 * i, .3), (.14 + .08 * i, .5)], size=5)
            s.pg.wait_for_timeout(1500)
            press(s, s.un)
            a = s.pg.evaluate(INK)[1]
            s.pg.wait_for_timeout(100)
            got = [s.pg.evaluate("() => typeof window.SkriblTakeBack"), a]
            press(s, s.re)
            got.append(s.pg.evaluate(INK)[1])
            if MINE:
                cdp = s.ctx.new_cdp_session(s.pg)
                r = s.pg.evaluate("(q) => { const r = document.querySelector(q).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", s.un)
                cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": r[0], "y": r[1], "id": 1}]})
                s.pg.wait_for_timeout(900)
                got += [s.pg.evaluate("() => { const c = document.querySelector('.lc-card'); return c && c.getClientRects().length ? c.querySelector('.lc-t').textContent.trim() : ''; }"), s.pg.evaluate(INK)[1]]
                cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
            s.close()
            check(f"{ed[0]}, the file lost on a weak signal: Undo and Redo are what they were, and a finger kept on Undo has its card", got == ["undefined", 3, 4] + (["Undo", 4] if MINE else []), json.dumps(got))
            s = opened(ed, clock=False, more="(() => { let v; Object.defineProperty(window, '__skriblBoot', { configurable: true, get: () => v, set: (x) => { v = x; window.UP = window.UP || performance.now(); } }); })();")
            at = s.pg.evaluate("() => [Math.round(UP), Math.round(performance.getEntriesByType('resource').filter((e) => /takeback/.test(e.name))[0].startTime)]")
            s.close()
            check(f"{ed[0]}: it is asked for once the editor can be drawn on, and never before", at[1] > at[0], json.dumps(at))

    @R.part(7)
    def not_kept():
        for ed in (PAD, FLIP):
            s = still(line(line(opened(ed), ACROSS, "#ff6f91"), WAVE))
            kept = "() => JSON.stringify((typeof serializeFlip === 'function' ? serializeFlip({}) : serializeSkribl()).frames[0], (k, v) => k === 'thumbnail' || k === 'thumbnailLarge' ? undefined : v)"
            s.pg.evaluate("() => CLOCK.hold()")
            a = s.pg.evaluate(kept)
            press(s, s.un)
            mid = s.pg.evaluate(kept)
            step(s, 60)
            going, half = s.pg.evaluate(OVER), s.pg.evaluate(kept)
            step(s, 900)
            end = s.pg.evaluate(kept)
            press(s, s.re)
            step(s, 60)
            z = s.pg.evaluate(kept)
            s.close()
            check(f"{ed[0]}: what is kept and posted has nothing of it: the same at the press, on the way and after, and put back it is what it was to the letter", going == 1 and mid == half == end != a and z == a and "take" not in a, json.dumps([going, len(a), len(mid), mid == half, half == end, z == a]))

R.end(8)
