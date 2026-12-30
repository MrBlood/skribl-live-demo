"""Pad and Flip must agree about the controls they share.

WHY THIS EXISTS. The two editors drive the SAME shared partials with
independent controllers — app.js (~6.9k lines) and flip.js (~2.9k) each
implement the eyedropper, colours, smoothing, photo and music controls. Most
bugs in recent sessions were one surface carrying a fix the other lacked, and
nothing failed when they drifted, because every suite drives ONE surface:
verify_review's 277 assertions never load Pad at all, and verify_ux hits Flip
twelve times against Pad's two.

The problem was never that there are two implementations. It is that they drift
and nobody notices. This suite makes drift fail.

WHY A MAP AND NOT AN ID DIFF. The same control has different ids on each
surface — undo is #undoBtn on Pad and #undo on Flip, brush size is
#brushSizeRange against #size — so comparing id sets reports noise and misses
the real divergence. CONTROLS below names each control ONCE and records where
it lives on each surface. That map is also the extraction plan: every row is a
controller boundary, and this suite is the acceptance test for moving it.

A row with a None selector is a DELIBERATE difference, annotated with why. Pad
and Flip should not converge on one interface — Pad is meant to be immediate,
Flip is meant to be an animation tool — so the point is that differences are
declared rather than accidental.
"""
import base64
import math
import os
import struct
import sys
import zlib
from assertions import make_check
import browsing
import waits

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
results = []


check = make_check(results, detail_on_pass=False)


def summarise_and_exit():
    bad = [r for r in results if not r[0]]
    print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
          + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
    sys.exit(1 if bad else 0)


try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("SKIP: playwright is not installed")
    sys.exit(0)

# canonical name -> (pad selector, flip selector, note)
CONTROLS = [
    # --- drawing tools ----------------------------------------------------
    ("pen tool",           "#penToolBtn",      "#penToolBtn",     ""),
    ("eraser tool",        "#eraserToolBtn",   "#eraserToolBtn",  ""),
    ("undo",               "#undoBtn",         "#undo",           ""),
    ("redo",               "#redoBtn",         "#redo",           ""),
    # --- colour -----------------------------------------------------------
    # Both editors open the draw drawer from the PEN, tapped again; Photo and
    # Music are the two tabs of the one Media button (owner's dock redesign,
    # which took Flip's colour ring, Image and Music buttons the same way).
    ("open draw drawer",   "#penToolBtn",      "#penToolBtn",     ""),
    ("colour swatches",    "#colorGroup",      "#colorGroup",     ""),
    ("recent colours",     "#recentColors",    "#recentColors",   ""),
    ("recent colours row", "#recentRow",       "#recentRow",      ""),
    ("eyedropper",         "#eyedropperBtn",   "#eyedropperBtn",  ""),
    ("recolor",            "#recolorBtn",      "#recolorBtn",     ""),
    ("background swatches", "#bgGroup",        "#bgGroup",        ""),
    # --- brush ------------------------------------------------------------
    # DECLARED, and pinned here so it cannot drift further. The partial's own
    # header records it — Pad 1-30 default 5, Flip 2-34 default 7 — but records
    # only THAT they differ, not why. Pinned as characterization: if someone
    # decides they should match, this line is where the decision gets made.
    ("brush size input",   "#brushSizeRange",  "#size",           "@range-differs"),
    ("brush size readout", "#brushSizeVal",    "#sizeVal",        ""),
    ("smoothing control",  "#smoothSeg",       "#smoothSeg",      ""),
    # --- media ------------------------------------------------------------
    ("open photo drawer",  "#mediaTabPhoto",   "#mediaTabPhoto",  ""),
    ("photo file input",   "#photoInput",      "#imageInput",     ""),
    ("photo fit control",  "#photoFitGroup",   "#photoFitGroup",  ""),
    ("reset photo",        "#resetPhotoBtn",   "#resetPhotoBtn",  ""),
    ("open music drawer",  "#mediaTabMusic",   "#mediaTabMusic",  ""),
    ("music timeline",     "#musicTlCanvas",   "#musicTlCanvas",  ""),
    ("music loop start",   "#tlStart",         "#tlStart",        ""),
    ("music loop end",     "#tlEnd",           "#tlEnd",          ""),
    ("music drawer's doors", "#musicDoors",    "#musicDoors",     ""),
    # --- canvas / system --------------------------------------------------
    ("canvas size control", "#canvasSeg",      "#canvasSeg",      ""),
    ("first-use hints",    "#hintSeg",         "#hintSeg",        ""),
    ("help cards switch",  "#cardSeg",         "#cardSeg",        ""),
    ("zoom in",            "#zoomInBtn",       "#zoomInBtn",      ""),
    ("zoom out",           "#zoomOutBtn",      "#zoomOutBtn",     ""),
    ("zoom readout",       "#zoomVal",         "#zoomVal",        ""),
    ("clear",              "#clearDrawerBtn",  "#clear",          ""),
    ("undo a clear",       "#clearUndoBtn",    "#clearUndo",      ""),
    ("help drawer",        "#helpDrawer",      "#helpDrawer",     ""),
    ("report a problem",   "#reportSheet",     "#reportSheet",    ""),
    # Your Skribls left both editors in v304: it is the profile page (/library),
    # reached from a menu row on each. Same row on both, so parity holds.
    ("your skribls",       "#postedItem",      "#miPosted",       ""),
    # The empty canvas's words, and Blooby with his pen above them, on both.
    ("empty-canvas hint",  "#canvasEmptyHint", "#flipEmptyHint",  ""),
    # --- declared differences ---------------------------------------------
    ("page filmstrip",     None,               "#strip",
     "Flip only: pages are what make it an animation tool."),
    ("page grid overlay",  None,               "#gridBtn",
     "Flip only: alignment across pages is a Flip problem."),
]

# Controls where the OPTIONS are the same feature on both surfaces. Everything
# else may legitimately differ in content.
SAME_OPTIONS = {"smoothing control", "canvas size control", "first-use hints",
                "photo fit control"}


def open_via(pg_, opener, settle=350):
    """Click a Flip opener, or reach a Pad drawer the way the Pad's bar does now:
    "@pad:draw" is the pen tapped again, "@pad:photo" / "@pad:music" are Media
    and its tab (harness/browsing.py pad_drawer)."""
    if opener.startswith("@pad:"):
        browsing.pad_drawer(pg_, opener[5:], settle=settle)
    else:
        pg_.click(opener)
        pg_.wait_for_timeout(settle)


def _read_static(name):
    """Read a client source file. Used by the few assertions that must check a
    source-level fact — that a duplicated constant is GONE — which no amount of
    driving the page can show, because the surviving copy would agree until the
    day someone changes one of them."""
    return open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                             "skribl", "static", name), encoding="utf-8").read()


def png_bytes(w=8, h=8):
    """A real 8x8 PNG. Generated rather than shipped as a fixture: the suite
    stays self-contained, and a binary blob in the tree is one more thing
    SHA256SUMS has to carry and nobody can read."""
    rows = b""
    for y in range(h):
        rows += b"\x00" + bytes(v for x in range(w)
                                for v in ((x * 30) % 256, (y * 30) % 256, 128))

    def chunk(tag, data):
        c = tag + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xffffffff)

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def wav_bytes(seconds=1.0, rate=8000):
    """A real one-second 440Hz WAV, so the music path actually DECODES rather
    than being handed something the AudioContext rejects."""
    n = int(seconds * rate)
    frames = b"".join(struct.pack("<h", int(12000 * math.sin(2 * math.pi * 440 * i / rate)))
                      for i in range(n))
    return (b"RIFF" + struct.pack("<I", 36 + len(frames)) + b"WAVEfmt "
            + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16)
            + b"data" + struct.pack("<I", len(frames)) + frames)

EXISTS = """(sel) => { const e = document.querySelector(sel);
  return e ? { found: true, tag: e.tagName.toLowerCase(),
               type: e.getAttribute('type') || '',
               min: e.getAttribute('min') || '', max: e.getAttribute('max') || '',
               step: e.getAttribute('step') || '',
               opts: [...e.querySelectorAll('button')].map(b => b.textContent.trim()).join('|'),
               accept: e.getAttribute('accept') || '' }
            : { found: false }; }"""

