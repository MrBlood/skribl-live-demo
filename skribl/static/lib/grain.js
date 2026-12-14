/* The paper a drawing is on, its grain: one of six papers, or Plain (THE PAPERS, A: the owner's "All yes", Dec 14; DECISIONS.md, "Papers").
 *
 * A drawing keeps its paper beside its colour, `background: { color, grain }`
 * ("cold", "hot", "rough", "hemp", "sketch", "parch"; anything else, or none,
 * is Plain, the flat ground every drawing had before). The grain is apart
 * from the colour: any colour, Dark too, on any paper.
 *
 * TWO LAYERS, both made here, so the Pad, Flip, both players and every
 * picture made from a drawing show the same paper:
 *   under  the paper itself, solid: the ground's colour lit from the top
 *          left (its tooth's hills brighter, its valleys darker), with a
 *          paper's fibres or mottle. Under the photo and the ink. Solid,
 *          because a see-through one is made for the colour under it, and
 *          on a screen the frame's vignette darkens that colour toward the
 *          edges: the hills, near white, kept their light while the valleys
 *          took the shade, and the edges went blotchy. So on a paper the
 *          vignette steps aside (the paper's own light is its depth) and
 *          the frame's one-pixel edge is drawn over it (lay, below).
 *   over   the valleys' shadow, black and see-through, over everything:
 *          ink sits IN the paper. Only shadow, so it never lightens a line
 *          (a dark line on a light paper is not whitened on a hill).
 * Laid one on the other over bare paper they give exactly the paper's
 * colour (under is made to come out right once over has darkened it).
 *
 * The grain is in the DRAWING's own units (its canvasSize), so it scales
 * with the drawing as the ink does, and it is the same at every size of
 * screen: one texel of the grain is CELL of the drawing's pixels. Its noise
 * comes from a hash of where it is, never from a sequence, so a paper is the
 * same paper on a drawing of any size.
 *
 *   SkriblGrain.of(background)                  -> the paper's id, or '' for Plain
 *   SkriblGrain.draw(ctx, id, which, w, h, ground[, amp])
 *       lays 'under' or 'over' into ctx over [0,w] x [0,h] of ctx's own
 *       units (the caller's transform puts the drawing there); `ground` the
 *       drawing's colour, `amp` how much stronger (a tile's picture: 2.2)
 *   SkriblGrain.lay(canvasEl, id, w, h, ground[, opts])
 *       lays the two on a screen, in canvases of their own beside the
 *       drawing's canvas (below)
 *
 * Loaded by both editors, and by the players only for a drawing that is on
 * a paper (the link page and the in-post player fetch it then), so a page
 * of drawings on Plain pays nothing for it. */
