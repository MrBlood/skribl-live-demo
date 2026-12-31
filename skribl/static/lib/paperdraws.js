/* A PAPER THAT DRAWS ITSELF (Wrap, step 3, Before Play; DECISIONS.md, "Wrap,
 * mocked", answer 6), on the link page and on a card (the in-post player).
 *
 * The artist picked Draws itself, so the paper over the drawing draws itself
 * once, when it first comes into view (half of it on the screen): its own
 * recording, fitted to four seconds, and then it rests. Never a loop. Reduce
 * Motion shows it finished, faded in. Opened while it draws, it comes off as
 * it stands (lib/wrapopen.js takes its pixels as they are).
 *
 * Fetched by lib/wrapopen.js for a paper that draws itself and nothing else
 * (the page's SKRIBL_PAPERDRAWS, which the server names only then; a card's
 * data-skribl-wrap `draws`), so no other page pays for it.
 *
 *   SkriblPaperDraws.draw(cv, p)
 *     cv  the paper: a canvas over the drawing, its box the drawing's, its
 *         background the paper's ground (app.js), so the paper's colour is
 *         there before anything is drawn
 *     p   the wrap's paper as stored: `ready` names one of Skribl's own,
 *         whose recording is papers/<name>.json; else it is the artist's
 *         own, /s/<id>/paper.json (skribl/papers.py); `src` the paper's
 *         picture, /s/<id>/paper, where the page names no post (a card)
 *
 * ONE ENGINE: the replay's own pieces, app.js's, never a third renderer; on
 * a card, where app.js is not, the in-post player's (SkriblInline.engine,
 * the same pieces ported). The stroke compositor (its see-through layering,
 * at the paper's own scale), the replay step, and the timeline's pauses as
 * the recording's pauseMode says (PAUSE_CAPS), its bundles untied as every
 * replay unties them (lib/holdtiming.js). Laid as the player lays a drawing: under the ink the
 * ground, then the recording's photo (lib/photofit.js); its base snapshot is
 * ink, as on the player's canvas, so an eraser cuts it. A photo or a base
 * fades in as the paper begins, so nothing arrives with a jump.
 *
 * A recording that does not come shows the paper's picture (/s/<id>/paper),
 * as a still paper does: never a bare ground where a paper should be.
 */
