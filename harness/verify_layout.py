"""Rendered geometry for the header and tool row — the class of defect no
attribute check can see.

WHY THIS IS A NEW SUITE. Every assertion here is about LAYOUT, and layout is
the one thing this project has repeatedly got wrong while every attribute
passed: the v213 record pill wrapped, Pad wrapped at 320px, and the harness was
green throughout. A suite is its own suite because it asks one kind of
question, never because another suite passed a size.

THE RULE THIS SUITE ENFORCES ON ITSELF. Measure what the browser laid out,
never what the CSS was told to do. Flex shrinks controls before anything
overflows, so summing child widths reports room that is not there; and an
element can be `hidden` in every sense the DOM reports while still occupying
space. So: getBoundingClientRect, scrollWidth against clientWidth, and
offsetParent — not computed styles, not class lists.

SECTION 1 — the row fits on one line at every supported width.
    Pad WRAPPED at 320px (bar 113px tall against 68px) and Flip OVERFLOWED by
    16px, and neither was caught. The height IS the assertion: a wrapped bar is
    a taller bar, and that is measurable where "did it wrap" is not.

SECTION 2 — the header fits in every state, including mid-recording.
    This WAS a failing assertion. On the sealed v214 tree the recording state
    needed 396px against 355 available at 375px, and this section existed to
    reproduce that. Moving Flip Mode into the overflow menu freed 40px, which is
    more than the overage, so it now PASSES with +124px of slack at 375px.
    The section stays: it is the regression test for a bug that was real, and
    the header is the part of this layout with the least room to give.

SECTION 3 — touch targets.
    The mobile stylesheet sets .tool-open to 36px below 640px and the smallest
    control renders at 34px. That is below the 44px the docs assume. This
    section does not assert 44 — that is a product decision, not a fact — it
    asserts the floor the project has DECIDED on, so the number lives in one
    place and changing it is deliberate.

SECTION 4 — the Flip navigation guard.
    Asserts the URL after the click, not the sheet. A sheet appearing proves a
    sheet appeared; only the URL proves the work survived.

SECTION 5 — the move-bar readout does not spill its pill.
    The one defect in this file that every other measurement in it misses. A
    wrapped line inside a fixed-height pill leaves the BOX unchanged, so
    scrollWidth, the bar height and reachability all report "ok" while the
    second line paints over the control beside it. Measured as scrollHeight
    against the box's own height, with the offset written through the function
    that ships — setting textContent directly does not reproduce it.

SECTION 150% — Safari's Page Zoom on a 402pt iPhone, 268px wide.
    Under the 320 safety net, and where the owner's L3 screenshots found the
    Pad's drawing stuck at its old size after the zoom changed without a
    reload (both ways), Add take folded onto two lines, and the post page's
    menu running off the left edge. Each row was red before its fix.

Requires a running server. Run it like the other browser suites:
    ./harness/run_harness.sh verify_layout.py
"""
import sys
import base64
import pathlib
import tempfile

from playwright.sync_api import sync_playwright
from assertions import make_check
import waits  # noqa: E402
import browsing
import os

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")

# One row, measured. A wrapped bar is a taller bar.
ONE_ROW_MAX_PX = 80

# TWO FLOORS, AND THEY ARE DIFFERENT NUMBERS ON PURPOSE (SK-AUD-005; the
# acquisition audit of v302 read the sentence that used to sit here -- "34
# because that is what ships today, not because 34 is defensible" -- as the
# product's touch-target policy, and it was never that. It was the VISIBLE box.)
#
#   MIN_TOUCH_PX  is the visible box: the glyph's own pill. 34 is the packing
#                 floor -- eight controls plus their gaps in a 360px row -- and
#                 the hit-region note in styles.css has the arithmetic for why
#                 widening the pills would make neighbouring targets ambiguous.
#   HIT_TOUCH_PX  is the box a finger actually gets: the pill plus its
#                 --tap-grow band (styles.css "Hit regions, separated from glyph
#                 size"), measured through elementFromPoint, which is the only
#                 thing that can see a band. 44 is Apple's number and it is
#                 what every bar and header control answers, at every width
#                 including 320, for the height. The width is the visible pill
#                 plus whatever is free beside it -- in a packed row the sides
#                 belong to the neighbours, so a mis-tap lands on a control,
#                 never on nothing; verify_a11y's census holds that half.
#
# Section 3 measures both. A control that shrinks its band is caught by the
# second even when its pill still clears the first.
MIN_TOUCH_PX = 34
HIT_TOUCH_PX = 44
# The 320 safety net degrades here too: the Pad's row wraps, and the second
# row sits inside the first row's band, so a tap 21px below a top-row control
# lands on the control beneath it -- a neighbour, never nothing. 40 is the
# same narrow-tier box verify_a11y's census records for Flip's bar below 360.
HIT_TOUCH_NARROW_PX = 40

# THE WIDTH POLICY, pinned here so it cannot drift back into folklore.
#
#   360px is the DESIGN TARGET — the narrowest width the layout must serve
#   properly, on one row, with nothing shrunk past the decided floor. It is a
#   very common Android width, so a two-row bar there is not a rare fallback.
#
#   320px is the SAFETY NET — not a design target. It is Display Zoom on a
#   modern iPhone, an accessibility setting rather than a legacy device, so it
#   must DEGRADE rather than break: wrap to a taller bar, clip nothing, spill
#   nothing off the page. A layout that survives 320 without breaking components
#   or spilling text works anywhere.
FIT_WIDTHS = [360, 375, 390, 393, 402, 430, 440, 600, 641, 768]
DEGRADE_WIDTHS = [320]

results = []
check = make_check(results)


GEOMETRY = """() => {
  // '.toolbar, .flip-tools' — BOTH, and the omission here was a real bug in this
  // suite rather than in the product. Pad's bar is `.toolbar`; Flip's is
  // `.flip-tools`. Section 2's REACH_Q below already used the compound selector,
  // this one did not, and so section 1 returned null on every Flip width and
  // reported "found a toolbar: False" ten times over. Nothing caught it because
  // this suite was written during the v219 build and the build was never run —
  // which is the whole argument for running one before sealing.
  const bar = document.querySelector('.toolbar, .flip-tools');
  if (!bar) return null;
  const r = bar.getBoundingClientRect();
  // offsetParent, not the hidden property: an explicit display defeats [hidden],
  // and this codebase has been bitten by that three times.
  const controls = [...bar.querySelectorAll('.tool-btn, .tool-open, .undo-btn')]
      .filter(e => e.offsetParent !== null)
      .map(e => ({ id: e.id, w: +e.getBoundingClientRect().width.toFixed(1) }));
  return {
    height: +r.height.toFixed(1),
    width:  +r.width.toFixed(1),
    overflow: bar.scrollWidth - bar.clientWidth,
    controls,
    smallest: controls.length ? Math.min(...controls.map(c => c.w)) : 0
  };
}"""

# THE EFFECTIVE BOX, per control: how far from its centre a tap still lands on
# it, walked in half-pixel steps through elementFromPoint. A band is a
# pseudo-element and has no box of its own, so this is the only measurement
# that reads it; getBoundingClientRect reads the pill. Disabled controls are
# skipped: they compute pointer-events: none and answer nothing at their own
# centre, which the hit-region note in styles.css records as a false alarm
# that has already cost one revert.
HIT_GEOMETRY = """() => {
  const bar = document.querySelector('.toolbar, .flip-tools');
  const hdr = document.querySelector('.header');
  const sel = '.tool-btn, .tool-open, .undo-btn, .t-btn, .icon-btn, .actions .btn';
  const pick = (root) => root ? [...root.querySelectorAll(sel)] : [];
  const els = [...pick(bar), ...pick(hdr)]
    .filter(e => e.offsetParent !== null && !e.disabled && e.getBoundingClientRect().width > 0);
  const own = (el, x, y) => { const t = document.elementFromPoint(x, y); return !!(t && (t === el || el.contains(t))); };
  // A BAR THAT SCROLLS (v315, lib/toolscroll.js at the narrowest widths) is
  // reached by scrolling it, so a control past its edge is measured once it is
  // scrolled into view -- what a finger does, and what PAGE_HIT_GEOMETRY below
  // already does for the page. Only inside a bar that actually scrolls: every
  // bar that fits is measured exactly as before.
  const scrolls = bar && bar.scrollWidth > bar.clientWidth + 1;
  const out = els.map(el => {
    if (scrolls && bar.contains(el)) el.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    const r = el.getBoundingClientRect();
    const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    let up = 0, down = 0;
    while (up < 40 && own(el, cx, cy - up - 0.5)) up++;
    while (down < 40 && own(el, cx, cy + down + 0.5)) down++;
    return { id: el.id || el.className.toString().slice(0, 24),
             visH: +r.height.toFixed(1), hitH: up + down };
  });
  if (scrolls) bar.scrollLeft = 0;
  return out;
}"""

PAGE_HIT_GEOMETRY = """
    () => {
      const sel = 'button, a[href], input, select, [role="button"]';
      const own = (el, x, y) => { const t = document.elementFromPoint(x, y);
                                  return !!(t && (t === el || el.contains(t))); };
      const out = [];
      for (const el of document.querySelectorAll(sel)) {
        if (!el.offsetParent || el.disabled) continue;
        el.scrollIntoView({block: 'center', inline: 'center'});
        const r = el.getBoundingClientRect();
        if (!r.width || !r.height || r.top < 0 || r.bottom > innerHeight) continue;
        const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
        if (!own(el, cx, cy)) continue;
        let up = 0, down = 0;
        while (up < 30 && own(el, cx, cy - up - 0.5)) up++;
        while (down < 30 && own(el, cx, cy + down + 0.5)) down++;
        out.push({ id: el.id || el.className.toString().trim().slice(0, 26),
                   visH: Math.round(r.height), hitH: up + down });
      }
      return out; }"""

GALLERY_FIXTURE = """
    async () => {
      const r = await fetch('/api/skribls', { method: 'POST',
        headers: (window.skriblPostHeaders ? window.skriblPostHeaders()
                  : {'Content-Type': 'application/json'}),
        body: JSON.stringify({ title: 'Floor fixture', visibility: 'public',
          playbackMode: 'replay', canvasSize: {cssWidth: 800, cssHeight: 600},
          frames: [{ strokes: [{x:10,y:10,color:'#fff',size:6,t:0,start:true},
                               {x:400,y:300,color:'#fff',size:6,t:100}],
                     strokeGroups: [2], background: {color:'#101418'} }] }) });
      return r.status; }"""

SEED_POSTED = """
    () => { localStorage.setItem('skribl_posted_v1', '[]');
      window.SkriblPosted.add({id:'seedA', url:'/s/seedA', kind:'pad', pages:1,
        title:'A rather long title that will not fit', tok:'k', visibility:'public'});
      window.SkriblPosted.add({id:'seedB', url:'/s/seedB', kind:'flip', pages:6,
        title:'Unending J', tok:'k', visibility:'unlisted'}); }"""

