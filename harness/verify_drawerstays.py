"""THE DRAWER STAYS OPEN WHILE YOU DRAW (the owner's "All yes", Dec 17, to the
mock: "when you are drawing/painting you need to change colors, or color
settings frequently so it's a pain to have to open the drawer all the time").

  pad     A press on the drawing draws with a drawer open, and the drawer stays
          (it put the drawer away and drew nothing): the draw drawer beside the
          drawing on a desk and under it on a phone, Photo's and Music's too; a
          colour changed between lines leaves it open.
  flip    The same in Flip, whose tap away is gone for the drawers: a line, a
          page's tile, Undo and a colour from the drawer leave it open (each
          put it away); the tools tray, which floats over the dock, still goes
          on a tap away.
  fade    While the pen is down a drawer fades with the header and the dock
          (to a tenth, after the same short delay, so a quick tap never blinks
          it), its tab beside the drawing too, and comes straight back on the
          lift; under Reduce Motion it is there or faint, at once.
  pick    The eyedropper's pick leaves the drawer open, in both editors (it put
          the drawer away), the whole of it on the screen: on a phone the page
          comes back to the drawer, and on past it as far as the colour the
          pick adds to the recent ones makes it taller.

DRAWERSTAYS_ONLY=<part>[,<part>] runs those parts only (calibration).
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assertions import make_check  # noqa: E402

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
results = []
check = make_check(results)
ONLY = {x.strip() for x in os.environ.get("DRAWERSTAYS_ONLY", "").split(",") if x.strip()}


def part(x):
    return not ONLY or x in ONLY


if ONLY:
    print(f"DRAWERSTAYS_ONLY={','.join(sorted(ONLY))}: part of the suite, not its run")

ERRS = []
DESK = dict(viewport={"width": 1440, "height": 900})
PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True)
ED = {
    "Pad": {"path": "/skribl-pad", "cv": "canvas", "ctl": "_padDrawerCtl", "pts": "() => strokes.length", "undo": "#undoBtn"},
    "Flip": {"path": "/flip", "cv": "pad", "ctl": "_flipDrawerCtl", "pts": "() => frame().strokes.length", "undo": "#undo"},
}


def watch(pg, tag):
    pg.on("pageerror", lambda e: ERRS.append(f"{tag} pageerror: {e}"))
    pg.on("console", lambda m: ERRS.append(f"{tag} console: {m.text[:200]}") if m.type == "error" else None)


def boot(b, ed, size=DESK, motion="no-preference"):
    ctx = b.new_context(**size, reduced_motion=motion)
    pg = ctx.new_page()
    watch(pg, ed)
    pg.goto(BASE + ED[ed]["path"])
    pg.wait_for_timeout(1500)
    pg.evaluate("() => { const t = document.querySelector('.skribl-hint'); if (t) t.click(); window.SkriblHints && SkriblHints.hide && SkriblHints.hide(); }")
    return ctx, pg


def open_(pg, ed, name, wait=800):
    pg.evaluate(f"(n) => {ED[ed]['ctl']}.open(n)", name)
    pg.wait_for_timeout(wait)


def current(pg, ed):
    return pg.evaluate(f"() => {ED[ed]['ctl']}.current()")


def line(pg, ed, fy, fx0=0.2, fx1=0.8, n=12, hold=None):
    """A line across the part of the drawing that shows (between the header and the screen's foot), with a real mouse."""
    box = pg.evaluate(f"""() => {{ const c = document.getElementById('{ED[ed]["cv"]}').getBoundingClientRect(), h = document.querySelector('.header').getBoundingClientRect();
      const top = Math.max(c.top, h.bottom + 4), bot = Math.min(c.bottom, innerHeight - 4); return [c.left, top, c.width, bot - top]; }}""")
    x0, y = box[0] + box[2] * fx0, box[1] + box[3] * fy
    pg.mouse.move(x0, y)
    pg.mouse.down()
    for k in range(1, n + 1):
        pg.mouse.move(x0 + (fx1 - fx0) * box[2] * k / n, y + (k % 2) * 3, steps=2)
        pg.wait_for_timeout(16)
    if hold:
        hold()
    pg.mouse.up()
    pg.wait_for_timeout(250)


from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as pw:
    b = pw.chromium.launch()

    # ------------------------------------------------------------------ pad
    if part("pad"):
        print("\nPAD — a press on the drawing draws, the drawer stays")
        for size, nm in ((DESK, "desk, beside the drawing"), (PHONE, "phone, under it")):
            ctx, pg = boot(b, "Pad", size)
            open_(pg, "Pad", "draw")
            n0 = pg.evaluate(ED["Pad"]["pts"])
            line(pg, "Pad", 0.35)
            pg.evaluate("() => { const d = document.querySelectorAll('#colorGroup .color-dot'); if (d[2]) d[2].click(); }")
            pg.wait_for_timeout(150)
            line(pg, "Pad", 0.6)
            got = {"drawer": current(pg, "Pad"), "points": pg.evaluate(ED["Pad"]["pts"]) - n0,
                   "colors": pg.evaluate("() => [...new Set(strokes.filter(q => q.start).map(q => q.color))].length")}
            check(f"Pad ({nm}): with the draw drawer open, a line, a colour picked, a second line: both drawn, in two colours,"
                  " the drawer open throughout", got["drawer"] == "draw" and got["points"] >= 20 and got["colors"] == 2, json.dumps(got))
            for drawer in ("photo", "music"):
                open_(pg, "Pad", drawer)
                n1 = pg.evaluate(ED["Pad"]["pts"])
                line(pg, "Pad", 0.45)
                got = {"drawer": current(pg, "Pad"), "points": pg.evaluate(ED["Pad"]["pts"]) - n1}
                check(f"Pad ({nm}): with {drawer.title()}'s drawer open, a line on the drawing draws and the drawer stays",
                      got["drawer"] == drawer and got["points"] >= 10, json.dumps(got))
            ctx.close()

    # ------------------------------------------------------------------ flip
    if part("flip"):
        print("\nFLIP — no tap away for the drawers")
        for size, nm in ((DESK, "desk"), (PHONE, "phone")):
            ctx, pg = boot(b, "Flip", size)
            open_(pg, "Flip", "draw")
            n0 = pg.evaluate(ED["Flip"]["pts"])
            line(pg, "Flip", 0.35)
            a = {"drawer": current(pg, "Flip"), "points": pg.evaluate(ED["Flip"]["pts"]) - n0}
            check(f"Flip ({nm}): with the draw drawer open, a line on the drawing draws and the drawer stays (the click that ended it put it away)",
                  a["drawer"] == "draw" and a["points"] >= 10, json.dumps(a))
            pg.evaluate("() => { const d = document.querySelectorAll('#colorGroup .color-dot'); if (d[3]) d[3].click(); }")
            pg.wait_for_timeout(250)
            c1 = current(pg, "Flip")
            pg.locator(ED["Flip"]["undo"]).first.click(force=True)
            pg.wait_for_timeout(250)
            c2 = current(pg, "Flip")
            pg.evaluate("() => { addFrame(false); }")
            pg.wait_for_timeout(400)
            pg.locator("#strip > .frame canvas").first.click(force=True)
            pg.wait_for_timeout(400)
            c3 = {"drawer": current(pg, "Flip"), "idx": pg.evaluate("() => idx")}
            check(f"Flip ({nm}): a colour from the drawer, Undo, and a page's tile each leave the drawer open (each put it away)",
                  c1 == "draw" and c2 == "draw" and c3 == {"drawer": "draw", "idx": 0}, json.dumps({"colour": c1, "undo": c2, "tile": c3}))
            if nm == "desk":
                for drawer in ("photo", "music"):
                    open_(pg, "Flip", drawer)
                    n1 = pg.evaluate(ED["Flip"]["pts"])
                    line(pg, "Flip", 0.5)
                    got = {"drawer": current(pg, "Flip"), "points": pg.evaluate(ED["Flip"]["pts"]) - n1}
                    check(f"Flip ({nm}): with {drawer.title()}'s drawer open, a line on the drawing draws and the drawer stays",
                          got["drawer"] == drawer and got["points"] >= 10, json.dumps(got))
                # the tools tray still goes on a tap away
                open_(pg, "Flip", None, wait=400)
                pg.click("#toolMoreBtn")
                pg.wait_for_timeout(400)
                t0 = current(pg, "Flip")
                pg.mouse.click(30, 450)
                pg.wait_for_timeout(400)
                t1 = current(pg, "Flip")
                check("Flip: the tools tray, which floats over the dock, still goes on a tap away", t0 == "tools" and t1 is None,
                      json.dumps({"open": t0, "after": t1}))
            ctx.close()

    # ------------------------------------------------------------------ fade
    if part("fade"):
        print("\nFADE — with the header and the dock while the pen is down")
        OP = "() => ({ drawer: +getComputedStyle(document.getElementById('drawPanel')).opacity, tab: (t => t ? +getComputedStyle(t).opacity : null)(document.querySelector('html.side-tabs-on #sideTabs, .drawer-tab:not([hidden])')) })"      # (the tabs down the side, where they stand)
        for ed in ("Pad", "Flip"):
            ctx, pg = boot(b, ed, DESK)
            open_(pg, ed, "draw")
            seen = {}
            line(pg, ed, 0.4, n=6, hold=lambda: (pg.wait_for_timeout(600), seen.update(down=pg.evaluate(OP))))
            pg.wait_for_timeout(400)
            seen["lifted"] = pg.evaluate(OP)
            # a quick tap: the delay keeps it whole
            box = pg.evaluate(f"() => {{ const c = document.getElementById('{ED[ed]['cv']}').getBoundingClientRect(); return [c.left + c.width * 0.5, c.top + c.height * 0.5]; }}")
            pg.mouse.move(*box)
            pg.mouse.down()
            pg.wait_for_timeout(60)
            seen["tap"] = pg.evaluate(OP)
            pg.mouse.up()
            pg.wait_for_timeout(400)
            check(f"{ed}: while the pen is down the drawer and its tab fade to a tenth, as the header and the dock do (its tab is one of those down the side here), and are whole again"
                  " once it lifts", seen["down"]["drawer"] <= 0.15 and seen["down"]["tab"] is not None and seen["down"]["tab"] <= 0.15
                  and seen["lifted"]["drawer"] == 1 and seen["lifted"]["tab"] == 1, json.dumps(seen))
            check(f"{ed}: a quick tap (60ms) does not blink it: the same short delay as the header's", seen["tap"]["drawer"] >= 0.9, json.dumps(seen["tap"]))
            ctx.close()
        ctx, pg = boot(b, "Pad", PHONE, motion="reduce")
        open_(pg, "Pad", "draw")
        seen = {}
        line(pg, "Pad", 0.5, n=6, hold=lambda: (pg.wait_for_timeout(300), seen.update(down=pg.evaluate(OP)["drawer"])))
        pg.wait_for_timeout(60)
        seen["lifted"] = pg.evaluate(OP)["drawer"]
        check("under Reduce Motion (a phone): faint while the pen is down, whole the moment it lifts, with nothing between",
              seen["down"] <= 0.15 and seen["lifted"] == 1, json.dumps(seen))
        ctx.close()

    # ------------------------------------------------------------------ pick
    if part("pick"):
        print("\nPICK — the eyedropper leaves the drawer open")
        for ed in ("Pad", "Flip"):
            for size, nm in ((DESK, "desk"), (PHONE, "phone")):
                ctx, pg = boot(b, ed, size)
                open_(pg, ed, "draw")
                line(pg, ed, 0.5)
                scroll0 = pg.evaluate("() => scrollY")
                pg.click("#eyedropperBtn")
                pg.wait_for_timeout(500)
                box = pg.evaluate(f"""() => {{ const c = document.getElementById('{ED[ed]['cv']}').getBoundingClientRect(), h = document.querySelector('.header').getBoundingClientRect();
                  return [c.left + c.width * 0.5, Math.max(c.top, h.bottom + 4) + 40]; }}""")
                pg.mouse.click(*box)
                pg.wait_for_timeout(900)
                got = {"drawer": current(pg, ed), "shown": pg.evaluate("() => { const p = document.getElementById('drawPanel'); return !p.hidden && !p.classList.contains('eyedropper-veiled') && p.getBoundingClientRect().height > 0; }"),
                       "picking": pg.evaluate("() => !!document.querySelector('.eyedropper-armed, body.picking-color') || (typeof pickingColor !== 'undefined' && pickingColor) || (typeof picking !== 'undefined' && picking)"),
                       "scroll": [scroll0, pg.evaluate("() => scrollY")],
                       "panel": pg.evaluate("() => { const r = document.getElementById('drawPanel').getBoundingClientRect(); return [Math.round(r.top), Math.round(r.bottom), innerHeight]; }")}
                # The pick's colour joins the recent ones and the drawer grows: the page goes on to show it whole (drawerdetent.js veil).
                check(f"{ed} ({nm}): the eyedropper's pick leaves the drawer open and shown, the whole of it on the screen, its end"
                      " too (it put the drawer away)",
                      got["drawer"] == "draw" and got["shown"] and not got["picking"] and got["panel"][1] <= got["panel"][2],
                      json.dumps(got))
                ctx.close()

    check("no page errors and no console errors, in every page the suite opened", not ERRS, f"{len(ERRS)}: {ERRS[:4]}")
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed" + (f"  FAILURES: {', '.join(r[1] for r in bad)}" if bad else ""))
sys.exit(1 if bad else 0)
