"""Watercolor, step 2: Flip and the files (the owner's "All yes", Dec 16).

WHAT IT HOLDS. Each Flip page is its own sheet of paper, with its own water
(lib/flipwater.js over lib/watercolor.js), and every player and every file
paints it; the Pad's files paint the Pad's.

  engine   A page has no takes: a point earlier than the one before it is no
           time at all, never a take's end that dries the water (track's page
           mode). A page's dried picture is the whole of its water, however
           long a pause (each call goes a few hundred steps, and is asked
           again). The work-ahead (warm) makes the same pictures pageWater
           would, two at once each going on where it stopped; a line moved
           where it lies is a new page to its water (geo).
  editor   Flip's drawer has Watercolor under Ink, and the paint row says
           Paint. A water line lays water, no ink. A page stays as wet as it
           was left while you are on another (its clock is the time spent on
           it); a copy is the page as it is now, wet where it was; Undo takes
           a line's water with it; the paper's buttons are lines of their own;
           a line moved with Select takes its water along. On a dark paper the
           paint's words say it shows faintly. Ink drawn on a painted page
           leaves the paint on screen while it is drawn (it went, until the
           pen lifted), wet paint going on moving; the fill's walls are what
           the page shows, paint too, photo or not; the onion skin's ghost
           holds the page before's paint.
  reopen   A page reopened after a reload goes on from where its points left
           off (its clock began near 0 again, behind them, and held its water
           still until it caught up).
  play     Flip's Play: every page's dried picture is made before the pages
           turn (ready), so none is made while they do; a page that draws
           itself paints as it draws.
  players  A posted Flip: the link page and the feed's player paint each
           page's water under its ink, a page that draws itself growing its
           paint as it draws, and make no picture while the Flip plays (worked
           out ahead); the link page lays no single drawing's water under a
           Flip.
  files    The Pad's PNG, GIF, MP4 and WebM, and Flip's GIF (on a colour and
           see-through), MP4 and WebM: every frame each makes carries the
           paint (the encoders stood in for, each frame counted as it is
           handed over); the Pad's end on the drawing as it rests, Flip's
           loops are the same every time.
  lens     Flip's eyedropper and its lens read the paint (FUTURE.md 6ax): over
           a wash at rest the colour they read is the page as painted there,
           not the paper under it.
  recolour A painted line takes the new colour as its paint (the owner's yes,
           Dec 17, W2; lib/recolor.js painted): Select's Color and Recolor
           each give it the paint that looks most like the pen's colour, the
           page's water worked out again in it, on screen and in the picture
           Play and the files lay; a second Color changes nothing; Undo puts
           the old paint back.

FLIPWATER_ONLY=<part>[,<part>] runs those parts only (calibration).
"""
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assertions import make_check  # noqa: E402
import browsing  # noqa: E402

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
results = []
check = make_check(results)
ONLY = {x.strip() for x in os.environ.get("FLIPWATER_ONLY", "").split(",") if x.strip()}


def part(x):
    return not ONLY or x in ONLY


if ONLY:
    print(f"FLIPWATER_ONLY={','.join(sorted(ONLY))}: part of the suite, not its run")

ERRS = []
DESK = dict(viewport={"width": 1280, "height": 860})
PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True)
# The water's whole state in a number (verify_watercolor's).
PRINT = """(wc) => { const s = wc.snapshot(); let h = 2166136261 >>> 0;
  const eat = (a) => { const u = new Uint8Array(a.buffer, a.byteOffset, a.byteLength); for (let i = 0; i < u.length; i++) { h ^= u[i]; h = Math.imul(h, 16777619) >>> 0; } };
  ['H', 'S', 'R', 'B', 'E', 'RUN'].forEach(k => eat(s[k]));
  s.paints.forEach(p => { h ^= p.p; h = Math.imul(h, 16777619) >>> 0; eat(p.P); eat(p.D); eat(p.U); });
  return (h >>> 0).toString(16) + '/' + s.steps + '/' + s.held; }"""
# Paint on a cream ground: blue well above red (cerulean), every fourth pixel.
BLUE = """window.__blue = (d) => { let n = 0; for (let i = 0; i < d.length; i += 16) if (d[i + 3] > 20 && d[i + 2] - d[i] > 30) n++; return n; };
window.__cvBlue = (cv) => window.__blue(cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data);
window.__hash = (d) => { let h = 2166136261 >>> 0; for (let i = 0; i < d.length; i += 4) { h ^= d[i] | (d[i + 1] << 8) | (d[i + 2] << 16); h = Math.imul(h, 16777619) >>> 0; } return h >>> 0; };
window.__cvHash = (cv) => window.__hash(cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data);"""
GROUND = "#f6f2ea"


def watch(pg, tag):
    pg.on("pageerror", lambda e: ERRS.append(f"{tag} pageerror: {e}"))
    pg.on("console", lambda m: ERRS.append(f"{tag} console: {m.text[:200]}") if m.type == "error" else None)


def flip(b, size=DESK):
    ctx = b.new_context(**size)
    pg = ctx.new_page()
    watch(pg, "flip")
    pg.goto(BASE + "/flip")
    pg.wait_for_timeout(1500)
    pg.evaluate(f"() => {{ const t = document.querySelector('.skribl-hint'); if (t) t.click(); setBg('{GROUND}'); }}")
    pg.evaluate("() => { " + BLUE + " }")
    return ctx, pg


def fstroke(pg, y, x0=0.2, x1=0.8, n=14, rest=0):
    """A line across Flip's page with a real mouse, the drawer put away first."""
    if pg.evaluate("() => { if (_flipDrawerCtl.current()) { _flipDrawerCtl.open(null); return true; } return false; }"):
        pg.wait_for_timeout(450)
    bx = pg.locator("#pad").bounding_box()
    pg.mouse.move(bx["x"] + x0 * bx["width"], bx["y"] + y * bx["height"])
    pg.mouse.down()
    for i in range(1, n + 1):
        pg.mouse.move(bx["x"] + (x0 + (x1 - x0) * i / n) * bx["width"], bx["y"] + y * bx["height"], steps=2)
        pg.wait_for_timeout(16)
    if rest:
        pg.wait_for_timeout(rest)
    pg.mouse.up()
    pg.wait_for_timeout(150)


def paint(pg, name="cerulean", size=34):
    pg.evaluate("(a) => { SkriblBrush.setBrush('watercolor'); SkriblBrush.setWater('paint', a[0]); size = a[1]; }", [name, size])


def ink(pg):
    pg.evaluate("() => { SkriblBrush.setBrush('pen'); color = '#2a2238'; size = 6; }")


def post(ctx, pg, title, fps_=4):
    """Posted as Flip posts a Flip (its outFrames), the CSRF as the compose sheet sends it."""
    payload = pg.evaluate("""(a) => {
      const outFrames = frames.map((f, i) => { const o = { strokes: f.strokes, strokeGroups: f.strokeGroups, baseSnapshot: null, background: flipBackground() };
        const h = frameHold(f); if (h > 1) o.hold = h; if (frameDraw(f)) o.draw = true; return o; });
      return { version: 2, schemaVersion: 2, playbackMode: 'flip', fps: a[1], frames: writeFrames(outFrames),
        canvasSize: { cssWidth: CW, cssHeight: CH, dpr: 1 }, title: a[0], caption: '', visibility: 'public' }; }""", [title, fps_])
    tok = next((k["value"] for k in ctx.cookies(BASE) if k["name"] == "skribl_csrf"), "")
    r = ctx.request.post(BASE + "/api/skribls", data=json.dumps(payload),
                         headers={"Content-Type": "application/json", "X-Skribl-CSRF": tok})
    return (r.json() or {}).get("id") if r.ok else None


