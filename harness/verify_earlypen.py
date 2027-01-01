#!/usr/bin/env python3
"""The pen is there as soon as the paper is (FUTURE.md 6bo, 5, and 6ay, 30).

WHAT WAS LOST. The paper is in the page before any script of ours, and what hears a pen on it is one of the last of a hundred and
more files. Measured on Dec 31 on a first open: a second on a quick phone, two on an ordinary one, four and more on a slow line, in
which a line drawn was no line: nothing showed under the finger, and nothing was kept.

THE PROMISE. A few lines in the page itself (_skribl_early_pen.html) draw it as it is drawn, and hand every press, move and lift to
the real pen as it comes, each at its own time. So here the editor's own file is HELD BACK BY A SWITCH (never by a slow line, which is
another length on every machine), a finger draws on the paper there is, and the file is let go:

  1. IT SHOWS AS IT IS DRAWN, in the pen's own colour, read off the screen along the finger's path, and the words on the empty paper go;
  2. IT IS THE SAME LINE when the real pen has it: as many lines, every point where the finger went, and the one picture laid on the
     other (its width and its colour are the pen's own: KEEP IN STEP, in the file);
  3. AT ITS OWN TIME: the recording's times are the screen's, line by line and between them; and a page that was busy, and heard a
     finger late and all at once, still has it evenly;
  4. A LINE STILL UNDER THE FINGER goes on, one line, with no gap;
  5. it is a drawing like any other: recording, its clock counted from the first press; Undo takes back a line; saved by itself, and
     there after a reload. And the page's own clocks are its own again;
  6. THE PAGE GOES FIRST (a phone put away, a line that gave out, a reload): it is on the paper again at the next open, and handed on;
  7. OVER A HOST'S PAGE it is kept for the door it was opened for and for no other, and not at all where the host names none;
  8. TWO FINGERS ARE A PINCH, and the line the first of them began is no line; the paper is as it was;
  9. ONLY ON PAPER A NEW DRAWING WILL BE BEGUN ON: nothing is drawn, and nothing handed on, where a draft is on its way back, a host's
     drawing is coming in, somebody's is being drawn back on (its paper is their shape from the first frame), or it is the letter sheet;
 10. the other brushes: each at its own width and how see-through it is; watercolor kept and not shown; a stylus's press; a mouse's
     other button draws nothing.

AND THE BAR WITH IT (the same evening):
 11. WHOLE FROM THE FIRST FRAME: what it shows then is what it shows once everything has come, the pen's own picture in its button (an
     empty pill until its painter came) and Flip's chevron (Shape's picture stood there), dot for dot, light and dark, phone and desk;
 12. A BUTTON PRESSED TOO SOON IS PRESSED ONCE IT CAN ANSWER (_skribl_early_press.html): every button of the bar and the header, in both
     editors, ends where the same press ends on a page that is ready; it looks pressed meanwhile; whatever is touched after it takes its
     place, the paper too; and one that was answered already is not pressed twice.

THE FINGER is a real one (touch input through the browser's own protocol), and what shows is read off the screen's pixels, never off a
rect. Pad, Flip and the Pad in a host's page alike.

EARLYPEN_PART=shows,ground,time,under,drawing,gone,doors,pinch,coming,brushes,bar,press,deskpress,waits runs only those parts (for its breaks).
EARLYPEN_ENGINE=webkit asks the iPhone's engine (on GitHub's machines: this box has none), where the hand is a mouse's: two fingers and a
stylus are Chromium's protocol's to make, and those rows are left out and said so.
"""
import io
import json
import math
import os
import sys
import time

from assertions import make_check
import browsing

try:
    from PIL import Image, ImageChops
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence that a line drawn before the pen has come is kept.")
    raise SystemExit(77)

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
results = []
check = make_check(results, with_detail=True)
PART = [p for p in (os.environ.get("EARLYPEN_PART") or "").split(",") if p]
ENGINE = os.environ.get("EARLYPEN_ENGINE", "chromium")
# (A picture is taken of a page that is still loading, which is all this asks about: in the iPhone's engine Playwright would wait for its fonts first,
# and they are not done until it has loaded.)
os.environ.setdefault("PW_TEST_SCREENSHOT_NO_FONTS_READY", "1")
PEN = (124, 92, 255)       # the pen's own violet, #7c5cff
PHONE = dict(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True)
# name, address, the paper, the file that brings its pen, the words on the empty paper, its boot mark, what holds its lines
PLACES = {
    "the Pad": ("/skribl-pad", "canvas", "app.js", "canvasEmptyHint", "pad"),
    "Flip": ("/flip", "pad", "flip.js", "flipEmptyHint", "flip"),
    "the Pad over a host's page": ("/skribl-pad?compose=1", "canvas", "app.js", "canvasEmptyHint", "pad"),
}
LINES = """(k) => k === 'pad' ? { pts: strokes.map(p => [p.x, p.y, p.t, p.size, p.color]), groups: strokeGroups.slice(), now: currentStroke.length, w: getCanvasLogicalSize().width }
  : { pts: frames[idx].strokes.map(p => [p.x, p.y, p.t, p.size, p.color]), groups: frames[idx].strokeGroups.slice(), now: curCount, w: CW }"""
# What the screen gave the page: every press, move and lift, at the screen's own time.
SEEN = """(() => { const seen = window.__seen = []; for (const t of ['pointerdown', 'pointermove', 'pointerup'])
  addEventListener(t, e => { if (e.isTrusted) for (const o of (t === 'pointermove' && e.getCoalescedEvents && e.getCoalescedEvents().length ? e.getCoalescedEvents() : [e])) seen.push([t, o.timeStamp, o.clientX, o.clientY]); }, true); })()"""


def part(name):
    return not PART or name in PART


class Held:
    """A file held back by a switch: whatever asks for it waits until it is let go, however often it is asked for."""

    def __init__(self, page, pattern):
        self.shut, self.asked = True, []
        page.route(pattern, lambda r: self.asked.append(r) if self.shut else r.continue_())

    def go(self):
        self.shut = False
        waiting, self.asked = self.asked, []
        for r in waiting:
            r.continue_()


class Finger:
    """A hand on the paper: a real finger, or in another engine than Chromium its mouse."""

    def __init__(self, page, pid=1):
        self.pg, self.id = page, pid
        self.cdp = page.context.new_cdp_session(page) if ENGINE == "chromium" else None

    def say(self, kind, pts):
        if self.cdp:
            self.cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [{"x": x, "y": y, "id": i, "force": .5} for x, y, i in pts]})
        elif kind == "touchEnd":
            self.pg.mouse.up()
        else:
            self.pg.mouse.move(pts[0][0], pts[0][1])
            if kind == "touchStart":
                self.pg.mouse.down()

    def line(self, pts, gap=.016, lift=True):
        self.say("touchStart", [(*pts[0], self.id)])
        for p in pts[1:]:
            time.sleep(gap)
            self.say("touchMove", [(*p, self.id)])
        if lift:
            self.lift()

    def lift(self):
        self.say("touchEnd", [])


