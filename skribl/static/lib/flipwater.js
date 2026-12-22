/* FLIP'S WATER (WATERCOLOR, STEP 2: the owner's "All yes", Dec 16, to the
 * Flip mock): each page its own sheet of paper, with its own water, worked
 * out by lib/watercolor.js from the page's own points, as the Pad's is from
 * its drawing's (editor_draw.js), so every player paints the same water.
 *
 *   THE PAGE YOU ARE ON paints live: one engine, its water the water of the
 *   page's points (caught up from where they changed, as the Pad's), run on
 *   the page's clock while it is wet, and drawn under the page's ink.
 *   EVERY OTHER PAGE is a picture of its water (SkriblWatercolor.picture):
 *   as it was left in the onion skin, the page underneath and the tiles,
 *   dried as the Flip plays and in its files (pageWater, the players' own,
 *   every page worked out ahead before Play starts: ready).
 *
 *   A PAGE STAYS AS WET AS YOU LEFT IT (the owner's yes, Dec 16): a page's
 *   clock is the time spent on it. Time on other pages does not count, and a
 *   point earlier than the one before it (a page reopened after a reload) is
 *   no time at all, not a take's start (SkriblWatercolor.track, page mode).
 *
 *   A COPY IS THE PAGE AS IT IS NOW (the owner's yes): Duplicate copies the
 *   points, and the copy's water is worked out from them, wet where the page
 *   was wet.
 *
 * flip.js gives it the page (`page`), its size, paper and ground, and a
 * repaint; it asks `now(f)` for a point's time, and calls begin, add, lift
 * and moment as the pen and the paper's buttons lay water, and paint from
 * its one page painter (paintFrame). */
