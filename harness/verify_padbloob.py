#!/usr/bin/env python3
"""A drawing's words on the back of its paper, in the Pad (FUTURE.md 6az, step 1; lib/bloobside.js, editor_bloob.js, lib/modetab.js,
editor_draft.js "THE BLOOB"). The typing itself is verify_bloob.py's.

NOTHING ANYBODY WRITES THERE IS EVER LOST is what most of these rows are for: the words are the drawing's in every place it is kept, on a
page whose own files for them never came as on one that has them.

  1. two tabs on the Pad's own page, and one (no button) wherever it draws for something else; one width, their feet on the paper, a
     finger's room, both words readable on every paper.
  2. the glide: the paper's own tab goes to the word pressed and the drawing moves aside with it, from the first drawn frame, never
     back and never a jump, and lands exactly where it rests; with no motion wanted it is simply the other side.
  3. the drawing is left as it is: a pointer on the words draws nothing, a key is the words' or nobody's, and each side has its own Undo.
  4. kept on this device: typed, closed, come back to (on the side it was left on), with a line drawn and with none.
  5. New takes both sides, and its Undo brings both back; a file and a draft carry them; a post, a link and a host never do.
  6. another tab's drawing with words, kept for later, is filed with them.
  7. ANY OF THE FILES NOT COMING: the words kept are said again as they were, at every save; the tab says it could not; and it comes when it can.
  8. the take: the time spent on the words is not a hole in the replay, and its readout stands still.
  9. Play is the words' on their side, and the drawing's on its own.
 10. the tools: a style, a size, a line, an ink, an outline, each kept with the words; a slider's run is one step of Undo; the next one begins as the last looked.
 11. a phone: the bar away and the tabs seen while the keyboard is up; a drawer in the keyboard's place, the tools standing still from one to the next.
 12. the Studio: words first and a drawing after is one piece; a save says `null` where there are none; a piece released stays there with its words.
 13. a look nobody could have made (a file's, a newer page's): the paper stands all the same; Yours on a device with no hand is stood in for, and kept.
 14. after a post the copy with the words stays, and the sheet had said they stay with you.

PADBLOOB_ONLY=<n>[,<m>] runs those rows (calibration).
"""
import gzip
import json
import os
import re
import sys
import tempfile

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assertions import make_check  # noqa: E402
import waits  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence that a Bloob is kept with its drawing.")
    raise SystemExit(77)

results = []
check = make_check(results, with_detail=True)
ONLY = {x.strip() for x in os.environ.get("PADBLOOB_ONLY", "").split(",") if x.strip()}
row = lambda n: not ONLY or str(n) in ONLY  # noqa: E731

PAD = BASE + "/skribl-pad"
DESK = dict(viewport={"width": 1280, "height": 860}, device_scale_factor=1)
PHONE = dict(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True)
POEM = "Nobody asked her.\nShe came with the house"
QUIET = "() => { try { localStorage.setItem('skribl.hello.v1', '1'); } catch (e) {} }"
SLOT = "() => JSON.parse(localStorage.getItem('skribl_autosave_v1') || 'null')"
SIDE = "(s) => !!window.SkriblSides && SkriblSides.side() === s && !SkriblSides.moving() && !document.querySelector('.mode-move')"


class Pad:
    """A Pad in a context of its own, or in one that is given (a page closed and come back to)."""
    def __init__(self, b, ctx=None, query="", before=None, **kw):
        self.ctx = ctx or b.new_context(**(kw or DESK))
        self.pg = self.ctx.new_page()
        self.errs = []
        self.pg.on("pageerror", lambda e: self.errs.append(str(e)[:200]))
        if before:
            before(self.pg)
        self.pg.goto(PAD + query)
        waits.until(self.pg, "() => window.__skriblBoot && __skriblBoot.pad && !document.getElementById('modeTab').hidden", "the Pad")

    def line(self, x=.3, y=.4, done=True):
        r = self.pg.locator(".canvas-wrap").bounding_box()      # (the paper's frame: what is on it may be on its way)
        m = self.pg.mouse
        m.move(r["x"] + r["width"] * x, r["y"] + r["height"] * y)
        m.down()
        for i in range(12):
            m.move(r["x"] + r["width"] * (x + .02 * i), r["y"] + r["height"] * (y + .01 * (i % 4)))
        m.up()
        if done:
            self.pg.click("#recordBtn")

    def turn(self, to="bloob"):
        self.pg.click(f'.mode-side[data-side="{to}"]')
        waits.until(self.pg, SIDE.replace("(s)", "()").replace("=== s", f"=== '{to}'"), f"the {to} side")

    def write(self, text=POEM):
        self.pg.evaluate("() => SkriblSides.words.start()")
        self.pg.keyboard.type(text)

    def words(self):
        return self.pg.evaluate("() => { const b = bloobKept(); return b && b.text; }")

    def flush(self):
        self.pg.evaluate("() => flushPadDraft()")
        return self.pg.evaluate(SLOT)


def contrast(a, b):
    def lum(c):
        v = [x / 255 for x in c]
        v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
        return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)


rgb = lambda s: [float(v) for v in re.findall(r"[\d.]+", s or "")[:3]]  # noqa: E731