(function (global) {
  'use strict';
  var me = document.currentScript && document.currentScript.src;
  var BASE = me ? me.replace(/lib\/paperdraws\.js(\?.*)?$/, 'papers/') : '/static/skribl/papers/';
  var MS = 4000, FADE = 400;

  function load(src) {
    return new Promise(function (ok) {
      if (!src) return ok(null);
      var im = new Image();
      im.onload = function () { ok(im); };
      im.onerror = function () { ok(null); };
      im.src = src;
    });
  }
  // The recording's points on the replay's clock: each gap capped as its
  // pauseMode says, as the player's buildPlaybackTimeline caps a drawing's.
  function timeline(pts, mode) {
    var cap = PAUSE_CAPS.hasOwnProperty(mode) ? PAUSE_CAPS[mode] : PAUSE_CAPS.tight, t = 0, out = [], i, a, gap;
    for (i = 0; i < pts.length; i++) {
      a = pts[i];
      gap = i ? a.t - pts[i - 1].t : 0;
      if (gap > 0) t += Math.min(gap, cap);
      out.push({ x: a.x, y: a.y, color: a.color, size: a.size, erase: a.erase, start: a.start, playT: t });
    }
    if (global.SkriblHold) global.SkriblHold.untie(out);
    return out;
  }

  // The engine for a recording: app.js's where the page has it (the link
  // page), else the in-post player's. Its to(i, t) draws to the moment t and
  // says where to go on from.
  function engine(x, ink, k, f, mode) {
    var c, E, tl;
    if (typeof makeStrokeCompositor == 'function') {
      c = makeStrokeCompositor(x, ink, k);
      tl = timeline(f.strokes, mode);
      return { end: tl.length ? tl[tl.length - 1].playT : 0,
               to: function (i, t) { return replayTimelineToCanvas(tl, i, t, c.dotFn, c.lineFn); },
               finish: function () { c.finish(); }, present: function () { c.present(); } };
    }
    E = global.SkriblInline.engine;
    tl = E.timeline(f.strokes, mode);
    x.setTransform(k, 0, 0, k, 0, 0);   // its direct path draws in the drawing's units
    c = E.comp(x, ink, tl, k);
    return { end: tl.length ? tl[tl.length - 1].playT : 0,
             to: function (i, t) { return E.replay(x, tl, i, t, c); },
             finish: function () { if (c) c.finish(); }, present: function () { if (c) c.present(); } };
  }

  // A softened photo is softened by the one hand for it (lib/photoblur.js), which the page names: the link page in a list,
  // a post's player on its tag. Where it never comes, the canvas softens it if it can.
  function soften() {
    var t = document.querySelector('script[data-photoblur]'), u = (global.SKRIBL_PHOTOBLUR || [])[1] || t && t.dataset.photoblur;
    return !global.SkriblPhotoBlur && u && new Promise(function (ok) {
      var s = document.createElement('script');
      s.src = u;
      s.onload = s.onerror = ok;
      document.head.appendChild(s);
    });
  }

  function draw(cv, p) {
    var post = p.src || global.SKRIBL_PLAYER_BASE + '/' + encodeURIComponent(global.SKRIBL_PLAYER_ID) + '/paper';
    fetch(p.ready ? BASE + p.ready + '.json' : post + '.json', { credentials: 'same-origin' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .catch(function () { return null; })
      .then(function (d) {
        var f = d && d.frames && d.frames[0];
        if (!cv.isConnected) return;
        if (!f || !Array.isArray(f.strokes)) {
          return load(post).then(function (im) {
            if (!im || !cv.isConnected) return;
            cv.width = im.naturalWidth; cv.height = im.naturalHeight;
            cv.getContext('2d').drawImage(im, 0, 0);
          });
        }
        // Sharp for the biggest box the drawing gets on this screen (its full
        // screen, either way up), in the paper's own shape: the box stretches
        // it to the drawing's, as it does the paper's picture.
        var cs = d.canvasSize || {}, lw = cs.cssWidth || 816, lh = cs.cssHeight || 612,
            r = cv.getBoundingClientRect(), a = r.width / r.height || lw / lh,
            sc = global.screen || {}, sw = sc.width || r.width, sh = sc.height || r.height,
            fh = Math.max(r.height, Math.min(sw / a, sh), Math.min(sh / a, sw)),
            dpr = Math.min(global.devicePixelRatio || 1, 2),
            k = Math.min(Math.max(fh * a / lw, fh / lh) * dpr || 1, 2048 / Math.max(lw, lh)),
            W = Math.max(1, Math.round(lw * k)), H = Math.max(1, Math.round(lh * k)),
            under = document.createElement('canvas'), ink = document.createElement('canvas'),
            ph = f.photo && f.photo.data ? f.photo : null;
        under.width = ink.width = W;
        under.height = ink.height = H;
        var u = under.getContext('2d');
        u.fillStyle = cv.style.backgroundColor;
        u.fillRect(0, 0, W, H);
        return Promise.all([load(ph && ph.data), load(f.baseSnapshot || d.baseSnapshot), ph && ph.blur > 0 && soften()]).then(function (im) {
          if (!cv.isConnected) return;
          if (im[0]) {   // the photo where the player lays it, as faint, and as
            // soft in the drawing's own units, as its lines are
            var PF = global.SkriblPhotoFit, PB = global.SkriblPhotoBlur, o = ph.offset || {},
                q = PF ? PF.rect(im[0].naturalWidth, im[0].naturalHeight, lw, lh,
                                 { fit: ph.fit, offX: o.x == null ? 0.5 : o.x, offY: o.y == null ? 0.5 : o.y, zoom: ph.zoom })
                   : { x: 0, y: 0, w: lw, h: lh };
            u.save();
            u.scale(k, k);
            u.globalAlpha = ph.opacity == null ? 1 : ph.opacity;
            if (ph.blur > 0 && PB) PB.paint(u, im[0], q, ph.blur, 1, lw, lh);
            else {
              if (ph.blur > 0) u.filter = 'blur(' + ph.blur * k + 'px)';      // (a canvas filter does not take the scale)
              u.drawImage(im[0], q.x, q.y, q.w, q.h);
            }
            u.restore();
          }
          var x = ink.getContext('2d');
          if (im[1]) x.drawImage(im[1], 0, 0, W, H);
          var comp = engine(x, ink, k, f, d.pauseMode), end = comp.end, soft = !!(im[0] || im[1]), g, i = 0;

          function run() {
            var t0 = performance.now(), whole = !end || !!(global.matchMedia && global.matchMedia('(prefers-reduced-motion: reduce)').matches);
            cv.width = W; cv.height = H;
            g = cv.getContext('2d');
            if (whole) { comp.to(0, Infinity); comp.finish(); comp.present(); }
            requestAnimationFrame(function step(now) {
              if (!cv.isConnected) return;
              var el = Math.max(0, now - t0);
              if (!whole) {
                i = comp.to(i, Math.min(end, el / MS * end));
                if (el >= MS) comp.finish();
                comp.present();
              }
              g.clearRect(0, 0, W, H);
              g.globalAlpha = whole || soft ? Math.min(1, el / FADE) : 1;
              g.drawImage(under, 0, 0);
              g.drawImage(ink, 0, 0);
              g.globalAlpha = 1;
              if (el < (whole ? FADE : MS)) requestAnimationFrame(step);
            });
          }
          // ONCE, WHEN IT FIRST COMES INTO VIEW: half of it on the screen.
          if (!global.IntersectionObserver) return run();
          var io = new IntersectionObserver(function (es) {
            if (!cv.isConnected) return io.disconnect();
            if (es[es.length - 1].intersectionRatio < 0.5) return;
            io.disconnect();
            run();
          }, { threshold: 0.5 });
          io.observe(cv);
        });
      });
  }

  global.SkriblPaperDraws = { draw: draw, MS: MS };
})(window);
