"""Reveal, Flip's tool that rubs the page before back onto this page.

THE OWNER'S IDEA, Dec 5: "How about a tool on flip like an eraser that allows
you to erase the canvas and reveal the onion skin to reveal the onion layer?"
Of two ways, "A is it": exactly what lies under the brush on the page before
comes onto this page as real lines (lib/reveal.js has the rule). Filmed, and
"My answers are all yes" to the seven that went with it (DECISIONS.md, the
Dec 5 evening handoff):

  1. its own tool in Flip's tray, after Shape;
  2. the eraser's width (2x, 3x or 5x the pen), set where the eraser's is;
  3. one rub is one Undo, and rubbing the same place twice never doubles a line;
  4. everything on the page before comes over as it looks, and what that
     page's own eraser took stays gone;
  5. while it is held the page before shows faintly, even with the onion off;
  6. on page 1 it does nothing, and a quiet note says so the first time;
  7. its icon, as filmed.

Each is tried here through the page's own pointer (a mouse on a desk, a finger
on a phone), and read off the page's data and its pixels. Every row was shown
red on a broken copy before it was trusted (the PR that added this suite says
which).
"""
import math
import os
import sys

from assertions import make_check
import browsing

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")

try:
    from playwright.sync_api import sync_playwright
except ImportError:                                    # pragma: no cover
    print("SKIP: playwright is not installed")
    sys.exit(0)

results = []
check = make_check(results)


def fresh(br, **ctx):
    page = br.new_page(**ctx)
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    browsing.goto(page, BASE, "/flip")
    page.wait_for_timeout(900)
    page.evaluate("() => { window.SkriblHints && window.SkriblHints.hide(); }")
    return page, errs


def mapper(page):
    b = page.locator("#pad").bounding_box()
    CW, CH = page.evaluate("() => [CW, CH]")
    k = b["width"] / CW
    return (lambda x, y: (b["x"] + x * k, b["y"] + y * k)), CW, CH


def mouse_path(page, to, pts, steps=10):
    page.mouse.move(*to(*pts[0]))
    page.mouse.down()
    for a, c in zip(pts, pts[1:]):
        for i in range(1, steps + 1):
            f = i / steps
            page.mouse.move(*to(a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f))
    page.mouse.up()
    page.wait_for_timeout(120)


def pixel(page, x, y):
    return page.evaluate("""([x, y]) => { const c = document.getElementById('pad');
        const d = c.getContext('2d').getImageData(Math.round(x * c.width / CW), Math.round(y * c.height / CH), 1, 1).data;
        return [d[0], d[1], d[2]]; }""", [x, y])


def far(a, b, by=24):
    return sum(abs(p - q) for p, q in zip(a, b)) > by


PAGE2 = "() => ({ n: frames[1].strokes.length, g: frames[1].strokeGroups.slice(), pts: frames[1].strokes.map(p => ({ x: p.x, y: p.y, t: p.t, start: !!p.start, erase: !!p.erase, color: p.color })) })"


def two_pages(page, to, CW, CH, lines):
    """Page 1 drawn with the pen, by the mouse; a blank page 2 after it, the onion skin off."""
    page.evaluate("() => { shelfSetTool('pen'); color = '#7c5cff'; size = 7; }")
    for ln in lines:
        mouse_path(page, to, ln, steps=60)
    page.evaluate("() => document.getElementById('addblank').click()")
    page.wait_for_timeout(400)
    page.evaluate("() => { if (onion) document.getElementById('onion').click(); }")
    page.wait_for_timeout(150)


def run():
    with sync_playwright() as p:
        br = p.chromium.launch()
        try:
            desk(br)
            phone(br)
        finally:
            br.close()


