/* THE DRAWING FITTED TO ITS MUSIC (the owner, Dec 21: "make drawing fit with
 * music", "The drawing fitting the sample is key"; of the mock, Dec 22: "Music
 * yes to your picks": all three ways in one switch, Follow the music, in the
 * Pad's music drawer. FUTURE.md 6bf; DECISIONS.md, "Follow the music").
 *
 * Skribl's music goes round under a drawing. Followed, the drawing lasts
 * exactly as long: its first line starts with the music, its last is done a
 * beat before the end, and its picture rests on that beat. Its lines START ON
 * THE BEAT, or halfway to the next when they come quickly (a quarter of the
 * way only when they must). WHAT GIVES IS THE PAUSES BETWEEN LINES, NOT THE
 * HAND: inside a line its points keep the proportions they were drawn in, at
 * no less than SLOW of the pace they were drawn at. And the artist may put any
 * line at any moment (a mark), and the rest fits round it.
 *
 *   lines(timeline, points)   the drawing's lines at the hand's own pace:
 *                             [{ s, e, tail }], in seconds. `tail`: what has to
 *                             stay clear after it (a Let it dry's second, a
 *                             recolour's moment, lib/recolorplay.js)
 *   fit(lines, o)             { at, ms, times, put }: each line's start and end in
 *                             ms, what lib/holdtiming.js lay() lays a replay by;
 *                             and { line: second of the replay } of the marks it
 *                             kept.
 *       o.len     how long the music takes to go round, in seconds, as heard
 *       o.times   how many times it goes round; left out, timesFor()
 *       o.tempo   { bpm, phase, bar } (lib/musicdrawer.js tempoFrom), or null:
 *                 with no beat the drawing lasts as long as the music, evenly
 *       o.start   where in the song the loop starts, in seconds
 *       o.near    0 to 1: 0 the hand's own timing, stretched evenly to the
 *                 music; 1 right on the beat; between, that far from one to the
 *                 other
 *       o.marks   lines the artist put somewhere, as saved: [line, second,
 *                 round], the second of the SONG it was put at (so it stays on
 *                 the drum it was put on when an end of the loop moves) and
 *                 which time round, from 0 (left out for the first). One whose
 *                 second is outside the loop waits. Never the first line, which
 *                 starts the music
 *   timesFor(secs, len)       how many times round keeps nearest the pace it was
 *                             drawn at (a drawing over a minute: about half a
 *                             minute of music, as Fit plays it), and most(len),
 *                             the most it may (15 minutes in all)
 *   mark(n, t, o)             line n put at `t` seconds of the replay, as saved
 *   room(k)                   how close a mark may come to one k lines away
 *   moved(follow, by, len)    the settings for the loop cut out of its song: its
 *                             marks `by` seconds on, those outside it left behind
 *   from(raw)                 the settings as saved, or null
 *
 * HOW THE BEATS ARE GIVEN OUT: all together, not one line after another. Every
 * place there is (slots) is tried for every line, in order, with room for each
 * to be drawn before the next; the set that moves the lines least from an even
 * stretch, and leans on whole beats, wins. Where there is no room it lets the
 * hand hurry a little more and tries again. A drawing with more lines than the
 * music has places (a page of writing, a field of grass) is fitted in runs of
 * lines, the closest together sharing a place. A line looks REACH beats either
 * way of where the even stretch has it, and further only when it has to.
 *
 * Pad only: the players read what it worked out (at, ms) and never load it.
 * verify_follow holds it. */
