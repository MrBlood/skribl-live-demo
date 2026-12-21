"""WATERCOLOR, STEP 1 (the owner's "All yes", Dec 16, to the watercolor mock's A
and A: a sixth brush under Ink, its paints in the colour row, the paper's
buttons in the drawer, built in steps, the Pad first). Its paint is water on
the paper (lib/watercolor.js), worked out as it dries, and every replay paints
it again from the drawing's points, so the replay is the painting.

  engine  The water, in a page: the same painting twice the same, cell for
          cell; a replay of what the Pad recorded (two takes, Wet paper, a
          mix, a tilt, a dry brush, clear water, Done) paints what the Pad
          painted, asked whole, a step at a time, or scrubbed back and forth;
          shown red three ways (points at their own times, not the water's
          earliest; Done only setting the paint; points 7 ms off); an hour
          of dry paper skipped is the hour stepped; undo's kept water puts
          the paper back; a take's drying leaves the clock where it was; a
          frame's deadline is kept between points, not only inside a step
          (a frame behind ran on through a whole line, Dec 20), and the
          water laid a point an ask is the water asked whole.
  source  The water's own path uses no sine, cosine, tangent, hypot or random
          (approximated differently by each browser's engine): only the
          colours, which never feed back, use pow, log and exp.
  server  A water line's first point keeps its paint and settings (`pen:
          'water'`, `wc`), checked key by key (validation.py); a moment of the
          paper's is a one-point line; anything else under `wc`, or `wc` off
          a water line, is refused; posted and read back, all kept.
  pad     The drawer: Watercolor the drawer's width under Ink, its settings
          and the paper's buttons shown for it alone; while it is the brush
          the colour row says Paint and holds the tin's paints and clear water,
          the tins and the paint's own words; Flip has Watercolor too (step 2,
          verify_flipwater) and opens on it as the Pad keeps it. Painting lays
          no ink: the water's own layer holds it.
  trip    Painted in the Pad (a wash, Wet paper, a mix, a tilt, a dry brush),
          Done; the Pad's water, its Play's, the link page's at rest and the
          feed's player's played to its end are the same water, cell for cell.
  history Undo, Undo then Redo, a reload bringing the draft back, a new paper
          and Mirror's copies: each time the Pad's water is a fresh replay's.
  lens    The eyedropper and its lens read the paint (FUTURE.md 6ax): over a
          dried wash the colour they read is the wash as painted there, not
          the paper under it.
  recolour The Pad's Recolor gives a painted line the new colour as its paint
          (the owner's yes, Dec 17, W2; lib/recolor.js painted): the paint
          that looks most like the pen's colour, the water worked out again
          in it, one step of undo and one recolour kept; a second tap changes
          nothing; Undo puts the old paint back, and its water.

WATERCOLOR_ONLY=<part>[,<part>] runs those parts only (calibration).
"""
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assertions import make_check  # noqa: E402

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
ROOT = Path(__file__).resolve().parents[1]
results = []
check = make_check(results)
ONLY = {x.strip() for x in os.environ.get("WATERCOLOR_ONLY", "").split(",") if x.strip()}


def part(x):
    return not ONLY or x in ONLY


if ONLY:
    print(f"WATERCOLOR_ONLY={','.join(sorted(ONLY))}: part of the suite, not its run")

