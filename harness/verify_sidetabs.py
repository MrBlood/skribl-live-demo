#!/usr/bin/env python3
"""Tabs down a computer's side: a press each for the drawers (lib/sidetabs.js, sidetabs.css, _skribl_side_tabs.html; lib/chromefit.js tabs and lib/drawers.js
flank for where they and the drawers go). The owner's own idea, Dec 28: "on desktop is there should be tabs on the side to open the drawers so you can click pen
or media or text, etc with ease", then their yes to the mock and "How much would it take to have a right border?" (DECISIONS.md, "Tabs down the side").

The Pad and Flip, each part on both:

   1. WHERE THERE IS ROOM: a computer's windows have them, 10px in from the window's side and level with the drawing, which is clear of them; the row under the
      drawing has no Photo and music then. A phone, a phone on its side, a narrow or a short window, and a drawing as wide as its window have none, and there
      everything is where it was. Not on the letter sheet, nor where there is no canvas.
   2. A PRESS EACH: Pen, Text, Photo, Music open their drawer beside the drawing, flush with the tabs and level with them, and the open one's own puts it away.
      The tabs never move. By the keyboard too: after the row under the drawing and before the drawer, the focus kept.
   3. ONE PIECE WITH THE DRAWER, read off the screen, light and dark, a short drawer and a tall one: one paper with no line where they meet, one line all the way
      round both, the right side too; and it follows a drawer that grows.
   4. ONE SET OF COLORS: the open one's tile is the row's own as painted, the words the row's ink; each read well.
   5. THEY NEVER MOVE: not as Tune opens over the drawing, nor with a drawer out beside it, which stands clear of Tune; nor for another shape of paper.
   6. A MOUSE THROWN AT THE EDGE: the strip between them and the window's side is the tab's beside it.
   7. WHAT IS IN THE HAND: Pen's puts the pen there, from Text or the eraser, and leaves a shape's tool or Fill, whose ink is the pen's; Text's begins Text as its
      own picker does.
   8. THE DOTS: a photo or a song that is there, and one that wants picking again, say so on their tab as on the drawer's own.
   9. THE WORDS' SIDE has its own three, Style, Size and Ink, with the row's icons; the row under the words keeps Line up, Undo and Redo.
  10. THEY RECEDE while the pen is down, go with the row while a replay plays, and rest with the drawer that is out.
  11. A WINDOW MADE NARROWER with a drawer open loses them and keeps the drawer; made wide again they are back.
  12. FROM THE FIRST FRAME: there before anything paints and never moved after; a press before their script has come is kept.
  13. THE HELP: a tab's card and its name tag stand at its left, over no other tab; an answer's Show me lights the tab, and goes on once it is pressed.
  14. ON WHOLE DOTS at a Windows screen's scales (125, 150, 175%), in a browser that is itself at each (one told to imitate it paints a drawer soft by itself):
      no dot between the drawer and the tabs is any color but their paper, and their lines are one line, as crisp.
"""
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assertions import make_check  # noqa: E402
import browsing  # noqa: E402
import waits  # noqa: E402

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
ONLY = {int(x) for x in os.environ.get("SIDETABS_PART", "").split(",") if x}
results = []
check = make_check(results, detail_on_pass=False)

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("SKIP: playwright is not installed")
    sys.exit(0)

ED = {"Pad": {"path": "/skribl-pad", "ctl": "_padDrawerCtl", "cv": "canvas", "menu": "#menuBtn", "play": "#playBtn", "plays": "replaying", "tool": "() => tool"},
      "Flip": {"path": "/flip", "ctl": "_flipDrawerCtl", "cv": "pad", "menu": "#moreBtn", "play": "#play", "plays": "playing", "tool": "() => flipTool"}}
FOUR = ("draw", "text", "photo", "music")
DESK = {"viewport": {"width": 1440, "height": 789}}
QUIET = "try { localStorage.setItem('skribl.hello.v1', '1'); } catch (e) {}"

# Everything a row asks of the page, as it is now.
NOW = """() => { const r = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return b.width ? [b.left, b.top, b.right, b.bottom].map((v) => +v.toFixed(2)) : null; };
  const q = (s) => document.querySelector(s), tabs = q('#sideTabs'), out = q('.drawer-side'), row = q('#toolBar, .flip-tools'), end = document.createElement('i');
  end.style.cssText = 'position:fixed;top:0;right:0;width:0;height:0'; document.body.appendChild(end); const R = end.getBoundingClientRect().left; end.remove();
  const mine = tabs ? [...tabs.querySelectorAll('.sd-tab')].filter((t) => getComputedStyle(t).visibility !== 'hidden' && t.getClientRects().length) : [];
  return { on: document.documentElement.classList.contains('side-tabs-on'), tabs: r(tabs), words: mine.map((t) => t.textContent.trim()), open: mine.filter((t) => t.getAttribute('aria-expanded') === 'true').map((t) => t.dataset.drawer),
    at: mine.map((t) => r(t)), tile: tabs && tabs.classList.contains('has-open') ? r(tabs.querySelector('.sd-tile')) : null, drawer: r(out), beside: !!(skriblDrawers.beside && skriblDrawers.beside()),
    paper: r(q('.canvas-wrap, .flip-wrap')), header: r(q('.header')), row: r(row), media: !!q('#mediaOpenBtn') && q('#mediaOpenBtn').getClientRects().length > 0, strip: !!q('#mediaTabs') && q('#mediaTabs').getClientRects().length > 0,
    own: !!q('.drawer-tab:not([hidden])') && q('.drawer-tab').getClientRects().length > 0, tune: q('.tune-shell.open') ? r(q('.tune-shell')) : null, R, W: innerWidth, y: scrollY, focus: document.activeElement ? document.activeElement.dataset.drawer || document.activeElement.id : null }; }"""


def boot(b, ed, kw=None, query="", shape=None, before=None, wait=700):
    c = b.new_context(**{**({} if "no_viewport" in (kw or {}) else {"device_scale_factor": 1}), **(kw or DESK)})
    c.set_default_timeout(12000)
    c.set_default_navigation_timeout(60000)      # (a server just started reads its files through at the first asking)
    c.add_init_script(QUIET)
    if shape:
        c.add_init_script("try { localStorage.setItem('skribl.shape.v1.%s', JSON.stringify(%s)); } catch (e) {}" % (ed.lower(), json.dumps(shape)))
    q = c.new_page()
    q.errs = []
    q.on("pageerror", lambda e: q.errs.append(str(e)[:200]))
    if before:
        before(q)
    browsing.goto(q, BASE, ED[ed]["path"] + query)
    q.evaluate("() => { window.SkriblHints && SkriblHints.hide && SkriblHints.hide(); }")
    waits.settle(q, wait)
    return c, q


def now(q):
    return q.evaluate(NOW)


def tab(name):
    return f'#sideTabs .sd-tab[data-drawer="{name}"]'


# The drawing's slide, the drawer's coming or going and the tile's are over: asked of them, since a first press in a cold browser begins late.
STILL = """() => !document.getAnimations().some((a) => { const e = a.effect, t = e && e.target; return a.playState !== 'finished' && a.playState !== 'idle' && t && t.closest && e.getTiming().iterations !== Infinity
  && !!t.closest('.drawer-side, .drawer-leaving, .side-tabs, .canvas-area, .flip-stage, #toolBar, .flip-tools, .strip-wrap, .tune-shell'); })"""


