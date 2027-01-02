#!/usr/bin/env python3
"""The quiet player: a drawing on the whole screen, in its own ink on its own paper (lib/ownink.js, ownink.css).

THE OWNER, Jan 1: "The player needs to be signature"; of three drawn as far as they would go, "they seem gimmicky, but I like the ideas"; and of this one, pressed on
a page of ten, "I like the quiet player." It took the place of the smart fade in full screen, and its check's: words are read off PAINTED pixels here too, over lines of
ink running right under them.

WHAT IS ASKED
  1  WHOSE INK. Black on purple, lilac on night, a dark ink on cream: the drawing's own. A yellow that can't be read on white gives way to the green beside it, and never
     goes to mud. On a photo it is the photo's own light. Every word reads at 4.5:1 or more on what is painted round its letters, with the drawing's lines running under it.
     No blur anywhere, no glass, no shadow: and the one filled thing is Draw back. On a dark page the same: it is the drawing's, never the page's.
  2  THE LINE. Plain at rest, 2px. Under a finger it opens by degrees into the hand's own movement, the drawing goes with the finger, all but the line and its clock step
     aside, the clock 56px over the finger; let go, it shuts, and everything is back. What is still to come is one shade, shut, open and shut again (it was beaded, and came
     back darker than it left: seen on a film). A finger on the drawing itself opens it too. Sittings are breaks in it, a recolor a dot. Reduce Motion: there, or not there.
  3  EVERYTHING IT COULD DO, IT DOES: Play, Restart, Loop, sound (only where there is some), every speed and Fit, what a song does, Draw back, the x; and it says what was said.
  4  LEFT ALONE it steps back, a tap only brings it back, and nothing is pressed by a tap on what can't be seen.
  5  A FLIP: a dash for each page, and nothing running along it while it goes round in a moment. One of many pages has its line too, all of it, and how far it has come as they turn.
  6  ITS FILES ARE IN NOBODY'S FIRST OPEN, come once, in an idle moment (in the editors, as a drawing plays), and where they can't be had the band that was there is there, and works.
  7  A LINK'S PAGE, THE PAD AND FLIP wear the same, and leaving puts everything back where and as it was.
  8  A SIGNED ONE. The name stands clear of the line, to be pressed (it was under the marks: the one thing today's player measures for it was not there). While its words
     come, by any way, everything makes room and can't be pressed, and nothing does for the name's own stir; an evening over the whole screen turns it all to the night's
     light, read at 4.5:1 on what is painted; and back at the drawing it is the drawing's ink again.

  OWNINK_ONLY=<n>[,<m>]  those parts alone (calibration).
"""
import contextlib
import io
import json
import os
import re
import time

from namesite import (ERRS, BASE, DESK, INK, OWN, PHONE, ROOT, TALL, WIDE, Held, Pen, Rows, See, contrast, drawing, juno, line, owner, photo, post, sync_playwright)
from PIL import Image

R = Rows("OWNINK", __file__)
check = R.check
OWNER_PHONE = {**PHONE, "viewport": {"width": 402, "height": 812}}
DEMOS = ROOT / "skribl" / "static" / "help" / "demos"
demo = lambda n: json.loads((DEMOS / f"{n}.json").read_text())      # noqa: E731

# Lines that run right down under the words, in the ink the words are in: three uprights to the paper's foot, and a shape over them.
DOWN = lambda c, w=7: [line(c, (.2, .2), (.5, .1), (.8, .2), (.8, .5), (.5, .6), (.2, .5), (.2, .2), size=w), line(c, (.3, .55), (.3, .99), size=w), line(c, (.55, .6), (.55, .99), size=w), line(c, (.78, .5), (.78, .99), size=w)]      # noqa: E731
LOOPS = lambda c: [line(c, *[(.5 + .32 * (1 - k / 90) * (1 if k % 4 in (0, 1) else -1), .3 + .2 * (1 if k % 4 in (1, 2) else -1) * (1 - k / 90)) for k in range(60)], size=5), line(c, (.2, .6), (.8, .62), size=6)]      # noqa: E731

FULL = "() => { const b = [...document.querySelectorAll('.skribl-inline-full, #playerFullBtn, .full-btn')].find((e) => e.getClientRects().length); b.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = b.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }"
# (The whole screen's own. A post has a quiet line too, under its drawing: lib/quietline.js, verify_quietline.py. The screen's comes before it in the page.)
WORN = "() => { const f = document.querySelector('.own-ink:not(.is-quiet) .own-foot'); return !!f && f.getClientRects().length > 0 && getComputedStyle(f.parentElement).opacity === '1' && !!document.querySelector('.own-ink:not(.is-quiet) .own-hand').width; }"
SAYS = """() => { const f = document.querySelector('.own-foot'), b = [...document.querySelectorAll('.own-ink:not(.is-quiet) button')].filter((e) => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden');
  return { at: f.querySelector('.own-at').textContent, words: f.querySelector('.own-words').textContent, names: b.map((e) => e.getAttribute('aria-label') || e.textContent.trim()),
    small: b.map((e) => e.getBoundingClientRect()).filter((r) => r.width < 30 || r.height < 39).length, who: (document.querySelector('.own-ink .fb-who') || {}).textContent || '', old: [...document.querySelector('.player-bar.own-on').children].filter((e) => !e.classList.contains('own-foot') && e.getClientRects().length).length }; }"""
MID = "(q) => { const e = [...document.querySelectorAll(q)].find((x) => x.getClientRects().length); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }"
# The post's own player, or the words' where they are up.
ME = "const el = document.querySelector('.own-ink [data-skribl-inline], .post-page [data-skribl-inline]'), m = el && el._skriblInline, P = m && m.up ? m.up() : m;"
HELD = "async (f) => { " + ME + " P.pause(); P.seek(P.state().totalMs * f); await new Promise((ok) => setTimeout(ok, 60)); P.pause(); }"
STATE = "() => { " + ME + " const s = P.state(); return { playing: s.state === 'playing', f: s.elapsedMs / s.totalMs, rate: P.rate(), loop: P.looping(), T: s.totalMs }; }"
OPEN = "() => (document.querySelector('.own-line') ? 1 : 0)"
WAKE = "() => document.querySelector('.own-ink').dispatchEvent(new PointerEvent('pointermove', { bubbles: true, pointerType: 'mouse', clientX: 20 + Math.random() * 300, clientY: 200 + Math.random() * 90 }))"


def go(s, pid, at=None):
    """Somebody on a post's page who presses its four corners, as a finger or a mouse does; held at `at` of the way."""
    s.pg.goto(BASE + "/p/" + pid)
    s.pg.wait_for_function("() => document.documentElement.classList.contains('skribl-postfull') && !!(document.querySelector('.post-page [data-skribl-inline]') || {})._skriblInline && !!document.querySelector('.skribl-inline-full').getClientRects().length")
    s.pg.evaluate("() => SkriblImmersive.warm()")      # (as an idle moment does, a second and a half on: part 6)
    s.pg.wait_for_function("() => !!window.SkriblOwnInk")
    press(s, s.pg.evaluate(FULL))
    s.pg.wait_for_function(WORN)
    if at is not None:
        hold(s, at)
    return s


def press(s, xy):
    (s.pg.touchscreen.tap if s.touch else s.pg.mouse.click)(*xy)


def hold(s, at):
    s.pg.evaluate(HELD, at)
    s.pg.wait_for_timeout(120)
    s.pg.evaluate(WAKE)
    s.pg.wait_for_timeout(420)


def tap(s, q):
    xy = s.pg.evaluate(MID, q)
    assert xy, q + " is not there to press"
    press(s, xy)


def shot(s, clip=None):
    return Image.open(io.BytesIO(s.pg.screenshot(**({"clip": clip} if clip else {})))).convert("RGB")


rgb = lambda t: [round(float(x)) for x in re.findall(r"[\d.]+", t)[:3]]      # noqa: E731
INKS = "() => ['.own-at', '.own-words', '.own-go', '.full-exit'].map((q) => { const e = document.querySelector('.own-ink ' + q); return getComputedStyle(e).color; })"


