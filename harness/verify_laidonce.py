"""AN EDITOR IS LAID OUT A FEW TIMES AS IT OPENS, AND NOT SIXTY (FUTURE.md 18b; Jan 1).

Each time a script reads a size just after something was written, the browser lays the page out there and then. Three things had it done as
an editor opened, every day, for nothing anybody could see, and this holds each of them by what it does and not by a clock:

   1. NOTHING IS ASKED OF WHAT IS SHUT: Chrome's own timeline names whoever had the page laid out, and none of the four is there (the music timeline's height, where the header
      ends for a song nobody has added, a drop that is not there, today's date for a name nobody is asked).
   2. NOTHING IS SAID ON THE WHOLE PAGE that one piece of it reads: a number on <html> has every style there is worked out again. As it opens and as it scrolls, its own style is left alone;
      and the header's strip, and the trays of a bar that scrolls sideways, still stand where they should.
   3. A LABEL IN A SHUT DRAWER WAITS, and is done once the page is idle; and a drawer opened before then has its own done before it is painted.
   4. THE PILLS ARE PUT TOGETHER, and one in a drawer that was shut is in its place, whole, in the first frame it is seen; one that is chosen while its tray fades goes on as it was.
   5. THE NAME A DRAWING WOULD HAVE is written as its drawer opens, and says that minute.
   6. no page error.
   7. FLIP MAKES ITSELF ONCE (Jan 2): it begins in the shape its paper is laid out in already, a new one's or the one's that is coming back, so each canvas the size of the page is
      made once, and the strip of pages once; an empty page lays nothing on itself; the grid is drawn when it is turned on, where the page is then, and never before.

How long an open takes is harness/tools/startcost.py's to say, and who asks, harness/tools/relaid.py's. The shared server; LAIDONCE_ONLY=<n>[,<m>] runs those parts.
"""
import json
import os
import re

from assertions import make_check
import browsing  # noqa: F401 -- the harness's own way to a browser
import waits
from playwright.sync_api import sync_playwright

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
ONLY = set(filter(None, os.environ.get("LAIDONCE_ONLY", "").split(",")))
PHONE = dict(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True)
EDITORS = (("the Pad", "/skribl-pad", "pad"), ("Flip", "/flip", "flip"))
results, errs = [], []
check = make_check(results, with_detail=True)


def page(b, path, init=None, **kw):
    c = b.new_context(**{**PHONE, **kw})
    pg = c.new_page()
    pg.on("pageerror", lambda e: errs.append(f"{path}: {e}"[:200]))
    if init:
        pg.add_init_script(init)
    if path:
        pg.goto(BASE + path)
        pg.wait_for_function(waits.EDITOR_UP)
    return pg


def part(n):
    def run(f):
        if ONLY and str(n) not in ONLY:
            return
        print(f"\n{n}")
        try:
            f()
        except Exception as e:  # noqa: BLE001 -- said as a row
            check(f"part {n} came to its end", False, f"{type(e).__name__}: {str(e).splitlines()[0][:300]}")
    return run


def askers(b, path, boot):
    """Every function that had the page laid out while it opened: {"name@file": how often}."""
    pg = page(b, None)
    cdp, ev, done = pg.context.new_cdp_session(pg), [], []
    cdp.on("Tracing.dataCollected", lambda e: ev.extend(e["value"]))
    cdp.on("Tracing.tracingComplete", lambda e: done.append(1))
    cdp.send("Tracing.start", {"transferMode": "ReportEvents", "categories": "devtools.timeline,disabled-by-default-devtools.timeline,disabled-by-default-devtools.timeline.stack"})
    pg.goto(BASE + path)
    pg.wait_for_function(f"() => window.__skriblBoot && window.__skriblBoot.{boot}")
    pg.wait_for_timeout(700)
    cdp.send("Tracing.end")
    for _ in range(200):
        if done:
            break
        pg.wait_for_timeout(50)
    pg.context.close()
    out = {}
    for e in ev:
        if e.get("ph") == "X" and e["name"] in ("UpdateLayoutTree", "Layout"):
            a = e.get("args", {})
            for f in ((a.get("beginData") or {}).get("stackTrace") or (a.get("data") or {}).get("stackTrace") or [])[:1]:
                k = f"{f.get('functionName') or '-'}@{(f.get('url') or '').split('/')[-1].split('?')[0]}"
                out[k] = out.get(k, 0) + 1
    return out