def press(q, name, ms=600):
    q.click(tab(name))
    waits.settle(q, ms)
    q.evaluate("() => new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(ok)))")
    waits.until(q, STILL, "the glide to end", 5000)


def current(q, ed):
    return q.evaluate(f"() => {ED[ed]['ctl']}.current()")


def line(q, ed, at=0.3, hold=None):
    x0, y0, x1, y1 = q.evaluate("(cv) => { const r = document.getElementById(cv).getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }", ED[ed]["cv"])
    w, h = x1 - x0, y1 - y0
    q.mouse.move(x0 + w * .3, y0 + h * at)
    q.mouse.down()
    for k in range(1, 9):
        q.mouse.move(x0 + w * (.3 + .03 * k), y0 + h * (at + .01 * k))
    if hold:
        hold()
    q.mouse.up()
    q.wait_for_timeout(120)


def pick(q, ed, name):
    """A tool taken up: from the row, or, in Flip, from its tray, where one not used lately is."""
    if ed == "Flip":
        q.click("#toolMoreBtn")
        q.click(f'.tool-tray-btn[data-tool="{name}"]')
    else:
        q.click(f"#{name}ToolBtn")
    waits.settle(q, 300)


def shot(q):
    from PIL import Image
    return Image.open(io.BytesIO(q.screenshot())).convert("RGB")


def far(a, b):
    return max(abs(x - y) for x, y in zip(a, b))


def near(a, b, by=.75):
    return a is not None and b is not None and all(abs(x - y) <= by for x, y in zip(a, b))


def lum(c):
    v = [x / 255 for x in c]
    v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contrast(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)


def part(n):
    return not ONLY or n in ONLY


def png(w=80, h=60):
    from PIL import Image
    f = io.BytesIO()
    Image.new("RGB", (w, h), (120, 170, 220)).save(f, "PNG")
    return {"name": "sky.png", "mimeType": "image/png", "buffer": f.getvalue()}


