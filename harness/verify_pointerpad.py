"""Pad draws on Pointer Events (SK312-002): does every path that hangs off a
stroke still work, driven by REAL browser input?

The migration's risk is not the stroke itself. preventDefault() on a
pointerdown suppresses the compatibility MOUSE events for that press, so any
listener Pad hangs off a stroke that still waits for mousemove/mouseup goes
silently dead -- with no error, and with a synthetic-event suite green. So every
row here is driven through CDP (Playwright's mouse, Input.dispatchTouchEvent,
and Input.dispatchMouseEvent with pointerType 'pen'), which produces the whole
real event sequence: pointer, touch and compatibility mouse, in browser order.

What each row pins, and what it replaced:
  * a mouse stroke, and a touch stroke, each land as ONE stroke group;
  * a stroke that leaves the canvas and comes back is still one stroke
    (pointer capture replaced a window mousemove);
  * a second pointer mid-stroke neither restarts nor joins it (the ownership
    rule Flip already had);
  * two fingers on the canvas pinch-zoom and draw nothing;
  * ...and two that start in the middle of an empty canvas, on its words or where they were,
    where a thumb resting off the drawing is still not a second finger;
  * an Apple-Pencil-like pen varies the width, and a finger does not -- the
    end-to-end plumbing verify_pressure could only mark UNVERIFIED while Pad
    was on touch events;
  * the eraser ring follows a MOUSE erase (it listened for mousemove);
  * a mouse drags the photo in reposition mode (it listened on window mouse*);
  * a mouse stroke schedules the autosave (it listened for canvas mouseup);
  * the input log (lib/inputlog.js) is not asked for without ?inputlog, and
    with it marks a press either editor refused, with the editor's state;
  * nothing heavy happens while the pen is down: the draft's save waits for
    the lift, the saved pill drops its glass, and the take's clock is written
    only when its words change.
"""
import os
import struct
import sys
import time
import zlib

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assertions import make_check  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except Exception as exc:                                   # pragma: no cover
    print(f"SUITE-SKIPPED: playwright unavailable ({exc})")
    raise SystemExit(77)

results = []
check = make_check(results)

STATE = """() => ({
  groups: strokeGroups.length, points: strokes.length,
  last: strokeGroups.length ? strokeGroups[strokeGroups.length - 1] : 0,
  drawing: drawing, zoom: ZoomView ? ZoomView.get().zoom : null })"""
LAST_SIZES = """() => { const n = strokeGroups.length ? strokeGroups[strokeGroups.length-1] : 0;
  return n ? strokes.slice(-n).map(p => +p.size.toFixed(3)) : []; }"""