def desk(br):
    page, errs = fresh(br, viewport={"width": 1280, "height": 900})
    to, CW, CH = mapper(page)
    Y = CH * 0.5

    print("REVEAL — the tool, where it lives, and its icon")
    check("lib/reveal.js is loaded on Flip", page.evaluate("() => !!window.SkriblReveal"),
          "the template does not load it")
    roster = page.evaluate("() => window.SkriblFlipTools.list()")
    check("Reveal is a tool of its own in Flip's tray, right after Shape",
          "reveal" in roster and roster.index("reveal") == roster.index("shape") + 1, str(roster))
    page.click("#toolMoreBtn")
    page.wait_for_timeout(300)
    cells = page.evaluate("() => [...document.querySelectorAll('#toolTray .tool-tray-btn')].map(b => b.dataset.tool)")
    check("...the tray's fourth cell, its icon the filmed one (the eraser over a dotted line and a solid one)",
          cells[3:4] == ["reveal"] and page.evaluate("""() => {
              const s = document.querySelector('.tool-tray-btn[data-tool="reveal"] svg');
              return !!s && s.querySelectorAll('path').length === 4
                && [...s.querySelectorAll('path')].some(q => q.getAttribute('d') === 'M2.5 21.5h1M6 21.5h1'); }"""),
          str(cells))
    if page.locator('.tool-tray-btn[data-tool="reveal"]').count():
        page.click('.tool-tray-btn[data-tool="reveal"]')
    else:
        page.evaluate("() => shelfSetTool('reveal')")   # what follows still runs, and says what it finds
    page.wait_for_timeout(300)
    check("picking it from the tray holds it", page.evaluate("() => flipTool") == "reveal",
          page.evaluate("() => flipTool"))

    print("\nPAGE 1 — there is no page before")
    n0 = page.evaluate("() => frames[0].strokes.length")
    mouse_path(page, to, [(CW * 0.2, Y), (CW * 0.8, Y)])
    chip1 = page.evaluate("() => { const c = document.getElementById('flipChip'); return c ? c.textContent : ''; }")
    check("on page 1 a rub does nothing", page.evaluate("() => frames[0].strokes.length") == n0
          and page.evaluate("() => actionLog.length") == 0,
          page.evaluate("() => [frames[0].strokes.length, actionLog.length]"))
    check("...and a quiet note says so, the first time", "Page 1 has none" in chip1, repr(chip1))
    page.evaluate("() => { const c = document.getElementById('flipChip'); if (c) c.textContent = ''; }")
    mouse_path(page, to, [(CW * 0.2, Y), (CW * 0.8, Y)])
    chip2 = page.evaluate("() => { const c = document.getElementById('flipChip'); return c ? c.textContent : ''; }")
    check("...and only the first time", "Page 1 has none" not in chip2, repr(chip2))

    # Page 1: a level line, a vertical line, and the eraser through the level
    # line's right part (what the page before's own eraser took).
    two_pages(page, to, CW, CH, [[(CW * 0.15, Y), (CW * 0.85, Y)], [(CW * 0.5, CH * 0.2), (CW * 0.5, CH * 0.8)]])
    page.evaluate("() => { go(0); shelfSetTool('eraser'); }")
    page.wait_for_timeout(150)
    mouse_path(page, to, [(CW * 0.7, Y - 40), (CW * 0.7, Y + 40)])
    page.evaluate("() => { go(1); shelfSetTool('pen'); }")
    page.wait_for_timeout(200)
    on_line, blank = (CW * 0.3, Y), (CW * 0.3, Y - 60)

    print("\nTHE PAGE BEFORE, FAINTLY, WHILE REVEAL IS HELD")
    ground = pixel(page, *blank)
    check("with the pen held and the onion skin off, the page before does not show",
          not far(pixel(page, *on_line), ground), f"{pixel(page, *on_line)} against the page's {ground}")
    page.evaluate("() => shelfSetTool('reveal')")
    page.wait_for_timeout(150)
    ghost = pixel(page, *on_line)
    check("with Reveal held, it shows, faintly, with the onion skin still off",
          far(ghost, ground) and page.evaluate("() => onion") is False,
          f"{ghost} on the line against the page's {ground}")
    page.evaluate("() => shelfSetTool('pen')")
    page.wait_for_timeout(150)
    check("...and goes again when Reveal is put down", not far(pixel(page, *on_line), ground),
          str(pixel(page, *on_line)))
    page.evaluate("() => shelfSetTool('reveal')")

    print("\nA RUB OVER NOTHING")
    mouse_path(page, to, [(CW * 0.2, CH * 0.12), (CW * 0.35, CH * 0.12)])
    miss = page.evaluate("() => { const c = document.getElementById('flipChip'); return c ? c.textContent : ''; }")
    check("a rub where the page before has nothing brings nothing, and says where to rub",
          page.evaluate("() => [frames[1].strokes.length, frames[1].strokeGroups.length]") == [0, 0]
          and "Rub over the faint lines" in miss, repr(miss))

    print("\nA RUB BRINGS OVER EXACTLY WHAT LIES UNDER IT")
    r = page.evaluate("() => _eraserSize(size, true) / 2")
    # A mouse lands on whole screen pixels, each this many canvas units, and a
    # line's sample may sit one step (lib/reveal.js STEP) past the edge it straddles.
    px1 = page.evaluate("() => CW / padBox().width") + 0.8
    x0, x1 = CW * 0.25, CW * 0.40
    mouse_path(page, to, [(x0, Y), (x1, Y)])
    s = page.evaluate(PAGE2)
    xs = [q["x"] for q in s["pts"]]
    check("a rub along the page before's line brings it over", s["n"] >= 2 and len(s["g"]) == 1, str(s["g"]))
    y0 = s["pts"][0]["y"] if s["pts"] else None
    check("...as ordinary pen points lying on that line", bool(s["pts"]) and all(abs(q["y"] - y0) < 0.01 for q in s["pts"])
          and all(not q["erase"] for q in s["pts"]) and abs(y0 - Y) < 4,
          str([(round(q["x"], 1), round(q["y"], 2)) for q in s["pts"]][:6]))
    check("...only within the brush's reach of where the finger went (the eraser's width)",
          s["n"] and min(xs) >= x0 - r - px1 and max(xs) <= x1 + r + px1 and min(xs) <= x0 - r * 0.6 and max(xs) >= x1 + r * 0.6,
          f"copies {min(xs) if xs else float('nan'):.1f}..{max(xs) if xs else float('nan'):.1f}, rub {x0:.1f}..{x1:.1f}, reach {r:.1f}")
    check("...and the line crossing elsewhere does not come", all(abs(q["x"] - CW * 0.5) > 1 for q in s["pts"]),
          "a point of the vertical line came over")
    check("its colour is the page before's", bool(s["pts"]) and all(q["color"] == "#7c5cff" for q in s["pts"]),
          str({q["color"] for q in s["pts"]}))

    # A SLANTED RUB: only what lies under its path, not everything in the box
    # round it (a level rub cannot tell the two apart). Where it crosses the
    # page before's level line, the brush covers r / sin(angle) either side.
    # At 45 degrees the two differ most: the path covers r * 1.41 either side
    # of the crossing, a box round each move up to r * 2.
    d = CH * 0.1
    ax, ay, bx, by = CW * 0.6 - d, Y - d, CW * 0.6 + d, Y + d
    mouse_path(page, to, [(ax, ay), (bx, by)])
    sl = [q["x"] for q in page.evaluate(PAGE2)["pts"][s["n"]:]]
    ang = math.atan2(by - ay, bx - ax)
    half = r / abs(math.sin(ang))
    span = (max(sl) - min(sl)) if sl else 0
    check("a slanted rub brings only what lies under its path, not the whole box round it",
          sl and abs(span - 2 * half) < 2 * px1 + 2,
          f"{span:.1f} units came over where the path covers {2 * half:.1f} (a box round each move: up to {4 * r:.1f})")
    page.evaluate("() => { undoStroke(); }")
    page.wait_for_timeout(120)

    print("\nONE RUB, ONE UNDO; NEVER TWICE")
    n1 = s["n"]
    log1 = page.evaluate("() => actionLog.length")
    # The note on where to rub is said once a visit, and was said above: let it
    # be said again, to hear whether a rub over lines already here says it.
    page.evaluate("() => { delete _revealNoted.miss; const c = document.getElementById('flipChip'); if (c) c.textContent = ''; }")
    mouse_path(page, to, [(x0, Y), (x1, Y)])
    again = page.evaluate("() => { const c = document.getElementById('flipChip'); return c ? c.textContent : ''; }")
    check("rubbing the same place again brings nothing twice",
          page.evaluate("() => frames[1].strokes.length") == n1 and page.evaluate("() => actionLog.length") == log1,
          page.evaluate("() => [frames[1].strokes.length, actionLog.length]"))
    check("...and does not say to rub over the faint lines: it did, and they are here already",
          "Rub over the faint lines" not in again, repr(again))
    mouse_path(page, to, [(x0 - 30, Y + 2), (x1 + 30, Y - 2), (x0, Y)])
    s2 = page.evaluate(PAGE2)
    xs2 = sorted(round(q["x"], 2) for q in s2["pts"])
    check("a wider rub over it brings only the new parts, so nothing lies on the line twice",
          s2["n"] > n1 and len(xs2) == len(set(xs2)) and len(s2["g"]) == 3,
          f"{s2['n']} points in groups {s2['g']}")
    page.evaluate("() => undoStroke()")
    page.wait_for_timeout(150)
    check("one Undo takes back the whole of the last rub, every line it brought",
          page.evaluate("() => [frames[1].strokes.length, frames[1].strokeGroups.length]") == [n1, 1],
          str(page.evaluate("() => [frames[1].strokes.length, frames[1].strokeGroups.length]")))
    page.evaluate("() => redoStroke()")
    page.wait_for_timeout(150)
    check("...and Redo puts it back", page.evaluate("() => frames[1].strokes.length") == s2["n"],
          str(page.evaluate("() => frames[1].strokes.length")))
    page.evaluate("() => { undoStroke(); undoStroke(); }")
    page.wait_for_timeout(150)
    check("Undo again: the page is as it was before Reveal", page.evaluate("() => frames[1].strokes.length") == 0,
          str(page.evaluate("() => frames[1].strokes.length")))
    mouse_path(page, to, [(x0, Y), (x1, Y)])
    check("...and a rub after the Undo brings the line again, once",
          page.evaluate("() => frames[1].strokes.length") == n1, str(page.evaluate("() => frames[1].strokes.length")))

    print("\nWHAT THE PAGE BEFORE'S ERASER TOOK STAYS GONE")
    page.evaluate("() => undoStroke()")
    # Right to left, against the line's own direction: the copies must still play
    # in the order the hand uncovered them.
    mouse_path(page, to, [(CW * 0.8, Y), (CW * 0.6, Y)])
    s3 = page.evaluate(PAGE2)
    er = page.evaluate("() => _eraserSize(size, true) / 2")
    gone = [q for q in s3["pts"] if abs(q["x"] - CW * 0.7) < er - 1.5]
    check("a rub across the erased stretch brings the line on either side of it, not the stretch",
          s3["n"] and not gone and any(q["x"] < CW * 0.7 - er for q in s3["pts"])
          and any(q["x"] > CW * 0.7 + er for q in s3["pts"]) and len(s3["g"]) == 2,
          f"groups {s3['g']}; inside the erased stretch: {[round(q['x'], 1) for q in gone][:4]}")

    print("\nTHE SAVED FORMAT: NOTHING NEW")
    check("every point is counted by a group, and each copied line starts once",
          sum(s3["g"]) == s3["n"] and sum(1 for q in s3["pts"] if q["start"]) == len(s3["g"]),
          f"{sum(s3['g'])} counted, {s3['n']} points, {sum(1 for q in s3['pts'] if q['start'])} starts")
    ts = [q["t"] for q in s3["pts"]]
    cuts = [0]
    for n_ in s3["g"]:
        cuts.append(cuts[-1] + n_)
    back = [i for a_, b_ in zip(cuts, cuts[1:]) for i in range(a_ + 1, b_) if ts[i] < ts[i - 1]]
    check("time never goes back along a copied line, so a Draw-on page plays it as the rub uncovered it",
          s3["n"] and not back, f"back at points {back[:4]} of {s3['n']}: {[round(t) for t in ts][:8]}")
    keys = page.evaluate("() => [...new Set(frames[1].strokes.flatMap(p => Object.keys(p)))].sort()")
    check("the copies carry only a pen point's fields", set(keys) <= {"x", "y", "color", "size", "t", "erase", "start"},
          str(keys))

    print("\nTHE ERASER'S WIDTH")
    page.evaluate("() => { undoStroke(); const b = document.querySelector('#eraserSeg [data-eraser=\"2\"]'); if (b) b.click(); }")
    page.wait_for_timeout(150)
    r2 = page.evaluate("() => _eraserSize(size, true) / 2")
    mouse_path(page, to, [(CW * 0.3, Y), (CW * 0.3 + 1, Y)])
    w2 = page.evaluate("() => { const x = frames[1].strokes.map(p => p.x); return x.length ? Math.max(...x) - Math.min(...x) : 0; }")
    page.evaluate("() => { undoStroke(); document.querySelector('#eraserSeg [data-eraser=\"5\"]').click(); }")
    page.wait_for_timeout(150)
    r5 = page.evaluate("() => _eraserSize(size, true) / 2")
    mouse_path(page, to, [(CW * 0.3, Y), (CW * 0.3 + 1, Y)])
    w5 = page.evaluate("() => { const x = frames[1].strokes.map(p => p.x); return x.length ? Math.max(...x) - Math.min(...x) : 0; }")
    check("Reveal is as wide as the eraser: the eraser's 5x brings a wider stretch than its 2x",
          abs(w2 - (2 * r2 + 1)) < 2.5 and abs(w5 - (2 * r5 + 1)) < 2.5 and w5 > w2 * 2,
          f"2x: {w2:.1f} for reach {r2:.1f}; 5x: {w5:.1f} for reach {r5:.1f}")
    page.evaluate("() => { undoStroke(); document.querySelector('#eraserSeg [data-eraser=\"3\"]').click(); }")

    print("\nWITH MIRROR ON")
    page.evaluate("() => { SkriblMirror.setMode('vertical'); }")
    mouse_path(page, to, [(CW * 0.2, Y), (CW * 0.3, Y)])
    xm = page.evaluate("() => frames[1].strokes.map(p => p.x)")
    check("with Mirror on, the rub's reflection reveals the page before where it passes too",
          any(x < CW / 2 for x in xm) and any(x > CW / 2 for x in xm) and len(page.evaluate(PAGE2)["g"]) == 2,
          f"{len(xm)} points, {sum(1 for x in xm if x > CW / 2)} on the right half")
    page.evaluate("() => { SkriblMirror.setMode('off'); undoStroke(); }")

    print("\nA FULL PAGE")
    # This page nearly at the stamps' room (STAMP_POINT_CAP): a long line of
    # its own, in one group, far from the page before's lines.
    page.evaluate("""() => { const f = frames[1], cap = STAMP_POINT_CAP, n = cap - 2 - f.strokes.length;
        for (let i = 0; i < n; i++) f.strokes.push({ x: 5 + (i % 400) * 0.01, y: 5 + Math.floor(i / 400) * 0.01,
          color: '#222222', size: 2, t: i, erase: false, start: i === 0 });
        f.strokeGroups.push(n); render(); }""")
    mouse_path(page, to, [(x0, Y), (x1, Y)])
    full = page.evaluate("() => { const c = document.getElementById('flipChip'); return c ? c.textContent : ''; }")
    check("a rub on a page nearly full brings only what fits, and says so",
          page.evaluate("() => frames[1].strokes.length") <= page.evaluate("() => STAMP_POINT_CAP")
          and "This page is full" in full,
          f"{page.evaluate('() => frames[1].strokes.length')} points against "
          f"{page.evaluate('() => STAMP_POINT_CAP')}; {full!r}")
    page.evaluate("() => { const f = frames[1]; f.strokes.length = 0; f.strokeGroups.length = 0; actionLog.length = 0; redoStack.length = 0; render(); }")

    print("\nAN EMPTY PAGE BEFORE")
    page.evaluate("() => { go(1); document.getElementById('addblank').click(); }")
    page.wait_for_timeout(300)
    page.evaluate("() => { document.getElementById('addblank').click(); }")
    page.wait_for_timeout(300)
    mouse_path(page, to, [(x0, Y), (x1, Y)])
    empty = page.evaluate("() => { const c = document.getElementById('flipChip'); return c ? c.textContent : ''; }")
    check("on a page whose page before is empty, a rub does nothing and says why",
          page.evaluate("() => [idx, frames[idx].strokes.length]") == [3, 0] and "page before is empty" in empty,
          f"{page.evaluate('() => [idx, frames[idx].strokes.length]')} {empty!r}")

    print("\nWHERE TWO LINES CROSS, THE LATER STAYS ON TOP")
    # The page before (page 3): a violet level line, then an orange upright one
    # across it. A rub down the upright reaches it first and the level line only
    # at the crossing: the copies must still stack as page 3 has them.
    page.evaluate("""([CW, CH]) => { const f = frames[2];
        const line = (x0, y0, x1, y1, color, t0) => { const n = 60, pts = [];
            for (let i = 0; i <= n; i++) pts.push({ x: x0 + (x1 - x0) * i / n, y: y0 + (y1 - y0) * i / n,
                color: color, size: 8, t: t0 + i * 16, erase: false, start: i === 0 });
            f.strokes.push(...pts); f.strokeGroups.push(pts.length); };
        line(CW * 0.3, CH * 0.3, CW * 0.7, CH * 0.3, '#7c5cff', 0);
        line(CW * 0.5, CH * 0.12, CW * 0.5, CH * 0.48, '#ff7a1a', 2000);
        go(2); }""", [CW, CH])
    page.wait_for_timeout(200)
    cross = (CW * 0.5, CH * 0.3)
    before_px = pixel(page, *cross)
    page.evaluate("() => go(3)")
    page.wait_for_timeout(200)
    mouse_path(page, to, [(CW * 0.5, CH * 0.14), (CW * 0.5, CH * 0.46)])
    sx = page.evaluate("() => frames[3].strokes.filter(p => p.start).map(p => p.color)")
    after_px = pixel(page, *cross)
    check("where two of the page before's lines cross, the copies stack as they did there: the later on top",
          sx == ["#7c5cff", "#ff7a1a"] and not far(after_px, before_px, 30) and far(after_px, (124, 92, 255), 60),
          f"copies in the order {sx}; at the crossing {after_px}, on the page before {before_px}")
    page.evaluate("() => undoStroke()")
    page.wait_for_timeout(120)
    # Right to left along the level line, which was drawn left to right, and
    # slowly: its copy waits whole for the rub to cross it, with no dot at its
    # far end the moment the rub reaches its near one.
    page.mouse.move(*to(CW * 0.68, CH * 0.3))
    page.mouse.down()
    for i in range(1, 21):
        page.mouse.move(*to(CW * 0.68 - CW * 0.36 * i / 20, CH * 0.3))
        page.wait_for_timeout(20)
    page.mouse.up()
    page.wait_for_timeout(150)
    lv = page.evaluate("() => { const f = frames[3], n = f.strokeGroups[0] || 0; return f.strokes.slice(0, n).map(p => p.t); }")
    check("a stretch rubbed against its line's way comes back whole once the rub has crossed it, no dot at its far end first",
          len(lv) > 2 and max(lv) - lv[0] < 1,
          f"its first point at {(lv[0] - min(lv)) if lv else 0:.0f} ms, its last at {(max(lv) - min(lv)) if lv else 0:.0f} ms")
    page.evaluate("() => undoStroke()")
    page.wait_for_timeout(120)
    page.evaluate("() => go(1)")
    page.wait_for_timeout(200)

    print("\nTHE PEN'S CACHE, AND NO JUMP AT THE LIFT")
    # A rub paints from the live-stroke cache, as the pen does (flip.js
    # liveBegin): the page's own ink is not painted again each frame. Counted
    # where the full repaint does it (paintFrame), press to lift.
    page.evaluate("""() => { window.__pf = 0; const f = window.__pfOwn = window.paintFrame;
        window.paintFrame = function () { window.__pf++; return f.apply(this, arguments); }; }""")
    page.mouse.move(*to(x0, Y))
    page.mouse.down()
    for i in range(1, 25):
        page.mouse.move(*to(x0 + (x1 - x0) * i / 24, Y + (3 if i % 2 else -3)))
        page.wait_for_timeout(20)
    page.wait_for_timeout(80)
    during = page.evaluate("() => window.__pf")
    # The whole canvas as the rub left it, finger still down; then as the lift
    # leaves it. Compared in the page, every pixel.
    held_ink = page.evaluate("""([x, y]) => { const c = document.getElementById('pad');
        window.__held = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
        const i = (Math.round(y * c.height / CH) * c.width + Math.round(x * c.width / CW)) * 4;
        return [window.__held[i], window.__held[i + 1], window.__held[i + 2]]; }""", [(x0 + x1) / 2, Y])
    page.mouse.up()
    page.wait_for_timeout(200)
    jump = page.evaluate("""() => { const c = document.getElementById('pad'), h = window.__held,
            d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
        let max = 0, n = 0;
        for (let i = 0; i < d.length; i++) { const v = Math.abs(d[i] - h[i]); if (v > max) max = v; if (v > 8) n++; }
        window.paintFrame = window.__pfOwn; return { max: max, n: n }; }""")
    check("a rub paints from the pen's cache: the page's own ink is not painted again each frame",
          during == 0, f"the whole page painted {during} times during the rub")
    check("...and the lift does not jump: the page after it is the page during it",
          jump["max"] <= 8 and far(held_ink, pixel(page, CW * 0.02, CH * 0.02)),
          f"largest change anywhere at the lift {jump['max']}/255 ({jump['n']} values past 8); "
          f"the copied line read {held_ink} with the finger down")
    page.evaluate("() => undoStroke()")
    page.wait_for_timeout(120)

    print("\nA PINCH TAKES THE RUB BACK")
    n_before = page.evaluate("() => frames[1].strokes.length")
    page.mouse.move(*to(x0, Y))
    page.mouse.down()
    page.mouse.move(*to(x1, Y), steps=8)
    page.wait_for_timeout(60)
    mid = page.evaluate("() => frames[1].strokes.length")
    page.evaluate("() => abortStrokeForPinch()")
    page.mouse.up()
    page.wait_for_timeout(120)
    check("a rub cut off by a pinch leaves nothing on the page and no Undo",
          mid > n_before and page.evaluate("() => frames[1].strokes.length") == n_before,
          f"{n_before} -> {mid} mid-rub -> {page.evaluate('() => frames[1].strokes.length')}")

    check("no page error on the desk", not errs, "; ".join(errs[:2]))
    page.close()