def wav(secs=4):
    import math
    import struct
    import wave
    f = io.BytesIO()
    w = wave.open(f, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
    w.writeframes(b"".join(struct.pack("<h", int(9000 * math.sin(2 * math.pi * 330 * i / 8000))) for i in range(8000 * secs)))
    w.close()
    return {"name": "song.wav", "mimeType": "audio/wav", "buffer": f.getvalue()}


PHOTO_IN = "#photoInput, #imageInput"
HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skribl", "static", "help", "demos")
DEMO = {ed: json.load(open(os.path.join(HERE, f), encoding="utf-8")) for ed, f in (("Pad", "cat.json"), ("Flip", "flip-blooby-card.json"))}

with sync_playwright() as p:
    b = waits.instrument(getattr(p, os.environ.get("SIDETABS_ENGINE", "chromium")).launch())      # (webkit: a side branch asks the iPad's and the Mac's engine)

    if part(1):
        print("\nWHERE THERE IS ROOM")
        for ed in ED:
            wrong = {}
            for w, h, touch in ((1440, 789, 0), (1920, 945, 0), (1536, 740, 0), (1366, 650, 0), (1280, 593, 0), (1280, 720, 0), (1180, 820, 1)):
                c, q = boot(b, ed, {"viewport": {"width": w, "height": h}, "has_touch": bool(touch)}, wait=300)
                m = now(q)
                t = m["tabs"]
                ok = (m["on"] and t and m["words"] == ["Pen", "Text", "Photo", "Music"] and abs(t[2] - t[0] - 64) <= .5 and abs(t[3] - t[1] - 234) <= .5 and 9.5 <= w - t[2] <= 11.5 and m["R"] - t[2] >= .9
                      and abs(t[1] - m["paper"][1]) <= 1 and t[1] >= m["header"][3] - 1 and m["paper"][2] + 16 <= t[0] + .5 and not m["media"] and not m["own"] and not q.errs
                      and q.evaluate("() => window.SkriblChromeFit.SIDE.tabs") == round(t[2] - t[0]))      # (the width the script asks for room with is the one the sheet draws)
                if not ok:
                    wrong[f"{w}x{h}"] = [m, q.errs]
                c.close()
            check(f"{ed}: seven windows of a computer and a tablet on its side have the four, 64 wide, 10px from the window's own side (and never flush with the strip the page keeps for a scrollbar), level with the"
                  " drawing's top, the drawing 16px clear of them or more; and no Photo and music in the row", not wrong, json.dumps(wrong)[:900])
            wrong = {}
            WIDE = {"w": 944, "h": 531, "ink": False}
            for nm, kw, shape in (("a phone", {"viewport": {"width": 402, "height": 812}, "is_mobile": True, "has_touch": True}, None),
                                  ("a phone on its side", {"viewport": {"width": 874, "height": 402}, "is_mobile": True, "has_touch": True}, None),
                                  ("a bigger phone on its side", {"viewport": {"width": 956, "height": 440}, "is_mobile": True, "has_touch": True}, None),
                                  ("a narrow window", {"viewport": {"width": 800, "height": 900}}, None),
                                  ("a small one, with room enough for them", {"viewport": {"width": 880, "height": 560}}, None),
                                  ("a short one", {"viewport": {"width": 1000, "height": 500}}, None),
                                  ("a drawing as wide as its window", {"viewport": {"width": 1440, "height": 900}}, WIDE)):
                if shape and ed == "Flip":
                    continue      # (Flip's pages under the drawing keep it from ever being that wide)
                c, q = boot(b, ed, kw, shape=shape, wait=300)
                m = now(q)
                q.click("#mediaOpenBtn") if m["media"] else None
                waits.settle(q, 500)
                z = now(q)
                ok = not m["on"] and m["tabs"] is None and m["media"] and z["strip"] and current(q, ed) == "photo" and z["tabs"] is None and z["own"] == z["beside"] and not q.errs
                if not ok:
                    wrong[nm] = [m, z, q.errs]
                c.close()
            check(f"{ed}: a phone, up or on its side, a narrow window, a small one, a short one" + (", and a drawing as wide as its window" if ed == "Pad" else "") + " have none: Photo and music is in the row, its drawer has its Photo | Music, and one"
                  " beside the drawing has its own tab, as before", not wrong, json.dumps(wrong)[:900])
        level = {}
        for ed, query in (("Pad", "?compose=1&bloob=1"), ("Pad", "?compose=1&lines=1"), ("Pad", "?compose=1&face=1"), ("Pad", "?compose=1&paper=1"), ("Flip", "?compose=1&bloob=1"), ("Flip", "?compose=1")):
            c, q = boot(b, ed, query=query, wait=300)
            m = now(q)
            press(q, "draw")
            z = now(q)
            level[ed + query] = [m["on"], abs(m["tabs"][1] - m["paper"][1]) <= 1, abs(z["drawer"][1] - z["tabs"][1]) <= .5, near(z["tabs"], m["tabs"], .01), q.errs]
            c.close()
        check("a post's own editors have them too, level with their paper, which stands lower in some: a drawing or a flip for a post, a comment's lines, a face, a wrapping paper", all(v == [True, True, True, True, []] for v in level.values()), json.dumps(level))
        c, q = boot(b, "Pad", query="?letters=1", wait=300)
        letters = [q.evaluate("() => !!document.getElementById('sideTabs')"), now(q)["on"], now(q)["media"]]
        c.close()
        c, q = boot(b, "Pad", query="?compose=1&tune=1", wait=300)
        tune = [q.evaluate("() => !!document.getElementById('sideTabs')"), q.evaluate("() => document.documentElement.classList.contains('side-tabs-on')")]
        c.close()
        check("the letter sheet, whose drawers are its own, and a gift's tune, which has no canvas, have none", letters == [False, False, True] and tune == [False, False], json.dumps([letters, tune]))

    if part(2):
        print("\nA PRESS EACH")
        for ed in ED:
            c, q = boot(b, ed)
            rest = now(q)
            seen, wrong = {}, []
            for name in FOUR + ("draw",):
                press(q, name)
                m = now(q)
                t, d, i = m["tabs"], m["drawer"], FOUR.index(name)
                seen[name] = [m["open"], d, m["tile"]]
                if not (current(q, ed) == name and m["open"] == [name] and m["beside"] and d and near(t, rest["tabs"], .01) and abs(d[2] - t[0]) <= .5 and abs(d[1] - t[1]) <= .5 and abs(d[2] - d[0] - 392) <= 1
                        and near(m["tile"], m["at"][i], 1.1) and m["paper"][2] + 16 <= d[0] + .75 and m["y"] == 0 and not m["own"] and not m["strip"]):
                    wrong.append([name, m])
            check(f"{ed}: Pen, Text, Photo and Music, pressed one after another, open their drawer beside the drawing, 392 wide, flush with the tabs and level with them, the drawing 16px clear; its tab the one that says so, on"
                  " the tile; the tabs where they were, the drawer with no tab and no Photo | Music of its own", not wrong, json.dumps(wrong)[:900])
            press(q, "draw")
            shut = now(q)
            press(q, "music"); press(q, "music")
            shut2 = now(q)
            check(f"{ed}: the open one's own tab puts it away, and the drawing is back where it was", all(s["open"] == [] and s["drawer"] is None and s["tile"] is None and near(s["paper"], rest["paper"]) and near(s["tabs"], rest["tabs"], .01) for s in (shut, shut2))
                  and current(q, ed) is None, json.dumps([shut, shut2])[:900])
            press(q, "photo")
            before = q.evaluate("(cv) => document.getElementById(cv).getBoundingClientRect().left", ED[ed]["cv"])
            line(q, ed)
            stays = [current(q, ed), q.evaluate("(cv) => document.getElementById(cv).getBoundingClientRect().left", ED[ed]["cv"]) == before]
            press(q, "photo")
            check(f"{ed}: a line drawn with one out leaves it out (the owner, Dec 17: the drawer stays open while you draw)", stays == ["photo", True], json.dumps(stays))
            c.close()
            # By the keyboard.
            c, q = boot(b, ed)
            q.focus(tab("draw"))
            keys = []
            for k in ("Enter", "Tab", "Tab", " ", "Tab"):
                q.keyboard.press(k)
                waits.settle(q, 500)
                keys.append([current(q, ed), now(q)["focus"]])
            order = q.evaluate("""() => { const all = [...document.querySelectorAll('button, input, a[href], select, textarea, [tabindex]')].filter((e) => e.tabIndex >= 0 && !e.disabled && e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden' && !e.closest('[inert]'));
              const i = (f) => all.findIndex(f), last = (f) => all.length - 1 - [...all].reverse().findIndex(f), row = document.querySelector('#toolBar, .flip-tools'), t = document.getElementById('sideTabs'), d = document.querySelector('.drawer-side');
              return [last((e) => row.contains(e)), i((e) => t.contains(e)), last((e) => t.contains(e)), i((e) => d.contains(e))]; }""")
            check(f"{ed}: by the keyboard they come after the row under the drawing and just before the drawer; Enter or the space bar opens one, with the focus left on its tab",
                  keys == [["draw", "draw"], ["draw", "text"], ["draw", "photo"], ["photo", "photo"], ["photo", "music"]] and order[0] < order[1] and order[2] + 1 == order[3], json.dumps([keys, order]))
            q.keyboard.press("Tab")
            into = q.evaluate("() => !!document.querySelector('.drawer-side').contains(document.activeElement)")
            says = q.evaluate("""() => { const t = document.getElementById('sideTabs'); return [t.getAttribute('role'), t.getAttribute('aria-label'), [...t.querySelectorAll('[data-side="skribl"] .sd-tab')].map((x) => [x.tagName, x.type, x.textContent.trim(), !!document.getElementById(x.getAttribute('aria-controls')), [...x.querySelectorAll('svg')].every((s) => s.getAttribute('aria-hidden') === 'true')])]; }""")
            check(f"{ed}: ...the next stop is in the drawer itself; and they say what they are: a group, Drawers, of buttons named by their words, each naming the drawer it opens",
                  into and says[0] == "group" and says[1] == "Drawers" and [s[2] for s in says[2]] == ["Pen", "Text", "Photo", "Music"] and all(s[0] == "BUTTON" and s[1] == "button" and s[3] and s[4] for s in says[2]) and not q.errs, json.dumps([into, says, q.errs]))
            c.close()

    if part(3) or part(4):
        print("\nONE PIECE WITH THE DRAWER, IN ONE SET OF COLORS")
        for ed in ED:
            for th in ("light", "dark"):
                c, q = boot(b, ed, {**DESK, "color_scheme": th, "device_scale_factor": 2})
                q.mouse.move(300, 780)
                bad, said = [], {}
                for name in ("draw", "photo"):
                    press(q, name, 800)
                    q.mouse.move(300, 780)
                    q.wait_for_timeout(200)
                    m, im = now(q), shot(q)
                    t, d = m["tabs"], m["drawer"]
                    P = lambda x, y: im.getpixel((int(round(x * 2)), int(round(y * 2))))  # noqa: E731, B023
                    foot = min(t[3], d[3])
                    paper, page, x = P(d[0] + 6, t[1] + 40), P(t[2] + 4, t[3] + 60), t[0]
                    line_ = P(d[0] - .5, t[1] + 60)
                    seam = max(far(P(x + dx / 2, t[1] + 10 + k * (foot - t[1] - 22) / 30), paper) for k in range(31) for dx in range(-7, 7))
                    top = max(far(P(d[0] + 40 + k * (t[2] - 22 - d[0] - 40) / 60, t[1] - .5), line_) for k in range(61))
                    right = max(far(P(t[2], t[1] + 20 + k * (t[3] - t[1] - 40) / 30), line_) for k in range(31))
                    beyond = max(far(P(t[2] + 1.5, t[1] + 20 + k * (t[3] - t[1] - 40) / 30), page) for k in range(31))
                    # where one ends short of the other, the longer one's line goes on from the shorter one's foot, square; and the outer corners are round
                    more = P(x, (t[3] + d[3]) / 2) if d[3] > t[3] + 8 else P(x - .5, (t[3] + d[3]) / 2)
                    corner = [far(P(t[2] - 1.5, t[1] + 1.5), page), far(P(d[0] + 1.5, d[1] + 1.5), page), far(P(t[2] - 1.5, t[3] - 2), page)]
                    # (a drawer's foot is seldom on a whole pixel: its line is the dot it falls in)
                    # ...and nothing of the one lies in the other's paper there
                    clean = max(far(P(x + dx / 2, foot + k / 2), paper) for dx in range(1, 7) for k in range(-6, 8))
                    square = min(far(P(x - 4, foot + k / 2), line_) for k in range(-2, 4)) if d[3] <= t[3] else far(P(x - 4, foot - 3), paper)
                    said[name] = dict(seam=seam, top=top, right=right, beyond=beyond, more=far(more, line_), corner=corner, square=square, clean=clean, taller=d[3] > t[3])
                    if not (seam <= 2 and top <= 6 and right <= 6 and beyond <= 6 and far(more, line_) <= 6 and max(corner) <= 6 and square <= 6 and (clean <= 2 or d[3] > t[3])):
                        bad.append(name)
                    if name == "draw" and part(4):
                        # The tile, the row's own as painted, and the letters' ink.
                        q.evaluate("() => { const r = document.querySelector('#penToolBtn'); if (!r.classList.contains('active')) r.click(); }")
                        waits.settle(q, 300)
                        im = shot(q)
                        pen = q.evaluate("() => { const r = document.getElementById('penToolBtn').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }")
                        tl = now(q)["tile"]
                        ink = q.evaluate("""() => { const c = (e) => getComputedStyle(e).color.match(/[\\d.]+/g).slice(0, 3).map(Number), f = (e) => { const s = getComputedStyle(e); return [s.fontSize, s.fontWeight, s.textShadow]; };
                          const er = document.querySelector('#eraserToolBtn'), l = er.querySelector('.tool-btn-label') || er, on = document.querySelector('#penToolBtn .tool-btn-label'), t = document.querySelector('#sideTabs [data-drawer="music"]'), o = document.querySelector('#sideTabs [aria-expanded="true"]');
                          return { row: c(l), tab: c(t), rowOn: c(on), tabOn: c(o), rowFace: f(l), tabFace: f(t) }; }""")
                        a, z = P(pen[0] + 5, (pen[1] + pen[3]) / 2), P(tl[0] + 4, (tl[1] + tl[3]) / 2)
                        reads = [round(contrast(ink["tab"], paper), 1), round(contrast(ink["tabOn"], z), 1)]
                        check(f"{ed}, {th}: the open one's tile is the row's own as painted, its words in the row's ink and hand, at rest and open; and both read well ({reads[0]} and {reads[1]} to 1)",
                              far(a, z) <= 2 and ink["row"] == ink["tab"] and ink["rowOn"] == ink["tabOn"] and ink["rowFace"][1:] == ink["tabFace"][1:] and min(reads) >= 4.5, json.dumps([a, z, ink, reads]))
                if part(3):
                    check(f"{ed}, {th}: a tall drawer and a short one are one piece with the tabs: one paper with nothing where they meet, one line all the way round the two, the right side too, square where they join and round where they"
                          " do not", not bad and said["draw"]["taller"] and not said["photo"]["taller"], json.dumps([bad, said]))
                c.close()
        if part(3):
            for ed in ED:
                c, q = boot(b, ed)
                press(q, "photo")
                short = q.evaluate("() => [document.getElementById('sideTabs').className, getComputedStyle(document.documentElement).getPropertyValue('--sd-foot').trim(), Math.round(document.querySelector('.drawer-side').getBoundingClientRect().height)]")
                q.set_input_files(PHOTO_IN, png())
                q.wait_for_function("() => document.querySelector('.drawer-side').getBoundingClientRect().height > 240")
                waits.settle(q, 900)
                q.wait_for_timeout(150)
                tall = q.evaluate("""() => { const t = document.getElementById('sideTabs'), d = document.querySelector('.drawer-side'), j = t.querySelector('.sd-join'); return [t.className, getComputedStyle(document.documentElement).getPropertyValue('--sd-foot').trim(),
                  Math.round(d.getBoundingClientRect().height), Math.round(j.getBoundingClientRect().height), Math.round(t.getBoundingClientRect().height), getComputedStyle(t).borderBottomLeftRadius, getComputedStyle(d).borderBottomRightRadius]; }""")
                check(f"{ed}: a photo added, its drawer grows past the tabs' foot, and what joins the two goes with it: the corners change sides", "is-short" not in short[0] and short[1] == "0px" and "is-short" in tall[0] and tall[1] == "16px"
                      and tall[2] > tall[4] and abs(tall[3] - tall[4]) <= 1 and tall[5:] == ["0px", "16px"], json.dumps([short, tall]))
                c.close()

    if part(5):
        print("\nTHEY NEVER MOVE")
        for ed in ED:
            c, q = boot(b, ed)
            rest = now(q)
            waits.tune(q)
            waits.settle(q, 700)
            t1 = now(q)
            press(q, "draw", 700)
            t2 = now(q)
            press(q, "draw", 700)
            waits.tune(q)
            waits.settle(q, 700)
            t3 = now(q)
            press(q, "photo", 700)
            t4 = now(q)
            press(q, "photo", 500)
            check(f"{ed}: Tune opened over the drawing pushes it down, and the tabs stay; a drawer out beside the two stands level with the tabs and clear of Tune, which steps aside with the drawing; Tune put away, everything is where it was",
                  t1["tune"] and t1["paper"][1] > rest["paper"][1] + 100 and all(near(t["tabs"], rest["tabs"], .01) for t in (t1, t2, t3, t4)) and t2["tune"] and abs(t2["drawer"][1] - rest["tabs"][1]) <= .5
                  and t2["tune"][2] + 8 <= t2["drawer"][0] and t2["paper"][2] + 15 <= t2["drawer"][0] and near(t3["paper"], rest["paper"]) and t3["tune"] is None and abs(t4["drawer"][1] - rest["tabs"][1]) <= .5, json.dumps([rest["tabs"], t1, t2, t3])[:1100])
            shapes = []
            for w, h in ((612, 816), (707, 707), (816, 612)):
                q.evaluate("([w, h]) => { if (typeof applyCanvasSize === 'function') applyCanvasSize(w, h, { silent: true }); else { establishEditorCanvas(w, h); layoutEditorCanvas(); } }", [w, h])
                waits.settle(q, 500)
                m = now(q)
                shapes.append([m["on"], near(m["tabs"], rest["tabs"], .01)])
            check(f"{ed}: ...nor for a tall paper or a square one", all(s == [True, True] for s in shapes) and not q.errs, json.dumps([shapes, q.errs]))
            c.close()

    if part(6):
        print("\nA MOUSE THROWN AT THE EDGE")
        for ed in ED:
            c, q = boot(b, ed)
            m, got, hand = now(q), [], []
            for i, name in enumerate(FOUR):
                y = (m["at"][i][1] + m["at"][i][3]) / 2
                q.mouse.move(m["W"] - 3, y)
                hand.append(q.evaluate("() => document.documentElement.style.cursor"))
                q.mouse.click(m["W"] - 3, y)
                waits.settle(q, 500)
                got.append(current(q, ed))
            q.mouse.click(m["W"] - 3, m["tabs"][3] + 60)
            waits.settle(q, 300)
            under = [current(q, ed)]
            q.mouse.move(m["W"] - 3, m["tabs"][3] + 60)
            under.append(q.evaluate("() => document.documentElement.style.cursor"))
            q.mouse.click(m["W"] - 3, (m["at"][3][1] + m["at"][3][3]) / 2)
            waits.settle(q, 500)
            check(f"{ed}: a press at the window's very edge, level with a tab, is that tab's, the hand saying so; the same press again puts it away; and past them the edge does nothing",
                  got == list(FOUR) and hand == ["pointer"] * 4 and under == ["music", ""] and current(q, ed) is None and not q.errs, json.dumps([got, hand, under, q.errs]))
            # Where the page keeps no room for a scrollbar (a tablet's browser does not), the strip is some row of the page's.
            q.add_style_tag(content="html { scrollbar-gutter: auto !important; }")
            q.evaluate("() => window.dispatchEvent(new Event('resize'))")
            waits.settle(q, 500)
            m = now(q)
            q.mouse.click(m["W"] - 3, (m["at"][2][1] + m["at"][2][3]) / 2)
            waits.settle(q, 500)
            z = now(q)
            check(f"{ed}: ...so it is where the page keeps no room for a scrollbar: they stand 10px in there too", abs(m["R"] - m["W"]) <= .5 and abs(m["W"] - m["tabs"][2] - 10) <= .5 and current(q, ed) == "photo" and abs(z["drawer"][2] - z["tabs"][0]) <= .5, json.dumps([m["R"], m["W"], m["tabs"], z["drawer"]]))
            c.close()

    if part(7):
        print("\nWHAT IS IN THE HAND")
        for ed in ED:
            c, q = boot(b, ed)
            T = ED[ed]["tool"]
            kind = "() => (document.querySelector('#shapeSeg .on, #shapeSeg .active, #shapeSeg [aria-pressed=\"true\"]') || { dataset: {} }).dataset.shape || null"
            press(q, "text", 700)
            began = [q.evaluate(T), current(q, ed), q.evaluate("() => { const f = document.querySelector('#txSheet textarea, #txSheet input[type=text], #txSheet [contenteditable]'); return !!f && f.getClientRects().length > 0; }")]
            press(q, "text", 500)
            put = [q.evaluate(T), current(q, ed)]
            press(q, "text", 600)
            began.append([put, current(q, ed)])
            press(q, "draw", 600)
            after = [q.evaluate(T), current(q, ed)]
            check(f"{ed}: Text's tab begins Text as its own picker does, the tool in the hand and its drawer out; pressed again it is put away, and again it is back; and Pen's then puts the pen there, its drawer out", began == ["shape", "text", True, [["shape", None], "text"]] and after == ["pen", "draw"], json.dumps([began, after]))
            press(q, "draw", 400)
            pick(q, ed, "eraser")
            press(q, "draw", 500)
            rub = [q.evaluate(T), current(q, ed)]
            press(q, "draw", 400)
            q.evaluate("() => document.querySelector('#shapeSeg [data-shape=\"rect\"]').click()")
            waits.settle(q, 300)
            q.keyboard.press("Escape")
            press(q, "draw", 500)
            shape = [q.evaluate(T), current(q, ed)]
            press(q, "photo", 500)
            still_ = q.evaluate(T)
            keep = []
            if ed == "Flip":
                press(q, "photo", 300)
                pick(q, ed, "fill")
                press(q, "draw", 500)
                keep = [q.evaluate(T), current(q, ed)]
            check(f"{ed}: from the eraser too; a shape's tool" + (" and Fill are" if ed == "Flip" else " is") + " left in the hand, since the ink is the pen's; and Photo's changes nothing of it",
                  rub == ["pen", "draw"] and shape == ["shape", "draw"] and still_ == "shape" and keep in ([], ["fill", "draw"]) and not q.errs, json.dumps([rub, shape, still_, keep, q.errs]))
            c.close()

    if part(8):
        print("\nTHE DOTS")
        DOTS = """() => ['photo', 'music'].map((n) => { const d = document.querySelector('#sideTabs [data-drawer="' + n + '"] .tab-dot'); return [getComputedStyle(d).display !== 'none' && d.getClientRects().length > 0, d.classList.contains('pending')]; })"""
        for ed in ED:
            c, q = boot(b, ed)
            none = q.evaluate(DOTS)
            press(q, "photo")
            q.set_input_files(PHOTO_IN, png())
            waits.until(q, "() => !document.getElementById('photoTabDot').hidden", "the photo")
            q.wait_for_timeout(60)
            one = q.evaluate(DOTS)
            press(q, "music")
            q.set_input_files("#musicInput", wav())
            waits.until(q, "() => !document.getElementById('musicTabDot').hidden", "the song")
            q.wait_for_timeout(60)
            two = q.evaluate(DOTS)
            q.evaluate("() => { document.getElementById('musicTabDot').classList.add('pending'); }")
            q.wait_for_timeout(60)
            amber = q.evaluate(DOTS)
            on = q.evaluate("""() => { const t = document.querySelector('#sideTabs [data-drawer="music"]').getBoundingClientRect(), d = document.querySelector('#sideTabs [data-drawer="music"] .tab-dot').getBoundingClientRect(), i = document.querySelector('#sideTabs [data-drawer="music"] svg').getBoundingClientRect();
              return [d.right <= t.right && d.top >= t.top, Math.round(d.left - i.right)]; }""")
            check(f"{ed}: with nothing there no dot; a photo, then a song, and each has its own on its tab, in its corner and clear of its icon; one that wants picking again is said as amber there too",
                  none == [[False, False]] * 2 and one == [[True, False], [False, False]] and two == [[True, False]] * 2 and amber[1] == [True, True] and on[0] and on[1] >= -2 and not q.errs, json.dumps([none, one, two, amber, on, q.errs]))
            c.close()

    if part(9):
        print("\nTHE WORDS' SIDE")
        for ed in ED:
            c, q = boot(b, ed)
            if not q.evaluate("() => !!document.getElementById('sidePill')"):
                c.close()
                continue
            rest = now(q)
            turn = lambda s: (q.click(f'#sidePill [data-side="{s}"]'), waits.until(q, f"() => window.SkriblSides && SkriblSides.side() === '{s}' && !SkriblSides.moving()", "the " + s), waits.settle(q, 500))  # noqa: E731, B023
            turn("bloob")
            m = now(q)
            icons = q.evaluate("""() => [['blstyle', 'blStyleBtn'], ['blsize', 'blSizeBtn'], ['blink', 'blInkBtn']].map(([d, i]) => { const a = document.querySelector('#sideTabs [data-drawer="' + d + '"] svg'), z = document.getElementById(i).querySelector('svg'); return !!a && !!z && a.innerHTML === z.innerHTML && a.getBoundingClientRect().width >= 20; })""")
            row = q.evaluate("() => [...document.querySelectorAll('#bloobDock .bl-tool')].filter((e) => e.getClientRects().length).map((e) => e.getAttribute('aria-label'))")
            box = q.evaluate("() => { const t = document.getElementById('sideTabs').getBoundingClientRect(), s = [...document.querySelectorAll('#bloobDock .bl-tool')].filter((e) => e.getClientRects().length).map((e) => e.getBoundingClientRect()), w = document.querySelector('#toolBar, .flip-tools').getBoundingClientRect(); return [Math.round(t.height), +((s[0].left + s[s.length - 1].right) / 2 - (w.left + w.right) / 2).toFixed(1)]; }")
            got = []
            for name in ("blstyle", "blsize", "blink"):
                press(q, name)
                z = now(q)
                got.append([current(q, ed), z["open"], z["beside"], abs(z["drawer"][2] - z["tabs"][0]) <= .5 and abs(z["drawer"][1] - z["tabs"][1]) <= .5, near(z["tabs"][:3], rest["tabs"][:3], .01)])
            press(q, "blink")
            shut = current(q, ed)
            # The caret stays in the words, as it does for a press on the row's own tools.
            q.evaluate("() => SkriblSides.words.start()")
            q.keyboard.type("Rain on")
            press(q, "blsize")
            q.keyboard.type(" the roof")
            typed = q.evaluate("() => [document.activeElement === SkriblSides.words.field, bloob.kept() && bloob.kept().text]")
            press(q, "blsize")
            check(f"{ed}: ...a press on one in the middle of a line leaves the caret where it was, and the line goes on", typed == [True, "Rain on the roof"], json.dumps(typed))
            check(f"{ed}: on the words' side the tabs are the words' own three, Style, Size and Ink, with the row's icons, where the four were and as tall as three; and the row under the words has its other three, in the middle of it",
                  m["words"] == ["Style", "Size", "Ink"] and icons == [True] * 3 and len(row) == 3 and row[0].startswith("Line up") and row[1:] == ["Undo", "Redo"] and box[0] == 178 and abs(box[1]) <= 2, json.dumps([m["words"], icons, row, box]))
            check(f"{ed}: ...each opens its drawer flush with them, and its own puts it away", got == [[n, [n], True, True, True] for n in ("blstyle", "blsize", "blink")] and shut is None, json.dumps([got, shut]))
            press(q, "blstyle")
            turn("skribl")
            z = now(q)
            # Asked for while the tabs are still on their way from four to three: what joins them is measured again as they land.
            turn("skribl")
            q.evaluate("() => { SkriblSides.turn('bloob'); }")
            waits.until(q, "() => document.body.classList.contains('on-bloob')", "the words' side")
            q.evaluate("() => document.querySelector('#sideTabs [data-drawer=\"blstyle\"]').click()")
            waits.until(q, "() => SkriblSides.side() === 'bloob' && !SkriblSides.moving()", "the words")
            waits.settle(q, 700)
            q.wait_for_timeout(100)
            joined = q.evaluate("() => { const t = document.getElementById('sideTabs'), d = document.querySelector('.drawer-side'); if (!d) return null; const h = d.getBoundingClientRect().height; return [Math.round(t.getBoundingClientRect().height), Math.round(h), t.classList.contains('is-short'), Math.round(t.querySelector('.sd-join').getBoundingClientRect().height)]; }")
            check(f"{ed}: ...a press while they are still on their way to being three is joined to them as they stand once there", joined and joined[0] == 178 and joined[2] == (joined[1] >= 178) and abs(joined[3] - min(joined[:2])) <= 1, json.dumps(joined))
            press(q, "blstyle")
            press(q, "blstyle")
            turn("skribl")
            z = now(q)
            check(f"{ed}: ...and turned back, the drawing's four are there, with no drawer of the words' left out", z["words"] == ["Pen", "Text", "Photo", "Music"] and z["open"] == [] and z["drawer"] is None and near(z["tabs"], rest["tabs"], .01) and not q.errs, json.dumps([z, q.errs])[:600])
            c.close()

    if part(10):
        print("\nTHEY RECEDE")
        LOOKS = """(cls) => { const t = document.getElementById('sideTabs'), s = getComputedStyle(t); return { on: document.body.classList.contains(cls), op: +(+s.opacity).toFixed(2), clicks: s.pointerEvents, inside: +(+getComputedStyle(t.querySelector('[data-side="skribl"]')).opacity).toFixed(2), rest: +getComputedStyle(document.body).getPropertyValue('--drawer-rest') }; }"""
        for ed in ED:
            c, q = boot(b, ed)
            down = {}
            line(q, ed, .3, hold=lambda: (q.wait_for_timeout(300), waits.until(q, "() => +getComputedStyle(document.getElementById('sideTabs')).opacity <= .12", "the tabs to fade", 4000), down.update(q.evaluate(LOOKS, "stroking"))))  # noqa: B023
            q.wait_for_timeout(500)
            up = q.evaluate(LOOKS, "stroking")
            check(f"{ed}: while the pen is down they fade to a tenth with the rest of the bar, and are whole again once it lifts", down.get("on") and down["op"] <= .15 and up["op"] == 1 and not up["on"], json.dumps([down, up]))
            # (How it works' own cat, thirteen seconds of it, and Blooby's card: what is drawn here in a moment is played in one.)
            q.evaluate("(d) => typeof loadSkribl === 'function' ? loadSkribl(d) : applyFlipDraftObject(d)", DEMO[ed])
            waits.settle(q, 900)
            q.evaluate("() => { window.SkriblHints && SkriblHints.hide && SkriblHints.hide(); }")
            cls = ED[ed]["plays"]
            q.click(ED[ed]["play"])
            waits.until(q, f"() => document.body.classList.contains('{cls}')", "the replay")
            waits.until(q, "() => getComputedStyle(document.getElementById('sideTabs')).opacity === '0'", "the tabs to have gone", 4000)      # (a flip's first pages can hold a machine up as it begins)
            bare = q.evaluate(LOOKS, cls)
            q.evaluate("(s) => { const e = document.querySelector(s); if (document.body.classList.contains('%s')) e.click(); }" % cls, ED[ed]["play"])
            waits.until(q, f"() => !document.body.classList.contains('{cls}')", "the end of it")
            waits.settle(q, 500)
            press(q, "draw")
            q.click(ED[ed]["play"])
            waits.until(q, f"() => document.body.classList.contains('{cls}')", "the replay")
            waits.until(q, "() => { const t = document.getElementById('sideTabs'), r = +getComputedStyle(document.body).getPropertyValue('--drawer-rest'); return Math.abs(getComputedStyle(t.querySelector('[data-side=\"skribl\"]')).opacity - r) < .02 && getComputedStyle(t).opacity === '1'; }", "the tabs to rest", 4000)
            with_ = q.evaluate(LOOKS, cls)
            q.evaluate("(s) => { const e = document.querySelector(s); if (document.body.classList.contains('%s')) e.click(); }" % cls, ED[ed]["play"])
            waits.until(q, f"() => !document.body.classList.contains('{cls}')", "the end of it")
            q.wait_for_timeout(500)
            end = q.evaluate(LOOKS, cls)
            check(f"{ed}: while a replay plays they go, as the row under the drawing does; with a drawer out they rest with it, as its contents do; either way they take no press; and are back as it ends",
                  bare["on"] and bare["op"] == 0 and bare["clicks"] == "none" and with_["on"] and with_["op"] == 1 and abs(with_["inside"] - with_["rest"]) <= .02 and with_["clicks"] == "none" and end["op"] == 1 and end["inside"] == 1 and end["clicks"] == "auto"
                  and not q.errs, json.dumps([bare, with_, end, q.errs]))
            c.close()

    if part(11):
        print("\nA WINDOW MADE NARROWER")
        for ed in ED:
            c, q = boot(b, ed)
            rest = now(q)
            press(q, "music")
            a = now(q)
            q.set_viewport_size({"width": 800, "height": 900}); waits.sized(q, 800, 900); waits.settle(q, 800)
            n = now(q)
            kept = current(q, ed)
            q.set_viewport_size({"width": 1000, "height": 500}); waits.sized(q, 1000, 500); waits.settle(q, 800)
            s = now(q)
            q.set_viewport_size(DESK["viewport"]); waits.sized(q, 1440, 789); waits.settle(q, 800)
            z = now(q)
            check(f"{ed}: with Music out, a narrow window has no tabs and keeps the drawer, under the drawing, with Photo | Music and the row's button; a short one has it beside with its own tab; wide again, the tabs are back with it as they were",
                  a["open"] == ["music"] and not n["on"] and n["tabs"] is None and kept == "music" and n["strip"] and n["media"] and not n["beside"] and not s["on"] and s["beside"] and s["own"] and s["media"] and z["open"] == ["music"] and near(z["tabs"], a["tabs"], .01)
                  and near(z["drawer"], a["drawer"]) and not z["own"] and not z["media"], json.dumps([a, n, s, z])[:1200])
            press(q, "music")
            for w, h in ((800, 900), (1440, 789)):
                q.set_viewport_size({"width": w, "height": h}); waits.sized(q, w, h); waits.settle(q, 600)
                n = now(q)
                rest_ = [n["on"], n["media"], n["tabs"]]
            check(f"{ed}: ...and with nothing out, the same: away in the narrow one and back where they were", rest_[0] and not rest_[1] and near(rest_[2], rest["tabs"], .01) and not q.errs, json.dumps([rest_, q.errs]))
            c.close()

    if part(12):
        print("\nFROM THE FIRST FRAME")
        # Every frame from the first there is anything to see in, read as it is painted: where the tabs are, and whether the row's own button showed. (Before
        # that the browser asks for frames too, as it reads the page in, and has not been told yet; nobody sees those. Nor is the row shown until it
        # has been told: _skribl_fit_boot.html.)
        WATCH = """window.__fr = []; (function f() { const t = document.getElementById('sideTabs'), m = document.getElementById('mediaOpenBtn'), r = t && t.getBoundingClientRect(), d = document.querySelector('#toolBar, .flip-tools'), seen = (e) => !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility === 'visible';
          if (d && document.body) window.__fr.push([r && r.width ? [r.left, r.top, r.right, r.bottom].map((v) => +v.toFixed(1)).join() : null, seen(m), performance.now(), seen(d)]); if (window.__fr.length < 160) requestAnimationFrame(f); })();
          window.__shift = 0; try { new PerformanceObserver((l) => { for (const e of l.getEntries()) for (const s of e.sources || []) if (s.node && s.node.closest && s.node.closest('#sideTabs')) window.__shift += e.value; }).observe({ type: 'layout-shift', buffered: true }); } catch (e) {}"""
        for ed in ED:
            c, q = boot(b, ed, before=lambda g: g.add_init_script(WATCH), wait=1500)
            waits.until(q, "() => window.__fr.length >= 110", "a hundred frames and more", 15000)
            fr, shift, seen = q.evaluate("() => [window.__fr, window.__shift, performance.getEntriesByType('paint').map((e) => e.startTime)]")
            early = len(fr)
            fr = [f for f in fr if seen and f[2] >= min(seen) - 1 and f[3]]
            early -= len(fr)
            places = {f[0] for f in fr}
            check(f"{ed}: from the first frame anybody sees to the last of a hundred or so they are in one place, and the row's Photo and music is never seen", len(fr) >= 60 and len(places) == 1 and None not in places and not any(f[1] for f in fr) and shift == 0,
                  json.dumps([early, len(fr), sorted(map(str, places))[:4], sum(f[1] for f in fr), shift, seen]))
            c.close()
            # The page in pieces, as a slow line or another browser paints it: held just before the place it is laid out, with all of the row in it already.
            def pieces(g):
                g.add_init_script(WATCH)

                def cut(route):
                    r = route.fetch()
                    s = r.text()
                    i = s.rfind("<script", 0, s.index("classList.add('skribl-fit')"))
                    route.fulfill(response=r, body=s[:i] + '<script src="/static/skribl/lib/held-a-while.js"></script>' + s[i:])
                g.route(lambda u: u.split("?")[0].endswith(ED[ed]["path"]), cut)  # noqa: B023
                g.route("**/held-a-while.js", lambda route: (g.wait_for_timeout(500), route.fulfill(content_type="text/javascript", body="")))
            c, q = boot(b, ed, before=pieces, wait=1500)
            waits.until(q, "() => window.__fr.length >= 110", "a hundred frames and more", 15000)
            fr, seen = q.evaluate("() => [window.__fr, performance.getEntriesByType('paint').map((e) => e.startTime)]")
            after = [f for f in fr if seen and f[2] >= min(seen) - 1]
            held = [f for f in after if not f[3]]
            row = [f for f in after if f[3]]
            check(f"{ed}: ...nor in a page painted in pieces, held before it is laid out: the row under the drawing waits with the paper, and both come with the tabs there and Photo and music not",
                  len(held) >= (1 if os.environ.get("SIDETABS_ENGINE") == "webkit" else 3) and len(row) >= 30 and {f[0] for f in row} == {row[0][0]} and row[0][0] and not any(f[1] for f in row) and not q.errs, json.dumps([len(fr), len(held), len(row), sorted({str(f[0]) for f in row}), sum(f[1] for f in row), q.errs]))
            c.close()
            # A press before their script has come.
            held = {"on": True}

            def hold(route):
                if held["on"]:
                    held.setdefault("waiting", []).append(route)
                else:
                    route.continue_()
            c = b.new_context(**DESK)
            c.add_init_script(QUIET)
            q = c.new_page()
            errs = []
            q.on("pageerror", lambda e: errs.append(str(e)[:200]))
            q.route("**/lib/sidetabs.js*", hold)
            q.goto(BASE + ED[ed]["path"], wait_until="commit")
            q.wait_for_selector("#sideTabs")
            q.wait_for_function("() => document.documentElement.classList.contains('side-tabs-on')")
            early = q.evaluate("() => !!window.SkriblSideTabs")
            q.click(tab("photo"))
            held["on"] = False
            for r in held.get("waiting", []):
                r.continue_()
            came = waits.until(q, f"() => typeof {ED[ed]['ctl']} !== 'undefined' && {ED[ed]['ctl']}.current() === 'photo'", "the drawer that was asked for")
            q.wait_for_timeout(500)
            check(f"{ed}: a press before their script has come is kept, and opens its drawer once it has", not early and came and now(q)["open"] == ["photo"] and not errs, json.dumps([early, came, errs]))
            c.close()
            # One of their two files never comes.
            lost = {}
            for f in ("lib/sidetabs.js", "sidetabs.css"):
                c = b.new_context(**DESK)
                c.set_default_timeout(12000)
                c.set_default_navigation_timeout(60000)
                c.add_init_script(QUIET)
                q = c.new_page()
                errs = []
                q.on("pageerror", lambda e: errs.append(str(e)[:200]))  # noqa: B023
                q.route(f"**/{f}*", lambda r: r.abort())
                browsing.goto(q, BASE, ED[ed]["path"])
                q.evaluate("() => { window.SkriblHints && SkriblHints.hide && SkriblHints.hide(); }")
                waits.settle(q, 600)
                a = now(q)
                browsing.pad_drawer(q, "music")
                z = now(q)
                lost[f] = [a["on"], a["tabs"], a["media"], current(q, ed), z["beside"], z["own"], z["strip"], errs]
                c.close()
            check(f"{ed}: where their script or their sheet never comes there are none, and everything is where it was: Photo and music in the row, its drawer beside with its own tab and its Photo | Music",
                  all(v == [False, None, True, "music", True, True, True, []] for v in lost.values()), json.dumps(lost))

    if part(13):
        print("\nTHE HELP")
        for ed in ED:
            c, q = boot(b, ed, before=lambda g: g.add_init_script("window.__skriblLearnForce = true; try { localStorage.setItem('skribl.learncard.note.v1', '1'); } catch (e) {}"))
            waits.help_in(q)
            CARD = """() => { const c = document.querySelector('.lc-card'); if (!c) return null; const r = c.getBoundingClientRect(), t = document.getElementById('sideTabs').getBoundingClientRect(), a = getComputedStyle(c, '::after'), g = document.querySelector('.lc-target'), l = g ? g.getBoundingClientRect() : { top: -999, height: 0 };
              return { name: c.querySelector('.lc-t').textContent, clear: r.right <= t.left - 4 && r.left >= 0 && r.top >= 0 && r.bottom <= innerHeight, arrow: Math.abs(r.top + 1 + parseFloat(a.top) + parseFloat(a.height) / 2 - (l.top + l.height / 2)) < 3 && Math.abs(r.right - 1 - parseFloat(a.right) - parseFloat(a.width) / 2 - r.right) < 3, rows: [...c.querySelectorAll('.lc-do > div')].map((d) => d.textContent), gap: Math.round(t.left - r.right) }; }"""
            cards = []
            for name in FOUR:
                q.mouse.move(400, 400)
                q.wait_for_timeout(350)
                box = q.locator(tab(name)).bounding_box()
                q.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
                waits.until(q, "() => !!document.querySelector('.lc-card')", "its card", 6000)
                q.wait_for_timeout(120)
                cards.append(q.evaluate(CARD))
            q.mouse.move(400, 400)
            q.wait_for_timeout(500)
            check(f"{ed}: resting on a tab brings its card, at the tabs' left with its arrow on that tab, over none of them", [x and x["name"] for x in cards] == ["Pen", "Text", "Photo", "Music"] and all(x["clear"] and x["arrow"] and len(x["rows"]) == 2 for x in cards), json.dumps(cards))
            q.keyboard.press("?")
            q.wait_for_timeout(350)
            tags = q.evaluate("""() => { const s = document.getElementById('sideTabs').getBoundingClientRect(), t = [...s && document.querySelectorAll('.lc-tag')].map((x) => { const r = x.getBoundingClientRect(), a = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return [x.textContent, r.left, r.top, r.right, r.bottom, !!a && x.contains(a)]; });
              const mine = t.filter((x) => x[1] > innerWidth * .8), over = t.filter((x) => x[3] > s.left && x[1] < s.right && x[4] > s.top && x[2] < s.bottom); return { mine: mine.map((x) => x[0]), painted: t.every((x) => x[5]), over: over.length, level: [...document.querySelectorAll('#sideTabs [data-side="skribl"] .sd-tab')].map((b, i) => { const r = b.getBoundingClientRect(); return mine[i] ? Math.round((mine[i][2] + mine[i][4]) / 2 - (r.top + r.height / 2)) : null; }) }; }""")
            q.keyboard.press("Escape")
            q.wait_for_timeout(200)
            check(f"{ed}: ? puts each one's name tag at its left, level with it, and none over the tabs", tags["mine"] == ["Pen", "Text", "Photo", "Music"] and tags["painted"] and tags["over"] == 0 and all(v is not None and abs(v) <= 1 for v in tags["level"]), json.dumps(tags))
            STEP = "() => { const c = document.querySelector('.lc-card.lc-step'), l = document.querySelector('.lc-target'); return c && [c.querySelector('.lc-k').textContent.split(' \\u00b7 ')[1], c.querySelector('.lc-line').textContent, l ? l.dataset.drawer || l.id : null]; }"
            steps = []
            for aid, name in (("music", "music"), ("photo", "photo"), ("pen", "draw")):
                q.evaluate("() => openHelpDrawer()")
                waits.until(q, "() => { const d = document.getElementById('helpDrawer'); return !d.hidden && !!document.getElementById('askAnswer'); }", "How it works")
                q.wait_for_timeout(400)
                q.evaluate("(id) => { const r = document.createElement('button'); r.setAttribute('data-answer', id); r.hidden = true; document.getElementById('helpWatch').appendChild(r); r.click(); r.remove(); }", aid)
                q.wait_for_timeout(400)
                q.click("#askAnswer .ask-show")
                waits.until(q, "() => !!document.querySelector('.lc-card.lc-step')", "the first step", 5000)
                q.wait_for_timeout(300)
                one = q.evaluate(STEP)
                clear = q.evaluate(CARD)
                q.evaluate("(s) => document.querySelector(s).click()", tab(name))
                waits.until(q, "() => { const k = document.querySelector('.lc-card.lc-step .lc-k'); return !!k && / 2 of /.test(k.textContent); }", "the second step", 5000)
                q.wait_for_timeout(300)
                steps.append([one, clear and clear["clear"], q.evaluate(STEP), current(q, ed)])
                q.evaluate("() => SkriblLearnCard.close()")
                q.evaluate(f"() => {ED[ed]['ctl']}.open(null)")
                waits.settle(q, 500)
            check(f"{ed}: an answer's Show me lights the tab that opens the drawer (Music, Photo, Pen), at its left; pressed, the drawer is out and the next step comes, on what is in it",
                  [s[0] for s in steps] == [["1 of 3", "Click Music, down the side.", "music"], ["1 of 3", "Click Photo, down the side.", "photo"], ["1 of 2", "Click Pen, down the side.", "draw"]] and all(s[1] for s in steps)
                  and [s[2][0] for s in steps if s[2]] == ["2 of 3", "2 of 3", "2 of 2"] and [s[2][2] for s in steps if s[2]][:2] == ["musicAddBtn", "photoAddBtn"] and [s[3] for s in steps] == ["music", "photo", "draw"] and not q.errs, json.dumps([steps, q.errs]))
            c.close()

    if part(14) and not os.environ.get("SIDETABS_ENGINE"):
        from PIL import Image
        for scale in (1.25, 1.5, 1.75):
            wide = waits.instrument(p.chromium.launch(args=[f"--force-device-scale-factor={scale}", f"--window-size={round(1920 / scale)},{round(1010 / scale)}"]))
            for ed in ED:
                for theme in ("light", "dark"):
                    c, q = boot(wide, ed, {"no_viewport": True, "color_scheme": theme})
                    if q.evaluate("() => document.documentElement.dataset.theme || ''") != theme:
                        q.evaluate("(t) => { document.documentElement.dataset.theme = t; }", theme)
                    press(q, "photo")
                    q.mouse.move(300, 300)
                    waits.settle(q, 500)
                    im = Image.open(io.BytesIO(q.screenshot())).convert("RGB")
                    D, t, d = q.evaluate("() => { const f = (e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map((v) => v * devicePixelRatio); }; return [devicePixelRatio, f(document.getElementById('sideTabs')), f(document.querySelector('.drawer-side'))]; }")
                    whole = all(abs(v - round(v)) < .03 for v in (t[0], t[1], t[2], d[0], d[1], d[2]))
                    X, T, B = round(t[0]), round(t[1]), round(d[3])
                    paper = im.getpixel((X - 12, T + 40))
                    seam = max(far(im.getpixel((x, y)), paper) for y in range(T + 8, B - 8) for x in range(X - 6, X + 6))
                    lines = [[im.getpixel((x, T + k)) for k in range(-1, 3)] for x in (X - round(20 * D), X - 1, X + 1, X + round(24 * D))]
                    tops = max(far(m, n) for row in lines[1:] for m, n in zip(row, lines[0]))
                    check(f"{ed}, {theme}, a screen at {round(scale * 100)}%: the tabs and the drawer are on whole dots, nothing shows between them, and their top line is one line", abs(D - scale) < .01 and whole and seam <= 1 and tops <= 6 and not q.errs,
                          json.dumps({"dots": D, "tabs": t, "drawer": d, "seam": seam, "top lines apart": tops, "lines": lines, "errs": q.errs}))
                    c.close()
            wide.close()
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed" + ("" if not bad else "  FAILURES: " + ", ".join(r[1][:90] for r in bad)))
sys.exit(1 if bad else 0)