(function (global) {
  'use strict';

  var CELL = 2.4;
  //        shade   bumps      fibre  mottle
  var P = {
    cold:  [0.05,  2.6, 5.3,  0,     0],
    hot:   [0.012, 1.8, 3.7,  0,     0],
    rough: [0.09,  3.4, 7.2,  0,     0],
    hemp:  [0.045, 2.6, 5.3,  0.06,  0],
    sketch:[0.03,  2,   4.4,  0,     0],
    parch: [0.01,  3,   9,    0,     0.06]
  };

  function of(bg) {
    var g = bg && bg.grain;
    return (typeof g === 'string' && Object.prototype.hasOwnProperty.call(P, g)) ? g : '';
  }

  /* A number in [0, 1) for a lattice point, the same everywhere. */
  function hash(i, j, k) {
    var n = Math.imul(i, 73856093) ^ Math.imul(j, 19349663) ^ Math.imul(k + 1, 83492791);
    n = Math.imul(n ^ (n >>> 13), 1274126177);
    n ^= n >>> 16;
    return (n >>> 0) / 4294967296;
  }
  function noise(x, y, c, k) {
    var fx = x / c, fy = y / c, x0 = Math.floor(fx), y0 = Math.floor(fy);
    var tx = fx - x0, ty = fy - y0;
    tx = tx * tx * (3 - 2 * tx); ty = ty * ty * (3 - 2 * ty);
    var a = hash(x0, y0, k), b = hash(x0 + 1, y0, k), c0 = hash(x0, y0 + 1, k), d = hash(x0 + 1, y0 + 1, k);
    return (a + (b - a) * tx) * (1 - ty) + (c0 + (d - c0) * tx) * ty;
  }

  function rgbOf(hex) {
    var m = /^#?([0-9a-f]{6})$/i.exec(String(hex || '').trim());
    var n = m ? parseInt(m[1], 16) : 0x0d0f14;
    return [n >> 16 & 255, n >> 8 & 255, n & 255];
  }

  /* The two layers of one paper on one ground at one size, at one texel a
   * CELL: kept, since a page lays the same ones again (a resize, a replay's
   * every rest, a picture made). Few at once: an editor, its tiles, a feed. */
  var made = {}, order = [];
  function layers(id, w, h, ground, amp) {
    var key = [id, Math.round(w), Math.round(h), ground, amp].join(' ');
    if (made[key]) return made[key];
    var p = P[id], shade = p[0] * amp, fibre = p[3] * amp, mottle = p[4] * amp;
    var GW = Math.ceil(w / CELL) + 2, GH = Math.ceil(h / CELL) + 2, n = GW * GH, x, y, i;
    // The paper's height: two sizes of bump that never line up.
    var G = new Float32Array(n);
    for (y = 0; y < GH; y++) for (x = 0; x < GW; x++) {
      var v = noise(x + 0.37, y + 0.81, p[1], 1) * 0.65 + noise(x + 2.9, y + 1.7, p[2], 2) * 0.35;
      G[y * GW + x] = Math.max(0, Math.min(1, 0.5 + (v - 0.5) * 1.3));
    }
    // Hemp's fibres: short straight strands, a fixed few to every block of
    // the paper, so they too are the same on a drawing of any size.
    var F = null;
    if (fibre) {
      F = new Float32Array(n);
      var B = 16;
      for (var by = -2; by * B < GH + B; by++) for (var bx = -2; bx * B < GW + B; bx++) {
        for (var f = 0; f < 85; f++) {
          var fx = (bx + hash(bx, by, 100 + f * 4)) * B, fy = (by + hash(bx, by, 101 + f * 4)) * B;
          var an = hash(bx, by, 102 + f * 4) * Math.PI, len = 10 + hash(bx, by, 103 + f * 4) * 18;
          var dx = Math.cos(an), dy = Math.sin(an);
          for (var t = 0; t < len; t++, fx += dx, fy += dy) {
            var ix = Math.floor(fx), iy = Math.floor(fy);
            if (ix >= 0 && iy >= 0 && ix < GW && iy < GH) F[iy * GW + ix] += 1;
          }
        }
      }
      for (i = 0; i < n; i++) F[i] = Math.min(1, F[i] / 12);
    }
    var g = rgbOf(ground), dark = (g[0] + g[1] + g[2]) / 3 < 90;
    var K = dark ? 2 : 1;   // how dark the valleys' shadow is over the ink
    var under = document.createElement('canvas'), over = document.createElement('canvas');
    under.width = over.width = GW; under.height = over.height = GH;
    var ui = under.getContext('2d').createImageData(GW, GH), oi = over.getContext('2d').createImageData(GW, GH);
    var U = ui.data, O = oi.data;
    for (y = 0; y < GH; y++) for (x = 0; x < GW; x++) {
      i = y * GW + x;
      var ul = G[Math.max(0, y - 1) * GW + Math.max(0, x - 1)], dr = G[Math.min(GH - 1, y + 1) * GW + Math.min(GW - 1, x + 1)];
      var s = 1 + shade * (dr - ul) * 1.6;           // lit from the top left
      var a = Math.min(0.6, K * Math.max(0, 1 - s));  // the valley's shadow, over
      var sp = F ? s * (1 - fibre * (F[i] - 0.3)) : s;
      var m = mottle ? 3 * mottle * (0.45 * (noise(x + 3.7, y + 1.9, 9.7, 3) - 0.5) + 0.35 * (noise(x + 11.3, y + 5.1, 21.3, 4) - 0.5) + 0.2 * (noise(x + 17.9, y + 23.3, 43.1, 5) - 0.5)) : 0;
      for (var ch = 0; ch < 3; ch++) {
        // A mottle is warm: its dark patches lose their blue first, and on a
        // dark paper, where its light patches are what shows, those gain red.
        var sc = sp * (1 - (dark ? [1.7, 1, 0.6] : [0.6, 1, 1.7])[ch] * m);
        var want = dark ? g[ch] * sc + (sc - 1) * 170 : g[ch] * sc;   // the paper as it should look
        U[i * 4 + ch] = Math.max(0, Math.min(255, want / (1 - a)));   // before the shadow over it
      }
      U[i * 4 + 3] = 255;
      O[i * 4 + 3] = Math.round(a * 255);
    }
    under.getContext('2d').putImageData(ui, 0, 0);
    over.getContext('2d').putImageData(oi, 0, 0);
    made[key] = { under: under, over: over };
    order.push(key);
    if (order.length > 12) delete made[order.shift()];
    return made[key];
  }

  function draw(ctx, id, which, w, h, ground, amp) {
    if (!P[id] || !ctx || !(w > 0) || !(h > 0)) return false;
    var L = layers(id, w, h, String(ground || '#0d0f14').toLowerCase(), amp || 1)[which];
    if (!L) return false;
    ctx.save();
    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = 'high';
    ctx.globalAlpha = 1;
    ctx.globalCompositeOperation = 'source-over';
    // One texel a CELL, from the drawing's top left: the texture's last
    // texels run past its edge, and the clip keeps them off the box round it.
    ctx.beginPath(); ctx.rect(0, 0, w, h); ctx.clip();
    ctx.drawImage(L, 0, 0, L.width * CELL, L.height * CELL);
    ctx.restore();
    return true;
  }

  /* THE TWO ON A SCREEN: canvases of their own beside the drawing's canvas,
   * made the first time a drawing on a paper is shown there, so a page with
   * none carries nothing. The grain goes in before the photo, or the canvas
   * where there is no photo (under both); the shadow just after the canvas
   * (over the ink, under anything laid over the drawing after it: a poster,
   * the words on an empty canvas, the grid). Each takes the canvas's own box,
   * inside its border, as lib/gridoverlay.js lays the grid; or, `same`, the
   * canvas's own class and bitmap size, so its stylesheet lays it out as it
   * lays the canvas (the in-post player's is centred and fitted by CSS).
   * Nothing to the touch; hidden on Plain. Where the paper lies under the
   * canvas, the frame's edge goes over the shadow (an outline is drawn over
   * its canvas), in the frame's own line: one screen pixel, dark on a light
   * paper, light on a dark one (styles.css, THE CANVAS'S EDGE).
   *
   *   lay(canvasEl, id, w, h, ground[, opts])  w x h the drawing's own size;
   *   opts.under false where the grain is painted into the canvas itself
   *   (Flip's pad, the in-post player), opts.same as above */
  function layer(cv, over, same) {
    var key = over ? '__grainOver' : '__grainUnder', el = cv[key];
    if (el && el.parentNode === cv.parentNode) return el;
    el = document.createElement('canvas');
    el.setAttribute('aria-hidden', 'true');
    el.className = (same ? cv.className + ' ' : '') + 'grain-layer' + (over ? ' grain-over' : '');
    el.style.pointerEvents = 'none';
    if (!same) {
      el.style.position = 'absolute';
      el.style.zIndex = over ? '1' : '0';
      var r = getComputedStyle(cv).borderTopLeftRadius;
      el.style.borderRadius = r && r !== '0px' ? getComputedStyle(cv).borderRadius : 'var(--r-frame, 14px)';
    }
    var at = over ? cv.nextSibling : cv, ph = cv.parentNode.querySelector('.photo-bg-img');
    if (!over && ph && ph.parentNode === cv.parentNode) at = ph;
    cv.parentNode.insertBefore(el, at);
    return (cv[key] = el);
  }
  function lay(cv, id, w, h, ground, opts) {
    if (!cv || !cv.parentNode) return;
    var on = !!P[id] && w > 0 && h > 0, same = !!(opts && opts.same);
    var dpr = Math.max(1, Math.min(3, global.devicePixelRatio || 1));
    var b = same ? 0 : parseFloat(getComputedStyle(cv).borderTopWidth) || 0;
    [opts && opts.under === false ? null : 'under', 'over'].forEach(function (which) {
      if (!which) return;
      var el = cv[which === 'over' ? '__grainOver' : '__grainUnder'];
      // Hidden by its own style, which a stylesheet's display cannot undo
      // (`same` wears the canvas's class, display: block).
      if (!on) { if (el) el.style.display = 'none'; return; }
      el = layer(cv, which === 'over', same);
      var W, H;
      if (same) { W = cv.width; H = cv.height; }
      else {
        var cw = Math.max(0, cv.offsetWidth - 2 * b), ch = Math.max(0, cv.offsetHeight - 2 * b);
        el.style.left = (cv.offsetLeft + b) + 'px';
        el.style.top = (cv.offsetTop + b) + 'px';
        el.style.width = cw + 'px';
        el.style.height = ch + 'px';
        W = Math.round(cw * dpr); H = Math.round(ch * dpr);
      }
      el.style.display = '';
      if (which === 'over' && !same && !(opts && opts.under === false)) {
        var c = rgbOf(ground), hair = 'calc(1px * var(--hair, 1))';
        el.style.outline = hair + ' solid ' + ((0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255 > 0.6
          ? 'rgba(0, 0, 0, 0.22)' : 'rgba(var(--wash-rgb, 255, 255, 255), 0.18)');
        el.style.outlineOffset = 'calc(-1px * var(--hair, 1))';
      }
      W = Math.max(1, W); H = Math.max(1, H);
      if (el.width !== W || el.height !== H) { el.width = W; el.height = H; }
      var x = el.getContext('2d');
      x.setTransform(1, 0, 0, 1, 0, 0);
      x.clearRect(0, 0, W, H);
      x.setTransform(W / w, 0, 0, H / h, 0, 0);
      draw(x, id, which, w, h, ground);
    });
  }

  global.SkriblGrain = { of: of, draw: draw, lay: lay, CELL: CELL, IDS: Object.keys(P) };
})(window);