with sync_playwright() as pw:
    b = pw.chromium.launch()

    if row(1):
        p = Pad(b, **PHONE)
        TABS = """() => { const t = document.getElementById('modeTab'), f = document.querySelector('.canvas-wrap').getBoundingClientRect(), s = [...t.querySelectorAll('.mode-side')], r = t.getBoundingClientRect();
          return { words: s.map((x) => x.textContent.trim()), pressed: s.map((x) => x.getAttribute('aria-pressed')), named: s.map((x) => x.getAttribute('aria-label')), wide: s.map((x) => x.getBoundingClientRect().width), tall: r.height, foot: r.bottom - f.top, mid: (r.left + r.right) / 2 - (f.left + f.right) / 2,
            room: s.map((x) => { const q = x.getBoundingClientRect(), a = getComputedStyle(x, '::after'); return q.height - parseFloat(a.top) - parseFloat(a.bottom); }), fits: s.map((x) => { const w = x.lastElementChild.getBoundingClientRect(), q = x.getBoundingClientRect(); return Math.min(w.left - q.left, q.right - w.right); }),
            ink: s.map((x) => getComputedStyle(x).color), paper: [getComputedStyle(s[0].querySelector('.ms-join')).fill, getComputedStyle(s[1].querySelector('.ms-body')).fill], cut: s.every((x) => x.querySelector('.ms-line').getAttribute('d')) }; }"""
        t = p.pg.evaluate(TABS)
        check("two tabs on the Pad's own page, Pad the one that is up, each a button with its word in its name; one width, 28 tall, their feet on the paper's edge and the pair in its middle, a finger's 44 round each, the letters clear of the sides",
              t["words"] == ["Pad", "Bloob"] and t["pressed"] == ["true", "false"] and t["named"][1].startswith("Bloob") and abs(t["wide"][0] - t["wide"][1]) < .01 and t["tall"] == 28 and abs(t["foot"]) < .02 and abs(t["mid"]) <= 1
              and min(t["room"]) >= 43.9 and min(t["fits"]) >= 20 and t["cut"], json.dumps(t))
        worst = []
        for g in ("#f6f2ea", "#0d0f14", "#ffffff", "#ff6f91", "#7c5cff", "#777777", "#ffe600"):
            p.pg.evaluate("(v) => { const i = document.getElementById('customBgInput'); i.value = v; i.dispatchEvent(new Event('input', { bubbles: true })); }", g)
            p.pg.wait_for_timeout(90)
            q = p.pg.evaluate(TABS)
            worst.append((min(contrast(rgb(i), rgb(f)) for i, f in zip(q["ink"], q["paper"])), g, rgb(q["paper"][0]) == [int(g[i:i + 2], 16) for i in (1, 3, 5)]))
        check("...the one that is up wears the paper's colour whatever it is, and both words read on it at 4.5 to 1 or more", all(w[0] >= 4.5 and w[2] for w in worst), json.dumps([[round(w[0], 2), w[1], w[2]] for w in worst]))
        p.ctx.close()
        one = {}
        for what, q in (("a post", "?compose=1"), ("a face", "?compose=1&face=1"), ("Your hand", "?letters=1"), ("a wrapping paper", "?compose=1&paper=1"), ("a gift's tune", "?compose=1&tune=1")):
            c = b.new_context(**DESK)
            g = c.new_page()
            g.goto(PAD + q)
            one[what] = g.evaluate("() => { const t = document.getElementById('modeTab'); return [t.tagName, document.querySelectorAll('.mode-side').length, !!window.skriblSide]; }")
            c.close()
        check("...and where the Pad draws for something else it is the one tab it was, with nothing to press", all(v == ["SPAN", 0, False] for v in one.values()), json.dumps(one))

    if row(2):
        FILM = """(to) => new Promise((ok) => { const out = [], t = document.getElementById('modeTab'), at = () => { const m = t.querySelector('.mode-move'), l = document.getElementById('zoomLayer').getBoundingClientRect(), w = document.getElementById('bloobPaper'), q = w && !w.hidden ? w.getBoundingClientRect() : null, f = document.querySelector('.canvas-wrap').getBoundingClientRect();
            return [m ? m.getBoundingClientRect().left - t.getBoundingClientRect().left : null, l.left - f.left, q ? q.left - f.left : null, f.width]; };
            let n = 0; document.querySelector('.mode-side[data-side="' + to + '"]').click(); const go = (now) => { out.push([now, ...at()]); if (n++ < 400 && (!out.some((o) => o[1] != null) || t.querySelector('.mode-move'))) requestAnimationFrame(go); else ok(out); }; requestAnimationFrame(go); })"""
        p = Pad(b)
        p.line()
        p.turn(); p.write(); p.turn("skribl")      # (its files in, its words there)
        said = []
        for to in ("bloob", "skribl"):
            film = p.pg.evaluate(FILM, to)
            move = [f for f in film if f[1] is not None]
            xs = [f[1] for f in move]
            way = 1 if to == "bloob" else -1
            steps = [(d - a) * way for a, d in zip(xs, xs[1:])]
            far = abs(xs[-1] - xs[0]) or 1
            # a step is judged for a frame of ordinary length, by the frames' own clock
            pace = max(((d[1] - a[1]) * way * 16.7 / max(16.7, d[0] - a[0]) for a, d in zip(move, move[1:])), default=0)
            both = [abs((f[3] - f[2]) - f[4] * 1.04) for f in move if f[3] is not None]
            said.append(dict(frames=len(move), back=min(steps, default=0), pace=round(pace / far, 3), ends=[round(xs[0], 1), round(xs[-1], 1)], apart=round(max(both, default=99), 1)))
        wide = p.pg.evaluate("() => document.querySelectorAll('.mode-side')[1].offsetLeft")
        check("the glide: the paper's own tab goes from its word to the one that was pressed, never back, never more than a third of the way in one frame, the drawing and the words moving as one beside it, both ways",
              all(s["frames"] >= 8 and s["back"] >= -.6 and s["pace"] <= .34 and s["apart"] <= 3 for s in said) and said[0]["ends"][0] < wide * .3 and said[0]["ends"][1] > wide * .97 and said[1]["ends"][1] < wide * .03, json.dumps([said, wide]))
        # Its first frame and its last, held, against the page at rest: nothing hops as it sets out or lands.
        HELD = """(to) => { document.querySelector('.mode-side[data-side="' + to + '"]').click(); return new Promise((ok) => { const go = () => { const m = document.querySelector('.mode-move'); if (!m) return requestAnimationFrame(go); window.RUNS = document.getAnimations().filter((a) => a.effect.getTiming().duration === 480 && a.effect.getKeyframes().length > 20); RUNS.forEach((a) => { a.pause(); a.currentTime = 0; }); ok(RUNS.length); }; go(); }); }"""
        from PIL import Image, ImageChops
        import io
        area = p.pg.evaluate("() => { const t = document.getElementById('modeTab').getBoundingClientRect(); return { x: t.left - 6, y: t.top - 2, width: t.width + 12, height: t.height + 12 }; }")
        shot = lambda: Image.open(io.BytesIO(p.pg.screenshot(clip=area))).convert("RGB")  # noqa: E731
        off = []
        for to in ("bloob", "skribl"):
            p.pg.mouse.move(5, 5)
            rest = shot()
            n = p.pg.evaluate(HELD, to)
            first = shot()
            p.pg.evaluate("() => RUNS.forEach((a) => { a.currentTime = 479.9; })")
            last = shot()
            p.pg.evaluate("() => RUNS.forEach((a) => a.play())")
            waits.until(p.pg, SIDE.replace("(s)", "()").replace("=== s", f"=== '{to}'"), "the landing")
            p.pg.evaluate("() => { if (document.activeElement) document.activeElement.blur(); }")
            end = shot()
            off.append([n, max(max(c) for c in ImageChops.difference(rest, first).getextrema()), max(max(c) for c in ImageChops.difference(end, last).getextrema())])
        check("...its first frame is the tabs as they were and its last as they will rest, to a shade (24 of 255 at the most, on a line's edge)", all(o[0] == 6 and o[1] <= 24 and o[2] <= 24 for o in off), json.dumps(off))
        # Under way by itself, in a page that does not read it every frame.
        p.pg.evaluate("() => { window.SEEN = null; document.querySelector('.mode-side[data-side=\"bloob\"]').click(); const go = () => { if (!document.querySelector('.mode-move')) return requestAnimationFrame(go); let n = 0; const ask = () => { if (n++ < 4) return requestAnimationFrame(ask); SEEN = document.querySelector('.mode-move') ? document.querySelector('.mode-move').getAnimations().map((a) => [a.playState, a.currentTime > 0]) : 'gone'; }; ask(); }; go(); }")
        waits.until(p.pg, "() => window.SEEN !== null", "the look")
        check("...and it is under way a few frames after it begins, with nobody reading it", p.pg.evaluate("() => SEEN") == [["running", True]], json.dumps(p.pg.evaluate("() => SEEN")))
        errs = p.errs
        p.ctx.close()
        p = Pad(b, reduced_motion="reduce", **DESK)
        p.pg.click('.mode-side[data-side="bloob"]')
        waits.until(p.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'bloob'"), "the words' side")
        at = p.pg.evaluate("() => [!!document.querySelector('.mode-move'), getComputedStyle(document.getElementById('zoomLayer')).visibility, document.getElementById('bloobPaper').hidden, document.querySelector('.mode-side.on').textContent.trim()]")
        check("...and for somebody who wants no motion it is simply the other side", at == [False, "hidden", False, "Bloob"] and not errs + p.errs, json.dumps([at, errs, p.errs]))
        # Pressed there and back at once: it ends where it was last asked to be.
        p.ctx.close()
        p = Pad(b)
        p.turn(); p.turn("skribl")
        p.pg.evaluate("() => { const s = document.querySelectorAll('.mode-side'); s[1].click(); s[0].click(); s[1].click(); s[0].click(); }")
        waits.until(p.pg, "() => SkriblSides.side() === 'skribl' && !SkriblSides.moving() && !document.querySelector('.mode-move') && !document.body.classList.contains('on-bloob')", "the last one asked for", 6000)
        check("...pressed four times in one breath, it ends on the side that was asked for last", p.pg.evaluate("() => document.querySelector('.mode-side.on').textContent.trim()") == "Pad" and not p.errs, json.dumps(p.errs))
        p.ctx.close()

    if row(3):
        p = Pad(b)
        p.line()
        p.pg.keyboard.press("e")
        was = p.pg.evaluate("() => [strokes.length, undoStack.length, tool, JSON.stringify(strokes)]")
        p.turn()
        p.write("One two")
        r = p.pg.locator("#bloobPaper").bounding_box()
        p.pg.mouse.move(r["x"] + 80, r["y"] + r["height"] - 60)
        p.pg.mouse.down(); p.pg.mouse.move(r["x"] + 260, r["y"] + r["height"] - 90, steps=5); p.pg.mouse.up()
        ring = p.pg.evaluate("() => { const e = document.querySelector('.eraser-cursor, #eraserCursor'); return e ? getComputedStyle(e).display : 'none'; }")
        p.pg.evaluate("() => document.activeElement.blur()")
        for k in ("p", "g", "[", "Control+z", "Control+z"):
            p.pg.keyboard.press(k)
        gone, now = p.words(), p.pg.evaluate("() => [strokes.length, undoStack.length, tool, JSON.stringify(strokes)]")
        p.pg.keyboard.press("Control+y"); p.pg.keyboard.press("Control+y")
        back = p.words()
        grid = p.pg.evaluate("() => document.getElementById('gridBtn').getAttribute('aria-checked')")
        check("on the words' side a pointer draws nothing and shows no eraser, a key is no tool's (p, g, [), and Undo and Redo are the words' own, there and back", now == was and ring == "none" and gone is None and back == "One two" and grid == "false", json.dumps([was[:3], now[:3], ring, gone, back, grid]))
        p.turn("skribl")
        p.pg.keyboard.press("Control+z")
        after = p.pg.evaluate("() => [strokes.length, bloobKept() && bloobKept().text]")
        p.pg.keyboard.press("Control+y")
        check("...and back on the drawing's, Undo is the drawing's: its line goes and comes, the words as they were", after == [0, "One two"] and p.pg.evaluate("() => strokes.length") == was[0] and not p.errs, json.dumps([after, p.errs]))
        reach = p.pg.evaluate("() => [document.getElementById('bloobDock').inert, document.getElementById('zoomLayer').inert, document.getElementById('penToolBtn').closest('[inert]') === null]")
        p.turn()
        there = p.pg.evaluate("() => [document.getElementById('bloobDock').inert, document.getElementById('zoomLayer').inert, document.getElementById('undoBtn').inert]")
        check("...what is not up cannot be got at, by a finger, a key or a reader: each side's tools and paper stand out of reach on the other", reach == [True, False, True] and there == [False, True, True], json.dumps([reach, there]))
        # Pad tapped, and drawing at once: the first line is whole, from where the pen was put down.
        p.turn("skribl"); p.pg.keyboard.press("Escape"); p.turn()
        r = p.pg.locator(".canvas-wrap").bounding_box()
        at = p.pg.locator('.mode-side[data-side="skribl"]').bounding_box()
        n, late = p.pg.evaluate("() => strokeGroups.length"), []
        for wait in (0, 120, 300):
            if p.pg.evaluate("() => SkriblSides.side()") != "bloob":
                p.turn()
            p.pg.mouse.click(at["x"] + at["width"] / 2, at["y"] + at["height"] / 2)
            p.pg.wait_for_timeout(wait)
            if n and wait == 0:
                p.pg.evaluate("() => { finishedRecording = false; beginRecording(true); }")      # (Keep drawing, pressed already)
            p.pg.mouse.move(r["x"] + r["width"] * .6, r["y"] + r["height"] * .7)
            p.pg.mouse.down()
            p.pg.mouse.move(r["x"] + r["width"] * .7, r["y"] + r["height"] * .72, steps=6)
            p.pg.mouse.up()
            late.append(p.pg.evaluate("() => { const lg = getCanvasLogicalSize(), i = strokes.length - strokeGroups[strokeGroups.length - 1], q = strokes[i]; return [strokeGroups.length, +(q.x / lg.width).toFixed(2), +(q.y / lg.height).toFixed(2), SkriblSides.side(), document.getElementById('bloobPaper').hidden]; }"))
        check("Pad pressed and the pen put down at once, a moment later, and half way: each first line is there, from where it was begun, and the drawing is up", [x[0] for x in late] == [n + 1, n + 2, n + 3] and all(abs(x[1] - .6) < .02 and abs(x[2] - .7) < .02 and x[3:] == ["skribl", True] for x in late) and not p.errs, json.dumps([n, late, p.errs]))
        p.ctx.close()

    if row(4):
        for drawn in (True, False):
            p = Pad(b)
            if drawn:
                p.line()
            p.turn()
            p.write()
            born = p.pg.evaluate("() => bloobKept().at")
            p.pg.close()      # (closed at once, no pause for a save)
            q = Pad(b, ctx=p.ctx)
            waits.until(q.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'bloob'"), "the words again")
            now = q.pg.evaluate("() => [bloobKept().text, bloobKept().at, SkriblSides.words.field.value, strokes.length > 0]")
            check(("words and a drawing" if drawn else "words alone, before a line is drawn") + ": typed and closed at once, both are there again, on the side they were left on", now == [POEM, born, POEM, drawn] and not q.errs, json.dumps([now, q.errs]))
            if drawn:      # ...but never under a hand that has gone on: its files held back, a line begun, and they come
                slow = p.ctx.new_page()
                gate = []
                slow.route("**/lib/bloobside.js*", lambda r: gate.append(r))
                slow.goto(PAD)
                waits.until(slow, "() => window.__skriblBoot && __skriblBoot.pad && !document.getElementById('modeTab').hidden", "the Pad again")
                slow.wait_for_timeout(300)
                slow.evaluate("() => beginRecording(true)")
                r = slow.locator(".canvas-wrap").bounding_box()
                slow.mouse.move(r["x"] + 60, r["y"] + 60); slow.mouse.down(); slow.mouse.move(r["x"] + 160, r["y"] + 90, steps=4); slow.mouse.up()
                for g in gate:
                    g.continue_()
                waits.until(slow, "() => !!window.SkriblSides", "the files")
                slow.wait_for_timeout(500)
                check("...and never under a hand that has gone on: a line begun while they were on their way, and the drawing is still the side that is up, its words behind it", slow.evaluate("() => [SkriblSides.side(), strokeGroups.length, bloobKept().text]") == ["skribl", 2, POEM], json.dumps(slow.evaluate("() => [SkriblSides.side(), strokeGroups.length]")))
                slow.close()
            q.turn("skribl")
            q.pg.close()
            q = Pad(b, ctx=p.ctx)
            q.pg.wait_for_timeout(500)
            check("...left on the drawing, it is come back to there, the words behind it", q.pg.evaluate("() => document.querySelector('.mode-side.on').textContent.trim()") == "Pad" and q.words() == POEM, json.dumps(q.words()))
            q.turn()
            q.pg.keyboard.press("Control+a"); q.pg.keyboard.press("Backspace")
            left = q.flush()
            check("...and rubbed out, they are gone from the copy too" + ("" if drawn else ", and a drawing with nothing on either side keeps no copy"), (left is None if not drawn else left.get("bloob") is None), json.dumps(left and left.get("bloob")))
            p.ctx.close()

    if row(5):
        p = Pad(b)
        p.line()
        p.turn(); p.write()
        kept = p.pg.evaluate("() => bloobKept()")
        out = p.pg.evaluate("() => ({ mine: serializeSkribl({ draft: true }).bloob, post: 'bloob' in serializeSkribl(), auto: serializeAutosave().bloob })")
        check("a file, a draft and this device's copy have the words, as typed and as they look; what a post, a link or a host is handed says nothing of them", out == {"mine": kept, "post": False, "auto": kept}, json.dumps(out))
        p.pg.click("#menuBtn")
        p.pg.click("#menuNewTile")
        p.pg.wait_for_timeout(350)
        p.pg.click("#clearMenuItem")
        waits.until(p.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'skribl'"), "the new drawing")
        waits.until(p.pg, "() => document.getElementById('menuOverlay').hidden", "the menu gone")
        new = p.pg.evaluate("() => [bloobKept(), strokes.length, SkriblSides.words.field.value, SkriblSides.words.can().undo]")
        p.pg.click(".toast-action")
        waits.until(p.pg, "() => bloobKept()", "Undo")
        check("New takes both sides, on whichever it was asked, and leaves nothing of the old words' Undo; its own Undo brings both back", new == [None, 0, "", False] and p.pg.evaluate("() => [bloobKept(), strokes.length > 0, SkriblSides.words.field.value]") == [kept, True, POEM], json.dumps(new))
        with p.pg.expect_download() as d:
            p.pg.evaluate("() => { closeMenu(true); saveDraft(); }")
        f = os.path.join(tempfile.mkdtemp(), "a.skribl")
        d.value.save_as(f)
        p.ctx.close()
        p = Pad(b)
        p.line(.5, .6)
        p.turn(); p.write("Others")
        p.pg.set_input_files("#draftInput", f)
        waits.until(p.pg, "() => bloobKept() && bloobKept().text !== 'Others'", "the file")
        waits.until(p.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'skribl'"), "its drawing")
        check("Save as a file, opened somewhere else over a drawing with words of its own: this one's come with it, the drawing up", p.pg.evaluate("() => [bloobKept(), SkriblSides.words.field.value]") == [kept, POEM], json.dumps(p.words()))
        # Drafts, on this browser: saved, another opened over it, and this one again; unchanged is unchanged.
        p.pg.evaluate("() => SkriblSavedDrafts.save()")
        waits.until(p.pg, "() => SkriblSavedDrafts.current()", "the draft")
        one = p.pg.evaluate("() => SkriblSavedDrafts.current()")
        same = p.pg.evaluate("() => SkriblSavedDrafts.unchanged()")
        p.turn(); p.write("!")
        differs = p.pg.evaluate("() => SkriblSavedDrafts.unchanged()")
        p.pg.evaluate("() => clearAllWithUndo()")
        p.line(.2, .2)
        p.pg.goto(PAD + "?draft=" + one)
        waits.until(p.pg, "() => document.querySelector('.sdrafts-ask') || (bloobKept() && bloobKept().text)", "the draft again")
        p.pg.evaluate("() => { const b = document.querySelector('.sdrafts-ask .othertab-open'); if (b) b.click(); }")
        waits.until(p.pg, "() => bloobKept()", "its words")
        check("a draft keeps them, opened again it has them, and a letter more is a change to it", same is True and differs is False and p.words() == POEM and not p.errs, json.dumps([same, differs, p.words(), p.errs]))
        # A draft from before there was a back: the same drawing, said or not said.
        same = p.pg.evaluate("""async () => { clearAllWithUndo(); await new Promise((r) => setTimeout(r, 700)); return true; }""")
        p.line()
        p.pg.evaluate("() => SkriblSavedDrafts.save()")
        waits.until(p.pg, "() => SkriblSavedDrafts.current()", "a draft with none")
        rec = p.pg.evaluate("async () => { const id = SkriblSavedDrafts.current(), r = await SkriblDraftStore.get('saved:' + id); const said = 'bloob' in r.payload && r.payload.bloob === null; delete r.payload.bloob; await SkriblDraftStore.put('saved:' + id, r); return [said, id]; }")
        p.flush()
        n = p.pg.evaluate("async () => (await SkriblSavedDrafts.list()).length")
        p.pg.goto(PAD + "?draft=" + rec[1])
        waits.until(p.pg, "() => SkriblSavedDrafts.current()", "opened as it is")
        check("a drawing with none says so in its draft (null), and one kept before there was a back is the same drawing: opened over itself nothing is asked and no copy is made",
              rec[0] and p.pg.evaluate("() => !document.querySelector('.sdrafts-ask')") and p.pg.evaluate("async () => (await SkriblSavedDrafts.list()).length") == n, json.dumps([rec, n]))
        p.ctx.close()

    if row(6):
        p = Pad(b)
        p.line(); p.turn(); p.write("Mine and more"); p.flush()
        # (Left waiting as another tab leaves one: lib/othertab.js, `<key>:waiting:<writer>`.)
        p.pg.evaluate("() => { const t = localStorage.getItem('skribl_autosave_v1'); clearAllWithUndo(); flushPadDraft(); localStorage.setItem('skribl_autosave_v1:waiting:another', JSON.stringify({ w: 'another', at: Date.now(), data: t })); }")
        p.line(.5, .5)
        p.flush()
        p.pg.goto("about:blank")
        r = Pad(b, ctx=p.ctx)
        waits.until(r.pg, "() => document.querySelector('.othertab:not([hidden]) .othertab-later')", "the other tab's drawing, offered")
        r.pg.click(".othertab:not([hidden]) .othertab-later")
        waits.until(r.pg, "async () => (await SkriblSavedDrafts.list()).length > 0", "it is filed")
        got = r.pg.evaluate("async () => { const out = [bloobKept(), strokes.length > 0]; for (const i of await SkriblSavedDrafts.list()) { const d = await SkriblDraftStore.get('saved:' + i.id); out.push(d.payload.bloob && d.payload.bloob.text); } return out; }")
        check("another tab's drawing kept for later is filed with its words, and the one that is open has none of them", got == [None, True, "Mine and more"], json.dumps(got))
        p.ctx.close()
        # ONE DRAWING IN TWO TABS, WORDS TYPED IN EACH: the lines are the same, so only the words tell the two apart.
        for how in ("typed in both", "typed in one, and a new drawing begun in the other"):
            p = Pad(b)
            p.line(); p.turn(); p.write("Mine"); p.flush()
            q = Pad(b, ctx=p.ctx)
            waits.until(q.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'bloob'"), "the same drawing, on its words")
            q.pg.wait_for_timeout(300)
            p.write(" one")
            if how == "typed in both":
                p.flush()
                q.write(" two"); q.flush()
                want = ["Mine one", "Mine two"]
            else:
                q.pg.evaluate("() => { clearAllWithUndo(); flushPadDraft(); }")
                q.line(.5, .5); q.flush()
                want = ["Mine one"]
            p.pg.close(); q.pg.close()
            r = Pad(b, ctx=p.ctx)
            r.pg.wait_for_timeout(500)
            got = r.pg.evaluate("() => Object.keys(localStorage).filter((k) => k === 'skribl_autosave_v1' || /^skribl_autosave_v1:waiting:/.test(k)).map((k) => { const v = JSON.parse(localStorage.getItem(k)), d = k.includes(':waiting:') ? JSON.parse(v.data) : v; return d.bloob ? d.bloob.text : null; }).filter(Boolean).sort()")
            check(f"one drawing open in two tabs, words {how}: nothing that was typed is dropped as a copy too many", [w for w in want if w in got] == want, json.dumps(got))
            p.ctx.close()

    if row(7):
        WORDS = {"v": 1, "at": 5, "text": "Kept all the same", "look": {"style": "print", "size": .07, "weight": 6, "speed": 3, "ink": "#0078bf", "align": "right", "his": {"line": None, "edge": None}, "rim": {"line": 3, "edge": "#ff48b0"}, "from": "a page to come"}}
        lost = []
        for name in ("bloob.css", "lib/bloob.js", "lib/bloobside.js", "editor_bloob.js", "lib/textlook.js"):
            stop = [True]
            c = b.new_context(**DESK)
            c.route("**/static/skribl/" + name + "*", lambda r, _q=None, stop=stop: r.abort() if stop[0] else r.continue_())
            c.add_init_script("if (!localStorage.getItem('put')) { localStorage.setItem('put', '1'); localStorage.setItem('skribl_autosave_v1', JSON.stringify({ version: 1, savedAt: new Date().toISOString(), strokes: [], strokeGroups: [], canvasSize: { cssWidth: 816, cssHeight: 612 }, bloob: " + json.dumps(WORDS) + " })); }")
            p = Pad(b, ctx=c)
            p.line()
            one = p.flush()["bloob"]
            p.pg.click('.mode-side[data-side="bloob"]')
            waits.until(p.pg, "() => { const t = document.getElementById('toast'); return !t.hidden && /Bloob/.test(t.textContent); }", "it is said", 8000)
            up = p.pg.evaluate("() => [document.querySelector('.mode-side.on').textContent.trim(), document.body.classList.contains('on-bloob')]")
            p.line(.4, .6, done=False)
            p.pg.close()
            p = Pad(b, ctx=c)
            two = p.pg.evaluate(SLOT)["bloob"]
            stop[0] = False
            p.turn()
            here = p.pg.evaluate("() => [SkriblSides.words.field.value, strokes.length > 0, SkriblSides.words.look().align, bloobKept().look.from]")
            if not (one == two == WORDS and up == ["Pad", False] and here == [WORDS["text"], True, "right", "a page to come"] and not [e for e in p.errs]):
                lost.append([name, one == WORDS, two == WORDS, up, here, p.errs])
            c.close()
        check("each of the five files that bring the words' side held back in turn: a drawing goes on, the words it had are said again at every save just as they were, the tab says it could not come, and it comes when it can", not lost, json.dumps(lost)[:900])

    if row(8):
        p = Pad(b)
        p.pg.evaluate("() => setPauseMode('keep')")
        p.line(done=False)
        p.turn()
        clock = [p.pg.evaluate("() => document.getElementById('recTimer').textContent"), p.pg.evaluate("() => Date.now() - startTime")]
        p.pg.wait_for_timeout(2300)
        later = [p.pg.evaluate("() => document.getElementById('recTimer').textContent"), p.pg.evaluate("() => Date.now() - startTime")]
        still = p.pg.evaluate("() => recording")
        p.turn("skribl")
        p.line(.4, .6)
        gap = p.pg.evaluate("() => { const s = strokes, i = s.findIndex((q, k) => k && q.start); return s[i].t - s[i - 1].t; }")
        check("Bloob pressed in the middle of a take leaves it recording with its clock standing still, and with every pause kept the 2.3 s and more spent there are no hole in the replay",
              still and clock[0] == later[0] and abs(later[1] - clock[1]) < 130 and 0 < gap < 2000, json.dumps([clock, later, gap]))
        p.turn()
        p.write("x")
        p.ctx.close()
        p = Pad(b)
        p.line(done=False)
        p.turn()
        p.pg.click("#recordBtn")
        p.pg.wait_for_timeout(200)
        end = p.pg.evaluate("() => [recording, finishedRecording, strokes.length > 0]")
        p.turn("skribl")
        check("...and Done pressed on the words' side ends the take as it does anywhere", end == [False, True, True] and p.pg.evaluate("() => finishedRecording && !recording") and not p.errs, json.dumps([end, p.errs]))
        p.ctx.close()

    if row(9):
        p = Pad(b)
        p.turn()
        none = p.pg.evaluate("() => document.getElementById('playWrap').getClientRects().length")
        p.write("One two three four five")
        p.pg.wait_for_timeout(420)
        there = p.pg.evaluate("() => [document.getElementById('playWrap').getClientRects().length, document.querySelector('.bl-time').textContent, Math.round(SkriblSides.words.length() / 1000)]")
        p.pg.click("#playBtn")
        on = p.pg.evaluate("() => [SkriblSides.words.isPlaying(), playing, document.getElementById('playBtn').getAttribute('aria-label')]")
        p.pg.click("#playBtn")
        off = p.pg.evaluate("() => [SkriblSides.words.isPlaying(), document.getElementById('playBtn').getAttribute('aria-label')]")
        check("the bar's Play is there on the words' side as soon as there is a word, with how long they take, a drawing or none; it writes them out and stops them, and the drawing does not play", none == 0 and there[0] == 1 and there[1] == f"0:{there[2]:02d}" and there[2] > 0 and on == [True, False, "Stop"] and off == [False, "Play"], json.dumps([none, there, on, off]))
        p.pg.evaluate("() => document.activeElement.blur()")
        p.pg.keyboard.press("Space")
        a = p.pg.evaluate("() => SkriblSides.words.isPlaying()")
        p.pg.evaluate("() => SkriblSides.words.start()")
        p.pg.keyboard.type("!")
        check("...Space plays them too, and writing ends it, every word there", a and p.pg.evaluate("() => [SkriblSides.words.isPlaying(), bloobKept().text]") == [False, "One two three four five!"], json.dumps(a))
        p.pg.click("#playBtn")
        p.turn("skribl")
        gone = p.pg.evaluate("() => [SkriblSides.words.isPlaying(), document.getElementById('playWrap').getClientRects().length, document.body.classList.contains('bl-playing')]")
        p.line()
        p.pg.click("#playBtn")
        own = p.pg.evaluate("() => playing")
        p.turn()
        check("...turned over while they play they stop; the drawing's Play is the drawing's again, and it stops as the words come", gone == [False, 0, False] and own and p.pg.evaluate("() => playing") is False and not p.errs, json.dumps([gone, own, p.errs]))
        p.ctx.close()

    if row(10):
        p = Pad(b)
        p.turn()
        p.write("One two three")
        look = lambda: p.pg.evaluate("() => bloobKept().look")  # noqa: E731
        p.pg.click("#blStyleBtn")
        waits.until(p.pg, "() => document.querySelector('#blStyles [data-style=\"blooby\"][data-face=\"drawn\"]')", "the styles, written")
        p.pg.click('#blStyles [data-style="script"]')
        focus = p.pg.evaluate("() => document.activeElement === SkriblSides.words.field")
        p.pg.click('#blTiles .dp-tile[data-dp="weight"]')
        for v in range(6, 15):
            p.pg.evaluate("(v) => { const r = document.getElementById('blWeight'); r.value = v; r.dispatchEvent(new Event('input', { bubbles: true })); }", v)
        waits.until(p.pg, "() => document.querySelector('#blInks') && document.querySelector('#bloOutline .color-dot[data-color]')", "the outline's colours")
        p.pg.click("#bloOutline .color-dot[data-color='#ff48b0']")
        p.pg.click('#blTiles .dp-tile[data-dp="speed"]')
        p.pg.evaluate("() => { const r = document.getElementById('blSpeed'); r.value = 10; r.dispatchEvent(new Event('input', { bubbles: true })); }")
        p.pg.click("#blSizeBtn")
        p.pg.evaluate("() => { const r = document.getElementById('blSizeBar'); r.value = 90; r.dispatchEvent(new Event('input', { bubbles: true })); }")
        p.pg.click("#blInkBtn")
        p.pg.click("#blInks .color-dot[data-color='#0078bf']")
        p.pg.click("#blLineBtn")
        got = look()
        want = dict(style="script", weight=14, speed=10, size=.09, ink="#0078bf", align="center")
        check("each tool is the words' alone: a style, a thickness, an outline, a speed, a size, an ink and the way they line up, all kept with them, the caret where it was", all(got[k] == v for k, v in want.items()) and got["rim"]["edge"] == "#ff48b0" and focus, json.dumps([got, focus]))
        said = p.pg.evaluate("() => [document.getElementById('blLineBtn').getAttribute('aria-label'), document.getElementById('blSizeBarOut').textContent, document.getElementById('blInkBtn').classList.contains('on'), document.getElementById('blStyle').hidden]")
        check("...and each says what it holds, one drawer open at a time", said[0] == "Line up, in the middle" and said[1].endswith("px") and said[2] and said[3], json.dumps(said))
        undone = []
        for _ in range(7):
            p.pg.click("#blUndoBtn")
            undone.append(p.pg.evaluate("() => { const l = SkriblSides.words.look(); return [l.align, l.ink, l.size, l.speed, l.rim.edge, l.weight, l.style]; }"))
        check("...taken back one at a time, a slider's whole run one step", undone[0][0] == "left" and undone[1][1] is None and undone[2][2] == .05 and undone[3][3] == 8 and undone[4][4] is None and undone[5][5] == 4 and undone[6][6] == "skribl" and p.words() == "One two three", json.dumps(undone))
        for _ in range(7):
            p.pg.click("#blRedoBtn")
        p.pg.evaluate("() => clearAllWithUndo()")
        waits.until(p.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'skribl'"), "a new drawing")
        nxt = p.pg.evaluate("() => { const l = SkriblSides.words.look(); return [l.style, l.size, l.weight, l.speed, l.rim.edge, l.ink, l.align]; }")
        check("...and the next one begins as the last one looked, but for the ink and the side, which are chosen for a paper and for words", nxt == ["script", .09, 14, 10, "#ff48b0", None, "left"] and not p.errs, json.dumps([nxt, p.errs]))
        # Blooby's own outline is the words', never Text's.
        p.turn(); p.write("Hi")
        p.pg.evaluate("() => localStorage.setItem('skribl.text.v1', JSON.stringify({ style: 'blooby', size: .065, his: { line: 9, edge: '#00a95c' }, rim: { line: null, edge: null }, speed: 4 }))")
        p.pg.click("#blStyleBtn"); p.pg.click('#blStyles [data-style="blooby"]')
        waits.until(p.pg, "() => document.getElementById('blWeightTile').previousElementSibling && /Outline/.test(document.querySelector('#blTiles .dp-tile[data-dp=\"weight\"] .dp-k').textContent)", "his outline")
        p.pg.click('#blTiles .dp-tile[data-dp="weight"]')
        p.pg.click("#bloOutline .color-dot[data-color='#ff6c2f']")
        check("...Blooby's letters have an outline of the words' own, and Text's is as it was", look()["his"]["edge"] == "#ff6c2f" and p.pg.evaluate("() => JSON.parse(localStorage.getItem('skribl.text.v1')).his.edge") == "#00a95c", json.dumps(look()["his"]))
        p.ctx.close()

    if row(11):
        KEYS = """(() => { const v = window.visualViewport; window.KB = 0; const h = Object.getOwnPropertyDescriptor(VisualViewport.prototype, 'height').get; Object.defineProperty(v, 'height', { get: () => h.call(v) - window.KB }); window.keysUp = (n) => { window.KB = n; v.dispatchEvent(new Event('resize')); }; })()"""
        WHERE = """() => { const r = (q) => { const e = document.querySelector(q); if (!e) return null; const list = []; for (let x = e; x && x !== document.body; x = x.parentElement) { list.push([x, x.style.transition]); x.style.transition = 'none'; } const g = e.getAnimations(); g.forEach((a) => a.finish && a.effect.getTiming().iterations === 1 && a.finish()); const b = e.getBoundingClientRect(); list.forEach(([x, w]) => { x.style.transition = w; }); return [Math.round(b.top), Math.round(b.bottom)]; };
          return { bar: r('.header'), tabs: r('#modeTab'), away: document.getElementById('modeTab').classList.contains('away'), paper: r('.canvas-wrap'), dock: r('#bloobDock'), tray: r('.bl-drawer:not([hidden])'), page: [scrollY, document.documentElement.scrollWidth], over: document.querySelector('.header').classList.contains('over-canvas') }; }"""
        for shape in ("tall", "wide"):
            p = Pad(b, before=lambda g: g.add_init_script(KEYS), **PHONE)
            if shape == "wide":
                p.pg.evaluate("() => { establishEditorCanvas(816, 612); layoutEditorCanvas(); }")
            p.turn()
            rest = p.pg.evaluate(WHERE)
            drawn = p.pg.evaluate("() => ['penToolBtn', 'eraserToolBtn', 'shapeToolBtn', 'undoBtn', 'redoBtn', 'mediaOpenBtn'].map((i) => { const r = document.getElementById(i).getBoundingClientRect(); return r.left + r.width / 2; })")
            mine = p.pg.evaluate("() => [...document.querySelectorAll('.bl-tool')].map((e) => { const r = e.getBoundingClientRect(); return r.left + r.width / 2; })")
            r = p.pg.locator("#bloobPaper").bounding_box()
            p.pg.touchscreen.tap(r["x"] + r["width"] / 2, r["y"] + r["height"] / 2)
            p.pg.evaluate("() => { keysUp(396); setTimeout(() => keysUp(396), 90); }")
            waits.settle(p.pg, 600)
            p.pg.keyboard.type("Nobody asked her")
            waits.settle(p.pg, 500)
            up = p.pg.evaluate(WHERE)
            check(f"a phone, {shape} paper, the keyboard up: the bar is away, the tabs and the paper at the top of the screen, the tools standing on the keys", up["bar"][1] <= 0 and up["tabs"][0] == 8 and up["paper"][0] == 36 and up["dock"][1] <= 416 and not up["away"], json.dumps(up))
            stands = []
            for q in ("#blStyleBtn", "#blSizeBtn", "#blInkBtn"):
                p.pg.click(q)
                p.pg.evaluate("() => keysUp(0)")
                waits.settle(p.pg, 700)
                stands.append(p.pg.evaluate(WHERE))
            s = stands[0]
            check("...a drawer comes in the keyboard's place, the bar back and the tabs under it, the paper over the tools and the tools on the drawer, and the page never moves", s["bar"][0] >= 0 and s["tabs"][0] >= s["bar"][1] and not s["away"] and not s["over"] and s["dock"][0] >= 300 and s["tray"][0] >= s["dock"][1] and s["tray"][1] <= 812 and all(x["page"] == [0, 402] for x in stands), json.dumps(stands))
            check("...from one drawer to the next the tools stand still (under six pixels)", max(x["dock"][0] for x in stands) - min(x["dock"][0] for x in stands) < 6, json.dumps([x["dock"] for x in stands]))
            p.pg.click("#blInkBtn")
            waits.settle(p.pg, 700)
            check("...shut, everything is where it was", p.pg.evaluate(WHERE) == rest, json.dumps([rest, p.pg.evaluate(WHERE)]))
            if shape == "tall":
                check("...and each of the words' tools stands just where one of the drawing's does", len(mine) == len(drawn) and max(abs(a - c) for a, c in zip(mine, drawn)) <= .6, json.dumps([[round(a - c, 2) for a, c in zip(mine, drawn)]]))
                p.pg.click("#blSizeBtn"); waits.settle(p.pg, 600)
                r = p.pg.locator("#bloobPaper").bounding_box()
                p.pg.touchscreen.tap(r["x"] + 120, r["y"] + 60)
                p.pg.evaluate("() => keysUp(396)")
                waits.settle(p.pg, 700)
                check("...a tap on the paper puts the drawer away and the keyboard stands where it was", p.pg.evaluate("() => [document.getElementById('blSize').hidden, document.activeElement === SkriblSides.words.field]") == [True, True] and p.pg.evaluate(WHERE)["paper"][0] == 36 and not p.errs, json.dumps(p.errs))
                p.pg.click('.mode-side[data-side="skribl"]')
                p.pg.evaluate("() => keysUp(0)")
                waits.until(p.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'skribl'"), "the drawing")
                waits.settle(p.pg, 600)
                end = p.pg.evaluate(WHERE)
                check("...turned back while writing, the bar, the paper and the tools are where the drawing has them", end["paper"] == rest["paper"] and end["bar"] == rest["bar"] and p.pg.evaluate("() => ['bl-typing', 'bl-tray', 'bl-under', 'on-bloob'].every((c) => !document.body.classList.contains(c)) && document.querySelectorAll('.bl-moves').length === 0"), json.dumps(end))
            p.ctx.close()

    if row(12):
        # The account's drafts, stood in for: what is sent, and the copy it answers with.
        def studio(pg):
            pg.STORE = {}
            pg.SENT = []

            def page(r):
                a = r.fetch()
                body = re.sub(r"window\.SKRIBL_DRAFTS = \{.*?\};", 'window.SKRIBL_DRAFTS = { api: "/api/drafts", signedIn: true, who: "u1", limit: 100, studio: true };', a.text())
                r.fulfill(response=a, body=body)

            def api(r):
                m, id_ = r.request.method, r.request.url.split("/api/drafts")[1].strip("/")
                if m == "GET" and not id_:
                    return r.fulfill(json={"items": []})
                if m == "GET":
                    d = pg.STORE.get(id_)
                    return r.fulfill(json=dict(d, id=id_)) if d else r.fulfill(status=404, json={"error": "Draft not found."})
                body = json.loads(r.request.post_data)
                id_ = id_ or f"d{len(pg.STORE) + 1}"
                pg.SENT.append([m, id_, body["payload"]])
                pg.STORE[id_] = {"kind": "pad", "title": body["title"], "payload": body["payload"], "updatedAt": f"2026-12-27T10:00:{len(pg.SENT):02d}"}
                return r.fulfill(status=201 if m == "POST" else 200, json={"id": id_, "title": body["title"], "updatedAt": pg.STORE[id_]["updatedAt"]})
            pg.route("**/skribl-pad*", page)
            pg.route("**/api/drafts**", api)
        c = b.new_context(**DESK)
        p = Pad(b, ctx=c, before=studio)
        p.turn(); p.write("First the words")
        p.turn("skribl")
        waits.until(p.pg, "() => SkriblSavedDrafts.current()", "the Studio has it")
        first = [p.pg.SENT[-1][0], p.pg.SENT[-1][2]["bloob"]["text"], len(p.pg.SENT)]
        store, sent = p.pg.STORE, p.pg.SENT
        p.pg.close()

        def again(pg):
            studio(pg)
            pg.STORE, pg.SENT = store, sent
        p = Pad(b, ctx=c, before=again)
        p.line()
        waits.until(p.pg, "() => SkriblSavedDrafts.current() && !SkriblSavedDrafts.keeping()", "the same piece")
        p.pg.wait_for_timeout(200)
        check("words turned from go to the Studio, where there is one, before a line is drawn; come back to and drawn on, it is that same piece further along, and never a second", first == ["POST", "First the words", 1] and len(store) == 1 and sent[-1][0] == "PUT" and sent[-1][2]["bloob"]["text"] == "First the words" and sent[-1][2]["frames"][0]["strokes"], json.dumps([first, list(store), [[x[0], x[1]] for x in sent]]))
        n = len(sent)
        p.turn(); p.turn("skribl")
        p.pg.wait_for_timeout(400)
        quiet = len(sent) == n
        p.turn(); p.write(", then more"); p.turn("skribl")
        p.pg.wait_for_timeout(600)
        check("...looked at and turned from, nothing is sent; a word more, and it is", quiet and len(sent) == n + 1 and sent[-1][2]["bloob"]["text"] == "First the words, then more", json.dumps([quiet, n, len(sent), sent[-1][2]["bloob"] and sent[-1][2]["bloob"]["text"]]))
        p.turn(); p.pg.keyboard.press("Control+a"); p.pg.keyboard.press("Backspace"); p.turn("skribl")
        p.pg.wait_for_timeout(600)
        check("...rubbed out, the save says there are none (null), which a page from before there was a back never says", "bloob" in sent[-1][2] and sent[-1][2]["bloob"] is None and len(sent) == n + 2, json.dumps([len(sent), sent[-1][2].get("bloob", "unsaid")]))
        p.pg.close()
        # Released from the Studio: let go with the post only if the post has all of it.
        store["d1"]["payload"]["bloob"] = {"v": 1, "at": 7, "text": "Mine", "look": {}}
        store["d1"]["updatedAt"] = "2026-12-27T11:00:00"      # (written on another phone since)
        p = Pad(b, ctx=c, query="?draft=d1&release=1", before=again)
        waits.until(p.pg, "() => SkriblSavedDrafts.current() === 'd1' || document.querySelector('.sdrafts-ask')", "the piece")
        p.pg.evaluate("() => { const o = document.querySelector('.sdrafts-ask .othertab-open'); if (o) o.click(); }")
        waits.until(p.pg, "() => SkriblSavedDrafts.current() === 'd1' && bloobKept()", "with its words")
        held = p.pg.evaluate("() => SkriblSavedDrafts.releasing()")
        gone = p.pg.evaluate("() => { bloobLaid(null); return SkriblSavedDrafts.releasing(); }")
        check("a piece released with words on its back stays in the Studio with them; one with none goes with its post, as before", held is None and gone == "d1", json.dumps([held, gone]))
        c.close()

    if row(13):
        p = Pad(b)
        p.turn()
        bad = []
        for look in ({"style": "comic", "size": "huge", "weight": None, "speed": 99, "ink": "red", "align": "up", "his": 4, "rim": "x"}, {}, None, {"style": ["print"], "size": -4, "ink": "#12345", "rim": {"line": -2, "edge": 7}}, {"size": 9, "weight": 900, "speed": -1}):
            got = p.pg.evaluate("async (l) => { bloobLaid({ v: 1, at: 1, text: 'It stands', look: l }); await new Promise((r) => setTimeout(r, 60)); const w = SkriblSides.words, n = w.now(); return [w.field.value, n.rows.length, n.cap > 0 && isFinite(n.cap), JSON.stringify(bloobKept().look) === JSON.stringify(l)]; }", look)
            if got[0] != "It stands" or not 1 <= got[1] <= 3 or got[2:] != [True, True]:
                bad.append([look, got])
        check("a look nobody could have made (another page's, a file's, none) leaves the words standing and is kept as it came until somebody changes it", not bad and not p.errs, json.dumps([bad, p.errs]))
        got = p.pg.evaluate("""async () => { localStorage.removeItem('skribl.letters.v1'); bloobLaid({ v: 1, at: 1, text: 'In my hand', look: { style: 'yours', size: .06 } }); await skriblSide('bloob'); await new Promise((r) => setTimeout(r, 900));
          const w = SkriblSides.words, ink = [...document.querySelectorAll('.bl-tile')].some((c) => c.getContext('2d').getImageData(0, 0, c.width, c.height).data.some((v, i) => i % 4 === 3 && v > 60)); return [ink, bloobKept().look.style, w.look().style]; }""")
        p.write("!")
        check("words in a hand this device has not got are shown in Skribl's, and are still in Yours in what is kept, a letter more or none", got == [True, "yours", "yours"] and p.pg.evaluate("() => bloobKept().look.style") == "yours", json.dumps(got))
        p.pg.evaluate("() => bloobLaid({ v: 1, at: 1, text: 'x'.repeat(9000) + ' the end', look: {} })")
        p.pg.wait_for_timeout(200)
        check("more words than can be typed here are kept whole", p.pg.evaluate("() => [SkriblSides.words.field.value.length, serializeAutosave().bloob.text.endsWith('the end')]") == [9008, True], json.dumps(p.pg.evaluate("() => SkriblSides.words.field.value.length")))
        p.ctx.close()

    if row(14):
        p = Pad(b)
        p.line()
        p.pg.click("#postBtn")
        waits.until(p.pg, "() => document.getElementById('postSheet').getClientRects().length > 0", "the Post sheet")
        none = p.pg.evaluate("() => document.getElementById('postBloob').hidden")
        p.pg.keyboard.press("Escape")
        p.pg.wait_for_timeout(500)
        p.turn(); p.write()
        p.pg.click("#postBtn")
        waits.until(p.pg, "() => !document.getElementById('postBloob').hidden", "the line")
        line = p.pg.evaluate("() => { const e = document.getElementById('postBloob'), r = e.getBoundingClientRect(); return [e.textContent, r.width > 0 && r.bottom < innerHeight]; }")
        sent = []
        plain = lambda d: gzip.decompress(d) if d[:2] == b"\x1f\x8b" else d  # noqa: E731
        p.pg.on("request", lambda r: sent.append(json.loads(plain(r.post_data_buffer))) if r.method == "POST" and r.url.rstrip("/").endswith("/api/skribls") else None)
        p.pg.fill("#postTitleInput", "With words")
        p.pg.click("#postSubmitBtn")
        waits.until(p.pg, "() => /Posted!/.test(document.getElementById('postSheet').innerText)", "it is posted")
        p.pg.wait_for_timeout(300)
        kept = p.pg.evaluate(SLOT)
        check("the Post sheet says the words stay, only where there are some; what is posted says nothing of them; and once it is, this device's copy still has them with the drawing", none is True and "stays with you" in line[0] and line[1] and len(sent) == 1 and "bloob" not in json.dumps(sent[0]) and POEM.split("\n")[0] not in json.dumps(sent[0]) and kept and kept["bloob"]["text"] == POEM and kept["strokes"], json.dumps([none, line, len(sent), kept and kept.get("bloob")]))
        p.ctx.close()
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{len(results) - len(bad)}/{len(results)} passed" + ("" if not bad else "  FAILURES: " + "; ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
