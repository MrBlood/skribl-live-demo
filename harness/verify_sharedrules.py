"""The rules both surfaces read out of lib/ — holds, layering cost, stroke alpha.

verify_parity.py already guards the CONTROLS Pad and Flip share, and says why:
"they drift and nobody notices", because every other suite drives one surface.
This is the same problem one layer down. Not the controls — the RULES:

    what a `hold` means            flip.js frameHold + runPlayTimer
                                   app.js  flipHolds + flipIndexAt
    how much layering a frame may  flip.js LAYER_BUDGET
    afford                         app.js  had no ceiling at all
    what alpha a stroke carries    flip.js alphaOf
                                   app.js  parseStrokeAlpha

All three had two implementations. All three had diverged:

  * the hold: app.js's cumulative table was right, flip.js's timer took its
    delay from the page AFTER the one on screen and never wrapped its index, so
    a hold stretched the wrong page and stopped working after the first loop.
  * the ceiling: Flip's editor caps what one frame spends compositing
    see-through strokes; the player never did, so a document could play
    smoothly while authoring and stall for the viewer.
  * the alpha: flip.js's regex was unanchored and matched rgb() as well as
    rgba(), so the greedy body let the BLUE channel land in the alpha group —
    alphaOf('rgb(255,176,32)') returned 32.

The shape is always the same and it is worth naming: the EDITOR and the PLAYER
disagreeing is uniquely expensive, because nothing an author can see reveals it.
The preview is not the product.

The two mechanisms stay different where they should — the player maps a clock to
an index, the editor reschedules a timer — so what is asserted is not shared
code but that they cannot disagree about the ANSWER.

The first block is the one that actually breaks in practice: skribl_player.html
loads a handful of libs, not the editor's thirty-odd, so a new dependency is
easy to add everywhere except the surface that needs it most. That happened
twice while writing this.
"""
import json
import os
import re
import sys
import urllib.request
from assertions import make_check
import browsing

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")

try:
    from playwright.sync_api import sync_playwright
except Exception as exc:                                   # pragma: no cover
    print(f"SUITE-SKIPPED: playwright unavailable ({exc})")
    print("No assertions were executed. This is NOT evidence the surfaces agree.")
    raise SystemExit(77)

results = []
check = make_check(results)


