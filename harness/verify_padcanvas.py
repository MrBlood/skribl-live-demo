"""Pad's canvas size, and the table both editors share.

THE BUG. Pad had no canvas control at all. `resizeCanvas()` called
`establishEditorCanvas(area.width, area.height)` once, from whatever the
available area happened to be on first load — so a drawing's shape depended on
how wide the browser window was. Two people drawing the same thing got
different aspect ratios; the same person got different ones on phone and
desktop; and none of it was anything a user chose. For a feed, where every card
would be a different shape, that is unworkable.

Flip has had presets since v110. Copying its table into app.js would have made
a second copy of a list that has already drifted from its own labels once, so
the table moved to lib/canvassizes.js and both surfaces read it.

WHAT PAD DOES DIFFERENTLY, and why this is not Flip's handler copied across:
Pad records stroke TIMING, and a take is a continuous performance. Flip resizes
freely because its pages are independent and coordinates are simply kept. Pad
resizing mid-take would change the space a replay is drawn into halfway through
the recording it replays. So the canvas is free while empty and locked once
there is content — refused with an explanation rather than silently ignored,
and never by destroying the recording.
"""
import os
import sys
from assertions import make_check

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
    print("  [SKIP] playwright unavailable — this suite needs a browser")
    summarise_and_exit()

