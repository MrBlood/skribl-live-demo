#!/usr/bin/env python3
"""A PAPER WITH NOTHING ON IT TO START WITH.

The owner, Dec 30, of the Pad before anybody draws ("Draw anything", a line under it, four paper colours, a line under those): "There's got to be a better way to
start out than with the canvas covered and cluttered with stuff". Of three ways drawn on a page to press: "I like 3. , but draw anything fades vaporizes to 1"; and
of three kinds of vapour, "Mist is awesome". So the words are there as it opens, and go to mist, and nothing stands on the paper. Its papers are a little fan in the
bar, where Undo and Redo will be once there is anything to undo; one picked, the page turns to it; and Post is there once there is something to post ("I keep seeing
the lilac post button"). DECISIONS.md, "A paper with nothing on it". lib/handwords.js leave, lib/inkmist.js, lib/paperpick.js, lib/paperturn.js,
_skribl_paper_pick.html, _skribl_fit_early.html; styles.css, THE PAPER, IN THE BAR. Both editors.

  1. "DRAW ANYTHING" (a Flip: "Draw page 1") is in the middle of the paper from the first frame, and no other word. Read, a second or so, it comes apart where it
     stood, from its first letter to its last, rises, and is gone, by way of the pen's colour; and the paper is one colour from side to side, read off the screen a dot
     at a time. The same at every opening. A line begun at any point of it is whole, and takes what is left of the words; undone to nothing they are not back; another
     drawing begun has them. With no motion wanted, or the mist not to be had, they fade. A face, a wrapping paper, a tune and a letter keep theirs. AND THE MIST IS THE
     ONE THE OWNER PRESSED: that page's own code is kept here, and drawn beside the editor's, not one dot is different.
  2. THE FAN HAS UNDO AND REDO'S PLACE, from the first frame: between the two, whatever the screen, and nothing beside it moved for it. The first line gives the place
     back; undone to nothing they stay, there being something to redo; a new drawing has the fan again, and one that comes with ink on it never does. A pinch, or a
     tool with nothing to work on, leaves the paper as it was.
  3. THE PAPERS, UP OVER THE BAR: in the window, no further than the paper's own sides, each a finger's, the one it is on ringed, and what they are to say read on
     their card. They go by the fan, by Escape, by a press anywhere else; and a line begun with them up is whole. By the keys they are opened, picked from and left.
     And the little V of every card that rises from the bar is at the middle of the button it came from: the papers, the shapes and Flip's stamps.
  4. A PAPER PICKED, THE PAGE TURNS TO IT: from exactly what was there, by its corner, up and away, what was picked under it already; a line begun on the way finds
     it there. No motion wanted, a grain or the grid on it, or the one it was on: it just is. IT IS THE DRAWER'S OWN PICK: painted, held, lit and saved. The ring and the sheet in front of the fan are the drawer's: a paper the row has not got
     rings none, a colour of one's own rings the rainbow, the page's other light is followed until somebody has picked.
  5. WHERE THE PAPER IS NOT THE QUESTION there is no fan: a face, a wrapping paper, a tune, a letter, a draw-back; and none while a photo covers it.
  6. POST IS THERE ONCE THERE IS SOMETHING TO POST, and nothing beside it moves as it comes. Over a post its button is there from the start.

A practice site of its own (harness/namesite.py). START_ONLY=<n>[,<m>] runs those parts alone; START_ENGINE=webkit asks another engine.
"""
import io
import json
import pathlib
import sys

import waits
from namesite import BASE, DESK, PHONE, Rows, See, app, contrast, juno, rgb, sync_playwright, unlike
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))
from clockfilm import CLOCK  # noqa: E402

R = Rows("START", __file__)
check = R.check
EDITORS = (("the Pad", "/skribl-pad"), ("Flip", "/flip"))
DARK, PAPER, WHITE = "#0d0f14", "#f6f2ea", "#ffffff"
SMALL, SIDE, TABLET = ({**PHONE, "viewport": {"width": w, "height": h}} for w, h in ((320, 568), (812, 375), (820, 1180)))
MET = "try { localStorage.setItem('skribl_hints_seen_v1', JSON.stringify({ 'flip-intro': 1 })); } catch (e) {}"
# Every frame from the first there is: whether a word of the paper's is painted, whose place Undo's is, whether the page has been laid out (nothing of these is shown before), the sheet in front of the fan beside the paper itself, and how far the fan is from the middle of their place.
FRAMES = """(() => { const S = window.SEEN = [], on = (e) => !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility === 'visible' && +getComputedStyle(e).opacity > .02;
  (function look() { const h = document.querySelector('#canvasEmptyHint, #flipEmptyHint'), u = document.querySelector('#undoBtn, #undo'), z = document.querySelector('#redoBtn, #redo'); if (h && u && z) S.push([+getComputedStyle(h).opacity > .02 && [...h.children].some(on), on(document.getElementById('paperBtn')), on(u), document.documentElement.classList.contains('skribl-fit'), getComputedStyle(document.querySelector('.pf-on') || h).fill, getComputedStyle(document.querySelector('.canvas-wrap') || document.getElementById('pad')).backgroundColor, ((f, a, z) => (f.left + f.right - a.left - z.right) / 2)((document.getElementById('paperBtn') || h).getBoundingClientRect(), u.getBoundingClientRect(), z.getBoundingClientRect())]); requestAnimationFrame(look); })(); })();"""
# The mist as it was on the page the owner pressed and picked it from (Dec 30, "The empty Pad"; "Is the mist the exact same as in artifact?"): that page's own code, its two other ways left out.
PRESSED = r"""function vapour(canvas, strokes, kind, ink, o) {
  const g = canvas.getContext('2d'), D = canvas.width / o.box[0], R = o.wide / 2; let seed = 7;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }, out = (q) => 1 - (1 - q) ** 3, part = (t, a, d) => Math.max(0, Math.min(1, (t - a) / d));
  const mix = (a, b, k) => a.map((v, i) => Math.round(v + (b[i] - v) * k)), css = (c, a) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;
  // The writing as short pieces, each with where along the line of it (0 to 1, left to right) it is.
  let x0 = 1 / 0, x1 = -1 / 0; strokes.forEach((s) => s.forEach((p) => { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); }));
  const all = strokes.map((s) => { const q = [s[0]]; for (let i = 1; i < s.length; i++) { const a = s[i - 1], b = s[i], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 1.5)); for (let k = 1; k <= n; k++) q.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]); } return q; });
  const go = (x) => (x - x0) / (x1 - x0 || 1);
  function clear() { g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, o.box[0], o.box[1]); g.lineCap = g.lineJoin = 'round'; }
  function solid(from) {      // (what has not begun to go: its own line, whole)
    g.strokeStyle = css(ink, 1); g.lineWidth = o.wide; g.beginPath();
    all.forEach((q) => { let on = false; q.forEach((p, i) => { if (from(p, i, q)) { if (on) g.lineTo(p[0], p[1]); else g.moveTo(p[0], p[1]); on = true; if (q.length === 1) g.lineTo(p[0] + .01, p[1]); } else on = false; }); }); g.stroke();
  }
  if (kind === 'mist') {      // it comes apart in grains, from its first letter to its last, and they rise and are gone
    const grains = []; all.forEach((q) => q.forEach((p, i) => { p.t = go(p[0]) * 560 + rnd() * 200; for (let k = 0; k < 3; k++) { const a = rnd() * 6.283, d = Math.sqrt(rnd()) * R * .8; grains.push({ x: p[0] + Math.cos(a) * d, y: p[1] + Math.sin(a) * d, r: .55 + rnd() * .75, t: p.t + rnd() * 120, life: 560 + rnd() * 540, up: 12 + rnd() * 30, over: 3 + rnd() * 13, sway: rnd() * 6.283 }); } }));
    return { long: 1900, at(t) { clear(); solid((p) => t < p.t); grains.forEach((b) => { const q = (t - b.t) / b.life; if (q <= 0 || q >= 1) return; const e = out(q), a = (1 - q) ** 1.35; g.fillStyle = css(mix(ink, o.pen, Math.min(1, q * 1.5)), a); g.beginPath(); g.arc(b.x + b.over * e + Math.sin(b.sway + q * 4) * 2.2 * q, b.y - b.up * (q * .55 + e * .45), b.r * (1 - q * .55), 0, 6.283); g.fill(); }); } };
  }
}"""
# ...beside the editor's, which tells what it was handed (TELL): the dots painted, and how many of them differ, at nine moments.
TELL = """;(() => { const f = SkriblInkMist.of; SkriblInkMist.of = (c, s, o) => { window.HANDED = { s, ink: o.ink, pen: o.pen, wide: o.wide, box: o.box, D: c.width / o.box[0] }; return f(c, s, o); }; })();"""
BESIDE = """([ink, pen]) => { const o = HANDED, mk = () => { const c = document.createElement('canvas'); c.width = o.box[0] * o.D; c.height = o.box[1] * o.D; return c; }, A = mk(), B = mk(), out = [];
  const a = vapour(A, o.s, 'mist', ink, { wide: 9 * 164 / 530, box: o.box, pen }), z = SkriblInkMist.of(B, o.s, o), px = (c) => c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
  [0, 200, 400, 600, 800, 1000, 1200, 1500, 1800].forEach((t) => { a.at(t); z.at(t); const p = px(A), q = px(B); let on = 0, n = 0; for (let i = 0; i < p.length; i += 4) { if (p[i + 3]) on++; if ([0, 1, 2, 3].some((k) => p[i + k] !== q[i + k])) n++; } out.push([on, n]); }); return [out, a.long, z.long]; }"""