def waited(pg, cond, arg=None, timeout=20000):
    try:
        pg.wait_for_function(cond, arg=arg, timeout=timeout, polling=30)
        return True
    except Exception:  # noqa: BLE001 -- it never held: the row says so
        return False


PAPER = """(id) => { const c = document.getElementById(id); return document.documentElement.classList.contains('skribl-fit') && !!c && c.clientWidth > 100
  && performance.getEntriesByName('first-contentful-paint').length > 0 && getComputedStyle(c).visibility === 'visible'; }"""


def box(pg, cid):
    return pg.evaluate("(id) => { const c = document.getElementById(id), r = c.getBoundingClientRect(); return [r.left + c.clientLeft, r.top + c.clientTop, c.clientWidth, c.clientHeight]; }", cid)


def wave(b, u0, u1, v, n=34, high=.05, turns=1.5):
    """A line across the paper `b`, in its own fractions: a wave, as a hand draws one."""
    return [(b[0] + b[2] * (u0 + (u1 - u0) * i / (n - 1)), b[1] + b[3] * (v + high * math.sin(i / (n - 1) * 6.283 * turns))) for i in range(n)]


def shot(pg):
    return Image.open(io.BytesIO(pg.screenshot())).convert("RGB")


def along(im, pts, rgb=PEN, scale=2, tol=70):
    """How much of a path is in the pen's colour on the screen: the nearest of the nine dots round each point."""
    on = 0
    for x, y in pts:
        near = [im.getpixel((min(im.width - 1, max(0, round(x * scale) + i)), min(im.height - 1, max(0, round(y * scale) + j)))) for i in (-1, 0, 1) for j in (-1, 0, 1)]
        on += min(sum(abs(a - c) for a, c in zip(px, rgb)) for px in near) <= tol
    return on / len(pts)


def inked(im, b, rgb=PEN, scale=2, tol=150):
    """The dots of the paper in the pen's colour, as a set."""
    x0, y0, x1, y1 = (round(v * scale) for v in (b[0], b[1], b[0] + b[2], b[1] + b[3]))
    px = im.load()
    return {(x, y) for y in range(max(0, y0), min(im.height, y1)) for x in range(max(0, x0), min(im.width, x1)) if sum(abs(a - c) for a, c in zip(px[x, y], rgb)) <= tol}


def opened(br, place, hold=True, ctx=None, view=None, path=None, kept=None, query=""):
    """A page of `place` with its pen held back; on a phone, a real finger to draw with."""
    at, cid, js, _hint, _boot = PLACES[place]
    c = ctx or br.new_context(**(view or PHONE))
    pg = c.new_page()
    pg.add_init_script(SEEN)
    if kept:
        pg.add_init_script("(() => { if (!sessionStorage.__put) { sessionStorage.__put = 1; for (const [k, v] of %s) localStorage.setItem(k, v); } })()" % json.dumps(kept))
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    # (`hold="all"`: every script but the two the page lays itself out with, so the frame there is is the first one on any machine.)
    held = Held(pg, (lambda u: ".js" in u and not any(k in u for k in ("chromefit", "canvassizes"))) if hold == "all" else f"**/{js}*") if hold else None
    pg.goto(BASE + (path or at) + query, wait_until="commit")
    waited(pg, PAPER, cid)
    return c, pg, held, Finger(pg), errs


def pen_here(pg, place):
    """The editor's own pen has come, and everything after it."""
    return waited(pg, "(b) => !!(window.__skriblBoot && window.__skriblBoot[b]) && !window.SkriblEarly && performance.getEntriesByType('navigation')[0].domContentLoadedEventEnd > 0", PLACES[place][4])


def summarise_and_exit():
    bad = [r for r in results if not r[0]]
    print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed" + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
    sys.exit(1 if bad else 0)


