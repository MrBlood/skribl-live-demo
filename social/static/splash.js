/* THE BLOOBY APP'S SPLASH, PLAYED (the owner, Nov 15: "make a splash screen
 * load first and show blooby. Just like the skribl with the dotted i falling
 * down. [Instead] have the blush. Fall the same way and compress then pop
 * back the exact same way. Kinda the same way Bluesky loads", "Do it on the
 * dark background. I like that with no stars", then Blooby jumping with his
 * hands thrown up, "without badge", in a stage spotlight: "All yes, B with
 * the stage spotlight"). splash-boot.js decided, before the first paint, that
 * this launch shows it (is-splashing on <html>); this plays it and lets it go.
 *
 * THE SHOW waits for its two pictures: the word's drawing (brand/
 * blooby-hello.json, the site's hello, played by Skribl's in-post player as
 * a draft) and Blooby's strip (brand/blooby-splash-jump.webp, his seven poses
 * drawn by the real Pad), fetched only here, so a browser tab never
 * downloads it. Then the light, Blooby and the word come up together (is-on,
 * social.css), and:
 * - THE FIRST TIME EVER, the word writes itself as the light comes up. Once
 *   it is up, he jumps: the Posted! card's seven poses at 1.4x their times
 *   (lib/postsheet.js JUMP_MS), squashed as he crouches, lifted from the
 *   floor and back, squashed again as he lands, his shadow smaller and
 *   fainter the higher he is; he ends with his arms up. The blush falls once
 *   the word is written: about 2.7 s in all.
 * - AFTER THAT, the word is there; once the light is up he jumps and the
 *   blush falls with him: about 1.6 s.
 * Then a moment's rest, and the splash fades into the page.
 *
 * KIND: a tap, a click or a key lets it go at once (fading, never cut);
 * under Reduce Motion the show comes up still, Blooby in his last pose and
 * the word whole, a moment, then the fade; and it never holds up a page:
 * either picture not here within LATE, or the player not there at all, and
 * it fades at once (splash-boot.js lets it go at 6 s whatever happens here).
 * It puts the browser's bar back as it goes.
 *
 * NOTHING ELSE PLAYS UNDER IT: one drawing plays at a time, and a drawing a
 * page starts by itself (Home's first visit, a post's own page, a drawing
 * answer landed on) would stop the splash's, unseen under it. Each asks
 * BloobySplash.after(fn), which runs fn at once without a splash, or as the
 * splash has gone. */
