#!/usr/bin/env python3
"""A flip's words on the back of its paper (FUTURE.md 6az, step 2; flip_bloob.js, and the page's own keeper of them, _skribl_bloob_keep.html): one Bloob for the whole flip.
The paper's back itself is one module for both editors (lib/bloobside.js), and verify_padbloob.py reads it, tool by tool; the typing is verify_bloob.py's.
Here is what is Flip's: its pages, its Play, its keys and modes, and every place it keeps a flip.

NOTHING ANYBODY WRITES THERE IS EVER LOST is what most of these rows are for, on a page whose own files for the words never came as on one that has them.

  1. two tabs on Flip's own page, and one (no button) in a post; their feet on the paper; both words readable on every paper; a line may begin right under one.
  2. the glide: THE PAGES GO WITH THE DRAWING, as far and as fast, and come back with it; the paper is the same size in the same place on both sides, the
     pages' own place under it empty; held at its first moment and its last it is the page at rest; with no motion wanted it is simply the other side.
  3. the pages are left as they are: a pointer on the words draws nothing, a key turns no page, copies none and is no tool's; each side has its own Undo.
  4. what has to end first does: a flip playing stops, and a loop sounding in the music drawer; a page's drawing being moved is where it was moved to; the color
     picker, a photo being placed and a page's menu are put away; and with something under a finger the paper is not turned over at all.
  5. kept on this device: typed, closed, come back to (on the side it was left on), with a line drawn and with none; every few seconds while somebody
     writes; rubbed out; and Clear all pages, which is about pages, leaves the words where they are.
  6. New takes both sides and its Undo brings both back, with a photo and with none; a file and a draft carry them; what is posted, and a page to draw a
     wrapping paper over, never do. ONLY WORDS: a small picture of them, and opened on them.
  7. another tab's flip with words, kept for later, is filed with them; one flip in two tabs, words in each.
  8. ANY OF THE FILES NOT COMING: the words kept are said again as they were at every save; the tab says it could not; and it comes when it can.
  9. Play is the words' on their side, though the flip has one page and nothing to play; and the flip's on its own.
 10. a phone: the bar away and the tabs seen while the keyboard is up; a drawer in the keyboard's place; each of the words' tools just where one of Flip's stands.
 11. the paper's own color and grain are the words' too, as painted, whatever becomes of them.
 12. the Studio: the words go there when the writing rests; a save says `null` where there are none; a piece released stays there with its words.
 13. after a post the copy with the words stays, and the sheet had said they stay with you. In a post's own Flip a draft's words are kept, and not posted.
 14. Make yours, from the words' own styles: to Your hand and back to the words, every one of them there.

FLIPBLOOB_ONLY=<n>[,<m>] runs those rows (calibration). FLIPBLOOB_ENGINE=webkit asks another engine (cal/lab-iphone-engine, harness/lab/pad).
"""
import gzip
import io
import json
import math
import os
import re
import struct
import sys
import tempfile
import wave

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assertions import make_check  # noqa: E402
import waits  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
    from PIL import Image, ImageChops
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence that a Bloob is kept with its flip.")
    raise SystemExit(77)

results = []
check = make_check(results, with_detail=True)
ONLY = {x.strip() for x in os.environ.get("FLIPBLOOB_ONLY", "").split(",") if x.strip()}


def part(n):
    """Run what follows, if it is asked for. What stops it is a red row of its own, and the others go on."""
    def run(f):
        if ONLY and str(n) not in ONLY:
            return
        try:
            f()
        except Exception as e:  # noqa: BLE001 -- said as a row
            check(f"part {n} came to its end", False, f"{type(e).__name__}: {e}"[:600])
    return run


FLIP = BASE + "/flip"
KEY = "skribl_flip_autosave_v1"
DESK = dict(viewport={"width": 1280, "height": 860}, device_scale_factor=1)
PHONE = dict(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True)
POEM = "Nobody asked her.\nShe came with the house"
SLOT = f"() => JSON.parse(localStorage.getItem('{KEY}') || 'null')"
WEBKIT = os.environ.get("FLIPBLOOB_ENGINE") == "webkit"
PNG = ("data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAoAAAAKCAYAAACNMs+9AAAAFUlEQVR42mNk+M9Qz0AEYBxVSF+FABJADveWkH6oAAAAAElFTkSuQmCC")


def song(seconds=6, rate=8000, f0=220.0):
    buf = io.BytesIO()
    w = wave.open(buf, "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
    w.writeframes(b"".join(struct.pack("<h", int(9000 * math.sin(2 * math.pi * f0 * i / rate))) for i in range(int(seconds * rate))))
    w.close()
    return dict(name="s.wav", mimeType="audio/wav", buffer=buf.getvalue())


def no_keeper(route):
    """An editor's page as it was just before it had a keeper of the words (_skribl_bloob_keep.html), its files the new ones: what somebody has who opens it
    in the moment Blooby is being updated."""
    a = route.fetch()
    out = re.sub(r"<script nonce=\"[^\"]*\">\s*window\.SkriblBloobKeep = .*?</script>", "", a.text(), flags=re.S)
    route.fulfill(status=a.status, headers={k: v for k, v in a.headers.items() if k.lower() not in ("content-encoding", "content-length")}, body=out)


def side(to):
    return f"() => !!window.SkriblSides && SkriblSides.side() === '{to}' && !SkriblSides.moving() && !document.querySelector('.mode-move')"


class Flip:
    """A Flip in a context of its own, or in one that is given (a page closed and come back to)."""
    def __init__(self, b, ctx=None, query="", before=None, **kw):
        self.ctx = ctx or b.new_context(**(kw or DESK))
        self.ctx.set_default_timeout(12000)
        self.ctx.set_default_navigation_timeout(60000)      # (a server just started reads its files through at the first asking)
        self.pg = self.ctx.new_page()
        self.errs = []
        self.pg.on("pageerror", lambda e: self.errs.append(str(e)[:200]))
        if before:
            before(self.pg)
        self.pg.goto(FLIP + query)
        waits.until(self.pg, "() => window.__skriblBoot && __skriblBoot.flip && !document.getElementById('modeTab').hidden", "Flip")
        self.pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")

    def line(self, x=.3, y=.4):
        r = self.pg.locator(".flip-wrap").bounding_box()      # (the paper's frame: what is on it may be on its way)
        m = self.pg.mouse
        m.move(r["x"] + r["width"] * x, r["y"] + r["height"] * y)
        m.down()
        for i in range(12):
            m.move(r["x"] + r["width"] * (x + .02 * i), r["y"] + r["height"] * (y + .01 * (i % 4)))
        m.up()

    def page(self, copy=True):
        self.pg.evaluate("(c) => addFrame(c)", copy)

    def turn(self, to="bloob"):
        self.pg.click(f'.mode-side[data-side="{to}"]')
        waits.until(self.pg, side(to), f"the {to} side")

    def write(self, text=POEM):
        self.pg.evaluate("() => SkriblSides.words.start()")
        self.pg.keyboard.type(text)

    def words(self):
        return self.pg.evaluate("() => { const b = bloob.kept(); return b && b.text; }")

    def flush(self):
        self.pg.evaluate("() => flushFlipDraft()")
        return self.pg.evaluate(SLOT)


def contrast(a, b):
    def lum(c):
        v = [x / 255 for x in c]
        v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
        return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)


rgb = lambda s: [float(v) for v in re.findall(r"[\d.]+", s or "")[:3]]  # noqa: E731
hexed = lambda g: [int(g[i:i + 2], 16) for i in (1, 3, 5)]  # noqa: E731
INK = "() => [frames.map((f) => f.strokes.length), idx, frames.length]"