(function (global) {
  'use strict';

  function W() { return global.SkriblWatercolor; }
  function R(v) { return Math.round(v * 100) / 100; }   // a water point as it is written (lib/pointwrite.js)

  function create(o) {
    var clocks = new WeakMap();   // page -> { off: ms of other pages' time, leftAt }
    var pics = new WeakMap();     // a page's points -> { sig, pic }: as it was left
    var cur = null;               // the page last painted as the page you are on
    var L = { strokes: null, wc: null, key: '', pts: [], snaps: [], raf: 0, settling: false, lapse: null, wet: false, geo: 0 };
    var SNAPS = 6;
    var ahead = null;             // the pages' paint being worked out before Play (ready)

    function clock(f) {
      var c = clocks.get(f);
      if (!c) { c = { off: start(f), leftAt: null }; clocks.set(f, c); }
      return c;
    }
    /* WHERE A PAGE'S CLOCK STARTS, the first time it is met: a page with no
     * points at this visit's own time; a copy of the page you are on
     * (Duplicate) at that page's time, so it is that page as it is now; any
     * other page with points on it (reopened after a reload, pasted) at its
     * last point's time, so its water goes on from where its points left off.
     * Reopened, its clock began near 0 again, behind its points: its water
     * stood still, and every new point took the last one's time, until this
     * visit's clock caught up with them (minutes, after a long sitting). */
    function start(f) {
      var s = f && f.strokes, n = s ? s.length : 0, lt = n && s[n - 1] ? s[n - 1].t : null;
      if (typeof lt !== 'number' || !isFinite(lt)) return 0;
      var cs = cur && cur !== f && cur.strokes, cc = cs && clocks.get(cur);
      if (cc && cs.length === n && cs[n - 1] && cs[n - 1].t === lt) return cc.off;
      return global.performance.now() - lt;
    }
    /* The page you are on, noted each time it is painted as such: time from
     * leaving a page to coming back to it is not the page's. */
    function seen(f) {
      if (f === cur) return;
      var t = global.performance.now(), was = cur;
      if (was) {
        var lc = clock(was);
        lc.leftAt = t;
        // as wet as it is left, for its tile (wetOf)
        if (L.wc && L.strokes === was.strokes) { lc.wet = wetness(); lc.n = was.strokes.length; }
      }
      var c = clock(f);
      if (c.leftAt != null) { c.off += t - c.leftAt; c.leftAt = null; }
      cur = f;
      later();   // the page left, and any not yet worked out, made ahead of Play
    }
    function now(f) { return global.performance.now() - (f ? clock(f).off : 0); }

    function keyOf() { var s = o.size(); return Math.round(s.w) + 'x' + Math.round(s.h) + ':' + (o.paper() || ''); }
    function fresh() {
      var s = o.size();
      return W().create(Math.round(s.w), Math.round(s.h), { paper: o.paper() || '', ground: o.ground() });
    }
    /* The page's water clock at the end of its first n points, and at time t
     * after them (the sum of the forward gaps; a point earlier than the one
     * before is no time). */
    function sumTo(strokes, n) {
      var sum = 0, prev = null;
      for (var k = 0; k < n; k++) {
        var q = strokes[k], t = q && typeof q.t === 'number' && isFinite(q.t) ? q.t : 0;
        if (prev != null && t > prev) sum += t - prev;
        prev = t;
      }
      return { sum: sum, last: prev };
    }
    function ext(strokes, n, t) {
      var s = sumTo(strokes, n);
      return (t != null && s.last != null && t > s.last) ? s.sum + (t - s.last) : s.sum;
    }

    /* The live water to where the page's first n points are (all of them
     * when n is left out): made for the page, or caught up from the first
     * point that changed (the newest state kept before it, else the start),
     * then on through the rest. A redo puts back a line the water has since
     * moved past, so it goes back to the state kept before that line, as the
     * Pad's does. False: no water on the page. */
    var dry = { strokes: null, n: -1 };   // a page found with no water, at its length
    function back(strokes, k) {
      var best = null;
      L.snaps.forEach(function (sp) {
        if (sp.n <= k && sp.pre.every(function (q, j) { return strokes[j] === q; }) && (!best || sp.n > best.n)) best = sp;
      });
      if (best) { L.wc.restore(best.s); L.pts = strokes.slice(0, best.n); L.geo = best.g; }
      else { L.wc.reset(); L.pts = []; L.geo = 0; }
      L.snaps = L.snaps.filter(function (sp) { return best && sp.n <= best.n; });
    }
    function catchUp(strokes, n) {
      if (!W()) return false;
      if (n == null) n = strokes.length;
      var key = keyOf();
      if (!L.wc || L.key !== key || L.strokes !== strokes) {
        if (dry.strokes === strokes && dry.n === strokes.length) return false;
        if (!W().has(strokes)) { dry.strokes = strokes; dry.n = strokes.length; return false; }
        L.wc = fresh(); L.key = key; L.strokes = strokes; L.pts = []; L.snaps = []; L.settling = false; L.lapse = null; L.geo = 0;
      }
      L.wc.ground(o.ground());
      var P = L.pts, same = 0, m = Math.min(P.length, n);
      while (same < m && P[same] === strokes[same]) same++;
      // The same points, moved where they lie (Select: a move, a mirror): the
      // water is worked out again from the page's start.
      if (same === P.length && P.length && W().geo(strokes, P.length) !== L.geo) {
        L.wc.reset(); L.pts = []; L.snaps = []; L.geo = 0; L.settling = false; L.lapse = null;
      } else if (same < P.length) back(strokes, same);
      else if (L.pts.length < n) {
        var tr0 = W().track(strokes, { wc: L.wc, from: L.pts.length, page: true });
        for (var k = L.pts.length; k < n; k++) {
          if ((tr0.flags[k] & 3) && tr0.time(k) < L.wc.ms()) { back(strokes, k); break; }
        }
      }
      if (L.pts.length < n) {
        var tr = W().track(strokes, { wc: L.wc, from: L.pts.length, page: true });
        tr.reach(n);
        L.pts = strokes.slice(0, tr.at());
        L.geo = W().geo(strokes, L.pts.length);
      }
      return true;
    }
    function keep() {
      L.snaps.push({ n: L.pts.length, pre: L.pts.slice(), s: L.wc.snapshot(), g: L.geo });
      if (L.snaps.length > SNAPS) L.snaps.shift();
    }
    function reachClock(at) { for (var i = 0; i < 1e5 && !L.wc.to(at); i++); }
    /* Point k of the page, a water line's, laid on the water at its time. */
    function lay(strokes, k, first) {
      var at = ext(strokes, k + 1, null);
      reachClock(at);
      L.wc.line(strokes, k, strokes[first].wc, at, first);
      L.pts.push(strokes[k]);
      L.geo = W().mix(L.geo, strokes[k]);
    }
    /* A water point's time: the page's clock now, never before the page's
     * last point and never before the water's earliest, so it lands on the
     * step the water is at (here as in every replay). */
    function timeFor(strokes, n, t) {
      var s = sumTo(strokes, n);
      if (s.last != null && t < s.last) t = s.last;
      var e = (s.last != null && t > s.last) ? s.sum + (t - s.last) : s.sum, early = L.wc.earliest();
      // A whole ms, as a save writes it (lib/pointwrite.js), and up, so it is
      // never before the water's earliest: the water here is the water saved.
      return Math.ceil(e < early ? t + (early - e) : t);
    }

    var head = -1;   // the line under the brush: its first point's index on the page
    /* A water line begins: its point is already the page's last (flip.js
     * pushed it). Its brush, a colour for a player that does not know
     * watercolor, its time; laid. */
    function begin(f, q) {
      if (!W() || !global.SkriblBrush) return false;
      var S = f.strokes, k = S.length - 1;
      q.pen = 'water';   // so the page is known to hold water before its first line is laid
      if (!catchUp(S, k) || !L.wc) return false;
      finish();
      keep();
      var brush = global.SkriblBrush.water(), hex = brush.p.length ? W().hex(brush.p, 0.55) : '#dfe8f5';
      var r = parseInt(hex.slice(1, 3), 16), g = parseInt(hex.slice(3, 5), 16), b = parseInt(hex.slice(5, 7), 16);
      q.pen = 'water'; q.wc = brush; q.color = 'rgba(' + r + ', ' + g + ', ' + b + ', 0.55)';
      q.x = R(q.x); q.y = R(q.y); q.size = R(q.size);
      q.t = timeFor(S, k, now(f));
      head = k;
      lay(S, k, k);
      kick();
      return true;
    }
    /* A water point added to the line under the brush: as written, its time, laid. */
    function add(f, p) {
      var S = f.strokes;
      if (head < 0 || !L.wc || L.strokes !== S) { S.push(p); return; }
      var q = { x: R(p.x), y: R(p.y), color: S[head].color, size: R(p.size), t: 0, erase: false };
      q.t = timeFor(S, S.length, p.t != null ? p.t : now(f));
      S.push(q);
      lay(S, S.length - 1, head);
    }
    /* The brush comes off: where the water moved on since the last point, a
     * point where it lifted (so a replay rests it as long). How many points it added. */
    function lift(f) {
      var S = f.strokes, added = 0;
      if (head < 0 || !L.wc || L.strokes !== S || !S.length) { head = -1; return 0; }
      var last = S[S.length - 1], t = now(f);
      if (Math.max(ext(S, S.length, t), L.wc.earliest()) > ext(S, S.length, null)) {
        add(f, { x: last.x, y: last.y, size: last.size, t: t });
        added = 1;
      }
      L.wc.lift();
      head = -1;
      kick();
      return added;
    }
    /* A moment of the paper's (Wet paper, Dry paper, a tilt, Let it dry): a
     * one-point line of its own, pushed on the page (flip.js counts it a
     * group, one step of Undo). Let it dry ('done', lapse) dries the page
     * out, rims and all, as a time-lapse (lib/wetsign.js), so long as its
     * point stands (an Undo calls it off: tick). The point, or null. */
    function moment(f, what, deg, lapse) {
      if (!W()) return null;
      var S = f.strokes;
      if (!catchUp(S) || !L.wc || L.strokes !== S) { L.wc = fresh(); L.key = keyOf(); L.strokes = S; L.pts = []; L.snaps = []; L.lapse = null; catchUp(S); }
      finish();
      keep();
      var d = what === 'tilt' ? { do: 'tilt', a: Math.max(0, Math.min(60, Math.round(deg) || 0)) } : { do: what };
      var t = timeFor(S, S.length, now(f));
      var q = { x: 0, y: 0, size: 0.01, t: t, color: 'rgba(0, 0, 0, 0)', start: true, pen: 'water', wc: d };
      S.push(q);
      reachClock(ext(S, S.length, null));
      if (what === 'wet') L.wc.wet(); else if (what === 'dry') L.wc.dry(); else if (what === 'tilt') L.wc.tilt(d.a);
      L.pts.push(q);
      L.geo = W().mix(L.geo, q);
      if (what === 'done' && lapse && global.SkriblWetSign) L.lapse = { q: q, k: L.pts.length - 1, go: global.SkriblWetSign.lapse(L.wc) };
      else if (what === 'done') L.settling = true;
      kick();
      return q;
    }
    /* A drying still under way (Let it dry's time-lapse, a settling) is
     * finished at once before anything new is laid on the water: every
     * replay dries it out before its next point. */
    function finish() {
      if (!L.wc || !(L.settling || L.lapse)) return;
      for (var i = 0; i < 1e5 && !L.wc.settle(); i++);
      L.settling = false; L.lapse = null;
    }
    /* THE PAINT IS STILL MOVING (lib/wetsign.js): the page you are on, as its
     * water stands, for the drop beside Play (o.sign, told when it changes),
     * and how wet any page is, for its tile: the page you are on as it
     * stands, a page you left as you left it, any other as its picture was
     * left (SkriblWatercolor.picture's wet). Never while the Flip plays. */
    function wetness() { return !L.wc ? '' : L.wc.moving() ? 'moving' : L.wc.busy() ? 'damp' : ''; }
    function state() {
      var f = o.page();
      return !f || L.strokes !== f.strokes || o.playing() ? '' : wetness();
    }
    var told = null;
    function sign() { var s = state(); if (s !== told) { told = s; if (o.sign) o.sign(s); } }
    function wetOf(f) {
      if (!f || !W() || !W().has(f.strokes)) return '';
      if (f === o.page() && L.strokes === f.strokes) return state();
      if (f === cur && L.wc && L.strokes === f.strokes) return wetness();   // being left: not yet painted as left
      var c = clocks.get(f);
      if (c && c.wet != null && c.n === f.strokes.length) return c.wet;
      var e = pics.get(f.strokes);
      return (e && e.pic && e.pic.wet) || '';
    }

    /* The page's water, a frame at a time: run on the page's clock while it
     * is wet, a drying's settling, painted. Stops when nothing moves. */
    function tick() {
      L.raf = -1;   // in a tick: a repaint's kick books nothing (one tick a frame, never two)
      var f = o.page(), S = f && f.strokes;
      if (!S || o.playing() || !catchUp(S) || !L.wc) { L.raf = 0; sign(); return; }
      var until = global.performance.now() + 6;
      if (L.lapse && L.pts[L.lapse.k] !== L.lapse.q) L.lapse = null;   // its point undone
      if (L.lapse) { if (L.lapse.go.run(until)) L.lapse = null; }
      else if (L.settling) { if (L.wc.settle(until)) L.settling = false; }
      else if (S.length) L.wc.to(ext(S, S.length, now(f)), until);
      o.repaint();
      sign();
      L.raf = (L.lapse || L.settling || L.wc.busy() || head >= 0) ? global.requestAnimationFrame(tick) : 0;
    }
    function kick() { if (!L.raf) L.raf = global.requestAnimationFrame(tick); }

    function wo() { var s = o.size(); return { w: Math.round(s.w), h: Math.round(s.h), paper: o.paper() || '', ground: o.ground() }; }
    /* From flip.js paintFrame, before the page's ink is laid: the page's
     * water. how.current: the page you are on, being drawn (live); how.dried:
     * as it rests when played (the Flip playing, its files: the players'
     * pictures, SkriblWatercolor.pageWater, worked out ahead by ready()). */
    function paint(c, strokes, how) {
      if (!W() || !strokes) return;
      var s = o.size(), f = o.page(), dried = !!(how && how.dried);
      if (how && how.current && f && f.strokes === strokes) {
        seen(f);
        if (!catchUp(strokes) || !L.wc) { sign(); return; }
        L.wc.draw(c);
        if (L.wc.busy() || L.settling || L.lapse) kick();
        sign();
        return;
      }
      if (!W().has(strokes)) return;
      if (dried) { W().pageWater(c, strokes, wo(), !!ahead); return; }   // while worked out ahead, none made here
      // The page you are on, in its tile: its water as it stands, no picture made.
      if (L.wc && L.strokes === strokes && f && f.strokes === strokes && catchUp(strokes)) { L.wc.draw(c); return; }
      var sig = strokes.length + ':' + W().geo(strokes, strokes.length) + ':' + keyOf() + ':' + o.ground();
      var e = pics.get(strokes);
      if (!e || e.sig !== sig) {
        var pic = W().picture(strokes, { w: Math.round(s.w), h: Math.round(s.h), paper: o.paper() || '', ground: o.ground() });
        e = { sig: sig, pic: pic }; pics.set(strokes, e);
      }
      if (!e.pic) return;
      c.save();
      c.imageSmoothingEnabled = true;
      if ('imageSmoothingQuality' in c) c.imageSmoothingQuality = 'medium';   // (lib/watercolor.js lay)
      c.drawImage(e.pic, 0, 0, s.w, s.h);
      c.restore();
    }
    /* A PAGE THAT DRAWS ITSELF (Draw on, as the Flip plays): its water
     * follows the reveal, worked through the points shown so far (a frame's
     * few ms at a time, so a long way catches up over frames), and dried
     * when the last is shown. Drawn into c under the page's ink. */
    function reveal(c, f, n, exact) {   // exact: a file's, the same every time
      if (W() && f && W().has(f.strokes)) W().pageDraws(c, f.strokes, n, wo(), false, exact);
    }
    /* BEFORE THE FLIP PLAYS: every page's dried picture worked out ahead,
     * a frame's few ms at a time (SkriblWatercolor.warm), so no page waits
     * on its first showing; then go(). At once for a Flip with no paint. */
    var me = {};   // the work-ahead's own (SkriblWatercolor.warm)
    function ready(go) {
      if (ahead) ahead.stop();
      ahead = W() && W().ahead ? W().ahead(o.pages(), [], wo, function () { ahead = null; if (o.playing()) go(); }, me) : null;
      if (!ahead) go();
    }
    /* AND WHILE YOU DRAW: the pages you have left, a few ms a frame (never
     * while a line is being drawn), so Play waits on the page you are on at
     * most. Booked when you leave a page. */
    var bg = 0;
    function later() { if (!bg && W() && W().warm) bg = global.requestAnimationFrame(idle); }
    function idle() {
      bg = 0;
      if (o.playing() || ahead) return;   // Play's own ready() does it
      if (head >= 0) { later(); return; }
      var f = o.page(), list = [];
      o.pages().forEach(function (p) { if (p !== f) list.push(p.strokes); });
      if (W().known) W().known(o.pages(), wo());   // a page that draws itself keeps its steps as it is worked out
      if (!W().warm(list, wo(), global.performance.now() + 4, me)) later();
    }
    function showWet(on) { if (L.wc) { L.wc.wetness(!!on); o.repaint(); } }
    return { now: now, begin: begin, add: add, lift: lift, moment: moment, paint: paint, reveal: reveal, ready: ready, wetness: showWet, kick: kick,
             state: state, wetOf: wetOf, sign: sign,
             live: function () { return L.wc; }, drawing: function () { return head >= 0; },
             // the page you are on is wet, or drying: its water still moves
             busy: function () { return !!(L.wc && L.strokes === (o.page() || {}).strokes && (L.wc.busy() || L.settling || L.lapse)); } };
  }

  global.SkriblFlipWater = { create: create };
})(window);
