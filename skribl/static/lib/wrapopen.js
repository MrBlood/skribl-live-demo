/* THE PAPER COMES OFF (Wrap, step 3; DECISIONS.md, "Wrap, mocked", answers 5,
 * 7 and 8), one module for every player that shows a wrapped drawing.
 *
 * The paper over a drawing is the button that opens it: a tap anywhere on it,
 * or on its small Open tag in the corner (a bow and the word: crisp, an edge,
 * no shadow). It comes off the artist's way, Lift, Slide, Peel (the way until
 * they pick) or Unwrap, and the drawing begins a third of the way in, so the
 * opening shows it beginning. Reduce Motion: a fade. Once open, it stays
 * open: the paper leaves the page, so a replay, a loop or a scrub plays the
 * drawing alone. Nothing remembers who opened what; it is wrapped every visit.
 *
 * Fetched only for a wrapped post (the link page's SKRIBL_WRAPOPEN, as
 * lib/recolorplay.js is only for a drawing with recolours), and it fetches
 * its own few rules (wrapopen.css, the page's SKRIBL_WRAPOPEN_CSS), so a
 * drawing without a paper pays nothing for either.
 *
 *   SkriblWrapOpen.cover(img, p, tap, next, under, own, bare)  -> { open(quick), took }
 *     img    the paper's picture over the drawing; its box is the drawing's.
 *            A canvas for one that draws itself (Before Play), on its ground:
 *            lib/paperdraws.js, fetched for it alone (the page's
 *            SKRIBL_PAPERDRAWS), draws it, and it comes off as it stands
 *     p      the wrap's paper as stored: its `off`, 'lift' | 'slide' |
 *            'peel' | 'unwrap' (anything else is Peel)
 *     tap    what a tap on the paper does: the player's Play, which opens it
 *     next   where the keyboard goes once the paper is opened from it (the
 *            player's Play, now Pause), so focus is never left on nothing
 *     under  what rides the drawing (the player's nib): it stays under the
 *            paper (z-index 1; the paper is 2) until the paper has gone, so
 *            it shows only where the paper has left
 *     own    a tag the page drew itself (the in-post player's, in its macro,
 *            aria-hidden): there the player's box is the button, so this is
 *            only the paper's look, and needs no tap or next
 *     bare   what a paper that peels uncovers while it is held: the
 *            drawing's ground (a card's `under`); none, the page's own
 *            ground under the paper (the link page's canvas-wrap)
 *   open()       takes the paper off and says how long the drawing waits (ms)
 *   open(true)   for a scrub: the paper goes in a moment, and nothing waits
 *   took         after open(), how long the paper takes from there (ms): the
 *                gift's tune hands over by it (a paper let go past a third,
 *                the rest of its way)
 *
 *   A paper that peels, with a tap to play, rests with its corner turned and
 *   a finger takes it (PEEL BY HAND, byHand, below); its canvas says how
 *   much of the way it has come off (data-gone, 0 to 1).
 *
 *   SkriblWrapOpen.card(el, me, wrap)
 *     the in-post player (inlineplayer.js), for a box that says
 *     data-skribl-wrap (the paper's address, and its ground for one that
 *     draws itself; `off` 'peel' and the drawing's ground, `under`, for one
 *     that peels): the paper over the drawing, and me.opening, which the
 *     player calls at the tap or a scrub and which says how long it waits
 *     (and, as its `took`, how long the paper takes from there)
 *
 * The four ways are the mock's own, in the owner's rounds: Peel a page curl,
 * the crease moving from the bottom right corner, the paper's back with its
 * pattern faint and mirrored, light on the fold, a thin crease shadow on the
 * drawing ("peel does not look like it's peeling"); Unwrap four folds meeting
 * at the bow, each peeled back from the middle to its own edge, left, right,
 * bottom, top ("unwrap should peel the 4 parts back").
 */
