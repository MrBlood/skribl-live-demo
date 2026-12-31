/* PROTOTYPE: a line taken back, and put back, so that it is felt. Three ways to choose from, and as it is now.
 *
 * The editor's own picture changes at once, exactly as it does today: nothing here is in the drawing, its replay or what is posted. What moves is laid over it, on a canvas
 * of its own the size of the line, for a fifth of a second, and it is gone. A press while one is still going starts its own beside it; nobody waits.
 *
 *   var t = SkriblTakeBack(o);   o: { canvas, art(), unit(), size() [w, h] in drawing units, way() 'now' | 'back' | 'lift' | 'mist' | 'both' }
 *   t.hold()                     the picture as it is, before the change
 *   t.went(pts, groups)          those lines have gone;  t.came(pts, groups): those have come back
 *   t.settle()                   whatever is going is where it was going */
(function (W) {
  'use strict';
  var doc = document, still = W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)');
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }

  /* The lines, each with where in the whole of it, 0 to 1, it was drawn: one after another, or together where the pen laid them together (a mirror's copies). */
  function read(pts, groups) {
    var lines = [], at = 0, long = 0, prev = null;
    groups.forEach(function (n) {
      var q = pts.slice(at, at + n), l = { p: q, cum: [0], all: 0, erase: !!(q[0] && q[0].erase) }, i; at += n;
      if (!q.length) return;
      for (i = 1; i < q.length; i++) l.cum.push(l.all += Math.hypot(q[i].x - q[i - 1].x, q[i].y - q[i - 1].y));
      l.all = Math.max(l.all, q[0].size || 1);
      if (prev && Math.abs((q[0].t || 0) - (prev.p[0].t || 0)) < 2) { l.from = prev.from; l.share = prev.share; } else { l.from = long; l.share = l.all; long += l.all; }
      lines.push(prev = l);
    });
    return { lines: lines, long: long };
  }
  /* The first `d` (0..1) of it, or what is left after that, each piece at its own width and `pad` more on each side; `thin` for its last moment. */
  function trace(g, r, d, pad, rest, thin) {
    g.lineCap = g.lineJoin = 'round'; g.strokeStyle = g.fillStyle = '#000';
    r.lines.forEach(function (l) {
      var m = clamp((d * r.long - l.from) / l.share, 0, 1) * l.all, p = l.p, i, a, b, u, v;
      if (rest ? m >= l.all : m <= 0 && !(d > 0 && l.from === 0)) return;
      if (p.length < 2 || l.cum[p.length - 1] === 0) { g.beginPath(); g.arc(p[0].x, p[0].y, ((p[0].size || 1) / 2 + pad) * thin, 0, 6.2832); g.fill(); return; }
      for (i = 0; i + 1 < p.length; i++) {
        a = l.cum[i]; b = l.cum[i + 1];
        if (rest ? b < m : a > m) continue;
        u = rest ? clamp((m - a) / (b - a || 1), 0, 1) : 0; v = rest ? 1 : clamp((m - a) / (b - a || 1), 0, 1);
        g.lineWidth = Math.max(0.01, (Math.max(p[i].size || 1, p[i + 1].size || 1) + 2 * pad) * thin);
        g.beginPath(); g.moveTo(p[i].x + (p[i + 1].x - p[i].x) * u, p[i].y + (p[i + 1].y - p[i].y) * u); g.lineTo(p[i].x + (p[i + 1].x - p[i].x) * v, p[i].y + (p[i + 1].y - p[i].y) * v); g.stroke();
      }
    });
  }
  function alphaOf(c) { var m = /rgba?\([^,]+,[^,]+,[^,]+,\s*([\d.]+)\s*\)/.exec(c || ''); return m ? +m[1] : 1; }
  function solid(c) { var m = /rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)/.exec(c || ''); return m ? 'rgb(' + m[1] + ',' + m[2] + ',' + m[3] + ')' : c; }

  W.SkriblTakeBack = function (o) {
    var was = null, jobs = [], raf = 0;
    function k() { return o.unit(); }
    /* The picture as it is, before a change. */
    function hold() {
      if (o.way() === 'now' || still && still.matches) return;
      var a = o.art(), g; was = was || doc.createElement('canvas');
      if (was.width !== a.width || was.height !== a.height) { was.width = a.width; was.height = a.height; }
      g = was.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'copy'; g.drawImage(a, 0, 0);
    }
    function box(pts, more) {
      var x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, q = k(), c = o.canvas; pts.forEach(function (p) { var w = (p.size || 1) / 2 + 2; x0 = Math.min(x0, p.x - w); y0 = Math.min(y0, p.y - w); x1 = Math.max(x1, p.x + w); y1 = Math.max(y1, p.y + w); });
      x0 = Math.floor((x0 - more) * q); y0 = Math.floor((y0 - more) * q); x1 = Math.ceil((x1 + more) * q); y1 = Math.ceil((y1 + more) * q);
      return { x: x0, y: y0, w: Math.max(1, Math.min(x1, c.width + more * q) - x0), h: Math.max(1, Math.min(y1, c.height + more * q) - y0) };
    }
    function sheet(b, cls) {      // a canvas over that part of the drawing, in the box the zoom moves
      var c = o.canvas, v = doc.createElement('canvas'), e = parseFloat(W.getComputedStyle(c).borderTopWidth) || 0, z = (c.offsetWidth - 2 * e) / c.width, s = v.style;
      v.className = cls; v.setAttribute('aria-hidden', 'true'); v.width = b.w; v.height = b.h;
      s.cssText = 'position:absolute;pointer-events:none;z-index:2;margin:0;max-width:none;left:' + (c.offsetLeft + e + b.x * z) + 'px;top:' + (c.offsetTop + e + b.y * z) + 'px;width:' + b.w * z + 'px;height:' + b.h * z + 'px';
      c.parentNode.insertBefore(v, c.nextSibling); return v;
    }
    function ink(r, b) {      // the lines alone, as they were laid, on nothing
      var v = doc.createElement('canvas'), g; v.width = b.w; v.height = b.h; g = v.getContext('2d'); g.setTransform(k(), 0, 0, k(), -b.x, -b.y); g.lineCap = g.lineJoin = 'round';
      r.lines.forEach(function (l) {
        if (l.erase) return; var a = alphaOf(l.p[0].color), t = g, w;
        if (a < 1) { w = doc.createElement('canvas'); w.width = b.w; w.height = b.h; t = w.getContext('2d'); t.setTransform(k(), 0, 0, k(), -b.x, -b.y); t.lineCap = t.lineJoin = 'round'; }
        l.p.forEach(function (p, i) { var q = l.p[i - 1]; t.strokeStyle = t.fillStyle = solid(p.color); if (!q) { t.beginPath(); t.arc(p.x, p.y, (p.size || 1) / 2, 0, 6.2832); t.fill(); } else { t.lineWidth = p.size; t.beginPath(); t.moveTo(q.x, q.y); t.lineTo(p.x, p.y); t.stroke(); } });
        if (w) { g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = a; g.drawImage(w, 0, 0); g.restore(); }
      });
      return v;
    }
    function part(b) { var v = doc.createElement('canvas'); v.width = b.w; v.height = b.h; v.getContext('2d').drawImage(was, -b.x, -b.y); return v; }
    function job(j) { j.t0 = 0; jobs.push(j); j.at(0); if (!raf) raf = W.requestAnimationFrame(tick); }
    function tick(now) {
      raf = 0; jobs = jobs.filter(function (j) { j.t0 = j.t0 || now - 1; var t = now - j.t0; if (t >= j.ms) { j.end(); return false; } j.at(t); return true; });
      if (jobs.length) raf = W.requestAnimationFrame(tick);
    }

    /* ---- the ways ---- */
    function run(pts, groups, back) {
      var way = o.way(), r = read(pts, groups), erase = r.lines.every(function (l) { return l.erase; }), q = k(), z = o.canvas.offsetWidth / o.canvas.width * q, px = r.long * z;
      if (way === 'now' || still && still.matches || !was || !r.lines.length) return;
      if (way === 'lift' && !erase) return lift(r, pts, back);
      if (way === 'mist' && !erase) return mist(r, pts, back, false, z);
      if (way === 'both' && !erase) mist(r, pts, back, true, z);
      along(r, pts, back, px, q);
    }
    /* IT RUNS BACK: from where the pen left the paper to where it first came down. Put back, it is drawn again, the way it was drawn. */
    function along(r, pts, back, px, q) {
      var b = box(pts, 0), v = sheet(b, 'take-back'), p = part(b), g = v.getContext('2d'), ms = clamp(170 + px * 0.17, 180, back ? 320 : 360);
      job({ ms: ms, end: function () { v.remove(); }, at: function (t) {
        var e = clamp(t / ms, 0, 1), gone = 1 - Math.pow(1 - e, 2.1), thin = back ? clamp((1 - e) / 0.2, 0, 1) : 1;
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, b.w, b.h); g.setTransform(q, 0, 0, q, -b.x, -b.y);
        if (back) trace(g, r, 1 - gone, 2 / q, false, thin);
        else { trace(g, r, 0, 2 / q, true, 1); g.globalCompositeOperation = 'destination-out'; if (gone > 0) trace(g, r, gone, 2 / q, false, 1); }
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-in'; g.drawImage(p, 0, 0);
      } });
    }
    /* IT LIFTS OFF: the line comes up off the paper, whole, and is gone. Put back, it is laid down again. */
    function lift(r, pts, back) {
      var ms = back ? 260 : 230, b = box(pts, 4), under = null, v, s, p, g;
      if (!back) { under = sheet(b, 'take-back'); p = part(b); g = under.getContext('2d'); g.setTransform(k(), 0, 0, k(), -b.x, -b.y); trace(g, r, 0, 2 / k(), true, 1); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-in'; g.drawImage(p, 0, 0); }
      v = sheet(b, 'take-back'); if (under) under.after(v); v.getContext('2d').drawImage(ink(r, b), 0, 0); s = v.style;
      job({ ms: ms, end: function () { v.remove(); if (under) under.remove(); }, at: function (t) {
        var e = clamp(t / ms, 0, 1), up = back ? 1 - Math.pow(1 - e, 2.4) : Math.pow(1 - e, 2.4);
        s.transform = 'translateY(' + (-13 * up).toFixed(2) + 'px) scale(' + (1 + 0.035 * up).toFixed(4) + ')'; s.opacity = back ? clamp(1.25 - Math.pow(e, 1.7) * 1.25, 0, 1) : clamp(e * 2.2, 0, 1);
        s.filter = 'drop-shadow(0 ' + (1 + 7 * up).toFixed(1) + 'px ' + (0.6 + 1.4 * up).toFixed(1) + 'px rgba(24,14,64,' + (0.34 * (1 - up * 0.35)).toFixed(2) + '))';
      } });
    }
    /* IT GOES TO MIST, as "Draw anything" does, in a third of the time: tiny grains of its own ink, from its end to its start, that rise and are gone. Put back, they come together again. */
    function mist(r, pts, back, few, z) {
      var u = 1 / z, b = box(pts, 34 * u), p = few ? null : part(b), v = sheet(b, 'take-back'), g = v.getContext('2d'), q = k(), seed = 7, grains = [], run = few ? 200 : 190, ms = (few ? 460 : 500) * (back ? 1 : 0.74), area = 0, step;
      function chance() { seed = seed * 16807 % 2147483647; return seed / 2147483647; }
      r.lines.forEach(function (l) { l.p.forEach(function (d, i) { if (i) area += (l.cum[i] - l.cum[i - 1]) * z * Math.max(1, (d.size || 1) * z / 2.4); }); });
      step = Math.max(few ? 7 : 1.15, area / (few ? 130 : 1500));      // (screen px of line to a grain, for each hair of its width)
      r.lines.forEach(function (l) {
        var left = 0, i, d, a, w, n, m, f;
        for (i = 1; i < l.p.length; i++) {
          a = l.p[i - 1]; d = l.p[i]; w = (d.size || 1); left += (l.cum[i] - l.cum[i - 1]) * z * Math.max(1, w * z / 2.4);
          while (left >= step) {
            left -= step; f = chance(); n = chance() * 6.2832; m = Math.sqrt(chance()) * w * 0.44;
            var where = (l.from + (l.cum[i - 1] + (l.cum[i] - l.cum[i - 1]) * f) / l.all * l.share) / r.long;
            grains.push({ x: a.x + (d.x - a.x) * f + Math.cos(n) * m, y: a.y + (d.y - a.y) * f + Math.sin(n) * m, r: (0.5 + chance() * 0.75) * u * clamp(w * z / 4, 1, 2), t: (1 - where) * run + chance() * 50, life: (few ? 170 : 190) + chance() * (few ? 80 : 110), up: (6 + chance() * 15) * u, over: (chance() - 0.35) * 9 * u, sway: chance() * 6.28, c: solid(d.color), a: alphaOf(d.color) });
          }
        }
      });
      job({ ms: ms, end: function () { v.remove(); }, at: function (t) {
        if (!back) t = (few ? 400 : 430) * (1 - t / ms); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, b.w, b.h);
        if (!few) {      // (what has not let go yet is the line still)
          var gone = clamp(t / run, 0, 1); g.setTransform(q, 0, 0, q, -b.x, -b.y);
          if (back) { if (gone < 1) trace(g, r, 1 - gone, 2 / q, false, 1); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-in'; g.drawImage(p, 0, 0); }
          else { trace(g, r, 0, 2 / q, true, 1); g.globalCompositeOperation = 'destination-out'; if (gone < 1) trace(g, r, 1 - gone, 2 / q, false, 1); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-in'; g.drawImage(p, 0, 0); }
        }
        g.setTransform(q, 0, 0, q, -b.x, -b.y); g.globalCompositeOperation = 'source-over';
        grains.forEach(function (n) { var e = (t - n.t) / n.life, s; if (e <= 0 || e >= 1) return; s = 1 - Math.pow(1 - e, 3); g.globalAlpha = n.a * Math.pow(1 - e, 1.2); g.fillStyle = n.c; g.beginPath(); g.arc(n.x + n.over * s + Math.sin(n.sway + e * 4) * 1.6 * u * e, n.y - n.up * (e * 0.5 + s * 0.5), n.r * (1 - e * 0.5), 0, 6.2832); g.fill(); });
      } });
    }
    function settle() { if (raf) W.cancelAnimationFrame(raf); raf = 0; jobs.forEach(function (j) { j.end(); }); jobs = []; }
    return { hold: hold, went: function (p, g) { run(p, g, true); }, came: function (p, g) { run(p, g, false); }, settle: settle, busy: function () { return jobs.length; } };
  };
})(window);
