/* REVEAL, Flip's tool that rubs the page before back onto this page (the
 * owner's idea, Dec 5: "a tool on flip like an eraser that allows you to erase
 * the canvas and reveal the onion skin"; their pick, A: "A is it"). Exactly
 * what lies under the brush on the page before comes onto this page as real
 * lines, at the eraser's width; nothing else does, and nothing is invented.
 *
 * WHAT COMES OVER. The page before's lines as they look: every run that is
 * not an eraser's (pen, shapes, fills, stamps, smudge and blur runs: in this
 * format all of them are points), each sampled every STEP canvas units along
 * its length. A sample that the page before's own eraser rubbed out (an erase
 * run AFTER the line, within half that run's width) stays gone. A sample is
 * covered when its centre lies within the brush's radius of the path the
 * finger took. This page then holds each covered stretch of each line as an
 * ordinary run of pen points: a point cut where the stretch begins, the line's
 * own points inside it, a point cut where it ends; x, y and size interpolated
 * along the line, colour and every other field from the nearer point, `erase`
 * false, `t` from the moments it was covered (THE ORDER IT KEEPS, below).
 * Nothing is new in the saved format.
 *
 * NEVER TWICE (the owner's yes to "rubbing the same place twice never doubles
 * a line"). Asked of this page as it is, not of a memory of earlier rubs: a
 * sample already lies on one of this page's lines (within NEAR canvas units of
 * one of its segments) counts as there, so a second rub, a rub after an Undo,
 * after a smudge, after a reload or on a Duplicate brings nothing twice. NEAR
 * is far finer than a hand (a copy lies exactly on the line it came from, and
 * a saved point is rounded to 0.01: lib/pointwrite.js) and far coarser than
 * that rounding.
 *
 * THE ORDER IT KEEPS. The copies stack as the page before's lines did: each
 * stretch a run of its own, in that page's order, so where two lines cross the
 * later stays on top and a fill stays under the outline drawn over it (the
 * owner's yes: "comes over as it looks"; sorted by the moment the rub reached
 * them, they did not). Each runs along its line's own direction, as the line
 * was drawn. Its points' `t` never go back along it: each point the moment the
 * rub uncovered it, or later, counted from where the stretch begins. So a
 * Draw-on page plays the stretches in the page before's order, each as the
 * hand uncovered it; one rubbed against its line's direction comes back whole
 * once the rub has crossed it, with no dot at its far end first.
 *
 * WHAT A RUB MET. `met` says the rub passed over a line that is already here,
 * so the note on where to rub is not said to a hand that rubbed in the right
 * place twice.
 *
 *   SkriblReveal.parse(points, groups)        -> model of the page before
 *   SkriblReveal.begin(model, points, groups) -> a gesture over this page
 *   SkriblReveal.cover(g, a, b, r, now)       -> true when anything new is under a..b
 *   SkriblReveal.runs(g)                      -> the gesture's copies, as runs of points
 *
 * Flip only (lib/... index in START-HERE.md): the Pad has no page before.
 */
