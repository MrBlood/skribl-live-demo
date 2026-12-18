#!/usr/bin/env python3
"""THE PENS ON THE PAPERS (B: the owner's "Yes to all", Dec 15, to "Yes to B
for the pens on the papers"; the mock, "Paper, pens and watercolor", Dec 13).

A line drawn with Ink or the Pencil notes on its first point which pen drew
it (`pen`: 'ink' or 'pencil'; lib/brushes.js PENS), and every painter asks
lib/grain.js how that pen meets the drawing's paper: INK feathers on a
thirsty paper (fine hairs wicking out along the fibres and a faint spread,
as far as the paper drinks: Hemp and the Sketchbook most, Hot press hardly,
Parchment none); the PENCIL catches the paper's tooth (its graphite on the
hills and less in the dips: Rough most, Hot press and Parchment hardly),
each Pencil line laid once and then through the tooth, so it never lays
graphite twice where its pieces meet (laid piece by piece it striped across
its width). Old drawings carry no note and paint as they did; on Plain a
note changes nothing.

What this suite pins, each part shown red by breaking it:

  note    The Pad and Flip write the note for Ink and the Pencil only, on a
          line's first point; the other brushes and the eraser none.
  kept    The note survives what a drawing goes through: the written point
          (lib/pointwrite.js), the long drawing's pack (lib/pointpack.js),
          posting and reading back; the server bounds it as one of the
          rule's keys (validation.py PENS), and a word that is not a pen is
          measured as any stray key is.
  paper   On Plain a note changes no pixel. On Hemp Ink lays its feather; on
          Parchment, none. On Rough the Pencil's graphite follows the
          paper's tooth; each Pencil line is laid once (its graphite is the
          line's own cover times the tooth, to a few levels of 255,
          wherever its pieces overlap).
  same    The Pad's live line, its still paint and its replay are the same
          pixels; the link page waits for the paper's module before its
          first ink (no plain first, then textured); the link page, the
          feed's player and Flip each lay the pens.
  repaint A new paper picked in the Pad paints the drawing's pen lines
          again on it; back to the first paper, the first picture.
  old     A drawing without a note paints without asking lib/grain.js
          anything about pens: the same pixels with those parts gone.
  mirror  Flip's live Pencil line with the mirror on: the line and its
          reflection each laid whole through the tooth as they are drawn, the
          same pixels they rest as once the pen lifts (FUTURE.md 6ay, M3).
  layersoff With stroke layers switched off (the Tune drawer's Stroke
          layers), a Pencil is still laid whole through the tooth: the Pad's
          live line, its Play and the link page's replay are the pixels of the
          drawing at rest, and every replay and export takes its compositor
          from app.js strokeCompositor (FUTURE.md 6ay, M3). A see-through Pen
          line is still painted straight through: off still means off.
  drawback A draw-back's resting picture (lib/drawback.js paintUnder) lays
          her Pencil through her paper's tooth and her Ink with its feathers,
          the Pad's own painting of her lines, not plain lines (FUTURE.md 6ay,
          M3).

PENPAPER_ONLY=<part>[,<part>] runs those parts only (calibration).
"""
import base64
import io
import json
import math
import os
import sys
import urllib.request
from assertions import make_check

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
results = []
check = make_check(results)
ONLY = {x.strip() for x in os.environ.get("PENPAPER_ONLY", "").split(",") if x.strip()}


def part(x):
    return not ONLY or x in ONLY


if ONLY:
    print(f"PENPAPER_ONLY={','.join(sorted(ONLY))}: part of the suite, not its run")

DESK = dict(viewport={"width": 1200, "height": 900}, device_scale_factor=1)
INK, PENCIL = "#1f1b2e", "rgba(31, 27, 46, 0.9)"


def wave(W, H, fy, col, pen, w0, w1, n=160, pool=0, dense=1):
    """A line across the drawing, a wave, its width swelling and thinning;
    `pool` points held still at its end, each wider (as Ink pools)."""
    pts = []
    for i in range(n * dense):
        f = i / (n * dense - 1)
        p = {"x": W * (0.08 + 0.84 * f), "y": H * fy + H * 0.05 * math.sin(f * math.pi * 2.2),
             "color": col, "size": w0 + (w1 - w0) * math.sin(f * math.pi), "t": i * 16}
        if i == 0:
            p["start"] = True
            if pen:
                p["pen"] = pen
        pts.append(p)
    last = pts[-1]
    for k in range(pool):
        pts.append({"x": last["x"], "y": last["y"], "color": col, "size": last["size"] * (1 + 0.3 * (k + 1)),
                    "t": last["t"] + 40 * (k + 1)})
    return pts


def drawing(W, H, notes=True):
    """Ink and a Pencil line, each with its note or without."""
    a = wave(W, H, 0.25, INK, "ink" if notes else None, 6, 12, pool=6)
    c = wave(W, H, 0.6, PENCIL, "pencil" if notes else None, 5, 9)
    return a + c, [len(a), len(c)]


# The canvas's own pixels, as numbers: alpha, and lightness where inked.
PIXELS = """(sel) => { const c = document.querySelector(sel); const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
  let s = ''; for (let i = 3; i < d.length; i += 4) s += String.fromCharCode(d[i]); return [c.width, c.height, btoa(s)]; }"""


# ...and its lightness, for a canvas that paints its own paper into itself
# (the feed's player, Flip's page), where every pixel is opaque.
LIGHT = """(sel) => { const c = document.querySelector(sel); const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
  let s = ''; for (let i = 0; i < d.length; i += 4) s += String.fromCharCode(Math.round(0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]));
  return [c.width, c.height, btoa(s)]; }"""