ENGINE = r"""() => {
  const W = window.SkriblWatercolor, R = [];
  const check = (name, ok, more) => R.push([name, !!ok, more || '']);
  const print = (wc) => { const s = wc.snapshot(); let h = 2166136261 >>> 0;
    const eat = (a) => { const u = new Uint8Array(a.buffer, a.byteOffset, a.byteLength); for (let i = 0; i < u.length; i++) { h ^= u[i]; h = Math.imul(h, 16777619) >>> 0; } };
    ['H', 'S', 'R', 'B', 'E', 'RUN'].forEach(k => eat(s[k]));
    s.paints.forEach(p => { h ^= p.p; h = Math.imul(h, 16777619) >>> 0; eat(p.P); eat(p.D); eat(p.U); });
    return (h >>> 0).toString(16) + '/' + s.steps + '/' + s.held; };
  const reach = (wc, ms) => { for (let i = 0; i < 1e6 && !wc.to(ms); i++); };
  const dryOut = (wc) => { for (let i = 0; i < 1e6 && !wc.settle(); i++); };
  const OPTS = { w: 360, h: 280, paper: 'cold', ground: '#f6f2ea' };
  /* THE PAD'S RULES (editor_draw.js), here without a screen: the take's own clock, the water's clock
     (sum, last), frames that run on their own and now and then land after a point's own time, each
     point written at the later of its own time and the water's earliest (`clamp`), a closing point
     where a brush lifts once the water has moved on, a moment of the paper's a one-point line, Done
     drying it out. Events: ['line', brush, [[x, y, size, tTake], ...]], ['moment', do, a, tTake], ['done', tTake]. */
  function pad(takes, clamp) {
    const wc = W.create(OPTS.w, OPTS.h, OPTS), strokes = [];
    let sum = 0, frame = 0;
    for (const events of takes) {
      let last = null, now = 0;
      const frames = (until) => { while (now < until) { now += (frame++ % 3 ? 16 : 9); if (last != null) wc.to(sum + (now - last)); } };
      const write = (t) => {
        let ext = last == null ? sum : sum + Math.max(0, t - last);
        const early = wc.earliest();
        if (clamp && last != null && ext < early) { t += early - ext; ext = early; }
        sum = ext; last = t; reach(wc, sum); return t;
      };
      for (const ev of events) {
        if (ev[0] === 'line') {
          const brush = ev[1], pts = [];
          ev[2].forEach(([x, y, size, t0], i) => {
            frames(t0 + (i % 3) * 12);
            const t = write(t0), p = { x, y, size, t, color: 'rgba(79, 163, 214, 0.55)' };
            if (!i) { p.start = true; p.pen = 'water'; p.wc = brush; }
            strokes.push(p); pts.push(p); wc.line(pts, pts.length - 1, brush, sum);
          });
          const up = ev[2][ev[2].length - 1][3] + 400; frames(up);
          if (Math.max(sum + Math.max(0, up - last), wc.earliest()) > sum) {
            const lp = pts[pts.length - 1], t = write(up), p = { x: lp.x, y: lp.y, size: lp.size, t, color: lp.color };
            strokes.push(p); pts.push(p); wc.line(pts, pts.length - 1, brush, sum);
          }
          wc.lift();
        } else {
          const tm = ev[0] === 'done' ? ev[1] : ev[3]; frames(tm);
          const d = ev[0] === 'done' ? { do: 'done' } : ev[2] != null ? { do: ev[1], a: ev[2] } : { do: ev[1] };
          const t = write(tm);
          strokes.push({ x: 0, y: 0, size: 0.01, t, color: 'rgba(0, 0, 0, 0)', start: true, pen: 'water', wc: d });
          if (d.do === 'wet') wc.wet(); else if (d.do === 'dry') wc.dry(); else if (d.do === 'tilt') wc.tilt(d.a); else dryOut(wc);
        }
      }
    }
    return { wc, strokes };
  }
  const WET = { p: [['cerulean', 1]], w: 7, b: 70, g: 70, e: 55 }, MIX = { p: [['rose', 0.6], ['hansa', 0.4]], w: 5, b: 50, g: 80, e: 40 },
        DRYB = { p: [['sienna', 1]], w: 2, b: 20, g: 85, e: 30 }, CLEAR = { p: [], w: 9, b: 60, g: 10, e: 20 };
  const sweep = (x0, y0, x1, y1, n, t0, ms, s) => Array.from({ length: n + 1 }, (_, i) => [Math.round((x0 + (x1 - x0) * i / n) * 100) / 100, Math.round((y0 + (y1 - y0) * i / n) * 100) / 100, Math.round(s * (0.8 + 0.1 * (i % 3)) * 100) / 100, Math.round(t0 + ms * i / n)]);
  const TAKES = [
    [['moment', 'wet', null, 300], ['line', WET, sweep(30, 60, 330, 70, 22, 800, 1100, 44)], ['line', MIX, sweep(60, 160, 300, 120, 18, 2600, 900, 36)],
     ['moment', 'tilt', 30, 4200], ['line', DRYB, sweep(80, 230, 300, 240, 16, 9000, 700, 28)], ['done', 10600]],
    [['line', CLEAR, sweep(120, 100, 240, 110, 10, 500, 600, 40)], ['line', WET, sweep(200, 40, 210, 250, 14, 1900, 800, 30)], ['done', 4000]]];
  const replay = (strokes, stepwise) => {
    const T = W.track(strokes, OPTS);
    if (stepwise) {
      for (let k = 0; k <= strokes.length; k++) { while (!T.reach(k, -1)); if (k < strokes.length) while (!T.toward(k + 1, 0.5, -1)); }
      while (!T.end(-1));
    } else { T.reach(strokes.length); T.end(); }
    return T;
  };
  // 1. the same timeline twice
  const P1 = pad(TAKES, true), P2 = pad(TAKES, true);
  check('the same painting, painted twice the Pad\'s way, comes out the same, cell for cell', print(P1.wc) === print(P2.wc), print(P1.wc));
  // 2. the Pad against its replay
  const live = print(P1.wc), T = replay(P1.strokes);
  check('a replay of what the Pad recorded, through the replay\'s helper (SkriblWatercolor.track), paints what the Pad painted, cell for cell: two takes, Wet paper, a mix, a tilt, a dry brush, clear water, two Dones', print(T.water) === live, live + ' ' + print(T.water));
  check('...asked a step at a time, the water moved partway across each gap, it paints the same', print(replay(P1.strokes, true).water) === live);
  const S = W.track(P1.strokes, OPTS), N = P1.strokes.length;
  for (const k of [N, Math.floor(N / 3), Math.floor(N * 0.8), 2, N - 1, Math.floor(N / 2), N]) { S.seek(k); S.reach(k); }
  S.end(); S.seek(5); S.reach(N); S.end();
  check('...scrubbed back and forth (each seek back from a state it saved on the way, or the start) and on to the end, the same, and it saved states to seek from', print(S.water) === live && S.saved() > 0, print(S.water) + ' saved ' + S.saved());
  // instruments
  const P3 = pad(TAKES, false);
  check('...the instrument: a Pad that recorded its points at their own times, not the water\'s earliest, does not match its replay', print(replay(P3.strokes).water) !== print(P3.wc));
  const noDone = P1.strokes.map(q => q.wc && q.wc.do === 'done' ? Object.assign({}, q, { wc: { do: 'dry' } }) : q);
  check('...nor does a replay whose Dones set the paint without drying it out', print(replay(noDone).water) !== live);
  const off = P1.strokes.map(q => Object.assign({}, q, { t: q.t + (q.start ? 0 : 7) }));
  check('...nor one whose points are 7 ms off', print(replay(off).water) !== live);
  // 3. the dry skip
  const gap = (stepwise) => { const wc = W.create(200, 160, { paper: 'hemp', ground: '#ffffff' });
    const R1 = Object.assign({ p: [['rose', 1]] }, WET), U2 = Object.assign({ p: [['ultra', 1]] }, WET);
    const a = [{ x: 20, y: 20, size: 40 }, { x: 150, y: 100, size: 40 }];
    reach(wc, 0); wc.line(a, 0, R1, 0); reach(wc, 400); wc.line(a, 1, R1, 400); wc.lift();
    if (stepwise) { for (let t = 400; t <= 3600000; t += 500) wc.to(t); } else reach(wc, 3600000);
    const c = [{ x: 30, y: 120, size: 40 }, { x: 170, y: 40, size: 40 }];
    reach(wc, 3600250); wc.line(c, 0, U2, 3600250); reach(wc, 3600600); wc.line(c, 1, U2, 3600600); wc.lift(); reach(wc, 3610000); return wc; };
  check('an hour skipped while the paper is dry paints the same as the hour stepped through', print(gap(true)) === print(gap(false)));
  // 4. undo
  const u = W.create(320, 260, { paper: 'rough', ground: '#ffffff' }), L = TAKES[0][1][2].map(([x, y, size]) => ({ x, y, size }));
  for (let i = 0; i < L.length; i++) { reach(u, i * 50); u.line(L, i, WET, i * 50); } u.lift(); reach(u, 1500);
  const before = print(u), snap = u.snapshot();
  for (let i = 0; i < L.length; i++) { reach(u, 1600 + i * 50); u.line(L, i, MIX, 1600 + i * 50); } u.lift(); reach(u, 4000);
  const mid = print(u); u.restore(snap);
  check('undo: a line painted, then the water kept from before it put back, is the paper as it was, wet paint and all', print(u) === before && mid !== before);
  // 5. a take's drying leaves the drawing's clock where it was
  const d = W.create(320, 260, { paper: 'cold', ground: '#ffffff' });
  for (let i = 0; i < L.length; i++) { reach(d, i * 50); d.line(L, i, WET, i * 50); } d.lift();
  const ms = d.ms(), wet = d.busy(); dryOut(d);
  check('a take\'s end dries the paper out while the drawing\'s clock waits: the same time after as before', wet && !d.busy() && d.ms() === ms && d.earliest() === Math.ceil(ms), ms + ' -> ' + d.ms());
  // 6. no water, and the test a player makes
  const T5 = W.track([{ x: 1, y: 2, size: 3, t: 0, start: true }, { x: 4, y: 5, size: 3, t: 20 }], OPTS);
  check('a drawing with no water: the helper makes none and every ask is answered at once', !T5.has && T5.water === null && T5.reach(2) && T5.end());
  check('SkriblWatercolor.has finds a water line only at a line\'s first point', W.has(P1.strokes) && !W.has([{ start: true }, { pen: 'water' }]) && W.has([{ pen: 'water' }]));
  // 7. the paints are the server's
  check('the paints are the fourteen the server knows (validation.py WATER_PAINTS), each with its own words', W.PAINTS.length === 14 && W.PAINTS.every(p => p.say && p.name), W.PAINTS.map(p => p.id).join(','));
  // 8. THE DEADLINE BETWEEN POINTS (Dec 20): a line whose points are a step or less apart, each laid in
  //    one step of water, done in time; a frame's ask past its deadline lays one, not the whole line (a
  //    frame behind on its water ran on through a wet sky's line for a third of a second at 16x)
  const fine = Array.from({ length: 61 }, (_, i) => Object.assign({ x: 30 + 5 * i, y: 80 + (i % 4), size: 36, t: 30 * i, color: 'rgba(79, 163, 214, 0.55)' }, i ? {} : { start: true, pen: 'water', wc: WET }));
  const D = W.track(fine, OPTS);
  D.reach(fine.length, performance.now() - 1);
  const laid = D.at();
  let asks = 1;
  while (!D.reach(fine.length, performance.now() - 1) && asks < 1e5) asks++;
  check('a frame\'s deadline is kept between points too: past it, one ask lays one point of a line, not the whole line (each point its one step of water, each step done in time), and asked again it goes on to the end',
        laid <= 2 && D.at() === fine.length && asks >= fine.length - 2, laid + ' of ' + fine.length + ' points laid by the first ask; ' + asks + ' asks in all');
  for (let g = 0; g < 1e5 && !D.end(); g++);
  check('...and the water it paints, a point an ask, is the water asked whole', print(D.water) === print(replay(fine).water), print(D.water));
  return { results: R, paints: W.PAINTS.map(p => p.id), tins: W.PALETTES.map(t => t.id + ':' + t.paints.join('+')) };
}"""
PRINT = """(wc) => { const s = wc.snapshot(); let h = 2166136261 >>> 0;
  const eat = (a) => { const u = new Uint8Array(a.buffer, a.byteOffset, a.byteLength); for (let i = 0; i < u.length; i++) { h ^= u[i]; h = Math.imul(h, 16777619) >>> 0; } };
  ['H', 'S', 'R', 'B', 'E', 'RUN'].forEach(k => eat(s[k]));
  s.paints.forEach(p => { h ^= p.p; h = Math.imul(h, 16777619) >>> 0; eat(p.P); eat(p.D); eat(p.U); });
  return (h >>> 0).toString(16) + '/' + s.steps + '/' + s.held; }"""
