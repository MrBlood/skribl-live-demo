#!/usr/bin/env python3
"""A long drawing opens in the Pad without a freeze (the posting mock's 2b).

THE PROMISE, in the mock the owner answered "all yes": "Opening a long
drawing in Pad stops freezing too." Before it, opening the two-hour piece
held the page for its paint, and on a desk a second time a moment later: the
canvas grew to the screen and painted the whole drawing again.

WHAT IS ASKED, AND HOW IT IS READ
  * ONE PAINT: paintStrokesStatic is counted on the drawing (its calls with
    the drawing's own points) from the file's pick until well after the ink
    is whole: once, phone and desk, and on the desk the canvas is at the size
    its screen asks for (it grew before the paint, not after it).
  * IN SLICES, the CPU 4x slower, phone and desk: the ink is laid over many
    frames and shown as it goes (partway the canvas holds some of it, not
    all), and no task from the pick to the ink whole, the file's arrival and
    the autosave after it included, runs as long as a third of painting the
    drawing in one call on the same page. Measured against the one call, not
    a number of milliseconds: the box this runs on sets both.
  * THE SAME INK: what the slices leave is, pixel for pixel, what one call
    leaves, see-through ink (the stroke layers) included. The drawing's
    see-through strokes are few enough to be layered (lib/strokelayers.js
    BUDGET), and the row says so: one in five of them, the first draft's
    mix, put the whole paint over the budget, so no slice ever went through
    the layers and two breaks of them stayed green.
  * A LINE DRAWN BEFORE THE LATER FILES HAVE COME is drawn: the press asks
    nothing of a file that may still be on its way. AND HOW IT WORKS, ASKED
    FOR BEFORE ITS OWN SCRIPTS HAVE COME (they come once the page is up, Dec
    23), waits for them and opens as they arrive, on the Pad and on Flip.
  * A PRESS OR A KEY FINISHES IT AT ONCE: a stroke drawn while the drawing
    is still being laid lands on the whole drawing (the canvas is then the
    drawing and the stroke, as one call paints them, as it is for the same
    stroke drawn once the ink is whole), and a key finds the canvas whole
    when its own handlers run.
  * A RELOAD (the autosave brings the long drawing back): laid in slices
    too, painted once, no task from the autosave's read to the ink whole as
    long as a third of the one call, and the same ink.
  * A SHORT DRAWING is the one call it always was, whole when it is opened.
  * THE PAD'S OWN PLAYER (#skribl=, player mode) paints a long drawing in
    whole calls, never in slices, as it did. Two things keep it whole: its
    paint runs while app.js loads, before editor_draft.js and padPaint exist,
    and padPaint itself paints in one call in player mode. Either alone holds
    the row, so its break takes both away.
  * AND IT PAINTS IT ONCE, at its own shape, with nothing of the editor over
    it, on a desk and a phone. Its page is the editor's, and the editor sized
    the canvas as it loaded, before the player marked the page: the canvas
    then grew twice in player mode, the drawing was painted three times, and
    on a desk the editor's fit laid the canvas out at 1 x 1 (a blank page
    under the title); the editor's dock stood over it on both, and Keep
    drawing over the drawing on a phone. Read: the paints on the drawing, the
    bitmap (the drawing's own size times the screen's), the canvas's shape
    and width as shown and what is painted at its middle, and a sweep of the
    screen for anything of the dock or the pill. And THE EDITOR'S FIT NEVER
    LAYS OUT A PLAYER'S CANVAS, asked as a property, since the load no longer
    gives it a size to lay out: with the editor's size put back, a turn of
    the phone leaves the canvas as it was (the fit asks once, where the work
    is, where a turn and a new screen ratio each asked before).
"""
import json
import math
import os
import sys
import tempfile

from assertions import make_check
import browsing

try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence the Pad opens a long drawing without a freeze.")
    raise SystemExit(77)

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
results = []
check = make_check(results, with_detail=True)

PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
W, H = 816, 612
SLICE_FROM = 20000       # editor_draft.js PAD_SLICE_FROM
# The frames after the paint's start at which "partway" is looked at (IN SLICES), the first of them where a press
# and a key land (A PRESS OR A KEY FINISHES IT AT ONCE): early, so the laying is under way on the quickest runner.
PARTWAY = (4, 8, 15)
LONG_N = 60000

# For calibration: PADOPEN_PART=one,slices,early,press,reload,short runs only those parts.
PART = [p for p in (os.environ.get("PADOPEN_PART") or "").split(",") if p]


def part(name):
    return not PART or name in PART


def summarise_and_exit():
    bad = [r for r in results if not r[0]]
    print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
          + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
    sys.exit(1 if bad else 0)