(function (global) {
  'use strict';

  var HURRY = 1.25, MOST = 9;    // how much faster than an even stretch a line may be drawn: tried from the first, up to the second
  var SLOW = 0.6;                // ...and no slower than this of the pace it was drawn at
  var CLEAR = 0.035;             // seconds between a line's end and the next one's start
  var HALF = 0.22, HALF_LONG = 0.7, QUARTER = 1.6, BAR = 0.25;   // what a place off the beat costs, in beats moved, squared; a bar's first beat gives a long line this back
  var REACH = 6;                 // beats
  var MAX_TIMES = 99, LONG = 60, AIM = 30, MAX_SECS = 900;

  function lines(tl, pts) {
    var out = [], cur = null, i, p, q;
    for (i = 0; i < tl.length; i++) {
      p = tl[i];
      if (p.rest) continue;
      if (p.rc) { if (cur) cur.tail = Math.max(cur.tail, p.playT / 1000 - cur.e); continue; }
      if (!cur || p.start) {
        if (cur && cur.dry) cur.tail = Math.max(cur.tail, p.playT / 1000 - cur.e);
        q = pts[p.i];
        out.push(cur = { s: p.playT / 1000, e: p.playT / 1000, tail: 0 });
        if (q && q.pen === 'water' && q.wc && q.wc.do === 'done') cur.dry = true;
      } else cur.e = p.playT / 1000;
    }
    return out;
  }

  function most(len) { return Math.max(1, Math.min(MAX_TIMES, Math.floor(MAX_SECS / len))); }
  function timesFor(secs, len) {
    return len > 0 ? Math.max(1, Math.min(most(len), Math.round((secs > LONG ? AIM : secs) / len))) : 1;
  }

  function mark(n, t, o) {
    var r = Math.floor((t + 1e-6) / o.len), s = Math.round((o.start + t - r * o.len) * 1e4) / 1e4;
    return r > 0 ? [n, s, r] : [n, s];
  }
  // The replay's second for a mark, or null while its moment is outside the loop.
  function when(m, o) {
    var t = m[1] - (o.start || 0);
    return t > -1e-3 && t < o.len + 1e-3 ? Math.max(0, t) + (m[2] || 0) * o.len : null;
  }
  function room(k) { return k > 8 ? 0.1 : 0.05; }
  function moved(f, by, len) {
    var o = {}, k;
    for (k in f) o[k] = f[k];
    if (f.marks) {
      o.marks = f.marks.map(function (m) { var c = m.slice(); c[1] = Math.round((m[1] + by) * 1e4) / 1e4; return c; }).filter(function (m) { return m[1] >= 0 && m[1] <= len; });
      if (!o.marks.length) delete o.marks;
    }
    return o;
  }

  /* Every place a line may start, in order: { t, w, bar }. w: 0 on a beat, 1
     halfway to the next, 2 a quarter of the way. The music starts on one
     whether or not a beat falls there. */
  function slots(o, times) {
    var tp = o.tempo, p = tp && tp.bpm > 0 ? 60 / tp.bpm : 0, bar = tp && tp.bar === 3 ? 3 : 4, out = [], r, k, q, t, b;
    if (!p) return null;
    b = tp.phase + Math.ceil((o.start - tp.phase) / p - 0.02) * p - o.start;   // the loop's first beat
    for (r = 0; r < times; r++) {
      for (k = -1; b + k * p < o.len; k++) {
        for (q = 0; q < 4; q++) {
          t = b + (k + q / 4) * p;
          if (t > -p / 50 && t < o.len - p / 8) out.push({ t: Math.max(0, r * o.len + t), w: q ? q === 2 ? 1 : 2 : 0, bar: !q && k >= 0 && k % bar === 0 });
        }
      }
    }
    if (!out.length || out[0].t > 0.001) out.unshift({ t: 0, w: 0, bar: true });
    else out[0].w = 0;
    return out;
  }

  function fit(L, o) {
    var n = L.length, times = o.times > 0 ? Math.min(most(o.len), Math.round(o.times)) : timesFor(n ? L[n - 1].e + L[n - 1].tail : 0, o.len);
    var all = o.len * times, S = slots(o, times), p = S ? 60 / o.tempo.bpm : 0;
    if (!n || !(o.len > 0)) return null;
    var end = all - Math.min(p || 0.6, all / 8), last = L[n - 1].e + L[n - 1].tail, marks = {}, near = o.near == null ? 1 : Math.max(0, Math.min(1, o.near));
    (o.marks || []).forEach(function (m) { var t = when(m, o); if (t != null) marks[m[0]] = t; });

    /* 1. EVENLY, between the marks: the first line with the music, the last
       done as the rest begins, a marked one where it was put. */
    var pin = [{ i: 0, d: L[0].s, t: 0 }], i, put = {};
    Object.keys(marks).map(Number).sort(function (a, b) { return a - b; }).forEach(function (k) {
      var was = pin[pin.length - 1], t = marks[k];
      if (!(k > 0 && k < n) || !(t >= was.t + room(k - was.i) - 1e-6) || !(t < all - 0.049)) return;
      pin.push({ i: k, d: L[k].s, t: t });
      put[k] = t;
    });
    var stop = Math.max(end, Math.min(all, pin[pin.length - 1].t + 0.1));
    pin.push({ i: n, d: Math.max(last, pin[pin.length - 1].d + 1e-3), t: stop });
    var at = 0;
    function even(d, k) {
      while (at < pin.length - 2 && k >= pin[at + 1].i) at++;
      var a = pin[at], b = pin[at + 1];
      return b.d > a.d ? a.t + (d - a.d) * (b.t - a.t) / (b.d - a.d) : a.t;
    }
    var E = L.map(function (l, k) { var s = even(l.s, k); return { s: s, e: Math.max(s, even(l.e, k)), tail: l.tail }; });
    var got = E;

    /* 2. ON THE BEAT: each line, or each run of lines where there are more
       than the music has places, to a place of its own. */
    if (S && near > 0) {
      var G = runs(E, L, S, stop, put), on = null, hurry = HURRY;
      while (!on && hurry < MOST) {
        on = place(G, S, stop + p * 0.5, p, hurry, put, REACH) || place(G, S, stop + p * 0.5, p, hurry, put, 8 * REACH);
        hurry *= 1.15;
      }
      if (on) got = laid(E, G, on, stop + p * 0.5, near);
    }
    var out = [], was = 0;
    for (i = 0; i < n; i++) {
      var a = Math.max(was, Math.round(got[i].s * 1000)), b = Math.max(a, Math.round(got[i].e * 1000));
      out.push(a, b);
      was = b;
    }
    return { at: out, ms: Math.max(Math.round(all * 1000), was), times: times, put: put };
  }

  /* The lines as they are placed: one each, or, past three quarters of the
     places there are, the closest starts joined until there is one apiece. A
     marked line always begins a run of its own. */
  function runs(E, L, S, end, put) {
    var n = E.length, room = 0, i, join = {};
    for (i = 0; i < S.length; i++) if (S[i].t < end) room++;
    var over = n - Math.max(1, Math.floor(room * 0.75));
    if (over > 0) {
      var by = [];
      for (i = 1; i < n; i++) if (put[i] == null) by.push(i);
      by.sort(function (a, b) { return (E[a].s - E[a - 1].s) - (E[b].s - E[b - 1].s) || a - b; });
      by.slice(0, over).forEach(function (k) { join[k] = true; });
    }
    var out = [], g = null;
    for (i = 0; i < n; i++) {
      if (g && join[i]) g.b = i;
      else out.push(g = { a: i, b: i });
      g.s = g.x = E[g.a].s; g.tail = E[i].tail;                  // x: where it would like to start
      g.d = Math.min(E[i].e - g.s, (L[i].e - L[g.a].s) / SLOW);   // how long it takes: the even stretch, never a crawl
    }
    // The last is done as the music ends, however quick it is; and a drawing
    // that is one line takes all of it.
    if (out.length > 1) { if (put[g.a] == null) g.x = Math.max(g.x, end - g.d - g.tail); }
    else g.d = E[n - 1].e - g.s;
    return out;
  }

  // Each run's place, all chosen together: a list of seconds, or null when they do not fit at this hurry.
  function place(G, S, end, p, hurry, put, reach) {
    var n = G.length, ease = Math.max(1, hurry / HURRY), prev = null, back = [], i, j, k, best, bj, lo = 0;
    for (i = 0; i < n; i++) {
      var g = G[i], long = g.d > p, one = i ? put[g.a] : 0, T;
      if (one != null) T = [{ t: one, w: 0 }];
      else {
        while (lo < S.length && S[lo].t < g.x - reach * p) lo++;
        for (T = [], j = lo; j < S.length && S[j].t <= g.x + reach * p; j++) T.push(S[j]);
      }
      var f = [], from = [], need = g.d / hurry + g.tail / ease, ok = false, was = i ? G[i - 1] : null;
      var room = was ? was.d / hurry + was.tail / ease + CLEAR : 0;
      best = i ? Infinity : 0; bj = -1; k = 0;
      for (j = 0; j < T.length; j++) {
        if (i) while (k < was.T.length && was.T[k].t + room <= T[j].t + 1e-6) { if (prev[k] < best) { best = prev[k]; bj = k; } k++; }
        var off = (T[j].t - g.x) / p, no = best === Infinity || T[j].t + need > end + 1e-6;
        f.push(no ? Infinity : best + off * off + (T[j].w === 2 ? QUARTER : T[j].w ? long ? HALF_LONG : HALF : 0) - (long && T[j].bar ? BAR : 0));
        from.push(bj);
        ok = ok || !no;
      }
      if (!ok) return null;
      back.push(from); prev = f; g.T = T;
    }
    for (best = Infinity, bj = 0, j = 0; j < prev.length; j++) if (prev[j] < best) { best = prev[j]; bj = j; }
    var out = [];
    for (i = n - 1; i >= 0; i--) { out[i] = G[i].T[bj].t; bj = back[i][bj]; }
    return out;
  }

  // The lines at their runs' places, `near` of the way there from the even stretch.
  function laid(E, G, on, end, near) {
    var out = [];
    G.forEach(function (g, i) {
      var next = i + 1 < G.length ? on[i + 1] : end, was = E[g.b].e - g.s;
      var d = Math.max(0, Math.min(g.d, next - on[i] - CLEAR - Math.min(g.tail, (next - on[i]) / 2))), k = was > 0 ? d / was : 0;
      for (var j = g.a; j <= g.b; j++) {
        var s = on[i] + (E[j].s - g.s) * k, e = on[i] + (E[j].e - g.s) * k;
        out.push({ s: E[j].s + (s - E[j].s) * near, e: E[j].e + (e - E[j].e) * near });
      }
    });
    return out;
  }

  /* The settings as saved ({ near, times, marks, off }), and
     where they put its lines the last time ({ at, ms }), or null. */
  function from(raw) {
    if (!raw || typeof raw !== 'object') return null;
    var out = { near: isFinite(+raw.near) && raw.near != null ? Math.max(0, Math.min(100, Math.round(+raw.near))) : 100 }, t = +raw.times;
    if (t >= 1 && t <= MAX_TIMES) out.times = Math.round(t);
    if (Array.isArray(raw.marks)) {
      var m = raw.marks.filter(function (x) { return Array.isArray(x) && x[0] > 0 && x[1] >= 0 && isFinite(x[0]) && isFinite(x[1]); })
        .map(function (x) { return x[2] >= 1 ? [Math.round(x[0]), +x[1], Math.round(x[2])] : [Math.round(x[0]), +x[1]]; });
      if (m.length) out.marks = m;
    }
    if (raw.off === true) out.off = true;
    if (Array.isArray(raw.at) && raw.ms > 0) { out.at = raw.at; out.ms = +raw.ms; }
    return out;
  }

  var api = { lines: lines, fit: fit, timesFor: timesFor, most: most, slots: slots, mark: mark, room: room, moved: moved, from: from };
  if (typeof window !== 'undefined') window.SkriblMusicFit = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
}(typeof window !== 'undefined' ? window : this));
