"""The tool shelf must stop being a function of how many tools exist.

THE FAILURE THIS EXISTS TO PREVENT is not a bug, it is a process. Both editors'
bottom rows were holding two populations out of one width budget: the document controls
(colour, undo, redo, image, music, magnify), which are a CLOSED set, and the
mark-making tools, which are not. They shared one shelf, so every new tool
competed with undo for the same pixels and each addition became a fresh fitting
exercise across six breakpoints and two surfaces. Measured before the tray: a
fourth cell takes the pill 121 -> 158px and wraps the row at 320, 344, 360, 375,
390 and 431.

So the assertions here are mostly ONE assertion said at several widths: adding a
tool does not change the pill's width. If that ever stops being true, the tray
has failed at the only job it was built for, and the squeeze is back.

The fourth tool is registered through the surface's own register(), which is the
real extension point rather than a test seam — it is how a tool will actually be
added. Testing registration IS testing the feature. Nothing here asserts that
Select, Fill or Text exist: they do not, and the tray was never a promise that
they would.

TWO ASSERTIONS HERE ARE REGRESSION PINS for bugs this change introduced and that
the first version of this suite did not catch:

  * The chevron is a .tool-btn, so it was picked up by the binding that calls
    setTool(btn.dataset.tool) on every tool cell. It has no data-tool, so
    opening the tray called setTool(undefined) — Flip clamped that to the pen
    and merely looked fine; Pad assigns `tool` unconditionally and was left with
    no tool selected at all. Pinned as "opening the tray does not change the
    tool", on both surfaces.
  * The tray cells were styled `font: 600 10px/1 inherit`, which is an INVALID
    shorthand — the family slot does not accept `inherit` — so the whole
    declaration was dropped and the labels rendered in the UA default face.
    Pinned on the computed font-size.
"""
import sys
from assertions import make_check
import browsing
import waits  # noqa: E402
import os

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("SKIP: playwright is not installed")
    sys.exit(0)

results = []


check = make_check(results)


PAD_ROWS = """() => ({
    sides: !document.getElementById("shapeSidesRow").hidden,
    radius: !document.getElementById("shapeRadiusRow").hidden })"""

SURFACES = [
    # name, path, the row that must not wrap, the registry on window
    ("Pad",  "/skribl-pad",     ".toolbar",     "SkriblPadTools"),
    ("Flip", "/flip", ".flip-tools",  "SkriblFlipTools"),
]

# Registered under a name NEITHER surface ships, deliberately. This used to
# register 'select', which stopped meaning anything the moment v227 gave Flip a
# real Select: register() returns false for a duplicate, so the width assertions
# were comparing a shelf against itself and passing for the wrong reason.
TRIAL_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M4 8V6a2 2 0 0 1 2-2h2"/><path d="M16 4h2a2 2 0 0 1 2 2v2"/>'
    '<path d="M20 16v2a2 2 0 0 1-2 2h-2"/><path d="M8 20H6a2 2 0 0 1-2-2v-2"/></svg>'
)
TRIAL = "trial"

STATE = r"""(barSel) => {
  const g = document.getElementById('toolGroup');
  const sl = document.getElementById('toolSlider');
  const tray = document.getElementById('toolTray');
  const chev = document.getElementById('toolMoreBtn');
  const act = g.querySelector('.tool-btn.active');
  const padL = parseFloat(getComputedStyle(g).paddingLeft) || 0;
  const want = act ? Math.round(act.offsetLeft - padL) : null;
  const got = sl ? Math.round(parseFloat((sl.style.transform.match(/-?[\d.]+/) || [0])[0])) : null;
  const bar = document.querySelector(barSel);
  // Absolutely positioned children (the tray, the shape popover) are overlays,
  // not row content: including them would report a wrap that is not there.
  const flow = [...bar.children].filter(e => e.offsetParent
                 && getComputedStyle(e).position !== 'absolute');
  const bs = flow.map(e => e.getBoundingClientRect());
  return {
    pill: Math.round(g.getBoundingClientRect().width),
    cells: [...g.querySelectorAll('.tool-btn')].filter(b => !b.hidden).map(b => b.id),
    active: act ? act.id : null,
    sliderOK: want === got, sliderWant: want, sliderGot: got,
    rowWrapped: (Math.max(...bs.map(b => b.bottom)) - Math.min(...bs.map(b => b.top)))
                > Math.max(...bs.map(b => b.height)) + 2,
    trayHidden: tray.hidden,
    trayCells: [...tray.querySelectorAll('.tool-tray-btn')].map(b => b.dataset.tool),
    chevHidden: chev.hidden,
    chevAria: chev.getAttribute('aria-expanded'),
    registered: (window.SkriblPadTools || window.SkriblFlipTools)
                ? (window.SkriblPadTools || window.SkriblFlipTools).list() : null,
    trayFontSize: (() => { const c = tray.querySelector('.tool-tray-btn');
                           return c ? getComputedStyle(c).fontSize : null; })(),
    trayActive: [...tray.querySelectorAll('.tool-tray-btn.active')]
                  .map(b => b.dataset.tool),
  };
}"""