def post_flip():
    """A small flip Skribl, so /s/<id> renders the real player."""
    pts = [{"x": 100 + i * 20, "y": 100, "color": "#ffffff", "size": 8,
            "t": i * 3, "erase": False, "start": i == 0} for i in range(6)]
    def frame(dy, hold):
        return {"strokes": [dict(p, y=p["y"] + dy) for p in pts],
                "strokeGroups": [len(pts)], "hold": hold}
    payload = {"title": "sharedrules", "skribl": {
        "version": 2, "schemaVersion": 2, "playbackMode": "flip", "fps": 12,
        "frames": [frame(0, 1), frame(60, 2), frame(120, 1)],
        "canvasSize": {"cssWidth": 816, "cssHeight": 612, "dpr": 1}}}
    req = urllib.request.Request(BASE + "/api/skribls",
                                 data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


with sync_playwright() as p:
    browser = p.chromium.launch()

    print("EVERY SURFACE LOADS THE MODULES — the player's lib list is the short "
          "one, and it is the one that must not miss")
    surfaces = [("flip editor", "/flip"), ("pad editor", "/skribl-pad")]
    posted = None
    try:
        posted = post_flip()
        surfaces.append(("player", posted["url"]))
    except Exception as exc:
        print(f"  (could not post: {type(exc).__name__}: {exc})")
    check("a flip Skribl was posted, so the PLAYER is exercised too",
          posted is not None,
          "without it this suite only proves the editors agree with each other")

    for label, path in surfaces:
        pg = browser.new_page(viewport={"width": 1000, "height": 860})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(BASE + path, wait_until="load")
        pg.wait_for_timeout(1400)
        got = pg.evaluate("""() => ({
            hold: !!(window.SkriblHold && window.SkriblHold.holdOf),
            layers: !!(window.SkriblStrokeLayers && window.SkriblStrokeLayers.overBudget) })""")
        check(f"{label} loads lib/holdtiming.js", got["hold"],
              f"window.SkriblHold is undefined at {path} — this surface is "
              f"running its own copy of the hold rule")
        check(f"{label} loads lib/strokelayers.js with the budget", got["layers"],
              f"no overBudget() at {path} — this surface has no ceiling on "
              f"what one frame may spend compositing")
        check(f"{label} has no JS errors", not errs, "; ".join(errs[:2]))
        pg.close()

    pg = browser.new_page(viewport={"width": 1000, "height": 860})
    perrs = []
    pg.on("pageerror", lambda e: perrs.append(str(e)))
    browsing.goto(pg, BASE, "/flip")

    # ---- holds: the editor's timer vs the player's clock ------------------
    print("\nA HOLD MEANS THE SAME THING ON BOTH — swept over tables and rates")
    swept = pg.evaluate("""() => {
      const H = window.SkriblHold;
      if (!H) return null;
      // A page carrying `draw` is EXEMPT FROM fps and lasts its own stroke
      // span, so the sweep covers both kinds. `d` marks a drawing page; its
      // strokes are shaped to a known span so the expected window is knowable.
      const mkDraw = ms => ({ draw: true, strokes: [{t:0},{t:ms}] });
      const CASES = [[[1,1,1],12],[[1,2,1,3,1],12],[[4,1,4],8],[[2],12],
                     [[1,3],30],[[1,1,4,1],24],[[3,3,3],12],[[1,2,3,4,1],15],
                     [[1,'d1200',1],12],[['d600'],24],[[2,'d900',3,'d400'],6],
                     [['d2000','d320'],30]];
      const rows = [];
      for (const [hs, fps] of CASES) {
        const frames = hs.map(h => typeof h === 'string'
          ? mkDraw(parseInt(h.slice(1), 10)) : ({ hold: h }));
        const ms = H.msTable(frames, fps);
        // The clock every player reads: a plan with no loop (lib/holdtiming.js).
        const P = H.plan(frames, fps), at = t => H.displayAt(P, frames, t, null).index;
        let acc = 0, worst = 0, order = true;
        for (let i = 0; i < ms.length; i++) {
          const start = acc, end = acc + ms[i];
          // pageMs IS the window the clock keeps that page for — the editor's
          // timer and the player's clock reading the same number is the whole
          // point of this module.
          const diff = Math.abs(H.pageMs(frames[i], fps) - (end - start));
          if (diff > worst) worst = diff;
          if (at(start + 0.001) !== i) order = false;
          if (at((start + end) / 2) !== i) order = false;
          if (at(end - 0.001) !== i) order = false;
          acc += ms[i];
        }
        rows.push({ hs, fps, worst, order, dur: P.cycle,
                    sum: ms.reduce((a, b) => a + b, 0) });
      }
      return rows; }""")
    check("the swept comparison ran", swept is not None, "window.SkriblHold missing")
    if swept:
        _d = [f"{r['hs']}@{r['fps']}fps off by {r['worst']:.3f}ms"
              for r in swept if r["worst"] > 1e-9]
        check("the editor's slot length equals the player's clock window, exactly",
              not _d, "; ".join(_d[:4]))
        _o = [f"{r['hs']}@{r['fps']}fps" for r in swept if not r["order"]]
        check("and the clock stays on that page for the whole window",
              not _o, "page changes inside its own slot at: " + ", ".join(_o[:4]))
        _u = [f"{r['hs']}@{r['fps']}" for r in swept
              if abs(r["dur"] - r["sum"]) > 1e-9]
        check("a cycle lasts exactly its hold units at the frame rate", not _u, ", ".join(_u[:4]))
        check("the sweep covered several rates, not just 12fps",
              len(set(r["fps"] for r in swept)) >= 4,
              f"only {len(set(r['fps'] for r in swept))} rates")

    print("\nTHE CLAMP — one definition, read defensively")
    clamp = pg.evaluate("""() => {
      const H = window.SkriblHold;
      const M = H.MAX_HOLD;
      const probe = [undefined, null, {}, {hold:null}, {hold:0}, {hold:-3},
                     {hold:1}, {hold:2}, {hold:M}, {hold:M+1}, {hold:99},
                     {hold:'2'}, {hold:'x'}, {hold:2.4}, {hold:2.6}];
      return { max: H.MAX_HOLD, read: probe.map(f => H.holdOf(f)),
               viaFlip: probe.map(f => frameHold(f)) }; }""")
    check("a missing, zero, negative or junk hold reads as 1",
          clamp["read"][:6] == [1, 1, 1, 1, 1, 1], str(clamp["read"][:6]))
    check("a real hold is kept and an absurd one is clamped",
          clamp["read"][6:11] == [1, 2, clamp["max"], clamp["max"], clamp["max"]],
          f"{clamp['read'][6:11]} with MAX_HOLD={clamp['max']}")
    check("a numeric string reads, a non-numeric one does not",
          clamp["read"][11] == 2 and clamp["read"][12] == 1, str(clamp["read"][11:13]))
    check("fractional holds round rather than truncate",
          clamp["read"][13] == 2 and clamp["read"][14] == 3, str(clamp["read"][13:15]))
    check("flip.js's frameHold() gives the module's answer for every input",
          clamp["viaFlip"] == clamp["read"],
          f"{clamp['viaFlip']} vs {clamp['read']} — the editor keeps a second rule")

    # ---- and the SERVER reads the same ceiling ----------------------------
    # The suite's own thesis, one layer further out: the editor and the player
    # disagreeing is expensive because nothing an author can see reveals it.
    # Neither does the editor and the SERVER disagreeing. The server took a hold
    # of 8 while every client clamped at 4, so a payload could post cleanly and
    # then play at half the duration it was written with, silently and forever.
    # Two independent literals in two languages with nothing tying them: the
    # same shape as the three divergences in this file's opening note.
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from skribl import validation as _V
    def _accepts(h):
        return _V._validate_payload_complexity({
            "schemaVersion": 2, "version": 2, "playbackMode": "flip", "fps": 24,
            "canvasSize": {"cssWidth": 944, "cssHeight": 531, "dpr": 1},
            "frames": [{"strokes": [{"x": 10, "y": 10, "color": "#ffffff",
                                     "size": 5, "t": 0, "erase": False,
                                     "start": True}],
                        "strokeGroups": [1], "hold": h}]}) is None
    # ----------------------------------------------------------------
    # THE SAME SHAPE AGAIN, FOR THE DOCUMENT'S POINT BUDGET. MAX_TOTAL_POINTS
    # is a whole-Skribl limit the server owns, and until v301 no client tracked
    # it at all: the smear planner budgets a PAGE against the per-frame caps
    # and nothing summed the document. So a long flipbook of Motion Smears --
    # a generated page costs about 27x a hand-drawn one -- sailed along and was
    # refused at POST, after the work.
    #
    # lib/pointbudget.js now owns the client's copy, and this pins the two
    # together exactly as the hold ceiling above is pinned. Two independent
    # literals in two languages with nothing tying them is the failure this
    # whole file is about.
    _pb = pg.evaluate("""() => {
      const B = window.SkriblPointBudget;
      if(!B) return null;
      const f = (n) => ({ strokes: new Array(n).fill(0).map(() => ({x:1,y:1})),
                          strokeGroups: [n], hold: 1 });
      return { max: B.MAX_TOTAL_POINTS,
               total: B.totalPoints([f(10), f(25)]),
               // Malformed pages contribute nothing rather than throwing: this
               // runs on the post path and must not be able to break posting.
               safe: B.totalPoints([null, {}, f(5)]),
               fitsExactly: B.wouldFit([f(B.MAX_TOTAL_POINTS - 1)], 1),
               oneOver: B.wouldFit([f(B.MAX_TOTAL_POINTS)], 1),
               overBudget: B.overBudget([f(B.MAX_TOTAL_POINTS + 1)]),
               // THE OTHER CEILING, and the one that arrives first. A Motion
               // Smear costs TWO pages -- the pose and the page it generates --
               // so 200 pages lands at about 99 smears, which on every drawing
               // weight measured is well before the points run out.
               maxFrames: B.MAX_FRAMES,
               pagesFitExactly: B.pagesWouldFit(new Array(B.MAX_FRAMES - 1), 1),
               pagesOneOver: B.pagesWouldFit(new Array(B.MAX_FRAMES), 1),
               overPages: B.overPages(new Array(B.MAX_FRAMES + 1)),
               notOverAtCap: B.overPages(new Array(B.MAX_FRAMES)) };
    }""")
    check("the Flip editor loads lib/pointbudget.js", _pb is not None,
          "no window.SkriblPointBudget — the budget check cannot run")
    if _pb:
        check("the server's document point cap is the one the client counts against",
              _pb["max"] == _V.MAX_TOTAL_POINTS,
              f"server refuses over {_V.MAX_TOTAL_POINTS}, client counts to "
              f"{_pb['max']} — a limit guessed at in one language is not a limit")
        check("...and it totals every page, skipping what it cannot read",
              _pb["total"] == 35 and _pb["safe"] == 5,
              f"{_pb} — a budget check that can itself throw is worse than none")
        check("...and the boundary is inclusive, not off by one",
              _pb["fitsExactly"] is True and _pb["oneOver"] is False
              and _pb["overBudget"] is True,
              f"{_pb} — exactly the cap must post; one past it must not")
        # THE PAGE CEILING, PINNED THE SAME WAY AND FOR A SHARPER REASON. It had
        # no client-side check at all until v302, and it is the ceiling a long
        # flipbook meets FIRST: measured on a ring pair, 201 pages at 84,160
        # points -- 42% of the point budget -- with nothing said, and it went on
        # to 261. Two caps in one module, so this pin has to name both or the
        # newer one drifts exactly as the older one could have.
        check("the server's page cap is the one the client counts against",
              _pb["maxFrames"] == _V.MAX_FRAMES,
              f"server refuses over {_V.MAX_FRAMES} frames, client counts to "
              f"{_pb['maxFrames']} — the cap that binds first is the worst one "
              f"to guess at")
        check("...and its boundary is inclusive too",
              _pb["pagesFitExactly"] is True and _pb["pagesOneOver"] is False
              and _pb["overPages"] is True and _pb["notOverAtCap"] is False,
              f"{_pb} — a document of exactly {_V.MAX_FRAMES} pages must post, "
              f"and the {_V.MAX_FRAMES + 1}st must not be offered")

    # THE PAD'S CEILING, A THIRD PAIR IN THE SAME MODULE (the Pad plan, step 4).
    # A Pad drawing's one frame may spend the whole budget, and its strokes
    # scale with it; the Pad asks padFits() before Post, so a copy that drifted
    # low would refuse drawings the server takes, and one that drifted high
    # would upload what it refuses. Asked on the Pad, which must load it.
    _pp = browser.new_page(viewport={"width": 1000, "height": 860})
    browsing.goto(_pp, BASE, "/skribl-pad")
    _pad = _pp.evaluate("""() => { const B = window.SkriblPointBudget;
      if (!B || !B.padFits) return null;
      return { points: B.MAX_PAD_POINTS, strokes: B.MAX_PAD_STROKES,
               atBoth: B.padFits(B.MAX_PAD_POINTS, B.MAX_PAD_STROKES),
               pointOver: B.padFits(B.MAX_PAD_POINTS + 1, 1),
               strokeOver: B.padFits(B.MAX_PAD_STROKES + 1, B.MAX_PAD_STROKES + 1) }; }""")
    _pp.close()
    check("the Pad loads lib/pointbudget.js and can ask it", _pad is not None,
          "no SkriblPointBudget.padFits on the Pad — a long drawing uploads every byte to be told no")
    if _pad:
        check("the server's Pad ceiling is the one the Pad counts against, points and strokes",
              _pad["points"] == _V.MAX_POINTS_PER_PAD and _pad["strokes"] == _V.MAX_GROUPS_PER_PAD,
              f"server {_V.MAX_POINTS_PER_PAD} points / {_V.MAX_GROUPS_PER_PAD} strokes, "
              f"client {_pad['points']} / {_pad['strokes']}")
        check("...and both boundaries are inclusive",
              _pad["atBoth"] is True and _pad["pointOver"] is False and _pad["strokeOver"] is False,
              f"{_pad} — exactly the cap must post; one past either must not")

    _cmax = clamp["max"]
    check("the server's hold ceiling is the one the clients actually obey",
          _V.MAX_HOLD == _cmax,
          f"server accepts up to {_V.MAX_HOLD}, clients clamp at {_cmax}")
    # Stated as behaviour and not as a number, so it still means something if
    # both ceilings move together later.
    _mute = [h for h in range(1, _V.MAX_HOLD + 1) if _accepts(h) and h > _cmax]
    check("no hold the server accepts is one a client would silently shorten",
          not _mute,
          f"holds {_mute} post cleanly and play as x{_cmax}")
    check("the ceiling itself posts, and one past it does not",
          _accepts(_cmax) and not _accepts(_V.MAX_HOLD + 1),
          f"accepts x{_cmax}: {_accepts(_cmax)}, "
          f"accepts x{_V.MAX_HOLD + 1}: {_accepts(_V.MAX_HOLD + 1)}")

    # THE LOOP'S BOUNDS (v-loop), stated as behaviour the same way: every
    # surface asks lib/holdtiming.js's loopOf() whether a document's `loop` is
    # one to honour, and validation.py decides whether it posts. A loop the
    # server accepts and loopOf() refuses would post and then play straight
    # through; one loopOf() takes and the server refuses is a post that fails
    # with the editor showing it working. So they must agree on every edge.
    _lt, _l0, _l1 = _V.MAX_LOOP_TIMES, _V.LOOP_MS_MIN, _V.LOOP_MS_MAX
    _probes = [{"from": 1, "to": 8, "times": t} for t in (1, 2, 2.5, _lt, _lt + 1)]
    _probes += [{"from": 1, "to": 8, "ms": m} for m in (_l0 - 1, _l0, _l1, _l1 + 1)]
    _probes += [{"from": 1, "to": 8, "forever": True}, {"from": 1, "to": 8, "forever": 1},
                {"from": 0, "to": 9, "times": 2}, {"from": 0, "to": 10, "times": 2},
                {"from": -1, "to": 3, "times": 2}, {"from": 5, "to": 5, "times": 2},
                {"from": 6, "to": 5, "times": 2}, {"from": 1, "to": 8},
                {"from": 1, "to": 8, "times": 2, "ms": 900},
                {"from": 1, "to": 8, "times": 2, "extra": 1}]
    _lib = pg.evaluate("(ps) => ps.map(l => !!window.SkriblHold.loopOf(l, 10))", _probes)
    _srv = [_V._validate_loop(l, 10) is None for l in _probes]
    _split = [(l, a, b) for l, a, b in zip(_probes, _lib, _srv) if a != b]
    check("every loop the server accepts is one the players honour, and no other",
          not _split and any(_srv) and not all(_srv),
          f"(loop, players honour, server accepts): {_split}")

    # THE PAGE UNDERNEATH, on the same terms: an `under` the server posts and
    # underOf() refuses would post and then show no card; the reverse is a
    # post that fails with the editor showing the card behind the page.
    _up = [{"page": p, "from": a, "to": b} for p, a, b in
           ((0, 1, 8), (9, 1, 8), (0, 1, 9), (0, 1, 10), (1, 1, 8), (8, 1, 8), (4, 1, 8),
            (0, 0, 0), (1, 0, 0), (10, 1, 8), (-1, 1, 8), (0, -1, 3), (0, 5, 4), (0, 1.5, 3))]
    _up += [{"page": 0, "from": 1}, {"page": True, "from": 1, "to": 3},
            {"page": "0", "from": 1, "to": 3}, {"page": 0, "from": 1, "to": 3, "x": 1}]
    _ulib = pg.evaluate("(ps) => ps.map(u => !!window.SkriblHold.underOf(u, 10))", _up)
    _usrv = [_V._validate_under(u, 10) is None for u in _up]
    _usplit = [(u, a, b) for u, a, b in zip(_up, _ulib, _usrv) if a != b]
    check("every page-underneath the server accepts is one the players show, and no other",
          not _usplit and any(_usrv) and not all(_usrv),
          f"(under, players show, server accepts): {_usplit}")

    # FLIP'S BEAT ROUND (Match the beat), on the same terms: a `beat` the
    # server posts and flip.js's beatOf() refuses would reopen with a number
    # for the speed; the reverse is a post that fails with the editor showing
    # Beat. Asked on Flip, the one surface that reads it.
    _fp = browser.new_page(viewport={"width": 1000, "height": 860})
    browsing.goto(_fp, BASE, "/flip")
    _bp = [{"bars": v} for v in (0.25, 0.5, 1, 2, 1.0, 0, 0.75, 3, 4, -1, True, "1", None)]
    _bp += [{}, {"bars": 1, "x": 1}, [1], "1", 1]
    _blib = _fp.evaluate("(ps) => ps.map(b => typeof beatOf === 'function' ? beatOf(b) !== null : null)", _bp)
    _fp.close()
    _bsrv = [_V._validate_beat(v) is None for v in _bp]
    _bsplit = [(v, a, b) for v, a, b in zip(_bp, _blib, _bsrv) if a != b]
    check("every Beat round the server accepts is one Flip reads back, and no other",
          None not in _blib and not _bsplit and any(_bsrv) and not all(_bsrv),
          f"(beat, Flip reads it, server accepts): {_bsplit or _blib}")

    # ---- HOW A POINT IS WRITTEN -------------------------------------------
    print("\nHOW A POINT IS WRITTEN — the same spelling on both surfaces")
    pw = pg.evaluate("""() => {
      const W = window.SkriblPointWrite;
      const src = [{ x: 127.04332313965341, y: 99.5023777173913, color: '#26b0ff',
                     size: 7.343333333333333, t: 124272.30000001192,
                     erase: false, start: true },
                   { x: 3.14159265358979, y: 2.71828182845904, color: '#ffffff',
                     size: 2.0000000001, t: 8.999999, erase: true, start: false }];
      const one = { strokes: src, strokeGroups: [2] };
      const out = W.frames([one])[0];
      const raw = JSON.stringify(one), tidy = JSON.stringify(out);
      return { raw: raw.length, tidy: tidy.length,
               kept: out.strokes[0], eraser: out.strokes[1],
               dx: Math.abs(out.strokes[0].x - src[0].x),
               dy: Math.abs(out.strokes[0].y - src[0].y),
               mutated: src[0].erase === false && src[0].x === 127.04332313965341,
               norecipe: JSON.stringify(W.frames([{gen:{k:'smear'}}])[0]) }; }""")
    check("writing a point costs fewer bytes than printing a double",
          pw["tidy"] < pw["raw"], f'{pw["tidy"]} vs {pw["raw"]} bytes')
    # The saving is worth nothing if it moves the drawing. 0.01px is a thirtieth
    # of a device pixel at the largest canvas and dpr this app allows.
    check("...and no point moves as much as a hundredth of a pixel",
          pw["dx"] <= 0.005 and pw["dy"] <= 0.005, f'dx {pw["dx"]}, dy {pw["dy"]}')
    check("a false erase is left out, a true one is kept; and a false start is left out, a true one kept",
          not ("erase" in pw["kept"]) and pw["eraser"]["erase"] is True
          and not ("start" in pw["eraser"]) and pw["kept"]["start"] is True,
          f'{pw["kept"]} / {pw["eraser"]}')
    check("every other field survives untouched",
          pw["kept"]["color"] == "#26b0ff" and pw["kept"]["start"] is True,
          str(pw["kept"]))
    # A serializer that edits the live drawing would round the artwork itself,
    # and every later liquify pass would round its own output again.
    check("the live drawing is not edited by being written",
          pw["mutated"], "serializing mutated the frame it was handed")
    check("a page with no strokes passes through rather than gaining an empty one",
          '"gen"' in pw["norecipe"] and '"strokes"' not in pw["norecipe"],
          pw["norecipe"])
    # THE OMISSION IS ONLY SAFE WHILE EVERY READER TESTS TRUTHINESS. Asserted
    # against the readers themselves, not against a memory of having checked.
    # EVERY SCRIPT, not a list of the readers someone remembered: the Pad's
    # autosave leaves `erase: false` out too since v322, so its restore path is
    # a reader now, and the next one will not announce itself either.
    _root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    _static = os.path.join(_root, "skribl", "static")
    _bad, _seen = [], 0
    for _dir, _subs, _files in os.walk(_static):
        for _f in _files:
            if not _f.endswith(".js") or _f.endswith(".min.js"):
                continue
            _n = os.path.relpath(os.path.join(_dir, _f), _static)
            with open(os.path.join(_dir, _f)) as _fh: _src = _fh.read()
            _seen += 1
            for _pat in ("erase === false", "erase !== false", "erase === undefined",
                         "'erase' in ", '"erase" in ',
                         # ...nor a start (Dec 24: a false one is left out as a false erase is)
                         "start === false", "start !== false", "start === undefined",
                         "'start' in ", '"start" in '):
                if _pat in _src: _bad.append(f"{_n}: {_pat}")
    # ...AND NO SCRIPT WRITES A START THAT IS FALSE (Dec 25): a shape and a line of Text's words did, every point but
    # the first (`start: i === 0`), and one of either left a long drawing unpacked. The literal that writes it.
    _writes = []
    for _dir, _subs, _files in os.walk(_static):
        for _f in _files:
            if not _f.endswith(".js") or _f.endswith(".min.js"):
                continue
            with open(os.path.join(_dir, _f)) as _fh: _src = _fh.read()
            for _m in re.finditer(r"\bstart\s*[:=]\s*(?:false\b|!1\b|[A-Za-z_$][\w$]*\s*===?\s*0\b)", _src):
                _writes.append(f"{os.path.relpath(os.path.join(_dir, _f), _static)}: {_m.group(0)}")
    check("no script writes a point's start as false (`start: i === 0`, `start: false`): a start is written where there is one",
          not _writes, "; ".join(_writes[:4]))
    check("no reader distinguishes erase:false from erase absent, nor start:false from start absent, in any of the scripts",
          not _bad and _seen > 20, f"{_seen} scripts; " + "; ".join(_bad[:3]))

    # BOTH AUTOSAVES WRITE A POINT BY THE SAME RULE (v322 plan, step 1). Flip's
    # always went through it; the Pad's printed every double (115 bytes a point
    # against 64), so the same drawing filled the origin's shared storage nearly
    # twice as fast there. Read
    # off the real autosave of a real drag, after checking the drawing in memory
    # does carry digits the rule would cut: otherwise there is nothing to catch.
    _CONFORM = """(pts) => { const dp = (n) => { const s = String(n), i = s.indexOf('.');
          return i < 0 ? 0 : s.length - i - 1; };
        const bad = pts.filter(p => dp(p.x) > 2 || dp(p.y) > 2 || dp(p.size) > 2
                                    || !Number.isInteger(p.t) || p.erase === false || p.start === false);
        return { n: pts.length, bad: bad.length, first: bad[0] || null }; }"""
    for _route, _cv, _key, _flush, _live in (
            ("/skribl-pad", "#canvas", "skribl_autosave_v1", "flushPadDraft",
             "() => strokes"),
            ("/flip", "#pad", "skribl_flip_autosave_v1", "flushFlipDraft",
             "() => frames.flatMap(f => f.strokes || [])")):
        _ap = browser.new_page(viewport={"width": 1000, "height": 860})
        browsing.goto(_ap, BASE, _route)
        _ap.evaluate("() => { try { localStorage.clear(); } catch (e) {} }")
        browsing.goto(_ap, BASE, _route)
        _bx = _ap.locator(_cv).bounding_box()
        _ap.mouse.move(_bx["x"] + _bx["width"] * 0.3 + 0.37, _bx["y"] + _bx["height"] * 0.4 + 0.61)
        _ap.mouse.down()
        for _i in range(1, 16):
            _ap.mouse.move(_bx["x"] + _bx["width"] * (0.3 + 0.02 * _i) + 0.37,
                           _bx["y"] + _bx["height"] * (0.4 + 0.013 * _i) + 0.61)
        _ap.mouse.up()
        _ap.wait_for_timeout(200)
        _ap.evaluate(f"() => {_flush}()")
        _mem = _ap.evaluate(_CONFORM, _ap.evaluate(_live))
        _raw = _ap.evaluate(f"() => localStorage.getItem('{_key}')")
        _doc = json.loads(_raw) if _raw else {}
        _pts = (_doc.get("strokes") or []) if _route == "/skribl-pad" else \
               [q for f in (_doc.get("frames") or []) for q in (f.get("strokes") or [])]
        _got = _ap.evaluate(_CONFORM, _pts)
        check(f"{_route}: its autosave writes every point by the rule (0.01px, whole ms, no erase:false)",
              _mem["bad"] > 0 and _got["n"] == _mem["n"] and _got["bad"] == 0,
              f"in memory {_mem['n']} points, {_mem['bad']} with digits to cut; "
              f"saved {_got['n']}, {_got['bad']} off the rule, e.g. {_got['first']}")
        _ap.close()

    # AND A LONG DRAWING, PACKED (lib/pointpack.js, v322 plan step 1). The
    # packer is only worth its place while it is exact: what comes back must
    # equal what the rule writes, key for key, and anything it cannot describe
    # must come back as a refusal, never as an approximation.
    _kp = browser.new_page(viewport={"width": 1000, "height": 860})
    browsing.goto(_kp, BASE, "/skribl-pad")
    pk = _kp.evaluate("""() => {
      const W = window.SkriblPointWrite, P = window.SkriblPointPack; let s = 11;
      const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
      let trips = 0, off = 0, first = null, painted = 0, versions = {};
      // A line of paint: its brush, or a moment of the paper's (lib/watercolor.js).
      const paint = () => rnd() < 0.2 ? { do: ['wet', 'dry', 'done'][Math.floor(rnd() * 3)] } : rnd() < 0.1 ? { do: 'tilt', a: Math.floor(rnd() * 60) }
        : { p: rnd() < 0.2 ? [] : rnd() < 0.5 ? [['ultra', 1]] : [['rose', Math.round(rnd() * 98 + 1) / 100], ['sap', 0.4]], w: 1 + rnd() * 11, b: Math.floor(rnd() * 100), g: 10 + Math.floor(rnd() * 90), e: rnd() * 100 };
      const same = (a, b) => a === b || (a && b && typeof a === 'object' && JSON.stringify(a) === JSON.stringify(b));
      for (let trial = 0; trial < 300; trial++) {
        const pts = [], groups = [], ng = 1 + Math.floor(rnd() * 40), wet = trial % 3 === 0;
        let paints = 0;
        for (let g = 0; g < ng; g++) {
          const len = Math.floor(rnd() * 60), water = wet && rnd() < 0.5, er = !water && rnd() < 0.2;
          const col = ['#7c5cff', '#000', 'rgba(1,2,3,0.5)', '#ffffff'][Math.floor(rnd() * 4)];
          groups.push(len);
          for (let j = 0; j < len; j++) {
            const q = { x: (rnd() - 0.2) * 5000 / 3, y: (rnd() - 0.2) * 5000 / 7, color: col, size: rnd() * 40,
                        t: rnd() < 0.5 ? Math.floor(rnd() * 9e6) : rnd() * 9e6, erase: er };
            if (j === 0 && rnd() < 0.9) q.start = true;
            else if (rnd() < 0.15) q.start = false;   // marked "not a start" outright, a line's first point or a later one
            if (j === 0 && water) { q.pen = 'water'; q.wc = paint(); paints++; }
            pts.push(q);
          }
        }
        const packed = P.pack(pts, groups);
        if (!packed) { off++; first = first || { trial, why: 'refused a drawing it should pack' }; continue; }
        painted += paints > 0; versions[packed.v + (paints ? ' paint' : '')] = 1;
        const back = P.unpack(JSON.parse(JSON.stringify(packed))), want = pts.map(W.point);
        let bad = JSON.stringify(back.groups) !== JSON.stringify(groups) || back.points.length !== want.length;
        for (let q = 0; q < want.length && !bad; q++)
          for (const k of new Set([...Object.keys(want[q]), ...Object.keys(back.points[q])]))
            if (!same(want[q][k], back.points[q][k])) { bad = true; first = first || { trial, q, k, want: want[q][k], got: back.points[q][k] }; }
        if (bad) off++; else trips++;
      }
      const b0 = { x: 1.234, y: 5.678, color: '#000', size: 3, t: 10, start: true }, b1 = { x: 2, y: 6, color: '#000', size: 3, t: 20 };
      const refuse = { 'a key the rule does not write': [[b0, Object.assign({}, b1, { stamp: 'heart' })], [2]],
        'two colours in one stroke': [[b0, Object.assign({}, b1, { color: '#fff' })], [2]],
        'a start that is not the first point': [[b0, Object.assign({}, b1, { start: true })], [2]],
        'a NaN': [[b0, Object.assign({}, b1, { x: NaN })], [2]],
        'a number written as a string': [[b0, Object.assign({}, b1, { y: '6' })], [2]],
        'groups that do not add up': [[b0, b1], [3]],
        'paint on a line of ink': [[Object.assign({ wc: { do: 'wet' } }, b0), b1], [2]],
        'a water line with no paint': [[Object.assign({ pen: 'water' }, b0), b1], [2]],
        'paint past the first point of a line': [[Object.assign({ pen: 'water', wc: { do: 'wet' } }, b0), Object.assign({ wc: { do: 'wet' } }, b1)], [2]],
        'erase on half a stroke': [[Object.assign({}, b0, { erase: true }), b1], [2]] };
      const refused = {}; for (const k in refuse) refused[k] = P.pack(refuse[k][0], refuse[k][1]) === null;
      // A point marked "not a start" outright packs, as one that says nothing of it does, and comes back saying nothing.
      const notStart = [[Object.assign({}, b0, { start: false }), Object.assign({}, b1, { start: false })], [2]];
      const nsPacked = P.pack(notStart[0], notStart[1]), nsBack = nsPacked ? P.unpack(JSON.parse(JSON.stringify(nsPacked))).points : null;
      const falseStart = { packed: !!nsPacked, back: nsBack && nsBack.map((q) => 'start' in q), same: !!nsBack && JSON.stringify(nsBack) === JSON.stringify(notStart[0].map(W.point)) };
      const good = P.pack([b0, b1], [2]), wetOne = P.pack([Object.assign({ pen: 'water', wc: { do: 'wet' } }, b0), b1], [2]);
      const breaks = { 'cut short': Object.assign({}, good, { s: good.s.slice(0, -1) }),
        'a character from outside the form': Object.assign({}, good, { s: 'A' + good.s }),
        'a count that does not match': Object.assign({}, good, { n: 3 }),
        'another version': Object.assign({}, good, { v: 3 }), 'the painted version with no paint in it': Object.assign({}, good, { v: 2 }),
        'a paint it does not hold': Object.assign({}, wetOne, { w: [] }), 'paint in the version without it': Object.assign({}, wetOne, { v: 1 }),
        'units left over': Object.assign({}, good, { s: good.s + String.fromCharCode(0x0100) }) };
      const threw = {}; for (const k in breaks) { try { P.unpack(breaks[k]); threw[k] = false; } catch (e) { threw[k] = true; } }
      const wide = P.pack([{ x: -99999.99, y: 4096, color: '#000', size: 0, t: 7.2e7, start: true }, b1], [2]).s;
      let lo = 0xFFFF, hi = 0; for (const c of wide + good.s) { lo = Math.min(lo, c.charCodeAt(0)); hi = Math.max(hi, c.charCodeAt(0)); }
      return { trips, off, first, refused, threw, lo, hi, painted, falseStart, versions: Object.keys(versions).sort(),
               plain: [good.v, 'w' in good, [...good.s].map(c => c.charCodeAt(0) - 256).join(' ')] }; }""")
    check("a packed drawing comes back exactly as the rule writes it (300 random drawings, through JSON)",
          pk["trips"] == 300 and pk["off"] == 0, f'{pk["trips"]} exact, {pk["off"]} off: {pk["first"]}')
    check("...a hundred of them with watercolor in, each line's paint whole; those alone in the version an older page refuses"
          " (it would have read the paint as ink), and one with none unit for unit what it was",
          pk["painted"] >= 80 and pk["versions"] == ["1", "2 paint"] and pk["plain"] == [1, False, "4 0 4 246 1136 600 20 154 64 0 20"],
          f'{pk["painted"]} painted, versions {pk["versions"]}, a plain one {pk["plain"]}')
    check("...a point marked \"not a start\" outright packs like one that says nothing of it, and comes back saying nothing,"
          " exactly as the rule writes it (until Dec 24 one such point left a whole long drawing unpacked)",
          pk["falseStart"] == {"packed": True, "back": [False, False], "same": True}, str(pk["falseStart"]))
    check("...and what the form cannot describe is refused, never approximated",
          all(pk["refused"].values()), str({k: v for k, v in pk["refused"].items() if not v}) or str(pk["refused"]))
    check("...and a damaged packed drawing throws rather than reading as a smaller one",
          all(pk["threw"].values()), str({k: v for k, v in pk["threw"].items() if not v}) or str(pk["threw"]))
    check("...written only in characters JSON leaves alone and storage keeps: U+0100 to below the surrogates",
          pk["lo"] >= 0x0100 and pk["hi"] < 0xD800, f'U+{pk["lo"]:04X}..U+{pk["hi"]:04X}')
    # THE DEVELOPER AUDIT'S FOURTEENTH, ITS OTHER HALF (Dec 24): the Pad's own copy of a long drawing whose points
    # are marked "not a start" outright, as every shape's and every written word's were until this, and a drawing
    # made before it still is. Read off the real serializer, on a drawing laid in as a restore lays one.
    long_ = _kp.evaluate("""() => { const pts = [], groups = [];
      for (let g = 0; g < 500; g++) { groups.push(50);
        for (let j = 0; j < 50; j++) pts.push({ x: (g * 7 + j * 3) % 900, y: (g * 11 + j * 5) % 600, color: '#111111', size: 4, t: (g * 50 + j) * 6, erase: false, start: j === 0 }); }
      restoreAutosave({ version: 1, strokes: pts, strokeGroups: groups, background: { color: '#f6f2ea' } });
      const rec = serializeAutosave(), text = JSON.stringify(rec), back = unpackDraft(JSON.parse(text));
      return { points: strokes.length, markedInMemory: strokes.filter((q) => q.start === false).length, packed: !!rec.packed, plain: Array.isArray(rec.strokes),
               perPoint: Math.round(text.length / pts.length * 10) / 10, back: back.strokes.length,
               starts: back.strokes.filter((q) => q.start === true).length, marked: back.strokes.filter((q) => 'start' in q && q.start !== true).length }; }""")
    check("the audit's fourteenth, its other half: a long drawing (25,000 points) whose points are marked \"not a start\" outright is"
          " KEPT PACKED, under eight characters a point, and read back with every point and each of its 500 lines' starts, none"
          " marked; one such point used to leave the whole drawing plain, sixteen times the size",
          long_["points"] == 25000 and long_["markedInMemory"] == 24500 and long_["packed"] and not long_["plain"] and long_["perPoint"] < 8
          and long_["back"] == 25000 and long_["starts"] == 500 and long_["marked"] == 0, str(long_))
    _kp.close()

    # BOTH PAINTERS TAKE THE UNIFORM-RUN PATH, OR ONE OF THEM BEADS.
    #
    # A Motion Smear ghost is see-through and its alpha rides in an 8-digit hex.
    # Both surfaces' LAYERING parsers match rgba() only, deliberately -- a
    # generated page on a per-stroke round trip is the stall v239 fixed -- so no
    # compositor sees a ghost, and painted dot-then-line-per-segment it stacks
    # against itself at every joint: written at 46/255 it painted at 83.
    # verify_beading measures that in PIXELS on the two surfaces a test page can
    # reach: Flip, and app.js's paintStrokesStatic, which draws the Pad and the
    # sealed /s/ player both. The in-post player's painter is module-private and
    # reachable from no test page, and the players are exactly where this project
    # keeps finding the second copy of a fixed bug -- so every surface is pinned
    # here too, at the source, which is the mechanism: the call has to be there.
    # MATCHED ON THE CALL, HANDED THE HEX-AWARE PARSER -- which is one pattern,
    # not two, and that matters. The first draft of this check looked for
    # "uniformRun(seg," and PASSED on a tree with the player's call deleted:
    # each file carries an inline FALLBACK whose declaration reads
    # `function uniformRun(seg, alphaFn)`, so the search found the definition of
    # the thing it was checking for the use of. A mutation said so; nothing else
    # would have. The call site hands in the surface's hex-aware alpha by name,
    # and no declaration anywhere spells that.
    _paint = []
    for _n, _alpha in (("flip.js", "strokeAlphaOf"),
                       ("inlineplayer.js", "anyStrokeAlpha"),
                       ("app.js", "anyStrokeAlpha")):
        _path = os.path.join(_root, "skribl", "static", _n)
        with open(_path) as _fh: _src = _fh.read()
        if f"(seg, {_alpha})" not in _src:
            _paint.append(f"{_n}: no uniform-run test handed {_alpha}")
    check("all three painters route a uniform see-through run through one path",
          not _paint, "; ".join(_paint))

    print("\nEDGES")
    # The ms API, same edges. A page is denominated in milliseconds now, so the
    # tables these are handed are ms rather than slots — the questions are
    # unchanged: does time before the start land on page 0, does time past the
    # end land on the last page, does an empty document divide by zero, and
    # does an absurd frame rate fall back rather than returning Infinity.
    # The clock is a plan now, and a plan CYCLES: time past one pass is the
    # next pass, so "past the end" asks for the last instant of the pass and,
    # separately, that the pass after it starts again at the first page.
    edge = pg.evaluate("""() => { const H = window.SkriblHold;
      const fr = [{hold:1},{hold:2},{hold:1}], P = H.plan(fr, 12),
            at = t => H.displayAt(P, fr, t, null).index; return {
        before: at(-500), after: at(P.cycle - 0.001), wrap: at(P.cycle * 3 + 1),
        empty: H.displayAt(H.plan([], 10), [], 10, null).index, emptyDur: H.plan([], 10).cycle,
        zeroFps: H.pageMs({hold:2},0), negFps: H.pageMs({hold:2},-5),
        nanFps: H.pageMs({hold:2},NaN), twelve: H.pageMs({hold:2},12),
        // A drawing page ignores the frame rate entirely — that IS its edge.
        // 900 ms of continuous drawing: a gap over GAP_MAX is a pause, which
        // plays as a beat (below), and this is about the frame rate.
        drawAt6: H.pageMs({draw:true,strokes:Array.from({length:10},(_, k)=>({t:k*100}))},6),
        drawAt60: H.pageMs({draw:true,strokes:Array.from({length:10},(_, k)=>({t:k*100}))},60),
        drawEmpty: H.pageMs({draw:true,strokes:[]},12) }; }""")
    check("time before the start lands on the first page", edge["before"] == 0, str(edge["before"]))
    check("the last instant of a pass is the last page", edge["after"] == 2, str(edge["after"]))
    check("...and the next pass starts again at the first page", edge["wrap"] == 0, str(edge["wrap"]))
    check("an empty document does not divide by zero",
          edge["empty"] == 0 and edge["emptyDur"] >= 1, str(edge))
    check("a missing or absurd frame rate falls back instead of returning Infinity",
          edge["zeroFps"] == edge["twelve"] and edge["negFps"] == edge["twelve"]
          and edge["nanFps"] == edge["twelve"], str(edge))
    check("a DRAWING page is exempt from the frame rate — same span at 6 and 60",
          edge["drawAt6"] == edge["drawAt60"] == 900,
          f"{edge['drawAt6']} vs {edge['drawAt60']} — a page that draws itself "
          f"lasts as long as its strokes took, whatever the document's fps")
    check("...and a drawing page with no strokes still occupies time",
          edge["drawEmpty"] >= 320,
          f"{edge['drawEmpty']} — a zero-length page is one the clock skips")

    print("\n" + "PROGRESS -> STROKES: ONE ANSWER, THREE CLASSES")
    # dueCount() exists because four renderers each turned progress into a
    # stroke count and disagreed at the ends of the range. The classes are the
    # contract; everything downstream is asserted against them.
    due = pg.evaluate("""() => { const H = window.SkriblHold;
      const f = { draw:true, strokes:[{t:0},{t:100},{t:200},{t:300},{t:400}] };
      return {
        zero: H.dueCount(f, 0), neg: H.dueCount(f, -1),
        nan: H.dueCount(f, NaN), undef: H.dueCount(f, undefined),
        tiny: H.dueCount(f, 1e-9), half: H.dueCount(f, 0.5),
        nearly: H.dueCount(f, 0.999), one: H.dueCount(f, 1),
        over: H.dueCount(f, 2),
        empty: H.dueCount({draw:true, strokes:[]}, 0.5),
        nul: H.dueCount(null, 0.5) }; }""")
    check("progress 0 reveals NOTHING", due["zero"] == 0, str(due["zero"]))
    check("a negative, NaN or missing progress is the start of the page, not the end",
          due["neg"] == due["nan"] == due["undef"] == 0,
          f"{due['neg']} / {due['nan']} / {due['undef']} — a clock that has not "
          f"produced a reading yet must not reveal the finished drawing")
    check("progress 1 reveals EVERY point", due["one"] == 5, str(due["one"]))
    check("progress past 1 does not overrun the stroke list",
          due["over"] == 5, str(due["over"]))
    check("a progress between them reveals a PREFIX, and it grows",
          0 < due["tiny"] <= due["half"] <= due["nearly"] < 5,
          f"{due['tiny']} / {due['half']} / {due['nearly']}")
    check("an empty or missing page reveals nothing rather than throwing",
          due["empty"] == 0 and due["nul"] == 0, str(due))

    print("\n" + "A PAUSE PLAYS AS A BEAT (owner: \"squeeze the long pauses\")")
    # The owner's page 1: a curl, a 47-second pause, an eraser, the mountains --
    # replayed as the curl, five seconds of nothing, then the rest. Each gap
    # between points now counts up to GAP_MAX, in the one clock every surface
    # asks (spanMs for how long, dueCount for how much).
    beat = pg.evaluate("""() => { const H = window.SkriblHold;
      const run = (t0, n) => Array.from({length:n}, (_, k) => ({ t: t0 + k * 15 }));
      const f = { draw:true, strokes: run(0, 21).concat(run(60000, 21)) };   // 300 ms, a minute, 300 ms
      const cont = { draw:true, strokes: run(0, 42) };                        // the same drawing, no pause
      const not = { draw:true, strokes: [{x:0},{x:1},{x:2},{x:3}] };          // no timing at all
      return { gap: 250, span: H.spanMs(f), cont: H.spanMs(cont),
               secondAt: [0.4, 0.5, 0.6, 0.7].map(q => H.dueCount(f, q)),
               notHalf: H.dueCount(not, 0.5), notSpan: H.spanMs(not) }; }""")
    check("a minute's pause between strokes plays as one beat, not as the minute",
          beat["gap"] == 250 and beat["span"] == beat["cont"] + beat["gap"] - 15,
          f"span {beat['span']} ms vs {beat['cont']} ms without the pause (GAP_MAX {beat['gap']})")
    check("...and the second stroke arrives straight after it, not seconds later",
          beat["secondAt"][0] <= 21 < beat["secondAt"][-1], str(beat["secondAt"]))
    check("points with no timing reveal in order rather than all at the very end",
          0 < beat["notHalf"] < 4 and beat["notSpan"] == 320, str(beat))
    # And on a surface, measured: the Flip editor's Play, the screen the owner
    # watched. Stroke B (a minute after A) must be on the canvas within a
    # couple of seconds; before, the page ran its full 8 s and B came at the end.
    pg.evaluate("""() => { const pt = (x, y, t, s) => ({ x, y, t, color: '#ffffff', size: 8, erase: false, start: s });
      const A = Array.from({length: 21}, (_, k) => pt(100 + k * 10, 150, k * 15, k === 0));
      const B = Array.from({length: 21}, (_, k) => pt(100 + k * 10, 420, 60000 + k * 15, k === 0));
      frames = [{ strokes: A.concat(B), strokeGroups: [21, 21], hold: 1, draw: true }, newFrame()];
      docLoop = null; docUnder = null; idx = 0; buildStrip(); render(); }""")
    INK_B = """() => { const cv = document.getElementById('pad'), sy = cv.height / CH, sx = cv.width / CW;
      const d = cv.getContext('2d').getImageData(Math.round(90 * sx), Math.round(400 * sy), Math.round(240 * sx), Math.round(40 * sy)).data;
      let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i] > 200 && d[i + 1] > 200 && d[i + 2] > 200) n++; return n; }"""
    pg.click("#play")
    t0 = pg.evaluate("() => performance.now()")
    seen = None
    for _ in range(80):
        pg.wait_for_timeout(50)
        if pg.evaluate(INK_B) > 50:
            seen = pg.evaluate("() => performance.now()") - t0
            break
    pg.click("#play")
    check("the editor's Play draws the stroke after a minute's pause within a second or two",
          seen is not None and seen < 2000, f"stroke B first painted at {seen} ms (None = not within 4 s)")

    print("\n" + "THE COMPOSITION: A PAGE REACHES ITS END BEFORE IT YIELDS")
    # pageMs() and dueCount() were each right and together could never show a
    # drawing page finished. The clock owns a page over [start, end), so it
    # leaves at exactly the instant progress would reach 1, and dueCount
    # releases the last point only AT 1. The 26th point of a 26-point page was
    # never due while that page was up. The invariant is about the composition,
    # not any one of the three, so it is asserted by stepping a clock.
    comp = pg.evaluate("""() => {
      const H = window.SkriblHold;
      const pts = []; for (let i = 0; i < 26; i++) pts.push({ t: i * 46 });
      const draw = { draw: true, strokes: pts };
      const frames = [draw, { hold: 1 }];
      const P = H.plan(frames, 6);
      const step = 1000 / 60;
      const run = guarded => {
        let last = null, sawComplete = false, sawPrefix = false,
            completeBeforeTurn = false, turned = false, mono = true, prev = 0,
            turns = 0;
        // ONE pass: the plan cycles, and its second pass is not this page
        // going backwards. The turn is ~1,150ms in; the pass ends ~1,317.
        for (let e = 0; e < P.cycle; e += step) {
          // Unguarded is the same clock told nothing is owed (no `last`).
          const d = H.displayAt(P, frames, e, guarded ? last : null);
          const n = H.dueCount(frames[d.index], d.progress);
          if (d.index === 0) {
            if (turned) turns++;            // came back round: a second visit
            if (n < prev) mono = false;
            prev = n;
            if (n === 26) sawComplete = true;
            else if (n > 0) sawPrefix = true;
          } else if (!turned) {
            turned = true;
            completeBeforeTurn = sawComplete;
          }
          last = d;
        }
        return { sawComplete, sawPrefix, completeBeforeTurn, mono, turned,
                 revisits: turns };
      };
      return { guarded: run(true), bare: run(false) }; }""")
    check("the composition sweep ran", bool(comp), "SkriblHold missing")
    if comp:
        g, bare = comp["guarded"], comp["bare"]
        check("a drawing page REACHES its complete recorded state on the live "
              "clock", g["sawComplete"],
              "no stepped instant showed every point while the page was current")
        check("...and does so BEFORE the clock moves to the next page",
              g["completeBeforeTurn"],
              "the page turned first — its last stroke would never be seen")
        check("...having shown a prefix first, so it revealed rather than "
              "appearing whole", g["sawPrefix"])
        check("...and the reveal never goes backwards", g["mono"])
        check("...and the guard yields rather than holding the page forever",
              g["turned"], "the clock never reached the second page")
        # The known-bad case, in the same run, so the assertion above cannot
        # quietly become vacuous: the bare clock alone must NOT get there.
        check("stated as the defect it fixes: the clock alone, with nothing "
              "owed, never reaches the complete state",
              not bare["sawComplete"] and bare["sawPrefix"],
              f"unguarded sweep reported {bare} — if this ever shows complete, "
              f"the guard is no longer what is producing the terminal state and "
              f"the assertions above have stopped meaning anything")

    print("\n" + "EXPORT SAMPLES THE MILLISECOND TIMELINE, NOT THE fps GRID")
    # A drawing page is exempt from fps. The exporter must tick in the document
    # frame rate anyway — a file has frames — so the question is whether the
    # PAGE's duration survives that. It did not: the step count was rounded and
    # the progress was then spread over the rounded count, so the same page ran
    # 500 ms at 6 fps and 417 ms at 12 and 24, and at the shorter rates the last
    # strokes never appeared. Measured across every rate the editor offers.
    ep = browser.new_page(viewport={"width": 1000, "height": 860})
    eerrs = []
    ep.on("pageerror", lambda e: eerrs.append(str(e)))
    browsing.goto(ep, BASE, "/flip")
    exp = ep.evaluate("""() => {
      const H = window.SkriblHold;
      const mk = span => { const pts = [];
        const step = Math.max(1, Math.round(span / 20));
        for (let t = 0; t <= span; t += step) pts.push({ x:0, y:0, t: t });
        return { draw: true, strokes: pts, strokeGroups: [pts.length] }; };
      const SPANS = [320, 450, 700, 1000, 1234, 3333];
      const rows = [];
      const keepFrames = frames, keepFps = fps;
      for (const span of SPANS) {
        const f = mk(span);
        frames = [f];
        const trueMs = H.pageMs(f, 12);        // exempt from fps by definition
        const per = {};
        for (const rate of [6, 12, 24]) {
          fps = rate;
          const u = exportUnits(0, 0);
          const slot = 1000 / rate;
          per[rate] = { dur: u.length * slot, slot: slot,
                        first: u[0].prog, last: u[u.length - 1].prog,
                        mono: u.every((x, i) => i === 0 || x.prog >= u[i-1].prog),
                        // Unit k is on screen until (k+1)*slot. THE PROGRESS
                        // IT CARRIES MUST BE THE PROGRESS THAT INSTANT HAS
                        // REACHED on the page's own millisecond timeline —
                        // that is what "samples the ms timeline" means, and
                        // what denominating it in rounded slots destroyed.
                        drift: Math.max.apply(null, u.map((x, k) =>
                          Math.abs(x.prog - Math.min(1, ((k + 1) * slot) / trueMs)))),
                        points: f.strokes.length };
        }
        rows.push({ span: span, trueMs: trueMs, per: per });
      }
      frames = keepFrames; fps = keepFps;
      return rows; }""")
    check("the export sweep ran", bool(exp), "exportUnits or frames unreachable")
    if exp:
        short = [f"{r['span']}ms at {rate}fps ran {r['per'][str(rate)]['dur']:.0f}"
                 f" against {r['trueMs']:.0f}"
                 for r in exp for rate in (6, 12, 24)
                 if r["per"][str(rate)]["dur"] < r["trueMs"] - 1e-6]
        check("an exported drawing page is never SHORTER than its own duration",
              not short, "; ".join(short[:3]) + " — the missing time is the "
              "end of the drawing, so the file loses its last strokes")
        over = [(r["per"][str(rate)]["dur"] - r["trueMs"]) / r["per"][str(rate)]["slot"]
                for r in exp for rate in (6, 12, 24)]
        check("...and never longer than it by a whole frame",
              max(over) < 1.0,
              f"worst overrun {max(over):.3f} of a frame — whole frames cannot "
              f"land on an arbitrary millisecond, but the residue is the "
              f"encoder's floor and nothing more")
        ends = [r["per"][str(rate)]["last"] for r in exp for rate in (6, 12, 24)]
        check("the last exported frame of a drawing page is the COMPLETE page",
              all(abs(e - 1) < 1e-9 for e in ends), f"lowest {min(ends)}")
        check("progress never goes backwards within a page",
              all(r["per"][str(rate)]["mono"] for r in exp for rate in (6, 12, 24)))
        firsts = [r["per"][str(rate)]["first"] for r in exp for rate in (6, 12, 24)]
        check("the first exported frame is a prefix, not the finished page",
              all(0 < f < 1 for f in firsts),
              f"highest {max(firsts)} — a first frame at 1 is the old bug, "
              f"where a one-step page opened finished")
        # THE PARITY THE FEATURE PROMISES, stated where it can actually be
        # held. Two rates cannot show the same thing at the same instant to
        # better than a frame — a file has frames, and the coarser rate's is
        # wider. What CAN hold at every rate is that each exported frame
        # carries the progress the page's own millisecond timeline had reached
        # when that frame went up. Re-denominating the page in rounded slots
        # broke exactly this: progress was spread over however many steps the
        # rounding produced, so it ran ahead of, or behind, the real drawing.
        worst, where = 0.0, ""
        for r in exp:
            for rate in (6, 12, 24):
                d = r["per"][str(rate)]["drift"]
                if d > worst:
                    worst, where = d, f"{r['span']}ms span at {rate}fps"
        check("every exported frame carries the progress its own instant has "
              "reached on the millisecond timeline",
              worst < 0.01,
              f"{where} is off by {worst:.1%} of the page — the file's reveal "
              f"is running on the fps grid rather than on the page's own clock")
        # And the consequence a viewer would actually notice: the same page
        # runs for the same length of time at every rate, to within the
        # coarsest frame the editor offers.
        durs = [(r["span"], [r["per"][str(rate)]["dur"] for rate in (6, 12, 24)])
                for r in exp]
        wide = [f"{sp}ms span exports as {[round(d) for d in ds]}"
                for sp, ds in durs if max(ds) - min(ds) > 1000 / 6 + 1e-6]
        check("...so one page runs the same length at 6, 12 and 24 fps, within "
              "a frame of the slowest",
              not wide, "; ".join(wide[:3]))
    check("no JS errors while sweeping export units", not eerrs, "; ".join(eerrs[:2]))
    ep.close()

    # ---- the layering ceiling ---------------------------------------------
    print("\nTHE LAYERING CEILING — the same budget on both surfaces")
    budget = pg.evaluate("""() => {
      const S = window.SkriblStrokeLayers;
      const mk = (n, alpha) => { const out = [];
        for (let k = 0; k < n; k++) for (let i = 0; i < 3; i++)
          out.push({ x: i*10, y: k*4, color: alpha, size: 6, erase: false, start: i === 0 });
        return out; };
      const a = c => (typeof alphaOf === 'function' ? alphaOf(c) : 1);
      return { budget: S.BUDGET,
               few:   S.overBudget(mk(5,  'rgba(255,255,255,0.3)'), a),
               atCap: S.overBudget(mk(S.BUDGET, 'rgba(255,255,255,0.3)'), a),
               many:  S.overBudget(mk(S.BUDGET + 40, 'rgba(255,255,255,0.3)'), a),
               opaque:S.overBudget(mk(400, '#ffffff'), a),
               erased:S.overBudget(mk(400, 'rgba(255,255,255,0.3)').map(p => (p.erase = true, p)), a),
               empty: S.overBudget([], a) }; }""")
    check("a handful of see-through strokes is affordable", budget["few"] is False, str(budget))
    check("the budget itself is not over budget", budget["atCap"] is False,
          f"{budget['budget']} strokes already trips the {budget['budget']} budget")
    check("far too many is not", budget["many"] is True, str(budget["many"]))
    check("opaque strokes never count against it — they are not layered",
          budget["opaque"] is False, "400 opaque strokes read as over budget")
    check("nor do erase strokes, which are never layered either",
          budget["erased"] is False, "erase strokes counted against the budget")
    check("an empty frame is affordable", budget["empty"] is False, "")

    # The checks above prove the MODULE is right and loaded. They do NOT prove
    # each surface calls it, which is a different claim: a ceiling nobody
    # consults is not a ceiling.
    #
    # This is a SOURCE check, and deliberately so. The behavioural version was
    # attempted first and does not work on this canvas: Pad's draw path strips a
    # colour's alpha and leans on a globalAlpha that is 1 outside a live stroke,
    # so a see-through stroke renders solid whether it was layered or not, and
    # layered and un-layered frames are pixel-identical. Rather than assert
    # something weaker and call it behavioural, this asserts the wiring — which
    # is the regression that actually happens, someone deleting the call.
    print("\nAND EACH SURFACE CONSULTS IT — structural, see the note in the source")
    import re as _re
    for _file, _label in (("flip.js", "Flip editor"), ("app.js", "player + Pad")):
        try:
            with urllib.request.urlopen(BASE + "/static/skribl/" + _file, timeout=20) as _r:
                _src = _r.read().decode("utf-8", "replace")
        except Exception as _e:
            check(f"{_label}'s source could be read", False, f"{type(_e).__name__}: {_e}")
            continue
        check(f"{_label} asks the shared module about the layering budget",
              "SkriblStrokeLayers" in _src and "overBudget" in _src,
              f"{_file} never calls overBudget() — it either has no ceiling or "
              f"keeps a private one")
        check(f"{_label} reads the hold rule from the shared module",
              "SkriblHold" in _src,
              f"{_file} never touches window.SkriblHold")

    # ---- what alpha a stroke carries --------------------------------------
    print("\nSTROKE ALPHA — every form a payload may hold a colour in")
    col = pg.evaluate("""() => {
      const forms = ['rgb(10, 20, 30)', 'rgb(255,176,32)', 'rgba(1,2,3,0.4)',
                     '#ffb020', '#FFB020', '#ffb02080', 'rgba(255,176,32,0.5)',
                     'nonsense', ''];
      return forms.map(c => ({ c, alphaOf: alphaOf(c),
                               strokeAlpha: +strokeAlphaOf(c).toFixed(3),
                               fade: tweenFade(c, 0.04) })); }""")
    _by = {r["c"]: r for r in col}
    check("rgb() is not read as translucent — its BLUE channel is not an alpha",
          _by["rgb(255,176,32)"]["alphaOf"] == 1,
          f"alphaOf returned {_by['rgb(255,176,32)']['alphaOf']}; unanchored, the "
          f"greedy body lets the last channel land in the alpha group")
    check("and an in-between of an rgb() drawing actually fades",
          _by["rgb(255,176,32)"]["fade"].lower().endswith("0a"),
          f"tweenFade gave {_by['rgb(255,176,32)']['fade']} — ff means a stack "
          f"of fully opaque copies, no exposure at all")
    check("rgba() alpha is read", _by["rgba(1,2,3,0.4)"]["alphaOf"] == 0.4,
          str(_by["rgba(1,2,3,0.4)"]["alphaOf"]))
    check("an 8-digit hex carries an alpha for COMPOSING",
          _by["#ffb02080"]["strokeAlpha"] == 0.502, str(_by["#ffb02080"]))
    check("...but not for COSTING — teaching alphaOf about it would put every "
          "in-between back on the expensive path",
          _by["#ffb02080"]["alphaOf"] == 1, str(_by["#ffb02080"]["alphaOf"]))
    check("the two ways of writing the same colour agree",
          _by["#ffb02080"]["fade"] == _by["rgba(255,176,32,0.5)"]["fade"],
          f"{_by['#ffb02080']['fade']} vs {_by['rgba(255,176,32,0.5)']['fade']}")
    check("hex case does not matter",
          _by["#ffb020"]["fade"] == _by["#FFB020"]["fade"],
          f"{_by['#ffb020']['fade']} vs {_by['#FFB020']['fade']}")
    check("an unparsable colour is passed through untouched rather than mangled",
          _by["nonsense"]["fade"] == "nonsense" and _by[""]["fade"] == "",
          str([_by["nonsense"]["fade"], _by[""]["fade"]]))

    check("no JS errors across the whole suite", not perrs, "; ".join(perrs[:2]))
    pg.close()
    browser.close()

# ----------------------------------------------------------------------
# THE FALLBACK BRANCH, WHICH NOTHING HAD EVER EXECUTED.
#
# Every lib call site in this tree carries an inline fallback for "a surface
# that somehow loads without the module", and the whole point of this suite is
# that a rule with two copies and nothing forcing them to agree WILL drift. The
# fallbacks were exempt from that: every assertion above evaluates
# window.SkriblHold, so the lib-present path is pinned to the byte and the
# lib-absent path was pinned by nothing at all.
#
# It had drifted. flip.js fell back to MAX_HOLD = 4 and app.js clamped with a
# bare Math.min(h, 4), while holdtiming.js and validation.py both said 8. Those
# are not the same number by a factor of two, and 4 is the PRE-SUBDIVISION
# ceiling: carving a document doubles every hold, so a page the artist holds x4
# stores as 8. On a surface loading without the lib, every such page clamped
# back to 4 and the flip played at half its length -- which is, word for word,
# the failure the block above says it exists to prevent.
#
# Blocking the request is the only way to reach this branch: the fallback is
# chosen at load time by `window.SkriblHold` being absent, so nothing short of
# the module not arriving exercises it.
with sync_playwright() as _p2:
    _b2 = _p2.chromium.launch()
    _np = _b2.new_page(viewport={"width": 1000, "height": 860})
    _np.route("**/lib/holdtiming.js*", lambda r: r.abort())
    browsing.goto(_np, BASE, "/flip")
    _np.wait_for_timeout(600)
    _fb = _np.evaluate("""() => ({
      libGone: typeof window.SkriblHold,
      max: (typeof MAX_HOLD === 'number') ? MAX_HOLD : null,
      uiMax: (typeof UI_MAX_HOLD === 'number') ? UI_MAX_HOLD : null,
      // The clamp as the editor actually applies it, not the constant alone.
      clamped: [1, 2, 4, 8, 9, 99].map(h => frameHold({ hold: h }))
    })""")
    check("the lib is genuinely absent for this probe",
          _fb["libGone"] == "undefined",
          f"typeof window.SkriblHold = {_fb['libGone']!r} — if the module still "
          f"loaded, everything below is measuring the lib again")
    check("the editor's fallback ceiling is the one the lib and server carry",
          _fb["max"] == _V.MAX_HOLD,
          f"fallback MAX_HOLD={_fb['max']}, lib and server say {_V.MAX_HOLD} — "
          f"a subdivided page stores x8 and would clamp back to x{_fb['max']}, "
          f"playing at half the length the artist set")
    check("...and it clamps stored holds to that, not to the badge's range",
          _fb["clamped"] == [1, 2, 4, _V.MAX_HOLD, _V.MAX_HOLD, _V.MAX_HOLD],
          f"{_fb['clamped']} — x8 is a real stored value, not an absurd one")
    # The badge is a DIFFERENT number that really is 4, and conflating the two
    # is how the storage ceiling got written as 4 in the first place.
    check("the badge's range is separate, and still 4",
          _fb["uiMax"] == 4,
          f"UI_MAX_HOLD={_fb['uiMax']} — what a person cycles through is not "
          f"what the format stores")

    # The player's own fallback, which is a second copy on a second surface.
    # THE PAD, not Flip: app.js is the Pad's script and the player's, and it is
    # app.js that carries the player's inline clamp. /flip loads flip.js.
    _pp = _b2.new_page(viewport={"width": 1000, "height": 860})
    _pp.route("**/lib/holdtiming.js*", lambda r: r.abort())
    browsing.goto(_pp, BASE, "/skribl-pad")
    _pp.wait_for_timeout(400)
    # The URL is read off the page's own <script> tags rather than written out
    # here, so a change to the static mount point cannot leave this silently
    # fetching nothing. /static/skribl/app.js today, and not this check's
    # business tomorrow.
    _src = _pp.evaluate("""async () => {
      const s = [...document.scripts].map(t => t.src)
                  .find(u => /\\/app\\.js(\\?|$)/.test(u || ''));
      if (!s) return '';
      const r = await fetch(s);
      return await r.text(); }""")
    _pp.close(); _np.close(); _b2.close()
    # Source-read, and deliberately: the player's fallback is inside a closure
    # the page never exposes, so there is no window symbol to evaluate. Matched
    # on the clamp EXPRESSION rather than on a bare number, so a comment
    # mentioning 4 cannot satisfy it.
    import re as _re
    _m = _re.search(r"Math\.min\(h,\s*(\d+)\)", _src)
    check("the player's inline clamp carries the same ceiling",
          _m is not None and int(_m.group(1)) == _V.MAX_HOLD,
          f"app.js clamps at {_m.group(1) if _m else 'no match'} against "
          f"{_V.MAX_HOLD} — the same drift, on the surface with no lib to "
          f"correct it")

ok = sum(1 for o, _ in results if o)
print("\n" + "=" * 62)
print(f"{ok}/{len(results)} passed")
for o, n in results:
    if not o:
        print(f"  FAILED: {n}")
sys.exit(0 if ok == len(results) else 1)
