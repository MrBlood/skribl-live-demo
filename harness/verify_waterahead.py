"""X3, WATERCOLOR KEEPING UP AT 16x (the owner's "Yes to cal's picks", Dec 21,
to the mock https://claude.ai/artifact/FWCpbqLkBRTpsM4bEsGmGu: B, a helper
thread works the paint out from the moment a drawing is open, and the brush
waits for the paint; nothing new on the screen). lib/watercolor.js helper and
hold; app.js waterFor and waterHold; inlineplayer.js. DECISIONS.md,
"Watercolor at 16x, built".

A wet painting's water is more work than a fast replay is long, so every
replay of a painting works it out on a thread of its own and lays the
pictures it sends, and its clock goes no further than its paint.

  engine  In a page: a wet painting walked through its helper to its end is
          the engine's own water, pixel for pixel, on two papers; asked again
          at a point behind (a seek back), the water at that point; a helper
          whose thread fails goes on on the page's own thread and ends on the
          same water; with no Worker there is no helper (the player keeps
          track()'s).
  link    The link page at the author's 16x: one helper thread, started as
          the page has the drawing; its pictures ahead before Play a frame's
          place apart at 16x (not at 1x: its head start at the speed it
          starts at); once the first picture is there, the brush never ahead
          of its paint, and the clock held while the paint was behind; the
          replay to its end, on the engine's own water worked out whole.
          At rest, before Play: the drawing as it rests first, its picture
          sent as it grows, before any of the replay's; the post's picture
          goes only once the paint is there.
  playnow Play pressed before the drawing at rest is whole: the replay's
          paint comes first (the helper told), and the replay ends.
  nowork  The same with no Worker: the water on the page's own thread, the
          clock still held, the replay to its end on the same water.
  feed    The in-post player (/feed): one helper for the post that plays, the
          brush never ahead of its paint, the replay to its end and the paper
          dried after it (past the last point it dries on, a picture a
          frame: skribl:ended is the last point's); its thread let go when
          another post plays.
  pad     The Pad's own Play at 16x: one helper, the brush never ahead of its
          paint, its thread let go when Play stops.
  flip    A painted Flip's pages worked out ahead (ahead(), Flip's half of the
          same yes): past their first few ms here, made on a helper thread
          and laid here the same as made here, Play's wait called once and
          at once after the last page (nothing made again here), the thread
          let go; stopped part way, let go and never called; with no Worker
          or a thread that fails, the frame loop here makes them, the same.
          The link page of a posted painted Flip: its pages on one helper,
          let go, and the Flip played to its end with Play pressed at once.
          (The feed's player and Flip's own Play ask the same ahead();
          verify_flipwater's players and play rows run through it.)

NOT TESTED HERE: a song that keeps the clock (the paint catches up there, as
before: waterHold is not asked); Safari's workers (no WebKit here).

WATERAHEAD_ONLY=<part>[,<part>] runs those parts only (calibration).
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
ONLY = {x.strip() for x in os.environ.get("WATERAHEAD_ONLY", "").split(",") if x.strip()}


def part(x):
    return not ONLY or x in ONLY


if ONLY:
    print(f"WATERAHEAD_ONLY={','.join(sorted(ONLY))}: part of the suite, not its run")

# A WET PAINTING, made by the Pad's own rules (verify_watercolor's pad(): each
# point at the water's earliest, a brush lifted where the water moved on, a
# moment of the paper's a one-point line): Wet paper and a sky of wide wet
# sweeps (the whole sheet wet, the costliest water there is), a glow dropped
# in, Let it dry, two hills, a few dabs, posted wet, so past its last point
# the paper dries out a picture at a time. About 16 s of painting; its water
# about five seconds' work on this box, against a replay under a second at
# 16x, so the brush has to wait for its paint.
PAINTING = r"""
window.WApaint = function (paper) {
  const W = window.SkriblWatercolor, OPTS = { w: 816, h: 612, paper: paper, ground: '#f6f2ea' };
  const wc = W.create(OPTS.w, OPTS.h, OPTS), strokes = [];
  const reach = (ms) => { for (let i = 0; i < 1e6 && !wc.to(ms); i++); };
  let sum = 0, frame = 0, last = null, now = 0, T = 0, seed = 4242;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const frames = (until) => { while (now < until) { now += (frame++ % 3 ? 16 : 9); if (last != null) wc.to(sum + (now - last)); } };
  const write = (t) => { let ext = last == null ? sum : sum + Math.max(0, t - last); const early = wc.earliest();
    if (last != null && ext < early) { t += early - ext; ext = early; } sum = ext; last = t; reach(sum); return t; };
  function line(brush, x0, y0, x1, y1, ms, size) {
    const n = Math.max(2, Math.round(ms / 16)), pts = [];
    for (let i = 0; i <= n; i++) {
      const f = i / n, t0 = T + Math.round(ms * f); frames(t0); const t = write(t0);
      const p = { x: Math.round((x0 + (x1 - x0) * f) * 100) / 100, y: Math.round((y0 + (y1 - y0) * f + 6 * Math.sin(f * 6.2)) * 100) / 100,
                  size: Math.round(size * (0.8 + 0.2 * Math.sin(Math.PI * f)) * 100) / 100, t, color: 'rgba(79, 163, 214, 0.55)' };
      if (!i) { p.start = true; p.pen = 'water'; p.wc = brush; }
      strokes.push(p); pts.push(p); wc.line(pts, pts.length - 1, brush, sum);
    }
    T += ms; const up = T + 120; frames(up);
    if (Math.max(sum + Math.max(0, up - last), wc.earliest()) > sum) {
      const lp = pts[pts.length - 1], t = write(up), p = { x: lp.x, y: lp.y, size: lp.size, t, color: lp.color };
      strokes.push(p); pts.push(p); wc.line(pts, pts.length - 1, brush, sum);
    }
    wc.lift(); T = up;
  }
  function moment(d) { frames(T); const t = write(T);
    strokes.push({ x: 0, y: 0, size: 0.01, t, color: 'rgba(0, 0, 0, 0)', start: true, pen: 'water', wc: d });
    if (d.do === 'wet') wc.wet(); else if (d.do === 'tilt') wc.tilt(d.a); else { for (let i = 0; i < 1e6 && !wc.settle(); i++); }
    T += 50; }
  const B = (p, w, b, g, e) => ({ p, w, b, g, e });
  T += 400; moment({ do: 'wet' }); T += 500;
  const SKY = B([['cerulean', 0.7], ['ultra', 0.3]], 11, 75, 60, 40);
  for (let r = 0; r < 3; r++) { line(SKY, 20, 40 + r * 50, 796, 52 + r * 46, 1200, 70); T += 300; }
  line(B([['rose', 0.5], ['hansa', 0.5]], 9, 80, 55, 30), 160, 160, 480, 175, 900, 60); T += 900;
  moment({ do: 'done' }); T += 600;   // Let it dry
  const HILL = B([['ultra', 0.6], ['violet', 0.4]], 8, 55, 70, 50), GRN = B([['sap', 1]], 8, 65, 75, 45);
  line(HILL, 10, 310, 806, 280, 1400, 54); T += 250;
  line(GRN, 10, 400, 806, 420, 1400, 58); T += 300;
  const LEAF = B([['pgreen', 0.6], ['hansa', 0.4]], 6, 60, 80, 55);
  for (let r = 0; r < 6; r++) { const cx = 560 + 120 * (rnd() - 0.5), cy = 230 + 90 * (rnd() - 0.5); line(LEAF, cx, cy, cx + 30, cy + 12, 220, 36); T += 200; }
  T += 500;   // and posted wet: past its last point the paper dries out
  const groups = []; let n = 0; strokes.forEach((q, i) => { if (i && q.start) { groups.push(n); n = 0; } n++; }); groups.push(n);
  return { strokes, groups, opts: OPTS };
};
"""
# A PAINTED FLIP: n pages on dry paper, three wet lines on each, a few
# hundred ms of water work a page here, so its pages outlast their first few
# ms on the page's own thread and go to the helper.
FLIPPAGES = r"""(n) => { const P = [], B = { p: [['cerulean', 0.6], ['rose', 0.4]], w: 9, b: 70, g: 70, e: 55 };
  for (let k = 0; k < n; k++) { const s = []; let t = 0;
    for (let L = 0; L < 3; L++) { for (let i = 0; i < 40; i++) {
        const p = { x: 60 + i * 17, y: 120 + L * 150 + Math.round(400 * Math.sin(i / 6 + k)) / 10, size: 34, t, color: 'rgba(79, 163, 214, 0.55)' };
        if (!i) { p.start = true; p.pen = 'water'; p.wc = B; } s.push(p); t += 16; } t += 300; }
    P.push({ strokes: s, strokeGroups: [40, 40, 40] }); }
  return P; }"""
# Each page as laid (pageWater, only: never made there) against the picture
# made afresh on the page's own thread: how many values apart, and inked.
SAMEPAGES = """(pages, o) => pages.map((pg) => { const W = SkriblWatercolor, cols = Math.ceil(o.w / 4), rows = Math.ceil(o.h / 4);
  const at = () => { const c = document.createElement('canvas'); c.width = cols; c.height = rows; const x = c.getContext('2d'); x.setTransform(cols / o.w, 0, 0, rows / o.h, 0, 0); return x; };
  const a = at(), laid = W.pageWater(a, pg.strokes, o, true), b = at(), pic = W.picture(pg.strokes, Object.assign({ dried: true }, o));
  b.save(); b.imageSmoothingEnabled = true; b.imageSmoothingQuality = 'high'; b.drawImage(pic, 0, 0, o.w, o.h); b.restore();
  const A = a.getImageData(0, 0, cols, rows).data, Bd = b.getImageData(0, 0, cols, rows).data; let apart = 0, inked = 0;
  for (let i = 0; i < A.length; i++) { if (A[i] !== Bd[i]) apart++; if ((i & 3) === 3 && A[i]) inked++; }
  return [laid, apart, inked]; })"""
# A replay's water as laid: drawn a pixel a cell on a canvas of its own, as
# every player lays it, and printed (an engine, a track and a helper all draw).
PIC = """(w) => { const z = w && (w.size || (w.water && w.water.size)); if (!z || !w.draw) return null;
  const c = document.createElement('canvas'); c.width = z.cols; c.height = z.rows; const x = c.getContext('2d');
  x.setTransform(z.cols / z.w, 0, 0, z.rows / z.h, 0, 0); w.draw(x);
  const d = x.getImageData(0, 0, z.cols, z.rows).data; let h = 2166136261 >>> 0, inked = 0;
  for (let i = 0; i < d.length; i++) { h ^= d[i]; h = Math.imul(h, 16777619) >>> 0; if ((i & 3) === 3 && d[i]) inked++; }
  return (h >>> 0).toString(16) + '/' + inked; }"""
# The replay's clock as every player builds it with Tight pauses (app.js
# pauseAfter: 50 ms of a pause kept, a Let it dry's second).
TIMELINE = """(strokes) => { const tl = [{ i: 0, playT: 0 }]; let playT = 0;
  for (let i = 1; i < strokes.length; i++) { const gap = strokes[i].t - strokes[i - 1].t, q = strokes[i - 1];
    const cap = q && q.start && q.pen === 'water' && q.wc && q.wc.do === 'done' ? 1000 : 50;
    if (gap > 0) playT += Math.min(gap, cap); tl.push({ i, playT }); } return tl; }"""
OPTS = "{ w: 816, h: 612, paper, ground: '#f6f2ea' }"


def WATCH(noworker=False):
    """What the page did, read by the suite: each Worker made (and let go), the
    pictures it sent (when, at what ms, whether drying), each frame's ask of
    the water after the hold and its answer, the frames the clock was held,
    and when a post's replay ended. With noworker, a browser with no Worker."""
    return r"""(() => {
  const X = window.__WA = { made: 0, gone: 0, pics: [], asks: [], held: 0, ended: 0, rests: [], poster: [] };
  // The link page's post picture: shown, or going; with the water layer's paint at that moment.
  document.addEventListener('DOMContentLoaded', () => {
    const box = document.getElementById('playerPoster'); if (!box) return;
    const paint = () => { const c = document.querySelector('canvas.water-layer'); let n = 0;
      if (c && c.width) { const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; for (let i = 3; i < d.length; i += 16) if (d[i]) n++; } return n; };
    const log = () => X.poster.push([performance.now(), box.isConnected && !box.hidden && !box.classList.contains('gone'), paint()]);
    log(); const mo = new MutationObserver(log); mo.observe(box, { attributes: true }); mo.observe(box.parentNode, { childList: true });
  });
  const OW = window.Worker;
  if (%s) window.Worker = undefined;
  else if (OW) window.Worker = function (u) { X.made++; const w = new OW(u);
    w.addEventListener('message', (e) => { const d = e.data || {}; if (d.t === 'pic') X.pics.push([performance.now(), d.ms, d.gen, !!d.dry]);
      if (d.t === 'page') X.pages = (X.pages || 0) + 1;
      if (d.t === 'rest') X.rests.push([performance.now(), !!d.part]); });
    const t = w.terminate.bind(w); w.terminate = () => { X.gone++; t(); }; return w; };
  document.addEventListener('skribl:ended', () => { X.ended = performance.now(); });
  setInterval(() => { const W = window.SkriblWatercolor; if (!W || W.__wa) return; W.__wa = true; const fo = W.follow, ho = W.hold;
    W.follow = function (tl, i, ms, exact) { const r = fo.apply(this, arguments); if (!exact) X.asks.push([performance.now(), ms, r]); return r; };
    W.hold = function (tl, ms, r) { const h = ho.apply(this, arguments); if (h < ms) X.held++; return h; }; }, 10);
})()""" % ("true" if noworker else "false")