def reads(s, q):
    """A word as it is PAINTED: its letters, found by taking them away, and the worst of what is painted within 2px round them."""
    box = s.pg.evaluate("(q) => { const r = document.querySelector(q).getBoundingClientRect(); return { x: Math.floor(r.left) - 4, y: Math.floor(r.top) + 6, width: Math.ceil(r.width) + 8, height: Math.ceil(r.height) - 12 }; }", q)
    a = shot(s, box)
    s.pg.add_style_tag(content=f"{q}, {q} * {{ -webkit-text-fill-color: transparent !important; }} {q} svg {{ visibility: hidden; }}")
    b = shot(s, box)
    s.pg.evaluate("() => document.head.lastElementChild.remove()")
    w, h = a.size
    A, B = a.load(), b.load()
    ink = rgb(s.pg.evaluate("(q) => getComputedStyle(document.querySelector(q)).color", q))
    on = [(x, y) for y in range(h) for x in range(w) if sum(abs(i - j) for i, j in zip(A[x, y], ink)) < 24 and sum(abs(i - j) for i, j in zip(A[x, y], B[x, y])) > 60]
    worst = 99.0
    for x, y in on[::3]:
        for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4)):
            if 0 <= x + dx < w and 0 <= y + dy < h:
                worst = min(worst, contrast(ink, B[x + dx, y + dy]))
    return round(worst, 2), len(on)


