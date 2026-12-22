#!/usr/bin/env python3
"""THE EDGE OF A WET PLACE (the owner, Dec 22, a 5px line in Watercolor on a wide desk: "it
looks jagged doesn't it?"; "when i started a new on pad it wasn't showing anything at
first"). lib/watercolor.js works on 4px cells, and a cell was all wet or all dry, so an edge
climbed a slope a whole cell at a time. A cell may be partly wet now.

  slope   A line a little off level has an edge as straight as the line, at every size a
          brush has and with any paint: how far it wanders from its own straight line, in
          cells, on what the engine paints. (All-or-nothing cells wander 0.14 to 0.29 as a
          rule and up to 0.57; partly wet ones 0.04 to 0.10, and up to 0.21.)
  round   A dab is round, a turn is as wide as the line, and a line is as wide as it was.
  rim     The dark rim is as dark all along a slope, not beaded.
  same    The rest is as it was: a drip still lets go down a tilted paper, wet paper takes
          colour with no edge at all, a dry brush leaves paper bare, a wash is as strong; and
          twice the same painting is the same to the cell, kept water put back too.
  water   A page opened, and a new drawing, on the Pad and on Flip, start with a paint in the
          brush and never clear water: the one held last, out of the tin that is open; the
          drop is one tap, and stays through the drawing.

WATEREDGE_PART=<part>[,<part>] runs those alone."""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from assertions import make_check  # noqa: E402
import browsing  # noqa: E402

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
ONLY = {x.strip() for x in os.environ.get("WATEREDGE_PART", "").split(",") if x.strip()}
results = []
check = make_check(results)


def part(x):
    return not ONLY or x in ONLY


if ONLY:
    print(f"WATEREDGE_PART={','.join(sorted(ONLY))}: part of the suite, not its run")

# The engine alone, in a page of its own. go(ops): a painting, dried; look(wc): what it paints, a
# pixel a cell, as how far each is from the paper (0) to the strongest paint there (1).
ENGINE = r"""() => {
  window.go = (ops, o) => { o = Object.assign({ w: 480, h: 240, paper: '', ground: '#ffffff' }, o || {}); let t = 0; const wc = SkriblWatercolor.create(o.w, o.h, { paper: o.paper, ground: o.ground });
    const till = () => { for (let k = 0; k < 1e4 && !wc.to(t); k++); }, dry = () => { for (let k = 0; k < 1e4 && !wc.settle(); k++); };
    for (const q of ops) { till(); if (q.do === 'wet') wc.wet(); else if (q.do === 'dry') { dry(); wc.dry(); } else if (q.do === 'tilt') wc.tilt(q.deg);
      else { const P = q.pts.map((p, i) => ({ x: p[0], y: p[1], size: q.size, start: !i })), b = { p: q.p || [['rose', 1]], w: q.w || 5, b: q.b == null ? 55 : q.b, g: q.g || 65, e: q.e == null ? 45 : q.e }; for (let i = 0; i < P.length; i++) { till(); wc.line(P, i, b, t, 0); t += 12; } wc.lift(); t += 300; } }
    till(); if (!o.wet) dry(); return wc; };
  window.look = (wc) => { const d = wc.pixels(), W = wc.size.cols, H = wc.size.rows, v = new Float32Array(W * H); let top = 0; for (let i = 0; i < v.length; i++) { const a = d[i * 4 + 3] / 255; v[i] = a * (255 - d[i * 4 + 1]) / 255; top = Math.max(top, v[i]); } return { v, W, H, top }; };
  window.straight = (x0, y0, x1, y1, n = 60) => Array.from({ length: n + 1 }, (_, i) => [x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n]);
  /* The upper and lower edge in each column between x0 and x1 (cells): where it is half as strong as
     the line's middle there, to a part of a cell; how far each wanders from its own straight line,
     at the most and as a rule, and how wide the line is. */
  window.edges = (wc, x0, x1) => { const { v, W, H } = look(wc), up = [], lo = [], xs = [];
    for (let x = x0; x <= x1; x++) { let top = 0; for (let y = 0; y < H; y++) top = Math.max(top, v[y * W + x]); const h = top / 2; let a = -1, b = -1; for (let y = 1; y < H; y++) { const p = v[(y - 1) * W + x], q = v[y * W + x]; if (a < 0 && p < h && q >= h) a = y - 1 + (h - p) / (q - p); if (p >= h && q < h) b = y - 1 + (p - h) / (p - q); } xs.push(x); up.push(a); lo.push(b); }
    const off = (ys) => { const n = xs.length, mx = xs.reduce((s, x) => s + x, 0) / n, my = ys.reduce((s, y) => s + y, 0) / n; let a = 0, b = 0; xs.forEach((x, i) => { a += (x - mx) * (ys[i] - my); b += (x - mx) ** 2; }); const k = a / b, r = ys.map((y, i) => y - my - k * (xs[i] - mx)); return [Math.max(...r.map(Math.abs)), Math.sqrt(r.reduce((s, q) => s + q * q, 0) / n), k]; };
    const A = off(up), B = off(lo), wide = up.map((a, i) => lo[i] - a); return { most: +Math.max(A[0], B[0]).toFixed(3), rule: +Math.max(A[1], B[1]).toFixed(3), slope: +((A[2] + B[2]) / 2).toFixed(4), wide: [+Math.min(...wide).toFixed(2), +Math.max(...wide).toFixed(2)] }; };
}"""
errs = []

