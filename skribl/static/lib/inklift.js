/* THE INK, LIFTED: a drawing's own lines come off its paper and settle as its words, and go back (FUTURE.md 6az; the signature, the owner's pick of
 * twenty-one ways, Dec 28). lib/signedname.js asks for it when a maker's name is touched; nothing here knows of a post, a page or a name.
 *
 * ONE INK IN TWO SHAPES. The first line drawn is the first words written, and so on to the last: each line is given as much of the writing as its share of
 * all the ink, and is cut only where the pen left one word for the next. In the air a line is a smooth line, and its letters rise from it as it settles.
 * A full stop or the dot of an i is hardly longer than the pen is wide, too short to be given any ink by: it is set down as the writing round it lands.
 *
 * A REAL DRAWING IS NOT ONLY LINES, so what is seen is two things at once:
 *   ITS PICTURE, as it stands on the screen (the player's canvas, or the still a post rests on): paint, a photo, a paper's grain, rubbing out, whatever it
 *     is. It steps back to a breath of itself, in the brand's violet, never grey and never dark: however dark a photo is, a word over it reads.
 *   ITS LINES, the ones that can be seen in it: those that fly. Of a long drawing the longest, and an even few of the rest from its first minute to its
 *     last (MOST): the others step back with the picture. No line at all (a photo, a wash) and the ink runs out of what it is given instead: the name.
 *
 *   SkriblInkLift.make(o) -> { to(side, done), stir(), flying(), rest(), picture(s) }
 *       o.box       what they lie on; the lift lies over all of it, and is taken away as it lands (or `o.wide`, how wide a picture of it is to be)
 *       o.size      [w, h] of the drawing, whose units everything here is in
 *       o.ground    the paper's colour, "rgb(...)"
 *       o.picture   { of, x, y, w, h }: an image or a canvas, and where in it the drawing is (its own pixels); null, none
 *       o.lines     [{ color, pts: [{ x, y, size }] }, ...], in the order they were drawn
 *       o.source(size)   lines to run the ink out of, in the same units, where the drawing has none to give
 *       o.words     lib/bloobwatch.js lay's; o.top, how far down them their paper is pushed, in units; o.wrote, up to which moment of theirs, in ms
 *       o.on(s)     how far it has come, at every frame: 0 the drawing, 1 its words
 *       o.beyond, o.span, o.glass   where it has the whole screen: what is round the box; from where to where of it that is, in the box's own heights;
 *                   and where the screen's corner is from the box's, and how big it is, in px
 *       o.way       another way for them to come (lib/evening.js), none and it is the ink's own: { ms, back (how much of that going back takes), ease(x), stir (how
 *                   far that goes), dress(o, stage, w, h) -> { put(s), all: its canvases, empty, rest(), end(): whatever else it has to give back } }
 *   to(1) is the words, to(0) the drawing, and done(side) as it lands; asked again on the way, it turns round where it is
 *   stir() lifts a little of it and lays it down again; asked for the words meanwhile, it goes on from there
 *   picture(s) -> a canvas of that moment of it, and nothing flies
 *   rest() -> a canvas of what stays under the words while they are up, of a way that has something of its own there; null, none
 *   SkriblInkLift.breath(picture, size, ground, px) -> a canvas: that picture, stepped back; what lies under the words while they are up (its `alpha`: how
 *       much of it is let through)
 */