# That page's mist over an empty paper, where the words stood, as it is that long after it begins: what the screen should be then.
STOOD = """([at, ms, ink, pen]) => { let c = document.getElementById('stood'); if (!c) { const v = document.querySelector('.canvas-empty-hand'), p = v.querySelector('path'), W = at[2] - at[0], k = W / v.viewBox.baseVal.width, M = 40, T = 90, box = [Math.ceil(W + 2 * M), Math.ceil(at[3] - at[1] + T + M)], D = devicePixelRatio;
  c = document.createElement('canvas'); c.id = 'stood'; c.width = Math.round(box[0] * D); c.height = Math.round(box[1] * D); c.style.cssText = `position:fixed;pointer-events:none;z-index:99;left:${at[0] - M}px;top:${at[1] - T}px;width:${box[0]}px;height:${box[1]}px`; document.body.appendChild(c);
  c.v = vapour(c, p.getAttribute('d').split('M').filter(Boolean).map((q) => q.split('L').map((o) => { const [x, y] = o.trim().split(/[ ,]+/).map(Number); return [M + x * k, T + y * k]; })), 'mist', ink, { wide: +p.getAttribute('stroke-width') * k, box, pen }); } c.v.at(ms); }"""
INKS = {"light": ([95, 95, 97], [109, 76, 240]), "dark": ([141, 143, 146], [150, 126, 255])}
LOOK = """() => { const q = (s) => document.querySelector(s), box = (e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map((v) => Math.round(v * 100) / 100); }, hint = q('#canvasEmptyHint, #flipEmptyHint'),
  there = (e) => { if (!e || !e.getClientRects().length || getComputedStyle(e).visibility !== 'visible' || e.tagName !== 'INPUT' && +getComputedStyle(e).opacity < .1) return false; const r = e.getBoundingClientRect(), at = document.elementFromPoint((r.left + r.right) / 2, (r.top + r.bottom) / 2); return !!at && (e === at || e.contains(at) || e.disabled && at.contains(e)); };      // (one that is off takes no pointer, and is there all the same)
  const u = q('#undoBtn, #undo'), z = q('#redoBtn, #redo'), f = q('#paperBtn'), t = q('#paperTray'), p = q('#postBtn'), up = !!t && !t.hidden && !t.classList.contains('is-away');
  return { fan: there(f), undo: there(u), redo: there(z), post: there(p), fanAt: f && box(f), undoAt: box(u), redoAt: box(z), postAt: p && box(p), more: box(q('#menuBtn, #moreBtn') || p), paper: box(hint.parentNode), up, open: f && f.getAttribute('aria-expanded'),
    words: [...hint.children].filter((e) => e.getClientRects().length && +getComputedStyle(hint).opacity > .02).map((e) => [e.textContent.trim(), box(e)]), focus: document.activeElement && (document.activeElement.id || document.activeElement.dataset.paper || ''),
    tray: up ? { at: box(t), say: t.querySelector('.paper-say').textContent.trim(), ground: getComputedStyle(t).backgroundColor, inks: [...t.querySelectorAll('.paper-name, .paper-say')].map((e) => getComputedStyle(e).color),
      four: [...t.querySelectorAll('.paper-opt')].map((e) => { const r = e.getBoundingClientRect(), i = e.querySelector('.fl-door') || e.querySelector('input') || e;      /* (the rainbow's: its door once lib/flower.js is here, and its picker until then) */
        return [e.textContent.trim(), Math.round(r.width), Math.round(r.height), there(i), e.getAttribute('aria-pressed') === 'true' || e.classList.contains('is-on')]; }) } : null,
    front: f && getComputedStyle(f.querySelector('.pf-on')).fill, line: f && getComputedStyle(f).color }; }"""
GROUND = """() => { const f = typeof serializeFlip === 'function' ? serializeFlip({}).frames[0] : serializeSkribl().frames[0], b = f && f.background; return { held: String(bgColor).toLowerCase(), lit: [...document.querySelectorAll('.bg-swatch.active')].map((e) => (e.dataset.bg || 'custom').toLowerCase()), saved: String((b && b.color) || b).toLowerCase(), ink: (f.strokes || []).length }; }"""


def hexed(c):
    return "#%02x%02x%02x" % tuple(round(v) for v in rgb(c)[:3])