ERRS = []
EXPECTED = "no helper here"   # the failing helper's own words (engine, below)


def watch(pg, tag):
    pg.on("pageerror", lambda e: ERRS.append(f"{tag} pageerror: {e}"))
    pg.on("console", lambda m: ERRS.append(f"{tag} console: {m.text[:200]}")
          if m.type == "error" and EXPECTED not in m.text else None)


def engine_page(ctx, extra=""):
    """A page of the site's own address with the engine and the painting on it."""
    pg = ctx.new_page()
    watch(pg, "engine")
    pg.route(BASE + "/__waterahead", lambda r: r.fulfill(
        body="<!doctype html><meta charset=utf-8><body>" + extra + "<script src='/static/skribl/lib/watercolor.js'></script>",
        content_type="text/html"))
    pg.goto(BASE + "/__waterahead")
    pg.add_script_tag(content=PAINTING)
    return pg


def painting(ctx, paper):
    """The painting on this paper, and the engine's own water for it, worked
    out whole on a page's own thread (its picture's print)."""
    ep = engine_page(ctx)
    got = ep.evaluate(f"""([paper]) => {{ const P = WApaint(paper), W = SkriblWatercolor, T = W.track(P.strokes, {OPTS});
      for (let g = 0; g < 1e6 && !T.reach(P.strokes.length); g++); for (let g = 0; g < 1e6 && !T.end(); g++);
      return {{ strokes: P.strokes, groups: P.groups, mine: ({PIC})(T) }}; }}""", [paper])
    ep.close()
    return got


