#!/usr/bin/env python3
"""A post's line, quiet: one thin line in the drawing's own ink right under it, and one small row (lib/quietline.js, quietline.css).

THE OWNER, Jan 2, of the full screen's quiet player and the line a post still had: "Also the player?  Should it stay the same or get quiet?", then "Ok on the player"; of
the big room a finger had on the old one, "It's nice to have the touch area so big for dragging the bar though.  Does it stay same size?"; asked where they stand,
"Are the player controls on the canvas here?"; and with it in their hand on a page of ten drawings, "Player looks better calmer I think".

WHAT IS ASKED
  1  WHERE IT IS, AND WHAT IT TAKES. On Home no room before a drawing is played; then 48px, which glide open, as wide as the drawing. Nothing of it is on the drawing, and the
     drawing has no Play on it while it is watched. Its line is in an ink of the drawing's that reads on the page (4.5:1), its words in the page's own second ink; nothing has a
     shadow, a blur or a ground. Light to dark and back with it there: the line is on the page as it is now, and nothing of the other one is round it. At the end the line goes and
     the room stays: what is under it is where it was.
  2  WHOSE A FINGER IS. 44px at the least and 74 between the marks, the whole width of the drawing. Up or down is the page's, and no drawing moves for it; sideways is the line's, and so is
     one that stays; a tap is the place it is on; over the drawing's foot a tap is for what stands there, its maker's name too. A mouse has it at once. The clock is over the finger.
  3  EVERYTHING THE OLD ONE DID: play, pause, round again, the sound where there is some, every speed and Fit, what a song does, what was skipped, the whole screen and back; the moments
     somebody hearted, on the line, and said as they are passed; the keys; a name on every mark for a mouse.
  4  AT REST it says how it was made: a drawing, one of several hands, a Flip, words; and where its Play is.
  5  WHERE ITS FILES CAN'T BE HAD, or are long in coming, the line there was is there and does what it did; nobody's first open carries them; a page that does not ask has the old one.
  6  EVERY PLACE A DRAWING IS: a post's page (its room kept from the first paint, and nothing moves as it comes), a drawn comment, a letter, BloobToob, words on a drawing's back.

  QUIETLINE_ONLY=<n>[,<m>]  those parts alone (calibration).   QUIETLINE_ENGINE=webkit  the iPhone's engine.
"""
import base64
import io
import json
import re
import struct
import wave

from flask import render_template_string
from namesite import (app, BASE, INK, PHONE, TALL, VIOLET, WIDE, Asks, Held, Pen, Rows, See, contrast, drawing, juno, line, owner, post, sync_playwright)
from PIL import Image

R = Rows("QUIETLINE", __file__)
check = R.check
OWNER_PHONE = {**PHONE, "viewport": {"width": 402, "height": 812}}
LOOPS = lambda c: [line(c, *[(.5 + .32 * (1 - k / 90) * (1 if k % 4 in (0, 1) else -1), .3 + .2 * (1 if k % 4 in (1, 2) else -1) * (1 - k / 90)) for k in range(60)], size=5), line(c, (.2, .6), (.8, .62), size=6)]      # noqa: E731
FILES = re.compile(r"/(quietline|ownink)[^/]*\.(js|css)")
# `C` what holds the drawing, `E` its box, `L` its line (the one that is there), `P` its player, `R_` what stands right under it.
AT = "const C = document.querySelector(q) || document.createElement('i'), L = [...C.querySelectorAll('.skribl-inline-line')].find((e) => !e.hidden), E = C.querySelector('[data-skribl-inline]'), P = E && E._skriblInline && (E._skriblInline.up ? E._skriblInline.up() : E._skriblInline), r = (e) => { const b = e.getBoundingClientRect(); return [b.left, b.top, b.width, b.height].map((v) => +v.toFixed(2)); }, $ = (s) => L.querySelector(s), R_ = C.querySelector('.post-row');"
SEEN = "(e) => { const c = getComputedStyle(e); let o = 1; for (let a = e; a; a = a.parentElement) o *= +getComputedStyle(a).opacity; return e.getClientRects().length > 0 && c.visibility === 'visible' && o > .5; }"


class Card:
    """A drawing and its line, in somebody's browser: `q` what holds the two."""
    def __init__(self, s, q):
        self.s, self.pg, self.q = s, s.pg, q

    def run(self, js, *a):
        return self.pg.evaluate("([q, ...a]) => { " + AT + " return (" + js + ")(...a); }", [self.q, *a])

    def until(self, js, **kw):
        self.pg.wait_for_function("(q) => { " + AT + " return " + js + "; }", arg=self.q, polling=40, **kw)
        return self

    def there(self):
        return self.until("E && E._skriblInline && E._skriblInline.line")

    def worn(self):
        return self.until("L && L.classList.contains('is-quiet') && !L.classList.contains('is-opening') && !L.getAnimations({ subtree: true }).length && $('.own-hand').width > 0")

    def press(self, js):
        x, y, w, h = self.run("() => { const e = " + js + "; if (!e.contains(document.elementFromPoint(r(e)[0] + r(e)[2] / 2, r(e)[1] + r(e)[3] / 2))) E.scrollIntoView({ block: 'end', behavior: 'instant' }), scrollBy(0, 260); return r(e); }")
        (self.pg.touchscreen.tap if self.s.touch else self.pg.mouse.click)(x + w / 2, y + h / 2)

    def play(self):
        """Pressed as somebody presses it, a third of the way down."""
        x, y, w, h = self.run("() => { E.scrollIntoView({ block: 'center', behavior: 'instant' }); return r(E); }")
        (self.pg.touchscreen.tap if self.s.touch else self.pg.mouse.click)(x + w * .5, y + h * .36)
        return self.until("P.state().state === 'playing'")

    def hold(self, at):
        self.run("(f) => { P.pause(); P.seek(P.state().totalMs * f); P.pause(); }", at)
        self.pg.wait_for_timeout(120)
        return self

    def ends(self):
        self.run("() => { P.setLoop(false); P.seek(P.state().totalMs - 150); P.play(); }")
        self.until("P.state().state !== 'playing' && L.classList.contains('is-resting')")
        self.pg.wait_for_timeout(450)
        return self

    def at(self):
        return self.run("() => P.state().elapsedMs / P.state().totalMs")

    def shot(self, x, y, w, h):
        return Image.open(io.BytesIO(self.pg.screenshot(clip={"x": x, "y": y, "width": w, "height": h}))).convert("RGB")


def home(s, pid):
    s.home(pid, ready=False)
    return Card(s, f'.post-card[data-post="{pid}"]').there()


