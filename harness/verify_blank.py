#!/usr/bin/env python3
"""BLOOBY LOOKS UP OVER THE FOOT OF A BLANK PAPER.

The owner, Dec 30, a Yes to "A blank canvas" on the page "Where Blooby turns up": "He looks up over the bottom of the paper, waiting to see what you'll draw. The
moment your pen comes down, he's gone." And, after v323, of him standing over the empty canvas's words with his pen: "It's too much." So how little of him there
is, and how soon he is gone, is what this holds. social/static/blank.js, him.js (blank); skribl/brand.py `blank`, _skribl_vendor.html; app.py _site_brand.

  1. WHEN. In the Pad and in Flip on Blooby, a new drawing's paper alone: not a face's, a wrapping paper's, a tune's or a letter's, and nowhere at an address that
     isn't Blooby's. Nothing of his is asked for while a hand moves, nor for two and a half seconds after; then it is, in its order. Drawn on by then: never.
  2. HIS EYES, AND NO MORE. He comes up over the paper's foot as one glide, to his eyes and no further, with no hand on it and nothing of him under it; he looks up at
     the paper, and about. The paper, its words and the page stay as they were.
  3. GONE AS YOU BEGIN. A finger put down, right on him or on a button, a key, a mouse come near him, the window another size, or something on the paper some other way: he is out
     of sight in a tenth of a second or so. The line is whole from its first dot and nothing of him is in it; and the paper blank again, he doesn't come again.
  4. HE CATCHES NOTHING. What is under a finger, anywhere on him, is the paper.
  5. HIS LINE CAN BE SEEN. On a dark paper a light comes up behind him, his line dark on it all the way round (3 to 1 at the least); on a light or a coloured one, none.
  6. NEVER OVER THE WORDS, AND ONE THING AT A TIME. On every size of screen he is clear of what is written on the paper, or he isn't there; nor is he while a drawer is
     open, the paper is turned over to its words, another drawing is waiting, or a first visit's hello, hint, small drawing or Home Screen card is up. A browser nobody is sitting at meets him only when it asks.
  7. WITH NO MOTION WANTED he is there, still, and then he isn't. His picture never coming, the paper is as it always was.

A practice site of its own (harness/namesite.py). BLANK_ONLY=<n>[,<m>] runs those parts alone.
"""
import io
import json
import pathlib
import sys

import browsing
import waits
from namesite import BASE, DESK, PHONE, Rows, See, app, contrast, juno, sync_playwright
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness/tools"))
from clockfilm import CLOCK  # noqa: E402

R = Rows("BLANK", __file__)
check = R.check
EDITORS = (("the Pad", "/skribl-pad"), ("Flip", "/flip"))
HIS = ("backlight.js", "him.js", "blank.js", "him.webp")
INK = (31, 27, 46)
IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1"
# A HAND THAT KEEPS MOVING until it is told to stop (STILL), so that however long a page takes to open, his moment is ours to say; Flip's first hint already met;
# and he is asked for, since a browser nobody is sitting at doesn't meet him.
MOVING = """(() => { window.__bloobyBlankForce = %s; const move = window.MOVE = () => document.dispatchEvent(new PointerEvent('pointermove', { clientX: 2, clientY: 2, bubbles: true, pointerType: 'mouse' }));
  const t = setInterval(() => { if (window.STILL) clearInterval(t); else move(); }, 150); try { if (%s) localStorage.setItem('skribl_hints_seen_v1', JSON.stringify({ 'flip-intro': 1 })); } catch (e) {} })();"""
