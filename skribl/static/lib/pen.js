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
  var UP = 90, BACK = 190, CROSS = 760, HOME = 430, LINE = 230, DOWN = 130, LETTER = 50, LEAST = 1400, MOST = 16000;
  var ROOM = 72;      // (the nib's own little canvas, in px, its tip in the middle)

  function hyp(a, b) { return Math.hypot(a.x - b.x, a.y - b.y); }

  /* THE HAND'S OWN TIME: every line of the writing with when it is written, and between two of them the way through the air. In the words' own units, and ms. */
  function hand(L, wrote, top, foot, unit) {
    var all = [], T = 0, last = null;
    all.letters = 0;
    L.lines.forEach(function (r, n) {
      if (r.y < top - 0.2 * L.cap || r.y - 1.2 * L.cap > foot || r.from > wrote) return;
      all.letters += (r.at[1] - r.at[0]) * (r.to > r.from ? part(wrote, r.from, r.to) : 1);
      var S = L.strokes.filter(function (s) { return s.y === r.y && s.pts[0].t <= wrote; }).map(function (s) { var p = s.pts, k = p.length; while (k > 1 && p[k - 1].t > wrote) k--; return { s: s, pts: k === p.length ? p : p.slice(0, k), line: n, x: p[0].x }; });
      r.type.forEach(function (q) {      // (what no hand here has a letter for is passed over by the pen, and is there as it has been)
        var x = r.x + q[1] / 1000 * L.cap, w = q[2] / 1000 * L.cap, y = r.y - 0.34 * L.cap, i = 0;
        while (i < S.length && S[i].x < x) i++;
        S.splice(i, 0, { type: q, pts: [{ x: x, y: y, t: 0, size: 0 }, { x: x + w, y: y, t: 60 * q[0].length, size: 0 }], line: n, x: x });
      });
      S.forEach(function (m) {
        var p = m.pts, a = p[0], b = p[p.length - 1], d = last ? hyp(last, a) / unit : 0, gap = m.s && last && last.s && last.line === n ? Math.max(0, a.t - last.t) : 0;
        // (From the end of one line to the beginning of the next it takes its time, whatever the pace: `far`, in ms of the clock on the wall.)
        if (last) { m.air = { from: last }; m.gap = last.line === n ? Math.max(Math.min(gap, 190), 16 + 1.15 * Math.pow(d, 0.86)) : 0; m.far = last.line === n ? 0 : 190 + 0.4 * d; }
        m.long = Math.max(b.t - a.t, 12); T += m.long + (m.gap || 0);
        last = { x: b.x, y: b.y, t: b.t, s: m.s, line: n };
        all.push(m);
      });
    });
    // How long all of it is to take: a letter as long as it takes to read one. And when each line of it is begun and done.
    var k = Math.max(LEAST, Math.min(MOST, (LAB.letter || LETTER) * all.letters)) / (T || 1), t = 0;
    all.forEach(function (m) { if (m.air) { m.air.a = t; t += m.far || m.gap * k; m.air.b = t; } m.a = t; t += m.long * k; m.b = t; });
    all.ms = t; all.end = last;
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
  // The tip at any moment of the hand's, on a line of it or in the air between two.
  function tip(H, t, unit) {
    var i = 0, j = H.length - 1, c, m;
    while (i < j) { c = (i + j) >> 1; if (H[c].b <= t) i = c + 1; else j = c; }
    m = H[i];
    if (t >= m.a || !m.air) { c = on(m, t); return { x: c.x, y: c.y, up: 0, n: i, at: c }; }
    c = hop(m.air.from, m.pts[0], part(t, m.air.a, m.air.b), 26 * unit); c.n = i;
    return c;
  }
  /* THE NIB GOES ALONG WITH IT AND DOES NOT SHIVER: at the pace somebody reads, a letter is three or four frames, and a tip that stood on each of them exactly
     would be a blur. So it is held to the middle of where it has been and where it is going, `by` of the hand's ms either way, and a part of the way back. */
  function held(H, t, by, unit) {
    var p = tip(H, t, unit), x = 0, y = 0, u = 0, k, q, m, all = 0;
    for (k = -4; k <= 4; k++) { q = tip(H, Math.max(0, Math.min(H.ms, t + by * k / 4)), unit); m = 5 - Math.abs(k); x += q.x * m; y += q.y * m; u += q.up * m; all += m; }
    return { x: mix(x / all, p.x, 0.34), y: mix(y / all, p.y, 0.34), up: u / all, n: p.n, at: p.at };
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

  function times(H) {
    var all = 0, at = [0];
    [UP, BACK, CROSS, H.length ? H.ms : 0, HOME, LINE, DOWN].forEach(function (v) { at.push(all += v); });
    at = at.map(function (v) { return v / all; });
    at.all = all;
    return at;
  }

  // The nib on a little canvas of its own, over the name and all it stands on; `put(x, y, up, a, ink)`, its tip in px of the paper.
  function above(name, paper, wide, dark) {
    var dpr = Math.min(3, global.devicePixelRatio || 1), big = 1.12 * Math.max(1, Math.min(1.45, wide / 400)), R = ROOM * big, e = doc.createElement('canvas'), c = e.getContext('2d'), lean = 0, past = null;
    e.className = 'skribl-pen'; e.setAttribute('aria-hidden', 'true'); e.width = e.height = Math.round(R * dpr);
    e.style.cssText = 'position:absolute;left:0;top:0;width:' + R + 'px;height:' + R + 'px;max-width:none;pointer-events:none;will-change:transform';
    name.appendChild(e);
    return { e: e, put: function (x, y, up, a, ink) {
      var f = paper.getBoundingClientRect(), b = name.getBoundingClientRect(), dx = past === null ? 0 : x - past;
      past = x; lean += (Math.max(-1, Math.min(1, dx / 9)) * 0.2 - lean) * 0.16;
      e.style.opacity = a.toFixed(3);
      e.style.transform = 'translate(' + (f.left - b.left + x - R / 2).toFixed(2) + 'px,' + (f.top - b.top + y - R / 2).toFixed(2) + 'px)';
      if (a <= 0) return;
      c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, e.width, e.width); c.setTransform(dpr, 0, 0, dpr, e.width / 2, e.width / 2);
      draw(c, up, a, big, lean, ink, dark);
    } };
  }
  function draw(c, up, a, big, lean, ink, dark) {
    if (LAB.look === 'dot') { c.fillStyle = dark ? '#17131f' : '#fffdf9'; c.beginPath(); c.arc(0, 0, 6, 0, 7); c.fill(); c.fillStyle = dark ? '#b9a6ff' : '#6d4cf0'; c.beginPath(); c.arc(0, 0, 4.5, 0, 7); c.fill(); return; }
    c.save(); c.translate(1.6 * up, -7 * up); nib(c, 0.1 + lean, big * (1 + 0.14 * up) * (0.72 + 0.28 * a), ink, dark); c.restore();
  }

  var crossed = 0.1;
  function dress(o, stage, w, h) {
    var L = o.words, w0 = o.size[0], h0 = o.size[1], V = o.top || 0, z = w / w0, wide = o.box ? o.box.clientWidth : o.wide, real = w0 / wide, u = 1 / real, dark = I.night(I.rgba(o.ground));
    var H = hand(L, o.wrote, V, V + h0, real), name = o.source ? o.source(o.size) : [], line = under(name), end, start, first, last, far;
    if (!line) line = [{ x: w0 * 0.84, y: h0 * 0.93 }, { x: w0 * 0.94, y: h0 * 0.925 }];
    far = along(line); start = line[0]; end = line[line.length - 1];
    first = H.length ? { x: H[0].pts[0].x, y: H[0].pts[0].y - V } : start; last = H.length ? { x: H.end.x, y: H.end.y - V } : start;

    // WHEN: each part of it from here to there, a share of all of it. (`crossed`: from when what a name lies on is no longer the drawing.)
    var at = times(H), all = at.all, rests = null;
    crossed = mix(at[2], at[3], 0.32);

    var trace = global.SkriblInkLift.breath(o.picture, o.size, o.ground, w), was, done = I.canvas(w, h), out, d = done.getContext('2d'), had = -1, c;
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
    var it = null, strokes = null;
    if (o.name) {
      rests = o.name.querySelector('.skribl-pen'); if (rests) rests.remove();      // (it signed the name, and waits there)
      it = above(o.name, o.box, wide, dark);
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
      var x = p.x * u, y = p.y * u;
      if (it) return it.put(x, y, p.up, a, col);
      if (a <= 0) return;
      c.save(); c.setTransform(w / wide, 0, 0, w / wide, x * w / wide, y * w / wide); c.globalAlpha = a; draw(c, p.up, a, 1.12, 0, col, dark); c.restore();
    }

    var violet = name.length ? name[0].color : dark ? '#d9ccff' : '#5d3ce0', black = L.ink || '#1f1b2e';
    // (It leaves the line the way it ran along it, and comes to the first letter from over it; and comes home to the line's beginning, on its way along it.)
    var reach = Math.min(0.32 * w0, 0.5 * hyp(start, first)), out1 = { x: start.x - 0.5 * reach, y: start.y + 0.02 * h0 }, in1 = { x: first.x + 0.55 * reach, y: Math.max(0.03 * h0, first.y - 0.6 * reach) };
    var far2 = Math.min(0.3 * w0, 0.5 * hyp(last, start)), out2 = { x: last.x + 0.35 * far2, y: Math.max(0.03 * h0, last.y - 0.35 * far2) }, in2 = { x: start.x - 0.6 * far2, y: start.y - 0.12 * far2 };
    return { all: [was, trace, done, out].concat(it ? it.e : []), empty: false, ms: all, stir: mix(at[2], at[3], 0.17), from: at[2] + 0.55 * (at[3] - at[2]),
      put: function (s) {
        var q, t, m, p, i, n, g = part(s, at[1], at[3]);
        // (It steps back as the pen crosses it, and not before: taken up and laid down again, which is all of its first stir, it leaves the drawing as it is.)
        was.style.opacity = (1 - smooth(part(g, 0.34, 0.96))).toFixed(3);
        trace.style.opacity = (trace.alpha * smooth(part(g, 0.3, 0.9))).toFixed(4);
        c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, w, h);
        if (s < at[3]) {      // taken up, back along its line, and across
          whole(0);
          q = smooth(part(s, at[1], at[2])); lined(1 - q);
          p = s < at[2] ? share(line, far, 1 - q) : fly(start, out1, in1, first, part(s, at[2], at[3]));
          return pen(p, rests ? 1 : part(s, 0, at[1]), part(s, at[2], at[3]) > 0.7 ? black : violet);
        }
        if (s < at[4] && H.length) {      // writing
          lined(0);
          q = part(s, at[3], at[4]); t = H.ms * mix(q, smooth(q), 0.22);
          p = held(H, t, 75, real); n = p.n;
          m = H[n]; whole(m.line);
          c.drawImage(done, 0, 0);
          c.setTransform(z, 0, 0, z, 0, -V * z);
          for (i = n - 1; i >= 0 && H[i].line === m.line; i--) { /* (back to where its line begins) */ }
          for (i++; i < n; i++) ink(H[i], on(H[i], H[i].b));
          if (p.at) ink(m, p.at);
          p.y -= V;
          return pen(p, 1, m.s ? m.s.color : black);
        }
        // All of it is written: home, and the line under the name.
        whole(L.lines.length); c.drawImage(done, 0, 0);
        q = smooth(part(s, at[5], at[6])); lined(q);
        p = s < at[5] ? fly(last, out2, in2, start, part(s, at[4], at[5])) : share(line, far, q);
        pen(p, 1 - part(s, at[6], 1), part(s, at[4], at[5]) > 0.5 ? violet : black);
      },
      end: function () { if (it) it.e.remove(); lined(1); },
      rest: function () { var e = global.SkriblInkLift.breath(o.picture, o.size, o.ground, w); return e; } };
  }

  /* THE PEN SIGNS THE NAME, where a drawing ends: from the end of its last line to the first of the name, and along each of its strokes as they are written
     (lib/signedname.js write). `stays`: it waits there, to go on to the words; else it is put down. */
  function signs(o) {
    var dot = LAB.look === 'dot', wide = o.el.clientWidth, was = o.name.querySelector('.skribl-pen'), it, f = o.el.getBoundingClientRect(), t0 = 0, at = [], far = 0;
    if (was) was.remove();
    if (dot) return;
    it = above(o.name, o.el, wide, o.dark);
    o.all.forEach(function (e, i) { at.push(far); far += o.far[i]; });
    function where(l) { var i = at.length - 1, m, p; while (i > 0 && at[i] > l) i--; m = o.all[i].getScreenCTM(); p = o.all[i].getPointAtLength(l - at[i]).matrixTransform(m); f = o.el.getBoundingClientRect(); return { x: p.x - f.left, y: p.y - f.top }; }
    var a = o.from || { x: wide * 0.5, y: o.el.clientHeight * 0.5 }, violet = global.getComputedStyle(o.name).color;
    global.requestAnimationFrame(function go(t) {
      if (!it.e.isConnected || o.name.classList.contains('is-away')) return it.e.remove();
      t0 = t0 || t; t -= t0;
      var b = where(0), r = Math.hypot(a.x - b.x, a.y - b.y), q = part(t, 0, signs.lead), p = q < 1 ? fly(a, { x: a.x + 0.1 * (b.x - a.x), y: Math.max(4, a.y - 0.25 * r) }, { x: b.x - 0.1 * (b.x - a.x), y: Math.max(4, b.y - 0.3 * r) }, b, q) : null;
      if (!p) { p = where(far * part(t, signs.lead, signs.lead + o.ms)); p.up = 0; }
      it.put(p.x, p.y, p.up, part(t, 0, 120) * (o.stays ? 1 : 1 - part(t, signs.lead + o.ms + 60, signs.lead + o.ms + 240)), q > 0.5 ? violet : a.ink || violet);
      if (t < signs.lead + o.ms + 260) global.requestAnimationFrame(go); else if (!o.stays) it.e.remove();
    });
  }
  signs.lead = 460;

  /* ONE BAR FOR THE DRAWING AND ITS WORDS: the drawing's own, which makes room at its end for them, a break between the two as between two sittings; and slid
     from the one into the other, it is all one performance (lib/replayline.js scrub: `_bar`). What it hands back is told how far the pen has come. */
  function bar(o) {
    var e = LAB.goes && o.line && o.line.querySelector('.skribl-inline-scrub'), S = e && e._bar, q, was = {}, paint, L = o.words, H, at, T, A, A1 = 1, s = 0, ink = [], N = 160, held = 0, t0 = 0, layer;
    if (!S || !L) return null;
    q = S.o; paint = S.paint;
    ['frac', 'seek', 'start', 'end', 'shape', 'total', 'sittings', 'tip'].forEach(function (k) { was[k] = q[k]; });
    H = hand(L, Infinity, 0, L.page[1], L.page[0] / Math.max(1, o.el.clientWidth)); at = times(H);
    T = o.me.state().totalMs || was.total(); A = Math.max(0.5, Math.min(0.84, T / (T + at.all)));
    // The words' own shape: as tall as there is ink laid down at each moment, and nothing while it crosses.
    for (var k = 0; k < 64; k++) ink.push(0);
    H.forEach(function (m) { var i = Math.min(63, Math.floor(64 * mix(at[3], at[4], (m.a + m.b) / 2 / H.ms))), l = 0; for (var j = 1; j < m.pts.length; j++) l += hyp(m.pts[j], m.pts[j - 1]); ink[i] += l; });
    var most = Math.max.apply(null, ink) || 1;
    ink = ink.map(function (v) { return Math.sqrt(v / most); });
    q.shape = function () { var a = was.shape && was.shape() || [], out = [], k, x; for (k = 0; k < N; k++) { x = (k + 0.5) / N; out.push(x < A1 ? a.length ? a[Math.min(a.length - 1, Math.floor(x / A1 * a.length))] : 0.4 : ink[Math.min(63, Math.floor((x - A1) / (1 - A1) * 64))]); } return out; };
    q.total = function () { return was.total() / A1; };
    q.sittings = function (f) { var g = was.sittings && was.sittings(); return g && !(f > A1) ? g.map(function (v) { return v * A1; }) : null; };      // (which sitting it is, is said of the drawing)
    q.breaks = function () { return (q.sittings() || []).concat(A1 < 0.995 ? A1 : []); };
    q.tip = function (f) { return f > A1 ? 'Words' : was.tip ? was.tip(f / A1) : ''; };
    q.frac = function () { return s > 0 ? A1 + (1 - A1) * s : was.frac() * A1; };
    q.start = function () { held = s > 0 && s < 1 ? 2 : 0; if (s > 0) o.two.by(s); else was.start(); };
    q.seek = function (f) {
      if (f <= A1) { if (s > 0) { o.two.back(); s = 0; } was.seek(f / A1); }
      else { if (!(s > 0)) was.seek(1); if (!o.two.by(Math.max(0.0005, Math.min(0.9995, (f - A1) / (1 - A1))))) s = 0; }
    };
    q.end = function () { if (s > 0) o.two.on(); else { was.end(); if (held && o.me.state().state !== 'playing') o.me.play(); } };
    S.paint = function (f) { paint(s > 0 ? q.frac() : f * A1); };
    global.requestAnimationFrame(function grow(t) {      // (it makes room for them, and is not all at once another bar)
      t0 = t0 || t;
      A1 = mix(1, A, smooth(part(t - t0, 0, 480)));
      layer = e.querySelector('.skribl-inline-marks'); if (layer) layer.style.width = A1 * 100 + '%';
      S.reset(); paint(q.frac());
      if (t - t0 < 480) global.requestAnimationFrame(grow);
    });
    return function (v) { s = v; paint(q.frac()); };
  }

  global.SkriblWays = global.SkriblWays || {};
  /* (What each of these is: lib/evening.js, at its foot.) */
  global.SkriblWays.pen = { ms: 5000, back: 0.36, stir: 0.05, ease: function (x) { return x; }, dress: dress, at: 0.62, turns: 160, over: function (s, y, h, paper) { return s > crossed ? paper : null; },
    goes: function () { return !!LAB.goes; }, beat: 1150, paced: true, signs: signs, bar: bar };
})(window);
