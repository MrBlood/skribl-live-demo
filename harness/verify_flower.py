#!/usr/bin/env python3
"""The rainbow opens into a flower of inks (lib/flower.js, flower.css; the owner, Dec 31: "I like the versatility of what we have now.  Can we have both?" and "Are the petals
supposed to be uniform size?"; DECISIONS.md, "A color picker that blooms").

On the Pad and Flip, each part on both but where it says:

   1. IT OPENS IN ITS DRAWER'S PLACE, on a phone, small phones, a phone on its side, a tablet and a desk: its door over the rainbow, a finger wide; forty-two petals, More and Done,
      all of it in the drawer and on the screen, over a phone's own bar; what was in the drawer gone and out of the keys' way, and there again as it folds, with nothing left behind.
   2. EVEN PETALS: read off the screen, every petal of a ring shows as much of itself as the next, and a ring further in a little less.
   3. WHAT A PETAL SHOWS IS WHAT IT GIVES: each pressed, the ink is the colour it is painted in; and the same once the stroke has taken the flower darker, or lighter.
   4. A SLIDE has what is between two petals; the ink in hand, the pen in the bar and the line drawn next are that; and Recent has the one it was left with, not each it went over.
   5. FROM LIGHT TO DARK, to white and to black, its knob there at both ends; and the flower never goes out, nor quite to white. A black pen's opens in its own light.
   6. EVERY COLOUR a screen has can be stood on: any one handed to it, and read off where it stands, is itself, to the eye.
   7. BOTH: More is a colour input of the device's own, under the finger there; what is picked in it is the ink, the flower's heart, and the rainbow's.
   8. IT FOLDS by Done, by its heart, by Escape wherever the keys are, and with its drawer, and the next opening is a clean one. A line drawn while it is up leaves it up; a
      sheet over it has an Escape of its own; and an ink changed by something else while it is up is the ink it is on.
   9. THE KEYS, and somebody who can't see it: opened by them it has them; three sliders, each said in words; Escape gives them back to the rainbow.
  10. THE PAPER'S OWN RAINBOW opens it too, on the paper's colour, and the paper is what is picked.
  11. NO MOTION WANTED: it is there, and it is gone.
  12. LOST ON A WEAK SIGNAL, its file or its look, the rainbow is the device's own colours as it was; and neither is asked for before the editor can be drawn on.
  13. THE WORDS' OWN INK, on the words' side, and their outline in Text: their rainbows open it as the pen's does, and the words are what is picked; Undo there takes it back, in
      the flower too; and a drawer too low for it, as that one is on a desk, grows while it is up.
  14. THE PAPERS' OWN RAINBOW, in the tray over an empty canvas: the tray grows to it, its foot over the bar and its little V at the fan, all of it on the screen at six sizes, and a third of the paper and more beside it; it
      opens on the paper there is, and the paper turns under the hand; Done puts the tray away as a paper picked there does; Escape, or Done with nothing picked, gives the papers
      back as they were; a line begun with it up is a line, and puts it away; and it grows, never hops.

FLOWER_ONLY=2,3 runs those parts; FLOWER_ED=pad or flip one editor (side by side, half the wait); FLOWER_ENGINE=webkit asks the iPhone's engine.
"""
import io
import json
import math
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assertions import make_check  # noqa: E402
import waits  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
    from PIL import Image
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence that the rainbow opens into anything.")
    raise SystemExit(77)

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
ONLY = {x for x in os.environ.get("FLOWER_ONLY", "").split(",") if x}
ENGINE = os.environ.get("FLOWER_ENGINE", "chromium")
MINE = ENGINE == "chromium"
results, ERRS = [], []
check = make_check(results, with_detail=True)
EDITORS = tuple(e for e in (("the Pad", "/skribl-pad"), ("Flip", "/flip")) if os.environ.get("FLOWER_ED", "") in e[1])
PHONE = dict(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True, device_scale_factor=2)
DESK = dict(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
PEN, PAPER = ".color-custom-wrap .fl-door", ".bg-custom-wrap .fl-door"
SEEN = "try { localStorage.setItem('skribl.hello.v1', '1'); localStorage.setItem('skribl.hello.v2', '1'); localStorage.setItem('blooby.hello.v1', '1'); } catch (e) {}"
# Where it stands, read off its own sliders, which lie over what each is.
WHERE = """() => { const w = [...document.querySelectorAll('.fl-way')].map((e) => e.getBoundingClientRect()), b = (q) => { const r = document.querySelector(q).getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
  return { x: w[0].left + w[0].width / 2, y: w[0].bottom, R: w[0].width / 2, more: b('.fl-more'), done: b('.fl-done'), box: b('.fl'), panel: b('.fl-on'), view: [innerWidth, innerHeight], stroke: [w[2].left, w[2].top, w[2].right, w[2].bottom] }; }"""


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def far(a, b):
    return max(abs(x - y) for x, y in zip(a, b))


def part(n):
    """Run what follows, if it is asked for. What stops it is a red row of its own, and the others go on."""
    def run(f):
        if ONLY and str(n) not in ONLY:
            return
        print(f"\n{n}")
        try:
            f()
        except Exception:  # noqa: BLE001 -- said as a row
            at = [f"{q.lineno}: {q.line}" for q in traceback.extract_tb(sys.exc_info()[2]) if q.filename == __file__]
            check(f"part {n} came to its end", False, " < ".join(reversed(at))[:700] + " | " + traceback.format_exc().strip().splitlines()[-1][:300])
    return run


with sync_playwright() as pw:
    b = getattr(pw, ENGINE).launch()

    class Ed:
        """An editor with its pen's drawer open."""
        def __init__(self, path, lost=None, bar=True, js="", drawer=True, **kw):
            self.ctx = b.new_context(**(kw or PHONE))
            self.ctx.add_init_script(SEEN + js)
            self.pg = self.ctx.new_page()
            self.touch = bool((kw or PHONE).get("has_touch"))
            self.pg.on("pageerror", lambda e: ERRS.append(str(e)[:200]))
            self.pg.on("console", lambda m: m.type == "error" and not lost and ERRS.append(m.text[:200]))
            if lost:
                self.pg.route(lost, lambda r: r.abort())
            self.pg.goto(BASE + path)
            self.pg.wait_for_function(waits.EDITOR_UP, polling=50)
            if not lost:
                self.pg.wait_for_function("() => !!window.SkriblFlower", polling=50, timeout=20000)
            if self.touch and bar:      # (a Home Screen app's page: the phone keeps 34px of its foot)
                self.pg.evaluate("() => document.documentElement.style.setProperty('--home-bar', '34px')")
            if drawer:
                self.drawer()

        def drawer(self):
            self.pg.evaluate("() => { const t = document.querySelector('#sideTabs [data-drawer=\"draw\"]'); (t && t.getClientRects().length ? t : document.getElementById('penToolBtn')).click(); }")
            self.pg.wait_for_function("() => !document.getElementById('drawPanel').hidden", polling=30)
            self.still(there=True)

        def still(self, there=False):
            """The page has stopped scrolling, and nothing is on its way. `there`: and its drawer is up, all of it on the screen or the page at its foot (three seconds at most).
            (The two were added together until Jan 1, where the scroll takes from the one what it gives the other: a page on its way was still, the tap came before the drawer was
            on the screen, and the tool that taps scrolled the page to its very foot to reach it, 4px past where it rests. Main red once after #1676.)"""
            self.pg.evaluate("(there) => new Promise((ok) => { let y = '', n = 0; const t0 = performance.now(), go = () => { const r = document.getElementById('drawPanel').getBoundingClientRect(), v = [window.scrollY, r.top, r.height].map((x) => Math.round(x)).join(); n = v === y ? n + 1 : 0; y = v;"
                             " const up = !there || r.bottom <= innerHeight + 1 || window.scrollY + innerHeight >= document.documentElement.scrollHeight - 1 || performance.now() - t0 > 3000; n > 12 && up ? ok() : requestAnimationFrame(go); }; go(); })", there)

        def press(self, q):
            e = self.pg.locator(q).first
            e.tap() if self.touch else e.click()

        def open(self, q=PEN):
            self.press(q)
            self.up()
            return self.pg.evaluate(WHERE)

        def up(self):
            """Open, and at rest: its canvas the same for a dozen frames."""
            self.pg.wait_for_function("() => { const c = document.querySelector('.fl.is-up > canvas'); if (!c) return false; const s = c.toDataURL(); window.SAME = window.LAST === s ? (window.SAME || 0) + 1 : 0; window.LAST = s; return window.SAME > 3; }", polling=60, timeout=15000)

        def gone(self):
            self.pg.wait_for_function("() => !document.querySelector('.fl')", polling=30, timeout=8000)

        def hand(self):
            """A finger where there is one, by the browser's own events; else a mouse."""
            pg = self.pg
            if not (self.touch and MINE):
                return lambda k, x=0, y=0: {"s": lambda: (pg.mouse.move(x, y), pg.mouse.down()), "m": lambda: pg.mouse.move(x, y), "e": pg.mouse.up}[k]()
            cdp = self.ctx.new_cdp_session(pg)
            return lambda k, x=0, y=0: cdp.send("Input.dispatchTouchEvent", {"type": {"s": "touchStart", "m": "touchMove", "e": "touchEnd"}[k], "touchPoints": [] if k == "e" else [{"x": x, "y": y, "id": 1}]})

        def ink(self):
            return self.pg.evaluate("() => color")

        def told(self):
            """A colour is handed on once a frame: two have been painted since."""
            self.pg.evaluate("() => new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(ok, 0))))")

        def picture(self, w):
            """What is on the screen where the flower is, its heart in the middle: two dots to a px."""
            x, y, R = w["x"], w["y"], w["R"] + 6
            return Image.open(io.BytesIO(self.pg.screenshot(clip={"x": x - R, "y": y - R, "width": 2 * R, "height": 2 * R}))).convert("RGB")

        def end(self):
            self.ctx.close()

    # Its rings, as the file has them: how many, how far out a petal's middle is, how strong its ink.
    RINGS = ((18, .8, .97), (14, .59, .62), (10, .37, .27))
    TURN = -math.pi / 2 - 1.92

    def petals():
        for i, (n, out, s) in enumerate(RINGS):
            for j in range(n):
                yield i, j, (j + (.5 if i % 2 else 0)) / n * 2 * math.pi, out, s

    def spot(w, h, out):
        return w["x"] + math.cos(h + TURN) * w["R"] * out, w["y"] + math.sin(h + TURN) * w["R"] * out

    @part(1)
    def opens():
        for name, path in EDITORS:
            for what, kw in (("a phone", PHONE), ("the smallest phone", {**PHONE, "viewport": {"width": 320, "height": 568}}), ("a small phone", {**PHONE, "viewport": {"width": 375, "height": 667}}),
                             ("a phone on its side", {**PHONE, "viewport": {"width": 844, "height": 390}}), ("a tablet", {**PHONE, "viewport": {"width": 820, "height": 1180}}), ("a desk", DESK)):
                e = Ed(path, bar=what == "a phone", **kw)
                d = e.pg.evaluate("(q) => { const e = document.querySelector(q), r = e.getBoundingClientRect(), i = document.getElementById('customColorInput'); return [r.width, r.height, document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) === e, i.hidden, e.getAttribute('aria-label') === i.getAttribute('aria-label'), e.getAttribute('aria-expanded')]; }", PEN)
                was = e.pg.evaluate("() => [...document.getElementById('drawPanel').children].map((e) => [e.inert, getComputedStyle(e).opacity, e.getBoundingClientRect().height])")
                w = e.open()
                x0, y0, x1, y1 = w["panel"]
                foot = min(y1, w["view"][1] - (34 if what == "a phone" else 0))
                inside = w["x"] - w["R"] >= x0 + 4 and w["y"] - w["R"] >= y0 and w["y"] + w["R"] <= foot and w["more"][2] <= x1 and w["more"][1] >= y0 and w["done"][3] <= foot and w["done"][2] <= x1 and w["stroke"][2] <= w["more"][0] + 12
                under = e.pg.evaluate("() => { const p = document.getElementById('drawPanel'), g = p.querySelector('.drawer-detent-handle'); return { gone: [...p.children].filter((e) => e !== g && !e.classList.contains('fl')).every((e) => e.inert && (getComputedStyle(e).opacity === '0' || !e.getClientRects().length)), one: document.querySelectorAll('.fl').length, said: document.querySelector('.fl-door[aria-expanded=true]') !== null, wide: Math.max(0, document.documentElement.scrollWidth - innerWidth) }; }")
                e.press(".fl-done")
                e.gone()
                e.pg.wait_for_timeout(250)
                now = e.pg.evaluate("() => [...document.getElementById('drawPanel').children].map((e) => [e.inert, getComputedStyle(e).opacity, e.getBoundingClientRect().height])")
                e.end()
                check(f"{name}, {what}: the rainbow's door is a finger wide, and opens a flower that is all in the drawer and on the screen",
                      d[0] >= 44 and d[1] >= 44 and d[2:] == [True, True, True, "false"] and inside and w["R"] >= 74 and under == {"gone": True, "one": 1, "said": True, "wide": 0}, json.dumps([d, {k: [round(v) for v in w[k]] if isinstance(w[k], list) else round(w[k]) for k in w}, under]))
                check(f"{name}, {what}: folded, the drawer is what it was, and nothing is left", now == was, "" if now == was else json.dumps([was, now]))
            # THE RAINBOW PRESSED AS ITS DRAWER OPENS, the page still bringing it up: the flower had the size of what showed of the drawer that moment, and kept it (93px
            # from its heart where there were 116, on the owner's phone). Found by a runner too busy to have begun the page's move in the dozen still frames asked for.
            R = []
            for early in (True, False):
                e = Ed(path, drawer=not early)
                if early:
                    e.pg.evaluate("(q) => { document.getElementById('penToolBtn').click(); document.querySelector(q).click(); }", PEN)
                    e.still()
                    e.up()
                    R.append(e.pg.evaluate(WHERE))
                else:
                    R.append(e.open())
                    was = e.pg.evaluate("() => scrollY")
                    if MINE:
                        e.pg.mouse.move(200, 200)
                        e.pg.mouse.wheel(0, -140)
                    else:      # (another engine's phone has no wheel, and no finger that can be asked for: what one says as it moves, and the page moved)
                        e.pg.evaluate("() => { document.body.dispatchEvent(new Event('touchmove', { bubbles: true })); window.scrollBy(0, -140); }")
                    e.pg.wait_for_function("(y) => scrollY < y - 100", arg=was)
                    e.still()
                    moved = [round(e.pg.evaluate(WHERE)["R"] - R[1]["R"], 1), round(e.pg.evaluate("() => scrollY") - was)]
                e.end()
            check(f"{name}: the page moved by a hand afterwards, the flower stays the size it is, and goes with its drawer", moved[0] == 0 and moved[1] < -100, json.dumps(moved))
            check(f"{name}: the rainbow pressed while its drawer is still on its way up the page opens as large a flower as one pressed at rest, and as well placed",
                  all(abs(R[0][k] - R[1][k]) < 1.5 for k in ("x", "y", "R")), json.dumps([{k: round(r[k], 1) for k in ("x", "y", "R")} for r in R]))

    @part(2)
    def even():
        for name, path in EDITORS:
            for th in ("light", "dark"):
                e = Ed(path, **{**PHONE, "color_scheme": th, "device_scale_factor": 3})
                w = e.open()
                im = e.picture(w)
                inks = [rgb(e.pg.evaluate("([h, s]) => SkriblFlower.colour(h, s, 0)", [h, s])) for _, _, h, _, s in petals()]
                e.end()
                seen = {}
                for n, c in im.getcolors(1 << 24):
                    k = min(range(len(inks)), key=lambda q: far(inks[q], c))
                    if far(inks[k], c) <= 3:
                        seen[k] = seen.get(k, 0) + n
                rings, at = [], 0
                for n, _, _ in RINGS:
                    rings.append([seen.get(at + k, 0) for k in range(n)])
                    at += n
                off = [round(max(abs(v - sum(r) / len(r)) for v in r) / (sum(r) / len(r) or 1), 3) for r in rings]
                mean = [round(sum(r) / len(r)) for r in rings]
                check(f"{name}, {th}: every petal of a ring shows as much as the next, within a tenth, and a ring further in a little less", max(off) <= .1 and mean[0] >= mean[1] >= mean[2] > 0, json.dumps([off, mean]))

    @part(3)
    def gives():
        for name, path in EDITORS:
            e = Ed(path)
            w, hand = e.open(), e.hand()
            for how, turn in (("as it opens", None), ("taken darker", .5), ("taken lighter", -.4)):
                if turn is not None:
                    A = w["R"] + 32
                    hand("s", w["x"] + math.cos(0) * A, w["y"])
                    for k in range(1, 9):
                        hand("m", w["x"] + math.cos(turn * k / 8) * A, w["y"] + math.sin(turn * k / 8) * A)
                    hand("e")
                    e.up()
                worst, n = 0, 0
                im = e.picture(w)
                for i, j, h, out, s in petals():
                    if j % 3 == i:      # (a third of each ring: every one of them is the same line of code)
                        x, y = spot(w, h, out)
                        shows = im.getpixel((round((x - w["x"] + w["R"] + 6) * 2), round((y - w["y"] + w["R"] + 6) * 2)))
                        hand("s", x, y)
                        hand("e")
                        e.told()
                        worst, n = max(worst, far(shows, rgb(e.ink()))), n + 1
                check(f"{name}, {how}: each petal pressed gives the colour it is painted in", n == 14 and worst <= 3, f"{n} pressed, {worst} of 255 off at the most")
            e.end()

    @part(4)
    def slides():
        for name, path in EDITORS:
            e = Ed(path)
            w, hand = e.open(), e.hand()
            e.pg.evaluate("() => { window.HEARD = []; const i = document.getElementById('customColorInput'); ['input', 'change'].forEach((k) => i.addEventListener(k, () => HEARD.push([k, i.value, Math.round(performance.now())]))); }")
            pen = e.pg.evaluate("() => document.getElementById('penSwoosh').toDataURL()")
            a, z = (6 / 18) * 2 * math.pi, (7 / 18) * 2 * math.pi
            met = []
            hand("s", *spot(w, a, .8))
            for k in range(1, 13):
                hand("m", *spot(w, a + (z - a) * k / 12, .8))
                e.pg.wait_for_timeout(40)
                met.append(e.ink())
            for k in range(1, 40):
                hand("m", *spot(w, z + k * .1, .8 - .4 * math.sin(k / 39 * math.pi)))
                e.pg.wait_for_timeout(16)
            fx, fy = spot(w, z + 3.9, .8)
            above = lambda im: im.getpixel((round((fx - w["x"] + w["R"] + 6) * 2), round((fy - 46 - w["y"] + w["R"] + 6) * 2)))      # noqa: E731 -- where the drop's middle is
            held = above(e.picture(w))
            hand("e")
            e.pg.wait_for_timeout(200)
            last, heard = e.ink(), e.pg.evaluate("() => HEARD")
            hues = [e.pg.evaluate("(h) => SkriblFlower.read(h).h", c) for c in met]
            check(f"{name}: slid from one petal to the next, the ink goes through what is between, a step at a time", len(set(met)) >= 9 and all(p <= q + .002 for p, q in zip(hues, hues[1:])) and a - .02 <= hues[0] and hues[-1] <= z + .02, json.dumps([len(set(met)), [round(h, 3) for h in hues[::4]]]))
            after = above(e.picture(w))
            check(f"{name}: over a finger a drop of it stands, and goes as it lifts", not (e.touch and MINE) or far(held, rgb(last)) <= 3 < 20 < far(after, rgb(last)), json.dumps([held, last, after]))
            check(f"{name}: nothing is said to be chosen while it slides, however far", [h[0] for h in heard].count("change") == 0 and 20 <= len(heard) <= 80 and e.pg.evaluate("() => document.getElementById('recentRow').hidden"), str(len(heard)))
            check(f"{name}: the pen in the bar has it", e.pg.evaluate("() => document.getElementById('penSwoosh').toDataURL()") != pen)
            e.press(".fl-done")
            e.gone()
            got = e.pg.evaluate("() => ({ heard: HEARD.filter((h) => h[0] === 'change').map((h) => h[1]), recent: [...document.querySelectorAll('#recentColors > *')].map((e) => { const m = getComputedStyle(e).backgroundColor.match(/\\d+/g); return '#' + m.slice(0, 3).map((v) => (+v).toString(16).padStart(2, '0')).join(''); }), rain: [document.getElementById('customColorBtn').className.includes('active'), document.getElementById('customColorBtn').style.getPropertyValue('--custom-color')], tool: typeof tool === 'string' ? tool : null })")
            check(f"{name}: folded, Recent has the one it was left with, once, and the rainbow wears it", got["heard"] == [last] and got["recent"] == [last] and got["rain"] == [True, last], json.dumps([last, got]))
            r = e.pg.evaluate("() => { const c = document.querySelector('#canvas, #pad').getBoundingClientRect(); return [c.left, Math.max(c.top, 90), c.width, c.bottom - Math.max(c.top, 90)]; }")
            e.pg.mouse.move(r[0] + r[2] * .3, r[1] + r[3] * .3)
            e.pg.mouse.down()
            for k in range(12):
                e.pg.mouse.move(r[0] + r[2] * (.3 + .03 * k), r[1] + r[3] * .35)
            e.pg.mouse.up()
            e.pg.wait_for_timeout(200)
            drawn = e.pg.evaluate("() => { const s = typeof undoStroke === 'function' ? frame().strokes : strokes; return s[s.length - 1].color; }")
            check(f"{name}: and the next line is drawn in it", drawn.lower() == last, f"{drawn}, {last}")
            e.end()

    @part(5)
    def light_and_dark():
        for name, path in EDITORS:
            for th in ("light", "dark"):
                e = Ed(path, js="", **{**PHONE, "color_scheme": th})
                e.pg.evaluate("() => { const d = document.querySelector('#colorGroup .color-dot[data-color=\"#141414\"]'); d.click(); }")
                w, hand = e.open(), e.hand()
                A = w["R"] + 32
                a, z = -math.asin((w["R"] - 6) / A), math.asin((w["R"] - 11) / A)

                def look(ring=22, k=None):      # (the ring round its knob, a little wider while it is held; and where it is: a slider says it to the nearest hundredth only)
                    im = e.picture(w)
                    px = [im.getpixel((round((spot(w, h, out)[0] - w["x"] + w["R"] + 6) * 2), round((spot(w, h, out)[1] - w["y"] + w["R"] + 6) * 2))) for i, j, h, out, s in petals() if i == 0]
                    k = e.pg.evaluate("() => (100 - 2 * document.querySelectorAll('.fl-way')[2].value) / 100") if k is None else k
                    ang = a + (z - a) * (1 - k) / 2
                    x, y = w["x"] + math.cos(ang) * A, w["y"] + math.sin(ang) * A
                    knob = Image.open(io.BytesIO(e.pg.screenshot(clip={"x": x - 16, "y": y - 16, "width": 32, "height": 32}))).convert("RGB")
                    whole = sum(1 for i in range(24) if min(knob.getpixel((round(32 + math.cos(i / 24 * 6.283) * ring), round(32 + math.sin(i / 24 * 6.283) * ring)))) > 235)
                    return px, whole
                first, ring0 = look(k=e.pg.evaluate("() => SkriblFlower.read(color).tone"))
                check(f"{name}, {th}: a black pen's flower opens in its own light, the knob down at its dark end", min(max(p) - min(p) for p in first) >= 90 and ring0 >= 22 and e.ink() == "#141414", json.dumps([min(max(p) - min(p) for p in first), ring0, e.ink()]))
                hand("s", *spot(w, 0, .8))
                hand("e")
                hand("s", w["x"] + A, w["y"])
                got = {}
                for end, to in (("black", z + .1), ("white", a - .1)):
                    for k in range(1, 15):
                        t = (to if end == "black" else z + (to - z) * k / 14) if end == "white" else to * k / 14
                        hand("m", w["x"] + math.cos(t) * A, w["y"] + math.sin(t) * A)
                    e.pg.wait_for_timeout(500)
                    px, ring = look(27)
                    hues = len({max(range(3), key=lambda c: p[c]) * 4 + min(range(3), key=lambda c: p[c]) for p in px})
                    got[end] = [e.ink(), ring, hues, [max(max(p) for p in px), min(min(p) for p in px)]]
                hand("e")
                e.end()
                check(f"{name}, {th}: the stroke goes to black and to white, its knob whole at both; and every hue is still told apart there", got["black"][0] in ("#000000", "#010000", "#000001") and got["white"][0] == "#ffffff" and min(got["black"][1], got["white"][1]) >= 16 and min(got["black"][2], got["white"][2]) >= 5 and got["black"][3][0] >= 60, json.dumps(got))

    @part(6)
    def every_colour():
        e = Ed("/skribl-pad")
        worst = e.pg.evaluate("""() => { const out = [0, '', 0, 0], two = (v) => v.toString(16).padStart(2, '0');
          for (let r = 0; r < 256; r += 15) for (let g = 0; g < 256; g += 15) for (let b = 0; b < 256; b += 15) { const h = '#' + two(r) + two(g) + two(b), s = SkriblFlower.read(h), q = SkriblFlower.colour(s.h, s.s, s.tone), d = Math.max(...[1, 3, 5].map((i) => Math.abs(parseInt(h.slice(i, i + 2), 16) - parseInt(q.slice(i, i + 2), 16)))); out[2]++; if (d > 2) out[3]++; if (d > out[0]) { out[0] = d; out[1] = h + ' ' + q; } } return out; }""")
        e.end()
        check("every colour a screen has can be stood on: read off where it stands, it is itself, to two parts in 255 (a few light yellows to eight)", worst[0] <= 8 and worst[3] <= 20 and worst[2] == 18 ** 3, json.dumps(worst))

    @part(7)
    def both():
        for name, path in EDITORS:
            for what, kw in (("a phone", PHONE), ("a desk", DESK)):
                e = Ed(path, **kw)
                w = e.open()
                m = e.pg.evaluate("() => { const i = document.querySelector('.fl-more input'), r = i.getBoundingClientRect(); return [i.type, r.width, r.height, document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) === i, i.value === color, i.getAttribute('aria-label'), document.querySelector('.fl-more').innerText.trim()]; }")
                check(f"{name}, {what}: More is a colour input of the device's own, under the hand, on the ink in hand", m[0] == "color" and min(m[1:3]) >= 44 and m[3:5] == [True, True] and "own colors" in m[5] and m[6] == "More", json.dumps(m))
                e.pg.evaluate("() => { const i = document.querySelector('.fl-more input'); i.value = '#2f7d32'; i.dispatchEvent(new Event('input', { bubbles: true })); i.dispatchEvent(new Event('change', { bubbles: true })); }")
                e.up()
                heart = e.picture(w)
                c = heart.getpixel((heart.width // 2, heart.height // 2))
                got = e.pg.evaluate("() => [color, document.querySelectorAll('.fl-way')[0].getAttribute('aria-valuetext'), getComputedStyle(document.querySelector('.fl-more .color-custom')).getPropertyValue('--custom-color').trim()]")
                e.press(".fl-done")
                e.gone()
                rec = e.pg.evaluate("() => document.querySelectorAll('#recentColors > *').length")
                e.end()
                check(f"{name}, {what}: what is picked there is the ink, and the flower goes to it", got[0] == "#2f7d32" and "green" in got[1] and got[2] == "#2f7d32" and far(c, rgb("#2f7d32")) <= 2 and rec == 1, json.dumps([got, c, rec]))

    @part(8)
    def folds():
        for name, path in EDITORS:
            e = Ed(path)
            left = "() => [document.querySelectorAll('.fl').length, document.getElementById('drawPanel').classList.contains('fl-on'), [...document.getElementById('drawPanel').children].some((e) => e.inert), document.getElementById('drawPanel').style.minHeight, SkriblFlower.up(), document.querySelectorAll('.fl-door[aria-expanded=true]').length]"
            clean = [0, False, False, "", False, 0]
            got = {}
            w = e.open()
            e.press(".fl-done")
            e.gone()
            got["Done"] = e.pg.evaluate(left)
            w = e.open()
            (e.pg.touchscreen.tap if e.touch else e.pg.mouse.click)(w["x"], w["y"])
            e.gone()
            got["its heart"] = e.pg.evaluate(left)
            e.open()
            e.pg.evaluate("() => document.getElementById('penToolBtn').click()")
            e.pg.wait_for_function("() => document.getElementById('drawPanel').hidden", polling=30)
            e.pg.wait_for_timeout(60)
            got["its drawer"] = e.pg.evaluate(left)
            e.drawer()
            # (Its controls come with a fade of a fifth of a second, as long as the dozen frames it is looked at for before this: waited for by name.)
            got["the drawer after"] = waits.until(e.pg, "() => [...document.getElementById('drawPanel').children].every((e) => !e.getClientRects().length || getComputedStyle(e).opacity === '1')", "every control of the drawer's to be there", 4000)
            e.open()
            r = e.pg.evaluate("() => { const c = document.querySelector('#canvas, #pad').getBoundingClientRect(); return [c.left, Math.max(c.top, 90), c.width, c.bottom - Math.max(c.top, 90)]; }")
            e.pg.mouse.move(r[0] + 60, r[1] + 60)
            e.pg.mouse.down()
            for k in range(10):
                e.pg.mouse.move(r[0] + 60 + 12 * k, r[1] + 70)
            e.pg.mouse.up()
            e.pg.wait_for_timeout(500)
            stays = e.pg.evaluate("() => [document.querySelectorAll('.fl').length, getComputedStyle(document.querySelector('.fl')).opacity, (typeof undoStroke === 'function' ? frame() : { strokeGroups }).strokeGroups.length]")
            # An ink changed by something else: as the lens does it, by the editor's own way.
            other = e.pg.evaluate("() => { const b = document.querySelector('#colorGroup .color-dot[data-color=\"#16a34a\"], .color-group .color-dot[data-color]:nth-child(6)'); b.click(); return color; }")
            e.pg.wait_for_timeout(1300)
            follows = e.pg.evaluate("() => [document.querySelector('.fl-more input').value, document.querySelectorAll('.fl-way')[0].getAttribute('aria-valuetext')]")
            e.end()
            check(f"{name}: Done, its heart and its drawer's closing each fold it, and leave nothing", got["Done"] == got["its heart"] == got["its drawer"] == clean and got["the drawer after"] is True, json.dumps(got))
            check(f"{name}: a line drawn while it is up leaves it up, for the next colour", stays == [1, "1", 1], json.dumps(stays))
            check(f"{name}: and an ink changed by something else while it is up is the ink it is on", follows[0] == other != "#7c5cff", json.dumps([other, follows]))

            # On a desk, opened with the mouse: the keys are nowhere, and Escape still folds it, and only it; but not from under a sheet.
            e = Ed(path, **DESK)
            pg = e.pg
            e.open()
            nowhere = pg.evaluate("() => document.activeElement === document.body")
            pg.evaluate("() => document.querySelector('#menuBtn, #moreBtn').click()")
            pg.wait_for_function("() => { const m = document.querySelector('#menuSheet, #moreMenu'); return m.getClientRects().length && m.contains(document.activeElement); }", polling=30, timeout=8000)
            pg.wait_for_timeout(400)
            pg.keyboard.press("Escape")
            pg.wait_for_function("() => !document.querySelector('#menuSheet, #moreMenu').getClientRects().length", polling=30, timeout=8000)
            pg.wait_for_timeout(500)
            under = pg.evaluate("() => SkriblFlower.up()")
            pg.evaluate("() => { const a = document.activeElement; if (a) a.blur(); }")
            pg.keyboard.press("Escape")
            e.gone()
            pg.wait_for_timeout(250)
            after = pg.evaluate(left) + [pg.evaluate("() => document.getElementById('drawPanel').hidden")]
            e.end()
            check(f"{name}, a desk: opened with the mouse, Escape is the sheet's over it first, then folds it, and its drawer stays", nowhere and under and after == clean + [False], json.dumps([nowhere, under, after]))

    # (Safari's Tab goes only to what is written in, unless it has been told otherwise; Option and Tab is its way to everything.)
    TAB = "Tab" if MINE else "Alt+Tab"

    @part(9)
    def keys():
        for name, path in EDITORS:
            e = Ed(path, **DESK)
            pg = e.pg
            pg.locator(PEN).focus()
            pg.keyboard.press("Enter")
            e.up()
            now = "() => { const a = document.activeElement; return [a.className, a.getAttribute('aria-label'), a.getAttribute('aria-valuetext'), color]; }"
            seen = [pg.evaluate(now)]
            for key, n in (("ArrowRight", 60), (TAB, 1), ("ArrowLeft", 60), (TAB, 1), ("ArrowRight", 25)):
                for _ in range(n):
                    pg.keyboard.press(key)
                pg.wait_for_timeout(120)
                seen.append(pg.evaluate(now))
            ring = pg.evaluate("() => getComputedStyle(document.activeElement).outlineStyle + ' ' + getComputedStyle(document.activeElement).opacity")
            pg.keyboard.press(TAB)
            more = pg.evaluate("() => document.activeElement === document.querySelector('.fl-more input')")
            if more or MINE:      # (on a computer Safari gives the keys to no colour input, this one or any other: there Done is next)
                pg.keyboard.press(TAB)
            done = pg.evaluate("() => document.activeElement.className")
            pg.keyboard.press("Escape")
            e.gone()
            pg.wait_for_timeout(200)
            after = pg.evaluate("() => [document.activeElement.className, document.getElementById('drawPanel').hidden]")
            pg.keyboard.press("Enter")
            e.up()
            pg.locator(".fl-done").focus()
            pg.keyboard.press("Enter")
            e.gone()
            pg.wait_for_timeout(200)
            again = pg.evaluate("() => document.activeElement.className")
            e.end()
            check(f"{name}: opened by the keys it has them; each of the three ways is a slider, said in words, and changes the ink", [s[1] for s in seen] == ["Color, all the way round"] * 2 + ["How strong"] * 2 + ["Light to dark"] * 2 and seen[0][2] == "purple" and "red" in seen[1][2] or "magenta" in seen[1][2] or "pink" in seen[1][2], json.dumps(seen))
            check(f"{name}: all of it changes the ink as it goes, and the one the keys are on is ringed", len({s[3] for s in seen}) >= 4 and seen[3][2].startswith("pale") and seen[5][2].startswith("dark") and ring == "solid 1", json.dumps([[s[2:] for s in seen], ring]))
            check(f"{name}: More and Done are next, and Escape or Done folds it and gives the keys back to the rainbow, its drawer still open", (more or not MINE) and done == "fl-done" and after == ["fl-door", False] and again == "fl-door", json.dumps([more, done, after, again]))

    @part(10)
    def the_papers():
        for name, path in EDITORS:
            e = Ed(path)
            pg = e.pg
            pg.evaluate("() => document.querySelector('#paintTargetSeg button[data-target=background]').click()")
            was, ink = pg.evaluate("() => bgColor"), e.ink()
            w = e.open(PAPER)
            on, hand = pg.evaluate("() => document.querySelector('.fl-more input').value"), e.hand()
            hand("s", *spot(w, 0, .37))
            hand("e")
            e.pg.wait_for_timeout(200)
            got = pg.evaluate("() => [bgColor, color, document.getElementById('customBgBtn').className.includes('active')]")
            shows = rgb(pg.evaluate("() => { const e = document.querySelector('.canvas-wrap, #canvasWrap') || document.getElementById('canvas').parentNode, m = getComputedStyle(e).backgroundColor.match(/\\d+/g) || [0, 0, 0]; return '#' + m.slice(0, 3).map((v) => (+v).toString(16).padStart(2, '0')).join(''); }")) if path != "/flip" else rgb(got[0])
            e.press(".fl-done")
            e.gone()
            e.end()
            check(f"{name}: the paper's own rainbow opens it on the paper's colour, and the paper is what is picked; the pen keeps its ink", on == was and got[0] != was and got[1] == ink and got[2] and far(shows, rgb(got[0])) <= 1, json.dumps([was, on, got]))

    @part(11)
    def no_motion():
        for name, path in EDITORS:
            e = Ed(path, **{**PHONE, "reduced_motion": "reduce"})
            # Where its paint reaches, at every frame from the press: whole from the first, however long this machine takes over one.
            reach = e.pg.evaluate("""(q) => new Promise((ok) => { const s = document.createElement('canvas'), g = s.getContext('2d', { willReadFrequently: true }), out = [], t0 = performance.now(); s.width = 94; s.height = 56; document.querySelector(q).click();
              requestAnimationFrame(function go() { const c = document.querySelector('.fl > canvas'); g.clearRect(0, 0, 94, 56); if (c && c.width) g.drawImage(c, 0, 0, 94, 56);
                const d = g.getImageData(0, 0, 94, 56).data; let a = 99, b = 99, x = -1, y = -1; for (let i = 0; i < 94 * 56; i++) if (d[4 * i + 3] > 12) { const u = i % 94, v = (i / 94) | 0; a = Math.min(a, u); b = Math.min(b, v); x = Math.max(x, u); y = Math.max(y, v); }
                if (x >= 0) out.push([a, b, x, y]); performance.now() - t0 < 1200 ? requestAnimationFrame(go) : ok(out); }); })""", PEN)
            spread = max(max(r[k] for r in reach) - min(r[k] for r in reach) for k in range(4)) if reach else 99
            e.press(".fl-done")
            e.gone()
            e.end()
            check(f"{name}, no motion wanted: it is there, whole, from the first of it, and it is gone", len(reach) >= 3 and spread <= 3, json.dumps([len(reach), spread, reach[:1], reach[-1:]]))

    @part(12)
    def lost():
        for name, path in EDITORS:
            for what, url in (("its file", "**/lib/flower.js*"), ("its look", "**/flower.css*")):
                e = Ed(path, lost=url)
                e.pg.wait_for_timeout(1500)
                got = e.pg.evaluate("() => { const i = document.getElementById('customColorInput'), r = i.getBoundingClientRect(); return [document.querySelectorAll('.fl-door').length, i.hidden, document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) === i]; }")
                e.end()
                check(f"{name}, {what} lost on a weak signal: the rainbow is the device's own colours, as it was", got == [0, False, True], json.dumps(got))
            e = Ed(path, js="(() => { let v; Object.defineProperty(window, '__skriblBoot', { configurable: true, get: () => v, set: (x) => { v = x; window.UP = window.UP || performance.now(); } }); })();")
            at = e.pg.evaluate("() => [Math.round(UP), ...['lib/flower', 'flower.css'].map((n) => Math.round(performance.getEntriesByType('resource').filter((e) => e.name.includes(n))[0].startTime))]")
            e.end()
            check(f"{name}: neither is asked for before the editor can be drawn on", min(at[1:]) > at[0], json.dumps(at))

    @part(13)
    def the_words():
        for name, path, kw in [(n, p, k) for n, p in EDITORS for k in (PHONE, DESK)]:
            e, name = Ed(path, **kw), name + (", a phone" if kw is PHONE else ", a desk")
            pg = e.pg
            pg.evaluate("() => [...document.querySelectorAll('.sides button, .sides a, [role=tab], .side-pill button')].concat([...document.querySelectorAll('button')]).filter((b) => b.textContent.trim() === 'Bloob')[0].click()")
            INK = "#sideTabs .sd-tab[data-drawer=blink]" if kw is DESK else "#blInkBtn"      # (on a desk its tab is down the side)
            pg.locator(INK).wait_for(state="visible", timeout=15000)
            pg.wait_for_timeout(700)
            e.press(INK)
            pg.wait_for_function("() => { const e = document.querySelector('#blInk .fl-door'); return e && e.getClientRects().length; }", polling=50, timeout=8000)
            pg.wait_for_timeout(500)
            was = pg.evaluate("() => document.getElementById('blInkPick').value")
            w, hand = e.open("#blInk .fl-door"), e.hand()
            on = pg.evaluate("() => document.querySelector('.fl-more input').value")
            hand("s", *spot(w, 0, .8))
            hand("e")
            pg.wait_for_timeout(300)
            got = pg.evaluate("() => [document.getElementById('blInkPick').value, SkriblFlower.colour(0, .97, 0)]")
            inside = w["y"] - w["R"] >= w["panel"][1] and w["y"] + w["R"] <= min(w["panel"][3], w["view"][1])
            low = pg.evaluate("() => document.getElementById('blInk').style.minHeight")
            pg.wait_for_timeout(700)
            pg.evaluate("() => document.getElementById('blUndoBtn').click()")
            pg.wait_for_function("(was) => document.getElementById('blInkPick').value === was", arg=was, polling=30, timeout=5000)
            pg.wait_for_timeout(1200)
            back = pg.evaluate("() => document.querySelector('.fl-more input').value")
            if kw is DESK:      # (Escape puts a drawer away on this side: the flower goes first, and its drawer is there still)
                pg.keyboard.press("Escape")
            else:
                e.press(".fl-done")
            e.gone()
            pg.wait_for_timeout(300)
            left = pg.evaluate("() => [document.getElementById('blInk').style.minHeight, [...document.getElementById('blInk').children].some((e) => e.inert), document.getElementById('blInk').hidden]")
            e.end()
            check(f"{name}, the words' side: their ink's rainbow opens it in their drawer, all of it, on their ink; what is picked is their ink; and folded, the drawer is there still", on == was and got[0] == got[1] != was and inside and left == ["", False, False] and (kw is PHONE or low), json.dumps([was, on, got, inside, low, left]))
            check(f"{name}, the words' side: Undo while it is up gives their ink back, and the flower is on it", back == was, json.dumps([was, back]))
        # Text's own drawer: the outline of Blooby's letters.
        e = Ed("/skribl-pad", **DESK)
        pg = e.pg
        pg.evaluate("() => document.querySelector('#sideTabs [data-drawer=\"text\"]').click()")
        pg.wait_for_function("() => { const e = document.querySelector('#txSheet [data-style=blooby]'); return e && e.getClientRects().length; }", polling=50, timeout=15000)
        pg.evaluate("() => { document.querySelector('#txSheet [data-style=blooby]').click(); }")
        pg.wait_for_timeout(500)
        pg.evaluate("() => { [...document.querySelectorAll('#txSheet .dp-tile')].filter((t) => /Outline/.test(t.textContent))[0].click(); }")
        pg.wait_for_function("() => { const e = document.querySelector('#txSheet .tx-outline .fl-door'); return e && e.getClientRects().length; }", polling=50, timeout=8000)
        pg.wait_for_timeout(500)
        w, hand = e.open("#txSheet .tx-outline .fl-door"), e.hand()
        hand("s", *spot(w, 0, .8))
        hand("e")
        pg.wait_for_timeout(300)
        got = pg.evaluate("() => [document.getElementById('txInk').value, SkriblFlower.colour(0, .97, 0), color]")
        e.press(".fl-done")
        e.gone()
        e.end()
        check("the Pad, Text's drawer: the outline of Blooby's letters has it too, and the pen keeps its ink", got[0] == got[1] != got[2], json.dumps(got))

    @part(14)
    def the_tray():
        LAID = """() => { const t = document.getElementById('paperTray'), r = t.getBoundingClientRect(), f = document.getElementById('paperBtn').getBoundingClientRect(), v = getComputedStyle(t, '::after'), b = document.querySelector('.fl');
          return { tray: [r.left, r.top, r.right, r.bottom].map(Math.round), hidden: t.hidden, v: Math.round(r.left + 1 + parseFloat(v.left) + parseFloat(v.width) / 2 - f.left - f.width / 2), over: Math.round(f.top - r.bottom), view: [innerWidth, innerHeight],
            up: SkriblFlower.up(), flowers: document.querySelectorAll('.fl').length, tall: t.style.minHeight, on: t.classList.contains('fl-on'), inert: [...t.children].some((e) => e.inert), bg: String(bgColor).toLowerCase(),
            wide: Math.max(0, document.documentElement.scrollWidth - innerWidth), lit: [...t.querySelectorAll('[aria-pressed=true]')].map((e) => e.dataset.paper), seen: b ? [...b.children].filter((e) => /fl-(more|done)/.test(e.className)).every((e) => { const q = e.getBoundingClientRect(), m = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2); return !!m && e.contains(m) && q.left >= r.left && q.right <= r.right && q.top >= r.top && q.bottom <= r.bottom; }) : null }; }"""
        def rests(pg):
            """The papers' tray is up, and has come to rest."""
            pg.wait_for_function("() => { const t = document.getElementById('paperTray'), c = getComputedStyle(t), r = t.getBoundingClientRect(), k = [r.left, r.top, r.width, r.height].join(); window.STILL = !t.hidden && c.opacity === '1' && /^(none|0px)/.test(c.translate) && k === window.WAS ? (window.STILL || 0) + 1 : 0; window.WAS = k; return window.STILL > 6; }", polling=40, timeout=10000)
        SIZES = (("a phone", PHONE), ("the smallest phone", dict(PHONE, viewport={"width": 320, "height": 568})), ("a phone on its side", dict(PHONE, viewport={"width": 844, "height": 390})),
                 ("a tablet", dict(PHONE, viewport={"width": 820, "height": 1180})), ("a small window", dict(viewport={"width": 700, "height": 620})), ("a desk", DESK))
        for name, path in EDITORS:
            for what, kw in SIZES:
                e = Ed(path, drawer=False, **kw)
                pg = e.pg
                e.press("#paperBtn")
                rests(pg)
                papers = pg.evaluate(LAID)
                w = e.open(".paper-any .fl-door")
                pg.wait_for_timeout(150)
                there = pg.evaluate(LAID)
                # How much of the paper it leaves to be seen, as it turns.
                bare = pg.evaluate("() => { const t = document.getElementById('paperTray').getBoundingClientRect(), c = document.querySelector('#canvas, #pad').getBoundingClientRect(); return 1 - Math.max(0, Math.min(t.right, c.right) - Math.max(t.left, c.left)) * Math.max(0, Math.min(t.bottom, c.bottom) - Math.max(t.top, c.top)) / (c.width * c.height); }")
                hand = e.hand()
                hand("s", *spot(w, 0, .37))
                e.told()
                turned = pg.evaluate("() => String(bgColor).toLowerCase()")
                hand("m", *spot(w, 1.2, .8))
                hand("e")
                e.told()
                kept = pg.evaluate("() => String(bgColor).toLowerCase()")
                e.press(".fl-done")
                pg.wait_for_function("() => document.getElementById('paperTray').matches('[hidden], .is-away') && !document.querySelector('.fl')", polling=30, timeout=5000)      # (in Safari it is out of sight, and hidden at the next press)
                pg.wait_for_timeout(350)
                away = pg.evaluate(LAID)
                e.press("#paperBtn")
                rests(pg)
                again = pg.evaluate(LAID)
                ok = (there["seen"] and there["up"] and abs(there["v"]) <= 1 and there["over"] == papers["over"] and there["tray"][0] >= 6 and there["tray"][1] >= 0 and there["tray"][2] <= there["view"][0] - 6 and there["wide"] == 0 and bare >= .3
                      and turned != papers["bg"] and kept not in (turned, papers["bg"]) and away["bg"] == kept and away["flowers"] == 0 and away["tall"] == "" and not away["on"] and not away["inert"]
                      and [round((x - y) / 2) for x, y in zip(again["tray"], papers["tray"])] == [0] * 4 and again["lit"] == [] and abs(again["v"]) <= 1)
                e.end()
                check(f"{name}, {what}: the papers' tray grows to it over the bar, its V at the fan, all of it on the screen; the paper turns as it is slid over; a third of it and more is seen beside it; Done puts it away, and the papers are as they were", ok, f"{bare:.0%} of the paper seen beside it" if ok else json.dumps([round(bare, 2), papers, there, turned, kept, away, again]))
            # Escape, and Done with nothing picked: the papers again, as they were. Then a line begun with it up.
            e = Ed(path, drawer=False, **DESK)
            pg = e.pg
            e.press("#paperBtn")
            rests(pg)
            papers = pg.evaluate(LAID)
            back = []
            for how in ("Escape", "Done", "the fan"):
                e.open(".paper-any .fl-door")
                on = pg.evaluate("() => document.querySelector('.fl-more input').value")
                if how == "the fan":      # (pressed again it puts its tray away, whatever is in it; and pressed once more, the papers)
                    e.press("#paperBtn")
                    pg.wait_for_function("() => document.getElementById('paperTray').matches('[hidden], .is-away')", polling=30, timeout=5000)
                    pg.wait_for_timeout(700)
                    e.press("#paperBtn")
                    rests(pg)
                else:
                    pg.keyboard.press("Escape") if how == "Escape" else e.press(".fl-done")
                e.gone()
                rests(pg)
                now = pg.evaluate(LAID)
                back.append([on == papers["bg"], now["bg"] == papers["bg"], not now["hidden"], [round((x - y) / 2) for x, y in zip(now["tray"], papers["tray"])] == [0] * 4, now["lit"] == papers["lit"], abs(now["v"]) <= 1, now["tall"] == "", not now["inert"]])
            w = e.open(".paper-any .fl-door")
            hand = e.hand()
            hand("s", *spot(w, 0, .37))
            hand("e")
            e.told()
            got = pg.evaluate("() => String(bgColor).toLowerCase()")
            r = pg.evaluate("() => { const c = document.querySelector('#canvas, #pad').getBoundingClientRect(); return [c.left, Math.max(c.top, 90)]; }")
            hand("s", r[0] + 60, r[1] + 60)
            for k in range(8):
                hand("m", r[0] + 60 + 12 * k, r[1] + 70)
            hand("e")
            pg.wait_for_timeout(600)
            line = pg.evaluate("() => [(typeof undoStroke === 'function' ? frame() : { strokeGroups }).strokeGroups.length, document.getElementById('paperTray').hidden, document.querySelectorAll('.fl').length, String(bgColor).toLowerCase()]")
            e.end()
            check(f"{name}: Escape, Done with nothing picked, or the fan pressed twice, gives the papers back as they were; and a line begun with it up is a line, on the paper it was left on, and puts it away",
                  all(all(q) for q in back) and line == [1, True, 0, got] and got != papers["bg"], json.dumps([back, line, got]))
            # By the keys, in Apple's browsers as in the others (there the tray is put out of sight, and not away: lib/paperpick.js): the paper is what was picked, and the
            # keys are the fan's again. And More: a device's own picker says "set" at every touch, and goes when what it belongs to does.
            keys, own = {}, []
            for who in ("Google Inc.", "Apple Computer, Inc."):
                e = Ed(path, drawer=False, js="Object.defineProperty(Navigator.prototype, 'vendor', { get: () => '%s' });" % who, **DESK)
                pg = e.pg
                pg.locator("#paperBtn").focus()
                pg.keyboard.press("Enter")
                rests(pg)
                pg.locator(".paper-any .fl-door").focus()
                pg.keyboard.press("Enter")
                e.up()
                for _ in range(40):      # (how strong, from the paper's own hue)
                    pg.locator(".fl-way").nth(1).press("ArrowRight")
                e.told()
                got = pg.evaluate("() => String(bgColor).toLowerCase()")
                pg.locator(".fl-done").focus()
                pg.keyboard.press("Enter")
                pg.wait_for_function("() => document.getElementById('paperTray').matches('[hidden], .is-away')", polling=20, timeout=5000)
                on = "() => document.activeElement.id || document.activeElement.className || document.activeElement.tagName"
                now = pg.evaluate(on)
                e.gone()
                pg.wait_for_timeout(400)
                then = pg.evaluate(on)
                pg.keyboard.press("Enter")
                rests(pg)
                keys[who] = [got != "#f6f2ea", pg.evaluate("() => String(bgColor).toLowerCase()") == got, now, then, pg.evaluate("() => !document.getElementById('paperTray').matches('[hidden], .is-away')")]
                if who.startswith("Apple"):
                    e.open(".paper-any .fl-door")
                    for c in ("#ffd9e8", "#d9ffe8"):
                        pg.evaluate("(c) => { const i = document.querySelector('.fl-more input'); i.value = c; ['input', 'change'].forEach((k) => i.dispatchEvent(new Event(k, { bubbles: true }))); }", c)
                        e.told()
                        pg.wait_for_timeout(300)
                        own.append(pg.evaluate("(c) => String(bgColor).toLowerCase() === c && !!document.querySelector('.fl-more input').getClientRects().length && !document.getElementById('paperTray').matches('[hidden], .is-away')", c))
                e.end()
            check(f"{name}: by the keys the paper is what was picked, and they are the fan's again, at once, in Apple's browsers too; and More, set at every touch, is on the paper each time, and stays what its picker belongs to",
                  all(v == [True, True, "paperBtn", "paperBtn", True] for v in keys.values()) and own == [True, True], json.dumps([keys, own]))
            # It grows: read by the frame's own clock, its edges go one way, and none goes further in a frame than an even growing does twice over.
            e = Ed(path, drawer=False)
            pg = e.pg
            e.press("#paperBtn")
            rests(pg)
            way = pg.evaluate("""() => new Promise((ok) => { const t = document.getElementById('paperTray'), f = document.getElementById('paperBtn').getBoundingClientRect(), out = [], b4 = t.getBoundingClientRect(); let t0 = 0; out.push([-1, b4.left, b4.top, 0, true]); document.querySelector('.paper-any .fl-door').click();
              requestAnimationFrame(function go(now) { t0 = t0 || now; const r = t.getBoundingClientRect(), v = getComputedStyle(t, '::after'); out.push([now - t0, r.left, r.top, r.left + 1 + parseFloat(v.left) + parseFloat(v.width) / 2 - f.left - f.width / 2, (() => { const b = document.querySelector('.fl'), q = b && b.getBoundingClientRect(); return !b || q.left >= r.left - 1 && q.right <= r.right + 1 && q.top >= r.top - 1 && q.bottom <= r.bottom + 1 && /clip|hidden/.test(getComputedStyle(b).overflowX); })()]); now - t0 < 600 ? requestAnimationFrame(go) : ok(out); }); })""")
            e.end()
            first, last, way = way[0], way[-1], way[1:]      # (from where it stood before the press: the first frame seen may come late)
            between = [sum(1 for q in way if min(first[k], last[k]) + 4 < q[k] < max(first[k], last[k]) - 4) for k in (1, 2)]
            need = 2 if way[-1][0] / len(way) < 34 else 1      # (a glide of a quarter of a second: a machine with ten frames in one of them shows two or three)
            steps = [max(abs(q[k] - p_[k]) / max(1, abs(last[k] - first[k])) / max(1, (q[0] - p_[0]) / 16.7) for k in (1, 2)) for p_, q in zip(way, way[1:])]
            check(f"{name}: it grows to it, and never hops, its V at the fan all the way, and nothing of the flower is seen past it", all(q[4] for q in way) and last[1] < first[1] - 20 and last[2] < first[2] - 60 and max(steps) < .3 and min(between) >= need and max(abs(q[3]) for q in way) <= 1.5 and all(q[1] <= p_[1] + 1 for p_, q in zip(way, way[1:])),
                  json.dumps({"from": first, "to": last, "the furthest in a frame": round(max(steps), 2), "needed": need, "seen on its way": between, "its V off by": round(max(abs(q[3]) for q in way), 1), "frames": len(way)}))

            # And back: once, and to where it was.
            e = Ed(path, drawer=False)
            pg = e.pg
            e.press("#paperBtn")
            rests(pg)
            e.open(".paper-any .fl-door")
            way = pg.evaluate("""() => new Promise((ok) => { const t = document.getElementById('paperTray'), out = []; let t0 = 0; document.querySelector('.fl-done').click();
              requestAnimationFrame(function go(now) { t0 = t0 || now; const r = t.getBoundingClientRect(); out.push([now - t0, r.left, r.top, r.height]); now - t0 < 900 ? requestAnimationFrame(go) : ok(out); }); })""")
            e.end()
            moved = [i for i in range(1, len(way)) if max(abs(way[i][k] - way[i - 1][k]) for k in (1, 2, 3)) > .5]
            took = way[moved[-1]][0] - way[moved[0] - 1][0] if moved else 0
            frame = way[-1][0] / len(way)
            check(f"{name}: and back it goes in one glide, to where it was", bool(moved) and took <= 265 + 2 * frame and [round((x - y) / 2) for x, y in zip(way[-1][1:], [first[1], first[2], way[-1][3]])] == [0] * 3
                  and all(q[3] <= p_[3] + 1 for p_, q in zip(way, way[1:])), json.dumps({"from": way[0], "to": way[-1], "the papers were at": first[1:3], "it took, ms": round(took), "a frame": round(frame)}))

    b.close()

if not ONLY:
    print("\n15")
    check("no page error, no error on the console, and nothing the page's own policy refused", not ERRS, "; ".join(ERRS)[:900])
fails = [r for r in results if not r[0]]
print("\n" + "=" * 62)
print(f"{len(results) - len(fails)}/{len(results)} passed" + ("  FAILURES: " + ", ".join(r[1] for r in fails) if fails else ""))
raise SystemExit(1 if fails else 0)