(function (global) {
  'use strict';
  var MS = { lift: 800, slide: 900, peel: 1500, unwrap: 2200 }, FADE = 400, QUICK = 180, LEAD = 0.35;
  // Peel by hand (byHand): its curl, the corner at rest, where a finger takes it, letting go.
  var K = 0.78, FOOT = 0.2, MOST = 64, REACH = 16, SQUARE = 48, SLOP = 8, BACK = 350, SETTLE = 200, THIRD = 1 / 3, FLICK = 0.6, BARE = 300;
  var BOW = '<svg viewBox="0 0 20 20" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 8.5C8 5 4 4.5 4 7s4 2.5 6 1.5zM10 8.5c2-3.5 6-4 6-1.5s-4 2.5-6 1.5zM10 8.5l-3 6M10 8.5l3 6"/></svg>';

  function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function out(t) { return 1 - Math.pow(1 - t, 3); }
  function still() { return !!(global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches); }
  /* ITS RULES ARE A SHEET (wrapopen.css), fetched once, the first time a
     paper is covered: CSS in a script's string is CSS no colour audit reads
     (verify_surfaces). Until the sheet is here the button stays hidden, so
     the tag is never seen unstyled; the paper is the plain picture meanwhile,
     and Play still opens it. */
  var sheet = null;
  function styled(btn) {
    if (!sheet) {
      var href = global.SKRIBL_WRAPOPEN_CSS;
      sheet = { ready: href ? new Promise(function (ok) {
        var l = document.createElement('link');
        l.rel = 'stylesheet';
        l.href = href;
        l.onload = function () { ok(true); };
        l.onerror = function () { ok(false); };
        document.head.appendChild(l);
      }) : Promise.resolve(false) };
    }
    btn.hidden = true;
    sheet.ready.then(function (ok) { if (ok) btn.hidden = false; });
  }

  /* The part of polygon R on one side of a line: where (p - c).u is past d
     (near false), or short of it (near true). */
  function cut(R, c, u, d, near) {
    var out = [], i, a, b, sa, sb, ia, ib, k;
    for (i = 0; i < R.length; i++) {
      a = R[i]; b = R[(i + 1) % R.length];
      sa = (a[0] - c[0]) * u[0] + (a[1] - c[1]) * u[1] - d;
      sb = (b[0] - c[0]) * u[0] + (b[1] - c[1]) * u[1] - d;
      ia = near ? sa < 0 : sa >= 0; ib = near ? sb < 0 : sb >= 0;
      if (ia) out.push(a);
      if (ia !== ib) { k = sa / (sa - sb); out.push([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]); }
    }
    return out;
  }
  function trace(g, P) {
    g.beginPath();
    for (var i = 0; i < P.length; i++) { if (i) g.lineTo(P[i][0], P[i][1]); else g.moveTo(P[i][0], P[i][1]); }
    g.closePath();
  }

  /* ONE PART PEELING BACK: `region` the part of the paper, `c` where the peel
     starts, `u` the way it travels, `d` how far the crease has gone, `k` how
     far the curl lies back. The part not yet reached stays; the part reached
     turns over across the crease (a reflection, stretched by k). A paper
     held by a finger (`o`, PEEL BY HAND below) paints what the crease has
     passed in the drawing's bare ground (o.bare) while the drawing has not
     begun, and fades it (o.fade) as it begins, so what the drawing starts
     on comes in softly; and leaves the part not reached to the paper under
     it (o.keep 0), or draws it as see-through as the artist made it. */
  function peelPart(g, P, W, H, region, c, u, d, k, o) {
    var ka = o ? o.keep : 1;
    if (d <= 0) { if (ka && P) { g.save(); trace(g, region); g.clip(); g.globalAlpha = ka; g.drawImage(P, 0, 0); g.restore(); } return; }
    var keep = cut(region, c, u, d, false), gone = cut(region, c, u, d, true),
        f0 = [c[0] + u[0] * d, c[1] + u[1] * d], f1, sh;
    if (gone.length) {   // the crease's shadow on the drawing, just past the fold, short and close
      g.save(); trace(g, gone); g.clip();
      if (o && o.bare && o.fade > 0) { g.globalAlpha = o.fade; g.fillStyle = o.bare; g.fillRect(0, 0, W, H); g.globalAlpha = 1; }
      f1 = [f0[0] - u[0] * H * 0.05, f0[1] - u[1] * H * 0.05];
      sh = g.createLinearGradient(f0[0], f0[1], f1[0], f1[1]);
      sh.addColorStop(0, 'rgba(31,27,46,.22)'); sh.addColorStop(1, 'rgba(31,27,46,0)');
      g.fillStyle = sh; g.fillRect(0, 0, W, H); g.restore();
    }
    if (keep.length && ka && P) { g.save(); trace(g, keep); g.clip(); g.globalAlpha = ka; g.drawImage(P, 0, 0); g.restore(); }
    if (!gone.length) return;
    var m = 1 + k, a = 1 - m * u[0] * u[0], b = -m * u[0] * u[1], e = 1 - m * u[1] * u[1],
        q = m * (d + c[0] * u[0] + c[1] * u[1]);
    // the paper's back: warm white, its pattern faint and mirrored, light on the fold
    g.save(); g.setTransform(a, b, b, e, q * u[0], q * u[1]); trace(g, gone); g.clip();
    g.fillStyle = '#fffdf8'; g.fillRect(-W, -H, 3 * W, 3 * H);
    if (P) { g.globalAlpha = 0.28; g.drawImage(P, 0, 0); g.globalAlpha = 1; }
    g.setTransform(1, 0, 0, 1, 0, 0);
    f1 = [f0[0] + u[0] * d * k, f0[1] + u[1] * d * k];
    sh = g.createLinearGradient(f0[0], f0[1], f1[0], f1[1]);
    sh.addColorStop(0, 'rgba(255,255,255,.7)'); sh.addColorStop(0.2, 'rgba(255,255,255,0)'); sh.addColorStop(1, 'rgba(150,120,80,.3)');
    g.fillStyle = sh; g.fillRect(0, 0, W, H); g.restore();
    g.save(); g.setTransform(a, b, b, e, q * u[0], q * u[1]); trace(g, gone); g.setTransform(1, 0, 0, 1, 0, 0);
    g.strokeStyle = 'rgba(31,27,46,.42)'; g.lineWidth = Math.max(1, W / 600); g.stroke(); g.restore();
  }
  // PEEL: from the bottom right corner, toward the top left.
  function peel(g, P, W, H, e) {
    var L = Math.sqrt(W * W + H * H * 0.6724), u = [-W / L, -H * 0.82 / L], far = -W * u[0] - H * u[1];
    peelPart(g, P, W, H, [[0, 0], [W, 0], [W, H], [0, H]], [W, H], u, e * far * 1.02, 0.78);
  }
  /* UNWRAP: the four folds of a wrapped box meet at the bow, and each peels
     back from the middle to its own edge in turn. */
  function unwrap(g, P, W, H, t) {
    var C = [W / 2, H / 2], parts = [
      [0, [C, [0, 0], [0, H]], [-1, 0], W / 2],
      [0.16, [C, [W, H], [W, 0]], [1, 0], W / 2],
      [0.32, [C, [0, H], [W, H]], [0, 1], H / 2],
      [0.48, [C, [W, 0], [0, 0]], [0, -1], H / 2]];
    for (var i = parts.length - 1; i >= 0; i--) {
      var p = parts[i], lt = Math.min(1, Math.max(0, (t - p[0]) / 0.52));
      if (lt < 1) peelPart(g, P, W, H, p[1], C, p[2], ease(lt) * p[3] * 1.9, 0.7);
    }
  }
  // One frame of the paper `t` of the way off (0..1).
  function paint(g, P, W, H, how, t) {
    var e = ease(t);
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, W, H);
    if (how === 'fade' || how === 'lift') {   // LIFT: it rises a little, grows a little, and fades
      g.globalAlpha = 1 - e;
      if (how === 'lift') { g.translate(W / 2, H / 2); g.scale(1 + 0.04 * e, 1 + 0.04 * e); g.translate(-W / 2, -H / 2 - 0.05 * H * e); }
      g.drawImage(P, 0, 0);
      g.globalAlpha = 1;
    } else if (how === 'slide') {             // SLIDE: it glides off to the side, turning a touch
      g.translate(W * 1.08 * e, 0); g.rotate(0.09 * e); g.drawImage(P, 0, 0);
    } else if (how === 'unwrap') unwrap(g, P, W, H, t);
    else peel(g, P, W, H, e);
    g.setTransform(1, 0, 0, 1, 0, 0);
  }

  /* PEEL BY HAND (W5; DECISIONS.md, "Peel the wrapping with a finger", the
     owner's "All yes", Dec 18). A paper that peels rests with its bottom
     right corner turned back, Peel's own first moment, as the Gallery's tile
     turns it: its foot along the bottom a fifth of the drawing's shorter
     side, never past 64px. A finger, or the mouse, that takes the corner
     (all of it, the paper turned back to its tip, and 16px around it, never
     less than a fingertip's) pulls it: the corner moves with the finger,
     and what the paper uncovers is the drawing's bare ground (`bare`), never
     the drawing, so nothing plays under a paper still held. Let go past a
     third of the way (or flicked toward the top left) and it comes off by
     itself, the rest of Peel's 1.5 s from where it is, and the drawing
     begins as it is let go:
     `go`, the player's Play, whose open() finds the paper on its way and
     waits nothing. Let go short and it lies back down in 0.35 s. A tap,
     Enter or Play takes it off as before, from where the corner rests.
     Reduce Motion: the corner still follows the finger (the finger moves
     it); let go, it fades, or settles back in 0.2 s. One canvas does it all
     (.wrap-corner, then .wrap-off as it comes off), over the paper's picture
     until the drawing begins and in its place after. */
  function byHand(img, host, btn, bare, go) {
    var cv = document.createElement('canvas'), g = cv.getContext('2d'), grip = document.createElement('span'),
        R = null, W = 0, H = 0, s = 1, P = null, kept = false, alpha = 1, u = null, d = 0, rest = 0,
        pull = null, raf = 0, hush = 0, state = 'rest', begun = 0, ended = null, ro = null,
        me = { took: 0 };
    cv.className = 'wrap-corner';
    cv.style.cssText = 'position:absolute;inset:0;margin:auto;width:var(--dw,100%);height:var(--dh,100%);pointer-events:none;z-index:2';
    grip.className = 'wrap-grip';
    host.insertBefore(cv, img.nextSibling);
    btn.appendChild(grip);

    // Peel's own way across the paper, from its bottom right toward the top left; how far that way goes.
    function way() { var L = Math.sqrt(W * W + H * H * 0.6724); return [-W / L, -H * 0.82 / L]; }
    function far(v) { return -W * v[0] - H * v[1]; }
    // The paper as it stands at the canvas's size (one that draws itself on its ground), or none until it is here.
    function picture() {
      if (kept) return P;
      if (!(img.getContext || img.complete && img.naturalWidth > 0) || !W) return null;
      if (!P || img.getContext) {
        P = P || document.createElement('canvas');
        P.width = W; P.height = H;
        var x = P.getContext('2d');
        if (img.getContext) { x.fillStyle = img.style.backgroundColor; x.fillRect(0, 0, W, H); }
        x.drawImage(img, 0, 0, W, H);
      }
      return P;
    }
    /* The box, the corner at rest, and the grip a finger takes it by: the
       whole turned corner, what it uncovers and the paper turned back over
       it (to its tip, where a finger goes first), and 16px around it, never
       less than a fingertip's (grown about the corner to a 32px foot). */
    function size() {
      var r = img.getBoundingClientRect(), S = Math.min(global.devicePixelRatio || 1, 2), w = r.width, h = r.height,
          nW = Math.max(1, Math.round(w * S)), nH = Math.max(1, Math.round(h * S)), foot, z, U, n, pts, gw, gh;
      if (w < 2 || h < 2) return false;
      if (nW !== W || nH !== H) { cv.width = W = nW; cv.height = H = nH; R = [[0, 0], [W, 0], [W, H], [0, H]]; if (!kept) P = null; }
      s = S;
      U = way();
      foot = Math.min(FOOT * Math.min(w, h), MOST);
      rest = foot * S * W / Math.sqrt(W * W + H * H * 0.6724);
      if (state === 'rest') { u = U; d = rest; }
      z = Math.max(1, (SQUARE - REACH) / foot);
      n = (1 + K) * rest / S * z;   // the tip, from the corner (CSS px)
      pts = [[-(foot * z + REACH), 0], [U[0] * (n + REACH), U[1] * (n + REACH)], [0, -(foot * z * w / (0.82 * h) + REACH)], [0, 0]];
      gw = -Math.min(pts[0][0], pts[1][0]);
      gh = -Math.min(pts[1][1], pts[2][1]);
      grip.style.width = gw + 'px';
      grip.style.height = gh + 'px';
      grip.style.clipPath = 'polygon(' + pts.map(function (p) { return (p[0] + gw).toFixed(1) + 'px ' + (p[1] + gh).toFixed(1) + 'px'; }).join(',') + ')';
      return true;
    }
    function paint() {
      var pic = picture();
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.clearRect(0, 0, W, H);
      // At rest, nothing until the paper itself is here: a corner turned on nothing would show the drawing.
      if (R && (pic || begun)) peelPart(g, pic, W, H, R, [W, H], u, d, K, { keep: begun ? alpha : 0, bare: bare,
        fade: begun ? 1 - (performance.now() - begun) / BARE : 1 });
      cv.setAttribute('data-gone', part().toFixed(3));   // how much of the way it has come off, for a page (and a check) to read
    }
    function tip() { return [W + (1 + K) * d * u[0], H + (1 + K) * d * u[1]]; }
    // The corner where the finger has it (device px): the crease halfway, stretched as Peel lies its curl back.
    function at(t) {
      var x = Math.min(t[0], W) - W, y = Math.min(t[1], H) - H, n = Math.sqrt(x * x + y * y);
      if (n < 0.5) { u = way(); d = 0; } else { u = [x / n, y / n]; d = n / (1 + K); }
    }
    function part() { var f = far(u); return f > 0 ? d / f : 1; }   // how much of the way it has gone
    function run(ms, step, then) {
      global.cancelAnimationFrame(raf);
      var t0 = performance.now();
      raf = global.requestAnimationFrame(function f(now) {
        var t = Math.min(1, Math.max(0, now - t0) / ms);
        step(t);
        if (t < 1) raf = global.requestAnimationFrame(f);
        else { raf = 0; if (then) then(); }
      });
    }
    function finish() {
      global.cancelAnimationFrame(raf);
      raf = 0;
      state = 'gone';
      cv.remove();
      grip.remove();
      if (ro) ro.disconnect();
      if (ended) ended();
    }
    function fade(ms) {
      paint();
      run(ms, function (t) { cv.style.opacity = String(1 - t); }, finish);
    }
    // LET GO SHORT: it lies back down where it rests.
    function back() {
      var t0 = tip(), u1 = way(), t1 = [W + (1 + K) * rest * u1[0], H + (1 + K) * rest * u1[1]], snap;
      state = 'back';
      function settled() { state = 'rest'; u = u1; d = rest; paint(); }
      if (still()) {
        snap = document.createElement('canvas');
        snap.width = W; snap.height = H;
        snap.getContext('2d').drawImage(cv, 0, 0);
        u = u1; d = rest;
        return run(SETTLE, function (t) { paint(); g.globalAlpha = 1 - t; g.drawImage(snap, 0, 0); g.globalAlpha = 1; }, settled);
      }
      run(BACK, function (t) { var k = out(t); at([t0[0] + (t1[0] - t0[0]) * k, t0[1] + (t1[1] - t0[1]) * k]); paint(); }, settled);
    }
    // LET GO PAST A THIRD: the rest of the way, from where it is; the player plays.
    function off() {
      var d0 = d, d1 = far(u) * 1.02, ms = Math.max(220, Math.round((1 - Math.min(1, part())) * MS.peel));
      state = 'going';
      btn.classList.add('going');
      me.ends = performance.now() + ms;
      if (!still()) run(ms, function (t) { d = d0 + (d1 - d0) * out(t); paint(); }, function () { if (begun) finish(); });
      go();
    }

    grip.addEventListener('pointerdown', function (e) {
      if (state !== 'rest' || pull || e.button > 0 || !size()) return;
      pull = { id: e.pointerId, x: e.clientX, y: e.clientY, t: tip(), moved: false, hist: [[e.timeStamp, e.clientX, e.clientY]] };
      e.stopPropagation();   // the corner's, not a sheet's swipe around it
      try { grip.setPointerCapture(e.pointerId); } catch (x) {}
    });
    grip.addEventListener('pointermove', function (e) {
      if (!pull || e.pointerId !== pull.id) return;
      var dx = e.clientX - pull.x, dy = e.clientY - pull.y;
      if (!pull.moved) {
        if (dx * dx + dy * dy < SLOP * SLOP) return;
        pull.moved = true;
        state = 'held';
        grip.classList.add('is-held');
      }
      at([pull.t[0] + dx * s, pull.t[1] + dy * s]);
      pull.hist.push([e.timeStamp, e.clientX, e.clientY]);
      while (pull.hist.length > 2 && e.timeStamp - pull.hist[0][0] > 90) pull.hist.shift();
      paint();
    });
    function release(e, lost) {
      if (!pull || e.pointerId !== pull.id) return;
      var was = pull, h = was.hist, a = h[0], b = h[h.length - 1], v;
      pull = null;
      grip.classList.remove('is-held');
      if (!was.moved) return;               // a tap: the click that follows opens it
      hush = performance.now() + 600;       // ...but none after a pull
      v = ((b[1] - a[1]) * u[0] + (b[2] - a[2]) * u[1]) / Math.max(1, b[0] - a[0]);   // CSS px a ms, toward the top left
      if (!lost && (part() >= THIRD || v > FLICK && part() > 0.08)) off();
      else back();
    }
    grip.addEventListener('pointerup', function (e) { release(e, false); });
    grip.addEventListener('pointercancel', function (e) { release(e, true); });
    grip.addEventListener('click', function (e) { if (performance.now() < hush) { hush = 0; e.stopPropagation(); e.preventDefault(); } });
    if (!img.getContext) img.addEventListener('load', function () { if (state === 'rest' && size()) paint(); });
    if (global.ResizeObserver) (ro = new ResizeObserver(function () { if (state === 'rest' && size()) paint(); })).observe(img);
    if (size()) paint();

    /* THE DRAWING BEGINS (cover's open(), the player's Play, a key or a
       scrub): the paper comes off from where it is. Let go past a third, it is
       on its way already and nothing waits; else as a tap did before, from the
       corner as it rests (or lies back), and the drawing begins a third in. */
    me.open = function (quick, end) {
      var l = 0, u0, e0;
      ended = end;
      if (pull) { try { grip.releasePointerCapture(pull.id); } catch (x) {} pull = null; }
      grip.remove();
      if (state === 'rest' || state === 'back') size();
      l = parseFloat(img.style.opacity);
      alpha = l >= 0 ? l : 1;
      picture();
      kept = true;
      begun = performance.now();
      cv.className = 'wrap-off';
      img.remove();
      if (!P || !R) { finish(); return 0; }   // a paper still on its way shows nothing yet: nothing to take off
      if (state === 'going') {   // let go past a third: on its way, the rest of its time from here
        me.took = still() ? FADE : Math.max(0, Math.round(me.ends - performance.now()));
        if (still()) fade(FADE);
        else if (raf) paint();
        else finish();
        return 0;
      }
      global.cancelAnimationFrame(raf);
      raf = 0;
      state = 'going';
      if (quick || still()) {
        me.took = quick ? 0 : FADE;
        fade(quick ? QUICK : FADE);
        return quick ? 0 : Math.round(FADE * LEAD);
      }
      u0 = u;
      e0 = Math.min(1, d / (far(u0) * 1.02));
      me.took = MS.peel;
      paint();
      run(MS.peel, function (t) { u = u0; d = (e0 + (1 - e0) * ease(t)) * far(u0) * 1.02; paint(); }, finish);
      return Math.round(MS.peel * LEAD);
    };
    return me;
  }

  function cover(img, p, tap, next, under, own, bare) {
    var way = MS[p.off] ? p.off : 'peel', host = img.parentNode, done = false, btn = own || document.createElement('button'),
        hand = null, me;
    if (!own) {
      btn.type = 'button';
      btn.className = 'wrap-open';
      styled(btn);
      btn.innerHTML = '<span class="wrap-open-tag">' + BOW + '<span>Open</span></span>';
      btn.addEventListener('click', function (ev) { ev.stopPropagation(); if (!done) tap(); });
      host.insertBefore(btn, img.nextSibling);
    }
    if (img.getContext && global.SKRIBL_PAPERDRAWS) {
      var s = document.createElement('script');
      s.src = global.SKRIBL_PAPERDRAWS;
      s.onload = function () { if (!done && global.SkriblPaperDraws) global.SkriblPaperDraws.draw(img, p); };
      document.head.appendChild(s);
    }
    // A paper that peels, with a way to play: its corner rests turned, and a finger takes it.
    if (way === 'peel' && tap) hand = byHand(img, host, btn, bare || global.getComputedStyle(host).backgroundColor, function () { if (!done) tap(); });

    function open(quick) {
      if (done) return 0;
      done = true;
      btn.classList.add('going');
      if (next && document.activeElement === btn) next.focus({ preventScroll: true });
      // What it shows, for somebody who can't see it, is said once it is open (the link's page; a post's box says it itself, inlineplayer.js unwrap).
      var cv0 = document.querySelector('canvas[data-told]');
      if (cv0) { cv0.setAttribute('aria-label', cv0.getAttribute('data-told') + ' ' + cv0.getAttribute('aria-label')); cv0.removeAttribute('data-told'); }
      if (under) under.style.zIndex = '1';
      var r = img.getBoundingClientRect(), end = function () { btn.remove(); if (under) under.style.zIndex = ''; };
      if (hand) { r = hand.open(quick, end); me.took = hand.took; return r; }
      me.took = 0;
      // A paper still on its way shows nothing yet, so there is nothing to take off.
      if (!(img.getContext || img.complete && img.naturalWidth > 0) || r.width < 2 || r.height < 2) { img.remove(); end(); return 0; }
      var dpr = Math.min(global.devicePixelRatio || 1, 2),
          W = Math.max(1, Math.round(r.width * dpr)), H = Math.max(1, Math.round(r.height * dpr)),
          cv = document.createElement('canvas'), P = document.createElement('canvas'),
          how = quick || still() ? 'fade' : way, ms = quick ? QUICK : how === 'fade' ? FADE : MS[way],
          g, t0;
      cv.width = P.width = W; cv.height = P.height = H;
      cv.className = 'wrap-off';
      cv.style.opacity = img.style.opacity;   // as see-through as the artist made it
      g = P.getContext('2d');
      // One that draws itself, as it stands: its ground, then what is drawn.
      if (img.getContext) { g.fillStyle = img.style.backgroundColor; g.fillRect(0, 0, W, H); }
      g.drawImage(img, 0, 0, W, H);
      g = cv.getContext('2d');
      paint(g, P, W, H, how, 0);
      host.insertBefore(cv, img);
      img.remove();
      t0 = performance.now();
      requestAnimationFrame(function step(now) {
        var t = Math.min(1, Math.max(0, now - t0) / ms);
        paint(g, P, W, H, how, t);
        if (t < 1) requestAnimationFrame(step);
        else { cv.remove(); end(); }
      });
      me.took = quick ? 0 : ms;
      return quick ? 0 : Math.round(ms * LEAD);
    }
    // took: how long the paper takes to come off from its open() (its tune hands over by it)
    return (me = { open: open, button: btn, took: 0 });
  }

  var drawsLoad = null;   // lib/paperdraws.js, fetched once for the page's cards
  /* ON A CARD (the in-post player, inlineplayer.js: Home's cards, a post's
     own page, a drawn comment, a letter). The box is the button, so the
     macro draws the tag as the box's look (aria-hidden, its sheet linked
     beside it) and a tap anywhere on the box is its Play, which opens it.
     Here: the paper's own picture over the drawing, unseen at rest (the
     box's picture already wears the paper, as see-through as the artist
     made it), or a solid one drawing itself, and me.opening, which the
     player calls once, with the drawing's wrap once it has it: the paper
     shows as see-through as it is and comes off from there, as it stands. */
  function card(el, me, raw) {
    var w, img, tag = el.querySelector('.wrap-open'), ro = null, draws, rest = null,
        a = el.getAttribute('data-skribl-w') / el.getAttribute('data-skribl-h');
    try { w = JSON.parse(raw); } catch (e) { return; }
    // Opened already (a tap before this was here): nothing to lay.
    if (!w || !w.src || !tag || !el.classList.contains('is-wrapped')) return;
    /* A SOLID PAPER THAT DRAWS ITSELF draws itself here too, as on the link
       page (lib/paperdraws.js, once, when half of it is in view): a canvas on
       its ground, seen from the start, so the paper is never seen finished
       first. One the drawing shows through rests finished on a card: the
       drawing is not here to show through it until it plays. */
    draws = w.see === 0 && w.draws && /^#[0-9a-f]{6}$/i.test(w.ground);
    img = document.createElement(draws ? 'canvas' : 'img');
    img.className = 'wrap-paper';
    img.style.cssText = 'position:absolute;inset:0;margin:auto;width:var(--dw,100%);height:var(--dh,100%);pointer-events:none;z-index:2;opacity:' + (draws ? 1 : 0);
    if (draws) {
      img.style.background = w.ground;
      (drawsLoad = drawsLoad || new Promise(function (ok) {
        var s = document.createElement('script');
        s.src = w.draws;
        s.onload = s.onerror = ok;
        document.head.appendChild(s);
      })).then(function () { if (global.SkriblPaperDraws) global.SkriblPaperDraws.draw(img, { ready: w.ready, src: w.src }); });
    } else {
      img.alt = '';
      img.loading = 'lazy';
      img.src = w.src;
    }
    el.insertBefore(img, tag);
    /* THE DRAWING'S BOX: in full screen the box is the screen, and the
       paper, its tag and the paper coming off stay on the drawing in the
       middle of it (the link page's --dw and --dh). Without a size, the box
       is the drawing's. */
    function box() {
      var W = el.clientWidth, H = el.clientHeight, d = Math.min(W, H * a);
      if (!tag.isConnected) return ro && ro.disconnect();   // the paper has gone
      if (!(a > 0) || !H) return;
      el.style.setProperty('--dw', d + 'px');
      el.style.setProperty('--dh', d / a + 'px');
    }
    box();
    if (global.ResizeObserver) (ro = new ResizeObserver(box)).observe(el);
    /* ONE THAT PEELS (the macro's `off`, the drawing's comes_off) rests with
       its corner turned and is taken by a finger here too (byHand), over the
       box's picture, which wears the paper; what it uncovers is the
       drawing's ground (the macro's `under`). Let go past a third, it plays
       the box, which opens it from where it is. */
    if (w.off === 'peel') rest = cover(img, { off: 'peel' }, function () { me.toggle(); }, null, el.querySelector('.skribl-inline-nib'), tag,
                                       /^#[0-9a-f]{6}$/i.test(w.under) ? w.under : '#ffffff');
    /* ITS TAG SAYS WHAT PLAY SAYS (W7, the owner's "Yes", Dec 19): on a card
       at rest Play says how long the drawing took ("drawn in 15 sec", a
       Flip's "12 pages"), and a wrapped one has the Open tag where Play was,
       so the tag says it after Open, quieter (the player's own words,
       me.says). Where it has room: the paper's width, 10px in, and short of
       a turned corner by 8px; where they do not fit, the time alone, as Play
       keeps it; then Open alone. The card's name says them already. */
    var says = me.says, pill = tag.querySelector('.wrap-open-tag'), sp;
    function fit() {
      var gr = tag.querySelector('.wrap-grip'), room = tag.getBoundingClientRect().width - 10 - (gr ? gr.offsetWidth + 8 : 10), i;
      if (!sp.isConnected) return;
      for (i = 0; i < 2; i++) {
        sp.hidden = !says[i];
        sp.textContent = '\u00b7 ' + says[i];
        if (says[i] && pill.getBoundingClientRect().width <= room) return;
      }
      sp.hidden = true;
    }
    if (says && pill) {
      sp = pill.appendChild(document.createElement('span'));
      sp.className = 'wrap-open-says';
      fit();
      if (global.ResizeObserver) {   // the box, and the turned corner as it is sized
        sp.ro = new ResizeObserver(fit);
        sp.ro.observe(tag);
        if (tag.querySelector('.wrap-grip')) sp.ro.observe(tag.querySelector('.wrap-grip'));
      }
    }
    me.opening = function opening(q, wr) {
      var p = (wr && wr.paper) || {}, c;
      img.style.opacity = 1 - (p.see | 0) / 100;
      box();
      c = rest || cover(img, p, null, null, el.querySelector('.skribl-inline-nib'), tag);
      q = c.open(q);
      opening.took = c.took;
      return q;
    };
  }

  global.SkriblWrapOpen = { cover: cover, card: card, MS: MS, LEAD: LEAD };
})(window);