def png(w, h):
    """A real PNG, so the photo path's validators see a real image."""
    raw = b"".join(b"\x00" + bytes((40, 160, 90)) * w for _ in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def fresh(b, touch=False):
    ctx = b.new_context(viewport={"width": 1100, "height": 900}, has_touch=touch)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(BASE + "/skribl-pad", wait_until="load")
    pg.evaluate("() => localStorage.clear()")
    pg.reload(wait_until="load")
    pg.wait_for_function("() => typeof strokeGroups !== 'undefined' && !!ZoomView", timeout=15000)
    box = pg.locator("#canvas").bounding_box()
    return ctx, pg, errs, box


def mouse_stroke(pg, box, x0=0.3, y0=0.4, steps=10, dx=0.03, dy=0.01):
    pg.mouse.move(box["x"] + box["width"] * x0, box["y"] + box["height"] * y0)
    pg.mouse.down()
    for i in range(1, steps + 1):
        pg.mouse.move(box["x"] + box["width"] * (x0 + i * dx), box["y"] + box["height"] * (y0 + i * dy))
    pg.mouse.up()


with sync_playwright() as sp:
    b = sp.chromium.launch()

    print("\nPOINTER PAD — a stroke is one pointer's, from down to up")
    ctx, pg, errs, box = fresh(b)
    mouse_stroke(pg, box)
    s = pg.evaluate(STATE)
    check("a real mouse stroke lands as one stroke group", s["groups"] == 1 and s["last"] >= 8, str(s))

    # Out past the right edge and back, button held throughout.
    y = box["y"] + box["height"] * 0.6
    pg.mouse.move(box["x"] + box["width"] * 0.8, y)
    pg.mouse.down()
    for x in (0.9, 1.05, 1.2, 1.05, 0.9, 0.8):
        pg.mouse.move(box["x"] + box["width"] * x, y)
    outside = pg.evaluate("() => drawing")
    pg.mouse.up()
    s2 = pg.evaluate(STATE)
    beyond = pg.evaluate("""() => { const n = strokeGroups[strokeGroups.length - 1];
        const w = getCanvasLogicalSize().width;
        return strokes.slice(-n).filter(p => p.x > w).length; }""")
    check("a stroke that leaves the canvas and comes back is still ONE stroke",
          s2["groups"] == 2 and outside is True and s2["last"] >= 6,
          f"{s2}; drawing while outside: {outside}")
    check("...and it kept following the pointer out there (pointer capture)",
          beyond >= 2, f"{beyond} captured points past the right edge")

    # A second pointer lands mid-stroke: refused, not a restart, not a join.
    pg.mouse.move(box["x"] + box["width"] * 0.2, box["y"] + box["height"] * 0.8)
    pg.mouse.down()
    pg.mouse.move(box["x"] + box["width"] * 0.25, box["y"] + box["height"] * 0.8)
    pg.evaluate("""([x, y]) => { const c = document.getElementById('canvas');
        const o = { pointerId: 99, pointerType: 'touch', isPrimary: false, bubbles: true,
                    cancelable: true, clientX: x, clientY: y, button: 0 };
        c.dispatchEvent(new PointerEvent('pointerdown', o));
        c.dispatchEvent(new PointerEvent('pointermove', Object.assign({}, o, { clientX: x + 40 })));
        c.dispatchEvent(new PointerEvent('pointerup', o)); }""",
                [box["x"] + box["width"] * 0.6, box["y"] + box["height"] * 0.2])
    still = pg.evaluate("() => drawing")
    pg.mouse.move(box["x"] + box["width"] * 0.3, box["y"] + box["height"] * 0.8)
    pg.mouse.up()
    s3 = pg.evaluate(STATE)
    check("a second pointer mid-stroke neither ends nor restarts the stroke",
          still is True and s3["groups"] == 3 and s3["points"] == sum(
              pg.evaluate("() => strokeGroups")),
          f"drawing after the intruder: {still}; {s3}")

    # Autosave after a MOUSE stroke (its trigger was a canvas mouseup).
    pg.wait_for_function("() => !!localStorage.getItem('skribl_autosave_v1')", timeout=6000)
    check("a mouse stroke schedules the autosave", True)
    check("no page errors from mouse drawing", not errs, "; ".join(errs[:2]))
    ctx.close()

    print("\nPOINTER PAD — touch: one finger draws, two fingers pinch")
    ctx, pg, errs, box = fresh(b, touch=True)
    cdp = ctx.new_cdp_session(pg)
    X, Y = box["x"] + box["width"] * 0.3, box["y"] + box["height"] * 0.5

    def touch(kind, pts):
        cdp.send("Input.dispatchTouchEvent",
                 {"type": kind, "touchPoints": [{"x": x, "y": y, "id": i} for i, (x, y) in pts]})

    touch("touchStart", [(1, (X, Y))])
    for i in range(1, 9):
        touch("touchMove", [(1, (X + i * 12, Y + i * 4))])
    touch("touchEnd", [])
    s = pg.evaluate(STATE)
    check("a real one-finger touch stroke lands as one stroke group",
          s["groups"] == 1 and s["last"] >= 6, str(s))

    z0 = pg.evaluate(STATE)["zoom"]
    touch("touchStart", [(1, (X, Y))])
    touch("touchStart", [(1, (X, Y)), (2, (X + 60, Y))])
    for i in range(1, 8):
        touch("touchMove", [(1, (X - i * 10, Y)), (2, (X + 60 + i * 10, Y))])
    touch("touchEnd", [])
    s = pg.evaluate(STATE)
    check("two fingers on the canvas pinch-zoom the view",
          s["zoom"] is not None and s["zoom"] > (z0 or 1) + 0.1, f"zoom {z0} -> {s['zoom']}")
    check("...and the pinch drew nothing", s["groups"] == 1, str(s))
    # THE HEADER COMES BACK (v315, the owner's first look on a phone: "no top
    # menu"). The chrome fades while a stroke is down; after a touch stroke and
    # a pinch the page must not be left in that state.
    chrome = pg.evaluate("""() => ({ stroking: document.body.classList.contains('stroking'),
        header: +getComputedStyle(document.querySelector('.header')).opacity }) """)
    check("after a touch stroke and a pinch the header is back at full strength",
          chrome["stroking"] is False and chrome["header"] > 0.9, str(chrome))
    # THE GLASS IS NEVER THE THING FADED (v315). The header is backdrop-filter
    # glass, and WebKit can fail to repaint such an element after its opacity
    # animates -- the owner's iPhone showed the header's slot empty after a
    # take. So during a stroke the header ELEMENT stays at opacity 1 while its
    # contents whisper, and afterwards the header is exactly as it was before
    # the stroke -- since "no container at rest" that is no card at all, so the
    # check compares with the header's own state a moment earlier rather than
    # naming a look.
    HDRSTATE = """() => { const cs = getComputedStyle(document.querySelector('.header'));
        return { self: +cs.opacity, bg: cs.backgroundColor, shadow: cs.boxShadow,
                 glass: cs.webkitBackdropFilter || cs.backdropFilter }; }"""
    before = pg.evaluate(HDRSTATE)
    pg.evaluate("() => document.body.classList.add('stroking')")
    pg.wait_for_timeout(700)
    mid = pg.evaluate("""() => { const h = document.querySelector('.header'), cs = getComputedStyle(h);
        // The take's readout is the one child that does NOT recede: its level
        // bars move only while the pen is down, so fading it would hide the
        // one thing animating (verify_ux READOUT pins it lit). Excluded by id,
        // so a new header child still has to fade to pass.
        return { self: +cs.opacity, kids: [...h.children].filter(k => k.id !== 'recIndicator')
                                            .map(k => +getComputedStyle(k).opacity),
                 glass: cs.webkitBackdropFilter || cs.backdropFilter }; }""")
    pg.evaluate("() => document.body.classList.remove('stroking')")
    pg.wait_for_timeout(500)
    after = pg.evaluate(HDRSTATE)
    check("while drawing, the header's contents fade but the glass element itself is never faded",
          mid["self"] == 1 and mid["kids"] and max(mid["kids"]) <= 0.15, str(mid))
    check("...and after the stroke the header is exactly as it was before it",
          after["self"] == 1 and after == before, f"{before} -> {after}")
    # A touch on the canvas is Pad's, never the browser's: the touchstart and
    # touchmove are prevented, which is what stops iOS zooming or scrolling
    # the page under a drawing finger (touch-action alone is not enough there).
    prevented = pg.evaluate("""() => { const c = document.getElementById('canvas');
        const r = c.getBoundingClientRect();
        const t = new Touch({ identifier: 9, target: c, clientX: r.left + 20, clientY: r.top + 20 });
        const mk = (k) => new TouchEvent(k, { touches: [t], targetTouches: [t], changedTouches: [t],
                                              bubbles: true, cancelable: true });
        const a = mk('touchstart'), m = mk('touchmove');
        c.dispatchEvent(a); c.dispatchEvent(m);
        c.dispatchEvent(new TouchEvent('touchend', { touches: [], targetTouches: [], changedTouches: [t],
                                                     bubbles: true, cancelable: true }));
        return [a.defaultPrevented, m.defaultPrevented]; }""")
    check("a one-finger touch on the canvas is not left to the browser (no page zoom/scroll)",
          prevented == [True, True], str(prevented))
    check("no page errors from touch", not errs, "; ".join(errs[:2]))
    ctx.close()

    # A STROKE WHOSE LIFT NEVER CAME (after v325; the owner's iPhone, checklist
    # P1: "several fast strokes and eventually it won't draw one... sometimes
    # next one draws and then soon fails"). A finger the browser knows has
    # lifted, whose end never reached the page's handlers, left the editor
    # holding a stroke for a finger that was gone: it refused the next finger,
    # and only the lift after that cleared the state. Simulated exactly so: the
    # browser ends the touch, and a listener installed before the page's own
    # swallows the end events (pointerup, pointercancel, lostpointercapture,
    # touchend, touchcancel). Both editors, real touch input; lib/lostlift.js is
    # the rule they share. The second row is its edge: two fingers really on
    # the glass are still a pinch, never a stroke.
    print("\nPOINTER PAD AND FLIP — a stroke whose lift never came does not cost the next one")
    for name, route, surface, groups in (("Pad", "/skribl-pad", "#canvas", "strokeGroups.length"),
                                         ("Flip", "/flip", "#pad", "frames[idx].strokeGroups.length")):
        lctx = b.new_context(viewport={"width": 402, "height": 874}, has_touch=True, is_mobile=True)
        lctx.add_init_script("""window.__dropLift = false;
          for (const k of ['pointerup', 'pointercancel', 'lostpointercapture', 'touchend', 'touchcancel'])
            window.addEventListener(k, (e) => { if (window.__dropLift) e.stopImmediatePropagation(); }, true);""")
        lp = lctx.new_page()
        lerrs = []
        lp.on("pageerror", lambda e: lerrs.append(str(e)))
        lp.goto(BASE + route, wait_until="load")
        lp.evaluate("() => localStorage.clear()")
        lp.reload(wait_until="load")
        lp.wait_for_function("(s) => typeof drawing !== 'undefined' && !!document.querySelector(s)", arg=surface, timeout=15000)
        lp.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        lcdp = lctx.new_cdp_session(lp)
        r = lp.locator(surface).bounding_box()
        cx, cy = r["x"] + r["width"] / 2, r["y"] + r["height"] / 2

        def lt(kind, pts):
            lcdp.send("Input.dispatchTouchEvent",
                      {"type": kind, "touchPoints": [{"x": x, "y": y, "id": i} for i, (x, y) in pts]})

        def lstroke(tid, y, end=True):
            lt("touchStart", [(tid, (cx - 90, y))])
            for k in range(1, 9):
                lt("touchMove", [(tid, (cx - 90 + k * 20, y + (k % 2) * 6))])
            if end:
                lt("touchEnd", [])

        G = "() => " + groups
        lstroke(1, cy - 120)
        g0 = lp.evaluate(G)
        lstroke(2, cy - 60, end=False)
        lp.evaluate("() => { window.__dropLift = true; }")
        lt("touchEnd", [])                    # the finger lifts; the page never hears it
        lp.evaluate("() => { window.__dropLift = false; }")
        stuck = lp.evaluate("() => drawing")
        lstroke(3, cy)                        # the next finger
        g1 = lp.evaluate(G)
        check(f"{name}: after a stroke whose lift never came, the next finger draws, and the stuck stroke is kept",
              stuck is True and g1 == g0 + 2 and lp.evaluate("() => !drawing"),
              f"groups {g0} -> {g1} (both strokes want a group: +2); drawing while stuck: {stuck}")
        lt("touchStart", [(4, (cx - 60, cy + 80))])
        lt("touchMove", [(4, (cx - 50, cy + 80))])
        lt("touchStart", [(4, (cx - 50, cy + 80)), (5, (cx + 60, cy + 80))])
        for k in range(1, 6):
            lt("touchMove", [(4, (cx - 50 - k * 10, cy + 80)), (5, (cx + 60 + k * 10, cy + 80))])
        lt("touchEnd", [])
        g2 = lp.evaluate(G)
        check(f"{name}: ...and two fingers on the glass are still a pinch that draws nothing",
              g2 == g1, f"groups {g1} -> {g2}")
        check(f"{name}: no page errors from a lost lift", not lerrs, "; ".join(lerrs[:2]))
        lctx.close()

    # AND WITH A THUMB RESTING ON THE GLASS (the owner's iPhone, the v326
    # re-test: "When I go really fast it stops accepting strokes at a certain
    # point, but after a little wait it will accept them again", and Flip
    # fine). The rescue above first asked whether the new finger was the ONLY
    # touch on the glass; a thumb resting off the drawing made it two, so the
    # Pad refused every finger after a lost lift until the thumb lifted, and
    # Flip, which ends a stroke on any lift, lost the one after it. Now the
    # stroke's own touch decides. The second row is the Pad's alone: a tap
    # anywhere that leaves the stroke's finger off the glass ends the stuck
    # stroke and brings the chrome back. Flip ends a stroke on any lift, so it
    # cannot fail that one.
    print("\nPOINTER PAD AND FLIP — a lost lift with a thumb resting on the glass")
    for name, route, surface, groups in (("Pad", "/skribl-pad", "#canvas", "strokeGroups.length"),
                                         ("Flip", "/flip", "#pad", "frames[idx].strokeGroups.length")):
        tctx = b.new_context(viewport={"width": 402, "height": 874}, has_touch=True, is_mobile=True)
        tctx.add_init_script("""window.__dropLift = false;
          for (const k of ['pointerup', 'pointercancel', 'lostpointercapture', 'touchend', 'touchcancel'])
            window.addEventListener(k, (e) => { if (window.__dropLift) e.stopImmediatePropagation(); }, true);""")
        tp = tctx.new_page()
        terrs = []
        tp.on("pageerror", lambda e: terrs.append(str(e)))
        tp.goto(BASE + route, wait_until="load")
        tp.evaluate("() => localStorage.clear()")
        tp.reload(wait_until="load")
        tp.wait_for_function("(s) => typeof drawing !== 'undefined' && !!document.querySelector(s)", arg=surface, timeout=15000)
        tp.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        tcdp = tctx.new_cdp_session(tp)
        r = tp.locator(surface).bounding_box()
        cx, cy = r["x"] + r["width"] / 2, r["y"] + r["height"] / 2
        THUMB = [(9, (8, 870))]               # at the foot of the glass, off the drawing

        def tt(kind, pts):
            # CDP: a touchStart or touchMove lists every touch that is down; a
            # touchEnd lists the touches that lift.
            tcdp.send("Input.dispatchTouchEvent",
                      {"type": kind, "touchPoints": [{"x": x, "y": y, "id": i} for i, (x, y) in pts]})

        def tstroke(tid, y, drop=False):
            tt("touchStart", THUMB + [(tid, (cx - 90, y))])
            for k in range(1, 9):
                tt("touchMove", THUMB + [(tid, (cx - 90 + k * 20, y + (k % 2) * 6))])
            if drop:
                tp.evaluate("() => { window.__dropLift = true; }")
            tt("touchEnd", [(tid, (cx + 70, y))])
            if drop:
                tp.evaluate("() => { window.__dropLift = false; }")

        G = "() => " + groups
        tt("touchStart", THUMB)
        tstroke(1, cy - 150)
        g0 = tp.evaluate(G)
        tstroke(2, cy - 100, drop=True)        # this lift is never heard
        after = []
        for k, y in enumerate((cy - 50, cy, cy + 50, cy + 100)):
            tstroke(3 + k, y)
            after.append(tp.evaluate(G) - g0)
        check(f"{name}: a lost lift with a thumb resting off the drawing: the next finger draws, and every one after",
              after == [2, 3, 4, 5], f"groups after each later stroke {after}, wanting 2, 3, 4, 5 (the stuck one kept)")
        if name == "Pad":
            tstroke(7, cy + 150, drop=True)    # stuck again, and no press on the drawing follows
            stuck = tp.evaluate("() => drawing")
            g1 = tp.evaluate(G)
            tt("touchStart", THUMB + [(8, (3, 300))])   # a tap beside the drawing
            tt("touchEnd", [(8, (3, 300))])
            tp.wait_for_timeout(450)
            done = tp.evaluate("""() => ({ drawing, stroking: document.body.classList.contains('stroking'),
                done: +getComputedStyle(document.querySelector('.rec-indicator > .btn.record')).opacity })""")
            check("Pad: ...and a tap beside the drawing ends a stuck stroke, kept, and the chrome comes back",
                  stuck is True and done["drawing"] is False and not done["stroking"] and done["done"] > 0.9
                  and tp.evaluate(G) == g1 + 1,
                  f"stuck {stuck}; after the tap {done}; groups {g1} -> {tp.evaluate(G)}")
        tt("touchEnd", THUMB)
        check(f"{name}: no page errors with a thumb resting", not terrs, "; ".join(terrs[:2]))
        tctx.close()

    # THE PANEL GOES AWAY ON A PHONE (owner's iPhone: "how to disappear the
    # magnifier? why is it showing on the phone?"). A pinch turns magnify on,
    # HUD and all; the only control that turned it off was #magnifyBtn, which a
    # phone does not show -- so one pinch left the panel over the drawing for
    # good. Where there is no button, being back at 100% ends it: Fit, or a
    # pinch back out. Driven with real touches on a phone-sized page.
    print("\nPOINTER PAD — on a phone, the magnifier panel leaves at 100%")
    pctx = b.new_context(viewport={"width": 402, "height": 874}, has_touch=True, is_mobile=True)
    pp = pctx.new_page()
    perrs = []
    pp.on("pageerror", lambda e: perrs.append(str(e)))
    pp.goto(BASE + "/skribl-pad", wait_until="load")
    pp.wait_for_function("() => typeof strokeGroups !== 'undefined' && !!ZoomView", timeout=15000)
    pb = pp.locator("#canvas").bounding_box()
    pcdp = pctx.new_cdp_session(pp)
    PX, PY = pb["x"] + pb["width"] * 0.5, pb["y"] + pb["height"] * 0.5

    def ptouch(kind, pts):
        pcdp.send("Input.dispatchTouchEvent",
                  {"type": kind, "touchPoints": [{"x": x, "y": y, "id": i} for i, (x, y) in pts]})

    def pinch(gap0, gap1):
        """Two fingers on the centre, gap0 px apart, moving until gap1 apart."""
        ptouch("touchStart", [(1, (PX - gap0 / 2, PY))])
        ptouch("touchStart", [(1, (PX - gap0 / 2, PY)), (2, (PX + gap0 / 2, PY))])
        for i in range(1, 8):
            g = gap0 + (gap1 - gap0) * i / 7
            ptouch("touchMove", [(1, (PX - g / 2, PY)), (2, (PX + g / 2, PY))])
        ptouch("touchEnd", [])
        pp.wait_for_timeout(250)

    HUD = """() => { const h = document.getElementById('zoomHud'), m = document.getElementById('magnifyBtn');
        return { shown: !!h && !h.hidden && h.getClientRects().length > 0,
                 button: !!m && m.offsetParent !== null, zoom: ZoomView.get().zoom }; }"""
    pinch(60, 180)
    h1 = pp.evaluate(HUD)
    check("on a phone a pinch zooms and shows the panel (there is no Magnify button to do it)",
          h1["shown"] and not h1["button"] and h1["zoom"] > 1.1, str(h1))
    # THE PANEL IS THE TOASTS' CLEAR GLASS (No dinge's leftovers, the owner's
    # "All yes", Nov 17): it was a grey glass. Light and dark.
    _zg = {}
    _th0 = pp.evaluate("() => document.documentElement.getAttribute('data-theme')")
    for _th in ("light", "dark"):
        pp.evaluate("(t) => document.documentElement.setAttribute('data-theme', t)", _th); pp.wait_for_timeout(200)
        _zg[_th] = pp.evaluate("""() => { const e = document.getElementById('zoomHud'), p = document.createElement('i');
            p.style.cssText = 'position:absolute;width:0;height:0;background-color:var(--chip-glass)'; e.parentElement.appendChild(p);
            const want = getComputedStyle(p).backgroundColor; p.remove(); return { got: getComputedStyle(e).backgroundColor, want }; }""")
    pp.evaluate("(t) => t ? document.documentElement.setAttribute('data-theme', t) : document.documentElement.removeAttribute('data-theme')", _th0)
    check("...and the panel is the toasts' clear glass, light and dark (it was a grey glass)",
          all(v["got"] == v["want"] for v in _zg.values()) and _zg["light"]["want"] != _zg["dark"]["want"], str(_zg))
    pp.tap("#zoomFitBtn"); pp.wait_for_timeout(400)
    h2 = pp.evaluate(HUD)
    check("...and tapping Fit returns to 100% AND puts the panel away",
          not h2["shown"] and abs(h2["zoom"] - 1) < 0.01, str(h2))
    pinch(60, 180)
    pinch(300, 40)
    h3 = pp.evaluate(HUD)
    check("...and pinching back out to 100% puts it away too",
          not h3["shown"] and abs(h3["zoom"] - 1) < 0.01, str(h3))
    check("no page errors from the phone pinch", not perrs, "; ".join(perrs[:2]))
    pctx.close()

    # A PINCH IN THE MIDDLE OF AN EMPTY PAPER IS A PINCH, its words there or not: a pinch starts in the middle,
    # and from Dec 11 to Dec 30 a new drawing's papers sat there, whose contacts were theirs and not the
    # canvas's (a pinch begun on one drew lines). Nothing is on the canvas to be touched now (verify_start); a
    # thumb resting off the drawing is still not a second finger. Both editors, real touches on a phone, a
    # fresh page for each gesture.
    print("\nPOINTER PAD AND FLIP — a pinch in the middle of an empty paper is a pinch")
    QTHUMB = (8, 870)                    # at the foot of the glass, off the drawing, as above
    for name, route in (("Pad", "/skribl-pad"), ("Flip", "/flip")):
        qerrs = []

        def qopen():
            c = b.new_context(viewport={"width": 402, "height": 874}, has_touch=True, is_mobile=True)
            p = c.new_page()
            p.on("pageerror", lambda e: qerrs.append(str(e)))
            p.goto(BASE + route, wait_until="load")
            p.wait_for_function("() => typeof ZoomView !== 'undefined' && !!ZoomView", timeout=15000)
            p.wait_for_timeout(400)
            g = p.evaluate("""() => {
                const mid = (o) => { const r = o.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; };
                const s = document.querySelector('#canvas, #pad').getBoundingClientRect();
                const w = mid(document.querySelector('.canvas-empty-hint'));
                return { words: [[w[0] - 40, w[1]], [w[0] + 40, w[1]]],
                         plain: [s.left + s.width / 2, s.top + s.height * 0.25] }; }""")
            return c, p, c.new_cdp_session(p), g

        def qtouch(cdp, kind, pts):
            # As above: a touchStart or touchMove lists every touch that is down;
            # a touchEnd lists the touches that lift.
            cdp.send("Input.dispatchTouchEvent",
                     {"type": kind, "touchPoints": [{"x": x, "y": y, "id": i} for i, (x, y) in pts]})

        QSTATE = """() => ({ zoom: ZoomView.get().zoom, words: document.querySelector('.canvas-empty-hand').getClientRects().length > 0,
            strokes: (typeof serializeFlip === 'function' ? serializeFlip({}).frames[0] : serializeSkribl().frames[0]).strokes.length })"""

        def qspread(both, late=False):
            c, p, cdp, g = qopen()
            if late:      # (their words gone to mist)
                p.wait_for_function("() => document.querySelector('.canvas-empty-hand').getAttribute('data-state') === 'gone'")
            a = g["words"][0]
            z = g["words"][1] if both else g["plain"]
            qtouch(cdp, "touchStart", [(1, a)])
            qtouch(cdp, "touchStart", [(1, a), (2, z)])
            mx, my = (a[0] + z[0]) / 2, (a[1] + z[1]) / 2
            for i in range(1, 8):
                f = 1 + 1.5 * i / 7
                qtouch(cdp, "touchMove", [(1, (mx + (a[0] - mx) * f, my + (a[1] - my) * f)),
                                          (2, (mx + (z[0] - mx) * f, my + (z[1] - my) * f))])
            qtouch(cdp, "touchEnd", [(1, a), (2, z)])
            p.wait_for_timeout(300)
            st = p.evaluate(QSTATE)
            c.close()
            return st

        s1 = qspread(False)
        check(f"{name}: a pinch with one finger on the words of an empty paper and one above them magnifies, and draws nothing",
              s1["zoom"] > 1.1 and s1["strokes"] == 0, str(s1))
        s2, s2l = qspread(True), qspread(True, late=True)
        check(f"{name}: ...and with both fingers on them, or where they were",
              s2["zoom"] > 1.1 and s2["strokes"] == 0 and s2l["zoom"] > 1.1 and s2l["strokes"] == 0 and not s2l["words"], f"{s2} {s2l}")
        # The thumb's rule holds there too: a finger moving from one draws.
        c, p, cdp, g = qopen()
        px, py = g["words"][1]
        qtouch(cdp, "touchStart", [(9, QTHUMB)])
        qtouch(cdp, "touchStart", [(9, QTHUMB), (1, (px, py))])
        for k in range(1, 9):
            qtouch(cdp, "touchMove", [(9, QTHUMB), (1, (px + k * 12, py - k * 14))])
        qtouch(cdp, "touchEnd", [(1, (px + 96, py - 112))])
        qtouch(cdp, "touchEnd", [(9, QTHUMB)])
        p.wait_for_timeout(300)
        s3 = p.evaluate(QSTATE)
        c.close()
        check(f"{name}: ...but with a thumb resting off the drawing, one finger moving from there draws, unmagnified",
              s3["zoom"] < 1.01 and s3["strokes"] >= 1, str(s3))
        check(f"{name}: no page errors from the pinches there", not qerrs, "; ".join(qerrs[:2]))

    print("\nPOINTER PAD — a pen's pressure reaches the line; a mouse's does not")
    ctx, pg, errs, box = fresh(b)
    cdp = ctx.new_cdp_session(pg)
    X, Y = box["x"] + box["width"] * 0.3, box["y"] + box["height"] * 0.3

    def pen(kind, x, y, force):
        cdp.send("Input.dispatchMouseEvent", {"type": kind, "x": x, "y": y, "button": "left",
                                              "buttons": 1 if kind != "mouseReleased" else 0,
                                              "clickCount": 1, "pointerType": "pen", "force": force})

    forces = [0.15, 0.3, 0.5, 0.7, 0.9, 1.0, 0.8, 0.4]
    pen("mousePressed", X, Y, forces[0])
    for i, f in enumerate(forces[1:], 1):
        pen("mouseMoved", X + i * 15, Y + i * 5, f)
    pen("mouseReleased", X + 120, Y + 40, 0.4)
    sizes = pg.evaluate(LAST_SIZES)
    check("a pen stroke's width follows its pressure",
          len(sizes) >= 5 and len(set(sizes)) >= 3, f"sizes {sizes}")
    mouse_stroke(pg, box, y0=0.6)
    msizes = pg.evaluate(LAST_SIZES)
    check("a mouse stroke stays one width", bool(msizes) and len(set(msizes)) == 1, f"sizes {msizes}")
    ctx.close()

    print("\nPOINTER PAD — what hangs off a stroke still hears it")
    ctx, pg, errs, box = fresh(b)
    pg.evaluate("() => { const b = document.querySelector('[data-tool=\"eraser\"]') || document.getElementById('eraserBtn'); if (b) b.click(); }")
    pg.wait_for_function("() => tool === 'eraser'", timeout=5000)
    RING = "() => { const r = document.getElementById('eraserCursor'); return r ? r.style.left + '|' + r.style.top + '|' + r.style.transform : null; }"
    pg.mouse.move(box["x"] + box["width"] * 0.3, box["y"] + box["height"] * 0.3)
    pg.mouse.down()
    pg.mouse.move(box["x"] + box["width"] * 0.35, box["y"] + box["height"] * 0.3)
    r1 = pg.evaluate(RING)
    pg.mouse.move(box["x"] + box["width"] * 0.6, box["y"] + box["height"] * 0.55)
    r2 = pg.evaluate(RING)
    pg.mouse.up()
    check("the eraser ring follows the mouse DURING an erase", r1 is not None and r1 != r2,
          f"ring {r1!r} then {r2!r}")

    check("no page errors from the eraser", not errs, "; ".join(errs[:2]))
    ctx.close()

    # A fresh page: the erase above auto-armed a recording, and reposition is
    # refused while one runs -- a fixture that would fail for the wrong reason.
    ctx, pg, errs, box = fresh(b)
    pg.set_input_files("#photoInput", {"name": "wide.png", "mimeType": "image/png",
                                       "buffer": png(1600, 300)})
    pg.wait_for_function("() => typeof photoBgImg !== 'undefined' && photoBgImg.naturalWidth > 0",
                         timeout=10000)
    pg.evaluate("() => enterReposition()")
    check("precondition: reposition mode is on", pg.evaluate("() => repositioning === true"),
          "without it the drag below is an ordinary stroke and proves nothing")
    ox0 = pg.evaluate("() => photoOffsetX")
    pg.mouse.move(box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.5)
    pg.mouse.down()
    for i in range(1, 8):
        pg.mouse.move(box["x"] + box["width"] * (0.5 + i * 0.04), box["y"] + box["height"] * 0.5)
    pg.mouse.up()
    ox1 = pg.evaluate("() => photoOffsetX")
    check("a mouse drags the photo in reposition mode", abs(ox1 - ox0) > 0.02,
          f"photoOffsetX {ox0} -> {ox1}")
    check("no page errors from the photo drag", not errs, "; ".join(errs[:2]))
    ctx.close()

    # THE INPUT LOG (lib/inputlog.js, both editors). The owner's iPhone after
    # v326, T1: one finger, really fast, no thumb resting, nowhere near an
    # edge, and the Pad "stops drawing ... if you wait a second it will accept
    # your strokes", Flip fine. Chromium keeps every such stroke, so the phone
    # is asked: opened with ?inputlog, each editor records what the screen
    # said and what it did, and Copy hands that over as text. Off, it must add
    # nothing; on, a press the editor refused has to say so, and why.
    print("\nPOINTER PAD AND FLIP — the input log: off unless asked; on, a refused press says so")
    for name, route, surface in (("Pad", "/skribl-pad", "#canvas"), ("Flip", "/flip", "#pad")):
        ierrs = []

        def iopen(url):
            # A fresh context each time: a drawing restored from the last
            # visit is a finished take, which the Pad locks against new ink.
            c = b.new_context(viewport={"width": 402, "height": 874}, has_touch=True, is_mobile=True)
            c.grant_permissions(["clipboard-read", "clipboard-write"], origin=BASE)
            p = c.new_page()
            p.on("pageerror", lambda e: ierrs.append(str(e)))
            p.goto(BASE + url, wait_until="load")
            p.wait_for_function("(s) => typeof drawing !== 'undefined' && !!document.querySelector(s)",
                                arg=surface, timeout=15000)
            p.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
            return c, p, c.new_cdp_session(p), p.locator(surface).bounding_box()

        def istroke(r, tid, fy):
            x, y = r["x"] + r["width"] * 0.3, r["y"] + r["height"] * fy
            icdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y, "id": tid}]})
            for k in range(1, 6):
                icdp.send("Input.dispatchTouchEvent", {"type": "touchMove",
                                                       "touchPoints": [{"x": x + k * 18, "y": y, "id": tid}]})
            icdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})

        LINES = r"() => SkriblInputLog.text().split('\n').filter(l => /^ *\d+\.\d{3} /.test(l)).length"
        ictx, ip, icdp, r = iopen(route)
        istroke(r, 1, 0.4)
        off = ip.evaluate("() => ({ log: !!window.SkriblInputLog, asked: performance.getEntriesByType('resource').some(e => /inputlog/.test(e.name)), bar: !!document.getElementById('skriblInputLog') })")
        check(f"{name}: without ?inputlog the log is not there at all: its file is not asked for (nobody else waits for it), and there is no bar",
              not any(off.values()), str(off))
        ictx.close()

        ictx, ip, icdp, r = iopen(route + "?inputlog=1")
        at_start = ip.evaluate("() => SkriblInputLog.text()")      # before anything is pressed (the screen's own line, below)
        istroke(r, 1, 0.3)
        ip.evaluate("() => { pinching = true; }")       # a press the editor will refuse, and why
        istroke(r, 2, 0.45)
        ip.evaluate("() => { pinching = false; }")
        istroke(r, 3, 0.6)
        bar = ip.evaluate("""(s) => { const b = document.getElementById('skriblInputLog');
          if (!b) return null; const q = b.getBoundingClientRect(), d = document.querySelector(s).getBoundingClientRect();
          const at = document.elementFromPoint((q.left + q.right) / 2, (q.top + q.bottom) / 2);
          return { painted: !!(at && b.contains(at)), clear: q.bottom <= d.top || q.top >= d.bottom || q.right <= d.left || q.left >= d.right }; }""",
                          surface)
        check(f"{name}: ...with it, the log's bar is painted, and nowhere on the drawing",
              bool(bar) and bar["painted"] and bar["clear"], str(bar))
        txt = ""
        if bar:                                          # no bar, nothing to copy: the rows below say so
            ip.click("#skriblInputLog button:has-text('Copy log')")
            ip.wait_for_timeout(300)
            txt = ip.evaluate("() => navigator.clipboard.readText()")
        downs = [l for l in txt.split("\n") if " ptr down " in l and " on DRAWING" in l]
        check(f"{name}: ...a press the editor refused is marked NO STROKE, with why (pinching); the presses either side drew",
              len(downs) == 3 and downs[1].endswith("<-- NO STROKE") and " pin1 " in downs[1]
              and "NO STROKE" not in downs[0] + downs[2],
              "\n      ".join(downs) or txt[:300])
        build = ip.evaluate("() => document.querySelector('script[data-build]').getAttribute('data-build')")
        check(f"{name}: ...and Copy log puts it all on the clipboard, headed by the editor and its build",
              txt.startswith(f"Skribl input log · {name} · build {build}\n") and txt.count(" ptr up ") >= 3,
              txt[:160])
        # WHERE THE PHONE HOLDS THE SCREEN TO BE (Dec 23, the owner's iPhone: "Turning the
        # phone sideways then back messes it up ... it just locks up and no buttons
        # work"). An iPhone's Home Screen app can go on taking part of the screen for
        # covered, and then what is drawn and where a finger lands do not agree. No
        # browser here does that, so the fault is stood in: what the phone says is
        # seen is left shorter than the window, then set off in it, with nothing
        # pinched and no field holding the keyboard. The log has to say the screen's
        # own measurements as it starts (BEFORE ANYTHING IS PRESSED: a press says
        # them too where they have changed, so a log read after one cannot tell a
        # log that spoke at its start from one that did not; the first break of
        # this row passed for that) and in its heading, and mark the fault when
        # the phone says so and before the next press.
        seen0 = [ln for ln in txt.split("\n") if "-- screen: window 402x874" in ln]
        ip.evaluate("""() => { const real = window.visualViewport;
          window.__seen = { width: 402, height: 560, offsetLeft: 0, offsetTop: 0, pageLeft: 0, pageTop: 0, scale: 1,
                            addEventListener() {}, removeEventListener() {} };
          Object.defineProperty(window, 'visualViewport', { configurable: true, get: () => window.__seen });
          real.dispatchEvent(new Event('resize')); }""")
        short = ip.evaluate("() => SkriblInputLog.text()")
        ip.evaluate("() => { window.__seen.height = 874; window.__seen.offsetTop = 118; }")
        istroke(r, 4, 0.7)
        setoff = ip.evaluate("() => SkriblInputLog.text()")
        ip.evaluate("() => { window.__seen.offsetTop = 0; window.__seen.height = 560; document.body.insertAdjacentHTML('beforeend',"
                    " '<input id=\"__kb\" style=\"position:fixed;left:0;top:0;opacity:0\">'); document.getElementById('__kb').focus(); }")
        istroke(r, 5, 0.8)
        typing = ip.evaluate("() => SkriblInputLog.text()")
        marked = [ln for ln in typing.split("\n") if "<--" in ln and "field has the keyboard" in ln]
        check(f"{name}: ...and it says where the phone holds the screen to be, as it starts and in its heading (the window, the page, "
              "what is seen of it); left SHORT of the window with no keyboard up, it is marked when the phone says so; SET OFF in "
              "it, before the next press; and short with a field holding the keyboard is a keyboard, and not marked",
              "-- screen: window 402x874" in at_start and len(seen0) == 1
              and "seen 402x874 from 0,0 at scale 1" in seen0[0] and "<--" not in seen0[0]
              and "\nthe screen now: window 402x874" in txt
              and "seen 402x560 from 0,0 at scale 1   <-- SHORT, and no field has the keyboard" in short
              and "seen 402x874 from 0,118 at scale 1   <-- SET OFF, and no field has the keyboard" in setoff
              and setoff.index("<-- SET OFF") < setoff.rindex(" ptr down ")
              and "(short: a field has the keyboard)" in typing and len(marked) == 2,
              "; ".join(seen0[:1] + [ln.strip() for ln in typing.split("\n") if "seen 402x" in ln][-3:])[:520])
        check(f"{name}: no page errors from the input log", not ierrs, "; ".join(ierrs[:2]))
        ictx.close()

    # NOTHING HEAVY WHILE THE PEN IS DOWN (T1, after v326). The owner's iPhone:
    # "If I draw back and fast on iPhone it stops and waits to catch up. Flip is
    # fine. Saving pop?" The save's timer starts at a lift and went off whether
    # or not the next stroke had begun, so the write and its Saved pill landed
    # in the middle of it. Every write of the editor's draft is watched, with
    # whether a stroke was down when it happened; the next stroke starts at once
    # and is drawn back and forth for well past the timer.
    print("\nPOINTER PAD AND FLIP — nothing heavy while the pen is down")
    WATCH = """(key) => { window.__writes = [];
      const set = Storage.prototype.setItem;
      Storage.prototype.setItem = function (k, v) {
        if (k === key) window.__writes.push(!!drawing);
        return set.apply(this, arguments); }; }"""
    for name, route, surface, key, wait in (("Pad", "/skribl-pad", "#canvas", "skribl_autosave_v1", 1200),
                                           ("Flip", "/flip", "#pad", "skribl_flip_autosave_v1", 800)):
        hctx = b.new_context(viewport={"width": 402, "height": 874}, has_touch=True, is_mobile=True)
        hp = hctx.new_page()
        herrs = []
        hp.on("pageerror", lambda e: herrs.append(str(e)))
        hp.goto(BASE + route, wait_until="load")
        hp.evaluate("() => localStorage.clear()")
        hp.reload(wait_until="load")
        hp.wait_for_function("(s) => typeof drawing !== 'undefined' && !!document.querySelector(s)",
                             arg=surface, timeout=15000)
        hp.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        hcdp = hctx.new_cdp_session(hp)
        r = hp.locator(surface).bounding_box()
        hx, hy = r["x"] + r["width"] * 0.2, r["y"] + r["height"] * 0.3

        def ht(kind, pts):
            hcdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [{"x": x, "y": y, "id": i} for i, (x, y) in pts]})
        ht("touchStart", [(1, (hx, hy))])
        for k in range(1, 6):
            ht("touchMove", [(1, (hx + k * 20, hy))])
        ht("touchEnd", [])                                # a lift: the save's timer starts
        hp.evaluate(WATCH, key)
        ht("touchStart", [(2, (hx, hy + 90))])           # and the next stroke at once
        until, k = time.time() + (wait + 1400) / 1000, 0
        while time.time() < until:
            k += 1
            ht("touchMove", [(2, (hx + (k % 12) * 16, hy + 90 + (k % 3) * 4))])
            if k == 20:
                glass = hp.evaluate("() => getComputedStyle(document.getElementById('autosaveStatus')).backdropFilter")
            hp.wait_for_timeout(25)
        during = hp.evaluate("() => window.__writes.slice()")
        ht("touchEnd", [])
        hp.wait_for_timeout(wait + 900)
        writes = hp.evaluate("() => window.__writes.slice()")
        check(f"{name}: a save never lands while a stroke is down, however long the stroke",
              not any(writes), f"{len(during)} draft writes during a {k}-move stroke, {sum(writes)} of them with the pen down")
        check(f"{name}: ...it lands once the finger is up",
              len(writes) > len(during) and writes[-1] is False, f"writes, pen down or not: {writes}")
        check(f"{name}: ...and while the pen is down the saved pill keeps no frosted glass",
              glass in ("none", ""), f"backdrop-filter {glass!r}")
        check(f"{name}: no page errors from a long stroke past the save's timer", not herrs, "; ".join(herrs[:2]))
        if name == "Pad":
            # The take's clock, while a stroke records: written when its words change.
            hp.evaluate("""() => { window.__clock = 0; new MutationObserver((l) => { window.__clock += l.length; })
              .observe(document.getElementById('recTimer'), { childList: true, characterData: true, subtree: true }); }""")
            ht("touchStart", [(3, (hx, hy + 180))])
            t0, k = time.time(), 0
            while time.time() < t0 + 2.2:
                k += 1
                ht("touchMove", [(3, (hx + (k % 12) * 16, hy + 180))])
                hp.wait_for_timeout(25)
            ht("touchEnd", [])
            n = hp.evaluate("() => window.__clock")
            check("Pad: ...and the take's clock is written when its words change, not five times a second",
                  1 <= n <= 4, f"{n} writes of the clock in 2.2s of drawing")
        hctx.close()
    b.close()

passed = sum(1 for ok, _ in results if ok)
bad = [name for ok, name in results if not ok]
print("\n" + "=" * 62)
print(f"{passed}/{len(results)} passed" + ("" if not bad else "\nFAILURES:\n  - " + "\n  - ".join(bad)))
sys.exit(1 if bad else 0)