with sync_playwright() as pw:
    b = getattr(pw, R.engine).launch()

    def opened(path, init=MET, who=juno, flower=True, **kw):
        def before(s):
            s.ctx.add_init_script(init + FRAMES)
            if not flower:      # (where lib/flower.js has not come: the rainbow is the device's own picker, as it was)
                s.ctx.route("**/lib/flower.js*", lambda r: r.fulfill(status=200, content_type="text/javascript", body=""))
        s = See(b, who, before=before, **(kw or PHONE))
        s.pg.goto(BASE + path)
        s.pg.wait_for_function(waits.EDITOR_UP, polling=50)
        s.pg.wait_for_function("() => document.getElementById('paperBtn') ? document.documentElement.classList.contains('on-paper') === !document.querySelector('.canvas-empty-hint').classList.contains('hidden') : true", polling=50)
        return rest(s)

    def bare(s):
        """...and its words have gone."""
        s.pg.wait_for_function("() => document.querySelector('.canvas-empty-hand').getAttribute('data-state') === 'gone'", polling=50)
        return rest(s)

    def held(path, more="", **kw):
        """A page whose clock is ours from its first moment; stepped until the editor is up, a few ms at a time."""
        s = See(b, juno, before=lambda s: s.ctx.add_init_script(CLOCK + "CLOCK.hold();" + MET + more), **(kw or PHONE))
        s.pg.goto(BASE + path, wait_until="commit")
        for _ in range(1200):
            try:
                if s.pg.evaluate("() => !!window.CLOCK && document.readyState === 'complete' && (" + waits.EDITOR_UP + ")()"):
                    break
                s.pg.evaluate("() => window.CLOCK && CLOCK.step(1)")
            except Exception:  # noqa: BLE001 -- a page on its way
                pass
            s.pg.wait_for_timeout(8)
        return s

    def step(s, ms):
        s.pg.evaluate("(ms) => CLOCK.step(ms)", ms)
        s.pg.wait_for_timeout(12)

    def state(s):
        return s.pg.evaluate("() => document.querySelector('.canvas-empty-hand').getAttribute('data-state')")

    def shot(s, inset=0):
        r = look(s)["paper"]
        return Image.open(io.BytesIO(s.pg.screenshot(clip={"x": r[0] + inset, "y": r[1] + inset, "width": r[2] - r[0] - 2 * inset, "height": r[3] - r[1] - 2 * inset}))).convert("RGB")

    def cloud(im):
        """What is on it: how much, how high its middle is, and its colour."""
        w, h = im.size
        ground, d, n, y, c = im.getpixel((8, 8)), im.load(), 0, 0, [0, 0, 0]
        for j in range(0, h, 2):
            for i in range(0, w, 2):
                q = d[i, j]
                e = sum(abs(q[k] - ground[k]) for k in range(3))
                if e > 24:
                    n += e
                    y += e * j
                    c = [c[k] + e * q[k] for k in range(3)]
        return [n, y / n if n else 0, [round(v / n) for v in c] if n else None]

    def rest(s, ms=0):
        """At rest: nothing on its way in or out."""
        s.pg.wait_for_timeout(ms)
        s.pg.wait_for_function("() => new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(() => ok(!document.getAnimations().some((a) => a.playState === 'running' && a.effect && a.effect.getComputedTiming().endTime < 5000)))))", polling=50)
        return s

    def press(s, q):
        (s.pg.locator(q).tap if s.touch else s.pg.locator(q).click)()
        return rest(s)

    def look(s):
        return s.pg.evaluate(LOOK)

    def line(s, x=.2, y=.2, n=14):
        r = look(s)["paper"]
        at = lambda i: (r[0] + (r[2] - r[0]) * x + i * 9, r[1] + (r[3] - r[1]) * y + (i % 4) * 5)  # noqa: E731
        s.pg.mouse.move(*at(0))
        s.pg.mouse.down()
        for i in range(1, n):
            s.pg.mouse.move(*at(i))
        s.pg.mouse.up()
        s.pg.wait_for_function("() => !document.body.classList.contains('stroking')", polling=50)
        rest(s, 200)
        return at(0)

    def pinch(s, then=lambda: None):
        """Two fingers, one down after the other as a hand's are, opening on the middle of the paper; `then`, with them still down."""
        r, cdp = look(s)["paper"], s.ctx.new_cdp_session(s.pg)
        x, y = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2

        def touch(kind, *xs):
            cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [{"x": x + d, "y": y, "id": i} for i, d in enumerate(xs)]})

        touch("touchStart", -40)
        s.pg.wait_for_timeout(60)
        touch("touchStart", -40, 40)
        for i in range(1, 8):
            touch("touchMove", -40 - i * 8, 40 + i * 8)
        s.pg.wait_for_timeout(400)
        then()
        touch("touchEnd")

    def paper(s, inset=26):
        """The colours painted on the paper, its rounded corners and its own edge left out."""
        r = look(s)["paper"]
        im = Image.open(io.BytesIO(s.pg.screenshot(clip={"x": r[0] + inset, "y": r[1] + inset, "width": r[2] - r[0] - 2 * inset, "height": r[3] - r[1] - 2 * inset}))).convert("RGB")
        return sorted(im.getcolors(1 << 24), reverse=True)

    @R.part(1)
    def to_mist():
        for name, path in EDITORS:
            for th in ("light", "dark"):
                s = held(path, color_scheme=th, **PHONE)
                a = look(s)
                w = a["words"]
                mid = w and [abs(w[0][1][i] + w[0][1][i + 2] - a["paper"][i] - a["paper"][i + 2]) / 2 for i in (0, 1)]
                whole, t, read = shot(s, 26), 0, None
                while state(s) == "done" and t < 4000:
                    step(s, 40)
                    t += 40
                    if state(s) == "done":
                        read = unlike(whole, shot(s, 26))
                begins = state(s)
                ims = [shot(s, 26)]
                same = unlike(whole, ims[0])
                while state(s) == "mist" and len(ims) < 60:
                    step(s, 100)
                    ims.append(shot(s, 26))
                seen = [cloud(im) for im in ims]
                step(s, 700)
                end = sorted(shot(s, 26).getcolors(1 << 24), reverse=True)
                n = [x[0] for x in seen]
                violet = [x[2] for x in seen if x[2] and x[0] > n[0] * .15][-1]
                g = PAPER if th == "light" else DARK
                check(f"{name}, {th}: its two or three words are in the middle of the paper, alone, and there to be read for a second or two", len(w) == 1 and w[0][0] in ("Draw anything", "Draw page 1") and max(mid) <= 1.5 and read is not None and read < .1 and 900 <= t <= 2400, json.dumps([w, mid, t, read]))
                check(f"{name}, {th}: they come apart from just where they stood, thin out and rise, by way of the pen's violet, and are gone inside two seconds and a half", begins == "mist" and same <= .12 and n[-1] == 0 and 12 <= len(n) <= 26 and all(q <= p * 1.12 + 1 for p, q in zip(n[2:], n[3:])) and seen[len(n) // 2][1] < seen[0][1] - 4 and violet[2] > max(violet[:2]) + 18, json.dumps([begins, same, n, round(seen[0][1]), round(seen[len(n) // 2][1]), violet]))
                if R.engine == "chromium":      # (another engine lays a line drawn as one thing and as another half a px apart)
                    s.pg.evaluate("(c) => { (0, eval)(c); }", PRESSED + "\nwindow.vapour = vapour;")
                    apart = {}
                    for j in range(1, len(ims) - 1, 3):      # (its first frame is its beginning)
                        s.pg.evaluate(STOOD, [w[0][1], (j - 1) * 100, *INKS[th]])
                        apart[(j - 1) * 100] = unlike(ims[j], shot(s, 26), 24)
                    s.pg.evaluate("() => document.getElementById('stood').remove()")
                    check(f"{name}, {th}: and at every moment of it the screen is what the page the owner pressed would show there", len(apart) >= 6 and max(apart.values()) <= .02, json.dumps(apart))
                check(f"{name}, {th}: ...and then the paper is one colour from side to side: not a word, not a mark on it", [len(end), "#%02x%02x%02x" % end[0][1]] == [1, g] and not look(s)["words"], json.dumps([len(end), "#%02x%02x%02x" % end[0][1]]))
                s.close()
            s = opened(path)
            f, once = [x for x in s.pg.evaluate("() => SEEN") if x[3]], bare(s) and look(s)["words"]
            s.pg.reload()
            s.pg.wait_for_function(waits.EDITOR_UP, polling=50)
            again = look(s)["words"]
            bare(s)
            check(f"{name}: they are there from the first frame, and so at every opening", len(f) > 3 and f[0][0] and not once and len(again) == 1 and not look(s)["words"], json.dumps([len(f), f[0], once, again]))
            s.close()
            got = {}
            for when in ("whole", "half gone"):
                s = held(path, **DESK)
                while state(s) != "mist":
                    if when == "whole":
                        break
                    step(s, 40)
                if when != "whole":
                    for _ in range(8):
                        step(s, 100)
                r = look(s)["paper"]
                at = [(r[0] + (r[2] - r[0]) * (.32 + i * .025), (r[1] + r[3]) / 2 + (i % 3) * 4) for i in range(15)]
                s.pg.mouse.move(*at[0])
                s.pg.mouse.down()
                for p in at[1:]:
                    s.pg.mouse.move(*p)
                    step(s, 8)
                for _ in range(12):
                    step(s, 34)
                left = s.pg.evaluate("() => { const h = document.querySelector('.canvas-empty-hint'); return [+getComputedStyle(h).opacity, !!document.querySelector('.canvas-empty-mist')]; }")
                s.pg.mouse.up()
                for _ in range(14):
                    step(s, 60)
                ink = s.pg.evaluate(GROUND)["ink"]
                s.pg.evaluate("() => document.querySelector('#undoBtn, #undo').click()")
                s.pg.mouse.move(3, 3)      # (Flip's own cross follows a mouse over the paper)
                since = []
                for j in range(50):      # (at no time of it: they would go again by themselves)
                    step(s, 100)
                    if j % 4 == 3:
                        since += [w_[0] for w_ in look(s)["words"]]
                got[when] = [left, ink, since, len(shot(s, 26).getcolors(1 << 24))]
                s.close()
            check(f"{name}: a line begun over them, whole or half gone, is whole itself, and what is left of them is gone by its next breath; undone to nothing the paper is empty, and they are not back", all(v[0] == [0, False] and v[1] >= 12 and v[2] == [] and v[3] == 1 for v in got.values()), json.dumps(got))
            got = {}
            for why in ("no motion wanted", "the mist not to be had"):
                s = See(b, juno, before=lambda s: s.ctx.add_init_script(MET + "window.MISTS = 0; new MutationObserver(() => { if (document.querySelector('.canvas-empty-mist')) MISTS++; }).observe(document, { childList: true, subtree: true });"), **{**PHONE, **({"reduced_motion": "reduce"} if why.startswith("no") else {})})
                if why.startswith("the"):
                    s.pg.route("**/inkmist.js*", lambda r: r.abort())
                s.pg.goto(BASE + path)
                s.pg.wait_for_function(waits.EDITOR_UP, polling=50)
                w = look(s)["words"]
                bare(s)
                got[why] = [len(w), look(s)["words"], s.pg.evaluate("() => MISTS"), len(shot(s, 26).getcolors(1 << 24))]
                s.close()
            anew = {}
            for how in ("after a line",) + (("after another paper",) if "pad" in path else ()):      # (in Flip a paper alone is nothing to begin again from: "Already a fresh one")
                s = bare(opened(path))
                if how == "after a line":
                    line(s)
                    if "pad" in path:
                        press(s, "#recordBtn")      # (Done: New waits for a take to end)
                else:
                    press(s, "#paperBtn")
                    press(s, f"#paperTray [data-paper='{WHITE}']")
                s.pg.evaluate("() => document.querySelector('#clearMenuItem, #miClearAll').click()")      # (New's own Start)
                s.pg.wait_for_function("() => document.querySelector('.canvas-empty-hand').getAttribute('data-state') === 'done'", polling=20)
                s.pg.wait_for_timeout(450)      # (they fade in as they faded out)
                a = [len(look(s)["words"]), s.pg.evaluate(GROUND)["ink"]]
                bare(s)
                anew[how] = a + [len(look(s)["words"])]
                s.close()
            check(f"{name}: another drawing begun, by New, has them as an open does, and then it is empty too", all(v == [1, 0, 0] for v in anew.values()), json.dumps(anew))
            check(f"{name}: with no motion wanted, or the mist not to be had, they are there and then they are not, and there is no mist", all(v == [1, [], 0, 1] for v in got.values()), json.dumps(got))
        got = {q: [k in app.test_client().get("/skribl-pad?" + q, base_url=BASE).get_data(as_text=True) for k in (words, "canvas-empty-sub", ' is-start"', 'id="paperBtn"')] for q, words in (("compose=1&face=1", "Draw your face"), ("compose=1&paper=1", "Draw your paper"))}
        check("a face and a wrapping paper say what they are for, as they did, and go on saying it", all(v == [True, True, False, False] for v in got.values()), json.dumps(got))

        # In a post box, the first time, a snail draws itself above them (verify_identity): a new drawing begun after it has them for as long as any other.
        s = See(b, juno, before=lambda s: s.ctx.add_init_script(MET + "window.__skriblOnceForce = true;"), **PHONE)
        s.pg.goto(BASE + "/skribl-pad?compose=1")
        s.pg.wait_for_function(waits.EDITOR_UP, polling=50)
        s.pg.wait_for_function("() => { const o = document.getElementById('hintOnce'); return !!o && o.classList.contains('is-on'); }", timeout=20000, polling=50)
        s.pg.wait_for_function("() => document.querySelector('.canvas-empty-hand').getAttribute('data-state') === 'gone'", timeout=30000, polling=50)
        line(s)
        press(s, "#recordBtn")
        took = s.pg.evaluate("""() => new Promise((ok) => { const w = document.querySelector('.canvas-empty-hand'); let at = 0; new MutationObserver(() => { const q = w.getAttribute('data-state'); if (q === 'done' && !at) at = performance.now(); if (q === 'mist' && at) ok(Math.round(performance.now() - at)); }).observe(w, { attributes: true, attributeFilter: ['data-state'] });
          document.getElementById('clearMenuItem').click(); setTimeout(() => ok(-1), 9000); })""")
        s.close()
        check("in a post box, where the snail has been, another drawing begun has them for no longer than any other", 900 <= took <= 2900, f"{took} ms")
        # Where the page shows no words at all (a draw-back, the little book's Draw along) there is nothing to go: no mist is made, and nothing is said on the console.
        for name, path in EDITORS:
            s = See(b, juno, before=lambda s: s.ctx.add_init_script(MET + "window.MISTS = 0; document.addEventListener('DOMContentLoaded', () => { const e = document.createElement('style'); e.textContent = '.canvas-empty-hint { display: none !important; }'; document.head.appendChild(e); new MutationObserver((l) => l.forEach((m) => m.addedNodes.forEach((n) => { if (n.className === 'canvas-empty-mist') MISTS++; }))).observe(document, { childList: true, subtree: true }); });"), **PHONE)
            s.pg.goto(BASE + path)
            s.pg.wait_for_function("() => document.querySelector('.canvas-empty-hand').getAttribute('data-state') === 'gone'", polling=50)
            m = [s.pg.evaluate("() => MISTS"), s.pg.evaluate("() => /NaN/.test(document.querySelector('.canvas-empty-hand path').getAttribute('d'))")]
            s.close()
            check(f"{name}: with no words shown on the page, no mist is made of them", m == [0, False], json.dumps(m))

        # The mist itself is the one they pressed, on the Pad, by day and in the dark.
        same = {}
        for th, (ink, pen) in INKS.items():
            s = See(b, juno, before=lambda s: s.ctx.add_init_script(MET), **PHONE, color_scheme=th)
            s.pg.route("**/inkmist.js*", lambda r: r.fulfill(body=(pathlib.Path(__file__).resolve().parents[1] / "skribl/static/lib/inkmist.js").read_text(encoding="utf-8") + TELL, content_type="text/javascript"))
            s.pg.goto(BASE + "/skribl-pad")
            s.pg.wait_for_function("() => !!window.HANDED", polling=50)
            s.pg.evaluate("(c) => { (0, eval)(c); }", PRESSED + "\nwindow.vapour = vapour;")
            same[th] = s.pg.evaluate(BESIDE, [ink, pen])
            s.close()
        check("the Pad: the mist is the one the owner pressed and picked, by day and in the dark: not one dot of it different at nine moments, and as long", all(v[1] == v[2] == 1900 and all(n == 0 for _, n in v[0]) and v[0][0][0] > 3000 for v in same.values()), json.dumps(same))

    @R.part(2)
    def undos_place():
        for name, path in EDITORS:
            at, moved, kept = {}, {}, {}
            for screen, kw in (("a phone", PHONE), ("a small one", SMALL), ("on its side", SIDE), ("a tablet", TABLET), ("a computer", DESK)):
                s = opened(path, **kw)
                s.pg.evaluate("() => document.getElementById('paperBtn').scrollIntoView({ block: 'nearest' })")      # (a Flip on a phone on its side is taller than the window)
                a = look(s)
                f = a["fanAt"]
                at[screen] = [round(abs((f[0] + f[2]) / 2 - (a["undoAt"][0] + a["redoAt"][2]) / 2), 2), round(f[2] - f[0]), round(f[3] - f[1])]
                kept[screen] = [a["fan"], a["undo"], a["redo"]]
                bar = "() => [...document.querySelector('#undoBtn, #undo').parentNode.querySelectorAll('button')].filter((e) => e.id !== 'paperBtn' && e.getClientRects().length && !e.closest('#paperTray')).map((e) => [e.id, Math.round(e.getBoundingClientRect().left * 10)])"
                was = s.pg.evaluate(bar)
                moved[screen] = was != s.pg.evaluate("() => { const e = document.getElementById('paperBtn'), t = document.getElementById('paperTray'); e.remove(); t.remove(); return (" + bar + ")(); }")
                s.close()
            check(f"{name}: the fan stands between where Undo and Redo will be, on every screen, a finger's 44px or more; they are neither seen nor to be pressed under it", all(v[0] <= .75 and min(v[1:]) >= 44 for v in at.values()) and all(v == [True, False, False] for v in kept.values()), json.dumps([at, kept]))
            check(f"{name}: ...and nothing in the bar is anywhere else for it", not any(moved.values()), json.dumps(moved))
            s = opened(path)
            f = s.pg.evaluate("() => SEEN")
            # A touch that draws nothing leaves the paper as it was: the fan there as it lifts, and no words.
            still_ = {}
            for how in (("a pinch",) if R.engine == "chromium" else ()) + (("select", "smudge", "blur") if path == "/flip" else ()):      # (two fingers are put down by Chromium's own tools)
                t = bare(opened(path))
                n, held_ = t.pg.evaluate("() => SEEN.length"), []
                if how == "a pinch":
                    pinch(t, lambda: held_.append(look(t)["fan"]))
                else:
                    r = look(t)["paper"]
                    t.pg.evaluate("(q) => setTool(q)", how)
                    t.pg.mouse.move((r[0] + r[2]) / 2 - 30, (r[1] + r[3]) / 2)
                    t.pg.mouse.down()
                    t.pg.mouse.move((r[0] + r[2]) / 2 + 30, (r[1] + r[3]) / 2, steps=5)
                    t.pg.mouse.up()
                t.pg.wait_for_timeout(500)
                a = look(t)
                still_[how] = [a["fan"], a["undo"], t.pg.evaluate("(n) => SEEN.slice(n).filter((x) => x[0]).length", n), t.pg.evaluate("() => ZoomView.get().zoom > 1.5"), held_]
                t.close()
            check(f"{name}: a pinch on it, or a tool with nothing to work on, leaves it as it was: the fan there while they are down and as they lift, and at no frame the words again", all(v == ([True, False, 0, True, [True]] if how == "a pinch" else [True, False, 0, False, []]) for how, v in still_.items()), json.dumps(still_))
            first = look(s)
            line(s)
            drawn = look(s)
            press(s, "#undoBtn, #undo")
            back = look(rest(s, 350))      # (one fades out as the other fades in)
            press(s, "#redoBtn, #redo")
            again = look(rest(s, 350))
            k = ("fan", "undo", "redo")
            check(f"{name}: it is there from the first frame, and Undo is not, at none of them", len([x for x in f if x[3]]) > 3 and all(x[1] for x in f if x[3]) and not any(x[2] for x in f), json.dumps([len(f), [x for x in f if x[3]][:2], sum(x[2] for x in f)]))
            check(f"{name}: the first line gives Undo and Redo their place; undone to nothing the papers are in Undo's, with Redo beside them, and the line comes back", [[x[i] for i in k] for x in (first, drawn, back, again)] == [[True, False, False], [False, True, True], [True, False, True], [False, True, True]] and max(abs(p_ - q_) for p_, q_ in zip(back["fanAt"], back["undoAt"])) <= 1 and s.pg.evaluate(GROUND)["ink"] > 0, json.dumps([[x[i] for i in k] for x in (first, drawn, back, again)] + [back["fanAt"], back["undoAt"]]))
            press(s, "#undoBtn, #undo")
            press(s, "#paperBtn")
            press(s, f"#paperTray [data-paper='{WHITE}']")
            rest(s, 900)
            press(s, "#redoBtn, #redo")
            g = s.pg.evaluate(GROUND)
            check(f"{name}: ...and another paper picked then, it comes back on that", g["held"] == WHITE and g["ink"] >= 12, json.dumps(g))
            hops = {}
            for screen, kw in (("a phone", PHONE), ("a small one", SMALL), ("a tablet", TABLET), ("a desk", DESK)):
                d = opened(path, **kw)
                d.pg.wait_for_function("() => SEEN.filter((x) => x[1] && x[3]).length > 5", polling=50)      # (a slow machine has painted few by now)
                at = [x[6] for x in d.pg.evaluate("() => SEEN") if x[3] and x[1]]
                hops[screen] = round(sorted(abs(v) for v in at)[-2], 2) if len(at) > 3 else None      # (but for the one frame in which the smallest phones' bar is laid again, as it is found to scroll)
                d.close()
            check(f"{name}: it is in the middle of their place from the first frame, on every screen", all(v is not None and v <= .75 for v in hops.values()), json.dumps(hops))
            # A weak signal, the first open after an update: its own file does not come, or comes late.
            w = See(b, juno, before=lambda s: s.ctx.add_init_script(MET + FRAMES), **PHONE)
            w.pg.route("**/paperpick.js*", lambda r: r.abort())
            w.pg.goto(BASE + path)
            w.pg.wait_for_function(waits.EDITOR_UP, polling=50)
            none = look(rest(w, 300))
            line(w)
            put = look(w)
            press(w, "#undoBtn, #undo")
            gone_ = w.pg.evaluate(GROUND)["ink"]
            w.close()
            hold, let = [], [False]
            w = See(b, juno, before=lambda s: s.ctx.add_init_script(MET + FRAMES), **PHONE)
            w.pg.route("**/paperpick.js*", lambda r: r.continue_() if let[0] else hold.append(r))
            w.pg.goto(BASE + path, wait_until="commit")
            w.pg.wait_for_function("() => window.SEEN && SEEN.length && SEEN[SEEN.length - 1][1] && SEEN[SEEN.length - 1][3]", polling=50)
            w.pg.wait_for_timeout(300)
            w.pg.evaluate("() => document.getElementById('paperBtn').click()")
            let[0] = True      # (from here on it is answered, however often it is asked for)
            for r in hold:
                r.continue_()
            w.pg.wait_for_function(waits.EDITOR_UP, polling=50)
            late = look(rest(w, 500))
            w.close()
            check(f"{name}: where its own file never comes, Undo and Redo have their place, and Undo undoes; a press before it had come is kept for it", [none[i] for i in k] == [False, True, True] and [put[i] for i in k] == [False, True, True] and gone_ == 0 and late["up"], json.dumps([[none[i] for i in k], [put[i] for i in k], gone_, late["up"]]))
            fronts = {}
            for th, more in (("light", ""), ("dark", ""), ("dark", "try { localStorage.setItem('skribl_brush', 'watercolor'); } catch (e) {}")):
                d = opened(path, init=MET + more, color_scheme=th)
                fronts[th + (", watercolor" if more else "")] = [sorted({x[4] for x in d.pg.evaluate("() => SEEN") if x[3]}), d.pg.evaluate("() => SEEN[SEEN.length - 1][5]")]
                d.close()
            check(f"{name}: the sheet in front of it is the paper it opens on, at every frame, by day, in the dark, and with watercolor's paper", all(v[0] == [v[1]] for v in fronts.values()) and len({v[1] for v in fronts.values()}) == 2, json.dumps(fronts))
            # Opened again with its ink on it: at no frame the fan.
            s.pg.wait_for_timeout(900)
            s.pg.goto("about:blank")
            s.pg.goto(BASE + path)
            s.pg.wait_for_function(waits.EDITOR_UP, polling=50)
            s.pg.wait_for_function("() => document.querySelector('.canvas-empty-hint').classList.contains('hidden')", polling=50)
            rest(s, 500)
            f, a = s.pg.evaluate("() => SEEN"), look(s)
            check(f"{name}: a drawing come back to, its ink on it, has Undo and Redo there from the first frame, and never the fan", len(f) > 3 and not any(x[1] for x in f) and [a[i] for i in k] == [False, True, True], json.dumps([len(f), sum(x[1] for x in f), [a[i] for i in k]]))
            s.close()
        inks = {}
        for th in ("light", "dark"):
            s = opened("/skribl-pad", color_scheme=th, **DESK)
            a = look(s)
            r = a["fanAt"]
            im = Image.open(io.BytesIO(s.pg.screenshot(clip={"x": r[2] + 3, "y": r[1] + 2, "width": 3, "height": 3}))).convert("RGB")
            inks[th] = [round(contrast(rgb(a["line"]), im.getpixel((1, 1))), 1), s.pg.evaluate("() => { const e = document.querySelector('#paperBtn .tool-btn-label'); return e.getClientRects().length ? e.textContent : ''; }")]
            s.close()
        check("its line, and its name beside it on a computer, read on the bar, by day and in the dark: 4.5 to 1 or more", all(v[0] >= 4.5 and v[1] == "Paper" for v in inks.values()), json.dumps(inks))

    @R.part(3)
    def over_the_bar():
        for name, path in EDITORS:
            got, reads = {}, {}
            for screen, kw in (("a phone", PHONE), ("a small one", SMALL), ("on its side", SIDE), ("a tablet", TABLET), ("a computer", DESK), ("a phone, dark", {**PHONE, "color_scheme": "dark"})):
                s = opened(path, **kw)
                a = look(press(s, "#paperBtn"))
                t, w, p = a["tray"], s.pg.viewport_size, a["paper"]
                if not t:
                    got[screen] = "not up"
                    s.close()
                    continue
                x = t["at"]
                room = p[2] - p[0] >= x[2] - x[0]      # (where the paper is as wide as they are)
                got[screen] = [x[0] >= 0 and x[1] >= 0 and x[2] <= w["width"] and x[3] <= w["height"], not room or x[0] >= p[0] - 1 and x[2] <= p[2] + 1, 3 <= a["fanAt"][1] - x[3] <= 26, all(o[1] >= 44 and o[2] >= 44 and o[3] for o in t["four"]), [o[0] for o in t["four"] if o[4]], a["open"]]
                reads[screen] = round(min(contrast(rgb(i), rgb(t["ground"])) for i in t["inks"]), 1)
                s.close()
            check(f"{name}: pressed, the four come up over the bar on every screen: in the window, no further than the paper's sides, each a finger's and there to be pressed, the one it is on ringed", all(v[:4] == [True] * 4 and v[4] == ["Dark" if "dark" in k else "Paper"] and v[5] == "true" for k, v in got.items()), json.dumps(got))
            check(f"{name}: ...and their names and their line read on their card, 4.5 to 1 or more", len(reads) == 6 and min(reads.values()) >= 4.5, json.dumps(reads))
            s = opened(path, **DESK)
            press(s, "#paperBtn")
            press(s, "#paperBtn")
            one = look(s)["up"]
            press(s, "#paperBtn")
            press(s, "#eraserToolBtn")
            other = [look(s)["up"], s.pg.evaluate("() => (typeof flipTool !== 'undefined' ? flipTool : tool)")]
            press(s, "#penToolBtn")
            press(s, "#paperBtn")
            begun = line(s)
            s.pg.mouse.move(3, 3)
            rest(s, 200)
            a, g = look(s), s.pg.evaluate(GROUND)
            im = Image.open(io.BytesIO(s.pg.screenshot(clip={"x": begun[0] - 3, "y": begun[1] - 3, "width": 7, "height": 7}))).convert("RGB")
            whole = sum(1 for q in im.getdata() if q[2] - q[1] > 60)      # (the pen's violet, where it was put down)
            check(f"{name}: a press on another tool puts them away, and is that tool's", other == [False, "eraser"], json.dumps(other))
            check(f"{name}: the fan again puts them away; and a line begun with them up is a line, from its first dot, and they are gone", not one and not a["up"] and g["ink"] >= 12 and g["held"] == PAPER and whole >= 12, json.dumps([one, a["up"], g, whole]))
            s.close()
            s = opened(path, **DESK)
            s.pg.locator("#paperBtn").focus()
            s.pg.keyboard.press("Enter")
            at = look(rest(s))
            s.pg.keyboard.press("Escape")
            off = look(rest(s))
            s.pg.keyboard.press("Enter")
            rest(s)
            s.pg.keyboard.press("Tab")
            s.pg.keyboard.press("Enter")
            end = look(rest(s))
            g = s.pg.evaluate(GROUND)
            check(f"{name}: by the keys: opened, the one it is on has the focus; Escape puts them away and the fan has it back; the next one along picked, and so again", at["up"] and at["focus"] == PAPER and not off["up"] and off["focus"] == "paperBtn" and not end["up"] and end["focus"] == "paperBtn" and g["held"] == WHITE, json.dumps([[x["up"], x["focus"]] for x in (at, off, end)] + [g["held"]]))
            s.close()
        said = {}
        for k, path, who in (("your own Pad", "/skribl-pad", juno), ("over a post", "/skribl-pad?compose=1", juno), ("a visitor's", "/skribl-pad", None)):
            t = app.test_client().get(path, base_url=BASE).get_data(as_text=True) if who is None else None
            if t is None:
                s = opened(path, who=who)
                said[k] = look(press(s, "#paperBtn"))["tray"]["say"]
                s.close()
            else:
                said[k] = "Everyone sees it on this paper" if "Everyone sees it on this paper" in t else "?"
        check("what they say is the owner's: by yourself that it stays with your drawing, over a post and for a visitor that everyone sees it on this", said == {"your own Pad": "This paper stays with your drawing", "over a post": "Everyone sees it on this paper", "a visitor's": "Everyone sees it on this paper"}, json.dumps(said))

        # The two notes that stand over the bar step aside for them, and are there again after (a newcomer's; and Add to Home Screen, on an iPhone).
        aside = {}
        for name, path in EDITORS:
            s = See(b, juno, before=lambda s: s.ctx.add_init_script(MET + FRAMES + "window.__skriblLearnForce = true;"), **PHONE)
            s.pg.goto(BASE + path)
            s.pg.wait_for_function(waits.EDITOR_UP, polling=50)
            s.pg.wait_for_function("() => !!document.querySelector('.lc-note')", polling=50)
            s.pg.evaluate("() => { const h = document.getElementById('homeScreenBanner'); if (h) { h.style.bottom = '90px'; h.hidden = false; } }")
            NOTES = "() => [...document.querySelectorAll('.lc-note, .hs-banner')].map((e) => getComputedStyle(e).visibility)"
            rest(s, 200)
            before = s.pg.evaluate(NOTES)
            press(s, "#paperBtn")
            u = look(s)
            while_ = s.pg.evaluate(NOTES)
            press(s, "#paperBtn")
            aside[name] = [set(before) == {"visible"} and len(before) >= 1, set(while_) == {"hidden"}, bool(u["tray"]) and all(o[3] for o in u["tray"]["four"]), s.pg.evaluate(NOTES) == before]
            s.close()
        check("a note that stands over the bar steps aside while the papers are up, every one of them there to be pressed, and is there again after", all(all(v) for v in aside.values()), json.dumps(aside))
        # The little V of every card that rises from the bar points at the button it came from (the shape picker's was 100px from Shape on a phone).
        POINTS = """(q) => { const p = document.querySelector(q[0]), t = [q[1], '#toolMoreBtn'].map((k) => document.querySelector(k)).find((e) => e && e.getClientRects().length), v = getComputedStyle(p, '::after'), r = p.getBoundingClientRect(), b = t.getBoundingClientRect();
          return p.hidden ? null : Math.round((r.left + p.clientLeft + parseFloat(v.left) + parseFloat(v.width) / 2 - b.left - b.width / 2) * 10) / 10; }"""
        off = {}
        for name, path in EDITORS:
            for screen, kw in (("a phone", PHONE), ("a small one", SMALL), ("a tablet", TABLET), ("a desk", DESK)):
                s = opened(path, **kw)
                press(s, "#paperBtn")
                off[f"{name}, {screen}: the papers"] = s.pg.evaluate(POINTS, ["#paperTray", "#paperBtn"])
                for tool, card, btn in (("shape", "#shapePop", "#shapeToolBtn"),) + ((("stamp", "#stampPop", "#stampToolBtn"),) if path == "/flip" else ()):
                    s.pg.evaluate("(t) => { if (typeof shelfSetTool === 'function') shelfSetTool(t); else document.getElementById('shapeToolBtn').click(); }", tool)
                    rest(s, 250)
                    off[f"{name}, {screen}: the {tool}s"] = s.pg.evaluate(POINTS, [card, btn])
                s.close()
        check("the little V of each card that rises from the bar is at the middle of the button it came from: the papers, the shapes and Flip's stamps, on a phone, a small one, a tablet and a desk", len(off) == 20 and all(v is not None and abs(v) <= 1 for v in off.values()), json.dumps({k: v for k, v in off.items() if v is None or abs(v) > 1} or {"at the most": max(abs(v) for v in off.values())}))

    @R.part(4)
    def picked():
        for name, path in EDITORS:
            got = {}
            for paper_, want in (("White", WHITE), ("Dark", DARK), ("Paper", PAPER)):
                s = opened(path, init=MET, color_scheme="dark" if paper_ == "Paper" else "light")
                press(s, "#paperBtn")
                press(s, f'#paperTray [data-paper="{want}"]')
                a, g, c = look(rest(s, 900)), s.pg.evaluate(GROUND), paper(s)
                got[paper_] = ["#%02x%02x%02x" % c[0][1] == want and len(c) == 1, [g["held"], g["lit"], g["saved"], g["ink"]] == [want, [want], want, 0], a["up"], hexed(a["front"]) == want, a["fan"]]
                s.close()
            check(f"{name}: one picked is what the paper is, painted, held, lit in the drawer and saved, with nothing drawn; they go, and a first drawing's words with them; it is in front of the fan", all(v == [True, True, False, True, True] for v in got.values()), json.dumps(got))
            # The page, turned.
            s = held(path, **DESK)
            for _ in range(80):
                step(s, 50)
            s.pg.evaluate("() => document.getElementById('paperBtn').click()")
            for _ in range(200):
                if s.pg.evaluate("() => !!window.SkriblPaperTurn"):
                    break
                s.pg.wait_for_timeout(20)
            for _ in range(8):
                step(s, 50)
            s.pg.evaluate("() => { document.getElementById('paperTray').style.visibility = 'hidden'; }")      # (they go as one is picked: not what is looked at)
            was = shot(s)
            s.pg.evaluate("() => document.querySelector('#paperTray [data-paper=\"#0d0f14\"]').click()")
            first, held_ = unlike(was, shot(s)), s.pg.evaluate(GROUND)["held"]
            under = s.pg.evaluate("() => { const r = document.querySelector('.canvas-empty-hint').parentNode.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return [!!document.querySelector('.paper-turn'), !!e && e.className]; }")
            dark = []
            while s.pg.evaluate("() => !!document.querySelector('.paper-turn')") and len(dark) < 60:
                step(s, 40)
                im = shot(s, 26).resize((60, 60))
                dark.append(sum(1 for q in im.getdata() if sum(q) < 90) / 3600)
            end = shot(s, 26).getcolors(1 << 24)
            check(f"{name}: the page turns to it: from exactly what was there, a little more of what was picked at every frame, and in under a second there is nothing else; it has been the paper all along, and the sheet catches nothing", first < .1 and held_ == DARK and under[0] and "paper-turn" not in str(under[1]) and 12 <= len(dark) <= 24 and dark[0] < .02 and dark[-1] > .99 and all(q >= p - .001 for p, q in zip(dark, dark[1:])) and max(q - p for p, q in zip(dark, dark[1:])) < .4 and len(end) == 1, json.dumps([first, held_, under, len(dark), [round(v, 2) for v in dark]]))
            s.pg.evaluate("() => document.querySelector('#paperTray [data-paper=\"#ffffff\"]').click()")
            for _ in range(8):
                step(s, 40)
            r = look(s)["paper"]
            up_ = s.pg.evaluate("() => !!document.querySelector('.paper-turn')")
            s.pg.mouse.move(r[0] + 60, r[1] + 90)
            s.pg.mouse.down()
            gone = not s.pg.evaluate("() => !!document.querySelector('.paper-turn')")
            for i in range(14):
                s.pg.mouse.move(r[0] + 60 + i * 9, r[1] + 90 + (i % 3) * 4)
                step(s, 8)
            s.pg.mouse.up()
            for _ in range(10):
                step(s, 60)
            g = s.pg.evaluate(GROUND)
            check(f"{name}: a line begun while it turns: the sheet is gone, and the line whole on the paper that was picked", up_ and gone and g["ink"] >= 12 and g["held"] == WHITE, json.dumps([up_, gone, g]))
            s.close()
            sheets = {}
            for why, kw, do in (("no motion wanted", {"reduced_motion": "reduce"}, None), ("the grid on it", {}, "() => document.getElementById('gridBtn').click()"), ("the one it was on", {}, None), ("no rounded sheet to draw with", {}, "() => { delete CanvasRenderingContext2D.prototype.roundRect; }")):      # (the last: an iPhone from before iOS 16)
                s = bare(opened(path, init=MET + "window.TURNS = 0; new MutationObserver((l) => l.forEach((m) => m.addedNodes.forEach((e) => { if (e.className === 'paper-turn') TURNS++; }))).observe(document, { childList: true, subtree: true });", **kw, **DESK))
                if do:
                    s.pg.evaluate(do)
                    rest(s, 200)
                press(s, "#paperBtn")
                s.pg.wait_for_timeout(500)
                press(s, f'#paperTray [data-paper="{PAPER if why.startswith("the one") else WHITE}"]')
                rest(s, 300)
                sheets[why] = [s.pg.evaluate("() => !!document.querySelector('.paper-turn')"), s.pg.evaluate(GROUND)["held"], s.pg.evaluate("() => TURNS")]
                s.close()
            check(f"{name}: with no motion wanted, with the grid on it, picked again where it was, or in a browser that has no such sheet to draw, the paper just is what was picked", sheets == {"no motion wanted": [False, WHITE, 0], "the grid on it": [False, WHITE, 0], "the one it was on": [False, PAPER, 0], "no rounded sheet to draw with": [False, WHITE, 0]}, json.dumps(sheets))
            # The rainbow before its flower has come, or where it never does: the device's own picker (with the flower: verify_flower 14). As Safari has it, the colour is
            # "set" at every touch in a picker that is still up, and a picker goes when what it belongs to does.
            APPLE = "Object.defineProperty(Navigator.prototype, 'vendor', { get: () => 'Apple Computer, Inc.' });"
            SET = "(c) => { const i = document.querySelector('#paperTray input'); i.value = c; ['input', 'change'].forEach((k) => i.dispatchEvent(new Event(k, { bubbles: true }))); }"
            FOCUS = "() => document.activeElement.id || document.activeElement.tagName"
            keys = {}
            for engine, more in (("theirs", APPLE.replace("Apple Computer, Inc.", "Google Inc.")), ("Apple's", APPLE)):
                s = opened(path, init=MET + more, flower=False, **DESK)
                s.pg.locator("#paperBtn").focus()
                s.pg.keyboard.press("Enter")
                rest(s)
                s.pg.locator("#paperTray input").focus()
                s.pg.evaluate(SET, "#ffd9e8")
                rest(s, 300)
                a = [look(s)["up"], s.pg.evaluate(FOCUS)]
                s.pg.keyboard.press("Escape")
                keys[engine] = a + [s.pg.evaluate(FOCUS), s.pg.evaluate("() => document.getElementById('paperTray').hidden")]
                s.close()
            check(f"{name}: a colour of one's own set by the keys, the fan has the focus again: at once, or in Apple's browsers, whose picker may still be up, at the next key", keys["theirs"] == [False, "paperBtn", "paperBtn", True] and keys["Apple's"][0] is False and keys["Apple's"][2:] == ["paperBtn", True], json.dumps(keys))
            s, own = bare(opened(path, init=MET + APPLE, flower=False)), []
            laid = "() => document.querySelector('#paperTray input').getClientRects().length > 0"
            press(s, "#paperBtn")
            for c in ("#ffd9e8", "#d9ffe8"):
                s.pg.evaluate("(c) => { const i = document.querySelector('#paperTray input'); i.value = c; ['input', 'change'].forEach((k) => i.dispatchEvent(new Event(k, { bubbles: true }))); }", c)
                rest(s, 350)
                own.append([look(s)["up"], s.pg.evaluate(laid), "#%02x%02x%02x" % paper(s)[0][1]])
            again = look(press(s, "#paperBtn"))["up"]
            s.pg.evaluate("() => { const i = document.querySelector('#paperTray input'); i.dispatchEvent(new Event('change', { bubbles: true })); }")
            line(s)
            check(f"{name}: a colour of one's own is on the paper at every touch in its picker, and the papers are out of sight from the first; what the picker belongs to is there until the next press, and the fan has them back", own == [[False, True, "#ffd9e8"], [False, True, "#d9ffe8"]] and again and not s.pg.evaluate(laid) and s.pg.evaluate(GROUND)["ink"] >= 12, json.dumps([own, again, s.pg.evaluate(laid), s.pg.evaluate(GROUND)]))
            s.close()
            s = opened(path, color_scheme="dark")
            told = {}

            def told_(k):
                a = look(press(s, "#paperBtn"))
                told[k] = [[o[0] for o in a["tray"]["four"] if o[4]], hexed(a["front"])]
                press(s, "#paperBtn")
            told_("as it opened")
            s.pg.evaluate("() => window.SkriblTheme.set('light')")
            rest(s, 350)
            told_("by day")
            s.pg.evaluate("() => document.querySelector('#bgGroup .bg-swatch[data-bg=\"#1a1a2e\"]').click()")
            told_("navy, in the drawer")
            s.pg.evaluate("() => { const i = document.querySelector('#paperTray input'); i.value = '#ffd9e8'; ['input', 'change'].forEach((k) => i.dispatchEvent(new Event(k, { bubbles: true }))); }")
            rest(s, 300)
            told_("a pink of one's own")
            s.pg.evaluate("() => window.SkriblTheme.set('dark')")
            rest(s, 350)
            told_("...in the dark")
            g = s.pg.evaluate(GROUND)
            check(f"{name}: the ring and the sheet in front are the drawer's: followed by day while nobody has picked; none ringed for one the row has not got; the rainbow for a colour of one's own, kept in the dark", told == {"as it opened": [["Dark"], DARK], "by day": [["Paper"], PAPER], "navy, in the drawer": [[], "#1a1a2e"], "a pink of one's own": [["Color"], "#ffd9e8"], "...in the dark": [["Color"], "#ffd9e8"]} and [g["held"], g["lit"], g["saved"]] == ["#ffd9e8", ["custom"], "#ffd9e8"], json.dumps([told, g]))
            s.close()

    @R.part(5)
    def not_the_question():
        got = {q: 'id="paperBtn"' in app.test_client().get("/skribl-pad?" + q, base_url=BASE).get_data(as_text=True) for q in ("compose=1&face=1", "compose=1&paper=1", "compose=1&tune=1", "letters=1", "compose=1")}
        check("a face, a wrapping paper, a tune and a letter have no fan; over a post there is one", got == {"compose=1&face=1": False, "compose=1&paper=1": False, "compose=1&tune=1": False, "letters=1": False, "compose=1": True}, json.dumps(got))
        png = io.BytesIO()
        Image.new("RGB", (64, 48), (200, 120, 60)).save(png, "PNG")
        for name, path in EDITORS:
            s = opened(path)
            s.pg.set_input_files("#photoInput" if "pad" in path else "#imageInput", files=[{"name": "photo.png", "mimeType": "image/png", "buffer": png.getvalue()}])
            s.pg.wait_for_function("() => document.getElementById('photoUploadBtn').classList.contains('loaded')", polling=50)
            on = look(rest(s, 300))
            s.pg.evaluate("() => { const e = document.getElementById('photoRemove'); e.click(); e.click(); }")
            s.pg.wait_for_function("() => !document.getElementById('photoUploadBtn').classList.contains('loaded')", polling=50)
            off = look(rest(s, 300))
            gone = off["fan"] or not off["undo"]
            s.pg.evaluate("() => document.body.classList.add('drawback')")
            back = look(rest(s, 300))
            check(f"{name}: a photo covers its paper, so there is none while one is on; nor in a draw-back, whose paper is somebody else's", not on["fan"] and gone and not back["fan"], json.dumps([[x[i] for i in ("fan", "undo", "redo")] for x in (on, off, back)]))
            s.close()

    @R.part(6)
    def post():
        for name, path in EDITORS:
            s = opened(path)
            none = look(s)
            line(s)
            if "pad" in path:
                press(s, "#recordBtn")
            there = look(rest(s, 500))
            fill = s.pg.evaluate("() => getComputedStyle(document.getElementById('postBtn')).backgroundColor")
            check(f"{name}: with nothing to post there is no Post; with something there is, violet, and what is beside it has not moved", not none["post"] and there["post"] and hexed(fill) == "#6d4cf0" and max(abs(p - q) for p, q in zip(none["more"], there["more"])) <= .5, json.dumps([none["post"], there["post"], fill, none["more"], there["more"]]))
            s.close()
            # How it works' Show me, with nothing drawn yet: what to do first, and no waiting for a button that isn't there.
            s, says = bare(opened(path)), {}
            waits.help_in(s.pg)
            for aid, sel in (("post", "#postBtn"), ("undo", "#undoBtn, #undo")):
                s.pg.evaluate("() => openHelpDrawer()")
                s.pg.wait_for_timeout(500)
                s.pg.evaluate("(id) => { const r = document.createElement('button'); r.setAttribute('data-answer', id); document.getElementById('helpWatch').appendChild(r); r.click(); r.remove(); }", aid)
                s.pg.wait_for_timeout(500)
                s.pg.locator("#askAnswer .ask-show").tap()
                t0 = s.pg.evaluate("() => performance.now()")
                s.pg.wait_for_function("() => !!document.querySelector('.lc-card.lc-step')", polling=20)
                says[aid] = [s.pg.evaluate("() => document.querySelector('.lc-step .lc-line').textContent"), s.pg.evaluate("(t) => Math.round(performance.now() - t)", t0) < 1100]
                s.pg.locator(".lc-step .lc-more").tap()
                s.pg.wait_for_timeout(600)
                s.pg.evaluate("() => closeHelpDrawer()")
                s.pg.wait_for_timeout(400)
            s.close()
            check(f"{name}: How it works shows you Post and Undo on an empty paper by what comes first", says == {"post": ["Draw something first. Then tap Post, at the top.", True], "undo": ["Draw something first. Then tap Undo, in the bar, to take back the last stroke.", True]}, json.dumps(says))
            s = opened(path + "?compose=1")
            a = look(s)
            check(f"{name}, over a post: its button is there from the start", a["post"], json.dumps([a["post"], a["postAt"]]))
            s.close()

R.end(7)
