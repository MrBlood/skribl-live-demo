/* A BLOOB, WATCHED: a drawing's words written out again from what its post keeps of them (lib/bloob.js writing; skribl/bloobs.py checks it), for
 * whoever has no lettering file, and never sees the hand it was written in but for the letters it used. Nothing here knows of the Pad, of Flip or of
 * a drawing: a page can have it with no player beside it.
 *
 *   SkriblBloobWatch.lay(as, far) -> { page, cap, ink, strokes, lines, ms, tall }   the words as strokes, in the paper's own units, each with when it is written;
 *                                                                              and its lines, each with where it stands, how wide its ink is, and when. `far`: how
 *                                                                              far apart two points of a line may be, in capitals, and then no more of them
 *                                                                              than its shape asks for (0.035, and all there are, where none is said)
 *   SkriblBloobWatch.played(laid, size, more) -> those words as a drawing a player plays (skribl/static/inlineplayer.js), on a paper `size` [w, h]; `more`, what
 *                                                                else its page has: its ground, its song
 *   SkriblBloobWatch.front(as) -> as            the words as they stand where they are in front: as far up as leaves the foot of their paper free, where there is room
 *                                                                over them, for a card's own button and their maker's name stand there (their own paper leaves it: lib/bloob.js)
 *   SkriblBloobWatch.picture(page, wide, draw) -> a canvas, `wide` px, of what `draw(context)` puts down in the paper's own units, which answers how far down the last of it
 *                                                                goes. What goes on into the foot fades as it does: what a card says is on no word of it, and it is plain there is more
 *   SkriblBloobWatch.spot(as, text, from, to) -> [{ x, y, wide }, ...]   where the ink of some of the words' letters is, a piece for each line it is on, in
 *                                                                the paper's own units, y its baseline
 *   SkriblBloobWatch.paint(context, laid, from, to, top, foot)   what is written between two moments, in ms (to: Infinity, all of it), of what lies
 *                                                                between two heights of the paper (none said: all of it)
 *   SkriblBloobWatch.on(box, { text, as }, o) -> { fit(), off() }   the words on a paper: `box` lies over it and is its size, and the paper's own colour
 *                                                                shows through. As many as it holds, and the rest under its foot, to scroll to.
 *                                                                Without `as` they are there to read in plain letters, in `o.ink`; `o.wears`,
 *                                                                all of them in that one ink
 */