(function () {
  'use strict';

  var STEP = 0.75;     // canvas units between samples along a line
  var NEAR = 0.05;     // a sample this close to one of this page's segments is already here
  var CELL = 16;       // the grid this page's segments are filed in

  function distSeg(px, py, a, b) {
    var dx = b.x - a.x, dy = b.y - a.y, L = dx * dx + dy * dy;
    var t = L ? Math.max(0, Math.min(1, ((px - a.x) * dx + (py - a.y) * dy) / L)) : 0;
    return Math.hypot(px - (a.x + dx * t), py - (a.y + dy * t));
  }

  /* A page's runs: a run begins at a group's first point and at any point that
     says `start` (a group can hold several, as a mirrored or a field tool's
     can). Returned as [from, to) index pairs. */
  function runBounds(points, groups) {
    var cut = new Uint8Array(points.length + 1), at = 0;
    cut[0] = 1;
    (groups || []).forEach(function (n) { at += n; if (at < cut.length) cut[at] = 1; });
    for (var i = 0; i < points.length; i++) if (points[i] && points[i].start) cut[i] = 1;
    var out = [], from = 0;
    for (var j = 1; j <= points.length; j++) {
      if (j === points.length || cut[j]) { if (j > from) out.push([from, j]); from = j; }
    }
    return out;
  }

  function boxOf(pts, pad) {
    var x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (var i = 0; i < pts.length; i++) {
      var p = pts[i];
      if (p.x < x0) x0 = p.x; if (p.y < y0) y0 = p.y;
      if (p.x > x1) x1 = p.x; if (p.y > y1) y1 = p.y;
    }
    return [x0 - pad, y0 - pad, x1 + pad, y1 + pad];
  }
  function meets(a, b) { return !(a[2] < b[0] || a[0] > b[2] || a[3] < b[1] || a[1] > b[3]); }

  /* The page before, read once: its lines, sampled, with what its own eraser
     took marked hidden. */
  function parse(points, groups) {
    var bounds = runBounds(points, groups), runs = [], lines = [];
    bounds.forEach(function (r) {
      var pts = points.slice(r[0], r[1]);
      var wmax = 0;
      pts.forEach(function (p) { wmax = Math.max(wmax, p.size || 1); });
      runs.push({ pts: pts, erase: !!pts[0].erase, box: boxOf(pts, wmax) });
    });
    runs.forEach(function (run, si) {
      if (run.erase) return;
      var pts = run.pts, xs = [], ys = [], ks = [], fs = [], at = [];
      for (var k = 0; k < pts.length; k++) {
        var a = pts[k], b = pts[k + 1];
        at.push(xs.length);
        if (!b) { xs.push(a.x); ys.push(a.y); ks.push(k); fs.push(0); break; }
        var m = Math.max(1, Math.ceil(Math.hypot(b.x - a.x, b.y - a.y) / STEP));
        for (var q = 0; q < m; q++) {
          var f = q / m;
          xs.push(a.x + (b.x - a.x) * f); ys.push(a.y + (b.y - a.y) * f); ks.push(k); fs.push(f);
        }
      }
      var n = xs.length, hidden = new Uint8Array(n);
      // What the page before's own eraser took: an erase run paints out only
      // what was drawn before it.
      for (var e = si + 1; e < runs.length; e++) {
        var E = runs[e];
        if (!E.erase || !meets(E.box, run.box)) continue;
        for (var s = 0; s < n; s++) {
          if (hidden[s]) continue;
          var px = xs[s], py = ys[s];
          if (px < E.box[0] || px > E.box[2] || py < E.box[1] || py > E.box[3]) continue;
          for (var z = 0; z < E.pts.length; z++) {
            var p = E.pts[z], p2 = E.pts[z + 1] || p;
            if (distSeg(px, py, p, p2) <= (p.size || 1) / 2) { hidden[s] = 1; break; }
          }
        }
      }
      lines.push({ pts: pts, xs: xs, ys: ys, ks: ks, fs: fs, at: at, hidden: hidden,
                   box: boxOf(pts, 0) });
    });
    return { lines: lines };
  }

  /* This page's own lines, filed by grid cell, to ask "is this already here". */
  function fileSegments(points, groups) {
    var grid = new Map();
    runBounds(points, groups).forEach(function (r) {
      if (points[r[0]].erase) return;
      for (var i = r[0]; i < r[1]; i++) {
        var a = points[i], b = (i + 1 < r[1]) ? points[i + 1] : a;
        var cx0 = Math.floor((Math.min(a.x, b.x) - NEAR) / CELL), cx1 = Math.floor((Math.max(a.x, b.x) + NEAR) / CELL);
        var cy0 = Math.floor((Math.min(a.y, b.y) - NEAR) / CELL), cy1 = Math.floor((Math.max(a.y, b.y) + NEAR) / CELL);
        for (var cx = cx0; cx <= cx1; cx++) for (var cy = cy0; cy <= cy1; cy++) {
          var key = cx + ',' + cy, list = grid.get(key);
          if (!list) grid.set(key, list = []);
          list.push(a, b);
        }
      }
    });
    return grid;
  }
  function alreadyHere(grid, x, y) {
    var list = grid.get(Math.floor(x / CELL) + ',' + Math.floor(y / CELL));
    if (!list) return false;
    for (var i = 0; i < list.length; i += 2) if (distSeg(x, y, list[i], list[i + 1]) <= NEAR) return true;
    return false;
  }

  /* One gesture: the page before's model, and this page as it stood at the
     press. `cov` per sample: 0 untouched, -1 already on this page, else the
     moment it was covered. `met`: the rub has passed over a line already here. */
  function begin(model, points, groups) {
    return {
      model: model,
      grid: fileSegments(points || [], groups || []),
      cov: model.lines.map(function (ln) { return new Float64Array(ln.xs.length); }),
      met: false
    };
  }

  function cover(g, a, b, r, now) {
    var bx0 = Math.min(a.x, b.x) - r, by0 = Math.min(a.y, b.y) - r;
    var bx1 = Math.max(a.x, b.x) + r, by1 = Math.max(a.y, b.y) + r, box = [bx0, by0, bx1, by1];
    var any = false;
    g.model.lines.forEach(function (ln, li) {
      if (!meets(ln.box, box)) return;
      var cov = g.cov[li], xs = ln.xs, ys = ln.ys;
      for (var s = 0; s < xs.length; s++) {
        if (cov[s] || ln.hidden[s]) continue;
        var x = xs[s], y = ys[s];
        if (x < bx0 || x > bx1 || y < by0 || y > by1) continue;
        if (distSeg(x, y, a, b) > r) continue;
        if (alreadyHere(g.grid, x, y)) { cov[s] = -1; g.met = true; continue; }
        cov[s] = now; any = true;
      }
    });
    return any;
  }

  function pointAt(ln, s, t, start) {
    var k = ln.ks[s], f = ln.fs[s], a = ln.pts[k], b = ln.pts[k + 1] || a;
    var o = Object.assign({}, f < 0.5 ? a : b);
    o.x = ln.xs[s]; o.y = ln.ys[s];
    if (typeof a.size === 'number' && typeof b.size === 'number') o.size = a.size + (b.size - a.size) * f;
    o.t = t; o.erase = false;
    if (start) o.start = true; else delete o.start;
    return o;
  }

  /* The gesture's copies: each covered stretch of each line, as a run of
     points, in the page before's order (THE ORDER IT KEEPS). A stretch of one
     sample on a longer line is not a line yet and waits for its neighbours. */
  function runs(g) {
    var out = [];
    g.model.lines.forEach(function (ln, li) {
      var cov = g.cov[li], n = ln.xs.length, s = 0;
      while (s < n) {
        if (!(cov[s] > 0)) { s++; continue; }
        var s0 = s;
        while (s + 1 < n && cov[s + 1] > 0) s++;
        var s1 = s; s++;
        if (s1 === s0 && n > 1) continue;
        // Counted from where the stretch begins, never going back along it.
        var t = cov[s0], run = [pointAt(ln, s0, t, true)];
        // the line's own points strictly inside the stretch
        for (var k = ln.ks[s0] + 1; k < ln.pts.length; k++) {
          var fi = ln.at[k];
          if (fi >= s1) break;
          if (fi > s0) {
            t = Math.max(t, cov[fi]);
            var o = Object.assign({}, ln.pts[k]); o.t = t; o.erase = false; delete o.start;
            run.push(o);
          }
        }
        if (s1 > s0) run.push(pointAt(ln, s1, Math.max(t, cov[s1]), false));
        out.push(run);
      }
    });
    return out;
  }

  var api = { parse: parse, begin: begin, cover: cover, runs: runs, runBounds: runBounds,
              STEP: STEP, NEAR: NEAR };
  if (typeof window !== 'undefined') window.SkriblReveal = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