# HIM, a step of the clock at a time: how far over the paper's foot he is, whether any of him is under it, or a line of a hand on it, how much of his smile is seen,
# where his eyes look, his light.
LOOK = """async ([ms, steps]) => { const out = []; for (let n = 0; n < steps; n++) { if (ms) CLOCK.step(ms); for (let i = 0; i < 6; i++) await null;
  const h = document.querySelector('[data-him]'), c = h && h.querySelector('canvas.him'), l = h && h.querySelector('.him-light'), o = { t: (n + 1) * ms, box: !!h, up: 0, low: 0, hands: 0, smile: 0, eyes: null, light: l ? +(+getComputedStyle(l).opacity).toFixed(2) : 0 }; out.push(o); if (!c) continue;
  const r = c.getBoundingClientRect(), k = c.width / r.width, W = c.width, H = c.height, d = c.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, W, H).data, foot = Math.round((h.getBoundingClientRect().bottom - r.top) * k), mid = (h.getBoundingClientRect().left - r.left) * k; let top = -1, ex = 0, ey = 0, en = 0;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4; if (d[i + 3] < 40) continue; if (top < 0) top = y; if (y > foot + 1) o.low++; if (d[i] > 210 && d[i + 1] < 150) o.smile++; if (d[i] < 70 && d[i + 2] < 110 && y > foot - 8 * k && Math.abs(x - mid) < 46 * k) o.hands++; }
  o.up = top < 0 ? 0 : +((foot - top) / k).toFixed(1); o.smile = Math.round(o.smile / k / k);
  if (o.up > 50) { for (let y = Math.round(foot - 47 * k); y < foot - 6 * k; y++) for (let x = Math.round(mid - 26 * k); x < mid + 24 * k; x++) { const i = (y * W + x) * 4; if (d[i] < 70 && d[i + 2] < 110 && d[i + 3] > 200) { ex += x; ey += y; en++; } } if (en) o.eyes = [+((ex / en - mid) / k).toFixed(1), +((foot - ey / en) / k).toFixed(1)]; } } return out; }"""
PAPER = "() => { const h = document.querySelector('#canvasEmptyHint, #flipEmptyHint'), r = h.parentNode.getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map((v) => Math.round(v * 10) / 10); }"
STAND = """() => { const f = (e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }, hint = document.querySelector('#canvasEmptyHint, #flipEmptyHint'), c = document.querySelector('[data-him] canvas.him');
  return { him: c && f(c), paper: f(hint.parentNode), words: [...hint.children].map(f).filter((r) => r[2] > r[0]), wide: Math.max(0, document.documentElement.scrollWidth - document.documentElement.clientWidth) }; }"""
DRAWN = "() => typeof frames !== 'undefined' && document.getElementById('pad') ? frames[0].strokes.length : strokes.length"


def his(s):
    return [n for n in s.all if n in HIS]


def shot(s):
    return Image.open(io.BytesIO(s.pg.screenshot())).convert("RGB")


