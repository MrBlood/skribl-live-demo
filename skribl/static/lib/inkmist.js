/* HANDWRITING GOES TO MIST (the owner, Dec 30, of three ways a new paper could start, "Draw anything" alone on one and nothing on another: "I like 3. , but
 * draw anything fades vaporizes to 1"; then, of three kinds of vapour drawn on a page to press, "Mist is awesome"; DECISIONS.md, "A paper with nothing on it").
 * It comes apart in tiny grains, from its first letter to its last, and they rise and are gone, turning the pen's own colour on the way.
 *
 * lib/handwords.js brings it once an empty paper's words have been there to read, and draws with it; with no motion wanted, or on a signal too weak to bring it,
 * they fade. Nothing is random twice: the same words go the same way every time.
 *
 *   SkriblInkMist.of(canvas, strokes, o) -> { long, at(ms) }
 *       strokes   [[[x, y], ...], ...], in px from the canvas's own corner
 *       o.wide    the line's width; o.box [w, h] the canvas's size in px; o.ink and o.pen [r, g, b], as they are painted
 *       o.rest    if it is given, what has not let go yet is handed to it, run after run of points ({ dot }: a stroke of one), and only the grains are drawn
 *                 here: so the writing that is still there is the writing itself, and doesn't move by so much as half a px as it begins to go
 *       at(ms)    draws it as it is `ms` after it begins to go: at(0) is the writing whole, at(long) nothing
 *   SkriblInkMist.over(title, path, mark) -> { long, at(ms), end() }
 *       the words of an empty paper: `title` they stand in, the `path` they are drawn with, and their recording (lib/handwords.js), at(0) already */
