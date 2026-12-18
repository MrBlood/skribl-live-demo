/* THE BLOOBY APP'S SPLASH, PLAYED (the owner, Nov 15: "make a splash screen
 * load first and show blooby. Just like the skribl with the dotted i falling
 * down. [Instead] have the blush. Fall the same way and compress then pop
 * back the exact same way. Kinda the same way Bluesky loads", "Do it on the
 * dark background. I like that with no stars", then Blooby jumping with his
 * hands thrown up, "without badge", in a stage spotlight: "All yes, B with
 * the stage spotlight"). splash-boot.js decided, before the first paint, that
 * this launch shows it (is-splashing on <html>); this plays it and lets it go.
 *
 * THE DARK OPENING (the owner, Dec 5: "the word "blooby." draws the word,
 * then the light goes on revealing blooby standing there. He jumps and lands.
 * The pink blush period after the word blooby winks. Opens the apps
 * homepage."; of the lamp they drew for it, "I like d, but the light could be
 * more lilac" and "Your pick"; of every launch after the first, "maybe on
 * second film the blush period could just blink?"; and "Yes" to the films).
 * THE SHOW waits for its two pictures: the word's drawing (brand/
 * blooby-hello.json, the site's hello, played by Skribl's in-post player as
 * a draft) and Blooby's strip (brand/blooby-splash-jump.webp, his seven poses
 * drawn by the real Pad, the lamp's light on each: harness/tools/
 * lamplight.py), fetched only here, so a page that shows no splash never
 * downloads it.
 * Then (is-on, is-lamp, is-lit: social.css):
 * - THE FIRST TIME EVER, in the dark, "blooby." draws itself and its period
 *   falls, as skribl's i-dot does. A beat, and the lamp over the stage warms
 *   up; its light comes up on Blooby, standing there. A beat, and he jumps:
 *   the Posted! card's seven poses at 1.4x their times (lib/postsheet.js
 *   JUMP_MS), squashed as he crouches, lifted from the floor and back,
 *   squashed again as he lands, his shadow smaller and fainter the higher he
 *   is; he ends with his arms up. As he lands, the period winks: about 6 s.
 * - EVERY TIME AFTER, the word is there in the dark; the lamp, the light on
 *   him, his jump, and the period blinks: about 3.6 s.
 * Then a moment's rest, and the splash fades into the page.
 *
 * KIND: a tap, a click or a key lets it go at once (fading, never cut);
 * under Reduce Motion the light comes up gently on him, still in his last
 * pose, and on the word whole, a moment, then the fade; and it never holds up
 * a page: either picture not here within LATE, or the player not there at
 * all, and it fades at once (splash-boot.js lets it go at 9 s whatever
 * happens here). It puts the browser's bar back as it goes.
 *
 * NOTHING ELSE PLAYS UNDER IT: one drawing plays at a time, and a drawing a
 * page starts by itself (Home's first visit, a post's own page, a drawing
 * answer landed on) would stop the splash's, unseen under it. Each asks
 * BloobySplash.after(fn), which runs fn at once without a splash, or as the
 * splash has gone.
 *
 * THE REST (the site, locked: the owner, Dec 18; social/lock.py): where the
 * splash is the page (is-splash-rest), it never goes. The first time's show
 * plays, and where it would fade into the page it rests instead, on its last
 * frame: the word whole, the lamp and its light, Blooby in his last pose; the
 * stage painted again if the screen turns. Then the line under it comes up
 * (is-splash-playing comes off: social.css, THE SITE, LOCKED). Nothing cuts it
 * short (no tap, click or key lets it go) and it waits longer for its
 * pictures (PATIENT, not LATE); under Reduce Motion it rests as the still show
 * ends. A show that cannot play (a picture or the player missing) rests as the
 * still one does, the light on him in his last pose, and the line comes up. */
