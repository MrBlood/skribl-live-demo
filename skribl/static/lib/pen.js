/* THE PEN, one of the ways a drawing's words can come once its maker's name is touched (FUTURE.md 6az; the owner's yes of Dec 28). The pen that signed it is
 * taken up again: it runs back along the line under the name, crosses the paper as the drawing steps back, and writes the words, stroke by stroke, about as
 * fast as they are read; and it goes home, and draws the line under the name again, which is where to touch to go back. Touched again they run back into it,
 * the last first, and it all goes the way it came.
 *
 * IT IS THE PAD'S OWN NIB (lib/penswoosh.js), its tip in the words' ink. It lies over the paper and over the name, so it is an element of its own, inside the
 * name's button (`o.name`); where there is none, in a small picture, it is painted with the rest.
 *
 * lib/inklift.js runs it (its clock, turning round on the way, its landing); nothing here knows of a page or a post.
 */
(function (global) {
  'use strict';
  var I = global.SkriblInkLift && global.SkriblInkLift.own, W = global.SkriblBloobWatch, doc = global.document;
  if (!I || !W) return;
  var mix = I.mix, part = I.part, smooth = I.smooth, PI = Math.PI;
  var LAB = global.SKRIBL_PEN = global.SKRIBL_PEN || {};      // (the lab's: which look, and how quick)
  // In ms: how long it takes to be taken up, to run back along the line, to cross; to go home, to draw the line, to be put down. A letter, about as long as it
  // takes to read one; and the least and the most that all of them take.
  var UP = 90, BACK = 190, CROSS = 760, HOME = 430, LINE = 230, DOWN = 130, LETTER = 45, LEAST = 1300, MOST = 9000;
  var ROOM = 72;      // (the nib's own little canvas, in px, its tip in the middle)

  function hyp(a, b) { return Math.hypot(a.x - b.x, a.y - b.y); }

  /* THE HAND'S OWN TIME: every line of the writing with when it is written, and between two of them the way through the air. In the words' own units and ms. */
  function hand(L, wrote, top, foot, unit) {
    var all = [], T = 0, last = null;
    L.lines.forEach(function (r, n) {
      if (r.y < top - 0.2 * L.cap || r.y - 1.2 * L.cap > foot || r.from > wrote) return;
      var S = L.strokes.filter(function (s) { return s.y === r.y && s.pts[0].t <= wrote; }).map(function (s) { var p = s.pts, k = p.length; while (k > 1 && p[k - 1].t > wrote) k--; return { s: s, pts: k === p.length ? p : p.slice(0, k), line: n, x: p[0].x }; });
      r.type.forEach(function (q) {      // (what no hand here has a letter for is passed over by the pen, and is there as it has been)
        var x = r.x + q[1] / 1000 * L.cap, w = q[2] / 1000 * L.cap, y = r.y - 0.34 * L.cap, i = 0;
        while (i < S.length && S[i].x < x) i++;
        S.splice(i, 0, { type: q, pts: [{ x: x, y: y, t: 0, size: 0 }, { x: x + w, y: y, t: 60 * q[0].length, size: 0 }], line: n, x: x });
      });
      S.forEach(function (m) {
        var p = m.pts, a = p[0], b = p[p.length - 1], d = last ? hyp(last, a) / unit : 0, gap = m.s && last && last.s && last.line === n ? Math.max(0, a.t - last.t) : 0;
        if (last) { m.air = { from: last, a: T }; T += Math.max(Math.min(gap, 190), 16 + 1.15 * Math.pow(d, 0.86)); m.air.b = T; }
        m.a = T; T += Math.max(b.t - a.t, 12); m.b = T;
        last = { x: b.x, y: b.y, t: b.t, s: m.s, line: n };
        all.push(m);
      });
    });
    all.ms = T; all.end = last;
    return all;
  }

  // Where it is on one of its lines at a moment of the hand's.
  function on(m, t) {
    var p = m.pts, k = p.length - 1, at = p[0].t + (p[k].t - p[0].t) * part(t, m.a, m.b), i = 0, j = k, c, f;
    if (!k) return { x: p[0].x, y: p[0].y, i: 0 };
    while (j - i > 1) { c = (i + j) >> 1; if (p[c].t <= at) i = c; else j = c; }
    f = part(at, p[i].t, p[j].t);
    return { x: mix(p[i].x, p[j].x, f), y: mix(p[i].y, p[j].y, f), i: i };
  }
  // A small hop from one letter to the next; and a long way through the air, leaving and coming down the way it is going (`u`, `v`: where it leans to, at each end).
  function hop(a, b, q, high) { var e = smooth(q), h = Math.min(high, 0.3 * hyp(a, b)); return { x: mix(a.x, b.x, e), y: mix(a.y, b.y, e) - h * Math.sin(PI * e), up: 4 * q * (1 - q) }; }
  function fly(a, u, v, b, q) {
    var e = smooth(q), r = 1 - e, k = [r * r * r, 3 * r * r * e, 3 * r * e * e, e * e * e];
    return { x: k[0] * a.x + k[1] * u.x + k[2] * v.x + k[3] * b.x, y: k[0] * a.y + k[1] * u.y + k[2] * v.y + k[3] * b.y, up: smooth(part(q, 0, 0.3)) * (1 - smooth(part(q, 0.72, 1))) };
  }
  // How long a line is by each of its points; and where a share of it is.
  function along(pts) { var l = 0, out = [0]; for (var i = 1; i < pts.length; i++) out.push(l += hyp(pts[i], pts[i - 1])); return out; }
  function share(pts, far, k) {
    var to = far[far.length - 1] * k, i = 1;
    while (i < pts.length - 1 && far[i] < to) i++;
    var f = part(to, far[i - 1], far[i] || 1);
    return { x: mix(pts[i - 1].x, pts[i].x, f), y: mix(pts[i - 1].y, pts[i].y, f), up: 0 };
  }

  /* The line under a name: the last of its strokes, which is several where it swells. */
  function under(name) {
    var i = name.length - 1, pts;
    if (i < 0) return null;
    pts = name[i].pts;
    while (i > 0 && name[i].pts.length && name[i - 1].pts.length && hyp(name[i - 1].pts[name[i - 1].pts.length - 1], name[i].pts[0]) < 0.6 * (name[i].pts[0].size || 4)) { i--; pts = name[i].pts.concat(pts); }
    pts = pts.slice(); pts.n = name.length - i;
    if (pts[0].x > pts[pts.length - 1].x) pts.reverse();
    return pts;
  }

  /* ---- The nib: its tip at 0, 0; lib/penswoosh.js's own, in units of its 50 px button ---- */
  var BODY = 'M -3.9 -7 L 3.9 -7 L 5.3 0.8 C 4.6 5.4 2.3 9.8 0 14.4 C -2.3 9.8 -4.6 5.4 -5.3 0.8 Z', COLLAR = 'M -4.4 -10.6 L 4.4 -10.6 L 4.4 -8.3 L -4.4 -8.3 Z', TIP = 14.4, body = null, whole_ = null;
  function nib(c, turn, big, ink, dark) {
    var edge = dark ? '#17131f' : '#fffdf9';
    if (!body) { body = new global.Path2D(BODY); whole_ = new global.Path2D(BODY + COLLAR); }
    c.rotate(PI / 4 + turn); c.scale(big, big); c.translate(0, -TIP);
    c.lineJoin = 'round'; c.lineCap = 'round';
    c.lineWidth = 2.7; c.strokeStyle = edge; c.stroke(whole_);
    c.fillStyle = dark ? '#d9ccff' : '#3b2696'; c.fill(whole_);
    c.save(); c.clip(body); c.fillStyle = ink; c.fillRect(-6, 7.4, 12, 9); c.restore();
    c.strokeStyle = c.fillStyle = dark ? '#6d4cf0' : '#b9a6ff'; c.lineWidth = 1.25;
    c.beginPath(); c.moveTo(0, 2.6); c.lineTo(0, 9.4); c.stroke();
    c.beginPath(); c.arc(0, 1.6, 1.75, 0, 7); c.fill();
  }

  function dress(o, stage, w, h) {
    var L = o.words, w0 = o.size[0], h0 = o.size[1], V = o.top || 0, z = w / w0, wide = o.box ? o.box.clientWidth : o.wide, real = w0 / wide, u = 1 / real, dark = I.night(I.rgba(o.ground));
    var H = hand(L, o.wrote, V, V + h0, real), name = o.source ? o.source(o.size) : [], line = under(name), letters = 0, end, start, first, last, far;
    H.forEach(function (m) { letters += m.type ? m.type[0].length : 0.62; });
    if (!line) line = [{ x: w0 * 0.84, y: h0 * 0.93 }, { x: w0 * 0.94, y: h0 * 0.925 }];
    far = along(line); start = line[0]; end = line[line.length - 1];
    first = H.length ? { x: H[0].pts[0].x, y: H[0].pts[0].y - V } : start; last = H.length ? { x: H.end.x, y: H.end.y - V } : start;

    // WHEN: each part of it from here to there, a share of all of it.
    var writes = H.length ? Math.max(LEAST, Math.min(MOST, (LAB.letter || LETTER) * letters)) : 0, ms = [UP, BACK, CROSS, writes, HOME, LINE, DOWN], all = 0, at = [0];
    ms.forEach(function (v) { at.push(all += v); });
    at = at.map(function (v) { return v / all; });

    var trace = global.SkriblInkLift.breath(o.picture, o.size, o.ground, w), was, done = I.canvas(w, h), out, d = done.getContext('2d'), had = -1, c, dpr = Math.min(3, global.devicePixelRatio || 1);
    trace.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;max-width:none;max-height:none;transform:none;opacity:0';
    stage.appendChild(trace);
    was = I.canvas(w, h, stage); I.lay(was.getContext('2d'), o.picture, w, h);
    out = I.canvas(w, h, stage); c = out.getContext('2d');

    /* ---- The words, as far as they have been written ---- */
    // The lines of writing that are whole are painted once; the one that is being written, at every moment.
    function whole(n) {
      if (n === had) return;
      if (n < had || had < 0) { d.setTransform(1, 0, 0, 1, 0, 0); d.clearRect(0, 0, w, h); had = 0; }
      d.setTransform(z, 0, 0, z, 0, -V * z);
      for (; had < n; had++) { var r = L.lines[had]; W.paint(d, { cap: L.cap, ink: L.ink, lines: [r], strokes: L.strokes.filter(function (s) { return s.y === r.y; }) }, 0, o.wrote, V, V + h0); }
    }
    function ink(m, q) {
      var p = m.pts, i, r;
      if (m.type) {
        r = L.lines[m.line];
        c.save(); c.beginPath(); c.rect(m.x - L.cap, p[0].y - 2 * L.cap, q.x - m.x + L.cap, 4 * L.cap); c.clip();
        W.paint(c, { cap: L.cap, ink: L.ink, lines: [{ y: r.y, x: r.x, from: 0, type: [m.type] }], strokes: [] }, 0, Infinity); c.restore();
        return;
      }
      c.strokeStyle = m.s.color; c.lineCap = c.lineJoin = 'round';
      if (m.s.even) { c.lineWidth = p[0].size; c.beginPath(); c.moveTo(p[0].x, p[0].y); for (i = 1; i <= q.i; i++) c.lineTo(p[i].x, p[i].y); c.lineTo(q.x + 0.01, q.y); c.stroke(); return; }
      for (i = 1; i <= q.i; i++) { c.lineWidth = p[i].size; c.beginPath(); c.moveTo(p[i - 1].x, p[i - 1].y); c.lineTo(p[i].x + 0.01, p[i].y); c.stroke(); }
      c.lineWidth = p[Math.min(p.length - 1, q.i + 1)].size; c.beginPath(); c.moveTo(p[q.i].x, p[q.i].y); c.lineTo(q.x + 0.01, q.y); c.stroke();
    }

    /* ---- The pen, over the paper and the name on it ---- */
    var it = null, ic, lean = 0, past = null, big = 1.12 * Math.max(1, Math.min(1.45, wide / 400)), strokes = null;
    if (o.name) {
      it = doc.createElement('canvas'); it.className = 'skribl-pen'; it.setAttribute('aria-hidden', 'true');
      it.width = it.height = Math.round(ROOM * big * dpr);
      it.style.cssText = 'position:absolute;left:0;top:0;width:' + ROOM * big + 'px;height:' + ROOM * big + 'px;max-width:none;pointer-events:none;will-change:transform';
      ic = it.getContext('2d'); o.name.appendChild(it);
      // The line under the name, and the wider one of its ground that it lies on: each as much of it as the pen has left there.
      strokes = [].slice.call(o.name.querySelectorAll('svg > path')).slice(-line.n).map(function (e, i, a) { var l = e.getTotalLength(); return { e: e, edge: o.name.querySelectorAll('.edge > path')[o.name.querySelectorAll('.edge > path').length - a.length + i], l: l }; });
      var sum = strokes.reduce(function (a, s) { return a + s.l; }, 0), run = 0;
      strokes.forEach(function (s) { s.from = run / sum; run += s.l; s.to = run / sum; });
    }
    function lined(k) {      // how much of the line under the name there is
      if (strokes) strokes.forEach(function (s) {
        var q = part(k, s.from, s.to);
        [s.e, s.edge].forEach(function (e) { if (!e) return; e.style.strokeDasharray = q >= 1 ? '' : s.l * q + ' ' + (s.l + 40); e.style.visibility = q <= 0 ? 'hidden' : ''; });
      });
    }
    function pen(p, a, col) {
      var x = p.x * u, y = p.y * u, dx = past ? x - past : 0, s = 1 + 0.14 * p.up, g = it ? ic : c;
      past = x;
      lean += (Math.max(-1, Math.min(1, dx / 9)) * 0.2 - lean) * 0.16;
      if (it) {
        var R = ROOM * big, f = o.box.getBoundingClientRect(), b = o.name.getBoundingClientRect();
        it.style.opacity = a.toFixed(3);
        it.style.transform = 'translate(' + (f.left - b.left + x - R / 2).toFixed(2) + 'px,' + (f.top - b.top + y - R / 2).toFixed(2) + 'px)';
        if (a <= 0) return;
        g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, it.width, it.height); g.setTransform(dpr, 0, 0, dpr, it.width / 2, it.width / 2);
      } else { if (a <= 0) return; g.save(); g.setTransform(w / wide, 0, 0, w / wide, x * w / wide, y * w / wide); g.globalAlpha = a; }
      g.save(); g.translate(1.6 * p.up, -7 * p.up); nib(g, 0.1 + lean, big * s * (0.72 + 0.28 * a), col, dark); g.restore();
      if (!it) g.restore();
    }

    var violet = name.length ? name[0].color : dark ? '#d9ccff' : '#5d3ce0', black = L.ink || '#1f1b2e';
    // (It leaves the line the way it ran along it, and comes to the first letter from over it; and comes home to the line's beginning, on its way along it.)
    var reach = Math.min(0.32 * w0, 0.5 * hyp(start, first)), out1 = { x: start.x - 0.5 * reach, y: start.y + 0.02 * h0 }, in1 = { x: first.x + 0.55 * reach, y: Math.max(0.03 * h0, first.y - 0.6 * reach) };
    var far2 = Math.min(0.3 * w0, 0.5 * hyp(last, start)), out2 = { x: last.x + 0.35 * far2, y: Math.max(0.03 * h0, last.y - 0.35 * far2) }, in2 = { x: start.x - 0.6 * far2, y: start.y - 0.12 * far2 };
    return { all: [was, trace, done, out].concat(it || []), empty: false, ms: all, stir: 0.62 * at[3],
      put: function (s) {
        var q, t, m, p, i, n, g = part(s, at[1], at[3]);
        was.style.opacity = (1 - smooth(part(g, 0.04, 0.8))).toFixed(3);
        trace.style.opacity = (trace.alpha * smooth(part(g, 0, 0.7))).toFixed(4);
        c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, w, h);
        if (s < at[3]) {      // taken up, back along its line, and across
          whole(0);
          q = smooth(part(s, at[1], at[2])); lined(1 - q);
          p = s < at[2] ? share(line, far, 1 - q) : fly(start, out1, in1, first, part(s, at[2], at[3]));
          return pen(p, part(s, 0, at[1]), part(s, at[2], at[3]) > 0.7 ? black : violet);
        }
        if (s < at[4] && H.length) {      // writing
          lined(0);
          q = part(s, at[3], at[4]); t = H.ms * mix(q, smooth(q), 0.22);
          for (n = 0; n < H.length - 1 && H[n].b <= t; n++) { /* (those that are written) */ }
          m = H[n]; whole(m.line);
          c.drawImage(done, 0, 0);
          c.setTransform(z, 0, 0, z, 0, -V * z);
          for (i = n - 1; i >= 0 && H[i].line === m.line; i--) { /* (back to where its line begins) */ }
          for (i++; i < n; i++) ink(H[i], on(H[i], H[i].b));
          if (t >= m.a) { q = on(m, t); ink(m, q); p = { x: q.x, y: q.y - V, up: 0 }; }
          else { p = hop(m.air.from, m.pts[0], part(t, m.air.a, m.air.b), 26 * real); p.y -= V; }
          return pen(p, 1, m.s ? m.s.color : black);
        }
        // All of it is written: home, and the line under the name.
        whole(L.lines.length); c.drawImage(done, 0, 0);
        q = smooth(part(s, at[5], at[6])); lined(q);
        p = s < at[5] ? fly(last, out2, in2, start, part(s, at[4], at[5])) : share(line, far, q);
        pen(p, 1 - part(s, at[6], 1), part(s, at[4], at[5]) > 0.5 ? violet : black);
      },
      end: function () { if (it) it.remove(); lined(1); },
      rest: function () { var e = global.SkriblInkLift.breath(o.picture, o.size, o.ground, w); return e; } };
  }

  global.SkriblWays = global.SkriblWays || {};
  /* (What each of these is: lib/evening.js, at its foot.) */
  global.SkriblWays.pen = { ms: 5000, back: 0.36, stir: 0.05, ease: function (x) { return x; }, dress: dress, at: 0.62, over: function (s, y, h, paper) { return s > 0.1 ? paper : null; } };
})(window);