with sync_playwright() as p:
    # (THE EDGES OF THE LETTERS ARE THE MACHINE'S. On an ordinary screen Chromium smooths them in color, and stops as the drawing's surface gets a layer of its
    # own: the words under the Pad's tools were 971 dots apart on GitHub's machines, and had not moved. This asks what the page does, so that is off.)
    b = getattr(p, ENGINE).launch(args=["--disable-lcd-text"] if ENGINE == "chromium" else [])

    if part("shows"):
        for name, (_at, cid, _js, hint, key) in PLACES.items():
            print(f"\n{name}: a line drawn before its pen has come")
            c, pg, held, f, errs = opened(b, name)
            r = box(pg, cid)
            before = shot(pg)
            one, two = wave(r, .14, .84, .26), wave(r, .2, .8, .5, turns=1)
            f.line(one[:18], lift=False)
            pg.wait_for_timeout(60)
            mid = shot(pg)
            for q in one[18:]:
                time.sleep(.016)
                f.say("touchMove", [(*q, 1)])
            f.lift()
            time.sleep(.35)
            f.line(two)
            pg.wait_for_timeout(450)          # (and the words' own fade)
            early = shot(pg)
            words = pg.evaluate("(h) => +getComputedStyle(document.getElementById(h)).opacity", hint)
            there = pg.evaluate("() => !!window.SkriblEarly && !(window.__skriblBoot && (window.__skriblBoot.pad || window.__skriblBoot.flip))")
            check(f"{name}: it shows under the finger as it is drawn, in the pen's own colour, its pen's file not there yet",
                  there and along(before, one) < .1 and along(mid, one[:16]) > .95 and along(mid, one[24:]) < .1,
                  f"none of it before ({along(before, one):.2f}); partway {along(mid, one[:16]):.2f} of what was drawn and {along(mid, one[24:]):.2f} of what was not yet")
            check(f"{name}: ...whole once it is lifted, a second line after it, and the words on the empty paper are gone",
                  along(early, one) > .97 and along(early, two) > .97 and words < .02, f"{along(early, one):.2f} and {along(early, two):.2f} of the two; the words at {words}")
            held.go()
            here = pen_here(pg, name)
            pg.wait_for_timeout(500)
            got = pg.evaluate(LINES, key)
            k = got["w"] / r[2]
            far = 0
            at = 0
            for g, path in zip(got["groups"], (one, two)):
                for x, y, *_ in got["pts"][at:at + g]:
                    far = max(far, min(math.hypot(x / k + r[0] - px, y / k + r[1] - py) for px, py in path))
                at += g
            check(f"{name}: as the pen comes it has both, each a line of its own, every point where the finger went",
                  here and len(got["groups"]) == 2 and min(got["groups"] or [0]) > 20 and far < 1.5, f"{got['groups']} points a line; the farthest {far:.2f}px from the finger's path")
            late = shot(pg)
            a, z = inked(early, r), inked(late, r)
            grown = {(x + i, y + j) for x, y in z for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)}
            off = len([q for q in a if q not in grown])
            room = [[min(q[0] for q in d), min(q[1] for q in d), max(q[0] for q in d), max(q[1] for q in d)] if d else [0] * 4 for d in (a, z)]
            check(f"{name}: and it is the same line: laid on one another the two are one, as wide and where it was",
                  len(a) > 3000 and abs(len(a) / max(1, len(z)) - 1) < .05 and off < len(a) * .01 and max(abs(u - v) for u, v in zip(*room)) <= 2,
                  f"{len(a)} dots in the pen's colour before, {len(z)} after ({len(a) / max(1, len(z)):.3f}); {off} of the first farther than two dots from the second; they reach {room[0]} and {room[1]}")
            left = pg.evaluate("() => ({ sheets: document.querySelectorAll('.early-ink').length, clock: /native code/.test(Function.prototype.toString.call(Date.now)), own: Object.prototype.hasOwnProperty.call(performance, 'now') })")
            check(f"{name}: nothing of the early pen is left: its sheet is gone, and the page's two clocks are its own",
                  left == {"sheets": 0, "clock": True, "own": False} and not errs, f"{left}; {errs[:2]}")
            c.close()

    if part("ground"):
        print("\nThe paper's own colour, from the first frame")
        for name in ("the Pad", "Flip"):
            cid = PLACES[name][1]
            for theme in ("light", "dark"):
                c, pg, held, f, errs = opened(b, name, kept=[["skribl_theme_v1", theme]])
                r = box(pg, cid)
                spots = [(r[0] + r[2] * u, r[1] + r[3] * v) for u, v in ((.1, .06), (.3, .25), (.1, .94), (.9, .94), (.5, .8))]
                was = shot(pg)
                held.go()
                pen_here(pg, name)
                pg.wait_for_timeout(700)
                now = shot(pg)
                pair = [[im.getpixel((round(x * 2), round(y * 2))) for x, y in spots] for im in (was, now)]
                far = max(sum(abs(a - z) for a, z in zip(p0, p1)) for p0, p1 in zip(*pair))
                check(f"{name}, {theme}: the paper a line is begun on is the colour it will be when its pen comes", far <= 3 and not errs, f"{pair[0][0]} then {pair[1][0]}; {errs[:2]}")
                px = was.load()
                ink = max(sum(abs(a - z) for a, z in zip(px[x, y], pair[0][0])) for x in range(round((r[0] + r[2] * .25) * 2), round((r[0] + r[2] * .75) * 2)) for y in range(round((r[1] + r[3] * .42) * 2), round((r[1] + r[3] * .58) * 2)))
                check(f"{name}, {theme}: ...and the words on it are in an ink that can be read on it, from the first frame", ink > 220, f"{ink} between its darkest and its paper")
                edge = [[im.getpixel((round(r[0] * 2) + k, round((r[1] + r[3] * .5) * 2))) for k in range(-8, 9)] for im in (was, now)]
                check(f"{name}, {theme}: ...and its edge is the edge it will have", max(sum(abs(a - z) for a, z in zip(p0, p1)) for p0, p1 in zip(*edge)) <= 12, f"from outside it in, {edge[0][5:12]} then {edge[1][5:12]}")
                c.close()

    if part("time"):
        for name, (_at, cid, _js, _hint, key) in PLACES.items():
            print(f"\n{name}: at its own time")
            c, pg, held, f, errs = opened(b, name)
            r = box(pg, cid)
            one, two = wave(r, .14, .84, .26), wave(r, .2, .8, .5)
            f.line(one, gap=.03)
            time.sleep(.6)
            f.line(two, gap=.012)
            # ...and one the page hears late, all of it at once, as it does while it is busy: each of its samples is made as its moment comes, and the
            # page is given them together. (The browser's own protocol waits for the page between two moves, so a finger of its making stops when the
            # page does, as no finger on a glass has ever done.)
            three = wave(r, .2, .8, .72)
            took = pg.evaluate("""async ([id, pts]) => { const cv = document.getElementById(id), P = (t, q, more) => new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 77,
                pointerType: 'touch', isPrimary: true, button: t === 'pointermove' ? -1 : 0, buttons: t === 'pointerup' ? 0 : 1, pressure: .5, clientX: q[0], clientY: q[1], ...more });
              cv.dispatchEvent(P('pointerdown', pts[0])); const t0 = performance.now(), late = [];
              for (const q of pts.slice(1)) { await new Promise(ok => setTimeout(ok, 14)); late.push(P('pointermove', q)); }
              const end = pts[pts.length - 1], all = P('pointermove', end); all.getCoalescedEvents = () => late; cv.dispatchEvent(all); cv.dispatchEvent(P('pointerup', end)); return performance.now() - t0; }""", [cid, three])
            seen = pg.evaluate("() => { let down = false; return window.__seen.filter(e => { if (e[0] === 'pointerdown') down = true; if (e[0] === 'pointerup') down = false; return down; }); }")      # (a mouse moves before it is down)
            held.go()
            pen_here(pg, name)
            pg.wait_for_timeout(300)
            got = pg.evaluate(LINES, key)
            k = got["w"] / r[2]
            # Each point of the first two beside the moment the screen gave the finger at that place.
            gs, ts = got["groups"], [q[2] for q in got["pts"]]
            zero, drift = None, [999]
            for x, y, t, *_ in got["pts"][:sum(gs[:2])]:
                sx, sy = x / k + r[0], y / k + r[1]
                ev = min(seen, key=lambda e: math.hypot(e[2] - sx, e[3] - sy))
                drift = drift if zero is not None else []
                zero = ev[1] - t if zero is None else zero
                drift.append(abs(ev[1] - t - zero))
            spans, gaps, i = [], [], 0
            for g in gs:
                if i:
                    gaps.append(ts[i] - ts[i - 1])
                spans.append(ts[i + g - 1] - ts[i])
                i += g
            steps = [ts[j + 1] - ts[j] for j in range(sum(gs[:2]), len(ts) - 1)]
            check(f"{name}: every point has the moment the screen gave it, line by line and between them",
                  len(gs) == 3 and max(drift) < 20 and spans[0] > 800 and gaps[0] > 500, f"{len(drift)} points, the farthest {max(drift):.0f} ms out; the lines took {[round(s) for s in spans[:2]]} ms, {round(gaps[0]) if gaps else None} between")
            check(f"{name}: ...and a page that was busy, and heard the finger late and all at once, has it evenly all the same",
                  len(steps) > 15 and max(steps) < 60 and abs(spans[-1] - took) < 40, f"{len(steps)} steps in the third line, the longest {max(steps or [0]):.0f} ms; {spans[-1] if spans else 0:.0f} ms long, and {took:.0f} in the making")
            check(f"{name}: no page errors", not errs, "; ".join(errs[:2]))
            c.close()

    if part("under"):
        for name, (_at, cid, _js, _hint, key) in PLACES.items():
            print(f"\n{name}: a line still under the finger as its pen comes")
            c, pg, held, f, errs = opened(b, name)
            r = box(pg, cid)
            one, two = wave(r, .14, .84, .26), wave(r, .1, .9, .55, n=90, turns=3)
            f.line(one)
            time.sleep(.2)
            f.line(two[:40], lift=False)
            held.go()
            here, i = False, 40
            # The finger keeps still while the pen comes, then goes on: nothing it has to wait for, and nothing it can outrun.
            here = pen_here(pg, name)
            mid = pg.evaluate(LINES, key)
            for q in two[40:]:
                time.sleep(.012)
                f.say("touchMove", [(*q, 1)])
            pg.wait_for_timeout(60)
            held_look = shot(pg)
            f.lift()
            pg.wait_for_timeout(250)
            got = pg.evaluate(LINES, key)
            at = got["groups"][0] if got["groups"] else 0
            second = got["pts"][at:]
            jump = max([math.hypot(q[0] - s[0], q[1] - s[1]) for s, q in zip(second, second[1:])] or [999])
            check(f"{name}: it goes on: one line from before its pen came to after, with no gap in it",
                  here and len(got["groups"]) == 2 and mid["now"] > 20 and got["groups"][1] > mid["now"] + 20 and jump < 30 and along(held_look, two) > .97,
                  f"{mid['now']} points of it as the pen came, {got['groups']} at the lift; the longest step {jump:.1f}; {along(held_look, two):.2f} of it on the screen; {errs[:2]}")
            c.close()

    if part("drawing"):
        print("\nThe Pad: a drawing like any other")
        c, pg, held, f, errs = opened(b, "the Pad")
        r = box(pg, "canvas")
        f.line(wave(r, .14, .84, .26))
        f.line(wave(r, .2, .8, .5))
        first = pg.evaluate("() => window.__seen.find(e => e[0] === 'pointerdown')[1]")
        time.sleep(1.2)
        held.go()
        pen_here(pg, "the Pad")
        pg.wait_for_timeout(250)
        st = pg.evaluate("(first) => ({ rec: recording, from: startTime - (Date.now() - performance.now()) - first, done: recordBtn.offsetParent !== null, clock: recTimer.textContent, undo: !undoBtn.disabled, paper: document.documentElement.classList.contains('on-paper') })", first)
        check("it is being recorded, its clock from the first press and not from the pen's coming, Done and Undo there and the papers' fan gone",
              st["rec"] and abs(st["from"]) < 25 and st["done"] and st["clock"] not in ("0:00", "") and st["undo"] and not st["paper"], str(st))
        kept = waited(pg, "() => /\"strokes\":\\[\\{/.test(localStorage.getItem('skribl_autosave_v1') || '')", timeout=6000)
        check("it is saved by itself, nothing pressed after", kept, str(kept))
        f.line(wave(r, .2, .8, .74))
        pg.wait_for_timeout(120)
        ts = [q[2] for q in pg.evaluate(LINES, "pad")["pts"]]
        check("every time in it is a whole number of milliseconds, as the Pad's are, those of a line drawn since among them (a long drawing is packed by it)",
              len(ts) > 90 and all(t == int(t) for t in ts) and ts == sorted(ts), f"{len(ts)} of them; {[t for t in ts if t != int(t)][:3]}")
        undone = []
        for _ in range(3):
            pg.evaluate("() => undoBtn.click()")
            undone.append(len(pg.evaluate(LINES, "pad")["groups"]))
        for _ in range(3):
            pg.evaluate("() => redoBtn.click()")
        back = pg.evaluate(LINES, "pad")
        check("Undo takes back one line at a time, those from before its pen came too, and Redo brings them back", undone == [2, 1, 0] and len(back["groups"]) == 3, f"{undone} lines left, then {back['groups']}")
        pg.wait_for_timeout(1700)
        pg.reload(wait_until="commit")
        there = waited(pg, "() => !!(window.__skriblBoot && window.__skriblBoot.pad) && typeof strokes !== 'undefined' && strokes.length > 0")
        again = pg.evaluate(LINES, "pad")
        check("...and after a reload it is there, once", there and len(again["groups"]) == 3 and not errs, f"{again['groups']}; {errs[:2]}")
        c.close()

        print("\nFlip: a page like any other")
        c, pg, held, f, errs = opened(b, "Flip")
        r = box(pg, "pad")
        f.line(wave(r, .14, .84, .26))
        f.line(wave(r, .2, .8, .5))
        held.go()
        pen_here(pg, "Flip")
        kept = waited(pg, "() => /\"strokes\":\\[\\{/.test(localStorage.getItem('skribl_flip_autosave_v1') || '')", timeout=8000)
        check("Flip: it is saved by itself, nothing pressed after", kept and len(pg.evaluate(LINES, "flip")["groups"]) == 2, str(kept))
        undone = []
        for _ in range(2):
            pg.evaluate("() => document.getElementById('undo').click()")
            undone.append(len(pg.evaluate(LINES, "flip")["groups"]))
        for _ in range(2):
            pg.evaluate("() => document.getElementById('redo').click()")
        back = pg.evaluate(LINES, "flip")
        check("Flip: Undo takes back one line at a time, and Redo brings them back", undone == [1, 0] and len(back["groups"]) == 2, f"{undone} lines left, then {back['groups']}")
        pg.wait_for_timeout(2600)
        pg.reload(wait_until="commit")
        there = waited(pg, "() => !!(window.__skriblBoot && window.__skriblBoot.flip) && typeof frames !== 'undefined' && frames[idx].strokes.length > 0")
        again = pg.evaluate(LINES, "flip")
        check("Flip: ...and after a reload it is there, once", there and len(again["groups"]) == 2 and not errs, f"{again['groups']}; {errs[:2]}")
        c.close()

    if part("gone"):
        # THE iPHONE'S ENGINE SAYS NOTHING OF ITS GOING to a page that is still loading (asked of it on Dec 31: no pagehide, no visibilitychange), which is
        # every page this is about: so what has been lifted is kept by then. Here that engine is played: the page is told nothing. And once as Chromium
        # has it, and as a phone put away has it everywhere: told, with a line still under the finger.
        for name in ("the Pad", "Flip"):
            for told in (False, True) if ENGINE == "chromium" else (False,):
                _at, cid, js, _hint, key = PLACES[name]
                how = "told that it is going, a line still under the finger" if told else "told nothing of its going"
                print(f"\n{name}: the page goes before its pen has come, {how}")
                c = b.new_context(**PHONE)
                if not told:
                    c.add_init_script("for (const k of ['pagehide', 'visibilitychange', 'unload', 'beforeunload']) { addEventListener(k, e => e.stopImmediatePropagation(), true); document.addEventListener(k, e => e.stopImmediatePropagation(), true); }")
                c, pg, held, f, errs = opened(b, name, ctx=c)
                r = box(pg, cid)
                one, two = wave(r, .14, .84, .26), wave(r, .2, .8, .5)
                f.line(one)
                time.sleep(.3)
                f.line(two[:25], lift=not told)
                pg.wait_for_timeout(80)
                pg.goto("about:blank")
                pg.close()
                # (A day goes by.)
                c.add_init_script("(() => { for (const k of Object.keys(localStorage)) if (/^skribl_early:/.test(k) && !sessionStorage.__aged) { sessionStorage.__aged = 1; localStorage.setItem(k, JSON.stringify(JSON.parse(localStorage.getItem(k)).map(q => ({ ...q, d: q.d - 864e5 })))); } })()")
                c, pg, held, f, errs = opened(b, name, ctx=c)
                fade = pg.evaluate("(h) => document.getElementById(h).getAnimations().length", PLACES[name][3])
                pg.wait_for_timeout(200)
                im = shot(pg)
                check(f"{name}, {how}: what was drawn is on the paper again at the next open, before its pen has come this time too, and no words over it",
                      along(im, one) > .95 and along(im, two[:24]) > .9 and not fade, f"{along(im, one):.2f} and {along(im, two[:24]):.2f} of the two lines")
                three = wave(r, .2, .8, .74)
                f.line(three)
                held.go()
                here = pen_here(pg, name)
                pg.wait_for_timeout(300)
                got = pg.evaluate(LINES, key)
                ts = [q[2] for q in got["pts"]]
                left = pg.evaluate("() => Object.keys(localStorage).filter(k => /early/.test(k))")
                check(f"{name}, {how}: ...and its pen has all three as it comes, the new one after the two, a day later and no day between them; and nothing is kept twice",
                      here and len(got["groups"]) == 3 and min(ts) >= 0 and max(ts) < 60000 and (key == "flip" or ts == sorted(ts)) and left == [] and not errs,
                      f"{got['groups']}; times {round(min(ts or [0]))} to {round(max(ts or [0]))}; left behind: {left}; {errs[:2]}")
                c.close()

    if part("doors"):
        print("\nOver a host's page: kept for what it was opened for")
        HOST = """<!doctype html><meta name=viewport content="width=device-width"><style>body{margin:0}iframe{border:0;width:402px;height:812px}</style><iframe id=f></iframe>
          <script src="/static/skribl/lib/composehost.js"></script><script>
          const q = new URLSearchParams(location.search), done = [];
          const pad = SkriblComposeHost.create({ editor: 'pad', frame: document.getElementById('f'), src: '/skribl-pad?compose=1', onDone: p => done.push(p) });
          if (q.get('door')) pad.keep(q.get('door'));
          if (q.get('back')) { const d = { version: 2, title: 'Hers', playbackMode: 'replay', canvasSize: { cssWidth: 707, cssHeight: 707 }, background: { color: '#ffffff' },
              strokes: [0, 1, 2, 3].map(i => ({ x: 200 + 90 * i, y: 300, color: '#111111', size: 6, t: i * 40, ...(i ? {} : { start: true }) })), strokeGroups: [4] };
            pad.underlay({ payload: d, first: 'Ana' }); } else pad.open();</script>"""

        def over(ctx, query, hold=True):
            pg = ctx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route(lambda u: "/a-host-of-ours" in u, lambda q: q.fulfill(status=200, body=HOST, headers={"Content-Type": "text/html"}))
            held = Held(pg, "**/app.js*") if hold else None
            pg.goto(BASE + "/a-host-of-ours" + query, wait_until="commit")
            waited(pg, "() => { const d = document.getElementById('f').contentDocument; return !!d && /skribl-pad/.test(d.URL) && d.documentElement.classList.contains('skribl-fit'); }")
            fr = pg.query_selector("#f").content_frame()
            waited(fr, "() => performance.getEntriesByName('first-contentful-paint').length > 0")
            return pg, fr, held, Finger(pg), errs

        INK = "() => { const i = document.querySelector('.early-ink'); if (!i) return 0; const d = i.getContext('2d').getImageData(0, 0, i.width, i.height).data; let n = 0; for (let k = 3; k < d.length; k += 4) if (d[k]) n++; return n; }"
        c = b.new_context(**PHONE)
        pg, fr, held, f, errs = over(c, "?door=ana/a+comment+on+12")
        r = box(fr, "canvas")
        f.line(wave(r, .14, .84, .26))
        pg.wait_for_timeout(80)
        drew = fr.evaluate(INK)
        pg.goto("about:blank")
        pg.close()
        got = {}
        for door in ("?door=ana/a+post", "", "?door=ana/a+comment+on+12"):
            pg, fr, held, f, errs = over(c, door)
            pg.wait_for_timeout(120)
            got[door] = fr.evaluate(INK)
            if door == "?door=ana/a+comment+on+12":
                held.go()
                waited(fr, "() => !!(window.__skriblBoot && window.__skriblBoot.pad) && typeof strokes !== 'undefined' && strokes.length > 0")
                laid = fr.evaluate(LINES, "pad")
                note = waited(pg, "() => Object.keys(localStorage).some(k => k.indexOf('skribl_kept:ana/a comment on 12/pad') === 0)", timeout=6000)
                left = pg.evaluate("() => Object.keys(localStorage).filter(k => /early/.test(k))")
            pg.goto("about:blank")
            pg.close()
        check("a line drawn for one thing, the page gone before its pen came, is back when it is opened for that again, and for nothing else",
              drew > 500 and got["?door=ana/a+comment+on+12"] > 500 and got["?door=ana/a+post"] == 0 and got[""] == 0, f"{drew} dots drawn; then {got}")
        check("...and its pen has it as it comes, and keeps it as that editor keeps what is drawn there", len(laid["groups"]) == 1 and note and left == [] and not errs, f"{laid['groups']}; kept: {note}; left behind: {left}; {errs[:2]}")
        pg, fr, held, f, errs = over(c, "")
        f.line(wave(r, .14, .84, .26))
        pg.wait_for_timeout(80)
        drew = fr.evaluate(INK)
        pg.goto("about:blank")
        kept = pg.context.pages and over(c, "")[0].evaluate("() => Object.keys(localStorage).filter(k => /early/.test(k))")
        check("where a host names nothing it is opened for, it is drawn as it is drawn and kept nowhere", drew > 500 and kept == [], f"{drew} dots; in the device's store: {kept}")
        c.close()

        # Drawing back on somebody: their paper, in their shape, from the first frame, and no pen on it until they are there.
        c = b.new_context(**PHONE)
        pg, fr, held, f, errs = over(c, "?back=1&door=ana/back")
        r = box(fr, "canvas")
        f.line(wave(r, .14, .84, .26))
        pg.wait_for_timeout(80)
        drew = fr.evaluate(INK)
        words = fr.evaluate("() => +getComputedStyle(document.getElementById('canvasEmptyHint')).opacity")
        held.go()
        waited(fr, "() => !!(window.SkriblDrawBack && window.SkriblDrawBack.state())")
        pg.wait_for_timeout(300)
        r2, lines = box(fr, "canvas"), fr.evaluate(LINES, "pad")
        check("drawing back on somebody, the paper is theirs from the first frame, their shape and no words on it, and nothing is drawn on it before they are there",
              abs(r[2] / r[3] - 1) < .01 and max(abs(x - y) for x, y in zip(r, r2)) < 1 and words < .02 and drew == 0 and lines["pts"] == [] and not errs,
              f"{[round(x) for x in r]} then {[round(x) for x in r2]}; the words at {words}; {drew} dots, {len(lines['pts'])} points; {errs[:2]}")
        c.close()

    if part("pinch") and ENGINE != "chromium":
        print("\nNOT ASKED OF THIS ENGINE: two fingers, and a stylus")
    elif part("pinch"):
        for name in ("the Pad", "Flip"):
            _at, cid, _js, hint, key = PLACES[name]
            print(f"\n{name}: two fingers before its pen has come")
            c, pg, held, f, errs = opened(b, name)
            r = box(pg, cid)
            one = wave(r, .2, .5, .4, n=14)
            f.line(one, lift=False)
            pg.wait_for_timeout(40)
            began = along(shot(pg), one)
            f.say("touchStart", [(*one[-1], 1), (r[0] + r[2] * .8, r[1] + r[3] * .7, 2)])
            for i in range(6):
                f.say("touchMove", [(one[-1][0] - i * 4, one[-1][1], 1), (r[0] + r[2] * .8 + i * 4, r[1] + r[3] * .7, 2)])
                time.sleep(.016)
            f.say("touchEnd", [])
            pg.wait_for_timeout(120)
            im = shot(pg)
            hid = pg.evaluate("(h) => document.getElementById(h).classList.contains('hidden')", hint)
            held.go()
            pen_here(pg, name)
            pg.wait_for_timeout(200)
            got = pg.evaluate(LINES, key)
            check(f"{name}: a pinch's first finger began no line: it goes from the paper, none is handed on, and the paper is an empty one's",
                  began > .9 and along(im, one) < .1 and not hid and got["pts"] == [] and not errs, f"{began:.2f} of it there, then {along(im, one):.2f}; {len(got['pts'])} points; {errs[:2]}")
            c.close()

    if part("coming"):
        print("\nNowhere a drawing is on its way")
        pts = [{"x": 100 + 30 * i, "y": 400, "color": "#111111", "size": 5, "t": 40 * i, **({"start": True} if not i else {})} for i in range(8)]
        draft = json.dumps({"version": 1, "writerId": "x", "savedAt": "2026-12-31T00:00:00.000Z", "strokes": pts, "strokeGroups": [8], "canvasSize": {"cssWidth": 531, "cssHeight": 944}, "background": {"color": "#f6f2ea"}})
        for say, kept in (("a draft noted beside its slot", [["skribl_autosave_v1", draft], ["skribl.shape.v1.pad", json.dumps({"w": 531, "h": 944, "pages": 1, "ink": True})]]), ("a draft with no note beside it", [["skribl_autosave_v1", draft]])):
            c, pg, held, f, errs = opened(b, "the Pad", kept=kept)
            r = box(pg, "canvas")
            one = wave(r, .14, .84, .26)
            f.line(one)
            pg.wait_for_timeout(60)
            on = along(shot(pg), one)
            held.go()
            waited(pg, "() => typeof strokes !== 'undefined' && strokes.length > 0")
            pen_here(pg, "the Pad")
            got = pg.evaluate(LINES, "pad")
            check(f"{say}: it comes back as it was, and nothing was drawn over it on the way", on < .1 and got["groups"] == [8] and not errs, f"{on:.2f} of a line on the paper; {got['groups']}; {errs[:2]}")
            c.close()
        for say, path in (("a draft the address asks for", "/skribl-pad?draft=none-such"), ("the letter sheet", "/skribl-pad?letters=1"), ("a tune for a gift", "/skribl-pad?compose=1&tune=1")):
            c, pg, held, f, errs = opened(b, "the Pad", path=path)
            there = pg.evaluate("() => ({ pen: !!window.SkriblEarly, early: document.getElementById('canvas').getAttribute('data-early') })")
            check(f"{say}: no early pen there", not there["pen"], str(there))
            c.close()

    if part("brushes"):
        print("\nThe other brushes, a stylus and a mouse")
        for name, kind in (("the Pad", "marker"), ("the Pad", "pencil"), ("Flip", "airbrush"), ("the Pad", "ink")):
            _at, cid, _js, _hint, key = PLACES[name]
            c, pg, held, f, errs = opened(b, name, kept=[["skribl_brush", kind]])
            r = box(pg, cid)
            x0, y0 = r[0] + r[2] * .2, r[1] + r[3] * .4
            line = [(x0 + i * 3, y0) for i in range(60)]
            f.line(line, gap=.012)
            pg.wait_for_timeout(60)
            sheet = pg.evaluate("""() => { const i = document.querySelector('.early-ink'); if (!i) return null; const d = window.devicePixelRatio, x = i.getContext('2d'); let wide = 0;
              const col = x.getImageData(Math.round(i.width * .4), 0, 1, i.height).data; for (let k = 3; k < col.length; k += 4) wide += col[k] / 255;
              return { wide: wide / d, seen: +i.style.opacity }; }""")
            held.go()
            pen_here(pg, name)
            want = pg.evaluate("(k) => { const P = window.SkriblBrush.PRESETS[k]; return { w: P.width, a: P.alpha, size: size }; }", kind)
            got = pg.evaluate(LINES, key)
            css = want["size"] * want["w"] * r[2] / got["w"]
            check(f"{name}, the {kind}: shown at that brush's own width and how see-through it is, and handed on to it",
                  bool(sheet) and abs(sheet["wide"] - css) < .35 and abs(sheet["seen"] - want["a"]) < .01 and len(got["groups"]) == 1 and not errs,
                  f"{sheet} beside {css:.2f}px at {want['a']}; {got['groups']}; {errs[:2]}")
            c.close()
        c, pg, held, f, errs = opened(b, "the Pad", kept=[["skribl_brush", "watercolor"]])
        r = box(pg, "canvas")
        one = wave(r, .2, .8, .4)
        f.line(one)
        pg.wait_for_timeout(80)
        none = pg.evaluate("() => !document.querySelector('.early-ink')")
        held.go()
        pen_here(pg, "the Pad")
        pg.wait_for_timeout(1200)
        got = pg.evaluate("() => ({ groups: strokeGroups.slice(), pen: strokes[0] && strokes[0].pen })")
        check("the Pad, watercolor: kept and not shown, for its paint is not known yet; and it is paint as the pen comes", none and len(got["groups"]) == 1 and got["pen"] == "water" and not errs, f"no sheet: {none}; {got}; {errs[:2]}")
        c.close()

        # A stylus: lighter and harder, its line thinner and thicker, before and after.
        if ENGINE == "chromium":
            c, pg, held, f, errs = opened(b, "the Pad")
            r = box(pg, "canvas")
            cdp = f.cdp
            y = r[1] + r[3] * .4
            xs = [r[0] + r[2] * (.15 + .7 * i / 59) for i in range(60)]
            press = [.1 + .9 * i / 59 for i in range(60)]
            cdp.send("Input.dispatchMouseEvent", {"type": "mousePressed", "x": xs[0], "y": y, "button": "left", "buttons": 1, "clickCount": 1, "pointerType": "pen", "force": press[0]})
            for x, fo in zip(xs[1:], press[1:]):
                time.sleep(.012)
                cdp.send("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": x, "y": y, "button": "left", "buttons": 1, "pointerType": "pen", "force": fo})
            cdp.send("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": xs[-1], "y": y, "button": "left", "buttons": 0, "clickCount": 1, "pointerType": "pen", "force": 0})
            pg.wait_for_timeout(60)
            WIDE = """(at) => { const i = document.querySelector('.early-ink'), d = window.devicePixelRatio, x = i.getContext('2d'); return at.map(u => { const col = x.getImageData(Math.round(i.width * u), 0, 1, i.height).data;
              let n = 0; for (let k = 3; k < col.length; k += 4) n += col[k] / 255; return n / d; }); }"""
            early = pg.evaluate(WIDE, [.2, .5, .8])
            held.go()
            pen_here(pg, "the Pad")
            got = pg.evaluate(LINES, "pad")
            k = r[2] / got["w"]
            final = [min(got["pts"], key=lambda q: abs(q[0] - u * got["w"]))[3] * k for u in (.2, .5, .8)]
            check("a stylus's press is in it: thin where it was light and thick where it was hard, as the pen has it after",
                  early[0] < early[1] < early[2] and max(abs(a - z) for a, z in zip(early, final)) < .4 and not errs, f"{[round(v, 2) for v in early]}px before, {[round(v, 2) for v in final]} after; {errs[:2]}")
            c.close()

        c, pg, held, f, errs = opened(b, "the Pad", view=dict(viewport={"width": 1280, "height": 820}, device_scale_factor=2))
        r = box(pg, "canvas")
        one, two = wave(r, .2, .8, .35), wave(r, .2, .8, .65)
        for path, button in ((one, "left"), (two, "right")):
            pg.mouse.move(*path[0])
            pg.mouse.down(button=button)
            for q in path[1:]:
                pg.mouse.move(*q)
            pg.mouse.up(button=button)
        pg.wait_for_timeout(80)
        im = shot(pg)
        held.go()
        pen_here(pg, "the Pad")
        got = pg.evaluate(LINES, "pad")
        check("a mouse on a desk: a line with its own button, and none with the other", along(im, one) > .97 and along(im, two) < .1 and len(got["groups"]) == 1 and not errs,
              f"{along(im, one):.2f} and {along(im, two):.2f} on the paper; {got['groups']}; {errs[:2]}")
        c.close()

    DESK = dict(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
    if part("bar"):
        print("\nThe bar, whole from the first frame")
        for name, bar in (("the Pad", ".toolbar"), ("Flip", ".flip-tools")):
            for theme in ("light", "dark"):
                for where, view in (("a phone", PHONE), ("a desk", DESK)):
                    c, pg, held, f, errs = opened(b, name, view=view, hold="all", kept=[["skribl_theme_v1", theme]])
                    pg.wait_for_timeout(350)
                    clip = pg.evaluate("(q) => { const r = document.querySelector(q).getBoundingClientRect(); return { x: 0, y: r.top, width: innerWidth, height: r.height }; }", bar)
                    was = Image.open(io.BytesIO(pg.screenshot(clip=clip))).convert("RGB")
                    held.go()
                    here = pen_here(pg, name)
                    waited(pg, "() => !document.querySelector('.pen-first') && !document.getAnimations().some(a => a.playState === 'running' && a.effect.target && a.effect.target.closest('.toolbar, .flip-tools'))")
                    pg.wait_for_timeout(350)
                    now = Image.open(io.BytesIO(pg.screenshot(clip=clip))).convert("RGB")
                    far = ImageChops.difference(was, now).convert("L").point(lambda v: 255 if v > 14 else 0)
                    n, at = far.histogram()[255], far.getbbox()
                    ink = was.crop([round(v * 2) for v in pg.evaluate("(q) => { const r = document.getElementById('penToolBtn').getBoundingClientRect(), t = document.querySelector(q).getBoundingClientRect(); return [r.left, r.top - t.top, r.right, r.bottom - t.top]; }", bar)])
                    violet = sum(1 for v in ink.convert("RGB").tobytes("raw", "RGB")[::3] if 118 <= v <= 130)
                    check(f"{name}, {theme}, {where}: the bar's first frame is the bar, the pen in its button, dot for dot",
                          here and was.size == now.size and n <= 24 and violet > 60 and not errs, f"{n} dots apart{f' within {[round(v / 2) for v in at]}' if at else ''}; {violet} in the pen's ink; {errs[:2]}")
                    c.close()

    # Where a press ended: what is open, pressed, chosen or showing, by name. (A drawer that glides open is waited for.)
    ENDS = """() => { const on = e => { const r = e.getClientRects(); return r.length > 0 && getComputedStyle(e).visibility !== 'hidden'; };
      const name = e => (e.id || e.getAttribute('data-side') || e.getAttribute('data-tool') || e.className || e.tagName) + '';
      return [...document.querySelectorAll('[aria-expanded="true"], [aria-pressed="true"], [aria-checked="true"], [aria-selected="true"], [role="dialog"], [role="menu"], .drawer.open, .pop')].filter(on).map(name).concat(
        'class ' + [...document.body.classList].filter(k => !/hello|tip|first|settl/.test(k)).sort().join(' '), 'pages ' + (typeof frames !== 'undefined' && frames.length || 0)).sort(); }"""
    if part("bar"):
        # THE BRUSH HELD LAST: the nib is dipped in it from the first frame; and watercolor, whose paint is not known yet, has none of the pen's violet.
        for name, bar, size in (("the Pad", ".toolbar", 5), ("Flip", ".flip-tools", 7)):
            apart, dry = {}, None
            for brush in ("marker", "pencil", "airbrush", "watercolor"):
                c, pg, held, f, errs = opened(b, name, hold="all", kept=[["skribl_brush", brush]])
                pg.wait_for_timeout(350)
                clip = pg.evaluate("() => { const r = document.getElementById('penToolBtn').getBoundingClientRect(); return { x: r.left, y: r.top, width: r.width, height: r.height }; }")
                was = Image.open(io.BytesIO(pg.screenshot(clip=clip))).convert("RGB")
                held.go()
                pen_here(pg, name)
                waited(pg, "() => !document.querySelector('.pen-first')")
                pg.wait_for_timeout(350)
                now = Image.open(io.BytesIO(pg.screenshot(clip=clip))).convert("RGB")
                if brush == "watercolor":
                    dry = [sum(1 for k in range(0, len(im) - 2, 3) if sum(abs(im[k + j] - PEN[j]) for j in range(3)) < 60) for im in (was.tobytes(), now.tobytes())]
                else:
                    apart[brush] = ImageChops.difference(was, now).convert("L").point(lambda v: 255 if v > 40 else 0).histogram()[255]
                c.close()
            check(f"{name}: a brush held from last time, and the nib is dipped in it from the first frame; watercolor's is dry until its paint is known, and never violet",
                  apart["marker"] <= 30 and apart["pencil"] <= 40 and apart["airbrush"] <= 260 and dry == [0, 0], f"{apart} dots apart; violet in watercolor's: {dry}")

    if part("press") or part("deskpress"):
        BUTTONS = """(bars) => { const out = []; for (const e of document.querySelectorAll(bars)) { const r = e.getBoundingClientRect();
          if (e.disabled || r.width < 12 || r.top < 0 || r.bottom > innerHeight) continue; const x = r.left + r.width / 2, y = r.top + r.height / 2, t = document.elementFromPoint(x, y);
          if (t && (t === e || e.contains(t))) out.push([e.id || e.getAttribute('data-side') || e.getAttribute('aria-label') || e.textContent.trim(), x, y]); } return out; }"""
        # (On a computer, what a phone has not: the tabs down the side, and what the row has there alone.)
        BARS = [("the Pad", "a phone", PHONE, ".header button, .toolbar button"), ("Flip", "a phone", PHONE, ".header button, .flip-tools button, .strip-wrap button"),
                ("the Pad", "a desk", DESK, ".side-tabs button, #magnifyBtn, #drawFullBtn"), ("Flip", "a desk", DESK, ".side-tabs button, #magnifyBtn, #drawFullBtn")]
        for name, where, view, bars in (q for q in BARS if part("press" if q[2] is PHONE else "deskpress")):
            print(f"\n{name}, {where}: a button pressed before it can answer")
            press = (lambda pg, x, y: pg.touchscreen.tap(x, y)) if view is PHONE else (lambda pg, x, y: pg.mouse.click(x, y))
            c, pg, held, f, errs = opened(b, name, view=view)
            names = [n for n, _x, _y in pg.evaluate(BUTTONS, bars)]
            c.close()
            apart, flat, n, kept = [], [], 0, 0
            for what in names:
                ends = []
                for early in (True, False):
                    c, pg, held, f, errs = opened(b, name, hold=early, view=view, kept=[["skribl_hints", "off"]])
                    if not early:
                        pen_here(pg, name)
                        pg.wait_for_timeout(250)
                    it = next(q for q in pg.evaluate(BUTTONS, bars) if q[0] == what)
                    press(pg, it[1], it[2])
                    if early:
                        pg.wait_for_timeout(150)          # (past the look a finger's own press has)
                        look = pg.evaluate("() => { const t = document.querySelectorAll('.kept-press'); return [t.length, t[0] ? getComputedStyle(t[0]).filter : '', t[0] ? t[0].id || t[0].getAttribute('data-side') || t[0].getAttribute('aria-label') || t[0].textContent.trim() : '']; }")
                        kept += look[0] == 1 and "0.9" in look[1] and look[2] == what
                        if look[0] and look[2] != what:
                            flat.append([what, look])
                        held.go()
                        pen_here(pg, name)
                    pg.wait_for_timeout(900)
                    ends.append(pg.evaluate(ENDS))
                    if errs or pg.evaluate("() => document.querySelectorAll('.kept-press').length"):
                        apart.append([what, "errors, or still pressed", errs[:1]])
                    c.close()
                n += 1
                if ends[0] != ends[1]:
                    apart.append([what, sorted(set(ends[0]) ^ set(ends[1]))[:6]])
            check(f"{name}, {where}: each of its buttons, pressed as the paper shows, ends where the same press ends once everything is there", n >= (8 if view is PHONE else 5) and not apart, f"{n} of them: {names}; {apart[:4]}")
            check(f"{name}, {where}: ...and those with nobody to answer yet look pressed until there is", n >= 5 and kept >= n - 2 and not flat, f"{kept} of {n}; {flat[:4]}")      # (the pill and the fan have files that come early)

    if part("waits"):
        print("\nThe last thing touched wins, and nobody is answered twice")
        c, pg, held, f, errs = opened(b, "the Pad")
        r = box(pg, "canvas")
        pg.tap("#menuBtn")
        f.line(wave(r, .2, .8, .5))
        held.go()
        pen_here(pg, "the Pad")
        pg.wait_for_timeout(700)
        check("a button, and then a line: the line is drawn, and nothing opens over it", pg.evaluate("() => document.getElementById('menuBtn').getAttribute('aria-expanded')") == "false" and len(pg.evaluate(LINES, "pad")["groups"]) == 1 and not errs,
              f"{pg.evaluate(ENDS)}")
        c.close()
        c, pg, held, f, errs = opened(b, "the Pad")
        pg.tap("#menuBtn")
        pg.tap("#mediaOpenBtn")
        held.go()
        pen_here(pg, "the Pad")
        pg.wait_for_timeout(700)
        got = pg.evaluate("() => [document.getElementById('menuBtn').getAttribute('aria-expanded'), document.getElementById('mediaOpenBtn').getAttribute('aria-expanded')]")
        check("one button and then another: the second", got == ["false", "true"] and not errs, str(got))
        c.close()
        c, errs = b.new_context(**PHONE), []
        pg = c.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        rest, own = Held(pg, "**/app.js*"), Held(pg, "**/lib/paperpick.js*")
        pg.goto(BASE + "/skribl-pad", wait_until="commit")
        waited(pg, PAPER, "canvas")
        pg.tap("#paperBtn")
        UP = "() => [!document.getElementById('paperTray').hidden, document.querySelectorAll('.kept-press').length]"
        before = pg.evaluate(UP)
        own.go()
        waited(pg, "() => !document.getElementById('paperTray').hidden", timeout=4000)
        mid = pg.evaluate(UP)
        rest.go()
        pen_here(pg, "the Pad")
        pg.wait_for_timeout(600)
        check("the papers' fan, pressed before its own file: it opens as that file comes, the rest still on its way, and stays", before == [False, 1] and mid == [True, 0] and pg.evaluate(UP) == [True, 0] and not errs, f"{before}, {mid}, {pg.evaluate(UP)}; {errs[:2]}")
        c.close()
        # The Pad's files come one behind the other: the fan can answer while the last of them are still on their way, and a second press would shut it again.
        c, pg, held, f, errs = opened(b, "the Pad")
        up = waited(pg, "() => document.getElementById('paperBtn').hasAttribute('data-up')")
        pg.tap("#paperBtn")
        pg.wait_for_timeout(250)
        then = pg.evaluate(UP)
        held.go()
        pen_here(pg, "the Pad")
        pg.wait_for_timeout(700)
        check("a button that could answer already, the rest still on its way, has answered, and is not pressed again as the rest comes", up and then == [True, 0] and pg.evaluate(UP) == [True, 0] and not errs, f"{then} then {pg.evaluate(UP)}; {errs[:2]}")
        c.close()

    b.close()

summarise_and_exit()