(function () {
  'use strict';
  var doc = document, FACE = 'system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", sans-serif', CAP = 0.7, BREATH = 320, TILE = 340;
  var UP = 1.48, DOWN = 0.77, EDGE = 0.08, FOOT = 0.18;      // (a line's room over its baseline and under it, in capitals; and a paper's margin and its foot, shares of its width: lib/bloob.js's own)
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
  // ...and none that says nothing: a hand's letter is some sixty points, and where the line runs straight on and as wide, a few say it all. `off`: how
  // far from its line one that is left out may lie. NO MORE THAN 24 IN A ROW (each is asked about all between: a pen held still for ten thousand
  // points would hold the page up with it). skribl/bloobink.py does all of this again on the server, point for point (its RUN).
  function fewer(pts, far, off) {
    var out = [pts[0]], i = 0, n = pts.length - 1;
    while (i < n) {
      for (var j = i + 1; j < n && j - i < 24 && says(i, j + 1); j++);
      out.push(pts[j]); i = j;
    }
    function says(i, j) {
      var a = pts[i], b = pts[j], x = b.x - a.x, y = b.y - a.y, d = Math.hypot(x, y);
      if (d > far) return false;
      for (var k = i + 1; k < j; k++) {
        var p = pts[k], u = p.x - a.x, v = p.y - a.y, f = d ? (u * x + v * y) / (d * d) : 0;
        if (f < 0 || f > 1 || Math.abs(u * y - v * x) > off * (d || 1) || Math.hypot(u, v) > d + off || Math.abs(a.w + (b.w - a.w) * f - p.w) > .04) return false;
      }
      return true;
    }
    return out;
  }
  function lay(as, far) {
    var cap = as.cap, step = Math.max(1.2, cap * (far || .035)), all = [], lines = [], T0 = 0, H = as.page[1];
    // Each letter once: its lines, from its own start and its own baseline.
    var letters = as.letters.map(function (one) {
      var end = 0, made = one.map(function (l) {
        var x = 0, y = 0, t = 0, w = 0, pts = [];
        for (var i = 1; i + 3 < l.length; i += 4) { x += l[i]; y += l[i + 1]; t += l[i + 2]; w += l[i + 3]; pts.push({ x: x / 1000 * cap, y: -y / 1000 * cap, t: t, w: w / 100 }); end = Math.max(end, t); }
        if (far) pts = fewer(pts, far * cap, .002 * cap);
        if (!pts[1]) pts.push(pts[0]);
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
      var end = (r.type || []).reduce(function (m, q) { return Math.max(m, (q[1] + q[2]) / 1000 * cap); }, 0);
      here.forEach(function (s) { s.pts.forEach(function (p) { end = Math.max(end, p.x - r.x); }); });
      lines.push({ at: r.at, x: r.x, y: r.y, wide: end, from: T0, to: T0 + ms, type: r.type || [] });
      T0 += ms + (ms ? BREATH : 0);
    });
    // (The room over the first line is the room under the last.)
    var first = lines[0], last = lines[lines.length - 1];
    return { page: as.page, cap: cap, ink: as.pens[0] && as.pens[0][0], strokes: all, lines: lines, ms: T0, free: as.free || 0, tall: Math.max(H, last.y + DOWN * cap + Math.max(as.free || 0, first.y - UP * cap)) };
  }
  function front(as) {
    var cap = as.cap, n = as.lines.length, up = n ? Math.min(as.lines[0].y - UP * cap - EDGE * as.page[0], as.lines[n - 1].y + DOWN * cap + FOOT * as.page[0] - as.page[1]) : 0;
    as = up > 0 ? Object.assign({}, as, { lines: as.lines.map(function (r) { return Object.assign({}, r, { y: r.y - up }); }) }) : as;
    // (Longer than their paper, they go up it as they are written, and leave its foot free all the way: what rises there at their end is on no word.)
    return n && as.lines[n - 1].y + DOWN * cap + FOOT * as.page[0] > as.page[1] + 1 ? Object.assign({}, as, { free: FOOT * as.page[0] }) : as;
  }
  function picture(page, wide, draw) {
    var c = doc.createElement('canvas'), x = c.getContext('2d'), w = page[0], h = page[1], g;
    c.width = wide; c.height = Math.round(wide * h / w); x.scale(wide / w, wide / w);
    if (draw(x) <= h - FOOT * w + 2) return c;
    g = x.createLinearGradient(0, h - (FOOT + .12) * w, 0, h - (FOOT - .02) * w); g.addColorStop(0, 'rgba(0, 0, 0, 0)'); g.addColorStop(1, 'rgb(0, 0, 0)');
    x.globalCompositeOperation = 'destination-out'; x.fillStyle = g; x.fillRect(0, h - (FOOT + .12) * w, w, (FOOT + .12) * w);
    return c;
  }
  function played(L, size, more) {
    var S = [];
    L.strokes.forEach(function (s) { s.pts.forEach(function (p, i) { S.push({ x: p.x, y: p.y, t: p.t, color: s.color, size: p.size, start: !i }); }); });
    return { version: 2, playbackMode: 'replay', pauseMode: 'keep', playSpeed: 1, canvasSize: { cssWidth: size[0], cssHeight: size[1] }, frames: [Object.assign({ strokes: S }, more)] };
  }
  // (A line's letters are kept in the order of its text, a space none of them, and what no style has a letter for a run of its own: told apart by where each stands.)
  function spot(as, text, from, to) {
    var out = [], pen = as.pens.reduce(function (m, p) { return Math.max(m, (p[1] + p[2]) / 2); }, 0);
    as.lines.forEach(function (r) {
      var s = text.slice(r.at[0], r.at[1]), run = (r.type || []).map(function (q) { return { x: q[1], n: q[0].length, l: 0, r: q[2] }; }), a = Infinity, b = -Infinity, c = 0, i;
      for (i = 0; i < r.put.length; i += 3) {
        var one = { x: r.put[i + 1], n: 1, l: Infinity, r: -Infinity };
        as.letters[r.put[i]].forEach(function (l) { for (var k = 1, x = 0; k < l.length; k += 4) { x += l[k]; one.l = Math.min(one.l, x); one.r = Math.max(one.r, x); } });
        run.push(one);
      }
      run.sort(function (p, q) { return p.x - q.x; }).forEach(function (q) {
        while (/\s/.test(s[c] || '')) c++;
        if (r.at[0] + c < to && r.at[0] + c + q.n > from) { a = Math.min(a, q.x + q.l); b = Math.max(b, q.x + q.r); }
        c += q.n;
      });
      if (b > a) out.push({ x: r.x + a / 1000 * as.cap - pen, y: r.y, wide: (b - a) / 1000 * as.cap + 2 * pen });
    });
    return out;
  }
  function paint(c, laid, from, to, top, foot) {
    var cap = laid.cap;
    function out(y) { return top != null && (y + cap < top || y - 1.6 * cap > foot); }
    c.lineCap = c.lineJoin = 'round';
    laid.lines.forEach(function (r) {
      if (r.from < from || r.from > to || out(r.y)) return;
      r.type.forEach(function (q) { c.font = '400 ' + cap / CAP + 'px ' + FACE; c.fillStyle = laid.ink; c.fillText(q[0], r.x + q[1] / 1000 * cap, r.y, q[2] / 1000 * cap + 0.5); });
    });
    laid.strokes.forEach(function (s) {
      var p = s.pts;
      if (p[p.length - 1].t < from || p[0].t > to || out(s.y)) return;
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

  function el(tag, cls, into) { var e = doc.createElement(tag); e.className = cls; into.appendChild(e); return e; }
  function on(box, words, o) {
    var laid = words.as ? lay(words.as) : null, tiles = {}, k = 0, wears = o && o.wears;
    if (laid && wears) { laid.ink = wears; laid.strokes.forEach(function (s) { s.color = wears; }); }
    box.textContent = '';
    var view = el('div', 'bw-view', box), page = el('div', 'bw-page', view), said = el('p', laid ? 'bw-said' : 'bw-plain', page);
    said.textContent = words.text;      // (the words themselves, for whoever hears them)
    if (!laid && o && (wears || o.ink)) said.style.color = wears || o.ink;
    // The ink, in canvases only as many as can be seen and a little over: a song's is longer than a phone lets one canvas be.
    function draw() {
      if (!laid || !k) return;
      var d = Math.min(3, window.devicePixelRatio || 1), th = TILE / k, top = view.scrollTop / k, seen = view.clientHeight / k, here = {}, i;
      for (i = Math.max(0, Math.floor((top - seen / 2) / th)); i * th < Math.min(laid.tall, top + seen * 1.5); i++) here[i] = 1;
      Object.keys(tiles).forEach(function (j) { if (!here[j]) { tiles[j].remove(); delete tiles[j]; } });
      Object.keys(here).forEach(function (j) {
        if (tiles[j]) return;
        // (The last one ends where the paper does, or what hung under its foot would be there to scroll to.)
        var t = tiles[j] = el('canvas', 'bw-tile', page), c = t.getContext('2d'), y = j * th, high = Math.max(1, Math.min(TILE, Math.floor(laid.tall * k - j * TILE)));
        t.setAttribute('aria-hidden', 'true');
        t.width = Math.round(laid.page[0] * k * d); t.height = Math.round(high * d);
        t.style.cssText = 'top:' + j * TILE + 'px;width:' + laid.page[0] * k + 'px;height:' + high + 'px';
        c.setTransform(d * k, 0, 0, d * k, 0, -y * d * k);
        paint(c, laid, 0, Infinity, y, y + th);
      });
    }
    function fit() {      // the paper has a size, or another
      var w = box.clientWidth;
      if (!laid || !w || w / laid.page[0] === k) return;
      k = w / laid.page[0];
      Object.keys(tiles).forEach(function (j) { tiles[j].remove(); delete tiles[j]; });
      page.style.height = laid.tall > laid.page[1] + .5 ? laid.tall * k + 'px' : '100%';      // (all of it on its paper: nothing to push, whatever a half pixel says)
      draw();
    }
    view.addEventListener('scroll', draw, { passive: true });
    var watch = window.ResizeObserver ? new ResizeObserver(fit) : null;
    if (watch) watch.observe(box);
    fit();
    return { fit: fit, off: function () { if (watch) watch.disconnect(); box.textContent = ''; } };
  }
  window.SkriblBloobWatch = { lay: lay, front: front, picture: picture, played: played, spot: spot, paint: paint, on: on };
})();