(function () {
  'use strict';
  var LATE = 1500, REST = 250, STILL = 700, FADE = 480, LIGHT = 400;
  // HIS JUMP, pose by pose: [ms shown, lift (px of his box, which is BOX tall), squash across, squash up], as
  // the mock the owner said yes to: each pose is reached in nine tenths of its time (at least 60 ms), rising
  // easing out and coming down easing in, then held.
  var POSES = [[280, 0, 1.06, 0.92], [110, 24, 0.97, 1.04], [140, 70, 1.0, 1.02], [340, 96, 1.0, 1.0],
               [110, 46, 1.0, 1.02], [180, 0, 1.05, 0.94], [0, 0, 1.0, 1.0]];
  var BOX = 188, TOP = 96;
  var UP = 'cubic-bezier(.2,.7,.3,1)', DOWN = 'cubic-bezier(.6,0,.8,.4)';
  var root = document.documentElement;
  var waiting = [];
  var showing = root.classList.contains('is-splashing');
  window.BloobySplash = {
    showing: function () { return showing; },
    after: function (fn) { if (showing) waiting.push(fn); else fn(); },
    leave: function () { leave(); }
  };
  if (!showing) return;
  var el = document.getElementById('bloobySplash');
  var box = document.getElementById('splashBox');
  var jump = el && el.querySelector('.splash-jump');
  var img = jump && jump.querySelector('img');
  var shadow = el && el.querySelector('.splash-shadow');
  var first = root.classList.contains('is-splash-first');
  var still = false;
  try { still = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { /* moving, then */ }
  var gone = false, late = 0;

  // THE STAGE, PAINTED HERE (the owner, Dec 5, with a screenshot from the Home Screen app: "What's going on with
  // the spotlight?"). Stripes across the light: it fades so gently that an 8-bit screen has only a few dozen
  // shades for it, and WebKit paints a CSS gradient as it is, so each shade held flat for up to 38 px down the
  // beam in the owner's screenshot, and up to 100 px down the night. (Chromium speckles a plain gradient to hide
  // its steps, which is why the night is smooth here, but not one under a blur, which is why the beam is not: 36
  // px.) So the night and the light are painted here, the same paint as social.css's (THE SPLASH), with a speckle
  // of about one shade in every pixel (a triangular dither) that the eye cannot see and that leaves no stripe:
  // the night at once, under everything (.splash-night), and the light in the show, so it comes up with Blooby
  // and the word as it always has (.splash-lit, clear but where the light is). social.css's light stays under
  // them for a browser that cannot paint here (is-painted puts it away once these are up), and both go with the
  // splash. verify_socialapp 8 reads it: no row of the light or the night one shade from side to side, the same
  // light as social.css's, painted again when the screen turns.
  var BEAM = [[0, 0], [0.24, 0.64], [0.5, 0.86], [1, 0.95]];   // .splash-beam i: the light down its box
  var POOL = [[0, 1], [0.55, 0.95], [1, 0]];                     // .splash-pool: from its middle out to its rim
  var SLANT = 0.31;                                             // .splash-beam i's clip-path: its top, 31% to 69%
  var GRAIN = 64;                                               // the speckle, a tile this many pixels square
  var canvases = null, again = 0;

  function ramp(stops, t) {
    if (t <= stops[0][0]) return stops[0][1];
    for (var i = 1; i < stops.length; i++) {
      var a = stops[i - 1], b = stops[i];
      if (t <= b[0]) return a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]);
    }
    return stops[stops.length - 1][1];
  }
  function hex(s) {
    var m = /^#([0-9a-f]{6})$/i.exec(String(s).trim());
    return m ? [0, 2, 4].map(function (i) { return parseInt(m[1].slice(i, i + 2), 16); }) : null;
  }
  // Paint the night and the light for the splash as it is now (again if the screen turns), in the screen's own
  // pixels (no more than 8 million of them: a big desk's window is painted a little coarser and drawn up). The
  // work is done a row at a time by small functions, which a browser makes fast after a few rows.
  function stage() {
    var beam = el.querySelector('.splash-beam'), pool = el.querySelector('.splash-pool');
    var show = el.querySelector('.splash-show'), cs = window.getComputedStyle(el);
    var c0 = hex(cs.getPropertyValue('--splash-top')), c1 = hex(cs.getPropertyValue('--splash-mid'));
    var c2 = hex(cs.getPropertyValue('--splash-foot'));
    var L = cs.getPropertyValue('--splash-light').trim().split(/\s+/).map(Number);
    if (!beam || !pool || !show || !c0 || !c1 || !c2 || L.length !== 3 || L.some(isNaN) || !window.Float32Array) return;
    var at = el.getBoundingClientRect();
    var dpr = Math.min(3, window.devicePixelRatio || 1, Math.sqrt(8e6 / Math.max(1, at.width * at.height)));
    var W = Math.round(at.width * dpr), H = Math.round(at.height * dpr);
    if (!W || !H) return;
    if (!canvases) {
      var made = [document.createElement('canvas'), document.createElement('canvas')];
      if (!made[0].getContext || !made[0].getContext('2d') || !made[1].getContext('2d')) return;
      made[0].className = 'splash-night';
      made[1].className = 'splash-lit';
      made[0].setAttribute('aria-hidden', 'true');
      made[1].setAttribute('aria-hidden', 'true');
      el.insertBefore(made[0], show);
      show.insertBefore(made[1], pool.nextSibling);
      canvases = made;
    }
    var night = canvases[0], lit = canvases[1], LR = L[0], LG = L[1], LB = L[2], i, j, x, y;
    // A pixel as a canvas keeps it (red, green, blue, opaque), in the machine's own byte order.
    var LE = new Uint8Array(new Uint32Array([1]).buffer)[0] === 1;
    function pixel(r, g, b) {
      r = (r + 0.5) | 0; g = (g + 0.5) | 0; b = (b + 0.5) | 0;
      r = r < 0 ? 0 : r > 255 ? 255 : r; g = g < 0 ? 0 : g > 255 ? 255 : g; b = b < 0 ? 0 : b > 255 ? 255 : b;
      return LE ? (0xff000000 | (b << 16) | (g << 8) | r) : ((r << 24) | (g << 16) | (b << 8) | 0xff);
    }

    // The speckle: a tile GRAIN pixels square, laid edge to edge, each between one shade below and one above and
    // most often none (two even draws added).
    var grain = new Float32Array(GRAIN * GRAIN), s = 2463534242;
    for (i = 0; i < grain.length; i++) {
      s ^= s << 13; s ^= s >>> 17; s ^= s << 5;
      var r1 = (s >>> 0) / 4294967296;
      s ^= s << 13; s ^= s >>> 17; s ^= s << 5;
      grain[i] = r1 + (s >>> 0) / 4294967296 - 1;
    }
    // The night, row by row: --splash-top to --splash-mid to --splash-foot, top to foot; painted as one strip
    // GRAIN wide, then laid across the screen strip after strip, pixel for pixel.
    var row = new Float32Array(H * 3);
    for (y = 0; y < H; y++) {
      var t = (y + 0.5) / H, lo = t < 0.5 ? c0 : c1, hi = t < 0.5 ? c1 : c2, f = t < 0.5 ? t * 2 : t * 2 - 1;
      row[y * 3] = lo[0] + (hi[0] - lo[0]) * f;
      row[y * 3 + 1] = lo[1] + (hi[1] - lo[1]) * f;
      row[y * 3 + 2] = lo[2] + (hi[2] - lo[2]) * f;
    }
    var strip = document.createElement('canvas'), sc = strip.getContext('2d');
    strip.width = GRAIN;
    strip.height = H;
    var si = sc.createImageData(GRAIN, H), sn = new Uint32Array(si.data.buffer);
    function nightRow(y) {
      var r = row[y * 3], g = row[y * 3 + 1], b = row[y * 3 + 2], o = y * GRAIN, z = (y & (GRAIN - 1)) * GRAIN;
      for (var x = 0; x < GRAIN; x++) { var n = grain[z + x]; sn[o + x] = pixel(r + n, g + n, b + n); }
    }
    for (y = 0; y < H; y++) nightRow(y);
    sc.putImageData(si, 0, 0);
    night.width = W;
    night.height = H;
    var nc = night.getContext('2d');
    nc.imageSmoothingEnabled = false;
    for (x = 0; x < W; x += GRAIN) nc.drawImage(strip, x, 0);
    strip.width = 0;
    strip.height = 0;

    // The light, where social.css puts it: the beam's box and its blur, the pool's box. It is soft all over (its
    // sides fade across 9 points), so on a sharp screen it is painted at half the screen's pixels and drawn up,
    // which no eye can tell and which takes a quarter of the time; the night under it is the night's own colour.
    var ls = dpr >= 2 ? dpr / 2 : dpr, LW = Math.round(at.width * ls), LH = Math.round(at.height * ls);
    var lrow = new Float32Array(LH * 3);
    for (y = 0; y < LH; y++) {
      var u = (y + 0.5) / LH, ulo = u < 0.5 ? c0 : c1, uhi = u < 0.5 ? c1 : c2, uf = u < 0.5 ? u * 2 : u * 2 - 1;
      lrow[y * 3] = ulo[0] + (uhi[0] - ulo[0]) * uf;
      lrow[y * 3 + 1] = ulo[1] + (uhi[1] - ulo[1]) * uf;
      lrow[y * 3 + 2] = ulo[2] + (uhi[2] - ulo[2]) * uf;
    }
    var B = beam.getBoundingClientRect(), P = pool.getBoundingClientRect();
    var soft = /blur\(([\d.]+)px\)/.exec(window.getComputedStyle(beam).filter || '');
    var sig = Math.max(0.5, (soft ? parseFloat(soft[1]) : B.width * 9 / 340) * ls);
    var bx = B.left * ls, bw = B.width * ls, by = B.top * ls, bh = B.height * ls;
    var px = (P.left + P.width / 2) * ls, py = (P.top + P.height / 2) * ls, rx = P.width / 2 * ls, ry = P.height / 2 * ls;
    var reach = Math.ceil(4 * sig);
    var x0 = Math.max(0, Math.floor(bx - reach)), x1 = Math.min(LW, Math.ceil(bx + bw + reach));
    var y0 = Math.max(0, Math.floor(by - reach)), y1 = Math.min(LH, Math.ceil(Math.max(by + bh + reach, py + ry)));
    var w = x1 - x0, h = y1 - y0;
    lit.width = LW;
    lit.height = LH;
    if (w <= 0 || h <= 0) { el.classList.add('is-painted'); return; }

    // The beam as social.css draws it, then softens it: its light (BEAM down its box, inside its slanting sides)
    // laid on a coarse grid, four cells to the blur's sigma, with room around it, then blurred by the same
    // Gaussian, across and then down.
    var F = Math.max(1, sig / 4), fw = Math.ceil(w / F) + 1, fh = Math.ceil(h / F) + 1;
    var sf = sig / F, rad = Math.ceil(4 * sf), span = 2 * rad + 1, gw = fw + 2 * rad;
    var cells = new Float32Array(gw * (fh + 2 * rad)), tmp = new Float32Array(cells.length), field = new Float32Array(fw * fh);
    for (j = 0; j < fh; j++) {
      var top = y0 + j * F, tj = (top + F / 2 - by) / bh;
      var tall = (Math.min(top + F, by + bh) - Math.max(top, by)) / F;   // the share of the cell inside the box
      if (tall <= 0) continue;
      var aj = ramp(BEAM, Math.min(1, Math.max(0, tj))) * Math.min(1, tall);
      var inset = SLANT * bw * (1 - tj), lj = bx + inset, rj = bx + bw - inset;
      for (i = 0; i < fw; i++) {
        var left = x0 + i * F, wide = (Math.min(left + F, rj) - Math.max(left, lj)) / F;
        if (wide > 0) cells[(j + rad) * gw + i + rad] = aj * Math.min(1, wide);
      }
    }
    var ker = new Float32Array(span), sum = 0;
    for (i = 0; i < span; i++) { ker[i] = Math.exp(-(i - rad) * (i - rad) / (2 * sf * sf)); sum += ker[i]; }
    for (i = 0; i < span; i++) ker[i] /= sum;
    function across(j) {
      var o = (j + rad) * gw;
      for (var i = 0; i < fw; i++) {
        var acc = 0;
        for (var k = 0; k < span; k++) acc += ker[k] * cells[o + i + k];
        tmp[o + rad + i] = acc;
      }
    }
    function down(j) {
      var o = j * gw + rad;
      for (var i = 0; i < fw; i++) {
        var acc = 0;
        for (var k = 0; k < span; k++) acc += ker[k] * tmp[o + i + k * gw];
        field[j * fw + i] = acc;
      }
    }
    for (j = 0; j < fh; j++) across(j);
    for (j = 0; j < fh; j++) down(j);
    // Where on each row of the grid there is light at all.
    var first = new Int32Array(fh), last = new Int32Array(fh);
    for (j = 0; j < fh; j++) {
      first[j] = fw; last[j] = -1;
      for (i = 0; i < fw; i++) if (field[j * fw + i] >= 1e-4) { if (first[j] === fw) first[j] = i; last[j] = i; }
    }

    // Every pixel the light or the pool reaches: the grid read back smoothly, the pool over it, the speckle;
    // the rest left clear, where the night under it shows.
    var lc = lit.getContext('2d'), li = lc.createImageData(w, h), q = new Uint32Array(li.data.buffer), per = 1 / F;
    function litRow(y) {
      var Y = y0 + y, yc = Y + 0.5, fy = Math.max(0, (y + 0.5) * per - 0.5);
      var j0 = fy | 0, j1 = Math.min(fh - 1, j0 + 1), wy = fy - j0, o0 = j0 * fw, o1 = j1 * fw;
      var dy = (yc - py) / ry, dy2 = dy * dy, half = dy2 < 1 ? rx * Math.sqrt(1 - dy2) : -1;
      var lo = Math.min(first[j0], first[j1]), hi = Math.max(last[j0], last[j1]);
      var xa = w, xb = 0;
      if (hi >= lo) { xa = Math.max(0, Math.floor((lo - 1) * F)); xb = Math.min(w, Math.ceil((hi + 2) * F)); }
      if (half > 0) { xa = Math.max(0, Math.min(xa, Math.floor(px - half - x0))); xb = Math.min(w, Math.max(xb, Math.ceil(px + half - x0))); }
      var r = lrow[Y * 3], g = lrow[Y * 3 + 1], b = lrow[Y * 3 + 2], z = (Y & (GRAIN - 1)) * GRAIN, o = y * w;
      for (var x = xa; x < xb; x++) {
        var X = x0 + x, xc = X + 0.5, fx = Math.max(0, (x + 0.5) * per - 0.5);
        var i0 = fx | 0, i1 = i0 + 1 < fw ? i0 + 1 : i0, wx = fx - i0;
        var a0 = field[o0 + i0], a1 = field[o1 + i0];
        var a = (a0 + (field[o0 + i1] - a0) * wx) * (1 - wy) + (a1 + (field[o1 + i1] - a1) * wx) * wy, pa = 0;
        if (half > 0 && xc > px - half && xc < px + half) {
          var dx = (xc - px) / rx;
          pa = ramp(POOL, Math.sqrt(dx * dx + dy2));
        }
        if (a < 1e-4 && pa === 0) continue;
        var rr = r + (LR - r) * a, gg = g + (LG - g) * a, bb = b + (LB - b) * a;
        if (pa > 0) { rr += (LR - rr) * pa; gg += (LG - gg) * pa; bb += (LB - bb) * pa; }
        var e = grain[z + (X & (GRAIN - 1))];
        q[o + x] = pixel(rr + e, gg + e, bb + e);
      }
    }
    for (y = 0; y < h; y++) litRow(y);
    lc.putImageData(li, x0, y0);
    el.classList.add('is-painted');
  }
  function restage() {
    if (gone || again || !canvases) return;
    again = window.requestAnimationFrame(function () {
      again = 0;
      if (gone) return;
      try { stage(); } catch (e) { el.classList.remove('is-painted'); }
    });
  }

  function leave() {
    if (gone) return;
    gone = true;
    window.clearTimeout(late);
    window.removeEventListener('resize', restage);
    try { window.localStorage.setItem('blooby.splash.v1', '1'); } catch (e) { /* the next one is a first too */ }
    if (el) el.classList.add('is-leaving');
    window.setTimeout(function () {
      root.classList.remove('is-splashing', 'is-splash-first');
      if (el) el.classList.remove('is-leaving', 'is-painted');
      // The painted stage goes too: a phone keeps a canvas's pixels until it is emptied.
      if (canvases) {
        for (var c = 0; c < canvases.length; c++) {
          canvases[c].width = 0;
          canvases[c].height = 0;
          if (canvases[c].parentNode) canvases[c].parentNode.removeChild(canvases[c]);
        }
        canvases = null;
      }
      // The bar's grounds back, and its colour the theme's, as lib/theme.js stamps it.
      var mode = root.getAttribute('data-theme') === 'light' ? 'light' : 'dark';
      var metas = document.querySelectorAll('meta[name="theme-color"][data-splash-light]');
      for (var i = 0; i < metas.length; i++) {
        var m = metas[i];
        m.setAttribute('data-light', m.getAttribute('data-splash-light'));
        m.setAttribute('data-dark', m.getAttribute('data-splash-dark'));
        m.removeAttribute('data-splash-light');
        m.removeAttribute('data-splash-dark');
        if (m.getAttribute('data-' + mode)) m.setAttribute('content', m.getAttribute('data-' + mode));
      }
      showing = false;
      var run = waiting.splice(0);
      for (var j = 0; j < run.length; j++) run[j]();
    }, el ? FADE : 0);
  }

  // The jump's three tracks, from POSES: his box (lift and squash), the strip (which pose: each shown from its
  // start, as a flipbook's page), and his shadow (smaller and fainter the higher he is).
  function tracks() {
    var keys = [[0, 0, 1, 1, POSES[0][1] > 0 ? UP : DOWN]], at = [], t = 0;
    for (var k = 0; k < POSES.length; k++) {
      var p = POSES[k];
      at.push(t);
      keys.push([t + Math.max(60, p[0] * 0.9), p[1], p[2], p[3], 'linear']);
      t += p[0];
      if (k < POSES.length - 1) keys.push([t, p[1], p[2], p[3], POSES[k + 1][1] > 0 ? UP : DOWN]);
    }
    var total = keys[keys.length - 1][0];
    var him = [], shade = [], strip = [];
    for (var i = 0; i < keys.length; i++) {
      var q = keys[i], off = q[0] / total, up = Math.min(1, q[1] / TOP);
      him.push({ offset: off, easing: q[4], transform: 'translateY(' + (-q[1] / BOX * 100).toFixed(3) + '%) scale(' + q[2] + ', ' + q[3] + ')' });
      shade.push({ offset: off, easing: q[4], transform: 'scale(' + (1 - 0.45 * up).toFixed(3) + ')', opacity: (1 - 0.6 * up).toFixed(3) });
    }
    for (var f = 0; f < at.length; f++) {
      strip.push({ offset: at[f] / total, easing: 'step-end', transform: 'translateX(' + (-f * 100 / POSES.length).toFixed(4) + '%)' });
    }
    strip.push({ offset: 1, transform: strip[strip.length - 1].transform });
    return { total: total, him: him, shade: shade, strip: strip };
  }

  function play(player, payload) {
    window.clearTimeout(late);
    var total = player.state().totalMs;
    if (still || !jump.animate) {
      // Still: Blooby in his last pose, the word whole, a moment, then the fade.
      el.classList.add('is-still');
      player.seek(total);
      el.classList.add('is-on');
      window.setTimeout(leave, LIGHT + STILL);
      return;
    }
    // After the first time, the word is there and only the blush falls: the drawing from where its pages after
    // the word begin.
    var dot = (payload.frames.length - 1) * 1000 / (payload.fps || 12);
    if (!first) player.seek(Math.max(0, total - dot));
    el.classList.add('is-on');
    if (first) player.play();
    var wordDone = false, jumpDone = false, ending = false;
    function maybe() {
      if (wordDone && jumpDone && !ending && !gone) { ending = true; window.setTimeout(leave, REST); }
    }
    window.setTimeout(function () {
      if (gone) return;
      if (!first) player.play();
      var tr = tracks(), opts = { duration: tr.total, fill: 'both' };
      var a = jump.animate(tr.him, opts);
      img.animate(tr.strip, opts);
      shadow.animate(tr.shade, opts);
      var landed = function () { jumpDone = true; maybe(); };
      if (a.finished) a.finished.then(landed, landed);
      window.setTimeout(landed, tr.total + 100);   // whatever becomes of the promise
    }, LIGHT);
    // Where the word has got to, through the player's own seam (docs/INTEGRATION.md, "Where the playhead
    // is"): played through, and stopped there.
    (function watch() {
      if (gone) return;
      var h = player.playhead();
      if (!h.playing && h.ms >= total - 1) { wordDone = true; maybe(); return; }
      window.requestAnimationFrame(watch);
    })();
  }

  if (!el || !box || !img || !shadow || !window.SkriblInline || !window.fetch || !window.Promise) { leave(); return; }
  el.addEventListener('pointerdown', leave);
  document.addEventListener('keydown', leave, { once: true });
  late = window.setTimeout(leave, LATE);

  var drawing = window.fetch(el.getAttribute('data-splash'), { credentials: 'same-origin' })
    .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); });
  var picture = new Promise(function (ok, no) {
    img.onload = ok;
    img.onerror = function () { no(new Error('his strip did not come')); };
    img.src = img.getAttribute('data-src');
  }).then(function () { return img.decode ? img.decode().catch(function () { /* drawn as it is */ }) : null; });
  // The stage, painted while its pictures come (social.css's light under it until then, and for good if this
  // cannot paint).
  try { stage(); } catch (e) { el.classList.remove('is-painted'); }
  window.addEventListener('resize', restage);
  Promise.all([drawing, picture])
    .then(function (got) {
      if (gone) return;
      var payload = got[0];
      var player = window.SkriblInline.attach(box, payload);
      if (!player) throw new Error('not the player\'s markup');
      (function ready() {
        if (gone) return;
        if (!player.state().loaded) { window.requestAnimationFrame(ready); return; }
        play(player, payload);
      })();
    })
    .catch(leave);
})();