def page(s, pid):
    s.pg.goto(BASE + "/p/" + pid)
    return Card(s, ".post-page > .post-art" if s.pg.locator(".post-page > .post-art").count() else ".post-page").there()


rgb = lambda t: [round(float(x)) for x in re.findall(r"[\d.]+", t)[:3]]      # noqa: E731
far = lambda a, b_: max(abs(i - j) for i, j in zip(a, b_))      # noqa: E731


def written(b, kept=[]):
    """A few words as the Pad writes them, once."""
    if not kept:
        pen = Pen(b)
        kept.append(pen.write("Slow is a way", {"style": "script", "size": .07}, size=TALL))
        pen.close()
    return kept[0]


def tune(secs=6):
    raw = io.BytesIO()
    with wave.open(raw, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(8000)
        w.writeframes(b"".join(struct.pack("<h", 5000 if i // 20 % 2 else -5000) for i in range(secs * 8000)))
    return {"data": "data:audio/wav;base64," + base64.b64encode(raw.getvalue()).decode(), "name": "a.wav", "start": 0, "end": secs, "duration": secs}


with sync_playwright() as pw:
    b = getattr(pw, R.engine).launch()

    @R.part(1)
    def _():
        pid, _s = post("Loops", lines=LOOPS("#8fd0b0"), size=TALL, ground="#123a5c", pace=70)
        for th in ("light", "dark"):
            s = See(b, owner, **OWNER_PHONE, color_scheme=th)
            c = home(s, pid)
            rest = c.run("() => [r(L)[3], r(E), r(R_)[1], !!$('.own-foot')]")
            check(f"{th}: on Home, before it is played, its line takes no room", rest[0] == 0 and 0 <= rest[2] - rest[1][1] - rest[1][3] <= 14, str(rest))
            s.pg.evaluate("() => SkriblImmersive.warm()")
            s.pg.wait_for_function("() => !!window.SkriblQuietLine")
            c.run("() => { window.GLIDES = []; L.addEventListener('transitionrun', (e) => { if (e.target === L) GLIDES.push(e.propertyName); }); }")
            c.play().worn()
            now = c.run("() => [r(L), r(E), GLIDES, [...E.querySelectorAll('button, .skribl-inline-play')].filter(" + SEEN + ").length, [...L.querySelectorAll('.own-foot > *')].filter((e) => e.matches('button, .own-track, .own-at, .own-words') && (" + SEEN + ")(e)).map((e) => [e.classList.contains('own-track') ? 'line' : e.classList.contains('own-at') ? 'time' : e.matches('.own-words') ? e.querySelector('.own-speed').textContent.trim() : e.getAttribute('aria-label'), r(e)])]")
            l_, e_ = now[0], now[1]
            check(f"{th}: played, it glides open to 48px", l_[3] == 48 and "height" in now[2], str(now[:3]))
            check(f"{th}: as wide as the drawing and right under it", abs(l_[2] - e_[2]) <= 1 and abs(l_[0] - e_[0]) <= 1 and abs(l_[1] - e_[1] - e_[3]) < 1, str(now[:2]))
            names = [n for n, _r in now[4]]
            lefts = [q[0] for n, q in now[4] if n != "line"]
            check(f"{th}: the line, and under it in a row: pause, the time, the speed, round again, the whole screen, each clear of the next", names == ["line", "Pause", "time", "1×", "Repeat", "Full screen"] and lefts == sorted(lefts)
                  and all(a[0] + a[2] <= b_[0] + 1 for (_n, a), (_m, b_) in zip(now[4][1:], now[4][2:])) and all(q[1] >= e_[1] + e_[3] for n, q in now[4]), str(now[4]))
            check(f"{th}: and nothing of it is on the drawing, as it plays", now[3] == 0, str(now[3]))
            c.hold(.5)
            check(f"{th}: nor as it is paused: the row says what a press does", c.run("() => [[...E.querySelectorAll('button, .skribl-inline-play')].filter(" + SEEN + ").length, $('.own-go').getAttribute('aria-label')]") == [0, "Play"])
            look = c.run("() => { const g = (e) => getComputedStyle(e), bad = []; for (const e of L.querySelectorAll('.own-foot, .own-foot *')) { if (!(" + SEEN + ")(e)) continue; const k = g(e); if (k.boxShadow !== 'none') bad.push(['shadow', e.className]); if (k.textShadow !== 'none' && !e.matches('.rl-bubble')) bad.push(['letters', e.className]); if ((k.backdropFilter || 'none') !== 'none' || k.filter !== 'none') bad.push(['glass', e.className]); if (!/rgba\\(0, 0, 0, 0\\)|transparent/.test(k.backgroundColor)) bad.push(['ground', e.className]); } let p = L; while (/rgba\\(0, 0, 0, 0\\)|transparent/.test(g(p).backgroundColor)) p = p.parentElement; return [bad, L.style.getPropertyValue('--own-ink') || g(L).getPropertyValue('--own-ink'), g(p).backgroundColor, g($('.own-at')).color, g($('.own-go')).color, g($('.skribl-inline-full')).color, $('.own-track').style.getPropertyValue('--own-gap')]; }")
            check(f"{th}: no shadow, no blur, no glass and no ground on any of it, nor round its line", not look[0] and look[6] == "transparent", f"{look[0][:4]} {look[6]}")
            ink, pg_, words = rgb(look[1]), rgb(look[2]), [rgb(v) for v in look[3:6]]
            check(f"{th}: the line is in a green of the drawing's that reads on the page, and its words in the page's own second ink, one for all of them", contrast(ink, pg_) >= 4.5 and ink[1] > ink[0] + 12 and ink[1] > ink[2] and all(w == words[0] for w in words) and contrast(words[0], pg_) >= 4.5, f"ink {ink}, page {pg_}, words {words}")
            # level: each by what is painted of it, down the middle of the row
            mids, seen_ = {}, {}
            for q in (".own-go", ".own-at", ".own-speed > span", ".own-loop", ".skribl-inline-full"):
                bx, more = c.run("(q) => r($(q))", q), 6 if "span" in q or q == ".own-at" else 0      # (a word's box ends at its capitals; over a mark's own is the line, and its dot)
                im = c.shot(bx[0], bx[1] - more, bx[2], bx[3] + 2 * more).convert("L")
                g0 = im.getpixel((1, 1))
                rows = [v for v in range(im.height) if any(abs(im.getpixel((u, v)) - g0) > 90 for u in range(im.width))]
                mids[q] = round((rows[0] + rows[-1] + 1) / 2 / (im.height / (bx[3] + 2 * more)) + bx[1] - more - l_[1], 2)
                seen_[q] = [im.height, rows[0], rows[-1], [sum(1 for u in range(im.width) if abs(im.getpixel((u, v)) - g0) > 90) for v in rows[:8]], [u for u in range(im.width) if abs(im.getpixel((u, rows[0])) - g0) > 90][:3]]
            check(f"{th}: all of the row stands level, by its capitals' middle and its marks'", max(mids.values()) - min(mids.values()) <= .8, f"{mids} {seen_}")
            # the page's other light, and back, the line up
            x, y, w, _h = c.run("() => r($('.own-track'))")
            got = []
            for other in (("dark", "light") if th == "light" else ("light", "dark")):
                s.pg.evaluate("(t) => document.documentElement.setAttribute('data-theme', t)", other)
                try:
                    c.until("$('.own-track').style.getPropertyValue('--own-on').replace(/ /g, '') === getComputedStyle(document.body).backgroundColor.replace(/ /g, '')", timeout=6000)
                except Exception:      # noqa: BLE001 (never: the row below says what is there)
                    pass
                s.pg.wait_for_timeout(250)
                im = c.shot(x - 12, y, 60, 24)
                D = im.width / 60
                at = lambda u, v: im.getpixel((round(u * D), round(v * D)))      # noqa: B023, E731
                got.append([other, at(3, 4), at(40, 6.5), at(40, 10), at(40, 13.6)])
            check(f"{th}: light to dark and back with the line there, it is on the page as it is now, in an ink that reads there, and nothing of the other one is round it",
                  all(far(g[1], g[2]) < 12 and far(g[1], g[4]) < 12 and contrast(g[1], g[3]) > 3 for g in got) and far(got[0][1], got[1][1]) > 120, json.dumps(got))
            s.pg.evaluate("() => document.documentElement.removeAttribute('data-theme')")
            under = c.run("() => r(R_)[1] - r(E)[1]")
            c.ends()
            end = c.run("() => [r(R_)[1] - r(E)[1], r(L)[3], (" + SEEN + ")($('.own-track')), $('.own-made').textContent, (" + SEEN + ")($('.own-made')), (" + SEEN + ")($('.skribl-inline-full')), [...E.querySelectorAll('.db-again')].filter(" + SEEN + ").length, (" + SEEN + ")($('.own-go'))]")
            check(f"{th}: at its end the line is gone and the room stays: what is under it is where it was", end[0] == under and end[1] == 48 and not end[2], f"{under} then {end}")
            check(f"{th}: ...and it says how it was made, beside the way to the whole screen; Watch again is on the drawing, so there is no Play beside it", re.fullmatch(r"Drawn in \d+ (sec|min)", end[3]) and end[4] and end[5] and end[6] == 1 and not end[7], str(end))
            s.close()

    @R.part(2)
    def _():
        pid, _s = post("Loops, for a finger", lines=LOOPS("#1f1b2e"), size=TALL, ground="#f6f2ea", pace=70)
        s = See(b, owner, **OWNER_PHONE)
        s.pg.add_init_script("window.EV = (t, x, y, o) => { const e = new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 7, pointerType: 'touch', isPrimary: true, button: 0, buttons: t === 'pointerup' ? 0 : 1, clientX: x, clientY: y, ...(o || {}) }); (window.ON && t !== 'pointerdown' ? ON : ON = document.elementFromPoint(x, y)).dispatchEvent(e); }; window.ON = null; window.WAIT = (n) => new Promise((k) => setTimeout(k, n));")
        c = home(s, pid)
        s.pg.evaluate("() => SkriblImmersive.warm()")
        s.pg.wait_for_function("() => !!window.SkriblQuietLine")
        c.play().worn().hold(.5)
        x, y, w, h = c.run("() => r($('.own-track'))")
        room = c.run("() => { const t = r($('.own-track')), up = [], f = r(E)[1] + r(E)[3]; for (let i = 0; i <= 20; i++) { const X = t[0] + 2 + (t[2] - 4) * i / 20; let a = null, b = null; for (let Y = f - 40; Y < f + 60; Y += .5) { const e = document.elementFromPoint(X, Y); if (e && e.closest('.own-line')) { if (a === null) a = Y; b = Y; } } up.push(a === null ? 0 : b - a + .5); } return up; }")
        check("a finger has 44px of it at the least, 74 between the marks, and the whole width of the drawing", min(room) >= 43.5 and max(room) >= 73.5 and sum(1 for v in room if v >= 73.5) >= 6, str(room))
        # up or down
        before = c.at()
        moved = s.pg.evaluate("async ([x, y]) => { EV('pointerdown', x, y); const a = [...document.querySelectorAll('.own-drag')].length; EV('pointermove', x + 1, y - 9); EV('pointermove', x + 2, y - 40); await WAIT(260); EV('pointercancel', x + 2, y - 40); return a; }", [x + w * .8, y + 12])
        check("a thumb that goes up or down from it is the page's: no drawing moves for it, as it comes down or after", abs(c.at() - before) < 1e-6 and moved == 0, f"{before} then {c.at()}")
        if R.engine == "chromium":
            cd = s.ctx.new_cdp_session(s.pg)
            top = s.pg.evaluate("() => scrollY + [...document.querySelectorAll('main, .main, .frame')].reduce((t, e) => t + e.scrollTop, 0)")
            cd.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x + w * .8, "y": y + 12}]})
            for k in range(1, 12):
                cd.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x + w * .8, "y": y + 12 - 9 * k}]})
                s.pg.wait_for_timeout(16)
            cd.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
            s.pg.wait_for_timeout(300)
            now = s.pg.evaluate("() => scrollY + [...document.querySelectorAll('main, .main, .frame')].reduce((t, e) => t + e.scrollTop, 0)")
            check("...and the page goes with it (a real one)", now - top > 50 and abs(c.at() - before) < 1e-6, f"{top} then {now}; {before} then {c.at()}")
            s.pg.evaluate("(q) => document.querySelector(q + ' [data-skribl-inline]').scrollIntoView({ block: 'center', behavior: 'instant' })", c.q)
            x, y, w, h = c.run("() => r($('.own-track'))")
        # sideways
        got = s.pg.evaluate("""async ([q, x, y, w]) => { """ + AT + """ const at = () => P.state().elapsedMs / P.state().totalMs, out = {}, tip = $('.rl-bubble'), clock = $('.own-at'), held = [tip.firstChild, clock.firstChild], said = new Set(), told = []; new MutationObserver((all) => told.push(...all)).observe($('.skribl-inline-mute'), { attributes: true }); EV('pointerdown', x + w * .5, y + 12); out.down = at(); EV('pointermove', x + w * .47, y + 12); await WAIT(30);
          for (let k = 1; k <= 10; k++) { EV('pointermove', x + w * (.47 - .02 * k), y + 12); await WAIT(16); said.add(tip.textContent); } out.same = [tip.firstChild === held[0], clock.firstChild === held[1], said.size > 3, told.length]; for (let k = 0; k < 120 && !($('.own-foot')._skOwn.state().open === 1 && +getComputedStyle($('.rl-bubble')).opacity === 1 && +getComputedStyle($('.own-go')).opacity === 0); k++) await WAIT(50); const o = (s) => +getComputedStyle($(s)).opacity, b = $('.rl-bubble').getBoundingClientRect(), f = r(E)[1] + r(E)[3];
          out.drag = at(); out.aside = ['.own-go', '.own-at', '.own-words', '.own-loop', '.skribl-inline-full'].map(o); out.clock = [$('.rl-bubble').textContent, o('.rl-bubble'), y + 12 - b.bottom, b.top > r(E)[1], b.left > 0 && b.right < innerWidth]; out.open = $('.own-foot')._skOwn.state().open;
          EV('pointerup', x + w * .27, y + 12); for (let k = 0; k < 120 && !($('.own-foot')._skOwn.state().open === 0 && +getComputedStyle($('.own-go')).opacity === 1); k++) await WAIT(50); out.after = [at(), o('.own-go'), $('.own-foot')._skOwn.state().open]; return out; }""", [c.q, x, y, w])
        check("one that goes sideways has the line, and the drawing goes with it", abs(got["down"] - .5) < .01 and abs(got["drag"] - .27) < .03, f"{got['down']:.3f}, {got['drag']:.3f} for .27")
        check("...and a step of it asks the page for nothing but the line: both clocks are written into the words that are there, and what has not changed is not told", got["same"] == [True, True, True, 0], str(got["same"]))
        check("...it opens into the hand's own movement, all but it steps aside, and the clock is over the finger", got["open"] == 1 and all(v < .05 for v in got["aside"]) and re.match(r"\d+:\d\d", got["clock"][0]) and got["clock"][1] == 1 and 40 <= got["clock"][2] <= 72 and got["clock"][3] and got["clock"][4], str(got))
        check("...and let go, it is the plain line again and the row is back", got["after"][1] == 1 and got["after"][2] == 0 and abs(got["after"][0] - .27) < .03, str(got["after"]))
        stay = s.pg.evaluate("async ([q, x, y]) => { " + AT + " EV('pointerdown', x, y); await WAIT(60); const a = L.classList.contains('own-drag'); await WAIT(240); const v = [a, L.classList.contains('own-drag'), P.state().elapsedMs / P.state().totalMs]; EV('pointerup', x, y); await WAIT(60); return v; }", [c.q, x + w * .7, y + 12])
        check("one that stays where it came down has it too", not stay[0] and stay[1] and abs(stay[2] - .7) < .02, str(stay))
        s.pg.wait_for_timeout(700)
        tap = s.pg.evaluate("async ([q, x, y]) => { " + AT + " EV('pointerdown', x, y); await WAIT(30); EV('pointerup', x, y); await WAIT(80); return [P.state().elapsedMs / P.state().totalMs, P.state().state]; }", [c.q, x + w * .35, y + 12])
        check("a tap on it is that place", abs(tap[0] - .35) < .02 and tap[1] == "paused", str(tap))
        # over the drawing's foot
        foot = c.run("() => r(E)[1] + r(E)[3] - 10")
        s.pg.touchscreen.tap(x + w * .5, foot)
        s.pg.wait_for_timeout(250)
        on = c.run("() => P.state().state")
        s.pg.touchscreen.tap(x + w * .5, foot)
        s.pg.wait_for_timeout(250)
        check("over the drawing's foot a tap is the drawing's: it plays, and it stops", [on, c.run("() => P.state().state")] == ["playing", "paused"])
        c.hold(.5)
        side = s.pg.evaluate("async ([q, x, y, w]) => { " + AT + " EV('pointerdown', x + w * .5, y); for (let k = 1; k <= 10; k++) { EV('pointermove', x + w * (.5 + .02 * k), y); await WAIT(12); } const v = [P.state().elapsedMs / P.state().totalMs, L.classList.contains('own-drag')]; EV('pointerup', x + w * .7, y); return v; }", [c.q, x, foot, w])
        check("...and one that goes sideways there is the line's", side[1] and abs(side[0] - .7) < .03, str(side))
        s.close()
        named, _s = post("With words", written(b), lines=LOOPS("#1f1b2e"), size=TALL, ground="#f6f2ea", pace=70)
        s = See(b, owner, **OWNER_PHONE)
        s.page(named)
        c = Card(s, ".post-page > .post-art").there().worn()
        c.hold(.5)
        s.until("!T.hidden && !T.classList.contains('is-away') && !T.getAnimations({ subtree: true }).length")
        n = s.run("() => { const r = T.querySelector('svg').getBoundingClientRect(); return [r.left + r.width / 2, r.bottom - 3]; }")
        hit = s.pg.evaluate("([x, y]) => document.elementFromPoint(x, y).className", n)
        s.pg.touchscreen.tap(*n)
        try:
            s.until("W && !W.box.hidden && T._two.side() === 'bloob'", timeout=8000)
            came = True
        except Exception:  # noqa: BLE001 -- said as the row
            came = False
        check("where its maker's name stands at the foot, a tap on the name is the name's: its words come", came, f"came down on {hit!r}")
        s.close()
        s = See(b, owner)
        c = home(s, pid)
        s.pg.evaluate("() => SkriblImmersive.warm()")
        s.pg.wait_for_function("() => !!window.SkriblQuietLine")
        c.play().worn().hold(.5)
        x, y, w, h = c.run("() => r($('.own-track'))")
        s.pg.mouse.move(x + w * .5, y + 12)
        s.pg.wait_for_timeout(300)
        shut = c.run("() => $('.own-foot')._skOwn.state().open")
        s.pg.mouse.move(x + w * .3, y + 12)
        s.pg.mouse.down()
        at = c.at()
        s.pg.mouse.move(x + w * .6, y + 12, steps=6)
        then = c.at()
        s.pg.mouse.up()
        check("a mouse has it at once, and one that only goes by opens nothing", shut == 0 and abs(at - .3) < .01 and abs(then - .6) < .02, f"{shut}, {at:.3f}, {then:.3f}")
        s.close()

    @R.part(3)
    def _():
        d = drawing(lines=LOOPS("#1f1b2e"), size=TALL, pace=60, rest=9000)
        d["frames"][0]["music"] = d["music"] = tune()
        pid = Asks(juno).post("/posts", {"words": "With a song", "payload": d})["post"]
        for who, at in ((owner, 12000), (juno, 20000)):
            Asks(who).post(f"/p/{pid}/like", {"liked": True, "at_ms": at})
        s = See(b, owner, **OWNER_PHONE)
        c = page(s, pid).worn()
        c.hold(.2)
        says = c.run("() => [...L.querySelectorAll('button')].filter(" + SEEN + ").map((e) => [e.getAttribute('aria-label') || e.textContent.trim(), ...r(e).slice(2)])")
        check("with a song there is its sound too", [v[0] for v in says] == ["Play", "1×", "Unmute", "Repeat", "Full screen"], str(says))
        c.press("$('.own-go')")
        c.until("P.state().state === 'playing'")
        c.press("$('.own-go')")
        c.until("P.state().state === 'paused'")
        check("Play plays, and pauses", c.run("() => $('.own-go').getAttribute('aria-label')") == "Play")
        c.press("$('.own-loop')")
        a = c.run("() => [P.looping(), $('.own-loop').getAttribute('aria-pressed')]")
        c.press("$('.own-loop')")
        check("round again is on, and off", [a, c.run("() => [P.looping(), $('.own-loop').getAttribute('aria-pressed')]")] == [[True, "true"], [False, "false"]], str(a))
        c.press("$('.own-sound')")
        a = c.run("() => [P.state().muted, $('.own-sound').getAttribute('aria-label')]")
        c.press("$('.own-sound')")
        check("the sound goes on, and off", [a, c.run("() => [P.state().muted, $('.own-sound').getAttribute('aria-label')]")] == [[False, "Mute"], [True, "Unmute"]], str(a))
        c.press("$('.own-speed')")
        s.pg.wait_for_timeout(350)
        rates = c.run("() => [[...L.querySelectorAll('.own-picks button')].map((e) => e.textContent.trim()), $('.own-more').textContent, (" + SEEN + ")($('.own-more')), r($('.own-more')), r(E), [...L.querySelectorAll('.own-more > *')].map(r), r(L)]")
        check("every speed is there, and Fit", rates[0] == ["¼×", "½×", "1×", "2×", "4×", "8×", "16×", "Fit"], str(rates[0]))
        m, e_ = rates[3], rates[4]
        check("...and with them what its song does, and what was skipped, whole, over the drawing's foot", rates[2] and "With the drawing" in rates[1] and "Normal speed" in rates[1] and "pauses skipped" in rates[1] and m[0] >= e_[0] - 1 and m[0] + m[2] <= e_[0] + e_[2] + 1 and all(q[0] >= m[0] and q[0] + q[2] <= m[0] + m[2] + 1 for q in rates[5]), str(rates[1:]))
        c.press("[...L.querySelectorAll('.own-more button')].find((e) => /Normal/.test(e.textContent))")
        c.press("$('.own-speed')")
        s.pg.wait_for_timeout(350)
        lit = c.run("() => [...L.querySelectorAll('.own-more button')].map((e) => e.getAttribute('aria-pressed'))")
        c.press("$('.own-picks [data-r=\"4\"]')")
        s.pg.wait_for_timeout(350)
        check("one press picks, and it says so", lit == ["false", "true"] and c.run("() => [P.rate(), $('.own-speed').textContent.trim(), $('.own-picks').hidden]") == [4, "4×", True], str([lit, c.run("() => [P.rate(), $('.own-speed').textContent.trim(), $('.own-picks').hidden]")]))
        # hearts
        dots = c.run("() => { const t = r($('.own-track')), T = P.state().totalMs; return [...L.querySelectorAll('.skribl-inline-marks i')].map((i) => { const q = r(i); return [(q[0] + q[2] / 2 - t[0]) / t[2], q[1] + q[3] / 2 - t[1], (" + SEEN + ")(i), getComputedStyle(i).backgroundColor]; }).concat([[12000 / T, 20000 / T]]); }")
        want = dots.pop()
        check("the two moments somebody hearted are on the line, each at its place", len(dots) == 2 and all(abs(q[0] - v) < .012 and abs(q[1] - 10) < 1.2 and q[2] and rgb(q[3])[0] > rgb(q[3])[1] + 60 for q, v in zip(sorted(dots), want)), f"{dots} for {want}")
        c.run("() => { window.MARKS = []; document.addEventListener('skribl:mark', (e) => MARKS.push(Math.round(e.detail.ms))); P.setRate(1); window.FRAMES = []; let was = 0; const f = (t) => { if (P.state().state === 'playing') FRAMES.push([Math.round(t - was), Math.round(P.playhead().ms)]); was = t; requestAnimationFrame(f); }; f(0); }")
        for to in (12000, 20000):      # (begun well before it: a frame a quarter of a second long tells of nothing it passed, inlineplayer.js `reach`, and the first after a place gone to can be)
            c.run("(to) => { P.seek(to - 1500); P.play(); }", to)
            c.until(f"P.playhead().ms > {to + 250}")
            c.run("() => P.pause()")
        check("...and the page is told as each is passed", s.pg.evaluate("() => MARKS") == [12000, 20000], str(s.pg.evaluate("() => [MARKS, FRAMES.filter((v, i) => i < 6 || v[0] > 120)]")))
        # the whole screen and back
        c.hold(.4)
        was = c.run("() => [r(L), r(E)]")
        c.press("$('.skribl-inline-full')")
        s.pg.wait_for_function("() => { const f = document.querySelector('.skribl-post-stage .own-foot'); return !!f && f.getClientRects().length > 0; }")
        s.pg.wait_for_timeout(500)
        full = s.pg.evaluate("() => { const f = [...document.querySelectorAll('.own-foot')].filter((e) => e.getClientRects().length), o = f.find((e) => e.closest('.skribl-post-stage')); return [!!o, document.elementFromPoint(200, 400).closest('.skribl-post-stage') !== null, getComputedStyle(o.querySelector('.own-words')).color]; }")
        s.pg.locator(".skribl-post-stage .full-exit").tap() if s.touch else s.pg.locator(".skribl-post-stage .full-exit").click()
        s.pg.wait_for_timeout(700)
        back = c.run("() => [r(L), r(E), document.activeElement.className, P.state().elapsedMs / P.state().totalMs]")
        check("it has the whole screen, and that one's own player", full[0] and full[1], str(full))
        check("...and back, it is as it was, and the keys on the button that took it there", all(far(a_, b_) < 1 for a_, b_ in zip(was, back)) and "skribl-inline-full" in back[2] and abs(back[3] - .4) < .02, f"{was} then {back}")
        x, y, w, h = c.run("() => r($('.own-track'))")
        s.pg.touchscreen.tap(x + w * .75, y + 12)
        s.pg.wait_for_timeout(200)
        check("...and its line moves the drawing as before", abs(c.at() - .75) < .02, f"{c.at():.3f}")
        s.close()
        # the keys, and a mouse
        s = See(b, owner)
        c = page(s, pid).worn()
        c.hold(.5)
        s.pg.evaluate("(q) => { const e = document.querySelector(q + ' [data-skribl-inline]'); e.focus(); }", c.q)
        stops = []
        for _n in range(7):
            s.pg.keyboard.press("Tab")
            stops.append(s.pg.evaluate("() => { const e = document.activeElement; return [e.getAttribute('aria-label') || e.textContent.trim().slice(0, 20), (" + SEEN + ")(e), !!e.closest('.skribl-inline-line')]; }"))
        mine = [v[0] for v in stops if v[2]]
        check("the keys go through it in the order it stands in, and nothing of the line it stands for is a stop", mine == ["Scrub", "Play", "1×", "Unmute", "Repeat", "Full screen"] and all(v[1] for v in stops if v[2]), str(stops))
        s.pg.evaluate("(q) => document.querySelector(q + ' .own-line').focus()", c.q)
        k0 = c.at()
        for _n in range(3):
            s.pg.keyboard.press("ArrowLeft")
        k1 = c.at()
        check("...and on the line they move it", .03 < k0 - k1 < .1, f"{k0:.3f} then {k1:.3f}")
        tips = c.run("() => [...L.querySelectorAll('.own-foot > button')].filter(" + SEEN + ").map((e) => e.getAttribute('data-tip') || e.title)")
        check("a mouse is told the name of each mark", len(tips) == 4 and all(tips), str(tips))
        s.close()

    @R.part(4)
    def _():
        alone, _s = post("Alone", lines=LOOPS("#1f1b2e"), size=TALL, pace=60)
        back = Asks(owner).post("/posts", {"words": "Yours, and mine", "payload": drawing(lines=[*LOOPS("#1f1b2e"), line(VIOLET, (.2, .8), (.8, .82), size=8)], size=TALL, pace=60), "draw_back": alone})
        mine = Asks(owner).post("/posts", {"words": "My own", "payload": drawing(lines=LOOPS("#1f1b2e"), size=TALL, pace=60)})["post"]
        pages = drawing(lines=LOOPS("#1f1b2e"), size=TALL)
        pages["frames"] = [pages["frames"][0]] + [drawing(lines=[line(INK, (.2, .1 * k), (.8, .1 * k + .05))], size=TALL)["frames"][0] for k in range(1, 6)]
        pages.update(playbackMode="flip", fps=8)
        flip = Asks(juno).post("/posts", {"words": "Six pages", "payload": pages})["post"]
        words, _s = post("Words behind", written(b), lines=LOOPS("#1f1b2e"), size=TALL, pace=60)
        s = See(b, owner, **OWNER_PHONE)
        REST = "() => [$('.own-made').textContent, (" + SEEN + ")($('.own-made')), (" + SEEN + ")($('.own-go')), (" + SEEN + ")($('.own-track')), (" + SEEN + ")($('.skribl-inline-full')), [...E.querySelectorAll('.skribl-inline-play, .db-again')].filter(" + SEEN + ").length]"
        got = {}
        for name, pid in (("alone", alone), ("two", back["post"]), ("mine", mine), ("flip", flip)):
            c = page(s, pid).worn().ends()
            got[name] = c.run(REST)
        check("a drawing says how long it took, one of two hands each hand's time, a Flip its pages", re.fullmatch(r"Drawn in \d+ (sec|min)", got["alone"][0]) and re.fullmatch(r"Drawn in \d+ (sec|min) \+ \d+ (sec|min)", got["two"][0]) and got["flip"][0] == "6 pages" and all(v[1] and v[4] and not v[3] for v in got.values()), str(got))
        check("one way to play it again at a time: on the drawing where that is there, and else in the row", all(v[2] + v[5] == 1 for v in got.values()), str({k: v[2:] for k, v in got.items()}))
        c = page(s, alone).worn().ends()
        x, y, w, h = c.run("() => r(E)")
        pulled = s.pg.evaluate("""async ([q, x, y, w]) => { """ + AT + """ const cv = E.querySelector('.skribl-inline-canvas'), ev = (t, X) => cv.dispatchEvent(new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 4, pointerType: 'touch', isPrimary: true, button: 0, buttons: 1, clientX: X, clientY: y })), wait = (n) => new Promise((k) => setTimeout(k, n));
          ev('pointerdown', x + w * .9); for (let k = 1; k <= 12; k++) { ev('pointermove', x + w * (.9 - .05 * k)); await wait(16); } await wait(450); const o = (s) => { const e = $(s), c = getComputedStyle(e); return [c.visibility, +c.opacity]; };
          const mid = [o('.own-track'), o('.own-made'), P.state().elapsedMs / P.state().totalMs, o('.rl-bubble')]; ev('pointerup', x + w * .3); await wait(600); return [mid, o('.own-track'), o('.own-go'), o('.own-made'), L.className]; }""", [c.q, x, y + h * .4, w])
        check("pulled back from its end by a hand across the drawing, its line is there, opened, with the clock; and stays when it is let go",
              pulled[0][0] == ["visible", 1] and pulled[0][1][1] == 0 and pulled[0][2] < .995 and pulled[0][3][1] == 1 and pulled[1] == ["visible", 1] and pulled[2] == ["visible", 1] and pulled[3][1] == 0, str(pulled))
        Asks(owner).post("/you/watching", {"which": "self", "to": "tap"})
        s.pg.goto(BASE + "/p/" + alone)
        c = Card(s, ".post-page > .post-art").there().worn()
        s.pg.wait_for_timeout(500)
        v = c.run(REST)
        check("before it is played, the same: how it was made, with its Play on the drawing", c.run("() => P.state().state") == "idle" and re.fullmatch(r"Drawn in \d+ (sec|min)", v[0]) and v[1] and not v[2] and not v[3] and v[5] == 1, str(v))
        Asks(owner).post("/you/watching", {"which": "self", "to": "open"})
        s.page(words)
        c = Card(s, ".post-page > .post-art").there().worn()
        c.hold(.99)
        s.until("!T.hidden && !T.classList.contains('is-away') && !T.getAnimations({ subtree: true }).length")
        s.press()
        s.until("W && !W.box.hidden && T._two.side() === 'bloob'")
        s.pg.wait_for_timeout(1600)
        c.worn()
        v = c.run(REST)
        check("its words have a line of their own, as quiet: how long they took to write, and its Play in the row, for there is none on them", re.fullmatch(r"Written in \d+ sec", v[0]) and v[1] and v[2] and not v[3], str(v))
        s.close()

    @R.part(5)
    def _():
        pid, _s = post("Files held", lines=LOOPS("#1f1b2e"), size=TALL, pace=60)
        s = See(b, owner, **OWNER_PHONE)
        s.pg.add_init_script("window.WHOLE = 0; addEventListener('load', () => { WHOLE = performance.now(); });")
        c = home(s, pid)
        s.pg.wait_for_function("() => performance.getEntriesByType('resource').filter((e) => /quietline|ownink/.test(e.name)).length > 3", timeout=20000)
        asked = s.pg.evaluate("() => [WHOLE, ...performance.getEntriesByType('resource').filter((e) => /quietline|ownink/.test(e.name)).map((e) => e.startTime)]")
        check("on Home its files are in nobody's first open: asked for once each, when the page is whole", len(asked) == 5 and all(t > asked[0] for t in asked[1:]), str([round(v) for v in asked]))
        s.close()
        for how in ("never", "late"):
            s = See(b, owner, **OWNER_PHONE)
            held = Held(s.pg, FILES, never=how == "never")
            c = home(s, pid)
            c.play()
            s.pg.wait_for_timeout(900 if how == "never" else 4600)
            old = c.run("() => [L.classList.contains('is-quiet'), L.classList.contains('is-plain'), r(L)[3], (" + SEEN + ")($('.skribl-inline-scrub')), (" + SEEN + ")($('.rl-speed')), (" + SEEN + ")($('.skribl-inline-loop'))]")
            x, y, w, h = c.run("() => { P.pause(); return r($('.skribl-inline-scrub')); }")
            s.pg.touchscreen.tap(x + w * .6, y + h / 2)
            s.pg.wait_for_timeout(200)
            check(("where they can't be had" if how == "never" else "where they are more than four seconds in coming") + ", the line there was is there, and does what it did", old[0] is False and old[1] and old[2] > 50 and all(old[3:]) and abs(c.at() - .6) < .03, f"{old} {c.at():.3f}")
            if how == "late":
                held.go()
                s.pg.wait_for_function("() => !!window.SkriblQuietLine")
                s.pg.wait_for_timeout(300)
                check("...and it is not changed under somebody's hand as they come", c.run("() => [L.classList.contains('is-quiet'), (" + SEEN + ")($('.skribl-inline-scrub'))]") == [False, True])
            s.close()
        s = See(b, owner, **OWNER_PHONE)
        slow = Held(s.pg, FILES)
        c = home(s, pid)
        c.play()
        s.pg.wait_for_timeout(700)
        none = c.run("() => [r(L)[3], L.className]")
        slow.go()
        c.worn()
        check("a moment in coming, it is waited for: the drawing plays, and the line opens as it is here", none[0] == 0 and c.run("() => [r(L)[3], P.state().state]") == [48, "playing"], str(none))
        s.close()
        s = See(b, None, **OWNER_PHONE)

        def host(quiet, far):
            with app.test_request_context("/", base_url=BASE):
                return render_template_string("<!doctype html><html{% if quiet %} class='skribl-quiet'{% endif %}><head><meta name='viewport' content='width=device-width'>{% from 'skribl/_skribl_inline_player.html' import skribl_inline_assets, skribl_full_assets, skribl_inline %}{{ skribl_inline_assets() }}{{ skribl_full_assets(quiet=quiet) }}</head><body>{{ skribl_inline(sid, canvas_w=531, canvas_h=944, line_info={'drawn': 31000, 'play': 31000, 'sound': false}, full=true) }}{% if far %}<div style='height: 4000px'></div><div id='far'>{{ skribl_inline(sid, canvas_w=531, canvas_h=944, line_info={'drawn': 31000, 'play': 31000, 'sound': false}, full=true) }}</div>{% endif %}</body></html>", sid=_s, quiet=quiet, far=far)
        s.pg.route("**/a-host*", lambda r: r.fulfill(body=host("quiet" in r.request.url, "far" in r.request.url), content_type="text/html"))
        s.pg.goto(BASE + "/a-host")
        s.pg.wait_for_function("() => !!window.SkriblOwnInk", timeout=20000)
        s.pg.wait_for_timeout(300)
        v = s.pg.evaluate("() => { const l = document.querySelector('.skribl-inline-line'); return [l.classList.contains('is-on'), getComputedStyle(l).visibility, l.getBoundingClientRect().height > 50, l.classList.contains('is-quiet'), !!window.SkriblQuietLine, document.documentElement.classList.contains('skribl-quiet')]; }")
        check("a host's page that does not ask for it has the line it had, and carries nothing of it", v == [True, "visible", True, False, False, False] and not any("quietline" in f for f in s.files), str(v))
        s.pg.goto(BASE + "/a-host?quiet")
        c = Card(s, "body").there()
        early = c.run("() => L.querySelector('.rl-drawn').textContent")
        c.worn().ends()
        v = c.run("() => [r(L)[3], $('.own-made').textContent]")
        check("one that asks has it; and how the drawing was made is read at its end, whatever the page had been told beforehand", "31 sec" in early and v[0] == 48 and re.fullmatch(r"Drawn in \d+ (sec|min)", v[1]) and "31 sec" not in v[1], f"{early} then {v}")
        s.close()

        # ...and the file that puts it on, which is another's to lose (lib/immersive.js)
        WORE = re.compile(r"/immersive[^/]*\.js")
        LINE = "() => { const q = (s) => { const e = L.querySelector(s); return !!e && (" + SEEN + ")(e); }; return [r(L)[3], getComputedStyle(L).visibility, L.classList.contains('is-quiet'), q('.skribl-inline-scrub'), q('.rl-speed'), !!q('.skribl-inline-loop')]; }"
        for how in ("never", "late"):      # (late on a host's page: a post's own paints nothing till every file of its own is in, social/static/postfit.js, so nobody sees it wait there)
            s = See(b, owner if how == "never" else None, **OWNER_PHONE)
            held = Held(s.pg, WORE, never=how == "never")
            s.pg.route("**/a-host*", lambda r: r.fulfill(body=host("quiet" in r.request.url, "far" in r.request.url), content_type="text/html"))
            s.pg.goto(BASE + ("/p/" + pid if how == "never" else "/a-host?quiet"), wait_until="commit")
            s.pg.wait_for_selector("[data-skribl-inline]")
            c = Card(s, "body" if how == "late" else ".post-page > .post-art" if s.pg.locator(".post-page > .post-art").count() else ".post-page")
            c.until("E && E._skriblInline && L && L.classList.contains('is-on')")
            soon = c.run(LINE)
            c.until("getComputedStyle(L).visibility === 'visible'", timeout=9000)
            if how == "late":
                held.go()
                s.pg.wait_for_function("() => !!window.SkriblQuietLine && !!window.SkriblImmersive", timeout=20000)
                s.pg.wait_for_timeout(900)
            v = c.run(LINE)
            x, y, w, h = c.run("() => { P.pause(); L.scrollIntoView({ block: 'center', behavior: 'instant' }); return r($('.skribl-inline-scrub')); }")      # (on a phone it is under the answer bar till the page is moved, as it always was)
            s.pg.touchscreen.tap(x + w * .6, y + h / 2)
            s.pg.wait_for_timeout(200)
            check(("what puts it on never comes: a post's own page has the line there was in a moment, whole, and it does what it did" if how == "never" else "...or comes long after: the line there was is not changed for it"),
                  soon[:3] == [48, "hidden", False] and v[0] > 50 and v[1] == "visible" and v[2] is False and all(v[3:]) and (how == "late" or abs(c.at() - .6) < .03), f"{soon} then {v} {c.at():.3f}")
            s.close()
        s = See(b, owner, **OWNER_PHONE)
        Held(s.pg, WORE, never=True)
        s.home(pid, ready=False)
        c = Card(s, f'.post-card[data-post="{pid}"]').until("E && E._skriblInline")
        c.play()
        s.pg.wait_for_timeout(700)
        v = c.run(LINE)
        check("...and on Home the line there was opens as the drawing is played, at once", v[0] > 50 and v[1] == "visible" and all(v[3:]), str(v))
        s.close()
        s = See(b, None, **OWNER_PHONE)
        s.pg.route("**/a-host*", lambda r: r.fulfill(body=host("quiet" in r.request.url, "far" in r.request.url), content_type="text/html"))
        s.pg.goto(BASE + "/a-host?quiet&far")
        c = Card(s, "#far")
        c.until("E && E._skriblInline && L.classList.contains('is-on')")
        s.pg.wait_for_timeout(5200)
        v = c.run(LINE)
        s.pg.evaluate("() => document.getElementById('far').scrollIntoView({ block: 'center', behavior: 'instant' })")
        c.worn()
        check("one far down the page keeps its room, unseen, until somebody comes near it", v[:3] == [48, "hidden", False] and c.run(LINE)[:3] == [48, "visible", True], str(v))
        s.close()

    @R.part(6)
    def _():
        pid, _s = post("On its page", lines=LOOPS("#1f1b2e"), size=TALL, pace=60)
        Asks(juno).post(f"/p/{pid}/comments", {"words": "Mine", "payload": drawing(lines=LOOPS(VIOLET), size=WIDE, pace=60)})
        Asks(juno).post(f"/@mr_bloob/follow", {"following": True})
        letter = Asks(juno).post("/letters", {"to": "mr_bloob", "payload": drawing(lines=LOOPS(INK), size=TALL, pace=60)})
        s = See(b, owner, **OWNER_PHONE)
        slow = Held(s.pg, FILES)
        s.pg.goto(BASE + "/p/" + pid, wait_until="domcontentloaded")
        c = Card(s, ".post-page").there()
        kept = c.run("() => [r(L)[3], getComputedStyle(L).visibility, r(R_)[1] - r(E)[1]]")
        s.pg.evaluate("() => { const f = document.body.appendChild(document.createElement('input')); f.id = 'typing'; f.style.cssText = 'position: fixed; top: 0; left: 0; width: 40px'; f.focus({ preventScroll: true }); }")
        s.pg.wait_for_timeout(400)
        slow.go()
        c.worn()
        check("it takes the keys from nobody as it comes: who was typing is typing", s.pg.evaluate("() => document.activeElement.id") == "typing", s.pg.evaluate("() => document.activeElement.className"))
        wide = c.run("() => [r(L), r(E), r(C.querySelector('.post-art'))]")
        check("on its own page, where a tall drawing is narrower than its column, it is as wide as the drawing and right under it", abs(wide[0][2] - wide[1][2]) <= 1 and abs(wide[0][0] - wide[1][0]) <= 1 and wide[1][2] < wide[2][2] - 40, str(wide))
        then = c.run("() => [r(L)[3], getComputedStyle(L).visibility, r(R_)[1] - r(E)[1]]")
        check("a post's own page keeps its room from the first paint, with nothing in it, and nothing moves as it comes", kept == [48, "hidden", kept[2]] and then == [48, "visible", kept[2]], f"{kept} then {then}")
        cm = Card(s, ".cm-art").there()
        s.pg.evaluate("() => document.querySelector('.cm-art').scrollIntoView({ block: 'center', behavior: 'instant' })")
        cm.play().worn()
        v = cm.run("() => [r(L), r(E)]")
        check("a drawn comment has it, as wide as its drawing", v[0][3] == 48 and abs(v[0][2] - v[1][2]) <= 1 and abs(v[0][0] - v[1][0]) <= 1, str(v))
        s.pg.goto(BASE + "/letters/@juno")
        s.pg.wait_for_selector("[data-skribl-inline][data-skribl-id]")
        q = s.pg.evaluate("() => { const e = [...document.querySelectorAll('[data-skribl-inline][data-skribl-id]')].pop().parentElement; e.id = 'the-letter'; return '#the-letter'; }")
        lt = Card(s, q).there().worn()
        v = lt.run("() => [r(L), r(E)]")
        check("so has a letter", bool(letter.get("letter")) and v[0][3] == 48 and abs(v[0][2] - v[1][2]) <= 1, f"{letter} {v}")
        s.pg.goto(BASE + "/watch?show=everyone&start=" + pid)
        tv = Card(s, f'.wt-slide .post-card[data-post="{pid}"]').there().worn()
        tv.until("P.state().state === 'playing'")
        v = tv.run("() => [r(L), (" + SEEN + ")($('.skribl-inline-full')), innerWidth, innerHeight]")
        check("and BloobToob, at the screen's foot in the words' column, the whole screen being what it is already", v[0][3] == 48 and v[0][2] > 280 and not v[1] and v[0][1] + 48 <= v[3], str(v))
        thin, _s = post("Thin", lines=LOOPS("#1f1b2e"), size=(300, 1200), pace=60)
        s.pg.goto(BASE + "/watch?show=everyone&start=" + thin)
        tv = Card(s, f'.wt-slide .post-card[data-post="{thin}"]').there().worn()
        v = tv.run("() => [r(L), r(E)]")
        check("...as wide as the words' column there, however narrow the drawing", v[0][2] > 280 and v[1][2] < 240, str(v))
        s.close()
    b.close()

R.end(7)