def post(ctx, strokes, groups, paper, title, speed=16):
    """A drawing posted as the Pad posts one, at the author's speed: its id."""
    pg = ctx.new_page()
    pg.goto(BASE + "/skribl-pad")   # Skribl's token, from one of its pages
    pg.close()
    pay = {"version": 2, "schemaVersion": 2, "canvasSize": {"cssWidth": 816, "cssHeight": 612, "dpr": 1},
           "frames": [{"strokes": strokes, "strokeGroups": groups, "background": {"color": "#f6f2ea", "grain": paper}}],
           "title": title, "caption": "", "visibility": "public", "playSpeed": speed}
    tok = next((c["value"] for c in ctx.cookies(BASE) if c["name"] == "skribl_csrf"), "")
    r = ctx.request.post(BASE + "/api/skribls", data=json.dumps(pay),
                         headers={"Content-Type": "application/json", "X-Skribl-CSRF": tok})
    return (r.json() or {}).get("id") if r.ok else None


def until(pg, expr, secs, arg=None):
    """True once expr is true in the page, polled, within secs; never raises."""
    for _ in range(int(secs * 5)):
        try:
            if pg.evaluate(expr, arg):
                return True
        except Exception:
            pass
        pg.wait_for_timeout(200)
    return False


def ahead_ok(x):
    """Once the first picture is there, every frame's ask of the water after the
    hold is answered yes: the brush never ahead of its paint."""
    asks = x["asks"]
    first = next((k for k, a in enumerate(asks) if a[2]), None)
    late = [a for a in asks[first:] if not a[2]] if first is not None else asks
    return first is not None and not late, {"asks": len(asks), "before the first picture": first, "behind after it": len(late),
                                            "held frames": x["held"]}