(function () {
  'use strict';
  var LATE = 1500, REST = 250, STILL = 700, FADE = 480, PATIENT = 8000;
  // THE SHOW'S BEATS (ms), as the films the owner said yes to: the dark before the word draws itself (as long as
  // the show's own fade, so no line of it is drawn half seen); from its period at rest to the lamp (the first
  // time); from the show coming up to the lamp (every time after); the lamp's lens warming before its light comes
  // up; the light coming up (social.css, is-lit); him standing in it before he jumps; his landing to the wink.
  var DARK = 400, SETTLE = 120, WAIT = 300, LENS = 120, LIT = 480, BEAT = 200, MARK = 60;
  // HIS JUMP, pose by pose: [ms shown, lift (px of his box, which is BOX tall), squash across, squash up], as
  // the mock the owner said yes to: each pose is reached in nine tenths of its time (at least 60 ms), rising
  // easing out and coming down easing in, then held.
  var POSES = [[280, 0, 1.06, 0.92], [110, 24, 0.97, 1.04], [140, 70, 1.0, 1.02], [340, 96, 1.0, 1.0],
               [110, 46, 1.0, 1.02], [180, 0, 1.05, 0.94], [0, 0, 1.0, 1.0]];
  var BOX = 188, TOP = 96;
  var UP = 'cubic-bezier(.2,.7,.3,1)', DOWN = 'cubic-bezier(.6,0,.8,.4)';
  // THE PERIOD'S WINK, AND ITS BLINK: pages added here after the hello's own (in which the period falls for
  // FALL pages, then rests), the word kept under them as under the hello's. Each page is the period's dot as
  // make_hello.py draws it (a pill along its long side, as thick as its short), [its drop, in the drawing's
  // widths; its width and its height, against the dot's own], and then the dot at rest. The wink is skribl's
  // own (make_hello.py's DOT_PAGES: half shut, shut, half open); the blink is an eye's: no squash across and no
  // drop, shut at once and open a little slower.
  var FALL = 6;
  var WINK = [[0.003, 1.22, 0.55], [0.006, 1.5, 0.2], [0.002, 1.18, 0.62], [0, 1, 1], [0, 1, 1]];
  var BLINK = [[0, 1.04, 0.12], [0, 1, 0.5], [0, 1, 1], [0, 1, 1], [0, 1, 1]];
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
  var resting = root.classList.contains('is-splash-rest');
  var still = false;
  try { still = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { /* moving, then */ }
  var gone = false, rested = false, late = 0;

  // THE STAGE, PAINTED HERE: the night, the lamp and its light. Painted, not a CSS gradient (the owner, Dec 5,
  // with a screenshot from the Home Screen app: "What's going on with the spotlight?"): a light that fades as
  // gently as this has only a few dozen shades on an 8-bit screen, and WebKit paints a gradient as it is, so each
  // shade held flat for up to 38 px: stripes. So every pixel is painted here, with a speckle of about one shade (a
  // triangular dither) that the eye cannot see and that leaves no stripe. The light is the one the owner drew for
  // it (their picture of a lamp hung over a stage: "There's the light source", then "I like d, but the light could
  // be more lilac", "Your pick"):
  // - THE NIGHT, at once, under everything (.splash-night): --splash-top to --splash-mid to --splash-foot.
  // - THE LAMP (.splash-lamp): its lens hung over the stage and the glow round it. It warms up first (is-lamp).
  // - ITS LIGHT (.splash-lit): a narrow cone from the lens to the floor, brightest under the lens, white at its
  //   core, lilac through its body and violet at its edges, in the icon's lilac; a lilac mist where its sides
  //   catch it; the pool on the floor where he stands, white with a lilac rim; and a faint light round it all in
  //   the dark. It comes up on him (is-lit).
  // social.css's light (the cone and the pool as gradients) stays under it for a browser that cannot paint here
  // (is-painted puts it away once these are up), and all of it goes with the splash. verify_socialapp 8 reads it.
  // Every size is in the splash's unit (--u, a pixel of the owner's phone: the pool is 296 of them wide).
  var GRAIN = 64;                       // the speckle, a tile this many pixels square
  // the lens: how far down, its half width and half height, its colour; the glow round it, how strong, how far it
  // reaches (in the lens's own size) and how much of it goes up
  var LAMP = { y: 75, rx: 25, ry: 5.6, lens: [253, 251, 255], glow: 0.45, reach: 0.8, up: 0.4 };
  // the cone: its half width under the lens and at the floor, and how soon it opens; its colours under the lens,
  // down its body and at its edges, how far down it is white and how violet its edges; its edges' softness at the
  // lens and how much softer at the floor; its core's width and how much of it is flat across; the light round it
  var CONE = { top: 22, foot: 145, open: 0.7, core: [246, 243, 255], body: [208, 196, 255], edge: [134, 114, 240],
               white: 0.5, tint: 0.5, soft: 0.38, softer: 0.12, coreW: 0.3, flat: 0.72, round: 0.42 };
  // the mist: how much, its colour, its billows across and down, how far out from the cone it reaches (more the
  // lower it is), between which depths of the light (0 the lens, 1 the floor), and how much it stirs the cone
  var MIST = { a: 0.42, col: [150, 126, 255], sx: 150, sy: 95, reach: 60, grow: 1.2, band: [0.28, 0.72, 1.06, 1.32], stir: 0.06 };
  // the pool: its half width and half height, its white middle, its lilac rim and the violet halo round it
  var POOL = { rx: 148, ry: 24, core: 0.95, ring: 0.55, halo: 0.5, col: [242, 236, 255], rim: [204, 188, 255], round: [128, 104, 240] };
  var canvases = null, again = 0;

  function hex(s) {
    var m = /^#([0-9a-f]{6})$/i.exec(String(s).trim());
    return m ? [0, 2, 4].map(function (i) { return parseInt(m[1].slice(i, i + 2), 16); }) : null;
  }
  function sm(a, b, x) {
    var t = (x - a) / (b - a);
    t = t < 0 ? 0 : t > 1 ? 1 : t;
    return t * t * (3 - 2 * t);
  }
  // The mist's billows: value noise, four octaves of it.
  function hash(i, j) {
    var h = (Math.imul(i, 374761393) + Math.imul(j, 668265263)) | 0;
    h = Math.imul(h ^ (h >>> 13), 1274126177);
    h ^= h >>> 16;
    return (h >>> 0) / 4294967296;
  }
  function noise(x, y) {
    var i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j, sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
    var a = hash(i, j), b = hash(i + 1, j), c = hash(i, j + 1), e = hash(i + 1, j + 1);
    return a + (b - a) * sx + (c - a) * sy + (a - b - c + e) * sx * sy;
  }
  function billows(x, y) {
    var s = 0, amp = 0.5, f = 1, n = 0;
    for (var o = 0; o < 4; o++) { s += amp * noise(x * f + o * 17.3, y * f - o * 9.1); n += amp; f *= 2.07; amp *= 0.5; }
    return s / n;
  }

  // Paint the night, the lamp and its light for the splash as it is now (again if the screen turns), in the
  // screen's own pixels (no more than 8 million of them: a big desk's window is painted a little coarser and drawn
  // up). The work is done a row at a time by small functions, which a browser makes fast after a few rows.
  function stage() {
    var pool = el.querySelector('.splash-pool'), show = el.querySelector('.splash-show'), cs = window.getComputedStyle(el);
    var c0 = hex(cs.getPropertyValue('--splash-top')), c1 = hex(cs.getPropertyValue('--splash-mid'));
    var c2 = hex(cs.getPropertyValue('--splash-foot'));
    if (!pool || !show || !c0 || !c1 || !c2 || !window.Float32Array || !Math.imul) return;
    var at = el.getBoundingClientRect(), P = pool.getBoundingClientRect();
    var dpr = Math.min(3, window.devicePixelRatio || 1, Math.sqrt(8e6 / Math.max(1, at.width * at.height)));
    var W = Math.round(at.width * dpr), H = Math.round(at.height * dpr);
    if (!W || !H || !P.width) return;
    if (!canvases) {
      var made = [document.createElement('canvas'), document.createElement('canvas'), document.createElement('canvas')];
      if (!made[0].getContext || !made[0].getContext('2d') || !made[1].getContext('2d') || !made[2].getContext('2d')) return;
      made[0].className = 'splash-night';
      made[1].className = 'splash-lit';
      made[2].className = 'splash-lamp';
      for (var m = 0; m < 3; m++) made[m].setAttribute('aria-hidden', 'true');
      el.insertBefore(made[0], show);
      show.insertBefore(made[1], pool.nextSibling);
      show.insertBefore(made[2], made[1].nextSibling);
      canvases = made;
    }
    var night = canvases[0], lit = canvases[1], lamp = canvases[2], i, j, x, y;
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

    // Where the light is: the splash's unit, the cone's axis (the pool's middle, across) and its lens over it, the
    // pool's middle, and the light's depth, from the lens to the floor.
    var u = P.width / (2 * POOL.rx), cx = P.left - at.left + P.width / 2, cy = P.top - at.top + P.height / 2;
    var ly = LAMP.y * u, drop = cy - ly, K = CONE.core;
    var ls = Math.min(1, dpr), LW = Math.round(at.width * ls), LH = Math.round(at.height * ls);
    lit.width = LW;
    lit.height = LH;
    if (!(drop > 0)) return;

    // THE LIGHT. It is soft all over (the lamp's crisp lens is on a canvas of its own, over it), so it is painted
    // at a pixel a point and drawn up to a sharp screen's pixels, which no eye can tell (on a phone at 3x, a shade
    // apart from it painted at half the screen's pixels, and a third of the work): its rows from the top of the
    // screen (the faint light round the lens) down to where it, its mist and the pool's halo have all faded out,
    // and its columns as far as the faint light round the cone reaches; the night under it is the night's own
    // colour, and the rest is left clear, where the night shows.
    var yEnd = Math.min(LH, Math.ceil(Math.max(ly + MIST.band[3] * drop, cy + 1.8 * POOL.ry * u) * ls));
    var wide = 3 * (CONE.foot + 120) * u;
    var xa = Math.max(0, Math.floor((cx - wide) * ls)), xb = Math.min(LW, Math.ceil((cx + wide) * ls));
    var w = xb - xa, h = yEnd;
    if (w > 0 && h > 0) {
      // The mist's billows, read on a grid G pixels apart and smoothly between: their finest are about 17 points
      // across, so no eye can tell them from every pixel's own, and it takes a sixteenth of the time.
      var G = 4, gw = Math.ceil(w / G) + 2, gh = Math.ceil(h / G) + 2, mist = new Float32Array(gw * gh);
      var mx = 1 / (MIST.sx * u * ls), my = 1 / (MIST.sy * u * ls);
      for (j = 0; j < gh; j++) for (i = 0; i < gw; i++) mist[j * gw + i] = billows((xa + i * G + 0.5) * mx, (j * G + 0.5) * my);
      var E = CONE.edge, B = CONE.body, M = MIST.col, PC = POOL.col, PR = POOL.rim, PH = POOL.round;
      var prx = 1 / (POOL.rx * u), pry = 1 / (POOL.ry * u), pxs = 1.8 * POOL.rx * u, coreW = 1 / CONE.coreW;
      var lc = lit.getContext('2d'), li = lc.createImageData(w, h), q = new Uint32Array(li.data.buffer);
      var litRow = function (Y) {
        var y = (Y + 0.5) / ls, t = (y - ly) / drop, t1 = t < 0 ? 0 : t > 1 ? 1 : t;
        // the night here
        var n = y / at.height, lo = n < 0.5 ? c0 : c1, hi = n < 0.5 ? c1 : c2, f = n < 0.5 ? n * 2 : n * 2 - 1;
        var r0 = lo[0] + (hi[0] - lo[0]) * f, g0 = lo[1] + (hi[1] - lo[1]) * f, b0 = lo[2] + (hi[2] - lo[2]) * f;
        // the cone's half width here, how bright it is (most under the lens, and gone a little past the floor),
        // its colour here and its edges' softness
        var half = (CONE.top + (CONE.foot - CONE.top) * Math.pow(t1, CONE.open)) * u, hn = 1 / Math.max(1, half);
        var on = t > 0 && t < 1.3;
        var I = on ? (1 - 0.22 * t1 + 0.22 * Math.exp(-t / 0.05)) * (t > 1 ? 1 - sm(1, 1.12, t) : 1) : 0;
        var k = sm(0, CONE.white, t), kr = K[0] + (B[0] - K[0]) * k, kg = K[1] + (B[1] - K[1]) * k, kb = K[2] + (B[2] - K[2]) * k;
        var soft = CONE.soft + CONE.softer * t1, reachCone = 1 + soft;
        // the faint light round it, and the mist
        var round = CONE.round * sm(-0.2, 0.7, t) * (1 - sm(1.0, 1.3, t)), rw = 1 / (half + 120 * u);
        var band = MIST.a * sm(MIST.band[0], MIST.band[1], t) * (1 - sm(MIST.band[2], MIST.band[3], t));
        var reach = 1 / (MIST.reach * u * (0.5 + MIST.grow * (t < 0 ? 0 : t > 1.2 ? 1.2 : t)));
        // the pool
        var dy = (y - cy) * pry, dy2 = dy * dy, inPool = dy2 < 3.24;
        var gy = Y / G, j0 = gy | 0, wy = gy - j0, o0 = j0 * gw, o1 = o0 + gw, z = (Y & (GRAIN - 1)) * GRAIN, o = Y * w - xa;
        for (var X = xa; X < xb; X++) {
          var dx = (X + 0.5) / ls - cx, ax = dx < 0 ? -dx : dx, r = r0, g = g0, b = b0, a, d;
          if (round > 0) {
            d = ax * rw;
            a = round * Math.exp(-d * d);
            r += (E[0] - r) * a; g += (E[1] - g) * a; b += (E[2] - b) * a;
          }
          var dn = ax * hn, cone = on && dn < reachCone, N = 0.5;
          if (band > 0 || cone) {
            var gx = (X - xa) / G, i0 = gx | 0, wx = gx - i0, m0 = mist[o0 + i0], m1 = mist[o1 + i0];
            N = (m0 + (mist[o0 + i0 + 1] - m0) * wx) * (1 - wy) + (m1 + (mist[o1 + i0 + 1] - m1) * wx) * wy;
          }
          if (band > 0) {
            d = ax - 0.85 * half;
            d = d > 0 ? d * reach : 0;
            a = band * sm(0.46, 0.86, N) * Math.exp(-d * d);
            r += (M[0] - r) * a; g += (M[1] - g) * a; b += (M[2] - b) * a;
          }
          if (cone) {
            a = I * (1 - sm(1 - soft, reachCone, dn)) * (CONE.flat + (1 - CONE.flat) * Math.exp(-dn * dn * coreW))
              * (1 - MIST.stir + 2 * MIST.stir * sm(0.3, 0.8, N));
            if (a > 1) a = 1;
            var e = sm(0.35, 1.0, dn) * CONE.tint;
            r += (kr + (E[0] - kr) * e - r) * a; g += (kg + (E[1] - kg) * e - g) * a; b += (kb + (E[2] - kb) * e - b) * a;
          }
          if (inPool && ax < pxs) {
            d = dx * prx;
            var pe = Math.sqrt(d * d + dy2);
            if (pe < 1.8) {
              d = pe > 0.7 ? (pe - 0.7) / 0.38 : 0;
              a = POOL.halo * Math.exp(-d * d);
              r += (PH[0] - r) * a; g += (PH[1] - g) * a; b += (PH[2] - b) * a;
              if (pe < 1) {
                a = POOL.core * (pe < 0.55 ? 1 : 1 - sm(0.55, 1, pe));
                r += (PC[0] - r) * a; g += (PC[1] - g) * a; b += (PC[2] - b) * a;
              }
              d = (pe - 0.8) / 0.13;
              a = POOL.ring * Math.exp(-d * d);
              r += (PR[0] - r) * a; g += (PR[1] - g) * a; b += (PR[2] - b) * a;
            }
          }
          var sp = grain[z + (X & (GRAIN - 1))];
          q[o + X] = pixel(r + sp, g + sp, b + sp);
        }
      };
      for (y = 0; y < h; y++) litRow(y);
      lc.putImageData(li, xa, 0);
    }

    // THE LAMP, at the screen's own pixels (its lens has a crisp edge), over the light: its lens and the glow
    // round it (less of it above the lens), as one colour and how much of what is under it that covers, the light
    // or, before the light, the night.
    var lrx = LAMP.rx * u, lry = LAMP.ry * u;
    var X0 = Math.max(0, Math.floor((cx - 3.4 * lrx) * dpr)), X1 = Math.min(W, Math.ceil((cx + 3.4 * lrx) * dpr));
    var Y0 = Math.max(0, Math.floor((ly - 3.4 * lry) * dpr)), Y1 = Math.min(H, Math.ceil((ly + 3.4 * lry) * dpr));
    var lw = X1 - X0, lh = Y1 - Y0;
    lamp.width = Math.max(0, lw);
    lamp.height = Math.max(0, lh);
    lamp.style.left = X0 / dpr + 'px';
    lamp.style.top = Y0 / dpr + 'px';
    lamp.style.width = Math.max(0, lw) / dpr + 'px';
    lamp.style.height = Math.max(0, lh) / dpr + 'px';
    if (lw > 0 && lh > 0) {
      var mc = lamp.getContext('2d'), mi = mc.createImageData(lw, lh), md = mi.data, L = LAMP.lens;
      var lampRow = function (Y) {
        var yy = (Y + 0.5) / dpr, ey = (yy - ly) / lry, up = yy > ly ? 1 : LAMP.up, z = (Y & (GRAIN - 1)) * GRAIN;
        for (var X = X0; X < X1; X++) {
          var ex = ((X + 0.5) / dpr - cx) / lrx, le = Math.sqrt(ex * ex + ey * ey), d = le > 1 ? (le - 1) / LAMP.reach : 0;
          var lens = 1 - sm(0.85, 1.05, le), glow = LAMP.glow * Math.exp(-d * d) * up * (1 - lens), A = lens + glow;
          if (A < 0.002) continue;
          var sp = grain[z + (X & (GRAIN - 1))], p = ((Y - Y0) * lw + X - X0) * 4;
          md[p] = (L[0] * lens + K[0] * glow) / A + sp;
          md[p + 1] = (L[1] * lens + K[1] * glow) / A + sp;
          md[p + 2] = (L[2] * lens + K[2] * glow) / A + sp;
          md[p + 3] = A * 255 + sp;
        }
      };
      for (y = Y0; y < Y1; y++) lampRow(y);
      mc.putImageData(mi, 0, 0);
    }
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

  // THE REST: the show stays where it ended (played), or, where it could not play, the light comes up on him in
  // his last pose; then the line under it comes up.
  function settle(played) {
    if (rested) return;
    rested = true;
    window.clearTimeout(late);
    if (!played && el) {
      if (img && !img.getAttribute('src')) img.src = img.getAttribute('data-src');
      el.classList.add('is-on', 'is-lamp', 'is-lit', 'is-still');
    }
    root.classList.remove('is-splash-playing');
  }
  function done() {
    if (resting) settle(true);
    else leave();
  }

  function leave() {
    if (resting) { settle(false); return; }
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

  // The wink's pages (or the blink's) after the hello's own, as WINK says: each a copy of its last page (the
  // period at rest) with the dot drawn again, and the word under them all. How many were added (none, if the
  // drawing is not the hello this knows).
  function marks(payload, rows) {
    var fr = payload.frames, n0 = fr && fr.length, last = n0 && fr[n0 - 1], pts = last && last.strokes;
    var cw = payload.canvasSize && payload.canvasSize.cssWidth, under = payload.under;
    if (!pts || pts.length < 2 || !(cw > 0) || !under || under.to !== n0 - 1) return 0;
    var n = pts.length, cx = 0, cy = 0, dot = pts[0].size;
    for (var i = 0; i < n; i++) { cx += pts[i].x / n; cy += pts[i].y / n; }
    rows.forEach(function (w) {
      var Wd = dot * w[1], Ht = dot * w[2], y = cy + w[0] * cw, across = Wd >= Ht;
      var half = Math.max(0.4, (Math.max(Wd, Ht) - Math.min(Wd, Ht)) / 2);
      var page = JSON.parse(JSON.stringify(last));
      page.strokes = pts.map(function (q, k) {
        var o = {}, at = k / (n - 1);
        for (var key in q) if (Object.prototype.hasOwnProperty.call(q, key)) o[key] = q[key];
        o.x = across ? cx - half + 2 * half * at : cx;
        o.y = across ? y : y - half + 2 * half * at;
        o.size = Math.min(Wd, Ht);
        return o;
      });
      fr.push(page);
    });
    payload.under = { page: under.page, from: under.from, to: fr.length - 1 };
    return rows.length;
  }

  function play(player, payload, added) {
    window.clearTimeout(late);
    var page = 1000 / (payload.fps || 12), total = player.state().totalMs;
    // The hello's moments: its period at rest (the middle of its rest, after it falls), and where the pages added
    // here begin.
    var word = total - (payload.frames.length - 1) * page;
    var rest = word + (FALL + 1.5) * page, mark = total - added * page;
    if (still || !jump.animate) {
      // Still: the light comes up on him in his last pose and on the word whole, a moment, then the fade.
      el.classList.add('is-still');
      player.seek(rest);
      el.classList.add('is-on', 'is-lamp', 'is-lit');
      window.setTimeout(done, LIT + STILL);
      return;
    }
    function after(ms, fn) { window.setTimeout(function () { if (!gone) fn(); }, ms); }
    // The lamp warms up, its light comes up on him, and a beat later he jumps.
    function lamp() {
      el.classList.add('is-lamp');
      after(LENS, function () { el.classList.add('is-lit'); after(LIT + BEAT, hop); });
    }
    function hop() {
      var tr = tracks(), opts = { duration: tr.total, fill: 'both' }, down = false;
      var a = jump.animate(tr.him, opts);
      img.animate(tr.strip, opts);
      shadow.animate(tr.shade, opts);
      var landed = function () { if (down) return; down = true; after(MARK, wink); };
      if (a.finished) a.finished.then(landed, landed);
      window.setTimeout(landed, tr.total + 100);   // whatever becomes of the promise
    }
    // As he lands, the period winks (or blinks): the drawing played from just before its added pages to its end,
    // and then a moment's rest. Where the word has got to, through the player's own seam (docs/INTEGRATION.md,
    // "Where the playhead is"): played through, and stopped there.
    function wink() {
      player.seek(mark - 1.5 * page);
      player.play();
      (function watch() {
        if (gone) return;
        var h = player.playhead();
        if (!h.playing && h.ms >= total - 1) { after(REST, done); return; }
        window.requestAnimationFrame(watch);
      })();
    }
    if (!first) {
      // After the first time: the word there in the dark, and a moment later the lamp.
      player.seek(rest);
      el.classList.add('is-on');
      after(WAIT, lamp);
      return;
    }
    // The first time: in the dark, the word draws itself and its period falls; it is held there at rest, and a
    // beat later the lamp.
    player.seek(0);
    el.classList.add('is-on');
    after(DARK, function () {
      player.play();
      (function watch() {
        if (gone) return;
        if (player.playhead().ms >= rest) { player.seek(rest); after(SETTLE, lamp); return; }
        window.requestAnimationFrame(watch);
      })();
    });
  }

  if (!el || !box || !img || !shadow || !window.SkriblInline || !window.fetch || !window.Promise) { leave(); return; }
  if (!resting) {
    el.addEventListener('pointerdown', leave);
    document.addEventListener('keydown', leave, { once: true });
  }
  late = window.setTimeout(leave, resting ? PATIENT : LATE);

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
      if (gone || rested) return;
      var payload = got[0], added = marks(payload, first ? WINK : BLINK);
      var player = window.SkriblInline.attach(box, payload);
      if (!player) throw new Error('not the player\'s markup');
      (function ready() {
        if (gone || rested) return;
        if (!player.state().loaded) { window.requestAnimationFrame(ready); return; }
        play(player, payload, added);
      })();
    })
    .catch(leave);
})();