(function (global) {
  'use strict';
  var doc = global.document;
  var BAND = 0.42, MOST = 240, STEPS = 14, VIOLET = [124, 92, 255], PALE = [150, 128, 255];

  function mix(a, b, s) { return a + (b - a) * s; }
  function clamp(v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
  function part(s, a, b) { return clamp((s - a) / (b - a)); }
  function smooth(x) { return x * x * (3 - 2 * x); }
  // Any colour a drawing can hold, as [r, g, b, a].
  var pen = null, seen = {};
  function rgba(c) {
    if (seen[c]) return seen[c];
    if (!pen) { pen = doc.createElement('canvas'); pen.width = pen.height = 1; pen = pen.getContext('2d', { willReadFrequently: true }); }
    var m = /^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(c), d;
    if (m) d = [parseInt(m[1], 16), parseInt(m[2], 16), parseInt(m[3], 16), 1];
    else { pen.clearRect(0, 0, 1, 1); pen.fillStyle = '#000'; pen.fillStyle = c; pen.fillRect(0, 0, 1, 1); d = pen.getImageData(0, 0, 1, 1).data; d = [d[0], d[1], d[2], d[3] / 255]; }
    return (seen[c] = d);
  }
  function night(g) { return g[0] * 2 + g[1] * 5 + g[2] < 880; }
  function canvas(w, h, into) {
    var e = doc.createElement('canvas');
    e.width = Math.max(1, Math.round(w)); e.height = Math.max(1, Math.round(h));
    if (into) { e.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;max-width:none;max-height:none;transform:none'; into.appendChild(e); }
    return e;
  }
  function lay(c, p, w, h) { if (p) try { c.drawImage(p.of, p.x, p.y, p.w, p.h, 0, 0, w, h); } catch (e) { /* (not here yet: bare paper) */ } }

  /* THE PICTURE, STEPPED BACK. On light paper nothing in it stays darker than violet, on dark paper nothing lighter than a pale one, and then it is let
     through at `alpha`: so what lies under a word is known however the drawing was made (11 to 1 under the site's own ink). */
  function breath(p, size, ground, px) {
    var e = canvas(px, px * size[1] / size[0]), c = e.getContext('2d'), dark = night(rgba(ground));
    c.fillStyle = ground; c.fillRect(0, 0, e.width, e.height);
    lay(c, p, e.width, e.height);
    // (One that covers its paper, a photo or a painting, is every colour there is: all of it goes to the one violet, or a brown table is a pink paper.)
    if (covers(e, ground)) { c.globalCompositeOperation = 'color'; c.fillStyle = 'rgb(' + VIOLET.join() + ')'; c.fillRect(0, 0, e.width, e.height); }
    c.globalCompositeOperation = dark ? 'darken' : 'lighten';
    c.fillStyle = 'rgb(' + (dark ? PALE : VIOLET).join() + ')'; c.fillRect(0, 0, e.width, e.height);
    e.alpha = dark ? 0.24 : 0.13;
    return e;
  }

  function covers(e, ground) {
    try {
      var g = rgba(ground), t = canvas(24, 18), c = t.getContext('2d', { willReadFrequently: true }), d, i, n = 0;
      c.drawImage(e, 0, 0, 24, 18); d = c.getImageData(0, 0, 24, 18).data;
      for (i = 0; i < d.length; i += 4) if (Math.abs(d[i] - g[0]) + Math.abs(d[i + 1] - g[1]) + Math.abs(d[i + 2] - g[2]) > 60) n++;
      return n > 24 * 18 * 0.55;
    } catch (x) { return false; }
  }

  /* ---- Lines, and how much ink has gone by at any point of one ---- */
  function length(pts) { for (var i = 1, l = 0; i < pts.length; i++) l += Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y); return l; }
  function measured(list) {
    var L = 0, out = [];
    out.dots = [];
    list.forEach(function (s) {
      var q = { of: s, col: s.color, x: [], y: [], w: [], l: [], from: L, t0: s.t0, t1: s.t1 };
      s.pts.forEach(function (p, i) { if (i) L += Math.hypot(p.x - s.pts[i - 1].x, p.y - s.pts[i - 1].y); q.x.push(p.x); q.y.push(p.y); q.w.push(p.size); q.l.push(L); });
      q.to = L;
      if (L - q.from > q.w[0] * 0.8) out.push(q);
      else { L = q.from; out.dots.push({ q: q, l: L }); }
    });
    out.long = L;
    return out;
  }
  function on(q, l) {
    var a = q.l, i = 0, j = a.length - 1, m, f;
    if (l <= a[0]) return [q.x[0], q.y[0], q.w[0]];
    if (l >= a[j]) return [q.x[j], q.y[j], q.w[j]];
    while (j - i > 1) { m = (i + j) >> 1; if (a[m] <= l) i = m; else j = m; }
    f = (l - a[i]) / ((a[j] - a[i]) || 1);
    return [mix(q.x[i], q.x[j], f), mix(q.y[i], q.y[j], f), mix(q.w[i], q.w[j], f)];
  }

  /* WHICH LINES FLY: the ones there are to see. A line rubbed out, or painted over since, is not in the picture, and would come up out of nowhere: so each is
     asked of the picture itself, a point at a time, and only the runs of it that show are taken. */
  function showing(list, p, size) {
    var W = Math.round(size[0]), H = Math.round(size[1]), k, e, d;
    if (!p) return list;
    k = Math.min(1.5, Math.max(0.5, p.w / W));      // (no finer than it is: reading it back is most of what a touch waits for)
    try {
      e = canvas(W * k, H * k); var c = e.getContext('2d', { willReadFrequently: true });
      lay(c, p, e.width, e.height);
      d = c.getImageData(0, 0, e.width, e.height).data;
    } catch (x) { return list; }
    var out = [];
    list.forEach(function (s) {
      var col = rgba(s.color), run = [], bad = 0;
      if (col[3] < 0.9 || s.grain) { out.push(s); return; }      // (see-through ink and a pencil's are what they are over: nothing to compare)
      function close() { if (run.length > 1) out.push({ color: s.color, pts: run, t0: s.t0, t1: s.t1 }); run = []; }
      s.pts.forEach(function (q) {
        var x = Math.round(q.x * k), y = Math.round(q.y * k), i, far;
        if (x < 0 || y < 0 || x >= e.width || y >= e.height) return close();
        i = (y * e.width + x) * 4;
        far = Math.abs(d[i] - col[0]) + Math.abs(d[i + 1] - col[1]) + Math.abs(d[i + 2] - col[2]);
        // (A hair of a line is lighter than its own ink wherever it is read, so a thin one is asked for less.)
        if (far > (q.size < 2.4 ? 330 : 190)) { if (++bad > 2) { run.splice(Math.max(0, run.length - 2)); close(); return; } } else bad = 0;
        run.push(q);
      });
      close();
    });
    return out;
  }
  function chosen(list) {
    list = list.filter(function (s) { return s.pts.length > 1; });
    if (list.length <= MOST) return list;
    var l = list.map(function (s, i) { return { i: i, l: length(s.pts) * Math.sqrt(s.pts[s.pts.length >> 1].size || 1) }; }), take = {}, n = 0, k;
    l.slice().sort(function (a, b) { return b.l - a.l; }).slice(0, MOST / 3).forEach(function (q) { take[q.i] = 1; n++; });
    var rest = l.filter(function (q) { return !take[q.i] && q.l > 8; }), step = rest.length / (MOST - n);
    for (k = 0; k < rest.length; k += Math.max(1, step)) take[rest[Math.floor(k)].i] = 1;
    return list.filter(function (s, i) { return take[i]; });
  }

  /* THREADS: each knows where every one of its points is in the drawing, where in the words, and where along the line of writing before a letter rises.
     A line that has one, `flies`. (It has, however little writing it is worth: only what there is hardly any of at either end is left out.) */
  function threads(D, W, pace) {
    var words = [], out = [], F = function (n) { return new Float32Array(n); };
    out.dots = W.dots.map(function (d) { return { q: d.q, u: W.long ? d.l / W.long : 0 }; });
    if (!D.long || !W.long) return out;
    W.forEach(function (q, i) {
      if (!i || q.t0 - W[i - 1].t1 > 160 / pace || Math.abs(q.y[0] - W[i - 1].y[0]) > W.high) words.push({ from: q.from, to: q.to, S: [] });
      var w = words[words.length - 1]; w.to = q.to; w.S.push(q);
    });
    words.forEach(function (w) {      // the way of the writing under each word, its letters taken out
      var n = Math.max(2, Math.ceil((w.to - w.from) / 9)), L = [], i, k, l;
      for (i = 0; i <= n; i++) { l = w.from + (w.to - w.from) * i / n; k = 0; while (k < w.S.length - 1 && l > w.S[k].to) k++; L.push(on(w.S[k], l)); }
      w.soft = L.map(function (_, i) {
        var x = 0, y = 0, m = 0, j, f;
        for (j = Math.max(0, i - 9); j <= Math.min(L.length - 1, i + 9); j++) { f = 10 - Math.abs(i - j); x += L[j][0] * f; y += L[j][1] * f; m += f; }
        return [x / m, y / m];
      });
    });
    function under(w, l) { var s = w.soft, f = (l - w.from) / ((w.to - w.from) || 1) * (s.length - 1), i = Math.min(s.length - 2, Math.max(0, Math.floor(f))); return [mix(s[i][0], s[i + 1][0], f - i), mix(s[i][1], s[i + 1][1], f - i)]; }
    var first = 0;
    D.forEach(function (d) {
      var g0 = d.from / D.long * W.long, g1 = d.to / D.long * W.long, fat = d.w.reduce(function (a, b) { return a + b; }, 0) / d.w.length;
      while (first < words.length - 1 && words[first].to < g0) first++;
      for (var wi = first; wi < words.length && words[wi].from < g1; wi++) {
        var w = words[wi], a = Math.max(g0, w.from), b = Math.min(g1, w.to), j, k, was = -1, l, p, r, m;
        if (b - a < 1 && (b - a) * D.long < 3 * W.long) continue;
        d.flies = true;
        // (Fine enough for the writing, and for the line it was; a broad brush hides its corners.)
        var n = Math.max(3, Math.ceil((b - a) / 3.1), Math.ceil((b - a) / W.long * D.long / Math.max(4, Math.min(12, fat * 0.45))));
        var T = { n: n, col: rgba(d.col), x0: F(n), y0: F(n), w0: F(n), x1: F(n), y1: F(n), w1: F(n), bx: F(n), by: F(n), u: F(n), gap: new Uint8Array(n), to: new Array(n) };
        for (j = 0; j < n; j++) {
          l = a + (b - a) * j / (n - 1); p = on(d, l / W.long * D.long);
          k = Math.max(0, was); while (k < w.S.length - 1 && l > w.S[k].to + 1e-6) k++;
          r = on(w.S[k], l); m = under(w, l);
          T.x0[j] = p[0]; T.y0[j] = p[1]; T.w0[j] = p[2]; T.x1[j] = r[0]; T.y1[j] = r[1]; T.w1[j] = r[2]; T.bx[j] = m[0]; T.by[j] = m[1]; T.u[j] = l / W.long; T.to[j] = rgba(w.S[k].col);
          if (j && k !== was && Math.hypot(r[0] - T.x1[j - 1], r[1] - T.y1[j - 1]) > 6) T.gap[j] = 1;
          was = k;
        }
        out.push(T);
      }
    });
    return out;
  }
  /* WHAT FLIES, AND WHERE TO: `list`, the threads of the drawing's lines; and `ink`, which of those lines they are. `more(any)`, a way's: other lines to fly beside
     them, `lent` for it, where there are lines of the drawing's own (`any`) or where there are none. With no line at all it is the name's. */
  function flock(o, more) {
    var mine = chosen(showing(o.lines || [], o.picture, o.size)), D = measured(mine), L = o.words, V = o.top || 0, w, list;
    if (more) D = measured(mine.concat(more(D.length > 0)));
    if (!D.length && o.source) D = measured(o.source(o.size).map(function (l) { return { color: l.color, pts: l.pts, lent: true }; }));
    // The words there are to see: those on the part of their paper that is up.
    w = measured(L.strokes.filter(function (q) { return q.y > V - 0.2 * L.cap && q.y - 1.2 * L.cap < V + o.size[1] && q.pts[0].t <= o.wrote; }).map(function (q) {
      return { color: q.color, t0: q.pts[0].t, t1: q.pts[q.pts.length - 1].t, pts: q.pts.filter(function (p) { return p.t <= o.wrote; }).map(function (p) { return { x: p.x, y: p.y - V, size: p.size }; }) };
    }));
    w.high = L.cap;
    list = threads(D, w, o.pace || 4);
    return { list: list, ink: D.filter(function (d) { return d.flies && !d.of.lent; }) };
  }
  /* (Where a line flies, the picture has only its paper left: or it would leave and be there still. A dot is no line, and nothing of it flies: an eye, tapped
      once with the pen, stays in the picture and goes with it, where it had gone out as the first line set off.) `k`: how many dots of it to a unit; `by`:
      how much more than the line itself. */
  function cut(c, ink, k, by) {
    c.save();
    c.setTransform(k, 0, 0, k, 0, 0); c.globalCompositeOperation = 'destination-out'; c.lineCap = c.lineJoin = 'round';
    ink.forEach(function (d) { for (var q = d.of.pts, i = 1; i < q.length; i++) { c.lineWidth = (q[i].size + q[i - 1].size) / 2 + (by || 0.9); c.beginPath(); c.moveTo(q[i - 1].x, q[i - 1].y); c.lineTo(q[i].x, q[i].y); c.stroke(); } });
    c.restore();
  }
  // A colour on its way to another, one of STEPS, so a run of a thread is one line and not a hundred.
  var shades = {};
  function shade(a, b, i) {
    var k = a[0] << 16 | a[1] << 8 | a[2], q = b[0] << 16 | b[1] << 8 | b[2], id = k + '|' + q, s = shades[id];
    if (!s) { s = shades[id] = []; for (var j = 0; j <= STEPS; j++) s.push('rgb(' + [0, 1, 2].map(function (n) { return Math.round(mix(a[n], b[n], j / STEPS)); }).join() + ')'); }
    return s[i];
  }
  /* All of them at one moment, `s` from 0, the drawing, to 1, its words: a wave goes along the ink, and BAND of it is in the air at once. */
  function weave(c, list, s) {
    var F = s * (1 + BAND);
    c.lineCap = c.lineJoin = 'round';
    list.dots.forEach(function (d) {
      var q = d.q, k = q.x.length - 1, w = q.w[0] * smooth(part(clamp((F - d.u) / BAND), 0.7, 1));
      if (w > 0.2) { c.strokeStyle = q.col; c.lineWidth = w; c.beginPath(); c.moveTo(q.x[0], q.y[0]); c.lineTo(q.x[k] + 0.01, q.y[k]); c.stroke(); }
    });
    for (var t = 0; t < list.length; t++) {
      var T = list[t], px = 0, py = 0, pq = 0, wide = -1, ink = '', open = false;
      for (var j = 0; j < T.n; j++) {
        var q = smooth(clamp((F - T.u[j]) / BAND)), r = clamp((F - T.u[j]) / BAND), up = smooth(part(r, 0.5, 1)), dx = T.bx[j] - T.x0[j], dy = T.by[j] - T.y0[j], h = 0.17 * Math.sin(Math.PI * q);
        var x = T.x0[j] + dx * q + dy * h + (T.x1[j] - T.bx[j]) * up, y = T.y0[j] + dy * q - dx * h + (T.y1[j] - T.by[j]) * up;
        if (j) {
          var m = (q + pq) / 2, w = mix((T.w0[j] + T.w0[j - 1]) / 2, (T.w1[j] + T.w1[j - 1]) / 2, part(m, 0, 0.55)) * (T.gap[j] ? 1 - part(m, 0.55, 0.95) : 1);
          var col = shade(T.col, T.to[j], Math.round(part(m, 0.3, 1) * STEPS)), step = Math.max(0.35, w * 0.09);
          if (w < 0.15) { if (open) c.stroke(); open = false; }
          else {
            if (!open || col !== ink || Math.abs(w - wide) > step) { if (open) c.stroke(); c.strokeStyle = ink = col; c.lineWidth = wide = w; c.beginPath(); c.moveTo(px, py); open = true; }
            c.lineTo(x, y);
          }
        }
        px = x; py = y; pq = q;
      }
      if (open) c.stroke();
    }
  }

  /* ---- The ink's own way ---- */
  var INK = { ms: 1750, back: 1, stir: 0.085, ease: function (x) { return mix(x, smooth(x), 0.6); }, dress: function (o, stage, px, py) {
      var W = o.size[0], list, trace = breath(o.picture, o.size, o.ground, px), was, fly;
      trace.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;max-width:none;max-height:none;transform:none;opacity:0';
      stage.appendChild(trace);
      was = canvas(px, py, stage); lay(was.getContext('2d'), o.picture, px, py);
      fly = canvas(px, py, stage);
      var f = flock(o);
      list = f.list;
      cut(was.getContext('2d'), f.ink, px / W);
      return { all: [was, trace, fly], empty: !list.length, put: function (s) {
        var c = fly.getContext('2d');
        c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, px, py); c.setTransform(px / W, 0, 0, px / W, 0, 0);
        was.style.opacity = (1 - smooth(part(s, 0, 0.36))).toFixed(3);
        trace.style.opacity = (trace.alpha * smooth(part(s, 0, 0.18))).toFixed(4);
        if (list.length) weave(c, list, s);
      } };
  } };

  function make(o) {
    var W = o.size[0], H = o.size[1], box = o.box, wide = o.wide || box.clientWidth, high = wide * H / W, dpr = Math.min(3, global.devicePixelRatio || 1), way = o.way || INK;
    dpr = Math.min(dpr, Math.sqrt(2.6e6 / (wide * high)));
    var px = Math.round(wide * dpr), py = Math.round(high * dpr), s = 0, want = 0, clock = 0, raf = 0, last = 0, before = 0, done = null, stage = null, now = null;

    function dress(aside) {
      stage = doc.createElement('div');
      stage.className = o.way ? 'skribl-lift is-way' : 'skribl-lift';
      stage.style.cssText = 'position:absolute;inset:0;z-index:12;background:' + o.ground;      // (its paper cuts its corners for it: cut twice, a computer's Chrome left them black)
      stage.setAttribute('aria-hidden', 'true');
      if (!aside) box.appendChild(stage);
      now = way.dress(o, stage, px, py);
    }
    function put(v) {
      s = v;
      now.put(s);
      if (o.on) o.on(s);
    }
    // (An iPhone keeps a canvas's room until it is swept up, and three as big as the paper are a lot of it: each is let go of as it is done with.)
    function away() { var old = stage, all = now.all, end = now.end; stage = now = null; return function () { old.remove(); if (end) end(); all.forEach(function (c) { c.width = c.height = 0; }); }; }
    function land() {
      var f = done, old = stage, gone;
      raf = 0; done = null; s = clock = want;
      if (box.isConnected) put(want);      // (all of it, before it goes: the last frame before this one had the last word's end to come)
      if (f) f(want);
      gone = away();      // (after it: what stays under the words is made of what is up)
      // (What is under it is what it had come to, so it need only go: in a moment, for the hair's breadth between a line that flew and the same line at rest.)
      if (!old.animate) return gone();
      old.style.pointerEvents = 'none';
      old.animate([{ opacity: 0.99 }, { opacity: 0 }], { duration: 140, easing: 'ease-out', fill: 'forwards' }).onfinish = gone;
    }
    // Its box taken off the page in the middle: nobody is there to see it land, so it has.
    function lost() { if (box.isConnected) return false; stirs = false; land(); return true; }
    function go(t) {
      if (lost()) return;
      // (One long frame is a hiccup, and is no jump: it is let go by. A machine that is slow all along is not, or a second would be five on it.)
      var d = last ? t - last : 16, most = Math.max(48, before * 1.5);
      last = t; before = d; d = Math.min(d, most);
      clock = clamp(clock + (want ? d : -d / way.back) * (o.rate ? o.rate() : 1) / (now.ms || way.ms));
      if (clock === want) return land();
      put(way.ease(clock));
      raf = global.requestAnimationFrame(go);
    }
    // How far along its time it is, from how far it has come (its ease, undone).
    function when(v) { for (var a = 0, b = 1, i = 0, m; i < 12; i++) { m = (a + b) / 2; if (way.ease(m) < v) a = m; else b = m; } return a; }
    var stirs = false;
    return {
      to: function (side, then) {
        want = side; done = then;
        if (raf && !stirs) return;
        if (stirs) { global.cancelAnimationFrame(raf); stirs = false; clock = when(s); }
        else if (!stage) { dress(); put(clock = 1 - side); }      // (held by hand, it goes on from where it is held)
        last = before = 0;
        raf = global.requestAnimationFrame(go);
      },
      // By hand (a way with a bar of its own: lib/pen.js): at a moment of it, and staying there until it is told to go on; or gone, at once, and nothing lands.
      hold: function (v) { if (v === 'from') { if (!stage) dress(); v = now.from || 0; } if (raf) global.cancelAnimationFrame(raf); raf = 0; stirs = false; if (!stage) dress(); clock = when(v); put(v); },
      drop: function () { if (raf) global.cancelAnimationFrame(raf); raf = 0; stirs = false; done = null; if (stage) away()(); },
      stir: function () {
        if (raf) return;
        dress();
        if (now.empty) return away()();
        var t0 = 0;
        want = 0; stirs = true;
        raf = global.requestAnimationFrame(function up(t) {
          if (lost()) return;
          t0 = t0 || t;
          var x = (t - t0) / 1500;
          if (x >= 1) { stirs = false; return land(); }
          put((now.stir || way.stir) * Math.pow(Math.sin(Math.PI * smooth(x)), 2));
          raf = global.requestAnimationFrame(up);
        });
      },
      // (Of the one that is up, or made aside for it alone where nothing flies: no motion wanted.)
      rest: function () {
        var own = !now, c;
        if (!o.way) return null;
        if (own) dress(true);
        c = now.rest();
        if (own) away()();
        return c;
      },
      picture: function (v) {
        var e = canvas(px, py), c = e.getContext('2d');
        dress(true); now.put(v);
        c.fillStyle = o.ground; c.fillRect(0, 0, px, py);
        [].forEach.call(stage.children, function (l) { c.globalAlpha = l.style.opacity === '' ? 1 : +l.style.opacity; c.drawImage(l, 0, 0, px, py); });
        away()();
        return e;
      },
      flying: function () { return !!raf; }
    };
  }

  // (What a way of another file's takes from here: skribl/static/lib/evening.js.)
  global.SkriblInkLift = { make: make, breath: breath, own: { mix: mix, clamp: clamp, part: part, smooth: smooth, rgba: rgba, night: night, canvas: canvas, lay: lay, covers: covers, flock: flock, cut: cut, shade: shade, STEPS: STEPS } };
})(window);