# What is written on <html> itself, from before the page's first script: each style it is given, and how long it had been up.
ROOT = """(() => { window.ROOT = []; const go = () => { const r = document.documentElement; if (!r) return setTimeout(go, 0);
  new MutationObserver((l) => l.forEach((m) => { if (m.attributeName === 'style') ROOT.push(r.getAttribute('style')); })).observe(r, { attributes: true }); }; go(); })();"""
# A page that is never idle: what waits for that waits for good.
BUSY = "window.requestIdleCallback = () => 1;"
BARE = """(q) => [...document.querySelectorAll(q + ' button')].filter((b) => b.getClientRects().length && [...b.childNodes].some((n) => n.nodeType === 3 && /\\S/.test(n.nodeValue)) && b.childNodes.length === 1).map((b) => b.textContent.trim())"""

with sync_playwright() as pw:
    b = pw.chromium.launch()

    @part(1)
    def _():
        for name, path, boot in EDITORS:
            a = askers(b, path, boot)
            shut = ["base@musictimeline.js", "stuckBottom@drawerdetent.js", "fold@wetsign.js", "computeDefault@nametab.js", "draw@gridoverlay.js", "wrapSize@canvaszoom.js"]
            check(f"{name}: opened, nothing has the page laid out for what is shut: not the music's timeline, nor where the header ends for a song nobody added, nor a drop that is not there, nor a grid that is off, nor a zoom there is none of",
                  sum(a.values()) > 10 and not [k for k in shut if k in a], json.dumps([sum(a.values()), {k: a[k] for k in shut if k in a}]))

    @part(2)
    def _():
        for name, path, boot in EDITORS:
            pg = page(b, path, ROOT)
            pg.wait_for_timeout(900)
            opened = [s for s in pg.evaluate("ROOT") if re.search(r"--(header-foot|tb-top)", s or "")]
            pg.evaluate("() => { ROOT.length = 0; const e = document.createElement('div'); e.style.height = '900px'; document.body.appendChild(e); }")
            for y in (40, 160, 320, 90, 0):
                pg.evaluate("(y) => scrollTo(0, y)", y)
                pg.wait_for_timeout(60)
            at = pg.evaluate("() => { scrollTo(0, 200); return new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(() => { const h = document.querySelector('.header'), s = getComputedStyle(h, '::before'); ok([Math.round(h.getBoundingClientRect().bottom), Math.round(parseFloat(s.height) + parseFloat(s.top))]); }))); }")
            check(f"{name}: nothing is written on the whole page's own style as it opens, nor as it scrolls", opened == [] and pg.evaluate("ROOT") == [], json.dumps([opened, pg.evaluate("ROOT")]))
            check(f"{name}: ...and the strip over the header ends at its foot", abs(at[0] - at[1]) <= 1 and at[0] > 30, json.dumps(at))
            pg.context.close()
            pg = page(b, path, viewport={"width": 320, "height": 640})
            pg.wait_for_timeout(700)
            pg.locator("#shapeToolBtn:visible, #toolMoreBtn:visible").first.tap()
            pg.wait_for_timeout(600)
            r = pg.evaluate("() => { const bar = document.getElementById('toolBar') || document.querySelector('.flip-tools'), t = bar.querySelector('.shape-pop:not([hidden]), .tool-tray:not([hidden])'); return t ? [bar.classList.contains('tb-scroll'), t.hidden, getComputedStyle(t).position, Math.round(bar.getBoundingClientRect().top - t.getBoundingClientRect().bottom)] : [false, 0, 0, 0]; }")
            check(f"{name}: ...and on the smallest phone, where the bar scrolls sideways, a tray opened from it stands 8px over it", r[:3] == [True, False, "fixed"] and abs(r[3] - 8) <= 1, json.dumps(r))
            pg.context.close()

    @part(3)
    def _():
        for name, path, boot in EDITORS:
            pg = page(b, path)
            pg.wait_for_timeout(200)
            until = "() => ![...document.querySelectorAll('[hidden] button')].some((b) => b.childNodes.length === 1 && b.firstChild.nodeType === 3 && /\\S/.test(b.textContent) && !/column/.test(getComputedStyle(b).flexDirection) && getComputedStyle(b).textBoxTrim !== 'trim-both')"
            idle = True
            try:
                pg.wait_for_function(until, timeout=9000)
            except Exception:  # noqa: BLE001 -- said by the row
                idle = False
            check(f"{name}: every word in a shut drawer's buttons is in its own span once the page has been idle", idle, json.dumps(pg.evaluate("() => [...document.querySelectorAll('[hidden] button')].filter((b) => b.childNodes.length === 1 && b.firstChild.nodeType === 3).length")))
            pg.context.close()
            pg = page(b, path, BUSY)
            pg.wait_for_timeout(500)
            menu = "#menuBtn" if boot == "pad" else "#moreBtn"
            waiting = pg.evaluate("() => [...document.querySelectorAll('[hidden] button')].filter((b) => b.childNodes.length === 1 && b.firstChild.nodeType === 3 && /\\S/.test(b.textContent)).length")
            pg.evaluate("() => { window.BARE = " + BARE + "; }")      # (handed over: the site's own policy lets no page eval)
            sheet = pg.evaluate("""(m) => new Promise((ok) => { document.querySelector(m).click(); requestAnimationFrame(() => { const s = [...document.querySelectorAll('.flip-menu, .menu-sheet, [role="dialog"], [role="menu"]')].find((e) => e.getClientRects().length && e.querySelector('button')); ok([s && (s.id || s.className), s && s.id ? BARE('#' + s.id) : null]); }); })""", menu)
            check(f"{name}: ...and where it never is, a menu opened has its own done in the first frame it is seen", waiting > 5 and sheet[0] and sheet[1] == [], json.dumps([waiting, sheet]))
            pg.context.close()

    # Every pill there is to be seen, held against the option it lies under; and how far it still has to go.
    PILLS = """() => [...document.querySelectorAll('.seg, .smooth-seg, .gif-seg, .photo-fit-group, .media-tabs, #toolGroup')].filter((g) => g.getClientRects().length).map((g) => { const on = g.querySelector(':scope > .on, :scope > .active, :scope > [aria-selected="true"]'), p = g.querySelector(':scope > .seg-slider, :scope > .photo-fit-slider, :scope > .tool-slider');
      if (!on || !p || !on.getClientRects().length) return null; const a = on.getBoundingClientRect(), q = p.getBoundingClientRect(); return [g.id || g.className.slice(0, 24), g.hasAttribute('data-pill'), +(a.left - q.left).toFixed(1), +(a.width - q.width).toFixed(1), p.getAnimations().length]; }).filter(Boolean)"""

    @part(4)
    def _():
        for name, path, boot in EDITORS:
            pg = page(b, path)
            pg.wait_for_timeout(300)
            pg.evaluate("() => { window.PILLS = " + PILLS + "; }")
            seen = pg.evaluate("() => PILLS()")
            bad = [x for x in seen if not (x[1] and abs(x[2]) <= .6 and abs(x[3]) <= .6)]
            check(f"{name}: every pill to be seen lies under what is chosen, as the editor opens", seen and bad == [], json.dumps(bad or seen))
            free = pg.evaluate("""() => new Promise((ok) => { const g = document.getElementById('mirrorSeg'), b = [...g.querySelectorAll(':scope > button')], on = b.find((x) => x.classList.contains('on')), f = (n) => new Promise((r) => { const s = () => n-- > 0 ? requestAnimationFrame(s) : r(); s(); });
              on.classList.remove('on', 'active'); f(4).then(() => { const none = !g.hasAttribute('data-pill'); b[b.length - 1].classList.add('on'); const at = []; f(1).then(() => { at.push(PILLS().find((x) => x[0] === 'mirrorSeg')); return f(3); }).then(() => { at.push(PILLS().find((x) => x[0] === 'mirrorSeg')); b[b.length - 1].classList.remove('on'); on.classList.add('on', 'active'); ok([none, at]); }); }); })""")
            check(f"{name}: ...and on one that had nothing chosen, a pill is under what is chosen at once, and does not slide to it from the side", free[0] and all(x and x[1] and abs(x[2]) <= .6 and x[4] == 0 for x in free[1]), json.dumps(free))
            pg.wait_for_timeout(500)      # (back where it was, by its own glide)
            was = len(seen)
            at = pg.evaluate("""() => new Promise((ok) => { document.querySelector('#penToolBtn').click(); let n = 0; const at = []; (function f() { at.push(PILLS().filter((x) => x[1])); if (++n < 40) requestAnimationFrame(f); else ok(at); })(); })""")
            first = next((i for i, a in enumerate(at) if len(a) > was), -1)
            off = [x for a in at[max(first, 0):] for x in a if abs(x[2]) > .6 or abs(x[3]) > .6]
            check(f"{name}: ...and in a drawer that was shut, from the first frame each is placed: none slides in from the side", first >= 0 and off == [] and len(at[-1]) > was, json.dumps([was, first, len(at[-1]), off[:4]]))
            pg.context.close()

    @part(5)
    def _():
        for name, path, boot in EDITORS:
            pg = page(b, path)
            pg.wait_for_timeout(300)
            before = pg.evaluate("() => document.getElementById('skriblName').placeholder")
            pg.evaluate("() => { const D = Date, t = new D(2027, 5, 9, 21, 7).getTime(); window.Date = class extends D { constructor(...a) { super(...(a.length ? a : [t])); } static now() { return t; } }; SkriblName.open({}); }")
            pg.wait_for_function("() => document.getElementById('nameShell').classList.contains('open')")
            after = pg.evaluate("() => [document.getElementById('skriblName').placeholder, SkriblName.get()]")
            check(f"{name}: the name it would have is written as its drawer opens, and says that minute", before == "Untitled" and after[0] == after[1] and "9:07" in after[0] and "Jun 9" in after[0], json.dumps([before, after]))
            pg.context.close()

    # Every size a canvas is given, by which canvas; every time the strip of pages is begun; and every canvas laid on another, from before the page's first script.
    MADE = """(() => { window.MADE = []; window.LAID = []; window.STRIP = 0; const ids = new WeakMap(); let n = 0; const id = (c) => { if (!ids.has(c)) ids.set(c, c.id || 'made-' + ++n); return ids.get(c); };
      const d = Object.getOwnPropertyDescriptor(HTMLCanvasElement.prototype, 'width'); Object.defineProperty(HTMLCanvasElement.prototype, 'width', { ...d, set(v) { MADE.push([id(this), Math.round(v)]); d.set.call(this, v); } });
      const P = CanvasRenderingContext2D.prototype, was = P.drawImage; P.drawImage = function (i) { if (i instanceof HTMLCanvasElement) LAID.push([id(i), i.width, i.height]); return was.apply(this, arguments); };
      new MutationObserver((l) => l.forEach((m) => { if (m.target.id === 'strip' && m.removedNodes.length) STRIP++; })).observe(document, { subtree: true, childList: true }); })();"""
    SIZES = "() => { const p = document.getElementById('pad'); return [p.width, p.height, +(p.width / p.height).toFixed(4), +(p.offsetWidth / p.offsetHeight).toFixed(3)]; }"

    @part(7)
    def _():
        # (the page's own canvases are those as wide as the pad is in the end, or was at any time: the first of every shape is 816 wide, and twice that on a phone)
        def opened(pg):
            pg.wait_for_timeout(900)
            size, made, laid, strip = pg.evaluate(SIZES), pg.evaluate("MADE"), pg.evaluate("LAID"), pg.evaluate("STRIP")
            big = [m for m in made if m[1] >= min(size[0], 1224)]
            return size, {k: [v for i, v in big if i == k] for k, _v in big}, [x for x in laid if x[1] >= min(size[0], 1224)], strip
        pg = page(b, "/flip", MADE)
        size, big, laid, strip = opened(pg)
        pg.wait_for_function("() => window.SkriblCanvasSizes && document.getElementById('pad').getContext")
        once = [v for v in big.values()]
        check("a new Flip on a phone: every canvas the size of its page is made once, in the shape its paper was laid out in, and the strip once; and nothing is laid on an empty page",
              len(once) >= 5 and all(v == [size[0]] for v in once) and abs(size[2] - size[3]) < .01 and abs(size[2] - 4 / 3) > .1 and strip == 1 and laid == [], json.dumps([size, big, strip, laid[:3]]))
        # ...one drawn on, in another shape, and come back to
        pg.evaluate("() => [...canvasSeg.querySelectorAll('button')].find((x) => x.dataset.size === 'tall').click()")
        pg.wait_for_timeout(400)
        box = pg.locator("#pad").bounding_box()
        pg.mouse.move(box["x"] + 60, box["y"] + 60)
        pg.mouse.down()
        pg.mouse.move(box["x"] + 200, box["y"] + 160, steps=8)
        pg.mouse.up()
        pg.wait_for_function("() => !_flipDirty", timeout=20000)
        pg.reload()
        pg.wait_for_function(waits.EDITOR_UP)
        size, big, laid, strip = opened(pg)
        check("...and one that comes back in another shape, drawn on: its canvases once, in that shape, its strip once, and its page is there",
              abs(size[2] - .5625) < .002 and len(big) >= 5 and all(v == [size[0]] for v in big.values()) and strip == 1 and pg.evaluate("() => frames[0].strokes.length > 4"), json.dumps([size, big, strip]))
        # THE GRID: nothing of it until it is turned on, and then it is over the page as the page is then
        grid = """() => { const g = document.getElementById('flipGrid'), p = document.getElementById('pad'), a = g.getBoundingClientRect(), q = p.getBoundingClientRect(); return [MADE.filter((m) => m[0] === 'flipGrid').length, g.getClientRects().length,
          Math.round(a.width - q.width), Math.round(a.left - q.left), g.width ? [...g.getContext('2d').getImageData(0, 0, g.width, g.height).data].some((v, i) => i % 4 === 3 && v) : false]; }"""
        off = pg.evaluate(grid)
        pg.set_viewport_size({"width": 430, "height": 700})
        pg.wait_for_timeout(500)
        still_off = pg.evaluate(grid)
        pg.evaluate("() => gridBtn.click()")
        on = pg.evaluate(grid)
        pg.set_viewport_size({"width": 402, "height": 812})
        pg.wait_for_timeout(500)
        moved = pg.evaluate(grid)
        check("the grid is made when it is turned on, over the page as it is then, goes on with it as the window changes, and is not made before", off[0] == 0 and still_off[0] == 0 and still_off[1] == 0 and on[0] == 1 and on[1] == 1 and abs(on[2]) <= 4 and abs(on[3]) <= 4
              and on[4] and moved[0] == 2 and abs(moved[2]) <= 4 and abs(moved[3]) <= 4 and moved[4], json.dumps([off, still_off, on, moved]))
        pg.context.close()

    if not ONLY or "6" in ONLY:
        print("\n6")
        check("no page error", not errs, "; ".join(errs)[:600])
    b.close()

fails = [r for r in results if not r[0]]
print("\n" + "=" * 62)
print(f"{len(results) - len(fails)}/{len(results)} passed" + ("  FAILURES: " + ", ".join(r[1] for r in fails) if fails else ""))
raise SystemExit(1 if fails else 0)
