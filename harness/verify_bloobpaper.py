"""THE SIZE OF A BLOOB'S PAPER: as tall as its words, pulled longer by its lower edge, or picked (FUTURE.md 6az, "THE PAPER'S SIZE"; the owner's "canvas size should be
pickable or expandable too", and their yes to how it was drawn, Dec 31). Only where the paper is the words' alone.

   1. IT BEGINS SHORT, from its first frame: right under the bar, as wide as a 4:3 paper there, 256px tall on a phone and about 320 on a computer, and as wide
      in the drawing's own units whatever shape the window would begin a drawing in.
   2. IT GROWS AS IT IS WRITTEN ON: its top never moves, its letters are never another size, its lower edge glides (read at every frame), its words are in its middle, or as
      high as leaves their paper a foot (where a card's button stands: verify_bloobfront.py), and past the window's foot it scrolls.
   3. PULLED: it goes with the finger, the words in its middle; rests at each shape the Pad has, its name over the finger; is never shorter than its words; and goes on
      growing after. Undo takes it back.
   4. PICKED, in Size: each shape is that shape; more words than it holds scroll; and As you write.
   5. KEPT: gone and come back to, it is the height it was and of the kind it was, from its first frame, and no letter is another size; and by Draw's door too.
   6. ITS OTHER SIDE: turned to with nothing written it is a paper to draw on, in the shape a drawing begins in; with words it stays; drawn on, it keeps its size, and
      there is no edge to pull and no shape to pick. New begins another.
   7. THE DOOR PRESSED WHERE NOTHING WAS BEGUN, after Draw's, makes it one; the pill alone does not.
   8. WITHOUT A MOUSE: the edge is a slider, with a name, a value in words, and keys.
   9. ON A PHONE WITH ITS KEYS UP: the line being written is over the tools, however long the poem; the tools stand on the page, with none of the paper in among
      them; and a shape picked in Size's drawer is stood by its own height.
  10. WHOSE PAPER IT IS IS SAID WITH IT: an older drawing in a shape of its own, with words on its back, stands as it did on both its sides; and a page opened
      before an update, its files the new ones, goes on as it was.

A site of its own (harness/namesite.py). BLOOBPAPER_ONLY=<n>[,<m>] runs those parts; BLOOBPAPER_ENGINE asks another engine.
"""
import io
import json

from namesite import BASE, DESK, PHONE, ERRS, Held, Image, Rows, See, sync_playwright
import waits  # noqa: F401

R = Rows("BLOOBPAPER", __file__)
part, check = R.part, R.check
DESK2 = dict(DESK, device_scale_factor=2)
WHERE = (("a phone", PHONE, 256, 531), ("a computer", DESK2, 323, 816))      # (as tall as a few lines there, on the screen; and its width in the drawing's own units)
WORDS, DRAWN = "/skribl-pad?side=bloob", "/skribl-pad"
LINES = ["The hill remembers", "everyone who sat on it", "and watched the moon.", "It keeps the grass down", "where they were.", "Leave a light on.", "I am nearly home."]
HERE = "() => !!window.SkriblSides && !!(window.__skriblBoot && window.__skriblBoot.pad) && !SkriblSides.moving()"
SCRIPTS = lambda u: ".js" in u and not any(k in u for k in ("chromefit", "canvassizes"))      # noqa: E731
# Where it stands and how tall it is; its own units; what kind of height; a capital on the screen; what there is to scroll; the words' middle, off the paper's.
AT = """() => { const r = canvasWrap.getBoundingClientRect(), b = document.querySelector('.header').getBoundingClientRect(), n = SkriblSides.words.now(), v = document.querySelector('.bl-view'), t = n.rows, g = document.querySelector('.bl-edge'), k = (bloob.kept() || {}).look;
  return { top: +(r.top - b.bottom).toFixed(1), y: +r.top.toFixed(1), wide: +r.width.toFixed(1), tall: canvasWrap.offsetHeight, units: [authoredW, authoredH], grows: bloob.grows(), cap: +(n.cap * n.k).toFixed(2), scroll: v.scrollHeight - v.clientHeight, over: v.scrollHeight - canvasWrap.clientHeight,
    mid: t.length ? (() => { const c = n.cap * n.k, up = (t[0].y - 1.48 * n.cap) * n.k, left = up + canvasWrap.offsetHeight - (t[t.length - 1].y + .77 * n.cap) * n.k; return +(up - Math.max(1.7 * c, Math.min(left / 2, left - .18 * canvasWrap.offsetWidth))).toFixed(1); })() : null, edge: !!g && !g.hidden && g.getClientRects().length > 0, side: SkriblSides.side(),
    kept: k ? +(k.size * Math.min(authoredW, authoredH)).toFixed(2) : null, text: (bloob.kept() || {}).text || '' }; }"""
# At every frame, by its own clock: the paper's top, its height, and where its first line stands.
FILM = """() => { window.FILM = []; const r = canvasWrap, go = (t) => { const b = r.getBoundingClientRect(); FILM.push([t, b.top, b.height]); if (!window.CUT) requestAnimationFrame(go); }; window.CUT = false; requestAnimationFrame(go); }"""

