/* THE PEN, one of the ways a drawing's words can come once its maker's name is touched (FUTURE.md 6az; the owner's yes of Dec 28, and "I like the nib" of
 * Dec 31). The drawing steps back, a small nib comes down where its words begin, and writes them, letter after letter, about as fast as they are read; and
 * it is gone with the last of them. Touched again they go all at once, as they are, and the drawing is there.
 *
 * QUIET, TO BE MET EVERY DAY ("Will it get silly looking after you see it a lot?"): it is as big as a pen is beside its own writing, it goes nowhere that has
 * nothing to be written on it, and only whoever asked for the words sees it. What there is to watch is the writing, which is never the same twice.
 *
 * lib/inklift.js runs it (its clock, turning round on the way, its landing); nothing here knows of a name, a page or a post.
 */
(function (global) {
  'use strict';
  var I = global.SkriblInkLift && global.SkriblInkLift.own, W = global.SkriblBloobWatch;
  if (!I || !W) return;
  var mix = I.mix, part = I.part, smooth = I.smooth, PI = Math.PI, gone = 0;
  // In ms: the nib comes down over the first letter; the drawing steps back from under it; it writes; and it goes up from the last one, and is gone. All of
  // the words go together, for the drawing. As a drawing is signed the nib is seen there for a moment, and the drawing hardly stirs. Then a letter, about as
  // long as it takes to read one; and the least and the most that all of them take.
  var DOWN = 180, CLEARS = 130, WRITES = 460, UP = 230, HOME = 460, STIR = 185, LETTER = 56, LEAST = 700, MOST = 14000;

  function far(a, b) { return Math.hypot(a.x - b.x, a.y - b.y); }

  /* THE HAND'S OWN TIME: every line of the writing there is to see, with when it is begun and done, and between two of them the way through the air. In ms, in
     the words' own units (`unit` of them to a px of the screen). */
  function hand(L, wrote, top, foot, unit) {
    var all = [], T = 0, last = null, letters = 0, R = 0;
    L.lines.forEach(function (r, n) {
      if (r.y < top - 0.2 * L.cap || r.y - 1.2 * L.cap > foot || r.from > wrote) return;
      letters += (r.at[1] - r.at[0]) * (r.to > r.from ? part(wrote, r.from, r.to) : 1);
      var S = L.strokes.filter(function (s) { return s.y === r.y && s.pts[0].t <= wrote; }).map(function (s) { var p = s.pts, k = p.length; while (k > 1 && p[k - 1].t > wrote) k--; return { s: s, pts: k === p.length ? p : p.slice(0, k), row: r, x: p[0].x }; });
      r.type.forEach(function (q) {      // (what no hand here has a letter for is there in the phone's own, as the pen passes it)
        var x = r.x + q[1] / 1000 * L.cap, y = r.y - 0.34 * L.cap, i = 0;
        while (i < S.length && S[i].x < x) i++;
        S.splice(i, 0, { type: q, pts: [{ x: x, y: y, t: 0 }, { x: x + q[2] / 1000 * L.cap, y: y, t: 60 * q[0].length }], row: r, x: x });
      });
      S.forEach(function (m) {
        var p = m.pts, a = p[0], b = p[p.length - 1], d = last ? far(last, a) / unit : 0;
        // (From the end of one line to the beginning of the next it takes its time, whatever the pace: `back`, in ms of the clock on the wall.)
        if (last) { m.from = last; m.gap = last.row === r ? Math.max(Math.min(m.s && last.s ? Math.max(0, a.t - last.t) : 0, 190), 16 + 1.15 * Math.pow(d, 0.86)) : 0; R += m.back = last.row === r ? 0 : 190 + 0.4 * d; }
        m.long = Math.max(b.t - a.t, 12); T += m.long + (m.gap || 0);
        last = { x: b.x, y: b.y, t: b.t, s: m.s, row: r };
        all.push(m);
      });
    });
    var k = Math.max(LEAST, Math.min(MOST - R, LETTER * letters)) / (T || 1), t = 0;
    all.forEach(function (m) { m.off = t; if (m.from) t += m.back || m.gap * k; m.a = t; m.b = t += m.long * k; });
    all.ms = t;
    return all;
  }
  // The tip at a moment of the hand's: on a line of it, `i` its last point there; or in the air, on its way to the next.
  function tip(H, t, unit) {
    var i = 0, j = H.length - 1, c, m, p, q, at, e;
    while (i < j) { c = (i + j) >> 1; if (H[c].b <= t) i = c + 1; else j = c; }
    m = H[i]; p = m.pts;
    if (t < m.a && m.from) { q = part(t, m.off, m.a); e = smooth(q); return { x: mix(m.from.x, p[0].x, e), y: mix(m.from.y, p[0].y, e) - Math.min(14 * unit, 0.2 * far(m.from, p[0])) * Math.sin(PI * e), up: 4 * q * (1 - q), n: i }; }
    at = mix(p[0].t, p[p.length - 1].t, part(t, m.a, m.b));
    for (q = 0, j = p.length - 1; j - q > 1;) { c = (q + j) >> 1; if (p[c].t <= at) q = c; else j = c; }
    e = p[j].t > p[q].t ? part(at, p[q].t, p[j].t) : 0;      // (a dot is one point, and has no time of its own)
    return { x: mix(p[q].x, p[j].x, e), y: mix(p[q].y, p[j].y, e), up: 0, n: i, i: q };
  }
  /* THE NIB GOES ALONG WITH IT AND DOES NOT SHIVER: at the pace somebody reads, a letter is three or four frames, and a nib that stood on each of them exactly
     would be a blur. So it is held to the middle of where it has been and where it is going, BY ms either way, and a part of the way back to it. */
  var BY = 90;
  function held(H, t, unit) {
    var p = tip(H, t, unit), x = 0, y = 0, u = 0, k, q, m;
    for (k = -4; k <= 4; k++) { q = tip(H, Math.max(0, Math.min(H.ms, t + BY * k / 4)), unit); m = (5 - Math.abs(k)) / 25; x += q.x * m; y += q.y * m; u += q.up * m; }
    p.nx = mix(x, p.x, 0.28); p.ny = mix(y, p.y, 0.28); p.up = u;
    return p;
  }

  /* The Pad's own nib (lib/penswoosh.js), its tip at 0, 0 and in the words' ink. */
  var BODY = 'M -3.9 -7 L 3.9 -7 L 5.3 0.8 C 4.6 5.4 2.3 9.8 0 14.4 C -2.3 9.8 -4.6 5.4 -5.3 0.8 Z', body, whole;
  function nib(c, x, y, up, a, big, ink, dark) {
    if (a <= 0) return;
    body = body || new global.Path2D(BODY); whole = whole || new global.Path2D(BODY + 'M -4.4 -10.6 L 4.4 -10.6 L 4.4 -8.3 L -4.4 -8.3 Z');
    c.save(); c.globalAlpha = a; c.translate(x + 0.8 * up, y - 4 * up); c.rotate(PI / 4 + 0.08); c.scale(big, big); c.translate(0, -14.4);
    c.lineJoin = c.lineCap = 'round';
    c.lineWidth = 2.6; c.strokeStyle = dark ? '#17131f' : '#fffdf9'; c.stroke(whole);
    c.fillStyle = dark ? '#d9ccff' : '#3b2696'; c.fill(whole);
    c.save(); c.clip(body); c.fillStyle = ink; c.fillRect(-6, 7.4, 12, 9); c.restore();
    c.strokeStyle = c.fillStyle = dark ? '#6d4cf0' : '#b9a6ff'; c.lineWidth = 1.25;
    c.beginPath(); c.moveTo(0, 2.6); c.lineTo(0, 9.4); c.stroke();
    c.beginPath(); c.arc(0, 1.6, 1.75, 0, 7); c.fill(); c.restore();
  }

  function dress(o, stage, w, h) {
    var L = o.words, V = o.top || 0, z = w / o.size[0], foot = V + o.size[1], wide = o.box ? o.box.clientWidth : o.wide, unit = o.size[0] / wide, k = w / wide, dark = I.night(I.rgba(o.ground));
    var H = hand(L, o.wrote, V, foot, unit), ms = WRITES + H.ms + UP, big = 0.84 * Math.max(1, Math.min(1.45, wide / 400)), top = 0, had = 0, last = 0, a = 1;
    var trace = I.over(global.SkriblInkLift.breath(o.picture, o.size, o.ground, w), stage), was, out, c, done = I.canvas(w, h), d = done.getContext('2d');
    trace.style.opacity = 0;
    was = I.canvas(w, h, stage); I.lay(was.getContext('2d'), o.picture, w, h);
    out = I.canvas(w, h, stage); c = out.getContext('2d');
    // One line of it, whole or as far as the pen has come (`p`, on it).
    function write(g, m, p) {
      var L1 = { cap: L.cap, ink: L.ink, lines: [], strokes: [] };
      g.save(); g.setTransform(z, 0, 0, z, 0, -V * z);
      if (m.type) { L1.lines.push({ y: m.row.y, x: m.row.x, from: 0, type: [m.type] }); g.beginPath(); g.rect(m.x - L.cap, m.row.y - 2 * L.cap, (p ? p.x - m.x : 9e3) + L.cap, 4 * L.cap); g.clip(); W.paint(g, L1, 0, Infinity); }
      else {
        L1.strokes.push(p ? { color: m.s.color, y: m.s.y, even: m.s.even, pts: m.pts.slice(0, p.i + 1).concat({ x: p.x, y: p.y, t: m.pts[p.i].t, size: m.pts[Math.min(m.pts.length - 1, p.i + 1)].size }) } : m.s);
        W.paint(g, L1, 0, o.wrote);
      }
      g.restore();
    }
    return { all: [was, trace, done, out], empty: false, ms: ms, back: HOME / ms, stir: STIR / ms,
      put: function (s) {
        // (`top`, how far it has been, and `a`, how much of that is seen. Going back nothing is unwritten: all of it goes as it is; and where a touch turns it
        // it is there again as soon as it went, and the pen goes on from where it was.)
        a = s < last ? a * s / last : Math.min(1, a + (s - last) * ms / HOME);
        last = s; top = Math.max(top, s);
        var t = top * ms, clear = smooth(part(t, CLEARS, WRITES)), at = Math.min(t - WRITES, H.ms), p, up, seen;
        clear = Math.min(clear, smooth(part(a, 0, 0.8))); gone = clear;
        was.style.opacity = (1 - clear).toFixed(3);
        trace.style.opacity = (trace.alpha * clear).toFixed(4);
        out.style.opacity = smooth(part(a, 0.25, 1)).toFixed(3);
        c.clearRect(0, 0, w, h);
        if (!H.length) return;
        p = held(H, Math.max(0, at), unit);
        for (; had < H.length && H[had].b <= at; had++) write(d, H[had]);
        c.drawImage(done, 0, 0);
        if (at > 0 && had < H.length && p.n === had && p.i !== undefined) write(c, H[had], p);
        up = Math.max(p.up, 1.8 * (1 - smooth(part(t, 0, WRITES))), 1.8 * smooth(part(t, ms - UP, ms)));
        seen = Math.min(part(t, 0, DOWN), 1 - part(t, ms - UP * 0.8, ms), part(a, 0.7, 1));
        c.save(); c.scale(k, k); nib(c, p.nx / unit, (p.ny - V) / unit, up, seen, big, H[p.n].s ? H[p.n].s.color : L.ink, dark); c.restore();
      },
      rest: function () { return global.SkriblInkLift.breath(o.picture, o.size, o.ground, w); } };
  }

  global.SkriblWays = global.SkriblWays || {};
  // (What each of these is: lib/evening.js, at its foot. How long it takes is as long as its words are: `ms` and `back`, dress's own.)
  global.SkriblWays.pen = { ms: 5000, turns: 160, ease: function (x) { return x; }, dress: dress, over: function (s, y, h, paper) { return s > 0 && gone > 0.5 ? paper : null; }, at: 0.62, beyond: function () { /* (past the paper nothing changes) */ } };
})(window);
