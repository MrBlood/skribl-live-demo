#!/usr/bin/env python3
"""A drawing's words on the back of its paper, in the Pad (FUTURE.md 6az, step 1; lib/bloobside.js, editor_bloob.js, lib/sidepill.js,
_skribl_bloob_keep.html). The typing itself is verify_bloob.py's; what is asked of the pill is in pill.py, for Flip's suite too.

NOTHING ANYBODY WRITES THERE IS EVER LOST is what most of these rows are for: the words are the drawing's in every place it is kept, on a
page whose own files for them never came as on one that has them.

  1. the pill in the bar of the Pad's own page and a post's, and blooby. with one small tab on the paper wherever the Pad draws for something else; its words
     readable light and dark; what a finger meets, asked of the page; every width of phone; and a line may begin right under the bar.
  2. pressed, the card goes over and the drawing fades under the words with it, never back and never a jump, and lands exactly where it rests; PUSHED, the paper is
     as far as the card, and let go early nothing has happened; the drawing stays under the words, pale, and is as it was when it is back; with no
     motion wanted it is simply the other side; and a press before the page's own files have run is a press all the same.
  3. the drawing is left as it is: a pointer on the words draws nothing, a key is the words' or nobody's, and each side has its own Undo.
  4. kept on this device: typed, closed, come back to (on the side it was left on), with a line drawn and with none; and every few seconds while
     somebody writes without a pause.
  5. New takes both sides, and its Undo brings both back; a file and a draft carry them; a post, a link and a host never do. ONLY WORDS: a small
     picture of them, not of a blank paper, and opened on them.
  6. another tab's drawing with words, kept for later, is filed with them; one drawing in two tabs, words in each; and both closed in one breath.
  7. ANY OF THE FILES NOT COMING: the words kept are said again as they were, at every save; the tab says it could not; and it comes when it can.
  8. the take: the time spent on the words is not a hole in the replay, and its readout stands still.
  9. Play is the words' on their side, and the drawing's on its own.
 10. the tools: a style, a size, a line, an ink, an outline, each kept with the words; a slider's run is one step of Undo; the next one begins as the last looked.
 11. a phone: the bar, and the pill in it, stay while the keyboard is up, but where there would be no room to write; a drawer in the keyboard's place, the tools
     standing still from one to the next; and what is said is never on the pill.
 15. the pill and what else is there: a desk's speeds hang clear of it, and a take on a phone has its place until Done; and the
     paper is put on whole pixels only at rest, never while a drawer carries it; and a loop sounding in the music drawer stops as the paper is turned.
 12. the Studio: words first and a drawing after is one piece; a save says `null` where there are none; a piece released stays there with its words.
 13. a look nobody could have made (a file's, a newer page's): the paper stands all the same; Yours on a device with no hand is stood in for, and kept.
 14. after a post the copy with the words stays, and the sheet had said they stay with you.

PADBLOOB_ONLY=<n>[,<m>] runs those rows (calibration). PADBLOOB_ENGINE=webkit asks another engine (cal/lab-iphone-engine, harness/lab/pad).
"""
import gzip
import io
import json
import math
import os
import re
import struct
import sys
import tempfile
import time
import wave

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assertions import make_check  # noqa: E402
import browsing  # noqa: E402
import pill  # noqa: E402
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


def part(n):
    """Run what follows, if it is asked for. What stops it is a red row of its own, and the others go on."""
    def run(f):
        if ONLY and str(n) not in ONLY:
            return
        try:
            f()
        except Exception as e:  # noqa: BLE001 -- said as a row
            check(f"part {n} came to its end", False, f"{type(e).__name__}: {e}"[:600])
    return run


PAD = BASE + "/skribl-pad"
PNG = ("data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAoAAAAKCAYAAACNMs+9AAAAFUlEQVR42mNk+M9Qz0AEYBxVSF+FABJADveWkH6oAAAAAElFTkSuQmCC")
DESK = dict(viewport={"width": 1280, "height": 860}, device_scale_factor=1)
PHONE = dict(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True)
POEM = "Nobody asked her.\nShe came with the house"
QUIET = "() => { try { localStorage.setItem('skribl.hello.v1', '1'); } catch (e) {} }"
SLOT = "() => JSON.parse(localStorage.getItem('skribl_autosave_v1') || 'null')"
SIDE = "(s) => !!window.SkriblSides && SkriblSides.side() === s && !SkriblSides.moving()"


class Pad:
    """A Pad in a context of its own, or in one that is given (a page closed and come back to)."""
    def __init__(self, b, ctx=None, query="", before=None, **kw):
        self.ctx = ctx or b.new_context(**(kw or DESK))
        self.ctx.set_default_timeout(12000)
        self.ctx.set_default_navigation_timeout(60000)      # (a server just started reads its files through at the first asking)
        self.pg = self.ctx.new_page()
        self.errs = []
        self.pg.on("pageerror", lambda e: self.errs.append(str(e)[:200]))
        if before:
            before(self.pg)
        self.pg.goto(PAD + query)
        waits.until(self.pg, "() => window.__skriblBoot && __skriblBoot.pad && !!window.SkriblSidePill", "the Pad")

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
        self.pg.click(f'.sp-side[data-side="{to}"]')
        waits.until(self.pg, SIDE.replace("(s)", "()").replace("=== s", f"=== '{to}'"), f"the {to} side")

    def write(self, text=POEM):
        self.pg.evaluate("() => SkriblSides.words.start()")
        self.pg.keyboard.type(text)

    def words(self):
        return self.pg.evaluate("() => { const b = bloob.kept(); return b && b.text; }")

    def flush(self):
        self.pg.evaluate("() => flushPadDraft()")
        return self.pg.evaluate(SLOT)