from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx0 = b.new_context()
    COLD = painting(ctx0, "cold")
    print(f"the painting: {len(COLD['strokes'])} points, {round(COLD['strokes'][-1]['t'] / 1000, 1)} s of painting")

    # ------------------------------------------------------------------ engine
    if part("engine"):
        print("\nENGINE — a painting's water through its helper, in a page")
        WALK = f"""async ([strokes, paper, failing, seekBack]) => {{
          const W = SkriblWatercolor, tl = ({TIMELINE})(strokes), opts = Object.assign({{ rate: () => 64 }}, {OPTS});
          if (failing) {{ const OW = window.Worker; window.Worker = function () {{
            const w = new OW(URL.createObjectURL(new Blob(['throw new Error("{EXPECTED}")'], {{ type: 'text/javascript' }})));
            w.addEventListener('error', () => {{ window.__failed = (window.__failed || 0) + 1; }}); return w; }}; }}
          tl.water = W.helper(strokes, opts, tl);
          if (!tl.water) return {{ none: true }};
          const search = (ms) => {{ let lo = 0, hi = tl.length; while (lo < hi) {{ const m = (lo + hi) >> 1; if (tl[m].playT <= ms) lo = m + 1; else hi = m; }} return lo; }};
          const t0 = performance.now(); let ms = 0, done = false;
          while (performance.now() - t0 < 60000) {{
            const i = search(ms); W.follow(tl, i, ms);
            if (i >= tl.length && W.finish(tl)) {{ done = true; break; }}
            ms = W.hold(tl, ms + 4000, 64);
            await new Promise(r => setTimeout(r, 4));
          }}
          const out = {{ helper: !!tl.water.helper, done, end: ({PIC})(tl.water), failed: window.__failed || 0 }};
          if (seekBack) {{
            // asked again at a line's first point a little past half way, until the helper is there
            const j = tl.findIndex((e, k) => k > tl.length * 0.55 && strokes[e.i].start && !(strokes[e.i].wc || {{}}).do);
            const at = tl[j].playT, ib = search(at), t1 = performance.now();
            let there = false;
            while (!there && performance.now() - t1 < 60000) {{ there = W.follow(tl, ib, at); if (!there) await new Promise(r => setTimeout(r, 4)); }}
            const T2 = W.track(strokes, {OPTS}), tl2 = ({TIMELINE})(strokes); tl2.water = T2;
            for (let g = 0; g < 1e5 && !W.follow(tl2, ib, at, true); g++);
            Object.assign(out, {{ there, back: ({PIC})(tl.water), backHere: ({PIC})(T2) }});
          }}
          return out;
        }}"""
        for paper, P in (("cold", COLD), ("hemp", painting(ctx0, "hemp"))):
            pg = engine_page(ctx0)
            r = pg.evaluate(WALK, [P["strokes"], paper, False, paper == "cold"])
            check(f"{paper}: a wet painting walked through its helper to its end is the engine's own water, pixel for pixel",
                  r.get("helper") and r.get("done") and r.get("end") == P["mine"] and P["mine"].split("/")[1] != "0",
                  f"ended {r.get('done')}: helper {r.get('end')} engine {P['mine']}")
            if paper == "cold":
                check("...and asked again at a point behind it (a seek back), the water at that point, as this thread works it out",
                      r.get("there") and r.get("back") == r.get("backHere") and r.get("back") != r.get("end"),
                      f"{r.get('back')} here {r.get('backHere')}")
            pg.close()
        pg = engine_page(ctx0)
        r = pg.evaluate(WALK, [COLD["strokes"], "cold", True, False])
        check("a helper whose thread fails goes on on the page's own thread, and ends on the same water",
              r.get("helper") and r.get("failed") == 1 and r.get("done") and r.get("end") == COLD["mine"],
              f"failed {r.get('failed')}, ended {r.get('done')}: {r.get('end')} engine {COLD['mine']}")
        pg.close()
        pg = engine_page(ctx0)
        none = pg.evaluate(f"""([strokes, paper]) => {{ const W = SkriblWatercolor, few = strokes.slice(0, 60), tl = ({TIMELINE})(few);
          const here = !!W.helper(few, {OPTS}, tl); window.Worker = undefined; return [here, W.helper(few, {OPTS}, tl) === null]; }}""",
                           [COLD["strokes"], "cold"])
        check("with no Worker there is no helper (the player keeps the water on its own thread); with one, there is",
              none == [True, True], str(none))
        pg.close()

    sid = None
    if part("link") or part("playnow") or part("nowork") or part("feed") or part("pad"):
        sid = post(ctx0, COLD["strokes"], COLD["groups"], "cold", "Wet sky")
        ink = [{"x": 120 + 40 * k, "y": 200 + 30 * (k % 3), "size": 6, "t": 40 * k, "color": "#7c5cff"} for k in range(12)]
        ink[0].update(start=True)
        other = post(ctx0, ink, [12], "", "A line")
        check("the painting posted, at its author's 16x, and a drawing in ink beside it", bool(sid and other), f"{sid} {other}")

    def link_page(noworker):
        ctx = b.new_context(viewport={"width": 1280, "height": 860})
        ctx.add_init_script(WATCH(noworker))
        pg = ctx.new_page()
        watch(pg, "nowork" if noworker else "link")
        pg.goto(BASE + f"/s/{sid}")
        return ctx, pg

    def play_to_end(pg):
        """Play pressed, and the replay to its end: its button Play again, its water ended."""
        pg.evaluate("() => { window.__WA.asks = []; window.__WA.held = 0; }")
        pg.click("#playerPlayBtn")
        return until(pg, "() => window.__WA.asks.length > 0", 20) and until(
            pg, """() => document.getElementById('playerPlayBtn').getAttribute('aria-label') === 'Play'
                   && typeof water !== 'undefined' && !!water && water.ended()""", 90)

    # ------------------------------------------------------------------ link
    if part("link") and sid:
        print("\nLINK — the link page at the author's 16x")
        ctx, pg = link_page(False)
        # a look at the drawing before Play, five of the helper's pictures long: its head start
        until(pg, "() => window.__WA.pics.filter(p => !p[3]).length >= 5", 20)
        before = pg.evaluate("() => ({ made: window.__WA.made, pics: window.__WA.pics.filter(p => !p[3]).map(p => p[1]) })")
        spaced = [bq - aq for aq, bq in zip(before["pics"], before["pics"][1:])]
        check("one helper thread, started as the page has the drawing, before Play", before["made"] == 1, str(before["made"]))
        rx = pg.evaluate("() => ({ rests: window.__WA.pics.length ? window.__WA.rests.filter(r => r[0] < window.__WA.pics[0][0]).length : window.__WA.rests.length, last: window.__WA.rests.filter(r => !r[1]).length, poster: window.__WA.poster })")
        check("at rest, the drawing as it rests comes first, its picture as it grows (two or more on the way), before any of the replay's",
              rx["rests"] >= 3 and rx["last"] == 1, json.dumps({k: rx[k] for k in ("rests", "last")}))
        went = next((b for a, b in zip(rx["poster"], rx["poster"][1:]) if a[1] and not b[1]), None)
        check("...and the post's picture goes only once the paint is there (the moment it starts to go, the water layer has paint)",
              went is not None and went[2] > 1000, json.dumps(rx["poster"][:6]))
        check("...its pictures ahead before Play, a frame's place apart at the drawing's 16x (its head start at the speed it starts at)",
              len(before["pics"]) >= 5 and min(spaced) >= 1000 / 60 * 16 - 1,
              f"{len(before['pics'])} pictures, {round(max(before['pics'] or [0]))} ms of the replay ahead, spaced {round(min(spaced or [0]), 1)} ms")
        ended = play_to_end(pg)
        x = pg.evaluate("() => window.__WA")
        ok, why = ahead_ok(x)
        check("once the first picture is there, the brush never runs ahead of its paint, and the clock waited for it",
              ok and x["held"] > 0, json.dumps(why))
        end = pg.evaluate(f"() => ({PIC})(water)")
        check("...the replay comes to its end, on the engine's own water, pixel for pixel; one thread all along",
              ended and end == COLD["mine"] and x["made"] == 1, f"ended {ended}, {end} vs {COLD['mine']}, threads {x['made']}")
        ctx.close()

    # ------------------------------------------------------------------ playnow
    if part("playnow") and sid:
        print("\nPLAYNOW — the link page, Play pressed before the drawing at rest is whole")
        ctx, pg = link_page(False)
        until(pg, "() => window.__WA.rests.length > 0", 20)
        ended = play_to_end(pg)
        x = pg.evaluate("() => ({ rests: window.__WA.rests, pics: window.__WA.pics.map(p => p[0]) })")
        whole = next((r[0] for r in x["rests"] if not r[1]), None)
        check("Play pressed before the drawing at rest is whole: the replay's paint comes first, and the replay ends",
              x["pics"] and (whole is None or x["pics"][0] < whole) and ended,
              json.dumps({"first replay picture": x["pics"][0] if x["pics"] else None, "rest whole": whole, "ended": ended}))
        ctx.close()

    # ------------------------------------------------------------------ nowork
    if part("nowork") and sid:
        print("\nNOWORK — the link page with no Worker")
        ctx, pg = link_page(True)
        until(pg, "() => typeof water !== 'undefined' && !!water", 20)
        pg.wait_for_timeout(500)
        kind = pg.evaluate("() => typeof water !== 'undefined' && !!water && !water.helper")
        ended = play_to_end(pg)
        x = pg.evaluate("() => window.__WA")
        end = pg.evaluate(f"() => ({PIC})(water)")
        check("with no Worker the water is on the page's own thread, the clock still waits for it, and the replay ends on the same water",
              kind and x["held"] > 0 and ended and end == COLD["mine"], f"own thread {kind}, held {x['held']}, ended {ended}, {end} vs {COLD['mine']}")
        ctx.close()

    # ------------------------------------------------------------------ feed
    if part("feed") and sid:
        print("\nFEED — the in-post player")
        ctx = b.new_context(viewport={"width": 1280, "height": 900})
        ctx.add_init_script(WATCH())
        pg = ctx.new_page()
        watch(pg, "feed")
        pg.goto(BASE + "/feed")
        until(pg, "(id) => window.SkriblInline && !!SkriblInline.find(id)", 20, sid)
        pg.evaluate("(id) => { window.__WA.asks = []; const p = SkriblInline.find(id); p.el.scrollIntoView(); p.play(); }", sid)
        until(pg, "() => window.__WA.asks.length > 0", 20)
        until(pg, "() => !!window.__WA.ended", 90)
        # the replay's end is its last point's; past it the paper goes on drying, a picture a frame
        dried = until(pg, "(id) => { const w = SkriblInline.find(id).water(); return !!w && w.ended(); }", 60, sid)
        x = pg.evaluate("() => window.__WA")
        ok, why = ahead_ok(x)
        end = pg.evaluate(f"(id) => {{ const p = SkriblInline.find(id), w = p && p.water(); return w ? ({PIC})(w) : null; }}", sid)
        check("one helper for the post that plays, the brush never ahead of its paint once the first picture is there, to its end on the same water",
              x["made"] == 1 and ok and x["held"] > 0 and dried and end == COLD["mine"],
              json.dumps(dict(why, threads=x["made"], dried=dried, end=end, mine=COLD["mine"])))
        played = pg.evaluate("""(id) => { const p = SkriblInline.find(id); if (!p) return false; p.el.scrollIntoView(); p.play(); return true; }""", other)
        until(pg, "() => window.__WA.gone > 0", 10)
        gone = pg.evaluate("() => window.__WA.gone")
        check("...and its thread let go when another post plays (the first put back at rest)", played and gone == 1,
              f"the other played {played}, let go {gone}")
        ctx.close()

    # ------------------------------------------------------------------ pad
    if part("pad") and sid:
        print("\nPAD — the Pad's own Play")
        ctx = b.new_context(viewport={"width": 1280, "height": 860})
        ctx.add_init_script(WATCH())
        pg = ctx.new_page()
        watch(pg, "pad")
        pg.goto(BASE + "/skribl-pad")
        until(pg, "() => typeof playBtn !== 'undefined' && !!playBtn", 20)
        pg.evaluate("""([pts, groups]) => { strokes.length = 0; pts.forEach(q => strokes.push(q)); strokeGroups.length = 0;
          groups.forEach(n => strokeGroups.push(n)); bgGrain = 'cold'; replayChoice = 16; window.__WA.asks = []; playBtn.click(); }""",
                    [COLD["strokes"], COLD["groups"]])
        until(pg, "() => window.__WA.asks.length > 0", 20)
        until(pg, "() => !playing", 90)
        x = pg.evaluate("() => window.__WA")
        ok, why = ahead_ok(x)
        check("the Pad's Play: one helper, the brush never ahead of its paint once the first picture is there; its thread let go when Play stops",
              x["made"] == 1 and ok and x["held"] > 0 and x["gone"] == 1, json.dumps(dict(why, threads=x["made"], let_go=x["gone"])))
        ctx.close()

    # ------------------------------------------------------------------ flip
    if part("flip"):
        print("\nFLIP — a painted Flip's pages worked out ahead")
        AHEAD = f"""async ([n, mode]) => {{
          const X = {{ made: 0, gone: 0, got: 0, lastAt: 0, failed: 0 }}, OW = window.Worker;
          if (mode === 'noworker') window.Worker = undefined;
          else if (mode === 'failing') window.Worker = function () {{
            const w = new OW(URL.createObjectURL(new Blob(['throw new Error("{EXPECTED}")'], {{ type: 'text/javascript' }})));
            w.addEventListener('error', () => {{ X.failed++; }}); return w; }};
          else window.Worker = function (u) {{ X.made++; const w = new OW(u);
            w.addEventListener('message', (e) => {{ if ((e.data || {{}}).t === 'page') {{ X.got++; X.lastAt = performance.now(); }} }});
            const t = w.terminate.bind(w); w.terminate = () => {{ X.gone++; t(); }}; return w; }};
          const W = SkriblWatercolor, pages = ({FLIPPAGES})(n), o = {{ w: 816, h: 612, paper: 'cold', ground: '#f6f2ea' }};
          let calls = 0, doneAt = 0;
          const h = W.ahead(pages, [2], () => o, () => {{ calls++; doneAt = performance.now(); }});
          if (mode === 'stop') {{ await new Promise(r => setTimeout(r, 300)); if (h) h.stop(); await new Promise(r => setTimeout(r, 2500)); }}
          else if (h) {{ const t1 = performance.now(); while (!calls && performance.now() - t1 < 60000) await new Promise(r => setTimeout(r, 20));
            await new Promise(r => setTimeout(r, 150)); }}
          return Object.assign(X, {{ h: !!h, calls, after: X.lastAt && doneAt ? Math.round(doneAt - X.lastAt) : null,
                                    same: mode === 'stop' ? null : ({SAMEPAGES})(pages, o) }});
        }}"""

        def alike(r):
            return bool(r.get("same")) and all(x[0] and x[1] == 0 and x[2] > 300 for x in r["same"])

        pg = engine_page(ctx0)
        r = pg.evaluate(AHEAD, [6, "helper"])
        check("six painted pages: made on a helper thread past their first few ms, each laid here the same as made here",
              r["h"] and r["made"] == 1 and r["got"] >= 5 and alike(r), json.dumps({k: r[k] for k in ("made", "got", "same")}))
        check("...Play's wait called once, at once after the last page (nothing made again here), and the thread let go",
              r["calls"] == 1 and r["after"] is not None and r["after"] < 250 and r["gone"] == 1,
              json.dumps({k: r[k] for k in ("calls", "after", "gone")}))
        pg.close()
        pg = engine_page(ctx0)
        r = pg.evaluate(AHEAD, [6, "stop"])
        check("stopped part way (Play pressed again, a page left): the thread let go, and the wait never called",
              r["h"] and r["made"] == 1 and r["gone"] == 1 and r["calls"] == 0, json.dumps({k: r[k] for k in ("made", "got", "gone", "calls")}))
        pg.close()
        for mode, says in (("noworker", "with no Worker"), ("failing", "a thread that fails")):
            pg = engine_page(ctx0)
            r = pg.evaluate(AHEAD, [4, mode])
            check(f"{says}: the frame loop here makes the pages, the same pictures, and the wait called once",
                  r["h"] and r["calls"] == 1 and alike(r) and (mode != "failing" or r["failed"] == 1),
                  json.dumps({k: r[k] for k in ("calls", "failed", "same")}))
            pg.close()
        ep = engine_page(ctx0)
        fpages = ep.evaluate(f"(n) => ({FLIPPAGES})(n)", 6)
        ep.close()
        tok = next((c["value"] for c in ctx0.cookies(BASE) if c["name"] == "skribl_csrf"), "")
        fpay = {"version": 2, "schemaVersion": 2, "playbackMode": "flip", "fps": 4, "canvasSize": {"cssWidth": 816, "cssHeight": 612, "dpr": 1},
                "frames": [dict(f, background={"color": "#f6f2ea", "grain": "cold"}) for f in fpages],
                "title": "Wet pages", "caption": "", "visibility": "public"}
        rr = ctx0.request.post(BASE + "/api/skribls", data=json.dumps(fpay), headers={"Content-Type": "application/json", "X-Skribl-CSRF": tok})
        fid = (rr.json() or {}).get("id") if rr.ok else None
        ctx = b.new_context(viewport={"width": 1280, "height": 860})
        ctx.add_init_script(WATCH())
        pg = ctx.new_page()
        watch(pg, "flip link")
        pg.goto(BASE + f"/s/{fid}")
        until(pg, "() => !!document.getElementById('playerPlayBtn') && !!window.SkriblWatercolor", 20)
        m0 = pg.evaluate("() => SkriblWatercolor.made()")
        pg.click("#playerPlayBtn")
        went = until(pg, "() => document.getElementById('playerPlayBtn').getAttribute('aria-label') === 'Pause'", 10)
        ended = went and until(pg, """() => document.getElementById('playerPlayBtn').getAttribute('aria-label') === 'Play'
                                         && window.__skriblPlayerPage() === 5""", 90)
        x = pg.evaluate("() => ({ made: window.__WA.made, gone: window.__WA.gone, pages: window.__WA.pages || 0, m: SkriblWatercolor.made() })")
        check("a posted painted Flip's link page: its pages made on one helper, let go, and with Play pressed at once the Flip"
              " plays to its last page, no picture made at once",
              fid and x["made"] == 1 and x["pages"] >= 5 and x["gone"] == 1 and ended and x["m"] == m0,
              json.dumps(dict(x, id=fid, ended=ended, made_at_once=x["m"] - m0)))
        ctx.close()

    ctx0.close()
    check("no page errors and no console errors, in every page the suite opened", not ERRS, f"{len(ERRS)}: {ERRS[:4]}")
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed" + (f"  FAILURES: {', '.join(r[1] for r in bad)}" if bad else ""))
sys.exit(1 if bad else 0)
