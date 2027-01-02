/* A LINE TAKEN BACK RUNS BACK THE WAY IT CAME (an undo you can feel: the owner's "Yes", Dec 31, to the first of three ways on a page they pressed; DECISIONS.md, "An
 * undo you can feel"). ONE module for the Pad and Flip.
 *
 * UNDO: the line goes back along itself, from where the pen left the paper to where it first came down, in about a quarter of a second (a long one a little more).
 * REDO: it is drawn again, the way it was. What was laid together goes together (a mirror's halves); what was laid one after another goes the last of it first
 * (Text's words, a Fill's bands). So a small thing taken back out of a busy drawing is SEEN to go, where it had only not been there any more. The arrow turns a
 * little with it, under the finger. Something taken back that is no line (a move, a colour, a page) changes as it always did.
 *
 * THE DRAWING HAS CHANGED ALREADY. The editor does what it always did, at once; this lays over it a piece of the picture as it was, inside as much of the line as has
 * not gone yet. So nothing here is in the drawing, its replay, its draft or what is posted, and nobody waits for it: a press while one is still going starts its own,
 * and a line begun, a replay, another page or a page out of sight ends them all where they were going. Anything wrong in here ends them too, and Undo is Undo.
 *
 *   var felt = window.SkriblTakeBack && SkriblTakeBack(-1);      just before an editor takes its last step back (-1), or puts one back (1)
 *   if (felt) felt();                                            just after it has
 *
 * A FINGER KEPT ON EITHER GOES ON, a line after a line and a little quicker as it goes, till it is lifted, slides off, or there is nothing left. The lift is not one
 * more. (Those two buttons' cards, lib/learncard.js, open from a hold only while they are grey; from a mouse's rest and from ? as ever.)
 *
 * It comes once the page is up and idle (_skribl_vendor.html), since nobody can take back a line before there is one: a first open doesn't wait for it, and where a weak
 * signal never brings it Undo and Redo are what they were. With no motion wanted nothing moves, and a hold still goes on. */