# A REPLAY'S WATER, READ AS IT IS LAID (X3: a replay's water is worked out on a
# helper thread, whose engine this page cannot read): drawn a pixel a cell on a
# canvas of its own, as every player lays it, and printed. The Pad's own (an
# engine), a replay's track and a helper's pictures all draw.
PIC = """(w) => { const z = w && (w.size || (w.water && w.water.size)); if (!z || !w.draw) return null;
  const cols = z.cols, rows = z.rows, c = document.createElement('canvas'); c.width = cols; c.height = rows; const x = c.getContext('2d');
  x.setTransform(cols / z.w, 0, 0, rows / z.h, 0, 0); w.draw(x);
  const d = x.getImageData(0, 0, cols, rows).data; let h = 2166136261 >>> 0, inked = 0;
  for (let i = 0; i < d.length; i++) { h ^= d[i]; h = Math.imul(h, 16777619) >>> 0; if ((i & 3) === 3 && d[i]) inked++; }
  return (h >>> 0).toString(16) + '/' + inked; }"""
FRESH = """() => { const lg = getCanvasLogicalSize();
  const tr = SkriblWatercolor.track(strokes, { w: Math.round(lg.width), h: Math.round(lg.height), paper: bgGrain || '', ground: bgColor });
  tr.reach(strokes.length); tr.end(); return tr.water; }"""
ERRS = []
DESK = dict(viewport={"width": 1280, "height": 860})
PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True)


def watch(pg, tag):
    pg.on("pageerror", lambda e: ERRS.append(f"{tag} pageerror: {e}"))
    pg.on("console", lambda m: ERRS.append(f"{tag} console: {m.text[:200]}") if m.type == "error" else None)


def pad(b, size=DESK, brush=True):
    ctx = b.new_context(**size)
    pg = ctx.new_page()
    watch(pg, "pad")
    pg.goto(BASE + "/skribl-pad")
    pg.wait_for_timeout(1500)
    pg.evaluate("() => { window.SkriblHints && SkriblHints.hide && SkriblHints.hide(); }")
    if brush:   # picked as a person picks it: the drawer, its Brush tile, Watercolor
        pg.click("#penToolBtn")
        pg.wait_for_timeout(400)
        pg.click(".dp-tile[data-dp=brush]")
        pg.wait_for_timeout(300)
        pg.click("[data-brush=watercolor]")
        pg.wait_for_timeout(300)
    return ctx, pg