with sync_playwright() as p:
    b = p.chromium.launch()

    # -----------------------------------------------------------------------
    print("PAD CANVAS — the shape is a PRESET, never the raw viewport")
    #
    # The original bug: establishEditorCanvas() took whatever the viewport rect
    # was, so any window width produced its own unique shape. v269 refined the
    # contract: a fresh pad opens on the table preset that DISPLAYS LARGEST in
    # its band (bestFor) — different devices may pick different presets, but the
    # shape is always one of the four exact table entries, never a
    # viewport-derived pair. And once established, the shape must survive a
    # window resize untouched — that is the part a drawing depends on.
    for w, h in ((1280, 900), (520, 900)):
        pg = b.new_page(viewport={"width": w, "height": h})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(f"{BASE}/skribl-pad", wait_until="load")
        pg.wait_for_timeout(1400)
        check(f"Pad loads at {w}px with no JS errors", not errs, "; ".join(errs[:2]))
        fit = pg.evaluate("""() => {
            const t = window.SkriblCanvasSizes;
            return { id: t.idFor(authoredW, authoredH), wh: [authoredW, authoredH] };
        }""")
        check(f"at {w}px the fresh canvas is an exact table preset ({fit['id']})",
              fit["id"] != "custom", str(fit))
        if w == 1280:
            # Resize the SAME page down: an established canvas must not change.
            before = tuple(pg.evaluate("() => [authoredW, authoredH]"))
            pg.set_viewport_size({"width": 520, "height": 900})
            pg.wait_for_timeout(500)
            after = tuple(pg.evaluate("() => [authoredW, authoredH]"))
            check("resizing the window never re-shapes an established canvas",
                  before == after, f"{before} -> {after}")
        pg.close()

    # -----------------------------------------------------------------------
    print("\nPAD CANVAS — a touch screen held upright starts square when the square fits")
    #
    # The owner's A, after the tablet mock ("All yes"). An iPad held upright
    # has a column just short of the square (696 of its 707 on an Air), so the
    # column chose 9:16 and a new drawing used 69% of the width, where Flip,
    # measuring its own row, starts square. Against the row the canvas sits
    # in, which reaches the screen's edges, the square at its own size now
    # starts whenever it fits, filling the width. A phone (the square never
    # fits), a desk (no finger) and a tablet on its side start as before, the
    # shape that shows largest in the column; a drawing already made keeps its
    # own shape.
    SHAPE = """() => { const t = window.SkriblCanvasSizes, el = document.querySelector('.canvas-area');
        const cs = getComputedStyle(el), r = el.getBoundingClientRect();
        const aw = Math.min(r.width, SkriblChromeFit.columnWidth(el)) - parseFloat(cs.paddingLeft || 0) - parseFloat(cs.paddingRight || 0);
        const ah = r.height - Math.max(34, parseFloat(cs.paddingTop || 0)) - parseFloat(cs.paddingBottom || 0);      // (as under the two tabs' 34px: below)
        const c = document.getElementById('canvas').getBoundingClientRect();
        return { id: t.idFor(authoredW, authoredH), bestId: t.bestFor(aw, ah).id, shown: Math.round(c.width) }; }"""

    def fresh_pad(w, h, touch):
        ctx = b.new_context(viewport={"width": w, "height": h}, is_mobile=touch, has_touch=touch)
        pg = ctx.new_page()
        pg.goto(f"{BASE}/skribl-pad", wait_until="load")
        pg.wait_for_timeout(1400)
        return ctx, pg

    for w, h, label in ((744, 1133, "an iPad mini"), (820, 1180, "an iPad Air"),
                        (834, 1194, "an 11-inch iPad Pro"), (1024, 1366, "a 12.9-inch iPad Pro")):
        ctx, pg = fresh_pad(w, h, True)
        s = pg.evaluate(SHAPE)
        check(f"held upright, {label} ({w}x{h}) starts square, the drawing filling the width ({s['shown']}px)",
              s["id"] == "square" and s["shown"] >= 0.95 * w, str(s))
        ctx.close()
    for w, h, touch, label in ((402, 874, True, "a phone"), (1180, 820, True, "an iPad Air on its side"),
                               (820, 1180, False, "a desk window an iPad Air's size"),
                               (1920, 1300, True, "a big touch screen on its side")):
        ctx, pg = fresh_pad(w, h, touch)
        s = pg.evaluate(SHAPE)
        check(f"{label} starts as before, in the shape that shows largest in its column ({s['id']})",
              s["id"] == s["bestId"], str(s))
        ctx.close()
    # A drawing already made keeps its shape: tall, drawn on, reloaded, still tall.
    ctx, pg = fresh_pad(820, 1180, True)
    pg.evaluate("() => { const m = document.getElementById('menuOverlay');"
                " if (m) { m.hidden = false; m.classList.add('open'); } SkriblMenuPages.show('settings', false); }")
    pg.wait_for_timeout(250)
    pg.click("#canvasSeg button[data-size='tall']")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const m = document.getElementById('menuOverlay');"
                " if (m) { m.hidden = true; m.classList.remove('open'); } }")
    pg.wait_for_timeout(200)
    box = pg.locator("#canvas").bounding_box()
    pg.mouse.move(box["x"] + 60, box["y"] + 60)
    pg.mouse.down()
    pg.mouse.move(box["x"] + 150, box["y"] + 130, steps=8)
    pg.mouse.up()
    pg.wait_for_timeout(1200)
    drew = pg.evaluate("() => [hasContent, authoredW, authoredH]")
    pg.reload(wait_until="load")
    pg.wait_for_timeout(1600)
    back = pg.evaluate("() => [hasContent, authoredW, authoredH]")
    check("held upright, a tall drawing already made comes back tall: only a new drawing starts square",
          drew == [True, 531, 944] and back == [True, 531, 944], f"drew {drew}, back {back}")
    ctx.close()

    # FLIP, THE SAME RULE (lib/chromefit.js startShape; the owner: "do Flip on
    # the 12.9 too"). Flip's stage is shorter than the Pad's band, so it
    # already started square on the mini, the Air and the 11-inch; on a
    # 12.9-inch Pro held upright it started tall, 554px wide. Measured as
    # flip.js picks: its stage's room (stageAvail), against its column.
    FSHAPE = """() => { const st = document.querySelector('.flip-stage'), a = stageAvail(st), cs = getComputedStyle(st);
        const colW = SkriblChromeFit.columnWidth(st) - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
        const c = document.getElementById('pad').getBoundingClientRect();
        const under = a.h - Math.max(0, 34 - parseFloat(cs.paddingTop));      // (as under the two tabs' 34px: below)
        return { id: SkriblCanvasSizes.idFor(CW, CH), bestId: SkriblCanvasSizes.bestFor(Math.min(a.w, colW), under).id,
                 shown: Math.round(c.width) }; }"""

    def fresh_flip(w, h, touch):
        ctx = b.new_context(viewport={"width": w, "height": h}, is_mobile=touch, has_touch=touch)
        pg = ctx.new_page()
        pg.goto(f"{BASE}/flip", wait_until="load")
        pg.wait_for_timeout(1400)
        return ctx, pg

    ctx, pg = fresh_flip(1024, 1366, True)
    s = pg.evaluate(FSHAPE)
    check(f"held upright, a 12.9-inch iPad Pro starts a new Flip square, the page filling the width ({s['shown']}px)",
          s["id"] == "square" and s["shown"] >= 0.95 * 1024, str(s))
    ctx.close()
    for w, h, touch, label in ((402, 874, True, "a phone"), (1180, 820, True, "an iPad Air on its side"),
                               (1920, 1300, True, "a big touch screen on its side")):
        ctx, pg = fresh_flip(w, h, touch)
        s = pg.evaluate(FSHAPE)
        check(f"Flip on {label} starts as before, in the shape that shows largest in its column ({s['id']})",
              s["id"] == s["bestId"], str(s))
        ctx.close()
    # WHAT THE TWO TABS STOOD IN MAKES A DRAWING BIGGER, NEVER ANOTHER SHAPE (Dec 28; the pill in the bar). At each of these the
    # room it gave back would have picked another, and at most of them a smaller drawing: `was`, how wide one showed under the tabs.
    kept = {}
    for ed, w, h, touch, want, was in (("Pad", 1280, 633, False, "wide", 780), ("Pad", 1440, 789, False, "classic", 793),
                                       ("Flip", 2560, 1300, False, "square", 907), ("Flip", 440, 874, True, "square", 416),
                                       ("Flip", 320, 568, True, "wide", 296)):
        ctx, pg = (fresh_pad if ed == "Pad" else fresh_flip)(w, h, touch)
        s = pg.evaluate(SHAPE if ed == "Pad" else FSHAPE)
        kept[f"{ed} {w}x{h}"] = [s["id"], want, s["shown"], was]
        ctx.close()
    check("a new drawing starts in the shape it did under the two tabs, where the room they left would have picked another, and shows as large or larger",
          len(kept) == 5 and all(i == want and shown >= was + (0 if "x874" in k or "x568" in k else 20) for k, (i, want, shown, was) in kept.items()), str(kept))
    # A Flip already made keeps its shape: tall, drawn on, reloaded, still tall.
    ctx, pg = fresh_flip(1024, 1366, True)
    pg.evaluate("() => { applyCanvasSize(531, 944); sizeStage(); render(); }")
    pg.wait_for_timeout(300)
    box = pg.locator("#pad").bounding_box()
    pg.mouse.move(box["x"] + 60, box["y"] + 60)
    pg.mouse.down()
    pg.mouse.move(box["x"] + 150, box["y"] + 130, steps=8)
    pg.mouse.up()
    pg.wait_for_timeout(1400)
    drew = pg.evaluate("() => [frames[0].strokes.length > 0, CW, CH]")
    pg.reload(wait_until="load")
    pg.wait_for_timeout(1600)
    back = pg.evaluate("() => [frames[0].strokes.length > 0, CW, CH]")
    check("held upright, a tall Flip already made comes back tall: only a new one starts square",
          drew == [True, 531, 944] and back == [True, 531, 944], f"drew {drew}, back {back}")
    ctx.close()

    # -----------------------------------------------------------------------
    print("\nPAD CANVAS — one table, shared with Flip")
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    perrs = []
    pg.on("pageerror", lambda e: perrs.append(str(e)))
    pg.goto(f"{BASE}/skribl-pad", wait_until="load")
    pg.wait_for_timeout(1400)

    check("the shared table is published on Pad",
          pg.evaluate("() => !!window.SkriblCanvasSizes"),
          "lib/canvassizes.js did not load")

    fp = b.new_page()
    fp.goto(f"{BASE}/flip", wait_until="load")
    fp.wait_for_timeout(1200)
    pad_sizes = pg.evaluate("() => window.SkriblCanvasSizes.SIZES")
    flip_sizes = fp.evaluate("() => FLIP_SIZES")
    check("Pad and Flip read the SAME preset list", pad_sizes == flip_sizes,
          f"{pad_sizes} vs {flip_sizes}")
    fp.close()

    # The default is the preset bestFor() picks for Pad's band — a real
    # table row chosen by fit, never a viewport echo.
    _pfit = pg.evaluate("""() => {
        const t = window.SkriblCanvasSizes;
        const el = document.querySelector('.canvas-area');
        const cs = getComputedStyle(el); const r = el.getBoundingClientRect();
        // Against the column, as the Pad picks (B, lib/chromefit.js columnWidth).
        const aw = Math.min(r.width, window.SkriblChromeFit ? SkriblChromeFit.columnWidth(el) : r.width)
                 - parseFloat(cs.paddingLeft || 0) - parseFloat(cs.paddingRight || 0);
        const ah = r.height - parseFloat(cs.paddingTop || 0) - parseFloat(cs.paddingBottom || 0);
        return { id: t.idFor(authoredW, authoredH), bestId: t.bestFor(aw, ah).id };
    }""")
    check("Pad's default canvas is the best-fitting preset, not the viewport",
          _pfit["id"] != "custom" and _pfit["id"] == _pfit["bestId"], str(_pfit))

    # The labels are written from the table at runtime; a preset renamed in the
    # table must not leave a stale label in the markup.
    labels = pg.evaluate(
        "() => [...document.querySelectorAll('#canvasSeg button')]"
        ".map(b => b.textContent.trim())")
    check("the buttons are labelled from the table, not hand-typed",
          labels == [s["label"] for s in pad_sizes], str(labels))

    # -----------------------------------------------------------------------
    print("\nPAD CANVAS — free while empty")
    pg.evaluate("() => { const m = document.getElementById('menuOverlay');"
                " if (m) { m.hidden = false; m.classList.add('open'); } SkriblMenuPages.show('settings', false); }")
    pg.wait_for_timeout(250)
    check("the canvas row is visible in the menu (its Settings page, after v323)", pg.is_visible("#canvasSeg"))

    for sid in ("tall", "square", "wide"):
        sz = next(s for s in pad_sizes if s["id"] == sid)
        pg.click(f"#canvasSeg button[data-size='{sid}']")
        pg.wait_for_timeout(300)
        check(f"selecting {sz['label']} applies {sz['w']}x{sz['h']}",
              tuple(pg.evaluate("() => [authoredW, authoredH]")) == (sz["w"], sz["h"]),
              str(pg.evaluate("() => [authoredW, authoredH]")))
        check(f"{sz['label']} marks its own button selected",
              pg.evaluate(f"() => document.querySelector("
                          f"\"#canvasSeg button[data-size='{sid}']\")"
                          ".classList.contains('on')"))

    # THE BUG THIS PINS. `.seg` lived in flip.css while `.seg-slider` — the pill
    # it positions — was in styles.css. Pad does not load flip.css, so the
    # container had no `position: relative` and the absolutely-positioned
    # slider stretched against the menu sheet, painting a purple bar down the
    # entire menu. Every functional assertion above passed on that build: the
    # buttons existed, applied sizes and marked themselves selected. Only
    # geometry sees it.
    geo = pg.evaluate("""() => {
      const seg = document.getElementById('canvasSeg');
      const pill = seg.querySelector('.seg-slider');
      const s = seg.getBoundingClientRect(), p = pill.getBoundingClientRect();
      return { positioned: getComputedStyle(seg).position !== 'static',
               segH: s.height, pillH: p.height,
               contained: p.top >= s.top - 1 && p.bottom <= s.bottom + 1
                          && p.left >= s.left - 1 && p.right <= s.right + 1 };
    }""")
    check("the segment establishes a positioning context",
          geo["positioned"],
          "the slider will position against some distant ancestor instead")
    check("the slider is contained by its own segment",
          geo["contained"],
          f"pill {round(geo['pillH'])}px tall inside a {round(geo['segH'])}px "
          "segment — it is escaping and painting over the menu")
    check("the slider is not taller than the segment",
          geo["pillH"] <= geo["segH"] + 1,
          f"{round(geo['pillH'])} vs {round(geo['segH'])}")

    # Same bug as the export sheet: Pad's menu ships `hidden`, so at init the
    # buttons have no width and the pill stayed at opacity 0 — the canvas row
    # showed no selection at all until you tapped one.
    pill = pg.evaluate("""() => {
      const g = document.getElementById('canvasSeg');
      const p = g.querySelector('.seg-slider');
      const b = g.querySelector('button.on');
      if (!p || !b) return null;
      const pr = p.getBoundingClientRect(), br = b.getBoundingClientRect();
      return { opacity: parseFloat(getComputedStyle(p).opacity),
               aligned: Math.abs(pr.left - br.left) < 3,
               width: pr.width, btnWidth: br.width };
    }""")
    # Wait for the pill to SETTLE before measuring its position. It has a 0.26s
    # transition, so a single sample can land mid-flight and report a
    # misalignment that resolves a moment later — this flaked under batch load
    # while passing alone.
    pg.wait_for_function("""() => {
      const g = document.getElementById('canvasSeg');
      const p = g && g.querySelector('.seg-slider');
      const b = g && g.querySelector('button.on');
      if (!p || !b) return false;
      const pr = p.getBoundingClientRect(), br = b.getBoundingClientRect();
      return Math.abs(pr.left - br.left) < 3 && Math.abs(pr.width - br.width) < 3;
    }""", timeout=4000)
    pill = pg.evaluate("""() => {
      const g = document.getElementById('canvasSeg');
      const p = g.querySelector('.seg-slider');
      const b = g.querySelector('button.on');
      const pr = p.getBoundingClientRect(), br = b.getBoundingClientRect();
      return { opacity: parseFloat(getComputedStyle(p).opacity),
               aligned: Math.abs(pr.left - br.left) < 3,
               width: pr.width, btnWidth: br.width };
    }""")

    check("the canvas pill is visible as soon as the menu opens",
          pill and pill["opacity"] > 0.5,
          "no selection is shown until you tap a preset")
    check("and it sits on the selected preset",
          pill and pill["aligned"] and abs(pill["width"] - pill["btnWidth"]) < 3,
          f"pill {pill and round(pill['width'])}px vs button "
          f"{pill and round(pill['btnWidth'])}px")

    check("the note reports the current dimensions",
          "\u00d7" in pg.inner_text("#canvasSegNote"),
          pg.inner_text("#canvasSegNote"))

    # -----------------------------------------------------------------------
    print("\nPAD CANVAS — locked once there is a drawing")
    #
    # Pad records stroke timing. Resizing mid-take would change the space a
    # replay is drawn into partway through the recording it replays, so the
    # canvas locks — and must REFUSE rather than silently do nothing.
    before = tuple(pg.evaluate("() => [authoredW, authoredH]"))
    pg.evaluate("() => { const m = document.getElementById('menuOverlay');"
                " if (m) { m.hidden = true; m.classList.remove('open'); } }")
    pg.wait_for_timeout(200)

    box = pg.locator("#canvas").bounding_box()
    pg.mouse.move(box["x"] + 60, box["y"] + 60)
    pg.mouse.down()
    pg.mouse.move(box["x"] + 150, box["y"] + 130, steps=8)
    pg.mouse.up()
    pg.wait_for_timeout(400)
    check("a stroke was recorded", pg.evaluate("() => hasContent") is True)

    pg.evaluate("() => { const m = document.getElementById('menuOverlay');"
                " if (m) { m.hidden = false; m.classList.add('open'); }"
                " if (typeof syncCanvasSeg === 'function') syncCanvasSeg(); }")
    pg.wait_for_timeout(250)

    check("the note says the canvas is locked",
          "lock" in pg.inner_text("#canvasSegNote").lower(),
          pg.inner_text("#canvasSegNote"))

    target = next(s for s in pad_sizes if (s["w"], s["h"]) != before)
    pg.click(f"#canvasSeg button[data-size='{target['id']}']")
    pg.wait_for_timeout(400)
    check("clicking a preset after drawing does NOT resize the canvas",
          tuple(pg.evaluate("() => [authoredW, authoredH]")) == before,
          f"{pg.evaluate('() => [authoredW, authoredH]')} — a resize mid-take "
          "changes the space a replay is drawn into")
    check("and the drawing survived the refusal",
          pg.evaluate("() => hasContent") is True,
          "content was destroyed to honour a canvas change")
    check("the selection still shows the ACTUAL size, not the click",
          pg.evaluate(f"() => document.querySelector("
                      f"\"#canvasSeg button[data-size='{target['id']}']\")"
                      ".classList.contains('on')") is False,
          "the button lit up for a size that was never applied")
    check("no JS errors across the whole flow", not perrs, "; ".join(perrs[:2]))

    pg.close()
    b.close()

summarise_and_exit()