(function () {
  'use strict';
  var W = window, doc = document, FLIP = typeof undoStroke === 'function';
  var cv = doc.getElementById(FLIP ? 'pad' : 'canvas'), pair = [doc.getElementById(FLIP ? 'undo' : 'undoBtn'), doc.getElementById(FLIP ? 'redo' : 'redoBtn')];
  if (!cv || !pair[0] || !pair[1] || !W.matchMedia) return;
  var still = W.matchMedia('(prefers-reduced-motion: reduce)'), runs = [], raf = 0, mine = null, held = 0, SOFT = 1.45;
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }

  /* ---- What is about to go, or to come back ---- */
  /* The end of the longer of two drawings, where the shorter one is all the rest of it. */
  function tail(long, groups, n, g) {
    var p = long.slice(n), k = groups.slice(g);
    return p.length && k.reduce(function (a, b) { return a + b; }, 0) === p.length ? { p: p, g: k } : null;
  }
  function onPad(dir) {      // (a state is the drawing's points and lines, by the very objects: app.js makeHistoryState)
    var to = (dir < 0 ? undoStack : redoStack).slice(-1)[0], n;
    if (!to || to.image) return null;
    n = Math.min(to.strokes.length, strokes.length);
    if (n && to.strokes[n - 1] !== strokes[n - 1]) return null;
    return dir < 0 ? tail(strokes, strokeGroups, n, to.strokeGroups.length) : tail(to.strokes, to.strokeGroups, n, strokeGroups.length);
  }
  function onFlip(dir) {      // (its steps: a line, or what one tap laid, a Fill or a stamp; anything else is an entry of its own kind: flip.js undoStroke)
    var f = frame(), m = (dir < 0 ? actionLog : redoStack).slice(-1)[0], own = m && typeof m === 'object', k, n;
    if (own && m.type && m.type !== 'fill' || own && m.idx != null && m.idx !== idx) return null;
    if (dir > 0) return own && m.pts ? tail(m.pts, m.counts || [m.count], 0, 0) : null;
    k = f.strokeGroups.length - (own ? m.groups : 1);
    n = f.strokeGroups.slice(0, Math.max(0, k)).reduce(function (a, b) { return a + b; }, 0);
    return k < 0 ? null : tail(f.strokes, f.strokeGroups, n, k);
  }
  /* Whose picture is on the canvas now: once it is another's, what is still going is over something it is no part of. */
  function whose() { return FLIP ? [frame(), frame().strokes.length, cv.width] : [strokes, strokes.length, cv.width]; }
  function gone() { return playing || drawing || !mine || whose().some(function (v, i) { return v !== mine[i]; }); }

  /* ---- The lines, as this walks them ---- */
  /* Each with where in the whole of it, by the ink laid, it begins (`from`) and how much of it it is; its points in short runs of about one width, a path each. A line
     of water is wider than its brush, and Ink's feather than its pen: their run takes in what is round them. */
  function read(what, k) {
    var lines = [], all = 0, at = 0, last = null;
    what.g.forEach(function (n) {
      var q = what.p.slice(at, at + n), l = { q: q, to: [0], len: 0, parts: [] }, more, part, i, w;
      at += n;
      if (!q.length || q[0].wc && q[0].wc.do) return;      // (a moment of the paper's, wet or dry: nothing of it is drawn)
      more = 4 / k + (q[0].pen === 'water' ? (q[0].size || 1) * 0.7 + 10 : q[0].pen ? (q[0].size || 1) * 0.6 + 2 : 0);
      for (i = 1; i < q.length; i++) {
        l.to.push(l.len += Math.hypot(q[i].x - q[i - 1].x, q[i].y - q[i - 1].y));
        w = Math.max(q[i].size || 1, q[i - 1].size || 1) + more;
        if (!part || i - part.a > 24 || Math.abs(w - part.w) > Math.max(1, part.w * 0.15)) { l.parts.push(part = { a: i - 1, w: w, path: new Path2D() }); part.path.moveTo(q[i - 1].x, q[i - 1].y); }
        part.w = Math.max(part.w, w); part.z = i; part.path.lineTo(q[i].x, q[i].y);
      }
      l.wide = (q[0].size || 1) + more;
      l.len = l.len || 0.01;
      // (Laid together: it began when the one before it did.)
      if (last && q[0].t === last.q[0].t && n === last.q.length) { l.from = last.from; l.share = last.share; } else { l.from = all; l.share = Math.max(l.len, l.wide); all += l.share; }
      lines.push(last = l);
    });
    return lines.length ? { lines: lines, all: all } : null;
  }
  /* The first `d` (0 to 1) of all of it, onto `g`; `thin`, how much of its width. */
  function trace(g, r, d, thin) {
    g.lineCap = g.lineJoin = 'round'; g.strokeStyle = g.fillStyle = '#000';
    r.lines.forEach(function (l) {
      var m = (d * r.all - l.from) / l.share, end, q = l.q, u;
      if (m <= 0) return;
      end = Math.min(1, m) * l.len;
      l.tip = null;
      if (l.parts.length === 0 || l.len < 0.02) { g.beginPath(); g.arc(q[0].x, q[0].y, l.wide / 2 * thin * Math.min(1, m), 0, 6.2832); g.fill(); return; }
      l.parts.forEach(function (p) {
        if (l.to[p.a] >= end) return;
        g.lineWidth = p.w * thin;
        if (l.to[p.z] <= end) { g.stroke(p.path); return; }
        g.beginPath(); g.moveTo(q[p.a].x, q[p.a].y);
        for (var i = p.a + 1; i <= p.z; i++) {
          if (l.to[i] <= end) { g.lineTo(q[i].x, q[i].y); continue; }
          u = (end - l.to[i - 1]) / (l.to[i] - l.to[i - 1] || 1);
          l.tip = [q[i - 1].x + (q[i].x - q[i - 1].x) * u, q[i - 1].y + (q[i].y - q[i - 1].y) * u];
          g.lineTo(l.tip[0], l.tip[1]);
          break;
        }
        g.stroke();
      });
    });
  }

  /* WATER HAS NO HARD END: where a wash has got to, going or coming, it thins away over its own width. (All of the round end of the path is inside what is full.) */
  function thinned(g, r) {
    r.lines.forEach(function (l) {
      if (!l.tip || l.q[0].pen !== 'water') return;
      var x = l.tip[0], y = l.tip[1], z = l.wide * SOFT, f = g.createRadialGradient(x, y, 0, x, y, z);
      [[0, 1], [0.36, 1], [0.55, 0.72], [0.78, 0.24], [1, 0]].forEach(function (s) { f.addColorStop(s[0], 'rgba(0,0,0,' + s[1] + ')'); });
      g.fillStyle = f; g.fillRect(x - z, y - z, 2 * z, 2 * z);
    });
  }

  /* ---- The piece of the picture they are in ---- */
  /* In the canvas's own dots, and no more than the canvas has. EACH OF ITS SIDES IS ON ONE OF THE SCREEN'S DOTS that is one of the canvas's too, or as near as makes no
     difference (there is mostly one within a few; with none in a hundred, the canvas's own side is): a browser lays a canvas on whole dots of the screen, and a side between
     two of them would have everything in this piece a hair off the same thing under it, a hop as it comes and another as it goes. THE iPHONE'S ENGINE LAYS IT ON WHOLE px,
     two or three dots each (asked of it, Dec 31): `by`, so many dots at a time. Where a px is a dot and a bit there is no such engine, and it is a dot. */
  function side(v, step, top, by, up) {
    var n = Math.min(top, (up ? Math.ceil(v / step / by) : Math.max(0, Math.floor(v / step / by))) * by), best = up ? top : 0, off = 1, i, o;
    for (i = n; off > 0.03 && i >= 0 && i <= top && Math.abs(i - n) < 110 * by; i += up ? by : -by) { o = Math.abs(i * step - Math.round(i * step)); if (o < off) { off = o; best = i; } }
    return off > 0.06 ? up ? top : 0 : best;
  }
  function place(r, k) {
    var x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, dots = W.devicePixelRatio || 1, at = cv.getBoundingClientRect(), up = cv.parentNode.getBoundingClientRect(), cs = W.getComputedStyle(cv);
    var zoom = at.width / cv.offsetWidth || 1, e = (parseFloat(cs.borderTopWidth) || 0) * zoom, flat = Math.abs(zoom - 1) < 0.004, on = function (v) { return flat ? Math.round(v * dots) : v * dots; };
    // (The screen's dots are counted from the page's corner, or from its parent's where that is a layer the browser moves by itself: Flip's.)
    var own = /transform/.test(W.getComputedStyle(cv.parentNode).willChange), ox = own ? up.left : 0, oy = own ? up.top : 0;
    var L = on(at.left - ox + e), T = on(at.top - oy + e), nw = on(at.right - ox) - on(e) - L, nh = on(at.bottom - oy) - on(e) - T, sx = cv.width / nw, sy = cv.height / nh, a, b, c, d;
    r.lines.forEach(function (l) {
      var w = l.parts.reduce(function (v, p) { return Math.max(v, p.w); }, l.wide) / 2 + 1;
      l.q.forEach(function (p) { x0 = Math.min(x0, p.x - w); y0 = Math.min(y0, p.y - w); x1 = Math.max(x1, p.x + w); y1 = Math.max(y1, p.y + w); });
    });
    if (!(nw > 0 && nh > 0) || x1 * k <= 0 || y1 * k <= 0 || x0 * k >= cv.width || y0 * k >= cv.height) return null;      // (off the paper)
    var by = dots % 1 ? 1 : dots;
    a = side(x0 * k, sx, nw, by); b = side(y0 * k, sy, nh, by); c = side(x1 * k, sx, nw, by, true); d = side(y1 * k, sy, nh, by, true);
    function css(v) { return v / dots / zoom + 'px'; }
    return { x: Math.round(a * sx), y: Math.round(b * sy), w: Math.round(c * sx) - Math.round(a * sx), h: Math.round(d * sy) - Math.round(b * sy), k: k, z: 1 / sx / dots / zoom,
      css: 'left:' + css(L + a - (up.left - ox) * dots) + ';top:' + css(T + b - (up.top - oy) * dots) + ';width:' + css(c - a) + ';height:' + css(d - b) + ';z-index:' + cs.zIndex };
  }
  function sheet(b) { var c = doc.createElement('canvas'); c.width = b.w; c.height = b.h; return c; }
  /* The picture there. Flip's page is all in its one canvas. The Pad's canvas has the ink alone, and for ink that covers what it is on, going, that is all there is to
     show. Anything else (a line coming, what an eraser took, ink that is seen through) needs what is UNDER the ink too, as it is seen: the paper, its grain, a photo and
     the water, each on the canvas's own box. What lies over the ink (somebody's lines drawn back on, the grain's shadow, the grid) lies over this as well. */
  function picture(b, under) {
    var c = sheet(b), g = c.getContext('2d'), size, e, s, r;
    if (!FLIP && under) {
      g.fillStyle = bgColor; g.fillRect(0, 0, b.w, b.h);
      for (e = cv.parentNode.firstElementChild; e && e !== cv; e = e.nextElementSibling) {
        s = W.getComputedStyle(e);
        if (!e.getClientRects().length || s.visibility !== 'visible') continue;      // (a softened photo is not shown itself: the canvas next to it shows it, lib/photoblur.js)
        g.save(); g.globalAlpha = parseFloat(s.opacity);
        if (e.tagName === 'CANVAS' && e.width && e.height) g.drawImage(e, b.x * e.width / cv.width, b.y * e.height / cv.height, b.w * e.width / cv.width, b.h * e.height / cv.height, 0, 0, b.w, b.h);
        else if (e.tagName === 'IMG' && e.naturalWidth) {
          size = getCanvasLogicalSize(); g.setTransform(b.k, 0, 0, b.k, -b.x, -b.y); r = W.SkriblPhotoFit.rect(e.naturalWidth, e.naturalHeight, size.width, size.height, { fit: photoFit, offX: photoOffsetX, offY: photoOffsetY, zoom: photoZoom });
          g.drawImage(e, r.x, r.y, r.w, r.h);
        }
        g.restore();
      }
    }
    g.drawImage(cv, b.x, b.y, b.w, b.h, 0, 0, b.w, b.h);
    return c;
  }

  /* THE PAD'S FIRST UNDO OF A TAKE THAT BEGAN ON SOMETHING IS PAINTED A MOMENT LATE: that picture has to be unpacked first (app.js restoreHistoryState). (Blank paper has
     none since Jan 1; a drawing from before then may still bring one.) It is unpacked as the take's next line is laid, so it is there for it (as editor_post.js baseDecoded
     does for the sheet); and pressed sooner than that, this waits for the canvas, or the whole line would stand there under what is going, and jump. */
  function unpacked(src) { return !src || !!(_baseImgCache && _baseImgCache.src === src && _baseImgCache.img.complete); }
  var asked = null;
  function unpack() {
    var src = preRecordSnapshot, img;
    if (unpacked(src) || asked === src) return;
    asked = src; img = new Image();
    img.onload = function () { if (src === preRecordSnapshot && !unpacked(src)) _baseImgCache = { src: src, img: img }; };
    img.src = src;
  }
  if (!FLIP) doc.addEventListener('pointerup', function () { setTimeout(unpack, 60); }, true);

  /* ---- Going, and coming ---- */
  function run(dir, r, b, was, base) {
    var v = sheet(b), g = v.getContext('2d'), long = r.all * b.k * b.z, ms = clamp(170 + long * 0.17, 180, dir < 0 ? 320 : 360) * (held ? 0.8 : 1), t0 = 0, whole = false, late = 0;
    var wet = r.lines.some(function (l) { return l.q[0].pen === 'water'; }), far = wet ? r.lines[0].wide * SOFT / r.all : 0;      // (far: how much of the whole a wash takes to thin away)
    v.className = 'take-back'; v.setAttribute('aria-hidden', 'true');
    v.style.cssText = 'position:absolute;pointer-events:none;margin:0;max-width:none;' + b.css;
    function on(mode, inside) { g.globalCompositeOperation = mode; if (inside) g.setTransform(b.k, 0, 0, b.k, -b.x, -b.y); else g.setTransform(1, 0, 0, 1, 0, 0); }
    function as(d, thin) { on('source-over'); g.clearRect(0, 0, b.w, b.h); on('source-over', true); trace(g, r, d, thin); if (wet) { on('destination-out', true); thinned(g, r); } on('source-in'); g.drawImage(was, 0, 0); }
    return {
      dir: dir,
      at: function (now) {      // false: it is where it was going
        if (base && !unpacked(base) && late++ < 20) return true;
        t0 = t0 || now - 12;
        var e = clamp((now - t0) / ms, 0, 1), d = 1 - Math.pow(1 - e, 2.1);
        if (e >= 1) return false;
        if (dir < 0) as(1 - d, clamp((1 - e) / 0.2, 0, 1));      // what has not gone yet, as it was; and the last of it closes where the pen first touched
        else {      // the paper as it was, where the line has not come yet
          if (!whole) { whole = true; as(1, 1); }
          on('destination-out', true); trace(g, r, d * (1 + far) - far, 1);
          if (wet) thinned(g, r);
        }
        if (!v.parentNode) cv.parentNode.insertBefore(v, cv.nextSibling);
        return true;
      },
      end: function () { v.remove(); v.width = v.height = was.width = was.height = 0; }
    };
  }
  function tick(now) {
    raf = 0;
    try {
      if (gone()) return settle();
      runs = runs.filter(function (r) { var on = r.at(now); if (!on) r.end(); return on; });
      if (runs.length) raf = W.requestAnimationFrame(tick);
    } catch (e) { settle(); }
  }
  function settle() {
    if (raf) W.cancelAnimationFrame(raf);
    raf = 0; runs.forEach(function (r) { r.end(); }); runs = [];
  }
  /* The arrow turns a little the way it goes, and comes back; under a finger that is kept there it stays turned. */
  function tug(dir, stay) {
    var a = pair[dir < 0 ? 0 : 1].querySelector('svg'), far = 'rotate(' + dir * 26 + 'deg)';
    if (still.matches || !a || !a.animate) return;
    if (a.__tug) a.__tug.cancel();
    a.__tug = stay ? a.animate([{ transform: far }, { transform: far }], { duration: 60000 })
      : a.animate([{ transform: held ? far : 'none' }, { transform: far, offset: 0.32, easing: 'cubic-bezier(0.3, 0, 0.3, 1)' }, { transform: 'rotate(' + dir * -5 + 'deg)', offset: 0.72 }, { transform: 'none' }], { duration: 300, easing: 'cubic-bezier(0.2, 0.7, 0.3, 1)' });
  }

  W.SkriblTakeBack = function (dir) {
    try {
      if (!held) tug(dir);
      if (still.matches || playing || drawing || doc.hidden) return null;
      if (runs.length && (gone() || runs[0].dir !== dir)) settle();
      var what = FLIP ? onFlip(dir) : onPad(dir), k = FLIP ? RS : cv.width / getCanvasLogicalSize().width, r = what && read(what, k), b = r && place(r, k), was, n = whose()[1], base = !FLIP && strokes.length < PAD_KEEP_MIN_POINTS && (dir < 0 ? undoStack : redoStack).slice(-1)[0].base;      // (a busy drawing's canvas is kept, and laid at once: editor_draw.js)
      if (b) was = picture(b, dir > 0 || r.lines.some(function (l) { return l.q[0].erase || l.q[0].pen === 'water' || !FLIP && anyStrokeAlpha(l.q[0].color) < 1; }));
      if (!was) return null;
      return function () {
        try {
          if (whose()[1] - n !== dir * what.p.length) return settle();      // (it took back something else)
          mine = whose();
          runs.push(run(dir, r, b, was, base));
          runs[runs.length - 1].at(W.performance.now());
          if (!raf) raf = W.requestAnimationFrame(tick);
        } catch (e) { settle(); }
      };
    } catch (e) { settle(); return null; }
  };
  doc.addEventListener('pointerdown', function (e) { if (runs.length && !(e.target.closest && e.target.closest('#undo, #redo, #undoBtn, #redoBtn'))) settle(); }, true);
  doc.addEventListener('visibilitychange', settle);

  /* ---- A finger kept on it ---- */
  var HOLD = 420, OFF = 36, down = null, lifted = -1e4;
  function rest() {      // (it goes on no more: the arrow comes back, though the finger may be there still)
    if (!down) return;
    clearTimeout(down.t);
    if (held) tug(down.dir);
    held = 0;
  }
  function lift() { rest(); if (down && down.ran) lifted = W.performance.now(); down = null; }
  pair.forEach(function (b, i) {
    b.addEventListener('pointerdown', function (e) {
      if (e.button || !e.isPrimary || b.disabled) return;
      lift();
      var me = down = { dir: i ? 1 : -1, id: e.pointerId, x: e.clientX, y: e.clientY, ran: 0 };
      me.t = setTimeout(function on() {
        if (b.disabled) return rest();
        if (!me.ran++) { held = 1; tug(me.dir, true); }
        b.click();
        me.t = setTimeout(on, Math.max(85, 200 - me.ran * 12));
      }, HOLD);
    });
  });
  /* GREY, there is nothing for a hold to do, and it has its card (lib/learncard.js): a grey button is where somebody asks why. It takes no pointer itself, so it is found
     by where the finger came down. (A check meets the cards only where it asks for them.) */
  doc.addEventListener('pointerdown', function (e) {
    var C = W.SkriblLearnCard;
    if (e.pointerType === 'mouse' || !e.isPrimary || !C || navigator.webdriver && W.__skriblLearnForce !== true) return;
    pair.forEach(function (b) {
      var r = b.getBoundingClientRect();
      if (!b.disabled || e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom || W.getComputedStyle(b).visibility !== 'visible') return;
      lift();
      down = { dir: 0, id: e.pointerId, x: e.clientX, y: e.clientY, ran: 0, t: setTimeout(function () { if (C.on()) C.open(b); }, HOLD + 80) };
    });
  }, true);
  // (Heard wherever it is lifted: a button gone grey under the finger hears nothing.)
  ['pointerup', 'pointercancel'].forEach(function (k) { doc.addEventListener(k, function (e) { if (down && e.pointerId === down.id) lift(); }, true); });
  doc.addEventListener('pointermove', function (e) { if (down && e.pointerId === down.id && Math.hypot(e.clientX - down.x, e.clientY - down.y) > OFF) rest(); }, true);
  W.addEventListener('blur', lift);
  // The lift is not one more; nor is it a press on the papers, which take Undo's place once it has nothing left.
  doc.addEventListener('click', function (e) {
    if (e.isTrusted && W.performance.now() - lifted < 400 && e.target.closest && e.target.closest('#undo, #redo, #undoBtn, #redoBtn, #paperBtn')) { lifted = -1e4; e.preventDefault(); e.stopImmediatePropagation(); }
  }, true);
})();
