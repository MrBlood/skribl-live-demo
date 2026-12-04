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
 *   SkriblWrapOpen.cover(img, p, tap, next, under, own)  -> { open(quick) }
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
 *   open()       takes the paper off and says how long the drawing waits (ms)
 *   open(true)   for a scrub: the paper goes in a moment, and nothing waits
 *
 *   SkriblWrapOpen.card(el, me, wrap)
 *     the in-post player (inlineplayer.js), for a box that says
 *     data-skribl-wrap (the paper's address, and its ground for one that
 *     draws itself): the paper over the drawing, and me.opening, which the
 *     player calls at the tap or a scrub and which says how long it waits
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
  var BOW = '<svg viewBox="0 0 20 20" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 8.5C8 5 4 4.5 4 7s4 2.5 6 1.5zM10 8.5c2-3.5 6-4 6-1.5s-4 2.5-6 1.5zM10 8.5l-3 6M10 8.5l3 6"/></svg>';

  function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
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
     turns over across the crease (a reflection, stretched by k). */
  function peelPart(g, P, W, H, region, c, u, d, k) {
    if (d <= 0) { g.save(); trace(g, region); g.clip(); g.drawImage(P, 0, 0); g.restore(); return; }
    var keep = cut(region, c, u, d, false), gone = cut(region, c, u, d, true),
        f0 = [c[0] + u[0] * d, c[1] + u[1] * d], f1, sh;
    if (gone.length) {   // the crease's shadow on the drawing, just past the fold, short and close
      g.save(); trace(g, gone); g.clip();
      f1 = [f0[0] - u[0] * H * 0.05, f0[1] - u[1] * H * 0.05];
      sh = g.createLinearGradient(f0[0], f0[1], f1[0], f1[1]);
      sh.addColorStop(0, 'rgba(31,27,46,.22)'); sh.addColorStop(1, 'rgba(31,27,46,0)');
      g.fillStyle = sh; g.fillRect(0, 0, W, H); g.restore();
    }
    if (keep.length) { g.save(); trace(g, keep); g.clip(); g.drawImage(P, 0, 0); g.restore(); }
    if (!gone.length) return;
    var m = 1 + k, a = 1 - m * u[0] * u[0], b = -m * u[0] * u[1], e = 1 - m * u[1] * u[1],
        q = m * (d + c[0] * u[0] + c[1] * u[1]);
    // the paper's back: warm white, its pattern faint and mirrored, light on the fold
    g.save(); g.setTransform(a, b, b, e, q * u[0], q * u[1]); trace(g, gone); g.clip();
    g.fillStyle = '#fffdf8'; g.fillRect(-W, -H, 3 * W, 3 * H);
    g.globalAlpha = 0.28; g.drawImage(P, 0, 0); g.globalAlpha = 1;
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

  function cover(img, p, tap, next, under, own) {
    var way = MS[p.off] ? p.off : 'peel', host = img.parentNode, done = false, btn = own || document.createElement('button');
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

    function open(quick) {
      if (done) return 0;
      done = true;
      btn.classList.add('going');
      if (next && document.activeElement === btn) next.focus({ preventScroll: true });
      if (under) under.style.zIndex = '1';
      var r = img.getBoundingClientRect(), end = function () { btn.remove(); if (under) under.style.zIndex = ''; };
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
      return quick ? 0 : Math.round(ms * LEAD);
    }
    return { open: open, button: btn };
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
    var w, img, tag = el.querySelector('.wrap-open'), ro = null, draws,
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
    me.opening = function (q, wr) {
      var p = (wr && wr.paper) || {};
      img.style.opacity = 1 - (p.see | 0) / 100;
      box();
      return cover(img, p, null, null, el.querySelector('.skribl-inline-nib'), tag).open(q);
    };
  }

  global.SkriblWrapOpen = { cover: cover, card: card, MS: MS, LEAD: LEAD };
})(window);