with sync_playwright() as pw:
    b = getattr(pw, R.engine).launch()

    def opened(path, who=juno, force=True, met=True, more="", hold=True, **kw):
        """The page, whole, a hand still moving over it; then the hand stops, and (`hold`) its clock is ours from that moment."""
        s = See(b, who, before=lambda s: s.ctx.add_init_script((CLOCK if hold else "") + MOVING % (json.dumps(force), json.dumps(met)) + more), **(kw or PHONE))
        s.all = []
        s.pg.on("request", lambda r: s.all.append(r.url.split("?")[0].split("/")[-1]))
        s.pg.goto(BASE + path)
        s.pg.wait_for_function(waits.EDITOR_UP, polling=50)
        s.pg.evaluate("(hold) => { if (hold) CLOCK.hold(); window.STILL = true; MOVE(); }", hold)
        return s

    def till(s, js, ms=15000):      # (asked from here: a wait of the page's own would wait by the clock that is held)
        for _ in range(ms // 40):
            if s.pg.evaluate(js):
                return True
            s.pg.wait_for_timeout(40)
        return False

    # (An engine with no idle time of its own to ask for, an iPhone's, waits a second and a fifth more, as it does for How it works.)
    STILLNESS = "(ms) => { CLOCK.step(ms); if (!window.requestIdleCallback) CLOCK.step(1210); }"

    def settled(all_, more=900):
        """Every one of these pages has asked for his files, by its own clock, and he has had time to come up."""
        for _ in range(300):
            if all("blank.js" in s.all for s in all_):
                break
            all_[0].pg.wait_for_timeout(50)
        all_[0].pg.wait_for_timeout(more)

    def come(s):
        """Two and a half seconds of nobody moving, and he is made (what fetches and decodes him keeps its own time); nothing he does has begun."""
        s.pg.evaluate(STILLNESS, 2510)
        assert till(s, "() => !!document.querySelector('[data-him] canvas.him')"), "he never came"
        s.pg.wait_for_timeout(120)
        return s

    def up(s):
        """...and he is up, and has had his look at the paper."""
        come(s)
        return s.pg.evaluate(LOOK, [20, 170])

    def finger(s, x, y):
        s.pg.touchscreen.tap(x, y)

    @R.part(1)
    def when():
        got, want = {}, {"/skribl-pad": 1, "/flip": 1, "/skribl-pad?compose=1": 1, "/flip?compose=1": 1, "/skribl-pad?compose=1&lines=1&into=comment": 1, "/skribl-pad?compose=1&face=1": 0, "/skribl-pad?compose=1&paper=1": 0, "/skribl-pad?compose=1&tune=1": 0, "/skribl-pad?letters=1": 0}
        for path in want:
            t = app.test_client().get(path, base_url=BASE).get_data(as_text=True)
            got[path] = 1 if "blank.js" in t and "him.webp" in t else 0
        else_ = {p: "blank.js" in app.test_client().get(p, base_url="http://example.com").get_data(as_text=True) for p in ("/skribl-pad", "/flip")}
        check("a new drawing's or a new flip's paper, by itself, over a post or in a comment; not a face's, a paper's, a tune's or a letter's; and nowhere but on Blooby", got == want and not any(else_.values()), json.dumps([got, else_]))
        for name, path in EDITORS:
            s = opened(path)
            s.pg.wait_for_timeout(300)
            early = his(s)      # (it has been open some while by now, a hand moving over it)
            s.pg.evaluate("() => CLOCK.step(2400)")
            s.pg.wait_for_timeout(700)
            before = his(s)
            s.pg.evaluate(STILLNESS, 110)
            till(s, "() => !!document.querySelector('[data-him] canvas.him')")
            check(f"{name}: nothing of his while a hand moves, nor for two and a half seconds after; then his files, in their order, once", early == [] and before == [] and his(s) == list(HIS), json.dumps([early, before, his(s), {"idle asked for": s.pg.evaluate("() => !!window.requestIdleCallback")}]))
            s.close()
            s = opened(path)
            r = s.pg.evaluate(PAPER)
            finger(s, r[0] + 90, r[1] + 60)
            s.pg.evaluate("() => MOVE()")
            s.pg.evaluate(STILLNESS, 9000)
            s.pg.wait_for_timeout(700)
            drawn = s.pg.evaluate(DRAWN)
            check(f"{name}: drawn on by then, nobody asks for any of it", drawn == 1 and his(s) == [], json.dumps([drawn, his(s)]))
            s.close()

    @R.part(2)
    def his_eyes():
        for name, path, screen, kw in (("the Pad", "/skribl-pad", "a phone", PHONE), ("Flip", "/flip", "a phone", PHONE), ("the Pad", "/skribl-pad", "a desk", DESK), ("Flip", "/flip", "a desk", DESK)):
            s = opened(path, **kw)
            was = [s.pg.evaluate(PAPER), s.pg.evaluate(STAND)["words"]]
            f = up(s)
            ups = [x["up"] for x in f]
            rise = next(i for i, u in enumerate(ups) if u > 0)      # (his own spring, as shown: at its quickest a quarter of the way in a fiftieth of a second)
            top, rest = max(ups), ups[rise + 32:]
            hop = max(abs(q - p) for p, q in zip(ups[rise - 1:], ups[rise:]))
            check(f"{name}, {screen}: up over the foot of the paper to his eyes, in one glide, and no more of him than that", 60 <= min(rest) <= max(rest) <= 72 and top <= 84 and hop < 18 and max(x["low"] for x in f) == 0 and max(x["hands"] for x in f[rise + 32:]) == 0 and max(x["smile"] for x in f[rise + 32:]) < 45,
                  json.dumps({"at rest": [min(rest), max(rest)], "highest": top, "longest step": round(hop, 1), "under the edge": max(x["low"] for x in f), "of a hand": max(x["hands"] for x in f[rise + 32:]), "of his smile": max(x["smile"] for x in f[rise + 32:])}))
            eyes = [x["eyes"] for x in f if x["eyes"]]
            home, looks = eyes[-1], min(e[0] for e in eyes)
            high = max(e[1] for e in eyes[30:])
            at, now = s.pg.evaluate(STAND), [s.pg.evaluate(PAPER), None]
            now[1] = at["words"]
            him, paper = at["him"], at["paper"]
            check(f"{name}, {screen}: he looks up and across at the paper, and back; and the paper, its words and the page are where they were", home[0] - looks > 2.5 and high - home[1] > 2.5 and now == was and at["wide"] == 0 and abs(him[3] - paper[3]) <= 1 and paper[0] < him[0] and him[2] < paper[2],
                  json.dumps({"eyes": home, "furthest": [looks, high], "him": him, "paper": paper, "moved": now != was, "page": at["wide"]}))
            s.close()

    @R.part(3)
    def gone():
        def leaves(s, do):
            do()
            f = s.pg.evaluate(LOOK, [20, 24])
            return next((x["t"] for x in f if x["up"] == 0), None), next((x["t"] for x in f if not x["box"]), None)
        for name, path in EDITORS:
            s = opened(path)
            up(s)
            h = s.pg.evaluate(STAND)["him"]
            x, y = (h[0] + h[2]) / 2, h[3] - 30
            out = leaves(s, lambda: finger(s, x, y))
            p, k = s.pg.evaluate(PAPER), 2
            im = shot(s).crop([round(v * k) for v in (p[0] + 2, p[1] + 26, p[0] + p[2] - 2, p[1] + p[3] - 26)])
            ground, ink = im.getpixel((4, 4)), []
            for i, q in enumerate(zip(*[iter(im.tobytes())] * 3)):
                if max(abs(a - c) for a, c in zip(q, ground)) > 34:
                    ink.append((p[0] + 2 + i % im.width / k, p[1] + 26 + i // im.width / k))
            dot = [min(i[0] for i in ink), min(i[1] for i in ink), max(i[0] for i in ink), max(i[1] for i in ink)] if ink else [0] * 4
            check(f"{name}: a finger put down right on him, and he is out of sight in a tenth of a second or so; the dot is where the finger was, and there is nothing else on the paper",
                  out[0] is not None and out[0] <= 170 and out[1] is not None and out[1] <= 440 and len(ink) > 20 and abs((dot[0] + dot[2]) / 2 - x) < 2.5 and abs((dot[1] + dot[3]) / 2 - y) < 2.5 and dot[2] - dot[0] < 14 and dot[3] - dot[1] < 14 and s.pg.evaluate(DRAWN) == 1,
                  json.dumps({"out of sight, away": out, "finger": [x, y], "all the ink": [round(v, 1) for v in dot]}))
            s.pg.locator("#undoBtn, #undo").click()
            s.pg.evaluate("() => { CLOCK.step(400); MOVE(); }")
            s.pg.evaluate(STILLNESS, 6000)
            s.pg.wait_for_timeout(600)
            blank = s.pg.evaluate("() => { const h = document.querySelector('#canvasEmptyHint, #flipEmptyHint'); return [!h.classList.contains('hidden'), !!document.querySelector('[data-him]')]; }")
            check(f"{name}: the dot undone, the paper is blank again and he doesn't come again", blank == [True, False], json.dumps(blank))
            s.close()
            ways = {}
            for how in ("a finger on a button", "a key", "another size", "on the paper some other way", "a mouse near him", "a mouse that isn't"):
                s = opened(path, **(DESK if "mouse" in how else PHONE))
                up(s)
                h = s.pg.evaluate(STAND)["him"]
                do = {"a finger on a button": lambda: s.pg.locator("[aria-label*='raser']:visible").first.tap(), "a key": lambda: s.pg.keyboard.press("ArrowLeft"), "another size": lambda: (s.pg.evaluate("() => window.addEventListener('resize', () => { window.SIZED = innerHeight; })"), s.pg.set_viewport_size({"width": 402, "height": 700}), till(s, "() => window.SIZED === 700")),
                      "on the paper some other way": lambda: s.pg.evaluate("() => document.querySelector('#canvasEmptyHint, #flipEmptyHint').classList.add('hidden')"),
                      "a mouse near him": lambda: s.pg.mouse.move(h[0] - 12, h[1] + 20), "a mouse that isn't": lambda: s.pg.mouse.move(h[0] - 220, h[1] - 60)}[how]
                ways[how] = leaves(s, do)
                s.close()
            stays = ways.pop("a mouse that isn't")
            check(f"{name}: a finger on a button, a key, another size, something on the paper, a mouse come near him: gone as soon; a mouse further off, and he stays", all(w[0] is not None and w[0] <= 170 and w[1] is not None for w in ways.values()) and stays == (None, None), json.dumps({**ways, "further off": stays}))

    @R.part(4)
    def no_touch():
        for name, path in EDITORS:
            s = opened(path)
            up(s)
            under = s.pg.evaluate("() => { const r = document.querySelector('[data-him] canvas.him').getBoundingClientRect(), out = new Set(); for (let x = r.left + 3; x < r.right; x += 9) for (let y = r.top + 3; y < r.bottom - 1; y += 9) out.add(document.elementFromPoint(x, y).id); return [...out]; }")
            check(f"{name}: anywhere on him, what is under a finger is the paper", under == (["pad"] if name == "Flip" else ["canvas"]), json.dumps(under))
            s.close()

    @R.part(5)
    def his_line():
        for name, path in EDITORS:
            got = {}
            for ground in ("#0d0f14", "#f6f2ea", "#ffffff", "#e0523a", "#7c5cff"):
                s = opened(path, color_scheme="dark" if ground == "#0d0f14" else "light", **PHONE)
                s.pg.evaluate("(c) => { const i = document.getElementById('customBgInput'); i.value = c; i.dispatchEvent(new Event('input', { bubbles: true })); MOVE(); }", ground)
                f = up(s)
                lit = f[-1]["light"]
                s.pg.evaluate("() => { document.querySelector('[data-him] canvas.him').style.visibility = 'hidden'; }")
                h, im = s.pg.evaluate(STAND)["him"], shot(s)
                mid = (h[0] + h[2]) / 2
                # (Just outside his line: over his head, and down each side of him to the paper's foot.)
                round_him = [im.getpixel((round((mid + dx) * 2), round((h[3] - y) * 2))) for dx, y in ((0, 73), (-24, 66), (24, 66), (-44, 46), (44, 46), (-55, 24), (55, 24), (-60, 6), (60, 6))]
                got[ground] = [lit, round(min(contrast(INK, p) for p in round_him), 1)]
                s.close()
            check(f"{name}: on a dark paper there is a light behind him, on no other; and his line is clear on every one", got["#0d0f14"][0] == 1 and all(v[0] == 0 for k, v in got.items() if k != "#0d0f14") and min(v[1] for v in got.values()) >= 3, json.dumps(got))

    @R.part(6)
    def clear_of_words():
        sizes = {"402": (402, 812), "375": (375, 667), "320": (320, 568), "393": (393, 760), "its side": (874, 402), "tablet": (1024, 1366), "small tablet": (744, 1133), "desk": (1280, 860), "low desk": (1280, 620)}
        for name, path in EDITORS:
            all_ = {}
            for k, (w, h) in sizes.items():
                touch = "desk" not in k
                s = all_[k] = opened(path, hold=False, viewport={"width": w, "height": h}, device_scale_factor=1, is_mobile=touch, has_touch=touch)
            settled(list(all_.values()), 1300)
            there, over = [], {}
            for k, s in all_.items():
                a = s.pg.evaluate(STAND)
                if a["him"]:
                    there.append(k)
                    x0, y0, x1, y1 = a["him"]
                    if any(r[2] > x0 and r[0] < x1 and r[3] > y0 and r[1] < y1 for r in a["words"]) or x0 < a["paper"][0] or x1 > a["paper"][2] or a["wide"]:
                        over[k] = a
                elif "blank.js" not in s.all:
                    over[k] = "never asked for"
                s.close()
            check(f"{name}: on nine sizes of screen he is clear of the words, or he isn't there", not over and {"402", "tablet", "desk"} <= set(there) and "its side" not in there, json.dumps({"there": there, "in the way": over}))
        got, open_ = {}, []
        for how, path, kw in (("a drawer open", "/skribl-pad", {}), ("the Pad turned over to its words", "/skribl-pad", {}), ("Flip turned over", "/flip", {}), ("the first-open hello", "/skribl-pad", {"more": "window.__skriblHelloForce = true;"}), ("the Home Screen's card", "/skribl-pad", {"user_agent": IPHONE}), ("Flip's first hint", "/flip", {"met": False}), ("the first visit's small drawing", "/skribl-pad?compose=1", {"more": "window.__skriblOnceForce = true;"}), ("nobody sitting there", "/skribl-pad", {"force": False}), ("nothing of it", "/skribl-pad", {})):
            more = {k: kw.pop(k) for k in ("force", "met", "more") if k in kw}
            s = opened(path, hold=False, **more, **{**PHONE, **kw})
            if how in ("the first-open hello", "the Home Screen's card"):
                assert till(s, "() => !!document.querySelector('#skriblHello.is-on, .hs-banner:not([hidden])')"), how + " never came"
            if how == "a drawer open":
                browsing.pad_drawer(s.pg, "photo")
            if "turned over" in how:
                s.pg.evaluate("() => skriblSide('bloob')")
                assert till(s, "() => document.body.classList.contains('on-bloob') && !SkriblSides.moving()"), "it never turned over"
            if "small drawing" in how:
                assert till(s, "() => !!document.querySelector('.canvas-empty-once.is-on')"), "the small drawing never came"
            s.pg.evaluate("() => MOVE()")
            open_.append((how, s))
        s = opened("/skribl-pad", hold=False)
        r = s.pg.evaluate(PAPER)
        finger(s, r[0] + 90, r[1] + 60)
        # (Kept by its own tab, which has gone; and the newest of the two finished with since: the other waits, over a paper with nothing on it.)
        assert till(s, "() => Object.keys(localStorage).some((k) => /autosave[^:]*$/.test(k))"), "it was never kept"
        s.pg.evaluate("() => { const k = Object.keys(localStorage).find((k) => /autosave[^:]*$/.test(k)); window.KEPT = [k, localStorage.getItem(k)]; }")
        kept = s.pg.evaluate("() => KEPT")
        s.pg.close()
        s.pg = s.ctx.new_page()
        s.pg.add_init_script("(() => { try { const [k, t] = %s; [k, k + ':owner', 'skribl.shape.v1.pad'].forEach((n) => localStorage.removeItem(n)); localStorage.setItem(k + ':waiting:another', JSON.stringify({ w: 'another', at: Date.now(), data: t })); } catch (e) {} })();" % json.dumps(kept))
        s.all = []
        s.pg.on("request", lambda q: s.all.append(q.url.split("?")[0].split("/")[-1]))
        s.pg.goto(BASE + "/skribl-pad")
        asked = till(s, "() => !!document.querySelector('.othertab:not([hidden])')")
        s.pg.evaluate("() => { window.STILL = true; MOVE(); }")
        open_.append(("another drawing waiting" if asked else "nothing was waiting", s))
        settled([s for _, s in open_], 1300)
        for how, s in open_:
            got[how] = ["blank.js" in s.all, s.pg.evaluate("() => !!document.querySelector('[data-him]')")]
            s.close()
        check("nor is he while a drawer is open, the paper is turned over to its words, another drawing is waiting, or a first visit's hello, hint, small drawing or Home Screen card is up; and a browser nobody is sitting at doesn't meet him", got.pop("nothing of it") == [True, True] and "another drawing waiting" in got and all(v == [True, False] for v in got.values()), json.dumps(got))

    @R.part(7)
    def still_or_none():
        for name, path in EDITORS:
            s = opened(path, **PHONE, reduced_motion="reduce")
            come(s)
            f = s.pg.evaluate(LOOK, [20, 90])
            ups, eyes = {x["up"] for x in f}, {tuple(x["eyes"] or ()) for x in f}
            r = s.pg.evaluate(PAPER)
            finger(s, r[0] + 90, r[1] + 60)
            after = s.pg.evaluate(LOOK, [0, 1])[0]
            check(f"{name}: with no motion wanted he is there, still, and then he isn't", len(ups) == 1 and 60 <= min(ups) <= 72 and len(eyes) == 1 and not after["box"], json.dumps([sorted(ups), after]))
            s.close()
            s = See(b, juno, before=lambda s: (s.ctx.add_init_script(MOVING % ("true", "true")), s.ctx.route("**/him.webp*", lambda r: r.abort())), **PHONE)
            s.pg.goto(BASE + path)
            s.pg.wait_for_function(waits.EDITOR_UP, polling=50)
            s.all = s.files
            s.pg.evaluate("() => { window.STILL = true; MOVE(); }")
            settled([s])
            r, got = s.pg.evaluate(PAPER), ["blank.js" in s.files, s.pg.evaluate("() => !!document.querySelector('[data-him]')")]
            finger(s, r[0] + 90, r[1] + 60)
            got.append(s.pg.evaluate(DRAWN))
            check(f"{name}: his picture never coming, the paper is as it always was, and draws", got == [True, False, 1], json.dumps(got))
            s.ctx.unroute_all(behavior="ignoreErrors")
            s.close()

    b.close()

R.end(8)
