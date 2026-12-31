/* A PAPER PICKED, AND THE PAGE TURNS TO IT (Dec 30, on the page the owner pressed: "The empty Pad"; DECISIONS.md, "A paper with nothing on it").
 * The one it was on is taken by its corner and turned over, up and away, and the one that was picked is under it. Only ever an empty paper: nothing is drawn on it.
 *
 * lib/paperpick.js brings it as the papers come up, and asks it once one is picked. The paper itself has changed by then, at once and as it always did (the draw
 * drawer's own swatch): this is a sheet laid over it in the same breath, taken off. So nothing waits for it, a line begun on the way finds the paper there, and where it cannot turn
 * (a paper with a grain or the grid on it, one not all in the window, the same one picked, a browser that has no rounded sheet to draw) the paper simply changes.
 *
 *   SkriblPaperTurn.onto(el, hint, change)     change() is called, and `el`, the paper, is turned from what it was to what it is; the words in `hint` go with it
 *   SkriblPaperTurn.off(el, colour, words)     a sheet of `colour` on `el`, turned over and away. `words` { d, x, y, k, wide, ink }: a path still on it */
(function (global) {
  'use strict';
  var doc = global.document, MS = 720, now = null;

  function lum(c) { return (0.2126 * Math.pow(c[0] / 255, 2.2) + 0.7152 * Math.pow(c[1] / 255, 2.2) + 0.0722 * Math.pow(c[2] / 255, 2.2)); }
  function css(a, b, k) { return 'rgb(' + a.map(function (v, i) { return Math.round(v + (b[i] - v) * k); }).join(',') + ')'; }

  function off(el, colour, words) {
    if (now) now.end();
    var f = el.getBoundingClientRect(), D = Math.min(2, global.devicePixelRatio || 1), W = f.width, H = f.height, R = parseFloat(global.getComputedStyle(el).borderTopLeftRadius) || 0;
    var c = doc.createElement('canvas'), g, raf = 0, me, light = lum(colour) > 0.3, TAN = [141, 127, 99], PALE = [185, 176, 221];
    var back = light ? [0.17, TAN] : [0.2, PALE], edge = light ? 'rgb(156,146,124)' : 'rgb(143,136,171)', rim = light ? 'rgba(0,0,0,.22)' : 'rgba(255,255,255,.18)', hair = 1 / D;      // (the paper's own edge: styles.css .canvas-wrap, flip.css #pad)
    c.className = 'paper-turn'; c.setAttribute('aria-hidden', 'true');
    c.width = Math.round(global.innerWidth * D); c.height = Math.round(global.innerHeight * D);
    g = c.getContext('2d');
    if (!g || !g.roundRect) return;
    function sheet(by) { by = by || 0; g.beginPath(); g.roundRect(by, by, W - 2 * by, H - 2 * by, R - by); }
    // One side of the line it is folded along: `m` on it, `n` the way its corner came from.
    function half(m, n) {
      var L = 4 * (W + H), t = [-n[1], n[0]];
      g.beginPath();
      [[-L, 0], [L, 0], [L, -L], [-L, -L]].forEach(function (q, i) { g[i ? 'lineTo' : 'moveTo'](m[0] + t[0] * q[0] + n[0] * q[1], m[1] + t[1] * q[0] + n[1] * q[1]); });
      g.closePath(); g.clip();
    }
    function flat() {
      sheet(); g.fillStyle = css(colour, colour, 0); g.fill();
      sheet(hair / 2); g.strokeStyle = rim; g.lineWidth = hair; g.stroke();
      if (!words) return;
      g.save(); g.translate(words.x, words.y); g.scale(words.k, words.k); g.strokeStyle = words.ink; g.lineWidth = words.wide; g.lineCap = g.lineJoin = 'round'; g.stroke(new global.Path2D(words.d)); g.restore();
    }
    /* The sheet with its corner taken to P (none: whole, as it lies). */
    function draw(P) {
      g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, c.width, c.height); g.setTransform(D, 0, 0, D, f.left * D, f.top * D);
      if (!P) { flat(); return; }
      var d = [W - P[0], H - P[1]], l = Math.hypot(d[0], d[1]) || 1, n = [d[0] / l, d[1] / l], m = [(W + P[0]) / 2, (H + P[1]) / 2], k = n[0] * m[0] + n[1] * m[1], shade, L = 2 * (W + H);
      g.save(); half(m, n); flat(); g.restore();
      shade = g.createLinearGradient(m[0], m[1], P[0], P[1]);
      var b = colour.map(function (v, i) { return v + (back[1][i] - v) * back[0]; });
      shade.addColorStop(0, css(b, light ? [95, 84, 64] : [0, 0, 0], 0.2)); shade.addColorStop(0.3, css(b, b, 0)); shade.addColorStop(1, css(b, [255, 255, 255], light ? 0.5 : 0.12));
      // What has come away, its back to us: the sheet again, folded over the line.
      g.save(); half(m, n);
      g.save(); g.transform(1 - 2 * n[0] * n[0], -2 * n[0] * n[1], -2 * n[0] * n[1], 1 - 2 * n[1] * n[1], 2 * k * n[0], 2 * k * n[1]); sheet(); g.restore();
      g.fillStyle = shade; g.fill(); g.strokeStyle = edge; g.lineWidth = 1.6; g.stroke(); g.restore();
      g.save(); sheet(); g.clip(); g.beginPath(); g.moveTo(m[0] + n[1] * L, m[1] - n[0] * L); g.lineTo(m[0] - n[1] * L, m[1] + n[0] * L); g.strokeStyle = edge; g.lineWidth = 1; g.stroke(); g.restore();
    }
    function end() { global.cancelAnimationFrame(raf); c.remove(); doc.removeEventListener('pointerdown', end, true); global.removeEventListener('resize', end); if (now === me) now = null; }
    me = now = { end: end };
    doc.body.appendChild(c);
    // (Where it is laid is measured, never taken for the window's own corner: on a computer the page stands in from it, and so does what is fixed in it.)
    var o = c.getBoundingClientRect();
    f = { left: f.left - o.left, top: f.top - o.top };
    draw(null);
    // Somebody begins, on the way: it is over.
    doc.addEventListener('pointerdown', end, true); global.addEventListener('resize', end);
    var a = [W - 0.5, H - 0.5], b = [W * 0.2, H * 0.72], z = [-1.3 * W, -1.1 * H], t0 = 0;
    raf = global.requestAnimationFrame(function step(t) {
      t0 = t0 || t;
      var q = Math.min(1, (t - t0) / MS), e = q < 0.5 ? 4 * q * q * q : 1 - Math.pow(2 - 2 * q, 3) / 2;
      if (q >= 1) { end(); return; }
      draw([0, 1].map(function (i) { return (1 - e) * (1 - e) * a[i] + 2 * e * (1 - e) * b[i] + e * e * z[i]; }));
      raf = global.requestAnimationFrame(step);
    });
  }

  function ground(el) { return (global.getComputedStyle(el).backgroundColor.match(/[\d.]+/g) || []).map(Number); }
  function plain(el) {
    var r = el.getBoundingClientRect(), grid = doc.getElementById('gridBtn');
    return r.top >= 0 && r.bottom <= global.innerHeight && !(grid && (grid.classList.contains('active') || grid.getAttribute('aria-checked') === 'true'))
      && ![].some.call(doc.querySelectorAll('.grain-layer'), function (e) { return e.getClientRects().length > 0; });
  }
  function onto(el, hint, change) {
    var was = ground(el), can = was.length >= 3 && plain(el), svg = hint.querySelector('.canvas-empty-hand'), words = null, p, r, s;
    if (can && svg && svg.getAttribute('data-state') === 'done') {      // (the words, where they are still on it, go with the sheet)
      p = svg.firstElementChild; r = el.getBoundingClientRect(); s = svg.getBoundingClientRect();
      if (s.width) words = { d: p.getAttribute('d'), x: s.left - r.left, y: s.top - r.top, k: s.width / svg.viewBox.baseVal.width, wide: +p.getAttribute('stroke-width'), ink: global.getComputedStyle(svg).color };
    }
    change();      // (first, whatever becomes of the sheet)
    if (can && ground(el).join() !== was.join()) off(el, was.slice(0, 3), words);
  }

  global.SkriblPaperTurn = { onto: onto, off: off };
})(window);