def song(seconds=6, rate=8000, f0=220.0):
    buf = io.BytesIO()
    w = wave.open(buf, "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
    w.writeframes(b"".join(struct.pack("<h", int(9000 * math.sin(2 * math.pi * f0 * i / rate))) for i in range(int(seconds * rate))))
    w.close()
    return dict(name="s.wav", mimeType="audio/wav", buffer=buf.getvalue())


def no_keeper(route):
    """An editor's page as it was just before it had a keeper of the words (_skribl_bloob_keep.html), its files the new ones: what somebody has who opens it
    in the moment Blooby is being updated."""
    a = route.fetch()
    out = re.sub(r"<script nonce=\"[^\"]*\">\s*window\.SkriblBloobKeep = .*?</script>", "", a.text(), flags=re.S)
    route.fulfill(status=a.status, headers={k: v for k, v in a.headers.items() if k.lower() not in ("content-encoding", "content-length")}, body=out)


with sync_playwright() as pw:
    b = getattr(pw, os.environ.get("PADBLOOB_ENGINE", "chromium")).launch()

    @part(1)
    def _():
        p = Pad(b, **PHONE)
        t = pill.look(p.pg)
        check("the pill in the Pad's own bar, where the word blooby. stood: Pad, the side that is up, and Bloob, each a button that says so; 144 by 34 and level with Post; nothing stands on the paper, which begins where the bar ends, on whole pixels; and Tune's button is gone from the bar",
              t["words"] == ["Pad", "Bloob"] and t["pressed"] == ["true", "false"] and t["named"][1].startswith("Bloob") and t["group"] == "group: The two sides of the paper" and t["box"][2:] == [144, 34] and abs(t["level"]) <= .6
              and 0 <= t["under"] <= 1 and t["whole"] == [0, 0] and t["onPaper"] == 0 and t["brand"] == 0 and not t["tune"], json.dumps(t))
        m, ring = pill.meets(p.pg), []
        p.pg.evaluate("() => { document.querySelector('.sp-side').focus(); }")
        for k in range(2):
            if k == 0:
                p.pg.keyboard.press("Shift+Tab")      # (come to by the keyboard, or there is no ring)
            p.pg.keyboard.press("Tab")
            ring.append([p.pg.evaluate("() => document.activeElement.dataset.side")] + pill.ringed(p.pg))
        p.pg.keyboard.press("Enter")
        waits.until(p.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'bloob'"), "the words, by a key")
        key = pill.state(p.pg)
        check("...a finger meets one word or the other to the very middle, from end to end and a whole 44 tall, and the bar's own buttons have theirs; and by a keyboard the ring is round the word one is on, and not the other, and Enter turns the paper",
              m["mid"] == m["ends"] == ["skribl", "bloob"] and min(m["tall"]) >= 44 and not m["short"] and ring == [["skribl", True, False], ["bloob", False, True]] and key["on"] == "Bloob" and not p.errs, json.dumps([m, ring, key, p.errs]))
        p.ctx.close()
        reads = {}
        for scheme in ("light", "dark"):
            p = Pad(b, **dict(PHONE, color_scheme=scheme))
            reads[scheme] = pill.painted(p.pg)
            p.turn()
            p.pg.wait_for_timeout(300)
            reads[scheme] += pill.painted(p.pg)
            p.ctx.close()
        check("...its two words read on what is painted behind them at 4.5 to 1 or more, light and dark, on the card and in the groove, whichever side is up", all(min(v) >= 4.5 for v in reads.values()), json.dumps(reads))
        # THE SLIDER IS IN THE MIDDLE OF ITS SLOT: dot for dot at one, two and three dots a pixel, light and dark.
        lies = {}
        for scheme in ("light", "dark"):
            for dots in (1, 2, 3):
                p = Pad(b, **dict(PHONE, color_scheme=scheme, device_scale_factor=dots))
                lies[f"{scheme}, {dots}"] = pill.middle(p.pg)
                p.ctx.close()
        check("...the slider lies in the exact middle of its slot, as painted, light and dark, at one, two and three dots a pixel and at both ends; the slot's edge can be seen above it as it can below, and the gap round it is one color", all(pill.level(m) for m in lies.values()), json.dumps(lies))
        if not os.environ.get("PADBLOOB_ENGINE"):      # (a computer's screen at the scales Windows has, in a browser that is itself at each: one told to imitate it rounds as no screen does)
            lies = {}
            for scale in (1.25, 1.5, 1.75):
                wide = pw.chromium.launch(args=[f"--force-device-scale-factor={scale}", f"--window-size={round(1920 / scale)},{round(1010 / scale)}"])
                for scheme in ("light", "dark"):
                    p = Pad(wide, no_viewport=True, color_scheme=scheme)
                    lies[f"{scheme}, {scale}"] = pill.middle(p.pg)
                    p.ctx.close()
                wide.close()
            check("...and on a computer's screen at 125, 150 and 175%", all(pill.level(m) for m in lies.values()), json.dumps(lies))
            tells = {}
            for scheme in ("light", "dark"):      # (Chromium's: the iPhone's engine has no such thing to ask for)
                p = Pad(b, **dict(DESK, color_scheme=scheme, forced_colors="active"))
                tells[scheme] = pill.told(p.pg)
                p.turn()
                p.pg.wait_for_timeout(300)
                tells[scheme] += pill.told(p.pg)
                p.ctx.close()
            check("...and in the system's own contrast colors, light and dark, whichever side is up, the slider is told from the slot, both words read, and the slot has an edge", all(min(v) >= 3 and min(v[1:3] + v[5:7]) >= 4.5 for v in tells.values()), json.dumps(tells))
        # The bar at every width, on the Pad's own page and in a post (whose way back is there, and whose button says Add): blank, drawn on, and on the words.
        tight, seen = [], []
        for query in ("", "?compose=1&bloob=1"):
            for w in (320, 344, 360, 375, 393, 430, 640, 1024):
                p = Pad(b, query=query, viewport={"width": w, "height": 780}, **({"is_mobile": True, "has_touch": True} if w < 641 else {}))
                got = [pill.room(p.pg)]
                p.line(y=.3)
                p.pg.wait_for_timeout(250)
                got.append(pill.room(p.pg))
                p.turn(); p.write("Hi")
                p.pg.wait_for_timeout(350)
                got.append(pill.room(p.pg))
                seen.append([w, [g["pill"] for g in got]])
                tight += [[query, w, k, g] for k, g in zip(("blank", "drawn", "words"), got) if not pill.roomy(g)]
                p.ctx.close()
        check("...and from 320 to 1024 wide, on its own page and in a post, blank, drawn on and on the words, nothing in the bar is over anything else or off its end, and both words are whole: the pill gives way from 144 to 99 and is never put away", not tight, json.dumps(tight or seen)[:900])
        # A line begun right under the bar is a line, and turns nothing over.
        p = Pad(b, **PHONE)
        r, f = p.pg.locator('.sp-side[data-side="bloob"]').bounding_box(), p.pg.locator(".canvas-wrap").bounding_box()
        for d in (1, 3, 6):
            p.pg.mouse.move(r["x"] + 40, f["y"] + d)
            p.pg.mouse.down(); p.pg.mouse.move(r["x"] + 20, f["y"] + 90, steps=5); p.pg.mouse.up()
        drew = p.pg.evaluate("() => [strokes.filter((q) => q.start).length, document.querySelector('.sp-side[aria-pressed=\"true\"]').textContent.trim()]")
        check("...a line begun one, three and six pixels into the paper, right under the pill, is drawn, and nothing is turned over", drew == [3, "Pad"], json.dumps(drew))
        p.ctx.close()
        one = {}
        for what, q in (("a post whose host takes no words", "?compose=1"), ("a comment", "?compose=1&into=comment"), ("a face", "?compose=1&face=1"), ("Your hand", "?letters=1"), ("a wrapping paper", "?compose=1&paper=1"), ("a gift's tune", "?compose=1&tune=1")):
            c = b.new_context(**DESK)
            g = c.new_page()
            g.goto(PAD + q)
            one[what] = g.evaluate("() => [document.querySelectorAll('.canvas-area > :not(.canvas-wrap):not([hidden])').length, document.querySelectorAll('.side-pill, .sp-side').length, !!window.skriblSide, document.querySelectorAll('.header .brand').length, document.querySelectorAll('.header #tuneBtn').length]")
            c.close()
        check("...and where the Pad draws for something else there is no pill: the bar says whose it is, nothing stands on the paper, nothing there turns, and Tune is in the ⋯ there too", all(v == [0, 0, False, 1, 0] for v in one.values()), json.dumps(one))

    @part(2)
    def _():
        p = Pad(b)
        p.line()
        p.turn(); p.write(); p.turn("skribl")      # (its files in, its words there)
        said = {to: pill.film(p.pg, to) for to in ("bloob", "skribl")}
        check("a word pressed: the card goes to it from where it stands and the words' paper comes with it over the drawing (or goes), both ways, never back, never more than a third of the way in one frame, and the letters stay where they are as it goes by",
              all(pill.glides(m, to) for to, m in said.items()), json.dumps(said))
        # Its first moment and its last, held, against the page at rest: nothing hops as it sets out or lands. On a phone too, whose paper may stand on half a pixel.
        HELD = """(to) => { const later = window.setTimeout; window.setTimeout = (f, ms, ...a) => later(f, ms > 700 && ms < 900 ? 6e4 : ms, ...a);      // (it lands by itself in a second: held, it waits)
            document.querySelector('.sp-side[data-side="' + to + '"]').click(); return new Promise((ok) => { const go = () => { const w = document.getElementById('bloobPaper'); window.RUNS = document.getAnimations().filter((a) => a.effect.getKeyframes().length > 20); if (!RUNS.some((a) => a.effect.target === w)) return requestAnimationFrame(go); window.setTimeout = later; hold(0).then(() => ok(RUNS.length)); }; go(); }); }"""
        from PIL import Image, ImageChops
        off, kept = [], p
        for where in ("desk", "phone"):
            if where == "phone":
                p = Pad(b, **PHONE)
                p.line(); p.turn(); p.write(); p.turn("skribl")
            p.pg.add_style_tag(content="#addTakePill, .toast, .autosave-status { visibility: hidden !important; }")      # (what is on the frame has a fade of its own: asked below)
            p.pg.evaluate("() => { window.hold = (t) => { RUNS.forEach((a) => { a.pause(); a.currentTime = t; }); return new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(ok))); }; }")
            area = p.pg.evaluate("() => { const f = document.querySelector('.canvas-wrap').getBoundingClientRect(); return { x: f.left - 4, y: f.top - 4, width: f.width + 8, height: f.height + 8 }; }")
            shot = lambda: Image.open(io.BytesIO(p.pg.screenshot(clip=area))).convert("RGB")  # noqa: B023, E731

            def apart(a, z):
                """The furthest any of the screen's pixels is from what it was, and how many are plainly another colour."""
                h = ImageChops.difference(a, z).convert("L").histogram()
                return [max(i for i, v in enumerate(h) if v), sum(h[8:])]
            for to in ("bloob", "skribl"):
                p.pg.mouse.move(5, 5)
                p.pg.wait_for_timeout(350)
                rest = shot()
                n = p.pg.evaluate(HELD, to)
                first = shot()
                p.pg.evaluate("() => hold(339.9)")
                last = shot()
                p.pg.evaluate("() => RUNS.forEach((a) => a.play())")
                waits.until(p.pg, SIDE.replace("(s)", "()").replace("=== s", f"=== '{to}'"), "the landing")
                p.pg.evaluate("() => { if (document.activeElement) document.activeElement.blur(); }")
                p.pg.wait_for_timeout(350)
                off.append([where, to, n, apart(rest, first), apart(last, shot())])
        check("...held at its first moment the paper is the paper as it was, and at its last as it will rest, ground, ink and edge: nothing hops, a desk and a phone", len(off) == 4 and all(o[2] == 3 and o[3][1] < 40 and o[4][1] < 40 for o in off), json.dumps(off))
        p.ctx.close()
        p = kept
        # Under way by itself, in a page that does not read it every frame.
        p.pg.evaluate("() => { window.SEEN = null; document.querySelector('.sp-side[data-side=\"bloob\"]').click(); const w = document.getElementById('bloobPaper'); const go = () => { if (!w.getAnimations().length) return requestAnimationFrame(go); let n = 0; const ask = () => { if (n++ < 4) return requestAnimationFrame(ask); SEEN = [w, document.getElementById('sideCard')].map((e) => e.getAnimations().map((a) => [a.playState, a.currentTime > 0])); }; ask(); }; go(); }")
        waits.until(p.pg, "() => window.SEEN !== null", "the look")
        check("...and both are under way a few frames after it begins, with nobody reading them", p.pg.evaluate("() => SEEN") == [[["running", True]]] * 2, json.dumps(p.pg.evaluate("() => SEEN")))
        errs = p.errs
        p.ctx.close()
        p = Pad(b, reduced_motion="reduce", **DESK)
        p.turn()
        p.pg.evaluate("() => { window.MOVED = 0; const go = () => { MOVED += document.getAnimations().filter((a) => a.effect.getKeyframes().length > 20).length; requestAnimationFrame(go); }; go(); }")
        p.turn("skribl"); p.turn()
        at = p.pg.evaluate("() => [MOVED, getComputedStyle(document.getElementById('zoomLayer')).visibility, document.getElementById('bloobPaper').hidden]") + [pill.state(p.pg)["card"]]
        check("...and for somebody who wants no motion it is simply the other side", at == [0, "hidden", False, 1] and not errs + p.errs, json.dumps([at, errs, p.errs]))
        p.ctx.close()
        # Pressed there and back at once: it ends where it was last asked to be.
        p = Pad(b)
        p.turn(); p.turn("skribl")
        p.pg.evaluate("() => { const s = document.querySelectorAll('.sp-side'); s[1].click(); s[0].click(); s[1].click(); s[0].click(); }")
        waits.until(p.pg, "() => SkriblSides.side() === 'skribl' && !SkriblSides.moving() && !document.body.classList.contains('on-bloob')", "the last one asked for", 6000)
        p.pg.wait_for_timeout(400)
        four = pill.state(p.pg)
        p.pg.evaluate("() => { const s = document.querySelectorAll('.sp-side'); s[1].click(); setTimeout(() => { window.MID = SkriblSides.moving(); s[0].click(); }, 170); }")
        waits.until(p.pg, "() => window.MID !== undefined && !SkriblSides.moving() && SkriblSides.side() === 'skribl'", "back again", 6000)
        p.pg.wait_for_timeout(400)
        mid = [p.pg.evaluate("() => MID"), pill.state(p.pg)]
        rest = lambda q: [q["card"], q["paper"], q["on"], q["side"], q["moving"], q["body"]] == [0, 0, "Pad", "skribl", False, False]  # noqa: E731
        check("...pressed four times in one breath, or again half way across, it ends on the side that was asked for last, the card there too", rest(four) and mid[0] is True and rest(mid[1]) and not p.errs, json.dumps([four, mid, p.errs]))
        # Pressed where it is already: it moves a little, that way, and comes back; nothing is turned.
        nudge = p.pg.evaluate("""() => new Promise((ok) => { const out = [], c = document.getElementById('sideCard'), w = document.querySelector('.sp-well'); document.querySelector('.sp-side').click(); let n = 0; const go = () => { out.push((c.getBoundingClientRect().left - w.getBoundingClientRect().left - .967) / c.getBoundingClientRect().width); if (n++ < 40) requestAnimationFrame(go); else ok([Math.max(...out), out[out.length - 1], SkriblSides.moving(), SkriblSides.side()]); }; requestAnimationFrame(go); })""")
        check("...the word it is on, pressed, moves the card a little the way it goes, and it comes back", .05 < nudge[0] < .16 and abs(nudge[1]) < .01 and nudge[2:] == [False, "skribl"], json.dumps(nudge))
        p.ctx.close()

        # ---- pushed ----
        for kw in (PHONE, DESK):
            where = "a phone" if kw is PHONE else "a desk"
            p = Pad(b, **kw)
            p.line(done=False)
            p.turn() if kw is DESK else (p.pg.click("#recordBtn"), p.turn())
            p.write(); p.turn("skribl")
            p.pg.evaluate("() => _padDrawerCtl.open('draw')")
            waits.settle(p.pg, 600)
            was = p.pg.evaluate("() => [_padDrawerCtl.current(), recording, recording ? Date.now() - startTime : 0]")
            t0 = p.pg.evaluate("() => performance.now()")
            held = pill.push(p.pg, 1 / 3)
            p.pg.wait_for_timeout(500)
            now, gone = p.pg.evaluate("() => [_padDrawerCtl.current(), recording, recording ? Date.now() - startTime : 0]"), p.pg.evaluate("() => performance.now()") - t0
            clock = abs(now[2] - was[2] - gone) < 60 if was[1] else True      # (a take goes on: its clock was never held)
            check(f"{where}: pushed a third of the way by a finger, the words are as far there as the card (off softly: a quarter), the drawing still the side that is up; let go, it is all as it was, the drawer open and a take's clock running",
                  abs(held["card"] - .33) <= .03 and .19 <= held["paper"] <= .33 and held["on"] == "Pad" and not held["body"] and rest(pill.state(p.pg)) and now[:2] == was[:2] and clock, json.dumps([held, pill.state(p.pg), was, now, round(gone)]))
            p.pg.evaluate("() => _padDrawerCtl.open(null)")
            waits.settle(p.pg, 500)
            held = pill.push(p.pg, .75)
            waits.until(p.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'bloob'"), "the words, by a push", 5000)
            p.pg.wait_for_timeout(350)
            over = pill.state(p.pg)
            back = pill.push(p.pg, .4)      # (from there, and let go early: still there)
            p.pg.wait_for_timeout(450)
            still = pill.state(p.pg)
            pill.flick(p.pg)
            waits.until(p.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'skribl'"), "the drawing, by a flick", 5000)
            p.pg.wait_for_timeout(350)
            check(f"{where}: ...pushed past the middle it goes on to the words; pushed back less than half way it stays with them; and flicked, it goes",
                  abs(held["card"] - .75) <= .03 and held["paper"] > .8 and [over["card"], over["paper"], over["on"], over["body"]] == [1, 1, "Bloob", True] and abs(back["card"] - .6) <= .03 and back["on"] == "Bloob" and .55 < back["paper"] < .75
                  and [still["card"], still["paper"], still["on"], still["body"]] == [1, 1, "Bloob", True] and rest(pill.state(p.pg)) and not p.errs, json.dumps([held, over, back, still, pill.state(p.pg), p.errs]))
            p.ctx.close()
        p = Pad(b)
        p.line(); p.turn(); p.turn("skribl")
        pill.push(p.pg, .7, let_go=False)      # (past the middle, where letting go would have gone on)
        p.pg.evaluate("() => document.getElementById('sidePill').dispatchEvent(new PointerEvent('pointercancel', { bubbles: true, pointerId: 1 }))")
        p.pg.wait_for_timeout(500)
        cancelled = pill.state(p.pg)
        p.pg.mouse.up()
        p.pg.evaluate("() => { drawing = true; }")
        under = pill.push(p.pg, .8)
        p.pg.wait_for_timeout(500)
        kept = pill.state(p.pg)
        p.pg.evaluate("() => { drawing = false; }")
        wrong = pill.push(p.pg, -.5)      # (away from the other side: it is at its end)
        p.pg.wait_for_timeout(400)
        check("a push the phone takes away, past the middle (a call, a swipe of its own), leaves it where it was; it cannot be pushed from under a line being drawn; and the wrong way it does not go", rest(cancelled) and under["paper"] == 0 and rest(kept) and wrong["card"] == 0 and wrong["paper"] == 0 and rest(pill.state(p.pg)) and not p.errs, json.dumps([cancelled, under, kept, wrong, p.errs]))
        p.ctx.close()

        # ---- the drawing, under its words ----
        pale = {}
        for ground, ink in (("#f6f2ea", "#1f1b2e"), ("#f6f2ea", "#ff6f91"), ("#0d0f14", "#f6f2ea")):
            p = Pad(b, **dict(DESK, device_scale_factor=2))
            p.pg.evaluate("(v) => { const i = document.getElementById('customBgInput'); i.value = v[0]; i.dispatchEvent(new Event('input', { bubbles: true })); color = v[1]; size = 16; }", [ground, ink])
            p.line(.3, .3)
            p.pg.wait_for_timeout(300)
            r = p.pg.locator(".canvas-wrap").bounding_box()
            spot = lambda: [list(Image.open(io.BytesIO(p.pg.screenshot(clip={"x": round(r["x"] + r["width"] * fx), "y": round(r["y"] + r["height"] * fy), "width": 1, "height": 1}))).convert("RGB").getpixel((0, 0))) for fx, fy in ((.3, .3), (.7, .7))]  # noqa: B023, E731
            before = spot()
            mine = p.pg.evaluate("() => [JSON.stringify(strokes), canvas.toDataURL()]")
            p.turn()
            p.pg.wait_for_timeout(400)
            on = spot()
            p.write("Hm")
            word = p.pg.evaluate("() => SkriblSides.words.ink()")
            p.turn("skribl")
            p.pg.wait_for_timeout(400)
            pale[ground + " " + ink] = dict(before=before, on=on, after=spot(), same=mine == p.pg.evaluate("() => [JSON.stringify(strokes), canvas.toDataURL()]"), reads=round(pill.contrast([int(word[i:i + 2], 16) for i in (1, 3, 5)], on[0]), 1), step=round(pill.contrast(on[0], on[1]), 2))
            p.ctx.close()
        dark = pale["#f6f2ea #1f1b2e"]["on"][0]
        check("the drawing stays under its words, pale: there to be seen (1.05 to 1.6 to 1 on its paper), a dark line violet and never grey, a pink one pink, a light one on dark paper violet; the words read over it at 9 to 1; the paper round it is its own colour; and back on the drawing nothing of it has changed",
              all(v["same"] and v["before"] == v["after"] and v["on"][1] == v["before"][1] and 1.05 <= v["step"] <= 1.6 and v["reads"] >= 9 for v in pale.values()) and dark[2] - dark[1] >= 8 and pale["#f6f2ea #ff6f91"]["on"][0][0] - pale["#f6f2ea #ff6f91"]["on"][0][1] >= 12, json.dumps(pale))
        # What is on the frame and not on the drawing (Keep drawing) steps back with it, and is there again.
        p = Pad(b, **PHONE)
        p.line()
        waits.until(p.pg, "() => !document.getElementById('addTakePill').hidden", "Keep drawing")
        ADD = "() => { const e = document.getElementById('addTakePill'), r = e.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return [+(+getComputedStyle(e).opacity).toFixed(1), !!at && e.contains(at)]; }"
        p.pg.wait_for_timeout(500)
        steps = [p.pg.evaluate(ADD)]
        for to in ("bloob", "skribl"):
            p.turn(to)
            p.pg.wait_for_timeout(450)
            steps.append(p.pg.evaluate(ADD))
        check("...and what stands on the drawing (Keep drawing) steps back with it, out of a finger's reach, and is there again with it", steps == [[1, True], [0, False], [1, True]], json.dumps(steps))
        p.ctx.close()
        # THE PILL IS THERE FROM THE FIRST PAINT, and the page's own files are not: pressed while they were on their way, the words' files ran ahead of them and found no page.
        # (One of the page's own held by a switch until the words' files have had their chance to run ahead of it: they are not even asked for.)
        c = b.new_context(**DESK)
        g = c.new_page()
        said_, held_, shut, ahead = [], [], [True], []

        def gate(r):
            if os.environ.get("PADBLOOB_ENGINE") == "webkit":      # (which never lets go of one that was held)
                time.sleep(1.2)
                shut[0] = False
            elif shut[0]:
                return held_.append(r)
            r.continue_()
        g.route("**/static/skribl/app.js*", gate)
        g.on("pageerror", lambda e: said_.append(str(e)[:200]))
        g.on("request", lambda r: ahead.append(r.url) if shut[0] and "/lib/bloobside.js" in r.url else None)
        g.goto(PAD, wait_until="commit")
        g.wait_for_function("() => !!window.SkriblSidePill")
        g.click('.sp-side[data-side="bloob"]')
        g.wait_for_timeout(1500)
        early = not ahead and (bool(held_) or os.environ.get("PADBLOOB_ENGINE") == "webkit")
        shut[0] = False
        for r_ in held_:
            r_.continue_()
        waits.until(g, SIDE.replace("(s)", "()").replace("=== s", "=== 'bloob'"), "the words", 9000)
        g.wait_for_timeout(400)
        got = pill.state(g)
        check("a press on the pill before the page's own files have run waits for them, and is a press all the same: the words' side is up, and nothing went wrong", early and [got["card"], got["on"], got["paper"]] == [1, "Bloob", 1] and not said_, json.dumps([early, got, said_]))
        c.close()

    @part(3)
    def _():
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
        # With a sheet over the words the drawing's keys are nobody's: Undo took a line off it, behind them.
        p.pg.click("#menuBtn")
        waits.settle(p.pg, 500)
        for k in ("Control+z", "p", "g"):
            p.pg.keyboard.press(k)
        sheet = p.pg.evaluate("() => [!document.getElementById('menuOverlay').hidden, [strokes.length, undoStack.length, tool, JSON.stringify(strokes)], document.getElementById('gridBtn').getAttribute('aria-checked'), bloob.kept().text]")
        p.pg.keyboard.press("Escape")
        waits.settle(p.pg, 500)
        sheet.append(p.words())      # (the browser's own Undo, which works on the words' field from anywhere, says so a moment later)
        check("...nor with the menu open over them: Undo takes nothing off the drawing behind nor a word of theirs, and no key picks a tool", sheet == [True, was, "false", "One two", "One two"], json.dumps([sheet[0], sheet[1][:3], sheet[2:]]))
        # A slider of theirs, just moved: it has the keyboard still, and Ctrl+Z takes back what it did.
        p.pg.click(browsing.way_in(p.pg, "blsize"))
        waits.settle(p.pg, 500)
        SIZE = "() => [+SkriblSides.words.look().size.toFixed(3), +document.getElementById('blSizeBar').value]"
        sizes, s_ = [p.pg.evaluate(SIZE)], p.pg.locator("#blSizeBar").bounding_box()
        p.pg.mouse.move(s_["x"] + s_["width"] * .5, s_["y"] + s_["height"] / 2); p.pg.mouse.down(); p.pg.mouse.move(s_["x"] + s_["width"] * .8, s_["y"] + s_["height"] / 2, steps=6); p.pg.mouse.up()
        p.pg.wait_for_timeout(150)
        sizes.append(p.pg.evaluate(SIZE))
        for k in ("Control+z", "Control+y", "Control+z"):
            p.pg.keyboard.press(k)
            p.pg.wait_for_timeout(120)
            sizes.append(p.pg.evaluate(SIZE))
        check("...a slider just moved has the keyboard still, and Undo there takes its run back, and Redo brings it", sizes[1][0] > sizes[0][0] + .02 and sizes[2] == sizes[4] == sizes[0] and sizes[3] == sizes[1] and p.words() == "One two", json.dumps([sizes, p.words()]))
        p.pg.click(browsing.way_in(p.pg, "blsize"))
        p.turn("skribl")
        p.pg.keyboard.press("Control+z")
        after = p.pg.evaluate("() => [strokes.length, bloob.kept() && bloob.kept().text]")
        p.pg.keyboard.press("Control+y")
        check("...and back on the drawing's, Undo is the drawing's: its line goes and comes, the words as they were", after == [0, "One two"] and p.pg.evaluate("() => strokes.length") == was[0] and not p.errs, json.dumps([after, p.errs]))
        reach = p.pg.evaluate("() => [document.getElementById('bloobDock').inert, document.getElementById('zoomLayer').inert, document.getElementById('penToolBtn').closest('[inert]') === null]")
        p.turn()
        there = p.pg.evaluate("() => [document.getElementById('bloobDock').inert, document.getElementById('zoomLayer').inert, document.getElementById('undoBtn').inert]")
        check("...what is not up cannot be got at, by a finger, a key or a reader: each side's tools and paper stand out of reach on the other", reach == [True, False, True] and there == [False, True, True], json.dumps([reach, there]))
        # The frame's own handlers hear nothing of the words' side: the eraser's ring follows the pointer there, and a wheel moves a magnified drawing about.
        q = Pad(b)
        q.turn(); q.write("\n".join("line %d" % i for i in range(30))); q.turn("skribl")
        q.pg.evaluate("() => { ZoomView.enable(); ZoomView.setPct(200); }")
        q.pg.wait_for_timeout(300)
        SEEN = "() => { const l = document.getElementById('zoomLayer').getBoundingClientRect(), f = document.querySelector('.canvas-wrap').getBoundingClientRect(); return [getComputedStyle(document.getElementById('eraserCursor')).display, Math.round(l.top - f.top), Math.round(l.width / f.width * 10) / 10, window.SkriblSides ? SkriblSides.words.view.scrollTop : 0]; }"
        heard = []
        for side in ("skribl", "bloob"):
            if side == "bloob":
                q.pg.keyboard.press("Escape"); q.turn()
                q.pg.evaluate("() => { SkriblSides.words.view.scrollTop = 0; }")
            r = q.pg.locator(".canvas-wrap").bounding_box()
            q.pg.evaluate("() => { document.activeElement.blur(); setTool('eraser'); }")
            q.pg.mouse.move(5, 5); q.pg.mouse.move(r["x"] + 200, r["y"] + 200, steps=3)
            was = q.pg.evaluate(SEEN)
            q.pg.mouse.wheel(0, 60)
            q.pg.wait_for_timeout(400)
            now = q.pg.evaluate(SEEN)
            heard.append([was[0], now[1] - was[1], now[2], now[3] - was[3]])
        check("...and what the paper's frame does for the drawing it does not do for the words: no eraser's ring under the pointer, and a wheel scrolls the words, not a magnified drawing behind them (on the drawing's side there is the ring, and it moves)",
              heard[0][0] == "block" and heard[0][1] == -60 and heard[0][2] == 2 and heard[1][:2] == ["none", 0] and heard[1][3] == 60 and not q.errs, json.dumps([heard, q.errs]))
        q.ctx.close()
        # Pad tapped, and drawing at once: the first line is whole, from where the pen was put down.
        p.turn("skribl"); p.pg.keyboard.press("Escape"); p.turn()
        r = p.pg.locator(".canvas-wrap").bounding_box()
        at = p.pg.locator('.sp-side[data-side="skribl"]').bounding_box()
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

    @part(4)
    def _():
        for drawn in (True, False):
            p = Pad(b)
            if drawn:
                p.line()
            p.turn()
            p.write()
            born = p.pg.evaluate("() => bloob.kept().at")
            p.pg.close()      # (closed at once, no pause for a save)
            q = Pad(b, ctx=p.ctx)
            waits.until(q.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'bloob'"), "the words again")
            now = q.pg.evaluate("() => [bloob.kept().text, bloob.kept().at, SkriblSides.words.field.value, strokes.length > 0, SkriblSides.side()]")
            check(f"typed and closed at once, both are there again, on the side they were left on: {'words and a drawing' if drawn else 'words alone, before a line is drawn'}", now == [POEM, born, POEM, drawn, "bloob"] and not q.errs, json.dumps([now, q.errs]))
            if drawn:      # ...but never under a hand that has gone on: its files held back, a line begun, and they come
                slow = p.ctx.new_page()
                shut, kept = [True], []      # (held by a switch and let go by turning it, never by a loop in the handler: the file is asked for twice, and on a busy box the second asking was stuck in the first's)
                slow.route("**/lib/bloobside.js*", lambda r: kept.append(r) if shut[0] else r.continue_())
                slow.goto(PAD)
                waits.until(slow, "() => window.__skriblBoot && __skriblBoot.pad && !!window.SkriblSidePill", "the Pad again")
                slow.wait_for_timeout(300)
                slow.evaluate("() => beginRecording(true)")
                r = slow.locator(".canvas-wrap").bounding_box()
                slow.mouse.move(r["x"] + 60, r["y"] + 60); slow.mouse.down(); slow.mouse.move(r["x"] + 160, r["y"] + 90, steps=4); slow.mouse.up()
                shut[0] = False
                for r_ in kept:
                    r_.continue_()
                waits.until(slow, "() => !!window.SkriblSides", "the files")
                slow.wait_for_timeout(500)
                check("...and never under a hand that has gone on: a line begun while they were on their way, and the drawing is still the side that is up, its words behind it", slow.evaluate("() => [SkriblSides.side(), strokeGroups.length, bloob.kept().text]") == ["skribl", 2, POEM], json.dumps(slow.evaluate("() => [SkriblSides.side(), strokeGroups.length]")))
                slow.close()
            q.turn("skribl")
            q.pg.close()
            q = Pad(b, ctx=p.ctx)
            q.pg.wait_for_timeout(500)
            check("...left on the drawing, it is come back to there, the words behind it", q.pg.evaluate("() => document.querySelector('.sp-side[aria-pressed=\"true\"]').textContent.trim()") == "Pad" and q.words() == POEM, json.dumps(q.words()))
            q.turn()
            q.pg.keyboard.press("Control+a"); q.pg.keyboard.press("Backspace")
            left = q.flush()
            if drawn:
                q.pg.evaluate("() => { window.N = 0; const t = setInterval(() => { const f = SkriblSides.words.field; f.focus(); document.execCommand('insertText', false, 'word '[N % 5]); if (++N > 60) clearInterval(t); }, 100); }")
                waits.until(q.pg, "() => window.N > 55", "a while of writing")
                on = q.pg.evaluate(SLOT)
                check("...and somebody writing without a pause has it kept every few seconds all the same", on and (on.get("bloob") or {}).get("text", "").startswith("word word word "), json.dumps(on and on.get("bloob")))
                q.pg.keyboard.press("Control+a"); q.pg.keyboard.press("Backspace"); left = q.flush()
            check("...and rubbed out, they are gone from the copy too" + ("" if drawn else ", and a drawing with nothing on either side keeps no copy"), (left is None if not drawn else left.get("bloob") is None), json.dumps(left and left.get("bloob")))
            p.ctx.close()

    @part(5)
    def _():
        p = Pad(b)
        p.line()
        p.turn(); p.write()
        kept = p.pg.evaluate("() => bloob.kept()")
        out = p.pg.evaluate("() => ({ mine: serializeSkribl({ draft: true }).bloob, post: 'bloob' in serializeSkribl(), auto: serializeAutosave().bloob })")
        check("a file, a draft and this device's copy have the words, as typed and as they look; what a post, a link or a host is handed says nothing of them", out == {"mine": kept, "post": False, "auto": kept}, json.dumps(out))
        p.pg.evaluate("() => beginMediaRead()")      # (a photo on its way in: New would have no Undo, so it waits)
        p.pg.click("#menuBtn")
        p.pg.click("#menuNewTile")
        p.pg.wait_for_timeout(350)
        p.pg.click("#clearMenuItem")
        p.pg.wait_for_timeout(300)
        early = p.pg.evaluate("() => [document.getElementById('toast').textContent, strokes.length > 0, bloob.kept() && bloob.kept().text]")
        p.pg.evaluate("() => endMediaRead()")
        check("New pressed while a photo is still being read waits for it and says so: there would be no Undo, and everything is still there", early == ["Preparing media \u2014 try again in a moment", True, POEM], json.dumps(early))
        p.pg.click("#clearMenuItem")
        waits.until(p.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'skribl'"), "the new drawing")
        waits.until(p.pg, "() => document.getElementById('menuOverlay').hidden", "the menu gone")
        new = p.pg.evaluate("() => [bloob.kept(), strokes.length, SkriblSides.words.field.value, SkriblSides.words.can().undo, SkriblSides.side()]")
        p.pg.click(".toast-action")
        waits.until(p.pg, "() => bloob.kept()", "Undo")
        check("New takes both sides, on whichever it was asked, and leaves nothing of the old words' Undo; its own Undo brings both back", new == [None, 0, "", False, "skribl"] and p.pg.evaluate("() => [bloob.kept(), strokes.length > 0, SkriblSides.words.field.value]") == [kept, True, POEM], json.dumps(new))
        with p.pg.expect_download() as d:
            p.pg.evaluate("() => { closeMenu(true); saveDraft(); }")
        f = os.path.join(tempfile.mkdtemp(), "a.skribl")
        d.value.save_as(f)
        p.ctx.close()
        p = Pad(b)
        p.line(.5, .6)
        p.turn(); p.write("Others")
        p.pg.set_input_files("#draftInput", f)
        waits.until(p.pg, "() => bloob.kept() && bloob.kept().text !== 'Others'", "the file")
        waits.until(p.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'skribl'"), "its drawing")
        check("Save as a file, opened somewhere else over a drawing with words of its own: this one's come with it, the drawing up", p.pg.evaluate("() => [bloob.kept(), SkriblSides.words.field.value, SkriblSides.side()]") == [kept, POEM, "skribl"], json.dumps(p.words()))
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
        waits.until(p.pg, "() => document.querySelector('.sdrafts-ask') || (bloob.kept() && bloob.kept().text)", "the draft again")
        p.pg.evaluate("() => { const b = document.querySelector('.sdrafts-ask .othertab-open'); if (b) b.click(); }")
        waits.until(p.pg, "() => bloob.kept()", "its words")
        check("a draft keeps them, opened again it has them, and a letter more is a change to it", same is True and differs is False and p.words() == POEM and not p.errs, json.dumps([same, differs, p.words(), p.errs]))
        # ONLY WORDS, kept before a line is drawn: a small picture of them, and opened on them however it is come to; and a drawing never on another's side.
        o = Pad(b)
        o.line()
        o.pg.evaluate("() => SkriblSavedDrafts.save()")
        waits.until(o.pg, "() => SkriblSavedDrafts.current()", "a drawing's draft")
        lines = o.pg.evaluate("() => SkriblSavedDrafts.current()")
        o.pg.evaluate("() => clearAllWithUndo()")
        waits.until(o.pg, "() => !SkriblSavedDrafts.current() && !strokes.length", "a new one")
        o.turn(); o.write("Only words")
        o.pg.evaluate("() => SkriblSavedDrafts.save()")
        waits.until(o.pg, "() => SkriblSavedDrafts.current()", "the draft")
        only = o.pg.evaluate("() => SkriblSavedDrafts.current()")
        pic = o.pg.evaluate("""async () => { const r = await SkriblDraftStore.get('saved:' + SkriblSavedDrafts.current()), i = new Image(); i.src = r.thumbnail; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height;
          const x = c.getContext('2d'); x.drawImage(i, 0, 0); const d = x.getImageData(0, 0, c.width, c.height).data; let n = 0; for (let k = 0; k < d.length; k += 4) if (d[k] < 130) n++; return [c.width, c.height, n]; }""")
        with o.pg.expect_download() as d:
            o.pg.evaluate("() => saveDraft()")
        g = os.path.join(tempfile.mkdtemp(), "b.skribl")
        d.value.save_as(g)
        up = "() => [window.SkriblSides ? SkriblSides.side() : 'skribl', bloob.kept() && bloob.kept().text]"
        on, words = SIDE.replace("(s)", "()").replace("=== s", "=== 'bloob'"), ["bloob", "Only words"]
        o.pg.evaluate("() => clearAllWithUndo()")
        waits.until(o.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'skribl'"), "a new drawing")
        o.pg.click(".toast-action")
        waits.until(o.pg, on, "Undo, and its words", 6000)
        came = [o.pg.evaluate(up)]
        for first in ("a drawing", "nothing", "itself"):
            if first != "itself":
                o.pg.evaluate("() => clearAllWithUndo()")
                waits.until(o.pg, "() => !bloob.kept()", "a new one")
            if first == "a drawing":
                o.line()
            o.flush()
            o.pg.goto(PAD + "?draft=" + only)
            waits.until(o.pg, "() => document.querySelector('.sdrafts-ask') || (window.SkriblSides && SkriblSides.side() === 'bloob')", "it opens", 6000)
            o.pg.evaluate("() => { const q = document.querySelector('.sdrafts-ask .othertab-open'); if (q) q.click(); }")
            waits.until(o.pg, on, "on its words", 6000)
            came.append(o.pg.evaluate(up))
        # (The drawing's, from a page that was on its words, the words' own files a second away: asked for by the page that went, and it is not turned by them.)
        o.pg.route("**/lib/bloobside.js*", lambda r: (o.pg.wait_for_timeout(1000), r.continue_()))
        o.pg.goto(PAD + "?draft=" + lines)
        waits.until(o.pg, "() => document.querySelector('.sdrafts-ask') || strokes.length", "the drawing's")
        o.pg.evaluate("() => { const q = document.querySelector('.sdrafts-ask .othertab-open'); if (q) q.click(); }")
        waits.until(o.pg, "() => strokes.length", "the drawing")
        o.pg.wait_for_timeout(2600)
        o.pg.unroute("**/lib/bloobside.js*")
        drawn = o.pg.evaluate("() => [window.SkriblSides ? SkriblSides.side() : 'skribl', strokes.length > 0]")
        o.ctx.close()
        o = Pad(b)
        o.pg.set_input_files("#draftInput", g)
        waits.until(o.pg, on, "the file, on its words", 6000)
        came.append(o.pg.evaluate(up))
        check("only words, and nothing drawn: a draft of them has a small picture of them, not of a blank paper, and it opens on them, from New's Undo, over a drawing, over nothing, over itself, and from a file; a drawing opened after is met on the drawing",
              pic[2] > 60 and came == [words] * 5 and drawn == ["skribl", True] and not o.errs, json.dumps([pic, came, drawn, o.errs]))
        o.ctx.close()
        # A photo is something to be met on: words with it, and no line, open on the drawing.
        o = Pad(b)
        met = o.pg.evaluate("(u) => { loadSkribl({ version: 2, schemaVersion: 2, playbackMode: 'replay', canvasSize: { cssWidth: 816, cssHeight: 612 }, frames: [{ strokes: [], strokeGroups: [], background: { color: '#f6f2ea' }, photo: { data: u, name: 'a.png', fit: 'cover' } }], bloob: { v: 1, at: 9, text: 'Behind a photo', look: {} } }); return new Promise((ok) => setTimeout(() => ok([window.SkriblSides ? SkriblSides.side() : 'skribl', bloob.kept().text, _mediaPresent()]), 1200)); }", PNG)
        check("...and words with a photo and no line are met on the photo", met == ["skribl", "Behind a photo", True], json.dumps(met))
        # What is no Bloob at all, in a file or a copy, is none: kept, said again and asked about by nobody.
        none = o.pg.evaluate("""() => [5, 'x', [], { text: 5 }, { text: ' \\n ' }, { v: 1, look: {} }].map((q) => { loadSkribl({ version: 2, schemaVersion: 2, playbackMode: 'replay', canvasSize: { cssWidth: 816, cssHeight: 612 }, frames: [{ strokes: [], strokeGroups: [] }], bloob: q }); return [bloob.kept(), 'bloob' in serializeAutosave(), 'bloob' in serializeSkribl({ draft: true })]; })""")
        check("...and what is no words at all where a Bloob would be (a number, an empty line, nothing) is none", none == [[None, False, False]] * 6 and not o.errs, json.dumps([none, o.errs]))
        o.ctx.close()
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

    @part(6)
    def _():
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
        got = r.pg.evaluate("async () => { const out = [bloob.kept(), strokes.length > 0]; for (const i of await SkriblSavedDrafts.list()) { const d = await SkriblDraftStore.get('saved:' + i.id); out.push(d.payload.bloob && d.payload.bloob.text); } return out; }")
        check("another tab's drawing kept for later is filed with its words, and the one that is open has none of them", got == [None, True, "Mine and more"], json.dumps(got))
        p.ctx.close()
        # ONE DRAWING IN TWO TABS, WORDS TYPED IN EACH: the lines are the same, so only the words tell the two apart.
        for how in ("typed in both", "typed in one, and a new drawing begun in the other"):
            p = Pad(b)
            p.line(); p.turn(); p.write("Mine"); p.flush()
            q = Pad(b, ctx=p.ctx)
            waits.until(q.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'bloob'"), "the same drawing, on its words")
            q.pg.wait_for_timeout(300)
            # (Each has what was typed into it before anything is kept: a letter that never reached its page is not a copy lost.)
            typed = lambda z, t: waits.until(z.pg, f"() => (bloob.kept() || {{}}).text === '{t}'", f"“{t}” in its own tab")  # noqa: E731
            p.write(" one"); typed(p, "Mine one")
            if how == "typed in both":
                p.flush()
                q.write(" two"); typed(q, "Mine two"); q.flush()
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
        # CLOSED IN ONE BREATH, the second not yet told what the first has just written (Safari tells it a moment late: made to happen here by leaving
        # the second with what it last read).
        LATE = """() => { const K = 'skribl_autosave_v1', was = { [K]: localStorage.getItem(K), [K + ':owner']: localStorage.getItem(K + ':owner') }, get = Storage.prototype.getItem;
          Storage.prototype.getItem = function (k) { return k in was ? was[k] : get.call(this, k); }; }"""
        HERE = "() => Object.keys(localStorage).filter((k) => k === 'skribl_autosave_v1' || /^skribl_autosave_v1:waiting:/.test(k)).map((k) => { const w = k.includes(':waiting:'), v = JSON.parse(localStorage.getItem(k)), d = w ? JSON.parse(v.data) : v; return [w ? 'waits' : 'slot', (d.strokes || []).filter((q) => q.start).length, d.bloob ? d.bloob.text : null]; }).sort()"
        breath = {}
        for what in ("words", "lines"):
            for late in (True, False):
                p = Pad(b)
                p.line()
                if what == "words":
                    p.turn(); p.write("Mine")
                p.flush()
                q = Pad(b, ctx=p.ctx)
                q.pg.wait_for_timeout(700)      # (the first has answered it)
                q.pg.evaluate("() => { clearAllWithUndo(); flushPadDraft(); }")
                q.line(.5, .5)
                q.flush()
                if what == "words":
                    p.write(" one")
                else:
                    p.pg.evaluate("() => { finishedRecording = false; beginRecording(true); }")
                    p.line(.3, .7, done=False)
                if late:
                    q.pg.evaluate(LATE)
                p.pg.close(); q.pg.close()
                r = Pad(b, ctx=p.ctx)
                r.pg.wait_for_timeout(900)
                breath[f"{what}, {'told late' if late else 'told'}"] = r.pg.evaluate(HERE)
                p.ctx.close()
        mine = {"words": lambda v: any(x[2] == "Mine one" for x in v), "lines": lambda v: any(x[1] == 2 for x in v)}
        check("...and both closed in one breath, the second not yet told of the first's save: what was typed or drawn an instant before is there at the next visit, with the other tab's, one copy of each",
              all(mine[k.split(",")[0]](v) and any(x[1] == 1 and x[2] is None for x in v) and len(v) == 2 for k, v in breath.items()), json.dumps(breath))

    @part(7)
    def _():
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
            p.pg.click('.sp-side[data-side="bloob"]')
            waits.until(p.pg, "() => { const t = document.getElementById('toast'); return !t.hidden && /Bloob/.test(t.textContent); }", "it is said", 5000)
            up = p.pg.evaluate("() => [document.querySelector('.sp-side[aria-pressed=\"true\"]').textContent.trim(), document.body.classList.contains('on-bloob'), document.getElementById('toast').textContent]")
            p.line(.4, .6, done=False)
            p.pg.close()
            p = Pad(b, ctx=c)
            two = p.pg.evaluate(SLOT)["bloob"]
            p.pg.click('.sp-side[data-side="bloob"]')
            waits.until(p.pg, "() => /Bloob/.test(document.getElementById('toast').textContent)", "said again", 5000)
            stop[0] = False
            p.turn()      # (the same page, asked again)
            here = p.pg.evaluate("() => window.SkriblSides ? [SkriblSides.words.field.value, strokes.length > 0, SkriblSides.words.look().align, bloob.kept().look.from] : null")
            if not (one == two == WORDS and up == ["Pad", False, "Your Bloob didn\u2019t reach us. Check your connection and try again."] and here == [WORDS["text"], True, "right", "a page to come"] and not [e for e in p.errs]):
                lost.append([name, one == WORDS, two == WORDS, up, here, p.errs])
            c.close()
        check("each of the five files that bring the words' side held back in turn: a drawing goes on, the words it had are said again at every save just as they were, the tab says it could not come, and the next press brings it when it can", not lost, json.dumps(lost)[:900])
        c = b.new_context(**DESK)
        c.route(PAD, no_keeper)
        c.add_init_script("if (!localStorage.getItem('put')) { localStorage.setItem('put', '1'); localStorage.setItem('skribl_autosave_v1', JSON.stringify({ version: 1, savedAt: new Date().toISOString(), strokes: [], strokeGroups: [], canvasSize: { cssWidth: 816, cssHeight: 612 }, bloob: " + json.dumps(WORDS) + " })); }")
        p = Pad(b, ctx=c)
        p.line()
        one = [p.pg.evaluate("() => typeof SkriblBloobKeep"), p.flush()]
        p.pg.close()
        p = Pad(b, ctx=c)
        two = [p.pg.evaluate("() => strokes.length > 0"), p.pg.evaluate(SLOT)["bloob"]]
        p.turn(); p.write(" and more")
        more = p.flush()["bloob"]["text"]
        check("a page from just before there was a keeper of the words, its files the new ones already: the drawing is kept and comes back, the words it had are said again just as they were, and what is typed there is kept",
              one[0] == "undefined" and one[1]["bloob"] == WORDS and two == [True, WORDS] and more == WORDS["text"] + " and more" and not p.errs, json.dumps([one[0], one[1].get("bloob"), two, more, p.errs])[:900])
        c.close()

    @part(8)
    def _():
        p = Pad(b)
        p.pg.evaluate("() => { setPauseMode('keep'); window.PEN = []; ['pointerup', 'pointerdown'].forEach((k) => document.getElementById('canvas').addEventListener(k, () => PEN.push([k, Date.now()]), true)); }")
        p.line(done=False)
        p.turn()
        clock = [p.pg.evaluate("() => document.getElementById('recTimer').textContent"), p.pg.evaluate("() => Date.now() - startTime")]
        p.pg.wait_for_timeout(2300)
        later = [p.pg.evaluate("() => document.getElementById('recTimer').textContent"), p.pg.evaluate("() => Date.now() - startTime")]
        still = p.pg.evaluate("() => recording")
        p.turn("skribl")
        p.line(.4, .6)
        gap = p.pg.evaluate("() => { const s = strokes, i = s.findIndex((q, k) => k && q.start); return s[i].t - s[i - 1].t; }")
        by = p.pg.evaluate("() => PEN.filter((q) => q[0] === 'pointerdown')[1][1] - PEN.find((q) => q[0] === 'pointerup')[1]")      # (what went by from one line to the next)
        check("Bloob pressed in the middle of a take leaves it recording with its clock standing still, and with every pause kept the 2.3 s and more spent there are no hole in the replay",
              still and clock[0] == later[0] and abs(later[1] - clock[1]) < 130 and 0 < gap <= by - 2250, json.dumps([clock, later, gap, by]))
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

    @part(9)
    def _():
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
        check("...Space plays them too, and writing ends it, every word there", a and p.pg.evaluate("() => [SkriblSides.words.isPlaying(), bloob.kept().text]") == [False, "One two three four five!"], json.dumps(a))
        p.pg.click("#playBtn")
        p.turn("skribl")
        gone = p.pg.evaluate("() => [SkriblSides.words.isPlaying(), document.getElementById('playWrap').getClientRects().length, document.body.classList.contains('bl-playing')]")
        p.line()
        p.pg.click("#playBtn")
        own = p.pg.evaluate("() => playing")
        p.turn()
        check("...turned over while they play they stop; the drawing's Play is the drawing's again, and it stops as the words come", gone == [False, 0, False] and own and p.pg.evaluate("() => playing") is False and not p.errs, json.dumps([gone, own, p.errs]))
        p.ctx.close()

    @part(10)
    def _():
        p = Pad(b)
        p.turn()
        p.write("One two three")
        look = lambda: p.pg.evaluate("() => bloob.kept().look")  # noqa: E731
        p.pg.click(browsing.way_in(p.pg, "blstyle"))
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
        p.pg.click(browsing.way_in(p.pg, "blsize"))
        p.pg.evaluate("() => { const r = document.getElementById('blSizeBar'); r.value = 90; r.dispatchEvent(new Event('input', { bubbles: true })); }")
        p.pg.click(browsing.way_in(p.pg, "blink"))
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
        p.pg.click(browsing.way_in(p.pg, "blstyle")); p.pg.click('#blStyles [data-style="blooby"]')
        waits.until(p.pg, "() => document.getElementById('blWeightTile').previousElementSibling && /Outline/.test(document.querySelector('#blTiles .dp-tile[data-dp=\"weight\"] .dp-k').textContent)", "his outline")
        p.pg.click('#blTiles .dp-tile[data-dp="weight"]')
        p.pg.click("#bloOutline .color-dot[data-color='#ff6c2f']")
        check("...Blooby's letters have an outline of the words' own, and Text's is as it was", look()["his"]["edge"] == "#ff6c2f" and p.pg.evaluate("() => JSON.parse(localStorage.getItem('skribl.text.v1')).his.edge") == "#00a95c", json.dumps(look()["his"]))
        p.ctx.close()

    @part(11)
    def _():
        KEYS = """(() => { const v = window.visualViewport; window.KB = 0; const h = Object.getOwnPropertyDescriptor(VisualViewport.prototype, 'height').get; Object.defineProperty(v, 'height', { get: () => h.call(v) - window.KB }); window.keysUp = (n) => { window.KB = n; v.dispatchEvent(new Event('resize')); }; })()"""
        WHERE = """() => { const r = (q) => { const e = document.querySelector(q); if (!e) return null; const list = []; for (let x = e; x && x !== document.body; x = x.parentElement) { list.push([x, x.style.transition]); x.style.transition = 'none'; } const g = e.getAnimations(); g.forEach((a) => a.finish && a.effect.getTiming().iterations === 1 && a.finish()); const b = e.getBoundingClientRect(); list.forEach(([x, w]) => { x.style.transition = w; }); return [Math.round(b.top), Math.round(b.bottom)]; };
          const pl = document.getElementById('sidePill').getBoundingClientRect(), on = (q) => { const e = document.querySelector('.sp-side[data-side="' + q + '"]').getBoundingClientRect(), a = document.elementFromPoint(e.left + e.width / 2, e.top + e.height / 2); return !!a && !!a.closest('.sp-side[data-side="' + q + '"]'); };
          return { bar: r('.header'), pill: [Math.round(pl.top), Math.round(pl.bottom)], pressed: [on('skribl'), on('bloob')], paper: r('.canvas-wrap'), dock: r('#bloobDock'), tray: r('.bl-drawer:not([hidden])'), page: [scrollY, document.documentElement.scrollWidth], over: document.querySelector('.header').classList.contains('over-canvas') }; }"""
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
            check(f"a phone, {shape} paper, the keyboard up: the bar is where it was, the pill in it to be pressed, the paper right under it (a tall one has not moved), and the tools standing on the keys",
                  up["bar"] == rest["bar"] and up["pressed"] == [True, True] and up["pill"][1] < up["paper"][0] and 0 <= up["paper"][0] - up["bar"][1] <= 8 and (shape == "wide" or up["paper"][0] == rest["paper"][0]) and up["dock"][1] <= 416, json.dumps([rest, up]))
            # "Saved", while somebody writes on a phone, had nowhere to be but on the words, where the next line would go: it says nothing then. A save that failed is said all the same.
            PILL = "async (s) => { flushPadDraft(); await new Promise((ok) => setTimeout(ok, 400)); SkriblAutosavePill.show(s); const e = document.getElementById('autosaveStatus'), at = () => getComputedStyle(e).opacity, rest = (n) => new Promise((ok) => setTimeout(ok, n)); let was = ''; await rest(90); for (let i = 0; i < 24 && (was !== at() || !/^[01]$/.test(was)); i++) { was = at(); await rest(90); } return was; }"      # (no save of its own on the way, and its fade over)
            said = [p.pg.evaluate(PILL, s) for s in ("saved", "failed", "saved")]
            stands, at = [], []
            for q in ("#blStyleBtn", "#blSizeBtn", "#blInkBtn"):
                if q == "#blStyleBtn":      # (an iPhone's page can be scrolled by its keyboard's height while that is up)
                    p.pg.evaluate("() => { const d = document.createElement('div'); d.id = 'more'; d.style.height = '700px'; document.body.appendChild(d); window.WENT = 0; addEventListener('scroll', () => { WENT = Math.max(WENT, scrollY); }); }")
                at.append(p.pg.evaluate("(q) => new Promise((ok) => { document.querySelector(q).click(); setTimeout(() => ok(document.querySelector('.bl-drawer:not([hidden])').getAnimations().some((a) => a.effect.getKeyframes().some((k) => /translateY/.test(k.transform)))), 0); })", q))      # (does it rise?)

                p.pg.evaluate("() => keysUp(0)")
                waits.settle(p.pg, 700)
                p.pg.evaluate("() => { const d = document.getElementById('more'); if (d) { WENT = Math.max(WENT, scrollY); d.remove(); } }")
                stands.append(p.pg.evaluate(WHERE))
            s = stands[0]
            check("...a drawer comes in the keyboard's place, the bar and the pill where they were, the paper over the tools and the tools on the drawer, and the page never moves", s["bar"] == rest["bar"] and s["pressed"] == [True, True] and s["paper"][0] >= s["bar"][1] and not s["over"] and s["dock"][0] >= 300 and s["tray"][0] >= s["dock"][1] and s["tray"][1] <= 812 and all(x["page"] == [0, 402] for x in stands) and p.pg.evaluate("() => WENT") == 0, json.dumps([p.pg.evaluate("() => WENT"), stands]))
            check("...from one drawer to the next the tools stand still (under six pixels), and the next one is there where the last one was, from its first frame: only the first rises", max(x["dock"][0] for x in stands) - min(x["dock"][0] for x in stands) < 6 and at == [True, False, False], json.dumps([[x["dock"] for x in stands], at]))
            p.pg.click(browsing.way_in(p.pg, "blink"))
            waits.settle(p.pg, 700)
            said.append(p.pg.evaluate(PILL, "saved"))
            check("...\"Saved\" does not lie on the words while they are written; a save that failed is said there all the same, and \"Saved\" again once the keyboard has gone", said == ["0", "1", "0", "1"], json.dumps(said))
            if shape == "tall":      # (writing, and done with it: on its way back the paper passes the bar)
                r = p.pg.locator("#bloobPaper").bounding_box()
                p.pg.touchscreen.tap(r["x"] + r["width"] / 2, r["y"] + r["height"] / 2)
                p.pg.evaluate("() => { keysUp(396); setTimeout(() => keysUp(396), 90); }")
                waits.settle(p.pg, 700)
                cards = p.pg.evaluate("""() => new Promise((ok) => { let n = 0, over = 0; document.activeElement.blur(); keysUp(0); const go = () => { over += document.querySelector('.header').classList.contains('over-canvas'); if (n++ < 60) requestAnimationFrame(go); else ok(over); }; go(); })""")
                check("...written on and done with, the paper goes back under the bar, which never takes it for something it lies on: no card on it all the way", cards == 0, json.dumps(cards))
            check("...shut, everything is where it was", p.pg.evaluate(WHERE) == rest, json.dumps([rest, p.pg.evaluate(WHERE)]))
            if shape == "tall":
                check("...and each of the words' tools stands just where one of the drawing's does", len(mine) == len(drawn) and max(abs(a - c) for a, c in zip(mine, drawn)) <= .6, json.dumps([[round(a - c, 2) for a, c in zip(mine, drawn)]]))
                p.pg.click(browsing.way_in(p.pg, "blsize")); waits.settle(p.pg, 600)
                r = p.pg.locator("#bloobPaper").bounding_box()
                p.pg.touchscreen.tap(r["x"] + 120, r["y"] + 60)
                p.pg.evaluate("() => keysUp(396)")
                waits.settle(p.pg, 700)
                check("...a tap on the paper puts the drawer away and the keyboard stands where it was", p.pg.evaluate("() => [document.getElementById('blSize').hidden, document.activeElement === SkriblSides.words.field]") == [True, True] and p.pg.evaluate(WHERE)["paper"][0] == rest["paper"][0] and not p.errs, json.dumps(p.errs))
                p.pg.click('.sp-side[data-side="skribl"]')
                p.pg.evaluate("() => keysUp(0)")
                waits.until(p.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'skribl'"), "the drawing")
                waits.settle(p.pg, 600)
                end = p.pg.evaluate(WHERE)
                left = p.pg.evaluate("() => [['bl-typing', 'bl-tray', 'bl-under', 'on-bloob'].filter((c) => document.body.classList.contains(c)), document.querySelectorAll('.bl-moves').length]")
                check("...turned back while writing, the bar, the paper and the tools are where the drawing has them", end["paper"] == rest["paper"] and end["bar"] == rest["bar"] and left == [[], 0] and not end["over"], json.dumps([left, end, rest]))
            p.ctx.close()

        # ONLY WHERE THERE WOULD BE NO ROOM TO WRITE IN (a phone on its side) does the bar slip away still, and it is there again when the keyboard goes.
        p = Pad(b, before=lambda g: g.add_init_script(KEYS), **dict(PHONE, viewport={"width": 812, "height": 380}))
        p.turn()
        side_, flat = p.pg.evaluate(WHERE), None
        r = p.pg.locator("#bloobPaper").bounding_box()
        p.pg.touchscreen.tap(r["x"] + r["width"] / 2, r["y"] + r["height"] / 2)
        p.pg.evaluate("() => { keysUp(170); setTimeout(() => keysUp(170), 90); }")
        waits.settle(p.pg, 700)
        flat = p.pg.evaluate(WHERE)
        p.pg.evaluate("() => { document.activeElement.blur(); keysUp(0); }")
        waits.settle(p.pg, 700)
        check("a phone on its side, where the keyboard leaves no room for the bar and a line of writing: the bar slips away for it, the paper at the top of the screen, and both are where they were once it has gone", flat["bar"][1] <= 0 and flat["paper"][0] == 8 and p.pg.evaluate(WHERE) == side_ and not p.errs, json.dumps([side_, flat, p.pg.evaluate(WHERE), p.errs]))
        p.ctx.close()

        # Safari's own card, "Keep it on your Home Screen", stood over the styles, and a press on one was a press on it (Apple's own iPhone).
        p = Pad(b, user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Mobile/15E148 Safari/604.1", **PHONE)
        waits.until(p.pg, "() => !document.getElementById('homeScreenBanner').hidden", "Safari's card", 9000)
        card = [p.pg.evaluate("() => document.getElementById('homeScreenBanner').hidden ? 'never came' : getComputedStyle(document.getElementById('homeScreenBanner')).opacity")]
        p.turn()
        p.pg.click(browsing.way_in(p.pg, "blstyle"))
        waits.settle(p.pg, 700)
        card += p.pg.evaluate("() => [...document.querySelectorAll('#blStyles [data-style], #blTiles .dp-tile')].map((e) => { const r = e.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!at && e.contains(at); })")
        p.pg.evaluate("() => SkriblSides.turn('skribl')")
        waits.until(p.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'skribl'"), "the drawing")
        waits.settle(p.pg, 400)
        card.append(p.pg.evaluate("() => getComputedStyle(document.getElementById('homeScreenBanner')).opacity"))
        check("Safari's card about the Home Screen is not over the words' drawers: every style and tile is what a press on it meets; and it is there again with the drawing", card == ["1"] + [True] * 7 + ["1"], json.dumps(card))
        p.ctx.close()
        # What is said (Done's line, any other, a hint) is never on the pill, which can be pressed the moment a drawing is finished: read as each frame is painted, from the first.
        lay = []
        for kw in (PHONE, DESK):
            p = Pad(b, **kw)
            p.line()
            waits.until(p.pg, "() => document.getElementById('toast').classList.contains('show')", "what Done says")
            waits.settle(p.pg, 300)
            CLEAR = "(() => { const t = document.getElementById('toast').getBoundingClientRect(), s = document.getElementById('sidePill').getBoundingClientRect(); return Math.max(t.top - s.bottom, s.top - t.bottom, t.left - s.right, s.left - t.right); })()"
            lay.append([p.pg.evaluate("() => " + CLEAR)])
            p.turn()
            lay[-1].append(p.pg.evaluate("() => SkriblSides.side()"))
            lay[-1].append(p.pg.evaluate("""() => { showToast('Said'); return new Promise((ok) => setTimeout(() => { let n = 0, least = 1e9; const c = new MessageChannel(), go = () => requestAnimationFrame(() => c.port2.postMessage(0));
              c.port1.onmessage = () => { least = Math.min(least, """ + CLEAR + """); if (n++ < 12) go(); else ok(least); }; showToast('Said again, over it'); go(); }, 400)); }"""))
            p.ctx.close()
        check("what is said (Done's line, any other over it) comes in clear of the pill from its first frame, a phone and a desk, and Bloob can be pressed while it is up", all(v[0] >= 4 and v[1] == "bloob" and v[2] >= 4 for v in lay), json.dumps(lay))
        # A SHORT ONE STAYS WHERE IT IS: the ink is laid in pieces taller than what is left of the paper, and a finger could push the words up by what hung under its foot.
        # And a long one goes to its own foot and no further.
        ends = []
        for kw in (PHONE, DESK):
            for words in ("Nobody asked her", "\n".join(f"Line {i} of a song" for i in range(40))):
                p = Pad(b, **kw)
                p.turn()
                p.write(words)
                p.pg.wait_for_timeout(300)
                ends.append(p.pg.evaluate("() => { const v = SkriblSides.words.view, n = SkriblSides.words.now(); v.scrollTop = 1e6; return [Math.round(v.scrollTop), Math.round(n.tall * n.k - v.clientHeight)]; }"))
                p.ctx.close()
        check("a short poem's paper does not move under a finger, there is nothing under its foot; a song's goes to the song's own foot and no further, a phone and a desk", all(abs(a - e) <= 1 for a, e in ends) and [e[0] for e in ends[::2]] == [0, 0] and min(e[0] for e in ends[1::2]) > 200, json.dumps(ends))

    @part(12)
    def _():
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
        p.turn("skribl")
        check("...looked at and turned from, nothing is sent; a word more, and it is", quiet and len(sent) == n + 1 and sent[-1][2]["bloob"]["text"] == "First the words, then more", json.dumps([quiet, n, len(sent), sent[-1][2]["bloob"] and sent[-1][2]["bloob"]["text"]]))
        # Typed, and the app put away before the paper was turned back: the Studio has them the next time it is.
        p.turn(); p.write(", and later"); p.flush()
        n = len(sent)
        p.pg.close()
        p = Pad(b, ctx=c, before=again)
        waits.until(p.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'bloob'"), "its words again")
        for _ in range(80):      # (what is owed goes a few seconds after the page opens)
            if len(sent) > n:
                break
            p.pg.wait_for_timeout(100)
        p.turn("skribl")
        p.pg.wait_for_timeout(500)
        check("...typed, and the app put away in the middle: the Studio is sent them as it opens the next time, once", len(sent) == n + 1 and sent[-1][1] == "d1" and sent[-1][2]["bloob"]["text"] == "First the words, then more, and later", json.dumps([n, len(sent), sent[-1][1], sent[-1][2]["bloob"]]))
        n = len(sent) - 1
        p.pg.evaluate("() => { finishedRecording = false; beginRecording(true); }")
        p.line(.5, .7, done=False)
        p.turn(); p.write("!"); p.turn("skribl")
        p.pg.wait_for_timeout(400)
        going = len(sent)
        p.pg.click("#recordBtn")
        waits.until(p.pg, "() => !SkriblSavedDrafts.keeping()", "Done, and it is")
        p.pg.wait_for_timeout(300)
        check("...nor is a take that is still going on, for a word written in the middle of it: its Done takes both", going == n + 1 and len(sent) == n + 2 and sent[-1][2]["bloob"]["text"].endswith("later!"), json.dumps([n, going, len(sent), sent[-1][2]["bloob"]["text"]]))
        n = len(sent) - 1
        p.turn(); p.pg.keyboard.press("Control+a"); p.pg.keyboard.press("Backspace"); p.turn("skribl")
        p.pg.wait_for_timeout(600)
        check("...rubbed out, the save says there are none (null), which a page from before there was a back never says", "bloob" in sent[-1][2] and sent[-1][2]["bloob"] is None and len(sent) == n + 2, json.dumps([len(sent), sent[-1][2].get("bloob", "unsaid")]))
        p.pg.close()
        # ...and as the writing stops, with nothing turned and nothing opened (a phone's own check mark).
        p = Pad(b, ctx=c, before=again)
        p.pg.wait_for_timeout(3400)      # (past the moment a page sends what it owed as it opened)
        waits.until(p.pg, "() => document.querySelector('.sp-side') && !SkriblSavedDrafts.keeping()", "the piece")
        p.turn(); p.pg.evaluate("() => { SkriblSides.words.start(); document.execCommand('selectAll'); }"); p.pg.keyboard.type("Last")
        n = len(sent)
        p.pg.evaluate("() => document.activeElement.blur()")
        p.pg.wait_for_timeout(600)
        check("...and as the writing stops: the field left, with nothing turned over and nothing opened, the Studio has it", len(sent) == n + 1 and sent[-1][2]["bloob"]["text"] == "Last", json.dumps([len(sent) - n, sent[-1][2].get("bloob")]))
        # New, straight from the words: the menu opens and they are sent as they stand, before there is a new drawing to be sent in their place. (Another way
        # of lining up, chosen with nobody writing: the opening is all there is to send it.)
        p.write(" words"); p.pg.evaluate("() => document.activeElement.blur()"); p.pg.wait_for_timeout(500)
        p.pg.click("#blLineBtn")
        n = len(sent)
        p.pg.click("#menuBtn"); p.pg.click("#menuNewTile"); p.pg.wait_for_timeout(350); p.pg.click("#clearMenuItem")
        waits.until(p.pg, "() => !bloob.kept()", "a new one")
        p.pg.wait_for_timeout(500)
        check("New pressed straight from the words: the Studio has every one of them", len(sent) == n + 1 and sent[-1][2]["bloob"]["text"] == "Last words" and sent[-1][2]["bloob"]["look"]["align"] == "center", json.dumps([len(sent) - n, sent[-1][2].get("bloob")]))
        p.pg.close()
        # Released from the Studio: let go with the post only if the post has all of it.
        store["d1"]["payload"]["bloob"] = {"v": 1, "at": 7, "text": "Mine", "look": {}}
        store["d1"]["updatedAt"] = "2026-12-27T11:00:00"      # (written on another phone since)
        p = Pad(b, ctx=c, query="?draft=d1&release=1", before=again)
        waits.until(p.pg, "() => SkriblSavedDrafts.current() === 'd1' || document.querySelector('.sdrafts-ask')", "the piece")
        p.pg.evaluate("() => { const o = document.querySelector('.sdrafts-ask .othertab-open'); if (o) o.click(); }")
        waits.until(p.pg, "() => SkriblSavedDrafts.current() === 'd1' && bloob.kept()", "with its words")
        held = p.pg.evaluate("() => SkriblSavedDrafts.releasing()")
        gone = p.pg.evaluate("() => { bloob.laid(null); return SkriblSavedDrafts.releasing(); }")
        check("a piece released with words on its back stays in the Studio with them; one with none goes with its post, as before", held is None and gone == "d1", json.dumps([held, gone]))
        c.close()

    @part(13)
    def _():
        p = Pad(b)
        p.turn()
        bad = []
        for look in ({"style": "comic", "size": "huge", "weight": None, "speed": 99, "ink": "red", "align": "up", "his": 4, "rim": "x"}, {}, None, {"style": ["print"], "size": -4, "ink": "#12345", "rim": {"line": -2, "edge": 7}}, {"size": 9, "weight": 900, "speed": -1}):
            got = p.pg.evaluate("async (l) => { bloob.laid({ v: 1, at: 1, text: 'It stands', look: l }); await new Promise((r) => setTimeout(r, 60)); const w = SkriblSides.words, n = w.now(); return [w.field.value, n.rows.length, n.cap > 0 && isFinite(n.cap), JSON.stringify(bloob.kept().look) === JSON.stringify(l)]; }", look)
            if got[0] != "It stands" or not 1 <= got[1] <= 3 or got[2:] != [True, True]:
                bad.append([look, got])
        check("a look nobody could have made (another page's, a file's, none) leaves the words standing and is kept as it came until somebody changes it", not bad and not p.errs, json.dumps([bad, p.errs]))
        got = p.pg.evaluate("""async () => { localStorage.removeItem('skribl.letters.v1'); const inks = [];
          for (const style of ['skribl', 'print', 'yours']) { bloob.laid({ v: 1, at: 1, text: 'In my hand', look: { style, size: .06 } }); await skriblSide('bloob'); await new Promise((r) => setTimeout(r, 900));
            inks.push([...document.querySelectorAll('.bl-tile')].map((c) => { const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let h = 0, on = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 60) { on++; h = (h * 31 + i) | 0; } return on + ':' + h; }).join()); }
          return [inks[2] === inks[0] && inks[1] !== inks[0] && !/^0:/.test(inks[0]), bloob.kept().look.style, SkriblSides.words.look().style]; }""")
        p.write("!")
        check("words in a hand this device has not got are shown in Skribl's, and are still in Yours in what is kept, a letter more or none", got == [True, "yours", "yours"] and p.pg.evaluate("() => bloob.kept().look.style") == "yours", json.dumps(got))
        # A phone cuts a paste off where the room ends, without a word: it is said.
        p.pg.evaluate("() => { document.getElementById('toast').textContent = ''; SkriblSides.words.start(); document.execCommand('selectAll'); document.execCommand('insertText', false, 'and so on '.repeat(700)); }")
        p.pg.wait_for_timeout(200)
        full = p.pg.evaluate("() => [bloob.kept().text.length, document.getElementById('toast').textContent]")
        check("a paste longer than the paper holds is cut where a phone cuts it, and it is said", full == [5000, "A Bloob holds 5,000 letters, and this one is full."], json.dumps(full))
        p.pg.evaluate("() => bloob.laid({ v: 1, at: 1, text: 'x'.repeat(9000) + ' the end', look: {} })")
        p.pg.wait_for_timeout(200)
        check("more words than can be typed here are kept whole", p.pg.evaluate("() => [SkriblSides.words.field.value.length, serializeAutosave().bloob.text.endsWith('the end')]") == [9008, True], json.dumps(p.pg.evaluate("() => SkriblSides.words.field.value.length")))
        p.ctx.close()

    @part(14)
    def _():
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

    @part(15)
    def _():
        # A DESK'S WATCHING SPEEDS hang from the bar, beside the pill and never under it or on it. (Three of them had lain under the tabs: main after #1572.)
        TOPS = "() => [...document.querySelectorAll('#padSpeed .rl-chips button')].filter((e) => e.getClientRects().length).map((e) => { const r = e.getBoundingClientRect(), a = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!a && e.contains(a); })"
        p = Pad(b)
        p.line()
        p.pg.wait_for_timeout(300)
        p.pg.click("#padSpeed .rl-speed")
        waits.settle(p.pg, 500)
        menu = [p.pg.evaluate(TOPS), pill.meets(p.pg)["ends"]]
        r = p.pg.locator("#padSpeed .rl-chips button[data-r='16']").bounding_box()
        p.pg.mouse.click(r["x"] + r["width"] / 2, r["y"] + r["height"] / 2)
        p.pg.wait_for_timeout(300)
        rate = p.pg.evaluate("() => localStorage.getItem('skribl_replay_rate')")
        check("a desk's watching speeds, open: all eight are what a press on them meets, 16x is picked by one, and both words of the pill can be pressed beside them", menu == [[True] * 8, ["skribl", "bloob"]] and rate == "16" and not p.errs, json.dumps([menu, rate, p.errs]))
        p.ctx.close()
        # WHILE A TAKE RECORDS its timer has the pill's place on a phone, as it had the word's, and gives it back at Done; a desk has room for both. And on the words' side
        # the pill is there whatever records, since it is the way back.
        got = {}
        for where, kw in (("phone", PHONE), ("desk", DESK)):
            p = Pad(b, before=lambda g: g.add_init_script("window.__skriblTakeHintForce = true;"), **kw)
            SEE = "() => { const v = (q) => { const e = document.querySelector(q), r = e && e.getBoundingClientRect(); return !!r && r.width > 0 && getComputedStyle(e).visibility !== 'hidden'; }; return [v('#sidePill'), v('#recTimer'), v('#recordBtn')]; }"
            p.line(done=False)
            waits.until(p.pg, "() => document.querySelector('.skribl-hint--under.in')", "the hint about Done")
            waits.settle(p.pg, 400)
            got[where] = [p.pg.evaluate(SEE)]
            p.pg.evaluate("() => skriblSide('bloob')")
            waits.until(p.pg, SIDE.replace("(s)", "()").replace("=== s", "=== 'bloob'"), "the words, in the middle of a take")
            waits.settle(p.pg, 400)
            got[where].append(p.pg.evaluate(SEE)[:1] + pill.meets(p.pg)["ends"])
            p.turn("skribl")
            p.pg.click("#recordBtn")
            waits.settle(p.pg, 600)
            got[where].append(p.pg.evaluate(SEE))
            p.turn()
            got[where].append(p.errs)
            p.ctx.close()
        check("while a take records the timer and Done have the pill's place on a phone, and it is there again, to be pressed, at Done; on a desk both are there; and on the words' side it is always there, the way back",
              got["phone"][0] == [False, True, True] and got["desk"][0] == [True, True, True] and all(got[w][1] == [True, "skribl", "bloob"] and got[w][2][0] and not got[w][3] for w in got), json.dumps(got))
        # A DRAWER OPENING BESIDE THE PAPER CARRIES IT, and half a pixel given to it on its way was a step back (18 of 40, on main after #1572).
        GO = """(open) => new Promise((ok) => { const f = document.querySelector('.canvas-wrap'), out = [], t0 = performance.now(); _padDrawerCtl.open(open ? 'draw' : null);
          const go = () => { out.push(f.getBoundingClientRect().left); if (performance.now() - t0 < 760) requestAnimationFrame(go); else ok(out); }; requestAnimationFrame(go); })"""
        carried = []
        for w in (1366, 1281, 1200):
            p = Pad(b, viewport={"width": w, "height": 860})
            p.pg.wait_for_timeout(500)
            for opens in (True, False, True, False):
                xs, way = p.pg.evaluate(GO, opens), -1 if opens else 1
                carried.append([w, opens, round(max((a - c) * way for a, c in zip(xs, xs[1:])), 3), round(abs(xs[-1] - xs[0])), xs[-1] % 1])
            p.ctx.close()
        check("a drawer opening or shutting beside the paper carries it one way, never a hair back, and at rest it is on a whole pixel again", all(c[2] <= .05 and c[3] > 40 and c[4] == 0 for c in carried), json.dumps(carried))
        # ...and wherever else it is moved to: by a window made wider, and by what is over it (the bar's own margin, on a phone).
        p = Pad(b)
        at = pill.resized(p.pg)
        p.ctx.close()
        p = Pad(b, **PHONE)
        p.pg.evaluate("() => { document.querySelector('.header').style.marginBottom = '7.3px'; }")
        p.pg.wait_for_timeout(600)
        at.append(p.pg.evaluate(pill.PART))
        p.ctx.close()
        check("...and moved by anything else (a window made an odd number wide, something over it a part of a pixel taller) it comes to rest on whole ones, across and down", at == [[0, 0]] * 3, json.dumps(at))
        # A LOOP SOUNDING IN THE MUSIC DRAWER, whose button goes away with the drawer: nothing in view would have stopped it.
        p = Pad(b)
        p.pg.evaluate("() => _padDrawerCtl.open('music')")
        p.pg.set_input_files("#musicInput", song())
        waits.until(p.pg, "() => !!currentAudioBuffer", "a song")
        p.pg.wait_for_timeout(400)
        p.pg.click("#previewLoopBtn")
        waits.until(p.pg, "() => previewingLoop && _waLoop.playing()", "its loop", 5000)
        p.turn()
        quiet = p.pg.evaluate("() => [previewingLoop, _waLoop.playing(), document.getElementById('musicHearLabel').textContent]")
        p.turn("skribl")
        check("a loop sounding in the music drawer stops as the paper is turned over, its button away with the drawer, and is still there to hear", quiet[:2] == [False, False] and "Hear" in quiet[2] and p.pg.evaluate("() => !!currentAudioBuffer") and not p.errs, json.dumps([quiet, p.errs]))
        p.ctx.close()
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{len(results) - len(bad)}/{len(results)} passed" + ("" if not bad else "  FAILURES: " + "; ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