ROW_STRIP = "() => { const r = document.querySelector('.posted-row-keyed');\n  if (!r) return null;\n  const acts = r.querySelector('.posted-actions');\n  const thumb = r.querySelector('.posted-thumb');\n  const btns = [...acts.querySelectorAll('button')];\n  const tops = new Set(btns.map(b => Math.round(b.getBoundingClientRect().top)));\n  const main = r.querySelector('.posted-main');\n  return { thumbL: Math.round(thumb.getBoundingClientRect().left),\n           mainL: Math.round(main.getBoundingClientRect().left),\n           actsL: Math.round(btns[0].getBoundingClientRect().left),\n           actsT: Math.round(Math.min(...btns.map(b => b.getBoundingClientRect().top))),\n           mainB: Math.round(main.getBoundingClientRect().bottom),\n           lines: tops.size, n: btns.length,\n           right: Math.max(...btns.map(b => Math.round(b.getBoundingClientRect().right))),\n           words: btns.filter(b => { const l = b.querySelector('.posted-lbl');\n                     return l && getComputedStyle(l).display !== 'none'; }).length,\n           icons: btns.filter(b => { const i = b.querySelector('.posted-ico');\n                     return i && getComputedStyle(i).display !== 'none'; }).length,\n           named: btns.every(b => (b.getAttribute('aria-label') || '').length > 8) }; }"

# `del` WAS THE THIRD ITEM ON THE TITLE LINE and v311 took it off a posted
# row (the x that removed the entry without touching the Skribl). It is read
# back as a COUNT rather than a position, because the interesting question
# changed with it: not "did the x wrap?" but "is the x still gone?" A probe
# that simply stopped looking would have let the control return silently.
ROW_LINE = """
    () => { const row = document.querySelector('.posted-row-keyed');
      if (!row) return null;
      const y = (sel) => { const e = row.querySelector(sel);
                           return e ? Math.round(e.getBoundingClientRect().top) : null; };
      return { thumb: y('.posted-thumb'), main: y('.posted-main'),
               dels: row.querySelectorAll('.posted-del').length,
               more: y('.posted-more'), shown: !!row.querySelector('.posted-actions').getClientRects().length,
               acts: y('.posted-actions') }; }"""

HEADER_GEOMETRY = """() => {
  const h = document.querySelector('.header');
  const a = document.querySelector('.actions');
  if (!h || !a) return null;
  const cs = getComputedStyle(h);
  const pad = parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight);
  const brand = h.querySelector('.side-pill, .brand');
  const brandW = (brand && brand.offsetParent) ? brand.getBoundingClientRect().width : 0;
  return {
    height: +h.getBoundingClientRect().height.toFixed(1),
    available: +h.getBoundingClientRect().width.toFixed(1),
    // Intrinsic need, not the flexed width: .actions stretches to fill, which
    // hides overflow until a child clips. Sum what the children actually want.
    needed: +(brandW + a.scrollWidth + pad).toFixed(1),
    overflow: h.scrollWidth - h.clientWidth
  };
}"""


def measure(ctx, path, width, height=800, evaluate=GEOMETRY, prepare=None):
    pg = ctx.new_page()
    pg.set_viewport_size({"width": width, "height": height})
    # A CLEAN EDITOR FOR EVERY MEASUREMENT. These pages share one context, so
    # the draft one case leaves behind is in storage for the next — and since
    # v294 the Pad APPLIES its draft at boot instead of offering it in a banner
    # (audit finding 5), which put the "review" state's page into a restored
    # take with no Record button to click. An init script runs before the page
    # scripts, so the slot is empty before the restore would read it.
    pg.add_init_script("try { localStorage.removeItem('skribl_autosave_v1'); } catch (e) {}")
    pg.goto(BASE + path, wait_until="load")
    if prepare:
        prepare(pg)
    pg.wait_for_timeout(120)          # let fitBrand() and any layout JS settle
    out = pg.evaluate(evaluate)
    pg.close()
    return out