with sync_playwright() as pw:
    b = getattr(pw, "webkit" if WEBKIT else "chromium").launch()

    @part(1)
    def _():
        p = Flip(b, **PHONE)
        TABS = """() => { const t = document.getElementById('modeTab'), f = document.querySelector('.flip-wrap').getBoundingClientRect(), s = [...t.querySelectorAll('.mode-side')], r = t.getBoundingClientRect();
          return { words: s.map((x) => x.textContent.trim()), pressed: s.map((x) => x.getAttribute('aria-pressed')), named: s.map((x) => x.getAttribute('aria-label')), wide: s.map((x) => x.getBoundingClientRect().width), tall: r.height, foot: r.bottom - f.top, mid: (r.left + r.right) / 2 - (f.left + f.right) / 2, whole: [f.left % 1, f.top % 1],
            ink: s.map((x) => getComputedStyle(x).color), paper: [getComputedStyle(s[0].querySelector('.ms-join')).fill, getComputedStyle(s[1].querySelector('.ms-body')).fill], bar: r.top - document.getElementById('postBtn').getBoundingClientRect().bottom }; }"""
        t = p.pg.evaluate(TABS)
        check("two tabs on Flip's own page, Flip the one that is up, each a button; one width, 28 tall, their feet on the paper's edge and the pair in its middle, clear of the bar's buttons, the paper on whole pixels",
              t["words"] == ["Flip", "Bloob"] and t["pressed"] == ["true", "false"] and t["named"][1].startswith("Bloob") and abs(t["wide"][0] - t["wide"][1]) < .01 and t["tall"] == 28 and abs(t["foot"]) < .02 and abs(t["mid"]) <= 1
              and t["whole"] == [0, 0] and t["bar"] >= 4, json.dumps(t))
        # Between the bar's buttons and the tabs: each button has the 44 it is owed, down to under its foot, and each tab has the rest, to 44 of its own and no more.
        BETWEEN = """() => { const at = (x, y) => document.elementFromPoint(x, y), out = { short: [], tabs: [], room: 0 }; let low = 0;
          for (const b of document.querySelectorAll('.header button, .header a[href]')) { const r = b.getBoundingClientRect(), x = r.left + r.width / 2, m = (r.top + r.bottom) / 2; if (!r.width) continue; low = Math.max(low, r.bottom, m + 22); if (b.disabled || !b.contains(at(x, m))) continue; if ([r.top + 1, r.bottom - 1, m + 21].some((y) => { const e = at(x, y); return e && e.closest('.mode-side'); })) out.short.push(b.id); }
          for (const t of document.querySelectorAll('.mode-side')) { const r = t.getBoundingClientRect(), x = r.left + r.width / 2; let n = 0; for (let y = r.bottom - .5; t.contains(at(x, y)) && n < 60; y--) n++; out.tabs.push(n); out.room = Math.min(44, 28 + Math.floor(r.top - low)); } return out; }"""
        got = []
        for w, h_, tall in ((402, 812, False), (390, 844, True), (375, 667, True), (1280, 860, False)):
            q = Flip(b, **(dict(PHONE, viewport={"width": w, "height": h_}) if w < 700 else DESK))
            q.pg.evaluate("(t) => { const s = FLIP_SIZES.find((q) => t ? q.h > q.w * 1.5 : q.w === q.h); applyCanvasSize(s.w, s.h); }", tall)
            q.line(); q.page(); q.line(.4, .5)
            q.pg.wait_for_timeout(400)
            got.append(q.pg.evaluate(BETWEEN))
            q.ctx.close()
        check("...over their heads they take what the bar's buttons leave, a whole finger's 44 over a square flip on a phone, and nothing of a button's own: Play, Post and the rest answer to under their feet (Post's was Bloob's, under a tall one)", all(not q["short"] and min(q["tabs"]) == max(q["tabs"]) and q["room"] - 1 <= q["tabs"][0] <= 45 for q in got) and got[0]["tabs"][0] >= 43, json.dumps(got))
        q = Flip(b, **dict(DESK, viewport={"width": 1440, "height": 900}))
        air = q.pg.evaluate(TABS)["bar"]
        check("...and on a desk, where the paper is as tall as its screen allows, they have air under the bar's buttons still", air >= 10, json.dumps(air))
        q.ctx.close()
        worst = []
        for g in ("#f6f2ea", "#0d0f14", "#ffffff", "#ff6f91", "#7c5cff", "#777777"):
            p.pg.evaluate("(v) => setBg(v)", g)
            p.pg.wait_for_timeout(90)
            q = p.pg.evaluate(TABS)
            worst.append((min(contrast(rgb(i), rgb(f)) for i, f in zip(q["ink"], q["paper"])), g, rgb(q["paper"][0]) == hexed(g)))
        check("...the one that is up wears the paper's color whatever it is, and both words read on it at 4.5 to 1 or more", all(w[0] >= 4.5 and w[2] for w in worst), json.dumps([[round(w[0], 2), w[1], w[2]] for w in worst]))
        p.pg.evaluate("() => setBg('#f6f2ea')")
        under = p.pg.locator('.mode-side[data-side="bloob"]').bounding_box()
        for d in (1, 3, 6):
            p.pg.mouse.move(under["x"] + 45, under["y"] + under["height"] + d)
            p.pg.mouse.down(); p.pg.mouse.move(under["x"] + 20, under["y"] + 90, steps=5); p.pg.mouse.up()
        drew = p.pg.evaluate("() => [frames[0].strokeGroups.length, document.querySelector('.mode-side.on').textContent.trim()]")
        check("...a line begun one, three and six pixels under the lilac tab is drawn, and nothing is turned over", drew == [3, "Flip"], json.dumps(drew))
        p.ctx.close()
        # As painted, down a column clear of each word: every line one row of the screen's own pixels, and the one that is up one piece with its paper (Flip's
        # edge is laid over its page, where the Pad's lies under).
        thin = []
        for scheme in ("light", "dark"):
            for dsf in (3, 2, 1):
                p = Flip(b, **dict(PHONE, device_scale_factor=dsf, color_scheme=scheme))
                waits.until(p.pg, "() => document.fonts.status === 'loaded' && getComputedStyle(document.getElementById('modeTab')).opacity === '1'", "the tabs at rest")
                p.pg.wait_for_timeout(400)
                at = p.pg.evaluate("() => [...document.querySelectorAll('.mode-side')].map((x) => { const r = x.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })")
                for k, (x, y, w, h) in enumerate(at):
                    im = Image.open(io.BytesIO(p.pg.screenshot(clip={"x": int(x + (27 if k == 0 else w - 24.1)), "y": y - 3, "width": 1, "height": h + 7}, scale="device"))).convert("RGB")
                    runs = []
                    for c in (im.getpixel((dsf // 2, i)) for i in range(im.height)):
                        if runs and max(abs(a - q) for a, q in zip(runs[-1][0], c)) <= 3:
                            runs[-1][1] += 1
                        else:
                            runs.append([c, 1])
                    n = [r[1] for r in runs]
                    light = round(1.1 * dsf)      # (which row its light lies on)
                    want = [3 * dsf, 1, (h + 4) * dsf - 1] if k == 0 else [v for v in (3 * dsf, 1, light - 1, 1, h * dsf - light - 2, 1, 1, 4 * dsf - 1) if v]
                    if n != want:
                        thin.append([scheme, dsf, k, n, want])
                p.ctx.close()
        check("...as painted, light and dark, at one, two and three of the screen's pixels: each line is one row of them (its edge, its light, its foot, the paper's), and under the edge of the one that is up there is nothing but its paper", not thin, json.dumps(thin))
        c = b.new_context(**DESK)
        g = c.new_page()
        g.goto(FLIP + "?compose=1")
        one = g.evaluate("() => { const t = document.getElementById('modeTab'); return [t.tagName, document.querySelectorAll('.mode-side').length, !!window.skriblSide, t.textContent.trim()]; }")
        c.close()
        check("...and in a post's Flip it is the one tab it was, with nothing to press", one == ["SPAN", 0, False, "FLIP"], json.dumps(one))

    # What is on its way, read on every frame: the tab, the drawing, the words' paper, and the pages under it.
    FILM = """(to) => new Promise((ok) => { const out = [], t = document.getElementById('modeTab'), s = document.querySelector('.strip-wrap'), at = () => { const m = t.querySelector('.mode-move'), l = document.getElementById('zoomLayer').getBoundingClientRect(), w = document.getElementById('bloobPaper'), q = w && !w.hidden ? w.getBoundingClientRect() : null, f = document.querySelector('.flip-wrap').getBoundingClientRect(), c = getComputedStyle(s);
        return [m ? m.getBoundingClientRect().left - t.getBoundingClientRect().left : null, l.left - f.left, q ? q.left - f.left : null, f.width, s.getBoundingClientRect().left - s.parentNode.getBoundingClientRect().left, c.visibility === 'hidden' ? 0 : +c.opacity]; };
        let n = 0; document.querySelector('.mode-side[data-side="' + to + '"]').click(); const go = (now) => { out.push([now, ...at()]); if (n++ < 400 && (!out.some((o) => o[1] != null) || t.querySelector('.mode-move'))) requestAnimationFrame(go); else ok(out); }; requestAnimationFrame(go); })"""
    BOXES = "() => ['.flip-wrap', '#pad', '.strip-wrap', '.flip-tools', '.header', '#modeTab'].map((s) => { const r = document.querySelector(s).getBoundingClientRect(); return [s, r.left, r.top, r.width, r.height]; })"

    @part(2)
    def _():
        said, places = [], []
        for kw in (DESK, PHONE):
            p = Flip(b, **kw)
            p.line(); p.page(); p.line(.4, .5)
            p.turn(); p.write(); p.turn("skribl")      # (its files in, its words there)
            p.pg.wait_for_timeout(500)
            was = p.pg.evaluate(BOXES)
            rest = was[2][1] - p.pg.evaluate("() => document.querySelector('.strip-wrap').parentNode.getBoundingClientRect().left")
            for to in ("bloob", "skribl"):
                film = p.pg.evaluate(FILM, to)
                move = [f for f in film if f[1] is not None]
                xs, way = [f[1] for f in move], 1 if to == "bloob" else -1
                far = abs(xs[-1] - xs[0]) or 1
                # (A step is judged for a frame of ordinary length, by the frames' own clock.)
                pace = max(((d[1] - a[1]) * way * 16.7 / max(16.7, d[0] - a[0]) for a, d in zip(move, move[1:])), default=0)
                both = max((abs((f[3] - f[2]) - f[4] * 1.04) for f in move if f[3] is not None), default=99)
                pages = max((abs((f[5] - rest) - f[2]) for f in move), default=99)
                fade = [f[6] for f in move]
                said.append(dict(to=to, frames=len(move), back=min((d - a) * way for a, d in zip(xs, xs[1:])), pace=round(pace / far, 3), apart=round(both, 1), pages=round(pages, 1), fade=[fade[0], fade[-1]], turns=all((a - d) * way >= -.001 for a, d in zip(fade, fade[1:]))))
                if to == "bloob":
                    there = p.pg.evaluate(BOXES)
                    aside = p.pg.evaluate("() => { const s = document.querySelector('.strip-wrap'), r = s.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return [getComputedStyle(s).visibility, s.inert, !!at && !!at.closest('.strip-wrap'), document.getElementById('zoomLayer').inert, document.getElementById('undo').inert, document.getElementById('bloobDock').inert]; }")
            waits.settle(p.pg, 400)
            home = p.pg.evaluate("() => { const s = document.querySelector('.strip-wrap'), r = s.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + 12); return [getComputedStyle(s).visibility, s.inert, !!at && !!at.closest('.strip-wrap'), document.getElementById('zoomLayer').inert, document.getElementById('undo').inert, document.getElementById('bloobDock').inert]; }")
            places.append([there == was, p.pg.evaluate(BOXES) == was, aside, home, p.errs])
            p.ctx.close()
        check("the glide, a desk and a phone, there and back: the paper's own tab goes from its word to the one pressed, never back and never more than a third of the way in one frame, the drawing and the words moving as one beside it",
              all(s["frames"] >= 8 and s["back"] >= -.6 and s["pace"] <= .34 and s["apart"] <= 3 for s in said), json.dumps(said))
        check("...and the pages go with the drawing, as far and as fast on every frame, fading all the way out and all the way back in",
              all(s["pages"] <= 3 and s["turns"] for s in said) and all(s["fade"][0] > .97 and s["fade"][1] < .03 for s in said if s["to"] == "bloob") and all(s["fade"][0] < .03 and s["fade"][1] > .97 for s in said if s["to"] == "skribl"), json.dumps([[s["to"], s["pages"], s["fade"], s["turns"]] for s in said]))
        check("...the paper is the same size in the same place on both sides, and so is all that stands round it: the pages' own place stays theirs, empty and out of reach, and they are in it again, to be pressed, with the drawing",
              all(q[0] and q[1] and q[2] == ["hidden", True, False, True, True, False] and q[3] == ["visible", False, True, False, False, True] and not q[4] for q in places), json.dumps(places))
        # Its first frame and its last, held, against the page at rest: the tabs, the paper and the pages, which nothing may leave behind.
        HELD = """(to) => { const later = window.setTimeout; window.setTimeout = (f, ms, ...a) => later(f, ms === 980 ? 6e4 : ms, ...a);      // (it lands by itself in a second: held, it waits)
            document.querySelector('.mode-side[data-side="' + to + '"]').click(); return new Promise((ok) => { const go = () => { const m = document.querySelector('.mode-move'); if (!m) return requestAnimationFrame(go); window.setTimeout = later; window.RUNS = document.getAnimations().filter((a) => a.effect.getTiming().duration === 480 && a.effect.getKeyframes().length > 20); hold(0).then(() => ok(RUNS.length)); }; go(); }); }"""
        off, bare = [], []
        for kw in (DESK, PHONE):
            p = Flip(b, **kw)
            p.line(); p.page(); p.line(.4, .5); p.turn(); p.write(); p.turn("skribl")
            p.pg.wait_for_timeout(2600)      # (what the save said has gone)
            p.pg.evaluate("() => { window.hold = (t) => { RUNS.forEach((a) => { a.pause(); a.currentTime = t; }); return new Promise((ok) => requestAnimationFrame(() => requestAnimationFrame(ok))); }; }")
            area = p.pg.evaluate("() => { const f = document.querySelector('.flip-wrap').getBoundingClientRect(), s = document.querySelector('.strip-wrap').getBoundingClientRect(); return { x: 0, y: f.top - 30, width: innerWidth, height: s.bottom - f.top + 32 }; }")
            f_ = p.pg.evaluate("() => { const f = document.querySelector('.flip-wrap').getBoundingClientRect(); return [f.left, f.width, f.height]; }")
            shot = lambda: Image.open(io.BytesIO(p.pg.screenshot(clip=area))).convert("RGB")  # noqa: B023, E731

            def apart(a, z):
                h = ImageChops.difference(a, z).convert("L").histogram()
                return [max(i for i, v in enumerate(h) if v), sum(h[25:])]
            for to in ("bloob", "skribl"):
                p.pg.mouse.move(5, 5)
                p.pg.wait_for_timeout(60)
                rest = shot()
                n = p.pg.evaluate(HELD, to)
                first = shot()
                # (Half way, a line across the paper over the ink on either side: where one has gone and the other has not come yet it is paper still.)
                p.pg.evaluate("() => hold(110)")
                mid, d_ = shot(), kw["device_scale_factor"]
                bare.append([kw is PHONE, to, sum(1 for x in range(int((f_[0] + 4) * d_), int((f_[0] + f_[1] - 4) * d_)) if max(abs(v - q) for v, q in zip(mid.getpixel((x, int((30 + f_[2] * .14) * d_))), hexed(p.pg.evaluate("() => bgColor")))) > 3)])
                p.pg.evaluate("() => hold(479.9)")
                last = shot()
                p.pg.evaluate("() => RUNS.forEach((a) => a.play())")
                waits.until(p.pg, side(to), "the landing")
                p.pg.evaluate("() => { if (document.activeElement) document.activeElement.blur(); }")
                p.pg.wait_for_timeout(450)
                off.append([kw is PHONE, to, n, apart(rest, first), apart(last, shot())])
            p.ctx.close()
        check("...held at its first moment the page is the page as it was, and at its last as it will rest, tabs, paper, ink and pages: nothing hops, and nothing is left behind", len(off) == 4 and all(o[2] >= 7 and o[3][1] < 200 and o[4][1] < 200 for o in off), json.dumps(off))
        check("...and half way, between the drawing and the words, there is paper all across", len(bare) == 4 and not any(n for _, _, n in bare), json.dumps(bare))
        p = Flip(b, reduced_motion="reduce", **DESK)
        p.line(); p.page()
        p.turn()
        at = p.pg.evaluate("() => [getComputedStyle(document.getElementById('zoomLayer')).visibility, getComputedStyle(document.querySelector('.strip-wrap')).visibility, document.getElementById('bloobPaper').hidden]")
        p.turn("skribl")
        end = p.pg.evaluate("() => [getComputedStyle(document.getElementById('zoomLayer')).visibility, getComputedStyle(document.querySelector('.strip-wrap')).visibility, document.getElementById('bloobPaper').hidden, document.querySelector('.strip-wrap').getAnimations().length]")
        check("...and for somebody who wants no motion it is simply the other side, there and back", at == ["hidden", "hidden", False] and end == ["visible", "visible", True, 0] and not p.errs, json.dumps([at, end, p.errs]))
        p.ctx.close()

    @part(3)
    def _():
        p = Flip(b)
        p.line(); p.page(); p.line(.4, .5); p.page(False)
        p.pg.evaluate("() => { go(1); setTool('pen'); }")
        STATE = "() => [idx, frames.length, frames.map((f) => f.strokes.length).join(), flipTool, document.getElementById('size').value, !!pageSpan(), !!(pageClip && pageClip.length), document.getElementById('gridBtn').getAttribute('aria-checked'), actionLog.length, playing]"
        was = p.pg.evaluate(STATE)
        p.turn()
        p.write("One two")
        r = p.pg.locator("#bloobPaper").bounding_box()
        p.pg.mouse.move(r["x"] + 80, r["y"] + r["height"] - 60)
        p.pg.mouse.down(); p.pg.mouse.move(r["x"] + 260, r["y"] + r["height"] - 90, steps=5); p.pg.mouse.up()
        rings = p.pg.evaluate("() => [toolBadge, eraserCursor, brushCursor, liquifyCursor].filter((e) => e.getClientRects().length && getComputedStyle(e).opacity !== '0').length")
        p.pg.evaluate("() => document.activeElement.blur()")
        waits.settle(p.pg, 400)
        seen = p.pg.evaluate("() => { const at = (e) => { const r = e.getBoundingClientRect(), q = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return q; }; const own = [...document.querySelectorAll('.bl-tool')].map((e) => { const q = at(e); return e.disabled || (!!q && e.contains(q)); }), its = [...document.querySelector('.flip-tools').children].filter((e) => e.id !== 'bloobDock' && e.getClientRects().length); return [own.every(Boolean), its.length > 3, its.every((e) => getComputedStyle(e).opacity === '0')]; }")
        check("on the words' side their own tools are the ones that are seen and pressed, and none of the drawing's", seen == [True, True, True], json.dumps(seen))
        moved = []      # (after each: a page to the right and one to the left again is the page it was)
        for k in ("e", "g", "[", "ArrowRight", "ArrowLeft", "Shift+ArrowRight", "Control+c", "Control+v", "Escape"):
            p.pg.keyboard.press(k)
            if p.pg.evaluate(STATE) != was:
                moved.append(k)
        quiet = p.pg.evaluate("() => { const c = document.getElementById('flipChip'); return !c.classList.contains('show') || !/cop|page/i.test(c.textContent); }")
        now = p.pg.evaluate(STATE)
        check("on the words' side a pointer draws nothing and shows no ring, and a key is no page's and no tool's (the arrows turn none, Shift and an arrow picks none, Copy and Paste take none, e, g and [ do nothing)", now == was and not moved and rings == 0 and quiet, json.dumps([was, now, moved, rings, quiet]))
        # With a sheet over the words the pages' keys are nobody's: Undo took a line off a page, behind them.
        p.pg.click("#moreBtn")
        waits.settle(p.pg, 500)
        for k in ("Control+z", "e", "g", "ArrowRight"):
            p.pg.keyboard.press(k)
        sheet = p.pg.evaluate("() => [!moreMenu.hidden, bloob.kept().text]") + [p.pg.evaluate(STATE) == was]
        p.pg.keyboard.press("Escape")
        waits.settle(p.pg, 500)
        sheet.append(p.words())      # (the browser's own Undo, which works on the words' field from anywhere, says so a moment later)
        check("...nor with the menu open over them: Undo takes nothing off a page behind nor a word of theirs, and no key picks a tool or turns a page", sheet == [True, "One two", True, "One two"], json.dumps(sheet))
        p.pg.focus("#blLineBtn"); p.pg.keyboard.press("Space")      # (a button come to by the keyboard keeps its Space)
        spaced = p.pg.evaluate("() => [SkriblSides.words.look().align, SkriblSides.words.isPlaying()]")
        p.pg.keyboard.press("Space"); p.pg.keyboard.press("Space")      # (round again, to the left)
        p.pg.evaluate("() => document.activeElement.blur()")
        check("...and Space on a button come to by the keyboard is that button's", spaced == ["center", False], json.dumps(spaced))
        for _ in range(3):
            p.pg.keyboard.press("Control+z")
        p.pg.keyboard.press("Control+z"); p.pg.keyboard.press("Control+z")
        gone = [p.words(), p.pg.evaluate(STATE) == was]
        p.pg.keyboard.press("Control+y"); p.pg.keyboard.press("Control+y")
        back = [p.words(), p.pg.evaluate(STATE) == was]
        p.turn("skribl")
        p.pg.keyboard.press("Control+z")
        undone = p.pg.evaluate("() => [actionLog.length, bloob.kept() && bloob.kept().text]")
        p.pg.keyboard.press("Control+y")
        p.pg.keyboard.press("ArrowLeft"); p.pg.wait_for_timeout(60)
        check("...Undo and Redo are the words' own there, and the pages' on theirs, each leaving the other as it was; and an arrow turns the page again", gone == [None, True] and back == ["One two", True] and undone == [was[8] - 1, "One two"] and p.pg.evaluate("() => idx") == 0 and not p.errs, json.dumps([gone, back, undone, p.errs]))
        # Flip tapped, and drawing at once: the first line is whole, from where the pen was put down, on the page that was left.
        r = p.pg.locator(".flip-wrap").bounding_box()
        at, late = p.pg.locator('.mode-side[data-side="skribl"]').bounding_box(), []
        n = p.pg.evaluate("() => frames[idx].strokeGroups.length")
        for wait in (0, 120, 300):
            p.turn()
            p.pg.mouse.click(at["x"] + at["width"] / 2, at["y"] + at["height"] / 2)
            p.pg.wait_for_timeout(wait)
            p.pg.mouse.move(r["x"] + r["width"] * .6, r["y"] + r["height"] * .7)
            p.pg.mouse.down()
            p.pg.mouse.move(r["x"] + r["width"] * .7, r["y"] + r["height"] * .72, steps=6)
            p.pg.mouse.up()
            late.append(p.pg.evaluate("() => { const f = frames[idx], q = f.strokes[f.strokes.length - f.strokeGroups[f.strokeGroups.length - 1]]; return [f.strokeGroups.length, +(q.x / CW).toFixed(2), +(q.y / CH).toFixed(2), SkriblSides.side(), document.getElementById('bloobPaper').hidden, getComputedStyle(document.querySelector('.strip-wrap')).visibility]; }"))
        check("Flip pressed and the pen put down at once, a moment later, and half way: each first line is there, from where it was begun, the drawing up and its pages under it", [x[0] for x in late] == [n + 1, n + 2, n + 3] and all(abs(x[1] - .6) < .02 and abs(x[2] - .7) < .02 and x[3:] == ["skribl", True, "visible"] for x in late) and not p.errs, json.dumps([n, late, p.errs]))
        # MAGNIFIED, and turned over: the magnifier's card belongs to the drawing. It is not on the words, nor where a press on them would meet it.
        p.pg.evaluate("() => { ZoomView.enable(); ZoomView.setPct(200); }")
        waits.settle(p.pg, 400)
        HUD = "() => { const h = document.getElementById('zoomHud'), r = h.getBoundingClientRect(), t = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return [r.width > 0, getComputedStyle(h).opacity, !!t && h.contains(t)]; }"
        card = [p.pg.evaluate(HUD)]
        for to in ("bloob", "skribl"):
            p.turn(to)
            waits.settle(p.pg, 400)
            card.append(p.pg.evaluate(HUD))
        check("magnified and turned over: its card is not on the words, nor in the way of a press on them, and is there again with the drawing", card == [[True, "1", True], [True, "0", False], [True, "1", True]], json.dumps(card))
        p.ctx.close()

    @part(4)
    def _():
        p = Flip(b)
        p.line(); p.page(); p.line(.4, .5); p.page(); p.line(.5, .6)
        p.pg.evaluate("() => { go(1); play(); }")
        waits.until(p.pg, "() => playing && idx !== 1", "it plays")
        p.turn()
        ended = p.pg.evaluate("() => [playing, idx, document.body.classList.contains('playing')]")
        p.turn("skribl")
        check("Bloob pressed while the flip plays: it stops, on the page it was left on", ended == [False, 1, False], json.dumps(ended))
        p.pg.evaluate("() => { setTool('artmove'); }")
        x0 = p.pg.evaluate("() => [moveMode, frames[1].strokes[0].x]")
        r = p.pg.locator(".flip-wrap").bounding_box()
        p.pg.mouse.move(r["x"] + 200, r["y"] + 200); p.pg.mouse.down(); p.pg.mouse.move(r["x"] + 260, r["y"] + 200, steps=4); p.pg.mouse.up()
        p.turn()
        moved = p.pg.evaluate("() => [moveMode, frames[1].strokes[0].x, (actionLog[actionLog.length - 1] || {}).type]")
        p.turn("skribl")
        check("...while a page's drawing is being moved: it is where it was moved to, one step for Undo", x0[0] is True and moved[0] is False and moved[1] - x0[1] > 20 and moved[2] == "move", json.dumps([x0, moved]))
        p.pg.evaluate("() => { document.getElementById('penToolBtn').click(); setPicking(true); setTune(true); }")
        pick = p.pg.evaluate("() => [picking, tuneIsOpen()]")
        p.turn()
        put = p.pg.evaluate("() => [picking, tuneIsOpen(), _flipDrawerCtl.current()]")
        p.turn("skribl")
        check("...and the color picker, Tune and an open drawer are put away", pick == [True, True] and put == [False, False, None], json.dumps([pick, put]))
        p.pg.evaluate("(u) => { setBgImage(u, null); }", PNG)
        waits.until(p.pg, "() => !!bgImage && !document.getElementById('photoRepositionBtn')?.disabled", "a photo")
        p.pg.evaluate("() => { repositionBtn.click(); openPageOps(document.querySelector('#strip .frame.on'), idx); }")
        placing = p.pg.evaluate("() => [reposMode, !!_opsMenu]")
        p.turn()
        placed = p.pg.evaluate("() => [reposMode, !!_opsMenu, repositionBtn.getAttribute('aria-pressed')]")
        p.turn("skribl")
        check("...and so are a photo being placed and a page's own menu", placing == [True, True] and placed == [False, False, "false"], json.dumps([placing, placed]))
        q = Flip(b)
        q.pg.evaluate("() => _flipDrawerCtl.open('music')")
        q.pg.set_input_files("#musicInput", song())
        waits.until(q.pg, "() => !!currentAudioBuffer", "a song")
        q.pg.wait_for_timeout(400)
        q.pg.click("#previewLoopBtn")
        waits.until(q.pg, "() => previewingLoop", "its loop", 5000)
        q.turn()
        check("...and a loop sounding in the music drawer stops, since there is nothing in view to stop it with", q.pg.evaluate("() => [previewingLoop, _waLoop.playing()]") == [False, False] and not q.errs, json.dumps(q.errs))
        q.ctx.close()
        # WITH SOMETHING UNDER A FINGER it is not turned over: the drag would go on with its paper gone from under it.
        still = []
        p.pg.evaluate("() => { photoZoom = 1.4; repositionBtn.click(); }")
        p.pg.mouse.move(r["x"] + r["width"] * .45, r["y"] + r["height"] * .45); p.pg.mouse.down(); p.pg.mouse.move(r["x"] + r["width"] * .5, r["y"] + r["height"] * .5, steps=3)
        p.pg.evaluate("() => skriblSide('bloob')")
        still.append(["a photo", p.pg.evaluate("() => [SkriblSides.side(), SkriblSides.moving()]")])
        p.pg.mouse.up()
        p.pg.evaluate("() => { repositionBtn.click(); }")
        for tool in ("pen", "eraser", "liquify", "smudge", "blur", "select", "reveal", "artmove"):
            p.pg.evaluate("(t) => { setTool(t); }", tool)
            p.pg.mouse.move(r["x"] + r["width"] * .45, r["y"] + r["height"] * .45); p.pg.mouse.down(); p.pg.mouse.move(r["x"] + r["width"] * .5, r["y"] + r["height"] * .5, steps=3)
            p.pg.evaluate("() => skriblSide('bloob')")
            p.pg.wait_for_timeout(40)
            here = p.pg.evaluate("() => [SkriblSides.side(), SkriblSides.moving()]")
            p.pg.mouse.up()
            still.append([tool, here])
            if tool == "artmove":
                p.pg.evaluate("() => commitMove()")
        p.pg.evaluate("() => { setTool('pen'); pinching = true; skriblSide('bloob'); }")
        still.append(["two fingers", p.pg.evaluate("() => { const s = [SkriblSides.side(), SkriblSides.moving()]; pinching = false; return s; }")])
        check("...with a line, a rub, a pick, a pull or a pinch under a finger the paper is not turned over", all(s[1] == ["skribl", False] for s in still), json.dumps(still))
        p.turn()
        check("...and once it is lifted, it is", p.pg.evaluate("() => SkriblSides.side()") == "bloob" and not p.errs, json.dumps(p.errs))
        p.ctx.close()

    @part(5)
    def _():
        for drawn in (True, False):
            p = Flip(b)
            if drawn:
                p.line(); p.page(); p.line(.4, .5)
            else:
                p.pg.evaluate("() => { setBg('#ffe3ec'); applyCanvasSize(FLIP_SIZES[2].w, FLIP_SIZES[2].h); }")      # (a paper and a shape of its own)
            p.turn()
            p.write()
            born, paper, shape = p.pg.evaluate("() => [bloob.kept().at, bgColor, CW + 'x' + CH]")
            p.pg.close()      # (closed at once, no pause for a save)
            q = Flip(b, ctx=p.ctx)
            waits.until(q.pg, side("bloob"), "the words again")
            now = q.pg.evaluate("() => [bloob.kept().text, bloob.kept().at, SkriblSides.words.field.value, frames.map((f) => f.strokeGroups.length), SkriblSides.side(), bgColor, CW + 'x' + CH]")
            check(f"typed and closed at once, all of it is there again, on the side it was left on: {'words and two pages' if drawn else 'words alone, before a line is drawn, on the paper and in the shape they were begun on'}", now == [POEM, born, POEM, [1, 2] if drawn else [0], "bloob", paper, shape] and not q.errs, json.dumps([now, paper, shape, q.errs]))
            if drawn:
                left_on = q.pg.evaluate(SLOT)
                c = b.new_context(**DESK)
                c.add_init_script("if (!localStorage.getItem('put')) { localStorage.setItem('put', '1'); localStorage.setItem('" + KEY + "', " + json.dumps(json.dumps(left_on)) + "); }")
                o = Flip(b, ctx=c, query="?post=1")
                o.pg.wait_for_timeout(1200)
                check("...but where the page was opened for something else, as its address says (to post it), it is met on its pages, the words kept", left_on["side"] == "bloob" and o.pg.evaluate("() => document.body.classList.contains('on-bloob')") is False and o.words() == POEM and not o.errs, json.dumps([left_on.get("side"), o.words(), o.errs]))
                c.close()
            q.turn("skribl")
            q.pg.close()
            q = Flip(b, ctx=p.ctx)
            q.pg.wait_for_timeout(500)
            check("...left on the pages, it is come back to there, the words behind them", q.pg.evaluate("() => document.querySelector('.mode-side.on').textContent.trim()") == "Flip" and q.words() == POEM, json.dumps(q.words()))
            if drawn:
                q.pg.evaluate("() => { clearAllPages(); }")
                swept = q.pg.evaluate("() => [frames.length, frames[0].strokes.length, bloob.kept() && bloob.kept().text]")
                q.turn(); q.write(", and stayed")
                q.pg.evaluate("() => restoreClear()")
                again = q.pg.evaluate("() => [frames.length, frames[0].strokes.length > 0, bloob.kept() && bloob.kept().text]")
                check("Clear all pages is about pages: the words stay; and its way back, words written since or not, brings the pages and leaves the words as they stand", swept == [1, 0, POEM] and again == [2, True, POEM + ", and stayed"], json.dumps([swept, again]))
            if q.pg.evaluate("() => !window.SkriblSides || SkriblSides.side() !== 'bloob'"):
                q.turn()
            q.write("")
            if drawn:
                q.pg.keyboard.press("Control+a"); q.pg.keyboard.press("Backspace")
                q.pg.evaluate("() => { window.N = 0; const t = setInterval(() => { const f = SkriblSides.words.field; f.focus(); document.execCommand('insertText', false, 'word '[N % 5]); if (++N > 60) clearInterval(t); }, 100); }")
                waits.until(q.pg, "() => window.N > 55", "a while of writing")
                on = q.pg.evaluate(SLOT)
                check("...and somebody writing without a pause has it kept every few seconds all the same", on and (on.get("bloob") or {}).get("text", "").startswith("word word word "), json.dumps(on and on.get("bloob")))
            q.pg.keyboard.press("Control+a"); q.pg.keyboard.press("Backspace")
            left = q.flush()
            check("...rubbed out, they are gone from the copy too" + ("" if drawn else ", and a flip with nothing on either side keeps no copy"), (left is None if not drawn else left and left.get("bloob") is None), json.dumps(left and left.get("bloob")))
            p.ctx.close()

    @part(6)
    def _():
        # New, with a photo behind the pages (its way back is the whole flip) and with none (its pages alone).
        for photo in (True, False):
            p = Flip(b)
            p.line(); p.page()
            if photo:
                p.pg.evaluate("(u) => setBgImage(u, null)", PNG)
            p.turn(); p.write()
            kept = p.pg.evaluate("() => bloob.kept()")
            p.pg.evaluate("() => newSkriblWithUndo()")
            waits.until(p.pg, side("skribl"), "the new one")
            new = p.pg.evaluate("() => [bloob.kept(), frames.length, frames[0].strokes.length, SkriblSides.words.field.value, SkriblSides.words.can().undo]")
            p.pg.click("#flipChip .toast-action")
            waits.until(p.pg, "() => bloob.kept()", "Undo", 5000)
            got = p.pg.evaluate("() => [bloob.kept(), frames.length, frames[0].strokes.length > 0, !!bgImage, SkriblSides.words.field.value]")
            check(f"New takes both sides and leaves nothing of the old words' Undo; its own Undo brings both back{', the photo too' if photo else ''}", new == [None, 1, 0, "", False] and got == [kept, 2, True, photo, POEM] and not p.errs, json.dumps([new, got, p.errs]))
            if not photo:
                p.pg.evaluate("() => newSkriblWithUndo()")
                waits.until(p.pg, side("skribl"), "the new one")
                p.turn(); p.write("New words")
                gone = p.pg.evaluate("() => [restoreClear(), bloob.kept().text]")
                check("...and words written in the new one are never written over by the way back, as a line drawn there is not", gone == [False, "New words"], json.dumps(gone))
            p.ctx.close()
        SHEET = "Object.defineProperty(window, 'SkriblPostSheet', { configurable: true, set(v) { const a = v.attach; v.attach = (o) => { window.SHEET = o; return a.call(v, o); }; Object.defineProperty(window, 'SkriblPostSheet', { value: v, writable: true, configurable: true }); } });"
        p = Flip(b, before=lambda g: g.add_init_script(SHEET))
        p.line(); p.page(); p.line(.4, .5); p.turn(); p.write()
        kept = p.pg.evaluate("() => bloob.kept()")
        out = p.pg.evaluate("() => ({ file: serializeFlip().bloob, slot: flipCopy().bloob, up: flipCopy().side, filed: 'side' in serializeFlip(), post: 'bloob' in buildSharePayload(), under: 'bloob' in SHEET.under(), all: JSON.stringify([buildSharePayload(), SHEET.under()]).includes('Nobody asked') })")
        check("a file and this device's copy have the words, as typed and as they look, and the copy which side was up; what is posted, and the page a wrapping paper is drawn over, say nothing of them",
              out == {"file": kept, "slot": kept, "up": "bloob", "filed": False, "post": False, "under": False, "all": False}, json.dumps(out)[:900])
        with p.pg.expect_download() as d:
            p.pg.evaluate("() => saveDraft()")
        f = os.path.join(tempfile.mkdtemp(), "a.skribl")
        d.value.save_as(f)
        p.ctx.close()
        p = Flip(b)
        p.line(.5, .6)
        p.turn(); p.write("Others")
        p.pg.set_input_files("#draftInput", f)
        waits.until(p.pg, "() => bloob.kept() && bloob.kept().text !== 'Others'", "the file")
        waits.until(p.pg, side("skribl"), "its pages")
        check("Save as a file, opened somewhere else over a flip with words of its own: this one's come with it, the pages up", p.pg.evaluate("() => [bloob.kept(), SkriblSides.words.field.value, SkriblSides.side(), frames.length]") == [kept, POEM, "skribl", 2], json.dumps(p.words()))
        bad = os.path.join(tempfile.mkdtemp(), "bad.skribl")
        with open(bad, "w", encoding="utf-8") as h:      # (a flip's file whose second page will not read)
            json.dump({"schemaVersion": 2, "playbackMode": "flip", "fps": 12, "bloob": {"v": 1, "at": 3, "text": "Not mine", "look": {}}, "frames": [{"strokes": [], "strokeGroups": []}, None]}, h)
        p.pg.set_input_files("#draftInput", bad)
        waits.until(p.pg, "() => /read|valid/i.test(document.getElementById('flipChip').textContent)", "it is refused")
        p.pg.wait_for_timeout(300)
        check("...one that will not go in leaves the flip that was there with its own words", p.pg.evaluate("() => [bloob.kept() && bloob.kept().text, frames.length]") == [POEM, 2] and not p.errs, json.dumps([p.pg.evaluate("() => [bloob.kept(), frames.length, document.getElementById('flipChip').textContent]"), p.errs]))
        # Drafts, on this browser: saved, a new one over it, and this one again; unchanged is unchanged.
        p.pg.evaluate("() => SkriblSavedDrafts.save()")
        waits.until(p.pg, "() => SkriblSavedDrafts.current()", "the draft")
        one = p.pg.evaluate("() => SkriblSavedDrafts.current()")
        same = p.pg.evaluate("() => SkriblSavedDrafts.unchanged()")
        check("a flip that is drawn on is known in the drafts by its own page, whatever its words say", p.pg.evaluate("() => [bloob.kept().text.length > 0, bloob.small()]") == [True, None], json.dumps(p.pg.evaluate("() => String(bloob.small())")))
        p.turn(); p.write("!")
        differs = p.pg.evaluate("() => SkriblSavedDrafts.unchanged()")
        p.pg.evaluate("() => newSkriblWithUndo()")
        p.line(.2, .2)
        p.pg.goto(FLIP + "?draft=" + one)
        waits.until(p.pg, "() => document.querySelector('.sdrafts-ask') || (typeof bloob !== 'undefined' && bloob.kept() && bloob.kept().text)", "the draft again")
        p.pg.evaluate("() => { const q = document.querySelector('.sdrafts-ask .othertab-open'); if (q) q.click(); }")
        waits.until(p.pg, "() => bloob.kept()", "its words")
        check("a draft keeps them, opened again it has them, and a letter more is a change to it", same is True and differs is False and p.words() == POEM and not p.errs, json.dumps([same, differs, p.words(), p.errs]))
        p.ctx.close()
        # ONLY WORDS, kept before a line is drawn: a small picture of them, and opened on them however it is come to; and a flip drawn on is met on its pages.
        o = Flip(b)
        o.line()
        o.pg.evaluate("() => SkriblSavedDrafts.save()")
        waits.until(o.pg, "() => SkriblSavedDrafts.current()", "a flip's draft")
        lines = o.pg.evaluate("() => SkriblSavedDrafts.current()")
        o.pg.evaluate("() => newSkriblWithUndo()")
        waits.until(o.pg, "() => !SkriblSavedDrafts.current() && !frames[0].strokes.length", "a new one")
        has = [o.pg.evaluate("() => SkriblSavedDrafts.keepSelf && true")]
        o.turn(); o.write("Only words")
        o.pg.evaluate("() => SkriblSavedDrafts.save()")
        waits.until(o.pg, "() => SkriblSavedDrafts.current()", "the draft")
        only = o.pg.evaluate("() => SkriblSavedDrafts.current()")
        pic = o.pg.evaluate("""async () => { const r = await SkriblDraftStore.get('saved:' + SkriblSavedDrafts.current()), i = new Image(); i.src = r.thumbnail; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height;
          const x = c.getContext('2d'); x.drawImage(i, 0, 0); const d = x.getImageData(0, 0, c.width, c.height).data; let n = 0; for (let k = 0; k < d.length; k += 4) if (d[k] < 130) n++; return [c.width, c.height, n]; }""")
        up = "() => [window.SkriblSides ? SkriblSides.side() : 'skribl', bloob.kept() && bloob.kept().text]"
        o.pg.evaluate("() => newSkriblWithUndo()")
        waits.until(o.pg, side("skribl"), "a new one")
        o.pg.click("#flipChip .toast-action")
        waits.until(o.pg, side("bloob"), "Undo, and its words", 6000)
        came = [o.pg.evaluate(up)]
        # New, from its own page in the menu, with nothing but words: it is work, and New takes it, with its way back.
        o.pg.click("#moreBtn")
        o.pg.wait_for_timeout(350)
        o.pg.click("#menuNewTile")
        o.pg.wait_for_timeout(350)
        o.pg.click("#miClearAll")
        waits.until(o.pg, side("skribl"), "a new one, from the menu", 6000)
        menu = o.pg.evaluate("() => [bloob.kept(), document.getElementById('flipChip').textContent]")
        check("New from the menu with only words written takes them, and offers its way back (it is no \"fresh one\")", menu[0] is None and "Undo" in menu[1], json.dumps(menu))
        # A photo behind the pages is something to be met on: words with it, and no line, open on the pages.
        pic2 = o.pg.evaluate("(u) => { applyFlipDraftObject({ schemaVersion: 2, playbackMode: 'flip', fps: 12, canvasSize: { cssWidth: 816, cssHeight: 612 }, frames: [{ strokes: [], strokeGroups: [], background: '#f6f2ea' }], bgImage: u, photo: { fit: 'cover', name: 'a.png' }, bloob: { v: 1, at: 9, text: 'Behind a photo', look: {} } }); return new Promise((ok) => setTimeout(() => ok([SkriblSides.side(), bloob.kept().text]), 900)); }", PNG)
        check("...and words with a photo and no line are met on the photo", pic2 == ["skribl", "Behind a photo"], json.dumps(pic2))
        for first in ("a drawing", "nothing"):
            o.pg.evaluate("() => newSkriblWithUndo()")
            waits.until(o.pg, "() => !bloob.kept()", "a new one")
            if first == "a drawing":
                waits.until(o.pg, side("skribl"), "its pages")
                o.line()
            o.flush()
            o.pg.goto(FLIP + "?draft=" + only)
            waits.until(o.pg, "() => document.querySelector('.sdrafts-ask') || (window.SkriblSides && SkriblSides.side() === 'bloob')", "it opens", 6000)
            o.pg.evaluate("() => { const q = document.querySelector('.sdrafts-ask .othertab-open'); if (q) q.click(); }")
            waits.until(o.pg, side("bloob"), "on its words", 6000)
            came.append(o.pg.evaluate(up))
        # ...and pressed again in the Studio with this device's own copy being it already, left on its empty pages: nothing is brought, and it is still only words.
        o.turn("skribl"); o.flush()
        o.pg.goto(FLIP + "?draft=" + only)
        waits.until(o.pg, side("bloob"), "on its words again", 6000)
        came.append(o.pg.evaluate(up))
        o.pg.goto(FLIP + "?draft=" + lines)
        waits.until(o.pg, "() => document.querySelector('.sdrafts-ask') || (window.frames && frames[0] && frames[0].strokes && frames[0].strokes.length)", "the drawn one")
        o.pg.evaluate("() => { const q = document.querySelector('.sdrafts-ask .othertab-open'); if (q) q.click(); }")
        waits.until(o.pg, "() => frames[0].strokes.length", "its line")
        o.pg.wait_for_timeout(900)
        drawn = o.pg.evaluate("() => [window.SkriblSides ? SkriblSides.side() : 'skribl', frames[0].strokes.length > 0]")
        check("only words, and nothing drawn: a draft of them has a small picture of them, not of a blank page, and it opens on them, from New's Undo, over a flip, over nothing and over its own copy here; one that is drawn on is met on its pages",
              pic[2] > 60 and came == [["bloob", "Only words"]] * 4 and drawn == ["skribl", True] and not o.errs, json.dumps([pic, came, drawn, o.errs, has]))
        o.ctx.close()

    @part(7)
    def _():
        p = Flip(b)
        p.line(); p.turn(); p.write("Mine and more"); p.flush()
        # (Left waiting as another tab leaves one: lib/othertab.js, `<key>:waiting:<writer>`.)
        p.pg.evaluate("(k) => { const t = localStorage.getItem(k); newSkriblWithUndo(); flushFlipDraft(); localStorage.setItem(k + ':waiting:another', JSON.stringify({ w: 'another', at: Date.now(), data: t })); }", KEY)
        waits.until(p.pg, side("skribl"), "a new one")
        p.line(.5, .5)
        p.flush()
        p.pg.goto("about:blank")
        r = Flip(b, ctx=p.ctx)
        waits.until(r.pg, "() => document.querySelector('.othertab:not([hidden]) .othertab-later')", "the other tab's flip, offered")
        r.pg.click(".othertab:not([hidden]) .othertab-later")
        waits.until(r.pg, "async () => (await SkriblSavedDrafts.list()).length > 0", "it is filed")
        got = r.pg.evaluate("async () => { const out = [bloob.kept(), frames[0].strokes.length > 0]; for (const i of await SkriblSavedDrafts.list()) { const d = await SkriblDraftStore.get('saved:' + i.id); out.push(d.payload.bloob && d.payload.bloob.text); } return out; }")
        check("another tab's flip kept for later is filed with its words, and the one that is open has none of them", got == [None, True, "Mine and more"], json.dumps(got))
        p.ctx.close()
        # ONLY WORDS ON THE PAGE, and another tab's flip opened over them: they are kept in Drafts first, as a drawn one is.
        p = Flip(b)
        p.turn(); p.write("Only these"); p.flush()
        p.pg.evaluate("(k) => { const d = JSON.parse(localStorage.getItem(k)); delete d.bloob; delete d.side; d.frames = [{ strokes: [{ x: 9, y: 9, color: '#7c5cff', size: 6, t: 0, start: true }, { x: 90, y: 90, color: '#7c5cff', size: 6, t: 9 }], strokeGroups: [2], background: '#f6f2ea' }]; localStorage.setItem(k + ':waiting:another', JSON.stringify({ w: 'another', at: Date.now(), data: JSON.stringify(d) })); }", KEY)
        p.pg.close()
        r = Flip(b, ctx=p.ctx)
        waits.until(r.pg, "() => document.querySelector('.othertab:not([hidden]) .othertab-open')", "the other tab's flip, offered")
        r.pg.click(".othertab:not([hidden]) .othertab-open")
        waits.until(r.pg, "() => window.__skriblBoot && __skriblBoot.flip && frames[0].strokes.length && !bloob.kept()", "it is open")
        kept_ = r.pg.evaluate("async () => { const out = []; for (const i of await SkriblSavedDrafts.list()) { const d = await SkriblDraftStore.get('saved:' + i.id); out.push(d.payload.bloob && d.payload.bloob.text); } return out; }")
        waiting = r.pg.evaluate("(K) => Object.keys(localStorage).filter((k) => k.startsWith(K + ':waiting:')).map((k) => (JSON.parse(JSON.parse(localStorage.getItem(k)).data).bloob || {}).text)", KEY)
        check("only words on the page, and another tab's flip opened over them: the words are kept first", "Only these" in kept_ + waiting, json.dumps([kept_, waiting]))
        p.ctx.close()
        for how in ("typed in both", "typed in one, and a new flip begun in the other"):
            p = Flip(b)
            p.line(); p.turn(); p.write("Mine"); p.flush()
            q = Flip(b, ctx=p.ctx)
            waits.until(q.pg, side("bloob"), "the same flip, on its words")
            q.pg.wait_for_timeout(300)
            p.write(" one")
            if how == "typed in both":
                p.flush()
                q.write(" two"); q.flush()
                want = ["Mine one", "Mine two"]
            else:
                q.pg.evaluate("() => { newSkriblWithUndo(); flushFlipDraft(); }")
                waits.until(q.pg, side("skribl"), "a new one")
                q.line(.5, .5); q.flush()
                want = ["Mine one"]
            p.pg.close(); q.pg.close()
            r = Flip(b, ctx=p.ctx)
            r.pg.wait_for_timeout(500)
            got = r.pg.evaluate("(K) => Object.keys(localStorage).filter((k) => k === K || k.startsWith(K + ':waiting:')).map((k) => { const v = JSON.parse(localStorage.getItem(k)), d = k.includes(':waiting:') ? JSON.parse(v.data) : v; return d.bloob ? d.bloob.text : null; }).filter(Boolean).sort()", KEY)
            check(f"one flip open in two tabs, words {how}: nothing that was typed is dropped as a copy too many", [w for w in want if w in got] == want, json.dumps(got))
            p.ctx.close()

    @part(8)
    def _():
        WORDS = {"v": 1, "at": 5, "text": "Kept all the same", "look": {"style": "print", "size": .07, "weight": 6, "speed": 3, "ink": "#0078bf", "align": "right", "his": {"line": None, "edge": None}, "rim": {"line": 3, "edge": "#ff48b0"}, "from": "a page to come"}}
        lost = []
        for name in ("bloob.css", "lib/bloob.js", "lib/bloobside.js", "flip_bloob.js", "lib/textlook.js"):
            stop = [True]
            c = b.new_context(**DESK)
            c.route("**/static/skribl/" + name + "*", lambda r, _q=None, stop=stop: r.abort() if stop[0] else r.continue_())
            c.add_init_script("if (!localStorage.getItem('put')) { localStorage.setItem('put', '1'); localStorage.setItem('" + KEY + "', JSON.stringify({ schemaVersion: 2, version: 2, playbackMode: 'flip', fps: 12, savedAt: new Date().toISOString(), canvasSize: { cssWidth: 816, cssHeight: 612, dpr: 1 }, frames: [{ strokes: [], strokeGroups: [], background: '#f6f2ea' }], bloob: " + json.dumps(WORDS) + " })); }")
            p = Flip(b, ctx=c)
            p.line()
            one = p.flush()["bloob"]
            p.pg.click('.mode-side[data-side="bloob"]')
            waits.until(p.pg, "() => { const t = document.getElementById('flipChip'); return t.classList.contains('show') && /Bloob/.test(t.textContent); }", "it is said", 5000)
            up = p.pg.evaluate("() => [document.querySelector('.mode-side.on').textContent.trim(), document.body.classList.contains('on-bloob'), document.getElementById('flipChip').textContent]")
            p.line(.4, .6)
            p.pg.close()
            p = Flip(b, ctx=c)
            two = p.pg.evaluate(SLOT)["bloob"]
            p.pg.click('.mode-side[data-side="bloob"]')
            waits.until(p.pg, "() => /Bloob/.test(document.getElementById('flipChip').textContent)", "said again", 5000)
            stop[0] = False
            p.turn()      # (the same page, asked again)
            here = p.pg.evaluate("() => window.SkriblSides ? [SkriblSides.words.field.value, frames[0].strokeGroups.length, SkriblSides.words.look().align, bloob.kept().look.from] : null")
            if not (one == two == WORDS and up == ["Flip", False, "Your Bloob didn\u2019t reach us. Check your connection and try again."] and here == [WORDS["text"], 2, "right", "a page to come"] and not p.errs):
                lost.append([name, one == WORDS, two == WORDS, up, here, p.errs])
            c.close()
        check("each of the five files that bring the words' side held back in turn: the flip goes on, the words it had are said again at every save just as they were, the tab says it could not come, and the next press brings it when it can", not lost, json.dumps(lost)[:900])
        c = b.new_context(**DESK)
        c.route(FLIP, no_keeper)
        c.add_init_script("if (!localStorage.getItem('put')) { localStorage.setItem('put', '1'); localStorage.setItem('" + KEY + "', JSON.stringify({ schemaVersion: 2, version: 2, playbackMode: 'flip', fps: 12, savedAt: new Date().toISOString(), canvasSize: { cssWidth: 816, cssHeight: 612, dpr: 1 }, frames: [{ strokes: [], strokeGroups: [], background: '#f6f2ea' }], bloob: " + json.dumps(WORDS) + " })); }")
        p = Flip(b, ctx=c)
        p.line()
        one = [p.pg.evaluate("() => typeof SkriblBloobKeep"), p.flush()]
        p.pg.close()
        p = Flip(b, ctx=c)
        two = [p.pg.evaluate("() => frames[0].strokes.length > 0"), p.pg.evaluate(SLOT)["bloob"]]
        p.turn(); p.write(" and more")
        more = p.flush()["bloob"]["text"]
        check("a page from just before there was a keeper of the words, its files the new ones already: the flip is kept and comes back, the words it had are said again just as they were, and what is typed there is kept",
              one[0] == "undefined" and one[1]["bloob"] == WORDS and two == [True, WORDS] and more == WORDS["text"] + " and more" and not p.errs, json.dumps([one[0], one[1].get("bloob"), two, more, p.errs])[:900])
        c.close()

    @part(9)
    def _():
        p = Flip(b)
        p.line()
        PLAY = "() => { const w = document.getElementById('flipPlayWrap'), v = document.getElementById('play'); return [w.getClientRects().length, v.disabled, v.getAttribute('aria-label')]; }"
        one = p.pg.evaluate(PLAY)
        p.turn()
        none = p.pg.evaluate("() => document.getElementById('flipPlayWrap').getClientRects().length")
        p.write("One two three four five")
        p.pg.wait_for_timeout(420)
        there = p.pg.evaluate("() => [document.querySelector('.bl-time').textContent, Math.round(SkriblSides.words.length() / 1000), document.getElementById('flipDuration').getClientRects().length]")
        face = p.pg.evaluate(PLAY)
        p.pg.click("#play")
        on = p.pg.evaluate("() => [SkriblSides.words.isPlaying(), playing, document.getElementById('play').getAttribute('aria-label')]")
        p.pg.click("#play")
        off = p.pg.evaluate("() => [SkriblSides.words.isPlaying(), document.getElementById('play').getAttribute('aria-label')]")
        check("a flip of one page has no Play; on the words' side the bar's Play is there as soon as there is a word, with how long they take; it writes them out and stops them, and the flip does not play",
              one[0] == 0 and none == 0 and face == [1, False, "Play"] and there[0] == f"0:{there[1]:02d}" and there[1] > 0 and there[2] == 0 and on == [True, False, "Stop"] and off == [False, "Play"], json.dumps([one, none, face, there, on, off]))
        p.pg.evaluate("() => { document.activeElement.blur(); setFlipRate(4); }")
        p.pg.keyboard.press("Space")
        a = p.pg.evaluate("() => [SkriblSides.words.isPlaying(), playing]")
        t0 = p.pg.evaluate("() => performance.now()")
        waits.until(p.pg, "() => !SkriblSides.words.isPlaying()", "it ends", 30000)
        took = p.pg.evaluate("(t) => (performance.now() - t) / SkriblSides.words.length()", t0)
        check("...Space plays them too, at the speed picked for watching the pages (4 times)", a == [True, False] and .18 < took < .42, json.dumps([a, took]))
        p.pg.evaluate("() => { document.getElementById('flipChip').textContent = ''; window.WAS = bloob.kept(); SkriblSides.words.start(); document.execCommand('selectAll'); document.execCommand('insertText', false, 'and so on '.repeat(700)); }")
        p.pg.wait_for_timeout(200)
        full = p.pg.evaluate("() => [bloob.kept().text.length, document.getElementById('flipChip').textContent]")
        check("a paste longer than the paper holds is cut where a phone cuts it, and it is said", full == [5000, "A Bloob holds 5,000 letters, and this one is full."], json.dumps(full))
        p.pg.evaluate("() => bloob.laid(WAS)")
        waits.until(p.pg, side("skribl"), "the pages"); p.turn(); p.pg.wait_for_timeout(300)
        p.pg.click("#play")
        p.turn("skribl")
        gone = p.pg.evaluate("() => [SkriblSides.words.isPlaying(), document.getElementById('flipPlayWrap').getClientRects().length, document.body.classList.contains('bl-playing'), document.getElementById('play').disabled]")
        # What the bar shows is the coming side's from the glide's first frame: it stood there greyed until the paper had landed, and then lit (Apple's own iPhone, Dec 27).
        GOES = "(to) => new Promise((ok) => { skriblSide(to); const go = () => { if (!document.querySelector('.mode-move')) return requestAnimationFrame(go); const w = document.getElementById('flipPlayWrap'), v = document.getElementById('play'); ok([SkriblSides.moving(), w.getClientRects().length, v.disabled, getComputedStyle(v).opacity]); }; requestAnimationFrame(go); })"
        glides = []
        for to in ("bloob", "skribl"):
            glides.append(p.pg.evaluate(GOES, to))
            waits.until(p.pg, side(to), "it lands")
        check("...and over a flip of one page the words' Play is lit from the first frame of the glide, and gone from the first of the one back", glides == [[True, 1, False, "1"], [True, 0, True, glides[1][3]]], json.dumps(glides))
        p.page(); p.line(.4, .5)
        p.pg.click("#play")
        own = p.pg.evaluate("() => [playing, SkriblSides.words.isPlaying(), document.getElementById('flipDuration').getClientRects().length > 0]")
        p.turn()
        check("...turned over while they play they stop; the flip's Play is the flip's again, with its own time, and it stops as the words come", gone == [False, 0, False, True] and own == [True, False, True] and p.pg.evaluate("() => playing") is False and not p.errs, json.dumps([gone, own, p.errs]))
        p.ctx.close()

    @part(10)
    def _():
        KEYS = """(() => { const v = window.visualViewport; window.KB = 0; const h = Object.getOwnPropertyDescriptor(VisualViewport.prototype, 'height').get; Object.defineProperty(v, 'height', { get: () => h.call(v) - window.KB }); window.keysUp = (n) => { window.KB = n; v.dispatchEvent(new Event('resize')); }; })()"""
        WHERE = """() => { const r = (q) => { const e = document.querySelector(q); if (!e) return null; const list = []; for (let x = e; x && x !== document.body; x = x.parentElement) { list.push([x, x.style.transition]); x.style.transition = 'none'; } const g = e.getAnimations(); g.forEach((a) => a.finish && a.effect.getTiming().iterations === 1 && a.finish()); const b = e.getBoundingClientRect(); list.forEach(([x, w]) => { x.style.transition = w; }); return [Math.round(b.top), Math.round(b.bottom)]; };
          return { bar: r('.header'), tabs: r('#modeTab'), away: document.getElementById('modeTab').classList.contains('away'), paper: r('.flip-wrap'), dock: r('#bloobDock'), tray: r('.bl-drawer:not([hidden])'), page: [scrollY, document.documentElement.scrollWidth], over: document.querySelector('.header').classList.contains('over-canvas') }; }"""
        for shape in ("tall", "square"):
            p = Flip(b, before=lambda g: g.add_init_script(KEYS), **PHONE)
            p.pg.evaluate("(t) => { const s = FLIP_SIZES.find((q) => t ? q.h > q.w * 1.5 : q.w === q.h); applyCanvasSize(s.w, s.h); }", shape == "tall")
            p.line(); p.page(); p.line(.4, .5)
            drawn = p.pg.evaluate("() => [...document.querySelectorAll('#toolGroup > .tool-btn, #undo, #redo, #mediaOpenBtn')].map((e) => e.getBoundingClientRect()).filter((r) => r.width).map((r) => r.left + r.width / 2)")
            p.turn(); p.turn("skribl")      # (its files in)
            waits.settle(p.pg, 400)
            before = p.pg.evaluate(WHERE)
            p.turn()
            rest = p.pg.evaluate(WHERE)
            mine = p.pg.evaluate("() => [...document.querySelectorAll('.bl-tool')].map((e) => { const r = e.getBoundingClientRect(); return r.left + r.width / 2; })")
            r = p.pg.locator("#bloobPaper").bounding_box()
            p.pg.touchscreen.tap(r["x"] + r["width"] / 2, r["y"] + r["height"] / 2)
            p.pg.evaluate("() => { keysUp(396); setTimeout(() => keysUp(396), 90); }")
            waits.settle(p.pg, 600)
            p.pg.keyboard.type("Nobody asked her")
            waits.settle(p.pg, 500)
            up = p.pg.evaluate(WHERE)
            check(f"a phone, {shape} paper, the keyboard up: the bar is away, the tabs and the paper at the top of the screen, the tools standing on the keys", up["bar"][1] <= 0 and up["tabs"][0] == 8 and up["paper"][0] == 36 and up["dock"][1] <= 416 and not up["away"] and up["page"] == [0, 402], json.dumps(up))
            # "Saved", while somebody writes on a phone, had nowhere to be but on the words, where the next line would go: it says nothing then. A save that failed is said all the same.
            PILL = "async (s) => { flushFlipDraft(); await new Promise((ok) => setTimeout(ok, 400)); SkriblAutosavePill.show(s); const e = document.getElementById('autosaveStatus'), at = () => getComputedStyle(e).opacity, rest = (n) => new Promise((ok) => setTimeout(ok, n)); let was = ''; await rest(90); for (let i = 0; i < 24 && (was !== at() || !/^[01]$/.test(was)); i++) { was = at(); await rest(90); } return was; }"      # (no save of its own on the way, and its fade over)
            said = [p.pg.evaluate(PILL, s) for s in ("saved", "failed", "saved")]
            if shape == "tall":      # (a tall paper goes on under the tools: from there down it is the page's own ground that is seen, not the paper)
                im = Image.open(io.BytesIO(p.pg.screenshot())).convert("RGB")
                s2 = im.width / 402
                pick = lambda x, y: im.getpixel((int(x * s2), int(y * s2)))  # noqa: E731, B023
                paper_, under_ = pick(up_x := p.pg.evaluate("() => { const r = document.querySelector('.flip-wrap').getBoundingClientRect(); return r.left + r.width / 2; }"), up["dock"][0] - 20), [pick(up_x, y) for y in (up["dock"][0] + 4, up["dock"][1] - 4, up["dock"][1] + 40)]
                check("...and a tall paper that goes on under the tools is not seen there", list(paper_) == hexed(p.pg.evaluate("() => bgColor")) and all(max(abs(a - c) for a, c in zip(u, paper_)) > 1 for u in under_), json.dumps([paper_, under_, up]))
            stands = []
            for q in ("#blStyleBtn", "#blSizeBtn", "#blInkBtn"):
                p.pg.evaluate("(q) => document.querySelector(q).click()", q)
                p.pg.evaluate("() => keysUp(0)")
                waits.settle(p.pg, 700)
                stands.append(p.pg.evaluate(WHERE))
            s = stands[0]
            check("...a drawer comes in the keyboard's place, the bar back and the tabs under it, the tools on the drawer standing still from one to the next, and the page never moves", s["bar"][0] >= 0 and s["tabs"][0] >= s["bar"][1] - 12 and not s["away"] and not s["over"] and s["tray"][0] >= s["dock"][1] and s["tray"][1] <= 812 and all(x["page"] == [0, 402] for x in stands)
                  and max(x["dock"][0] for x in stands) - min(x["dock"][0] for x in stands) < 6, json.dumps(stands))
            p.pg.click("#blInkBtn")
            waits.settle(p.pg, 700)
            check("...shut, everything is where it was", p.pg.evaluate(WHERE) == rest, json.dumps([rest, p.pg.evaluate(WHERE)]))
            said.append(p.pg.evaluate(PILL, "saved"))
            check("...\"Saved\" does not lie on the words while they are written; a save that failed is said there all the same, and \"Saved\" again once the keyboard has gone", said == ["0", "1", "0", "1"], json.dumps(said))
            check("...and each of the words' tools stands just where one of Flip's does", len(mine) == len(drawn) == 6 and max(abs(a - c) for a, c in zip(mine, drawn)) <= .6, json.dumps([len(mine), len(drawn), [round(a - c, 2) for a, c in zip(mine, drawn)]]))
            r = p.pg.locator("#bloobPaper").bounding_box()
            p.pg.touchscreen.tap(r["x"] + 120, r["y"] + 60)
            p.pg.evaluate("() => keysUp(396)")
            waits.settle(p.pg, 700)
            p.pg.click('.mode-side[data-side="skribl"]')
            p.pg.evaluate("() => keysUp(0)")
            waits.until(p.pg, side("skribl"), "the pages")
            waits.settle(p.pg, 600)
            end = p.pg.evaluate(WHERE)
            left = p.pg.evaluate("() => [['bl-typing', 'bl-tray', 'bl-under', 'on-bloob'].filter((c) => document.body.classList.contains(c)), document.querySelectorAll('.bl-moves').length, getComputedStyle(document.querySelector('.strip-wrap')).visibility]")
            check("...turned back while writing, the bar, the paper, the pages and the tools are where they were", end["paper"] == before["paper"] and end["bar"] == before["bar"] and end["dock"] == before["dock"] and left == [[], 0, "visible"] and not end["over"] and not end["away"] and not p.errs, json.dumps([left, end, before, p.errs]))
            p.ctx.close()
        # What is said comes in under the tabs, never on them, and Bloob can be pressed while it is up.
        lay = []
        for kw in (PHONE, DESK):
            p = Flip(b, **kw)
            p.line()
            p.pg.evaluate("() => chip('Said, for a moment')")
            waits.settle(p.pg, 300)
            lay.append(p.pg.evaluate("() => { const t = document.getElementById('flipChip').getBoundingClientRect(), s = document.getElementById('modeTab').getBoundingClientRect(), m = document.querySelector('.mode-side[data-side=\"bloob\"]').getBoundingClientRect(), at = document.elementFromPoint(m.left + m.width / 2, m.top + m.height / 2); return [Math.max(t.top - s.bottom, s.top - t.bottom), document.getElementById('modeTab').classList.contains('away'), !!at && !!at.closest('.mode-side'), t.width > 40]; }"))
            p.turn()
            p.ctx.close()
        # A SHORT ONE STAYS WHERE IT IS: the ink is laid in pieces taller than what is left of the paper, and a finger could push the words up by what hung under its foot.
        # And a long one goes to its own foot and no further.
        ends = []
        for kw in (PHONE, DESK):
            for words in ("Nobody asked her", "\n".join(f"Line {i} of a song" for i in range(40))):
                p = Flip(b, **kw)
                p.turn()
                p.write(words)
                p.pg.wait_for_timeout(300)
                ends.append(p.pg.evaluate("() => { const v = SkriblSides.words.view, n = SkriblSides.words.now(); v.scrollTop = 1e6; return [Math.round(v.scrollTop), Math.round(n.tall * n.k - v.clientHeight)]; }"))
                p.ctx.close()
        check("a short poem's paper does not move under a finger, there is nothing under its foot; a song's goes to the song's own foot and no further, a phone and a desk", all(abs(a - e) <= 1 for a, e in ends) and [e[0] for e in ends[::2]] == [0, 0] and min(e[0] for e in ends[1::2]) > 200, json.dumps(ends))
        # BEFORE IT IS EVER SEEN: put there a frame late, it hopped out from under them on a busy phone, and a press on its Undo fell on Bloob, where Undo had been.
        first = []
        for kw in (PHONE, DESK):
            p = Flip(b, **kw)
            p.pg.wait_for_timeout(400)
            first.append(p.pg.evaluate("""() => { const q = window.requestAnimationFrame; window.requestAnimationFrame = () => 0; const at = () => { const t = document.getElementById('flipChip').getBoundingClientRect(), s = document.getElementById('modeTab').getBoundingClientRect();
              return Math.max(t.top - s.bottom, s.top - t.bottom); }, soon = () => new Promise((ok) => { const c = new MessageChannel(); c.port1.onmessage = ok; c.port2.postMessage(0); });
              chip('New. Undo?'); return soon().then(() => { const one = at(); chip('Said over it'); return soon().then(() => { window.requestAnimationFrame = q; return [one, at()]; }); }); }"""))
            p.ctx.close()
        check("...and it is there from the first, before a frame is painted, and so is one said over another", all(v >= -6.1 for f in first for v in f), json.dumps(first))
        # ...nor is a hint: the first visit's "New here?" hung over half of Bloob on a phone, and one said in the middle of a desk is where the tabs are.
        for kw, say in ((PHONE, None), (DESK, "SkriblHints.show('a hint of this row', 'Drag anywhere to move the drawing. The faint page beneath is your reference.')")):
            c = b.new_context(**kw)
            g = c.new_page()
            g.goto(FLIP)
            waits.until(g, "() => window.__skriblBoot && __skriblBoot.flip && !document.getElementById('modeTab').hidden", "Flip")
            if say:
                g.evaluate("(s) => { SkriblHints.hide(); (0, eval)(s); }", say)
            waits.until(g, "() => document.querySelector('.skribl-hint.in')", "the hint")
            waits.settle(g, 500)
            lay.append(g.evaluate("() => { const t = document.querySelector('.skribl-hint').getBoundingClientRect(), s = document.getElementById('modeTab').getBoundingClientRect(), m = document.querySelector('.mode-side[data-side=\"bloob\"]').getBoundingClientRect(), at = document.elementFromPoint(m.right - 12, m.top + m.height / 2); return [Math.max(t.top - s.bottom, s.top - t.bottom, t.left - s.right), document.getElementById('modeTab').classList.contains('away'), !!at && !!at.closest('.mode-side'), t.width > 40]; }"))
            c.close()
        check("what is said is never on the two tabs, a phone (where there is room for it over them) and a desk (where it comes in under), a hint no more than a line of words, and Bloob can be pressed while it is up", len(lay) == 4 and all(v[0] >= 0 and v[1:] == [False, True, True] for v in lay), json.dumps(lay))

    @part(11)
    def _():
        p = Flip(b)
        p.line(); p.turn(); p.write("Ink")
        p.pg.evaluate("() => document.activeElement.blur()")
        AT = "() => { const r = document.querySelector('.flip-wrap').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }"

        def painted(fx, fy):
            x, y, w, h = p.pg.evaluate(AT)
            im = Image.open(io.BytesIO(p.pg.screenshot(clip={"x": x + w * fx, "y": y + h * fy, "width": 4, "height": 4}))).convert("RGB")
            return list(im.getpixel((2, 2)))
        seen = []
        for g, ink in (("#f6f2ea", "#1f1b2e"), ("#0d0f14", "#f6f2ea"), ("#ff6f91", "#1f1b2e")):
            p.pg.evaluate("(v) => setBg(v)", g)
            waits.settle(p.pg, 300)
            seen.append([g, painted(.9, .9) == hexed(g), painted(.03, .5) == hexed(g), p.pg.evaluate("() => SkriblSides.words.ink()") == ink])
        check("the words lie on the flip's own paper, as painted to its very edge, and its color changed under them changes it, their ink with it where it has to show", all(all(s[1:]) for s in seen), json.dumps(seen))
        p.pg.evaluate("() => setBg('#f6f2ea')")
        waits.settle(p.pg, 300)
        p.turn("skribl")
        key = p.pg.evaluate("() => { setGrain(window.SkriblGrain.IDS[0]); return bgGrain; }")      # (chosen where papers are, with the pages)
        p.turn()
        waits.settle(p.pg, 400)
        G = "() => { const c = document.querySelector('.bl-grain'), d = c.width ? c.getContext('2d').getImageData(0, 0, c.width, c.height).data : []; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i]) n++; return [c.hidden, n > 1000]; }"
        with_ = p.pg.evaluate(G)
        p.turn("skribl"); p.pg.evaluate("() => setGrain('')"); p.turn()
        waits.settle(p.pg, 400)
        check("...and its grain is on the back too, and goes when it goes", bool(key) and with_ == [False, True] and p.pg.evaluate(G)[0] is True and not p.errs, json.dumps([key, with_, p.pg.evaluate(G), p.errs]))
        p.turn("skribl")
        check("...and back on the pages the frame is what it was, with nothing under them", p.pg.evaluate("() => getComputedStyle(document.querySelector('.flip-wrap')).backgroundColor") == "rgba(0, 0, 0, 0)", p.pg.evaluate("() => getComputedStyle(document.querySelector('.flip-wrap')).backgroundColor"))
        p.ctx.close()

    # The account's drafts, stood in for: what is sent, and the copy it answers with.
    def studio(store=None, sent=None):
        def put(pg):
            pg.STORE, pg.SENT = ({} if store is None else store), ([] if sent is None else sent)

            def page(r):
                a = r.fetch()
                r.fulfill(response=a, body=re.sub(r"window\.SKRIBL_DRAFTS = \{.*?\};", 'window.SKRIBL_DRAFTS = { api: "/api/drafts", signedIn: true, who: "u1", limit: 100, studio: true };', a.text()))

            def api(r):
                m, id_ = r.request.method, r.request.url.split("/api/drafts")[1].strip("/")
                if m == "GET" and not id_:
                    return r.fulfill(json={"items": []})
                if m == "GET":
                    d = pg.STORE.get(id_)
                    return r.fulfill(json=dict(d, id=id_)) if d else r.fulfill(status=404, json={"error": "Draft not found."})
                body = json.loads(r.request.post_data)
                id_ = id_ or f"d{len(pg.STORE) + 1}"
                pg.SENT.append([m, id_, body["payload"]])
                pg.STORE[id_] = {"kind": "flip", "title": body["title"], "payload": body["payload"], "updatedAt": f"2026-12-27T10:00:{len(pg.SENT):02d}"}
                return r.fulfill(status=201 if m == "POST" else 200, json={"id": id_, "title": body["title"], "updatedAt": pg.STORE[id_]["updatedAt"]})
            pg.route(re.compile(r"/flip(\?|$)"), page)
            pg.route("**/api/drafts**", api)
        return put

    @part(12)
    def _():
        c = b.new_context(**DESK)
        p = Flip(b, ctx=c, before=studio())
        p.turn(); p.write("First the words")
        p.pg.evaluate("() => document.activeElement.blur()")
        waits.until(p.pg, "() => SkriblSavedDrafts.current()", "the Studio has it")
        store, sent = p.pg.STORE, p.pg.SENT
        first = [sent[-1][0], sent[-1][2]["bloob"]["text"], len(sent)]
        p.pg.close()
        p = Flip(b, ctx=c, before=studio(store, sent))
        waits.until(p.pg, side("bloob"), "its words again")
        p.turn("skribl")
        p.line()
        p.turn(); p.write(", then more")
        p.turn("skribl")
        waits.until(p.pg, "() => SkriblSavedDrafts.current() && !SkriblSavedDrafts.keeping()", "the same piece")
        p.pg.wait_for_timeout(300)
        check("words written go to the Studio when the writing rests, where there is one, before a line is drawn; come back to and drawn on, it is that same piece further along, and never a second",
              first == ["POST", "First the words", 1] and len(store) == 1 and sent[-1][0] == "PUT" and sent[-1][2]["bloob"]["text"] == "First the words, then more" and bool(sent[-1][2]["frames"][0]["strokes"]) and "side" not in sent[-1][2], json.dumps([first, list(store), [[x[0], x[1]] for x in sent]]))
        n = len(sent)
        p.pg.evaluate("() => { window.READ = 0; const f = serializeFlip; window.serializeFlip = (o) => { READ++; return f(o); }; }")
        p.turn(); p.turn("skribl")
        p.pg.wait_for_timeout(500)
        read = p.pg.evaluate("() => READ")
        check("...looked at and turned from, nothing is sent, and the flip is not read through to find that out", len(sent) == n and read == 0, json.dumps([n, len(sent), read]))
        # (A phone's: nobody is writing there until the paper is tapped, so no field is left as the paper is turned back.)
        t = Flip(b, before=studio(), **PHONE)
        t.turn(); t.write("On a phone"); t.pg.evaluate("() => document.activeElement.blur()")
        waits.until(t.pg, "() => SkriblSavedDrafts.current() && !SkriblSavedDrafts.keeping()", "the Studio has it")
        t.pg.wait_for_timeout(300)
        m = len(t.pg.SENT)
        t.pg.click("#blLineBtn"); t.turn("skribl")
        t.pg.wait_for_timeout(600)
        check("...their look alone changed, on a phone with nobody writing, and turned from: it is sent", len(t.pg.SENT) == m + 1 and t.pg.SENT[-1][2]["bloob"]["look"]["align"] == "center" and not t.errs, json.dumps([len(t.pg.SENT) - m, t.pg.SENT[-1][2]["bloob"]["look"].get("align"), t.errs]))
        t.ctx.close()
        p.turn(); p.write(", and later"); p.flush()
        p.pg.close()
        n = len(sent)
        p = Flip(b, ctx=c, before=studio(store, sent))
        waits.until(p.pg, side("bloob"), "its words again")
        for _ in range(80):      # (what is owed goes a few seconds after the page opens)
            if len(sent) > n:
                break
            p.pg.wait_for_timeout(100)
        check("...typed, and the app put away in the middle: the Studio is sent them as it opens the next time", len(sent) == n + 1 and sent[-1][1] == "d1" and sent[-1][2]["bloob"]["text"].endswith(", and later"), json.dumps([n, len(sent), sent[-1][1]]))
        p.pg.wait_for_timeout(400)
        n = len(sent)
        p.pg.evaluate("() => SkriblSides.words.start()"); p.pg.keyboard.press("Control+a"); p.pg.keyboard.press("Backspace"); p.turn("skribl")
        p.pg.wait_for_timeout(700)
        check("...rubbed out, the save says there are none (null), which a page from before there was a back never says", len(sent) == n + 1 and "bloob" in sent[-1][2] and sent[-1][2]["bloob"] is None, json.dumps([len(sent) - n, sent[-1][2].get("bloob", "unsaid")]))
        # New, straight from the words: the menu opens and they are sent as they stand, before there is a new flip to be sent in their place.
        p.turn(); p.write("Last words"); p.pg.evaluate("() => document.activeElement.blur()"); p.pg.wait_for_timeout(500)
        p.pg.click("#blLineBtn")
        n = len(sent)
        p.pg.click("#moreBtn")
        p.pg.wait_for_timeout(350)
        p.pg.evaluate("() => { closeMenu(); newSkriblWithUndo(); }")
        waits.until(p.pg, "() => !bloob.kept()", "a new one")
        p.pg.wait_for_timeout(600)
        check("New pressed straight from the words: the Studio has every one of them, as they stood", len(sent) == n + 1 and sent[-1][2]["bloob"]["text"] == "Last words" and sent[-1][2]["bloob"]["look"]["align"] == "center", json.dumps([len(sent) - n, sent[-1][2].get("bloob")]))
        p.pg.close()
        # Released from the Studio: let go with the post only if the post has all of it.
        store["d1"]["payload"]["bloob"] = {"v": 1, "at": 7, "text": "Mine", "look": {}}
        store["d1"]["updatedAt"] = "2026-12-27T11:00:00"      # (written on another phone since)
        p = Flip(b, ctx=c, query="?draft=d1&release=1", before=studio(store, sent))
        waits.until(p.pg, "() => SkriblSavedDrafts.current() === 'd1' || document.querySelector('.sdrafts-ask')", "the piece")
        p.pg.evaluate("() => { const o = document.querySelector('.sdrafts-ask .othertab-open'); if (o) o.click(); }")
        waits.until(p.pg, "() => SkriblSavedDrafts.current() === 'd1' && bloob.kept()", "with its words")
        held = p.pg.evaluate("() => SkriblSavedDrafts.releasing()")
        gone = p.pg.evaluate("() => { bloob.laid(null); return SkriblSavedDrafts.releasing(); }")
        check("a piece released with words on its back stays in the Studio with them; one with none goes with its post, as before", held is None and gone == "d1" and not p.errs, json.dumps([held, gone, p.errs]))
        c.close()

    @part(13)
    def _():
        p = Flip(b)
        p.line(); p.page(); p.line(.4, .5)
        p.pg.click("#postBtn")
        waits.until(p.pg, "() => document.getElementById('postSheet').getClientRects().length > 0", "the Post sheet")
        none = p.pg.evaluate("() => document.getElementById('postBloob').hidden")
        p.pg.keyboard.press("Escape")
        p.pg.wait_for_timeout(500)
        p.turn(); p.write()
        p.pg.click("#postBtn")
        waits.until(p.pg, "() => !document.getElementById('postBloob').hidden", "the line")
        line = p.pg.evaluate("() => { const e = document.getElementById('postBloob'), r = e.getBoundingClientRect(); return [e.textContent, r.width > 0 && r.bottom < innerHeight]; }")
        sent = []
        plain = lambda d: gzip.decompress(d) if d[:2] == b"\x1f\x8b" else d  # noqa: E731
        p.pg.on("request", lambda r: sent.append(json.loads(plain(r.post_data_buffer))) if r.method == "POST" and r.url.rstrip("/").endswith("/api/skribls") else None)
        p.pg.fill("#postTitleInput", "With words")
        p.pg.click("#postSubmitBtn")
        waits.until(p.pg, "() => /Posted!/.test(document.getElementById('postSheet').innerText)", "it is posted")
        p.pg.wait_for_timeout(300)
        kept = p.flush()
        check("the Post sheet says the words stay, only where there are some; what is posted says nothing of them; and once it is, this device's copy still has them with the pages", none is True and "stays with you" in line[0] and line[1] and len(sent) == 1 and "bloob" not in json.dumps(sent[0]) and "Nobody asked" not in json.dumps(sent[0]) and kept and kept["bloob"]["text"] == POEM and len(kept["frames"]) == 2, json.dumps([none, line, len(sent), kept and kept.get("bloob")]))
        p.ctx.close()
        c = b.new_context(**DESK)
        g = c.new_page()
        errs = []
        g.on("pageerror", lambda e: errs.append(str(e)[:200]))
        g.goto(FLIP + "?compose=1")
        waits.until(g, "() => window.__skriblBoot && __skriblBoot.flip && !!window.SkriblComposeLoad", "a post's Flip")
        got = g.evaluate("() => { SkriblComposeLoad({ schemaVersion: 2, playbackMode: 'flip', fps: 12, canvasSize: { cssWidth: 816, cssHeight: 612 }, frames: [{ strokes: [{ x: 9, y: 9, color: '#7c5cff', size: 6, t: 0, start: true }, { x: 90, y: 90, color: '#7c5cff', size: 6, t: 9 }], strokeGroups: [2] }], bloob: { v: 1, at: 4, text: 'From the Studio', look: {} } }); return [bloob.kept().text, serializeFlip({ media: false, recipes: true, pack: true }).bloob.text, JSON.stringify(buildSharePayload()).includes('From the Studio')]; }")
        check("a draft with words opened in a post's Flip, which has no back to show them on: kept with it as they came, and not in what is posted", got == ["From the Studio", "From the Studio", False] and not errs, json.dumps([got, errs]))
        # ...and one that is only words is a flip all the same, where a post keeps what is being made for it (lib/composekeep.js).
        ONLY_WORDS = "() => SkriblComposeLoad({ schemaVersion: 2, playbackMode: 'flip', fps: 12, canvasSize: { cssWidth: 816, cssHeight: 612 }, frames: [{ strokes: [], strokeGroups: [], background: '#f6f2ea' }], bloob: { v: 1, at: 4, text: 'Only words', look: {} } })"
        g.evaluate("() => new Promise((ok) => SkriblKeep.start('a post', 0, ok))")
        g.evaluate(ONLY_WORDS)
        g.evaluate("() => { scheduleSave(); return SkriblKeep.flush(); }")
        g.close()
        g = c.new_page()
        g.on("pageerror", lambda e: errs.append(str(e)[:200]))
        g.goto(FLIP + "?compose=1")
        waits.until(g, "() => window.__skriblBoot && __skriblBoot.flip && !!window.SkriblComposeLoad", "a post's Flip again")
        g.evaluate("() => new Promise((ok) => SkriblKeep.start('a post', 0, ok))")
        back = g.evaluate("() => bloob.kept() && bloob.kept().text")
        check("...one that is only words is kept there too while a post is made, and is back the next time it is opened", back == "Only words" and not errs, json.dumps([back, errs]))
        c.close()

    @part(14)
    def _():
        p = Flip(b)
        p.line(); p.page(); p.turn(); p.write()
        p.pg.click("#blStyleBtn")
        waits.until(p.pg, "() => document.querySelector('#blStyles [data-style=\"yours\"]').getClientRects().length", "the styles")
        p.pg.click('#blStyles [data-style="yours"]')
        p.pg.wait_for_url("**letters=1**", timeout=15000)
        there = p.pg.url
        # (A hand made there, as Your hand keeps one; and the way back it gives.)
        waits.until(p.pg, "() => window.__skriblBoot && __skriblBoot.pad", "Your hand")
        p.pg.evaluate("() => localStorage.setItem('skribl.letters.v1', JSON.stringify({ v: 1, glyphs: {} }))")
        p.pg.goto(FLIP + "?text=1")
        waits.until(p.pg, side("bloob"), "back on the words")
        back = p.pg.evaluate("() => [bloob.kept().text, frames.map((f) => f.strokeGroups.length), SkriblSides.side(), location.search, document.getElementById('txSheet').hidden]")
        check("Make yours, from the words' styles, goes to Your hand and says it is Flip's to come back to; back, it is on the words, every one of them and the pages there, and Text's own drawer is not opened over them",
              "back=flip" in there and back == [POEM, [1, 1], "bloob", "", True] and not p.errs, json.dumps([there, back, p.errs]))
        p.ctx.close()
        # ...and where nothing tells the page that it is going (a phone may not), they are kept before it goes all the same.
        p = Flip(b, before=lambda g: g.add_init_script("for (const k of ['pagehide', 'visibilitychange', 'beforeunload', 'freeze']) addEventListener(k, (e) => e.stopImmediatePropagation(), true);"))
        p.turn(); p.write("Kept")
        p.pg.click("#blStyleBtn")
        waits.until(p.pg, "() => document.querySelector('#blStyles [data-style=\"yours\"]').getClientRects().length", "the styles")
        p.pg.evaluate("() => { bloob.typed({ ...bloob.kept(), text: 'Kept on the way' }); document.querySelector('#blStyles [data-style=\"yours\"]').click(); }")
        p.pg.wait_for_url("**letters=1**", timeout=15000)
        check("...and the last of them is kept before the page goes there, whether or not a phone says that it is going", p.pg.evaluate("(k) => (JSON.parse(localStorage.getItem(k) || '{}').bloob || {}).text", KEY) == "Kept on the way" and not p.errs, json.dumps(p.errs))
        p.ctx.close()
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{len(results) - len(bad)}/{len(results)} passed" + ("" if not bad else "  FAILURES: " + "; ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