def drawing(n, seed=11):
    """Strokes shaped like a pointer's (each tapering with pressure), from a
    fixed seed, one in 64 of them see-through ink: about 21 in the long
    drawing, under the stroke layers' budget of 24, so they are layered."""
    s = seed

    def rnd():
        nonlocal s
        s = (s * 16807) % 2147483647
        return s / 2147483647
    cols = ["#7c5cff", "#1d1a2b", "#1d1a2b", "#ff7a59"]
    pts, groups, t = [], [], 0.0
    while len(pts) < n:
        m = 15 + int(rnd() * 60)
        x, y = 60 + rnd() * 690, 50 + rnd() * 510
        ang, curv, step = rnd() * 6.283, (rnd() - 0.5) * 0.12, 3 + rnd() * 5
        w, col = [2, 3, 4, 6, 10][int(rnd() * 5)], cols[int(rnd() * 4)]
        if len(groups) % 64 == 5:
            col = "rgba(124, 92, 255, 0.45)"
        k = 0
        for i in range(m):
            if len(pts) >= n:
                break
            f = i / (m - 1)
            q = {"x": round(x, 2), "y": round(y, 2), "color": col,
                 "size": round(w * (0.35 + 0.65 * math.sin(math.pi * f)) + 0.3, 2), "t": round(t)}
            if i == 0:
                q["start"] = True
            pts.append(q)
            k += 1
            ang += curv
            x = min(810, max(5, x + math.cos(ang) * step))
            y = min(606, max(5, y + math.sin(ang) * step))
            t += 1000 / 55
        groups.append(k)
        t += 150 + rnd() * 650
    return pts, groups


def skribl_file(n, title):
    pts, groups = drawing(n)
    body = {"version": 1, "title": title, "strokes": pts, "strokeGroups": groups,
            "background": {"color": "#f6f2ea"}, "canvasSize": {"cssWidth": W, "cssHeight": H}}
    fd, path = tempfile.mkstemp(suffix=".skribl")
    with os.fdopen(fd, "w") as f:
        json.dump(body, f)
    return path, body


# From the page's first moment: long tasks, every frame, when the drawing is
# read from storage (a reload's autosave, inside editor_draft.js; the Pad's own
# player's post), and paintStrokesStatic counted on the drawing, with when its
# ink is whole. The count goes in at that read, so the paint right after it is
# seen, and by hand (window.__poWrap) before a file is picked.
WATCH = """(() => { const po = window.__po = { paints: [], modes: [], whole: null, sliced: null, lt: [], fr: [], read: null };
  try { new PerformanceObserver(l => { for (const e of l.getEntries()) po.lt.push([e.startTime, e.duration]); })
    .observe({ type: 'longtask', buffered: true }); } catch (e) {}
  window.__poWrap = () => { if (window.__ps || typeof window.paintStrokesStatic !== 'function') return;
    const f = window.__ps = window.paintStrokesStatic;
    window.paintStrokesStatic = function (arr, whole) {
      if (!arr || arr.length < %d) return f.apply(this, arguments);
      po.paints.push(performance.now()); po.modes.push(!!whole); po.sliced = !!whole;
      if (!whole) { const r = f.call(this, arr); po.whole = performance.now(); return r; }
      return f.call(this, arr, function () { po.whole = performance.now(); return whole.apply(this, arguments); });
    }; };
  const g = Storage.prototype.getItem;
  Storage.prototype.getItem = function (k) {
    if (k === 'skribl_autosave_v1' || /^skribl_post_/.test(k)) {
      window.__poWrap(); if (po.read == null && window.__ps) po.read = performance.now(); }
    return g.apply(this, arguments); };
  document.addEventListener('pointerdown', () => { if (po.downWhole == null) po.downWhole = po.whole != null; }, true);
  document.addEventListener('keydown', () => { if (po.keyWhole == null) po.keyWhole = po.whole != null; }, true);
  const tick = (now) => { po.fr.push(now); requestAnimationFrame(tick); };
  requestAnimationFrame(tick); })()""" % SLICE_FROM

# The canvas, every pixel folded into one number, and how many are inked.
INK = """() => { const cv = document.getElementById('canvas'), x = cv.getContext('2d');
  const d = x.getImageData(0, 0, cv.width, cv.height).data; let h = 2166136261, ink = 0;
  for (let i = 0; i < d.length; i += 4) { if (d[i + 3]) ink++; h = Math.imul(h ^ d[i] ^ (d[i + 1] << 8) ^ (d[i + 2] << 16) ^ (d[i + 3] << 24), 16777619); }
  return { hash: h >>> 0, ink }; }"""

# The canvas small: how many of its cells hold ink.
SOME = """() => { const cv = document.getElementById('canvas'), s = document.createElement('canvas');
  s.width = 64; s.height = 48; const x = s.getContext('2d'); x.drawImage(cv, 0, 0, 64, 48);
  const d = x.getImageData(0, 0, 64, 48).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 8) n++;
  return { n, whole: window.__po.whole != null }; }"""