from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page()
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.set_content("<html><body></body></html>")
    pg.add_script_tag(content=Path(os.environ.get("WATEREDGE_JS", ROOT / "skribl/static/lib/watercolor.js")).read_text())
    pg.evaluate(ENGINE)

    # ----------------------------------------------------------------- slope
    if part("slope"):
        print("\nALONG A SLOPE")
        for size, what in ((6, "2px"), (15, "5px"), (24, "8px"), (36, "12px"), (72, "24px")):
            got = pg.evaluate("""([size]) => { const out = []; for (const [rise, p] of [[14, 'rose'], [30, 'ultra'], [52, 'phthalo']]) { const wc = go([{ pts: straight(60, 90, 420, 90 + rise), size, p: [[p, 1]] }]); out.push([rise, p, edges(wc, 24, 96)]); } return out; }""", [size])
            worst = max(g[2]["most"] for g in got)
            rule = max(g[2]["rule"] for g in got)
            check(f"a {what} line has an edge as straight as the line, on three slopes: within an eighth of a cell of it as a rule, and never a third off",
                  worst < 0.3 and rule < 0.125 and all(abs(g[2]["slope"] - g[0] / 360) < 0.006 for g in got), json.dumps(got))
        got = pg.evaluate("() => { const out = {}; for (const p of ['', 'cold', 'rough', 'hemp', 'sketch', 'parch']) out[p || 'plain'] = edges(go([{ pts: straight(60, 90, 420, 120), size: 24 }], { paper: p }), 24, 96); return out; }")
        check("...and on every paper (Sketch's buckles under it, so it wanders more there)", all(v["rule"] < (0.28 if k == "sketch" else 0.125) for k, v in got.items()), json.dumps(got))

        got = pg.evaluate("""() => { const out = []; for (const z of [1, 1.43, 2.8]) { const c = document.createElement('canvas'); c.width = Math.round(480 * z); c.height = Math.round(240 * z); const x = c.getContext('2d'); x.fillStyle = '#d9d4cc'; x.fillRect(0, 0, c.width, c.height); x.scale(z, z); go([{ pts: straight(60, 90, 420, 120), size: 15 }, { pts: straight(60, 150, 420, 165), size: 36, p: [['ultra', 1]] }], { ground: '#d9d4cc' }).draw(x);
          const d = x.getImageData(0, 0, c.width, c.height).data; let lit = 0; for (let i = 0; i < d.length; i += 4) if (d[i] > 0xd9 + 3 || d[i + 1] > 0xd4 + 3 || d[i + 2] > 0xcc + 3) lit++; out.push([z, lit]); } return out; }""")
        check("stretched to the screen, at three sizes, nothing along an edge is lighter than the paper", all(g[1] == 0 for g in got), json.dumps(got))

    # ----------------------------------------------------------------- round
    if part("round"):
        print("\nROUND, AND AS WIDE")
        got = pg.evaluate("""() => { const out = []; for (const size of [24, 40, 72]) { const wc = go([{ pts: [[241.3, 119.1]], size }]), { v, W, H, top } = look(wc), cx = 241.3 / 4 - .5, cy = 119.1 / 4 - .5, r = [];
          for (let k = 0; k < 32; k++) { const a = k / 32 * 2 * Math.PI, at = (d) => { const x = cx + Math.cos(a) * d, y = cy + Math.sin(a) * d, i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, q = (i, j) => v[j * W + i] || 0; return (q(i, j) * (1 - f) + q(i + 1, j) * f) * (1 - g) + (q(i, j + 1) * (1 - f) + q(i + 1, j + 1) * f) * g; }; let mid = 0; for (let d = 0; d < 14; d += .1) mid = Math.max(mid, at(d)); let d = 14; while (d > 0 && at(d) < mid / 2) d -= .02; r.push(d); } out.push([size, +Math.min(...r).toFixed(2), +Math.max(...r).toFixed(2), +(r.reduce((s, x) => s + x, 0) / 32).toFixed(2)]); } return out; }""")
        check("a dab is round: its edge as far from its middle all the way about, to a third of a cell, at its brush's own size", all(g[2] - g[1] < 0.34 and abs(g[3] - g[0] / 8) < 0.5 for g in got), json.dumps(got))
        wide = pg.evaluate("() => [15, 24, 36, 72].map(size => [size, edges(go([{ pts: straight(60, 100, 420, 126), size }]), 24, 96).wide])")
        check("a line is as wide as its brush, to half a cell, and all along it", all(w[1] - w[0] < 0.8 and abs((w[0] + w[1]) / 2 - s / 4) < 0.55 for s, w in wide), json.dumps(wide))

    # ------------------------------------------------------------------- rim
    if part("rim"):
        print("\nITS RIM")
        got = pg.evaluate("""() => { const wc = go([{ pts: straight(60, 80, 420, 110), size: 60, p: [['phthalo', 1]], e: 100 }]), { v, W, H } = look(wc), rim = [], mid = []; for (let x = 30; x <= 90; x++) { let y0 = 0; while (y0 < H && v[y0 * W + x] < .02) y0++; let m = 0; for (let y = y0; y < y0 + 5; y++) m = Math.max(m, v[y * W + x]); const c = Math.round((80 + 30 * (x * 4 - 60) / 360) / 4); rim.push(m); mid.push(v[c * W + x]); } const av = a => a.reduce((s, x) => s + x, 0) / a.length; return { rim: [Math.min(...rim), Math.max(...rim), av(rim)].map(q => +q.toFixed(3)), mid: +av(mid).toFixed(3) }; }""")
        r = got["rim"]
        check("a dark rim runs evenly along a slope: darker than the middle, and nowhere a tenth lighter or darker than the rest of it", r[2] > got["mid"] * 1.05 and r[1] - r[0] < 0.2 * r[2], json.dumps(got))

    # ------------------------------------------------------------------ same
    if part("same"):
        print("\nTHE REST AS IT WAS")
        got = pg.evaluate("""() => { const sum = (wc) => { let s = 0; wc.snapshot().paints.forEach(p => [p.P, p.D, p.U].forEach(a => a.forEach(v => { s += v; }))); return s; };
          const drip = go([{ do: 'tilt', deg: 50 }, { pts: straight(60, 60, 260, 64), size: 60, w: 12, p: [['violet', 1]] }], { w: 320, h: 240 }), D = look(drip); let runs = 0, was = false; for (let x = 0; x < D.W; x++) { const on = D.v[Math.round(118 / 4) * D.W + x] > .03; if (on && !was) runs++; was = on; }
          const wet = go([{ do: 'wet' }, { pts: straight(100, 120, 380, 120), size: 60 }]), Q = look(wet); let step = 0; for (let y = 1; y < Q.H; y++) step = Math.max(step, Math.abs(Q.v[y * Q.W + 60] - Q.v[(y - 1) * Q.W + 60]) / Q.top);
          const dry = go([{ pts: straight(60, 120, 420, 120), size: 60, w: 1, p: [['ultra', 1]] }]), B = look(dry); let bare = 0, all = 0; for (let x = 25; x < 95; x++) for (let y = 25; y < 35; y++) { all++; if (B.v[y * B.W + x] < .02) bare++; }
          const wash = go([{ pts: straight(60, 90, 420, 100), size: 72 }, { pts: straight(60, 140, 420, 150), size: 72 }]);
          const twice = [0, 1].map(() => { const w = go([{ pts: straight(60, 90, 420, 130), size: 15 }, { do: 'tilt', deg: 20 }, { pts: straight(80, 150, 400, 60), size: 40, w: 9 }]); return Array.from(w.pixels()).join(); });
          const k = go([{ pts: straight(60, 90, 420, 130), size: 24 }], { wet: true }), s = k.snapshot(), a = (() => { for (let i = 0; i < 1e4 && !k.settle(); i++); return Array.from(k.pixels()).join(); })(); k.restore(s); const c = (() => { for (let i = 0; i < 1e4 && !k.settle(); i++); return Array.from(k.pixels()).join(); })();
          return { runs, step: +step.toFixed(3), bare: +(bare / all).toFixed(2), wash: +sum(wash).toFixed(0), same: twice[0] === twice[1], kept: a === c }; }""")
        check("a heavy bead still lets go down a tilted paper", 1 <= got["runs"] <= 8, json.dumps(got))
        check("into wet paper colour runs with no edge", got["step"] < 0.12, str(got["step"]))
        check("a dry brush leaves paper bare", 0.2 < got["bare"] < 0.9, str(got["bare"]))
        check("a wash holds as much paint as it did when a cell was all or nothing (1238)", abs(got["wash"] - 1238) < 12, str(got["wash"]))
        check("the same painting twice is the same to the cell, and so is one put back and dried again", got["same"] and got["kept"], json.dumps([got["same"], got["kept"]]))
    pg.close()

    # ----------------------------------------------------------------- water
    if part("water"):
        print("\nNEVER A START ON CLEAR WATER")
        BRUSH = "() => { const s = SkriblBrush.waterState(), a = document.querySelector('#paintGroup .active'); return [s.paint, a && a.dataset.paint, SkriblBrush.water().p.length]; }"
        for name, path, new in (("the Pad", "/skribl-pad", "() => clearAllWithUndo()"), ("Flip", "/flip", "() => newSkriblWithUndo()")):
            ctx = b.new_context(viewport={"width": 1280, "height": 900})
            ctx.add_init_script("if (!sessionStorage.once) { sessionStorage.once = 1; localStorage.setItem('skribl_brush', 'watercolor'); localStorage.setItem('skribl_watercolor', JSON.stringify({ pal: 'nine', paint: 'rose', mix: '', share: 30, w: 5, b: 55, g: 65, e: 45 })); }")
            p = ctx.new_page()
            p.on("pageerror", lambda e: errs.append(str(e)))
            p.goto(BASE + path)
            p.wait_for_function("() => !!window.SkriblBrush && !!document.querySelector('#paintGroup [data-paint]')")
            p.wait_for_timeout(400)
            dip = "() => document.querySelector('#paintGroup [data-paint=water]').click()"
            start = p.evaluate(BRUSH)
            p.evaluate(dip)
            wet = p.evaluate(BRUSH)
            p.evaluate(new)
            p.wait_for_timeout(300)
            after = p.evaluate(BRUSH)
            check(f"[{name}] clear water is one tap, and a new drawing after it starts on the paint held before, its dot lit", start == ["rose", "rose", 1] and wet == ["water", "water", 0] and after == ["rose", "rose", 1], json.dumps([start, wet, after]))
            p.evaluate(dip)
            p.evaluate("() => document.querySelector('#paintTins [data-tin=land]').click()")
            still = p.evaluate(BRUSH)
            p.reload()
            p.wait_for_function("() => !!window.SkriblBrush && !!document.querySelector('#paintGroup [data-paint]')")
            p.wait_for_timeout(300)
            again = p.evaluate(BRUSH)
            check(f"[{name}] a page opened on it does too, on a paint of the tin that is open; choosing a tin leaves the water in the brush", still[0] == "water" and again[0] == again[1] == "cerulean" and again[2] == 1, json.dumps([still, again]))
            ctx.close()

    check("no page threw", not errs, "; ".join(errs[:3]))
    b.close()

bad = [n for ok, n in results if not ok]
print(f"\n{sum(1 for ok, _ in results if ok)}/{len(results)} passed" + ("  FAILURES: " + ", ".join(bad) if bad else ""))
sys.exit(1 if bad else 0)