def light(pg, sel):
    w, h, b64 = pg.evaluate(LIGHT, sel)
    return w, h, base64.b64decode(b64)


def darker(a, t=170):
    """Pixels darker than `t`: ink on a light paper."""
    return sum(1 for v in a[2] if v < t)


def alpha(pg, sel):
    w, h, b64 = pg.evaluate(PIXELS, sel)
    return w, h, base64.b64decode(b64)


def compare(a, b):
    """Two alpha planes: how many pixels differ by more than 8, and the most."""
    n, m = 0, 0
    for x, y in zip(a[2], b[2]):
        d = abs(x - y)
        if d > 8:
            n += 1
        if d > m:
            m = d
    return n, m


def inked(a, t=10):
    return sum(1 for v in a[2] if v > t)


PAD_PAINT = """([s, g, gr]) => { strokes = s; strokeGroups = g; hasContent = true; updateEmptyHint();
  bgGrain = gr; layGrain(); clearAndRestore(() => paintStrokesStatic(strokes)); return true; }"""


def open_pad(b, init=None):
    ctx = b.new_context(**DESK)
    if init:
        ctx.add_init_script(init)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda x: errs.append(str(x)))
    pg.goto(BASE + "/skribl-pad", wait_until="load")
    pg.evaluate("() => localStorage.clear()")
    pg.reload(wait_until="load")
    pg.wait_for_timeout(1200)
    pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide && window.SkriblHints.hide()")
    return ctx, pg, errs


def post(frames, title):
    body = {"frames": frames, "title": title, "visibility": "public"}
    req = urllib.request.Request(BASE + "/api/skribls", method="POST", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=30).read())["id"]


from playwright.sync_api import sync_playwright