# The same drawing painted again at once, by the unwrapped function, on the
# same canvas: the pixels that differ from what was there, and the time it
# took (the one call, its flush included); and whether its see-through ink
# goes through the stroke layers (on, and under their budget), or the
# same-ink rows would not be asking about the layers at all.
AGAIN = """() => { const cv = document.getElementById('canvas'), x = cv.getContext('2d'), f = window.__ps || paintStrokesStatic;
  const sl = window.SkriblStrokeLayers, layered = strokeLayersOn() && !!sl && !sl.overBudget(strokes, parseStrokeAlpha, anyStrokeAlpha)
    && strokes.some(p => p.start && parseStrokeAlpha(p.color) < 1);
  const a = x.getImageData(0, 0, cv.width, cv.height).data;
  const t = performance.now(); clearAndRestore(() => f(strokes)); x.getImageData(0, 0, 1, 1); const ms = performance.now() - t;
  const b = x.getImageData(0, 0, cv.width, cv.height).data; let n = 0, ink = 0;
  for (let i = 0; i < a.length; i += 4) { if (b[i + 3]) ink++;
    if (a[i] !== b[i] || a[i + 1] !== b[i + 1] || a[i + 2] !== b[i + 2] || a[i + 3] !== b[i + 3]) n++; }
  return { differ: n, ink, ms, layered }; }"""


# The player's canvas as it stands: its bitmap, its size as shown, the
# screen's ratio and width, and whether the canvas is what is painted at its
# own middle (a rect is not a paint).
SHOWN = """() => { const cv = document.getElementById('canvas'), r = cv.getBoundingClientRect();
  const at = r.width >= 1 && r.height >= 1 ? document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) : null;
  return { bitmap: [cv.width, cv.height], shown: [r.width, r.height], dpr: window.devicePixelRatio || 1,
           vw: innerWidth, middle: at === cv }; }"""

# Anything of the editor's dock or its Keep drawing pill painted anywhere on
# the screen: the element at every point of a 12px grid, and which of the two
# it is inside.
OVER = """() => { const out = new Set();
  for (let y = 6; y < innerHeight; y += 12) for (let x = 6; x < innerWidth; x += 12) {
    const e = document.elementFromPoint(x, y), ed = e && e.closest('#toolBar, #addTakePill');
    if (ed) out.add('#' + ed.id); }
  return [...out]; }"""

# The editor's size put back (the one the load set before it knew the page
# was a player), and the screen turned: the canvas as it was before the turn.
TURN = """() => { const cv = document.getElementById('canvas');
  const before = [cv.style.width, cv.style.height, cv.width, cv.height];
  authoredW = 707; authoredH = 707;
  window.dispatchEvent(new Event('orientationchange'));
  return { before }; }"""


def waited(pg, cond, timeout):
    """True once cond holds; False, not a crash, so a break shows as the row
    it breaks."""
    try:
        pg.wait_for_function(cond, timeout=timeout, polling=50)
        return True
    except Exception:
        return False


def pad(b, view, rate=1, path="/skribl-pad"):
    c = b.new_context(**view)
    pg = c.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.add_init_script(WATCH)
    browsing.goto(pg, BASE, path)
    pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide && window.SkriblHints.hide()")
    if rate != 1:
        c.new_cdp_session(pg).send("Emulation.setCPUThrottlingRate", {"rate": rate})
    return c, pg, errs


def pick(pg, path):
    """The file opened through the Pad's own input; returns the moment."""
    pg.evaluate("() => { window.__poWrap(); const po = window.__po; po.paints = []; po.modes = []; po.whole = null; po.sliced = null;"
                " po.downWhole = null; po.keyWhole = null; po.t0 = performance.now(); }")
    pg.set_input_files("#draftInput", path)
    return waited(pg, "() => window.__po.paints.length > 0", 60000)


def tasks(po, start, end):
    return [d for t, d in po["lt"] if start <= t <= end]


def frames(po, start, end):
    return len([1 for t in po["fr"] if start <= t <= end])