# A phone's keys, stood in for (verify_bloob.py 10 has the same): what can be seen is that much less. And where everything stands over them.
KEYS = """(() => { const v = window.visualViewport; window.KB = 0; const h = Object.getOwnPropertyDescriptor(VisualViewport.prototype, 'height').get; Object.defineProperty(v, 'height', { get: () => h.call(v) - window.KB });
  window.keysUp = (n) => { window.KB = n; v.dispatchEvent(new Event('resize')); }; })()"""
STAND = """() => { const q = (e) => document.querySelector(e).getBoundingClientRect(), p = q('.canvas-wrap'), d = q('#toolBar'), n = SkriblSides.words.now(), v = document.querySelector('.bl-view'), g = q('.bl-edge'), on = document.elementFromPoint(g.left + g.width / 2, g.bottom - 11);
  return { bar: Math.round(q('.header').bottom), top: Math.round(p.top), foot: Math.round(p.bottom), tools: [Math.round(d.top), Math.round(d.bottom)], line: Math.round(n.rows[n.rows.length - 1].y * n.k + .4 * n.cap * n.k - v.scrollTop + p.top),
    grip: !!on && on.classList.contains('bl-edge'), under: document.body.classList.contains('bl-under'), typing: document.body.classList.contains('bl-typing') }; }"""


def opened(b, path=WORDS, hold=False, **kw):
    s = See(b, **kw)
    held = Held(s.pg, SCRIPTS) if hold else None
    s.pg.goto(BASE + path, wait_until="commit")
    if not hold:
        ready(s, path)
    return s, held


def ready(s, path=WORDS):
    # (The words' files come with a page opened on them, and with any other when they are asked for.)
    s.pg.wait_for_function(HERE if path == WORDS else "() => !!(window.__skriblBoot && window.__skriblBoot.pad)", timeout=40000)
    s.pg.wait_for_timeout(250)
    return s


def still(s):
    """Nothing of it is on its way any more, its edge or its words (the caret blinks on): asked, and never a pause, which a slow machine outlasts."""
    two = "() => new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(() => ok())))"
    s.pg.evaluate(two)
    s.pg.wait_for_function("() => !document.getAnimations().some((a) => a.playState === 'running' && a.effect.getComputedTiming().iterations !== Infinity)", timeout=8000)
    s.pg.evaluate(two)


def write(s, text, pace=0):
    s.pg.evaluate("() => SkriblSides.words.start()")
    for i, t in enumerate(text.split("\n")):
        if i:
            s.pg.keyboard.press("Enter")
        s.pg.keyboard.type(t, delay=pace)
    still(s)


def pull(s, by, steps=12, go=True, each=None):
    """The lower edge, pulled `by` px and (`go`) let go of."""
    x, y = s.pg.evaluate("() => { const r = document.querySelector('.bl-edge').getBoundingClientRect(); return [r.left + r.width / 2, r.bottom - 10]; }")
    s.pg.mouse.move(x, y)
    s.pg.mouse.down()
    seen = []
    for i in range(1, steps + 1):
        s.pg.mouse.move(x, y + by * i / steps)
        s.pg.wait_for_timeout(24)
        if each:
            seen.append([round(by * i / steps, 1), *s.pg.evaluate(each)])
    if go:
        s.pg.mouse.up()
        still(s)
    return seen