def phone(br):
    print("\nA PHONE: A FINGER RUBS")
    ctx = br.new_context(viewport={"width": 402, "height": 874}, device_scale_factor=2,
                         is_mobile=True, has_touch=True)
    # A lift the page never hears (verify_pointerpad's way: the end events swallowed).
    ctx.add_init_script("""window.__dropLift = false;
      for (const k of ['pointerup', 'pointercancel', 'lostpointercapture', 'touchend', 'touchcancel'])
        window.addEventListener(k, (e) => { if (window.__dropLift) e.stopImmediatePropagation(); }, true);""")
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    browsing.goto(page, BASE, "/flip")
    page.wait_for_timeout(900)
    page.evaluate("() => { window.SkriblHints && window.SkriblHints.hide(); }")
    to, CW, CH = mapper(page)
    Y = CH * 0.5
    cdp = ctx.new_cdp_session(page)

    def finger(pts, steps=10, tid=1, lift=True):
        a = to(*pts[0])
        cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": a[0], "y": a[1], "id": tid}]})
        for u, v in zip(pts, pts[1:]):
            for i in range(1, steps + 1):
                f = i / steps
                q = to(u[0] + (v[0] - u[0]) * f, u[1] + (v[1] - u[1]) * f)
                cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": q[0], "y": q[1], "id": tid}]})
        if lift:
            cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        page.wait_for_timeout(150)

    page.evaluate("() => { shelfSetTool('pen'); color = '#ff6f91'; size = 7; }")
    finger([(CW * 0.15, Y), (CW * 0.85, Y)], steps=40)
    page.evaluate("() => { document.getElementById('addblank').click(); }")
    page.wait_for_timeout(400)
    page.evaluate("() => shelfSetTool('reveal')")
    finger([(CW * 0.3, Y), (CW * 0.6, Y)])
    s = page.evaluate(PAGE2)
    check("a finger's rub brings the line over, as a mouse's does",
          s["n"] >= 2 and len(s["g"]) == 1 and all(q["color"] == "#ff6f91" for q in s["pts"]),
          f"{s['n']} points, groups {s['g']}")
    check("...and the dock's chrome comes back after it (the stroke class is let go)",
          not page.evaluate("() => document.body.classList.contains('stroking')"), "body still .stroking")

    # A RUB WHOSE LIFT NEVER CAME (lib/lostlift.js, the owner's iPhone after
    # v325): the finger lifts and the page never hears it. The next finger must
    # rub, and the stuck rub is kept as it stands, one Undo of its own.
    page.evaluate("() => { undoStroke(); }")
    g0 = page.evaluate("() => frames[1].strokeGroups.length")
    finger([(CW * 0.2, Y), (CW * 0.35, Y)], tid=2, lift=False)
    page.evaluate("() => { window.__dropLift = true; }")
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    page.evaluate("() => { window.__dropLift = false; }")
    page.wait_for_timeout(100)
    finger([(CW * 0.6, Y), (CW * 0.75, Y)], tid=3)
    after = page.evaluate("() => [frames[1].strokeGroups.length, actionLog.filter(m => m && m.label === 'Reveal').length]")
    check("after a rub whose lift never came, the next finger rubs, and the stuck rub is kept",
          after[0] == g0 + 2 and not page.evaluate("() => document.body.classList.contains('stroking')"),
          f"groups {g0} -> {after[0]} (both rubs want theirs: +2); Reveal actions {after[1]}")
    check("no page error on the phone", not errs, "; ".join(errs[:2]))
    ctx.close()


run()
bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(n for _, n in bad)))
sys.exit(1 if bad else 0)