with sync_playwright() as p_:
    b = p_.chromium.launch()

    # ------------------------------------------------------------------ note
    if part("note"):
        print("\nTHE NOTE — which pen drew a line, on its first point")
        ctx, pg, errs = open_pad(b)
        r = pg.evaluate("() => { const q = canvas.getBoundingClientRect(); return [q.x, q.y, q.width, q.height]; }")
        got = {}
        for i, brush in enumerate(["ink", "pencil", "pen", "marker", "airbrush"]):
            pg.evaluate("(x) => { SkriblBrush.setBrush(x); }", brush)
            y = r[1] + r[3] * (0.12 + 0.15 * i)
            pg.mouse.move(r[0] + r[2] * 0.2, y); pg.mouse.down()
            for k in range(1, 21):
                pg.mouse.move(r[0] + r[2] * (0.2 + 0.03 * k), y + 8 * math.sin(k))
            pg.mouse.up(); pg.wait_for_timeout(120)
        got["Pad"] = pg.evaluate("() => strokes.filter(p => p.start).map(p => p.pen || '')")
        pg.evaluate("() => { setTool('eraser'); }")
        pg.mouse.move(r[0] + r[2] * 0.3, r[1] + r[3] * 0.12); pg.mouse.down()
        pg.mouse.move(r[0] + r[2] * 0.5, r[1] + r[3] * 0.14); pg.mouse.up(); pg.wait_for_timeout(120)
        got["Pad eraser"] = pg.evaluate("() => strokes.filter(p => p.start).slice(-1).map(p => [!!p.erase, p.pen || ''])[0]")
        check("Pad: a line drawn with Ink or the Pencil notes its pen on its first point; the Pen, Marker and Air note"
              " nothing, and neither does the eraser",
              got["Pad"] == ["ink", "pencil", "", "", ""] and got["Pad eraser"] == [True, ""], json.dumps(got))
        check("Pad: ...on its first point alone", pg.evaluate("() => strokes.every(p => !p.pen || p.start)"))
        check("Pad: no errors", not errs, "; ".join(errs[:3]))
        ctx.close()

        ctx = b.new_context(**DESK)
        fp = ctx.new_page()
        errs = []
        fp.on("pageerror", lambda x: errs.append(str(x)))
        fp.goto(BASE + "/flip", wait_until="load")
        fp.evaluate("() => localStorage.clear()"); fp.reload(wait_until="load"); fp.wait_for_timeout(1200)
        fp.evaluate("() => window.SkriblHints && window.SkriblHints.hide && window.SkriblHints.hide()")
        r = fp.evaluate("() => { const q = pad.getBoundingClientRect(); return [q.x, q.y, q.width, q.height]; }")
        for i, brush in enumerate(["ink", "pencil", "pen"]):
            fp.evaluate("(x) => { SkriblBrush.setBrush(x); }", brush)
            y = r[1] + r[3] * (0.2 + 0.25 * i)
            fp.mouse.move(r[0] + r[2] * 0.2, y); fp.mouse.down()
            for k in range(1, 21):
                fp.mouse.move(r[0] + r[2] * (0.2 + 0.03 * k), y + 8 * math.sin(k))
            fp.mouse.up(); fp.wait_for_timeout(120)
        fl = fp.evaluate("() => frame().strokes.filter(p => p.start).map(p => p.pen || '')")
        check("Flip: the same note, for Ink and the Pencil only", fl == ["ink", "pencil", ""], json.dumps(fl))
        check("Flip: no errors", not errs, "; ".join(errs[:3]))
        ctx.close()

    # ------------------------------------------------------------------ kept
    if part("kept"):
        print("\nKEPT — the note through what a drawing goes through")
        ctx, pg, errs = open_pad(b)
        kept = pg.evaluate("""() => {
          const pts = [], groups = [];
          for (let s = 0; s < 300; s++) {   // a long drawing: past the 20,000 points a pack is for
            const n = 80, pen = ['ink', 'pencil', null][s % 3];
            for (let i = 0; i < n; i++) { const p = { x: (s % 30) * 20 + i * 0.5, y: Math.floor(s / 30) * 50 + Math.sin(i / 5) * 9,
              color: '#1f1b2e', size: 4 + (i % 5), t: s * 1000 + i * 16 }; if (i === 0) { p.start = true; if (pen) p.pen = pen; } pts.push(p); }
            groups.push(n);
          }
          const written = pts.map(SkriblPointWrite.point);
          const pk = SkriblPointPack.pack(written, groups);
          const back = pk && SkriblPointPack.unpack(pk);
          const same = !!back && back.points.length === written.length
            && back.points.every((q, i) => JSON.stringify(q) === JSON.stringify(written[i]));
          // a pen word that is not a pen is not packed (the caller writes JSON)
          const odd = written.slice(0, 80).map((q, i) => i ? q : Object.assign({}, q, { pen: 'crayon' }));
          return { n: pts.length, written: written.filter(q => q.pen).length, packed: !!pk, same,
                   odd: SkriblPointPack.pack(odd, [80]) === null, chars: pk ? pk.s.length : 0 };
        }""")
        check("the written point keeps the note, and a long drawing's pack keeps it, point for point; a word that is"
              " not a pen is not packed (written as JSON, as anything the pack cannot say)",
              kept["written"] == 200 and kept["packed"] and kept["same"] and kept["odd"], json.dumps(kept))
        ctx.close()
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
        from skribl import validation as V
        rem = {"note": V._point_remainder({"x": 1, "y": 2, "size": 3, "color": "#000000", "t": 4, "start": True, "pen": "ink"}),
               "pencil": V._point_remainder({"x": 1, "y": 2, "size": 3, "color": "#000000", "t": 4, "start": True, "pen": "pencil"}),
               "odd": V._point_remainder({"x": 1, "y": 2, "size": 3, "color": "#000000", "t": 4, "start": True, "pen": "crayon"})}
        check("the server bounds the note as one of the rule's keys (validation.py PENS), and measures a word that is not"
              " a pen as any stray key", rem["note"] is None and rem["pencil"] is None and rem["odd"] == {"pen": "crayon"},
              json.dumps(rem))
        s, g = drawing(600, 450)
        pid = post([{"strokes": s, "strokeGroups": g, "background": {"color": "#f6f2ea", "grain": "hemp"}}], "Pens on hemp")
        back = json.loads(urllib.request.urlopen(f"{BASE}/api/skribls/{pid}", timeout=20).read())
        fr = ((back.get("skribl") or back).get("frames") or [{}])[0]
        notes = [q.get("pen", "") for q in fr.get("strokes", []) if q.get("start")]
        check("posted and read back, the notes are where they were", notes == ["ink", "pencil"], json.dumps(notes))

    # ------------------------------------------------------------------ paper
    if part("paper"):
        print("\nTHE PAPER DECIDES — Plain nothing, Hemp's feather, Rough's tooth, a Pencil laid once")
        ctx, pg, errs = open_pad(b)
        lg = pg.evaluate("() => getCanvasLogicalSize()")
        W, H = lg["width"], lg["height"]
        with_, g = drawing(W, H, True)
        without, _ = drawing(W, H, False)
        shots = {}
        for gr in ("", "hemp", "parch", "rough"):
            for k, s in (("note", with_), ("none", without)):
                pg.evaluate(PAD_PAINT, [s, g, gr])
                shots[(gr, k)] = alpha(pg, "#canvas")
        plain = compare(shots[("", "note")], shots[("", "none")])
        check("on Plain a note changes no pixel", plain == (0, 0), str(plain))
        # Ink's feather: ink past its line, only above the pencil's band (the top half).
        def top(a):
            w, h, d = a
            return (w, h // 2, d[: w * (h // 2)])
        feather = {gr: inked(top(shots[(gr, "note")])) - inked(top(shots[(gr, "none")])) for gr in ("hemp", "parch")}
        check("on Hemp Ink lays its feather: hairs and a faint spread past its line (thousands of pixels), on"
              " Parchment none", feather["hemp"] > 3000 and abs(feather["parch"]) <= 20, json.dumps(feather))
        # The Pencil's tooth: in the pencil's band, its graphite no longer even.
        def band(a):
            w, h, d = a
            return d[w * (h // 2):]
        def tooth(gr):
            n, m = 0, 0
            for x, y in zip(band(shots[(gr, "note")]), band(shots[(gr, "none")])):
                if y > 200:
                    n += 1
                    m += abs(x - y)
            return round(m / max(1, n), 1)
        teeth = {gr: tooth(gr) for gr in ("rough", "parch", "")}
        check("on Rough the Pencil's graphite follows the paper's tooth (in its line, tens of levels of 255 from even);"
              " on Parchment a few; on Plain none", teeth["rough"] > 25 and teeth["parch"] < 10 and teeth[""] == 0,
              json.dumps(teeth))
        # LAID ONCE: the line's graphite is its own cover times the tooth, wherever its pieces overlap.
        once = pg.evaluate("""([W, H]) => {
          const pts = []; for (let i = 0; i < 400; i++) { const f = i / 399;
            pts.push({ x: W * 0.5 + Math.cos(f * 9) * W * 0.18 * (0.3 + f), y: H * 0.5 + Math.sin(f * 9) * H * 0.18 * (0.3 + f),
                       color: 'rgba(31, 27, 46, 0.9)', size: 7 + 3 * Math.sin(f * 20), t: i * 16 }); }
          pts[0].start = true; pts[0].pen = 'pencil';
          const read = (cv) => cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
          strokes = pts; strokeGroups = [pts.length]; bgGrain = 'rough'; layGrain();
          clearAndRestore(() => paintStrokesStatic(strokes)); const got = read(canvas);
          const cover = pts.map(q => Object.assign({}, q, { color: '#1f1b2e' })); delete cover[0].pen;
          strokes = cover; bgGrain = ''; layGrain(); clearAndRestore(() => paintStrokesStatic(strokes)); const c = read(canvas);
          const t = document.createElement('canvas'); t.width = canvas.width; t.height = canvas.height;
          const x = t.getContext('2d'); x.fillStyle = '#000'; x.fillRect(0, 0, t.width, t.height);
          SkriblGrain.toothLayer(x, canvas.width / W, 'rough', W, H); const m = read(t);
          let n = 0, worst = 0, over = 0;
          for (let i = 3; i < got.length; i += 4) { if (c[i] < 250) continue;   // inside the line, whole
            const want = 0.9 * m[i]; const d = got[i] - want; n++; if (Math.abs(d) > worst) worst = Math.abs(d); if (d > 6) over++; }
          return { n, worst: Math.round(worst), over }; }""", [W, H])
        check("a Pencil line is laid once: inside it, its graphite is its cover times the paper's tooth, to a few levels"
              " of 255, wherever its pieces overlap (laid piece by piece, it striped across its width)",
              once["n"] > 2000 and once["worst"] <= 6 and once["over"] == 0, json.dumps(once))
        # A LINE WHOSE COLOUR CHANGES ALONG IT (Flip's smudge and blur leave one): each point keeps its own.
        mixed = pg.evaluate("""([W, H]) => {
          const pts = []; for (let i = 0; i < 120; i++) pts.push({ x: W * (0.1 + 0.8 * i / 119), y: H * 0.5,
            color: i < 60 ? 'rgba(124, 92, 255, 0.9)' : 'rgba(20, 160, 80, 0.9)', size: 10, t: i * 16 });
          pts[0].start = true; pts[0].pen = 'pencil';
          strokes = pts; strokeGroups = [pts.length]; bgGrain = 'rough'; layGrain(); clearAndRestore(() => paintStrokesStatic(strokes));
          const x = Math.round(canvas.width * 0.8), y = Math.round(canvas.height * 0.5);
          const d = canvas.getContext('2d').getImageData(x - 3, y - 3, 7, 7).data; let r = 0, g = 0, n = 0;
          for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 40) { r += d[i]; g += d[i + 1]; n++; }
          return { n, r: n ? Math.round(r / n) : null, g: n ? Math.round(g / n) : null }; }""", [W, H])
        check("a Pencil line whose colour changes along it (Flip's smudge and blur leave one) keeps each point's own"
              " colour on the paper", mixed["n"] > 10 and mixed["g"] > mixed["r"] + 40, json.dumps(mixed))
        check("no errors", not errs, "; ".join(errs[:3]))
        ctx.close()

    # ------------------------------------------------------------------ same
    if part("same"):
        print("\nTHE SAME EVERYWHERE — live, still and replay; the link page, the feed, Flip")
        ctx, pg, errs = open_pad(b)
        r = pg.evaluate("() => { const q = canvas.getBoundingClientRect(); return [q.x, q.y, q.width, q.height]; }")
        pg.evaluate("() => { bgGrain = 'hemp'; layGrain(); }")
        for i, brush in enumerate(["ink", "pencil", "pencil", "pen"]):
            pg.evaluate("(x) => SkriblBrush.setBrush(x)", brush)
            y = r[1] + r[3] * (0.2 + 0.2 * i)
            pg.mouse.move(r[0] + r[2] * 0.1, y); pg.mouse.down()
            for k in range(1, 41):
                pg.mouse.move(r[0] + r[2] * (0.1 + 0.02 * k), y + 30 * math.sin(k / 6))
            if brush == "ink":
                pg.wait_for_timeout(700)   # the pen rests: Ink pools, and its feather with it
            pg.mouse.up(); pg.wait_for_timeout(150)
        live = alpha(pg, "#canvas")
        pg.evaluate("() => clearAndRestore(() => paintStrokesStatic(strokes))")
        still = alpha(pg, "#canvas")
        pg.evaluate("""() => { clearAndRestore(() => { const comp = makeStrokeCompositor(ctx, canvas), tl = buildPlaybackTimeline();
          const end = tl[tl.length - 1].playT; let i = 0;
          for (let k = 1; k <= 12; k++) { i = replayTimelineToCanvas(tl, i, end * k / 12, comp.dotFn, comp.lineFn, comp); comp.present(); }
          comp.finish(); comp.present(); }); }""")
        replay = alpha(pg, "#canvas")
        same = {"live/still": compare(live, still), "replay/still": compare(replay, still)}
        check("Pad: the line drawn live, the drawing painted still and its replay (laid a part at a time, shown between)"
              " are the same pixels, Ink's feather and the Pencil's tooth in them",
              same["live/still"] == (0, 0) and same["replay/still"][0] <= 40, json.dumps(same))
        check("Pad: no errors", not errs, "; ".join(errs[:3]))
        ctx.close()

        # Posted, on Hemp: with notes and without, the same lines.
        s1, g1 = drawing(600, 450, True)
        s0, g0 = drawing(600, 450, False)
        ids = {k: post([{"strokes": s, "strokeGroups": g, "background": {"color": "#f6f2ea", "grain": "hemp"}}], "Pens " + k)
               for k, s, g in (("note", s1, g1), ("none", s0, g0))}
        # THE LINK PAGE: the paper's module before the first ink, and the pens in it.
        order = """(() => { window.__pp = { grain: null, ink: null }; let g;
          Object.defineProperty(window, 'SkriblGrain', { configurable: true, get: () => g,
            set: (v) => { g = v; if (window.__pp.grain == null) window.__pp.grain = performance.now(); } });
          ['stroke', 'fill'].forEach(k => { const f = CanvasRenderingContext2D.prototype[k];
            CanvasRenderingContext2D.prototype[k] = function () {
              if (window.__pp.ink == null) { window.__pp.ink = performance.now(); window.__pp.on = (this.canvas.id || '') + ' ' + this.canvas.width + 'x' + this.canvas.height; }
              return f.apply(this, arguments); }; }); })();"""
        link = {}
        for k in ("note", "none"):
            c2 = b.new_context(**DESK)
            c2.add_init_script(order)
            lp = c2.new_page()
            errs = []
            lp.on("pageerror", lambda x: errs.append(str(x)))
            lp.goto(f"{BASE}/s/{ids[k]}", wait_until="load"); lp.wait_for_timeout(2500)
            link[k] = {"px": alpha(lp, "#canvas"), "when": lp.evaluate("() => window.__pp"), "errs": errs}
            c2.close()
        w = link["note"]["when"]
        check("link page: a drawing whose pens meet its paper has the paper's module before its first ink is laid (never"
              " plain first, then textured)", w["grain"] is not None and w["ink"] is not None and w["grain"] < w["ink"],
              json.dumps(w))
        lf = inked(link["note"]["px"]) - inked(link["none"]["px"])
        check("link page: the pens are laid (Ink's feather: thousands of pixels more ink than the same lines without the"
              " note)", lf > 2000, str(lf))
        check("link page: no errors", not link["note"]["errs"] and not link["none"]["errs"],
              "; ".join(link["note"]["errs"][:2] + link["none"]["errs"][:2]))
        # THE FEED'S PLAYER
        c2 = b.new_context(**DESK)
        fp = c2.new_page()
        errs = []
        fp.on("pageerror", lambda x: errs.append(str(x)))
        fp.goto(f"{BASE}/feed", wait_until="load"); fp.wait_for_timeout(2500)
        feed = {}
        for k in ("note", "none"):
            box = fp.locator(f'.skribl-inline[data-skribl-id="{ids[k]}"]')
            box.scroll_into_view_if_needed(); fp.wait_for_timeout(400)
            q = box.bounding_box()
            fp.mouse.click(q["x"] + q["width"] / 2, q["y"] + q["height"] / 2); fp.wait_for_timeout(5500)
            feed[k] = light(fp, f'.skribl-inline[data-skribl-id="{ids[k]}"] canvas.skribl-inline-canvas:not(.grain-layer)')
        ff = darker(feed["note"], 225) - darker(feed["none"], 225)
        check("feed: the post's player lays the pens, played (Ink's feather past its line)", ff > 300, str(ff))
        check("feed: no errors", not errs, "; ".join(errs[:3]))
        c2.close()
        # FLIP
        c2 = b.new_context(**DESK)
        fq = c2.new_page()
        errs = []
        fq.on("pageerror", lambda x: errs.append(str(x)))
        fq.goto(BASE + "/flip", wait_until="load"); fq.wait_for_timeout(1500)
        fl = {}
        for k, s, g in (("note", s1, g1), ("none", s0, g0)):
            fq.evaluate("""([s, g]) => { const f = frame(); f.strokes = s.map(q => Object.assign({}, q, { x: q.x * CW / 600, y: q.y * CH / 450 }));
              f.strokeGroups = g; setGrain('hemp'); render(); }""", [s, g])
            fq.wait_for_timeout(300)
            fl[k] = light(fq, "#pad")
        fd = darker(fl["note"], 225) - darker(fl["none"], 225)
        check("Flip: its page lays the pens (Ink's feather past its line)", fd > 1000, str(fd))
        check("Flip: no errors", not errs, "; ".join(errs[:3]))
        c2.close()

    # ------------------------------------------------------------------ repaint
    if part("repaint"):
        print("\nA NEW PAPER PAINTS THE PENS AGAIN")
        ctx, pg, errs = open_pad(b)
        lg = pg.evaluate("() => getCanvasLogicalSize()")
        s, g = drawing(lg["width"], lg["height"], True)
        pg.evaluate(PAD_PAINT, [s, g, ""])
        first = alpha(pg, "#canvas")
        pg.evaluate("() => _skriblGrainRow && document.querySelector('[data-grain=\"hemp\"]').click()")
        pg.wait_for_timeout(300)
        on_hemp = alpha(pg, "#canvas")
        pg.evaluate("() => document.querySelector('[data-grain=\"\"]').click()")
        pg.wait_for_timeout(300)
        back = alpha(pg, "#canvas")
        got = {"hemp": inked(on_hemp) - inked(first), "back": compare(back, first)}
        check("Pad: a paper picked paints the drawing's pen lines again on it (Ink's feather appears); Plain again, the"
              " first picture", got["hemp"] > 3000 and got["back"] == (0, 0), json.dumps(got))
        check("no errors", not errs, "; ".join(errs[:3]))
        ctx.close()

    # ------------------------------------------------------------------ old
    if part("old"):
        print("\nAN OLD DRAWING — no note, nothing asked")
        ctx, pg, errs = open_pad(b)
        lg = pg.evaluate("() => getCanvasLogicalSize()")
        s, g = drawing(lg["width"], lg["height"], False)
        pg.evaluate(PAD_PAINT, [s, g, "hemp"])
        a = alpha(pg, "#canvas")
        asked = pg.evaluate("""([s, g]) => { const G = window.SkriblGrain, keep = {}; let n = 0;
          ['pen', 'pencilRun', 'tooth', 'toothLayer'].forEach(k => { keep[k] = G[k]; G[k] = function () { n++; return keep[k].apply(this, arguments); }; });
          strokes = s; strokeGroups = g; clearAndRestore(() => paintStrokesStatic(strokes));
          const comp = makeStrokeCompositor(ctx, canvas), tl = buildPlaybackTimeline();
          replayTimelineToCanvas(tl, 0, Infinity, comp.dotFn, comp.lineFn, comp); comp.finish(); comp.present();
          Object.assign(G, keep); return n; }""", [s, g])
        pg.evaluate(PAD_PAINT, [s, g, "hemp"])
        b2 = alpha(pg, "#canvas")
        check("a drawing without a note, on a paper, paints and replays without asking lib/grain.js anything about"
              " pens, and paints as it did", asked == 0 and compare(a, b2) == (0, 0), f"asked {asked}")
        ctx.close()

    # ------------------------------------------------------------- drawback
    if part("drawback"):
        print("\nHER PENS UNDER HIS LINES — a draw-back's resting picture lays her Pencil and Ink as every painter does")
        # The composer's Pad (?compose=1), where lib/drawback.js is loaded.
        ctx = b.new_context(**DESK)
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda x: errs.append(str(x)))
        pg.goto(BASE + "/skribl-pad?compose=1", wait_until="load")
        pg.wait_for_function("() => !!window.SkriblDrawBack", timeout=15000)
        pg.wait_for_timeout(800)
        lg = pg.evaluate("() => getCanvasLogicalSize()")
        W, H = lg["width"], lg["height"]
        her, g = drawing(W, H, True)
        plain, _ = drawing(W, H, False)
        # Her drawing on Rough, taken to draw back on (lib/drawback.js take), its
        # resting picture painted (paintUnder, the picture a draw-back posts
        # rests on), against the Pad's own painter laying the same lines on the
        # same paper, with their notes and without.
        got = pg.evaluate("""async ([her, plain, g, W, H]) => {
          const payload = { frames: [{ strokes: her, strokeGroups: g, background: { color: '#f6f2ea', grain: 'rough' } }],
                            canvasSize: { cssWidth: W, cssHeight: H } };
          SkriblDrawBack.take({ payload, first: 'Ana' });
          for (let k = 0; k < 100 && !(window.SkriblGrain && bgGrain === 'rough'); k++) await new Promise(r => setTimeout(r, 50));
          const read = (cv) => cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
          const out = document.createElement('canvas'); out.width = canvas.width; out.height = canvas.height;
          SkriblDrawBack.paintUnder(out.getContext('2d'), out.width);
          const a = read(out);
          SkriblDrawBack.stop();
          const paint = (s) => { strokes = s; strokeGroups = g; hasContent = true; bgGrain = 'rough'; layGrain();
                                 clearAndRestore(() => paintStrokesStatic(strokes)); return read(canvas); };
          const pens = paint(her), flat = paint(plain);
          // the Pencil's band (the lower half), and Ink's (the upper)
          const half = (canvas.width * Math.floor(canvas.height / 2)) * 4;
          let same = 0, inked = 0, tooth = 0, n = 0;
          for (let i = 3; i < a.length; i += 4) {
            if (pens[i] > 10 || a[i] > 10) { inked++; if (Math.abs(a[i] - pens[i]) > 8) same++; }
            if (i > half && flat[i] > 200) { n++; tooth += Math.abs(a[i] - flat[i]); }
          }
          let feather = 0, flatTop = 0;
          for (let i = 3; i < half; i += 4) { if (a[i] > 10) feather++; if (flat[i] > 10) flatTop++; }
          return { inked, off: same, tooth: Math.round(tooth / Math.max(1, n) * 10) / 10, grain: bgGrain,
                   rough: SkriblGrain ? true : false };
        }""", [her, plain, g, W, H])
        check("a draw-back's resting picture lays her lines as every painter does: on her Rough paper her Pencil"
              " catches the tooth (tens of levels of 255 from even in its line) and her lines are the Pad's own"
              " painting of them, pixel for pixel but a few",
              got["tooth"] > 25 and got["inked"] > 2000 and got["off"] <= max(60, got["inked"] // 100), json.dumps(got))
        check("no errors", not errs, "; ".join(errs[:3]))
        ctx.close()

    # ------------------------------------------------------------ layersoff
    if part("layersoff"):
        print("\nSTROKE LAYERS OFF — a Pencil still laid whole: live, played, on the link page")
        ctx, pg, errs = open_pad(b)
        r = pg.evaluate("() => { const q = canvas.getBoundingClientRect(); return [q.x, q.y, q.width, q.height]; }")
        pg.evaluate("""() => { window.SKRIBL_STROKE_LAYERS = false; bgGrain = 'rough'; layGrain();
          SkriblBrush.setBrush('pencil'); }""")
        for i in range(2):
            y = r[1] + r[3] * (0.3 + 0.3 * i)
            pg.mouse.move(r[0] + r[2] * 0.1, y); pg.mouse.down()
            for k in range(1, 41):
                pg.mouse.move(r[0] + r[2] * (0.1 + 0.02 * k), y + 30 * math.sin(k / 6))
            pg.mouse.up(); pg.wait_for_timeout(150)
        live = alpha(pg, "#canvas")
        pg.evaluate("() => clearAndRestore(() => paintStrokesStatic(strokes))")
        pg.wait_for_timeout(150)
        still = alpha(pg, "#canvas")
        # Play, read as it ends: Stop paints the drawing still again after it.
        pg.evaluate("""() => { const o = window.stopPlayback; window.stopPlayback = function () {
            const d = ctx.getImageData(0, 0, canvas.width, canvas.height).data; let s = '';
            for (let i = 3; i < d.length; i += 4) s += String.fromCharCode(d[i]);
            window.__end = [canvas.width, canvas.height, s]; window.stopPlayback = o; return o.apply(this, arguments); }; }""")
        pg.click("#recordBtn")                    # Done: Play shows
        pg.wait_for_timeout(300)
        pg.evaluate("() => setPauseMode('keep')")
        pg.click("#playBtn")
        pg.wait_for_function("() => !!window.__end", timeout=30000)
        w_, h_, s_ = pg.evaluate("() => window.__end")
        played = (w_, h_, s_.encode("latin-1"))
        off = pg.evaluate("() => strokeLayersOn()")
        same = {"inked": inked(still), "live/still": compare(live, still), "played/still": compare(played, still)}
        check("stroke layers off: the Pad's live Pencil line and its Play are the drawing at rest, laid whole through"
              " the tooth (never a piece at a time)", off is False and same["inked"] > 2000
              and same["live/still"] == (0, 0) and same["played/still"][0] <= 40, json.dumps(same))
        check("stroke layers off, Pad: no errors", not errs, "; ".join(errs[:3]))
        ctx.close()
        # A see-through Pen line with the switch off is still painted straight
        # through, darker where its round ends overlap (a fresh Pad: after
        # Done it is locked).
        ctx, pg, errs = open_pad(b)
        r = pg.evaluate("() => { const q = canvas.getBoundingClientRect(); return [q.x, q.y, q.width, q.height]; }")
        pg.evaluate("() => { window.SKRIBL_STROKE_LAYERS = false; bgGrain = 'rough'; layGrain(); SkriblBrush.setBrush('pen'); strokeOpacity = 0.4; }")
        yp = r[1] + r[3] * 0.1                     # above the two Pencil lines
        pg.mouse.move(r[0] + r[2] * 0.2, yp); pg.mouse.down()
        for k in range(1, 31):
            pg.mouse.move(r[0] + r[2] * (0.2 + 0.006 * k), yp)
        pg.mouse.up(); pg.wait_for_timeout(150)
        band = """(yp) => { const q = canvas.getBoundingClientRect(), k = canvas.height / q.height;
          const y0 = Math.max(0, Math.floor((yp - q.y - 14) * k)), y1 = Math.ceil((yp - q.y + 14) * k);
          const d = ctx.getImageData(0, y0, canvas.width, y1 - y0).data;
          const a = {}; for (let i = 3; i < d.length; i += 4) if (d[i] > 8) a[d[i]] = (a[d[i]] || 0) + 1;
          const v = Object.keys(a).map(Number).sort((x, y) => a[y] - a[x]); return { most: v[0], top: Math.max(...v) }; }"""
        pen = {"live": pg.evaluate(band, yp)}
        pg.evaluate("""(band) => { const f = eval(band), o = window.stopPlayback; window.stopPlayback = function () {
            window.__band = f(window.__yp); window.stopPlayback = o; return o.apply(this, arguments); }; }""", band)
        pg.evaluate("(yp) => { window.__yp = yp; }", yp)
        pg.click("#recordBtn")
        pg.wait_for_timeout(300)
        pg.evaluate("() => setPauseMode('keep')")
        pg.click("#playBtn")
        pg.wait_for_function("() => !!window.__band", timeout=30000)
        pen["played"] = pg.evaluate("() => window.__band")
        # One pass of 40% ink is 102 of 255; walked, its pieces overlap and
        # most of the line is darker (163, Dec 17); on a layer, 102.
        check("stroke layers off: a see-through Pen line is still painted straight through, live and played, darker"
              " than one pass where its pieces overlap, as the switch says",
              all(bool(v["most"]) and v["most"] > 102 + 25 for v in pen.values()), json.dumps(pen))
        check("stroke layers off, the Pen line: no errors", not errs, "; ".join(errs[:3]))
        ctx.close()

        # THE LINK PAGE, its viewer's switch off: played to the end, the
        # drawing it showed still before Play.
        lines = [p for p in wave(816, 612, 0.35, PENCIL, "pencil", 5, 10)]
        more = wave(816, 612, 0.65, PENCIL, "pencil", 4, 9)
        for q in more:
            q["t"] += lines[-1]["t"] + 300
        sid = post([{"strokes": lines + more, "strokeGroups": [len(lines), len(more)],
                     "background": {"color": "#f6f2ea", "grain": "rough"}}], "Layers off")
        c2 = b.new_context(**DESK)
        c2.add_init_script("try { localStorage.setItem('skribl_stroke_layers', 'off'); } catch (e) {}")
        lp = c2.new_page()
        errs = []
        lp.on("pageerror", lambda x: errs.append(str(x)))
        lp.goto(f"{BASE}/s/{sid}", wait_until="load"); lp.wait_for_timeout(2500)
        before = alpha(lp, "#canvas")
        lp.click("#playerPlayBtn")
        lp.wait_for_function("""() => { const e = document.getElementById('playerProgress');
          return e && +e.getAttribute('aria-valuenow') >= +(e.getAttribute('aria-valuemax') || 100); }""", timeout=30000)
        lp.wait_for_timeout(400)
        after = alpha(lp, "#canvas")
        lk = {"off": lp.evaluate("() => strokeLayersOn()") is False, "inked": inked(before),
              "played/still": compare(after, before)}
        check("stroke layers off, link page: its replay ends on the drawing it showed at rest, the Pencil laid whole",
              lk["off"] and lk["inked"] > 2000 and lk["played/still"][0] <= 40, json.dumps(lk))
        check("stroke layers off, link page: no errors", not errs, "; ".join(errs[:3]))
        c2.close()

        # EVERY REPLAY AND EXPORT asks the one helper. A compositor made
        # anywhere else is a place that decides on the switch alone again.
        import re as _re
        here = os.path.dirname(os.path.abspath(__file__))
        st = os.path.join(here, "..", "skribl", "static")
        stray = []
        for name in sorted(os.listdir(st)):
            if not name.endswith(".js"):
                continue
            src = open(os.path.join(st, name), encoding="utf-8").read().split("\n")
            top = None
            for n, line in enumerate(src, 1):
                m = _re.search(r"\bfunction (\w+)\s*\(", line)   # the nearest named function above
                if m:
                    top = m.group(1)
                if "makeStrokeCompositor(" in line and not line.startswith("function makeStrokeCompositor("):
                    code = line.split("//")[0]
                    if "makeStrokeCompositor(" in code and not (name == "app.js" and top in ("strokeCompositor", "paintStrokesStatic")):
                        stray.append(f"{name}:{n} ({top})")
        check("every replay, seek and export of the Pad takes its compositor from app.js strokeCompositor (only it and"
              " the still paint, which lays a Pencil whole without one, make one)", not stray, "; ".join(stray[:6]))

    # --------------------------------------------------------------- mirror
    if part("mirror"):
        print("\nFLIP'S MIRROR — a live Pencil line and its reflection laid whole, as they will rest")
        ctx = b.new_context(**DESK)
        fq = ctx.new_page()
        errs = []
        fq.on("pageerror", lambda x: errs.append(str(x)))
        fq.goto(BASE + "/flip", wait_until="load")
        fq.wait_for_timeout(1500)
        fq.evaluate("""() => { const t = document.querySelector('.skribl-hint'); if (t) t.click();
          setGrain('rough'); SkriblMirror.setMode('vertical'); SkriblBrush.setBrush('pencil');
          color = '#1f1b2e'; strokeOpacity = 1; size = 9; render(); }""")
        # A hex, as the colour well gives: the Pencil makes its own rgba of it
        # (lib/brushes.js colorFor), and a colour it cannot read lays no Pencil
        # at all, live or at rest, so a check drawn in one could not fail.
        if fq.evaluate("() => { if (_flipDrawerCtl.current()) { _flipDrawerCtl.open(null); return true; } return false; }"):
            fq.wait_for_timeout(450)
        bx = fq.locator("#pad").bounding_box()
        fq.mouse.move(bx["x"] + bx["width"] * 0.08, bx["y"] + bx["height"] * 0.5)
        fq.mouse.down()
        for k in range(1, 41):
            fq.mouse.move(bx["x"] + bx["width"] * (0.08 + 0.008 * k), bx["y"] + bx["height"] * (0.5 + 0.12 * math.sin(k / 5)))
            fq.wait_for_timeout(12)
        fq.wait_for_timeout(300)
        live = light(fq, "#pad")          # the pen still down: the line and its reflection, live
        fq.mouse.up()
        fq.wait_for_timeout(300)
        fq.evaluate("() => render()")
        fq.wait_for_timeout(200)
        rest = light(fq, "#pad")          # lifted: the reflection a line of its own, laid whole
        w, h = live[0], live[1]

        def half(x0, x1):
            n = inked_ = 0
            for y in range(h):
                row = y * w
                for x in range(x0, x1):
                    a, z = live[2][row + x], rest[2][row + x]
                    if z < 225:
                        inked_ += 1
                    if abs(a - z) > 12:
                        n += 1
            return {"inked": inked_, "differ": n}
        line, mirrored = half(0, w // 2 - 2), half(w // 2 + 2, w)
        fq.evaluate("() => SkriblMirror.setMode('off')")
        # Laid piece by piece, about a tenth of the inked pixels differ from
        # the line at rest (260 of 2311, Dec 17); laid whole, none.
        check("Flip's mirror: a live Pencil line and its reflection are each laid whole through the paper's"
              " tooth, as they will rest once the pen lifts (the same pixels), never piece by piece",
              all(r["inked"] > 1000 and r["differ"] <= r["inked"] // 200 for r in (line, mirrored)),
              json.dumps({"line": line, "reflection": mirrored}))
        check("no errors", not errs, "; ".join(errs[:3]))
        ctx.close()

    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
sys.exit(1 if bad or not results else 0)