def ink_off(s):
    """How far the top and the foot of the ink on the glass are from where the lines stand, in px."""
    r = s.pg.evaluate("() => { const r = canvasWrap.getBoundingClientRect(), n = SkriblSides.words.now(), t = n.rows; return [r.left, r.top, r.width, r.height, (t[0].y - n.cap) * n.k, t[t.length - 1].y * n.k]; }")
    im = Image.open(io.BytesIO(s.pg.screenshot(clip={"x": r[0], "y": r[1], "width": r[2], "height": r[3] - 26}))).convert("L")
    d, g = im.width / r[2], im.getpixel((30, im.height // 2))
    box = im.point(lambda v: 255 if abs(v - g) > 110 else 0).crop((12, 12, round(im.width * .9), im.height - 12)).getbbox()
    return round(max(abs((box[1] + 12) / d - r[4]), abs((box[3] + 12) / d - r[5])), 1)


def size(s, pick=None):
    """Size's drawer, opened; and a shape in it pressed."""
    s.pg.evaluate("() => { const d = document.getElementById('blSize'); if (d.hidden) (document.querySelector('html.side-tabs-on .sd-tab[data-drawer=blsize]') || document.getElementById('blSizeBtn')).click(); }")
    s.pg.wait_for_function("() => !document.getElementById('blSize').hidden")
    if pick:
        s.pg.evaluate("(q) => [...document.querySelectorAll('.bl-shape')].find((e) => e.textContent === q).click()", pick)
    still(s)
    return s.pg.evaluate("() => [document.querySelector('#blSize label').textContent, !document.getElementById('blSizes').hidden, [...document.querySelectorAll('.bl-shape')].filter((e) => e.getAttribute('aria-pressed') === 'true').map((e) => e.textContent).join()]")


with sync_playwright() as p:
    b = getattr(p, R.engine).launch(args=["--disable-lcd-text"] if R.engine == "chromium" else [])

    @part(1)
    def _():
        for where, kw, tall, units in WHERE:
            s, held = opened(b, hold=True, **kw)
            s.pg.wait_for_function("() => document.documentElement.classList.contains('skribl-fit') && performance.getEntriesByName('first-contentful-paint').length > 0", polling=30)
            box = "() => { const r = document.querySelector('.canvas-wrap').getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map((v) => +v.toFixed(1)); }"
            first = s.pg.evaluate(box)
            held.go()
            ready(s)
            last, at = s.pg.evaluate(box), s.pg.evaluate(AT)
            check(f"{where}: {tall}px tall from its first frame, right under the bar, {units} of the drawing's own across, and as tall as its words from here",
                  max(abs(x - y) for x, y in zip(first, last)) <= 1 and abs(last[3] - tall) <= 1 and 0 <= at["top"] <= 24 and at["units"][0] == units and at["grows"] == 1 and at["edge"] and at["scroll"] == 0, json.dumps([first, last, at]))
            s.ctx.close()
        # (Two low windows, which would each begin a drawing in another shape.)
        for where, kw, units, high in (("a low phone", dict(PHONE, viewport={"width": 375, "height": 600}), 531, .678), ("a low window on a computer", {"viewport": {"width": 1280, "height": 620}}, 816, .35)):
            s, held = opened(b, hold=True, **kw)
            s.pg.wait_for_function("() => document.documentElement.classList.contains('skribl-fit') && performance.getEntriesByName('first-contentful-paint').length > 0", polling=30)
            first = s.pg.evaluate(box)
            held.go()
            ready(s)
            last, at = s.pg.evaluate(box), s.pg.evaluate(AT)
            check(f"{where}: as wide in its own units as any other's, and as tall for its width, from its first frame, with all of it in the window",
                  at["units"][0] == units and abs(first[3] / first[2] - high) < .01 and at["y"] + at["tall"] < kw["viewport"]["height"] - 60 and max(abs(x - y) for x, y in zip(first, last)) <= 1, json.dumps([first, last, at]))
            s.ctx.close()

    @part(2)
    def _():
        for where, kw, tall, units in WHERE:
            s, _h = opened(b, **kw)
            seen = []
            s.pg.evaluate(FILM)
            for n in range(1, 8 if where == "a phone" else 7):      # (a seventh there is as far as the window goes: below)
                s.pg.evaluate("() => SkriblSides.words.start()")
                if n > 1:
                    s.pg.keyboard.press("Enter")
                s.pg.keyboard.type(LINES[n - 1])
                still(s)
                seen.append(s.pg.evaluate(AT))
            s.pg.evaluate("() => { CUT = true; }")
            film = s.pg.evaluate("() => FILM")
            tops, talls = {x["y"] for x in seen}, [x["tall"] for x in seen]
            check(f"{where}: {len(seen)} lines written one by one: its top never moves, no letter is ever another size, and it is taller only as it needs to be",
                  len(tops) == 1 and max(x["cap"] for x in seen) - min(x["cap"] for x in seen) <= .03 and all(z >= a - 1 for a, z in zip(talls, talls[1:])) and abs(talls[0] - tall) <= 1 and talls[-1] > tall + 80 and all(x["scroll"] <= 1 for x in seen), json.dumps([sorted(tops), talls, sorted({x["cap"] for x in seen}), [x["scroll"] for x in seen]]))
            check(f"{where}: ...the words in its middle, or as high as leaves it its foot, and kept as the size they are", all(abs(x["mid"]) <= 2 for x in seen) and all(abs(x["kept"] - seen[0]["kept"]) <= .02 for x in seen), json.dumps([[x["mid"], x["kept"]] for x in seen]))
            steps = [(b_[2] - a[2]) / max(1, (b_[0] - a[0]) / 16.7) for a, b_ in zip(film, film[1:])]
            way = talls[-1] - talls[-2]
            # (...and once more, held, from its beginning to its end: how many frames a machine has for one is the machine's.)
            for _i in range(len(LINES[len(seen) - 1]) + 1):
                s.pg.keyboard.press("Backspace")
            still(s)
            less = s.pg.evaluate(AT)["tall"]
            s.pg.evaluate("() => { const real = canvasWrap.animate; window.GLIDE = null; canvasWrap.animate = function (k, o) { GLIDE = real.call(this, k, o); GLIDE.pause(); return GLIDE; }; window.LET = () => { canvasWrap.animate = real; GLIDE && GLIDE.play(); }; }")
            s.pg.keyboard.press("Enter")
            s.pg.keyboard.type(LINES[len(seen) - 1])
            held = s.pg.evaluate("() => { const out = [], end = GLIDE ? GLIDE.effect.getComputedTiming().endTime : 0; for (let k = 0; GLIDE && k <= 10; k++) { GLIDE.currentTime = end * k / 10.01; const r = canvasWrap.getBoundingClientRect(); out.push([+r.height.toFixed(1), +r.top.toFixed(1)]); } LET(); return out; }") or [[0, 0]]
            still(s)
            high = [x[0] for x in held]
            check(f"{where}: ...its lower edge glides there: no step of a frame is half a line's, and its top is still at every one",
                  max(steps) < way * .5 and max(x[1] for x in film) - min(x[1] for x in film) < .6 and way > 20 and abs(high[0] - less) <= 1 and less < talls[-1] - 20 and abs(high[-1] - talls[-1]) <= 1 and high == sorted(high) and len(set(high)) > 8
                  and len({x[1] for x in held}) == 1 and abs(s.pg.evaluate(AT)["tall"] - talls[-1]) <= 1, json.dumps([round(max(steps), 1), way, less, held]))
            write(s, "\n" + "\n".join(LINES * 3))
            long = s.pg.evaluate(AT)
            check(f"{where}: ...and a poem longer than the window scrolls, its paper no taller than the window has room for, or than 9:16", long["scroll"] > 40 and long["y"] + long["tall"] <= kw["viewport"]["height"] - 60 and long["units"][1] <= round(units * 16 / 9) and abs(long["cap"] - seen[0]["cap"]) <= .03, json.dumps(long))
            if where == "a computer":      # (a narrower window has room for a taller paper, with nothing written: a letter's size, kept as a share of the paper's shorter side, goes with it)
                s.pg.set_viewport_size({"width": 860, "height": kw["viewport"]["height"]})
                waits.sized(s.pg, 860, kw["viewport"]["height"])
                s.pg.wait_for_timeout(600)
                thin = s.pg.evaluate(AT)
                check(f"{where}: ...in a narrower window its paper has more room under it, and its words are kept as the size they are", thin["units"][1] > long["units"][1] + 40 and abs(thin["kept"] - seen[0]["kept"]) <= .02, json.dumps([[x["units"], x["kept"], x["wide"], x["tall"]] for x in (long, thin)]))
            s.ctx.close()

    @part(3)
    def _():
        SAY = "() => new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(() => { const r = canvasWrap.getBoundingClientRect(), n = document.querySelector('.bl-says'); ok([+r.height.toFixed(1), +r.top.toFixed(1), n.classList.contains('on') ? n.textContent : '']); })))"
        for where, kw, tall, units in WHERE:
            s, _h = opened(b, **kw)
            write(s, "\n".join(LINES[:3]))
            was = s.pg.evaluate(AT)
            px = was["wide"] / units
            names = {"16:9": units * 9 / 16 * px, "4:3": units * .75 * px, "1:1": units * px}
            to = names["1:1" if where == "a phone" else "4:3"]
            seen = pull(s, to - was["tall"] + 3, steps=60, each=SAY)
            at = s.pg.evaluate(AT)
            off = [abs(h - (was["tall"] + y)) for y, h, _t, n in seen if not n and h < to - 14]
            rest = {n: {round(h) for _y, h, _t, m in seen if m == n} for n in names if any(m == n for *_x, m in seen)}
            check(f"{where}: pulled, it goes with the finger, its top still, and rests at each shape on the way, its name over the finger",
                  max(off) <= 2.1 and len({t for _y, _h, t, _n in seen}) == 1 and all(len(v) == 1 and abs(list(v)[0] - names[n]) <= 1.5 for n, v in rest.items()) and {"4:3"} <= set(rest), json.dumps([round(max(off), 1), {k: list(v) for k, v in rest.items()}, {k: round(v) for k, v in names.items()}]))
            check(f"{where}: ...let go of there it is that shape, the words in its middle and no other size", abs(at["tall"] - to) <= 1.5 and at["grows"] == 0 and abs(at["mid"]) <= 2 and abs(at["cap"] - was["cap"]) <= .03 and abs(at["kept"] - was["kept"]) <= .02, json.dumps([was, at]))
            s.pg.evaluate("() => document.getElementById('blUndoBtn').click()")
            still(s)
            back = s.pg.evaluate(AT)
            s.pg.evaluate("() => document.getElementById('blRedoBtn').click()")
            still(s)
            again = s.pg.evaluate(AT)
            check(f"{where}: ...Undo takes that back, and not a word with it; Redo puts it there again", abs(back["tall"] - was["tall"]) <= 1 and [back["grows"], back["text"]] == [1, was["text"]] and abs(again["tall"] - at["tall"]) <= 1 and [again["grows"], again["text"]] == [0, at["text"]], json.dumps([back, again]))
            s.pg.evaluate("() => document.getElementById('blUndoBtn').click()")
            still(s)
            # Where the ink is, as painted, off where the words are said to be: with a finger on the edge, and let go of.
            s.pg.evaluate("() => { const P = CanvasRenderingContext2D.prototype, f = P.stroke; window.INKED = 0; P.stroke = function () { INKED++; return f.apply(this, arguments); }; const s = document.createElement('style'); s.textContent = '.bl-caret { visibility: hidden !important }'; document.head.append(s); }")
            pull(s, 96, go=False)
            inked, out = s.pg.evaluate("() => INKED"), [ink_off(s)]
            s.pg.mouse.up()
            still(s)
            out.append(ink_off(s))
            check(f"{where}: under the finger nothing is written out again: its ink goes along as it is, and is where the words are, there and let go of", inked == 0 and abs(out[0] - out[1]) <= 1 and max(out) <= 7, json.dumps([inked, out]))      # (a letter's own top is not quite a capital's)
            held = s.pg.evaluate(AT)
            write(s, "\n" + LINES[3])
            four = s.pg.evaluate(AT)
            write(s, "\n" + "\n".join(LINES[4:] + LINES[:2] if where == "a phone" else LINES[4:5]))      # (as many as the window leaves room to pull past)
            more = s.pg.evaluate(AT)
            check(f"{where}: pulled to no shape, that is the least it is, and it goes on growing after", abs(held["tall"] - was["tall"] - 96) <= 2 and held["grows"] == held["units"][1] and abs(four["tall"] - held["tall"]) <= 1 and more["tall"] > held["tall"] + 20 and more["grows"] == held["grows"] and more["scroll"] <= 1, json.dumps([x["tall"] for x in (was, held, four, more)] + [more["scroll"], held["grows"]]))
            pull(s, 20)
            long = s.pg.evaluate(AT)
            low = min(h for _y, h, _t, _n in pull(s, -700, go=False, each=SAY))      # (...with the finger still on it, and let go of)
            s.pg.mouse.up()
            still(s)
            least = s.pg.evaluate(AT)
            check(f"{where}: pushed up, it stops at its words", least["scroll"] <= 1 and long["tall"] > more["tall"] + 12 and abs(least["tall"] - more["tall"]) <= 2 and abs(low - more["tall"]) <= 2 and abs(least["cap"] - was["cap"]) <= .03, json.dumps([more["tall"], long["tall"], low, least]))
            s.ctx.close()

    @part(4)
    def _():
        for where, kw, tall, units in WHERE:
            s, _h = opened(b, **kw)
            write(s, "\n".join(LINES[:3]))
            was = s.pg.evaluate(AT)
            first = size(s)
            got = {}
            for name, by in (("16:9", 9 / 16), ("4:3", 3 / 4), ("1:1", 1), ("9:16", 16 / 9)):
                row, at = size(s, name), s.pg.evaluate(AT)
                got[name] = [row[2] == name, abs(at["units"][1] - units * by) <= 1, abs(at["tall"] / at["wide"] - by) < .006, at["units"][0] == units, abs(at["kept"] - was["kept"]) <= .02, at["over"] <= 1]      # (a tall one goes on under the drawer, and can be moved there)
            back, at = size(s, "As you write"), s.pg.evaluate(AT)
            check(f"{where}: Size has the letters' own and the paper's five, the one it is pressed; each shape is that shape, as wide as it was, and no letter kept as another size",
                  first == ["Letters", True, "As you write"] and all(all(v) for v in got.values()), json.dumps([first, got]))
            check(f"{where}: ...and As you write is as tall as its words again", back[2] == "As you write" and at["units"] == was["units"] and at["grows"] == 1, json.dumps([back, was["units"], at["units"]]))
            size(s, "16:9")
            s.pg.evaluate("() => _padDrawerCtl.open(null)")
            s.pg.wait_for_timeout(500)
            write(s, "\n" + "\n".join(LINES * 2))
            full = s.pg.evaluate(AT)
            check(f"{where}: a shape that was picked is that shape: more words than it holds scroll", full["units"][1] == round(units * 9 / 16) and full["scroll"] > 60, json.dumps(full))
            s.ctx.close()

    @part(5)
    def _():
        for where, kw, tall, units in WHERE:
            for kind in ("as you write", "pulled", "picked"):
                s, _h = opened(b, **kw)
                write(s, "\n".join(LINES[:6]))
                if kind == "pulled":
                    pull(s, 33)
                elif kind == "picked":
                    size(s, "1:1")
                    s.pg.evaluate("() => _padDrawerCtl.open(null)")
                s.pg.wait_for_timeout(1900)
                was = s.pg.evaluate(AT)
                held = Held(s.pg, SCRIPTS)
                s.pg.reload(wait_until="commit")
                s.pg.wait_for_function("() => document.documentElement.classList.contains('skribl-fit') && performance.getEntriesByName('first-contentful-paint').length > 0", polling=30)
                first = s.pg.evaluate("() => { const r = document.querySelector('.canvas-wrap').getBoundingClientRect(); return [+r.top.toFixed(1), Math.round(r.width), Math.round(r.height)]; }")
                held.go()
                ready(s)
                at = s.pg.evaluate(AT)
                same = ("y", "units", "grows", "cap", "edge", "side", "text")
                check(f"{where}, {kind}: gone and come back to, it is as it was, from its first frame, and no letter another size", [was[k] for k in same] == [at[k] for k in same] and abs(was["tall"] - at["tall"]) <= 1 and max(was["scroll"], at["scroll"]) <= 1 and abs(first[0] - at["y"]) <= 1 and abs(first[2] - at["tall"]) <= 1 and abs(at["kept"] - was["kept"]) <= .02, json.dumps([was, first, at]))
                if kind == "picked":
                    # (By Draw's door, which knows nothing of a Bloob: only what was kept with the words says whose paper it is.)
                    s.pg.goto(BASE + DRAWN, wait_until="commit")
                    ready(s, DRAWN)
                    s.pg.wait_for_function("() => window.SkriblSides && !SkriblSides.moving() && SkriblSides.side() === 'bloob'", timeout=20000)
                    s.pg.wait_for_timeout(350)
                    at = s.pg.evaluate(AT)
                    check(f"{where}, {kind}: ...and by Draw's door it is the words' own paper still, in that shape, with its edge to pull", [was[k] for k in same] == [at[k] for k in same] and abs(was["tall"] - at["tall"]) <= 1, json.dumps([was, at]))
                s.ctx.close()

    @part(6)
    def _():
        for where, kw, tall, units in WHERE:
            s, _h = opened(b, DRAWN, **kw)
            own = s.pg.evaluate("() => [authoredW, authoredH, canvasWrap.offsetWidth, canvasWrap.offsetHeight]")
            s.ctx.close()
            s, _h = opened(b, **kw)
            turn = lambda to: (s.pg.evaluate("(to) => SkriblSides.turn(to)", to), s.pg.wait_for_function("(to) => SkriblSides.side() === to && !SkriblSides.moving()", arg=to), s.pg.wait_for_timeout(400))      # noqa: E731
            turn("skribl")
            blank = s.pg.evaluate("() => [authoredW, authoredH, canvasWrap.offsetWidth, canvasWrap.offsetHeight]")
            check(f"{where}: turned over with nothing written, it is the paper Draw would have given", blank == own, json.dumps([own, blank]))
            s.ctx.close()
            s, _h = opened(b, **kw)
            write(s, "\n".join(LINES[:3]))
            was = s.pg.evaluate(AT)
            turn("skribl")
            other = s.pg.evaluate("() => [authoredW, authoredH, canvasWrap.offsetHeight, +canvasWrap.getBoundingClientRect().top.toFixed(1)]")
            r = s.pg.evaluate("() => { const r = canvas.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
            s.pg.mouse.move(r[0] + r[2] * .2, r[1] + r[3] * .4)
            s.pg.mouse.down()
            for i in range(12):
                s.pg.mouse.move(r[0] + r[2] * (.2 + i * .04), r[1] + r[3] * (.4 + .02 * (i % 3)))
            s.pg.mouse.up()
            s.pg.wait_for_timeout(200)
            turn("bloob")
            drawn = s.pg.evaluate(AT)
            row = size(s)
            check(f"{where}: with words on it, it is the same paper on its other side; drawn on, it is the size it was, with no edge to pull and no shape to pick",
                  [*other[:2], other[3]] == [*was["units"], was["y"]] and [drawn["units"], drawn["y"], drawn["cap"], drawn["edge"]] == [was["units"], was["y"], was["cap"], False] and max(abs(x - was["tall"]) for x in (other[2], drawn["tall"])) <= 1 and drawn["scroll"] <= 1 and row[:2] == ["Size", False], json.dumps([was, other, drawn, row]))
            s.pg.evaluate("() => { _padDrawerCtl.open(null); resetAll(); }")
            s.pg.wait_for_timeout(700)
            new = s.pg.evaluate(AT)
            check(f"{where}: ...and New begins another, short again, on the side that is up", [new["side"], new["text"], new["grows"], new["edge"], new["units"][0]] == ["bloob", "", 1, True, units] and abs(new["tall"] - tall) <= 1, json.dumps(new))
            s.ctx.close()

    @part(7)
    def _():
        for where, kw, tall, units in WHERE:
            s, _h = opened(b, DRAWN, **kw)
            was = s.pg.evaluate("() => [authoredW, authoredH]")
            s.pg.evaluate("() => skriblSide('bloob', true)")
            ready(s)
            s.pg.wait_for_function("() => SkriblSides.side() === 'bloob'")
            pill = s.pg.evaluate(AT)
            s.ctx.close()
            s, _h = opened(b, DRAWN, **kw)
            s.pg.evaluate("() => skriblSideFor('bloob')")
            s.pg.wait_for_function("() => !!window.SkriblSides && SkriblSides.side() === 'bloob' && !SkriblSides.moving()")
            s.pg.wait_for_timeout(500)
            door = s.pg.evaluate(AT)
            check(f"{where}: a Bloob's door, pressed where Draw's had opened it and nothing was begun, makes it the words' own paper; the pill by itself turns over the drawing's, as ever",
                  pill["units"] == was and not pill["edge"] and door["units"][0] == units and abs(door["tall"] - tall) <= 1 and door["edge"] and door["grows"] == 1, json.dumps([was, pill, door]))
            s.ctx.close()

    @part(8)
    def _():
        s, _h = opened(b, **DESK2)
        write(s, "\n".join(LINES[:3]))
        SAYS = "() => { const g = document.querySelector('.bl-edge'); return [g.getAttribute('role'), g.getAttribute('aria-label'), g.getAttribute('aria-valuetext'), +g.getAttribute('aria-valuemin'), +g.getAttribute('aria-valuenow'), +g.getAttribute('aria-valuemax'), canvasWrap.offsetHeight]; }"
        seen = [s.pg.evaluate(SAYS)]
        s.pg.evaluate("() => document.querySelector('.bl-edge').focus()")
        for key in ("ArrowDown", "PageDown", "End", "Home"):
            s.pg.keyboard.press(key)
            still(s)
            seen.append(s.pg.evaluate(SAYS))
        h = [x[6] for x in seen]
        check("the edge is a slider: its name, its height in words, and its keys: a step, a longer one, as tall as it goes, and as tall as the words",
              seen[0][:3] == ["slider", "How tall the paper is", "As tall as your words"] and seen[1][2] == "Taller than your words" and seen[4][2] == "As tall as your words" and h[0] < h[1] < h[2] < h[3] and abs(h[4] - h[0]) <= 1
              and all(x[3] <= x[4] <= x[5] for x in seen) and s.pg.evaluate("() => document.activeElement.className") == "bl-edge", json.dumps(seen))
        s.ctx.close()

    @part(9)
    def _():
        def among(s, at):
            """How much of the paper's own color shows in among the tools, in px: they stand on the page."""
            im = Image.open(io.BytesIO(s.pg.screenshot(clip={"x": 20, "y": at["tools"][0] + 6, "width": 362, "height": max(1, min(at["tools"][1], 812) - at["tools"][0] - 12)}))).convert("RGB")
            paper = s.pg.evaluate("() => getComputedStyle(document.querySelector('.bl-paper')).backgroundColor.match(/\\d+/g).slice(0, 3).map(Number)")
            return sum(1 for v in im.getdata() if max(abs(x - y) for x, y in zip(v, paper)) <= 2) // 4
        s = See(b, before=lambda q: q.ctx.add_init_script(KEYS), **dict(PHONE, color_scheme="dark"))
        s.pg.goto(BASE + WORDS, wait_until="commit")
        ready(s)
        s.pg.evaluate("() => { SkriblSides.words.start(); keysUp(403); }")      # (the owner's own: 403 of 812)
        s.pg.wait_for_timeout(600)
        seen = []
        for n, t in enumerate((LINES * 2)[:10]):
            if n:
                s.pg.keyboard.press("Enter")
            s.pg.keyboard.type(t)
            s.pg.wait_for_timeout(430)
            at = s.pg.evaluate(STAND)
            at["among"] = among(s, at)
            seen.append(at)
        check("with a phone's keys up, ten lines written one by one: the one being written is over the tools, every time, and the paper's top never moves",
              all(x["typing"] and x["line"] <= x["tools"][0] and x["tools"][1] <= 409 for x in seen) and len({x["top"] for x in seen}) == 1 and seen[-1]["foot"] > 409, json.dumps([[x["line"], x["tools"][0], x["foot"]] for x in seen]))
        check("...and where the paper goes on under them they stand on the page, with none of it in among them, and no grip", all(x["under"] == (x["foot"] > x["tools"][0]) and x["among"] == 0 and x["grip"] == (not x["under"]) for x in seen) and {x["under"] for x in seen} == {True, False},
              json.dumps([[x["foot"], x["tools"][0], x["under"], x["among"], x["grip"]] for x in seen]))
        for _n in range(7):
            s.pg.keyboard.press("Shift+Home")
            s.pg.keyboard.press("Backspace")
            s.pg.keyboard.press("Backspace")
        s.pg.wait_for_timeout(500)
        few = s.pg.evaluate(STAND)
        few["among"] = among(s, few)
        s.pg.evaluate("() => { document.activeElement.blur(); keysUp(0); }")
        s.pg.wait_for_timeout(600)
        rest = s.pg.evaluate(STAND)
        check("...and seven of them taken out again it is over the tools, whole, its grip there; the keys gone, all of it is where it was", not few["under"] and few["foot"] <= few["tools"][0] and few["grip"] and few["among"] == 0 and rest["top"] == seen[0]["top"] and rest["foot"] - rest["top"] == few["foot"] - few["top"] and not rest["typing"], json.dumps([few, rest]))
        got = {}
        for name in ("16:9", "9:16", "1:1", "As you write"):
            size(s, name)
            s.pg.wait_for_timeout(300)
            at = s.pg.evaluate(STAND)
            at["among"] = among(s, at)
            got[name] = at
        fits = {n: x["foot"] - x["top"] <= x["tools"][0] - x["bar"] - 8 for n, x in got.items()}
        mid = {n: abs((x["top"] - x["bar"]) - (x["tools"][0] - x["foot"])) for n, x in got.items()}
        check("a shape picked in Size's drawer, in the keys' place: one that fits stands in the middle of the room there is, and one that does not is under the bar, and goes on under the tools", all(x["under"] == (not fits[n]) and x["among"] == 0 and (mid[n] <= 10 if fits[n] else 0 <= x["top"] - x["bar"] <= 8) for n, x in got.items()) and set(fits.values()) == {True, False},
              json.dumps([{n: [x["bar"], x["top"], x["foot"], x["tools"][0], x["under"], x["among"]] for n, x in got.items()}, fits]))
        s.ctx.close()

    @part(10)
    def _():
        BOX = "() => { const r = document.querySelector('.canvas-wrap').getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map((v) => +v.toFixed(1)); }"
        LINE = [{"x": 100 + i * 20, "y": 200 + i * 5, "color": "#7c5cff", "size": 9, "t": i * 16} for i in range(20)]
        WORDS_ = {"v": 1, "at": 5, "text": "Kept all the same", "look": {"style": "print", "size": .06, "align": "center"}}
        for where, kw in (("a phone", PHONE), ("a computer", DESK2)):
            got = {}
            for name, more in (("bare", {}), ("words", {"bloob": WORDS_})):
                # (900 by 500, and 816 by 540: no shape the Pad has, and the second as wide as one a Bloob's paper is)
                for size_ in ((900, 500), (816, 540)):
                    said = json.dumps({"version": 1, "savedAt": "2026-12-01T00:00:00.000Z", "strokes": LINE, "strokeGroups": [20], "canvasSize": {"cssWidth": size_[0], "cssHeight": size_[1], "pixelRatio": 1, "backingWidth": size_[0], "backingHeight": size_[1]}, **more})
                    s = See(b, before=lambda q: q.ctx.add_init_script("if (!localStorage.getItem('put')) { localStorage.setItem('put', '1'); localStorage.setItem('skribl_autosave_v1', " + json.dumps(said) + "); }"), **kw)
                    s.pg.goto(BASE + DRAWN)
                    ready(s, DRAWN)
                    got[name, size_] = [s.pg.evaluate(BOX)]
                    if more:
                        s.pg.click('.sp-side[data-side="bloob"]')
                        s.pg.wait_for_function("() => window.SkriblSides && !SkriblSides.moving() && SkriblSides.side() === 'bloob'", timeout=20000)
                        still(s)
                        at = s.pg.evaluate(AT)
                        got[name, size_] += [s.pg.evaluate(BOX), at["edge"], at["kept"] / min(size_), s.pg.evaluate("() => 'grows' in JSON.parse(localStorage.getItem('skribl_autosave_v1'))")]
                    s.ctx.close()
            ok = all(got["words", z][:2] == [got["bare", z][0]] * 2 and got["words", z][2] is False and abs(got["words", z][3] - .06) < .0005 and got["words", z][4] is False for z in ((900, 500), (816, 540)))
            check(f"{where}: an older drawing in a shape of its own, words on its back: it stands where it does without them, on both its sides, has no edge to pull, and its letters are the size they were", ok, json.dumps({f"{k[0]} {k[1]}": v for k, v in got.items()}))

        # By the Bloob's own door: a drawing like that one, from its first frame; and words alone, kept before they had a paper of their own.
        seen = {}
        for name, size_, lines, groups in (("a drawing", (900, 500), LINE, [20]), ("words alone", (531, 944), [], [])):
            said = json.dumps({"version": 1, "savedAt": "2026-12-01T00:00:00.000Z", "strokes": lines, "strokeGroups": groups, "canvasSize": {"cssWidth": size_[0], "cssHeight": size_[1], "pixelRatio": 1, "backingWidth": size_[0], "backingHeight": size_[1]}, "bloob": WORDS_})
            s = See(b, before=lambda q: q.ctx.add_init_script("if (!localStorage.getItem('put')) { localStorage.setItem('put', '1'); localStorage.setItem('skribl_autosave_v1', " + json.dumps(said) + "); localStorage.setItem('skribl.shape.v1.pad', '" + json.dumps({"w": size_[0], "h": size_[1], "ink": bool(lines)}) + "'); }"), **PHONE)
            held = Held(s.pg, SCRIPTS)
            s.pg.goto(BASE + WORDS, wait_until="commit")
            s.pg.wait_for_function("() => document.documentElement.classList.contains('skribl-fit') && performance.getEntriesByName('first-contentful-paint').length > 0", polling=30)
            first = s.pg.evaluate(BOX)
            held.go()
            ready(s)
            at = s.pg.evaluate(AT)
            seen[name] = [first, s.pg.evaluate(BOX), at["edge"], at["units"], at["grows"], round(at["kept"] / min(size_), 4)]
            s.ctx.close()
        check("come back to by the Bloob's own door, a drawing like that stands where it will from its first frame; and words alone, kept before they had a paper of their own, have one now, in the shape it was", seen["a drawing"][0] == seen["a drawing"][1] and seen["a drawing"][2] is False
              and seen["words alone"][0] == seen["words alone"][1] and seen["words alone"][2] and seen["words alone"][3] == [531, 944] and seen["words alone"][4] == 0 and all(v[5] == .06 for v in seen.values()), json.dumps(seen))

        def older(route):
            """The page as it was the day before its paper had a size of its own: its keeper knows nothing of one."""
            a = route.fetch()
            text, n = a.text(), 0
            for name in ("resized", "door", "grows", "own"):
                i = text.index(f"    {name}: function")
                text, n = text[:i] + text[text.index("\n", i) + 1:], n + 1
            i = text.index("if (sizes && (fresh || ")      # (...nor its first frame)
            text = text[:i] + "if (0) " + text[text.index("{", text.index("p.h === H", i)):]
            route.fulfill(status=a.status, headers={k: v for k, v in a.headers.items() if k.lower() not in ("content-encoding", "content-length")}, body=text)
        was = len(ERRS)
        s = See(b, before=lambda q: q.ctx.route("**/skribl-pad*", older), **PHONE)
        s.pg.goto(BASE + WORDS, wait_until="commit")
        ready(s)
        write(s, "Nobody asked the heron")
        s.pg.wait_for_timeout(1500)
        kept = s.pg.evaluate("() => [typeof bloob.own, (bloob.kept() || {}).text, JSON.parse(localStorage.getItem('skribl_autosave_v1') || '{}').bloob, SkriblSides.side(), SkriblSides.words.can().undo]")
        s.pg.evaluate("() => document.getElementById('blUndoBtn').click()")
        s.pg.wait_for_timeout(200)
        undone = s.pg.evaluate("() => SkriblSides.words.field.value")
        check("a page opened before an update, its files the new ones: words are written on it, kept, and taken back, as they were", kept[:2] == ["undefined", "Nobody asked the heron"] and (kept[2] or {}).get("text") == "Nobody asked the heron" and kept[3:] == ["bloob", True] and undone != "Nobody asked the heron" and len(ERRS) == was, json.dumps([kept, undone, ERRS[was:]]))
        s.ctx.close()

    R.end(11)