(function (global) {
  'use strict';
  var STEP = 1.5, GRAINS = 3, LONG = 1900;      // (a piece of the line, px; the grains it comes apart in; how long all of it takes)

  function of(canvas, strokes, o) {
    var g = canvas.getContext('2d'), D = canvas.width / o.box[0], seed = 7, line = [], grains = [], x0 = 1 / 0, x1 = -1 / 0;
    function chance() { seed = seed * 16807 % 2147483647; return seed / 2147483647; }
    function css(k, a) { return 'rgba(' + o.ink.map(function (v, i) { return Math.round(v + (o.pen[i] - v) * k); }).join(',') + ',' + a + ')'; }
    strokes.forEach(function (s) { s.forEach(function (p) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); }); });
    // The writing in short pieces, each with when it lets go: along it, and a little of its own.
    strokes.forEach(function (s) {
      var q = [s[0].slice()], i, k, n, a, b;
      for (i = 1; i < s.length; i++) for (a = s[i - 1], b = s[i], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / STEP)), k = 1; k <= n; k++) q.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]);
      q.forEach(function (p) {
        p.t = (p[0] - x0) / (x1 - x0 || 1) * 560 + chance() * 200;
        for (k = 0; k < GRAINS; k++) {
          a = chance() * 6.283; b = Math.sqrt(chance()) * o.wide * 0.4;
          grains.push({ x: p[0] + Math.cos(a) * b, y: p[1] + Math.sin(a) * b, r: 0.55 + chance() * 0.75, t: p.t + chance() * 120, life: 560 + chance() * 540, up: 12 + chance() * 30, over: 3 + chance() * 13, sway: chance() * 6.283 });
        }
      });
      line.push(q);
    });
    return {
      long: LONG,
      at: function (t) {
        g.setTransform(D, 0, 0, D, 0, 0); g.clearRect(0, 0, o.box[0], o.box[1]);
        // What has not let go yet is its own line still.
        var runs = [];
        line.forEach(function (q) {
          var run = null;
          q.forEach(function (p) {
            if (t >= p.t) { run = null; return; }
            if (!run) { runs.push(run = []); run.dot = q.length === 1; }
            run.push(p);
          });
        });
        if (o.rest) o.rest(runs);
        else {
          g.lineCap = g.lineJoin = 'round'; g.lineWidth = o.wide; g.strokeStyle = css(0, 1); g.beginPath();
          runs.forEach(function (r) { r.forEach(function (p, i) { g[i ? 'lineTo' : 'moveTo'](p[0], p[1]); }); if (r.dot) g.lineTo(r[0][0] + 0.01, r[0][1]); });
          g.stroke();
        }
        grains.forEach(function (b) {
          var q = (t - b.t) / b.life, e;
          if (q <= 0 || q >= 1) return;
          e = 1 - Math.pow(1 - q, 3);
          g.fillStyle = css(Math.min(1, q * 1.5), Math.pow(1 - q, 1.35));
          g.beginPath(); g.arc(b.x + b.over * e + Math.sin(b.sway + q * 4) * 2.2 * q, b.y - b.up * (q * 0.55 + e * 0.45), b.r * (1 - q * 0.55), 0, 6.283); g.fill();
        });
      }
    };
  }

  /* OVER AN EMPTY PAPER'S WORDS. What has not gone yet is the words themselves, where they were: the grains alone are drawn here, on a canvas a little larger
   * than they are, for the room they rise in. */
  var doc = global.document, SIDE = 26, ABOVE = 66;
  function rgb(c) { return (String(c).match(/[\d.]+/g) || [0, 0, 0]).map(Number); }
  function lay(a, b, k) { return [0, 1, 2].map(function (i) { return Math.round(b[i] + (a[i] - b[i]) * k); }); }
  // The words' ink as it is painted, and the pen's: a little deeper on a light paper and lighter on a dark one, so that a mist of it is seen.
  // The purple a new drawing starts with goes by the two shades it went by on the page the owner picked it from, to the number (verify_start).
  function inks(title) {
    var c = rgb(global.getComputedStyle(title).color), g = rgb(global.getComputedStyle(doc.querySelector('.canvas-wrap') || doc.getElementById('pad')).backgroundColor), dark = g[0] * 0.3 + g[1] * 0.59 + g[2] * 0.11 < 110;
    var p = typeof color === 'string' && /^#[\da-f]{6}$/i.test(color) ? [1, 3, 5].map(function (i) { return parseInt(color.slice(i, i + 2), 16); }) : [124, 92, 255];
    if (Math.abs(p[0] - g[0]) + Math.abs(p[1] - g[1]) + Math.abs(p[2] - g[2]) < 150) p = [124, 92, 255];
    return { ink: lay(c, g, c.length > 3 ? c[3] : 1), pen: p.join() === '124,92,255' ? (dark ? [150, 126, 255] : [109, 76, 240]) : lay(dark ? [255, 255, 255] : [0, 0, 0], p, dark ? 0.2 : 0.08) };
  }
  function over(title, path, mark) {
    var k = title.clientWidth / mark.box[0], w = title.clientWidth + 2 * SIDE, h = Math.round(mark.box[1] * k) + ABOVE + 24, D = Math.min(3, global.devicePixelRatio || 1), c = doc.createElement('canvas'), o = inks(title), m;
    c.className = 'canvas-empty-mist'; c.width = Math.round(w * D); c.height = Math.round(h * D);
    c.style.left = -SIDE + 'px'; c.style.top = -ABOVE + 'px'; c.style.width = w + 'px'; c.style.height = h + 'px';
    function at(v, off) { return Math.round((v - off) / k * 100) / 100; }
    o.wide = mark.size * k; o.box = [w, h];
    o.rest = function (runs) { path.setAttribute('d', runs.map(function (r) { return 'M' + (r.dot ? [r[0], r[0]] : r).map(function (p) { return at(p[0], SIDE) + ' ' + at(p[1], ABOVE); }).join('L'); }).join('')); };
    m = global.SkriblInkMist.of(c, mark.strokes.map(function (s) { var p = []; for (var i = 0; i < s.length; i += 3) p.push([SIDE + s[i] * k, ABOVE + s[i + 1] * k]); return p; }), o);
    m.at(0);
    title.appendChild(c);
    return { long: m.long, at: m.at, end: function () { c.remove(); } };
  }

  global.SkriblInkMist = { of: of, over: over };
})(window);
