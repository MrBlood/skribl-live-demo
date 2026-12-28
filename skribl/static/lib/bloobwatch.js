/* A BLOOB, WATCHED: a drawing's words written out again from what its post keeps of them (lib/bloob.js writing; skribl/bloobs.py checks it), for
 * whoever has no lettering file, and never sees the hand it was written in but for the letters it used. Nothing here knows of the Pad, of Flip or of
 * a drawing: a page can have it with no player beside it.
 *
 *   SkriblBloobWatch.lay(as) -> { page, strokes, lines, ms }   the words as strokes, in the paper's own units, each with when it is written
 *   SkriblBloobWatch.paint(context, laid, from, to)            what is written between two moments, in ms (to: Infinity, all of it)
 */
(function () {
  'use strict';
  var FACE = 'system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", sans-serif', CAP = 0.7, BREATH = 320;
  // Points no further apart than `step`, the time and the pressure shared out along the way, so the pen moves smoothly and a line swells evenly.
  function closer(pts, step) {
    var out = [pts[0]];
    for (var i = 1; i < pts.length; i++) {
      var a = pts[i - 1], b = pts[i], n = Math.floor(Math.hypot(b.x - a.x, b.y - a.y) / step);
      for (var k = 1; k <= n; k++) { var f = k / (n + 1); out.push({ x: a.x + (b.x - a.x) * f, y: a.y + (b.y - a.y) * f, t: a.t + (b.t - a.t) * f, w: a.w + (b.w - a.w) * f }); }
      out.push(b);
    }
    return out;
  }
  function lay(as) {
    var cap = as.cap, step = Math.max(1.2, cap * 0.035), all = [], lines = [], T0 = 0;
    // Each letter once: its lines, from its own start and its own baseline.
    var letters = as.letters.map(function (one) {
      var end = 0, made = one.map(function (l) {
        var x = 0, y = 0, t = 0, w = 0, pts = [];
        for (var i = 1; i + 3 < l.length; i += 4) { x += l[i]; y += l[i + 1]; t += l[i + 2]; w += l[i + 3]; pts.push({ x: x / 1000 * cap, y: -y / 1000 * cap, t: t, w: w / 100 }); end = Math.max(end, t); }
        if (pts.length === 1) pts.push(pts[0]);
        return { pen: l[0], pts: pts };
      });
      return { lines: made, took: end };
    });
    as.lines.forEach(function (r) {
      var here = [], ms = 0, i, j;
      function put(m, x, t, pen) {
        m.lines.forEach(function (l) {
          var p = as.pens[pen == null ? l.pen : pen];
          here.push({ color: p[0], at: t, pts: l.pts, x: r.x + x / 1000 * cap, y: r.y, wide: p[1], more: p[2] });
        });
        ms = Math.max(ms, (t + m.took) / as.pace);
      }
      for (i = 0, j = 0; i < r.put.length; i += 3, j++) {
        if (r.over) put(letters[r.put[i]], r.put[i + 1], r.over[j], 1);
        put(letters[r.put[i]], r.put[i + 1], r.put[i + 2]);
      }
      here.sort(function (a, b) { return a.at - b.at; });      // (as they are written: an outline before the word it is round. Sorting is stable, so a letter's own lines keep their order)
      here.forEach(function (s) {
        s.pts = closer(s.pts, step).map(function (p) { return { x: s.x + p.x, y: s.y + p.y, t: T0 + (s.at + p.t) / as.pace, size: s.wide * p.w + s.more }; });
        s.even = s.pts.every(function (p) { return p.size === s.pts[0].size; });
        all.push(s);
      });
      lines.push({ at: r.at, x: r.x, y: r.y, from: T0, to: T0 + ms, type: r.type || [] });
      T0 += ms + (ms ? BREATH : 0);
    });
    return { page: as.page, cap: cap, ink: as.pens[0] && as.pens[0][0], strokes: all, lines: lines, ms: T0 };
  }
  function paint(c, laid, from, to) {
    c.lineCap = c.lineJoin = 'round';
    laid.lines.forEach(function (r) {
      if (r.from < from || r.from > to) return;
      r.type.forEach(function (q) { c.font = '400 ' + laid.cap / CAP + 'px ' + FACE; c.fillStyle = laid.ink; c.fillText(q[0], r.x + q[1] / 1000 * laid.cap, r.y, q[2] / 1000 * laid.cap + 0.5); });
    });
    laid.strokes.forEach(function (s) {
      var p = s.pts;
      if (p[p.length - 1].t < from || p[0].t > to) return;
      c.strokeStyle = s.color;
      if (s.even && p[0].t >= from && p[p.length - 1].t <= to) {      // (one width all along: in one piece, so nothing beads where two pieces meet)
        c.lineWidth = p[0].size; c.beginPath(); c.moveTo(p[0].x, p[0].y);
        for (var j = 1; j < p.length; j++) c.lineTo(p[j].x, p[j].y);
        if (p.length === 2 && p[0].x === p[1].x && p[0].y === p[1].y) c.lineTo(p[0].x + 0.01, p[0].y);
        return c.stroke();
      }
      for (var i = 1; i < p.length; i++) {
        if (p[i].t < from || p[i].t > to) continue;
        c.lineWidth = p[i].size; c.beginPath(); c.moveTo(p[i - 1].x, p[i - 1].y); c.lineTo(p[i].x + 0.01, p[i].y); c.stroke();
      }
    });
  }
  window.SkriblBloobWatch = { lay: lay, paint: paint };
})();