def stroke(pg, pts, rest=0):
    """A line on the canvas with a real mouse, the drawer closed first (a press
    with it open only closes it), the canvas measured where it then stands."""
    pg.evaluate("() => typeof openDrawer === 'function' && openDrawer(null)")
    pg.wait_for_timeout(350)
    x0, y0, w, h = pg.evaluate("() => { const r = document.getElementById('canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    pg.mouse.move(x0 + pts[0][0] * w, y0 + pts[0][1] * h)
    pg.mouse.down()
    for fx, fy in pts[1:]:
        pg.mouse.move(x0 + fx * w, y0 + fy * h, steps=3)
        pg.wait_for_timeout(18)
    if rest:
        pg.wait_for_timeout(rest)
    pg.mouse.up()


def done_and_dry(pg):
    pg.evaluate("() => recordBtn.click()")   # Done
    pg.wait_for_timeout(300)
    for _ in range(400):
        if pg.evaluate("() => !!PW.wc && !PW.busy && !PW.wc.busy() && !PW.raf"):
            return True
        pg.wait_for_timeout(100)
    return False


def drawer(pg, sel):
    """The draw drawer open on the Brush tile, when `sel` is not on screen."""
    if not pg.evaluate("(s) => { const e = document.querySelector(s); return !!e && !!e.offsetParent; }", sel):
        pg.click("#penToolBtn")
        pg.wait_for_timeout(400)
        if pg.evaluate("() => document.getElementById('dpBrush').hidden"):
            pg.click(".dp-tile[data-dp=brush]")
            pg.wait_for_timeout(300)


A = [(0.15 + 0.035 * i, 0.3 + 0.02 * (i % 3)) for i in range(18)]
B = [(0.2 + 0.03 * i, 0.55 - 0.012 * i) for i in range(16)]
C = [(0.15 + 0.04 * i, 0.75) for i in range(14)]

from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as pw:
    b = pw.chromium.launch()

    # ------------------------------------------------------------------ engine
    if part("engine"):
        print("\nENGINE — the water, in a page")
        ctx, pg = pad(b, brush=False)
        got = pg.evaluate(ENGINE)
        for name, ok, more in got["results"]:
            check(name, ok, more)
        ENGINE_PAINTS = got["paints"]
        ctx.close()

    # ------------------------------------------------------------------ source
    if part("source"):
        print("\nSOURCE — the same water in every browser")
        src = (ROOT / "skribl/static/lib/watercolor.js").read_text(encoding="utf-8")
        code = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
        code = re.sub(r"//[^\n]*", "", code)
        bad = re.findall(r"Math\.(sin|cos|tan|asin|acos|atan2?|hypot|random|cbrt|expm1|log1p)\b", code)
        check("the water's own path takes no Math.sin, cos, tan, hypot or random (each browser approximates them its own"
              " way); its sine is made of adds and multiplies (dsin)", not bad and "function dsin(" in code, f"{bad}")
        colour = {f: len(re.findall(rf"Math\.{f}\(", code)) for f in ("pow", "log", "exp")}
        check("...and only the colours, which never feed back into the water, use pow, log and exp: two, one and one"
              " (lin and its table, ksOf, km)", colour == {"pow": 2, "log": 1, "exp": 1}, json.dumps(colour))

    # ------------------------------------------------------------------ server
    if part("server"):
        print("\nSERVER — a water line's paint, checked key by key")
        from skribl import validation as V
        ok = {"p": [["ultra", 0.7], ["phthalo", 0.3]], "w": 6, "b": 60, "g": 70, "e": 50}

        def pt(**k):
            return dict({"x": 1, "y": 2, "size": 3, "color": "#000000", "t": 4, "start": True}, **k)

        good = {"a water line": pt(pen="water", wc=ok), "clear water": pt(pen="water", wc=dict(ok, p=[])),
                "Wet paper": pt(pen="water", wc={"do": "wet"}), "a tilt of 30": pt(pen="water", wc={"do": "tilt", "a": 30}),
                "Done": pt(pen="water", wc={"do": "done"})}
        bad = {"a tilt of 61": pt(pen="water", wc={"do": "tilt", "a": 61}), "a water line with no paint": pt(pen="water"),
               "paint off a water line": pt(wc=ok), "paint on an Ink line": pt(pen="ink", wc=ok),
               "three paints": pt(pen="water", wc=dict(ok, p=[["ultra", .3], ["rose", .3], ["sap", .4]])),
               "a paint it has not got": pt(pen="water", wc=dict(ok, p=[["gold", 1]])),
               "Water 13": pt(pen="water", wc=dict(ok, w=13)), "a true for Bleed": pt(pen="water", wc=dict(ok, b=True)),
               "a key of its own": pt(pen="water", wc=dict(ok, z=1)), "degrees on Dry paper": pt(pen="water", wc={"do": "dry", "a": 3}),
               "a moment it has not got": pt(pen="water", wc={"do": "boil"})}
        g = {k: V._validate_points([v], "s", 10 ** 6)[0] for k, v in good.items()}
        r = {k: V._validate_points([v], "s", 10 ** 6)[0] for k, v in bad.items()}
        check("the server keeps a water line's paint and the paper's moments (Wet paper, a tilt, Done), and measures"
              " none of it as stray", all(v is None for v in g.values())
              and all(V._point_remainder(v) is None for v in good.values()), json.dumps(g))
        check("...and refuses each wrong one: " + ", ".join(bad), all(r.values()), json.dumps(r)[:400])
        if part("engine"):
            check("...the paints it knows are the engine's fourteen", sorted(V.WATER_PAINTS) == sorted(ENGINE_PAINTS),
                  f"{sorted(V.WATER_PAINTS)} {sorted(ENGINE_PAINTS)}")
        # posted and read back
        stk = [dict(x=40 + 8 * i, y=60 + (i % 4) * 3, size=30, t=i * 30, color="rgba(79, 163, 214, 0.55)") for i in range(20)]
        stk[0].update(start=True, pen="water", wc=ok)
        stk.append(dict(x=0, y=0, size=0.01, t=700, color="rgba(0, 0, 0, 0)", start=True, pen="water", wc={"do": "tilt", "a": 20}))
        body = {"version": 2, "schemaVersion": 2, "playbackMode": "replay", "canvasSize": {"cssWidth": 400, "cssHeight": 300},
                "frames": [{"strokes": stk, "strokeGroups": [20, 1]}], "title": "Water kept", "visibility": "unlisted"}
        req = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                sid = json.loads(resp.read()).get("id")
            back = json.loads(urllib.request.urlopen(f"{BASE}/api/skribls/{sid}", timeout=30).read())
            fr = ((back.get("skribl") or back).get("frames") or [{}])[0].get("strokes", [])
            kept = [(q.get("pen"), q.get("wc")) for q in fr if q.get("start")]
        except Exception as exc:  # noqa: BLE001 -- a red row, never a stop
            kept = f"{type(exc).__name__}: {exc}"
        check("posted and read back, the water line's paint and the tilt are where they were",
              kept == [("water", ok), ("water", {"do": "tilt", "a": 20})], json.dumps(kept)[:300])

    # ------------------------------------------------------------------ pad
    if part("pad"):
        print("\nPAD — the drawer, and painting")
        ctx, pg = pad(b, size=PHONE, brush=False)
        pg.tap("#penToolBtn")
        pg.wait_for_timeout(700)
        pg.tap(".dp-tile[data-dp=brush]")
        pg.wait_for_timeout(500)
        before = pg.evaluate("""() => ({ names: [...document.querySelectorAll('#brushSeg [data-brush]')].map(b => b.dataset.brush),
          wide: [...document.querySelectorAll('#brushSeg .dp-wide')].map(b => b.dataset.brush), sets: !document.getElementById('wcSets').hidden,
          label: document.querySelector('.color-section > .draw-section-label').textContent })""")
        pg.tap("[data-brush=watercolor]")
        pg.wait_for_timeout(500)
        after = pg.evaluate("""() => { const vis = (id) => { const e = document.getElementById(id); return !!e && getComputedStyle(e).display !== 'none' && !e.hidden; };
          return { tile: document.querySelector('.dp-tile[data-dp=brush] .dp-v').textContent, sets: vis('wcSets'), ink: vis('inkSets'),
            label: document.querySelector('.color-section > .draw-section-label').textContent, pens: vis('colorGroup'), paints: vis('paintGroup'),
            dots: [...document.querySelectorAll('#paintGroup [data-paint]')].map(b => b.dataset.paint),
            tins: [...document.querySelectorAll('#paintTins [data-tin]')].map(b => b.textContent),
            say: document.getElementById('paintSay').textContent,
            words: [...document.querySelectorAll('#wcSets .draw-section-label, #wcSets .dp-k')].map(e => e.textContent) }; }""")
        check("the drawer: Watercolor the drawer's width under Ink, the six in their order, its settings hidden until it is"
              " the brush", before["names"] == ["pen", "marker", "pencil", "airbrush", "ink", "watercolor"]
              and before["wide"] == ["ink", "watercolor"] and not before["sets"] and before["label"] == "Color", json.dumps(before))
        check("...picked: the tile says Watercolor; its settings (Water, Bleed, Pigment, Edges), the paper's (Wet paper, Dry paper,"
              " Let it dry, Wetness) and Tilt show, Ink's do not",
              after["tile"] == "Watercolor" and after["sets"] and not after["ink"]
              and after["words"] == ["Water", "Bleed", "Pigment", "Edges", "Wet paper", "Dry paper", "Let it dry", "Wetness", "Tilt"], json.dumps(after))
        check("...and the colour row says Paint and holds the tin's nine paints and clear water in place of the pen's colours,"
              " the five tins under them, and the paint's own words with Mix",
              after["label"] == "Paint" and not after["pens"] and after["paints"] and len(after["dots"]) == 10
              and after["dots"][-1] == "water" and len(after["tins"]) == 5 and after["say"].startswith("Cerulean.")
              and after["say"].endswith("Mix"), json.dumps(after)[:400])
        pg.tap("[data-brush=pen]")
        pg.wait_for_timeout(300)
        back = pg.evaluate("() => ({ label: document.querySelector('.color-section > .draw-section-label').textContent, pens: getComputedStyle(document.getElementById('colorGroup')).display !== 'none' })")
        check("...the Pen picked again: the colours come back, and the row says Color", back == {"label": "Color", "pens": True}, json.dumps(back))
        ctx.close()
        # EVERY NEW WORD READS, light and dark (the mock measured 8.58:1 or better): each one's ink
        # against the ground behind it, as the page paints them (the nearest painted grounds, blended).
        for scheme in ("light", "dark"):
            cx = b.new_context(color_scheme=scheme, **PHONE)
            cp = cx.new_page()
            watch(cp, "contrast")
            cp.goto(BASE + "/skribl-pad")
            cp.wait_for_timeout(1500)
            cp.evaluate("() => { window.SkriblHints && SkriblHints.hide && SkriblHints.hide(); }")
            cp.tap("#penToolBtn")
            cp.wait_for_timeout(600)
            cp.tap(".dp-tile[data-dp=brush]")
            cp.wait_for_timeout(400)
            cp.tap("[data-brush=watercolor]")
            cp.wait_for_timeout(500)
            cp.tap("[data-paint=rose]")
            cp.tap("[data-mix]")
            cp.tap("[data-paint=hansa]")
            cp.wait_for_timeout(300)
            low = cp.evaluate("""() => {
              const rgba = (s) => { const m = /rgba?\\(([^)]+)\\)/.exec(s || ''); if (!m) return null; const v = m[1].split(',').map(Number); return [v[0], v[1], v[2], v.length > 3 ? v[3] : 1]; };
              const lin = (c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
              const lum = (c) => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]);
              const over = (top, under) => [0, 1, 2].map(i => top[i] * top[3] + under[i] * (1 - top[3]));
              const ground = (el) => { const stack = []; for (let e = el; e; e = e.parentElement) { const c = rgba(getComputedStyle(e).backgroundColor); if (c && c[3] > 0) { stack.push(c); if (c[3] >= 1) break; } }
                let g = [255, 255, 255]; const root = rgba(getComputedStyle(document.body).backgroundColor); if (root && root[3] >= 1) g = root.slice(0, 3);
                for (let i = stack.length - 1; i >= 0; i--) g = over(stack[i], g); return g; };
              const sel = '[data-brush=watercolor] .dp-k, [data-brush=watercolor] .dp-v, #wcSets .draw-section-label, #wcSets .prop-val, #wcSets .dp-k, #wcSets .dp-v, '
                + '.color-section > .draw-section-label, #paintTins .paint-tin, #paintSay, #paintSay b, #paintSay .paint-mix, #paintShare label, #paintShare .prop-val';
              const out = [];
              document.querySelectorAll(sel).forEach(el => { if (!el.offsetParent || !el.textContent.trim()) return;
                const ink = rgba(getComputedStyle(el).color), g = ground(el), c = over(ink, g);
                const a = lum(c), z = lum(g), r = (Math.max(a, z) + 0.05) / (Math.min(a, z) + 0.05);
                out.push([el.textContent.trim().slice(0, 24), Math.round(r * 100) / 100]); });
              out.sort((x, y) => x[1] - y[1]); return out; }""")
            check(f"every word Watercolor adds to the drawer reads at 7:1 or more against what is behind it ({scheme}):"
                  " its name and line, its settings and their values, the paper's buttons, the tins, the paint's words and Mix",
                  len(low) >= 20 and low[0][1] >= 7, f"{len(low)} words, lowest {low[:3]}")
            cx.close()
        # Flip: Watercolor too since step 2, and a Pad's kept Watercolor is Flip's brush there
        fctx = b.new_context(**DESK)
        fp = fctx.new_page()
        watch(fp, "flip")
        fp.goto(BASE + "/skribl-pad")
        fp.evaluate("() => localStorage.setItem('skribl_brush', 'watercolor')")
        fp.goto(BASE + "/flip")
        fp.wait_for_timeout(1500)
        fl = fp.evaluate("() => ({ names: [...document.querySelectorAll('#brushSeg [data-brush]')].map(b => b.dataset.brush), brush: SkriblBrush.name(), kept: localStorage.getItem('skribl_brush') })")
        check("Flip has the six, Watercolor under Ink as on the Pad (step 2), and opens on Watercolor as the Pad keeps it",
              fl == {"names": ["pen", "marker", "pencil", "airbrush", "ink", "watercolor"], "brush": "watercolor", "kept": "watercolor"}, json.dumps(fl))
        fctx.close()
        # painting
        ctx, pg = pad(b)
        stroke(pg, A, rest=400)
        stroke(pg, B)
        pg.wait_for_timeout(600)
        st = pg.evaluate("""() => { const w = document.getElementById('canvas').__water, d = w.getContext('2d').getImageData(0, 0, w.width, w.height).data;
          let painted = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 20) painted++;
          const c = document.getElementById('canvas'), cd = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
          let ink = 0; for (let i = 3; i < cd.length; i += 4) if (cd[i] > 20) ink++;
          const firsts = strokes.filter((q, k) => q.start || !k);
          return { lines: firsts.length, water: firsts.every(q => q.pen === 'water' && q.wc && q.wc.p && q.wc.p[0][0] === 'cerulean'),
                   painted, ink, under: w.nextElementSibling === c, laid: PW.laid.length === strokes.length }; }""")
        check("painting: each line keeps its paint on its first point, lays no ink, and the water's own layer, under the ink"
              " canvas, holds the paint", st["lines"] == 2 and st["water"] and st["ink"] == 0 and st["painted"] > 2000
              and st["under"] and st["laid"], json.dumps(st))
        ctx.close()

    # ------------------------------------------------------------------ trip
    if part("trip"):
        print("\nTRIP — the Pad, its Play, the link page and the feed: one water")
        ctx, pg = pad(b)
        stroke(pg, A, rest=600)
        drawer(pg, "#wcWet")
        pg.click("#wcWet")
        pg.wait_for_timeout(300)
        drawer(pg, "[data-paint=rose]")
        pg.click("[data-paint=rose]")
        pg.click("[data-mix]")
        pg.click("[data-paint=hansa]")
        pg.evaluate("() => { const i = document.getElementById('paintShareRange'); i.value = '40'; i.dispatchEvent(new Event('input', {bubbles: true})); }")
        stroke(pg, B)
        drawer(pg, "#wcTilt")
        pg.evaluate("() => { const t = document.getElementById('wcTilt'); t.value = '30'; t.dispatchEvent(new Event('input', {bubbles: true})); t.dispatchEvent(new Event('change', {bubbles: true})); }")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { const i = document.getElementById('wcW'); i.value = '2'; i.dispatchEvent(new Event('input', {bubbles: true})); }")
        drawer(pg, "[data-paint=sienna]")
        pg.click("[data-paint=sienna]")
        stroke(pg, C)
        pg.wait_for_timeout(1000)
        rec = pg.evaluate("""() => strokes.filter((q, k) => q.start || !k).map(q => q.pen === 'water' ? (q.wc.do || ('line:' + q.wc.p.map(x => x[0]).join('+') + ':w' + q.wc.w)) : 'ink')""")
        dried = done_and_dry(pg)
        live = pg.evaluate(f"() => ({PRINT})(PW.wc)")
        rec2 = pg.evaluate("() => strokes.filter(q => q.wc && q.wc.do === 'done').length")
        check("the Pad keeps what was painted: a wash, Wet paper, a mix of two at 60 and 40, a tilt, a dry brush; Done ends"
              " the take on the water, which dries out", rec == ["line:cerulean:w5", "wet", "line:rose+hansa:w5", "tilt", "line:sienna:w2"]
              and rec2 == 1 and dried, json.dumps(rec))
        pg.evaluate("() => { replayChoice = 4; }")
        pg.click("#playBtn")
        t0, partway = time.time(), []
        while time.time() - t0 < 120 and pg.evaluate("() => playing"):
            partway.append(pg.evaluate("() => playTimeline && playTimeline.water ? [playTimeline.water.at(), strokes.length, playIndex, playTimeline.length] : null"))
            pg.wait_for_timeout(120)
        mid = [a for a in partway if a and 0 < a[0] < a[1] and a[2] < a[3]]   # the replay partway, and its water with it
        check("its Play works the water through as it replays: with the replay partway, the water is partway (not all at the end)",
              len(mid) >= 2, json.dumps(partway[:12]))
        play = pg.evaluate(f"() => playTimeline && playTimeline.water ? ({PIC})(playTimeline.water) : null")
        livepic = pg.evaluate(f"() => ({PIC})(PW.wc)")
        again = pg.evaluate(f"() => ({PRINT})(PW.wc) + (water === PW.wc ? '' : ' (not shown)')")
        ink = pg.evaluate("""() => { const c = document.getElementById('canvas'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
          let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 20) n++; return n; }""")
        check("its Play paints the same water, the Pad's own is shown again after, and the finished drawing laid again"
              " after Play puts no ink where the water lines are (its Play's as laid, its picture the Pad's)",
              play == livepic and again == live and ink == 0, f"{live} {livepic} {play} {again}; ink pixels {ink}")
        payload = pg.evaluate("""() => { const lg = getCanvasLogicalSize();
          return { version: 2, schemaVersion: 2, playbackMode: 'replay', canvasSize: { cssWidth: Math.round(lg.width), cssHeight: Math.round(lg.height) },
            frames: [{ strokes: SkriblPointWrite.frames([{ strokes }])[0].strokes, strokeGroups: strokeGroups.slice(), background: { color: bgColor, grain: bgGrain || '' } }],
            title: 'Watercolor round trip', visibility: 'public' }; }""")
        tok = next((c["value"] for c in ctx.cookies(BASE) if c["name"] == "skribl_csrf"), "")
        r = ctx.request.post(BASE + "/api/skribls", data=json.dumps(payload),
                             headers={"Content-Type": "application/json", "X-Skribl-CSRF": tok})
        sid = (r.json() or {}).get("id") if r.ok else None
        pg.close()
        link = feed = None
        fmid, fpart = [], []
        if sid:
            lp = ctx.new_page()
            watch(lp, "link")
            lp.goto(BASE + "/s/" + sid)
            for _ in range(300):
                if lp.evaluate("() => typeof water !== 'undefined' && !!water && !!water.ended && water.ended()"):
                    break
                lp.wait_for_timeout(100)
            link = lp.evaluate(f"() => typeof water !== 'undefined' && water ? ({PIC})(water) : null")
            lp.close()
            fp = ctx.new_page()
            watch(fp, "feed")
            fp.goto(BASE + "/feed")
            fp.wait_for_timeout(1500)
            fp.evaluate("(id) => { const p = SkriblInline.find(id); p.el.scrollIntoView(); p.setRate(4); p.play(); }", sid)
            fp.wait_for_timeout(300)
            fpart = []
            for _ in range(1200):
                st = fp.evaluate("(id) => { const p = SkriblInline.find(id), w = p && p.water(); return w ? [w.at(), w.ended(), p.state().state] : null; }", sid)
                fpart.append(st)
                if st and st[1] and st[2] != 'playing':
                    break
                fp.wait_for_timeout(100)
            fmid = [a for a in fpart if a and a[2] == 'playing' and 0 < a[0] < len(payload["frames"][0]["strokes"])]
            feed = fp.evaluate(f"(id) => {{ const p = SkriblInline.find(id), w = p && p.water(); return w ? ({PIC})(w) : null; }}", sid)
            fp.close()
        check("posted: the link page at rest and the feed's player played to its end lay the same water as the Pad, pixel"
              " for pixel (each on its helper thread)", sid and link == livepic and feed == livepic, f"{sid} pad {livepic} link {link} feed {feed}")
        check("...and the feed's player works the water through as it replays: partway, the water is partway",
              sid and len(fmid) >= 2, json.dumps(fpart[:12]) if sid else "not posted")
        ctx.close()

    # ------------------------------------------------------------------ history
    if part("history"):
        print("\nHISTORY — Undo, Redo, a reload, a new paper")

        def same(pg):
            a = pg.evaluate(f"() => ({PRINT})(PW.wc)")
            z = pg.evaluate(f"() => ({PRINT})(({FRESH})())")
            return a == z, f"{a} {z}"

        ctx, pg = pad(b)
        stroke(pg, A, rest=500)
        stroke(pg, B)
        pg.wait_for_timeout(400)
        pg.evaluate("() => undoBtn.click()")
        pg.wait_for_timeout(600)
        kept = pg.evaluate("() => strokes.filter((q, k) => q.start || !k).length")
        stroke(pg, C)
        pg.wait_for_timeout(500)
        done_and_dry(pg)
        ok, more = same(pg)
        check("Undo takes a water line's paint back off the paper, and painting on from there is a fresh replay's water",
              kept == 1 and ok, f"lines after undo {kept}; {more}")
        ctx.close()
        ctx, pg = pad(b)
        stroke(pg, A, rest=300)
        stroke(pg, B)
        pg.wait_for_timeout(700)
        pg.evaluate("() => undoBtn.click()")
        pg.wait_for_timeout(500)
        pg.evaluate("() => redoBtn.click()")
        pg.wait_for_timeout(500)
        kept = pg.evaluate("() => strokes.filter((q, k) => q.start || !k).length")
        done_and_dry(pg)
        ok, more = same(pg)
        check("Undo then Redo puts the line back as it was painted (from the water kept before it): a fresh replay's water",
              kept == 2 and ok, f"lines {kept}; {more}")
        before = pg.evaluate(f"() => ({PRINT})(PW.wc)")
        pg.wait_for_timeout(2500)
        pg.reload()
        pg.wait_for_timeout(2500)
        for _ in range(300):
            if pg.evaluate("() => !!PW.wc && !PW.raf && !PW.busy"):
                break
            pg.wait_for_timeout(100)
        pg.evaluate("() => { for (let i = 0; i < 1e4 && !PW.wc.settle(); i++); }")
        after = pg.evaluate(f"() => ({PRINT})(PW.wc)")
        check("a reload brings the draft back with its water, made again from its points: the same water", before == after, f"{before} {after}")
        pg.evaluate("() => { bgGrain = 'cold'; layGrain(); }")
        for _ in range(300):
            pg.wait_for_timeout(100)
            if pg.evaluate("() => !!PW.wc && PW.key.endsWith(':cold') && !PW.raf"):
                break
        pg.evaluate("() => { for (let i = 0; i < 1e4 && !PW.wc.settle(); i++); }")
        ok, more = same(pg)
        check("a new paper (Cold press) paints the water again on it: a fresh replay's water on that paper", ok, more)
        ctx.close()
        # Mirror: a water line's copies are water lines too, painted after it as a replay paints them.
        ctx, pg = pad(b)
        pg.evaluate("() => SkriblMirror.setMode('vertical')")
        stroke(pg, A)
        pg.wait_for_timeout(600)
        stroke(pg, C)
        pg.wait_for_timeout(600)
        lines = pg.evaluate("() => strokes.filter((q, k) => q.start || !k).map(q => q.pen || 'ink')")
        done_and_dry(pg)
        ok, more = same(pg)
        check("with Mirror on, each water line's copy is a water line too, and the Pad's water is a fresh replay's",
              lines == ["water"] * 4 and ok, f"{lines}; {more}")
        ctx.close()

    # -------------------------------------------------------------------- lens
    if part("lens"):
        print("\nLENS — the eyedropper and its lens read the paint")
        ctx, pg = pad(b)
        stroke(pg, A, rest=300)
        dry = done_and_dry(pg)
        # What the eyedropper and its lens read (padArtwork, lib/artwork.js
        # stage), against what is painted there: the water's own layer over
        # the paper, composited here from its own pixels.
        got = pg.evaluate("""(f) => {
          const lg = getCanvasLogicalSize(), dpr = canvasRatio(), x = f[0] * lg.width, y = f[1] * lg.height;
          const d = padArtwork().getContext('2d').getImageData(Math.round(x * dpr), Math.round(y * dpr), 1, 1).data;
          const el = canvas.__water;
          const w = el && el.style.display !== 'none'
            ? el.getContext('2d').getImageData(Math.round(f[0] * el.width), Math.round(f[1] * el.height), 1, 1).data : [0, 0, 0, 0];
          const g = bgColor.replace('#', ''), bg = [0, 2, 4].map(i => parseInt(g.slice(i, i + 2), 16));
          const a = w[3] / 255, painted = [0, 1, 2].map(i => Math.round(w[i] * a + bg[i] * (1 - a)));
          return { pick: [d[0], d[1], d[2]], water: [w[0], w[1], w[2], w[3]], bg, painted };
        }""", list(A[9]))
        off = max(abs(a - b) for a, b in zip(got["pick"], got["painted"]))
        far = max(abs(a - b) for a, b in zip(got["pick"], got["bg"]))
        check("the eyedropper and its lens read the paint: over a dried wash the colour they read is the wash as it is"
              " painted there (its layer over the paper, within 8 a channel), not the paper's",
              dry and got["water"][3] > 60 and off <= 8 and far > 20,
              json.dumps(dict(got, off=off, from_paper=far)))
        ctx.close()

    # ---------------------------------------------------------------- recolour
    if part("recolour"):
        print("\nRECOLOUR — the Pad's Recolor gives a painted line the new colour as its paint")
        ctx, pg = pad(b)
        stroke(pg, A, rest=300)
        dry = done_and_dry(pg)
        # The line's paint, and the water's own layer: red and blue pixels, every fourth.
        READ = """() => { const q = strokes[0], el = canvas.__water; let red = 0, blue = 0;
          if (el && el.style.display !== 'none') { const d = el.getContext('2d').getImageData(0, 0, el.width, el.height).data;
            for (let i = 0; i < d.length; i += 16) { if (d[i + 3] < 20) continue; const r = d[i], g = d[i + 1], b = d[i + 2];
              if (r - b > 30 && r - g > 30) red++; else if (b - r > 30) blue++; } }
          return { p: JSON.stringify(q && q.wc && q.wc.p), color: q && q.color, red, blue, undo: undoStack.length, rc: recolors.length }; }"""

        def settled():
            for _ in range(300):
                if pg.evaluate("() => !PW.raf && !!PW.wc && PW.laid.length === strokes.length && !PW.wc.busy()"):
                    return True
                pg.wait_for_timeout(100)
            return False

        def tap_line():
            x0, y0, w, h = pg.evaluate("() => { const r = canvas.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
            pg.mouse.click(x0 + A[9][0] * w, y0 + A[9][1] * h)
            pg.wait_for_timeout(700)
        was = pg.evaluate(READ)
        red = pg.evaluate("() => SkriblWatercolor.hex('cadred', 0.7)")
        pg.evaluate("(c) => { color = c; SkriblPadRecolor.arm(); }", red)
        pg.wait_for_timeout(300)
        tap_line()
        ok = settled()
        got = pg.evaluate(READ)
        check("the Pad's Recolor, a tap on a painted line, gives it the paint that looks most like the pen's colour"
              " (Cadmium red for its own dot's colour): one step of undo, one recolour kept",
              dry and was["p"] == '[["cerulean",1]]' and got["p"] == '[["cadred",1]]'
              and got["undo"] == was["undo"] + 1 and got["rc"] == was["rc"] + 1,
              json.dumps({"was": was["p"], "now": got["p"], "undo": [was["undo"], got["undo"]], "rc": [was["rc"], got["rc"]]}))
        check("...and the water is worked out again in it: red where it was blue",
              ok and was["blue"] > 400 and got["red"] > 400 and got["blue"] < was["blue"] // 10,
              json.dumps({"settled": ok, "was": [was["red"], was["blue"]], "now": [got["red"], got["blue"]]}))
        tap_line()
        again = pg.evaluate(READ)
        check("a second tap, the line already in that paint, changes nothing (no step of undo, no recolour kept)",
              again["p"] == got["p"] and again["undo"] == got["undo"] and again["rc"] == got["rc"],
              json.dumps({"p": again["p"], "undo": again["undo"], "rc": again["rc"]}))
        pg.evaluate("() => undoBtn.click()")
        pg.wait_for_timeout(400)
        ok = settled()
        back = pg.evaluate(READ)
        check("Undo puts the old paint back, and its water", ok and back["p"] == '[["cerulean",1]]'
              and back["blue"] > 400 and back["red"] < 100, json.dumps({"p": back["p"], "red": back["red"], "blue": back["blue"]}))
        ctx.close()

    check("no page errors and no console errors, in every page the suite opened", not ERRS, f"{len(ERRS)}: {ERRS[:4]}")
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed" + (f"  FAILURES: {', '.join(r[1] for r in bad)}" if bad else ""))
sys.exit(1 if bad else 0)
