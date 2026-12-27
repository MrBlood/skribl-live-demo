#!/usr/bin/env python3
"""A Bloob, a drawing's words: typed into a real field that lies exactly under their ink (lib/bloob.js; FUTURE.md 6az).

THE FIELD'S LETTERS STAND WHERE THE INK DOES, or a phone's own magnifier, handles and taps land beside the words. The field is set in a
face made on the spot that has only widths, so its letters cannot be seen; here each is drawn as a box (window.SKRIBL_BLOOB_BOXES), the ink
is hidden, and the boxes are read off the paint, one by one, against where the ink puts each letter.

  1. the boxes: four styles and one's own hand, three sizes, three ways of lining up; wrapped, long, empty lines, a word wider than the paper.
  2. a letter no style has (an emoji, another alphabet): kept in the words, shown in the phone's own face, and what stands after it is right.
  3. typing: the caret is ours and stands at the letter; arrows, a line's ends, Enter, delete; the words are the field's own value.
  4. the first tap of a finger: the page asks for the keyboard itself, never to be slid (preventScroll), the caret at a word's end.
  5. undo and redo: a word at a time, and a new look; a keyboard's own Undo is ours.
  6. in the paper's middle while they fit; past its foot they go on, and the line being written stays in view, there and at the top.
  7. another line glides the words up, from where they were, and is simply there for somebody who wants no motion.
  8. a phone that lets no page bring a face: the ink stands where that phone's own letters do.
  9. Play: they write themselves from nothing, in order, and end as they were.
 10. the room for a keyboard: the bar slips away, the paper goes to the top, the tools sit on the keys; a tall paper keeps the line over them;
     all of it back after; a keyboard that takes no room moves nothing.
 11. the phone colours a chosen word as it would the caret: with a word chosen the field has one to give, and with none it has not.

The page they are tried on (/running/typing, the admin's alone) is verify_socialsafety's.

BLOOB_ONLY=<n>[,<m>] runs those rows (calibration). What only an iPhone can say is asked of Apple's own simulator, harness/lab on
cal/lab-iphone-engine.
"""
import io
import json
import os
import sys

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assertions import make_check  # noqa: E402
import waits  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
    from PIL import Image
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence that a Bloob's field lies under its ink.")
    raise SystemExit(77)

results = []
check = make_check(results, with_detail=True)
ONLY = {x.strip() for x in os.environ.get("BLOOB_ONLY", "").split(",") if x.strip()}
row = lambda n: not ONLY or str(n) in ONLY  # noqa: E731