with sync_playwright() as pw:
    b = getattr(pw, R.engine).launch()

    @R.part(1)
    def _():
        purple, _s = post("Down", lines=DOWN("#111111"), size=TALL, ground="#9861fd")
        night, _s = post("Night", lines=DOWN("#c9bcff"), size=TALL, ground="#17131f")
        flower, _s = post("Yellow", lines=[*LOOPS("#ffc928"), *DOWN("#2f8f4e", 6)[1:3]], size=TALL, ground="#ffffff")
        pale, _s = post("Only yellow", lines=LOOPS("#ffe14a"), size=TALL, ground="#ffffff")
        pic, _s = post("On a photo", lines=LOOPS("#20140c"), size=TALL, photo=photo())
        s = See(b, owner, **OWNER_PHONE)
        def ends(s):      # played to its end, as somebody watching has it
            s.pg.evaluate("() => { " + ME + " P.seek(P.state().totalMs - 120); P.play(); }")
            s.pg.wait_for_function("() => document.querySelector('.own-ink .db-end.is-up')")
            s.pg.evaluate(WAKE)
            s.pg.wait_for_timeout(900)
        for pid, want, what in ((purple, [17, 17, 17], "black on purple"), (night, [201, 188, 255], "lilac on a night paper")):
            go(s, pid, 1)
            inks = [rgb(c) for c in s.pg.evaluate(INKS)]
            check(f"{what}: every word and mark is in the drawing's own ink", all(c == want for c in inks), f"{inks}")
            got = {q: reads(s, ".own-foot " + q) for q in (".own-at", ".own-words")}
            check(f"{what}: its words read on what is painted round their letters, the drawing's own lines running under them (4.5:1 or more)", all(v[0] >= 4.5 and v[1] > 40 for v in got.values()), f"{got}")
        go(s, flower, 1)
        g = rgb(s.pg.evaluate(INKS)[1])
        check("a yellow that can't be read on white gives way to the green beside it, made no more than a little deeper", g[1] > g[0] + 40 and g[1] > g[2] + 30 and contrast(g, (255, 255, 255)) >= 4.5 and g[1] > 110, f"{g}")
        v = reads(s, ".own-foot .own-words")
        check("...and reads over the green line that runs under it", v[0] >= 4.5, f"{v}")
        go(s, pale, 1)
        d = rgb(s.pg.evaluate(INKS)[1])
        check("where yellow is all there is, its color taken right down: near black, and never the mud between", contrast(d, (255, 255, 255)) >= 9, f"{d}")
        # every color the Pad has and a few a person may mix, each on a dozen papers, a middling grey and a red among them
        pal = sorted(set(re.findall(r"#[0-9a-f]{6}", (ROOT / "skribl" / "static" / "lib" / "palette.js").read_text().lower()))) + ["#0000ff", "#ff0000", "#00ff00", "#ffff00", "#00ffff", "#ff00ff", "#ffa500"]
        every = s.pg.evaluate("([P, I]) => { const h = (t) => [1, 3, 5].map((i) => parseInt(t.slice(i, i + 2), 16)), out = []; for (const p of P) for (const c of I) out.push([p, c, SkriblOwnInk.inkOn(h(p), [h(c)]).map(Math.round)]); return out; }", [["#ffffff", "#f6f2ea", "#17131f", "#000000", "#9861fd", "#cdebd3", "#9fd0ff", "#ffc2d9", "#ffd166", "#123a5c", "#c43b3b", "#808080"], pal])
        least = min((contrast(v, tuple(int(q[i:i + 2], 16) for i in (1, 3, 5))), q, c, v) for q, c, v in every)
        check("whatever the ink and whatever the paper, what it comes to can be read on it (4.5:1)", len(every) > 150 and least[0] >= 4.5, f"{len(every)} pairs, the least {least}")
        kept = next(v for q, c, v in every if q == "#123a5c" and c == "#7c5cff")
        check("...a violet on sea blue made paler is a violet still, and not a white", kept[2] - kept[0] > 60 and kept[2] - kept[1] > 60, str(kept))
        go(s, pic, 1)
        p = rgb(s.pg.evaluate(INKS)[1])
        v = reads(s, ".own-foot .own-words")
        check("on a photo they are in the photo's own light, and read on it", contrast(p, (0, 0, 0)) > 15 and v[0] >= 4.5, f"{p} {v}")
        check("...with no gap cut round a word that reads without one", s.pg.evaluate("() => getComputedStyle(document.querySelector('.own-words')).getPropertyValue('--own-gap').trim()") == "transparent")
        look = s.pg.evaluate("""() => { const all = [...document.querySelectorAll('.own-foot, .own-foot *, .own-ink .full-exit, .own-ink .full-exit *, .own-ink .fb-who, .own-ink .fb-who *')].filter((e) => e.getClientRects().length), bad = [];
          for (const e of all) { const c = getComputedStyle(e), blur = (t) => (t.match(/-?[\\d.]+px/g) || []).filter((_, i) => i % 3 === 2).some((v) => parseFloat(v) > 0);
            if (c.textShadow !== 'none' && blur(c.textShadow)) bad.push(['soft letters', e.className]); if ((c.backdropFilter || 'none') !== 'none' || c.filter !== 'none') bad.push(['glass', e.className]); if (c.boxShadow !== 'none') bad.push(['shadow', e.className]);
            if (!/rgba\\(0, 0, 0, 0\\)|transparent/.test(c.backgroundColor)) bad.push(['filled', e.className]); } return bad; }""")
        check("nothing round the drawing is glass, or has a shadow, or a blur in it, or is filled", not look, str(look[:4]))
        ends(s)
        dk = s.pg.evaluate("() => { const e = document.querySelector('.own-ink .db-go'), c = getComputedStyle(e), r = e.getBoundingClientRect(), l = document.querySelector('.own-line').getBoundingClientRect(); return [c.backgroundColor, c.color, r.top > l.top + 32, innerWidth - r.right, getComputedStyle(document.querySelector('.own-ink .db-again')).display]; }")
        check("but for Draw back, all ink, in the corner under the line", contrast(rgb(dk[0]), rgb(dk[1])) >= 4.5 and rgb(dk[0]) == p and dk[2] and 18 <= dk[3] <= 26 and dk[4] == "none", str(dk))
        # from Home, a card's drawing watched to its end there first: what its host measured for the pill, from the old band, is written on it by then
        s.pg.goto(BASE + "/")
        card = f'article.post-card[data-post="{purple}"]'
        s.pg.wait_for_function("(q) => !!(document.querySelector(q + ' [data-skribl-inline]') || {})._skriblInline", arg=card)
        s.pg.evaluate("(q) => document.querySelector(q + ' [data-skribl-inline]').scrollIntoView({ block: 'center', behavior: 'instant' })", card)
        press(s, s.pg.evaluate(MID, card + " [data-skribl-inline]"))
        s.pg.wait_for_function("(q) => document.querySelector(q + ' [data-skribl-inline]')._skriblInline.state().state === 'playing'", arg=card)
        s.pg.evaluate("(q) => { const P = document.querySelector(q + ' [data-skribl-inline]')._skriblInline; P.setLoop(false); P.seek(P.state().totalMs - 120); P.play(); }", card)
        s.pg.wait_for_selector(card + " .db-end.is-up")
        s.pg.wait_for_timeout(300)
        press(s, s.pg.evaluate("(q) => { const b = document.querySelector(q + ' .skribl-inline-full'); b.scrollIntoView({ block: 'center', behavior: 'instant' }); const r = b.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", card))
        s.pg.wait_for_function(WORN)
        s.pg.wait_for_timeout(500)
        dk = s.pg.evaluate("() => { const r = document.querySelector('.own-ink .db-go').getBoundingClientRect(), l = document.querySelector('.own-line').getBoundingClientRect(); return [r.top - l.top - l.height / 2, innerWidth - r.right, innerHeight - r.bottom]; }")
        check("...and from a card on Home whose drawing had ended there already, in that corner too", dk[0] > 20 and abs(dk[1] - 22) <= 1 and 12 <= dk[2] <= 60, str(dk))
        s.close()
        s = See(b, owner, **OWNER_PHONE, color_scheme="dark")
        go(s, purple, 1)
        inks = [rgb(c) for c in s.pg.evaluate(INKS)]
        check("on a dark page the same: it is the drawing's ink, and never the page's", all(c == [17, 17, 17] for c in inks), f"{inks}")
        s.close()

    @R.part(2)
    def _():
        pid, _s = post("Loops", lines=LOOPS("#1f1b2e"), size=TALL, ground="#f6f2ea", pace=70)
        s = See(b, owner, **OWNER_PHONE)
        go(s, pid, .6)
        box = s.pg.evaluate("() => { const r = document.querySelector('.own-line').getBoundingClientRect(); return { x: r.left, y: r.top, width: r.width, height: r.height }; }")
        D = 2

        def rows(im, x):      # how many dots of a column are not paper, down to the words under it
            return sum(1 for y in range(54 * D) if sum(abs(i - j) for i, j in zip(im.getpixel((x, y)), (246, 242, 234))) > 40)

        def shade(at=.68):      # what is still to come, as it is painted: the deepest of it, in columns of its own, and down to the words under it
            im = shot(s, box)
            return [min(sum(im.getpixel((x, y))) / 3 for y in range(54 * D)) for x in range(round(im.width * at), im.width - 24)]
        rest = shot(s, box)
        xs = [20, rest.width // 4, rest.width // 2 - 20, round(rest.width * .8), rest.width - 20]
        check("the hand's movement is worked out before a finger asks for it", s.pg.evaluate("() => document.querySelector('.own-foot')._skOwn.state().ready"))
        check("at rest the line is a plain one, 2px from end to end", all(3 <= rows(rest, x) <= 5 for x in xs), f"{[rows(rest, x) for x in xs]} dots, at two to a px")
        before = shade()
        s.pg.evaluate("""() => { const L = document.querySelector('.own-line'), r = L.getBoundingClientRect(), cv = document.querySelector('.own-hand'); window.ROWS = []; window.FIN = (t, f, dy) => L.dispatchEvent(new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 9, pointerType: 'touch', isPrimary: true, clientX: r.left + f * r.width, clientY: r.top + r.height / 2 + (dy || 0) }));
          const tall = () => { const g = cv.getContext('2d'), d = g.getImageData(0, 0, cv.width, cv.height).data, w = cv.width; let top = 1e9, foot = -1; for (let y = 0; y < cv.height; y++) for (let x = 0; x < w; x += 3) if (d[(y * w + x) * 4 + 3] > 120 && d[(y * w + x) * 4] < 120) { if (y < top) top = y; if (y > foot) foot = y; } return (foot - top) / (cv.height / L.clientHeight); };
          window.WATCH = (ms) => new Promise((ok) => { const out = [], t0 = document.timeline.currentTime; (function f() { out.push([Math.round(document.timeline.currentTime - t0), tall()]); if (document.timeline.currentTime - t0 < ms) requestAnimationFrame(f); else ok(out); })(); }); }""")
        up = s.pg.evaluate("async () => { const w = WATCH(500); FIN('pointerdown', .3); for (let i = 1; i < 20; i++) { await new Promise(requestAnimationFrame); FIN('pointermove', .3 + i * .01); } return w; }")
        long = [0] + [b1[0] - a1[0] for a1, b1 in zip(up, up[1:])]      # (each step judged for a frame of ordinary length: what is read at one was painted in the one before)
        grew = [(up[i][1] - up[i - 1][1]) * min(1, 17 / max(1, long[i], long[i - 1])) for i in range(1, len(up))]
        s.pg.wait_for_timeout(250)
        q = s.pg.evaluate("() => { const o = (q) => +getComputedStyle(document.querySelector('.own-ink ' + q)).opacity, t = document.querySelector('.own-line .rl-bubble'), r = t.getBoundingClientRect(), l = document.querySelector('.own-line').getBoundingClientRect(); return { aside: ['.own-at', '.own-words', '.own-row', '.full-exit', '.fb-who'].map(o), clock: t.textContent, shown: getComputedStyle(t).opacity, over: l.top + l.height / 2 - r.bottom, in: r.left >= 0 && r.right <= innerWidth }; }")
        f = s.pg.evaluate(STATE)["f"]
        check("a finger on it opens it, by degrees: into something the height of a hand's writing", up[-1][1] > 22 and up[0][1] < 14 and max(grew) < 15 and sum(1 for _, v in up if up[0][1] + 3 < v < up[-1][1] - 3) >= (2 if sorted(long)[len(long) // 2] < 30 else 1), f"{[round(v) for _, v in up][:14]}, the largest step {max(grew):.1f}px")
        check("...the drawing goes with the finger", abs(f - .49) < .02, f"{f:.3f} of the way for .49")
        check("...everything but the line and its clock steps aside", all(v < .05 for v in q["aside"]), str(q["aside"]))
        check("...and the artist's clock rides 56px over the finger, on the screen", q["shown"] == "1" and re.match(r"\d+:\d\d", q["clock"]) and abs(q["over"] - 56) <= 2 and q["in"], str(q))
        cut = s.pg.evaluate("() => { const c = document.querySelector('.own-hand'), g = c.getContext('2d'), n = (y) => { const d = g.getImageData(0, y, c.width, 1).data; let k = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 40) k++; return k; }; return [n(0), n(c.height - 1)]; }")
        check("...and is not cut off at its top or its foot", cut == [0, 0], str(cut))
        open_ = shade(.54)      # (from just past the finger: where its loops are, and cross)
        s.pg.evaluate("async () => { FIN('pointerup', .49); }")
        s.pg.wait_for_timeout(900)
        s.pg.evaluate(WAKE)
        s.pg.wait_for_timeout(350)
        hold(s, .6)
        after, shut = shade(), shot(s, box)
        check("let go, it is the plain line again", all(3 <= rows(shut, x) <= 5 for x in xs), f"{[rows(shut, x) for x in xs]}")
        one = lambda v: (min(v), max(v))      # noqa: E731
        check("what is still to come is one shade: as the line shuts no darker than it was, and open with no beads in it", abs(one(before)[0] - one(after)[0]) < 3 and abs(one(before)[1] - one(after)[1]) < 3 and one(open_)[0] > one(before)[0] - 12,
              f"shut {one(before)}, open {one(open_)}, shut again {one(after)}")
        back = s.pg.evaluate("() => ['.own-at', '.own-words', '.own-row', '.full-exit', '.fb-who'].map((q) => +getComputedStyle(document.querySelector('.own-ink ' + q)).opacity)")
        check("...and all that stepped aside is back", all(v > .95 for v in back), str(back))
        # a page that is held up in the middle of it
        held_ = s.pg.evaluate("async () => { const me = document.querySelector('.own-foot')._skOwn, raf = () => new Promise(requestAnimationFrame); FIN('pointerdown', .5); await raf(); await raf(); const a = me.state().open, t = performance.now(); while (performance.now() - t < 170); await raf(); const b = me.state().open; FIN('pointerup', .5); return [a, b]; }")
        check("a page held up for a sixth of a second as it opens: it goes on from where it was, and never jumps to catch up", 0 < held_[0] < .4 and held_[1] - held_[0] < .3, f"{held_[0]:.2f} then {held_[1]:.2f}")
        s.pg.wait_for_timeout(700)
        # fine: the finger up off the line, and the same movement goes half as far
        fine = s.pg.evaluate("async () => { " + ME + " const f = () => P.state().elapsedMs / P.state().totalMs; FIN('pointerdown', .5); FIN('pointermove', .5, -90); const a = f(); FIN('pointermove', .7, -90); const b = f(), t = document.querySelector('.own-line .rl-bubble').textContent; FIN('pointerup', .7, -90); return [a, b, t]; }")
        check("slid up off it, the same movement goes half as far, and it says so", abs(fine[1] - fine[0] - .1) < .015 and "fine" in fine[2], str(fine))
        # the drawing itself
        s.pg.wait_for_timeout(700)
        hold(s, .5)
        on = s.pg.evaluate("""async () => { const c = document.querySelector('.own-ink .skribl-inline-canvas'), ev = (t, x) => c.dispatchEvent(new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: x, clientY: 300 })); ev('pointerdown', 120); for (let x = 124; x < 230; x += 6) { ev('pointermove', x); await new Promise(requestAnimationFrame); }
          await new Promise((ok) => setTimeout(ok, 350)); const t = document.querySelector('.own-line .rl-bubble'), r = t.getBoundingClientRect(), out = [document.querySelector('.own-line').classList.contains('dragging'), getComputedStyle(t).opacity, 300 - r.bottom, +getComputedStyle(document.querySelector('.own-words')).opacity]; ev('pointerup', 230); return out; }""")
        check("a finger drawn across the drawing itself opens it too, the clock over that finger", on[0] and on[1] == "1" and 40 < on[2] < 80 and on[3] < .05, str(on))
        s.pg.wait_for_timeout(800)
        # sittings, a recolor, and the keys
        hold(s, .9)
        gaps = s.pg.evaluate("""() => { const o = [...document.querySelectorAll('.own-on .rl-scrub')].find((e) => e._skScrub && !e.classList.contains('own-line'))._skScrub.o; o.sittings = () => [.25, .5]; window.dispatchEvent(new Event('resize')); return new Promise((ok) => { document.querySelector('.own-ink').style.paddingRight = '1px'; setTimeout(() => { document.querySelector('.own-ink').style.paddingRight = ''; setTimeout(() => ok(1), 250); }, 120); }); }""")
        im = shot(s, box)
        at = [round(im.width * v) for v in (.25, .5)]
        check("a sitting's end is a break in the line", gaps and all(rows(im, x) == 0 for x in at) and all(rows(im, x + 16) > 2 for x in at), f"{[rows(im, x) for x in at]} dots there, {[rows(im, x + 16) for x in at]} beside")
        s.pg.evaluate("() => document.querySelector('.own-line').focus()")
        k0 = s.pg.evaluate(STATE)["f"]
        for _n in range(3):
            s.pg.keyboard.press("ArrowLeft")
        k1 = s.pg.evaluate(STATE)["f"]
        check("the keys move it", .03 < k0 - k1 < .1, f"{k0:.3f} then {k1:.3f}")
        s.close()
        rc, _s = post("Recolored", more=demo("recolor"), size=WIDE)
        s = See(b, owner, before=lambda s: s.ctx.add_init_script("matchMedia && 0"), **{**OWNER_PHONE, "reduced_motion": "reduce"})
        go(s, rc, .6)      # (its three come at .94 to .99 of the way: ahead, and out from under the dot that says where it is)
        s.pg.evaluate("() => { const L = document.querySelector('.own-line'), r = L.getBoundingClientRect(); window.EV = (t, f) => L.dispatchEvent(new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 9, pointerType: 'touch', isPrimary: true, clientX: r.left + f * r.width, clientY: r.top + r.height / 2 })); EV('pointerdown', .6); }")
        s.pg.wait_for_timeout(60)
        two = s.pg.evaluate("""() => { const c = document.querySelector('.own-hand'), L = document.querySelector('.own-line'), k = c.width / (L.clientWidth + 32), s = [...document.querySelectorAll('.own-on .rl-scrub')].find((e) => e._skScrub && !e.classList.contains('own-line'))._skScrub, h = (t) => [1, 3, 5].map((i) => parseInt(t.slice(i, i + 2), 16));
          return [document.querySelector('.own-foot')._skOwn.state().open, ...s.moments().map((m) => { const d = c.getContext('2d').getImageData(Math.round((m.f * L.clientWidth - 4) * k), 0, Math.round(40 * k), c.height).data, w = h(m.c).map((v, j) => v * .55 + [246, 242, 234][j] * .45); let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 250 && w.every((v, j) => Math.abs(v - d[i + j]) < 10)) n++; return n; })]; }""")
        check("a line that was given a new color is a dot of it, once the line is open; and under Reduce Motion the line is open at once", two[0] == 1 and len(two) == 4 and all(n >= 20 for n in two[1:]), f"open {two[0]}; how much of each new color is on it, where it was given: {two[1:]}")
        # a real hand's line, thick where it was slow and thin where it was quick, so in many pieces, and crossing itself: laid straight down pale it beads
        cat, _s = post("A cat", more=demo("cat"), size=WIDE)
        go(s, cat, .12)
        s.pg.evaluate("() => { const L = document.querySelector('.own-line'), r = L.getBoundingClientRect(); L.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true, pointerId: 9, pointerType: 'touch', isPrimary: true, clientX: r.left + .12 * r.width, clientY: r.top + r.height / 2 })); }")
        s.pg.wait_for_timeout(150)
        box = s.pg.evaluate("() => { const r = document.querySelector('.own-line').getBoundingClientRect(); return { x: r.left, y: r.top, width: r.width, height: r.height }; }")
        t_, im = s.pg.evaluate("() => { const t = document.querySelector('.own-foot')._skOwn.state().tones.foot; return [t.ink, t.paper]; }"), shot(s, box)
        want = sum(a_ * .36 + p_ * .64 for a_, p_ in zip(*t_)) / 3
        deep = [min(sum(im.getpixel((x, y))) / 3 for y in range(54 * D)) for x in range(round(im.width * .25), im.width - 16)]
        check("...on a line of many thicknesses that crosses itself, too: no darker anywhere than its one pale shade", min(deep) > want - 12 and sum(1 for v in deep if v < want + 30) > len(deep) * .7, f"the deepest {min(deep):.0f} of {want:.0f}, over {len(deep)} columns")
        s.close()

    @R.part(3)
    def _():
        import struct
        import wave
        import base64
        raw = io.BytesIO()
        with wave.open(raw, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(8000)
            w.writeframes(b"".join(struct.pack("<h", 5000 if i // 20 % 2 else -5000) for i in range(48000)))
        song = {"data": "data:audio/wav;base64," + base64.b64encode(raw.getvalue()).decode(), "name": "a.wav", "start": 0, "end": 6, "duration": 6}
        d = drawing(lines=LOOPS("#1f1b2e"), size=TALL, pace=60, rest=6000)
        d["frames"][0]["music"] = d["music"] = song
        from namesite import Asks
        pid = Asks(juno).post("/posts", {"words": "With a song", "payload": d})["post"]
        s = See(b, owner, **OWNER_PHONE)
        go(s, pid, .3)
        v = s.pg.evaluate(SAYS)
        check("it says where you are, how it was made and how fast it is watched, who drew it; and the band it reads is not seen", re.match(r"\d:\d\d$", v["at"]) and re.match(r"Drawn in \d+ (sec|min) · watching at 1×$", v["words"]) and "Juno Park" in v["who"] and v["old"] == 0, str(v))
        LONG = """async (made) => { const s = [...document.querySelectorAll('.own-on .rl-scrub')].find((e) => e._skScrub && !e.classList.contains('own-line'))._skScrub; window.MAP = window.MAP || s.o.map; s.o.map = made ? () => (ms) => ms * 1700 : MAP; const d = document.querySelector('.own-on .replay-line .rl-drawn'); window.MADE = window.MADE || d.innerHTML;
          d.innerHTML = made ? '<span class="rl-m">Drawn in </span><b>' + made[0] + '</b><span class="rl-m"> over ' + made[1] + '</span><span class="rl-m"> · </span>' : MADE; await new Promise((k) => setTimeout(k, 350)); document.querySelector('.own-at').textContent = made ? '12:45:09' : document.querySelector('.own-at').textContent;
          const q = (e) => document.querySelector('.own-foot ' + e).getBoundingClientRect(), a = q('.own-at'), w = q('.own-words'), m = q('.own-row'), l = q('.own-track'); return [document.querySelector('.own-words').textContent, w.top - a.top, w.left - a.right, document.querySelector('.own-foot').getBoundingClientRect().right - w.right, m.top - l.top, [...document.querySelectorAll('.own-words > *')].filter((e) => e.getClientRects().length).map((e) => e.textContent).join('')]; }"""
        fits = {}
        for wide in (402, 375, 320):
            s.pg.evaluate("(w) => { document.querySelector('.own-foot').style.width = w + 'px'; }", wide)
            s.pg.evaluate(LONG, None)
            fits[wide] = s.pg.evaluate(LONG, ["14 hr 52 min", "11 months"])
        s.pg.evaluate("() => { document.querySelector('.own-foot').style.width = ''; }")
        s.pg.evaluate(LONG, None)
        check("the longest words there are (a piece of many sittings) stand on one line beside the time at its widest, on three widths of phone, the number and the speed always among them",
              all(abs(f[1]) < 1 and f[2] >= 6 and abs(f[3] - 22) < 1 and abs(f[4] - 90) < 1 and "14 hr 52 min" in f[5] and "1×" in f[5] for f in fits.values()), json.dumps({k: [round(x) if isinstance(x, float) else x for x in f[1:]] for k, f in fits.items()}, ensure_ascii=False))
        check("each thing to press has a name, and room for a finger", {"Restart", "Play", "Loop", "Leave full screen"} <= set(v["names"]) and ("Mute" in v["names"] or "Unmute" in v["names"]) and v["small"] == 0, str(v["names"]))
        ring = s.pg.evaluate("() => [document.activeElement.className, document.activeElement.matches(':focus-visible')]")
        check("come to with a finger, the focus is on its Play and no ring is drawn", ring[0] == "own-go" and ring[1] is False, str(ring))
        tap(s, ".own-go")
        s.pg.wait_for_timeout(300)
        a = s.pg.evaluate(STATE)
        n1 = s.pg.evaluate("() => document.querySelector('.own-go').getAttribute('aria-label')")
        tap(s, ".own-go")
        s.pg.wait_for_timeout(200)
        c = s.pg.evaluate(STATE)
        check("Play plays, says Pause, and pauses", a["playing"] and n1 == "Pause" and not c["playing"] and c["f"] > .3, f"{a} {n1} {c}")
        tap(s, ".own-again")
        s.pg.wait_for_timeout(260)
        a = s.pg.evaluate(STATE)
        check("Restart plays it from the start", a["playing"] and a["f"] < .15, str(a))
        tap(s, ".own-loop")
        s.pg.wait_for_timeout(120)
        a, lit = s.pg.evaluate(STATE), s.pg.evaluate("() => [document.querySelector('.own-loop').getAttribute('aria-pressed'), getComputedStyle(document.querySelector('.own-loop'), '::after').content]")
        tap(s, ".own-loop")
        s.pg.wait_for_timeout(120)
        check("Loop loops it, with a dot under it, and lets it go again", a["loop"] and lit[0] == "true" and lit[1] == '""' and not s.pg.evaluate(STATE)["loop"], f"{a['loop']} {lit}")
        hold(s, .4)
        was = s.pg.evaluate("() => SkriblInline.soundOn()")
        tap(s, ".own-sound")
        s.pg.wait_for_timeout(150)
        now, top = s.pg.evaluate("() => SkriblInline.soundOn()"), s.pg.evaluate("() => { const r = document.querySelector('.own-sound').getBoundingClientRect(), x = document.querySelector('.own-ink .full-exit').getBoundingClientRect(); return [Math.round(r.top - x.top), Math.round(x.left - r.right)]; }")
        check("sound is at the top, beside the x, and turns on", was is False and now is True and top == [0, 0], f"{was} {now} {top}")
        tap(s, ".own-sound")
        tap(s, ".own-speed")
        s.pg.wait_for_timeout(350)
        o = s.pg.evaluate("() => { const t = (q) => [...document.querySelectorAll(q)].filter((e) => e.getClientRects().length).map((e) => e.textContent), p = document.querySelector('.own-picks').getBoundingClientRect(), a = document.querySelector('.own-at').getBoundingClientRect(); return { speeds: t('.own-picks button'), more: t('.own-more > *'), same: Math.abs(p.top - a.top), words: +getComputedStyle(document.querySelector('.own-words')).opacity, lit: document.querySelector('.own-picks [aria-pressed=true]').textContent }; }")
        check("its speed opens every speed in the words' own row, and under it what the song does, and that long pauses are skipped", o["speeds"] == ["¼×", "½×", "1×", "2×", "4×", "8×", "16×", "Fit"] and o["more"] == ["Song", "With the drawing", "Normal speed", "Long pauses skipped"] and o["same"] < 1 and o["words"] == 0 and o["lit"] == "1×", str(o))
        tap(s, '.own-picks [data-r="4"]')
        s.pg.wait_for_timeout(300)
        a, w, shut = s.pg.evaluate(STATE), s.pg.evaluate(SAYS)["words"], s.pg.evaluate("() => document.querySelector('.own-picks').hidden")
        check("one press picks and shuts: it is watched at 4×, and says so", a["rate"] == 4 and "4×" in w and shut, f"{a['rate']} {w} {shut}")
        tap(s, ".own-speed")
        s.pg.wait_for_timeout(200)
        s.pg.evaluate("() => document.activeElement.blur()")      # (the keys are nowhere: a Safari gives them to no button that is pressed)
        s.pg.keyboard.press("Escape")
        s.pg.wait_for_timeout(200)
        e = s.pg.evaluate("() => [(document.querySelector('.own-picks') || {}).hidden, !!document.querySelector('.own-ink:not(.is-quiet)')]")
        assert e[1], "Escape has shut the whole screen"
        tap(s, ".own-speed")
        s.pg.wait_for_timeout(200)
        press(s, (200, 300))
        s.pg.wait_for_timeout(200)
        check("Escape shuts the speeds and not the screen; so does a press anywhere else", e == [True, True] and s.pg.evaluate("() => document.querySelector('.own-picks').hidden"), str(e))
        hold(s, .5)
        tap(s, ".full-exit")
        s.pg.wait_for_timeout(400)
        left = s.pg.evaluate("""() => ({ own: [...document.querySelectorAll('.own-ink, .own-foot, .own-on')].filter((e) => !e.closest('.is-quiet')).length, css: [...document.querySelectorAll('.skfull-host, .skfull-host *')].filter((e) => /--own/.test(e.getAttribute('style') || '')).length, x: document.querySelector('.full-exit').innerHTML.includes('own-gap'),
          line: !!document.querySelector('.skribl-inline-line .rl-scrub').getClientRects().length, focus: document.activeElement.className })""")
        check("the x leaves, and nothing of it is left, and the focus is on the way in", left == {"own": 0, "css": 0, "x": False, "line": True, "focus": "skribl-inline-full"}, str(left))
        own = s.pg.evaluate("""async () => { """ + ME + """ const L = document.querySelector('.skribl-inline-line .own-line'), at = () => +L.getAttribute('aria-valuenow'), wait = (n) => new Promise((ok) => setTimeout(ok, n)); P.seek(P.state().totalMs * .8); await wait(120); const a = at();
          const c = document.querySelector('.post-page .skribl-inline-canvas'), y = c.getBoundingClientRect().top + 60, ev = (t, x) => c.dispatchEvent(new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: x, clientY: y })); ev('pointerdown', 260); for (let x = 250; x > 120; x -= 10) ev('pointermove', x); await wait(60);
          const out = [a, at(), L.classList.contains('dragging'), getComputedStyle(L.querySelector('.rl-bubble')).opacity]; ev('pointerup', 120); await wait(60); return [...out, L.classList.contains('dragging')]; }""")
        check("...and the post's line is its own again: it goes with the drawing, and with a finger drawn across it", abs(own[0] - 80) < 2 and own[1] < own[0] - .5 and own[2] and not own[4], str(own))
        s.close()
        quiet, _s = post("No song", lines=LOOPS("#1f1b2e"), size=TALL)
        s = See(b, owner, **OWNER_PHONE)
        go(s, quiet, .5)
        check("a drawing with no song has no sound to press", not {"Mute", "Unmute"} & set(s.pg.evaluate(SAYS)["names"]), str(s.pg.evaluate(SAYS)["names"]))
        hold(s, 1)
        s.pg.evaluate("() => { " + ME + " P.seek(P.state().totalMs - 120); P.play(); }")
        s.pg.wait_for_function("() => document.querySelector('.own-ink .db-end.is-up')")
        s.pg.wait_for_timeout(300)
        s.pg.evaluate(WAKE)
        s.pg.wait_for_timeout(500)
        tap(s, ".own-ink .db-go")
        s.pg.wait_for_timeout(900)
        check("Draw back at the end leaves the whole screen and opens what draws one", s.pg.evaluate("() => !document.querySelector('.own-ink:not(.is-quiet)')") and s.pg.evaluate("() => !!document.querySelector('iframe, .composer:not([hidden]), dialog[open]')"), s.pg.evaluate("() => document.querySelectorAll('iframe').length + ' frames'"))
        s.close()

    @R.part(4)
    def _():
        pid, _s = post("Long enough", lines=LOOPS("#1f1b2e"), size=TALL, pace=120)
        s = See(b, owner, **OWNER_PHONE)
        go(s, pid, .1)
        tap(s, ".own-go")
        s.pg.wait_for_function("() => document.querySelector('.own-ink').classList.contains('chrome-asleep')")
        s.pg.wait_for_timeout(600)
        seen = s.pg.evaluate("() => [+getComputedStyle(document.querySelector('.own-foot').parentElement).opacity, +getComputedStyle(document.querySelector('.own-ink .full-exit')).opacity, +getComputedStyle(document.querySelector('.own-ink .fb-who')).opacity]")
        check("left alone while it plays, all of it steps back and the drawing goes on", all(v < .02 for v in seen) and s.pg.evaluate(STATE)["playing"], str(seen))
        f0 = s.pg.evaluate(STATE)["f"]
        tap(s, ".own-again")
        s.pg.wait_for_timeout(450)
        a = s.pg.evaluate(STATE)
        check("a tap where Restart would be only brings it back: nothing is pressed that could not be seen", a["playing"] and a["f"] >= f0 > .03 and not s.pg.evaluate("() => document.querySelector('.own-ink').classList.contains('chrome-asleep')"), str(a))
        press(s, (200, 260))
        s.pg.wait_for_timeout(300)
        check("the next tap on the drawing waits", not s.pg.evaluate(STATE)["playing"])
        s.pg.wait_for_timeout(3200)
        check("...and paused, it stays", not s.pg.evaluate("() => document.querySelector('.own-ink').classList.contains('chrome-asleep')"))
        s.close()

    @R.part(5)
    def _():
        f = demo("flip-bounce")
        from namesite import Asks
        from PIL import Image as _I
        from namesite import url
        f.update(thumbnail=url(_I.new("RGB", (1200, 630), "#fff")), thumbnailLarge=url(_I.new("RGB", (1600, 1200), "#f6f2ea")))
        pid = Asks(juno).post("/posts", {"words": "Bounce", "payload": f})["post"]
        s = See(b, owner, **OWNER_PHONE)
        go(s, pid)
        s.pg.evaluate("() => { " + ME + " P.setLoop(true); P.play(); }")
        s.pg.wait_for_timeout(700)
        s.pg.evaluate(WAKE)
        s.pg.wait_for_timeout(300)
        box = s.pg.evaluate("() => { const r = document.querySelector('.own-line').getBoundingClientRect(); return { x: r.left, y: r.top, width: r.width, height: r.height }; }")
        ink = lambda im, y=None: sum(1 for x in range(im.width) if sum(abs(i - j) for i, j in zip(im.getpixel((x, y or im.height // 2)), (246, 242, 234))) > 300)      # noqa: E731
        runs = lambda im: sum(1 for x in range(im.width) if (sum(im.getpixel((x, im.height // 2))) < 600) and not (x and sum(im.getpixel((x - 1, im.height // 2))) < 600))      # noqa: E731
        two = [shot(s, box) for _n in range(3)]
        said = s.pg.evaluate(SAYS)
        check("a Flip going round: a dash for each of its pages, all whole, and nothing running along them", [runs(im) for im in two] == [10, 10, 10] and max(ink(im) for im in two) - min(ink(im) for im in two) <= 2 and said["at"] == "10 pages", f"{[runs(im) for im in two]} {[ink(im) for im in two]} {said['at']}")
        tap(s, ".own-speed")
        s.pg.wait_for_timeout(200)
        picks = s.pg.evaluate("() => [...document.querySelectorAll('.own-ink:not(.is-quiet) .own-picks button')].map((e) => e.textContent)")
        press(s, (200, 200))
        s.pg.wait_for_timeout(200)
        check("...watched at a speed, with no Fit, since it has no end to fit", said["words"].startswith("watching at 1×") and len(picks) >= 5 and "Fit" not in picks, f"{said['words']} {picks}")
        hold(s, .65)
        said = s.pg.evaluate(SAYS)
        im = shot(s, box)
        check("stopped, it says which page, and is whole as far as it", said["at"] == "Page 7 of 10" and ink(im) < ink(two[0]) - 60, f"{said['at']} {ink(im)} of {ink(two[0])}")
        # OF MANY PAGES: 24 have room between two, 60 a little, and 179 none. The line is there as they turn, whole as far as it has come, pale after that, and goes on; stopped, the same. (The
        # owner, of one of 179, on their phone: "It seems not show on flip unless paused". Each page's own piece laid the paper's color under it, 4px past both its ends, over the pages before
        # it: nothing was left but the dot. This had been looked at with ten.)
        paper = lambda im: im.getpixel((im.width // 2, im.height // 2 - 14 * im.width // 358))      # noqa: E731
        far = lambda im: [sum(abs(i - j) for i, j in zip(im.getpixel((x, im.height // 2)), paper(im))) for x in range(im.width)]      # noqa: E731

        def seen(im):
            """How much of the line there is to see, in hundredths: whole, and pale; and how far the whole of it goes."""
            v = far(im)
            whole, pale = [x for x, d in enumerate(v) if d > 260], [x for x, d in enumerate(v) if 50 < d <= 260]
            return round(100 * len(whole) / len(v)), round(100 * len(pale) / len(v)), round(100 * max(whole, default=0) / len(v)), round(100 * min(pale, default=0) / len(v))
        got = {}
        for n in (24, 60, 179):
            g = {**f, "frames": (f["frames"] * 20)[:n]}
            go(s, Asks(juno).post("/posts", {"words": f"{n} pages", "payload": g})["post"])
            s.pg.evaluate("() => { " + ME + " P.setLoop(true); P.seek(P.state().totalMs * .2); P.play(); }")
            s.pg.wait_for_timeout(300)
            s.pg.evaluate(WAKE)
            s.pg.wait_for_timeout(300)
            going = [seen(shot(s, box))]
            s.pg.wait_for_timeout(900)
            going += [seen(shot(s, box)), s.pg.evaluate(SAYS)["at"]]
            hold(s, .4)
            got[n] = [going, seen(shot(s, box)), s.pg.evaluate(SAYS)["at"]]
        full = lambda v, least: v[0] + v[1] >= least      # noqa: E731
        long_ = got[179]
        check("a Flip of many pages has its line as they turn and as it is stopped, all of it, however many there are", all(full(v, {24: 55, 60: 60, 179: 95}[n]) for n, q in got.items() for v in (q[0][0], q[0][1], q[1])), json.dumps(got))
        check("...and where it goes round in more than a moment it says how far it has come: whole so far and pale after that, further a second on", long_[0][0][1] > 20 and long_[0][1][2] > long_[0][0][2] + 3 and abs(long_[1][2] - 41) <= 4 and long_[1][1] > 50 and got[60][0][1][2] > got[60][0][0][2] and long_[0][2] == "179 pages" and long_[2] == "Page 72 of 179", json.dumps(got))
        s.close()

    @R.part(6)
    def _():
        pid, _s = post("Later", lines=LOOPS("#1f1b2e"), size=TALL)
        s = See(b, owner, **OWNER_PHONE)
        asked = []
        s.pg.on("request", lambda r: asked.append(r.url.split("/")[-1].split("?")[0]) if "ownink" in r.url else None)
        s.pg.goto(BASE + "/?feed=everyone", wait_until="load")      # (Home: a post's own page has a line open from the start that wears the same, and asks once the page is painted: verify_quietline 5)
        s.pg.wait_for_timeout(700)
        first = list(asked)
        with contextlib.suppress(Exception):
            s.pg.wait_for_function("() => !!window.SkriblOwnInk", timeout=8000)
        idle = sorted(asked)
        asked.clear()
        s.pg.goto(BASE + "/p/" + pid)
        s.pg.wait_for_function("() => !!document.querySelector('.is-quiet .own-hand')")
        for _n in range(2):
            press(s, s.pg.evaluate(FULL))
            s.pg.wait_for_function(WORN)
            tap(s, ".full-exit")
            s.pg.wait_for_timeout(400)
        check("neither of its files is in Home's first open; they come by themselves once it is whole and idle, before anybody asks; and once a page", first == [] and idle == sorted(asked) == ["ownink.css", "ownink.js"], f"{first}, then {idle}, then {asked}")
        s.close()
        s = See(b, owner, **OWNER_PHONE)
        asked.clear()
        s.pg.on("request", lambda r: asked.append(r.url.split("/")[-1].split("?")[0]) if "ownink" in r.url else None)
        s.pg.goto(BASE + "/skribl-pad")
        s.pg.wait_for_function("() => typeof playBtn !== 'undefined' && !!playBtn && document.readyState === 'complete'")
        s.pg.wait_for_timeout(2600)
        still_ = list(asked)
        s.pg.set_input_files("#draftInput", files=[{"name": "a.skribl", "mimeType": "application/json", "buffer": json.dumps(demo("cat")).encode()}])
        s.pg.wait_for_function("() => strokes.length > 300")
        s.pg.wait_for_timeout(300)
        s.pg.evaluate("() => playBtn.click()")
        with contextlib.suppress(Exception):
            s.pg.wait_for_function("() => !!window.SkriblOwnInk", timeout=8000)
        check("...in the Pad, where the hand comes first, they come as a drawing plays and not before", still_ == [] and sorted(asked) == ["ownink.css", "ownink.js"], f"{still_} then {asked}")
        s.close()
        for what, never in (("can't be had", True), ("is slow", False)):
            s = See(b, owner, **OWNER_PHONE)
            held = Held(s.pg, "**/ownink.js*", never=never)
            s.pg.goto(BASE + "/p/" + pid, wait_until="domcontentloaded")
            s.pg.wait_for_function("() => document.documentElement.classList.contains('skribl-postfull') && !!(document.querySelector('.post-page [data-skribl-inline]') || {})._skriblInline && getComputedStyle(document.querySelector('.post-page .skribl-inline-full')).visibility === 'visible'")      # (the post's own line waits for the same file, four seconds of it at the most)
            press(s, s.pg.evaluate(FULL))
            s.pg.wait_for_timeout(250)
            early = s.pg.evaluate("() => getComputedStyle(document.querySelector('.skfull-host > .player-bar')).opacity")
            s.pg.wait_for_timeout(1100)
            s.pg.evaluate("() => { " + ME + " P.pause(); }")
            s.pg.wait_for_timeout(300)
            there = s.pg.evaluate("() => { const b = document.querySelector('.skfull-host > .player-bar'), p = b.querySelector('.player-btn.primary'), r = p.getBoundingClientRect(); return [getComputedStyle(b).opacity, p.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2)), !!document.querySelector('.own-ink:not(.is-quiet)')]; }")
            tap(s, ".skfull-host > .player-bar .player-btn.primary")
            s.pg.wait_for_timeout(250)
            plays = s.pg.evaluate(STATE)["playing"]
            check(f"where its file {what}, the band that was there is there within a second, and works", there == ["1", True, False] and plays and (never or early in ("0", "1") and float(early) < .01), f"{early} {there} {plays}")
            if not never:
                held.go()
                s.pg.wait_for_timeout(500)
                check("...and nothing changes under somebody's finger when the file comes after all", not s.pg.evaluate("() => !!document.querySelector('.own-ink:not(.is-quiet)')"))
            s.close()

    @R.part(7)
    def _():
        pid, sid = post("A link", lines=LOOPS("#1f1b2e"), size=TALL, ground="#cdebd3")
        s = See(b, None, **OWNER_PHONE)
        s.pg.goto(BASE + "/s/" + sid)
        s.pg.wait_for_function("() => typeof strokes !== 'undefined' && strokes.length > 0 && !document.getElementById('playerFullBtn').hidden")
        s.pg.wait_for_timeout(300)
        under = s.pg.evaluate("() => { const r = document.getElementById('playerBar').parentElement.id; return [r, getComputedStyle(document.getElementById('playerPlayBtn')).backgroundColor]; }")
        tap(s, "#playerPlayBtn")
        s.pg.wait_for_timeout(300)
        tap(s, "#playerFullBtn")
        s.pg.wait_for_function(WORN)
        tap(s, ".own-go")
        s.pg.wait_for_timeout(400)
        v, disc = s.pg.evaluate(SAYS), s.pg.evaluate("() => [...document.querySelectorAll('.tap-paused')].some((e) => e.getClientRects().length && getComputedStyle(e).opacity !== '0')")
        check("a link's page wears it too; and paused, nothing stands on the drawing", re.match(r"Drawn in .* watching at 1×", v["words"]) and {"Restart", "Play", "Loop", "Leave full screen"} <= set(v["names"]) and not disc, f"{v} {disc}")
        g = rgb(s.pg.evaluate(INKS)[1])
        check("...in that drawing's ink", g == [31, 27, 46], str(g))
        tap(s, ".full-exit")
        s.pg.wait_for_timeout(500)
        left = s.pg.evaluate("() => [document.getElementById('playerBar').parentElement.id, getComputedStyle(document.getElementById('playerPlayBtn')).backgroundColor, document.querySelectorAll('.own-foot, .own-ink').length, document.activeElement.id, !!document.querySelector('#playerBar .rl-scrub').getClientRects().length]")
        check("...and leaving puts its bar back under the drawing, as it was, the focus on the way in", left == [*under, 0, "playerFullBtn", True], f"{under} then {left}")
        MOVES = "async (q) => { const at = () => parseFloat(document.querySelector(q).style.left || document.querySelector(q).style.width) || 0, a = at(); await new Promise((ok) => setTimeout(ok, 700)); return [a, at()]; }"
        s.pg.evaluate("() => { const e = document.getElementById('playerPlayBtn'); if (e.getAttribute('aria-label') === 'Play') e.click(); }")
        s.pg.wait_for_timeout(150)
        m = s.pg.evaluate(MOVES, "#playerBar .rl-head")
        check("...and its own line goes with the drawing again", m[1] > m[0] + .5, str(m))
        s.close()
        for name, where, play, cv in (("the Pad", "/skribl-pad", "() => playBtn.click()", "#canvas"), ("Flip", "/flip", "() => playBtn.click()", "#pad")):
            s = See(b, owner, **OWNER_PHONE)
            s.pg.goto(BASE + where)
            s.pg.wait_for_function("() => typeof playBtn !== 'undefined' && !!playBtn && document.readyState === 'complete'")
            s.pg.wait_for_timeout(500)
            s.pg.set_input_files("#draftInput", files=[{"name": "a.skribl", "mimeType": "application/json", "buffer": json.dumps(demo("flip-bounce" if where == "/flip" else "cat")).encode()}])
            s.pg.wait_for_function("() => frames.length === 10" if where == "/flip" else "() => strokes.length > 300")
            s.pg.wait_for_timeout(500)
            s.pg.evaluate(play)
            s.pg.wait_for_function("() => [...document.querySelectorAll('.full-btn')].some((e) => e.getClientRects().length)")
            s.pg.wait_for_timeout(300)
            press(s, s.pg.evaluate(FULL))
            s.pg.wait_for_function(WORN)
            s.pg.evaluate(WAKE)
            s.pg.wait_for_timeout(300)
            a = s.pg.evaluate(SAYS)
            tap(s, ".own-go")
            s.pg.wait_for_timeout(350)
            c = s.pg.evaluate(SAYS)
            check(f"{name} wears it: Play and pause are its own, and it says what it did", {"Restart", "Pause", "Leave full screen"} <= set(a["names"]) and "Play" in c["names"] and "watching at" in c["words"] and s.pg.evaluate("() => playPaused === true"), f"{a} {c}")
            if where == "/flip":
                s.pg.evaluate("() => scrubToPage(3)")      # (wherever it was paused, there are pages after it)
                s.pg.wait_for_timeout(150)
            f0 = s.pg.evaluate("() => document.querySelector('.own-line').getAttribute('aria-valuenow')")
            s.pg.evaluate("(q) => { const c = document.querySelector(q), ev = (t, x) => c.dispatchEvent(new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: x, clientY: 300 })); ev('pointerdown', 120); for (let x = 126; x < 260; x += 8) ev('pointermove', x); window.LIFT = () => ev('pointerup', 260); }", cv)
            s.pg.wait_for_timeout(420)
            on = s.pg.evaluate("() => [document.querySelector('.own-line').classList.contains('dragging'), getComputedStyle(document.querySelector('.own-line .rl-bubble')).opacity, document.querySelector('.own-line .rl-bubble').textContent, document.querySelector('.own-line').getAttribute('aria-valuenow')]")
            s.pg.evaluate("() => LIFT()")
            s.pg.wait_for_timeout(500)
            check(f"{name}: a finger across the drawing moves it, the line open, and the clock said", on[0] and on[1] == "1" and re.match(r"Page \d+ of 10" if where == "/flip" else r"\d+:\d\d", on[2]) and on[3] != f0, f"{f0} {on}")
            tap(s, ".own-again")
            s.pg.wait_for_timeout(350)
            check(f"{name}: Restart plays it from the start", s.pg.evaluate("() => playing && !playPaused") and int(s.pg.evaluate("() => document.querySelector('.own-line').getAttribute('aria-valuenow')")) < 60, s.pg.evaluate("() => document.querySelector('.own-line').getAttribute('aria-valuenow')"))
            s.pg.evaluate(WAKE)
            tap(s, ".full-exit")
            s.pg.wait_for_timeout(450)
            left = s.pg.evaluate("() => [document.querySelectorAll('.own-foot, .own-ink, .watch-band').length, document.activeElement.className.split(' ')[0]]")
            check(f"{name}: leaving puts everything back", left == [0, "full-btn"], str(left))
            if where == "/flip":
                s.pg.evaluate("() => { if (!playing) play(); pausePlay(); scrubToPage(8); }")
                f0 = s.pg.evaluate("() => [idx, document.querySelector('#flipProgressFill').style.width]")
                s.pg.evaluate("(q) => { const c = document.querySelector(q), y = c.getBoundingClientRect().top + 120, ev = (t, x) => c.dispatchEvent(new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 4, pointerType: 'touch', isPrimary: true, clientX: x, clientY: y })); ev('pointerdown', 240); for (let x = 232; x > 150; x -= 8) ev('pointermove', x); ev('pointerup', 150); }", cv)
                s.pg.wait_for_timeout(200)
                f1 = s.pg.evaluate("() => [idx, document.querySelector('#flipProgressFill').style.width]")
                check("Flip: and a finger across the page turns its pages again, its own line with them", f0[0] != f1[0] and f0[1] != f1[1], f"{f0} then {f1}")
            else:
                s.pg.evaluate("() => { if (!playing) playBtn.click(); }")
                s.pg.wait_for_timeout(200)
                m = s.pg.evaluate(MOVES, "#playScrub .rl-head")
                check("the Pad: and its own line goes with the drawing again", m[1] > m[0] + .5, str(m))
            s.close()

    @R.part(8)
    def _():
        pen = Pen(b)
        words = pen.write("Turn left\nhere.", {"style": "script"}, size=TALL, ground="#9861fd")
        pen.close()
        SEEN = "() => { const o = (q) => +getComputedStyle(document.querySelector('.own-ink ' + q)).opacity, g = document.querySelector('.own-go').getBoundingClientRect(), h = document.elementFromPoint(g.left + g.width / 2, g.top + g.height / 2); return [o('.own-foot'), o('.full-exit'), o('.fb-who'), h && h.closest('.own-foot') ? 1 : 0]; }"
        NAME = "() => { const n = document.querySelector('.own-ink [data-skribl-name] svg').getBoundingClientRect(), l = document.querySelector('.own-track').getBoundingClientRect(), x = n.left + n.width / 2, y = n.top + n.height / 2; return [x, y, l.top - n.bottom, !!document.elementFromPoint(x, y).closest('[data-skribl-name]')]; }"
        for way in ("ink", "evening"):
            pid, _s = post("Signed, " + way, bloob={**words, **({"comes": way} if way != "ink" else {})}, lines=LOOPS("#111111"), size=TALL, ground="#9861fd")
            s = See(b, owner, **OWNER_PHONE)
            go(s, pid)
            s.pg.evaluate("() => { " + ME + " P.setLoop(false); P.seek(P.state().totalMs - 150); P.play(); }")
            s.pg.wait_for_function("() => !document.querySelector('.own-ink:not(.is-quiet) [data-skribl-name]').classList.contains('is-away')")
            stir = s.pg.evaluate("async () => { const out = []; for (let i = 0; i < 40; i++) { out.push([!!document.querySelector('.own-ink .skribl-lift'), +getComputedStyle(document.querySelector('.own-foot')).opacity]); await new Promise((k) => setTimeout(k, 50)); } return out; }")
            check(f"{way}: the name's own stir, as the drawing ends, moves nothing round it", sum(1 for up, _o in stir if up) >= 5 and all(o > .99 for up, o in stir if up), f"{sum(1 for up, _o in stir if up)} moments of it, the least {min(o for _u, o in stir)}")
            s.pg.evaluate(WAKE)
            s.pg.wait_for_timeout(450)
            n = s.pg.evaluate(NAME)
            check(f"{way}: the name stands clear of the line, where it can be pressed", n[2] >= 2 and n[3], str(n))
            press(s, n[:2])
            s.pg.wait_for_function("() => !!document.querySelector('.own-ink .skribl-lift.is-way')")
            s.pg.wait_for_timeout(400)
            mid = [bool(s.pg.evaluate("() => !!document.querySelector('.own-ink .skribl-lift')")), s.pg.evaluate(SEEN)]
            check(f"{way}: while the words are on their way everything makes room for them, and none of it can be pressed", mid[0] and all(v < .05 for v in mid[1]), str(mid))
            s.pg.wait_for_function("() => !document.querySelector('.own-ink .skribl-lift')")
            s.pg.evaluate(WAKE)
            s.pg.wait_for_timeout(600)
            v, ink = s.pg.evaluate(SEEN), rgb(s.pg.evaluate(INKS)[1])
            at = {q: reads(s, q) for q in (".own-foot .own-words", ".own-ink .fb-who b")}
            check(f"{way}: they are there, and it is all back, and reads on what has come" + (", in the night's own light" if way == "evening" else ""), v == [1, 1, 1, 1] and all(t[0] >= 4.5 and t[1] > 40 for t in at.values()) and s.pg.evaluate(SAYS)["words"].startswith("Written in") and (way == "ink" or contrast(ink, (0, 0, 0)) > 14), f"{v} {ink} {at}")
            took, im = s.pg.evaluate("() => { const t = document.querySelector('.own-foot')._skOwn.state().tones; return [t.head.paper, t.foot.paper]; }"), shot(s)
            mid_ = lambda box: [sorted(v)[len(v) // 2] for v in zip(*im.crop(box).getdata())]      # noqa: E731
            lies = [mid_((im.width // 3, 0, im.width * 2 // 3, 120)), mid_((im.width // 4, im.height - 170, im.width // 2, im.height))]
            check(f"{way}: what it takes the paper to be is what is painted there, at the top and at the foot", all(abs(i - j) <= 14 for a_, b_ in zip(took, lies) for i, j in zip(a_, b_)), f"took {took}, painted {lies}")
            press(s, s.pg.evaluate(NAME)[:2])
            s.pg.wait_for_function("() => !!document.querySelector('.own-ink .skribl-lift.is-way')")
            s.pg.wait_for_function("() => !document.querySelector('.own-ink .skribl-lift')")
            s.pg.evaluate(WAKE)
            s.pg.wait_for_timeout(600)
            ink = rgb(s.pg.evaluate(INKS)[1])
            check(f"{way}: and back at the drawing it is the drawing's ink again", ink == [17, 17, 17] and s.pg.evaluate(SAYS)["words"].startswith("Drawn in"), f"{ink}")
            s.close()
    b.close()

R.end(9)