with sync_playwright() as p:
    b = p.chromium.launch()
    LONG, _ = skribl_file(LONG_N, "Two hours")
    SHORT, _ = skribl_file(2000, "A doodle")
    try:
        if part("one"):
            print("\nONE PAINT, and the canvas at its size")
            for name, view in (("phone", PHONE), ("desk", DESK)):
                c, pg, errs = pad(b, view)
                picked = pick(pg, LONG)
                whole = waited(pg, "() => window.__po.whole != null", 60000 if picked else 1500)
                pg.wait_for_timeout(1500)
                po = pg.evaluate("() => window.__po")
                size = pg.evaluate("() => ({ growth: canvasGrowth, grown: grownTo(_growWant), w: canvas.width, want: _growWant })")
                if name == "desk":
                    check("desk: the long drawing is painted once on opening, the canvas grown to its screen first",
                          whole and len(po["paints"]) == 1 and size["grown"] and size["growth"] > 1,
                          f"{len(po['paints'])} paints; {size}")
                else:
                    check("phone: the long drawing is painted once on opening",
                          whole and len(po["paints"]) == 1 and size["grown"], f"{len(po['paints'])} paints; {size}")
                again = pg.evaluate(AGAIN)
                check(f"{name}: the ink laid in slices is, pixel for pixel, what one call lays (see-through ink and all)",
                      whole and again["ink"] > 10000 and again["layered"] and again["differ"] == 0, str(again))
                check(f"{name}: no page errors while it opens", not errs, "; ".join(errs[:2]))
                c.close()

        if part("slices"):
            print("\nIN SLICES, the CPU 4x slower")
            for name, view in (("phone", PHONE), ("desk", DESK)):
                c, pg, errs = pad(b, view, rate=4)
                picked = pick(pg, LONG)
                # Partway: the canvas holds some of the ink and not all. LOOKED AT A FEW FRAMES IN, AND TWICE MORE:
                # how many frames the laying takes is the runner's (25 on a quick one, 145 on this box at its slowest),
                # so one look at a fixed frame is early on one machine and nearly done on another. Fifteen frames in,
                # the one look this row had, was 93.7% of the cells on main after #1480 (the line is 95) and 95.3%
                # after #1481: red, with the ink shown as it went all the same.
                mids = []
                for at in PARTWAY:
                    waited(pg, "() => window.__po.fr.filter(t => t > window.__po.paints[0]).length >= %d"
                               " || window.__po.whole != null" % at, 120000 if picked else 1500)
                    mids.append(pg.evaluate(SOME))
                    if mids[-1]["whole"]:
                        break
                whole = waited(pg, "() => window.__po.whole != null", 180000 if picked else 1500)
                pg.wait_for_timeout(2500)
                end = pg.evaluate(SOME)
                po = pg.evaluate("() => window.__po")
                again = pg.evaluate(AGAIN)
                first = po["paints"][0] if po["paints"] else 0
                n_fr = frames(po, first, po["whole"] or 0)
                tk = tasks(po, po.get("t0", 0), (po["whole"] or 0) + 2500)
                check(f"{name}: the long drawing's ink is laid over many frames, the page answering between them",
                      whole and po["sliced"] and n_fr >= 10, f"{n_fr} frames between the paint's start and the ink whole")
                check(f"{name}: ...shown as it goes: partway, the canvas holds some of the ink, not all",
                      any(not m["whole"] and 0 < m["n"] < end["n"] * 0.95 for m in mids),
                      f"{[m['n'] for m in mids]} cells at {list(PARTWAY[:len(mids)])} frames in"
                      f"{' (whole at the last look)' if mids[-1]['whole'] else ''}, of {end['n']} inked cells")
                check(f"{name}: ...and no task from the file's pick to the ink whole (its autosave too) runs a third of the one call",
                      whole and max(tk or [0]) <= again["ms"] / 3,
                      f"one call {again['ms']:.0f} ms; the tasks {[round(x) for x in sorted(tk, reverse=True)[:8]]} ({len(tk)} over 50 ms)")
                check(f"{name}: no page errors", not errs, "; ".join(errs[:2]))
                c.close()

        if part("early"):
            # A LINE DRAWN BEFORE THE LAST FILES HAVE COME: on a slow phone the Pad is there to press while its later
            # files are still on their way, each behind the one before it. The press asked the music's file about a
            # line chosen in the song, whose file was not there yet: it threw, and the line was lost (Dec 22; seen once
            # on CI, in verify_composer). Here that file is held back until the line is drawn.
            c = b.new_context(**PHONE)
            pg = c.new_page()
            errs, held = [], []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route("**/editor_music.js*", lambda r: held.append(r))
            pg.goto(BASE + "/skribl-pad", wait_until="commit")
            pg.wait_for_function("() => typeof padArtwork === 'function' && document.getElementById('canvas').width > 300", timeout=20000)
            there = pg.evaluate("() => typeof padLinePress")
            cv = pg.locator("#canvas").bounding_box()
            pg.mouse.move(cv["x"] + 60, cv["y"] + 60)
            pg.mouse.down()
            for i in range(1, 14):
                pg.mouse.move(cv["x"] + 60 + i * 9, cv["y"] + 60 + i * 4)
            pg.mouse.up()
            drawn = pg.evaluate("() => strokes.length")
            for r in held:
                r.continue_()
            pg.wait_for_function("() => typeof padLinePress === 'function'", timeout=20000)
            pg.wait_for_timeout(700)
            kept = pg.evaluate("() => strokes.length")
            check("a line drawn before the Pad's later files have come is drawn, and is there when they have",
                  len(held) == 1 and there == "undefined" and drawn > 5 and kept == drawn and not errs, f"{len(held)} held; {there}; {drawn} points, then {kept}; {errs[:2]}")
            c.close()
            # HOW IT WORKS ASKED FOR BEFORE ITS OWN SCRIPTS HAVE COME (Dec 23: they come once the page is up,
            # _skribl_vendor.html skriblLoadHelp). Held back here, on each editor: the page is there to draw on, the
            # menu's row waits for them rather than opening a drawer nothing is listening in, and it opens as they
            # arrive with Ask's home filled and its search alive.
            for name, path, menu, row, ready, late in (("the Pad", "/skribl-pad", "#menuBtn", "#helpItem", "pad", "lib/helpsearch.js"),
                                                       ("Flip", "/flip", "#moreBtn", "#miInfo", "flip", "lib/helpsearch.js"),
                                                       ("the Pad, its pages the late ones", "/skribl-pad", "#menuBtn", "#helpItem", "pad", "help/pages/how-pad.js"),
                                                       ("Flip, its pages the late ones", "/flip", "#moreBtn", "#miInfo", "flip", "help/pages/how-flip.js")):
                c = b.new_context(**PHONE)
                pg = c.new_page()
                errs, held, shut = [], [], [True]
                pg.on("pageerror", lambda e: errs.append(str(e)))
                # (Held until it is let go, and nothing after: the file is asked for as the page goes idle, again by the press, and again as it is put in
                # the page. Let go once, whichever of them came a moment later was held for good: main red after #1575, one shard of twenty-six.)
                pg.route(f"**/{late}*", lambda r, _q=None, held=held, shut=shut: held.append(r) if shut[0] else r.continue_())
                pg.goto(BASE + path, wait_until="commit")
                pg.wait_for_function(f"() => !!(window.__skriblBoot && window.__skriblBoot.{ready})", timeout=30000)
                pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
                pg.wait_for_function("() => !!window._skriblHelp", timeout=15000)
                pg.evaluate("(m) => document.querySelector(m).click()", menu)
                pg.wait_for_timeout(250)
                pg.evaluate("(r) => document.querySelector(r).click()", row)
                pg.wait_for_timeout(600)
                waits = pg.evaluate("() => ({ hidden: document.getElementById('helpDrawer').hidden, ready: !!window.SkriblHelpReady })")
                shut[0] = False
                for r in list(held):
                    r.continue_()
                try:
                    pg.wait_for_function("() => !document.getElementById('helpDrawer').hidden && document.getElementById('helpDrawer').classList.contains('open')", timeout=15000)
                except Exception:  # noqa: BLE001 -- it never opened: the row says so
                    pass
                pg.wait_for_timeout(500)
                pg.fill("#helpSearch", "loop")
                pg.wait_for_timeout(500)
                opened = pg.evaluate("""() => ({ open: !document.getElementById('helpDrawer').hidden, ready: !!window.SkriblHelpReady,
                  often: document.querySelectorAll('#askOften > *').length,
                  answers: !document.getElementById('helpLook').hidden || !document.getElementById('askBest').hidden })""")
                check(f"{name}: How it works asked for before its own scripts have come: the drawer waits for them, then opens as they"
                      " arrive, Ask's home filled and its search alive, and nothing throws",
                      len(held) >= 1 and waits == {"hidden": True, "ready": False} and opened["open"] and opened["ready"]
                      and opened["often"] >= 3 and opened["answers"] and not errs,
                      f"{len(held)} held; as it was asked for {waits}; once they came {opened}; {errs[:2]}")
                c.close()
            # AND NEVER LAID IN UNDER A HAND THAT IS DRAWING (Dec 26: laid in as the page went idle, a tenth of a second or
            # two of a slow phone, it fell on the first line, which showed later for it). A finger draws from the moment
            # the page can take a line, a stroke every half second for five seconds: its files have come, and are not in
            # the page; still for a moment, they are.
            for name, path, ready, cv_ in (("the Pad", "/skribl-pad", "pad", "#canvas"), ("Flip", "/flip", "flip", "#pad")):
                c = b.new_context(**PHONE)
                pg = c.new_page()
                errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.goto(BASE + path, wait_until="commit")
                pg.wait_for_function(f"() => !!(window.__skriblBoot && window.__skriblBoot.{ready})", timeout=30000)
                pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
                box = pg.locator(cv_).bounding_box()
                for k in range(10):
                    x, y = box["x"] + 40 + (k % 5) * 50, box["y"] + 60 + k * 22
                    pg.mouse.move(x, y)
                    pg.mouse.down()
                    for i in range(1, 7):
                        pg.mouse.move(x + i * 6, y + (i % 3) * 4)
                    pg.mouse.up()
                    pg.wait_for_timeout(430)
                IN = """() => ({ came: ['how-', 'helpsearch.js', 'book.js'].every(n => performance.getEntriesByType('resource').some(e => e.name.split('/').pop().indexOf(n) === 0)),
                    page: !!document.getElementById('helpWatch') })"""
                under = pg.evaluate(IN)
                try:
                    pg.wait_for_function("() => window.SkriblHelpReady === true", timeout=15000)
                except Exception:  # noqa: BLE001 -- it never came: the row says so
                    pass
                still = pg.evaluate(IN)
                check(f"{name}: How it works comes to the phone while somebody draws, and into the page only once the hand is still",
                      under == {"came": True, "page": False} and still == {"came": True, "page": True} and not errs,
                      f"as it was drawn on {under}; still {still}; {errs[:2]}")
                c.close()
                # ...OR AS THE ⋯ OPENS, where How it works is a row: the hand has left the drawing. It is never still here
                # (the pointer moves all along), so nothing but the menu can bring them.
                c = b.new_context(**PHONE)
                pg = c.new_page()
                pg.goto(BASE + path, wait_until="commit")
                pg.wait_for_function(f"() => !!(window.__skriblBoot && window.__skriblBoot.{ready})", timeout=30000)
                pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
                box = pg.locator(cv_).bounding_box()
                def move():
                    global _k
                    _k += 1
                    pg.mouse.move(box["x"] + 30 + (_k * 7) % 200, box["y"] + 40 + (_k * 5) % 90)
                _k = 0
                for _ in range(12):
                    move(); pg.wait_for_timeout(80)
                was = pg.evaluate("() => window.SkriblHelpReady === true")
                pg.locator("#menuBtn, #moreBtn").first.click()
                for _ in range(110):
                    move(); pg.wait_for_timeout(80)
                    if pg.evaluate("() => window.SkriblHelpReady === true"):
                        break
                check(f"{name}: ...or as its ⋯ opens, the hand never still, so its row has them when it is pressed",
                      was is False and pg.evaluate(IN)["page"] and not pg.evaluate("() => { const m = document.getElementById('menuSheet') || document.getElementById('moreMenu'); return m.hidden; }"),
                      f"before the menu {was}; after it {pg.evaluate(IN)}")
                c.close()

        if part("press"):
            print("\nA PRESS OR A KEY FINISHES IT AT ONCE")
            # The control: the same stroke drawn once the ink is whole.
            def stroke(pg):
                box = pg.locator("#canvas").bounding_box()
                x0, y0 = box["x"] + box["width"] * 0.3, box["y"] + box["height"] * 0.4
                pg.mouse.move(x0, y0)
                pg.mouse.down()
                for i in range(24):
                    pg.mouse.move(x0 + i * 9, y0 + math.sin(i / 3) * 18)
                pg.mouse.up()
                pg.wait_for_timeout(600)
            c, pg, errs = pad(b, DESK, rate=4)
            picked = pick(pg, LONG)
            waited(pg, "() => window.__po.whole != null", 180000 if picked else 1500)
            pg.wait_for_timeout(500)
            stroke(pg)
            control = pg.evaluate(AGAIN)
            c.close()
            c, pg, errs = pad(b, DESK, rate=4)
            picked = pick(pg, LONG)
            waited(pg, "() => window.__po.fr.filter(t => t > window.__po.paints[0]).length >= %d"
                       " || window.__po.whole != null" % PARTWAY[0], 120000 if picked else 1500)
            before = pg.evaluate("() => window.__po.whole != null")
            stroke(pg)
            po = pg.evaluate("() => window.__po")
            mid = pg.evaluate(AGAIN)
            check("a stroke drawn while the drawing is still being laid: when the press reaches the page, the ink is whole",
                  picked and not before and po["downWhole"] is True, f"whole before the press {before}; at the press {po['downWhole']}")
            check("...and the stroke lands on the whole drawing: the canvas is the drawing and the stroke, as one call paints them",
                  picked and not before and mid["differ"] <= control["differ"],
                  f"{mid['differ']} pixels differ from one call (the same stroke once the ink was whole: {control['differ']})")
            check("no page errors through the stroke", not errs, "; ".join(errs[:2]))
            c.close()
            c, pg, errs = pad(b, DESK, rate=4)
            picked = pick(pg, LONG)
            waited(pg, "() => window.__po.fr.filter(t => t > window.__po.paints[0]).length >= %d"
                       " || window.__po.whole != null" % PARTWAY[0], 120000 if picked else 1500)
            before = pg.evaluate("() => window.__po.whole != null")
            pg.keyboard.press("Shift")
            pg.wait_for_timeout(300)
            po = pg.evaluate("() => window.__po")
            check("a key pressed while it is being laid finds the canvas whole when its own handlers run",
                  picked and not before and po["keyWhole"] is True, f"whole before the key {before}; at the key {po['keyWhole']}")
            c.close()

        if part("reload"):
            print("\nA RELOAD brings the long drawing back")
            c, pg, errs = pad(b, DESK)
            picked = pick(pg, LONG)
            waited(pg, "() => window.__po.whole != null", 60000 if picked else 1500)
            saved = waited(pg, "() => (localStorage.getItem('skribl_autosave_v1') || '').length > 100000", 20000)
            c.new_cdp_session(pg).send("Emulation.setCPUThrottlingRate", {"rate": 4})
            pg.reload(wait_until="load")
            whole = waited(pg, "() => window.__po.read != null && window.__po.whole != null", 180000 if saved else 1500)
            pg.wait_for_timeout(2500)
            po = pg.evaluate("() => window.__po")
            again = pg.evaluate(AGAIN)
            n_fr = frames(po, po["paints"][0] if po["paints"] else 0, po["whole"] or 0)
            tk = tasks(po, po["read"] or 0, (po["whole"] or 0) + 2500)
            check("the drawing came back from the autosave (the case is real)", saved and whole and again["ink"] > 10000,
                  f"saved {saved}, read at {po['read']}, ink {again['ink']}")
            check("...laid in slices over many frames, and painted once",
                  whole and po["sliced"] and n_fr >= 10 and len(po["paints"]) == 1, f"{n_fr} frames; {len(po['paints'])} paints")
            check("...no task from the autosave's read to the ink whole runs a third of the one call",
                  whole and max(tk or [0]) <= again["ms"] / 3,
                  f"one call {again['ms']:.0f} ms; the tasks {[round(x) for x in sorted(tk, reverse=True)[:8]]}")
            check("...and its ink is what one call lays (see-through ink and all)",
                  whole and again["layered"] and again["differ"] == 0, str(again))
            check("no page errors through the reload", not errs, "; ".join(errs[:2]))
            c.close()

        if part("short"):
            print("\nA SHORT DRAWING, AND THE PAD'S OWN PLAYER")
            c, pg, errs = pad(b, DESK)
            pg.evaluate("() => { window.__poWrap(); const f = window.__ps; window.__calls = [];"
                        " window.paintStrokesStatic = function (arr, whole) { window.__calls.push([arr ? arr.length : 0, !!whole]); return f.apply(this, arguments); }; }")
            pg.set_input_files("#draftInput", SHORT)
            waited(pg, "() => window.__calls.some(c => c[0] === 2000)", 20000)
            pg.wait_for_timeout(800)
            calls = [x for x in pg.evaluate("() => window.__calls") if x[0] == 2000]
            check("a short drawing is the one call it always was: whole when it is opened",
                  calls == [[2000, False]], str(calls))
            c.close()
            pts, groups = drawing(25000)
            post = {"title": "Two hours", "skribl": {"version": 1, "strokes": pts, "strokeGroups": groups,
                    "background": {"color": "#f6f2ea"}, "canvasSize": {"cssWidth": W, "cssHeight": H}}}
            for name, view in (("desk", DESK), ("phone", PHONE)):
                c, pg, errs = pad(b, view)
                pg.evaluate("(post) => localStorage.setItem('skribl_post_padopen', JSON.stringify(post))", post)
                pg.goto("about:blank")   # a new page, not a hash change on this one
                pg.goto(BASE + "/skribl-pad#skribl=padopen", wait_until="load")
                played = waited(pg, "() => document.body.classList.contains('player-mode') && window.__po.paints.length > 0", 20000)
                # Long enough for the growths the canvas had (a timer, then
                # 150 ms after it, each a paint of its own).
                pg.wait_for_timeout(1500)
                po = pg.evaluate("() => window.__po")
                if name == "desk":
                    check("the Pad's own player (#skribl=) paints a long drawing whole, never in slices, as it did",
                          played and po["modes"] and not any(po["modes"]),
                          f"played {played}; {len(po['paints'])} paints, sliced {po['modes']}")
                check(f"{name}: the Pad's own player paints a long drawing once as it opens",
                      played and len(po["paints"]) == 1, f"played {played}; {len(po['paints'])} paints")
                sh = pg.evaluate(SHOWN)
                own = [round(W * sh["dpr"]), round(H * sh["dpr"])]
                check(f"{name}: ...and shows it at its own shape, its bitmap the drawing's size times the screen's",
                      sh["bitmap"] == own and sh["shown"][1] > 0 and abs(sh["shown"][0] / sh["shown"][1] - W / H) < 0.01
                      and sh["shown"][0] >= 0.5 * min(sh["vw"], W) and sh["middle"],
                      f"bitmap {sh['bitmap']} (its own {own}); shown {sh['shown']} on a {sh['vw']}px window; "
                      f"the canvas painted at its middle {sh['middle']}")
                over = pg.evaluate(OVER)
                check(f"{name}: ...with nothing of the editor over it: no dock, no Keep drawing",
                      over == [], f"painted: {over}")
                # THE PROPERTY: the editor's size put back, as the load set it
                # before it knew the page was a player, and the screen turned.
                turn = pg.evaluate(TURN)
                pg.wait_for_timeout(600)   # a growth's timer, had the fit asked for one
                turn.update(pg.evaluate("() => { const cv = document.getElementById('canvas');"
                                        " const a = [cv.style.width, cv.style.height, cv.width, cv.height];"
                                        " authoredW = 0; authoredH = 0; return { after: a, paints: window.__po.paints.length }; }"))
                check(f"{name}: ...and a turn of the screen never lays it out as the editor's canvas, its size put back or not",
                      turn["after"] == turn["before"] and turn["paints"] == len(po["paints"]),
                      f"before {turn['before']}, after {turn['after']}; paints {len(po['paints'])} -> {turn['paints']}")
                check(f"{name}: no page errors in the Pad's own player", not errs, "; ".join(errs[:2]))
                c.close()
        if part("take"):
            # A FILE OPENED OVER A TAKE STILL RECORDING (FUTURE 6z). Opening
            # reset the drawing but not the take, so the file came up neither
            # locked nor offered Keep drawing, the take's readout ticking on
            # over it. The take ends first now, as Done ends it, and the file
            # comes up as every opened drawing does. Asked of what is painted:
            # the element at the pill's middle is the pill.
            print("\nA FILE OPENED OVER A TAKE STILL RECORDING")
            c, pg, errs = pad(b, PHONE)
            cv = pg.locator("#canvas").bounding_box()
            x0, y0 = cv["x"] + cv["width"] * 0.3, cv["y"] + cv["height"] * 0.4
            pg.mouse.move(x0, y0)
            pg.mouse.down()
            for i in range(1, 12):
                pg.mouse.move(x0 + i * 8, y0 + i * 3)
            pg.mouse.up()
            taking = pg.evaluate("() => recording && !document.getElementById('recIndicator').hidden")
            pg.set_input_files("#draftInput", SHORT)
            opened = waited(pg, "() => strokes.length === 2000", 20000)
            pg.wait_for_timeout(400)
            st = pg.evaluate("""() => { const p = document.getElementById('addTakePill'), r = p.getBoundingClientRect();
              const at = r.width ? document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) : null;
              return { recording, locked: canvasWrap.classList.contains('locked'), pill: !p.hidden,
                       painted: !!at && p.contains(at), readout: !document.getElementById('recIndicator').hidden,
                       bodyRec: document.body.classList.contains('recording') }; }""")
            check("precondition: a stroke on the blank Pad started a take", taking, str(taking))
            check("a file opened over a take still recording comes up a finished take: the take ended, its readout gone",
                  opened and not st["recording"] and not st["readout"] and not st["bodyRec"], str(st))
            check("...locked, with its Keep drawing pill painted on the canvas",
                  st["locked"] and st["pill"] and st["painted"], str(st))
            if st["pill"]:   # a break shows as the row it breaks, not a 30 s wait
                pg.click("#addTakePill")
            go = pg.evaluate("() => ({ recording, strokes: strokes.length })")
            check("...and Keep drawing carries the opened drawing on (a take over its 2,000 points)",
                  go["recording"] and go["strokes"] == 2000, str(go))
            check("no page errors through it", not errs, "; ".join(errs[:2]))
            c.close()
            # A FILE THE PAD REFUSES LEAVES THE TAKE BE: only a document the
            # load takes ends the take first.
            c, pg, errs = pad(b, PHONE)
            cv = pg.locator("#canvas").bounding_box()
            pg.mouse.move(cv["x"] + 60, cv["y"] + 60)
            pg.mouse.down()
            for i in range(1, 10):
                pg.mouse.move(cv["x"] + 60 + i * 9, cv["y"] + 60 + i * 4)
            pg.mouse.up()
            fd, junk = tempfile.mkstemp(suffix=".skribl")
            with os.fdopen(fd, "w") as f:
                json.dump({"title": "not a drawing"}, f)
            try:
                pg.set_input_files("#draftInput", junk)
                pg.wait_for_timeout(600)
                kept = pg.evaluate("() => ({ recording, strokes: strokes.length, readout: !document.getElementById('recIndicator').hidden })")
            finally:
                os.unlink(junk)
            check("a file the Pad refuses leaves a take still recording as it was",
                  kept["recording"] and kept["readout"] and kept["strokes"] > 0, str(kept))
            c.close()
    finally:
        for f in (LONG, SHORT):
            try:
                os.unlink(f)
            except OSError:
                pass
    b.close()

summarise_and_exit()