S = "/static/skribl/"
PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>A Bloob</title><meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="%(s)sbloob.css"><style>html,body{margin:0;height:100%%;overflow:hidden;background:#fff}#room{position:fixed;inset:0;overflow:hidden}
#bar{position:absolute;left:0;right:0;top:0;height:72px;background:#eee}#stage{position:absolute;left:12px;right:12px;top:262px}#paper{position:relative;aspect-ratio:4/3;border-radius:24px;background:#f6f2ea;overflow:hidden}
#dock{position:absolute;left:0;right:0;bottom:34px;height:56px;background:#ddd}.tall #stage{left:24px;right:24px;top:92px}.tall #paper{aspect-ratio:9/16}</style></head><body%(cls)s>
<div id="room"><div id="bar" class="bl-moves"></div><div id="stage" class="bl-moves"><div id="paper"></div></div><div id="dock" class="bl-moves"></div></div>
<div id="txSheet" hidden data-print="%(s)sfonts/text-print.json" data-script="%(s)sfonts/text-script.json" data-skribl="%(s)sfonts/text-skribl.json" data-blooby="%(s)sfonts/text-blooby.json"></div>
<script src="%(s)slib/textwrite.js"></script><script src="%(s)slib/bloob.js"></script></body></html>"""
MOUNT = """(o) => { window.skriblLoadVendor = () => new Promise((ok, no) => { if (window.SkriblTextLook) return ok(); const s = document.createElement('script'); s.src = '%slib/textlook.js'; s.onload = ok; s.onerror = no; document.head.append(s); });
  const f = HTMLElement.prototype.focus; window.ASKED = []; HTMLElement.prototype.focus = function (q) { ASKED.push(q && q.preventScroll === true); return f.apply(this, arguments); };
  window.SAID = []; window.B = SkriblBloob.mount(document.getElementById('paper'), { size: () => o.tall ? { width: 531, height: 944 } : { width: 816, height: 612 }, paper: () => o.paper || '#f6f2ea', changed: (w) => SAID.push(w), played: (on) => SAID.push(on ? 'plays' : 'rests') });
  B.fit(); return B.put(o.bloob || null).then(() => true); }""" % S
TELL = """() => { const n = B.now(), f = B.field; return { text: f.value, a: f.selectionStart, b: f.selectionEnd, on: document.activeElement === f, cap: n.cap, k: n.k, tall: n.tall, bare: n.bare, inner: n.inner, caret: n.caret,
  rows: n.rows, scroll: B.view.scrollTop, room: B.view.clientHeight, sh: f.scrollHeight, ch: f.clientHeight, look: B.look(), can: B.can() }; }"""
BOXES = ".bl-ink,.bl-caret,.bl-quiet{display:none!important}.bl-field{color:#e00!important;-webkit-text-fill-color:#e00!important}"
POEM = "Nobody asked her.\nShe came with the house, sat down where the sun was, and waited for it to come back.\n\nQuick jazzy wolves “vex” GRUMPY kids’ big fjord…"


def page_for(b, dsf=3, touch=False, tall=False, motion=None, boxes=False, bloob=None, before=None, paper=None):
    c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=dsf, is_mobile=touch, has_touch=touch, reduced_motion=motion)
    pg = c.new_page()
    pg.errs = []
    pg.on("pageerror", lambda e: pg.errs.append(str(e)))
    pg.route("**/a-bloob", lambda r: r.fulfill(body=PAGE % {"s": S, "cls": ' class="tall"' if tall else ""}, content_type="text/html"))
    if boxes:
        pg.add_init_script("window.SKRIBL_BLOOB_BOXES = true")
    if before:
        pg.add_init_script(before)
    pg.goto(BASE + "/a-bloob")
    pg.evaluate(MOUNT, {"tall": tall, "bloob": bloob, "paper": paper})
    waits.until(pg, "() => B.now().rows.length > 0", "the Bloob's lines")
    if boxes:
        pg.add_style_tag(content=BOXES)
    return pg


def apart(pg, dsf=3):
    """Each letter's box, as painted, against where the ink puts it: the worst edge, in screen px of the page, and what was not there."""
    said = pg.evaluate(TELL)
    view = pg.evaluate("() => { const r = B.view.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    im = Image.open(io.BytesIO(pg.screenshot(clip={"x": view[0], "y": view[1], "width": view[2], "height": view[3]}))).convert("RGB")
    px, k, cap = im.load(), said["k"], said["cap"]
    worst, missing, seen = 0.0, [], 0
    for r in said["rows"]:
        y = int(((r["y"] - 0.35 * cap) * k - said["scroll"]) * dsf)
        if not 0 <= y < im.height:
            continue
        runs, start = [], None
        for x in range(im.width + 1):
            red = x < im.width and px[x, y][0] > 200 and px[x, y][1] < 110
            if red and start is None:
                start = x
            elif not red and start is not None:
                runs.append((start / dsf, x / dsf))
                start = None
        line = said["text"][r["a"]:r["b"]]
        want = [((r["x"] + (r["at"][i] * 0.75 + r["at"][i + 1] * 0.25) * cap) * k, (r["x"] + (r["at"][i] * 0.25 + r["at"][i + 1] * 0.75) * cap) * k) for i, ch in enumerate(line) if ch not in " \t"]
        if len(runs) != len(want):
            missing.append((line[:30], len(runs), len(want)))
            continue
        seen += len(want)
        worst = max([worst] + [max(abs(a - c), abs(b_ - d)) for (a, b_), (c, d) in zip(runs, want)])
        if os.environ.get("BLOOB_SAY"):
            print("     ", line[:24], [round(a - c, 2) for (a, _), (c, _d) in zip(runs, want)][::6])
    return round(worst, 2), missing, seen, said


# A hand of one's own, small: a few letters drawn wide and a few narrow (Your hand's store, editor_letters.js).
HAND = """(() => { const g = {}; const put = (ch, w) => { g[ch] = { p: [[.5 - w / 2, .74, .02, 0], [.5, .16, .02, 120], [.5 + w / 2, .74, .02, 260]], n: [3], b: [0, 0, 1, 1], l: [.16, .334, .74, .94] }; };
  'abcdefghijklmnoprstuvwyNSG'.split('').forEach((c, i) => put(c, .12 + (i % 7) * .05)); localStorage.setItem('skribl.letters.v1', JSON.stringify({ v: 1, l: [.16, .334, .74, .94], g })); })()"""

with sync_playwright() as p:
    b = p.chromium.launch()

    if row(1):
        for style in ("skribl", "blooby", "print", "script", "yours"):
            bad, n, worst = [], 0, 0.0
            pg = page_for(b, boxes=True, before=HAND if style == "yours" else None, bloob={"text": POEM, "look": {"style": style}})
            for size in (0.025, 0.05, 0.13):
                for align in ("left", "center", "right"):
                    pg.evaluate("(l) => B.look(l)", {"size": size, "align": align})
                    waits.settle(pg, 120)
                    w, missing, seen, said = apart(pg)
                    worst, n = max(worst, w), n + seen
                    if missing or w > 1.0:
                        bad.append((size, align, w, missing[:2]))
            check(f"{style}: every letter the field holds stands where its ink does, in three sizes and lined up three ways", not bad and n > 780 and not pg.errs and not said["bare"],
                  json.dumps({"letters": n, "worst, px": worst, "wrong": bad[:3], "errors": pg.errs[:2]}))
            pg.context.close()
        pg = page_for(b, boxes=True, bloob={"text": "Donaudampfschifffahrtsgesellschaftskapitaenswitwe\n\n\n  two in, and a very long line that must turn over somewhere near here\nend ", "look": {"style": "skribl"}})
        w, missing, seen, said = apart(pg)
        lines = [said["text"][r["a"]:r["b"]] for r in said["rows"]]
        check("a word wider than the paper, two empty lines and spaces at a line's start: the lines are the field's own, and each letter is where its ink is",
              w <= 1.0 and not missing and "".join(lines) == said["text"].replace("\n", "") and lines.count("") == 2 and said["sh"] <= said["ch"] + 1, json.dumps({"worst": w, "missing": missing, "lines": lines}))
        pg.context.close()

    if row(2):
        pg = page_for(b, bloob={"text": "a cat 🐈 sat, Ω then мир ok"})
        said = pg.evaluate(TELL)
        ink = pg.evaluate("""() => { const c = document.querySelector('.bl-tile'), n = B.now(), r = n.rows[0], d = c.width / (816 * n.k) * n.k, g = c.getContext('2d'), f = B.field.value;
          return [...'🐈Ωм'].map(ch => { const i = f.indexOf(ch), x0 = (r.x + r.at[i] * n.cap) * d, x1 = (r.x + r.at[i + (ch.length > 1 ? 2 : 1)] * n.cap) * d, q = g.getImageData(x0, (r.y - n.cap * 1.4) * d, Math.max(1, x1 - x0), n.cap * 1.8 * d).data; let on = 0; for (let j = 3; j < q.length; j += 4) if (q[j] > 60) on++; return [ch, Math.round(x1 - x0), on]; }); }""")
        at = said["rows"][0]["at"]
        check("a letter no style has is kept in the words and shown, in the phone's own face", said["text"] == "a cat 🐈 sat, Ω then мир ok" and all(q[1] > 8 and q[2] > 20 for q in ink), json.dumps(ink, ensure_ascii=False))
        check("...and what stands after it is further on, never on top of it", all(at[i + 1] >= at[i] for i in range(len(at) - 1)) and said["rows"][0]["type"] == 3, json.dumps([round(v, 1) for v in at]))
        pg.context.close()

    if row(3):
        pg = page_for(b, bloob=None)
        pg.click("#paper")
        pg.keyboard.type("One two\nthree")
        one = pg.evaluate(TELL)
        pg.keyboard.press("ArrowUp")
        pg.keyboard.press("Home")
        two = pg.evaluate(TELL)
        pg.keyboard.press("End")
        pg.keyboard.press("Backspace")
        pg.keyboard.type("x")
        three = pg.evaluate(TELL)
        shown = pg.evaluate("() => { const c = document.querySelector('.bl-caret'), r = c.getBoundingClientRect(), v = B.view.getBoundingClientRect(), n = B.now(); return { x: (r.left + 1 - v.left) / n.k, foot: (r.bottom - v.top) / n.k, tall: r.height / n.k, own: getComputedStyle(B.field).caretColor, on: c.classList.contains('on') }; }")
        last = three["rows"][0]
        check("typed, on two lines: the words are the field's own, and the caret stands after the last letter",
              one["text"] == "One two\nthree" and one["a"] == 13 and abs(one["caret"]["x"] - (one["rows"][1]["x"] + one["rows"][1]["at"][5] * one["cap"])) < 0.5 and one["caret"]["row"] == 1, json.dumps(one["caret"]))
        check("up, and to the line's start: the caret is there", two["a"] == 0 and two["caret"]["row"] == 0 and abs(two["caret"]["x"] - two["rows"][0]["x"]) < 0.5, json.dumps(two["caret"]))
        check("...and to its end, a letter gone and another in its place: painted at that letter, as tall as the letters, and the browser's own is not seen",
              three["text"] == "One twx\nthree" and shown["on"] and abs(shown["x"] - (last["x"] + last["at"][7] * three["cap"])) < 2.5 and last["y"] < shown["foot"] < last["y"] + 0.8 * three["cap"]
              and 1.2 * three["cap"] < shown["tall"] < 1.9 * three["cap"] and shown["own"] in ("rgba(0, 0, 0, 0)", "transparent"), json.dumps(shown))
        check("the page was told each time", pg.evaluate("() => SAID.length") >= 14, "")
        pg.context.close()

    if row(4):
        pg = page_for(b, touch=True, bloob={"text": "Nobody asked her.\nShe came"})
        n = pg.evaluate(TELL)
        at = lambda i, r=0: (12 + (n["rows"][r]["x"] + (n["rows"][r]["at"][i] + n["rows"][r]["at"][i + 1]) / 2 * n["cap"]) * n["k"], 262 + (n["rows"][r]["y"] - n["cap"] * 0.4) * n["k"])  # noqa: E731
        pg.touchscreen.tap(*at(11))       # the d of asked
        waits.until(pg, "() => document.activeElement === B.field", "the field's focus")
        one = pg.evaluate(TELL)
        asked = pg.evaluate("() => ASKED.slice()")
        pg.evaluate("() => B.field.blur()")
        pg.touchscreen.tap(*at(7))        # the a of asked
        two = pg.evaluate(TELL)
        pg.evaluate("() => B.field.blur()")
        pg.touchscreen.tap(200, 262 + 270)
        three = pg.evaluate(TELL)
        check("a finger's first tap on a word: the page asks for the keyboard itself and is never slid, the caret at the end of the word", one["on"] and one["a"] == one["b"] == 12 and asked == [True], json.dumps([one["a"], one["b"], asked]))
        check("...nearer its start, before it; under the words, after them all", two["a"] == 7 and three["a"] == len(n["text"]), json.dumps([two["a"], three["a"]]))
        pg.context.close()

    if row(5):
        pg = page_for(b)
        pg.click("#paper")
        pg.keyboard.type("one two three")
        steps = []
        for _ in range(4):
            pg.evaluate("() => B.undo()")
            waits.settle(pg, 60)
            steps.append(pg.evaluate("() => B.field.value"))
        for _ in range(2):
            pg.evaluate("() => B.redo()")
            waits.settle(pg, 60)
        again = pg.evaluate(TELL)
        check("undo takes a word at a time back to nothing, and redo brings them again, the caret after the last", steps == ["one two ", "one ", "", ""] and again["text"] == "one two " and again["a"] == 8, json.dumps([steps, again["text"], again["a"]]))
        pg.evaluate("() => B.look({ style: 'print', size: 0.09 })")
        waits.settle(pg, 80)
        pg.evaluate("() => B.undo()")
        waits.settle(pg, 80)
        back = pg.evaluate("() => [B.look().style, B.look().size, B.field.value]")
        pg.evaluate("() => { B.field.focus(); }")
        pg.keyboard.type("four")
        pg.keyboard.press("Control+z")
        waits.settle(pg, 80)
        own = pg.evaluate("() => B.field.value")
        check("a new look is a step too, and a keyboard's own Undo is this one", back == ["skribl", 0.05, "one two "] and own == "one two ", json.dumps([back, own]))
        pg.context.close()

    if row(6):
        pg = page_for(b, bloob={"text": "One line"})
        one = pg.evaluate(TELL)
        mid = one["rows"][0]["y"] - 0.36 * one["cap"]
        pg.evaluate("() => { B.start(); }")
        pg.keyboard.type("\n" + "\n".join(f"line {i}" for i in range(2, 26)))
        two = pg.evaluate(TELL)
        inside = lambda s: s["scroll"] <= (s["caret"]["y"] - 1.24 * s["cap"]) * s["k"] and (s["caret"]["y"] + 0.4 * s["cap"]) * s["k"] <= s["scroll"] + s["room"]  # noqa: E731
        ink = pg.evaluate("() => { const v = B.view.getBoundingClientRect(), n = B.now(), t = [...document.querySelectorAll('.bl-tile')].filter(c => { const r = c.getBoundingClientRect(); return r.top < v.bottom && r.bottom > v.top; }); let on = 0; for (const c of t) { const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; for (let i = 3; i < d.length; i += 40) if (d[i] > 60) on++; } return [t.length, on]; }")
        pg.keyboard.press("Control+Home")
        three = pg.evaluate(TELL)
        check("one line stands in the paper's middle", abs(mid - 306) < 0.35 * one["cap"], json.dumps([mid, one["cap"]]))
        check("twenty-five lines go on past its foot, and the line being written is in view, its ink there", two["tall"] > 1200 and inside(two) and two["scroll"] > 100 and ink[1] > 300, json.dumps([two["tall"], two["scroll"], two["caret"], ink]))
        check("...and back at the first line it is that one", three["a"] == 0 and inside(three) and three["scroll"] < 2, json.dumps([three["scroll"], three["caret"]]))
        pg.context.close()

    if row(7):
        for motion in (None, "reduce"):
            pg = page_for(b, motion=motion, bloob={"text": "One line\nand two"})
            pg.evaluate("() => { B.start(); window.RAN = []; const a = Element.prototype.animate; Element.prototype.animate = function (k, o) { if (this.className === 'bl-page') RAN.push([k[0].transform, o.duration]); return a.apply(this, arguments); }; }")
            pg.keyboard.type("!")
            quiet = pg.evaluate("() => RAN.length")
            pg.keyboard.press("Enter")
            ran, n = pg.evaluate("() => RAN"), pg.evaluate(TELL)
            step = n["cap"] * 2.25 * n["k"] / 2
            if motion:
                check("...and with no motion wanted it is simply there", not ran, json.dumps(ran))
            else:
                by = float(ran[0][0].split("(")[1].split("px")[0]) if ran else 0
                check("a new line moves the words up half a line, and they glide there from where they were; a letter moves nothing", quiet == 0 and len(ran) == 1 and abs(by - step) < 1 and ran[0][1] >= 120, json.dumps([quiet, ran, round(step, 1)]))
            pg.context.close()

    if row(8):
        pg = page_for(b, before="window.FontFace = class { load() { return Promise.reject(new Error('no page may bring a face here')); } }", bloob={"text": "Nobody asked her"})
        n = pg.evaluate(TELL)
        own = pg.evaluate("() => { const m = document.querySelector('.bl-mirror > div').firstChild, r = document.createRange(), v = B.view.getBoundingClientRect(), n = B.now(); return [3, 9, 15].map(i => { r.setStart(m, i); r.setEnd(m, i + 1); return (r.getBoundingClientRect().left - v.left) / n.k; }); }")
        ink = [n["rows"][0]["x"] + n["rows"][0]["at"][i] * n["cap"] for i in (3, 9, 15)]
        check("where no page may bring a face, the ink stands where the phone's own letters do", n["bare"] and max(abs(a - c) for a, c in zip(own, ink)) < 1.5 and not pg.errs, json.dumps([own, ink, pg.errs[:1]]))
        pg.context.close()

    if row(9):
        pg = page_for(b, bloob={"text": "One two\nthree", "look": {"speed": 12}})
        count = "() => { let on = 0; for (const c of document.querySelectorAll('.bl-tile')) { const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; for (let i = 3; i < d.length; i += 4) if (d[i] > 60) on++; } return on; }"
        whole = pg.evaluate(count)
        pg.evaluate("(count) => { const f = eval(count); B.play(); window.GREW = [f()]; const t = () => { GREW.push(f()); if (B.isPlaying()) requestAnimationFrame(t); }; requestAnimationFrame(t); }", count)
        waits.until(pg, "() => !B.isPlaying()", "the end of the words")
        waits.settle(pg, 60)
        grew, end = pg.evaluate("() => GREW"), pg.evaluate(count)
        check("Play: the words write themselves from nothing, never going back, and end just as they were", grew[0] == 0 and all(q >= p * 0.98 for p, q in zip(grew, grew[1:])) and len(grew) > 5 and end == whole
              and pg.evaluate("() => SAID.filter(w => w === 'plays' || w === 'rests').join()") == "plays,rests", json.dumps([grew[:6], len(grew), whole, end, pg.evaluate("() => SAID"), [(p, q) for p, q in zip(grew, grew[1:]) if q < p - 2][:4]]))
        pg.context.close()

    if row(10):
        KEYS = """(() => { const v = window.visualViewport; window.KB = 0; const h = Object.getOwnPropertyDescriptor(VisualViewport.prototype, 'height').get; Object.defineProperty(v, 'height', { get: () => h.call(v) - window.KB });
          window.keysUp = (n) => { window.KB = n; v.dispatchEvent(new Event('resize')); }; })()"""
        WHERE = "() => { const r = (id) => { const e = document.getElementById(id), was = e.style.transition; e.style.transition = 'none'; const q = e.getBoundingClientRect(); e.style.transition = was; return [Math.round(q.top), Math.round(q.bottom)]; }; return { bar: r('bar'), stage: r('stage'), dock: r('dock'), view: Math.round(B.view.getBoundingClientRect().bottom), typing: document.body.classList.contains('bl-typing') }; }"
        for tall in (False, True):
            text = "\n".join(f"line {i}" for i in range(1, 30)) if tall else "One line"
            pg = page_for(b, touch=True, tall=tall, before=KEYS, bloob={"text": text})
            pg.evaluate("() => { window.R = SkriblBloob.room({ bar: document.getElementById('bar'), stage: document.getElementById('stage'), dock: document.getElementById('dock'), bloob: B }); }")
            rest = pg.evaluate(WHERE)
            # (A phone says it twice as the keyboard comes, the second time with the paper half way there.)
            pg.evaluate("() => { B.start(); keysUp(396); setTimeout(() => keysUp(396), 90); setTimeout(() => keysUp(396), 180); }")
            waits.settle(pg, 700)
            up, n = pg.evaluate(WHERE), pg.evaluate(TELL)
            line = (n["caret"]["y"] + 0.4 * n["cap"]) * n["k"] - n["scroll"] + pg.evaluate("() => B.view.getBoundingClientRect().top")
            word = "a tall paper" if tall else "the paper"
            check(f"the keyboard up: the bar is away, {word} is at the top, the tools stand on the keys and the line being written is over them",
                  up["typing"] and up["bar"][1] <= 0 and up["stage"][0] == 8 and up["dock"][1] == 416 and line <= up["dock"][0] and (not tall or up["view"] <= up["dock"][0]), json.dumps([up, round(line)]))
            pg.evaluate("() => { B.field.blur(); keysUp(0); }")
            waits.settle(pg, 500)
            check(f"...and gone: {word}, the bar and the tools are where they were", pg.evaluate(WHERE) == rest, json.dumps([rest, pg.evaluate(WHERE)]))
            if not tall:
                pg.evaluate("() => { localStorage.setItem('skribl.keys', JSON.stringify({ w: innerWidth, h: 396 })); }")
                pg.reload()
                pg.evaluate(MOUNT, {"tall": False, "bloob": {"text": text}})
                pg.evaluate("() => { window.R = SkriblBloob.room({ bar: document.getElementById('bar'), stage: document.getElementById('stage'), dock: document.getElementById('dock'), bloob: B }); B.start(); }")
                soon = pg.evaluate("() => document.body.classList.contains('bl-typing')")
                waits.until(pg, "() => !document.body.classList.contains('bl-typing')", "the paper to come back", 4000)
                check("a phone's last keyboard is gone along with at once; one that takes no room after all, and the paper is back where it was", soon and pg.evaluate(WHERE)["stage"] == rest["stage"], json.dumps([soon, pg.evaluate(WHERE)]))
            pg.context.close()
    if row(11):
        pg = page_for(b, bloob={"text": "Nobody asked her"})
        n = pg.evaluate(TELL)
        r, view = n["rows"][0], pg.evaluate("() => { const v = B.view.getBoundingClientRect(); return [v.left, v.top]; }")
        pg.mouse.dblclick(view[0] + (r["x"] + r["at"][9] * n["cap"]) * n["k"], view[1] + (r["y"] - 0.4 * n["cap"]) * n["k"])
        tint = "() => [B.field.selectionStart, B.field.selectionEnd, getComputedStyle(B.field).caretColor, getComputedStyle(document.querySelector('.bl-caret')).opacity]"
        waits.until(pg, "() => B.field.classList.contains('bl-range')", "the word's colour", 3000)
        one = pg.evaluate(tint)
        pg.keyboard.press("ArrowRight")
        waits.until(pg, "() => !B.field.classList.contains('bl-range')", "the caret again", 3000)
        two = pg.evaluate(tint)
        check("two clicks choose the word under them, in the field's own way, and a phone is given a colour for it and its handles; our caret steps aside",
              one == [7, 12, "rgb(124, 92, 255)", "0"], json.dumps(one))
        check("...chosen no more, the caret is ours alone again", two[0] == two[1] == 12 and two[2] == "rgba(0, 0, 0, 0)" and float(two[3]) > 0, json.dumps(two))
        pg.context.close()
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{len(results) - len(bad)}/{len(results)} passed" + ("" if not bad else "  FAILURES: " + "; ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