# 320 is Display Zoom, 360 Galaxy S, 375 iPhone SE, 390 iPhone 12-15,
# 430 Pro Max, 900 desktop where the cells carry text labels.
WIDTHS = (320, 360, 375, 390, 430, 900)

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()

    for surface, path, bar, api in SURFACES:
        print(f"\nTRAY [{surface}] — the registry describes what the row has")
        page.set_viewport_size({"width": 390, "height": 800})
        page.goto(BASE + path, wait_until="load")
        page.wait_for_timeout(350)
        s = page.evaluate(STATE, bar)
        check(f"{surface}: the registry is exposed", s["registered"] is not None,
              f"window.{api} is missing — a tool cannot be added without it")
        baseline = s["registered"] or []
        # The rosters differ ON PURPOSE and this is where that is recorded.
        # v219 removed Select from Pad because Pad replays on recorded
        # timestamps; v227 added it to Flip, which reveals strokes in index
        # order. verify_select.py carries the reasoning.
        #
        # v236 added Liquify, to Flip only, on the same division: it edits the
        # GEOMETRY of strokes already on the page, which is an editing move
        # rather than a recording one. (Built and briefly shipped in this branch
        # as "Smudge"; renamed before it ever reached main, because the word
        # promises colour blending and this moves geometry.) This equality is deliberately exact so
        # that adding a tool cannot happen quietly — a new tool is a change to
        # what the product IS, and it should cost somebody a deliberate edit
        # here rather than slipping in behind a `>=`.
        #
        # ⚑ RATCHET RAISED, v226, FLAGGED. Flip gains a sixth
        # entry, "artmove" — and it is NOT a new capability. Move artwork has
        # shipped since v124; it lived in the PAGE BAR, a row about pages,
        # holding the one control there that moves the drawing rather than the
        # page. Reclassifying it is a filing correction. The roster is still
        # what the product IS, and it did just change, so this edit is the cost
        # the comment above intends — but read it as a control moving house,
        # not as a new tool.
        #
        # ⚑ RATCHET RAISED, v238, FLAGGED. Flip gains a tenth
        # entry, "stamp", and this one IS a new capability: a persistent,
        # multi-slot, tap-to-place clipboard. It adds nothing to the saved
        # format — a placed stamp is ordinary stroke groups — but it does add a
        # thing the product can do, so the edit is the cost this ratchet is for.
        #
        # ⚑ RATCHET RAISED, Dec 5 2026. Flip gains "reveal", after Shape: the
        # page before rubbed back onto this one (lib/reveal.js), the owner's
        # idea and yes. New, and like stamp it adds nothing to the format: what
        # it brings over is ordinary pen points. Both copies raised together.
        expected = ["pen", "eraser", "shape"] if surface == "Pad" \
            else ["pen", "eraser", "shape", "reveal", "select", "liquify", "smudge", "blur", "fill",
            "stamp", "artmove"]
        check(f"{surface}: the roster is exactly what this surface ships",
              baseline == expected, f"{baseline} against {expected}")
        if len(baseline) <= 3:
            check(f"{surface}: every tool keeps a shelf cell",
                  s["cells"] == ["penToolBtn", "eraserToolBtn", "shapeToolBtn"],
                  str(s["cells"]))
            check(f"{surface}: the chevron is hidden", s["chevHidden"],
                  "nothing overflows at three tools, so nothing should say it does")
        else:
            check(f"{surface}: the shelf overflows rather than growing",
                  len(s["cells"]) == 3 and s["cells"][-1] == "toolMoreBtn",
                  str(s["cells"]))
            check(f"{surface}: the chevron is shown", not s["chevHidden"],
                  f"{len(baseline)} tools against a 3-cell shelf")
        check(f"{surface}: the tray is closed", s["trayHidden"])

        print(f"\nTRAY [{surface}] — the pill's width does not move when a tool is added")
        for w in WIDTHS:
            page.set_viewport_size({"width": w, "height": 800})
            page.goto(BASE + path, wait_until="load")
            page.wait_for_timeout(250)
            before = page.evaluate(STATE, bar)
            ok = page.evaluate("(a) => window[a[0]].register("
                               "{id:a[2], label:'Trial', icon:a[1]})",
                               [api, TRIAL_ICON, TRIAL])
            page.wait_for_timeout(150)
            after = page.evaluate(STATE, bar)
            # Desktop cells carry text labels, so swapping "Shape" for "More"
            # legitimately changes the width. Phones hide the labels: there the
            # number must not move at all, and that is what this suite is for.
            if w < 641:
                check(f"{surface} @{w}: the pill is the same width with 4 tools as with 3",
                      before["pill"] == after["pill"],
                      f"{before['pill']} -> {after['pill']}px")
            # Pad's row already wraps at 320 with three tools; what must not
            # change is whether adding a tool makes it worse.
            check(f"{surface} @{w}: adding a tool does not start a new row",
                  after["rowWrapped"] == before["rowWrapped"],
                  f"wrapped {before['rowWrapped']} -> {after['rowWrapped']}")
            check(f"{surface} @{w}: registering a tool succeeds", ok,
                  "register() returns false for a duplicate id — TRIAL must be "
                  "a name neither surface ships")
            check(f"{surface} @{w}: the shelf makes room by overflowing, not by growing",
                  len(after["cells"]) == 3 and after["cells"][-1] == "toolMoreBtn",
                  str(after["cells"]))

        print(f"\nTRAY [{surface}] — opening, picking and dismissing")
        page.set_viewport_size({"width": 390, "height": 800})
        page.goto(BASE + path, wait_until="load")
        page.wait_for_timeout(250)
        page.evaluate("(a) => window[a[0]].register("
                      "{id:a[2], label:'Trial', icon:a[1]})", [api, TRIAL_ICON, TRIAL])
        page.wait_for_timeout(150)
        tool_before = page.evaluate(STATE, bar)["active"]
        page.click("#toolMoreBtn")
        page.wait_for_timeout(300)
        s = page.evaluate(STATE, bar)
        check(f"{surface}: the tray opens", not s["trayHidden"])
        check(f"{surface}: it carries a cell for every registered tool",
              s["trayCells"] == baseline + [TRIAL], str(s["trayCells"]))
        check(f"{surface}: the chevron reports it is expanded",
              s["chevAria"] == "true", str(s["chevAria"]))
        # REGRESSION PIN. The chevron is a .tool-btn and was caught by the
        # binding that calls setTool(btn.dataset.tool) on every tool cell. It
        # carries no data-tool, so opening the tray called setTool(undefined):
        # Flip clamped that to the pen and looked fine, Pad was left with no
        # tool at all.
        check(f"{surface}: opening the tray does not change the tool",
              s["active"] == tool_before, f"{tool_before} -> {s['active']}")
        check(f"{surface}: the current tool is marked in the tray",
              s["trayActive"] == ["pen"], str(s["trayActive"]))
        # REGRESSION PIN. `font: 600 10px/1 inherit` is an invalid shorthand --
        # the family slot does not accept `inherit` -- so the whole declaration
        # was dropped and the labels rendered in the UA default face (~13px).
        # The sheet's size is 12px since the 10px words went to 12 (after v326).
        check(f"{surface}: the tray labels take the sheet's type, not the UA's",
              s["trayFontSize"] == "12px", str(s["trayFontSize"]))

        page.click(f".tool-tray-btn[data-tool='{TRIAL}']")
        page.wait_for_timeout(300)
        s = page.evaluate(STATE, bar)
        check(f"{surface}: picking a tool closes the tray", s["trayHidden"])
        check(f"{surface}: and it is promoted onto the shelf",
              f"{TRIAL}ToolBtn" in s["cells"],
              str(s["cells"]) + " — a tool you just chose has to be one tap away")
        check(f"{surface}: the sliding highlight is on a visible cell",
              s["sliderOK"], f"want {s['sliderWant']}px, got {s['sliderGot']}px")
        check(f"{surface}: the shelf is still three cells", len(s["cells"]) == 3, str(s["cells"]))

        page.click("#toolMoreBtn")
        page.wait_for_timeout(200)
        page.keyboard.press("Escape")
        page.wait_for_timeout(200)
        check(f"{surface}: Escape closes the tray", page.evaluate(STATE, bar)["trayHidden"],
              "it floats over the canvas, unlike the docked drawers")

        page.click("#toolMoreBtn")
        page.wait_for_timeout(200)
        browsing.pad_drawer(page, "draw", settle=0)     # the pen, tapped again (both editors)
        page.wait_for_timeout(300)
        check(f"{surface}: opening another drawer closes the tray",
              page.evaluate(STATE, bar)["trayHidden"],
              "it is registered in the drawer set, so they are mutually exclusive")

    # ---- a tool with its OWN chooser must still get to show it -------------
    print("\nTRAY [Flip] — picking a tool from the tray runs its follow-on UI")
    # THE REGRESSION THIS CATCHES, which shipped in v227 and was reported from
    # the live demo three versions later as "shape is not giving a choice, just
    # gives you line".
    #
    # Shape has a kind picker (line / rect / oval). It was opened by a click
    # handler bound to '#toolGroup .tool-btn' — the SHELF — which was complete
    # right up until this tray was put in FRONT of the shelf. After that,
    # choosing Shape from the tray never ran that handler, the picker never
    # opened, and Shape silently used whatever kind it already had: 'line', for
    # everyone who had never happened to have Shape sitting on the shelf.
    #
    # The general shape of the bug is worth more than the instance: adding a
    # SECOND route to an action leaves any side effect attached to the first
    # route silently unreachable from the second. The fix put it where both
    # routes converge. This asserts the tray route specifically, because the
    # shelf route never broke and testing it proves nothing.
    page = browser.new_page(viewport={"width": 1100, "height": 900})
    browsing.goto(page, BASE, "/flip")
    hidden = lambda: page.evaluate("() => document.getElementById('shapePop').hidden")
    check("Flip: the shape picker starts closed", hidden() is True,
          "it opens on selection, not on load")
    page.click("#toolMoreBtn")
    page.wait_for_timeout(300)
    page.click(".tool-tray-btn[data-tool='shape']")
    page.wait_for_timeout(400)
    check("Flip: choosing Shape FROM THE TRAY opens its kind picker",
          hidden() is False,
          "the tray is a second route to setTool; a side effect wired only to "
          "the shelf is unreachable from it")
    kinds = page.evaluate(
        "() => [...document.querySelectorAll('#shapeSeg [data-shape]')].map(b => b.dataset.shape)")
    # Five since Text (lib/textwrite.js): a kind of the picker, not a shape.
    check("Flip: and it offers every kind, not just the current one",
          kinds == ["line", "rect", "ellipse", "poly", "text"], str(kinds))
    page.click("#shapeSeg [data-shape='ellipse']")
    page.wait_for_timeout(300)
    check("Flip: choosing a kind takes effect and closes the picker",
          page.evaluate("() => shapeKind") == "ellipse" and hidden() is True,
          f"shapeKind={page.evaluate('() => shapeKind')}, hidden={hidden()}")
    # Selecting something else must put the picker away, or it hangs over the
    # canvas under a tool it has nothing to do with.
    page.evaluate("() => SkriblFlipTools.list()")
    page.click("#toolMoreBtn")
    page.wait_for_timeout(300)
    page.click(".tool-tray-btn[data-tool='pen']")
    page.wait_for_timeout(400)

    # AND THE DOCK'S OWN SHAPE BUTTON. "The shelf route never broke" above was
    # true when it was written and stopped being true: the picker moved into the
    # shelf config, which only the tray and toolshelf-built cells reach, and the
    # STATIC Shape cell in the template kept calling plain setTool(). So on Flip
    # the Shape button in the dock selected Shape and never opened the picker
    # (found by the selection census). Both routes now call shelfSetTool; this
    # drives the static cell with a real click, from Pen and from Shape itself.
    page.click("#shapeToolBtn")
    page.wait_for_timeout(400)
    check("Flip: the dock's Shape button (from Pen) opens the kind picker",
          page.evaluate("() => flipTool") == "shape" and hidden() is False,
          f"tool={page.evaluate('() => flipTool')}, hidden={hidden()}")
    # Choose a kind only if the picker is there to choose from: on a regressed
    # tree it is not, and the click would time out and crash the suite instead
    # of letting the next two checks report. evaluate() closes it the same way.
    if hidden() is False:
        page.click("#shapeSeg [data-shape='ellipse']")
    else:
        page.evaluate("() => { const b = document.querySelector(\"#shapeSeg [data-shape='ellipse']\"); if (b) b.click(); }")
    page.wait_for_timeout(300)
    page.click("#shapeToolBtn")
    page.wait_for_timeout(400)
    check("Flip: ...and tapping it again while holding Shape brings the picker back",
          hidden() is False, f"hidden={hidden()} after a kind closed it")
    page.click("#shapeToolBtn")
    page.wait_for_timeout(400)
    check("Flip: ...and a third tap puts it away, as on the Pad",
          hidden() is True, f"hidden={hidden()}")
    # ---- the polygon and the corner knob, on the pure geometry -------------
    print("\nSHAPES [lib] — the fourth kind, and the knob that clamps itself")
    geo = page.evaluate("""() => {
      const S = window.SkriblShapes;
      const A = {x:0, y:0}, B = {x:100, y:100};
      const bbox = (pts) => { let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;
        for (const p of pts) { x0=Math.min(x0,p.x); x1=Math.max(x1,p.x);
                               y0=Math.min(y0,p.y); y1=Math.max(y1,p.y); }
        return {x0,y0,x1,y1}; };
      const tri = S.points('poly', A, B, {sides:3});
      const hex = S.points('poly', A, B, {sides:6});
      const sq  = S.points('rect', A, B, {});
      const rnd = S.points('rect', A, B, {radius:25});
      const mad = S.points('rect', A, B, {radius:9999});
      // A polygon's first point is its TOP vertex, so a triangle points up.
      const t0 = tri[0];
      return { triTop: {x: Math.round(t0.x), y: Math.round(t0.y)},
               triBox: bbox(tri), hexBox: bbox(hex),
               kinds: S.KINDS,
               sqN: sq.length, rndN: rnd.length, madN: mad.length,
               madBox: bbox(mad),
               low: S.points('poly', A, B, {sides:1}).length,
               high: S.points('poly', A, B, {sides:99}).length };
    }""")
    check("Flip: 'poly' is a registered kind", "poly" in geo["kinds"], str(geo["kinds"]))
    check("Flip: a triangle points UP",
          geo["triTop"]["y"] == 0 and 45 <= geo["triTop"]["x"] <= 55,
          f"first vertex {geo['triTop']} — an unrotated polygon starts at 0 "
          "radians and gives a triangle lying on its side, which is not what "
          "anyone means by 'triangle'")
    check("Flip: sides actually change the shape",
          geo["triBox"]["y1"] < geo["hexBox"]["y1"],
          f"tri {geo['triBox']} vs hex {geo['hexBox']} — an inscribed triangle "
          "cannot reach the bottom of the box and a hexagon can")
    check("Flip: rounding changes a rectangle's outline",
          geo["rndN"] != geo["sqN"], f"{geo['sqN']} -> {geo['rndN']} points")
    # THE KNOB HAS TO CLAMP ITSELF. A slider that lets someone ask for more
    # rounding than an edge can give folds the shape through itself, and the
    # value that does it differs with every drag size — so it cannot be a
    # max on the input. Clamped in the geometry, the slider simply stops
    # having an effect, which is what running a control to its end should do.
    check("Flip: an absurd radius clamps instead of folding the shape",
          geo["madN"] > 8
          and geo["madBox"]["x0"] >= -1 and geo["madBox"]["x1"] <= 101
          and geo["madBox"]["y0"] >= -1 and geo["madBox"]["y1"] <= 101,
          f"{geo['madN']} pts, box {geo['madBox']} — radius 9999 on a 100px box")
    check("Flip: sides clamp at both ends rather than degenerating",
          geo["low"] > 8 and geo["high"] > 8,
          f"sides=1 -> {geo['low']} pts, sides=99 -> {geo['high']} pts")

    # A POLYGON FROM A NEARLY SQUARE DRAG COMES OUT EVEN. Reported from an
    # iPhone: a pentagon "doesn't just rotate, it seems to rotate on another
    # axis too". The turn was rigid; the pentagon had been drawn about 15% too
    # tall, fitted to a drag box no finger makes square, and turning it laid the
    # stretch on a slant. Asserted on what a person reads — whether the SIDES
    # are equal — and either side of the lib's own POLY_SNAP, so the number
    # lives in one place. The drawn version, on both editors, is in
    # verify_tools V213j.
    snap = page.evaluate("""() => {
      const S = window.SkriblShapes, A = {x: 0, y: 0}, k = S.POLY_SNAP;
      // A sharp-cornered outline turns only at its corners; every other point
      // lies on an edge. The walk is closed, so its last point is its first.
      const sides = (pts) => { const q = pts.slice(0, -1), v = [];
        q.forEach((p, i) => { const a = q[(i - 1 + q.length) % q.length], c = q[(i + 1) % q.length];
          const turn = Math.abs(Math.atan2((p.x-a.x)*(c.y-p.y) - (p.y-a.y)*(c.x-p.x),
                                           (p.x-a.x)*(c.x-p.x) + (p.y-a.y)*(c.y-p.y)));
          if (turn > 0.6) v.push(p); });
        const L = v.map((p, i) => Math.hypot(v[(i+1) % v.length].x - p.x, v[(i+1) % v.length].y - p.y));
        return { corners: v.length, spread: +(Math.max(...L) / Math.min(...L)).toFixed(4) }; };
      const poly = (b, o) => sides(S.points('poly', A, b, Object.assign({sides: 5}, o || {})));
      const reach = (kind, b) => { let x = -1e9, y = -1e9;
        for (const p of S.points(kind, A, b, {})) { x = Math.max(x, p.x); y = Math.max(y, p.y); }
        return [Math.round(x), Math.round(y)]; };
      return { k: k,
               yours: poly({x: 100, y: 115}), wide: poly({x: 115, y: 100}),
               upLeft: poly({x: -100, y: -115}),
               inside: poly({x: 100, y: 100 * k * 0.98}), outside: poly({x: 100, y: 100 * k * 1.02}),
               tall: poly({x: 100, y: 160}), shift: poly({x: 100, y: 160}, {square: true}),
               rect: reach('rect', {x: 100, y: 115}), ellipse: reach('ellipse', {x: 100, y: 115}) };
    }""")
    even = lambda g: g["corners"] == 5 and g["spread"] < 1.01
    check("Flip: a pentagon from a drag 15% taller than wide comes out with its "
          "sides EQUAL (the owner's tilted turn)",
          even(snap["yours"]), f"{snap['yours']} — 1.0 is equal sides")
    check("Flip: ...and so does one 15% wider, and one dragged up and to the left "
          "(the snap has no favourite direction)",
          even(snap["wide"]) and even(snap["upLeft"]),
          f"wide {snap['wide']}, up-left {snap['upLeft']}")
    check("Flip: just inside POLY_SNAP snaps and just outside stretches — the "
          "threshold is the lib's, not a number restated here",
          even(snap["inside"]) and snap["outside"]["spread"] > 1.1,
          f"POLY_SNAP {snap['k']}: inside {snap['inside']}, outside {snap['outside']}")
    check("Flip: a clearly tall drag still stretches (a tall shape is drawn on "
          "purpose) and Shift still evens it",
          snap["tall"]["spread"] > 1.4 and even(snap["shift"]),
          f"tall {snap['tall']}, with Shift {snap['shift']}")
    check("Flip: rectangles and ellipses never snap — they keep the drag's "
          "proportions",
          snap["rect"] == [100, 115] and snap["ellipse"] == [100, 115],
          f"rect reaches {snap['rect']}, ellipse {snap['ellipse']} from a 100x115 drag")

    # WHICH KINDS OFFER WHICH KNOB is one rule with two consumers — the rows
    # syncShapeKnobs hides, and the picker deciding whether a pick left
    # anything worth staying open for — on two surfaces. It lives in the lib
    # so there is one copy; asserted here on the lib so a surface that starts
    # restating it has something to disagree with.
    kn = page.evaluate("""() => {
        const S = window.SkriblShapes;
        const out = {};
        for (const k of S.KINDS) out[k] = S.knobs(k);
        out.mutable = (S.knobs("poly").push("bogus"), S.knobs("poly"));
        return out;
    }""")
    check("Flip: the lib says which knobs each kind has",
          {k: kn[k] for k in ("line", "rect", "ellipse", "poly")}
          == {"line": [], "rect": ["radius"], "ellipse": [], "poly": ["sides", "radius"]},
          str(kn))
    check("Flip: and hands out a copy, so a caller cannot edit the rule "
          "out from under the other caller",
          kn["mutable"] == ["sides", "radius"], str(kn["mutable"]))

    # The knobs are only shown where they mean something.
    page.click("#toolMoreBtn")
    page.wait_for_timeout(250)
    page.click(".tool-tray-btn[data-tool='shape']")
    page.wait_for_timeout(350)
    rows = lambda: page.evaluate("""() => ({
        sides: !document.getElementById('shapeSidesRow').hidden,
        radius: !document.getElementById('shapeRadiusRow').hidden })""")
    page.click("#shapeSeg [data-shape='line']")
    page.wait_for_timeout(250)
    check("Flip: a line offers neither knob", rows() == {"sides": False, "radius": False},
          str(rows()))
    if hidden():
        page.click("#toolMoreBtn"); page.wait_for_timeout(250)
        page.click(".tool-tray-btn[data-tool='shape']"); page.wait_for_timeout(350)
    page.click("#shapeSeg [data-shape='poly']")
    page.wait_for_timeout(250)
    check("Flip: a polygon offers both", rows() == {"sides": True, "radius": True},
          f"{rows()} — a control you cannot use is still one to read past")

    # REPORTED FROM THE LIVE DEMO: "when you push poly it chooses it, but you
    # have to choose it again to get the menu". The picker closed on EVERY
    # pick, including the two picks that reveal a knob — so Sides and Corners
    # were revealed and hidden in the same click, and the only way to reach
    # them was to reopen the picker you had just used.
    #
    # The rule is now derived from what the pick DID rather than from the fact
    # that a pick happened: if choosing this kind left a knob on screen, the
    # picker stays up, because that knob is the reason it is still needed.
    check("Flip: picking Poly LEAVES the picker open, so the knobs it just "
          "revealed are reachable without opening it a second time",
          hidden() is False,
          "closing on a pick throws away the rows syncShapeKnobs just showed")
    sides = page.evaluate("""() => {
        const el = document.getElementById("shapeSides");
        const r = el.getBoundingClientRect();
        const top = document.elementFromPoint(r.left + r.width / 2,
                                              r.top + r.height / 2);
        return { onScreen: r.width > 0 && r.height > 0,
                 reachable: !!(top && (top === el || el.contains(top))) };
    }""")
    check("Flip: and the Sides slider is actually hittable where it is drawn, "
          "not merely un-hidden underneath something else",
          sides == {"onScreen": True, "reachable": True}, str(sides))

    # The counterpart, and the half that must NOT regress: a kind with nothing
    # left to set has no reason to keep the picker over the canvas.
    if hidden():
        page.click("#toolMoreBtn"); page.wait_for_timeout(250)
        page.click(".tool-tray-btn[data-tool='shape']"); page.wait_for_timeout(350)
    page.click("#shapeSeg [data-shape='line']")
    page.wait_for_timeout(250)
    check("Flip: picking Line still closes it — nothing was revealed to stay "
          "open for", hidden() is True,
          "a picker with no knobs left to offer is finished on the pick")

    # Reopen only if the pick above actually closed it. Written this way so a
    # regression that leaves the picker open fails the assertion ABOVE rather
    # than timing out here on a button the tray is covering — a mutation that
    # crashes the suite is a mutation nobody can read the result of.
    if hidden():
        page.click("#toolMoreBtn"); page.wait_for_timeout(250)
        page.click(".tool-tray-btn[data-tool='shape']"); page.wait_for_timeout(350)
    page.click("#shapeSeg [data-shape='poly']"); page.wait_for_timeout(250)
    page.click("#toolMoreBtn"); page.wait_for_timeout(250)
    page.click(".tool-tray-btn[data-tool='pen']"); page.wait_for_timeout(400)
    check("Flip: leaving Shape closes the picker",
          hidden() is True, "a chooser for a tool you are no longer using")
    page.close()

    # ---- and the same rule on Pad -----------------------------------------
    # SAID TWICE ON PURPOSE. The two surfaces carry SEPARATE copies of both the
    # pick handler and the dismisser, so a fix to one is not a fix to the
    # other, and this bug was reported against only one of them. Asserting it
    # on Pad alone would have let the copy drift straight back.
    print("\nSHAPES [Pad] — the same picker, the same rule, a second copy")
    pad = browser.new_page(viewport={"width": 1200, "height": 950})
    browsing.goto(pad, BASE, "/skribl-pad")
    phidden = lambda: pad.evaluate("() => document.getElementById('shapePop').hidden")
    prows = lambda: pad.evaluate(PAD_ROWS)
    pad.click("#shapeToolBtn")
    pad.wait_for_timeout(400)
    check("Pad: choosing Shape opens its kind picker", phidden() is False,
          "the picker is how a kind gets chosen at all")
    if phidden():
        pad.click("#shapeToolBtn"); pad.wait_for_timeout(350)
    pad.click("#shapeSeg [data-shape='poly']")
    pad.wait_for_timeout(300)
    check("Pad: picking Poly reveals both knobs AND leaves them on screen",
          prows() == {"sides": True, "radius": True} and phidden() is False,
          f"rows={prows()}, hidden={phidden()}")
    if phidden():
        pad.click("#shapeToolBtn"); pad.wait_for_timeout(350)
    pad.click("#shapeSeg [data-shape='ellipse']")
    pad.wait_for_timeout(300)
    check("Pad: picking Oval closes it — no knob was left to stay open for",
          prows() == {"sides": False, "radius": False} and phidden() is True,
          f"rows={prows()}, hidden={phidden()}")
    pad.close()

    # ---- no control is left to the browser's own painting -----------------
    # REPORTED FROM THE LIVE DEMO: "the new sliders are for light theme".
    #
    # Sides, Corners and stamp Size were added without class="slider", so the
    # shared custom track never applied and the UA painted its own -- and a UA
    # control takes the page's color-scheme, which was never declared, so it
    # defaulted to LIGHT. A white track inside a near-black popover.
    #
    # Asserted over EVERY range input rather than the three that were wrong,
    # because the bug is "a new slider forgot the class" and the next one will
    # forget it too. appearance:none is what .slider sets and what the UA does
    # not, so it distinguishes a styled control from a painted one.
    print("\nTHEME — every range input is ours, not the browser's")
    for _name, _path in (("Pad", "/skribl-pad"), ("Flip", "/flip")):
        tp = browser.new_page(viewport={"width": 1200, "height": 950})
        tp.goto(BASE + _path, wait_until="load")
        tp.wait_for_timeout(900)
        info = tp.evaluate("""() => {
            const els = [...document.querySelectorAll('input[type="range"]')];
            const bare = els.filter(el => {
                const a = getComputedStyle(el).appearance;
                return a !== "none";
            }).map(el => el.id || el.className || "(anonymous)");
            return { total: els.length, bare,
                     scheme: getComputedStyle(document.documentElement).colorScheme };
        }""")
        check(f"{_name}: there are range inputs to check at all",
              info["total"] > 0,
              "an empty set would make the next assertion vacuous")
        check(f"{_name}: every range input carries the shared slider styling",
              info["bare"] == [],
              f"{info['bare']} fall back to the UA control out of {info['total']}")
        # The theme is whatever the OS says until chosen (v292), so pin the
        # PROPERTY — the declared color-scheme follows the theme — in both
        # directions, with the theme set explicitly each time.
        tp.evaluate("() => document.documentElement.removeAttribute('data-theme')")
        tp.wait_for_timeout(150)
        check(f"{_name}: under the dark theme the document declares a dark color-scheme, so anything "
              "the UA does paint defaults dark rather than light",
              tp.evaluate("() => getComputedStyle(document.documentElement).colorScheme") == "dark",
              f"color-scheme: {info['scheme']}")
        # And the light theme has to say so too, or a light-mode user gets the
        # mirror image of this bug.
        tp.evaluate("() => document.documentElement.setAttribute('data-theme', 'light')")
        tp.wait_for_timeout(150)
        check(f"{_name}: and it flips to light when the light theme is chosen",
              tp.evaluate("() => getComputedStyle(document.documentElement).colorScheme")
              == "light",
              "a dark color-scheme under a light theme paints dark widgets on white")
        tp.close()

    # ---- every tool the surface ships is explained in How it works --------
    # THE GAP THIS CLOSES. Five of Flip's ten tools -- Select, Smudge, Blur,
    # Fill and Stamps -- had no help entry at all, and two of the five were
    # worse than missing: the Background image section has controls named
    # "Fill / Fit / Stretch" and "Blur", so the help SEARCH answered a query
    # about either tool with a confident paragraph about framing a photo. A
    # reader gets an answer, it is the wrong one, and they stop looking.
    #
    # Matched on data-help-tool rather than on the label text, for exactly that
    # reason: a text match would have paired both tools with the image controls
    # and reported full coverage. The attribute is the link, and it can only be
    # written deliberately.
    #
    # Asserted against the REGISTRY, which is where a tool is declared, so a
    # tool added without a help entry fails here rather than shipping mute.
    print("\nHELP — no tool ships without an explanation")
    for _name, _path, _reg in (("Pad", "/skribl-pad", "SkriblPadTools"),
                               ("Flip", "/flip", "SkriblFlipTools")):
        hp = browser.new_page(viewport={"width": 1200, "height": 950})
        hp.goto(BASE + _path, wait_until="load")
        hp.wait_for_timeout(900)
        waits.help_in(hp)
        cov = hp.evaluate("""(reg) => {
            const ids = window[reg].list();   // list() returns ids, not objects
            const documented = [...document.querySelectorAll("[data-help-tool]")]
                .map(el => el.getAttribute("data-help-tool"));
            return { ids,
                     missing: ids.filter(i => !documented.includes(i)),
                     orphan: documented.filter(d => !ids.includes(d)),
                     empty: documented.filter(d => {
                         const el = document.querySelector(
                             '[data-help-tool="' + d + '"] .help-desc');
                         return !el || el.textContent.trim().length < 40;
                     }) };
        }""", _reg)
        check(f"{_name}: the registry has tools to document",
              len(cov["ids"]) > 0, "an empty roster would pass vacuously")
        check(f"{_name}: every tool on this surface has a How it works entry",
              cov["missing"] == [],
              f"undocumented: {cov['missing']} of {cov['ids']}")
        check(f"{_name}: and no entry describes a tool this surface does not "
              "ship", cov["orphan"] == [],
              f"{cov['orphan']} — a Flip-only tool explained on Pad sends the "
              "reader looking for a button that is not there")
        check(f"{_name}: each entry actually says something",
              cov["empty"] == [],
              f"{cov['empty']} have under 40 characters of description — a pill "
              "with no text would satisfy the check above and explain nothing")
        hp.close()

    # ---- the canvas says which tool is live -------------------------------
    # SEVEN TOOLS WORE ONE CURSOR. Liquify has its dashed influence ring and
    # the eraser its circle; Smudge, Blur, Fill, Select, Stamps, Shape and
    # Artwork all fell through to the PEN's ring, so the only way to know what
    # a drag was about to do was to remember what you last tapped. Asked
    # directly by the owner: "are you showing the tool being used so I know
    # which tool I am using?"
    #
    # The badge is lifted from the tool's own shelf button rather than copied,
    # so the assertion is not "a badge appears" but "the badge is THIS tool's
    # glyph" -- a single shared icon would satisfy the weaker version and tell
    # the user nothing. Checked against the registry so a new tool cannot ship
    # without one.
    print("\nCURSOR — the badge names the tool under your hand")
    bp = browser.new_page(viewport={"width": 1280, "height": 900})
    browsing.goto(bp, BASE, "/flip")
    pb = bp.eval_on_selector("#pad", "e => { const r = e.getBoundingClientRect();"
                             " return { x: r.x, y: r.y, w: r.width, h: r.height }; }")
    roster = bp.evaluate("() => SkriblFlipTools.list()")
    seen = {}
    for tid in roster:
        bp.evaluate("(t) => setTool(t)", tid)
        bp.mouse.move(pb["x"] + pb["w"] * 0.5, pb["y"] + pb["h"] * 0.5)
        bp.wait_for_timeout(160)
        got = bp.evaluate("""(t) => {
            const b = document.querySelector(".flip-tool-badge");
            // The registry's drawing of the tool (lib/toolshelf.js iconFor),
            // not the shelf button's: since the dock redesign the pen's button
            // is the swoosh canvas and carries no glyph to compare against.
            const one = document.createElement("div");
            one.innerHTML = SkriblFlipTools.iconFor(t);
            const bs = b && b.querySelector("svg");
            const ss = one.querySelector("svg");
            return { shown: b && b.style.display === "block",
                     mine: !!(bs && ss && bs.innerHTML === ss.innerHTML),
                     ink: bs ? bs.innerHTML.length : 0 };
        }""", tid)
        seen[tid] = got
    check("every tool shows a cursor badge",
          all(v["shown"] for v in seen.values()),
          str({k: v["shown"] for k, v in seen.items() if not v["shown"]}))
    check("and it is THAT tool's own glyph, not one shared badge",
          all(v["mine"] for v in seen.values()),
          str({k: v for k, v in seen.items() if not v["mine"]}))
    check("the glyphs are actually distinct from one another",
          len({bp.evaluate("(t) => SkriblFlipTools.iconFor(t)", t) for t in roster}) == len(roster)
          and all(bp.evaluate("(t) => SkriblFlipTools.iconFor(t)", t) for t in roster),
          "two tools drawing the same glyph would pass the check above and "
          "still leave the user unable to tell them apart")
    # It must get out of the way while you are actually drawing.
    bp.evaluate("() => setTool('pen')")
    bp.mouse.move(pb["x"] + 100, pb["y"] + 100)
    bp.mouse.down()
    bp.mouse.move(pb["x"] + 200, pb["y"] + 160)
    bp.wait_for_timeout(120)
    mid = bp.evaluate("() => document.querySelector('.flip-tool-badge')"
                      ".style.display === 'block'")
    bp.mouse.up()
    bp.wait_for_timeout(150)
    check("the badge hides while a stroke is being drawn",
          mid is False,
          "a glyph trailing your hand across your own drawing is in the way")
    bp.close()

    # ---- the shape card: the grip closes it; the knobs show what they make --
    # Owner, from an iPhone: "The menu is weird about how it goes away" and
    # "what is corners vs sides?". The grip DRAGGED the card and a dragged card
    # was pinned -- it ignored taps outside and came back after every stroke --
    # so pulling it down to put it away pinned it over the drawing. The grip
    # closes the card now (lib/shapecard.js), Corners is Rounding and reads
    # Sharp at 0, and a live shape under the sliders redraws as they move.
    # Both editors, at phone size with touch, where the report came from.
    SHAPE_OPEN = """() => { const p = document.getElementById('shapePop');
        if (!p.hidden) return; const b = document.getElementById('shapeToolBtn');
        if (b && b.offsetParent) { b.click(); return; }
        document.getElementById('toolMoreBtn').click();
        document.querySelector(".tool-tray-btn[data-tool='shape']").click(); }"""
    for name, route in (("Pad", "/skribl-pad"), ("Flip", "/flip")):
        print(f"\nSHAPE CARD [{name}] -- the grip closes it; the knobs show what they make")
        cx = browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
        sp = cx.new_page()
        browsing.goto(sp, BASE, route)
        sp.wait_for_timeout(700)
        sp.evaluate("() => { window.SkriblHints && window.SkriblHints.hide(); }")
        shut = lambda: sp.evaluate("() => document.getElementById('shapePop').hidden")
        sp.evaluate(SHAPE_OPEN); sp.wait_for_timeout(400)
        sp.click("#shapeSeg [data-shape='poly']"); sp.wait_for_timeout(300)
        g = sp.locator("#shapePop .pop-grip").bounding_box()
        sp.touchscreen.tap(g["x"] + g["width"] / 2, g["y"] + g["height"] / 2)
        sp.wait_for_timeout(300)
        check(f"{name}: a tap on the card's grip closes it", shut() is True,
              "the pill reads as every sheet's grabber; it used to do nothing on a tap")
        # A pull down, as on a sheet. Pointer events, the way a finger sends them.
        sp.evaluate(SHAPE_OPEN); sp.wait_for_timeout(400)
        g = sp.locator("#shapePop .pop-grip").bounding_box()
        gx, gy = g["x"] + g["width"] / 2, g["y"] + g["height"] / 2
        sp.mouse.move(gx, gy); sp.mouse.down()
        for k in range(1, 7):
            sp.mouse.move(gx, gy + k * 10)
        sp.mouse.up(); sp.wait_for_timeout(300)
        check(f"{name}: pulling the grip down closes it -- it does not move and pin the card",
              shut() is True,
              "a pulled card used to stay, pinned, ignoring taps outside and returning after each stroke")
        sp.evaluate(SHAPE_OPEN); sp.wait_for_timeout(400)
        sp.click("#shapeSeg [data-shape='poly']"); sp.wait_for_timeout(300)
        knob = """([id, v]) => { const s = document.getElementById(id); s.value = String(v);
            s.dispatchEvent(new Event('input', { bubbles: true })); }"""
        sp.evaluate(knob, ["shapeRadius", 0]); sp.wait_for_timeout(200)
        read = sp.evaluate("""() => ({ label: document.querySelector('label[for=shapeRadius]').textContent.trim(),
            out: document.getElementById('shapeRadiusOut').textContent.trim() })""")
        check(f"{name}: the corner knob is Rounding and reads Sharp at 0",
              read == {"label": "Rounding", "out": "Sharp"}, str(read))
        # The preview is PAINTED in the card, and it is the shape the knobs say:
        # three sides and eight draw different outlines, and rounding changes it.
        PREVIEW = """() => { const b = document.querySelector('#shapePop .shape-preview');
            if (!b || b.hidden) return null; const r = b.getBoundingClientRect();
            const at = document.elementFromPoint(r.left + r.width / 2, r.top + 4);
            return { painted: !!(at && b.parentElement.contains(at) && r.height > 40),
                     pts: b.querySelector('polyline').getAttribute('points') }; }"""
        sp.evaluate(knob, ["shapeSides", 3]); sp.wait_for_timeout(200); tri = sp.evaluate(PREVIEW)
        sp.evaluate(knob, ["shapeSides", 8]); sp.wait_for_timeout(200); octa = sp.evaluate(PREVIEW)
        sp.evaluate(knob, ["shapeRadius", 30]); sp.wait_for_timeout(200); soft = sp.evaluate(PREVIEW)
        check(f"{name}: a live shape under the knobs follows Sides and Rounding",
              bool(tri and octa and soft) and tri["painted"] and len({tri["pts"], octa["pts"], soft["pts"]}) == 3
              and len(tri["pts"]) > 10,
              f"triangle {bool(tri)}, octagon {bool(octa)}, rounded {bool(soft)}, painted {tri and tri['painted']}")
        cx.close()

    # ---- the size row: Liquify, Smudge and Blur each their own size --------
    # The owner, of Blur: "is there a blur radius adjuster?" All three reached
    # six times the brush size, so the only way to resize one was to resize the
    # pen. A card on each tool's button was mocked beside a row in the tray, and
    # the owner took the tray: "it would make sense to have it in that menu if
    # we are going to have a size slider for other choices too, like liquify,
    # smudge, etc". What each size MOVES is asked of the tools themselves in
    # verify_smudgeblur; this is the row. On a phone, by touch.
    print("\nSIZE ROW [Flip] -- Liquify, Smudge and Blur each have their own size")
    REACH = ("liquify", "smudge", "blur")
    ROW = r"""() => { const row = document.getElementById('reachRow'), tray = document.getElementById('toolTray');
      if (!row) return null;
      const lab = row.querySelector('label'), inp = row.querySelector('input'), out = row.querySelector('output');
      const R = e => e.getBoundingClientRect(), ir = R(inp), cs = getComputedStyle(tray);
      const T = e => { const g = document.createRange(); g.selectNodeContents(e); return g.getBoundingClientRect(); };
      const cells = [...tray.querySelectorAll('.tool-tray-btn')].map(R);
      const at = document.elementFromPoint(ir.left + ir.width / 2, ir.top + ir.height / 2);
      const cell = tray.querySelector('.tool-tray-btn.active span');
      return { shown: getComputedStyle(row).display !== 'none' && row.parentNode === tray, painted: at === inp,
               label: lab.textContent, aria: inp.getAttribute('aria-label'), cell: cell ? cell.textContent : null,
               value: +inp.value, out: out.textContent,
               underCells: cells.length > 0 && R(row).top >= Math.max(...cells.map(c => c.bottom)) - 0.5,
               spans: R(row).width >= 0.9 * (R(tray).width - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight)),
               // Where the WORDS end, not the box: a fixed-width flex label keeps
               // its box and lets the text run on under the slider, and its
               // scrollWidth did not say so (a 58px label passed).
               labelFits: T(lab).right <= ir.left + 0.5,
               outFits: T(out).left >= ir.right - 0.5 && T(out).right <= R(row).right + 0.5 }; }"""
    rc = browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
    rp = rc.new_page()
    browsing.goto(rp, BASE, "/flip")
    rp.wait_for_timeout(700)
    rp.evaluate("() => { window.SkriblHints && window.SkriblHints.hide(); }")

    def tray_with(tool, brush=None):
        # The brush through its own slider's input event; the tray shut first,
        # so every reading is of a tray opened with this tool in hand.
        rp.evaluate("""(a) => { if (a[1] != null) { const r = document.getElementById('size');
            r.value = String(a[1]); r.dispatchEvent(new Event('input', { bubbles: true })); }
          setTool(a[0]); }""", [tool, brush])
        if rp.evaluate("() => !document.getElementById('toolTray').hidden"):
            rp.keyboard.press("Escape")
            rp.wait_for_timeout(250)
        rp.tap("#toolMoreBtn")
        rp.wait_for_timeout(350)
        return rp.evaluate(ROW)

    def slide(v):
        # The row's own input event, the one a drag of the slider sends.
        rp.evaluate("""(v) => { const r = document.getElementById('reachSize'); if (!r) return;
            r.value = String(v); r.dispatchEvent(new Event('input', { bubbles: true })); }""", v)
        rp.wait_for_timeout(100)
        return rp.evaluate(ROW)

    # Absent pieces read as None rather than raising, so a tree without the row
    # reports each check red instead of stopping at the first.
    reach = lambda t: rp.evaluate("(t) => typeof reachFor === 'function' ? reachFor(t) : null", t)
    got = lambda s, k: (s or {}).get(k)
    seen = {t: tray_with(t, brush=13) for t in REACH}
    check("the size row shows under the tools for Liquify, Smudge and Blur, named for each",
          all(s and s["shown"] and s["painted"] and s["underCells"] and s["spans"]
              and s["label"] == f"{s['cell']} size" and s["aria"] == s["label"] for s in seen.values()),
          str({t: s and {k: s[k] for k in ("shown", "painted", "underCells", "spans", "label", "cell")}
               for t, s in seen.items()}))
    others = {t: tray_with(t) for t in ("pen", "eraser", "shape", "select", "fill", "stamp", "artmove")}
    check("...and for no other tool",
          all(s is not None and not s["shown"] for s in others.values()),
          str({t: s and s["shown"] for t, s in others.items()}))
    check("a tool never sized follows the brush, as all three always have",
          got(seen["blur"], "value") == 13 * 12 and got(seen["blur"], "out") == "156px"
          and [reach(t) for t in REACH] == [78, 78, 78],
          f"brush 13: Blur's row reads {got(seen['blur'], 'out')}; they reach {[reach(t) for t in REACH]}, "
          "and six times 13 is 78, a 156px ring")
    tray_with("blur")
    moved = slide(300)
    sm = tray_with("smudge")
    check("moving Blur's size moves Blur alone",
          got(moved, "out") == "300px" and reach("blur") == 150 and reach("smudge") == 78
          and reach("liquify") == 78 and got(sm, "out") == "156px",
          f"Blur's row {got(moved, 'out')}, reach {reach('blur')}; Smudge {reach('smudge')} "
          f"(its row {got(sm, 'out')}), Liquify {reach('liquify')}")
    bl = tray_with("blur", brush=20)
    check("...and once set, the brush no longer moves it",
          reach("blur") == 150 and got(bl, "out") == "300px" and reach("smudge") == 120,
          f"brush 20: Blur reaches {reach('blur')} (its row {got(bl, 'out')}); Smudge, never set, "
          f"reaches {reach('smudge')}")
    rp.keyboard.press("Escape")
    rp.wait_for_timeout(200)
    rp.evaluate("() => setTool('blur')")
    b0, s0 = reach("blur"), rp.evaluate("() => size")
    rp.keyboard.press("]")
    rp.keyboard.press("]")
    b1, s1 = reach("blur"), rp.evaluate("() => size")
    rp.evaluate("() => setTool('pen')")
    rp.keyboard.press("]")
    s2 = rp.evaluate("() => size")
    check("[ and ] size the tool in hand: Blur's own with Blur, the brush with the pen",
          b0 is not None and b1 == b0 + 12 and s1 == s0 and s2 == s0 + 1,
          f"two ] with Blur: Blur {b0} -> {b1}, brush {s0} -> {s1}; one with the pen: brush -> {s2}")
    # The longest name and the widest number, at the narrowest width (three
    # columns below 360) and at an iPhone's. The knobs share a 58px label
    # column, which holds SIDES and does not hold LIQUIFY SIZE.
    for w in (320, 390):
        rp.set_viewport_size({"width": w, "height": 760})
        rp.wait_for_timeout(200)
        fit = {}
        for t in REACH:
            tray_with(t)
            fit[t] = slide(408)
        check(f"at {w} wide each name fits beside its slider, and so does 408px",
              all(f and f["labelFits"] and f["outFits"] and f["spans"] and f["out"] == "408px" for f in fit.values()),
              str({t: f and {k: f[k] for k in ("labelFits", "outFits", "spans", "out")} for t, f in fit.items()}))
    rc.close()

    # ------------------------------------------------------------------
    # THE TRAY'S POINTER IS PART OF ITS OUTLINE, AND THE TRAY FLOATS (the owner,
    # Nov 21, a ring drawn round it on a picture of Flip: "The little V at the
    # bottom disappears with no shadow or border... without the shadow it looks
    # less crisp because background is smoky (on dark theme)"; yes to all three
    # steps of the mock "The Little V"). The pointer was a triangle of the
    # tray's paper with no line of its own, seen only against the soft fall
    # the crisp build took away; and the tray, which rises over the drawing,
    # had been given the one line of a card that lies on a sheet. So, on Flip
    # at a phone's three pixels to one, where the owner saw it, light and dark:
    #   the pointer   a square of the tray's paper turned to a point, the
    #                 paper's own edge along its two lower sides, one screen
    #                 pixel, its middle on the tray's foot over the chevron;
    #   the tray      the paper's ring and the float's shadow (--chip-lift);
    #   AND THE PAINT (a rect is not a paint, nor is a rule): across the
    #                 pointer, 3px under the tray's foot, something stands
    #                 apart from what is beside it; and down through the
    #                 tray's foot something stands apart from the bar below.
    # The floors sit between what it was and what it is, MEASURED: the pointer
    # 1.04 to 1 in light and 1.06 in dark (now 1.48 and 1.66); the foot 1.60
    # and 1.26 (now 2.28 with the float's shadow, and 1.69 with dark's edge
    # at 0.26 where it was 0.12).
    print("\nTRAY — its pointer is part of its outline, and the tray floats (the owner's \"little V\")")
    import io as _io
    import re as _re
    from PIL import Image as _Image
    POINT = r"""() => { const t = document.getElementById('toolTray'), chev = document.getElementById('toolMoreBtn');
      const r = t.getBoundingClientRect(), a = getComputedStyle(t, '::after'), cs = getComputedStyle(t), c = chev.getBoundingClientRect();
      const probe = document.createElement('i');
      probe.style.cssText = 'position:absolute;box-shadow:var(--paper-ring), var(--chip-lift);color:var(--menu-paper-edge);background:var(--menu-paper)';
      t.parentElement.appendChild(probe); const ps = getComputedStyle(probe);
      const want = { shadow: ps.boxShadow, edge: ps.color, paper: ps.backgroundColor }; probe.remove();
      const w = parseFloat(a.width), h = parseFloat(a.height), m = a.transform && a.transform !== 'none' ? new DOMMatrix(a.transform) : null;
      const k = m ? Math.hypot(m.a, m.b) : 1;
      return { foot: r.bottom, left: r.left, width: r.width, chev: c.left + c.width / 2,
               x: r.left + parseFloat(cs.borderLeftWidth) + parseFloat(a.left) + w / 2, y: r.top + parseFloat(cs.borderTopWidth) + parseFloat(a.top) + h / 2,
               size: w * k, turned: m ? Math.round(Math.atan2(m.b, m.a) * 180 / Math.PI) : 0,
               fill: a.backgroundColor, paper: cs.backgroundColor,
               edge: [a.borderBottomColor, a.borderRightColor],
               edgePx: [parseFloat(a.borderBottomWidth) * k * devicePixelRatio, parseFloat(a.borderRightWidth) * k * devicePixelRatio],
               bare: [parseFloat(a.borderTopWidth), parseFloat(a.borderLeftWidth)], shadow: cs.boxShadow, shade: a.boxShadow, want }; }"""

    def _lum(c):
        v = [x / 255 for x in c[:3]]
        v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]

    def _apart(a, b):
        x, y = _lum(a), _lum(b)
        return (max(x, y) + 0.05) / (min(x, y) + 0.05)

    FLOOR = {"light": (1.35, 1.9), "dark": (1.4, 1.5)}     # the pointer; the tray's foot
    for scheme in ("light", "dark"):
        vc = browser.new_context(viewport={"width": 402, "height": 874}, has_touch=True, is_mobile=True,
                                 device_scale_factor=3, color_scheme=scheme, reduced_motion="reduce")
        vc.add_init_script("try { localStorage.setItem('skribl.learncard.note.v1', '1'); } catch (e) {}")
        vp = vc.new_page()
        g, seen = None, {}
        try:
            browsing.goto(vp, BASE, "/flip")
            vp.wait_for_timeout(700)
            vp.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
            vp.tap("#toolMoreBtn")
            vp.wait_for_timeout(600)
            g = vp.evaluate(POINT)
            top = g["foot"] - 12
            im = _Image.open(_io.BytesIO(vp.screenshot(clip={"x": 0, "y": top, "width": 402, "height": 36}, animations="disabled"))).convert("RGB")
            D = 3
            at = lambda x, y: im.getpixel((min(im.width - 1, max(0, round(x * D))), min(im.height - 1, max(0, round((y - top) * D)))))  # noqa: E731
            beside = at(g["x"] - 20, g["foot"] + 2)
            seen["pointer"] = max(_apart(im.getpixel((px, round((g["foot"] + 3 - top) * D))), beside)
                                  for px in range(round((g["x"] - 10) * D), round((g["x"] + 10) * D) + 1))
            far = g["left"] + (40 if g["x"] > g["left"] + g["width"] / 2 else g["width"] - 40)
            bar = at(far, g["foot"] + 20)
            seen["foot"] = max(_apart(im.getpixel((round(far * D), py)), bar)
                               for py in range(round((g["foot"] - 3 - top) * D), round((g["foot"] + 10 - top) * D)))
        except Exception as exc:  # noqa: BLE001 -- a tray that cannot be opened is these rows' red, never a stop
            seen["stopped"] = str(exc).splitlines()[0][:160]
        vc.close()
        g = g or {}
        check(f"Flip, {scheme}: the tray's pointer is a square of its paper turned to a point (10px, 45 degrees), its middle"
              " on the tray's foot and over the chevron",
              bool(g) and g["fill"] == g["paper"] == g["want"]["paper"] and abs(g["size"] - 10) <= 0.5 and g["turned"] == 45
              and abs(g["x"] - g["chev"]) <= 1.5 and abs(g["y"] - g["foot"]) <= 1,
              f"{ {k: g.get(k) for k in ('fill', 'paper', 'size', 'turned', 'x', 'chev', 'y', 'foot')} }; {seen.get('stopped', '')}")
        # IN LIGHT THE FLOAT'S LINE OF SHADE RUNS ON UNDER THE POINTER: the tray's foot has it (--chip-lift's first
        # layer), so the pointer has it too, the same colour, no blur; in dark the float has no such line, and the
        # pointer none. It is said on the three pops, not among the theme's tokens (the link player carries those).
        shade = (g or {}).get("shade") or "none"
        ink = _re.match(r"rgba?\([^)]*\)", shade)
        check(f"Flip, {scheme}: ...and it wears the paper's own edge along its two lower sides, one screen pixel, none along"
              " the two that lie inside the tray; "
              + ("the float's own line of shade runs on under it, in the float's colour and with no blur"
                 if scheme == "light" else "and no line of shade under it, as dark's float has none"),
              bool(g) and g["edge"] == [g["want"]["edge"]] * 2 and all(0.9 <= w <= 1.1 for w in g["edgePx"]) and g["bare"] == [0, 0]
              and ((ink is not None and ink.group(0) in g["want"]["shadow"] and shade.endswith(" 0px 0px")) if scheme == "light"
                   else shade == "none"),
              f"edge {g.get('edge')} for {(g.get('want') or {}).get('edge')}; screen pixels {g.get('edgePx')}; inside {g.get('bare')};"
              f" shade {shade}")
        check(f"Flip, {scheme}: ...and the tray, which rises over the drawing, wears the paper's ring and the float's shadow"
              " (--chip-lift), not a card's one line",
              bool(g) and g["shadow"] == g["want"]["shadow"] and g["shadow"] != "none",
              f"{g.get('shadow')} for {(g.get('want') or {}).get('shadow')}")
        lo_p, lo_f = FLOOR[scheme]
        check(f"Flip, {scheme}: ...as painted on a phone at three pixels to one: across the pointer something stands"
              f" {lo_p} to 1 or more apart from what is beside it, and through the tray's foot {lo_f} to 1 or more apart"
              " from the bar below",
              seen.get("pointer", 0) >= lo_p and seen.get("foot", 0) >= lo_f,
              f"the pointer {seen.get('pointer', 0):.2f}, the foot {seen.get('foot', 0):.2f}; {seen.get('stopped', '')}")

    browser.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(n for _, n in bad)))
sys.exit(1 if bad else 0)