with sync_playwright() as p:
    b = waits.instrument(p.chromium.launch())
    surf = {}
    errs = {"pad": [], "flip": []}
    for name, path in (("pad", "/skribl-pad"), ("flip", "/flip")):
        pg = b.new_page(viewport={"width": 900, "height": 1100})
        pg.on("pageerror", lambda e, n=name: errs[n].append(str(e)))
        pg.goto(BASE + path)
        pg.wait_for_timeout(1500)
        surf[name] = pg
    pad, flip = surf["pad"], surf["flip"]

    print("PARITY — every shared control is present on both surfaces")
    for label, psel, fsel, note in CONTROLS:
        if psel is None or fsel is None:
            present = (flip if psel is None else pad).evaluate(
                EXISTS, fsel if psel is None else psel)["found"]
            check(f"{label} — declared {'Flip' if psel is None else 'Pad'}-only", present, note)
            other = (pad if psel is None else flip).evaluate(
                EXISTS, fsel or psel)["found"] if (fsel or psel) else False
            continue
        pi = pad.evaluate(EXISTS, psel)
        fi = flip.evaluate(EXISTS, fsel)
        check(f"{label} exists on both", pi["found"] and fi["found"],
              f"pad {psel}={pi['found']}, flip {fsel}={fi['found']}")

    print("\nPARITY — shared controls offer the same choices")
    for label, psel, fsel, note in CONTROLS:
        if psel is None or fsel is None:
            continue
        pi, fi = pad.evaluate(EXISTS, psel), flip.evaluate(EXISTS, fsel)
        if not (pi["found"] and fi["found"]):
            continue
        # Only controls whose CHOICES are the same feature on both surfaces.
        # Help and Report contain per-surface prose, and asserting that Pad's
        # help text matches Flip's would demand the two surfaces stop being
        # different, which is the opposite of the goal.
        if label in SAME_OPTIONS and (pi["opts"] or fi["opts"]):
            check(f"{label} offers the same options",
                  pi["opts"] == fi["opts"],
                  f"pad [{pi['opts']}] against flip [{fi['opts']}]")
        if pi["type"] == "range" or fi["type"] == "range":
            if note == "@range-differs":
                check(f"{label} still spans its declared per-surface range",
                      (pi["min"], pi["max"]) == ("1", "30")
                      and (fi["min"], fi["max"]) == ("2", "34"),
                      f"pad {pi['min']}-{pi['max']}, flip {fi['min']}-{fi['max']} "
                      "— declared in _skribl_draw_drawer.html; update both together")
            else:
                check(f"{label} spans the same range",
                      (pi["min"], pi["max"], pi["step"]) == (fi["min"], fi["max"], fi["step"]),
                      f"pad {pi['min']}-{pi['max']} step {pi['step']} against "
                      f"flip {fi['min']}-{fi['max']} step {fi['step']}")
        if pi["accept"] or fi["accept"]:
            check(f"{label} accepts the same file types",
                  pi["accept"] == fi["accept"],
                  "a format one surface takes and the other refuses is drift a "
                  "user meets as a broken upload")

    # ---- behaviour ---------------------------------------------------------
    # Structure parity says the controls are both THERE. An extraction has to
    # preserve what they DO, and that is where two independent implementations
    # actually diverge. Everything below drives the same user action on both
    # surfaces and compares the outcome, not the code.
    print("\nPARITY — the shared draw drawer behaves the same")
    browsing.pad_drawer(pad, "draw")
    browsing.pad_drawer(flip, "draw")
    pad.wait_for_timeout(400)
    flip.wait_for_timeout(400)

    # Its boxes, not .hidden: an author `display` beats the UA [hidden] rule,
    # which is how a bar stayed on screen for four versions while reporting
    # hidden === true. (And not offsetParent, which a drawer beside the drawing
    # has none of: this window is now tall enough for a tall drawing on the Pad,
    # which leaves room for the drawer at its side.)
    shown = "() => { const e = document.getElementById('drawPanel');" \
            " return !!e && e.getClientRects().length > 0; }"
    check("the draw drawer opens on both",
          pad.evaluate(shown) and flip.evaluate(shown),
          f"pad={pad.evaluate(shown)}, flip={flip.evaluate(shown)}")

    # Exactly one. `classList.toggle(name, undefined)` TOGGLES rather than
    # setting, which once left two swatches looking selected at the same time.
    sel = "() => document.querySelectorAll('#colorGroup .color-dot.active').length"
    ps, fs = pad.evaluate(sel), flip.evaluate(sel)
    check("exactly one colour reads as selected on both", ps == 1 and fs == 1,
          f"pad {ps} selected, flip {fs}")

    # Recent colours: same cap, same ordering, same de-duplication — three
    # things two independent implementations can each get right differently.
    feed = """(n) => { const hexes = ['#112233','#223344','#334455','#445566',
                                      '#556677','#667788','#778899','#8899aa'];
        hexes.slice(0, n).forEach(h => addRecent(h));
        return { count: recentColors.length, first: recentColors[0] || '' }; }"""
    pr, fr = pad.evaluate(feed, 8), flip.evaluate(feed, 8)
    check("recent colours keep the same number on both",
          pr["count"] == fr["count"],
          f"pad keeps {pr['count']}, flip keeps {fr['count']} — a cap that "
          "differs by surface is drift a user meets as a vanishing colour")
    check("and put the most recent first on both",
          pr["first"] == fr["first"],
          f"pad {pr['first']!r}, flip {fr['first']!r}")

    dedupe = "() => { addRecent('#abcdef'); const before = recentColors.length;" \
             " addRecent('#abcdef'); return [before, recentColors.length]; }"
    pd, fd = pad.evaluate(dedupe), flip.evaluate(dedupe)
    check("re-using a colour does not duplicate it, on either surface",
          pd[0] == pd[1] and fd[0] == fd[1],
          f"pad {pd}, flip {fd}")

    # Found by reading the two implementations side by side, which the
    # assertions above did not reach: Pad validated and lower-cased, Flip did
    # neither; Pad labelled swatches for screen readers, Flip set only a title.
    # Checks CONTENTS, not length: once the list is full at six, adding three
    # invalid entries leaves the length unchanged whether they were rejected or
    # stored, so a length assertion here passes without testing anything.
    junk = """() => { addRecent('nonsense'); addRecent('#GGGGGG'); addRecent('');
        return recentColors.filter(c => !/^#[0-9a-f]{6}$/i.test(c)); }"""
    pj, fj = pad.evaluate(junk), flip.evaluate(junk)
    check("neither surface stores a colour that is not a colour",
          pj == [] and fj == [],
          f"pad kept {pj}, flip kept {fj} — an unvalidated entry renders as a "
          "transparent swatch that sets the pen to nothing")

    casing = """() => { addRecent('#AABBCC'); return recentColors[0]; }"""
    pc2, fc2 = pad.evaluate(casing), flip.evaluate(casing)
    check("both normalise casing, so the same colour cannot appear twice",
          pc2 == fc2 == "#aabbcc", f"pad {pc2!r}, flip {fc2!r}")

    labelled = """() => { const b = document.querySelector('#recentColors .recent-swatch');
        return !!b && !!b.getAttribute('aria-label'); }"""
    pl, fl = pad.evaluate(labelled), flip.evaluate(labelled)
    check("recent swatches are labelled for screen readers on both",
          pl and fl, f"pad={pl}, flip={fl} — a title attribute is not an "
          "accessible name on a touch device")

    # Found by reading the two setters side by side: Pad validated and
    # lower-cased, Flip accepted any string — so setColor('nonsense') made the
    # pen a colour the canvas cannot paint with, and '#FF0000' did not match the
    # '#ff0000' swatch it IS.
    setc = """(hex) => { const fn = (typeof setPenColor === 'function') ? setPenColor : setColor;
        const before = color; fn(hex); return [before, color]; }"""
    for bad in ("nonsense", "#GGGGGG", "", "#12345"):
        pb, fb = pad.evaluate(setc, bad), flip.evaluate(setc, bad)
        check(f"neither surface accepts {bad or '(empty)'!r} as a colour",
              pb[0] == pb[1] and fb[0] == fb[1],
              f"pad {pb}, flip {fb} — an invalid pen colour paints nothing and "
              "is only noticed when a stroke fails to appear")

    pu, fu = pad.evaluate(setc, "#AABBCC"), flip.evaluate(setc, "#AABBCC")
    check("both normalise the case of an accepted colour",
          pu[1] == fu[1] == "#aabbcc", f"pad {pu[1]!r}, flip {fu[1]!r}")

    sel_after = "() => document.querySelectorAll('#colorGroup .color-dot.active').length"
    check("and still exactly one swatch reads as selected on both",
          pad.evaluate(sel_after) <= 1 and flip.evaluate(sel_after) <= 1,
          f"pad {pad.evaluate(sel_after)}, flip {flip.evaluate(sel_after)}")

    print("\nPARITY — colour selection runs through ONE shared implementation")
    # WHY THIS SECTION EXISTS, given the section above already passes.
    #
    # Everything above asserts that the two surfaces BEHAVE alike: they reject
    # the same junk, normalise the same casing, ring exactly one swatch. Every
    # one of those assertions would still pass if someone deleted
    # lib/colorselect.js and pasted the logic back into app.js and flip.js —
    # which is precisely the state the extraction was done to end, and
    # precisely the state that produced the original bug. Behavioural parity is
    # a snapshot; it says the copies agree TODAY, not that there is one copy.
    #
    # So this section asserts the extraction itself: one module, loaded by
    # both, and actually ON the path each editor's setter takes. The module
    # entered the archive unreviewed and was covered only by verify_ux.py,
    # which greps its source text and drives the swatch state — neither of
    # which notices a surface quietly re-inlining its own copy.
    lib_api = ("() => window.SkriblColorSelect ? Object.keys("
               "window.SkriblColorSelect).filter(k => typeof "
               "window.SkriblColorSelect[k] === 'function').sort() : null")
    pa, fa = pad.evaluate(lib_api), flip.evaluate(lib_api)
    check("the shared colour selector is loaded on both surfaces",
          pa == fa == ["apply", "normalise"],
          f"pad {pa}, flip {fa} — both setters are guarded with "
          "`window.SkriblColorSelect &&`, so a module that fails to load does "
          "not throw: colour selection silently stops working instead")

    # The ?v= is a content hash of the file, so equal query strings mean the
    # two surfaces are served the same BYTES, not merely the same path. A fork
    # that copied the file to a second name would still satisfy a path check.
    src_of = ("() => [...document.querySelectorAll('script[src]')]"
              ".map(s => s.getAttribute('src'))"
              ".filter(s => s && s.indexOf('colorselect') !== -1)")
    psrc, fsrc = pad.evaluate(src_of), flip.evaluate(src_of)
    check("and both load it from one URL, content hash included",
          len(psrc) == 1 and psrc == fsrc,
          f"pad {psrc}, flip {fsrc} — two URLs is two files, and two files "
          "drift; the ?v= is a hash of the contents, so it differs the moment "
          "the copies do")

    # Function source text is the cheapest available proof that these are the
    # same implementation rather than two that currently agree.
    fn_src = ("() => window.SkriblColorSelect ? String("
              "window.SkriblColorSelect.apply) + String("
              "window.SkriblColorSelect.normalise) : ''")
    check("and it is the same implementation on both, not two that agree",
          pad.evaluate(fn_src) == flip.evaluate(fn_src) != "",
          "identical behaviour from two sources is a coincidence with an "
          "expiry date")

    # The contract, asserted directly on the module rather than through a
    # surface, so a caller that stops using it cannot mask a regression here.
    norm = ("() => ['#AABBCC', '  #aabbcc  ', '#abc', 'nonsense', '', "
            "'#GGGGGG', null].map(v => window.SkriblColorSelect.normalise(v))")
    want = ["#aabbcc", "#aabbcc", None, None, None, None, None]
    pn, fn = pad.evaluate(norm), flip.evaluate(norm)
    check("normalise agrees with itself on both surfaces",
          pn == fn == want, f"pad {pn}, flip {fn}")

    # `matched` is not decoration: Pad feeds recents on `!matched`, so a module
    # that reported every colour as matched would silently stop recording
    # custom colours — a failure with no error and no visible cause.
    contract = """(preset) => {
        const g = document.getElementById('colorGroup');
        const S = window.SkriblColorSelect;
        const hit = S.apply(g, preset.toUpperCase());
        const custom = S.apply(g, '#0b0c0d');
        return { hitHex: hit && hit.hex, hitMatched: !!(hit && hit.matched),
                 customHex: custom && custom.hex,
                 customMatched: !!(custom && custom.matched) }; }"""
    # THE PALETTE IS ONE LIST NOW. It was two: seven <button>s in the drawer
    # partial for Pad and a COLORS array at the top of flip.js for Flip, the
    # same hexes in the same order kept in step by hand, with nothing comparing
    # them. The failure mode of forgetting one is not an error — it is two
    # editors quietly offering different colours, which nobody notices until
    # someone switches surfaces mid-drawing. Both build from lib/palette.js,
    # and this is what says so.
    read_dots = ("() => [...document.querySelectorAll("
                 "'#colorGroup .color-dot[data-color]')].map(d => d.dataset.color)")
    presets = pad.evaluate(read_dots)
    fpresets = flip.evaluate(read_dots)
    check("both surfaces offer the same pen palette, in the same order",
          presets == fpresets and len(presets) >= 5,
          f"pad {presets} vs flip {fpresets}")
    lib = pad.evaluate("() => (window.SkriblPalette && window.SkriblPalette.hexes) || null")
    check("...and both build it from lib/palette.js rather than their own copy",
          lib is not None and lib == presets,
          f"lib {lib} vs rendered {presets} — a second copy of the list is the "
          f"thing this replaced")
    # Every swatch needs a name a screen reader can say. Flip used to label its
    # dots with the raw hex, because it built them itself and had nothing else
    # to hand: "#ff48b0" is not a colour anyone recognises being read aloud.
    labels = pad.evaluate("() => [...document.querySelectorAll("
                          "'#colorGroup .color-dot[data-color]')]"
                          ".map(d => d.getAttribute('aria-label') || '')")
    check("every swatch is named, not just hexed",
          labels and all(l and not l.startswith("#") for l in labels),
          f"{labels}")
    preset0 = presets[0] if presets else "#ffffff"
    pcon, fcon = pad.evaluate(contract, preset0), flip.evaluate(contract, preset0)
    check("apply reports a preset as matched and a custom colour as not",
          pcon == fcon and pcon["hitMatched"] and not pcon["customMatched"]
          and pcon["hitHex"] == preset0.lower()
          and pcon["customHex"] == "#0b0c0d",
          f"pad {pcon}, flip {fcon} — Pad decides whether to remember a colour "
          "from `matched`, so getting this wrong loses recents silently")

    # Refusing must leave the swatches ALONE. A half-applied selection — ring
    # cleared, colour not set — is worse than refusing outright, because the
    # user sees no selected colour and nothing explains why.
    untouched = """() => {
        const g = document.getElementById('colorGroup');
        const before = [...g.querySelectorAll('.color-dot.active')]
                         .map(d => d.dataset.color || '(custom)');
        const r = window.SkriblColorSelect.apply(g, 'nonsense');
        const after = [...g.querySelectorAll('.color-dot.active')]
                        .map(d => d.dataset.color || '(custom)');
        return { refused: r === null, same: before.join() === after.join(),
                 before: before, after: after }; }"""
    pu2, fu2 = pad.evaluate(untouched), flip.evaluate(untouched)
    check("an invalid colour is refused without disturbing the swatches",
          pu2["refused"] and pu2["same"] and fu2["refused"] and fu2["same"],
          f"pad {pu2}, flip {fu2}")

    # Strictly one, not `<= 1`: zero active swatches passes a `<= 1` check and
    # is its own bug — the state the custom-swatch toggle produced.
    exactly_one = """(preset) => {
        window.SkriblColorSelect.apply(
            document.getElementById('colorGroup'), preset);
        return document.querySelectorAll(
            '#colorGroup .color-dot.active').length; }"""
    pe, fe = pad.evaluate(exactly_one, preset0), flip.evaluate(exactly_one, preset0)
    check("applying a preset leaves exactly one swatch active on both",
          pe == fe == 1, f"pad {pe}, flip {fe} — zero would satisfy `<= 1`")

    # THE ROUTING ASSERTION. This is the one that fails if a surface re-inlines
    # its own copy: everything else here tests the module, and a module can sit
    # in the tree, load correctly and pass all of it while no editor calls it.
    # The spy delegates to the original and is restored in a `finally`, so the
    # surface is left exactly as it was found.
    spy = """(hex) => {
        const S = window.SkriblColorSelect;
        const orig = S.apply;
        let calls = 0;
        S.apply = function () { calls++; return orig.apply(this, arguments); };
        try {
            const fn = (typeof setPenColor === 'function') ? setPenColor : setColor;
            fn(hex);
        } finally { S.apply = orig; }
        return calls; }"""
    for _pg, _name in ((pad, "Pad"), (flip, "Flip")):
        _before = _pg.evaluate("() => color")
        _calls = _pg.evaluate(spy, preset0)
        check(f"{_name}'s colour setter delegates to the shared module",
              _calls == 1,
              f"the setter called it {_calls} times — a surface with its own "
              "copy passes every behavioural assertion above and drifts anyway")
        # Restore the pen colour so later sections see the state they expect.
        _pg.evaluate("(hex) => { const fn = (typeof setPenColor === 'function')"
                     " ? setPenColor : setColor; fn(hex); }", _before)

    print("\nPARITY — photo fit geometry comes from ONE shared implementation")
    # WHY. Pad drew the background photo with drawPhotoFitted, Flip computed it
    # with photoRect, and the PLAYER used Pad's copy — three call sites, two
    # implementations. They agreed on cover and contain and disagreed on the
    # third mode's NAME: the shared partial carried
    #   data-fit="{{ 'fill' if kind == 'flip' else 'stretch' }}"
    # because the markup had been bent to fit two controller vocabularies.
    #
    # THE BUG THAT FOUND. flip.js posts fit:(photoFit==='fill'?'stretch':fit),
    # so 'stretch' is what the player and the database see — but Flip's restore
    # whitelist was ['cover','contain','fill'], and photoRect special-cased only
    # 'fill'. Flip could not read the value Flip writes: a 'stretch' rendered as
    # COVER, with no fit button active. Measured before the extraction, on a
    # 100x50 image: fit='stretch' gave [-204,0,1224,612], byte-identical to
    # cover, where 'fill' gave [0,0,816,612].
    fit_lib = ("() => window.SkriblPhotoFit ? Object.keys(window.SkriblPhotoFit)"
               ".filter(k => typeof window.SkriblPhotoFit[k] === 'function').sort() : null")
    pfl, ffl = pad.evaluate(fit_lib), flip.evaluate(fit_lib)
    check("the shared photo-fit module is loaded on both surfaces",
          pfl == ffl == ["normalise", "rect"], f"pad {pfl}, flip {ffl}")

    fit_src = ("() => window.SkriblPhotoFit ? String(window.SkriblPhotoFit.rect)"
               " + String(window.SkriblPhotoFit.normalise) : ''")
    check("and it is the same implementation on both, not two that agree",
          pad.evaluate(fit_src) == flip.evaluate(fit_src) != "",
          "the two copies agreed on cover and contain and diverged on the third")

    # The geometry itself, compared surface to surface across every mode. This
    # is the assertion that would have caught the original divergence.
    geom = """(a) => { const r = window.SkriblPhotoFit.rect(a.iw, a.ih, a.cw, a.ch,
        { fit: a.fit, offX: a.ox, offY: a.oy, zoom: a.z });
        return [r.x, r.y, r.w, r.h]; }"""
    for _fit in ("cover", "contain", "stretch"):
        _a = {"iw": 100, "ih": 50, "cw": 816, "ch": 612,
              "fit": _fit, "ox": 0.25, "oy": 0.75, "z": 1.5}
        _p, _f = pad.evaluate(geom, _a), flip.evaluate(geom, _a)
        check(f"both surfaces place a {_fit} photo identically", _p == _f,
              f"pad {_p}, flip {_f} — the same photo in the same post must not "
              "land in two places depending on which editor drew it")

    # 'fill' is Flip's local spelling of 'stretch'. They must be one mode, not
    # two: the third button is data-fit='fill' on Flip and 'stretch' on Pad.
    _alias = {"iw": 100, "ih": 50, "cw": 816, "ch": 612, "ox": 0.5, "oy": 0.5, "z": 1}
    _s = flip.evaluate(geom, dict(_alias, fit="stretch"))
    _fl = flip.evaluate(geom, dict(_alias, fit="fill"))
    _cv = flip.evaluate(geom, dict(_alias, fit="cover"))
    check("'fill' and 'stretch' are one mode, not two",
          _s == _fl and _s != _cv,
          f"stretch {_s}, fill {_fl}, cover {_cv} — Flip posts 'stretch' and "
          "used to read it back as cover, silently changing the image on reload")

    check("an unknown fit degrades to cover rather than to nothing",
          pad.evaluate(geom, dict(_alias, fit="wat")) == _cv
          and flip.evaluate(geom, dict(_alias, fit="wat")) == _cv,
          "both surfaces already defaulted to cover; that must not change")

    # Degenerate input must not produce NaN coordinates: a zero-width image is
    # not a reason to draw at a position nobody can debug.
    _nan = ("(a) => { const r = window.SkriblPhotoFit.rect(a.iw, a.ih, a.cw, a.ch, {fit:'cover'});"
            " return [r.x, r.y, r.w, r.h].every(v => Number.isFinite(v)); }")
    for _bad in ({"iw": 0, "ih": 50, "cw": 816, "ch": 612},
                 {"iw": 100, "ih": 50, "cw": 0, "ch": 0}):
        check(f"a degenerate size still yields finite coordinates {_bad['iw']}x{_bad['ih']}",
              pad.evaluate(_nan, _bad) and flip.evaluate(_nan, _bad),
              "NaN in a drawImage call paints nothing and reports no error")

    # ROUTING. As with colorselect, everything above tests the MODULE, and a
    # module can sit in the tree passing all of it while no surface calls it.
    fit_spy = """() => {
        const S = window.SkriblPhotoFit;
        const orig = S.rect;
        let calls = 0;
        S.rect = function () { calls++; return orig.apply(this, arguments); };
        try { photoRect(100, 50); } catch (e) { /* Pad has no photoRect */ }
        finally { S.rect = orig; }
        return calls; }"""
    check("Flip's photoRect delegates to the shared module",
          flip.evaluate(fit_spy) == 1,
          "a surface with its own copy of the geometry passes every assertion "
          "above and drifts anyway")

    print("\nPARITY — loop trim obeys ONE clamp rule and ONE cap")
    # WHY. The 20-second cap was a NAMED CONSTANT on Flip (MAX_LOOP_SECONDS,
    # nine uses) and a BARE 20 on Pad, eight times, with no constant in the
    # file. Changing it meant one edit on one surface and eight on the other,
    # and nothing failed if the second was missed — the surfaces would simply
    # have allowed different loop lengths.
    #
    # THE DRIFT THAT FOUND. Flip re-clamped the cap inside updateTrimUI, with a
    # comment calling it "the single choke point ... so the <=20s invariant
    # can't be bypassed". Pad had no such line: it enforced the cap in its drag
    # and nudge paths ONLY, so a loop arriving any other way — a load, a draft
    # restore, a re-add — kept whatever length it came with. Measured: a 60s
    # loop through updateTrimUI stayed 60s on Pad and became 20s on Flip.
    #
    # TEN MINUTES NOW, not twenty seconds: a stretch may be a whole song (the
    # owner's "All yes", Dec 22). What Skribl picks and Beats set are a loop's
    # length still (LOOP_SECONDS), and the rule here is the same one.
    trim_lib = ("() => window.SkriblLoopTrim ? [window.SkriblLoopTrim.MAX_LOOP_SECONDS,"
                " window.SkriblLoopTrim.MIN_LOOP_SECONDS, window.SkriblLoopTrim.LOOP_SECONDS] : null")
    pt, ft = pad.evaluate(trim_lib), flip.evaluate(trim_lib)
    check("both surfaces read the loop bounds from one shared module",
          pt == ft == [600, 0.5, 20], f"pad {pt}, flip {ft}")

    check("and neither still carries a hardcoded cap in its trim paths",
          not any("trimEnd - trimStart > 20" in _src or "trimEnd-trimStart>20" in _src
                  for _src in (_read_static("app.js"), _read_static("flip.js"))),
          "a magic number in one surface and a constant in the other is how "
          "the two came to allow different loop lengths")

    # The clamp rule itself, compared surface to surface. Both modes, both
    # handles, including the over-cap case that is the whole point.
    clamp = """(a) => { const r = window.SkriblLoopTrim.setHandle(
        { start: a.s, end: a.e, duration: a.d }, a.w, a.t, a.m);
        return [r.start, r.end]; }"""
    for _mode in ("constrain", "slide"):
        for _w in ("start", "end"):
            _a = {"s": 5, "e": 300, "d": 1200, "w": _w, "t": 0 if _w == "start" else 900,
                  "m": _mode}
            _p, _f = pad.evaluate(clamp, _a), flip.evaluate(clamp, _a)
            check(f"both clamp a {_mode} drag of the {_w} handle identically",
                  _p == _f and round(_p[1] - _p[0], 6) <= 600 and (_w == "start" or round(_p[1] - _p[0], 6) == 600),
                  f"pad {_p}, flip {_f}")

    # The two modes must actually DIFFER, or the parameter is decoration and
    # the call sites have quietly converged on one behaviour.
    _over = {"s": 0, "e": 700, "d": 1200, "w": "start", "t": 0}
    _c = pad.evaluate(clamp, dict(_over, m="constrain"))
    _s2 = pad.evaluate(clamp, dict(_over, m="slide"))
    check("'constrain' holds the far end still and 'slide' moves it",
          _c[1] == 700 and _s2[1] == 600 and _c != _s2,
          f"constrain {_c}, slide {_s2} — the main track constrains, the zoom "
          "track and nudge slide; declared, not accidental")

    # THE CHOKE POINT. This is the assertion that reproduces the old Pad bug.
    cap = """() => {
        audioDuration = 1200; trimStart = 0; trimEnd = 700;
        try { updateTrimUI(); } catch (e) { return -1; }
        return trimEnd - trimStart; }"""
    _pc, _fc = pad.evaluate(cap), flip.evaluate(cap)
    check("a stretch past ten minutes is capped to ten on BOTH surfaces, not just Flip",
          _pc == _fc == 600,
          f"pad kept {_pc}s, flip kept {_fc}s — Pad enforced the cap on drag "
          "and nudge only, so a loop from a load or a draft restore kept its "
          "length and travelled in the payload")

    check("Pad's trim clamp delegates to the shared module",
          pad.evaluate("""() => {
              // A nudge does nothing without a track, so the preconditions have
              // to be established or the spy reads 0 and looks like drift. A
              // guard short-circuiting the call is the commonest false
              // negative for an assertion shaped like this one. The nudge is
              // the drawer's (lib/musicdrawer.js), so it is its button pressed.
              audioEl = audioEl || {};
              audioDuration = 120; trimStart = 5; trimEnd = 10;
              const S = window.SkriblLoopTrim; const orig = S.setHandle;
              let calls = 0;
              S.setHandle = function () { calls++; return orig.apply(this, arguments); };
              try { document.querySelector('.nudge-btn[data-which="start"][data-amount="1"]').click(); }
              catch (e) { return 'threw: ' + e; }
              finally { S.setHandle = orig; }
              return calls; }""") == 1,
          "a surface with its own copy of the arithmetic passes everything "
          "above and drifts anyway")

    print("\nPARITY — brush and smoothing respond the same")
    for label, psel, fsel in (("brush size", "#brushSizeRange", "#size"),):
        setv = """(sel) => { const e = document.querySelector(sel);
            const mid = Math.round((+e.min + +e.max) / 2);
            e.value = mid; e.dispatchEvent(new Event('input', {bubbles:true}));
            return mid; }"""
        pv, fv = pad.evaluate(setv, psel), flip.evaluate(setv, fsel)
        pad.wait_for_timeout(200); flip.wait_for_timeout(200)
        pt = pad.text_content("#brushSizeVal") or ""
        ft = flip.text_content("#sizeVal") or ""
        check(f"{label} updates its readout on both",
              str(pv) in pt and str(fv) in ft,
              f"pad readout {pt!r} for {pv}, flip {ft!r} for {fv}")

    onecount = "(sel) => document.querySelectorAll(sel + ' [data-smooth].active').length"
    check("exactly one smoothing option reads as selected on both",
          pad.evaluate(onecount, "#smoothSeg") == 1
          and flip.evaluate(onecount, "#smoothSeg") == 1,
          f"pad {pad.evaluate(onecount, '#smoothSeg')}, "
          f"flip {flip.evaluate(onecount, '#smoothSeg')}")

    click_last = """(sel) => { const bs = document.querySelectorAll(sel + ' button');
        bs[bs.length - 1].click(); return bs.length; }"""
    pad.evaluate(click_last, "#smoothSeg"); flip.evaluate(click_last, "#smoothSeg")
    pad.wait_for_timeout(250); flip.wait_for_timeout(250)
    # The mapping level -> alpha was three magic numbers written out twice and
    # asserted nowhere: both surfaces could have drifted to different stabilizer
    # strengths and every existing assertion would still have passed.
    alphas = """() => { const out = [];
        document.querySelectorAll('#smoothSeg [data-smooth]').forEach(b => {
            b.click(); out.push([b.dataset.smooth, smoothingAlpha]); });
        return out; }"""
    pa2, fa2 = pad.evaluate(alphas), flip.evaluate(alphas)
    check("each smoothing level maps to the same stabilizer strength on both",
          pa2 == fa2 and len(pa2) > 1,
          f"pad {pa2}, flip {fa2}")

    check("choosing a smoothing option moves the selection, not adds to it",
          pad.evaluate(onecount, "#smoothSeg") == 1
          and flip.evaluate(onecount, "#smoothSeg") == 1,
          f"pad {pad.evaluate(onecount, '#smoothSeg')}, "
          f"flip {flip.evaluate(onecount, '#smoothSeg')}")

    print("\nPARITY — the eyedropper's tap-to-sample path")
    cursor_of = """(sel) => { const c = document.querySelector(sel);
        return c ? getComputedStyle(c).cursor : '?'; }"""
    # DECLARED DIFFERENCE, and the reason this is tested with window.EyeDropper
    # removed: Pad uses the NATIVE picker when the browser has one and returns
    # early, so it shows no armed state; Flip always uses the in-app path. On
    # iOS Safari — no EyeDropper — both fall back to tap-to-sample, and that
    # shared path is what most phone users actually get. Testing it with the
    # native API present would compare an OS dialog against an in-app mode and
    # prove nothing.
    # The native window.EyeDropper branch is GONE from both surfaces. It only
    # ever existed on Chromium, so the tap-to-sample path had to exist anyway,
    # and one button behaving two ways depending on the browser is not a
    # feature. This asserts the deletion holds even where the API IS present.
    check("the browser under test does have a native picker available",
          pad.evaluate("() => typeof window.EyeDropper === 'function'"),
          "otherwise the assertion below proves nothing")

    armed = "() => document.getElementById('eyedropperBtn').classList.contains('picking')"
    # Opening idempotently. Clicking the opener unconditionally TOGGLES, so a
    # drawer left open by an earlier section gets closed by the very step meant
    # to open it — which surfaced here as "element is not visible" on a button
    # that plainly exists.
    open_draw = "() => { const p = document.getElementById('drawPanel');" \
                " return !!p && p.offsetParent !== null; }"
    pad_idle_cursor = pad.evaluate(cursor_of, "#canvas")
    flip_idle_cursor = flip.evaluate(cursor_of, "#pad")
    for surf_pg, opener in ((pad, "@pad:draw"), (flip, "@pad:draw")):
        if not surf_pg.evaluate(open_draw):
            open_via(surf_pg, opener)
        surf_pg.click("#eyedropperBtn")
        surf_pg.wait_for_timeout(300)
    pa, fa = pad.evaluate(armed), flip.evaluate(armed)
    check("both arm tap-to-sample even where a native picker exists",
          pa and fa,
          f"pad armed={pa}, flip armed={fa} — one button must not behave two "
          "ways depending on which browser opened it")

    pressed = "() => document.getElementById('eyedropperBtn').getAttribute('aria-pressed')"
    check("and both announce the armed state, not only style it",
          pad.evaluate(pressed) == flip.evaluate(pressed) == "true",
          f"pad {pad.evaluate(pressed)!r}, flip {flip.evaluate(pressed)!r}")

    pad.keyboard.press("Escape"); flip.keyboard.press("Escape")
    pad.wait_for_timeout(250); flip.wait_for_timeout(250)
    check("Escape disarms on both",
          not pad.evaluate(armed) and not flip.evaluate(armed),
          f"pad {pad.evaluate(armed)}, flip {flip.evaluate(armed)}")
    # NOT "the crosshair goes away": Pad's idle canvas cursor IS a crosshair,
    # because it is a drawing surface. The parity statement is that each
    # surface returns to its OWN baseline — a shared state machine must not
    # leave either one wearing the armed cursor.
    check("and each returns to the cursor it had before arming",
          pad.evaluate(cursor_of, "#canvas") == pad_idle_cursor
          and flip.evaluate(cursor_of, "#pad") == flip_idle_cursor,
          f"pad {pad.evaluate(cursor_of, '#canvas')!r} against baseline "
          f"{pad_idle_cursor!r}; flip {flip.evaluate(cursor_of, '#pad')!r} "
          f"against baseline {flip_idle_cursor!r}")

    pad.click("#eyedropperBtn"); flip.click("#eyedropperBtn")
    pad.wait_for_timeout(250); flip.wait_for_timeout(250)
    pc, fc = pad.evaluate(cursor_of, "#canvas"), flip.evaluate(cursor_of, "#pad")
    # CHANGED DELIBERATELY with the lens: this asserted "crosshair". The lens now
    # follows the pointer centred on it and IS the cursor, so the OS cursor
    # hides over the canvas -- and the armed state is said by the lens being
    # PAINTED on the drawing, which a hidden cursor alone could not claim.
    lens_painted = """() => { const l = document.querySelector('.eyedropper-lens');
        if (!l || l.hidden) return false; const r = l.getBoundingClientRect();
        const x = r.left + r.width / 2, y = r.top + r.height / 2;
        l.style.pointerEvents = 'auto'; const hit = document.elementFromPoint(x, y); l.style.pointerEvents = '';
        return !!hit && l.contains(hit); }"""
    check("and both say so with the lens on the drawing (the cursor hides under it), not only a button class",
          pc == fc == "none" and pad.evaluate(lens_painted) and flip.evaluate(lens_painted),
          f"pad cursor {pc!r} lens painted {pad.evaluate(lens_painted)}, "
          f"flip cursor {fc!r} lens painted {flip.evaluate(lens_painted)}")

    # ---- media --------------------------------------------------------------
    # The photo and music controllers are the largest duplicated pair — 350 and
    # 131 references in app.js against 83 and 97 in flip.js — so they are what
    # an extraction will hurt most if it is unguarded. Real bytes, because the
    # interesting behaviour is downstream of a file actually decoding.
    print("\nPARITY — a photo behaves the same on both")
    IMG, AUD = png_bytes(), wav_bytes()
    vis = "(id) => { const e = document.getElementById(id); return !!e && e.offsetParent !== null; }"

    for pg_, opener, finput in ((pad, "@pad:photo", "#photoInput"),
                                (flip, "@pad:photo", "#imageInput")):
        open_via(pg_, opener)
        pg_.set_input_files(finput, {"name": "t.png", "mimeType": "image/png", "buffer": IMG})
        pg_.wait_for_timeout(1300)

    check("loading a photo marks the tab on both",
          pad.evaluate(vis, "photoTabDot") and flip.evaluate(vis, "photoTabDot"),
          f"pad={pad.evaluate(vis, 'photoTabDot')}, flip={flip.evaluate(vis, 'photoTabDot')}")

    # THE FILE ROW (the drawer redesign): once a photo is in, the drop area
    # gives way to the file -- its name, what it is doing, and a thumbnail of
    # the picture itself -- and the green box it used to be is gone. Asked of
    # what is PAINTED where it matters: the thumbnail is found at its own
    # centre, after bringing it on screen.
    PROW = """() => { const g = (id) => document.getElementById(id), t = g('photoThumb'), z = g('photoUploadBtn');
        t.scrollIntoView({ block: 'center' });
        const r = t.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        const cs = getComputedStyle(z), vis = (id) => g(id).offsetParent !== null;
        return { name: g('photoBtnLabel').textContent, meta: g('photoBtnMeta').textContent,
                 thumb: t.complete && t.naturalWidth === 8 && at === t, add: vis('photoAddBtn'),
                 box: cs.backgroundColor === 'rgba(0, 0, 0, 0)' && cs.borderTopStyle === 'none',
                 controls: vis('photoToggle') && vis('photoRemove') }; }"""
    _pr, _fr = pad.evaluate(PROW), flip.evaluate(PROW)
    check("a loaded photo's row names the file and says 'Behind the drawing · Fill', on both",
          all(r["name"] == "t.png" and r["meta"] == "Behind the drawing · Fill" for r in (_pr, _fr)),
          f"pad {_pr}, flip {_fr}")
    check("...shows the picture itself, painted, where the drop area was",
          all(r["thumb"] and not r["add"] for r in (_pr, _fr)), f"pad {_pr}, flip {_fr}")
    check("...as a quiet row, not the green box, with its switch and its bin",
          all(r["box"] and r["controls"] for r in (_pr, _fr)), f"pad {_pr}, flip {_fr}")
    check("and reveals the same fit choices on both",
          pad.text_content("#photoFitGroup").strip()
          == flip.text_content("#photoFitGroup").strip(),
          f"pad {pad.text_content('#photoFitGroup').strip()!r} against "
          f"flip {flip.text_content('#photoFitGroup').strip()!r}")

    fit_sel = "() => document.querySelectorAll('#photoFitGroup .active, #photoFitGroup .on').length"
    check("exactly one fit option reads as chosen on both",
          pad.evaluate(fit_sel) == 1 and flip.evaluate(fit_sel) == 1,
          f"pad {pad.evaluate(fit_sel)}, flip {flip.evaluate(fit_sel)}")

    pick_last = """() => { const bs = document.querySelectorAll('#photoFitGroup button');
        bs[bs.length - 1].click(); return bs.length; }"""
    pad.evaluate(pick_last); flip.evaluate(pick_last)
    pad.wait_for_timeout(300); flip.wait_for_timeout(300)
    check("choosing a different fit moves the choice, not adds to it",
          pad.evaluate(fit_sel) == 1 and flip.evaluate(fit_sel) == 1,
          f"pad {pad.evaluate(fit_sel)}, flip {flip.evaluate(fit_sel)}")
    _pm = (pad.text_content("#photoBtnMeta"), flip.text_content("#photoBtnMeta"))
    check("...and the file row says the new fit on both",
          _pm == ("Behind the drawing · Stretch",) * 2, f"pad {_pm[0]!r}, flip {_pm[1]!r}")

    # SWITCHED OFF, the file is still there: the row keeps its name and its
    # picture, and says "Hidden" rather than "Behind the drawing", so the words
    # never contradict the switch beside them. The Fit tap after the switch is
    # a re-render the row has to survive (the Pad's used to key on whether the
    # picture was displayed, which switching off turns off).
    OFF = """() => { const g = (id) => document.getElementById(id), t = g('photoThumb');
        t.scrollIntoView({ block: 'center' });
        const r = t.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        return { sw: g('photoToggle').getAttribute('aria-checked'), name: g('photoBtnLabel').textContent,
                 shown: g('photoBtnLabel').offsetParent !== null, meta: g('photoBtnMeta').textContent,
                 thumb: at === t, add: g('photoAddBtn').offsetParent !== null }; }"""
    for _pg in (pad, flip):
        _pg.click("#photoToggle"); _pg.wait_for_timeout(150)
        _pg.click('.photo-fit-btn[data-fit="contain"]'); _pg.wait_for_timeout(250)
    _po, _fo = pad.evaluate(OFF), flip.evaluate(OFF)
    check("a switched-off photo keeps its row, and the row says it is hidden, on both",
          all(r["sw"] == "false" and r["name"] == "t.png" and r["shown"] and r["meta"] == "Hidden · Fit"
              and r["thumb"] and not r["add"] for r in (_po, _fo)), f"pad {_po}, flip {_fo}")
    for _pg in (pad, flip):
        _pg.click("#photoToggle"); _pg.wait_for_timeout(150)
    _pb = (pad.text_content("#photoBtnMeta"), flip.text_content("#photoBtnMeta"))
    check("...and switched back on it is behind the drawing again",
          _pb == ("Behind the drawing · Fit",) * 2, f"pad {_pb[0]!r}, flip {_pb[1]!r}")

    opacity = """() => { const r = document.querySelector('.photo-opacity-row input[type=range]');
        return r ? { min: r.min, max: r.max, step: r.step, value: r.value } : null; }"""
    po, fo = pad.evaluate(opacity), flip.evaluate(opacity)
    check("photo opacity spans the same range and starts the same",
          po is not None and po == fo, f"pad {po}, flip {fo}")

    print("\nPARITY — music behaves the same on both")
    for pg_, opener in ((pad, "@pad:music"), (flip, "@pad:music")):
        open_via(pg_, opener)
        pg_.set_input_files("#musicInput", {"name": "t.wav", "mimeType": "audio/wav", "buffer": AUD})
        pg_.wait_for_timeout(2500)

    check("loading music marks the tab on both",
          pad.evaluate(vis, "musicTabDot") and flip.evaluate(vis, "musicTabDot"),
          f"pad={pad.evaluate(vis, 'musicTabDot')}, flip={flip.evaluate(vis, 'musicTabDot')}")

    # The music row: the name, and the track's own length (the one-second
    # track's 0:01, which is what each editor's audioDuration says; the strip
    # that printed it under the waveform went with step 2) -- and a tile whose note
    # sits on the selected tab's own tint, measured live from the tab so a
    # retuned purple moves both together. The tint is the strip's sliding pill
    # (the one pill), so the fill is read from the pill and the ink from the tab.
    MROW = """() => { const g = (id) => document.getElementById(id), tile = document.querySelector('#musicUploadBtn .dz-tile');
        const tab = document.querySelector('.media-tab[aria-selected="true"]');
        const pill = document.querySelector('#mediaTabs > .seg-slider');
        tile.scrollIntoView({ block: 'center' });
        const r = tile.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        const a = getComputedStyle(tile), b = getComputedStyle(tab), f = pill ? getComputedStyle(pill).backgroundColor : null;
        return { name: g('musicBtnLabel').textContent, meta: g('musicBtnMeta').textContent,
                 secs: audioDuration, painted: !!at && tile.contains(at),
                 tint: a.backgroundColor === f && a.color === b.color,
                 tile: [a.backgroundColor, a.color], tab: [f, b.color] }; }"""
    _pmr, _fmr = pad.evaluate(MROW), flip.evaluate(MROW)
    # Each in its editor's word for what the music plays under: "drawing" on
    # the Pad, "flip" on Flip (the owner, after v330: "Flip it is").
    check("a loaded track's row names it and gives its length, on both, each in its own word",
          all(r["name"] == "t.wav" and abs(r["secs"] - 1.0) < 0.05 for r in (_pmr, _fmr))
          and _pmr["meta"] == "Loops under the drawing · 0:01" and _fmr["meta"] == "Loops under the flip · 0:01",
          f"pad {_pmr}, flip {_fmr}")
    check("...and its note is painted on the selected tab's tint, on both",
          all(r["painted"] and r["tint"] for r in (_pmr, _fmr)), f"pad {_pmr}, flip {_fmr}")
    # An element's duration can be Infinity or NaN (a stream, a file the
    # browser cannot measure yet); m:ss of either is "Infinity:NaN". The row
    # shows no length rather than a wrong one. Driven through the shared
    # renderer with the row loaded, then put back by the editor's own render.
    NOLEN = """() => { const R = window.SkriblPendingCards, out = [];
        for (const d of [Infinity, NaN, 0, -1]) { R.renderRow('music', { name: 't.wav', dur: d }); out.push(document.getElementById('musicBtnMeta').textContent); }
        return out; }"""
    _pn, _fn = pad.evaluate(NOLEN), flip.evaluate(NOLEN)
    pad.evaluate("() => padMusicRow()"); flip.evaluate("() => syncMusicUI()")
    check("a track whose length is not a real number shows no length, on both",
          _pn == ["Loops under the drawing"] * 4 and _fn == ["Loops under the flip"] * 4
          and pad.text_content("#musicBtnMeta") == "Loops under the drawing · 0:01"
          and flip.text_content("#musicBtnMeta") == "Loops under the flip · 0:01",
          f"pad {_pn}, flip {_fn}")
    check("the loop's ends report the same start on both",
          pad.text_content("#tlStart").strip() == flip.text_content("#tlStart").strip(),
          f"pad {pad.text_content('#tlStart').strip()!r} against "
          f"flip {flip.text_content('#tlStart').strip()!r}")
    check("and the same end, so both read the same duration from the file",
          pad.text_content("#tlEnd").strip() == flip.text_content("#tlEnd").strip(),
          f"pad {pad.text_content('#tlEnd').strip()!r} against "
          f"flip {flip.text_content('#tlEnd').strip()!r}")

    # The waveform is drawn, not declared: an empty song lane next to a loaded
    # track is exactly the kind of thing an assertion on state would miss.
    # The timeline paints its lanes before the song decodes, so what is asked
    # for is the waveform itself: the accent, solid, across the song lane's
    # middle band (lib/musictimeline.js draws the loop's peaks in it).
    painted = """() => { const c = document.getElementById('musicTlCanvas');
        if (!c || !c.width) return false;
        const k = c.width / c.clientWidth, y0 = Math.round(70 * k), y1 = Math.round(90 * k);
        const d = c.getContext('2d').getImageData(0, y0, c.width, y1 - y0).data;
        let n = 0;
        for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 240 && Math.abs(d[i] - 124) < 24 && Math.abs(d[i + 1] - 92) < 24 && d[i + 2] > 220) n++;
        return n > 40; }"""
    check("the song's waveform is actually drawn on the timeline on both",
          pad.evaluate(painted) and flip.evaluate(painted),
          f"pad={pad.evaluate(painted)}, flip={flip.evaluate(painted)}")

    disclose = """() => { document.querySelector('#musicDoors .dp-tile[data-dp="restart"]').click(); return true; }"""
    pad.evaluate(disclose); flip.evaluate(disclose)
    pad.wait_for_timeout(500); flip.wait_for_timeout(500)
    check("the Restart door opens the Restart view on both",
          pad.evaluate(vis, "musicRvCanvas") and flip.evaluate(vis, "musicRvCanvas"),
          f"pad={pad.evaluate(vis, 'musicRvCanvas')}, "
          f"flip={flip.evaluate(vis, 'musicRvCanvas')}")

    nudge = """() => { const before = document.getElementById('tlStart').textContent.trim();
        const b = document.querySelector('.edge-controls .nudge-btn');
        if (!b) return null;
        b.click();
        return [before, document.getElementById('tlStart').textContent.trim()]; }"""
    pn, fn = pad.evaluate(nudge), flip.evaluate(nudge)
    check("a nudge moves the trim edge by the same amount on both",
          pn is not None and fn is not None and pn == fn,
          f"pad {pn}, flip {fn} — a nudge step that differs by surface is drift "
          "a user meets as a loop that will not line up")

    for _pg in (pad, flip):
        _pg.evaluate("() => document.getElementById('musicUploadBtn').scrollIntoView({ block: 'center' })")
        _pg.click("#musicToggle"); _pg.wait_for_timeout(150)
    _mo = (pad.text_content("#musicBtnMeta"), flip.text_content("#musicBtnMeta"))
    for _pg in (pad, flip):
        _pg.click("#musicToggle"); _pg.wait_for_timeout(150)
    check("a switched-off track keeps its row, and the row says it is muted, on both",
          _mo == ("Muted · 0:01",) * 2, f"pad {_mo[0]!r}, flip {_mo[1]!r}")

    # ---- segmented pills land where they claim to --------------------------
    # Slider positioning exists three times (attachSegSlider in app.js, another
    # in flip.js, lib/segslider.js) and the copies inject a div.seg-slider while
    # the shared partial supplies a span. Consolidating them risks a pill that
    # lands in the wrong place, which nothing else here would catch.
    #
    # This measures the RENDERED pill against the RENDERED active button. Three
    # things had to be got right, each of which produced a false result first:
    #  - open panels by clicking their real opener, not by setting hidden=false;
    #    a panel revealed by fiat has a pill that was never placed, and it
    #    measured 0 wide while Pad's segs measured 0 tall.
    #  - open idempotently, because clicking an opener TOGGLES.
    #  - wait for placement: segslider positions through ResizeObserver and
    #    MutationObserver, so a same-tick measurement reads zero.
    print("\nPARITY — segmented pills sit on their selected button")

    # ...and a fourth, found by the v314 seal: wait for the pill to STOP, not
    # merely to exist. Pad's pill slides into place over ~0.4s when the menu
    # opens, and "width > 0" is true from the first frame of that slide -- the
    # check measured it mid-slide once in a release run (142/143). It did not
    # reproduce in six runs, idle or loaded; slowing every transition tenfold
    # through the DevTools Animation domain made it fail every time, 71px left
    # of its button, and settle to within half a pixel once the slide ended.
    # Flip's pill does not slide on open and never failed this way. So the
    # wait asks the element whether a transition is still running
    # (getAnimations), rather than guessing how long one takes; the 10s is a
    # backstop, not the verdict.
    def settle(pg_, sel, tries=100):
        for _ in range(tries):
            st = pg_.evaluate("(s) => { const p = document.querySelector(s + ' > .seg-slider');"
                              " if (!p) return null;"
                              " return { w: p.getBoundingClientRect().width,"
                              "          moving: p.getAnimations().some(a => a.playState === 'running') }; }", sel)
            if st and st["w"] > 0 and not st["moving"]:
                return True
            pg_.wait_for_timeout(100)
        return False

    measure = """(sel) => {
        const g = document.querySelector(sel);
        if (!g || g.getBoundingClientRect().height === 0) return null;
        const pill = g.querySelector(':scope > .seg-slider');
        // The active marker differs by control — canvasSeg and fps use `on`,
        // smoothSeg uses `active`. Ask the DOM rather than assuming either.
        const act = g.querySelector('button.on, button.active');
        if (!pill || !act) return null;
        const p = pill.getBoundingClientRect(), a = act.getBoundingClientRect();
        return { dLeft: +(p.left - a.left).toFixed(1),
                 dWidth: +(p.width - a.width).toFixed(1) }; }"""

    def ensure_open(pg_, opener, panel):
        if not pg_.evaluate("(id) => { const e = document.getElementById(id);"
                            " return !!e && e.offsetParent !== null; }", panel):
            open_via(pg_, opener, settle=500)

    # The draw drawer's pill is Pen | Background (smoothing became a tile's
    # picture choices, lib/drawtiles.js). It lives in the drawer and the menu
    # CLOSES that drawer, so it has to be measured before the menu is opened.
    # Measuring it after produced a null that looked exactly like a
    # positioning failure.
    groups = [("#paintTargetSeg", [(pad, "@pad:draw", "drawPanel"),
                              (flip, "@pad:draw", "drawPanel")]),
              ("#hintSeg",   [(pad, "#menuBtn", "menuSheet"), (flip, "#moreBtn", "moreMenu")]),
              ("#cardSeg",   [(pad, "#menuBtn", "menuSheet"), (flip, "#moreBtn", "moreMenu")]),
              ("#canvasSeg", [(pad, "#menuBtn", "menuSheet"), (flip, "#moreBtn", "moreMenu")])]

    for sel, openers in groups:
        for pg_, opener, panel in openers:
            ensure_open(pg_, opener, panel)
            if sel in ("#hintSeg", "#cardSeg", "#canvasSeg"):   # the menu's Settings page (after v323)
                pg_.evaluate("() => window.SkriblMenuPages && SkriblMenuPages.show('settings', false)")
        settle(pad, sel)
        settle(flip, sel)
        pm, fm = pad.evaluate(measure, sel), flip.evaluate(measure, sel)
        check(f"{sel} pill is placed on both surfaces",
              pm is not None and fm is not None,
              f"pad {pm}, flip {fm} — a null here means the pill was never "
              "positioned, which is what forcing a panel open produces")
        if pm and fm:
            check(f"{sel} pill covers its selected button on both",
                  abs(pm["dLeft"]) <= 2 and abs(pm["dWidth"]) <= 2
                  and abs(fm["dLeft"]) <= 2 and abs(fm["dWidth"]) <= 2,
                  f"pad {pm}, flip {fm}")

    # ---- the brush ring must not chase a finger ----------------------------
    # Reported from a phone: the ring trailed the ink badly enough that a fast
    # scribble showed it lagging behind its own line. A finger is already on the
    # glass, so the ring marks nothing a touch user cannot see — and being DOM,
    # it can only ever arrive after the canvas paint.
    print("\nPARITY — the brush ring is for pointing devices, not fingers")
    ring = """(kind) => {
        const pad = document.getElementById('pad') || document.getElementById('canvas');
        const r = pad.getBoundingClientRect();
        pad.dispatchEvent(new PointerEvent('pointermove', {
            pointerType: kind, clientX: r.left + r.width / 2,
            clientY: r.top + r.height / 2, bubbles: true }));
        const c = document.querySelector('.flip-brush-cursor, #brushCursor');
        if (!c) return 'absent';
        return getComputedStyle(c).display; }"""
    shown = flip.evaluate(ring, "mouse")
    hidden = flip.evaluate(ring, "touch")
    check("a mouse gets the ring", shown != "none", f"display was {shown!r}")
    check("a finger does not", hidden == "none",
          f"display was {hidden!r} — a DOM ring cannot keep up with the ink, "
          "and a finger needs no crosshair")

    positioned = """() => { const c = document.querySelector('.flip-brush-cursor, #brushCursor');
        if (!c) return null;
        return { left: c.style.left, top: c.style.top, transform: c.style.transform }; }"""
    pos = flip.evaluate(positioned)
    check("the ring is moved by transform, not by left/top",
          pos is not None and "translate3d" in (pos["transform"] or "")
          and not pos["left"] and not pos["top"],
          f"{pos} — left/top force layout and paint every pointermove, so the "
          "ring cannot be composited independently of the stroke")

    print("\nPARITY — the two ⋯ menus are one design")
    # Owner, v290: "reconcile Pad's ⋯ menu and Flip's ⋯ menu — they look
    # different?" They did: the same items in two bodies. Pad's rows were 44px
    # with 12/14px padding and a 10px radius on a blurred 220px sheet; Flip's
    # were 37px with 10/12px padding and a 9px radius on an opaque 232px card,
    # a separator after nearly every item, "How Flip works" and "Clear all
    # pages" where Pad says "How it works" and "Clear all", and a "Rebuild
    # in-betweens" item Pad has no counterpart for. The pills at the bottom of
    # BOTH were 12px tall. Measured, not eyeballed: the same labels, and for
    # each label the same box, on both surfaces at both widths.
    MENU = """() => {
      const root = document.getElementById('menuSheet') || document.getElementById('moreMenu');
      if (!root || root.hidden) return null;
      const num = v => Math.round(parseFloat(v) || 0);
      const items = [...root.querySelectorAll('button, a')]
        .filter(el => !el.closest('.seg') && el.offsetParent !== null)
        .map(el => { const s = getComputedStyle(el); const svg = el.querySelector('svg');
          // The label is the row's words: not the icon's glyph text, not the sub-line.
          const c = el.cloneNode(true); c.querySelectorAll('svg, .menu-item-sub').forEach(n => n.remove());
          const label = (c.textContent || '').replace(/\\s+/g, ' ').trim();
          return { label, box: [Math.round(el.getBoundingClientRect().height), num(s.paddingTop), num(s.paddingLeft),
                   num(s.fontSize), s.fontWeight, num(s.borderRadius), num(s.columnGap || s.gap),
                   svg ? Math.round(svg.getBoundingClientRect().width) : 0].join('/') }; });
      const cs = getComputedStyle(root);
      // The pills on show: the menu's other pages are hidden, their pills 0 tall.
      const pills = [...root.querySelectorAll('.seg button')].filter(b => b.getClientRects().length)
                      .map(b => Math.round(b.getBoundingClientRect().height));
      return { items, surface: [cs.backgroundColor, num(cs.borderTopLeftRadius), cs.boxShadow !== 'none', num(cs.paddingLeft)].join('|'),
               width: Math.round(root.getBoundingClientRect().width), pillMin: Math.min(...pills), pillMax: Math.max(...pills),
               bottom: Math.round(root.getBoundingClientRect().bottom), vh: innerHeight,
               scrolls: root.scrollHeight > root.clientHeight + 1 && /auto|scroll/.test(cs.overflowY),
               taller: root.scrollHeight > root.clientHeight + 1 }; }"""
    for _w, _vp in (("1280", {"width": 1280, "height": 900}), ("1280x720", {"width": 1280, "height": 720}),
                    ("390", {"width": 390, "height": 844})):
        _pp = b.new_page(viewport=_vp); _pp.goto(f"{BASE}/skribl-pad", wait_until="load"); _pp.wait_for_timeout(700)
        _fp = b.new_page(viewport=_vp); _fp.goto(f"{BASE}/flip", wait_until="load"); _fp.wait_for_timeout(700)
        _fp.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        _pp.click("#menuBtn"); _fp.click("#moreBtn"); _pp.wait_for_timeout(600); _fp.wait_for_timeout(600)
        _pm, _fm = _pp.evaluate(MENU), _fp.evaluate(MENU)
        check(f"at {_w}: both menus are open and measurable", bool(_pm) and bool(_fm), f"pad {bool(_pm)} flip {bool(_fm)}")
        if _pm and _fm:
            # The row that leads to the OTHER editor sits in the same slot on both
            # (v293: Pad's "Flip Mode", Flip's "Skribl Pad"); compared as one.
            _other = {"Flip Mode": "(the other editor)", "Skribl Pad": "(the other editor)"}
            _pl = [_other.get(i["label"], i["label"]) for i in _pm["items"]]
            _fl = [_other.get(i["label"], i["label"]) for i in _fm["items"]]
            check(f"at {_w}: the same items, in the same order (the row to the other editor as one)",
                  _pl == _fl, f"pad {_pl}\n      flip {_fl}")
            _pb = {i["label"]: i["box"] for i in _pm["items"]}
            _diff = [f"{i['label']}: pad {_pb.get(i['label'])} flip {i['box']}"
                     for i in _fm["items"] if i["label"] in _pb and _pb[i["label"]] != i["box"]]
            check(f"at {_w}: every shared item has the same box on both (height/pad/font/radius/gap/icon)",
                  not _diff, "; ".join(_diff))
            check(f"at {_w}: the two menus share one surface (ground, radius, shadow, inset) and width",
                  _pm["surface"] == _fm["surface"] and abs(_pm["width"] - _fm["width"]) <= 1,
                  f"pad {_pm['surface']} {_pm['width']}px vs flip {_fm['surface']} {_fm['width']}px")
            check(f"at {_w}: the pills at the bottom are tap-sized on both, and the same size",
                  _pm["pillMin"] >= 26 and _fm["pillMin"] >= 26 and _pm["pillMin"] == _fm["pillMin"],
                  f"pad {_pm['pillMin']}-{_pm['pillMax']}px, flip {_fm['pillMin']}-{_fm['pillMax']}px")
            # Owner, v318, two screenshots: Pad's menu scrolled inside a short
            # window and Flip's ran off its bottom, its last rows unreachable.
            # Flip's popover had no height cap at all. Both must end inside the
            # window, and scroll whatever does not fit.
            for _nm, _m in (("pad", _pm), ("flip", _fm)):
                check(f"at {_w}: {_nm}'s menu ends inside the window and scrolls what does not fit",
                      _m["bottom"] <= _m["vh"] and (_m["scrolls"] or not _m["taller"]),
                      f"bottom {_m['bottom']}px in a {_m['vh']}px window; taller than its box: {_m['taller']}, scrolls: {_m['scrolls']}")
        _pp.close(); _fp.close()

    print("\nPARITY — the two headers are one design")
    # From a phone: "flip top menu is super tight compared to
    # pad's spacing which feels appropriate." Pad's header held five things —
    # wordmark, tune, play, a Post pill with its label, more (since Dec 28 four:
    # the pill that turns the paper over, play, Post, more). Flip's held six:
    # a back arrow first, and the compact tiers paid for it by dropping Post's
    # label, shrinking every control to 33/31/30px and halving the gaps. The
    # back link lives in Flip's ⋯ menu now, the mirror of Pad's Flip Mode row,
    # and the header is the SAME five items at the same sizes and gaps. Read
    # from the DOM on both, at three widths, and compared item by item; the
    # Pad is the reference the owner named.
    HEADER = """() => {
      const h = document.querySelector('.header'); if (!h) return null;
      const vis = el => el.offsetParent !== null && el.getBoundingClientRect().width > 0;
      const role = el => el.matches('.brand, .flip-word') ? 'wordmark' : el.id === 'sidePill' ? 'the pill'
        : el.closest('.play-wrap') ? 'play' : el.id === 'postBtn' ? 'post'
        : (el.id === 'menuBtn' || el.id === 'moreBtn') ? 'more' : (el.id || el.className);
      const ctrls = [...h.querySelectorAll('button, a, .brand, .flip-word, .side-pill')].filter(vis)
        .filter(el => !el.matches('.sp-side') && !el.closest('.duration-badge') && !(el.matches('a') && el.closest('.brand, .flip-word')));
      const items = ctrls.map(el => { const r = el.getBoundingClientRect(); return { role: role(el), x: r.left, w: Math.round(r.width), h: Math.round(r.height) }; })
        .sort((a, b) => a.x - b.x);
      const gaps = items.slice(1).map((it, i) => Math.round(it.x - (items[i].x + items[i].w)));
      const post = document.getElementById('postBtn'); const lbl = post && post.querySelector('.btn-label');
      const mark = document.getElementById('sidePill').getBoundingClientRect(); const cs = getComputedStyle(h);
      return { roles: items.map(i => i.role), heights: items.map(i => i.role + ':' + i.h),
               gaps: gaps, minGap: gaps.length ? Math.min(...gaps) : null,
               postLabel: lbl && getComputedStyle(lbl).display !== 'none' ? lbl.textContent.replace(/\\s+/g, ' ').trim() : null,
               mark: [mark.left - h.getBoundingClientRect().left, mark.top - h.getBoundingClientRect().top, mark.width, mark.height].map(v => +v.toFixed(1)),
               pad: [Math.round(parseFloat(cs.paddingLeft)), Math.round(parseFloat(cs.paddingTop))].join('/'),
               height: Math.round(h.getBoundingClientRect().height) }; }"""
    for _w, _vp in (("1280", {"width": 1280, "height": 900}), ("390", {"width": 390, "height": 844}), ("360", {"width": 360, "height": 780})):
        _pp = b.new_page(viewport=_vp); _pp.goto(f"{BASE}/skribl-pad", wait_until="load"); _pp.wait_for_timeout(700)
        _fp = b.new_page(viewport=_vp); _fp.goto(f"{BASE}/flip", wait_until="load"); _fp.wait_for_timeout(700)
        for _q in (_pp, _fp): _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        _ph, _fh = _pp.evaluate(HEADER), _fp.evaluate(HEADER)
        check(f"header at {_w}: the same items, in the same order", _ph and _fh and _ph["roles"] == _fh["roles"],
              f"pad {_ph and _ph['roles']} flip {_fh and _fh['roles']}")
        check(f"header at {_w}: every item is the same height on both", _ph and _fh and _ph["heights"] == _fh["heights"],
              f"pad {_ph and _ph['heights']} flip {_fh and _fh['heights']}")
        # The FIRST gap is the free space after the pill, whatever the controls leave
        # (Flip's Play is on its bar before there is anything to play); the gaps that
        # are design are the ones between the controls.
        check(f"header at {_w}: the gaps between the controls match (within 1px)",
              _ph and _fh and len(_ph["gaps"]) == len(_fh["gaps"]) and all(abs(a - c) <= 1 for a, c in zip(_ph["gaps"][1:], _fh["gaps"][1:])),
              f"pad {_ph and _ph['gaps']} flip {_fh and _fh['gaps']}")
        check(f"header at {_w}: Post carries its label on both", _ph and _fh and _ph["postLabel"] and _ph["postLabel"] == _fh["postLabel"],
              f"pad {_ph and _ph['postLabel']!r} flip {_fh and _fh['postLabel']!r}")
        check(f"header at {_w}: the pill stands in the same place in it at the same size, and the card the same padding and height",
              _ph and _fh and max(abs(a - c) for a, c in zip(_ph["mark"], _fh["mark"])) <= 0.6 and _ph["pad"] == _fh["pad"] and abs(_ph["height"] - _fh["height"]) <= 1,
              f"pad pill {_ph and _ph['mark']} pad {_ph and _ph['pad']} h {_ph and _ph['height']}; flip pill {_fh and _fh['mark']} pad {_fh and _fh['pad']} h {_fh and _fh['height']}")
        _pp.close(); _fp.close()

    # ---- paint target: one module now, driven on each editor --------------
    # lib/painttarget.js replaced two word-for-word copies (app.js, flip.js).
    # Emptying it left every suite green, so this drives it on BOTH routes:
    # Background shows the background swatches and hides the pen's (and the
    # pen-only Recent row); Stroke puts them back; the seg's pill follows.
    print("\nPARITY — the paint-target seg swaps the swatch grid on both editors")
    PT = """(t) => {
        const seg = document.getElementById('paintTargetSeg');
        const btn = seg && seg.querySelector('button[data-target="' + t + '"]');
        if (!btn) return null;
        btn.click();
        const vis = (id) => { const e = document.getElementById(id); return !!e && !e.hidden; };
        return { pressed: btn.getAttribute('aria-pressed'), color: vis('colorGroup'),
                 bg: vis('bgGroup'), recent: vis('recentRow') }; }"""
    for _route, _opener in (("/skribl-pad", "@pad:draw"), ("/flip", "@pad:draw")):
        _q = b.new_page(viewport={"width": 900, "height": 1100})
        _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
        _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        ensure_open(_q, _opener, "drawPanel")
        _bg = _q.evaluate(PT, "background")
        check(f"{_route}: Background shows the background swatches, hides the pen's and Recent",
              _bg is not None and _bg["pressed"] == "true" and _bg["bg"] and not _bg["color"] and not _bg["recent"],
              f"{_bg}")
        settle(_q, "#paintTargetSeg")
        _m = _q.evaluate(measure, "#paintTargetSeg")
        check(f"{_route}: the paint-target pill moved to Background",
              _m is not None and abs(_m["dLeft"]) <= 2 and abs(_m["dWidth"]) <= 2, f"{_m}")
        _st = _q.evaluate(PT, "stroke")
        check(f"{_route}: Stroke puts the pen's swatches back",
              _st is not None and _st["pressed"] == "true" and _st["color"] and not _st["bg"], f"{_st}")
        # Grid density: SkriblGrid.wireDensity, also one copy now. V213e drives
        # it on Pad only; the seg shows with the grid, marks the pick, and hides
        # again with the grid off -- on each editor.
        _gd = _q.evaluate("""() => {
            const g = document.getElementById('gridDensityGroup'), btn = document.getElementById('gridBtn');
            if (!g || !btn) return null;
            btn.click(); const shownOn = !g.hidden;
            document.querySelector('#gridDensitySeg [data-density="coarse"]').click();
            const marked = !!document.querySelector('#gridDensitySeg [data-density="coarse"].on');
            const stored = window.SkriblGrid && window.SkriblGrid.density();
            document.querySelector('#gridDensitySeg [data-density="medium"]').click();
            btn.click();
            return { shownOn: shownOn, marked: marked, stored: stored, hiddenOff: g.hidden }; }""")
        check(f"{_route}: the grid-density seg shows with the grid, takes a pick, hides without it",
              _gd is not None and _gd["shownOn"] and _gd["marked"] and _gd["stored"] == "coarse" and _gd["hiddenOff"],
              f"{_gd}")
        _q.close()

    # ---- the re-add cards: one module now, driven on each editor ----------
    # lib/pendingcards.js replaced app.js's and flip.js's refreshPendingCards.
    # A pending track shows its card with the loop and marks the tab dot; once
    # nothing is pending and nothing is loaded the dot is HIDDEN, not merely
    # un-pending (v294: a bare class removal left a green "has media" dot).
    # That second half was pinned nowhere until this section.
    print("\nPARITY — the re-add cards and tab dots, on both editors")
    RA = """() => {
        const g = (id) => document.getElementById(id);
        pendingMusicMeta = { name: 'loop.mp3', trimStart: 2, trimEnd: 6.5 };
        pendingPhotoMeta = { fit: 'contain', opacity: 0.5 };
        refreshPendingCards();
        const on = { m: !g('musicPending').hidden, mName: g('musicPendingName').textContent,
                     mMeta: g('musicPendingMeta').textContent,
                     mDot: !g('musicTabDot').hidden && g('musicTabDot').classList.contains('pending'),
                     p: !g('photoPending').hidden, pName: g('photoPendingName').textContent,
                     pMeta: g('photoPendingMeta').textContent };
        pendingMusicMeta = null; pendingPhotoMeta = null;
        refreshPendingCards();
        const off = { m: !g('musicPending').hidden, p: !g('photoPending').hidden,
                      mDot: !g('musicTabDot').hidden, pDot: !g('photoTabDot').hidden };
        return { on: on, off: off }; }"""
    for _route in ("/skribl-pad", "/flip"):
        _q = b.new_page(viewport={"width": 900, "height": 1100})
        _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
        _r = _q.evaluate(RA)
        _on, _off = _r["on"], _r["off"]
        check(f"{_route}: a pending track shows its card, the loop and a pending dot",
              _on["m"] and _on["mName"] == "loop.mp3" and _on["mMeta"] == "Loop 0:02–0:06 · 4.5s" and _on["mDot"],
              f"{_on}")
        check(f"{_route}: a pending photo shows its card, a fallback name and its settings",
              _on["p"] and _on["pName"] == "Your image" and _on["pMeta"] == "Fit · 50% opacity", f"{_on}")
        check(f"{_route}: with nothing pending or loaded, both cards AND both dots are hidden",
              not any(_off.values()), f"{_off}")
        _q.close()

    # ---- the timeline keeps its drawing when it has no layout ----------------
    # It was the strip's guard (lib/loopwave.js drawStrip, v315): sizing a
    # canvas from a 0-wide rect CLEARS it, and with the drawer shut as the song
    # decoded the strip stayed blank for the session. lib/musictimeline.js
    # paints only when it has a size, and repaints itself when it gets one (a
    # ResizeObserver). The property, on each editor: a repaint with no layout
    # keeps the last good bitmap.
    print("\nPARITY — the music timeline survives a repaint with the drawer shut")
    STRIP = """() => new Promise((done) => {
        const c = document.getElementById('musicTlCanvas'), stage = document.getElementById('musicTlStage');
        const ink = () => { if (!c.width) return 0;
            const px = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0;
            for (let i = 3; i < px.length; i += 4) if (px[i]) n++; return n; };
        const frames = (n, f) => requestAnimationFrame(() => n > 1 ? frames(n - 1, f) : f());
        const prev = stage.getAttribute('style') || '';
        if (!stage.getBoundingClientRect().width) { done('the music drawer did not open'); return; }
        syncMusicDrawer();
        frames(2, () => { const before = { w: c.width, ink: ink() };
          stage.setAttribute('style', prev + ';display:none');
          syncMusicDrawer();
          frames(3, () => { const after = { w: c.width, ink: ink() };
            stage.setAttribute('style', prev);
            done({ before: before, after: after }); }); }); })"""
    for _route in ("/skribl-pad", "/flip"):
        _q = b.new_page(viewport={"width": 900, "height": 1100})
        _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
        _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        # A real track and the real drawer: the trim track has no box until a
        # track is loaded and the drawer is open, and no positioning escapes a
        # display:none ancestor (the first draft read the canvas's default
        # 300px as a draw and measured nothing).
        _q.set_input_files("#musicInput", files=[{"name": "strip.wav", "mimeType": "audio/wav",
                                                  "buffer": wav_bytes(2.0)}])
        _q.wait_for_function("() => typeof currentAudioBuffer !== 'undefined' && !!currentAudioBuffer", timeout=20000)
        browsing.pad_drawer(_q, "music", settle=0)
        _q.wait_for_timeout(900)
        _r = _q.evaluate(STRIP)
        check(f"{_route}: the timeline paints, and a repaint with no layout leaves it painted",
              isinstance(_r, dict) and _r["before"]["ink"] > 500 and _r["after"] == _r["before"], f"{_r}")
        _q.close()

    # On a phone Play is a bare glyph, so the desktop's pulsing RING drew a
    # hollow outline around nothing — it read as a focus ring stuck on the
    # button (owner, iPhone) — and Flip's wrap clipped it away entirely. The
    # playing state is a tinted disc on both: the element the eye reads as
    # the control carries the accent fill, and nothing draws a ring. Since
    # one Play and Stop that element is the BUTTON on both editors -- Flip's
    # disc used to be a tint on its wrap, and the wrap is bare on a phone
    # now, as the Pad's is (the section "one Play and Stop" compares the two
    # buttons property by property).
    # Since No dinge, the last four (the owner's "yes on all dinge", Nov 18),
    # playing is the pressed look a lit toggle wears: the tint and its steady
    # 1px ring, the lilac at rest all but matching the tint alone. Never a
    # pulse, which is what "never a ring" was there to keep out.
    print("\nPARITY — on a phone, playing is the pressed look on both: a tinted disc and its steady ring")
    DISC = """(o) => { const btn = document.getElementById(o.btn);
        const disc = o.wrap ? btn.closest(o.wrap) : btn;
        const bg = getComputedStyle(disc).backgroundColor.match(/[\\d.]+/g).map(Number);
        return { playing: btn.classList.contains('playing'), bg: bg, anim: getComputedStyle(disc).animationName,
                 ring: [getComputedStyle(disc).boxShadow, getComputedStyle(btn).boxShadow] }; }"""
    for _route, _btn, _wrap, _cv in (("/skribl-pad", "playBtn", None, "#canvas"),
                                     ("/flip", "play", None, "#pad")):
        _q = b.new_page(viewport={"width": 390, "height": 844})
        _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
        _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        for _ in range(2 if _route == "/flip" else 1):
            _bx = _q.locator(_cv).bounding_box()
            _cx, _cy = _bx["x"] + _bx["width"] / 2, _bx["y"] + _bx["height"] / 2
            _q.mouse.move(_cx, _cy); _q.mouse.down()
            for _i in range(30):
                _q.mouse.move(_cx + math.cos(_i / 4) * 60, _cy + math.sin(_i / 4) * 60)
                _q.wait_for_timeout(30)
            _q.mouse.up()
            if _route == "/flip" and _ == 0:
                _q.evaluate("() => addFrame()")
        if _route == "/skribl-pad":
            _q.evaluate("() => { if (recording) document.getElementById('recordBtn').click(); }")
        _q.wait_for_timeout(300)
        _q.evaluate("(id) => document.getElementById(id).click()", _btn)
        try:      # (once its colour has come: 150 ms was a guess, and a busy box read it on the way)
            _q.wait_for_function("(id) => { const e = document.getElementById(id); return e.classList.contains('playing') && !e.getAnimations().length; }", arg=_btn, timeout=3000)
        except Exception:  # noqa: BLE001 -- a pulse never ends: the row reads what is there
            pass
        _d = _q.evaluate(DISC, {"btn": _btn, "wrap": _wrap})
        _bg = _d["bg"]
        _tinted = (len(_bg) == 4 and _bg[3] >= 0.1 and _bg[2] > 200 and _bg[2] > _bg[0] + 80)
        check(f"{_route}: playing at 390px is the pressed look, an accent-tinted disc with its steady 1px ring, no pulse",
              _d["playing"] and _tinted and _d["anim"] == "none"
              and all("inset" in r and r.count("px") == 4 for r in _d["ring"]), f"{_d}")
        _q.close()

    # Tune is a row of the ⋯, which has gone by the time it is open, so the panel
    # names itself, in the row's own word, and beside it is the way out: Done.
    print("\nPARITY — the Tune panel names itself on both, in its row's word, with Done beside it")
    for _route in ("/skribl-pad", "/flip"):
        _q = b.new_page(viewport={"width": 390, "height": 844})
        _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
        _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        _q.evaluate("() => document.getElementById('tuneBtn').click()"); _q.wait_for_timeout(700)
        _t = _q.evaluate("""() => { const t = document.querySelector('#tunePanel .tune-title'); if (!t) return null;
            const r = t.getBoundingClientRect(), el = document.elementFromPoint(r.left + 4, r.top + r.height / 2);
            const w = document.querySelector('#tuneBtn .menu-item-text'), d = document.getElementById('tuneDone'), q = d.getBoundingClientRect(), at = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2);
            const tall = (() => { let n = 0; for (let y = -30; y <= 30; y++) { const e = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2 + y); n += !!e && d.contains(e); } return n; })();
            return { text: t.textContent.trim(), label: w.firstChild.textContent.trim(), done: d.textContent.trim(), reach: !!at && d.contains(at), tall,
                     painted: el === t, first: t.parentNode === document.getElementById('tunePanel').firstElementChild }; }""")
        check(f"{_route}: the open panel shows its title first, and it is its row's name in the ⋯",
              bool(_t) and _t["painted"] and _t["first"] and _t["text"] == _t["label"] == "Tune", str(_t))
        _q.click("#tuneDone"); _q.wait_for_timeout(500)
        _t["left"] = _q.evaluate("() => [document.getElementById('tuneShell').classList.contains('open'), document.getElementById('tuneShell').offsetHeight, document.getElementById('tuneShell').inert, document.getElementById('tuneBtn').getAttribute('aria-expanded')]")
        check(f"{_route}: ...with Done beside it, a whole finger tall, which puts it away (its button in the bar had been the way out, and is gone)",
              _t["done"] == "Done" and _t["reach"] and _t["tall"] >= 43 and _t["left"] == [False, 0, True, "false"], str(_t))
        _q.close()

    # Found by the bottom-bar drawing test: on a phone the Pad's colour drawer
    # opens BELOW the bar and scrolls the page to show itself, which pushes the
    # top of the canvas off the screen -- and closing the drawer disarmed the
    # eyedropper. So nothing near the top of a drawing could be sampled. Flip
    # veils its popout while armed and never had the problem. The pick is made
    # through the page's own controls, and "reachable" is asked of what is
    # PAINTED at the point, not of the canvas's rect.
    print("\nPARITY — on a phone, the eyedropper reaches the top of the drawing")
    for _route, _cv, _opener in (("/skribl-pad", "#canvas", "@pad:draw"), ("/flip", "#pad", "@pad:draw")):
        _q = b.new_page(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
        _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
        _q.evaluate("() => { try { localStorage.clear(); } catch (e) {} }")
        _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
        _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        _drawer = lambda: _q.evaluate(open_draw)
        def _ink(hexc):
            if not _drawer(): open_via(_q, _opener, settle=400)
            _q.click(f'#colorGroup .color-dot[data-color="{hexc}"]'); _q.wait_for_timeout(200)
            browsing.wait_scroll_still(_q)   # Flip closes its panel on a pick, and the page glides home
        _ink("#ffe800")
        if _drawer():
            if _opener.startswith("@pad:"): browsing.pad_drawer_close(_q, settle=400)
            else: _q.click(_opener); _q.wait_for_timeout(400)
        _bx = _q.locator(_cv).bounding_box()
        _q.mouse.move(_bx["x"] + _bx["width"] * 0.2, _bx["y"] + _bx["height"] * 0.06); _q.mouse.down()
        _q.mouse.move(_bx["x"] + _bx["width"] * 0.8, _bx["y"] + _bx["height"] * 0.06, steps=12); _q.mouse.up()
        _q.wait_for_timeout(250)
        _ink("#0078bf")
        if not _drawer(): open_via(_q, _opener, settle=400)   # Flip closes its panel on a pick
        if not _q.locator("#eyedropperBtn").is_visible():
            check(f"{_route}: the eyedropper is reachable in the open colour panel", False, "not visible")
            _q.close(); continue
        _q.click("#eyedropperBtn"); _q.wait_for_timeout(450)
        _pt = _q.evaluate("""(sel) => { const c = document.querySelector(sel), r = c.getBoundingClientRect();
            const x = r.left + r.width * 0.5, y = r.top + r.height * 0.06;
            const el = y >= 0 && y < innerHeight ? document.elementFromPoint(x, y) : null;
            return { x, y, painted: !!el && el.tagName === 'CANVAS' && c.parentElement.contains(el) }; }""", _cv)
        if _pt["painted"]:
            _q.mouse.click(_pt["x"], _pt["y"]); _q.wait_for_timeout(400)
        _got = _q.evaluate("() => color")
        _rgb = [int(_got.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
        check(f"{_route}: with the colour drawer open, the armed eyedropper can reach the top of the canvas and picks from it",
              _pt["painted"] and _rgb[0] > 150 and _rgb[1] > 150 and _rgb[2] < 120,
              f"point at y={_pt['y']:.0f} painted by the canvas: {_pt['painted']}; colour after the pick {_got} "
              "(the stroke there is yellow)")
        # An ABANDONED pick gives the panel back where it was: open, painted, its colours on screen.
        # Armed only after the drawer's own settle re-scrolls (300/700/1200 ms, lib/drawerdetent.js)
        # are spent: inside that window they would put the page back themselves and hide a
        # missing restore -- which is exactly how the first draft of this check went green.
        if not _drawer(): open_via(_q, _opener, settle=0)
        _q.wait_for_timeout(1500)
        if _q.locator("#eyedropperBtn").is_visible():
            _q.click("#eyedropperBtn"); _q.wait_for_timeout(350)
            _q.keyboard.press("Escape"); _q.wait_for_timeout(500)
            # Both ends of the panel: its colours, and its bottom edge -- the Pad's colour row
            # survives a page left at the top, the rest of its drawer does not.
            _back = _q.evaluate("""() => { const p = document.getElementById('drawPanel'), d = document.querySelector('#colorGroup .color-dot');
                if (!p || !d) return null;
                const at = (x, y) => y >= 0 && y < innerHeight ? document.elementFromPoint(x, y) : null;
                const r = d.getBoundingClientRect(), pr = p.getBoundingClientRect();
                const dot = at(r.left + r.width / 2, r.top + r.height / 2), end = at(pr.left + pr.width / 2, pr.bottom - 10);
                return { dotY: Math.round(r.top), endY: Math.round(pr.bottom),
                         colours: !!dot && (dot === d || d.contains(dot)), end: !!end && p.contains(end) }; }""")
            check(f"{_route}: ...and an abandoned pick (Escape) puts the open colour panel back on screen, top to bottom",
                  bool(_back) and _back["colours"] and _back["end"], str(_back))
        _q.close()

    # ---- the media card -------------------------------------------------------
    # THE DRAWER REDESIGN (option A, owner-approved). The Photo | Music tabs and
    # the open drawer were two glass slabs, 8px apart and of different widths
    # (520 against 694 at a desktop width), each with its own rim and shadow.
    # They are ONE card now: #mediaCard wraps the strip and both panels and
    # wears the card's material (the glass until after v324; the menu's paper
    # with its edge since, the drawers mock C), the panel inside goes clear,
    # and the strip sits inset in the card as a track, 16px inside its edge. Fresh, empty drawers, so a tall loaded panel cannot
    # scroll the strip off the top of a phone (lib/drawerdetent.js reveals the
    # panel's END); and every point is on screen before it is asked about.
    print("\nPARITY — the Photo | Music tabs and the open drawer are one card, on both")
    CARD = """(k) => { const g = (id) => document.getElementById(id), card = g('mediaCard'), tabs = g('mediaTabs'), p = g(k + 'Panel');
        if (!card) return { card: false };
        card.scrollIntoView({ block: 'start' });
        const c = card.getBoundingClientRect(), t = tabs.getBoundingClientRect(), r = p.getBoundingClientRect();
        const ps = getComputedStyle(p), ts = getComputedStyle(tabs), cs = getComputedStyle(card);
        const inCard = (x, y) => { if (y < 0 || y >= innerHeight) return 'off-screen'; const e = document.elementFromPoint(x, y); return !!e && card.contains(e); };
        const cx = c.left + c.width / 2, padL = parseFloat(ps.paddingLeft), padR = parseFloat(ps.paddingRight);
        // Inside the card's edge line: the drawers mock gave the card a 1px edge.
        const bl = parseFloat(cs.borderLeftWidth), br = parseFloat(cs.borderRightWidth), bt = parseFloat(cs.borderTopWidth), bb = parseFloat(cs.borderBottomWidth);
        return { card: true,
                 parents: [tabs, g('photoPanel'), g('musicPanel')].every(e => e.parentElement === card),
                 inset: [t.left - c.left - bl, c.right - br - t.right, t.top - c.top - bt],
                 content: Math.abs(t.left - (r.left + padL)) <= 0.5 && Math.abs(t.right - (r.right - padR)) <= 0.5,
                 span: Math.abs(r.left - c.left - bl) <= 0.5 && Math.abs(r.right - c.right + br) <= 0.5 && Math.abs(r.bottom - c.bottom + bb) <= 0.5,
                 seam: [inCard(cx, t.bottom + (r.top - t.bottom) / 2), inCard(cx, r.top + 1)],
                 gap: Math.round(r.top - t.bottom),
                 paper: cs.backgroundColor.startsWith('rgb(') && cs.backdropFilter === 'none' && bt === 1,
                 clear: ps.backgroundColor === 'rgba(0, 0, 0, 0)' && ps.boxShadow === 'none' && ps.backdropFilter === 'none'
                        && ts.backdropFilter === 'none' };
    }"""
    for _route in ("/skribl-pad", "/flip"):
        for _vw, _vp in (("390", {"width": 390, "height": 844}), ("880", {"width": 880, "height": 900}), ("1280", {"width": 1280, "height": 900})):
            _q = b.new_page(viewport=_vp)
            _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
            _q.evaluate("() => { try { localStorage.clear(); } catch (e) {} }")
            _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
            _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
            # (Where the tabs down a computer's side stand, they are what goes from Photo to Music, and there is no strip in the card.)
            _side = _q.evaluate("() => document.documentElement.classList.contains('side-tabs-on')")
            check(f"{_route} at {_vw}: tabs down the side in the widest of these windows, and the strip in the other two", _side == (_vw == "1280"), str(_side))
            for _k in ("photo", "music"):
                browsing.pad_drawer(_q, _k)
                _cur = _q.evaluate(browsing._PAD_CUR)
                _c = _q.evaluate(CARD, _k)
                check(f"{_route} at {_vw}, {_k}: the tabs and the open drawer share one parent card",
                      _cur == _k and _c["card"] and _c["parents"], f"open={_cur!r} {_c}")
                if not _c["card"]:
                    continue
                if _side:
                    _top = _q.evaluate("(k) => { const c = document.getElementById('mediaCard'), r = c.getBoundingClientRect(), p = document.getElementById(k + 'Panel').getBoundingClientRect(); return [document.getElementById('mediaTabs').getClientRects().length, +(p.top - r.top - parseFloat(getComputedStyle(c).borderTopWidth)).toFixed(1)]; }", _k)
                    check(f"{_route} at {_vw}, {_k}: no strip in the card, and the drawer fills it from its top edge", _c["span"] and _top[0] == 0 and abs(_top[1]) <= 0.5, str([_c, _top]))
                else:
                    check(f"{_route} at {_vw}, {_k}: the strip sits inset in the card and lines up with the drawer's content",
                          all(abs(v - 16) <= 0.5 for v in _c["inset"]) and _c["content"] and _c["span"], str(_c))
                    check(f"{_route} at {_vw}, {_k}: the seam between tabs and drawer is painted by the card, not the page",
                          _c["seam"] == [True, True], str(_c))
                check(f"{_route} at {_vw}, {_k}: the card wears the menu's paper with its edge and the drawer inside it is clear",
                      _c["paper"] and _c["clear"], str(_c))
            if _route == "/flip":
                _dlg = _q.evaluate("""() => { const p = document.getElementById('photoPanel');
                    return { role: p.getAttribute('role'), label: p.getAttribute('aria-label'),
                             tabsInDialog: !!document.getElementById('mediaTabs').closest('[role=dialog]') }; }""")
                check(f"/flip at {_vw}: the drawers are still named dialogs, and the tablist is outside them",
                      _dlg == {"role": "dialog", "label": "Background image", "tabsInDialog": False}, str(_dlg))
            browsing.pad_drawer_close(_q, settle=400)
            _gone = _q.evaluate("() => { const c = document.getElementById('mediaCard'); return { open: (" + browsing._PAD_CUR + ")(), display: c ? getComputedStyle(c).display : null }; }")
            check(f"{_route} at {_vw}: closing the drawer takes the whole card with it",
                  _gone["open"] is None and _gone["display"] == "none", str(_gone))
            _q.close()

    # ---- the card follows its own growth ----------------------------------------
    # Opening the drawer brings the card's end on screen; then a song or a photo
    # lands in it, and the file row, the trim strip or the fit controls grow the
    # card below what was revealed. Found re-recording How it works' clips: on
    # both editors, a song left 134-142px of the card below a phone's screen and
    # a photo 201-245px, at 390x640, 390x844 and the owner's 402x874 alike. The
    # file goes in after the drawer has settled, as a picker's does seconds
    # later, and the switch to Music comes first, because Photo and Music empty
    # are the same height (the first fix missed exactly that). The end must be
    # PAINTED, not merely inside the viewport, and the dock must stay below the
    # pinned header: a short phone may stop at that cap with the last row to
    # scroll to, which is the cap working, not the card failing.
    print("\nPARITY — a song or a photo added to the open card brings its end on screen, on both")
    GROWN = """() => { const card = document.getElementById('mediaCard'), h = document.querySelector('.header');
        const dock = document.querySelector('#toolBar, .flip-tools');
        const vh = window.visualViewport ? window.visualViewport.height : innerHeight;
        const r = card.getBoundingClientRect(), x = r.left + r.width / 2, y = r.bottom - 12;
        const at = y >= 0 && y < vh ? document.elementFromPoint(x, y) : null;
        return { below: Math.round(r.bottom - vh), endPainted: !!at && card.contains(at),
                 dockClear: Math.round(dock.getBoundingClientRect().top - h.getBoundingClientRect().bottom),
                 scrolled: Math.round(scrollY) }; }"""
    for _route, _in in (("/skribl-pad", {"photo": "#photoInput", "music": "#musicInput"}),
                        ("/flip", {"photo": "#imageInput", "music": "#musicInput"})):
        for _w, _h in ((390, 844), (402, 874), (390, 640)):
            for _k in ("music", "photo"):
                _gc = b.new_context(viewport={"width": _w, "height": _h}, is_mobile=True, has_touch=True)
                _q = _gc.new_page()
                browsing.goto(_q, BASE, _route); waits.settle(_q, 700)
                _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
                _q.click("#mediaOpenBtn"); waits.settle(_q, 400)
                if _k == "music":
                    _q.click("#mediaTabMusic")
                # The drawer's slide and the scroll that follows it, then the decode,
                # the growth and its scroll below: settled, not guessed.
                waits.settle(_q, 2500)
                _before = _q.evaluate(GROWN)
                if _k == "music":
                    _q.set_input_files(_in[_k], {"name": "t.wav", "mimeType": "audio/wav", "buffer": wav_bytes(4.0)})
                else:
                    _q.set_input_files(_in[_k], {"name": "t.png", "mimeType": "image/png", "buffer": png_bytes(64, 48)})
                waits.settle(_q, 2400)
                _g = _q.evaluate(GROWN)
                check(f"{_route} at {_w}x{_h}: a {'song' if _k == 'music' else 'photo'} added to the open card "
                      "brings its end on screen, painted, and the dock stays below the header",
                      _before["below"] <= 1 and _g["dockClear"] >= 0
                      and ((_g["below"] <= 1 and _g["endPainted"]) or _g["dockClear"] <= 8),
                      f"before {_before}, after {_g}")
                if _k == "music":
                    # A door is not this growth. Its own reveal shows all of what it opens,
                    # its tile kept below the header and the timeline's copy (the owner's
                    # pick A, after #814: the Restart view is taller than the room the
                    # drawer's top leaves on a phone, so the song and the timeline go up
                    # under the header), and the follower must not chase the card past
                    # that: a door opening moves the follower's baseline. This row pinned the
                    # rule before it (the page stopped short of the card's end, the bar kept
                    # below the header) until the owner changed it. A break of either turned
                    # nothing above red, so this is what pins it.
                    _q.click('#musicDoors .dp-tile[data-dp="restart"]'); waits.settle(_q, 1800)
                    _ft = _q.evaluate("""() => { const z = document.getElementById('musicSmooth');
                        const t = document.querySelector('#musicDoors .dp-tile[data-dp="restart"]');
                        const v = document.getElementById(t.getAttribute('aria-controls'));
                        const D = window.SkriblDrawerDetent, f = document.getElementById('musicFollow');
                        const vh = window.visualViewport ? window.visualViewport.height : innerHeight;
                        let lid = D && D.stuckBottom ? D.stuckBottom() : 0;
                        if (f && f.classList.contains('on')) lid = Math.max(lid, f.getBoundingClientRect().bottom);
                        return { first: Math.round(z.getBoundingClientRect().bottom - vh),
                                 end: Math.round(v.getBoundingClientRect().top + v.offsetHeight - vh),
                                 tile: Math.round(t.getBoundingClientRect().top), lid: Math.round(lid) }; }""")
                    check(f"{_route} at {_w}x{_h}: ...and a door shows all it opens: its first control on screen, its"
                          " end too or its tile at the header, never under it",
                          _ft["first"] <= 0 and _ft["tile"] >= _ft["lid"] - 1
                          and (_ft["end"] <= 0 or _ft["tile"] <= _ft["lid"] + 11), str(_ft))
                _gc.close()

    # THE CAP IS HELD, NOT ONLY AIMED AT (lib/drawerdetent.js followGrowth). The
    # check above went red beside other suites on main, the Pad at 390x640 with
    # its dock 9px under the header; alone it drifted in anything from none of
    # eight runs to six of six: the photo's row grows during the glide and the
    # browser's scroll anchoring carries the page past the cap. Whether that drift
    # happens is timing, so this MAKES it -- the page to its end just after the
    # photo lands, the 13px past the cap that was measured -- and asks that it is
    # taken back. Flip's page ends 17px short of its own cap at this size and
    # cannot go past it; the shared code is pinned here, on the Pad.
    _gc = b.new_context(viewport={"width": 390, "height": 640}, is_mobile=True, has_touch=True)
    _q = _gc.new_page()
    browsing.goto(_q, BASE, "/skribl-pad"); waits.settle(_q, 700)
    _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
    _q.click("#mediaOpenBtn"); waits.settle(_q, 400); waits.settle(_q, 2500)
    _q.set_input_files("#photoInput", {"name": "t.png", "mimeType": "image/png", "buffer": png_bytes(64, 48)})
    _q.wait_for_timeout(450)
    _drift = _q.evaluate("""() => { window.scrollTo({ top: document.documentElement.scrollHeight, behavior: 'instant' });
        return Math.round(document.querySelector('#toolBar').getBoundingClientRect().top - document.querySelector('.header').getBoundingClientRect().bottom); }""")
    waits.settle(_q, 1800)
    _held = _q.evaluate(GROWN)
    check("/skribl-pad at 390x640: a photo's glide carried past the cap is taken back, the dock below the header",
          _drift < 0 and 0 <= _held["dockClear"] <= 8, f"pushed to dockClear {_drift}, then {_held}")
    _gc.close()

    # ...BUT A PERSON'S SCROLL IS NOT A DRIFT. The take-back stood for 1.2s
    # after any growth and fought whoever scrolled on in that time: a song
    # added and the page scrolled on to its end came straight back to the cap,
    # three runs of three, and verify_ux's end-of-Music check went red with it
    # whenever its scroll landed inside that window. A song, the Restart door open,
    # the growth's own glide let land, then the end -- inside the window, where the
    # last take-back is still to come -- and the page must stay there.
    _gc = b.new_context(viewport={"width": 390, "height": 664}, is_mobile=True, has_touch=True)
    _q = _gc.new_page()
    browsing.goto(_q, BASE, "/skribl-pad"); waits.settle(_q, 700)
    _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
    browsing.pad_drawer(_q, "music", settle=400)
    _q.set_input_files("#musicInput", {"name": "t.wav", "mimeType": "audio/wav", "buffer": wav_bytes(3, 22050)})
    _q.wait_for_function("() => document.getElementById('musicUploadBtn').classList.contains('loaded')", timeout=15000)
    _q.wait_for_timeout(350)
    _q.click('#musicDoors .dp-tile[data-dp="restart"]'); _q.wait_for_timeout(250)
    _end = _q.evaluate("() => { window.scrollTo({ top: document.documentElement.scrollHeight, behavior: 'instant' }); return Math.round(scrollY); }")
    _q.wait_for_timeout(1400)
    _kept = _q.evaluate("() => Math.round(scrollY)")
    _cap = _q.evaluate(GROWN)
    check("/skribl-pad at 390x664: a song added and the page scrolled on to its end stays there; only a drift is taken back",
          _cap["dockClear"] < -24 and abs(_kept - _end) <= 1, f"scrolled to {_end}, then {_kept}; {_cap}")
    _gc.close()

    # ---- the empty drop area ---------------------------------------------------
    # Until a file is added the row is one quiet drop area: a real button that
    # fills it (a Tab stop the old row never had), a title and one line of
    # hint. No switch, no bin, no adjustments until there is a file for them to
    # act on. The words are read from the RENDERED DOM, so a comment or a
    # DECISIONS entry that quotes the old title cannot pass or fail this.
    print("\nPARITY — the empty drop area, on both")
    EMPTY = """(k) => { const g = (id) => document.getElementById(id), add = g(k + 'AddBtn');
        if (!add) return { add: false };
        add.scrollIntoView({ block: 'center' });
        const r = add.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        const off = [k + 'Toggle', k + 'Remove', k + 'Detail', k + 'BtnLabel'].concat(k === 'photo' ? ['photoThumb'] : [])
          .filter(id => g(id) && g(id).offsetParent !== null);
        return { add: true, painted: !!at && add.contains(at), title: add.querySelector('.dz-title').textContent,
                 hint: add.querySelector('.dz-hint').textContent, showing: off,
                 said: g(k + 'Panel').innerText.split('\\n').map(t => t.trim()).filter(Boolean) }; }"""
    # Music's says whose song it is, once, over the kinds of file (the
    # whole-song mock, "All yes", Dec 22), the same on both.
    WORDS = {"/skribl-pad": {"photo": ("Add a photo", "JPG, PNG, GIF or WebP · or drop one here"),
                             "music": ("Add music", "A song you made, or one you’re allowed to use", "MP3, WAV, M4A or OGG")},
             "/flip": {"photo": ("Add a photo", "JPG, PNG, GIF or WebP · or drop one here"),
                       "music": ("Add music", "A song you made, or one you’re allowed to use", "MP3, WAV, M4A or OGG")}}
    for _route, _in in (("/skribl-pad", {"photo": "#photoInput", "music": "#musicInput"}),
                        ("/flip", {"photo": "#imageInput", "music": "#musicInput"})):
        _q = b.new_page(viewport={"width": 1280, "height": 900})
        _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
        _q.evaluate("() => { try { localStorage.clear(); } catch (e) {} }")
        _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
        _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        for _k in ("photo", "music"):
            browsing.pad_drawer(_q, _k)
            _e = _q.evaluate(EMPTY, _k)
            check(f"{_route}, {_k}: the empty row is one painted add button with its title and hint",
                  _q.evaluate(browsing._PAD_CUR) == _k and _e["add"] and _e["painted"]
                  and (_e["title"], _e["hint"]) == WORDS[_route][_k][:2], str(_e))
            check(f"{_route}, {_k}: ...and nothing that needs a file shows until there is one",
                  _e["add"] and not _e["showing"], str(_e))
            # ONE IDEA, SAID ONCE: the empty drawer says its title and its hint
            # and nothing else. Flip's footers ("Loops while you Flip -- one
            # track for the whole animation") said the hint a second time.
            check(f"{_route}, {_k}: the empty drawer says its title and its hint, and nothing else",
                  _e["add"] and _e["said"] == list(WORDS[_route][_k]), str(_e.get("said")))
            # A tap opens the real picker, end to end. Enter and Space are asked
            # what the APP controls: that the key reaches the button and the
            # button asks this drawer's file input to open, under the user
            # activation the key gave it. Asking Chromium to open three
            # intercepted pickers back to back is not that question -- it
            # cancels about one in seven of the later ones itself, 1 ms after
            # the app's input.click(), with the app having done everything
            # right (measured: 10 misses in 60 drawer passes, every one the
            # second picker, unaffected by a 400 ms pause; main went red on it
            # after #317). The bug this guards is the editors' window Space
            # handlers -- the Pad's grab-pan, Flip's play -- swallowing the key,
            # and a swallowed key never reaches input.click().
            _q.evaluate("""() => { if (window.__inputClicks) return; window.__inputClicks = [];
                const orig = HTMLInputElement.prototype.click;
                HTMLInputElement.prototype.click = function () {
                  window.__inputClicks.push([this.id, navigator.userActivation.isActive]);
                  return orig.call(this); }; }""")
            _chosen = []
            try:
                with _q.expect_file_chooser(timeout=3000) as _fc:
                    _q.click(f"#{_k}AddBtn")
                _fc.value.set_files([])
                _chosen.append("click")
            except Exception:
                pass
            _fv = None
            for _key in ("Enter", "Space"):
                _q.focus(f"#{_k}AddBtn")
                if _key == "Space":
                    # keyboard focus: the Enter before it was the last interaction
                    _fv = _q.evaluate("(k) => document.getElementById(k + 'AddBtn').matches(':focus-visible')", _k)
                _n = _q.evaluate("() => window.__inputClicks.length")
                try:   # a picker that does open is answered, so none is left pending
                    with _q.expect_file_chooser(timeout=1500) as _fc:
                        _q.keyboard.press(_key)
                    _fc.value.set_files([])
                except Exception:
                    pass
                _asked = _q.evaluate("(n) => window.__inputClicks.slice(n)", _n)
                if [_in[_k][1:], True] in _asked:
                    _chosen.append(_key)
            check(f"{_route}, {_k}: a tap on it, or Enter or Space on it, opens the file picker",
                  _chosen == ["click", "Enter", "Space"],
                  f"tap opened the picker, keys asked the input: {_chosen} (keyboard focus: {_fv})")
        waits.help_in(_q)
        _old = _q.evaluate("""() => [document.getElementById('photoPanel').innerText,
            [...document.querySelectorAll('#helpDrawer .help-pill')].map(e => e.textContent).join('|')]
            .some(t => t.includes('Add an image'))""")
        check(f"{_route}: 'Add an image' is gone from the drawer and from How it works",
              _old is False, "the empty title and the help pill say 'Add a photo'")
        _q.close()

    # ---- the hint never strands a word --------------------------------------
    # Where the hint wraps (a phone, and the break point is the FONT's: this
    # box renders Liberation Sans, the owner's phone SF), it splits evenly --
    # text-wrap: balance -- instead of leaving one word on a line of its own
    # ("drawing", at 360 and 375). Lines are read from where each WORD paints,
    # and a word that is not laid out at all (the drop, on a phone) is not said.
    print("\nPARITY — a wrapping hint strands no word, on both")
    LINES = """(k) => { const h = document.querySelector('#' + k + 'AddBtn .dz-hint'); if (!h) return null;
        const r = document.createRange(), lines = []; let top = null;
        const walk = document.createTreeWalker(h, NodeFilter.SHOW_TEXT);
        for (let n = walk.nextNode(); n; n = walk.nextNode()) {
          const re = /\\S+/g; let m;
          while ((m = re.exec(n.data))) {
            r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length);
            const rs = r.getClientRects(); if (!rs.length) continue;
            const t = Math.round(rs[0].top);
            if (top === null || Math.abs(t - top) > 3) { lines.push([]); top = t; }
            lines[lines.length - 1].push(m[0]);
          } }
        return lines; }"""
    _strand, _said = [], {}
    for _route in ("/skribl-pad", "/flip"):
        for _vw in (360, 375):
            _ctx = b.new_context(viewport={"width": _vw, "height": 800}, device_scale_factor=2, is_mobile=True, has_touch=True)
            _q = _ctx.new_page()
            _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
            _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
            for _k in ("photo", "music"):
                browsing.pad_drawer(_q, _k)
                _ln = _q.evaluate(LINES, _k)
                if not _ln or (len(_ln) > 1 and len(_ln[-1]) < 2):
                    _strand.append(f"{_route} {_vw} {_k}: {_ln}")
                if _k == "photo":
                    _said[f"{_route} {_vw}"] = " ".join(w for _l in (_ln or []) for w in _l)
            _ctx.close()
    check("the empty rows' hints, where they wrap at 360 and 375, never leave one word alone on a line",
          not _strand, "; ".join(_strand))

    # THE DROP IS A MOUSE'S PROMISE (the posting mock's plain words). A phone,
    # with nothing to drop from, says the photo's file types only, and a tap
    # on the box already opens the photos; a desk, where there is a pointer
    # to drag with, says the drop too. Read from the words that are laid out,
    # since the markup holds both.
    print("\nPARITY — the photo box says the drop only where there is a pointer, on both")
    for _route in ("/skribl-pad", "/flip"):
        _q = b.new_page(viewport={"width": 1280, "height": 900})
        _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
        _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        browsing.pad_drawer(_q, "photo")
        _said[f"{_route} 1280"] = " ".join(w for _l in (_q.evaluate(LINES, "photo") or []) for w in _l)
        _q.close()
    check("on a phone, the photo box says its file types only: there is nothing to drop from",
          all(_said.get(f"{_r} {_w}") == "JPG, PNG, GIF or WebP" for _r in ("/skribl-pad", "/flip") for _w in (360, 375)),
          str(_said))
    check("...and on a desk it says the drop too",
          all(_said.get(f"{_r} 1280") == "JPG, PNG, GIF or WebP · or drop one here" for _r in ("/skribl-pad", "/flip")),
          str(_said))

    # ---- the bin ------------------------------------------------------------
    # The red Remove pill is a quiet bin now, and it asks first, as the
    # saved-drafts bin does: the first tap arms it ("Remove?", in the danger
    # colour, its name saying what the next tap does, spoken through
    # #confirmStatus), a tap anywhere else stands it down, and the second tap
    # removes. REAL clicks throughout, because the defect this guards is a
    # click that reaches the row behind the bin and opens the file picker.
    # TWO GUARDS keep it from reaching the row on each editor -- the row's own
    # handler ignores the bin, and the bin's handler stops the click -- so a
    # mutation that removes one of them alone stays green here, correctly; the
    # arming capture on the row (lib/pendingcards.js) is a third for the first
    # tap. Removing the file hands focus to the add button, never to <body>.
    print("\nPARITY — the bin asks once, then removes, on both")
    BIN = """(k) => { const g = (id) => document.getElementById(id), bin = g(k + 'Remove'), t = g('photoThumb');
        bin.scrollIntoView({ block: 'center' });
        const r = bin.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        const probe = document.createElement('span'); probe.style.color = 'var(--danger)'; document.body.appendChild(probe);
        const danger = getComputedStyle(probe).color; probe.remove();
        return { cur: (""" + browsing._PAD_CUR + """)(), loaded: g(k + 'UploadBtn').classList.contains('loaded'),
                 armed: bin.classList.contains('armed'), label: bin.getAttribute('aria-label'),
                 said: g('confirmStatus').textContent, text: bin.innerText.trim(),
                 red: getComputedStyle(bin).color === danger, painted: !!at && bin.contains(at),
                 add: g(k + 'AddBtn').offsetParent !== null, name: g(k + 'BtnLabel').textContent,
                 src: k === 'photo' ? t.hasAttribute('src') : null, focus: document.activeElement && document.activeElement.id,
                 meta: g(k + 'BtnMeta').offsetParent !== null,
                 ask: (a => a && a.offsetParent !== null ? a.textContent : null)(g(k + 'UploadBtn').querySelector('.dz-ask')),
                 askRed: (a => !!a && getComputedStyle(a).color === danger)(g(k + 'UploadBtn').querySelector('.dz-ask')) }; }"""
    # The switch's box, and what is PAINTED at a point (a rect is not a paint).
    SWBOX = """(k) => { const r = document.getElementById(k + 'Toggle').getBoundingClientRect();
        return [r.left, r.top, r.width, r.height]; }"""
    AT = """([x, y]) => { const e = document.elementFromPoint(x, y); return e ? (e.closest('[id]') || e).id : null; }"""
    FILES = {"photo": {"name": "t.png", "mimeType": "image/png", "buffer": IMG},
             "music": {"name": "t.wav", "mimeType": "audio/wav", "buffer": AUD}}
    NOUN = {"photo": "the photo", "music": "the track"}
    for _route, _in in (("/skribl-pad", {"photo": "#photoInput", "music": "#musicInput"}),
                        ("/flip", {"photo": "#imageInput", "music": "#musicInput"})):
        _q = b.new_page(viewport={"width": 1280, "height": 900})
        _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
        _q.evaluate("() => { try { localStorage.clear(); } catch (e) {} }")
        _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
        _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        _pickers, _handed = [], []
        _q.on("filechooser", lambda fc, _p=_pickers: _p.append(1))
        _ok, _why, _moved, _spaced = True, [], [], []
        for _k in ("photo", "music"):
            _f = FILES[_k]
            browsing.pad_drawer(_q, _k)
            _q.set_input_files(_in[_k], _f)
            _q.wait_for_function("(k) => document.getElementById(k + 'UploadBtn').classList.contains('loaded')", arg=_k, timeout=20000)
            # Past the growth's last re-assert first: lib/drawerdetent.js holds the
            # card's end on screen until 1.2s after a file lands, and with the
            # timeline's taller drawer the bin brought to the middle moves the page
            # up into that hold, which then moved the switch between the two reads
            # (18px on the Pad, 42 on Flip). The arming is what this reads.
            _q.wait_for_timeout(1300)
            _q.evaluate(f"() => document.getElementById('{_k}Remove').scrollIntoView({{ block: 'center' }})")
            _sw0 = _q.evaluate(SWBOX, _k)
            _q.click(f"#{_k}Remove"); _q.wait_for_timeout(400)   # past the bin's colour transition
            _a = _q.evaluate(BIN, _k)
            # Armed, the bin keeps its 36px box -- the icon goes red on a red
            # tint -- and the QUESTION takes the subtitle's line. The old armed
            # bin widened into a "Remove?" pill that grew left over the switch,
            # so the next tap aimed at the switch removed the file.
            _armed = (_a["loaded"] and _a["armed"] and _a["label"] == f"Tap again to remove {_f['name']}"
                      and _a["said"] == _a["label"] and _a["text"] == "" and _a["red"] and _a["painted"]
                      and _a["ask"] == "Tap the bin again to remove" and _a["askRed"] and not _a["meta"])
            _sw1 = _q.evaluate(SWBOX, _k)
            _at = _q.evaluate(AT, [_sw0[0] + _sw0[2] / 2, _sw0[1] + _sw0[3] / 2])
            _still = (all(abs(u - v) < 0.5 for u, v in zip(_sw0, _sw1)) and _at == f"{_k}Toggle")
            if not _still:
                _moved.append(f"{_k}: switch {_sw0} -> {_sw1} once armed; its old centre now paints #{_at}")
            _q.click(f"#{_k}BtnLabel"); _q.wait_for_timeout(150)
            _d = _q.evaluate(BIN, _k)
            _stood = _d["loaded"] and not _d["armed"] and _d["label"] == f"Remove {NOUN[_k]}"
            _q.click(f"#{_k}Remove"); _q.wait_for_timeout(100)
            _q.click(f"#{_k}Remove"); _q.wait_for_timeout(400)
            _r = _q.evaluate(BIN, _k)
            _gone = (_r["cur"] == _k and not _r["loaded"] and _r["add"] and _r["name"] == "" and _r["src"] in (False, None))
            # And by keyboard: Enter arms, Enter removes, and focus lands on the add button.
            _q.set_input_files(_in[_k], _f)
            _q.wait_for_function("(k) => document.getElementById(k + 'UploadBtn').classList.contains('loaded')", arg=_k, timeout=20000)
            _q.wait_for_timeout(300)
            _q.focus(f"#{_k}Remove"); _q.keyboard.press("Enter"); _q.wait_for_timeout(100)
            _ka = _q.evaluate(BIN, _k)
            _q.keyboard.press("Enter"); _q.wait_for_timeout(400)
            _kr = _q.evaluate(BIN, _k)
            _keys = _ka["armed"] and _ka["loaded"] and not _kr["loaded"] and _kr["focus"] == f"{_k}AddBtn"
            if not (_armed and _stood and _gone and _keys):
                _ok = False
                _why.append(f"{_k}: armed={_a} stood-down={_d} removed={_r} keys armed={_ka} removed={_kr}")
            # ...and the other way: a file attached while the add button has
            # focus hands focus to the switch, which is what took its place.
            _q.set_input_files(_in[_k], _f)
            _q.wait_for_function("(k) => document.getElementById(k + 'UploadBtn').classList.contains('loaded')", arg=_k, timeout=20000)
            _q.wait_for_timeout(300)
            _handed.append((_k, _q.evaluate("() => document.activeElement && document.activeElement.id")))
            # Space flips the switch it was handed to (role=switch, WAI-ARIA),
            # and flips it back. Both editors' window Space handlers ate it.
            _s0 = _q.get_attribute(f"#{_k}Toggle", "aria-checked")
            _q.keyboard.press("Space"); _q.wait_for_timeout(150)
            _s1 = _q.get_attribute(f"#{_k}Toggle", "aria-checked")
            _q.keyboard.press("Space"); _q.wait_for_timeout(150)
            _s2 = _q.get_attribute(f"#{_k}Toggle", "aria-checked")
            _spaced.append((_k, _s0, _s1, _s2))
        check(f"{_route}: the bin asks once, then removes -- by pointer and by keyboard",
              _ok and not _pickers, "; ".join(_why) + (f"; the file picker opened {len(_pickers)} time(s)" if _pickers else ""))
        check(f"{_route}: a file attached from the focused add button hands focus to the switch that replaced it",
              _handed == [("photo", "photoToggle"), ("music", "musicToggle")], str(_handed))
        check(f"{_route}: arming the bin moves nothing -- the switch keeps its box, and its centre is still the switch",
              len(_moved) == 0, "; ".join(_moved))
        check(f"{_route}: Space on the keyboard-focused switch turns it off and on again",
              _spaced == [("photo", "true", "false", "true"), ("music", "true", "false", "true")], str(_spaced))
        _q.close()

    # ---- drops --------------------------------------------------------------
    # "or drop one here" is a promise on both editors, and Flip had no drop
    # handling at all. The card takes the drop, anywhere on it (the tabs, the
    # edge, the row), checks it is the right kind of file, and hands it to the
    # drawer's own input. The highlight does not flicker as the pointer crosses
    # the row's own children. The WRONG kind is refused with nothing attached:
    # a video on the music drawer, a BMP on the photo drawer -- real PNG and WAV
    # bytes under the wrong type, so a missing type check shows as an attach.
    # On the Pad the input's change handler checks the type too (two guards),
    # so dropping the card's check alone stays green there and goes red on Flip.
    print("\nPARITY — a file dropped on the drawer is taken, on both")
    DROP = """async ([k, onto, name, type, b64]) => {
        const bytes = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
        const dt = new DataTransfer(); dt.items.add(new File([bytes], name, { type }));
        const el = document.querySelector(onto);
        const over = new DragEvent('dragover', { bubbles: true, cancelable: true, dataTransfer: dt });
        el.dispatchEvent(over);
        const z = document.getElementById(k + 'UploadBtn'), lit = z.classList.contains('drag-over');
        z.dispatchEvent(new DragEvent('dragleave', { bubbles: true, relatedTarget: z.querySelector('.dz-title') }));
        const steady = z.classList.contains('drag-over');
        el.dispatchEvent(new DragEvent('drop', { bubbles: true, cancelable: true, dataTransfer: dt }));
        const unlit = !z.classList.contains('drag-over');
        for (let i = 0; i < 50 && !z.classList.contains('loaded'); i++) await new Promise(r => setTimeout(r, 100));
        return { prevented: over.defaultPrevented, lit, steady, unlit, loaded: z.classList.contains('loaded'),
                 name: document.getElementById(k + 'BtnLabel').textContent,
                 dot: !document.getElementById(k + 'TabDot').hidden }; }"""
    import base64 as _b64
    _PNG64, _WAV64 = _b64.b64encode(IMG).decode(), _b64.b64encode(AUD).decode()
    for _route in ("/skribl-pad", "/flip"):
        _q = b.new_page(viewport={"width": 1280, "height": 900})
        _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
        _q.evaluate("() => { try { localStorage.clear(); } catch (e) {} }")
        _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
        _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        browsing.pad_drawer(_q, "photo")
        _bad_p = _q.evaluate(DROP, ["photo", "#photoUploadBtn", "x.bmp", "image/bmp", _PNG64])
        _good_p = _q.evaluate(DROP, ["photo", "#photoUploadBtn", "d.png", "image/png", _PNG64])
        # A row that holds a file takes no drop -- but the page has accepted
        # the drag (the copy cursor), so it has to say why nothing happened.
        _MSG = "#toast" if _route == "/skribl-pad" else "#flipChip"
        _q.evaluate(f"() => {{ const m = document.querySelector('{_MSG}'); if (m) m.textContent = ''; }}")
        _full_p = _q.evaluate(DROP, ["photo", "#photoUploadBtn", "e.png", "image/png", _PNG64])
        _full_said = _q.evaluate(f"() => {{ const m = document.querySelector('{_MSG}'); return m ? m.textContent : null; }}")
        browsing.pad_drawer(_q, "music")
        _bad_m = _q.evaluate(DROP, ["music", "#mediaTabs", "x.mp4", "video/mp4", _WAV64])
        _good_m = _q.evaluate(DROP, ["music", "#mediaTabs", "d.wav", "audio/wav", _WAV64])
        check(f"{_route}: a file dropped anywhere on the card is taken, and the wrong kind is refused",
              _bad_p["prevented"] and not _bad_p["loaded"] and not _bad_m["loaded"]
              and _good_p["loaded"] and _good_p["name"] == "d.png" and _good_p["dot"]
              and _good_m["loaded"] and _good_m["name"] == "d.wav" and _good_m["dot"],
              f"photo: bmp {_bad_p}, png {_good_p}; music on the tabs: mp4 {_bad_m}, wav {_good_m}")
        check(f"{_route}: a file dropped on a row that already holds one is not taken, and the page says why",
              _full_p["name"] == "d.png" and _full_said == "Remove the photo first to add another",
              f"row {_full_p}; said {_full_said!r}")
        check(f"{_route}: the drop area lights while a file is over it, steadily, and goes out on the drop",
              all(r["lit"] and r["steady"] and r["unlit"] for r in (_good_p, _good_m)),
              f"photo {_good_p}; music {_good_m}")
        _q.close()

    # ---- the switch after a draft opens (Pad) --------------------------------
    # A Pad draft stores no on/off switch: what it saved is what it shows. A
    # switch left OFF by the session before used to survive the open, so the
    # row said "Hidden · Fill" over a photo loadSkribl had painted -- and that
    # captureCurrentFrame would post -- and "Muted" over the draft's own track.
    # The words are compared with what the page DOES, not with a constant.
    # (Flip is not asked: applyPayload sets both switches from the payload.)
    print("\nPARITY — a draft opened over a switched-off row: the row says what the page does (Pad)")
    _q = b.new_page(viewport={"width": 1280, "height": 900})
    _q.goto(BASE + "/skribl-pad", wait_until="load"); _q.wait_for_timeout(700)
    _q.evaluate("() => { try { localStorage.clear(); } catch (e) {} }")
    _q.goto(BASE + "/skribl-pad", wait_until="load"); _q.wait_for_timeout(700)
    _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
    browsing.pad_drawer(_q, "photo")
    _q.set_input_files("#photoInput", FILES["photo"])
    _q.wait_for_function("() => document.getElementById('photoUploadBtn').classList.contains('loaded')", timeout=20000)
    _q.click("#photoToggle"); _q.wait_for_timeout(200)
    _off = _q.evaluate("() => [document.getElementById('photoBtnMeta').textContent, photoBgImg.style.display]")
    _q.evaluate("(b64) => loadSkribl({ version: 1, strokes: [], photo: { data: 'data:image/png;base64,' + b64, name: 'd.png', fit: 'cover' } })", _PNG64)
    _q.wait_for_timeout(800)
    _ld = _q.evaluate("""() => ({ meta: document.getElementById('photoBtnMeta').textContent, shown: photoBgImg.style.display !== 'none',
        sw: document.getElementById('photoToggle').getAttribute('aria-checked') })""")
    check("Pad: a draft's photo opened over a switched-off row is shown, and the row and switch say so",
          _off[1] == "none" and _off[0].startswith("Hidden")
          and _ld["shown"] and _ld["meta"].startswith("Behind the drawing") and _ld["sw"] == "true",
          f"switched off: {_off}; after the draft opened: {_ld}")
    browsing.pad_drawer(_q, "music")
    _q.set_input_files("#musicInput", FILES["music"])
    _q.wait_for_function("() => document.getElementById('musicUploadBtn').classList.contains('loaded')", timeout=20000)
    _q.wait_for_timeout(300)
    _q.click("#musicToggle"); _q.wait_for_timeout(200)
    _moff = _q.evaluate("() => [document.getElementById('musicBtnMeta').textContent, musicEnabled]")
    _q.evaluate("(b64) => loadSkribl({ version: 1, strokes: [], music: { data: 'data:audio/wav;base64,' + b64, name: 'd.wav' } })", _WAV64)
    _q.wait_for_function("() => document.getElementById('musicUploadBtn').classList.contains('loaded')", timeout=20000)
    _q.wait_for_timeout(800)
    _ml = _q.evaluate("""() => ({ meta: document.getElementById('musicBtnMeta').textContent, on: musicEnabled,
        sw: document.getElementById('musicToggle').getAttribute('aria-checked') })""")
    check("Pad: a draft's track opened over a switched-off row plays, and the row and switch say so",
          _moff[0].startswith("Muted") and _moff[1] is False
          and _ml["on"] is True and _ml["meta"].startswith("Loops under the drawing") and _ml["sw"] == "true",
          f"switched off: {_moff}; after the draft opened: {_ml}")
    _q.close()

    # ---- the re-add card stands in for BOTH faces ------------------------------
    # A draft that kept a file's settings but not its bytes shows the re-add
    # card where the row was. It has to hide the whole row -- drop area and file
    # face alike -- on both editors (verify_amber reads only the row's hidden
    # property, on Flip's music). And the card takes a dropped file too: the
    # saved fit comes back with it, and the row says so.
    print("\nPARITY — the re-add card hides both faces of the row, and takes a drop, on both")
    for _route in ("/skribl-pad", "/flip"):
        _q = b.new_page(viewport={"width": 1280, "height": 900})
        _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
        _q.evaluate("() => { try { localStorage.clear(); } catch (e) {} }")
        _q.goto(BASE + _route, wait_until="load"); _q.wait_for_timeout(700)
        _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        browsing.pad_drawer(_q, "photo")
        _q.evaluate("() => { pendingPhotoMeta = { name: 'd.png', fit: 'contain' }; refreshPendingCards(); }")
        _q.wait_for_timeout(150)
        _rc = _q.evaluate("""() => { const g = (id) => document.getElementById(id), c = g('photoPending');
            c.scrollIntoView({ block: 'center' });
            const r = c.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
            return { cur: (""" + browsing._PAD_CUR + """)(), card: !!at && c.contains(at),
                     hidden: ['photoAddBtn', 'photoBtnLabel', 'photoThumb'].filter(id => g(id).offsetParent !== null) }; }""")
        check(f"{_route}: the re-add card shows, painted, and neither face of the row is behind it",
              _rc["cur"] == "photo" and _rc["card"] and not _rc["hidden"], str(_rc))
        _ra = _q.evaluate(DROP, ["photo", "#photoPending", "d.png", "image/png", _PNG64])
        _q.wait_for_timeout(700)
        _meta = _q.evaluate("() => ({ meta: document.getElementById('photoBtnMeta').textContent, card: !document.getElementById('photoPending').hidden })")
        check(f"{_route}: a file dropped on the re-add card is taken, and the row says the fit it brought back",
              _ra["loaded"] and _ra["name"] == "d.png" and _meta == {"meta": "Behind the drawing · Fit", "card": False},
              f"{_ra} {_meta}")
        _q.close()

    # ---- the starting colour and the lens ---------------------------------
    # Owner: "change the starting color on the pad and flip to the purple that
    # is pad's signature color". A fresh editor starts on #7c5cff with that
    # swatch ringed and the pen button inked in it -- on BOTH, because one
    # editor starting white while the other starts purple is the drift this
    # suite exists to catch.
    print("\nPARITY — a fresh editor starts on Skribl purple, ringed, on both")
    _lctx = b.new_context(viewport={"width": 1400, "height": 900})

    def _fresh(ctx, route):
        q = ctx.new_page()
        q.goto(BASE + route, wait_until="load"); waits.settle(q, 600)
        q.evaluate("() => { try { localStorage.clear(); } catch (e) {} }")
        q.goto(BASE + route, wait_until="load"); waits.settle(q, 800)
        q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        return q

    for _route in ("/skribl-pad", "/flip"):
        _q = _fresh(_lctx, _route)
        _st = _q.evaluate("""() => {
            const dots = [...document.querySelectorAll('#colorGroup .color-dot[data-color]')];
            const on = [...document.querySelectorAll('#colorGroup .color-dot.active')];
            const sw = document.getElementById('penSwoosh'); let purple = 0;
            if (sw && sw.width) { const d = sw.getContext('2d').getImageData(0, 0, sw.width, sw.height).data;
              for (let i = 0; i < d.length; i += 4)
                if (d[i + 3] > 200 && Math.abs(d[i] - 124) < 16 && Math.abs(d[i + 1] - 92) < 16 && d[i + 2] > 235) purple++; }
            return { color, first: dots[0] && dots[0].dataset.color, name: dots[0] && dots[0].getAttribute('aria-label'),
                     ringed: on.map(d => d.dataset.color || d.id), purple }; }""")
        check(f"{_route}: a fresh editor starts on #7c5cff (Skribl purple), the first swatch, and only it is ringed",
              _st["color"] == "#7c5cff" and _st["first"] == "#7c5cff" and _st["name"] == "Skribl purple"
              and _st["ringed"] == ["#7c5cff"], str(_st))
        check(f"{_route}: ...and the pen button's swoosh is inked in it",
              _st["purple"] > 20, str(_st))
        _q.close()

    # THE LENS. Arming puts it on the drawing, it sits on the point it reads,
    # the ring's top is what a pick takes and its bottom the pen now, and what
    # it shows is what it picks. Mouse and keyboard on a desktop; touch, the
    # handle, the tap and the cancel on a phone. Everything is asked of what
    # is PAINTED (elementFromPoint, canvas pixels), never only of a rect.
    LS = "() => (_eyedropper && _eyedropper.lensState) ? _eyedropper.lensState() : null"
    SETC = "(h) => (typeof setPenColor === 'function' ? setPenColor(h) : setColor(h))"
    ARMED = "() => document.getElementById('eyedropperBtn').classList.contains('picking')"
    PAINTED = """(sel) => { const e = document.querySelector(sel); if (!e || e.hidden) return false;
        const r = e.getBoundingClientRect(), pe = e.style.pointerEvents; e.style.pointerEvents = 'auto';
        const h = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); e.style.pointerEvents = pe;
        return !!h && e.contains(h); }"""
    LENS_C = """() => { const l = document.querySelector('.eyedropper-lens'), r = l.getBoundingClientRect();
        return { x: r.left + r.width / 2, y: r.top + r.height / 2, w: r.width, left: r.left, right: r.right,
                 top: r.top, bottom: r.bottom, vw: innerWidth, vh: innerHeight }; }"""
    # The ring's two halves, read off the lens canvas at 12 and 6 o'clock.
    RING = """() => { const cv = document.querySelector('.eyedropper-lens canvas'), k = cv.width / 116;
        const g = cv.getContext('2d'), px = (x, y) => { const d = g.getImageData(Math.round(x * k), Math.round(y * k), 1, 1).data;
          return '#' + [d[0], d[1], d[2]].map(v => v.toString(16).padStart(2, '0')).join(''); };
        return { top: px(58, 2.5), bottom: px(58, 113.5), chip: document.querySelector('.eyedropper-lens-chip').textContent }; }"""
    # The middle of the run of one ink down the canvas's centre column, found
    # the way the editor's own sampler reads (getPos/pos + the composited stage).
    YEL = """([sel, want]) => { const c = document.querySelector(sel), r = c.getBoundingClientRect();
        const art = (typeof padArtwork === 'function') ? padArtwork() : paintArtwork();
        // At the artwork's own ratio: on a canvas grown past 1:1 it is made at
        // the canvas's (B), not the screen's.
        const P = (typeof getPos === 'function') ? getPos : pos, d = art.width / ((typeof CW !== 'undefined' && CW) ? CW : authoredW);
        const g = art.getContext('2d'), x = Math.floor(r.left + r.width * 0.5) + 0.5, run = [];
        for (let y = Math.floor(r.top) + 0.5; y < r.bottom; y++) {
          const p = P({ clientX: x, clientY: y }), q = g.getImageData(Math.floor(p.x * d), Math.floor(p.y * d), 1, 1).data;
          if (Math.abs(q[0] - want[0]) < 16 && Math.abs(q[1] - want[1]) < 16 && Math.abs(q[2] - want[2]) < 16) run.push(y);
          else if (run.length) break; }
        return run.length ? { x, y: run[Math.floor(run.length / 2)] } : null; }"""

    def _near(a, b, tol=8):
        """Ring pixels are antialiased where the arc meets its hairline edge."""
        return all(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) <= tol for i in (1, 3, 5))

    def _stroke(q, cv, touch, cdp, frac_y, hexc):
        q.evaluate(SETC, hexc)
        bx = q.locator(cv).bounding_box()
        y = bx["y"] + bx["height"] * frac_y
        pts = [(bx["x"] + bx["width"] * (0.2 + 0.6 * s / 20), y) for s in range(21)]
        if touch:
            cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": pts[0][0], "y": pts[0][1]}]})
            for x_, y_ in pts[1:]:
                cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x_, "y": y_}]})
            cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        else:
            q.mouse.move(*pts[0]); q.mouse.down()
            for x_, y_ in pts[1:]:
                q.mouse.move(x_, y_)
            q.mouse.up()
        q.wait_for_timeout(250)
        return pts[-1]

    print("\nPARITY — the lens, with a mouse and a keyboard")
    for _route, _cv in (("/skribl-pad", "#canvas"), ("/flip", "#pad")):
        _q = _fresh(_lctx, _route)
        _stroke(_q, _cv, False, None, 0.5, "#ffe800")
        _end = _stroke(_q, _cv, False, None, 0.7, "#ff48b0")
        # In the DRAWING's coordinates: opening the drawer can move the canvas.
        _endS = _q.evaluate("(p) => ((typeof getPos === 'function') ? getPos : pos)({ clientX: p[0], clientY: p[1] })", list(_end))
        _q.evaluate(SETC, "#00a95c")
        browsing.pad_drawer(_q, "draw", settle=400)
        _q.click("#eyedropperBtn"); _q.wait_for_timeout(400)
        _s0 = _q.evaluate(LS)
        _pill = _q.evaluate("""() => { const p = document.querySelector('.eyedropper-pill'), c = p && p.querySelector('button');
            if (!p || p.hidden || !c) return null; const r = c.getBoundingClientRect();
            const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
            const edge = document.elementFromPoint(r.left + r.width / 2, r.top - 4);
            return { text: p.textContent, cancel: hit === c, grown: edge === c, h: r.height,
                     live: (document.querySelector('.eyedropper-live') || {}).textContent || '' }; }""")
        check(f"{_route}: arming shows the pill with its words and a painted Cancel, and says it once to a screen reader",
              bool(_pill) and _pill["text"].startswith("Click your drawing to pick a colour") and _pill["cancel"]
              and _pill["grown"] and "Enter picks" in _pill["live"], str(_pill))
        # THE BAR IS THE TOASTS' CLEAR GLASS, ITS CANCEL THE STEP ON THE GLASS (No
        # dinge's leftovers, the owner's "All yes", Nov 17): the bar was a grey
        # glass in dark. The same on the Pad and on Flip, light and dark.
        _gl = {}
        _th0 = _q.evaluate("() => document.documentElement.getAttribute('data-theme')")
        for _th in ("light", "dark"):
            _q.evaluate("(t) => document.documentElement.setAttribute('data-theme', t)", _th); _q.wait_for_timeout(200)
            _gl[_th] = _q.evaluate("""() => { const e = document.querySelector('.eyedropper-pill'), p = document.createElement('i');
                p.style.cssText = 'position:absolute;width:0;height:0;background-color:var(--chip-glass)'; e.appendChild(p);
                const want = getComputedStyle(p).backgroundColor; p.remove();
                return { got: getComputedStyle(e).backgroundColor, want, cancel: getComputedStyle(e.querySelector('.eyedropper-pill-cancel')).backgroundColor }; }""")
        _q.evaluate("(t) => t ? document.documentElement.setAttribute('data-theme', t) : document.documentElement.removeAttribute('data-theme')", _th0)
        _q.wait_for_timeout(200)
        check(f"{_route}: the eyedropper's bar is the toasts' clear glass, and its Cancel the step on the glass (#45397a dark, the lilac light)",
              all(v["got"] == v["want"] for v in _gl.values()) and _gl["dark"]["cancel"] == "rgb(69, 57, 122)"
              and _gl["light"]["cancel"] == "rgb(231, 224, 255)", str(_gl))
        check(f"{_route}: arming puts the lens ON the drawing, at the last point the pen touched",
              bool(_s0) and _q.evaluate(PAINTED, ".eyedropper-lens")
              and abs(_s0["stage"]["x"] - _endS["x"]) <= 2.5 and abs(_s0["stage"]["y"] - _endS["y"]) <= 2.5,
              f"lens {_s0}, last pen point (stage) {_endS}")
        _t = _q.evaluate(YEL, [_cv, [255, 232, 0]])
        _q.mouse.move(_t["x"] - 30, _t["y"] - 40); _q.mouse.move(_t["x"], _t["y"], steps=6); _q.wait_for_timeout(250)
        _s1, _lc, _ring = _q.evaluate(LS), _q.evaluate(LENS_C), _q.evaluate(RING)
        check(f"{_route}: the lens follows the mouse and sits centred on the point it reads",
              abs(_s1["x"] - _t["x"]) <= 1 and abs(_s1["y"] - _t["y"]) <= 1
              and abs(_lc["x"] - _s1["x"]) <= 1 and abs(_lc["y"] - _s1["y"]) <= 1,
              f"pointer {_t}, lens point {_s1}, lens centre {_lc}")
        check(f"{_route}: the ring's top is the colour it will pick, its bottom the pen now, the chip names the pick",
              _s1["hex"] == "#ffe800" and _near(_ring["top"], "#ffe800") and _near(_ring["bottom"], "#00a95c")
              and _ring["chip"] == "#FFE800", f"{_s1} {_ring}")
        _q.keyboard.press("ArrowRight"); _q.keyboard.press("Shift+ArrowDown"); _q.wait_for_timeout(150)
        _s2 = _q.evaluate(LS)
        check(f"{_route}: arrows nudge the lens one pixel, Shift+arrow ten",
              _s2["x"] - _s1["x"] == 1 and _s2["y"] - _s1["y"] == 10, f"{_s1} -> {_s2}")
        _q.keyboard.press("Shift+ArrowUp"); _q.wait_for_timeout(150)
        _q.keyboard.press("Enter"); _q.wait_for_timeout(300)
        _c = _q.evaluate("() => color")
        check(f"{_route}: Enter picks what the lens shows, and the pick ends the armed state",
              _c == "#ffe800" and not _q.evaluate(ARMED) and not _q.evaluate(PAINTED, ".eyedropper-lens")
              and not _q.evaluate(PAINTED, ".eyedropper-pill"), f"colour {_c}, armed {_q.evaluate(ARMED)}")
        # A click picks too -- the pink stroke, through the page.
        _q.evaluate(SETC, "#00a95c")
        browsing.pad_drawer(_q, "draw", settle=400)
        _q.click("#eyedropperBtn"); _q.wait_for_timeout(400)
        _pk = _q.evaluate(YEL, [_cv, [255, 72, 176]])
        _q.mouse.click(_pk["x"], _pk["y"]); _q.wait_for_timeout(300)
        check(f"{_route}: a click on the drawing picks the colour under the lens",
              _q.evaluate("() => color") == "#ff48b0" and not _q.evaluate(ARMED), _q.evaluate("() => color"))
        # Cancel abandons: the pen stays, the lens and pill go.
        browsing.pad_drawer(_q, "draw", settle=400)
        _q.click("#eyedropperBtn"); _q.wait_for_timeout(400)
        _q.mouse.move(_t["x"], _t["y"], steps=4); _q.wait_for_timeout(150)
        _q.click(".eyedropper-pill button"); _q.wait_for_timeout(300)
        check(f"{_route}: Cancel abandons: the pen keeps its colour and the lens and pill go",
              _q.evaluate("() => color") == "#ff48b0" and not _q.evaluate(ARMED)
              and not _q.evaluate(PAINTED, ".eyedropper-lens") and not _q.evaluate(PAINTED, ".eyedropper-pill"),
              f"colour {_q.evaluate('() => color')}, armed {_q.evaluate(ARMED)}")
        _q.close()
    _lctx.close()

    print("\nPARITY — the lens on a phone: the finger holds the handle, never the point")
    for _route, _cv in (("/skribl-pad", "#canvas"), ("/flip", "#pad")):
        _pc = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, has_touch=True, is_mobile=True)
        _q = _fresh(_pc, _route)
        _cdp = _pc.new_cdp_session(_q)
        _touch = lambda typ, pts: _cdp.send("Input.dispatchTouchEvent", {"type": typ, "touchPoints": [{"x": x_, "y": y_} for x_, y_ in pts]})
        _stroke(_q, _cv, True, _cdp, 0.45, "#ffe800")
        _q.evaluate(SETC, "#00a95c")
        browsing.pad_drawer(_q, "draw", settle=500)
        _eb = _q.locator("#eyedropperBtn").bounding_box()
        _q.touchscreen.tap(_eb["x"] + _eb["width"] / 2, _eb["y"] + _eb["height"] / 2); _q.wait_for_timeout(500)
        _s0 = _q.evaluate(LS)
        _h = _q.evaluate("""() => { const h = document.querySelector('.eyedropper-lens-handle'); if (!h || h.hidden) return null;
            const r = h.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
            const at = (dx, dy) => { const e = document.elementFromPoint(x + dx, y + dy); return !!e && h.contains(e); };
            return { x, y, hit44: at(0, 0) && at(0, -21) && at(0, 21) && at(-21, 0) && at(21, 0),
                     pill: document.querySelector('.eyedropper-pill').textContent }; }""")
        check(f"{_route}: on touch the pill says to drag the lens, and the lens carries a handle with a 44px hit area",
              bool(_h) and _h["pill"].startswith("Drag the lens to pick") and _h["hit44"]
              and _q.evaluate(PAINTED, ".eyedropper-lens"), str(_h))
        # A tap on the drawing moves the lens there and does not pick.
        _bx = _q.locator(_cv).bounding_box()
        _tp = (round(_bx["x"] + _bx["width"] * 0.5) + 0.5, round(_bx["y"] + _bx["height"] * 0.8) + 0.5)
        _touch("touchStart", [_tp]); _touch("touchEnd", []); _q.wait_for_timeout(250)
        _s1 = _q.evaluate(LS)
        check(f"{_route}: a tap on the drawing moves the lens there without picking",
              bool(_s1) and abs(_s1["x"] - _tp[0]) <= 1 and abs(_s1["y"] - _tp[1]) <= 1
              and _q.evaluate("() => color") == "#00a95c" and _q.evaluate(ARMED), f"tap {_tp}, lens {_s1}")
        if not _s1:            # nothing left armed to drive; report the other editor rather than crash
            _pc.close(); continue
        # Drag the HANDLE until the lens reads the yellow stroke; lift picks.
        _t = _q.evaluate(YEL, [_cv, [255, 232, 0]])
        _h = _q.evaluate("""() => { const r = document.querySelector('.eyedropper-lens-handle').getBoundingClientRect();
            return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }""")
        _dx, _dy = _t["x"] - _s1["x"], _t["y"] - _s1["y"]
        _touch("touchStart", [(_h["x"], _h["y"])])
        for _i in range(1, 13):
            _touch("touchMove", [(_h["x"] + _dx * _i / 12, _h["y"] + _dy * _i / 12)])
        _q.wait_for_timeout(250)
        _s2, _lc = _q.evaluate(LS), _q.evaluate(LENS_C)
        _fy = _h["y"] + _dy
        check(f"{_route}: mid-drag the lens reads the point it sits on, and the finger is below the lens, not on the point",
              abs(_s2["x"] - _t["x"]) <= 1 and abs(_s2["y"] - _t["y"]) <= 1 and _s2["hex"] == "#ffe800"
              and abs(_lc["x"] - _s2["x"]) <= 1 and abs(_lc["y"] - _s2["y"]) <= 1 and _fy > _lc["bottom"],
              f"target {_t}, lens {_s2}, lens box {_lc}, finger y {_fy:.0f}")
        _touch("touchEnd", []); _q.wait_for_timeout(300)
        check(f"{_route}: lifting the finger picks what the lens showed",
              _q.evaluate("() => color") == "#ffe800" and not _q.evaluate(ARMED), _q.evaluate("() => color"))
        # A drag anywhere moves the lens by the finger's travel; pointercancel
        # abandons the drag, puts the lens back, and stays armed.
        _q.evaluate(SETC, "#00a95c")
        browsing.pad_drawer(_q, "draw", settle=500)
        _eb = _q.locator("#eyedropperBtn").bounding_box()
        _q.touchscreen.tap(_eb["x"] + _eb["width"] / 2, _eb["y"] + _eb["height"] / 2); _q.wait_for_timeout(500)
        _a = _q.evaluate(LS)
        check(f"{_route}: the eyedropper re-arms after a pick", bool(_a), str(_a))
        if not _a:
            _pc.close(); continue
        _f0 = (_bx["x"] + _bx["width"] * 0.3, _bx["y"] + _bx["height"] * 0.85)
        _touch("touchStart", [_f0])
        for _i in range(1, 9):
            _touch("touchMove", [(_f0[0] + 5 * _i, _f0[1] - 4 * _i)])
        _q.wait_for_timeout(200)
        _b2 = _q.evaluate(LS)
        _touch("touchCancel", []); _q.wait_for_timeout(250)
        _c2 = _q.evaluate(LS) or {"x": -1, "y": -1}
        _b2 = _b2 or {"x": -1, "y": -1}
        check(f"{_route}: a drag anywhere moves the lens by the finger's travel; a cancelled touch puts it back and picks nothing",
              abs((_b2["x"] - _a["x"]) - 40) <= 1 and abs((_b2["y"] - _a["y"]) + 32) <= 1
              and abs(_c2["x"] - _a["x"]) <= 1 and abs(_c2["y"] - _a["y"]) <= 1
              and _q.evaluate("() => color") == "#00a95c" and _q.evaluate(ARMED), f"{_a} -> {_b2} -> {_c2}")
        # At the edge the lens stays in the viewport.
        _ep = (_bx["x"] + _bx["width"] - 2, _bx["y"] + _bx["height"] * 0.5)
        _touch("touchStart", [_ep]); _touch("touchEnd", []); _q.wait_for_timeout(250)
        _lc, _se = _q.evaluate(LENS_C), _q.evaluate(LS)
        check(f"{_route}: at the canvas edge the lens slides inward and stays on screen, still reading the edge point",
              _lc["left"] >= 0 and _lc["right"] <= _lc["vw"] and _q.evaluate(PAINTED, ".eyedropper-lens")
              and abs(_se["x"] - _ep[0]) <= 1.5 and _lc["x"] < _se["x"] - 1,
              f"lens box {_lc}, lens point {_se}, touched {_ep}")
        _cb = _q.evaluate("""() => { const r = document.querySelector('.eyedropper-pill button').getBoundingClientRect();
            return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }""")
        _q.touchscreen.tap(_cb["x"], _cb["y"]); _q.wait_for_timeout(300)
        check(f"{_route}: Cancel on a phone abandons the pick",
              not _q.evaluate(ARMED) and _q.evaluate("() => color") == "#00a95c", _q.evaluate("() => color"))
        _pc.close()

    # THE LENS, SECOND PASS (owner's eye and review). Each of these was seen
    # going wrong on this tree before it was fixed: undo, playback, a tool
    # switch and a right-click each left the lens armed over a drawing it no
    # longer showed (or picked); a keyboard arm dropped focus to <body>; the
    # reticle smeared at 1x; the light pill went muddy grey, Cancel at 2.85:1;
    # near the top of a drawing the pill faded to 0.3 and sat over the chip;
    # a pinch picked a colour nobody aimed; forced colours erased the handle.
    GONE = """() => { const e = document.querySelector('.eyedropper-lens'), p = document.querySelector('.eyedropper-pill');
        return !document.getElementById('eyedropperBtn').classList.contains('picking') && (!e || e.hidden) && (!p || p.hidden); }"""
    # Every frame for 4 s from before a press: did `playing` turn true, and did
    # any frame of it still have the pick up?
    WATCH_PLAY = f"""() => {{ const gone = {GONE}, t0 = performance.now();
        const w = window.__playWatch = {{ saw: false, lens: false }};
        const tick = () => {{ if (playing) {{ w.saw = true; if (!gone()) w.lens = true; }}
            if (performance.now() - t0 < 4000) requestAnimationFrame(tick); }};
        requestAnimationFrame(tick); }}"""
    FOCUS = """() => { const a = document.activeElement; if (!a) return null;
        const r = a.getBoundingClientRect(), v = a.checkVisibility ? a.checkVisibility({ visibilityProperty: true }) : true;
        return { id: a.id || '', cls: String(a.className || ''), tag: a.tagName, pill: !!a.closest('.eyedropper-pill'),
                 visible: v && r.width > 0 }; }"""

    def _arm(q):
        if q.evaluate(ARMED):                 # left armed by a check that went red: report, do not crash
            return True
        browsing.pad_drawer(q, "draw", settle=400)
        q.click("#eyedropperBtn"); q.wait_for_timeout(350)
        return q.evaluate(ARMED)

    print("\nPARITY — the lens ends when the drawing under it changes, and hands focus back")
    _lctx = b.new_context(viewport={"width": 1400, "height": 900})
    for _route, _cv in (("/skribl-pad", "#canvas"), ("/flip", "#pad")):
        _q = _fresh(_lctx, _route)
        _stroke(_q, _cv, False, None, 0.5, "#ffe800")
        _stroke(_q, _cv, False, None, 0.7, "#ff48b0")
        _q.evaluate(SETC, "#00a95c")
        # Keyboard only: arm with Enter, focus is on the pill; Escape gives it back.
        browsing.pad_drawer(_q, "draw", settle=400)
        _q.focus("#eyedropperBtn"); _q.keyboard.press("Enter"); _q.wait_for_timeout(350)
        _f1 = _q.evaluate(FOCUS)
        _q.keyboard.press("Escape"); _q.wait_for_timeout(250)
        _f2 = _q.evaluate(FOCUS)
        check(f"{_route}: a keyboard arm puts focus on the armed pill, and Escape hands it back to a visible control",
              bool(_f1) and _f1["pill"] and bool(_f2) and _f2["id"] in ("eyedropperBtn", "penToolBtn") and _f2["visible"],
              f"armed {_f1} -> after Escape {_f2}")
        browsing.pad_drawer(_q, "draw", settle=400)
        _q.focus("#eyedropperBtn"); _q.keyboard.press("Enter"); _q.wait_for_timeout(350)
        _q.keyboard.press("Tab"); _t1 = _q.evaluate(FOCUS)
        _q.keyboard.press("Enter"); _q.wait_for_timeout(250)
        _f3 = _q.evaluate(FOCUS)
        check(f"{_route}: ...Tab from there reaches Cancel, and Cancel by keyboard hands focus back as well",
              bool(_t1) and "eyedropper-pill-cancel" in _t1["cls"] and _q.evaluate(GONE)
              and bool(_f3) and _f3["id"] in ("eyedropperBtn", "penToolBtn") and _f3["visible"], f"{_t1} -> {_f3}")
        # At 1x the reticle's white band is whole white pixels, not a grey smear.
        _arm(_q)
        _t = _q.evaluate(YEL, [_cv, [255, 232, 0]])
        _q.mouse.move(_t["x"] - 20, _t["y"] - 20); _q.mouse.move(_t["x"], _t["y"], steps=4); _q.wait_for_timeout(250)
        _w = _q.evaluate("""() => { const cv = document.querySelector('.eyedropper-lens canvas'), D = cv.width / 116;
            const a0 = Math.round(53 * D), u = Math.max(1, Math.round(D)), g = cv.getContext('2d');
            const px = (x, y) => Array.from(g.getImageData(x, y, 1, 1).data.slice(0, 3));
            const my = Math.round(58 * D);
            return { D, white: [px(a0 - u, my), px(a0 + Math.round(10 * D) + u - 1, my), px(Math.round(58 * D), a0 - u)],
                     cell: px(Math.round(58 * D), my) }; }""")
        check(f"{_route}: at 1x the reticle is crisp: its white band reads pure white on every side, the cell keeps its ink",
              _w["D"] == 1 and all(min(p) >= 245 for p in _w["white"]) and _w["cell"] == [255, 232, 0], str(_w))
        # A right-click is not a pick.
        _q.mouse.click(_t["x"], _t["y"], button="right"); _q.wait_for_timeout(250)
        check(f"{_route}: a right-click on the drawing while armed picks nothing and stays armed",
              _q.evaluate(ARMED) and _q.evaluate("() => color") == "#00a95c", _q.evaluate("() => color"))
        # Undo while armed: the drawing is about to change, so the pick ends.
        _pk = _q.evaluate(YEL, [_cv, [255, 72, 176]])
        _q.mouse.move(_pk["x"], _pk["y"], steps=4); _q.wait_for_timeout(200)
        _q.keyboard.press("Control+z"); _q.wait_for_timeout(350)
        check(f"{_route}: undo while armed ends the pick, so nothing can take a colour the lens no longer shows",
              _q.evaluate(GONE) and _q.evaluate("() => color") == "#00a95c", _q.evaluate("() => color"))
        # A tool switch ends it too (Flip always did; the Pad kept the lens over an eraser).
        _arm(_q)
        _q.click("#eraserToolBtn"); _q.wait_for_timeout(300)
        check(f"{_route}: switching to the eraser ends the pick", _q.evaluate(GONE), str(_q.evaluate(LS)))
        _q.evaluate("() => setTool('pen')")
        # Playback ends it: by the Pad's Play button, and by Flip's Space.
        # WATCHED EVERY FRAME, NOT LOOKED AT ONCE (v322). The Pad's replay here
        # is one quick stroke, about 0.4 s on a slow box and shorter on a fast
        # one, so a single look 300 ms after Play raced the replay's end: main
        # went red with the pick correctly ended ("playing False, lens None").
        # Both editors end the pick before `playing` turns true, so the watch,
        # started before the press, asks for a replay and for no frame of it
        # with the lens or the pill still up.
        if _route == "/skribl-pad":
            _q.evaluate("() => { if (recording) document.getElementById('recordBtn').click(); }"); _q.wait_for_timeout(300)
            _arm(_q)
            # Cancel on a finished take puts the lock cue back, as a pick does.
            _q.click(".eyedropper-pill button"); _q.wait_for_timeout(250)
            _cur = _q.evaluate("() => document.getElementById('canvas').style.cursor")
            check("/skribl-pad: Cancel on a finished take restores the locked-canvas cursor",
                  _cur == "not-allowed" and _q.evaluate(GONE), repr(_cur))
            _arm(_q)
            _q.evaluate(WATCH_PLAY)
            _q.click("#playBtn")
        else:
            _q.evaluate("() => addFrame()"); _q.wait_for_timeout(200)
            _stroke(_q, _cv, False, None, 0.4, "#26b0ff")
            _q.evaluate(SETC, "#00a95c")
            _arm(_q)
            _q.evaluate(WATCH_PLAY)
            _q.keyboard.press("Space")
        waits.until(_q, "() => window.__playWatch.saw", "the replay to start", ms=3000)
        _q.wait_for_timeout(300)                  # a few more frames of it, lens or none
        _w = _q.evaluate("() => window.__playWatch")
        check(f"{_route}: starting playback ends the pick: no lens or pill over the moving frames",
              _w["saw"] and not _w["lens"], f"{_w}, lens now {_q.evaluate(LS)}")
        _q.close()
    _lctx.close()

    # Light theme: the pill is the light chrome, whatever the drawing under it.
    # Contrast is read off the PAINTED pixels of Cancel (ink against the fill
    # it sits on), from a screenshot decoded in the page.
    CONTRAST = """async (b64) => { const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
        const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
        const g = c.getContext('2d'); g.drawImage(img, 0, 0); const d = g.getImageData(0, 0, c.width, c.height).data;
        const L = (r, gg, bb) => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
          return 0.2126 * f(r) + 0.7152 * f(gg) + 0.0722 * f(bb); };
        const n = {}; let best = null;
        // The fill: the commonest colour in the middle band (the corners are the pill around it).
        for (let y = Math.floor(c.height * 0.3); y < c.height * 0.7; y++) for (let x = 2; x < c.width - 2; x++) {
          const i = (y * c.width + x) * 4, k = d[i] + ',' + d[i + 1] + ',' + d[i + 2]; n[k] = (n[k] || 0) + 1; }
        const bg = Object.entries(n).sort((a, b) => b[1] - a[1])[0][0].split(',').map(Number), lb = L(...bg);
        let ratio = 1;
        for (let i = 0; i < d.length; i += 4) { const l = L(d[i], d[i + 1], d[i + 2]);
          const r = (Math.max(l, lb) + 0.05) / (Math.min(l, lb) + 0.05); if (r > ratio) ratio = r; }
        return { bg, ratio: Math.round(ratio * 100) / 100, lum: Math.round(lb * 1000) / 1000 }; }"""
    print("\nPARITY — the armed pill in the light theme is crisp light chrome, and Cancel reads")
    _lt = b.new_context(viewport={"width": 1400, "height": 900}, device_scale_factor=2)
    for _route, _cv in (("/skribl-pad", "#canvas"), ("/flip", "#pad")):
        _q = _lt.new_page()
        _q.goto(BASE + _route + "?theme=light", wait_until="load"); _q.wait_for_timeout(600)
        _q.evaluate("() => { try { localStorage.clear(); } catch (e) {} }")
        _q.goto(BASE + _route + "?theme=light", wait_until="load"); _q.wait_for_timeout(800)
        _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        _stroke(_q, _cv, False, None, 0.6, "#ffe800")
        _arm(_q)
        _cc = _q.evaluate(CONTRAST, base64.b64encode(_q.locator(".eyedropper-pill-cancel").screenshot()).decode())
        _pf = _q.evaluate(CONTRAST, base64.b64encode(_q.locator(".eyedropper-pill-text").screenshot()).decode())
        check(f"{_route}: light theme: the pill's fill is light chrome (not a grey slab over the dark drawing), "
              f"its words and Cancel at least 4.5:1",
              _pf["lum"] >= 0.8 and _pf["ratio"] >= 4.5 and _cc["ratio"] >= 4.5, f"pill {_pf}, cancel {_cc}")
        _q.close()
    _lt.close()

    print("\nPARITY — the lens on a phone, second pass: the pill makes way, nothing is clipped, a pinch is not a pick")
    for _route, _cv in (("/skribl-pad", "#canvas"), ("/flip", "#pad")):
        _pc = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3, has_touch=True, is_mobile=True)
        _q = _fresh(_pc, _route)
        _cdp = _pc.new_cdp_session(_q)
        _touch = lambda typ, pts: _cdp.send("Input.dispatchTouchEvent", {"type": typ, "touchPoints": [{"x": x_, "y": y_, "id": i_} for i_, (x_, y_) in enumerate(pts)]})
        _layout = """() => { const q = s => document.querySelector(s), R = e => e.getBoundingClientRect();
            const pill = q('.eyedropper-pill'), chip = q('.eyedropper-lens-chip'), lens = q('.eyedropper-lens'), cancel = pill.querySelector('button');
            const hit = (e, x, y) => { const pe = e.style.pointerEvents; e.style.pointerEvents = 'auto';
              const h = document.elementFromPoint(x, y); e.style.pointerEvents = pe; return !!h && e.contains(h); };
            const mid = e => { const r = R(e); return [r.left + r.width / 2, r.top + r.height / 2]; };
            const x = (a, b) => { const A = R(a), B = R(b); return Math.max(0, Math.min(A.right, B.right) - Math.max(A.left, B.left))
                                   * Math.max(0, Math.min(A.bottom, B.bottom) - Math.max(A.top, B.top)); };
            const L = R(lens), rr = L.width / 2, cx = L.left + rr, cy = L.top + rr;
            return { opacity: getComputedStyle(pill).opacity, cancel: hit(cancel, ...mid(cancel)), chip: hit(chip, ...mid(chip)),
                     chipPill: Math.round(x(chip, pill)), lensPill: Math.round(x(lens, pill)),
                     // Inside the rim at 3, 9 and 12 o'clock and the two lower diagonals
                     // (straight down is the handle's transparent 44px hit area).
                     whole: [[rr - 3, 0], [-rr + 3, 0], [0, -rr + 3], [(rr - 3) * 0.7, (rr - 3) * 0.7], [-(rr - 3) * 0.7, (rr - 3) * 0.7]].every(([dx, dy]) => hit(lens, cx + dx, cy + dy)),
                     inView: L.left >= 0 && L.right <= innerWidth && L.top >= 0 && L.bottom <= innerHeight,
                     chipBox: [Math.round(R(chip).top), Math.round(R(chip).bottom)], pillBox: [Math.round(R(pill).top), Math.round(R(pill).bottom)] }; }"""
        def _arm_t(q):
            if q.evaluate(ARMED):
                return
            browsing.pad_drawer(q, "draw", settle=500)
            eb = q.locator("#eyedropperBtn").bounding_box()
            q.touchscreen.tap(eb["x"] + eb["width"] / 2, eb["y"] + eb["height"] / 2); q.wait_for_timeout(450)
        for _fy in (0.04, 0.1, 0.25):
            browsing.pad_drawer_close(_q)          # Escape leaves the drawer open; stroke the drawing, not it
            _stroke(_q, _cv, True, _cdp, _fy, "#ff48b0")
            _q.evaluate(SETC, "#00a95c")
            _arm_t(_q)
            _lo = _q.evaluate(_layout)
            check(f"{_route}: last stroke at {int(_fy * 100)}% down: the pill stays at full strength with Cancel painted, "
                  f"and neither the lens nor its chip is under it",
                  _lo["opacity"] == "1" and _lo["cancel"] and _lo["chip"] and _lo["chipPill"] == 0 and _lo["lensPill"] == 0
                  and _lo["whole"], str(_lo))
            _q.keyboard.press("Escape"); _q.wait_for_timeout(250)
        # The lens is never clipped: at the canvas's right edge it is painted
        # whole (probed inside each extremity), above the canvas card.
        browsing.pad_drawer_close(_q)
        _bx = _q.locator(_cv).bounding_box()
        _q.evaluate(SETC, "#00a95c")
        _arm_t(_q)
        for _ex in (_bx["x"] + _bx["width"] - 2, _bx["x"] + 2):
            _touch("touchStart", [(_ex, _bx["y"] + _bx["height"] * 0.6)]); _touch("touchEnd", []); _q.wait_for_timeout(250)
            _lo = _q.evaluate(_layout)
            check(f"{_route}: with the lens at the canvas's {'right' if _ex > 200 else 'left'} edge it is painted whole and on screen",
                  _lo["whole"] and _lo["inView"] and _q.evaluate(ARMED), str(_lo))
        # Forced colours: the handle's grip and Cancel's edge survive.
        _q.emulate_media(forced_colors="active"); _q.wait_for_timeout(200)
        _fc = _q.evaluate("""() => { const h = document.querySelector('.eyedropper-lens-handle'), c = document.querySelector('.eyedropper-pill-cancel');
            const a = getComputedStyle(h, '::after'), hs = getComputedStyle(h), cs = getComputedStyle(c);
            const shown = (w, s, col) => parseFloat(w) > 0 && s !== 'none' && !/rgba\\(.*, 0\\)$/.test(col) && col !== 'transparent';
            return { grip: shown(a.borderTopWidth, a.borderTopStyle, a.borderTopColor), gripColor: a.borderTopColor,
                     handleEdge: shown(hs.outlineWidth, hs.outlineStyle, hs.outlineColor),
                     cancelEdge: shown(cs.outlineWidth, cs.outlineStyle, cs.outlineColor) || shown(cs.borderTopWidth, cs.borderTopStyle, cs.borderTopColor) }; }""")
        check(f"{_route}: under forced colours the handle keeps a visible grip and edge, and Cancel an edge",
              _fc["grip"] and _fc["handleEdge"] and _fc["cancelEdge"], str(_fc))
        _q.emulate_media(forced_colors="none")
        # A pinch while armed is a zoom, not an aim: nothing picks on lift.
        # The lens is tapped to the pinch's middle first, which a zoom about
        # that middle keeps on screen.
        _touch("touchStart", [(_bx["x"] + _bx["width"] * 0.5, _bx["y"] + _bx["height"] * 0.525)]); _touch("touchEnd", [])
        _q.wait_for_timeout(250)
        _s0 = _q.evaluate(LS)
        _p1 = (_bx["x"] + _bx["width"] * 0.45, _bx["y"] + _bx["height"] * 0.5)
        _p2 = (_bx["x"] + _bx["width"] * 0.55, _bx["y"] + _bx["height"] * 0.55)
        _touch("touchStart", [_p1])
        _touch("touchMove", [(_p1[0] - 12, _p1[1] - 6)])
        _touch("touchStart", [(_p1[0] - 12, _p1[1] - 6), _p2])
        for _i in range(1, 11):
            _touch("touchMove", [(_p1[0] - 12 - 6 * _i, _p1[1] - 6 - 5 * _i), (_p2[0] + 6 * _i, _p2[1] + 5 * _i)])
            _q.wait_for_timeout(16)
        _touch("touchEnd", []); _q.wait_for_timeout(350)
        _s1 = _q.evaluate(LS)
        check(f"{_route}: a two-finger pinch while armed picks nothing: still armed, the pen unchanged, "
              f"the lens still on the drawing point it was on",
              _q.evaluate(ARMED) and _q.evaluate("() => color") == "#00a95c" and bool(_s0) and bool(_s1)
              and abs(_s1["stage"]["x"] - _s0["stage"]["x"]) <= 3 and abs(_s1["stage"]["y"] - _s0["stage"]["y"]) <= 3
              and _q.evaluate(PAINTED, ".eyedropper-lens"),
              f"{_s0} -> {_s1}, colour {_q.evaluate('() => color')}")
        _pc.close()

    print("\nPARITY — a switched-on switch is the accent on both; amber only for the onion")
    # The selection census found Flip lighting Grid, Stroke layers and Motion
    # guides AMBER where the Pad lights the same switches purple: flip.css
    # re-declared an amber `.onion-tint.active` after styles.css had already
    # narrowed amber to the two onion controls. Computed colour against the
    # page's own resolved --ui-hi / --warn-2, so a retuned accent stays green.
    # Also Flip's page-bar Draw switch: `.pb:hover` outranked `.pb.on`, so a
    # desktop click showed no change until the pointer left.
    _SW = """(ids) => {
        const probe = (v) => { const i = document.createElement('i'); i.style.color = 'var(' + v + ')';
          document.body.appendChild(i); const c = getComputedStyle(i).color; i.remove(); return c; };
        const out = { hi: probe('--ui-hi'), amber: probe('--warn-2') };
        ids.forEach(id => { const e = document.getElementById(id);
          out[id] = e ? { on: e.getAttribute('aria-checked') === 'true', color: getComputedStyle(e).color } : null; });
        return out; }"""
    for _theme in ("dark", "light"):
        _sw = {}
        for _route in ("/skribl-pad", "/flip"):
            _q = b.new_page(viewport={"width": 1280, "height": 900})
            browsing.goto(_q, BASE, f"{_route}?theme={_theme}")
            _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
            waits.tune(_q); _q.wait_for_timeout(450)
            _ids = ["gridBtn", "strokeLayersBtn"] + (["arcGuideBtn", "onion"] if _route == "/flip" else [])
            # Switch each ON, whatever it starts as: Stroke layers and Flip's
            # onion skin start on, so a blind click would turn them off.
            for _id in _ids:
                if _q.get_attribute(f"#{_id}", "aria-checked") != "true":
                    _q.click(f"#{_id}")
            _q.mouse.move(2, 2); _q.wait_for_timeout(350)
            _sw[_route] = _q.evaluate(_SW, _ids)
            if _route == "/flip":
                waits.tune(_q); _q.wait_for_timeout(300)
                _q.click("#pbDraw"); _q.wait_for_timeout(300)
                _hov = _q.evaluate("() => { const e = document.getElementById('pbDraw'), c = getComputedStyle(e); "
                                   "return { on: e.getAttribute('aria-checked') === 'true', bg: c.backgroundColor, ink: c.color }; }")
                _q.mouse.move(2, 2); _q.wait_for_timeout(300)
                _away = _q.evaluate("() => { const c = getComputedStyle(document.getElementById('pbDraw')); "
                                    "return { bg: c.backgroundColor, ink: c.color }; }")
                check(f"Flip {_theme}: the page bar's Draw switch shows ON while the pointer is still on it",
                      _hov["on"] and _hov["bg"] == _away["bg"] and _hov["ink"] == _away["ink"],
                      f"hovered {_hov} vs away {_away}")
            _q.close()
        pad, flip = _sw["/skribl-pad"], _sw["/flip"]
        check(f"Pad {_theme}: Grid, switched on, is the accent",
              pad["gridBtn"]["on"] and pad["gridBtn"]["color"] == pad["hi"], str(pad))
        for _id in ("gridBtn", "strokeLayersBtn", "arcGuideBtn"):
            check(f"Flip {_theme}: {_id}, switched on, is the accent like the Pad's, not amber",
                  flip[_id]["on"] and flip[_id]["color"] == flip["hi"] != flip["amber"],
                  f"{flip[_id]} (accent {flip['hi']}, amber {flip['amber']})")
        check(f"Flip {_theme}: the onion switch keeps its amber, the colour the onion pages tint",
              flip["onion"]["on"] and flip["onion"]["color"] == flip["amber"], str(flip["onion"]))

    print("\nPARITY — one Play and Stop: Flip's Play, ⋯, greys and names are the Pad's")
    # THE OWNER: "Shouldn't Flip and Pad look the same? Flip is not as clean as
    # Pad" -- and, of this round, "all yes". Flip's Play wore a ring and a 16px
    # glyph on a phone where the Pad's is a bare 22px triangle, put its playing
    # tint round the wrap instead of a disc behind the square, said "Flip it" on
    # a desk, and stood 4px wider; its ⋯ was a circle with a 19px mark beside
    # the Pad's rounded square with a 22px one; its header greys and its Undo
    # and Redo greys were each the other editor's; Undo said "Undo stroke".
    #
    # COMPARED, NOT PINNED: each property is read off both editors and has to
    # AGREE, so the Pad stays the model and a change to it carries Flip along
    # rather than failing here -- this is about drift, which is what the owner
    # asked to stop ("I don't want them to drift"). Read in both themes, at a
    # phone and a desk, at rest and playing.
    #
    # THE DIFFERENCES THAT ARE DESIGN, left out on purpose: the settings
    # button's NAME (they open different panels), and a border either side
    # draws in transparent (the visible border is compared, not the declared
    # one). The pill's WIDTH is compared: the Pad's speed and Flip's tenths of
    # a second sit beside it, not in it, so both pills are the word "Play".
    _LOOKS = r"""(sels) => { const out = {};
      for (const [k, sel] of Object.entries(sels)) {
        const e = document.querySelector(sel); if (!e) { out[k] = null; continue; }
        const c = getComputedStyle(e), r = e.getBoundingClientRect();
        const s = [...e.querySelectorAll(':scope > svg')].find(x => getComputedStyle(x).display !== 'none');
        const lab = e.querySelector(':scope > .btn-label, :scope > span');
        const bw = parseFloat(c.borderTopWidth), clear = /rgba\([^)]*,\s*0\)$/.test(c.borderTopColor) || c.borderTopColor === 'transparent';
        const o = { h: +r.height.toFixed(1), bg: c.backgroundColor, radius: c.borderTopLeftRadius,
                    border: bw > 0 && !clear ? c.borderTopWidth + ' ' + c.borderTopColor : 'none',
                    svg: s ? +s.getBoundingClientRect().width.toFixed(1) : null };
        if (k !== 'wrap') { o.w = +r.width.toFixed(1); o.fg = c.color; o.op = c.opacity; }
        if (k === 'play') { o.word = lab ? lab.textContent.trim() : null;
                            o.wordShown = !!lab && getComputedStyle(lab).display !== 'none' && lab.getBoundingClientRect().width > 0;
                            o.shadow = c.textShadow; }
        if (k !== 'wrap') o.name = e.getAttribute('aria-label') || e.getAttribute('title') || e.getAttribute('data-tip');
        out[k] = o;
      }
      return out; }"""
    _PAIRS = {"pad": {"play": "#playBtn", "wrap": "#playWrap", "more": "#menuBtn", "pill": "#sidePill",
                      "undo": "#undoBtn", "redo": "#redoBtn", "post": "#postBtn"},
              "flip": {"play": "#play", "wrap": "#flipPlayWrap", "more": "#moreBtn", "pill": "#sidePill",
                       "undo": "#undo", "redo": "#redo", "post": "#postBtn"}}
    for _form, _vp, _mob in (("phone", {"width": 402, "height": 874}, True),
                             ("desk", {"width": 1280, "height": 860}, False)):
        for _theme in ("dark", "light"):
            _got = {}
            for _ed, _path, _canvas in (("pad", "/skribl-pad", "#canvas"), ("flip", "/flip", "#pad")):
                _c = b.new_context(viewport=_vp, color_scheme=_theme, is_mobile=_mob, has_touch=_mob)
                _c.add_init_script(f"try{{localStorage.setItem('skribl_theme_v1','{_theme}')}}catch(e){{}}")
                _q = _c.new_page()
                browsing.goto(_q, BASE, _path)
                _q.wait_for_timeout(700)
                _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
                _bx = _q.locator(_canvas).bounding_box()
                for _k in range(2 if _ed == "flip" else 1):
                    _q.mouse.move(_bx["x"] + 60, _bx["y"] + 80 + 40 * _k)
                    _q.mouse.down()
                    for _i in range(30):
                        _q.mouse.move(_bx["x"] + 60 + _i * 5, _bx["y"] + 80 + 40 * _k + _i * 2)
                        _q.wait_for_timeout(12)
                    _q.mouse.up()
                    _q.wait_for_timeout(250)
                    if _ed == "flip" and _k == 0:
                        _q.evaluate("() => document.getElementById('addcopy').click()")
                        _q.wait_for_timeout(250)
                if _ed == "pad":
                    _q.evaluate("() => document.getElementById('recordBtn').click()")
                _q.wait_for_timeout(500)
                _q.mouse.move(-5, -5)           # no real hover in what is read
                _q.wait_for_timeout(250)
                _got[(_ed, "rest")] = _q.evaluate(_LOOKS, _PAIRS[_ed])
                _q.evaluate("(s) => document.querySelector(s).click()", _PAIRS[_ed]["play"])
                _q.wait_for_timeout(400)
                _got[(_ed, "playing")] = _q.evaluate(_LOOKS, _PAIRS[_ed])
                _got[(_ed, "was playing")] = _q.evaluate(
                    "(s) => document.querySelector(s).classList.contains('playing')", _PAIRS[_ed]["play"])
                _c.close()
            check(f"{_form} {_theme}: both editors were playing when read (the fixture)",
                  _got[("pad", "was playing")] and _got[("flip", "was playing")],
                  f"pad {_got[('pad', 'was playing')]}, flip {_got[('flip', 'was playing')]}")
            for _st in ("rest", "playing"):
                _pd, _fl = _got[("pad", _st)], _got[("flip", _st)]
                _diffs = []
                for _ctl in _PAIRS["pad"]:
                    _a, _b2 = _pd.get(_ctl), _fl.get(_ctl)
                    if not _a or not _b2:
                        _diffs.append(f"{_ctl} missing")
                        continue
                    _diffs += [f"{_ctl}.{_p}: Pad {_a[_p]!r}, Flip {_b2.get(_p)!r}" for _p in _a if _a[_p] != _b2.get(_p)]
                check(f"{_form} {_theme} {_st}: Flip's Play, ⋯, pill, Undo, Redo and Post read as the Pad's",
                      not _diffs, "; ".join(_diffs[:6]) + (f" (+{len(_diffs) - 6} more)" if len(_diffs) > 6 else ""))

    print("\nPARITY — the Flip matches: the dock while playing, a lit ⋯, the settings rows, the desk dock's words")
    # THE REST OF THE OWNER'S "ALL YES" from the parity audit, each one Flip
    # coming to the Pad's behaviour (and one the Pad's coming to Flip's: its ⋯
    # lit while its menu is open, as Flip's always was). Compared across the
    # two editors rather than pinned, like the section above, so the Pad stays
    # the model and the pair cannot drift apart unnoticed.
    _DOCK = r"""(o) => { const d = document.querySelector(o.dock), c = getComputedStyle(d), r = d.getBoundingClientRect();
      const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      const pill = document.getElementById('autosaveStatus');
      return { opacity: c.opacity, events: c.pointerEvents, reachable: !!hit && d.contains(hit),
               pill: pill ? getComputedStyle(pill).opacity : null }; }"""
    _ROWS = r"""(ids) => ids.map(id => { const r = document.getElementById(id); if (!r) return null;
      const lab = r.querySelector('.tune-label'), name = r.querySelector('.tune-name');
      const cells = [...r.querySelectorAll('.seg button')].filter(b => b.offsetParent).map(b => {
        const q = b.getBoundingClientRect(); return Math.round(q.width) + 'x' + Math.round(q.height) + ' ' + getComputedStyle(b).fontSize; });
      // Without the divider above it: Grid is the Pad's first row and Flip's
      // third, so only one of them has a hairline over it.
      const h = r.getBoundingClientRect().height - parseFloat(getComputedStyle(r).borderTopWidth);
      return { id, h: Math.round(h), label: Math.round(lab.getBoundingClientRect().width),
               name: getComputedStyle(name).fontSize + ' ' + getComputedStyle(name).fontWeight, cells }; })"""
    _TOOLS = r"""(ids) => ids.map(id => { const b = document.getElementById(id), l = b && b.querySelector('.tool-btn-label');
      if (!b) return null; const q = b.getBoundingClientRect();
      return { id, w: Math.round(q.width), word: l ? l.textContent : null,
               shown: !!l && getComputedStyle(l).display !== 'none' && l.getBoundingClientRect().width > 0 }; })"""
    for _form, _vp, _mob in (("phone", {"width": 402, "height": 874}, True),
                             ("desk", {"width": 1280, "height": 860}, False)):
        _got = {}
        for _ed, _path, _canvas, _play, _more, _dock in (
                ("pad", "/skribl-pad", "#canvas", "#playBtn", "#menuBtn", "#toolBar"),
                ("flip", "/flip", "#pad", "#play", "#moreBtn", ".flip-tools")):
            _c = b.new_context(viewport=_vp, is_mobile=_mob, has_touch=_mob)
            # The Pad's replay watched at 1/4x, so it is still playing when read.
            _c.add_init_script("try{localStorage.setItem('skribl_replay_rate','0.25')}catch(e){}")
            _q = _c.new_page()
            browsing.goto(_q, BASE, _path)
            _q.wait_for_timeout(700)
            _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
            _got[(_ed, "tools")] = _q.evaluate(_TOOLS, ["penToolBtn", "eraserToolBtn"])
            _q.evaluate("(s) => document.querySelector(s).click()", "#tuneBtn")
            _q.wait_for_timeout(600)
            _got[(_ed, "rows")] = _q.evaluate(_ROWS, ["tuneGridRow", "tuneLayersRow", "tuneMirrorRow"])
            _q.evaluate("(s) => document.querySelector(s).click()", "#tuneBtn")
            _q.wait_for_timeout(400)
            _q.evaluate("(s) => document.querySelector(s).click()", _more)
            _q.wait_for_timeout(500)
            _got[(_ed, "more")] = _q.evaluate("""(s) => { const e = document.querySelector(s), c = getComputedStyle(e);
                return { open: e.getAttribute('aria-expanded'), bg: c.backgroundColor, ink: c.color }; }""", _more)
            _q.keyboard.press("Escape")
            _q.wait_for_timeout(400)
            _bx = _q.locator(_canvas).bounding_box()
            for _k in range(2 if _ed == "flip" else 1):
                _q.mouse.move(_bx["x"] + 60, _bx["y"] + 80 + 40 * _k)
                _q.mouse.down()
                for _i in range(30):
                    _q.mouse.move(_bx["x"] + 60 + _i * 5, _bx["y"] + 80 + 40 * _k + _i * 2)
                    _q.wait_for_timeout(12)
                _q.mouse.up()
                _q.wait_for_timeout(250)
                if _ed == "flip" and _k == 0:
                    _q.evaluate("() => document.getElementById('addcopy').click()")
                    _q.wait_for_timeout(250)
            if _ed == "pad":
                _q.evaluate("() => document.getElementById('recordBtn').click()")
                _q.wait_for_timeout(400)
            _q.evaluate("(s) => document.querySelector(s).click()", _play)
            _q.wait_for_timeout(700)                  # past the 0.3s fade
            _got[(_ed, "dock")] = _q.evaluate(_DOCK, {"dock": _dock})
            _c.close()
        for _ed in ("pad", "flip"):
            _d = _got[(_ed, "dock")]
            check(f"{_form} {_ed.capitalize()}: while it plays, the dock is faded out and takes no taps",
                  float(_d["opacity"]) == 0 and _d["events"] == "none" and not _d["reachable"], str(_d))
            check(f"{_form} {_ed.capitalize()}: ...and the Saved note is hidden too",
                  _d["pill"] is None or float(_d["pill"]) == 0, str(_d))
        _pm, _fm = _got[("pad", "more")], _got[("flip", "more")]
        check(f"{_form}: the Pad's ⋯ lights while its menu is open, as Flip's does",
              _pm["open"] == "true" and _fm["open"] == "true" and _pm["bg"] == _fm["bg"] and _pm["ink"] == _fm["ink"]
              and _pm["bg"] not in ("rgba(0, 0, 0, 0)", "transparent"), f"Pad {_pm}, Flip {_fm}")
        _pr, _fr = _got[("pad", "rows")], _got[("flip", "rows")]
        check(f"{_form}: Grid, Stroke layers and Mirror are the same rows on both editors (height, label, name, cells)",
              all(_pr) and _pr == _fr, f"Pad {_pr} | Flip {_fr}")
        _pt, _ft = _got[("pad", "tools")], _got[("flip", "tools")]
        _words = _form == "desk"
        check(f"{_form}: the dock's Pen and Eraser {'carry their words' if _words else 'are bare icons'}, the same width on both editors",
              all(_pt) and _pt == _ft and all(t["shown"] == _words for t in _pt), f"Pad {_pt} | Flip {_ft}")

    print("\nPARITY — the Grid row stays on one line on a phone (owner: \"A on the grid\")")
    # With the grid on, Coarse / Medium / Fine dropped under "Grid" on the
    # owner's 402px iPhone (the row wanted 367px of its 356) and the sheet grew
    # a line. The words take Flip's Smear 9px sides and the label yields its
    # 140px, so the row is one line from 390px up on both editors. The row
    # check above reads the sheet with the grid OFF, where the three words are
    # not on screen at all, so it could not see this. Narrower, the words may
    # drop under the label as any row's controls do, and must still fit.
    _GRID = r"""() => { const row = document.getElementById('tuneGridRow'), sw = document.getElementById('gridBtn'),
      g = document.getElementById('gridDensityGroup'), clip = row.closest('.tune-clip') || row.parentElement;
      const a = sw.getBoundingClientRect(), s = g.getBoundingClientRect(), r = row.getBoundingClientRect(), k = clip.getBoundingClientRect();
      const cells = [...document.querySelectorAll('#gridDensitySeg button')].map(x => Math.round(x.getBoundingClientRect().width * 10) / 10);
      return { lines: s.top >= a.bottom - 4 ? 2 : 1, h: Math.round(r.height), cells, shown: s.width > 0,
               inside: s.left >= k.left - 0.5 && s.right <= k.right + 0.5 }; }"""
    for _vw in (402, 390, 375):
        for _ed, _path in (("pad", "/skribl-pad"), ("flip", "/flip")):
            _c = b.new_context(viewport={"width": _vw, "height": 874}, is_mobile=True, has_touch=True)
            _q = _c.new_page()
            browsing.goto(_q, BASE, _path)
            _q.wait_for_timeout(700)
            _q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
            _q.evaluate("(s) => document.querySelector(s).click()", "#tuneBtn")
            _q.wait_for_timeout(600)
            if _q.get_attribute("#gridBtn", "aria-checked") != "true":
                _q.evaluate("() => document.getElementById('gridBtn').click()")
                _q.wait_for_timeout(300)
            _g = _q.evaluate(_GRID)
            _c.close()
            if _vw >= 390:
                check(f"{_vw}px {_ed.capitalize()}: with the grid on, Coarse / Medium / Fine sit on "
                      f"the Grid row's one line, each a full finger",
                      _g["shown"] and _g["lines"] == 1 and min(_g["cells"]) >= 44, str(_g))
            else:
                check(f"{_vw}px {_ed.capitalize()}: narrower, the words may drop under the label, "
                      f"and still fit inside the sheet, each a full finger",
                      _g["shown"] and _g["inside"] and min(_g["cells"]) >= 44, str(_g))

    # ---- an open drawer rests while the drawing plays ----------------------------
    # The owner, a drawer open, pressing Play: "it disappears the drawer contents
    # ... but leaves all the empty space". Both editors faded an open drawer to
    # nothing and held its space, so the drawing played over a hole. Now it RESTS
    # where it was: its contents dim to --drawer-rest, its card stays, it takes
    # no taps, and Stop wakes it. Read as PAINT where it matters (a faded drawer
    # keeps its rect), and every tap is a real one -- Flip's tap-away rule closed
    # the drawer on Play's own tap, which a scripted play() never showed.
    # And Play shows the whole drawing: with a drawer open the page can sit
    # scrolled down to it while Play is in reach (the sticky header on a short
    # phone, Flip's on any phone, Space on a desk), and the drawing played with
    # its top under the header. Each reveal check first shows it was hidden.
    print("\nPARITY — an open drawer rests while the drawing plays, and Play shows the whole drawing, on both")
    import io
    from PIL import Image
    REST = """() => { const p = document.getElementById('drawPanel'), k = p.querySelector('.color-section');
        const cs = getComputedStyle(p), r = p.getBoundingClientRect();
        return { open: !p.hidden, top: Math.round(r.top + scrollY), panel: +cs.opacity, child: +getComputedStyle(k).opacity,
                 rest: +getComputedStyle(document.documentElement).getPropertyValue('--drawer-rest'), events: cs.pointerEvents,
                 card: cs.backgroundColor !== 'rgba(0, 0, 0, 0)' }; }"""
    DOTS = """() => { const d = [...document.querySelectorAll('#colorGroup .color-dot[data-color]')].filter(e => e.getBoundingClientRect().width);
        const g = document.getElementById('colorGroup').getBoundingClientRect(), pick = d.find(e => e.dataset.color !== color);
        if (!pick) return null;   // the drawer is not showing: closed, which is the fault being looked for
        const r = pick.getBoundingClientRect();
        return { clip: { x: g.left, y: g.top, width: g.width, height: g.height }, tap: [r.left + r.width / 2, r.top + r.height / 2] }; }"""
    INVIEW = """(sel) => { const r = document.querySelector(sel).getBoundingClientRect(), h = document.querySelector('.header');
        const cs = getComputedStyle(h), under = ['sticky', 'fixed'].includes(cs.position) ? (parseFloat(cs.top) || 0) + h.getBoundingClientRect().height : 0;
        return { whole: r.top >= under - 1 && r.bottom <= innerHeight + 1, top: Math.round(r.top), under: Math.round(under), y: Math.round(scrollY) }; }"""
    ED = {"/skribl-pad": ("#canvas", "#playBtn", "() => playing"), "/flip": ("#pad", "#play", "() => playing")}

    def _inked(q, clip):
        """The share of `clip`'s pixels that stand off its median: about 0 on a blank band."""
        im = Image.open(io.BytesIO(q.screenshot(clip=clip))).convert("RGB")
        px = list(im.getdata())
        med = sorted(px, key=sum)[len(px) // 2]
        return sum(1 for p_ in px if sum(abs(a - c) for a, c in zip(p_, med)) > 60) / len(px)

    def _drawn(ctx, route):
        """A fresh editor with something to play: strokes on the Pad; two drawn pages on Flip."""
        q = _fresh(ctx, route)
        cv = ED[route][0]
        for k in range(2):
            bx = q.locator(cv).bounding_box()
            y = bx["y"] + bx["height"] * (0.35 + 0.2 * k)
            q.mouse.move(bx["x"] + bx["width"] * 0.25, y); q.mouse.down()
            for s in range(1, 13):
                q.mouse.move(bx["x"] + bx["width"] * (0.25 + 0.04 * s), y + 6 * math.sin(s))
            q.mouse.up(); q.wait_for_timeout(200)
            if route == "/flip" and k == 0:
                q.evaluate("() => addFrame(false)"); q.wait_for_timeout(300)
        # The first stroke arms a take on the Pad, and Play hides while one records.
        q.evaluate("() => { if (typeof endRecordingTake === 'function' && recording) endRecordingTake(); }")
        q.wait_for_timeout(300)
        return q

    for _route, (_cv, _play, _playing) in ED.items():
        _rc = b.new_context(viewport={"width": 402, "height": 874})
        _q = _drawn(_rc, _route)
        browsing.pad_drawer(_q, "draw")
        _q.evaluate("() => window.scrollTo(0, 0)"); browsing.wait_scroll_still(_q)
        _b4 = _q.evaluate(REST)
        if _route == "/skribl-pad":     # two strokes replay in a second or two: watch at a quarter
            _q.evaluate("() => setPreviewSpeed(0.25)")
        _q.click(_play); _q.wait_for_timeout(700); browsing.wait_scroll_still(_q)
        # Play brings the drawing up; the resting drawer is where it was, below it.
        _q.evaluate("() => document.getElementById('colorGroup').scrollIntoView({ block: 'center' })")
        browsing.wait_scroll_still(_q)
        _on, _dots = _q.evaluate(REST), _q.evaluate(DOTS)
        # "Where it was" within 40px: Flip swaps its page strip for its speed row
        # as it plays, which lifts what is below by 24px. Closing it is the fault.
        check(f"{_route}: Play leaves an open drawer open where it was; its contents rest at --drawer-rest and its card stays",
              _b4["open"] and _on["open"] and abs(_on["top"] - _b4["top"]) <= 40 and _on["rest"] == 0.4
              and abs(_on["child"] - _on["rest"]) < 0.01 and _on["panel"] == 1 and _on["card"], f"before {_b4}; playing {_on}")
        if _dots is None:    # closed under the drawing's own Play tap: nothing below can be looked at
            check(f"{_route}: ...it is painted, not gone: the swatch row still shows while the drawing plays", False, f"closed: {_on}")
        else:
            _ink = _inked(_q, _dots["clip"])
            check(f"{_route}: ...it is painted, not gone: the swatch row still shows while the drawing plays",
                  _ink > 0.05, f"{_ink:.3f} of the row's pixels stand off its ground")
            _c0 = _q.evaluate("() => color")
            _q.mouse.click(*_dots["tap"]); _q.wait_for_timeout(250)
            _after = {"color": _q.evaluate("() => color"), "playing": _q.evaluate(_playing)}
            check(f"{_route}: ...and inert: a tap on a swatch mid-play changes nothing, and the drawing plays on",
                  _after["color"] == _c0 and _after["playing"] and _on["events"] == "none", f"{_c0} -> {_after}, {_on['events']}")
            _q.click(_play); _q.wait_for_timeout(700)
            _off, _d2 = _q.evaluate(REST), _q.evaluate(DOTS)
            if _d2:
                _q.mouse.click(*_d2["tap"]); _q.wait_for_timeout(250)
            _woke = _q.evaluate("() => color")
            check(f"{_route}: Stop wakes it, open where it was: full strength, and a tap on a swatch takes",
                  _off["open"] and _off["child"] == 1 and _off["events"] != "none" and _woke != _c0, f"{_off}; colour {_c0} -> {_woke}")
        _rc.close()

        # A short phone, scrolled down to an open Music drawer: Play from the sticky header.
        _sc = b.new_context(viewport={"width": 375, "height": 667})
        _q = _drawn(_sc, _route)
        browsing.pad_drawer(_q, "music"); _q.wait_for_timeout(1400)
        _q.evaluate("() => window.scrollTo(0, document.documentElement.scrollHeight)"); browsing.wait_scroll_still(_q)
        _hid = _q.evaluate(INVIEW, _cv)
        _q.click(_play); _q.wait_for_timeout(200); browsing.wait_scroll_still(_q)
        _shown = _q.evaluate(INVIEW, _cv)
        check(f"{_route} at 375x667, scrolled to an open drawer: Play brings the whole drawing into view, below the header",
              not _hid["whole"] and _shown["whole"], f"before {_hid}; on Play {_shown}")
        _q.click(_play); _q.wait_for_timeout(400)
        # Play straight after the drawer opens: its settle re-asserts (300/700/1200ms)
        # must not carry the page back down to it.
        browsing.pad_drawer_close(_q); browsing.wait_scroll_still(_q)
        browsing.pad_drawer(_q, "music", settle=0); _q.wait_for_timeout(120)
        _q.click(_play); _q.wait_for_timeout(1700)
        _late = _q.evaluate(INVIEW, _cv)
        check(f"{_route} at 375x667: Play pressed as a drawer opens still shows the whole drawing once the drawer has settled",
              _late["whole"], str(_late))
        _sc.close()

    # Space on a desk starts a Flip from anywhere, the page scrolled down to a drawer:
    # a desk where the drawer opens below the drawing (on a wider one it opens
    # beside it and the page has nothing to scroll: lib/drawers.js, verify_drawerside).
    _dc = b.new_context(viewport={"width": 960, "height": 900})
    _q = _drawn(_dc, "/flip")
    browsing.pad_drawer(_q, "draw"); _q.wait_for_timeout(1400)
    _q.evaluate("() => { window.scrollTo(0, document.documentElement.scrollHeight); document.activeElement && document.activeElement.blur(); }")
    browsing.wait_scroll_still(_q)
    _hid = _q.evaluate(INVIEW, "#pad")
    _q.keyboard.press("Space"); _q.wait_for_timeout(200); browsing.wait_scroll_still(_q)
    _shown = _q.evaluate(INVIEW, "#pad")
    check("/flip at 960x900 (the drawer below), scrolled to an open drawer: Space plays it with the whole Flip in view",
          not _hid["whole"] and _shown["whole"] and _q.evaluate("() => playing"), f"before {_hid}; on Space {_shown}")
    _dc.close()

    # FULL SCREEN WHILE IT PLAYS is verify_watchfull.py now. It was this suite's
    # last section until the v323 seal, whose release run stopped this suite at
    # its 600-second budget with that section unfinished; it moved whole, with
    # the three helpers it borrowed from here (ED, _fresh, _drawn).

    # THE SHAPE BUTTON SAYS WORDS TOO. Text lives in Shape's picker; the owner
    # said yes to a clean T where the circle was (the mock's A), the same
    # stroke and box, the T the pointer already shows for Text. The icon is
    # written twice, once in each editor's template, and Flip's tray copies
    # it, so the two copies are held to one.
    print("\nPARITY — the Shape button's icon says words too, one icon on both")
    _ICON = """() => { const b = document.getElementById('shapeToolBtn'), s = b && b.querySelector('svg');
      return s ? { svg: s.innerHTML.replace(/\\s+/g, ' ').trim(),
                   words: b.getAttribute('title') || b.getAttribute('data-tip') || '' } : null; }"""
    _icons = {}
    for _name, _path in (("pad", "/skribl-pad"), ("flip", "/flip")):
        _pg = b.new_page(viewport={"width": 900, "height": 1100})
        _pg.goto(BASE + _path)
        _pg.wait_for_selector("#shapeToolBtn", state="attached")
        _icons[_name] = _pg.evaluate(_ICON)
        _pg.close()
    _both = bool(_icons["pad"] and _icons["flip"])
    check("the Shape button wears one icon on Pad and Flip",
          _both and _icons["pad"]["svg"] == _icons["flip"]["svg"], str(_icons)[:240])
    check("and it says words: a T where the circle was, the triangle and the square kept",
          _both and all('d="M14 14h7M17.5 14v7"' in _icons[n]["svg"] and "<circle" not in _icons[n]["svg"]
                        and "<rect" in _icons[n]["svg"] and 'd="M8.3 10' in _icons[n]["svg"] for n in _icons),
          str(_icons)[:240])
    check("and its words name words too, on both",
          _both and all("or words" in _icons[n]["words"] for n in _icons),
          " | ".join((_icons[n] or {}).get("words", "")[:90] for n in _icons))

    # ONE BUBBLE (the owner's pick A, after the drafts list's one tap). Flip's
    # chip could use only half the screen's width (left: 50% and no width of
    # its own), so "Opened ... is in Drafts." took three lines on a phone where
    # the Pad's toast takes two, in smaller, greyer words, and it went after
    # 2.2s where the Pad's stays 2.8s. It wears the Pad's bubble now (.toast).
    # Read on a phone and a desk, light and dark: the look, property by
    # property; the long message's width and lines; its words against what is
    # painted behind them; and, in each page's own clock, how long it stays.
    print("\nPARITY — the message bubble is one design, on both")
    import io
    import statistics
    from PIL import Image
    _BUB = """(sel) => { const t = document.querySelector(sel); if (!t) return null;
      const s = getComputedStyle(t), r = t.getBoundingClientRect();
      const lh = parseFloat(s.lineHeight) || parseFloat(s.fontSize) * 1.2;
      const inner = r.height - parseFloat(s.paddingTop) - parseFloat(s.paddingBottom)
        - parseFloat(s.borderTopWidth) - parseFloat(s.borderBottomWidth);
      return { look: [s.backgroundColor, s.color, s.fontSize, s.fontWeight, s.paddingTop, s.paddingLeft,
                      s.borderTopWidth, s.borderTopColor, s.borderTopLeftRadius, s.boxShadow,
                      s.backdropFilter || s.webkitBackdropFilter || '', s.maxWidth, s.textAlign].join(' | '),
               w: Math.round(r.width), lines: Math.max(1, Math.round(inner / lh)), color: s.color,
               x: r.left, top: r.top, h: r.height, shown: t.classList.contains('show') }; }"""
    _SAYS = (("pad", "/skribl-pad", "#toast", "(m) => showToast(m)"), ("flip", "/flip", "#flipChip", "(m) => chip(m)"))
    _LONG = "Opened “Bounce”. The drawing you had open is in Drafts."

    def _lum(c):
        def ch(v):
            v = v / 255
            return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])

    def _behind(pg, sel, m):
        """The bubble photographed with its words hidden: the median colour
        inside it, clear of the round ends, is what the words are read on."""
        pg.evaluate("(s) => { const t = document.querySelector(s); t.style.color = 'transparent'; }", sel)
        pg.wait_for_timeout(60)
        png = pg.screenshot(clip={"x": m["x"] + m["h"] / 2, "y": m["top"] + 3,
                                  "width": max(4, m["w"] - m["h"]), "height": max(4, m["h"] - 6)})
        pg.evaluate("(s) => { document.querySelector(s).style.color = ''; }", sel)
        px = list(Image.open(io.BytesIO(png)).convert("RGB").getdata())
        return [statistics.median(p[i] for p in px) for i in range(3)]

    for _dev, _vp, _mob in (("phone", {"width": 402, "height": 874}, True), ("desk", {"width": 1280, "height": 900}, False)):
        for _theme in ("light", "dark"):
            _got = {}
            for _name, _path, _sel, _say in _SAYS:
                _c = b.new_context(viewport=_vp, is_mobile=_mob, has_touch=_mob)
                _pg = _c.new_page()
                _pg.goto(f"{BASE}{_path}?theme={_theme}", wait_until="load")
                _pg.wait_for_timeout(900)
                _pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
                _pg.evaluate(f"(m) => ({_say})(m)", _LONG)
                _pg.wait_for_timeout(700)   # faded and glided in
                _m = _pg.evaluate(_BUB, _sel)
                if _m and _m["shown"]:
                    _fg = [float(v) for v in _m["color"][_m["color"].index("(") + 1:_m["color"].index(")")].split(",")[:3]]
                    _hi, _lo = sorted((_lum(_fg), _lum(_behind(_pg, _sel, _m))), reverse=True)
                    _m["contrast"] = round((_hi + 0.05) / (_lo + 0.05), 2)
                _got[_name] = _m
                _c.close()
            _p, _f = _got["pad"], _got["flip"]
            _ok = bool(_p and _f and _p["shown"] and _f["shown"])
            check(f"{_dev} {_theme}: Flip's bubble wears the Pad's look (ground, words, padding, edge, radius, shadow, blur, width rule)",
                  _ok and _p["look"] == _f["look"], f"pad {_p and _p['look']}\n      flip {_f and _f['look']}")
            check(f"{_dev} {_theme}: the long message is as wide, in as many lines, on both",
                  _ok and abs(_p["w"] - _f["w"]) <= 1 and _p["lines"] == _f["lines"],
                  f"pad {_p and (_p['w'], _p['lines'])} flip {_f and (_f['w'], _f['lines'])}")
            check(f"{_dev} {_theme}: its words read clearly against what is painted behind them, on both (4.5 or more)",
                  _ok and _p.get("contrast", 0) >= 4.5 and _f.get("contrast", 0) >= 4.5,
                  f"pad {_p and _p.get('contrast')} flip {_f and _f.get('contrast')}")
    # ...and the same time to read it, each in its own page's clock (from the
    # call to the moment `show` comes off): the Pad's 2.8s on both.
    _held = {}
    for _name, _path, _sel, _say in _SAYS:
        _pg = b.new_page(viewport={"width": 1280, "height": 900})
        _pg.goto(BASE + _path, wait_until="load")
        _pg.wait_for_timeout(900)
        _pg.evaluate("""(sel) => { const t = document.querySelector(sel); let seen = false; window.__held = null;
            new MutationObserver(() => { if (t.classList.contains('show')) seen = true;
              else if (seen && window.__held == null) window.__held = performance.now() - window.__t0; })
              .observe(t, { attributes: true, attributeFilter: ['class'] }); }""", _sel)
        _pg.evaluate(f"() => {{ window.__t0 = performance.now(); ({_say})('Blur undone'); }}")
        try:
            _pg.wait_for_function("() => window.__held != null", timeout=8000)
        except Exception:
            pass   # never went: the row below says so
        _held[_name] = _pg.evaluate("() => window.__held == null ? null : Math.round(window.__held)")
        _pg.close()
    check("both keep a message up as long, 2.8s (each page's own clock)",
          all(v is not None and 2650 <= v <= 3150 for v in _held.values())
          and _held["pad"] is not None and _held["flip"] is not None and abs(_held["pad"] - _held["flip"]) <= 150,
          f"pad {_held.get('pad')}ms, flip {_held.get('flip')}ms")
    # ...AND IT STEPS ASIDE WHEN SOMETHING OPENS, on both, as a tip does
    # (lib/hints.js; lib/opensurfaces.js says when). Main after #782: a
    # bubble still up when Tune opened on a phone sat on Tune's first row, and
    # on Flip, the bubble now the Pad's size, on its Speed buttons
    # (verify_contrast read the 6 on it). One said while Tune is open stays,
    # and so does one said in the same task as Tune opening, in either order:
    # those are about Tune. And an Undo in one that stepped aside takes no tap
    # over Tune, read as what is hit at the Undo's centre (an invisible button
    # taking a tap meant for Tune is the hints' old bug). On a touch phone,
    # where Tune hangs under the header.
    _UP = "(sel) => { const t = document.querySelector(sel); return !!t && !t.hidden && t.classList.contains('show'); }"
    _UNDO = {"pad": "() => showToast('New Skribl', null, { label: 'Undo', onClick: () => { window.__undone = 1; } })",
             "flip": "() => chip('New Skribl', { label: 'Undo', onClick: () => { window.__undone = 1; } })"}
    _aside = {}
    for _name, _path, _sel, _say in _SAYS:
        _aside[_name] = {}
        for _case in ("up before", "while open", "open then say", "say then open", "undo up before"):
            _c = b.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True)
            _pg = _c.new_page()
            _pg.goto(BASE + _path, wait_until="load")
            _pg.wait_for_timeout(900)
            _pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
            _before = True
            if _case == "up before":
                _pg.evaluate(f"() => ({_say})('Draft restored')")
                _pg.wait_for_timeout(400)
                _before = _pg.evaluate(_UP, _sel)
                waits.tune(_pg)
            elif _case == "while open":
                waits.tune(_pg)
                _pg.wait_for_timeout(450)
                _pg.evaluate(f"() => ({_say})('About Tune')")
            elif _case == "undo up before":
                _pg.evaluate(_UNDO[_name])
                _pg.wait_for_timeout(400)
                _at = _pg.evaluate(f"""() => {{ const b = document.querySelector('{_sel} .toast-action'); if (!b) return null;
                    const r = b.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }}""")
                _before = bool(_at) and _pg.evaluate("([x, y]) => { const e = document.elementFromPoint(x, y); return !!(e && e.closest('.toast-action')); }", _at)
                waits.tune(_pg)
            else:
                _pg.evaluate(f"""(first) => {{ const open = () => document.getElementById('tuneBtn').click();
                    const say = () => ({_say})('About Tune');
                    if (first === 'open') {{ open(); say(); }} else {{ say(); open(); }} }}""", _case.split()[0])
            _pg.wait_for_timeout(600)
            _aside[_name][_case] = (_before, _pg.evaluate("() => !!document.querySelector('.tune-shell.open')"),
                                    _pg.evaluate(_UP, _sel) if _case != "undo up before" else
                                    (_at is not None and _pg.evaluate("([x, y]) => { const e = document.elementFromPoint(x, y); return !!(e && e.closest('.toast-action')); }", _at)))
            _c.close()
    check("a bubble that was up steps aside when Tune opens, on both (it sat on Tune's first row, and on Flip's Speed buttons)",
          all(r["up before"][0] and r["up before"][1] and not r["up before"][2] for r in _aside.values()),
          "; ".join(f"{n}: up before {r['up before'][0]}, Tune open {r['up before'][1]}, still up {r['up before'][2]}"
                    for n, r in _aside.items()))
    check("an Undo in a bubble that stepped aside takes no tap over Tune, on both (what is hit at its centre)",
          all(r["undo up before"][0] and r["undo up before"][1] and not r["undo up before"][2] for r in _aside.values()),
          "; ".join(f"{n}: Undo hit before {r['undo up before'][0]}, Tune open {r['undo up before'][1]}, Undo hit after {r['undo up before'][2]}"
                    for n, r in _aside.items()))
    check("one said while Tune is open, or as it opens (either order), stays on both: it is about Tune",
          all(r[k][1] and r[k][2] for r in _aside.values() for k in ("while open", "open then say", "say then open")),
          "; ".join(f"{n} {k}: Tune open {r[k][1]}, up {r[k][2]}"
                    for n, r in _aside.items() for k in ("while open", "open then say", "say then open")))

    print("\nPARITY — no surface is silently erroring on load")
    check("Pad loads without JS errors", not errs["pad"], "; ".join(errs["pad"][:2]))
    check("Flip loads without JS errors", not errs["flip"], "; ".join(errs["flip"][:2]))

    b.close()

summarise_and_exit()