with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context()

    # ------------------------------------------------------------ section 1
    print("\nLAYOUT 1 — the tool row is one line at every supported width")

    for surface, path in (("Pad", "/skribl-pad"), ("Flip", "/flip")):
        for w in FIT_WIDTHS:
            g = measure(ctx, path, w)
            if g is None:
                check(f"{surface} @{w}px — found a toolbar", False)
                continue
            check(f"{surface} @{w}px is one row",
                  g["height"] <= ONE_ROW_MAX_PX,
                  f"bar {g['height']}px tall, {len(g['controls'])} controls")
            check(f"{surface} @{w}px does not clip",
                  g["overflow"] <= 0,
                  f"scrollWidth exceeds clientWidth by {g['overflow']}px")

    # 320px is Display Zoom, an accessibility setting. It is not a design
    # target, but it must DEGRADE rather than clip: a taller bar is honest,
    # a clipped one hides controls with no cue that anything is missing.
    # The two surfaces degrade DIFFERENTLY, and both are legitimate. Pad wraps to
    # a taller bar. Flip sets `flex-wrap: nowrap; overflow-x: auto` below 560px
    # deliberately — its own comment says "keep the bottom tool row on ONE line
    # on phones (music was wrapping)" — so it scrolls instead.
    #
    # What matters is not WHICH, but that every control stays REACHABLE and the
    # page never spills sideways. An earlier version asserted `overflow <= 0`,
    # which forbade Flip's scroll row and would have failed a deliberate design
    # decision as though it were a defect.
    REACH_Q = (
        "() => {"
        "  const bar = document.querySelector('.toolbar, .flip-tools');"
        "  if (!bar) return null;"
        "  const cs = getComputedStyle(bar);"
        "  const over = bar.scrollWidth - bar.clientWidth;"
        "  const scrollable = cs.overflowX === 'auto' || cs.overflowX === 'scroll';"
        "  bar.scrollLeft = bar.scrollWidth;"
        "  const kids = [...bar.children].filter(e => e.offsetParent);"
        "  const last = kids[kids.length - 1].getBoundingClientRect();"
        "  const box = bar.getBoundingClientRect();"
        "  bar.scrollLeft = 0;"
        "  return { over, scrollable, lastReachable: last.right <= box.right + 2 };"
        "}"
    )
    for w in DEGRADE_WIDTHS:
        for surface, path in (("Pad", "/skribl-pad"), ("Flip", "/flip")):
            pg = ctx.new_page()
            pg.set_viewport_size({"width": w, "height": 800})
            pg.goto(BASE + path, wait_until="load")
            pg.wait_for_timeout(150)
            r = pg.evaluate(REACH_Q)
            pg.close()
            if r is None:
                check(f"{surface} @{w}px — found a toolbar", False)
                continue
            # Either it fits/wraps (no overflow), or it overflows into a scroller
            # whose end you can actually reach.
            reachable = r["over"] <= 0 or (r["scrollable"] and r["lastReachable"])
            how = "wraps" if r["over"] <= 0 else "scrolls"
            check(f"{surface} @{w}px keeps every control reachable ({how})",
                  reachable,
                  "overflowing without a scroller hides controls with no cue")
            # The whole point of the safety net: nothing spills off the page.
            pg = ctx.new_page()
            pg.set_viewport_size({"width": w, "height": 800})
            pg.goto(BASE + path, wait_until="load")
            pg.wait_for_timeout(120)
            spill = pg.evaluate("() => document.documentElement.scrollWidth "
                                "- document.documentElement.clientWidth")
            pg.close()
            check(f"{surface} @{w}px does not spill horizontally",
                  spill <= 0, f"page is {spill}px wider than the viewport")

    # ------------------------------------------------------------ section 2
    print("\nLAYOUT 2 — the header fits in every state")

    def draw_a_stroke(pg):
        """Put the editor into a state that has content, the way a user would."""
        # '#canvas, #pad' — Pad's drawing surface is #canvas and Flip's is #pad.
        # This read #pad only, and section 2 measures Pad, so every header state
        # that needed content on the canvas timed out waiting for an element that
        # is not on that page. Same root cause as the GEOMETRY selector above: a
        # suite written against one surface and never executed against either.
        box = pg.locator("#canvas, #pad").first.bounding_box()
        pg.mouse.move(box["x"] + 40, box["y"] + 40)
        pg.mouse.down()
        pg.mouse.move(box["x"] + 120, box["y"] + 90, steps=8)
        pg.mouse.up()
        pg.wait_for_timeout(150)

    def stop_the_take(pg):
        draw_a_stroke(pg)
        pg.click("#recordBtn")            # ends the take; Play/Post/duration appear
        pg.wait_for_timeout(200)

    STATES = (("idle", None), ("recording", draw_a_stroke), ("review", stop_the_take))

    for state, prepare in STATES:
        for w in (375, 390, 393, 430):
            h = measure(ctx, "/skribl-pad", w, evaluate=HEADER_GEOMETRY, prepare=prepare)
            if h is None:
                check(f"header @{w}px in {state} — found a header", False)
                continue
            slack = h["available"] - h["needed"]
            check(f"header @{w}px fits in {state}",
                  slack >= 0,
                  f"needs {h['needed']:.0f}px, has {h['available']:.0f}px "
                  f"({slack:+.0f}px)")
            # A header that fits by wrapping is not a header that fits. The
            # v213 report was a wrapped record pill, and height is how that
            # shows up in a measurement.
            check(f"header @{w}px in {state} stays one row",
                  h["height"] <= ONE_ROW_MAX_PX,
                  f"{h['height']}px tall")

    # ------------------------------------------------------------ section 3
    print("\nLAYOUT 3 — touch targets hold the decided floor")

    for surface, path in (("Pad", "/skribl-pad"), ("Flip", "/flip")):
        for w in (375, 393, 430):
            g = measure(ctx, path, w)
            if not g or not g["controls"]:
                check(f"{surface} @{w}px — found controls to measure", False)
                continue
            worst = min(g["controls"], key=lambda c: c["w"])
            check(f"{surface} @{w}px every control >= {MIN_TOUCH_PX}px",
                  g["smallest"] >= MIN_TOUCH_PX,
                  f"smallest is {worst['id'] or '(unnamed)'} at {worst['w']}px")

    # THE BOX A FINGER GETS (SK-AUD-005). Every bar and header control, at the
    # design widths AND the 320 safety net: a tap HIT_TOUCH_PX tall, centred on
    # the control, lands on it. Measured on the page as it is used -- after a
    # stroke, so Undo is enabled and the Post pill is live -- because the
    # controls that only wake up then are exactly the ones a fresh page hides.
    # Red on the tree that gave the header pills no band (Post answered 37px).
    for surface, path, canvas in (("Pad", "/skribl-pad", "#canvas"), ("Flip", "/flip", "#pad")):
        for w in sorted(set(DEGRADE_WIDTHS + [360, 375, 393, 430])):
            page = ctx.new_page()
            page.set_viewport_size({"width": w, "height": 900})
            # The same clean slate measure() gives itself: the stroke below
            # leaves a draft, and a restored draft is a finished take with a
            # locked canvas, on which the next width's stroke would draw nothing.
            page.add_init_script("try { localStorage.removeItem('skribl_autosave_v1'); } catch (e) {}")
            browsing.goto(page, BASE, path)
            box = page.locator(canvas).bounding_box()
            page.mouse.move(box["x"] + 50, box["y"] + 50)
            page.mouse.down()
            page.mouse.move(box["x"] + 120, box["y"] + 90, steps=6)
            page.mouse.up()
            page.wait_for_timeout(250)
            hits = page.evaluate(HIT_GEOMETRY)
            page.close()
            if not hits:
                check(f"{surface} @{w}px — found live controls to hit-test", False)
                continue
            floor = HIT_TOUCH_PX if w >= 360 else HIT_TOUCH_NARROW_PX
            short = [h for h in hits if h["hitH"] < floor]
            check(f"{surface} @{w}px every live bar and header control answers a tap {floor}px tall",
                  not short,
                  ", ".join(f"{h['id']} {h['hitH']}px (pill {h['visH']}px)" for h in short[:4])
                  or f"{len(hits)} controls, shortest {min(h['hitH'] for h in hits)}px")

    # THE TWO PAGES THIS SECTION NEVER WALKED (from an iPhone).
    #
    # Everything above measures Pad and Flip. /library and /gallery were never
    # in it, and neither had ever been measured against the floors this file
    # decides. What was there when they finally were:
    #
    #   /library  the row × answered 23x23 -- the smallest control in the app,
    #             directly above Delete. The × forgets a row; Delete takes the
    #             Skribl down for everyone.
    #             the five action buttons, 33 (an explicit min-height: 32px)
    #             the row's own title link, 41
    #   /gallery  the in-post player's loop pill, 31 -- and that control ships
    #             in every host embed, not just here
    #
    # None of it width-dependent: identical at 375, 390 and 430. A gate that
    # covers two of four pages is not a policy, it is a habit that stopped.
    #
    # CALIBRATED PER COMPONENT, seven of them, each reverted on its own against
    # this block. Every one went red on the row named, and no row is carried by
    # another component's fix:
    #
    #   the × loses its pill and band        tap row     posted-del 23px (pill 22)
    #     -- v311 note: this case no longer reproduces on /library, because
    #     the posted row's × is gone and SEED_POSTED seeds no local save.
    #     The rule it calibrated is unchanged and the other six still run.
    #   action buttons back to min-height 32 SEE row     four at 32px
    #   the chips lose their 34px minimum    SEE row     three at 28px
    #   the strip loses its ::before band    tap row     four at 35px (pill 34)
    #   the row goes back to flex-wrap       one-line    tops [378, 389, 495]
    #   the transport pills lose their band  tap row     loop 31px (pill 30)
    #   the fixture, on an empty database    tile row    0 players -- and the two
    #                                                    floor rows stayed GREEN
    #                                                    on 6 controls, which is
    #                                                    the vacuous pass the
    #                                                    tile row exists to catch
    print("\nLAYOUT 3b — the pages the floor never reached")

    # A GALLERY WITH NO TILES MEASURES THE HEADER AND PASSES. The first run of
    # this block found six controls on /gallery -- the brand, two tabs, search
    # and Retry -- because the harness database has no public posts, so the
    # loop pill this section exists to catch was not on the page at all. One
    # public post is the fixture, and the tile count is asserted before the
    # floor is, so "0 under 44" can never again mean "nothing was there".
    _seedpg = ctx.new_page()
    browsing.goto(_seedpg, BASE, "/skribl-pad")
    _posted = _seedpg.evaluate(GALLERY_FIXTURE)
    _seedpg.close()
    check("gallery fixture: a public Skribl exists to draw tiles from",
          _posted in (200, 201),
          f"POST /api/skribls answered {_posted} — without a tile the rows "
          f"below measure the header and prove nothing")

    for label, path, seed in (("library", "/library", SEED_POSTED),
                              ("gallery", "/gallery", None)):
        for w in (360, 390, 430):
            page = ctx.new_page()
            page.set_viewport_size({"width": w, "height": 900})
            browsing.goto(page, BASE, path)
            if seed:
                page.evaluate(seed)
                page.reload(wait_until="load")
            page.wait_for_timeout(1200)
            hits = page.evaluate(PAGE_HIT_GEOMETRY)
            page_tiles = page.evaluate(
                "() => document.querySelectorAll('.skribl-inline').length")
            rowy = page.evaluate(ROW_LINE) if seed else None
            page.close()
            if not hits:
                check(f"{label} @{w}px — found controls to hit-test", False,
                      "an empty page measures nothing and passes everything")
                continue
            if label == "gallery":
                _tiles = page_tiles
                check(f"gallery @{w}px — tiles are on the page to measure",
                      _tiles > 0,
                      f"{_tiles} in-post players; the loop pill only exists on "
                      f"a tile, so an empty gallery cannot fail the floor")
            short = [h for h in hits if h["hitH"] < HIT_TOUCH_PX]
            check(f"{label} @{w}px every control answers a tap {HIT_TOUCH_PX}px tall",
                  not short,
                  ", ".join(f"{h['id']} {h['hitH']}px (pill {h['visH']}px)"
                            for h in short[:4])
                  or f"{len(hits)} controls, shortest {min(h['hitH'] for h in hits)}px")

            # AND THE VISIBLE FLOOR, WHICH THE HIT FLOOR DOES NOT IMPLY. The
            # band is invisible, so a page can answer 44 to a finger with a
            # 22px pill -- a target you cannot see to aim at, on a list whose
            # neighbours delete things. Both of the numbers this section
            # found were hiding behind a band that was already there: the
            # library's action buttons said `min-height: 32px`, under even
            # the visible floor, and its filter chips measured 28 with a 44px
            # ::before over them since the day they were written.
            #
            # THE EXEMPTION IS NAMED, NOT THE PAGE. The in-post player's
            # transport pills stay 30px on purpose: a feed tile is small and
            # two 44px slabs over somebody's drawing is a different product,
            # so there the band IS the fix. Exempting /gallery wholesale --
            # the first draft -- would have bought that one decision at the
            # price of never measuring the other nine controls on the page.
            EXEMPT_VIS = ("skribl-inline-loop", "skribl-inline-mute")
            small = [h for h in hits
                     if h["visH"] < MIN_TOUCH_PX
                     and not any(c in h["id"] for c in EXEMPT_VIS)]
            check(f"{label} @{w}px ...and every pill is {MIN_TOUCH_PX}px you can SEE",
                  not small,
                  ", ".join(f"{h['id']} {h['visH']}px" for h in small[:4])
                  or f"{len(hits)} controls, smallest countable "
                     f"{min([h['visH'] for h in hits if not any(c in h['id'] for c in EXEMPT_VIS)] or [0])}px")

            # THE TITLE LINE IS STRUCTURAL, which it was not until the row
            # became a grid. `.posted-sub` is `white-space: nowrap`, so
            # `.posted-main`'s flex base was the whole meta string and a
            # wrapping flex line pushes rather than squeezes -- so which item
            # fell off depended on how long THAT ROW's meta happened to be:
            # a long one dropped the text block under the thumbnail, a shorter
            # one dropped the × alone to the left, a shorter one still was
            # fine. One page, three shapes, row by row.
            #
            # TWO ITEMS ON THAT LINE NOW, not three. The grid is unchanged and
            # still the reason the text block cannot drop: what went is the
            # third item, and the row below says so rather than leaving its
            # absence to be inferred from a probe that no longer looks.
            if rowy and rowy.get("thumb") is not None:
                line = [rowy["thumb"], rowy["main"]]
                check(f"library @{w}px the thumb and the title share one line",
                      max(line) - min(line) < 40,
                      f"tops {line} — a spread this large means one of them "
                      f"wrapped, which is the defect the grid replaced")
                # BEHIND ONE ⋯ ON THAT LINE (the owner's pick A after v324):
                # the strip that sat below it opens from the ⋯ now.
                check(f"library @{w}px ...and the actions are behind one ⋯ on it",
                      rowy["more"] is not None and abs(rowy["more"] - max(line)) < 40 and not rowy["shown"],
                      f"⋯ top {rowy['more']} against title line {max(line)}, strip shown {rowy['shown']}")
                check(f"library @{w}px ...and a posted row carries no × at all",
                      rowy["dels"] == 0,
                      f"{rowy['dels']} .posted-del on a keyed row — v311 took "
                      f"the remove-from-list × out; a local save's × stays "
                      f"and this fixture posts, so any hit here is the "
                      f"control coming back")

    # THE ROW'S ACTIONS ON A PHONE ("there is no reason the buttons
    # shouldn't be left justified under the thumbnail. it forces them to be in
    # two rows when you could do one... use icons instead of words on phones").
    #
    # TWO CHANGES CAME OUT OF THAT AND ONLY ONE OF THEM STUCK. The words became
    # icons, which is what freed the width; the strip also moved to the row's
    # own left edge, which was the cheaper of the two and is the one v311 gave
    # back -- the strip is indented to the TITLE again, and five icons at 34px
    # still fit one line at 360. The rows below assert both halves, because
    # the indent is only affordable while the strip stays on one line.
    #
    # THE WORD IS STILL THE ACCESSIBLE NAME for a button without an explicit
    # aria-label, so it is HIDDEN rather than removed -- and every one of these
    # carries an aria-label anyway, asserted below, because an icon-only
    # control whose name is a hidden span is one refactor from being unnamed.
    for _w in (360, 390):
        _page = ctx.new_page()
        _page.set_viewport_size({"width": _w, "height": 900})
        browsing.goto(_page, BASE, "/library")
        _page.evaluate(SEED_POSTED)
        _page.reload(wait_until="load")
        _page.wait_for_timeout(1400)
        # AT THE FOOT OF THE SCREEN THE MENU OPENS ABOVE ITS ⋯ (the fix for the
        # menu that opened off the bottom; verify_galib's FOOT block pins it),
        # and this fixture's row sits at the foot of a 900px screen. So the
        # row is scrolled up first: this check is about the menu's own layout
        # where it has room, under the title.
        _page.evaluate("() => { const r = document.querySelector('.posted-row-keyed');"
                       " if (r) r.scrollIntoView({block: 'start'}); }")
        # The row's buttons are behind its ⋯ on a phone; open it to read them.
        if _page.locator('.posted-row-keyed .posted-more').count():
            _page.click('.posted-row-keyed .posted-more'); _page.wait_for_timeout(200)
        _strip = _page.evaluate(ROW_STRIP)
        _page.close()
        if not _strip:
            check(f"library @{_w}px — found a keyed row to measure", False)
            continue
        # THE FIRST BUTTON'S edge, not the strip's. A mutation that moved the
        # indent left this green when it read the strip: `padding-left` moves
        # the content and not the element's own box, so the strip's left never
        # moved and the check was reading a number the defect cannot change.
        #
        # AND IT IS THE TITLE'S EDGE IT HAS TO MATCH NOW, not the thumb's.
        # v293 put the strip under the thumbnail because five WORD-labelled
        # pills plus a 94px indent wrapped; the same release turned the words
        # into icons, and v311 spent the width the icons freed on the indent
        # again -- the strip hangs off the title it belongs to. Asserted
        # against `.posted-main`'s measured left rather than against 94, so a
        # sheet that changes the thumb's size cannot leave this row describing
        # a number nothing on the page has any more. The one-line row below is
        # what stops the indent costing a wrap, and the two only make sense
        # together.
        # OPENED FROM THE ⋯ (the owner's pick A after v324), the strip is the
        # row's menu: under the title, one button a line, each with its icon
        # AND its word, which a strip of bare icons at 34px could not carry.
        check(f"library @{_w}px the ⋯ opens the actions under the title",
              _strip["actsT"] >= _strip["mainB"] - 1,
              f"first button at {_strip['actsT']}, title's foot at {_strip['mainB']}")
        check(f"library @{_w}px ...each of the {_strip['n']} on its own line, on screen",
              _strip["lines"] == _strip["n"] and _strip["right"] <= _w,
              f"{_strip['lines']} line(s), rightmost edge {_strip['right']} of {_w}")
        check(f"library @{_w}px ...each with its icon and its word",
              _strip["icons"] == _strip["n"] and _strip["words"] == _strip["n"],
              f"{_strip['icons']} icons and {_strip['words']} words showing on "
              f"{_strip['n']} buttons")
        check(f"library @{_w}px ...each still saying what it does, to a reader",
              _strip["named"],
              "an icon whose only name is a hidden span is one refactor from "
              "being an unnamed button")
    # AND THE WORDS COME BACK on a screen with room for them, which is the
    # other half: this is a compact-tier treatment, not a redesign.
    _wide = ctx.new_page()
    _wide.set_viewport_size({"width": 1100, "height": 900})
    browsing.goto(_wide, BASE, "/library")
    _wide.evaluate(SEED_POSTED)
    _wide.reload(wait_until="load")
    _wide.wait_for_timeout(1400)
    _ws = _wide.evaluate(ROW_STRIP)
    _wide.close()
    check("library @1100px the words are back and the icons are away",
          bool(_ws) and _ws["words"] == _ws["n"] and _ws["icons"] == 0,
          f"{_ws} — a desktop row reading as five unlabelled glyphs is the "
          f"opposite trade")

    # ------------------------------------------------------------ section 4
    print("\nLAYOUT 4 — leaving Pad cannot silently discard work")

    # TWO THINGS IN THIS SECTION WERE WRITTEN AGAINST A TREE THAT NEVER SHIPPED,
    # and both only surfaced when the suite was first executed. Read before
    # editing.
    #
    # 1. #flipBtn is no longer in the header. v219 moved Flip Mode into the •••
    #    menu with a subtitle, so a bare click times out waiting for an element
    #    that is not visible. The menu has to be opened first — which is also
    #    what a user does, so the test got MORE faithful, not less.
    #
    # 2. The guard's predicate has now changed TWICE, and this section pinned
    #    the middle version. History, so nobody re-pins a superseded contract:
    #      v1: recording || hasContent — any drawing at all; rejected because a
    #          confirm that is usually wrong is dismissed unread.
    #      v2: photoBg || currentAudioBuffer — right while media bytes could
    #          not be stored (localStorage held strokes only).
    #      v3 (current, editor_draft.js): media bytes persist to IndexedDB, so
    #          attached media with WORKING storage is not at risk and must
    #          navigate freely; the guard now fires on MEASURED durability —
    #          it flushes synchronously and confirms only when the flush could
    #          not make the draft durable (external review #19). This section
    #          asserted v2 and failed the moment v3 landed, correctly.
    #
    # So: strokes alone navigate freely, DURABLE media navigates freely, and a
    # BROKEN store confirms — with focus on the safe choice, and both exits
    # honoured. Both directions still asserted: a guard that never fires and a
    # guard that always fires fail this section identically otherwise.
    def open_flip_entry(pg):
        pg.click("#menuBtn")
        pg.wait_for_timeout(250)
        pg.click("#flipBtn")
        # The outcome, not a fixed wait: since the switch glides before it
        # goes (lib/editorswitch.js, 280 ms), Flip arrives a little later. Up
        # to 3 s for either answer: Flip, or the leave sheet.
        for _ in range(15):
            pg.wait_for_timeout(200)
            if "/flip" in pg.url:
                break
            try:
                if pg.evaluate("() => !document.getElementById('leaveSheet').hidden"):
                    break
            except Exception:
                pass

    # A 1x1 PNG is enough: the guard reads whether photoBg is set, not what it is.
    _PNG = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")
    _png_path = pathlib.Path(tempfile.gettempdir()) / "skribl_layout_probe.png"
    _png_path.write_bytes(_PNG)

    # Empty canvas: the guard must NOT fire. A dialog that appears when there is
    # nothing to lose teaches people to dismiss it unread.
    pg = ctx.new_page()
    pg.goto(BASE + "/skribl-pad", wait_until="load")
    open_flip_entry(pg)
    check("empty canvas — Flip navigates with no confirm",
          "/flip" in pg.url, f"landed on {pg.url}")
    pg.close()

    # Strokes only: still no confirm. Pad's autosave keeps strokes, so there is
    # nothing to lose and the guard is correct to stay silent.
    pg = ctx.new_page()
    pg.goto(BASE + "/skribl-pad", wait_until="load")
    draw_a_stroke(pg)
    open_flip_entry(pg)
    check("strokes but no media — Flip still navigates (autosave keeps strokes)",
          "/flip" in pg.url, f"landed on {pg.url}")
    pg.close()

    # With media attached and storage WORKING: the bytes are in IndexedDB, the
    # draft is durable, and the guard staying silent is the point — a confirm
    # here would be v2's mistake wearing v3's clothes.
    pg = ctx.new_page()
    pg.goto(BASE + "/skribl-pad", wait_until="load")
    draw_a_stroke(pg)
    pg.set_input_files("#photoInput", str(_png_path))
    pg.wait_for_timeout(900)
    open_flip_entry(pg)
    check("attached media, working storage — Flip navigates (bytes are durable)",
          "/flip" in pg.url, f"landed on {pg.url}")
    pg.close()

    # With storage BROKEN: the flush cannot make the draft durable, and this —
    # not media presence — is when work is genuinely lost. The drawing itself
    # is the thing at risk, which is exactly the case v2 waved through.
    pg = ctx.new_page()
    pg.add_init_script(
        "const _si = Storage.prototype.setItem;"
        "Storage.prototype.setItem = function (k, v) {"
        "  if (k === 'skribl_autosave_v1') { const e = new Error('quota');"
        "  e.name = 'QuotaExceededError'; throw e; }"
        "  return _si.apply(this, arguments); };")
    pg.goto(BASE + "/skribl-pad", wait_until="load")
    draw_a_stroke(pg)
    pg.wait_for_timeout(1500)
    before = pg.url
    open_flip_entry(pg)
    check("broken storage — Flip does not navigate",
          pg.url == before,
          f"navigated to {pg.url} — an un-durable drawing was discarded")
    sheet = pg.locator("#leaveSheet")
    check("with unposted work — a confirm is shown",
          sheet.count() > 0 and sheet.is_visible())
    # The safe choice takes focus, so a stray Enter or a mis-tap keeps the work.
    focused = pg.evaluate("() => document.activeElement && document.activeElement.id")
    check("the confirm focuses the safe choice", focused == "leaveCancel",
          f"focus is on {focused!r}")

    # Cancel keeps you here.
    pg.click("#leaveCancel")
    pg.wait_for_timeout(200)
    check("'Keep drawing' stays on Pad", pg.url == before, f"landed on {pg.url}")

    # Confirm lets you out — a guard that traps you is its own bug.
    # Via the ••• menu again: the guard closes that menu when it fires, so the
    # second approach starts from the same closed state as the first.
    open_flip_entry(pg)
    pg.click("#leaveGo")
    pg.wait_for_timeout(400)
    check("'Leave' navigates to Flip", "/flip" in pg.url, f"landed on {pg.url}")
    pg.close()

    # Both surfaces — but NOT the same behaviour, and this is the one place in
    # the file where parity is the wrong instinct.
    #
    # The rule of thumb is sound: most v213 bugs were one surface having a fix
    # the other lacked. It does not apply here, and the ORIGINAL detail string
    # below said so while the assertion contradicted it — it read "the guard is
    # Pad-only", which is exactly right and was written as a failure message.
    #
    # Flip had no leave-guard DELIBERATELY: it persisted pages, music and the
    # background image, so nothing was at risk when you left. That held while
    # the bytes went to localStorage; since the spill model they go to
    # IndexedDB in a write that can die with the page, and v294 (finding 6 of
    # the media-restore audit) gave Flip the Pad's guard for exactly that case
    # — section 4b below. What this pin still holds, and must: with the store
    # WORKING, Flip navigates FREELY. A confirm here with durable media is the
    # false alarm this comment always warned about.
    pg = ctx.new_page()
    pg.goto(BASE + "/flip", wait_until="load")
    # Match on the accessible name, not the href literal: the href is now
    # url_for-derived (P0-1) and renders as /skribl-pad at the root and as
    # <prefix>/skribl-pad under a mount — a[href='/'] matched neither.
    back = pg.locator('#padBtn, .pad-btn, a[aria-label^="Back to Skribl Pad"]').first
    if back.count() == 0:
        check("Flip has a link back to Pad to guard", False,
              "no back-link found — update this selector if it was renamed")
    else:
        box = pg.locator("#flipCanvas, canvas").first.bounding_box()
        if box:
            pg.mouse.move(box["x"] + 40, box["y"] + 40)
            pg.mouse.down(); pg.mouse.move(box["x"] + 110, box["y"] + 80, steps=6); pg.mouse.up()
            pg.wait_for_timeout(150)
        before = pg.url
        # The link is a row in the ⋯ menu (the mirror of the Pad's Flip
        # Mode row), opened AFTER the stroke — a press on the canvas closes it.
        pg.click("#moreBtn"); pg.wait_for_timeout(400)
        back.click()
        # The outcome, not a fixed wait (the switch glides first, 280 ms).
        for _ in range(15):
            pg.wait_for_timeout(200)
            if pg.url != before:
                break
        check("Flip — leaving navigates freely; Flip persists its work, so a confirm would be a false alarm",
              "/flip" not in pg.url,
              f"stayed on {pg.url} — a guard appeared on the surface that does not need one")
    pg.close()

    # ------------------------------------------------------------ section 4b
    print("\nLAYOUT 4b — the guard waits for a write in flight, and Flip guards its own media (v294 audit, PR 4)")
    # The v294 media-restore audit, finding 6. The Pad's guard read "not
    # durable" while a store write was merely IN FLIGHT, so the sheet opened
    # for up to twelve seconds after every attach on a phone — a false alarm
    # on the common path. And the note above this section is out of date:
    # since the spill model, Flip's media bytes go to IndexedDB in a write
    # that "can die with the page", so with the store broken they are exactly
    # the work at risk. The rule is the same on both editors now: a write in
    # flight gets a moment to land; media whose bytes cannot be stored gets
    # the sheet; durable media navigates freely (the pin above still holds).
    import math as _m, struct as _st, wave as _wv
    _wav = pathlib.Path(tempfile.gettempdir()) / "skribl_layout_guard.wav"
    with _wv.open(str(_wav), "wb") as _w:
        _w.setnchannels(2); _w.setsampwidth(2); _w.setframerate(44100)
        _buf = bytearray()
        for _i in range(30 * 44100):
            _v = int(12000 * _m.sin(2 * _m.pi * 220 * _i / 44100)); _buf += _st.pack("<hh", _v, _v)
        _w.writeframes(bytes(_buf))
    pg = ctx.new_page(); pg.goto(BASE + "/skribl-pad", wait_until="load"); draw_a_stroke(pg)
    pg.evaluate("() => { const orig = SkriblDraftStore.put.bind(SkriblDraftStore); SkriblDraftStore.put = (k, v) => new Promise(r => setTimeout(() => r(orig(k, v)), 800)); }")
    pg.set_input_files("#musicInput", str(_wav)); pg.wait_for_timeout(300)
    open_flip_entry(pg); pg.wait_for_timeout(2500)
    check("Pad: a write still landing when Flip is tapped does not raise the sheet — it lands, and Flip opens",
          "/flip" in pg.url, f"landed on {pg.url}")
    pg.close()
    pg = ctx.new_page(); pg.goto(BASE + "/skribl-pad", wait_until="load"); draw_a_stroke(pg)
    pg.evaluate("() => { SkriblDraftStore.put = (k, v) => new Promise(() => {}); }")
    pg.set_input_files("#musicInput", str(_wav)); pg.wait_for_timeout(300)
    before = pg.url; open_flip_entry(pg); pg.wait_for_timeout(2500)
    check("Pad: a write that never settles is at risk, and the sheet says so",
          pg.url == before and pg.locator("#leaveSheet").is_visible(), f"{pg.url}")
    pg.close()
    pg = ctx.new_page()
    pg.add_init_script("Object.defineProperty(window, 'indexedDB', { value: undefined, configurable: true });")
    pg.goto(BASE + "/flip", wait_until="load"); pg.wait_for_timeout(600)
    pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
    box = pg.locator("#pad").bounding_box()
    pg.mouse.move(box["x"] + 40, box["y"] + 40); pg.mouse.down(); pg.mouse.move(box["x"] + 110, box["y"] + 80, steps=6); pg.mouse.up()
    pg.set_input_files("#musicInput", str(_wav)); pg.wait_for_timeout(4000)
    before = pg.url
    pg.click("#moreBtn"); pg.wait_for_timeout(400); pg.click("#padBtn"); pg.wait_for_timeout(600)
    fl_sheet = pg.locator("#leaveSheet")
    check("Flip: media the store cannot hold — the Skribl Pad row confirms before leaving",
          pg.url == before and fl_sheet.count() > 0 and fl_sheet.is_visible(), f"landed on {pg.url}; sheet={fl_sheet.count()}")
    if pg.url == before and fl_sheet.count() > 0:
        check("Flip: the confirm focuses the safe choice",
              pg.evaluate("() => document.activeElement && document.activeElement.id") == "leaveCancel")
        pg.click("#leaveCancel"); pg.wait_for_timeout(200)
        check("Flip: 'Keep drawing' stays on Flip", pg.url == before, pg.url)
        pg.click("#moreBtn"); pg.wait_for_timeout(400); pg.click("#padBtn"); pg.wait_for_timeout(400)
        pg.click("#leaveGo"); pg.wait_for_timeout(600)
        check("Flip: 'Leave' navigates to the Pad", "/flip" not in pg.url, pg.url)
    pg.close()

    # ------------------------------------------------------------ section 5
    print("\nLAYOUT 5 — the move-bar readout does not spill its pill")
    # THIS SECTION EXISTS BECAUSE THE FILE'S OWN RULE WAS NOT ENOUGH. Raising
    # .mb-offset from 12px to 16px (the iOS zoom threshold — see the IOS ZOOM
    # section in verify_ux.py) made "-1000, -1000" WRAP to a second line inside
    # a pill that states `height: 30px`. The second line painted straight over
    # the scope pill beside it.
    #
    # Every geometry probe in this file would have passed it. The pill's BOX is
    # unchanged by the wrap, so scrollWidth against clientWidth reports zero,
    # the bar's height is unchanged, and Done stays reachable. Section 1's
    # REACH_Q returned "ok" at all five widths while the bar looked broken.
    #
    # So the measurement here is scrollHeight against the box's own height —
    # the content, not the container — and the offset is written through
    # applyMoveOffset(), the function that ships. Setting textContent directly
    # did NOT reproduce the wrap, which is worth knowing: the reproduction has
    # to go through the app's path.
    #
    # "-1000, -1000" is the pessimistic end of what applyMoveOffset can write
    # (it rounds dx/dy to integers and does not clamp). "-320, -240" is a
    # full-canvas drag on a phone, and it wrapped too, at 320 and 360.
    SPILL_Q = """([dx, dy]) => {
      moveDx = dx; moveDy = dy; applyMoveOffset();
      const off = document.getElementById('mbOffset');
      const nxt = document.querySelector('.mb-scope');
      if (!off || !nxt) return null;
      const cs = getComputedStyle(off);
      const b = off.getBoundingClientRect();
      // A single nowrap line fits the stated height; a wrapped one does not.
      // scrollHeight sees the content even when the box is unmoved.
      return { txt: off.textContent,
               boxH: +b.height.toFixed(1),
               contentH: off.scrollHeight,
               clips: cs.overflow === 'hidden',
               wraps: cs.whiteSpace === 'nowrap' ? false : true };
    }"""
    for w in (320, 360, 375, 390, 430):
        pg = ctx.new_page()
        pg.set_viewport_size({"width": w, "height": 800})
        browsing.goto(pg, BASE, "/flip")
        # A stroke to move, then the mode that shows the bar. setTool is the
        # same entry verify_move.py uses, for the same reason: the control has
        # moved between the page bar and the tool shelf once already.
        box = pg.locator("#pad").bounding_box()
        pg.mouse.move(box["x"] + 60, box["y"] + 60)
        pg.mouse.down()
        pg.mouse.move(box["x"] + 160, box["y"] + 110, steps=8)
        pg.mouse.up()
        pg.evaluate("() => setTool('artmove')")
        pg.wait_for_timeout(200)
        for dx, dy in ((-320, -240), (-1000, -1000)):
            r = pg.evaluate(SPILL_Q, [dx, dy])
            if r is None:
                check(f"@{w}px — found the move bar readout", False)
                continue
            check(f"@{w}px the readout \"{r['txt']}\" stays on one line",
                  r["contentH"] <= r["boxH"] + 1,
                  f"content is {r['contentH']}px in a {r['boxH']}px pill — it "
                  "wrapped, and a wrapped line paints over the control beside it")
        # The two properties that make the above true, pinned by name so a
        # future edit that drops either fails HERE rather than in a screenshot.
        r = pg.evaluate(SPILL_Q, [-1000, -1000])
        check(f"@{w}px the readout declares nowrap", not r["wraps"],
              "without it a value too wide for the pill wraps instead of clipping")
        check(f"@{w}px the readout clips rather than overflowing", r["clips"],
              "overflow:visible let the text paint outside the pill by 4.9px "
              "at 320 and 4.7px at 360")
        pg.close()

    # ------------------------------------------------ the scrolling toolbar
    # v315 (SK312-005, the owner's choice): where the Pad's controls do not fit
    # one row, the bar scrolls instead of wrapping, a tool is visibly cut off
    # at its edge, and on load it glides to show there is more then settles
    # back. Where they fit, nothing changes. Reduced motion: no glide.
    print("\nLAYOUT — the Pad toolbar scrolls where it does not fit, and says so")
    TB = """() => { const b = document.getElementById('toolBar'), r = b.getBoundingClientRect();
        const cut = [...b.querySelectorAll(':scope > button')].filter(e => e.offsetParent)
            .some(e => { const q = e.getBoundingClientRect(); return q.left < r.right && q.right > r.right + 4; });
        return { scroll: b.classList.contains('tb-scroll'), h: Math.round(r.height),
                 sl: Math.round(b.scrollLeft), cut: cut }; }"""
    for w, motion in ((320, "no-preference"), (320, "reduce"), (390, "no-preference")):
        tctx = browser.new_context(viewport={"width": w, "height": 640}, reduced_motion=motion)
        pg = tctx.new_page()
        pg.goto(BASE + "/skribl-pad", wait_until="load")
        seen = [pg.evaluate(TB)]
        for _ in range(28):                       # ~2.8s: the glide and the settle
            pg.wait_for_timeout(100)
            seen.append(pg.evaluate(TB))
        tctx.close()
        peak, last = max(x["sl"] for x in seen), seen[-1]
        if w == 320 and motion == "no-preference":
            check("@320px the Pad toolbar is ONE scrolling row with a tool cut off at its edge",
                  last["scroll"] and last["h"] <= ONE_ROW_MAX_PX and seen[0]["cut"], str(seen[0]))
            check("...and on load it glides to show the rest, then settles back to the start",
                  peak > 5 and last["sl"] == 0, f"peak scrollLeft {peak}, settled at {last['sl']}")
        elif w == 320:
            check("@320px with reduced motion there is no glide, only the cut-off tool",
                  last["scroll"] and peak == 0, f"peak scrollLeft {peak}")
        else:
            check("@390px, where the controls fit, the toolbar is untouched (no scroll mode)",
                  not last["scroll"] and peak == 0, str(last))

    # ---- a toast never covers a control (owner's audit, v315) ------------
    # "Take saved" and "Loop set to your drawing length" were anchored to
    # buttons that are HIDDEN when they fire (Record once the take ends, the
    # upload button once a track loads); a hidden anchor measures 0x0 at the
    # top of the page, so the first landed on the header -- on iPad over the
    # very Play it names -- and the second on the toolbar. Driven for real at
    # a phone and a tablet size: end a take, then add music; each toast, once
    # shown, must overlap neither the header nor the toolbar.
    print("\nLAYOUT — a toast never covers the header or the toolbar")
    import math as _m, struct as _st
    def _wav(sec=3.0, rate=8000):
        n = int(sec * rate)
        fr = b"".join(_st.pack("<h", int(9000 * _m.sin(2 * _m.pi * 330 * i / rate))) for i in range(n))
        return (b"RIFF" + _st.pack("<I", 36 + len(fr)) + b"WAVEfmt " + _st.pack("<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16)
                + b"data" + _st.pack("<I", len(fr)) + fr)
    OVER = """() => { const t = document.getElementById('toast');
        if (!t || t.hidden || !t.classList.contains('show')) return { shown: false };
        const a = t.getBoundingClientRect(), hit = (el) => { if (!el) return false;
          const r = el.getBoundingClientRect(); if (!(r.width || r.height)) return false;
          return a.top < r.bottom && a.bottom > r.top && a.left < r.right && a.right > r.left; };
        return { shown: true, text: t.textContent.slice(0, 40), top: Math.round(a.top),
                 header: hit(document.querySelector('.header')), toolbar: hit(document.getElementById('toolBar')) }; }"""
    for _w, _vp in (("390", {"width": 390, "height": 844}), ("820", {"width": 820, "height": 1180})):
        _ctx = browser.new_context(viewport=_vp, is_mobile=_vp["width"] < 700, has_touch=_vp["width"] < 700)
        _pg = _ctx.new_page()
        browsing.goto(_pg, BASE, "/skribl-pad")
        _pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        _box = _pg.locator("#canvas").bounding_box()
        _cx, _cy = _box["x"] + _box["width"] / 2, _box["y"] + _box["height"] / 2
        _pg.mouse.move(_cx, _cy); _pg.mouse.down()
        for _i in range(30):
            _pg.mouse.move(_cx + _i * 4, _cy + (_i % 5) * 6); _pg.wait_for_timeout(12)
        _pg.mouse.up(); _pg.wait_for_timeout(300)
        _pg.evaluate("() => document.getElementById('recordBtn').click()")
        _pg.wait_for_timeout(450)
        _take = _pg.evaluate(OVER)
        check(f"@{_w}: 'Take saved' shows clear of the header and the toolbar",
              _take.get("shown") and not _take["header"] and not _take["toolbar"], str(_take))
        _pg.wait_for_timeout(3200)
        browsing.pad_drawer(_pg, "music"); _pg.wait_for_timeout(500)
        _pg.set_input_files("#musicInput", {"name": "m.wav", "mimeType": "audio/wav", "buffer": _wav()})
        _loop = {"shown": False}
        for _ in range(40):
            _pg.wait_for_timeout(100)
            _loop = _pg.evaluate(OVER)
            if _loop.get("shown") and "Loop" in _loop.get("text", ""): break
        check(f"@{_w}: 'Loop set' shows clear of the header and the toolbar",
              _loop.get("shown") and "Loop" in _loop.get("text", "") and not _loop["header"] and not _loop["toolbar"],
              str(_loop))
        _ctx.close()

    # FLIP'S CHIP NEVER LEARNED IT. The Pad's toast came off the controls in
    # v315; Flip's chip stayed 18px off the bottom of the screen, which on a
    # phone is the dock. Owner, iPhone: "the blur undone toast is right on top
    # of the undo button preventing rapid undos." Driven as reported: blur a
    # line, press Undo, and ask about the chip that answers it.
    #
    # WHAT IS PAINTED AT UNDO, not where the chip's box is: elementFromPoint at
    # Undo's centre, with the chip made hit-testable for the probe. The chip is
    # pointer-events:none, and elementFromPoint looks straight through such an
    # element -- it would answer "Undo" with the chip drawn right over it.
    print("\nLAYOUT — Flip: the chip clears the header and the dock, and never covers Undo")
    FLIP_OVER = """() => { const t = document.getElementById('flipChip');
        if (!t || !t.classList.contains('show')) return { shown: false };
        const a = t.getBoundingClientRect(), hit = (el) => { if (!el) return false;
          const r = el.getBoundingClientRect(); if (!(r.width || r.height)) return false;
          return a.top < r.bottom && a.bottom > r.top && a.left < r.right && a.right > r.left; };
        const u = document.getElementById('undo').getBoundingClientRect();
        t.style.pointerEvents = 'auto';
        const at = document.elementFromPoint(u.left + u.width / 2, u.top + u.height / 2);
        t.style.pointerEvents = '';
        return { shown: true, text: t.textContent, top: Math.round(a.top), bottom: Math.round(a.bottom),
                 header: hit(document.querySelector('.flip-app .header')),
                 dock: hit(document.querySelector('.flip-tools')),
                 undoPainted: !!(at && at.closest('#undo')) }; }"""
    for _w, _vp in (("390", {"width": 390, "height": 844}), ("820", {"width": 820, "height": 1180}),
                    ("1280", {"width": 1280, "height": 900})):
        _ctx = browser.new_context(viewport=_vp, is_mobile=_vp["width"] < 700, has_touch=_vp["width"] < 700)
        _pg = _ctx.new_page()
        browsing.goto(_pg, BASE, "/flip")
        _pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        _box = _pg.locator("#pad").bounding_box()
        _cx, _cy = _box["x"] + _box["width"] / 2, _box["y"] + _box["height"] / 2
        _pg.mouse.move(_cx - 80, _cy); _pg.mouse.down()
        for _i in range(17):
            _pg.mouse.move(_cx - 80 + _i * 10, _cy); _pg.wait_for_timeout(12)
        _pg.mouse.up(); _pg.wait_for_timeout(200)
        _pg.evaluate("() => setTool('blur')")
        _pg.mouse.move(_cx - 60, _cy); _pg.mouse.down()
        for _i in range(13):
            _pg.mouse.move(_cx - 60 + _i * 10, _cy); _pg.wait_for_timeout(12)
        _pg.mouse.up(); _pg.wait_for_timeout(200)
        _pg.click("#undo"); _pg.wait_for_timeout(150)
        _said = _pg.evaluate(FLIP_OVER)
        check(f"@{_w}: Flip's 'Blur undone' shows clear of the header and the dock",
              _said.get("shown") and _said.get("text") == "Blur undone" and _said["top"] >= 0
              and not _said["header"] and not _said["dock"], str(_said))
        check(f"@{_w}: ...and what is painted at Undo is Undo, for the next press",
              _said.get("shown") and _said["undoPainted"], str(_said))
        _ctx.close()

    # AND WITH THE TOOLBAR UNDER THE HEADER. A drawer scrolled into has the
    # toolbar (Flip's dock) right under the header, pinned there, and the
    # fallback just under the header sat on its tools: the music drawer's
    # note when the loop's end sets the beat, on both editors. Asked with the
    # page scrolled as far as it goes and the toolbar within a toast's reach
    # of the header, so the row cannot pass by the toolbar being elsewhere.
    print("\nLAYOUT — a toast and the chip, with the toolbar right under the header")
    UNDER = """(sel) => { const t = document.querySelector(sel), box = (el) => { if (!el || !el.getClientRects().length) return null;
          const r = el.getBoundingClientRect(); return (r.width || r.height) ? r : null; };
        if (!t || !t.classList.contains('show')) return { shown: false };
        const a = t.getBoundingClientRect(), hd = box(document.querySelector('.header')),
              br = box(document.getElementById('toolBar') || document.querySelector('.flip-tools'));
        const hit = (r) => !!r && a.top < r.bottom && a.bottom > r.top && a.left < r.right && a.right > r.left;
        return { shown: true, top: Math.round(a.top), bottom: Math.round(a.bottom), header: hit(hd), bar: hit(br),
                 reach: !!(hd && br) && br.top < hd.bottom + 8 + a.height, barTop: br && Math.round(br.top), headerBottom: hd && Math.round(hd.bottom) }; }"""
    for _route, _sel, _say in (("/skribl-pad", "#toast", "() => showToast('Saved as a file', null)"),
                               ("/flip", "#flipChip", "() => chip('Draft restored')")):
        _ctx = browser.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True)
        _pg = _ctx.new_page()
        browsing.goto(_pg, BASE, _route)
        _pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        browsing.pad_drawer(_pg, "music", settle=1600)
        # A song in it and its tallest door open (Restart), so the drawer is
        # taller than the screen as when it is worked in, and the page then
        # scrolled until the toolbar meets the header's foot. Scrolled to its
        # end with the Beat door open, CI's fonts left the bar 53px short of
        # the header (run 40674638110, the Pad on both databases).
        _pg.set_input_files("#musicInput", {"name": "m.wav", "mimeType": "audio/wav", "buffer": _wav(12.0)})
        _pg.wait_for_function("() => document.getElementById('musicUploadBtn').classList.contains('loaded')", timeout=20000)
        _pg.wait_for_timeout(3500)                  # the song's own toast has come and gone
        _pg.click('#musicDoors .dp-tile[data-dp="restart"]'); _pg.wait_for_timeout(600)
        _pg.evaluate("""() => { const b = (document.getElementById('toolBar') || document.querySelector('.flip-tools')).getBoundingClientRect();
          scrollBy(0, b.top - document.querySelector('.header').getBoundingClientRect().bottom - 2); }""")
        _pg.wait_for_timeout(800)
        _pg.evaluate(_say); _pg.wait_for_timeout(400)
        _got = _pg.evaluate(UNDER, _sel)
        check(f"{'Pad' if _route == '/skribl-pad' else 'Flip'}: with a drawer scrolled into, the toolbar under the header, "
              f"{'a toast' if _route == '/skribl-pad' else 'the chip'} shows clear of both",
              _got.get("shown") and _got["reach"] and _got["top"] >= 0 and not _got["header"] and not _got["bar"], str(_got))
        _ctx.close()

    # On a phone a drawer opens below the toolbar and the page scrolls to
    # reveal it; that took Post, Play and ⋯ off the top of the screen (owner,
    # iPhone). The header now pins. Asked of what is PAINTED, not of a rect:
    # the point at Post's centre must hit Post once the drawer has scrolled
    # the page. Both editors, since they share the header rule.
    print("\nLAYOUT — on a phone, an open drawer does not take the header away")
    HIT = """() => { const p = document.getElementById('postBtn'), r = p.getBoundingClientRect();
        const x = r.left + r.width / 2, y = r.top + r.height / 2;
        const el = (y >= 0 && y <= innerHeight) ? document.elementFromPoint(x, y) : null;
        // Post is disabled until a take exists, and disabled is pointer-events:
        // none, so the hit test looks through it; ask for the HEADER it sits in.
        return { scrollY: Math.round(scrollY), top: Math.round(r.top), hit: !!(el && p.closest('.header').contains(el)) }; }"""
    for _route, _open in (("/skribl-pad", "draw"), ("/flip", "music")):
        _ctx = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        _pg = _ctx.new_page()
        browsing.goto(_pg, BASE, _route)
        _pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        browsing.pad_drawer(_pg, _open, settle=1600)    # through the bar's own controls
        _h = _pg.evaluate(HIT)
        check(f"{_route} @390: with a drawer open and the page scrolled, Post is still on screen",
              _h["scrollY"] > 40 and _h["hit"], str(_h))
        _ctx.close()

    # Flip's stage had `flex: 1 1 52vh`, and a flex basis outranks the height
    # sizeStage() writes: at rest the stage grew into the slack and the canvas
    # was fitted to it; a drawer took the slack away, the stage fell back to
    # 52vh, and the page-action row (Duplicate, Blank...) sat ON the canvas —
    # owner, iPhone, and the iPad did it too. A drawer must not change the stage.
    print("\nLAYOUT — Flip: opening a drawer leaves the stage and the canvas alone")
    STAGE = """() => { const s = document.querySelector('.flip-stage').getBoundingClientRect(),
        p = document.getElementById('pad').getBoundingClientRect();
        return { stageH: Math.round(s.height), padBottom: Math.round(p.bottom), stageBottom: Math.round(s.bottom) }; }"""
    for _vp in ({"width": 390, "height": 844}, {"width": 820, "height": 1180}):
        _ctx = browser.new_context(viewport=_vp, is_mobile=_vp["width"] < 700, has_touch=True)
        _pg = _ctx.new_page()
        browsing.goto(_pg, BASE, "/flip")
        _pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        _rest = _pg.evaluate(STAGE)
        browsing.pad_drawer(_pg, "music", settle=1200)
        _open = _pg.evaluate(STAGE)
        check(f"/flip @{_vp['width']}: the stage keeps its height and the canvas stays inside it",
              _open["stageH"] == _rest["stageH"] and _open["padBottom"] <= _open["stageBottom"] + 1,
              f"rest {_rest}, drawer open {_open}")
        _ctx.close()

    # During a replay the toolbar fades out but keeps its band (so the canvas
    # never resizes); on a phone that band sat EMPTY under a 5px bar pressed on
    # the canvas rim (owner, iPhone). The scrubber now lives in the band. Asked
    # of the painted pixel at the bar's centre, and of where that centre is.
    print("\nLAYOUT — on a phone, the replay scrubber sits in the toolbar's band")
    _ctx = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    _pg = _ctx.new_page()
    browsing.goto(_pg, BASE, "/skribl-pad")
    _pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
    _bx = _pg.locator("#canvas").bounding_box()
    _cx, _cy = _bx["x"] + _bx["width"] / 2, _bx["y"] + _bx["height"] / 2
    _pg.mouse.move(_cx, _cy); _pg.mouse.down()
    for _i in range(60):
        _pg.mouse.move(_cx + (_i % 20) * 6, _cy + (_i // 20) * 20); _pg.wait_for_timeout(30)
    _pg.mouse.up()
    _pg.evaluate("() => { if (recording) document.getElementById('recordBtn').click(); }")
    _pg.wait_for_timeout(300)
    _pg.evaluate("() => document.getElementById('playBtn').click()")
    _pg.wait_for_timeout(600)
    _sc = _pg.evaluate("""() => { const s = document.getElementById('playScrub').getBoundingClientRect(),
        t = document.getElementById('toolBar').getBoundingClientRect(), y = s.top + s.height / 2, x = s.left + s.width / 2;
        const el = document.elementFromPoint(x, y);
        return { y: Math.round(y), band: [Math.round(t.top), Math.round(t.bottom)], w: Math.round(s.width),
                 painted: !!(el && el.closest('#playScrub')) }; }""")
    check("@390: while replaying, the scrubber is painted inside the toolbar's band, toolbar-wide",
          _sc["band"][0] < _sc["y"] < _sc["band"][1] and _sc["painted"] and _sc["w"] > 300, str(_sc))
    _ctx.close()

    # Smear weight reused the 34px DIGIT cell of the Speed/Onion segments for
    # WORDS, so "Normal" and "Strong" ran into each other at every phone width.
    # Asked of the text's own box, not scrollWidth (which reads a few px over
    # even for a button that fits).
    print("\nLAYOUT — Flip's tune segments fit their words")
    FIT = """() => [...document.querySelectorAll('#tunePanel .seg button')].filter(b => b.offsetParent).map(b => {
        const r = document.createRange(); r.selectNodeContents(b); const cs = getComputedStyle(b);
        const room = b.getBoundingClientRect().width - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
        return [b.textContent.trim(), Math.round(r.getBoundingClientRect().width * 10) / 10, Math.round(room * 10) / 10]; })
        .filter(x => x[0] && x[1] > x[2] + 0.5)"""
    for _w in (360, 430):
        _ctx = browser.new_context(viewport={"width": _w, "height": 844}, is_mobile=True, has_touch=True)
        _pg = _ctx.new_page()
        browsing.goto(_pg, BASE, "/flip")
        _pg.evaluate("() => document.getElementById('tuneBtn').click()")
        _pg.wait_for_timeout(600)
        _over = _pg.evaluate(FIT)
        check(f"/flip @{_w}: no tune segment's label is wider than its cell", not _over, str(_over))
        _ctx.close()

    print("\nLAYOUT — on a phone the header is solid and carries no blur (v317)")
    # The owner's iPhone: the pinned header let the canvas show through it, and
    # after drawing its slot was empty until touched -- WebKit leaving a stale
    # backdrop-filter layer. On a phone the header is opaque with no blur.
    # Since the owner's "no container at rest", that ground shows only while
    # the drawing is under the header (lib/headerglass.js): at rest there is no
    # card on either size, and when the ground does show on a phone it is still
    # the v317 one -- solid, with no blur layer.
    HDR = """() => { const cs = getComputedStyle(document.querySelector('.header'));
        const m = cs.backgroundColor.match(/rgba?\\(([^)]+)\\)/); const parts = m ? m[1].split(',') : [];
        return { alpha: parts.length === 4 ? +parts[3] : 1,
                 blur: (cs.webkitBackdropFilter || cs.backdropFilter || 'none') }; }"""
    for _path in ("/skribl-pad", "/flip"):
        for _w, _phone in ((390, True), (1100, False)):
            _ctx = browser.new_context(viewport={"width": _w, "height": 844}, is_mobile=_phone, has_touch=_phone)
            _pg = _ctx.new_page()
            browsing.goto(_pg, BASE, _path)
            _h = _pg.evaluate(HDR)
            check(f"{_path} @{_w}: at rest the header has no card and no blur layer",
                  _h["alpha"] == 0 and _h["blur"] == "none", str(_h))
            if _phone:
                _pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
                browsing.pad_drawer(_pg, "draw", settle=900)
                _h = _pg.evaluate(HDR)
                check(f"{_path} @{_w}: over the drawing the header is opaque and has no blur layer",
                      _h["alpha"] == 1 and _h["blur"] == "none", str(_h))
            _ctx.close()

    # THE PAD'S BAR IS 44x44 ON A PHONE (owner's bottom-bar work). Six controls
    # -- the pen swoosh, Eraser, Shape, Undo, Redo, Media -- each a full 44px in
    # both directions, on ONE row, at the narrowest common Android width and
    # the two iPhone widths. Measured as painted boxes, and each asked what is
    # painted at its centre: a rect is not a paint (WORKING-AGREEMENTS).
    BAR = """() => { const ids = ['penToolBtn','eraserToolBtn','shapeToolBtn','undoBtn','redoBtn','mediaOpenBtn'];
        return ids.map(id => { const e = document.getElementById(id); if (!e) return { id, missing: true };
            const r = e.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
            const hit = document.elementFromPoint(x, y);
            return { id, w: Math.round(r.width), h: Math.round(r.height), top: Math.round(r.top),
                     painted: !!hit && (hit === e || e.contains(hit)) }; }); }"""
    for _w in (360, 393, 402):
        _ctx = browser.new_context(viewport={"width": _w, "height": 844}, is_mobile=True, has_touch=True)
        _pg = _ctx.new_page()
        browsing.goto(_pg, BASE, "/skribl-pad")
        _pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        # Undo and Redo are disabled on an empty canvas, and a disabled control
        # takes no hit test (see the note at .toolbar .undo-btn in styles.css).
        _cb = _pg.locator("#canvas").bounding_box()
        for _yy in (120, 220):     # two strokes, one undone: Undo AND Redo both live
            _pg.mouse.move(_cb["x"] + 60, _cb["y"] + _yy); _pg.mouse.down()
            _pg.mouse.move(_cb["x"] + 220, _cb["y"] + _yy + 40, steps=8); _pg.mouse.up()
        _pg.click("#undoBtn"); _pg.wait_for_timeout(300)
        _bar = _pg.evaluate(BAR)
        _small = [c for c in _bar if c.get("missing") or c["w"] < 44 or c["h"] < 44 or not c["painted"]]
        check(f"/skribl-pad @{_w}: every bar control is a painted 44x44 or larger",
              not _small, str(_small or [f"{c['id']} {c['w']}x{c['h']}" for c in _bar]))
        check(f"/skribl-pad @{_w}: ...and the six sit on one row",
              len({c["top"] for c in _bar if not c.get("missing")}) == 1, str([(c["id"], c.get("top")) for c in _bar]))
        _ctx.close()

    print("\nLAYOUT — Flip fits the window: the dock ends inside it, like the Pad's (v318)")
    # Owner, Windows at an effective 965x744 and an iPhone: with nine pages the
    # dock was cut off at the bottom. Two causes, pinned separately. Flip's
    # stage floor (52vh) outranked the fit at every size, and the header grew
    # 2px once a second page existed with nothing re-fitting the stage. Nine
    # pages, because the second cause needs them; the page measured is the
    # whole document, because a dock inside the window with the page still
    # scrolling is the same complaint. Sizes: the owner's two, a short laptop,
    # two phones.
    FIT_Q = """() => { const d = document.querySelector('.flip-tools').getBoundingClientRect();
      return { inner: innerHeight, doc: document.documentElement.scrollHeight,
               dock: Math.round(d.bottom),
               labels: [...document.querySelectorAll('.addcol .addbtn')].map(e =>
                 ({ t: e.textContent.trim(), clip: e.scrollWidth > e.clientWidth,
                    h: Math.round(e.getBoundingClientRect().height) })) }; }"""
    for (_w, _h, _mob) in ((1544, 1190, False), (965, 744, False), (1280, 640, False),
                           (390, 664, True), (375, 560, True)):
        _ctx = browser.new_context(viewport={"width": _w, "height": _h}, is_mobile=_mob, has_touch=_mob)
        _pg = _ctx.new_page()
        browsing.goto(_pg, BASE, "/flip")
        for _i in range(8):
            _pg.click("#addblank"); _pg.wait_for_timeout(80)
        _pg.wait_for_timeout(400)
        _f = _pg.evaluate(FIT_Q)
        check(f"/flip {_w}x{_h}, nine pages: the dock ends inside the window",
              _f["dock"] <= _f["inner"], f"dock bottom {_f['dock']} in a {_f['inner']}px window")
        check(f"/flip {_w}x{_h}: ...and the page does not scroll past it",
              _f["doc"] <= _f["inner"], f"document {_f['doc']}px in a {_f['inner']}px window")
        check(f"/flip {_w}x{_h}: the add row is one line of four, none clipped",
              len(_f["labels"]) == 4 and not any(l["clip"] for l in _f["labels"])
              and max(l["h"] for l in _f["labels"]) <= 36, str(_f["labels"]))
        _ctx.close()

    # A re-fit the WINDOW did not cause must still reach what tracks the canvas.
    # The chrome observer re-fits when the header or strip changes height; an
    # armed eyedropper lens repositions on a resize, so without one it stayed
    # over the spot the canvas had left (main's CI after #289). The header is
    # grown 30px by hand, the thing a late font or a second page does for real;
    # the PAINTED lens has to move with the canvas.
    _ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=3,
                               is_mobile=True, has_touch=True)
    _pg = _ctx.new_page()
    browsing.goto(_pg, BASE, "/flip")
    browsing.pad_drawer(_pg, "draw", settle=500)
    _eb = _pg.locator("#eyedropperBtn").bounding_box()
    _pg.touchscreen.tap(_eb["x"] + _eb["width"] / 2, _eb["y"] + _eb["height"] / 2)
    _pg.wait_for_timeout(500)
    LENS_Q = """() => { const l = document.querySelector('.eyedropper-lens'), p = document.getElementById('pad');
      if (!l || l.hidden) return null; const a = l.getBoundingClientRect(), b = p.getBoundingClientRect();
      return { lt: a.top, ll: a.left, pt: b.top, pl: b.left }; }"""
    _l0 = _pg.evaluate(LENS_Q)
    _pg.evaluate("() => { document.querySelector('.header').style.paddingBottom = '30px'; }")
    _pg.wait_for_timeout(500)
    _l1 = _pg.evaluate(LENS_Q)
    _ok = bool(_l0 and _l1) and abs(_l1["pt"] - _l0["pt"]) >= 10 \
          and abs((_l1["lt"] - _l0["lt"]) - (_l1["pt"] - _l0["pt"])) <= 1 \
          and abs((_l1["ll"] - _l0["ll"]) - (_l1["pl"] - _l0["pl"])) <= 1
    check("/flip 390, eyedropper armed: a re-fit from the chrome moves the painted lens with the canvas",
          _ok, f"before {_l0}, after {_l1}")
    _ctx.close()

    # The floor is kept for what it was written for: the Tune panel open on a
    # phone still leaves the canvas at least 52vh, rather than a sliver.
    _ctx = browser.new_context(viewport={"width": 390, "height": 664}, is_mobile=True, has_touch=True)
    _pg = _ctx.new_page()
    browsing.goto(_pg, BASE, "/flip")
    waits.tune(_pg); _pg.wait_for_timeout(700)
    _st = _pg.evaluate("() => [document.querySelector('.tune-shell').classList.contains('open'),"
                       " document.querySelector('.flip-stage').offsetHeight, innerHeight]")
    check("/flip 390x664, Tune open: the stage keeps its 52vh floor",
          _st[0] and _st[1] >= round(0.52 * _st[2]) - 1, f"open={_st[0]} stage {_st[1]}px of {_st[2]}")
    _ctx.close()

    # THE RIGHT-HAND PAIR: MEDIA 32px AND MAGNIFY 26px, BOTH AT A 1.8px LINE
    # (owner, from true-1x mocks: "C and do whatever you think will look best
    # with magnify"). A rendered line is stroke-width x size / viewBox, so the
    # size and the glyph's stroke-width must move together -- smaller at the
    # same width went muddy, which is how 36px at 2.2 came to be replaced.
    # Asked of the painted box and the computed width. Magnify is desktop-only
    # (hidden on a phone and a touch-sized window), so it is asked at desktop
    # width, where it must show.
    #
    # AND THE DOT GOES WITH THE GLYPH. It was placed in fixed pixels tuned on
    # the 40px glyph, stayed put when the glyph went to 36, and floated off the
    # frame's corner (owner: "did you adjust the green dot on the icon?"). Its
    # centre must sit at the owner's offset as a fraction of the glyph: 15.5/40
    # right of and 14.25/40 above the glyph's centre. Forced visible to be
    # measured -- the question is where it sits, which a rect can answer.
    print("\nLAYOUT — Media 32px and Magnify 26px at one 1.8px line; the dot on the frame's corner")
    ICON = """() => { const line = (svg) => { if (!svg) return null; const r = svg.getBoundingClientRect(), vb = svg.viewBox.baseVal;
          const sw = parseFloat(getComputedStyle(svg).strokeWidth) || parseFloat(svg.getAttribute('stroke-width'));
          return { size: Math.round(r.width * 10) / 10, line: Math.round(sw * r.width / vb.width * 100) / 100,
                   shown: r.width > 0, cx: r.left + r.width / 2, cy: r.top + r.height / 2 }; };
        const dot = document.querySelector('#mediaOpenBtn .tab-dot');
        dot.hidden = false; dot.style.display = 'block';
        const d = dot.getBoundingClientRect(), m = line(document.querySelector('#mediaOpenBtn .media-glyph'));
        return { media: m, magnify: line(document.querySelector('#magnifyBtn svg')),
                 dot: { dx: Math.round((d.left + d.width / 2 - m.cx) * 100) / 100,
                        dy: Math.round((m.cy - (d.top + d.height / 2)) * 100) / 100 } }; }"""
    INK_GAPS = """() => { const ink = (sel) => { const svg = document.querySelector(sel); if (!svg) return null;
          const r = svg.getBoundingClientRect(), vb = svg.viewBox.baseVal, k = r.width / vb.width;
          const half = (parseFloat(getComputedStyle(svg).strokeWidth) || 0) * k / 2; let L = 1e9, R = -1e9;
          svg.querySelectorAll('path,rect,circle,line,polyline').forEach(el => { const b = el.getBBox();
            const h = el.getAttribute('stroke') === 'none' ? 0 : half;
            L = Math.min(L, r.left + (b.x - vb.x) * k - h); R = Math.max(R, r.left + (b.x + b.width - vb.x) * k + h); });
          return { L, R }; };
        const u = ink('#undoBtn svg') || ink('#undo svg'), d = ink('#redoBtn svg') || ink('#redo svg');
        const m = ink('#mediaOpenBtn .media-glyph'), g = ink('#magnifyBtn svg');
        if (!u || !d || !m || !g) return null;
        return { undoRedo: Math.round((d.L - u.R) * 10) / 10, mediaMag: Math.round((g.L - m.R) * 10) / 10 }; }"""
    for _path in ("/skribl-pad", "/flip"):
        # 600 twice: a phone, and a narrow window with a mouse, where Magnify
        # still shows and the phone tier's old 22px rule used to reach it. 880
        # is as wide as a window is with Media in its row: from 900 Photo and
        # Music are tabs down the side (lib/sidetabs.js), and there Magnify is
        # asked of Redo, below.
        for _w, _phone in ((390, True), (600, True), (600, False), (800, False), (880, False)):
            _ctx = browser.new_context(viewport={"width": _w, "height": 844}, is_mobile=_phone, has_touch=_phone)
            _pg = _ctx.new_page()
            browsing.goto(_pg, BASE, _path)
            _i = _pg.evaluate(ICON)
            _m, _g, _d = _i["media"], _i["magnify"], _i["dot"]
            _w = f"{_w}{'' if _phone else ' mouse'}"
            check(f"{_path} @{_w}: the Media icon is drawn at 32px",
                  abs(_m["size"] - 32) <= 0.5, str(_m))
            check(f"{_path} @{_w}: ...at a 1.8px line",
                  abs(_m["line"] - 1.8) <= 0.05, str(_m))
            _want = (_m["size"] * 15.5 / 40, _m["size"] * 14.25 / 40)
            check(f"{_path} @{_w}: the dot sits on the frame's corner, at the owner's offset scaled to the glyph",
                  abs(_d["dx"] - _want[0]) <= 0.5 and abs(_d["dy"] - _want[1]) <= 0.5,
                  f"dot centre {_d['dx']} right, {_d['dy']} up of the glyph's; wanted "
                  f"{_want[0]:.2f}, {_want[1]:.2f}")
            if not _phone:
                check(f"{_path} @{_w}: Magnify is drawn at the tools' 26px",
                      _g is not None and _g["shown"] and abs(_g["size"] - 26) <= 0.5, str(_g))
                check(f"{_path} @{_w}: ...at the same line as Media beside it",
                      _g is not None and abs(_g["line"] - _m["line"]) <= 0.05, f"{_g} vs {_m}")
                # ONE RHYTHM AT THE RIGHT END: the drawn icons of Media and
                # Magnify sit as far apart as Undo's and Redo's beside them.
                # Their buttons were 4px apart, set when Magnify was a 24px
                # glyph beside a 36px Media; at 26 beside 32 the icons sat 24px
                # apart against Undo and Redo's 34.5 (owner: "it looks kind of
                # weird now that the magnifying glass is so big"). Asked of the
                # INK -- each glyph's geometry plus half its stroke -- because
                # the buttons are the same width whatever is drawn in them.
                # DESKTOP: a narrow window with a mouse keeps the dock's gap
                # (no slack in that row -- +10 clipped it at 440 -- and Undo and
                # Redo are spaced on that tier's own rhythm). The row's clip
                # checks above cover it there.
                if _w.startswith(("880", "800")):
                    _gap = _pg.evaluate(INK_GAPS)
                    check(f"{_path} @{_w}: Media and Magnify sit as far apart as Undo and Redo",
                          _gap is not None and abs(_gap["mediaMag"] - _gap["undoRedo"]) <= 1.5, str(_gap))
            _ctx.close()

    # ------------------------------------------------------------ 150% zoom
    # SAFARI'S PAGE ZOOM AT 150% (the owner's L3, the v327 re-test). A 402pt
    # iPhone at 150% lays every page out 268 CSS px wide, under the 320 this
    # suite keeps as the safety net, and the owner's screenshots found three
    # things there. Each row was red on the tree before its fix.
    print("\nLAYOUT 150% — Safari's Page Zoom on a 402pt iPhone (268px)")
    HOLD_RESIZE = ("window.addEventListener('resize', e => {"
                   " if (window.__holdResize) e.stopImmediatePropagation(); }, true);")

    def phone_at(w):
        return browser.new_context(viewport={"width": w, "height": round(744 * w / 402)},
                                   device_scale_factor=3, is_mobile=True, has_touch=True)

    # BACK TO 100% WITHOUT A RELOAD: "When I switch back to 100% I get 3rd
    # screen shot" -- the drawing kept its 150% size in a band of empty page.
    # A zoom changed in Settings while Safari sat in the background reached
    # the page with no resize event; the Pad re-fit only on one, Flip on its
    # chrome changing size (lib/chromefit.js, both editors' now). The event is
    # held back here and the drawing has to grow anyway. Flip passed before
    # the fix: its row guards the watch it now shares.
    for _ed, _path, _sel in (("Pad", "/skribl-pad", "#canvas"), ("Flip", "/flip", "#pad")):
        _ctx = phone_at(268)
        _pg = _ctx.new_page()
        _pg.add_init_script(HOLD_RESIZE)
        browsing.goto(_pg, BASE, _path)
        _pg.wait_for_timeout(2600)            # past the dock's once-per-load glide
        draw_a_stroke(_pg)
        _w0 = _pg.locator(_sel).bounding_box()["width"]
        _pg.evaluate("() => { window.__holdResize = true; }")
        _pg.set_viewport_size({"width": 402, "height": 744})
        _pg.wait_for_timeout(800)
        _w1 = _pg.locator(_sel).bounding_box()["width"]
        check(f"{_ed}: from 150% back to 100% with no resize event, the drawing re-fits",
              _w1 >= _w0 * 1.3, f"{_w0:.0f}px wide at 150%, {_w1:.0f}px at 100%")
        _ctx.close()

    # AND THE OTHER WAY, 100% to 150% without a reload. Once the page
    # outgrew the window the canvas area was as tall as the canvas in it, so
    # the fitted drawing propped itself up and the dock went 102px past the
    # bottom of the screen (app.js layoutEditorCanvas measures with the
    # drawing out of the way now). Flip re-fits from the window on the way
    # down and never had this.
    _ctx = phone_at(402)
    _pg = _ctx.new_page()
    browsing.goto(_pg, BASE, "/skribl-pad")
    _pg.wait_for_timeout(600)
    draw_a_stroke(_pg)
    _pg.set_viewport_size({"width": 268, "height": 496})
    _pg.wait_for_timeout(800)
    _z = _pg.evaluate("""() => ({ dock: Math.round(document.getElementById('toolBar').getBoundingClientRect().bottom),
        window: innerHeight, canvas: Math.round(document.getElementById('canvas').getBoundingClientRect().height) })""")
    check("Pad: from 100% to 150% with no reload, the drawing shrinks and the dock stays on screen",
          _z["dock"] <= _z["window"], str(_z))
    _ctx.close()

    # ADD TAKE ON ONE LINE. Hung from the canvas's middle, the pill may be
    # only half the canvas wide, and a tall drawing at 150% folded it into
    # "Add / take". Drawn at 100%, then the window narrowed to 268 and
    # shortened, so the drawing is fitted by its height and comes out narrow
    # (the owner's was 142px wide). Counted as the lines its words sit on: a
    # Range's rects, one per line. The label's own box would not do -- it is
    # a flex item, one box however many lines are inside it, and the first
    # draft of this row passed with the fix taken out.
    _ctx = phone_at(402)
    _pg = _ctx.new_page()
    browsing.goto(_pg, BASE, "/skribl-pad")
    _pg.wait_for_timeout(600)
    stop_the_take(_pg)
    _pg.set_viewport_size({"width": 268, "height": 380})
    _pg.wait_for_timeout(800)
    _t = _pg.evaluate("""() => { const p = document.getElementById('addTakePill');
        const c = document.getElementById('canvas').getBoundingClientRect();
        const r = document.createRange(); if (p) r.selectNodeContents(p.querySelector('span'));
        const lines = p ? new Set([...r.getClientRects()].map(b => Math.round(b.top))).size : 0;
        return { shown: !!p && !p.hidden, lines,
                 canvas: Math.round(c.width) + 'x' + Math.round(c.height) }; }""")
    check("Pad at 150%, a tall drawing: Keep drawing stays on one line",
          _t["shown"] and _t["lines"] == 1, str(_t))

    # THE POST PAGE'S ⋯ MENU. At 268 the ⋯ wraps onto a row of its own,
    # mid-screen, and the card hung from its right edge ran 89px off the left:
    # Share, Copy link and Public gallery cut. Kept 8px inside the window now
    # (app.js placeMenu), and its point still has to find the button.
    _pg.click("#postBtn")
    _pg.wait_for_timeout(400)
    _post = browsing.submit_post(_pg)
    _ctx.close()
    if not _post.get("url"):
        check("post page at 150%: a post to open (fixture)", False, str(_post))
    else:
        _ctx = phone_at(268)
        _pg = _ctx.new_page()
        _pg.goto(_post["url"], wait_until="load")
        _pg.wait_for_timeout(1200)
        _pg.click("#playerMoreBtn")
        _pg.wait_for_timeout(400)
        _m = _pg.evaluate("""() => { const m = document.getElementById('playerMenu');
            const b = document.getElementById('playerMoreBtn').getBoundingClientRect();
            const r = m.getBoundingClientRect(), a = getComputedStyle(m, '::after');
            const tip = r.right - 1 - parseFloat(a.right) - parseFloat(a.width) / 2;
            return { open: !m.hidden, left: Math.round(r.left), right: Math.round(r.right), width: innerWidth,
                     tip: Math.round(tip), button: [Math.round(b.left), Math.round(b.right)] }; }""")
        check("post page at 150%: the ⋯ menu opens inside the window",
              _m["open"] and _m["left"] >= 0 and _m["right"] <= _m["width"], str(_m))
        check("post page at 150%: ...and its point still finds the ⋯",
              _m["button"][0] <= _m["tip"] <= _m["button"][1], str(_m))
        _ctx.close()

    browser.close()

bad = [r for r in results if not r[0]]
print(f"\n{'='*62}\n{len(results)-len(bad)}/{len(results)} passed" +
      ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))

# The failure has to travel through the channel run_harness.sh actually reads.
# Eight suites printed their failures and exited 0, and the runner recorded them
# as ok. Printing it is not reporting it.
sys.exit(1 if bad else 0)