from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as pw:
    b = pw.chromium.launch()

    # ------------------------------------------------------------------ engine
    if part("engine"):
        print("\nENGINE — a page's water, without a screen")
        ctx, pg = flip(b)
        got = pg.evaluate("""() => {
          const W = window.SkriblWatercolor, R = [], check = (n, ok, more) => R.push([n, !!ok, more || '']);
          const print = """ + PRINT + """;
          const O = { w: 360, h: 280, paper: '', ground: '""" + GROUND + """' };
          const WET = { p: [['cerulean', 1]], w: 9, b: 70, g: 70, e: 55 }, ROSE = { p: [['rose', 1]], w: 9, b: 70, g: 70, e: 55 };
          const line = (brush, y, t0, n, dt) => Array.from({ length: n }, (_, i) => Object.assign({ x: 40 + i * 14, y, size: 30, t: t0 + i * dt, color: 'rgba(79, 163, 214, 0.55)' },
            i ? {} : { start: true, pen: 'water', wc: brush }));
          const whole = (T) => { for (let g = 0; g < 1e5 && !T.reach(T.flags.length); g++); return T; };
          // 1. a point earlier than the one before: no time on a page, a take's end in a drawing
          const A = line(WET, 100, 1000, 12, 40), back = A.concat(line(ROSE, 140, 300, 12, 40)), shifted = A.concat(line(ROSE, 140, 1440, 12, 40));
          const pg1 = print(whole(W.track(back, Object.assign({ page: true }, O))).water), pg2 = print(whole(W.track(shifted, Object.assign({ page: true }, O))).water);
          const take = print(whole(W.track(back, O)).water);
          check('a page has no takes: a line whose time is earlier than the line before it is no time at all (the same water as with no gap), never a take\\'s end that dries the water first, as a drawing\\'s is', pg1 === pg2 && pg1 !== take, pg1 + ' ' + pg2 + ' ' + take);
          // 2. a page's picture, whole however long a pause while wet (Wet paper, then a line half a minute on)
          const LONG = [{ x: 0, y: 0, size: 0.01, t: 0, color: 'rgba(0, 0, 0, 0)', start: true, pen: 'water', wc: { do: 'wet' } }].concat(line(WET, 120, 400, 8, 40), line(ROSE, 160, 30000, 8, 40));
          const ref = whole(W.track(LONG, Object.assign({ page: true }, O)));
          const left = W.picture(LONG, O), refLeft = document.createElement('canvas'); refLeft.width = ref.water.size.cols; refLeft.height = ref.water.size.rows;
          const rx = refLeft.getContext('2d'); rx.setTransform(refLeft.width / O.w, 0, 0, refLeft.height / O.h, 0, 0); ref.water.draw(rx);
          const same = (a, z) => { const d1 = a.getContext('2d').getImageData(0, 0, a.width, a.height).data, d2 = z.getContext('2d').getImageData(0, 0, z.width, z.height).data;
            let n = 0; for (let i = 0; i < d1.length; i++) if (d1[i] !== d2[i]) n++; return n; };
          check('a page\\'s picture (SkriblWatercolor.picture) is the whole of its water, however long a pause while it is wet: a line half a minute after Wet paper is in it, as in the water worked through to its last point', left && same(left, refLeft) === 0, 'cells differing: ' + (left ? same(left, refLeft) : 'no picture'));
          // 3. the work-ahead makes the very pictures pageWater would, two Flips at once each going on where it stopped
          const P1 = [line(WET, 100, 0, 10, 40), line(ROSE, 150, 0, 10, 40)], P2 = [line(ROSE, 90, 0, 10, 40), line(WET, 200, 0, 10, 40)];
          const m1 = {}, m2 = {}; let calls = 0, done1 = false, done2 = false;
          for (; calls < 4000 && !(done1 && done2); calls++) { const t = performance.now() + 1; if (!done1) done1 = W.warm(P1, O, t, m1); if (!done2) done2 = W.warm(P2, O, t, m2); }
          const c = document.createElement('canvas'); c.width = O.w; c.height = O.h; const x = c.getContext('2d');
          // any paint on the clear canvas, laid the one way (as pageWater lays a picture)
          const painted = () => { const d = x.getImageData(0, 0, O.w, O.h).data; let n = 0; for (let i = 3; i < d.length; i += 16) if (d[i] > 20) n++; return n; };
          const viaWarm = P1.concat(P2).map(st => { x.clearRect(0, 0, O.w, O.h); const laid = W.pageWater(x, st, O, true); return laid ? painted() : -1; });
          const fresh = P1.concat(P2).map(st => { const p = W.picture(st, Object.assign({ dried: true }, O)); x.clearRect(0, 0, O.w, O.h);
            x.save(); x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'medium'; x.drawImage(p, 0, 0, O.w, O.h); x.restore(); return painted(); });
          check('the work-ahead (warm) makes every page\\'s dried picture, two Flips worked out at once a millisecond at a time each going on where it stopped, and pageWater then lays each without making it: the very pictures made afresh', done1 && done2 && viaWarm.every(v => v > 0) && JSON.stringify(viaWarm) === JSON.stringify(fresh), calls + ' calls; ' + JSON.stringify(viaWarm) + ' ' + JSON.stringify(fresh));
          // 4. a line moved where it lies is a new page to its water
          const M = line(WET, 80, 0, 10, 40);
          x.clearRect(0, 0, O.w, O.h); W.pageWater(x, M, O); const before = window.__cvBlue(c), cy0 = (() => { const d = x.getImageData(0, 0, O.w, O.h).data; let n = 0, s = 0; for (let i = 0; i < d.length; i += 4) if (d[i + 2] - d[i] > 30) { n++; s += Math.floor(i / 4 / O.w); } return s / Math.max(1, n); })();
          M.forEach(q => { q.y += 120; });
          x.clearRect(0, 0, O.w, O.h); W.pageWater(x, M, O); const cy1 = (() => { const d = x.getImageData(0, 0, O.w, O.h).data; let n = 0, s = 0; for (let i = 0; i < d.length; i += 4) if (d[i + 2] - d[i] > 30) { n++; s += Math.floor(i / 4 / O.w); } return s / Math.max(1, n); })();
          check('a line moved where it lies (Select moves points in place) is a new page to its water: its picture made again, the paint 120 lower', before > 0 && Math.abs(cy1 - cy0 - 120) < 12, Math.round(cy0) + ' -> ' + Math.round(cy1));
          // 5. a page that draws itself, exact: the same as the water worked to that point
          // Wet paper, a line, and a line twenty seconds on while it is wet: no one call (a frame's few ms, a few hundred steps) gets there
          const D = [{ x: 0, y: 0, size: 0.01, t: 0, color: 'rgba(0, 0, 0, 0)', start: true, pen: 'water', wc: { do: 'wet' } }].concat(line(WET, 100, 200, 8, 40), line(WET, 180, 20000, 8, 40));
          const n = D.length - 3, T = whole(W.track(D.slice(0, n), Object.assign({ page: true }, O)));
          x.clearRect(0, 0, O.w, O.h); W.pageDraws(x, D, n, O, false, true); const ex = window.__cvBlue(c);
          x.clearRect(0, 0, O.w, O.h); x.save(); T.draw(x); x.restore(); const tr = window.__cvBlue(c);
          check('a page that draws itself, for a file (pageDraws, exact): its water worked to the points shown, whatever it takes (a line twenty seconds after Wet paper), the same as the water of just those points', ex > 0 && ex === tr, ex + ' ' + tr);
          return R; }""")
        for name, ok, more in got:
            check(name, ok, more)
        ctx.close()

    # ------------------------------------------------------------------ editor
    if part("editor"):
        print("\nEDITOR — Flip paints")
        ctx, pg = flip(b)
        # picked as a person picks it: the drawer, its Brush tile, Watercolor
        pg.evaluate("() => { if (_flipDrawerCtl.current() !== 'draw') document.getElementById('penToolBtn').click(); }")
        pg.wait_for_timeout(500)
        pg.click(".dp-tile[data-dp=brush]")
        pg.wait_for_timeout(300)
        pg.click("[data-brush=watercolor]")
        pg.wait_for_timeout(300)
        dr = pg.evaluate("""() => ({ names: [...document.querySelectorAll('#brushSeg [data-brush]')].map(b => b.dataset.brush), brush: SkriblBrush.name(),
          sets: !!document.getElementById('wcSets') && !document.getElementById('wcSets').hidden,
          paper: ['wcWet', 'wcDry', 'wcWetness', 'wcTilt'].every(id => !!document.getElementById(id)),
          row: ((document.querySelector('#colorGroup') || {}).getAttribute ? document.querySelector('#colorGroup').getAttribute('aria-label') : '') || '',
          says: (document.querySelector('.paint-say') || {}).textContent || '' })""")
        check("Flip's drawer: Watercolor under Ink, picked from the Brush tile; its settings and the paper's buttons are there for it",
              dr["names"] == ["pen", "marker", "pencil", "airbrush", "ink", "watercolor"] and dr["brush"] == "watercolor" and dr["sets"] and dr["paper"], json.dumps(dr))
        paint(pg)
        fstroke(pg, 0.35)
        pg.wait_for_timeout(500)
        st = pg.evaluate("""() => { const f = frame(), firsts = f.strokes.filter((q, k) => q.start || !k);
          return { lines: firsts.length, water: firsts.every(q => q.pen === 'water' && q.wc && q.wc.p && q.wc.p[0][0] === 'cerulean'), groups: f.strokeGroups.slice(),
            whole: f.strokes.every(q => Number.isInteger(q.t)), live: !!_flipWater.live(), pad: window.__cvBlue(document.getElementById('pad')) }; }""")
        check("a water line on a page: its first point keeps its paint (pen 'water', its tin's paint), every point's time a whole ms, one group, and the page shows its paint",
              st["lines"] == 1 and st["water"] and st["whole"] and len(st["groups"]) == 1 and st["live"] and st["pad"] > 2000, json.dumps(st))
        # a page stays as wet as it was left
        pg.evaluate("() => { window.__t0 = frame().strokes[frame().strokes.length - 1].t; }")
        pg.evaluate("() => addFrame(false)")
        pg.wait_for_timeout(2500)   # on another page
        pg.evaluate("() => { idx = 0; buildStrip(); render(); }")
        pg.wait_for_timeout(200)
        back = pg.evaluate("() => ({ wet: !!_flipWater.live() && _flipWater.live().busy(), clock: Math.round(flipNow(frame()) - window.__t0) })")
        check("a page stays as wet as it was left: back on it after 2.5s on another page, its water is still wet and its clock went on only by the time spent on it (under 2s, not 2.5s and more)",
              back["wet"] and 0 <= back["clock"] < 2000, json.dumps(back))
        # a copy is the page as it is now
        pg.evaluate("() => addFrame(true)")
        pg.wait_for_timeout(500)
        cp = pg.evaluate("""() => { const a = frames[0].strokes, z = frame().strokes;
          return { idx, same: a.length === z.length && a.every((q, k) => JSON.stringify(q) === JSON.stringify(z[k])), wet: !!_flipWater.live() && _flipWater.live().busy(),
            pad: window.__cvBlue(document.getElementById('pad')) }; }""")
        check("Duplicate: the copy is the page as it is now, its points the page's, its water wet where the page's was, painted",
              cp["idx"] == 1 and cp["same"] and cp["wet"] and cp["pad"] > 2000, json.dumps(cp))
        # Wet paper and a line into it; Undo takes the line's water with it
        pg.evaluate("() => document.getElementById('wcWet').click()")
        pg.wait_for_timeout(200)
        paint(pg, "rose")
        fstroke(pg, 0.6)
        pg.wait_for_timeout(500)
        mo = pg.evaluate("""() => { const f = frame(), firsts = f.strokes.filter((q, k) => q.start || !k);
          return { groups: f.strokeGroups.slice(), kinds: firsts.map(q => q.wc && q.wc.do ? q.wc.do : (q.wc && q.wc.p.length ? q.wc.p[0][0] : 'clear')) }; }""")
        check("Wet paper is a line of the paper's own on the page (one point, one group, one step of Undo), then the rose line into it",
              mo["kinds"] == ["cerulean", "wet", "rose"] and mo["groups"][1] == 1, json.dumps(mo))
        pg.evaluate("() => undoStroke()")
        pg.wait_for_timeout(600)
        un = pg.evaluate("() => { const f = frame(); return { kinds: f.strokes.filter((q, k) => q.start || !k).map(q => q.wc && q.wc.do ? q.wc.do : q.wc.p[0][0]), rose: (() => { const c = document.getElementById('pad'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 0; i < d.length; i += 16) if (d[i] - d[i + 2] > 40 && d[i] > 150) n++; return n; })() }; }")
        check("Undo takes the rose line and its water with it: the page's water is the water of what is left (no rose on it)",
              un["kinds"] == ["cerulean", "wet"] and un["rose"] < 50, json.dumps(un))
        # a line moved with Select takes its water along (moved where it lies, then committed as Select commits)
        cen = """() => { const c = document.getElementById('pad'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
          let n = 0, s = 0; for (let y = 0; y < c.height; y += 2) for (let x = 0; x < c.width; x += 2) { const i = (y * c.width + x) * 4; if (d[i + 2] - d[i] > 30) { n++; s += y; } }
          return n ? Math.round(s / n / c.height * 1000) / 1000 : null; }"""
        y0 = pg.evaluate(cen)
        pg.evaluate("() => { const before = selFrameSnap(); frame().strokes.forEach(p => { if (!(p.wc && p.wc.do)) p.y += CH * 0.3; }); selCommitFrame(before, 'Move'); render(); }")
        pg.wait_for_timeout(1200)
        y1 = pg.evaluate(cen)
        check("a line moved with Select (its points moved where they lie) takes its water along: the paint 0.3 of the page lower",
              y0 is not None and y1 is not None and abs((y1 - y0) - 0.3) < 0.06, f"{y0} -> {y1}")
        # the dark paper's words
        words = {}
        for name, hex_ in (("dark", "#0d0f14"), ("paper", GROUND)):
            pg.evaluate("(h) => setBg(h)", hex_)
            pg.evaluate("() => { if (_flipDrawerCtl.current() !== 'draw') document.getElementById('penToolBtn').click(); }")
            pg.wait_for_timeout(500)
            words[name] = pg.evaluate("() => { const e = document.querySelector('.paint-dark'); return e ? e.textContent.trim() : null; }")
        check("on a dark paper the paint's words add that it shows faintly, and on Paper they do not",
              words["dark"] == "On a dark paper it shows faintly, as on black. Paper and White show it best." and words["paper"] is None, json.dumps(words))
        # ink drawn on a painted page: the paint stays on screen while the line is drawn (it went, until the pen
        # lifted), and wet, it goes on moving (the wash's own band read twice, the line drawn away from it)
        pg.evaluate(f"() => {{ setBg('{GROUND}'); if (_flipDrawerCtl.current()) _flipDrawerCtl.open(null); }}")
        pg.wait_for_timeout(450)
        blue = "() => window.__cvBlue(document.getElementById('pad'))"
        band = """() => { const c = document.getElementById('pad'), y0 = Math.round(c.height * 0.7), d = c.getContext('2d').getImageData(0, y0, c.width, Math.round(c.height * 0.25)).data;
          return window.__hash(d); }"""
        bx = pg.locator("#pad").bounding_box()
        mids = {}
        for state in ("wet", "at rest"):
            paint(pg)
            fstroke(pg, 0.82)
            if state == "at rest":
                pg.evaluate("() => document.getElementById('wcDry').click()")
                pg.wait_for_timeout(500)
            ink(pg)
            m = {"before": pg.evaluate(blue)}
            pg.mouse.move(bx["x"] + 0.15 * bx["width"], bx["y"] + 0.3 * bx["height"])
            pg.mouse.down()
            for i in range(1, 13):
                pg.mouse.move(bx["x"] + (0.15 + 0.06 * i) * bx["width"], bx["y"] + 0.3 * bx["height"], steps=2)
                pg.wait_for_timeout(16)
                if i in (4, 10):
                    pg.wait_for_timeout(60)
                    m[f"blue{i}"] = pg.evaluate(blue)
                    m[f"band{i}"] = pg.evaluate(band)
            m["busy"] = pg.evaluate("() => !!_flipWater.busy()")
            pg.mouse.up()
            pg.wait_for_timeout(300)
            mids[state] = m
        check("a line of ink drawn on a page's paint leaves the paint on screen while it is drawn, wet or at rest (it went, until the pen lifted)",
              all(m["blue4"] > m["before"] * 0.8 and m["blue10"] > m["before"] * 0.8 for m in mids.values()), json.dumps(mids))
        check("...and wet, the paint goes on moving while the line is drawn (the wash's band not the same twice); at rest, it holds still",
              mids["wet"]["busy"] and mids["wet"]["band4"] != mids["wet"]["band10"] and mids["at rest"]["band4"] == mids["at rest"]["band10"], json.dumps(mids))
        # the fill's walls are what the page shows, paint too, with a photo showing as without one
        walls = pg.evaluate("""() => { const n = (img) => { const d = img.data; let k = 0; for (let i = 0; i < d.length; i += 16) if (d[i + 2] - d[i] > 30) k++; return k; };
          const plain = n(fillSourceImage(frame()));
          const c = document.createElement('canvas'); c.width = 8; c.height = 8; const x = c.getContext('2d'); x.fillStyle = '#e8e0d0'; x.fillRect(0, 0, 8, 8);
          setBgImage(c.toDataURL('image/png')); return new Promise(r => setTimeout(() => { const withPhoto = photoShowing() ? n(fillSourceImage(frame())) : -1; r({ plain, withPhoto }); }, 400)); }""")
        check("the fill's walls are what the page shows, its paint too, with a photo showing as without one",
              walls["plain"] > 3000 and walls["withPhoto"] > walls["plain"] * 0.5, json.dumps(walls))
        # the onion skin: the page before's paint in its ghost
        pg.evaluate("() => { onion = true; addFrame(false); }")
        pg.wait_for_timeout(700)
        ghost = pg.evaluate("() => { const d = onionCv.getContext('2d').getImageData(0, 0, onionCv.width, onionCv.height).data; let n = 0; for (let i = 3; i < d.length; i += 16) if (d[i] > 20) n++; return n; }")
        check("the onion skin shows the page before's paint in its ghost, as it was left", ghost > 3000, str(ghost))
        ctx.close()

    # ------------------------------------------------------------------ reopen
    if part("reopen"):
        print("\nREOPEN — a page's water after a reload")
        # A page's points carry the clock of the sitting they were drawn in, and
        # the next sitting's clock starts near 0 again: painted 9s in, the
        # reopened page's points stand some 10s ahead of it.
        ctx, pg = flip(b)
        pg.wait_for_timeout(9000)
        paint(pg)
        fstroke(pg, 0.4)
        pg.wait_for_timeout(600)
        pg.evaluate("() => saveNow()")
        pg.wait_for_timeout(1500)
        pg.reload()
        pg.wait_for_timeout(1500)
        pg.evaluate("() => { const t = document.querySelector('.skribl-hint'); if (t) t.click(); }")
        paint(pg)
        n0 = pg.evaluate("() => frame().strokes.length")
        fstroke(pg, 0.6)
        pg.wait_for_timeout(100)
        ro = pg.evaluate("""(n0) => new Promise(r => { const w = _flipWater.live(), s = frame().strokes, a = w ? w.ms() : null;
          setTimeout(() => r({ pts: s.length, before: n0 ? s[n0 - 1].t : null, first: s[n0] ? s[n0].t : null, last: s[s.length - 1].t,
            ms0: a, ms1: w ? w.ms() : null }), 1500); })""", n0)
        check("a page reopened after a reload goes on from where its points left off: a line laid on it runs on in time (its points'"
              " times from the page's last on, its own last well after its first), and its water's clock runs with the time spent on it"
              " (1.5s in 1.5s), never held until this sitting's clock catches up with the points",
              n0 > 10 and ro["ms0"] is not None and ro["ms1"] - ro["ms0"] >= 1000 and ro["first"] is not None
              and ro["first"] >= ro["before"] and ro["last"] > ro["first"] + 100, json.dumps({"points": n0, **ro}))
        ctx.close()

    # ------------------------------------------------------------------ play
    if part("play"):
        print("\nPLAY — Flip's own")
        ctx, pg = flip(b, PHONE)
        pg.evaluate("() => { fps = 6; }")
        paint(pg)
        for i in range(4):
            if i:
                pg.evaluate("() => addFrame(false)")
                pg.wait_for_timeout(300)
            fstroke(pg, 0.3 + 0.12 * i)
        pg.evaluate("() => { frame().draw = true; }")   # the last draws itself
        pg.evaluate("() => { idx = 0; buildStrip(); render(); }")
        pg.wait_for_timeout(300)
        # the pictures made at once (SkriblWatercolor.made) from the first page turn on
        pg.evaluate("""() => { window.__seen = []; window.__made = null; const f = () => {
            if (playing && playTimer) { if (window.__made == null) window.__made = [SkriblWatercolor.made(), 0]; window.__made[1] = SkriblWatercolor.made();
              window.__seen.push([idx, frameDraw(frames[idx]), window.__cvBlue(document.getElementById('pad'))]); }
            if (window.__seen.length < 400) requestAnimationFrame(f); };
          requestAnimationFrame(f); document.getElementById('play').click(); }""")
        pg.wait_for_timeout(4000)
        seen = pg.evaluate("() => window.__seen")
        made = pg.evaluate("() => window.__made")
        pics = {"made while the pages turn": made[1] - made[0] if made else None}
        pg.evaluate("() => { if (playing) stop(); }")
        draws = [s[2] for s in seen if s[1]]
        stills = {s[0]: s[2] for s in seen if not s[1]}
        check("Flip's Play: every page's dried picture is made before the pages turn, so none is made at once while they do (worked out ahead)",
              made is not None and made[1] - made[0] == 0 and len(stills) >= 3, json.dumps(pics))
        check("...each still page shows its paint, and the page that draws itself grows its paint as it draws",
              all(v > 1500 for v in stills.values()) and len(draws) > 4 and min(draws) < max(draws) * 0.6, f"stills {stills}; draws {draws[:3]}..{draws[-3:]}")
        ctx.close()

    # ------------------------------------------------------------------ players
    if part("players"):
        print("\nPLAYERS — a posted Flip, on its page and in the feed")
        ctx, pg = flip(b)
        paint(pg)
        fstroke(pg, 0.4)
        pg.evaluate("() => addFrame(false)")
        pg.wait_for_timeout(300)
        paint(pg)
        fstroke(pg, 0.5)
        ink(pg)
        fstroke(pg, 0.5, 0.1, 0.9)
        pg.evaluate("() => addFrame(false)")
        pg.wait_for_timeout(300)
        paint(pg)
        fstroke(pg, 0.6)
        ink(pg)
        fstroke(pg, 0.62, 0.15, 0.85)
        pg.evaluate("() => { frame().draw = true; }")
        pg.wait_for_timeout(300)
        sid = post(ctx, pg, "Flip paint, verify_flipwater")
        check("a Flip with paint on three pages posts", bool(sid), str(sid))
        pg.close()
        if sid:
            lp = ctx.new_page()
            watch(lp, "link")
            lp.goto(BASE + "/s/" + sid)
            lp.wait_for_timeout(2500)
            lp.evaluate("() => { " + BLUE + " }")
            single = lp.evaluate("() => typeof water !== 'undefined' && !!water")
            check("the link page lays no single drawing's water under a Flip (each page carries its own)", single is False, str(single))
            # Play first, before anything has shown a page: no picture made at once while it plays
            m0 = lp.evaluate("() => SkriblWatercolor.made()")
            lp.evaluate("() => document.getElementById('playerPlayBtn').click()")
            lp.wait_for_timeout(3000)
            m1 = lp.evaluate("() => SkriblWatercolor.made()")
            check("...and while it plays it makes no picture at once (each page's worked out ahead)", m1 - m0 == 0, f"{m0} -> {m1}")
            lp.evaluate("() => { const b = document.getElementById('playerPlayBtn'); if (b.getAttribute('aria-label') === 'Pause') b.click(); }")
            lp.wait_for_timeout(300)
            along = []
            for k in range(0, 41):
                f = k / 40
                lp.evaluate("(f) => window.__skriblPlayerSeek(f)", f)
                lp.wait_for_timeout(50)
                along.append((lp.evaluate("() => window.__skriblPlayerPage()"), lp.evaluate("() => window.__cvBlue(document.getElementById('canvas'))")))
            still = {}
            for pgi, n in along:
                if pgi >= 0:
                    still.setdefault(pgi, []).append(n)
            grow = [n for pgi, n in along if pgi == -1]
            check("the link page: each still page shows its paint under its ink",
                  set(still) >= {0, 1} and all(min(v) > 2000 for v in still.values()), json.dumps({k: (min(v), max(v)) for k, v in still.items()}))
            check("...and the page that draws itself grows its paint as it draws",
                  len(grow) > 6 and grow[0] < grow[len(grow) // 2] < max(grow) and max(grow) > 2000, f"{grow[:4]}..{grow[-3:]}")
            lp.close()
            fp = ctx.new_page()
            watch(fp, "feed")
            fp.goto(BASE + "/feed")
            fp.wait_for_timeout(1500)
            fp.evaluate("() => { " + BLUE + " }")
            fp.evaluate("(id) => { const p = SkriblInline.find(id); p.el.scrollIntoView(); window.__m0 = window.SkriblWatercolor ? SkriblWatercolor.made() : 0; p.play(); }", sid)
            seen = []
            t0 = time.time()
            while time.time() - t0 < 10:
                s = fp.evaluate("(id) => { const p = SkriblInline.find(id), cv = p.el.querySelector('canvas'); const s = p.state(); return [s.state, Math.round(s.elapsedMs), s.failed, cv ? window.__cvBlue(cv) : -1]; }", sid)
                seen.append(s)
                if s[0] == "paused" and s[1] > 0:
                    break
                fp.wait_for_timeout(80)
            playing = [s for s in seen if s[0] == "playing" and s[1] > 0]
            made = fp.evaluate("() => window.SkriblWatercolor ? SkriblWatercolor.made() - window.__m0 : null")
            # A RED NAMES THE LOOK IT WAS RED FOR (main, Dec 24, once: "26 frames" and the first two and the last
            # two, each with its paint; which look was bare, and when, the row did not say, and slowed eight
            # times, the helper's answer held back, every frame here had its paint).
            odd = [i for i, s in enumerate(seen) if s[2] or (s[0] == "playing" and s[1] > 0 and s[3] <= 300)]
            told = ("; BARE OR FAILED, each between the looks beside it [state, ms, failed, paint]: "
                    + json.dumps([seen[max(0, i - 1):i + 2] for i in odd[:4]])) if odd else ""
            check("the feed's player plays the Flip, each page with its paint (none of its frames bare once it plays)",
                  len(playing) > 6 and not any(s[2] for s in seen) and min(s[3] for s in playing) > 300, f"{len(playing)} frames; {playing[:2]} {playing[-2:]}" + told)
            check("...growing the paint of the page that draws itself, and ending on it whole",
                  seen[-1][0] == "paused" and seen[-1][3] > 2000, json.dumps(seen[-3:]))
            check("...and from the tap on it makes no picture at once, in a frame (each page's worked out before its first one)",
                  made == 0, str(made))
            fp.close()
        ctx.close()

    # ------------------------------------------------------------------ files
    if part("files"):
        print("\nFILES — every frame each export makes")
        STANDS = """async () => { await skriblLoadVendor('gifenc'); if (!window.SkriblVideoRecord) await skriblLoadVendor('videorecord'); """ + BLUE + """
          // each frame as the encoder is handed it: its paint (blue) and its pixels in a number (H)
          window.__gif = []; window.__gifH = []; const real = window.gifenc, q = real.quantize;
          window.gifenc = Object.assign({}, real, { quantize: (d, n, o) => { window.__gif.push(window.__blue(d)); window.__gifH.push(window.__hash(d)); return q(d, n, o); } });
          window.__mp4 = []; window.__mp4H = []; window.SkriblMp4.prepare = async (w, h) => ({ w: w & ~1, h: h & ~1 });
          window.SkriblMp4.encode = async (o) => { const n = Math.ceil(o.durationSec * 30); for (let f = 0; f < n; f++) { o.drawFrame(f, f === n - 1); window.__mp4.push(window.__cvBlue(o.canvas)); window.__mp4H.push(window.__cvHash(o.canvas)); } return null; };
          window.__webm = []; window.__webmH = []; window.SkriblVideoRecord.recordVideo = (o) => { for (let k = 0; k < o.frames; k++) { o.draw(k); window.__webm.push(window.__cvBlue(o.canvas)); window.__webmH.push(window.__cvHash(o.canvas)); } if (o.cancel) o.cancel(); };
          return true; }"""
        # the Pad
        pctx = b.new_context(**DESK, accept_downloads=True)
        pg = pctx.new_page()
        watch(pg, "pad")
        pg.goto(BASE + "/skribl-pad")
        pg.wait_for_timeout(1500)
        pg.evaluate(f"() => {{ window.SkriblHints && SkriblHints.hide && SkriblHints.hide(); setCanvasGround('{GROUND}'); SkriblBrush.setBrush('watercolor'); SkriblBrush.setWater('paint', 'cerulean'); }}")
        pg.evaluate("() => typeof openDrawer === 'function' && openDrawer(null)")
        pg.wait_for_timeout(400)
        x0, y0, w, h = pg.evaluate("() => { const r = document.getElementById('canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
        pg.mouse.move(x0 + 0.15 * w, y0 + 0.4 * h)
        pg.mouse.down()
        for i in range(1, 19):
            pg.mouse.move(x0 + (0.15 + 0.035 * i) * w, y0 + 0.4 * h, steps=3)
            pg.wait_for_timeout(18)
        pg.mouse.up()
        pg.wait_for_timeout(800)   # no Done: its replay ends wet, and a file's hold dries it
        pg.evaluate(STANDS)
        # the drawing as its replay leaves it, dried (its own points, worked out whole), at each file's size
        END = """(wh) => { const lg = getCanvasLogicalSize(), tr = SkriblWatercolor.track(strokes, { w: Math.round(lg.width), h: Math.round(lg.height), paper: bgGrain || '', ground: bgColor });
          for (let g = 0; g < 1e5 && !tr.reach(strokes.length); g++); for (let g = 0; g < 1e5 && !tr.end(); g++);
          const o = document.createElement('canvas'); o.width = wh[0]; o.height = wh[1]; const x = o.getContext('2d'); x.fillStyle = bgColor; x.fillRect(0, 0, o.width, o.height);
          x.save(); x.setTransform(o.width / lg.width, 0, 0, o.height / lg.height, 0, 0); tr.draw(x); x.restore(); return window.__cvHash(o); }"""
        # (a video is 1080 the short way, whatever the screen: lib/videopage.js sizeOf)
        sizes = pg.evaluate("""async () => { await skriblLoadVendor('videopage'); const px = drawingPixelSize(), lw = px.w / px.dpr, lh = px.h / px.dpr, sc = Math.min(1, 480 / Math.max(lw, lh)), v = SkriblVideo.sizeOf('drawn', lw, lh);
          return { gif: [Math.max(2, Math.round(lw * sc)), Math.max(2, Math.round(lh * sc))], mp4: v, webm: v }; }""")
        ends = {k: pg.evaluate(END, v) for k, v in sizes.items()}
        rest = pg.evaluate("""() => { const lg = getCanvasLogicalSize(), px = drawingPixelSize(), o = document.createElement('canvas'); o.width = px.w; o.height = px.h;
          const x = o.getContext('2d'); x.fillStyle = bgColor; x.fillRect(0, 0, o.width, o.height); padWaterPicture(x, o.width, o.height, 0); return window.__cvBlue(o); }""")
        pg.evaluate("() => document.getElementById('exportGif').click()")
        for _ in range(300):
            if pg.evaluate("() => window.__gif.length > 0 && !document.getElementById('exportGif').disabled"):
                break
            pg.wait_for_timeout(100)
        gif = pg.evaluate("() => window.__gif")
        gifH = pg.evaluate("() => window.__gifH")
        pg.evaluate("() => { " + browsing.MAKE_VIDEO + "; }")   # seen first, then made
        for _ in range(300):
            pg.wait_for_timeout(100)
            if pg.evaluate("() => window.__mp4.length > 0 && !document.getElementById('exportVideo').disabled"):
                break
        mp4 = pg.evaluate("() => window.__mp4")
        mp4H = pg.evaluate("() => window.__mp4H")
        pg.evaluate("() => { window.SkriblMp4.prepare = async () => null; }")   # no MP4 here: the click comes to the WebM
        pg.wait_for_timeout(1300)   # the sheet goes once the first is saved
        pg.evaluate("() => { " + browsing.MAKE_VIDEO + "; }")
        for _ in range(300):
            pg.wait_for_timeout(100)
            if pg.evaluate("() => window.__webm.length > 0 && !document.getElementById('exportVideo').disabled"):
                break
        webm = pg.evaluate("() => window.__webm")
        webmH = pg.evaluate("() => window.__webmH")
        pg.wait_for_timeout(1300)
        with pg.expect_download(timeout=20000) as dl:
            pg.evaluate("() => document.getElementById('exportPng').click()")
        png = Path(dl.value.path()).read_bytes()
        import base64
        pngBlue = pg.evaluate("""async (d) => { const im = new Image(); im.src = 'data:image/png;base64,' + d; await im.decode();
          const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; c.getContext('2d').drawImage(im, 0, 0); return window.__cvBlue(c); }""",
                              base64.b64encode(png).decode())

        def grows(a):
            return len(a) > 8 and a[0] < a[len(a) // 3] < a[-1] and a[-1] > 0

        check("the Pad's GIF: every frame carries the paint as the replay has it, growing as it is painted, and it ends on the drawing as its replay leaves it, dried over the hold (pixel for pixel)",
              grows(gif) and gifH[-1] == ends["gif"], f"{len(gif)} frames {gif[:3]}..{gif[-3:]}; last {gifH[-1:]} end {ends['gif']}")
        check("the Pad's MP4 and WebM: the same, frame by frame, each ending on the drawing dried at its own size (pixel for pixel)",
              grows(mp4) and grows(webm) and mp4H[-1] == ends["mp4"] and webmH[-1] == ends["webm"],
              f"{mp4[:2]}..{mp4[-2:]} last {mp4H[-1:]} end {ends['mp4']}; {webm[:2]}..{webm[-2:]} last {webmH[-1:]} end {ends['webm']}")
        hold = webmH[pg.evaluate("() => { const t = buildPlaybackTimeline(); return Math.ceil(t[t.length - 1].playT * 30 / 1000); }"):]   # every frame after its last line is done
        check("...and the paint dries over the hold, not at once: the WebM's hold shows it wet, part way and dry (three or more pictures)",
              len(set(hold)) >= 3 and hold[-1] == ends["webm"], f"{len(set(hold))} different in its last {len(hold)} frames")
        check("the Pad's PNG carries the paint, as the drawing rests", pngBlue == rest, f"{pngBlue} rest {rest}")
        pctx.close()
        # Flip
        ctx, pg = flip(b)
        pg.evaluate("() => { fps = 6; }")
        paint(pg)
        fstroke(pg, 0.35)
        pg.evaluate("() => addFrame(false)")
        pg.wait_for_timeout(300)
        fstroke(pg, 0.55)
        pg.evaluate("() => addFrame(false)")
        pg.wait_for_timeout(300)
        fstroke(pg, 0.7)
        pg.evaluate("() => { frame().draw = true; }")
        pg.wait_for_timeout(400)
        pg.evaluate(STANDS)
        pages = pg.evaluate("""() => frames.map(f => { const c = document.createElement('canvas'); c.width = CW; c.height = CH; const x = c.getContext('2d');
          drawFrameTo(x, f); const r = { whole: window.__cvBlue(c) };
          // the page as it rests: its ground, then its dried picture (pageWater), pixel for pixel (these pages are all paint)
          const d = document.createElement('canvas'); d.width = CW; d.height = CH; const y = d.getContext('2d');
          drawBackdrop(y); SkriblWatercolor.pageWater(y, f.strokes, { w: Math.round(CW), h: Math.round(CH), paper: bgGrain || '', ground: bgColor });
          const a = x.getImageData(0, 0, CW, CH).data, z = y.getImageData(0, 0, CW, CH).data; let off = 0; for (let i = 0; i < a.length; i++) if (Math.abs(a[i] - z[i]) > 2) off++;
          r.off = off;
          if (frameDraw(f)) r.reveal = [0, 0.25, 0.5, 0.75, 1].map(p => { x.clearRect(0, 0, CW, CH); drawFrameTo(x, f, p); return window.__cvBlue(c); });
          return r; })""")
        check("Flip's files paint each page as it rests, its paint dried (drawFrameTo against the page's dried picture, pixel for pixel), and a page that draws itself grows its paint to the whole",
              all(p["whole"] > 2000 and p["off"] == 0 for p in pages) and pages[2]["reveal"][0] == 0
              and pages[2]["reveal"][1] < pages[2]["reveal"][2] < pages[2]["reveal"][4] == pages[2]["whole"], json.dumps(pages))
        pg.evaluate("() => exportGIF()")
        for _ in range(300):
            if pg.evaluate("() => !exporting && window.__gif.length > 0"):
                break
            pg.wait_for_timeout(100)
        fgif = pg.evaluate("() => window.__gif")
        pg.evaluate("() => { gifBgMode = 'transparent'; window.__gif = []; }")
        pg.evaluate("() => exportGIF()")
        for _ in range(300):
            if pg.evaluate("() => !exporting && window.__gif.length > 0"):
                break
            pg.wait_for_timeout(100)
        tgif = pg.evaluate("() => window.__gif")
        # Its video: 1080 the short way, a page that draws itself drawn to the moment (flip_video.js), so each
        # frame is held to its page's paint at that size.
        wh = pg.evaluate("async () => { await skriblLoadVendor('videopage'); return SkriblVideo.sizeOf('drawn', CW, CH); }")
        at = pg.evaluate("""(wh) => frames.map(f => { const c = document.createElement('canvas'); c.width = wh[0]; c.height = wh[1]; const x = c.getContext('2d');
          x.setTransform(wh[0] / CW, 0, 0, wh[1] / CH, 0, 0); drawFrameTo(x, f); return window.__cvBlue(c); })""", wh)
        made = {}
        for what in ("mp4", "webm"):
            if what == "webm":
                pg.evaluate("() => { window.SkriblMp4.prepare = async () => null; }")
            pg.wait_for_timeout(1300)   # the sheet goes once a file is saved
            pg.evaluate("() => { " + browsing.MAKE_VIDEO + "; }")
            for _ in range(300):
                pg.wait_for_timeout(100)
                if pg.evaluate("(w) => window['__' + w].length > 0 && !document.getElementById('exportVideo').disabled", what):
                    break
            made[what] = pg.evaluate("(w) => window['__' + w]", what)
        # A POINT RECORDED AT THE VERY MILLISECOND A FRAME SHOWS IS IN BOTH LOOPS. The row below went red on main twice
        # (Dec 23, Dec 24: "the second loop differs from the first at 2 of 35 frames, first at frame 27: 30938 then
        # 29640"), and green again each time it was run again. In a film of six beats a second at thirty frames, a
        # frame's moment is a whole tenth of a second every third frame, and worked out as it came it stood a hair
        # either side of that in the two loops (frame 27 of 35: 600.0000000000001, then 599.9999999999999). A point
        # recorded at exactly that millisecond was in one and not the other; a hand's points land on one only now
        # and then. Here the page that draws itself is made the film main had (800 ms, five beats, 35 frames a loop)
        # with a point at 600 ms and one at 700.
        pts = pg.evaluate("""() => { const p = frames[2].strokes, n = p.length; p.forEach((q, k) => { q.t = Math.round(k * 800 / (n - 1)); });
          const near = (ms) => { let b = 1; for (let k = 1; k < n - 1; k++) if (Math.abs(p[k].t - ms) < Math.abs(p[b].t - ms)) b = k; p[b].t = ms; return b; };
          return [n, near(600), near(700), p.every((q, k) => !k || q.t > p[k - 1].t)]; }""")
        pg.wait_for_timeout(1300)
        pg.evaluate("() => { window.__webm = []; window.__webmH = []; " + browsing.MAKE_VIDEO + "; }")
        for _ in range(300):
            pg.wait_for_timeout(100)
            if pg.evaluate("() => window.__webm.length > 0 && !document.getElementById('exportVideo').disabled"):
                break
        onthe = pg.evaluate("() => window.__webm")
        half = len(onthe) // 2
        differs = [i for i, (a2, b2) in enumerate(zip(onthe[:half], onthe[half:2 * half])) if a2 != b2]
        check("...and with a point of that page recorded at the very millisecond a frame shows (600 and 700 ms into its 800), the second loop is still the first, frame for frame",
              half == 35 and pts[3] and len(set(onthe[:half])) > 5 and not differs,
              f"{pts[0]} points, the two at {pts[1]} and {pts[2]}, each later than the last {pts[3]}; {half} frames a loop; differs at {differs[:6]}: {[(onthe[i], onthe[half + i]) for i in differs[:3]]}")
        check("Flip's GIF, on its colour and see-through: every frame carries its page's paint",
              len(fgif) >= 5 and min(fgif) > 1000 and len(tgif) == len(fgif) and min(tgif) > 1000, f"{fgif} {tgif}")
        check("...and the page that draws itself ends the GIF whole and dried, as the page rests (worked out exactly, whatever it takes)",
              fgif and fgif[-1] == pages[2]["whole"], f"{fgif[-1:]} whole {pages[2]['whole']}")
        near = lambda a, b: abs(a - b) <= 0.02 * b

        def wrong(v):   # five frames to a beat (6 a second in 30): two still pages, then the one that draws itself; twice round
            """What is not as it should be, each in words (Dec 23: this row went red once on main, postgresql
            4/10 after #1487, green alone here and on the job run again, and its detail could not say which
            of its eight conditions it was)."""
            half = len(v) // 2; one = v[:half]; two = v[half:2 * half]; grow = one[10:]
            out = []
            if not half > 20:
                out.append(f"only {half} frames a loop")
            if one != two:
                d = [i for i, (a, b) in enumerate(zip(one, two)) if a != b]
                out.append(f"the second loop differs from the first at {len(d)} of {half} frames, first at frame {d[0]}: {one[d[0]]} then {two[d[0]]}")
            if not all(near(n, at[0]) for n in one[:5]):
                out.append(f"the first still page reads {one[:5]}, its paint {at[0]}")
            if not all(near(n, at[1]) for n in one[5:10]):
                out.append(f"the second still page reads {one[5:10]}, its paint {at[1]}")
            if grow and not grow[0] < 0.2 * at[2]:
                out.append(f"the page that draws itself starts at {grow[0]} of {at[2]}")
            if not all(b >= a - 0.02 * at[2] for a, b in zip(grow, grow[1:])):
                out.append("its paint shrinks between two frames")
            if not len(set(grow)) > 12:
                out.append(f"only {len(set(grow))} different frames as it grows")
            if not (grow and near(grow[-1], at[2])):
                out.append(f"it ends at {grow[-1:]} of {at[2]}")
            return out
        check("Flip's MP4 and WebM: each still page has its paint in every frame, the page that draws itself grows its paint frame by frame to the whole, and the second loop is the first, frame for frame",
              not any(wrong(v) for v in made.values()),
              f"{wh} {at}; {json.dumps({k: [len(v), v[:2], v[5:7], v[10:len(v) // 2:6], v[-1:]] for k, v in made.items()})}; not as it should be: "
              f"{json.dumps({k: wrong(v) for k, v in made.items()})}")
        ctx.close()

    # -------------------------------------------------------------------- lens
    if part("lens"):
        print("\nLENS — Flip's eyedropper and its lens read the paint")
        ctx, pg = flip(b)
        paint(pg)
        fstroke(pg, 0.5)
        for _ in range(200):
            if not pg.evaluate("() => !!_flipWater && _flipWater.busy()"):
                break
            pg.wait_for_timeout(100)
        pg.evaluate("() => render()")
        pg.wait_for_timeout(200)
        # What the eyedropper and its lens read (paintArtwork, lib/artwork.js
        # stage), against the page as painted on screen: Flip's own canvas
        # there holds the backdrop, the page's water and its ink.
        got = pg.evaluate("""() => {
          const x = Math.round(0.5 * CW * RS), y = Math.round(0.5 * CH * RS);
          const d = paintArtwork().getContext('2d').getImageData(x, y, 1, 1).data;
          const p = document.getElementById('pad').getContext('2d').getImageData(x, y, 1, 1).data;
          return { pick: [d[0], d[1], d[2]], painted: [p[0], p[1], p[2]], busy: !!_flipWater.busy() };
        }""")
        g = GROUND.lstrip("#")
        ground = [int(g[i:i + 2], 16) for i in (0, 2, 4)]
        off = max(abs(a - b) for a, b in zip(got["pick"], got["painted"]))
        far = max(abs(a - b) for a, b in zip(got["pick"], ground))
        check("Flip's eyedropper and its lens read the paint: over a wash at rest the colour they read is the page as"
              " painted there (within 8 a channel), not the paper's",
              not got["busy"] and off <= 8 and far > 20, json.dumps(dict(got, off=off, from_paper=far)))
        ctx.close()

    # ---------------------------------------------------------------- recolour
    if part("recolour"):
        print("\nRECOLOUR — a painted line takes the new colour as its paint")
        ctx, pg = flip(b)
        paint(pg)                                   # cerulean

        def settle():
            for _ in range(300):
                if not pg.evaluate("() => !!_flipWater && _flipWater.busy()"):
                    break
                pg.wait_for_timeout(100)
            pg.evaluate("() => render()")
            pg.wait_for_timeout(250)
        # The page on screen, and the picture of it Play and the files lay
        # (lib/flipwater.js paint, dried: lib/watercolor.js pageWater): red,
        # blue and green pixels, every fourth.
        READ = """() => { const q = frame().strokes[0], pad = document.getElementById('pad');
          const cv = document.createElement('canvas'); cv.width = pad.width; cv.height = pad.height;
          const cx = cv.getContext('2d'); cx.setTransform(RS, 0, 0, RS, 0, 0); _flipWater.paint(cx, frame().strokes, { dried: true });
          const count = (c) => { const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; const n = { red: 0, blue: 0, green: 0 };
            for (let i = 0; i < d.length; i += 16) { if (d[i + 3] < 20) continue; const r = d[i], g = d[i + 1], b = d[i + 2];
              if (r - b > 30 && r - g > 30) n.red++; else if (b - r > 30) n.blue++; else if (g - b > 30 && g > r) n.green++; } return n; };
          return { p: JSON.stringify(q && q.wc && q.wc.p), color: q && q.color, page: count(pad), picture: count(cv), log: actionLog.length }; }"""
        fstroke(pg, 0.5)
        settle()
        was = pg.evaluate(READ)
        red = pg.evaluate("() => SkriblWatercolor.hex('cadred', 0.7)")
        pg.evaluate("""(red) => { SkriblBrush.setBrush('pen'); setColor(red); setTool('select');
          selSpans = [[0, frame().strokes.length]]; syncSelBar(); selRender(null); }""", red)
        pg.wait_for_timeout(250)
        pg.click("#sbColor")
        pg.wait_for_timeout(500)
        settle()
        got = pg.evaluate(READ)
        soft = pg.evaluate("""() => { const h = SkriblWatercolor.hex([['cadred', 1]], 0.55);
          return 'rgba(' + parseInt(h.slice(1, 3), 16) + ', ' + parseInt(h.slice(3, 5), 16) + ', ' + parseInt(h.slice(5, 7), 16) + ', 0.55)'; }""")
        check("Select's Color on a painted line gives it the paint that looks most like the pen's colour (Cadmium red"
              " for its own dot's colour), every point the paint's soft colour, one step of undo",
              was["p"] == '[["cerulean",1]]' and got["p"] == '[["cadred",1]]' and got["color"] == soft
              and got["log"] == was["log"] + 1, json.dumps({"was": was["p"], "now": got["p"], "color": got["color"],
                                                             "log": [was["log"], got["log"]]}))
        check("...and the page's water is worked out again in it: red where it was blue, on screen and in the picture"
              " Play and the files lay (never the old paint kept)",
              was["page"]["blue"] > 400 and was["picture"]["blue"] > 400
              and got["page"]["red"] > 400 and got["page"]["blue"] < was["page"]["blue"] // 10
              and got["picture"]["red"] > 400 and got["picture"]["blue"] < was["picture"]["blue"] // 10,
              json.dumps({"was": [was["page"], was["picture"]], "now": [got["page"], got["picture"]]}))
        pg.click("#sbColor")
        pg.wait_for_timeout(400)
        again = pg.evaluate(READ)
        check("a second Color, the line already in that paint, changes nothing (no step of undo)",
              again["p"] == got["p"] and again["log"] == got["log"], json.dumps({"p": again["p"], "log": again["log"]}))
        pg.evaluate("() => { selClear(true); setTool('pen'); }")
        pg.click("#undo")
        pg.wait_for_timeout(400)
        settle()
        back = pg.evaluate(READ)
        check("Undo puts the old paint back, and its water", back["p"] == '[["cerulean",1]]' and back["page"]["blue"] > 400
              and back["page"]["red"] < 100, json.dumps({"p": back["p"], "page": back["page"]}))
        # RECOLOR, a tap on the line with a green pen.
        green = pg.evaluate("() => SkriblWatercolor.hex('sap', 0.7)")
        pg.evaluate("(g) => { setColor(g); _recolor.arm(); }", green)
        pg.wait_for_timeout(300)
        bx = pg.locator("#pad").bounding_box()
        pg.mouse.click(bx["x"] + 0.5 * bx["width"], bx["y"] + 0.5 * bx["height"])
        pg.wait_for_timeout(700)
        settle()
        rc = pg.evaluate(READ)
        check("Recolor, a tap on a painted line, gives it the paint too (Sap green for its own dot's colour), its"
              " water worked out again in it",
              rc["p"] == '[["sap",1]]' and rc["page"]["green"] > 400 and rc["page"]["blue"] < back["page"]["blue"] // 4,
              json.dumps({"p": rc["p"], "page": rc["page"]}))
        ctx.close()

    check("no page errors and no console errors, in every page the suite opened", not ERRS, f"{len(ERRS)}: {ERRS[:4]}")
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed" + (f"  FAILURES: {', '.join(r[1] for r in bad)}" if bad else ""))
sys.exit(1 if bad else 0)
