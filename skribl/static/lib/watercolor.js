/* Watercolor: water that flows across the paper and carries its colour, worked out as it dries (WATERCOLOR, step 1: the owner's "All yes", Dec 16, to the mock of Dec 13; DECISIONS.md, "Watercolor").
 *
 * After the research on painting watercolour with a computer (Curtis and
 * others, SIGGRAPH 1997): the water runs from wetter to drier and takes its
 * colour with it, so a wet colour bleeds into wet paint beside it; the paper
 * soaks it up along its fibres; the edge dries first, so colour rides out to
 * it and dries darker there. Each paint has its own character, as real
 * pigments do (some settle into the paper's texture, some stain, light ones
 * run farther), and paints mix the way paint does: worked out from how much
 * light each absorbs and scatters (Kubelka and Munk), in linear light.
 *
 * ONE PAINTING A DRAWING, ITS OWN STATE. create() makes one for a drawing of
 * w x h of its own pixels on one of Skribl's papers (lib/grain.js's six, or
 * Plain): a grid of CELL px cells, worked out HZ steps a second of the
 * drawing's own time. The Pad paints into one as you draw, and a replay
 * paints a fresh one from the drawing's timeline, so the two come out the
 * same: everything it does is driven by what it is told (dabs at their
 * places, the paper's wetting, drying and tilting at their times) and by the
 * steps between, never by the clock on the wall.
 *
 *   var wc = SkriblWatercolor.create(w, h, { paper: 'cold', ground: '#f6f2ea' })
 *   wc.line(pts, i, brush, at)     the dabs of a line's i-th point, as the
 *                                  drawing keeps it ({ x, y, size }), and its
 *                                  brush resting there; brush, the line's
 *                                  first point's `wc`: { p: its paints ([id,
 *                                  share] pairs, none for clear water), w:
 *                                  Water, b: Bleed, g: Pigment, e: Edges };
 *                                  at, the point's time on the water's clock
 *   wc.lift()                      the brush comes off the paper
 *   wc.wet() / wc.dry() / wc.tilt(deg)   the paper's own
 *   wc.to(ms)                      the water worked out to ms on its clock;
 *                                  with a deadline (performance.now() ms) it
 *                                  stops there; it answers whether it got
 *                                  all the way (a call does 240 steps at most)
 *   wc.settle([until])             a take's end: the water dries out, step by
 *                                  step, rims and all, while its clock waits
 *   wc.earliest()                  the earliest ms a point may be laid at now
 *
 * THE WATER'S CLOCK is the drawing's own time as every replay counts it
 * (lib/replayline.js clockMap): the sum of the forward gaps between its
 * points, so a take begins where the one before ended. The drying at a
 * take's end (settle) is the water's alone: the clock waits for it, so the
 * next take paints on the paper as it dried. Everything is in whole steps,
 * HZ to the second: a time is a step by floor(ms * HZ / 1000), the same in
 * every browser.
 *   wc.draw(ctx)                   the layer, onto a canvas the drawing's size
 *                                  (ctx's own transform puts it there):
 *                                  see-through where there is no paint
 *   wc.snapshot() / wc.restore(s) / wc.reset()
 *   wc.wetness(on)                 the paper's wet places shown in blue
 *
 *   SkriblWatercolor.PAINTS    the paints, each { id, name, rw, o, gran,
 *                              stain, dens, say }
 *   SkriblWatercolor.PALETTES  the tins, each { id, name, paints, say }
 *   SkriblWatercolor.WATER     clear water's id: no paint, it wets the paper
 *   SkriblWatercolor.hex(paints, x)   how x of a paint, or a mix ([id,
 *                              share] pairs), looks over white: a swatch
 *   SkriblWatercolor.SETTINGS  the brush's own (Water, Bleed, Pigment,
 *                              Edges, as a line keeps them: w, b, g, e),
 *                              with their ranges
 */
(function (global) {
  'use strict';

  var CELL = 4, HZ = 30, REST = 4;   // a brush still for REST steps (0.13 s) is resting
  // This file's own address, for its helper thread (helper(), below): read as
  // the file runs, the one moment a script knows it.
  var SRC = global.document && global.document.currentScript ? global.document.currentScript.src : '';

  /* THE PAPERS, by the specs a drawing book prints on its cover (the mock's;
   * lib/grain.js draws their look): tooth, how much the grain shows and
   * catches; bumps, its two sizes; shade, how its bumps show in the light;
   * absorb, how fast it drinks standing water; fibre, how far water creeps
   * along its fibres, fibreLen their length; hold, how freely water moves on
   * its surface; cockle, how much it buckles when soaked; mottle, a
   * parchment's blotches. Plain is a smooth, easy paper. */
  var PAPERS = {
    '':     { seed: 5,  tooth: 0.08, bumps: [2.2, 4.6], shade: 0.02, absorb: 0.6, fibre: 0.5, fibreLen: [3, 10], fibreShow: 0, hold: 1.1, cockle: 0, mottle: 0 },
    cold:   { seed: 7,  tooth: 0.35, bumps: [2.6, 5.3], shade: 0.05, absorb: 0.7, fibre: 1, fibreLen: [4, 16], fibreShow: 0, hold: 1, cockle: 0, mottle: 0 },
    hot:    { seed: 11, tooth: 0.1, bumps: [1.8, 3.7], shade: 0.012, absorb: 0.45, fibre: 0.5, fibreLen: [3, 10], fibreShow: 0, hold: 1.35, cockle: 0, mottle: 0 },
    rough:  { seed: 13, tooth: 0.6, bumps: [3.4, 7.2], shade: 0.09, absorb: 0.7, fibre: 1, fibreLen: [4, 16], fibreShow: 0, hold: 0.85, cockle: 0, mottle: 0 },
    hemp:   { seed: 17, tooth: 0.3, bumps: [2.6, 5.3], shade: 0.045, absorb: 1.6, fibre: 2.2, fibreLen: [10, 28], fibreShow: 0.06, hold: 0.9, cockle: 0, mottle: 0 },
    sketch: { seed: 19, tooth: 0.2, bumps: [2, 4.4], shade: 0.03, absorb: 2.2, fibre: 0.7, fibreLen: [3, 8], fibreShow: 0, hold: 0.8, cockle: 1, mottle: 0 },
    parch:  { seed: 23, tooth: 0.06, bumps: [3, 9], shade: 0.01, absorb: 0.1, fibre: 0, fibreLen: [0, 0], fibreShow: 0, hold: 1.6, cockle: 0, mottle: 0.06 }
  };

  /* THE PAINTS: real watercolour pigments. rw, a strong wash of it over
   * white; o, how much light it scatters back over black (how opaque);
   * gran, how much it settles into the paper's dips; stain, how firmly it
   * holds once down (1 never lifts); dens, how heavy (heavy settles fast and
   * stays where it is laid; light travels with the water). */
  var PAINTS = [
    { id: 'hansa',    name: 'Hansa yellow',      rw: '#f5c518', o: 0.06, gran: 0,    stain: 0.35, dens: 0.4,  say: 'Bright and clear. Smooth, and it travels well in wet paint.' },
    { id: 'ochre',    name: 'Yellow ochre',      rw: '#c99a3a', o: 0.25, gran: 0.3,  stain: 0.2,  dens: 0.85, say: 'An earth yellow. A little opaque; it settles, and lifts with water.' },
    { id: 'cadred',   name: 'Cadmium red',       rw: '#d6362b', o: 0.3,  gran: 0.1,  stain: 0.3,  dens: 0.95, say: 'A warm, bright red. A little opaque, and heavy: it stays where you put it.' },
    { id: 'rose',     name: 'Quinacridone rose', rw: '#d23c78', o: 0.04, gran: 0.05, stain: 0.8,  dens: 0.35, say: 'A cool pink. It stains: once dry, it won’t wash back out.' },
    { id: 'violet',   name: 'Violet',            rw: '#7452e0', o: 0.04, gran: 0.1,  stain: 0.7,  dens: 0.4,  say: 'The purple you know. Smooth, and it stains.' },
    { id: 'ultra',    name: 'Ultramarine',       rw: '#3a4cc0', o: 0.05, gran: 0.9,  stain: 0.2,  dens: 1.0,  say: 'Settles into the paper’s texture. Heavy, so it stays where you put it, and it lifts with water.' },
    { id: 'phthalo',  name: 'Phthalo blue',      rw: '#0b5e9e', o: 0.03, gran: 0,    stain: 0.95, dens: 0.3,  say: 'Very strong. Light, so it runs far in wet paint, and it stains.' },
    { id: 'cerulean', name: 'Cerulean',          rw: '#4fa3d6', o: 0.35, gran: 0.7,  stain: 0.15, dens: 0.9,  say: 'A little chalky: it scatters light back, so it sits pale over a dark. Settles into the texture.' },
    { id: 'indigo',   name: 'Indigo',            rw: '#2b3352', o: 0.05, gran: 0.15, stain: 0.7,  dens: 0.5,  say: 'A deep night blue. It stains.' },
    { id: 'pgreen',   name: 'Phthalo green',     rw: '#0f7a62', o: 0.03, gran: 0,    stain: 0.95, dens: 0.3,  say: 'A strong, cool green. Light, so it runs far in wet paint, and it stains.' },
    { id: 'sap',      name: 'Sap green',         rw: '#5e8f2e', o: 0.06, gran: 0.15, stain: 0.5,  dens: 0.5,  say: 'A leafy green. Smooth.' },
    { id: 'sienna',   name: 'Burnt sienna',      rw: '#b0532a', o: 0.12, gran: 0.6,  stain: 0.3,  dens: 0.8,  say: 'A warm earth. Settles into the texture, and lifts with water.' },
    { id: 'payne',    name: 'Payne’s grey', rw: '#3d4452', o: 0.08, gran: 0.4,  stain: 0.4,  dens: 0.7,  say: 'For darks. Settles a little.' },
    { id: 'white',    name: 'White gouache',     rw: '#ffffff', o: 0.9,  gran: 0,    stain: 0.1,  dens: 0.9,  say: 'Opaque white. Over dry paint it covers: highlights at the end, the way painters add them.' }
  ];
  var PALETTES = [
    { id: 'nine', name: 'Nine', paints: ['hansa', 'rose', 'violet', 'ultra', 'phthalo', 'cerulean', 'sap', 'sienna', 'payne'], say: 'Nine to play with.' },
    { id: 'land', name: 'Landscape', paints: ['cerulean', 'ultra', 'indigo', 'ochre', 'sap', 'sienna', 'cadred', 'payne'], say: 'Skies, hills and shadows: the blues and the earths.' },
    { id: 'botanic', name: 'Botanical', paints: ['hansa', 'cadred', 'rose', 'violet', 'pgreen', 'sap', 'ultra', 'sienna'], say: 'Petals and leaves: clean, bright colours and the staining greens.' },
    { id: 'triad', name: 'Three primaries', paints: ['hansa', 'rose', 'phthalo'], say: 'Mix every colour from three: a yellow, a red and a blue.' },
    { id: 'urban', name: 'Urban sketching', paints: ['ultra', 'sienna', 'ochre', 'indigo', 'white'], say: 'A small tin for out and about, with white gouache for the highlights.' }
  ];
  var WATER = 'water';
  /* THE BRUSH'S OWN: its width, how long it stays wet, how far it runs, how
   * strong its colour, how dark its rim dries. */
  var SETTINGS = {
    w: { min: 1, max: 12, v: 5 },
    b: { min: 0, max: 100, v: 55 },
    g: { min: 10, max: 100, v: 65 },
    e: { min: 0, max: 100, v: 45 }
  };
  var NP = PAINTS.length, AT = {};
  PAINTS.forEach(function (pg, p) { AT[pg.id] = p; });

  /* THE SAME WATER IN EVERY BROWSER. A replay paints the drawing again, so
   * the water has to come out the same on an iPhone as it did in the Pad.
   * Math.sin and Math.cos are only approximated, each engine its own way
   * (the last digit can differ between Chrome's and Safari's), and the water
   * feeds every value into the next, so a hair's difference on a fibre or a
   * bristle's streak could grow into another painting. This sine is made of
   * adds and multiplies, which every engine rounds the same way (IEEE 754),
   * as it rounds Math.sqrt, the one root the water takes. The colours alone
   * use Math.pow, Math.log and Math.exp: they are worked out for the screen
   * and never fed back into the water. */
  var PI = Math.PI, TAU = 2 * Math.PI, HALF = Math.PI / 2;
  function dsin(x) {
    x -= TAU * Math.floor((x + PI) / TAU);
    if (x > HALF) x = PI - x; else if (x < -HALF) x = -PI - x;
    var x2 = x * x;
    return x * (1 - x2 / 6 * (1 - x2 / 20 * (1 - x2 / 42 * (1 - x2 / 72 * (1 - x2 / 110)))));
  }
  function dcos(x) { return dsin(x + HALF); }

  /* ---- colour as light (Kubelka and Munk) ---- */
  function lin(v) { v /= 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }
  var TO8 = new Uint8ClampedArray(4096);
  for (var q = 0; q < 4096; q++) { var vq = q / 4095; TO8[q] = Math.round(255 * (vq <= 0.0031308 ? vq * 12.92 : 1.055 * Math.pow(vq, 1 / 2.4) - 0.055)); }
  function to8(v) { return TO8[v <= 0 ? 0 : v >= 1 ? 4095 : (v * 4095 + 0.5) | 0]; }
  function rgb(hex) {
    var m = /^#?([0-9a-f]{6})$/i.exec(String(hex || '').trim());
    if (!m) return [255, 255, 255];
    var n = parseInt(m[1], 16);
    return [n >> 16 & 255, n >> 8 & 255, n & 255];
  }
  function ksOf(rw, rb) {
    rw = Math.min(0.97, Math.max(0.004, rw)); rb = Math.min(rw * 0.9, Math.max(0.002, rb));
    var a = 0.5 * (rw + (rb - rw + 1) / rb), b = Math.sqrt(a * a - 1);
    var x = Math.max(1.0001, (a - 1) * (1 + rw) / (b * (1 - rw)));
    var s = 0.5 * Math.log((x + 1) / (x - 1)) / b;
    return [s * (a - 1), s];
  }
  var PK = new Float64Array(NP * 3), PS = new Float64Array(NP * 3);
  PAINTS.forEach(function (pg, p) {
    var c = rgb(pg.rw).map(lin);
    for (var k = 0; k < 3; k++) { var ks = ksOf(c[k], pg.o * c[k]); PK[p * 3 + k] = ks[0]; PS[p * 3 + k] = ks[1]; }
  });
  /* A layer of paint (its K and S, times how much) over a ground reflecting g. */
  function km(k, s, g) {
    if (k + s < 1e-7) return g;
    s = Math.max(s, 1e-7);
    var a = 1 + k / s, b = Math.sqrt(Math.max(1e-12, a * a - 1)), bs = Math.min(40, b * s), e = Math.exp(bs), ie = 1 / e;
    var sh = 0.5 * (e - ie), c = a * sh + 0.5 * b * (e + ie), r = sh / c, t = b / c;
    return r + t * t * g / (1 - r * g);
  }
  /* How x of a paint, or a mix ([id, share] pairs), looks over white. */
  function hex(list, x) {
    if (typeof list === 'string') list = [[list, 1]];
    var out = '#';
    for (var c = 0; c < 3; c++) {
      var k = 0, s = 0;
      for (var i = 0; i < list.length; i++) {
        var p = AT[list[i][0]];
        if (p == null) continue;
        k += x * list[i][1] * PK[p * 3 + c]; s += x * list[i][1] * PS[p * 3 + c];
      }
      var v = to8(km(k, s, 1)).toString(16);
      out += v.length < 2 ? '0' + v : v;
    }
    return out;
  }
  /* Each paint's character, in the water's own units. */
  var CARRY = new Float32Array(NP), MIXR = new Float32Array(NP), SETTLE = new Float32Array(NP),
      GR = new Float32Array(NP), LIFT = new Float32Array(NP), SHOWG = new Float32Array(NP);
  PAINTS.forEach(function (pg, p) {
    CARRY[p] = 1 - 0.25 * pg.dens;
    MIXR[p] = 1.3 - 0.6 * pg.dens;
    SETTLE[p] = 0.006 * (0.4 + 1.2 * pg.dens);
    GR[p] = 0.4 + 2.6 * pg.gran;
    LIFT[p] = 0.0015 * (1 - pg.stain);
    SHOWG[p] = 0.15 + pg.gran;
  });
  var WETC = [0.05, 0.32, 1];

  function bunion(b, x0, y0, x1, y1) {
    if (!b) return { x0: x0, y0: y0, x1: x1, y1: y1 };
    if (x0 < b.x0) b.x0 = x0; if (y0 < b.y0) b.y0 = y0; if (x1 > b.x1) b.x1 = x1; if (y1 > b.y1) b.y1 = y1;
    return b;
  }
  function copyBox(b) { return b ? { x0: b.x0, y0: b.y0, x1: b.x1, y1: b.y1 } : null; }
  /* What a line's settings are, in the water's own units. */
  function waterOf(set) {
    var lay = 0.3 + 0.12 * set.w, dryb = set.w <= 3;
    return { load: lay / 5,
             dry: lay / (30 * (set.w + 0.5)),
             flow: 0.05 + 0.25 * set.b / 100,
             conc: 0.9 * set.g / 100 * (dryb ? 1.6 : 1),
             edge: set.e / 100,
             skip: dryb ? 0.3 + 0.09 * set.w : 0,
             damp: dryb ? 0.3 : 0.6 };
  }
  /* A line's paints as the grid knows them: [index, share] pairs. */
  function paintsOf(list) {
    var out = [];
    (list || []).forEach(function (pair) { var p = AT[pair[0]]; if (p != null && pair[1] > 0) out.push([p, pair[1]]); });
    return out;
  }

  function create(w, h, opts) {
    opts = opts || {};
    var GW = Math.max(8, Math.ceil(w / CELL)), GH = Math.max(8, Math.ceil(h / CELL)), N = GW * GH;
    var G = new Float32Array(N), FIB = new Float32Array(N), ZC = new Float32Array(N), SH = new Float32Array(N * 3),
        SITE = new Uint8Array(N);
    var H = new Float32Array(N), S = new Float32Array(N), FX = new Float32Array(N), FY = new Float32Array(N),
        DH = new Float32Array(N), SC = new Float32Array(N), WET = new Uint8Array(N),
        R = new Float32Array(N), B = new Float32Array(N), E = new Float32Array(N), RUN = new Uint8Array(N);
    /* A CELL MAY BE PARTLY WET (the owner, Dec 22, a 5px line on a wide desk:
     * "it looks jagged doesn't it?"). A cell was all wet or all dry, so the
     * edge of every wet place climbed a slope a whole cell at a time, steps
     * you could count once a cell was seven of the screen's pixels. A: the
     * share of it the brush covered, 0 to 1, and PT, 1 where that is part of
     * it (0: no brush has been there, and water that creeps in has all of it).
     * The water in a partly wet cell stands as high as its neighbours' on that
     * share alone, so it holds that share of the water and of the paint; it
     * soaks, creeps, dries and rims by its share, and it is all wet once the
     * water has run out past it. A cell wholly wet is reckoned as every wet
     * cell was. verify_wateredge holds it. */
    var A = new Float32Array(N), PT = new Uint8Array(N);
    var P = [], D = [], U = [], DP = [];
    for (var p0 = 0; p0 < NP; p0++) { P.push(null); D.push(null); U.push(null); DP.push(null); }
    function use(p) {   // a paint's grids, made when it first comes onto the paper
      if (!P[p]) { P[p] = new Float32Array(N); D[p] = new Float32Array(N); U[p] = new Float32Array(N); DP[p] = new Float32Array(N); }
    }
    var AP = [], box = null, steps = 0, held = 0, pen = null, slope = 0;
    var pbox = [], dbox = [], ubox = [];
    for (var b0 = 0; b0 < NP; b0++) { pbox.push(null); dbox.push(null); ubox.push(null); }
    var rbox = null, full = true, GD = new Uint8Array(N), showWet = false;
    var hmax = 0;   // the most surface water a cell held at the last step (moving)
    var groundHex = opts.ground || '#ffffff', RG = rgb(groundHex).map(lin);
    var TOOTH = 0, ABSORB = 0.6, HOLD = 1;
    var RL = new Float32Array(N * 3), GND = new Float32Array(N * 3);
    var off = global.document ? global.document.createElement('canvas') : null, ox = null, img = null;
    if (off) { off.width = GW; off.height = GH; ox = off.getContext('2d'); img = ox.createImageData(GW, GH); }
    // THE HELPER THREAD HAS NO CANVAS (X3): the same pixels, kept in an array of its own (pixels()).
    else img = { data: new Uint8ClampedArray(GW * GH * 4), width: GW, height: GH };

    function touch(x0, y0, x1, y1) {
      if (!rbox) rbox = { x0: x0, y0: y0, x1: x1, y1: y1 };
      else { rbox.x0 = Math.min(rbox.x0, x0); rbox.y0 = Math.min(rbox.y0, y0); rbox.x1 = Math.max(rbox.x1, x1); rbox.y1 = Math.max(rbox.y1, y1); }
    }
    function grow(x0, y0, x1, y1) {
      if (!box) box = { x0: x0, y0: y0, x1: x1, y1: y1 };
      else { box.x0 = Math.min(box.x0, x0); box.y0 = Math.min(box.y0, y0); box.x1 = Math.max(box.x1, x1); box.y1 = Math.max(box.y1, y1); }
    }

    /* ---- the paper: its grain, its fibres, its buckle and its light ---- */
    function paper(id) {
      var pp = PAPERS[id] || PAPERS[''];
      TOOTH = pp.tooth; ABSORB = pp.absorb; HOLD = pp.hold;
      var seed = pp.seed;
      function rnd() { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }
      function noise(cell) {
        var nw = Math.ceil(GW / cell) + 3, c = new Float32Array(nw * (Math.ceil(GH / cell) + 3));
        for (var i = 0; i < c.length; i++) c[i] = rnd();
        function ease(t) { return t * t * (3 - 2 * t); }
        return function (x, y) {
          var fx = x / cell, fy = y / cell, x0 = Math.floor(fx), y0 = Math.floor(fy), tx = ease(fx - x0), ty = ease(fy - y0);
          function at(a, b) { return c[b * nw + a]; }
          return (at(x0, y0) * (1 - tx) + at(x0 + 1, y0) * tx) * (1 - ty) + (at(x0, y0 + 1) * (1 - tx) + at(x0 + 1, y0 + 1) * tx) * ty;
        };
      }
      var x, y, i, a = noise(pp.bumps[0]), bn = noise(pp.bumps[1]);
      for (y = 0; y < GH; y++) for (x = 0; x < GW; x++) G[y * GW + x] = a(x + 0.37, y + 0.81) * 0.65 + bn(x + 2.9, y + 1.7) * 0.35;
      var lo = 1, hi = 0;
      for (i = 0; i < N; i++) { lo = Math.min(lo, G[i]); hi = Math.max(hi, G[i]); }
      for (i = 0; i < N; i++) G[i] = hi > lo ? (G[i] - lo) / (hi - lo) : 0.5;
      FIB.fill(0);
      var fn = new Float32Array(N);
      if (pp.fibre > 0) {
        for (var k = 0; k < N / 3; k++) {
          var fx = rnd() * GW, fy = rnd() * GH, an = rnd() * Math.PI,
              len = pp.fibreLen[0] + rnd() * (pp.fibreLen[1] - pp.fibreLen[0]), dx = dcos(an), dy = dsin(an);
          for (var t = 0; t < len; t++, fx += dx, fy += dy) {
            var gi = (((Math.floor(fy) % GH) + GH) % GH) * GW + (((Math.floor(fx) % GW) + GW) % GW);
            fn[gi] += 1;
          }
        }
        var m = 0;
        for (i = 0; i < N; i++) m = Math.max(m, fn[i]);
        for (i = 0; i < N; i++) { fn[i] = Math.min(1, fn[i] / (m * 0.6)); FIB[i] = pp.fibre * (0.35 + 1.3 * fn[i]); }
      }
      for (y = 0; y < GH; y++) for (x = 0; x < GW; x++) {
        i = y * GW + x;
        var top = G[i] > 0.6;
        for (var d = -12; d <= 12 && top; d++) { var xx = x + d; if (d && xx >= 0 && xx < GW && G[y * GW + xx] > G[i]) top = false; }
        SITE[i] = top ? 1 : 0;
      }
      var cb = noise(34);
      for (y = 0; y < GH; y++) for (x = 0; x < GW; x++) ZC[y * GW + x] = pp.cockle ? (cb(x + 1.3, y + 2.1) - 0.5) * 0.8 * pp.cockle : 0;
      var m1 = noise(13), m2 = noise(29);
      for (y = 0; y < GH; y++) for (x = 0; x < GW; x++) {
        i = y * GW + x;
        var o = i * 3, ul = G[Math.max(0, y - 1) * GW + Math.max(0, x - 1)], dr = G[Math.min(GH - 1, y + 1) * GW + Math.min(GW - 1, x + 1)];
        var sh = 1 + pp.shade * (dr - ul) * 1.6;
        if (pp.fibreShow) sh *= 1 - pp.fibreShow * (fn[i] - 0.3);
        var mo = pp.mottle ? (0.5 + 1.4 * (0.6 * (m1(x + 4.2, y + 2.4) - 0.5) + 0.4 * (m2(x + 11.8, y + 5.6) - 0.5)) - 0.5) * 2 * pp.mottle : 0;
        SH[o] = sh * (1 - 0.6 * mo); SH[o + 1] = sh * (1 - mo); SH[o + 2] = sh * (1 - 1.7 * mo);
      }
      full = true;
    }

    /* ---- the brush on the paper ---- */
    function dab(x, y, r, pl, wo, amount, ux, uy, ph) {
      ux = ux == null ? 1 : ux; uy = uy || 0; ph = ph || 0;
      var cx = x / CELL, cy = y / CELL, cr = Math.max(1.2, r / CELL);
      var x0 = Math.max(0, Math.floor(cx - cr - 0.5)), x1 = Math.min(GW - 1, Math.ceil(cx + cr + 0.5));
      var y0 = Math.max(0, Math.floor(cy - cr - 0.5)), y1 = Math.min(GH - 1, Math.ceil(cy + cr + 0.5));
      if (x0 > x1 || y0 > y1) return;
      for (var j = 0; j < pl.length; j++) {
        var pj = pl[j][0];
        use(pj);
        if (AP.indexOf(pj) < 0) AP.push(pj);
        pbox[pj] = bunion(pbox[pj], x0, y0, x1, y1);
      }
      for (var gy = y0; gy <= y1; gy++) for (var gx = x0; gx <= x1; gx++) {
        // how much of the cell the brush covers: all of it half a cell inside
        // its edge, none half a cell out
        var far = Math.sqrt((gx + 0.5 - cx) * (gx + 0.5 - cx) + (gy + 0.5 - cy) * (gy + 0.5 - cy)), d = far / cr, part = Math.min(1, cr + 0.5 - far);
        if (part <= 0) continue;
        var i = gy * GW + gx, reach = 1;
        // A dry brush touches the paper's raised texture, in streaks where
        // its bristles drag, and skips the rest (unless it is wet there).
        if (wo.skip && H[i] <= 1e-4 && S[i] <= 0.5) {
          var u = ((gx + 0.5 - cx) * -uy + (gy + 0.5 - cy) * ux) / cr;
          var g = 0.6 * G[i] + 0.4 * (0.5 + 0.3 * dsin(u * 6 + ph) + 0.2 * dsin(u * 13 + ph * 1.7));
          reach = Math.min(1, (wo.skip + 0.1 - g) / 0.2);
          if (reach <= 0) continue;
        }
        if (part > A[i]) { A[i] = part; PT[i] = part < 1 ? 1 : 0; }
        var f = d < 0.6 ? 1 : Math.max(0.05, 1 - (d - 0.6) / 0.4), dw = Math.min(wo.load * f * amount * reach * part, Math.max(0, 6 * A[i] - H[i]));
        R[i] = H[i] > 0.05 ? Math.min(R[i], wo.dry) : wo.dry; B[i] = wo.flow; E[i] = wo.edge;
        H[i] += dw; S[i] = Math.max(S[i], wo.damp * part); WET[i] = 1;
        for (var k = 0; k < pl.length; k++) P[pl[k][0]][i] += wo.conc * dw * pl[k][1];
      }
      grow(x0, y0, x1, y1); touch(x0, y0, x1, y1);
    }
    /* A line's i-th point: dabs along its way from the one before, the same
     * here as in a replay; and the brush resting there, still feeding the
     * paper, on the steps' own clock. Its width is the point's own (the
     * brush's size and the hand's press, as every brush keeps it). */
    function line(pts, i, brush, at, first) {
      first = first || 0;
      var on = i > first, pl = paintsOf(brush.p), wo = waterOf(brush), a = on ? pts[i - 1] : pts[i], b = pts[i],
          r = (b.size > 0 ? b.size : 40) / 2;
      var len = Math.sqrt((b.x - a.x) * (b.x - a.x) + (b.y - a.y) * (b.y - a.y)), n = Math.max(1, Math.ceil(len / Math.max(1.5, r * 0.12)));
      var ux = len ? (b.x - a.x) / len : 1, uy = len ? (b.y - a.y) / len : 0, ph = (pts[first].x * 0.37 + pts[first].y * 0.11) % 6.283;
      for (var k = on ? 1 : 0; k <= n; k++) {
        dab(a.x + (b.x - a.x) * k / n, a.y + (b.y - a.y) * k / n, r, pl, wo, on ? Math.min(1, len / n / (r * 0.3)) : 1, ux, uy, ph);
      }
      pen = { x: b.x, y: b.y, r: r, pl: pl, wo: wo, at: stepOf(at) };
    }
    function lift() { pen = null; }

    function step(n) {
      if (pen && n - pen.at > REST) dab(pen.x, pen.y, pen.r * 0.75, pen.pl, pen.wo, 0.5);
      if (!box) return;
      var X0 = Math.max(0, box.x0 - 2), Y0 = Math.max(0, box.y0 - 2), X1 = Math.min(GW - 1, box.x1 + 2), Y1 = Math.min(GH - 1, box.y1 + 2);
      touch(X0, Y0, X1, Y1);
      var NA = AP.length, c = 0.35 * HOLD, dripT = 0.5 + 0.006 / Math.max(slope, 1e-4), x, y, i, a, p, f;
      for (var pass = 0; pass < 4; pass++) {
        // 1. the wet area
        for (y = Y0; y <= Y1; y++) for (x = X0; x <= X1; x++) { i = y * GW + x; WET[i] = H[i] > 1e-4 || S[i] > (PT[i] ? 0.5 * A[i] : 0.5) ? 1 : 0; }
        // 2. the flow, from higher water to lower (the buckle and the tilt
        //    count as height, and a partly wet cell's stands on its share),
        //    only inside the wet area, but for a heavy bead breaking over
        //    its edge down a tilted paper: a drip.
        //    3. No cell gives more than it holds.
        for (y = Y0; y <= Y1; y++) for (x = X0; x <= X1; x++) {
          i = y * GW + x;
          var fx = 0, fy = 0;
          if (WET[i]) {
            var j1 = i + 1, jj = i + GW, high = PT[i] ? H[i] / A[i] : H[i];
            if (x < X1 && WET[j1]) {
              fx = c * (B[i] + B[j1]) * (high - (PT[j1] ? H[j1] / A[j1] : H[j1]) + ZC[i] - ZC[j1]);
              if (PT[i] || PT[j1]) fx *= Math.min(A[i] || 1, A[j1] || 1);
            }
            if (y < Y1) {
              if (WET[jj]) {
                fy = c * (B[i] + B[jj]) * (high - (PT[jj] ? H[jj] / A[jj] : H[jj]) + ZC[i] - ZC[jj] + slope);
                if (PT[i] || PT[jj]) fy *= Math.min(A[i] || 1, A[jj] || 1);
              } else if (slope > 0 && (RUN[i] || SITE[i]) && high > (RUN[i] ? 0.35 : dripT)) {
                fy = c * 2 * B[i] * (high - (RUN[i] ? 0.35 : dripT)); R[jj] = R[i]; B[jj] = B[i]; E[jj] = E[i]; RUN[jj] = 1;
                A[i] = A[jj] = 1; PT[i] = PT[jj] = 0;
              }
            }
          }
          FX[i] = fx; FY[i] = fy;
          var out = (fx > 0 ? fx : 0) + (fy > 0 ? fy : 0) + (x > X0 && FX[i - 1] < 0 ? -FX[i - 1] : 0) + (y > Y0 && FY[i - GW] < 0 ? -FY[i - GW] : 0);
          SC[i] = out > H[i] ? H[i] / out : 1;
        }
        // 4. the water moves
        for (y = Y0; y <= Y1; y++) for (x = X0; x <= X1; x++) {
          i = y * GW + x;
          f = FX[i];
          if (f !== 0) { f *= SC[f > 0 ? i : i + 1]; FX[i] = f; DH[i] -= f; DH[i + 1] += f; }
          f = FY[i];
          if (f !== 0) { f *= SC[f > 0 ? i : i + GW]; FY[i] = f; DH[i] -= f; DH[i + GW] += f; }
        }
        //    and carries its paints, the heavy ones lagging; in still water
        //    the paints spread into each other
        for (a = 0; a < NA; a++) {
          p = AP[a];
          var pb = pbox[p];
          if (!pb) continue;
          var px0 = Math.max(X0, pb.x0 - 1), py0 = Math.max(Y0, pb.y0 - 1), px1 = Math.min(X1, pb.x1 + 1), py1 = Math.min(Y1, pb.y1 + 1);
          if (px0 > px1 || py0 > py1) continue;
          var Pp = P[p], Dq = DP[p], carry = CARRY[p], mix = MIXR[p];
          for (y = py0; y <= py1; y++) for (x = px0; x <= px1; x++) {
            i = y * GW + x;
            f = FX[i];
            if (f !== 0) { var src = f > 0 ? i : i + 1, hs = H[src]; if (hs > 0) { var qq = Pp[src] * (f / hs) * carry; Dq[i] -= qq; Dq[i + 1] += qq; } }
            f = FY[i];
            if (f !== 0) { var src2 = f > 0 ? i : i + GW, hs2 = H[src2]; if (hs2 > 0) { var q2 = Pp[src2] * (f / hs2) * carry; Dq[i] -= q2; Dq[i + GW] += q2; } }
            var hi = H[i];
            if (hi < 0.02) continue;
            if (x < X1) { var j1 = i + 1, hj = H[j1]; if (hj >= 0.02) { var q3 = (Pp[j1] / hj - Pp[i] / hi) * Math.min(0.12, 0.4 * (B[i] + B[j1])) * Math.min(hi, hj) * mix; Dq[i] += q3; Dq[j1] -= q3; } }
            if (y < Y1) { var j2 = i + GW, hk = H[j2]; if (hk >= 0.02) { var q4 = (Pp[j2] / hk - Pp[i] / hi) * Math.min(0.12, 0.4 * (B[i] + B[j2])) * Math.min(hi, hk) * mix; Dq[i] += q4; Dq[j2] -= q4; } }
          }
          for (y = py0; y <= py1; y++) for (x = px0; x <= px1; x++) { i = y * GW + x; var v = Pp[i] + Dq[i]; Pp[i] = v > 0 ? v : 0; Dq[i] = 0; }
          pbox[p] = { x0: px0, y0: py0, x1: px1, y1: py1 };
        }
        for (y = Y0; y <= Y1; y++) for (x = X0; x <= X1; x++) { i = y * GW + x; var hv = H[i] + DH[i]; H[i] = hv > 0 ? hv : 0; DH[i] = 0; }
      }
      // 5. the paper soaks water up, and the soaked water creeps along its fibres
      for (y = Y0; y <= Y1; y++) for (x = X0; x <= X1; x++) {
        i = y * GW + x;
        var ab = Math.min(H[i], 0.005 * ABSORB * (PT[i] ? Math.max(0, A[i] - S[i]) : 1 - S[i])); H[i] -= ab; S[i] += ab;
      }
      for (y = Y0; y <= Y1; y++) for (x = X0; x <= X1; x++) {
        i = y * GW + x;
        for (var k = 0; k < 2; k++) {
          if (k ? y >= Y1 : x >= X1) continue;
          var jn = k ? i + GW : i + 1, si = PT[i] ? S[i] / A[i] : S[i], sj = PT[jn] ? S[jn] / A[jn] : S[jn], ds = si - sj;
          if (Math.abs(ds) < 0.02) continue;
          var up = ds > 0 ? i : jn, dn = ds > 0 ? jn : i;
          if ((ds > 0 ? si : sj) < 0.25) continue;
          var qf = 0.2 * B[up] * Math.abs(ds) * FIB[dn];
          if (qf <= 0) continue;
          if (PT[i] || PT[jn]) qf *= Math.min(A[i] || 1, A[jn] || 1);
          S[up] -= qf; S[dn] += qf;
          if (!WET[dn] && S[dn] > (PT[dn] ? 0.5 * A[dn] : 0.5)) {
            R[dn] = R[up]; B[dn] = B[up]; E[dn] = E[up];
            if (!A[dn]) { A[up] = A[dn] = 1; PT[up] = 0; }   // the water is out past the brush's edge
          }
        }
      }
      // 6. drying: fastest at the wet area's edge, so the water inside runs
      //    out to it and brings its paint (the rim)
      var alive = false, nx0 = GW, ny0 = GH, nx1 = -1, ny1 = -1;
      hmax = 0;
      for (y = Y0; y <= Y1; y++) for (x = X0; x <= X1; x++) {
        i = y * GW + x;
        if (H[i] > hmax) hmax = H[i];
        if (H[i] <= 0 && S[i] <= 0.02 && FX[i] === 0 && FY[i] === 0) { S[i] = 0; RUN[i] = 0; A[i] = 0; PT[i] = 0; continue; }
        // how much of an edge it is: all, beside a dry cell; beside a partly
        // wet one, what that one leaves dry, so the rim is as wide all along
        var edge = 0, rr = R[i] || 0.004;
        if (WET[i]) {
          if ((x > 0 && !WET[i - 1]) || (x < GW - 1 && !WET[i + 1]) || (y > 0 && !WET[i - GW]) || (y < GH - 1 && !WET[i + GW])) edge = 1;
          else {
            if (x > 0 && PT[i - 1]) edge = 1 - A[i - 1];
            if (x < GW - 1 && PT[i + 1]) edge = Math.max(edge, 1 - A[i + 1]);
            if (y > 0 && PT[i - GW]) edge = Math.max(edge, 1 - A[i - GW]);
            if (y < GH - 1 && PT[i + GW]) edge = Math.max(edge, 1 - A[i + GW]);
          }
        }
        if (PT[i]) rr *= A[i];
        if (H[i] > 0) H[i] = Math.max(0, H[i] - rr * (edge ? 1 + 1.5 * E[i] * edge : 1));
        S[i] = Math.max(0, S[i] - rr * 0.3);
        if (H[i] > 0 || S[i] > 0.02) { alive = true; if (x < nx0) nx0 = x; if (x > nx1) nx1 = x; if (y < ny0) ny0 = y; if (y > ny1) ny1 = y; }
      }
      // 7. each paint settles at its own pace, more into the dips the more
      //    it granulates; plenty of water lifts it again unless it stains
      for (a = 0; a < NA; a++) {
        p = AP[a];
        var bp = pbox[p], bd = dbox[p], bu = ubox[p];
        if (!bp && !bd && !bu) continue;
        var u0 = GW, v0 = GH, u1 = -1, v1 = -1;
        [bp, bd, bu].forEach(function (bb) { if (bb) { u0 = Math.min(u0, bb.x0); v0 = Math.min(v0, bb.y0); u1 = Math.max(u1, bb.x1); v1 = Math.max(v1, bb.y1); } });
        var sx0 = Math.max(X0, u0), sy0 = Math.max(Y0, v0), sx1 = Math.min(X1, u1), sy1 = Math.min(Y1, v1);
        var Pq = P[p], Dp = D[p], Up = U[p], settle = SETTLE[p], gr = GR[p], lf = LIFT[p];
        var qx0 = GW, qy0 = GH, qx1 = -1, qy1 = -1;
        for (y = sy0; y <= sy1; y++) for (x = sx0; x <= sx1; x++) {
          i = y * GW + x;
          var hh = PT[i] ? H[i] / A[i] : H[i], sp = Pq[i];
          if (hh > 0) {
            var dp = Dp[i], upv = Up[i];
            if (sp === 0 && ((dp === 0 && upv === 0) || hh <= 0.6)) continue;
            var qs = sp * settle * Math.max(0, 1 + TOOTH * (G[i] - 0.5) * gr), qu = 0;
            if (hh > 0.6) { qs -= dp * lf; if (upv > 0) { qu = upv * lf; Up[i] = upv - qu; GD[i] = 1; } }
            sp = sp - qs + qu;
            var nd = dp + qs;
            if (sp < 1e-6) { nd += sp; sp = 0; }
            Pq[i] = sp; Dp[i] = nd;
            if (sp > 0) { if (x < qx0) qx0 = x; if (x > qx1) qx1 = x; if (y < qy0) qy0 = y; if (y > qy1) qy1 = y; }
          } else if (sp > 0) { Dp[i] += sp; Pq[i] = 0; }
        }
        if (bp) dbox[p] = bunion(dbox[p], bp.x0, bp.y0, bp.x1, bp.y1);
        pbox[p] = qx1 >= 0 ? { x0: qx0, y0: qy0, x1: qx1, y1: qy1 } : null;
      }
      box = alive ? { x0: nx0, y0: ny0, x1: nx1, y1: ny1 } : null;
    }

    /* A time on the water's clock, as the step it falls in. */
    function stepOf(ms) { return Math.floor(ms * HZ / 1000) + held; }
    /* The water worked out to ms on its clock; with `until` (a
     * performance.now() deadline), it stops there. It answers whether it
     * got all the way. */
    function to(ms, until) {
      var n = 0, goal = stepOf(ms);
      // Nothing wet and no brush down: no step moves anything, so the clock
      // skips ahead (a draft opened hours later costs nothing). The last step
      // is still taken as a step, so where it stops is where the steps would.
      if (!box && !pen && goal - 1 > steps) steps = goal - 1;
      while (steps < goal && n < 240) {
        steps++; step(steps); n++;
        if (until && global.performance && global.performance.now() > until) break;
      }
      return steps >= goal;
    }
    /* A TAKE'S END (its Done, or where the next take begins): the water dries
     * out, step by step, so the rims form as they would on a real sheet, and
     * the drawing's clock waits for it (held grows by every step it takes):
     * the next take paints on the paper as it dried. Answers whether it is
     * dry; with `until` it stops at that deadline and is asked again. */
    function settle(until, max) {   // max: at most that many steps (a file's hold, dryOver)
      pen = null;
      var n = 0, cap = max > 0 ? Math.min(600, max) : 600;
      while (box && n < cap) {
        steps++; held++; step(steps); n++;
        if (until && global.performance && global.performance.now() > until) break;
      }
      return !box;
    }
    /* The earliest time a point may be laid at now, in whole ms: the first
     * whose step is the water's own, so the point lands on the step the
     * water is at, here as in every replay. */
    function earliest() {
      var ms = Math.max(0, Math.ceil((steps - held) * 1000 / HZ));
      while (ms > 0 && stepOf(ms - 1) >= steps) ms--;
      while (stepOf(ms) < steps) ms++;
      return ms;
    }

    /* WET PAPER: clean water over the whole sheet, a wash the colours
     * dropped in after run into. */
    function wetAll() {
      for (var i = 0; i < N; i++) { H[i] = Math.max(H[i], 0.9); S[i] = Math.max(S[i], 0.6); R[i] = 0.9 / (30 * 7); B[i] = 0.18; E[i] = 0.3; WET[i] = 1; A[i] = 1; PT[i] = 0; }
      grow(0, 0, GW - 1, GH - 1); full = true; hmax = Math.max(hmax, 0.9);
    }
    /* DRY PAPER: every paint settles where it is and the water is gone;
     * what is there becomes the layer underneath, and paint laid after lies
     * on top (it glazes, covers, and lifts what does not stain). */
    function dryAll() {
      for (var a = 0; a < AP.length; a++) {
        var p = AP[a], Pp = P[p], Dp = D[p], Up = U[p];
        for (var i = 0; i < N; i++) { var v = Pp[i] + Dp[i]; if (v > 0) { Up[i] += v; Pp[i] = 0; Dp[i] = 0; } }
        [pbox[p], dbox[p]].forEach(function (bb) { if (bb) ubox[p] = bunion(ubox[p], bb.x0, bb.y0, bb.x1, bb.y1); });
        pbox[p] = dbox[p] = null;
      }
      H.fill(0); S.fill(0); FX.fill(0); FY.fill(0); WET.fill(0); RUN.fill(0); A.fill(0); PT.fill(0); box = null; pen = null; full = true; hmax = 0;
    }
    function tilt(deg) { slope = Math.max(0, Math.min(60, +deg || 0)) / 60 * 0.06; }

    /* ---- the layer on the screen ---- */
    function draw(ctx) {
      if (!ctx || !ox) return;
      var b = render();
      if (b) ox.putImageData(img, 0, 0, b[0], b[1], b[2] - b[0] + 1, b[3] - b[1] + 1);
      lay(ctx);
    }
    /* The layer's pixels as they stand, a pixel a cell (the helper thread's
     * picture: helper(), below). */
    function pixels() { render(); return img.data; }
    /* ...and what of them has changed since they were last asked for: the box
     * of cells and its pixels, or null when nothing has (a page's steps on the
     * way: ahead(), below). `all`: the whole sheet, changed or not. */
    function patch(all) {
      if (all) full = true;
      var b = render();
      if (!b) return null;
      if (ox) ox.putImageData(img, 0, 0, b[0], b[1], b[2] - b[0] + 1, b[3] - b[1] + 1);   // draw()'s picture has them too: they are told once
      var pw = b[2] - b[0] + 1, ph = b[3] - b[1] + 1, px = new Uint8ClampedArray(pw * ph * 4);
      for (var y = 0; y < ph; y++) {
        var from = ((b[1] + y) * GW + b[0]) * 4;
        px.set(img.data.subarray(from, from + pw * 4), y * pw * 4);
      }
      return { x: b[0], y: b[1], w: pw, h: ph, px: px.buffer };
    }
    /* The layer's pixels brought up to date where the water moved (img), and
     * the box of cells it redid, or null when nothing moved. */
    function render() {
      var all = full;
      if (!all && !rbox) return null;
      var X0 = all ? 0 : rbox.x0, Y0 = all ? 0 : rbox.y0, X1 = all ? GW - 1 : rbox.x1, Y1 = all ? GH - 1 : rbox.y1;
      full = false; rbox = null;
      var NA = AP.length, x, y, i, o, a, p;
      for (y = Y0; y <= Y1; y++) for (x = X0; x <= X1; x++) {
        i = y * GW + x; o = i * 3;
        var tex = TOOTH * (G[i] - 0.5), k0 = 0, k1 = 0, k2 = 0, s0 = 0, s1 = 0, s2 = 0, any = false;
        if (all || GD[i]) {
          GD[i] = 0;
          for (a = 0; a < NA; a++) {
            p = AP[a];
            var upv = U[p][i];
            if (upv <= 0) continue;
            var amt = upv * 0.9 * Math.max(0, 1 + tex * SHOWG[p]), qq = p * 3;
            k0 += amt * PK[qq]; k1 += amt * PK[qq + 1]; k2 += amt * PK[qq + 2]; s0 += amt * PS[qq]; s1 += amt * PS[qq + 1]; s2 += amt * PS[qq + 2]; any = true;
          }
          GND[o] = any ? km(k0, s0, RG[0]) : RG[0]; GND[o + 1] = any ? km(k1, s1, RG[1]) : RG[1]; GND[o + 2] = any ? km(k2, s2, RG[2]) : RG[2];
          k0 = k1 = k2 = s0 = s1 = s2 = 0; any = false;
        }
        for (a = 0; a < NA; a++) {
          p = AP[a];
          var dp = D[p][i], sp = P[p][i];
          if (dp <= 0 && sp <= 0) continue;
          var am = dp * 0.9 * Math.max(0, 1 + tex * SHOWG[p]) + sp, q3 = p * 3;
          k0 += am * PK[q3]; k1 += am * PK[q3 + 1]; k2 += am * PK[q3 + 2]; s0 += am * PS[q3]; s1 += am * PS[q3 + 1]; s2 += am * PS[q3 + 2]; any = true;
        }
        var r0 = GND[o], r1 = GND[o + 1], r2 = GND[o + 2];
        if (any) { r0 = km(k0, s0, r0); r1 = km(k1, s1, r1); r2 = km(k2, s2, r2); }
        var wt = Math.min(1, H[i] * 1.5);
        r0 *= 1 - 0.05 * wt; r1 *= 1 - 0.065 * wt; r2 *= 1 - 0.1 * wt;
        if (showWet) {
          var al = Math.min(0.75, 0.6 * Math.min(1, H[i] / 0.4) + 0.25 * Math.min(1, S[i] / 0.6));
          r0 += (WETC[0] - r0) * al; r1 += (WETC[1] - r1) * al; r2 += (WETC[2] - r2) * al;
        }
        RL[o] = r0; RL[o + 1] = r1; RL[o + 2] = r2;
      }
      // softened by a cell for the eye (the grid is coarser than the screen),
      // then the paper's own light; see-through where it is the bare ground
      var d = img.data, bx0 = Math.max(0, X0 - 1), by0 = Math.max(0, Y0 - 1), bx1 = Math.min(GW - 1, X1 + 1), by1 = Math.min(GH - 1, Y1 + 1);
      for (y = by0; y <= by1; y++) for (x = bx0; x <= bx1; x++) {
        var a0 = 0, a1 = 0, a2 = 0, sum = 0;
        for (var dy = -1; dy <= 1; dy++) {
          var yy = y + dy;
          if (yy < 0 || yy >= GH) continue;
          for (var dx = -1; dx <= 1; dx++) {
            var xx = x + dx;
            if (xx < 0 || xx >= GW) continue;
            var kk = (yy * GW + xx) * 3, ff = (dx ? 1 : 2) * (dy ? 1 : 2);
            a0 += RL[kk] * ff; a1 += RL[kk + 1] * ff; a2 += RL[kk + 2] * ff; sum += ff;
          }
        }
        i = y * GW + x;
        var j = i * 4, oo = i * 3;
        a0 /= sum; a1 /= sum; a2 /= sum;
        // How far this cell is from the bare ground, in the brightest of its
        // three: the layer's own opacity, so bare paper shows the drawing's
        // own paper (lib/grain.js) through it.
        var cover = Math.min(1, 12 * Math.max(Math.abs(a0 - RG[0]), Math.abs(a1 - RG[1]), Math.abs(a2 - RG[2])));
        d[j] = to8(a0 * SH[oo]); d[j + 1] = to8(a1 * SH[oo + 1]); d[j + 2] = to8(a2 * SH[oo + 2]);
        d[j + 3] = Math.round(255 * cover);
      }
      return [bx0, by0, bx1, by1];
    }
    /* A pixel a cell, stretched over the drawing: smoothly, and never 'high',
     * whose stretching overshoots at an edge (light dashes along the outside of
     * every line, Dec 22). */
    function lay(ctx) {
      ctx.save();
      ctx.imageSmoothingEnabled = true;
      if ('imageSmoothingQuality' in ctx) ctx.imageSmoothingQuality = 'medium';
      ctx.drawImage(off, 0, 0, w, h);
      ctx.restore();
    }

    function snapshot() {
      return { H: H.slice(), S: S.slice(), R: R.slice(), B: B.slice(), E: E.slice(), RUN: RUN.slice(), A: A.slice(), PT: PT.slice(),
               box: copyBox(box), slope: slope, steps: steps, held: held, hmax: hmax,
               paints: AP.map(function (p) { return { p: p, P: P[p].slice(), D: D[p].slice(), U: U[p].slice() }; }) };
    }
    function scanBoxes() {
      for (var p = 0; p < NP; p++) { pbox[p] = dbox[p] = ubox[p] = null; }
      AP.forEach(function (p) {
        var Pp = P[p], Dp = D[p], Up = U[p];
        for (var y = 0; y < GH; y++) for (var x = 0; x < GW; x++) {
          var i = y * GW + x;
          if (Pp[i] > 0) pbox[p] = bunion(pbox[p], x, y, x, y);
          if (Dp[i] > 0) dbox[p] = bunion(dbox[p], x, y, x, y);
          if (Up[i] > 0) ubox[p] = bunion(ubox[p], x, y, x, y);
        }
      });
    }
    function restore(s) {
      H.set(s.H); S.set(s.S); R.set(s.R); B.set(s.B); E.set(s.E); RUN.set(s.RUN); A.set(s.A); PT.set(s.PT); FX.fill(0); FY.fill(0);
      AP.forEach(function (p) { P[p].fill(0); D[p].fill(0); U[p].fill(0); });
      AP = s.paints.map(function (x) { return x.p; });
      s.paints.forEach(function (x) { use(x.p); P[x.p].set(x.P); D[x.p].set(x.D); U[x.p].set(x.U); });
      scanBoxes();
      box = copyBox(s.box); slope = s.slope; steps = s.steps; held = s.held || 0; pen = null; full = true; hmax = s.hmax || 0;
    }
    function reset() {
      H.fill(0); S.fill(0); FX.fill(0); FY.fill(0); WET.fill(0); R.fill(0); B.fill(0); E.fill(0); RUN.fill(0); A.fill(0); PT.fill(0);
      AP.forEach(function (p) { P[p].fill(0); D[p].fill(0); U[p].fill(0); });
      for (var p = 0; p < NP; p++) { pbox[p] = dbox[p] = ubox[p] = null; }
      AP = []; box = null; steps = 0; held = 0; pen = null; slope = 0; full = true; hmax = 0;
    }

    paper(opts.paper || '');
    return {
      line: line, lift: lift, wet: wetAll, dry: dryAll, tilt: tilt, to: to, settle: settle, earliest: earliest, draw: draw, pixels: pixels, patch: patch,
      snapshot: snapshot, restore: restore, reset: reset,
      wetness: function (on) { showWet = !!on; full = true; },
      paper: function (id) { paper(id); },
      // The same ground again changes nothing (each painter sets it every
      // time it catches the water up): a whole new image only for a new one.
      ground: function (hex) { if (hex === groundHex) return; groundHex = hex; RG = rgb(hex).map(lin); full = true; },
      ms: function () { return (steps - held) * 1000 / HZ; },
      steps: function () { return steps; },
      busy: function () { return !!box; },
      /* MOVING, not only damp (the drop's breath, lib/wetsign.js; Let it dry's
       * time-lapse): the brush on the paper, water standing on it, or a paint
       * still held in its water. Damp paper (busy, not moving) changes nothing
       * you can see, though paint laid on it still bleeds. A line at Water 5
       * moves for about 2.3 s and is damp to about 13 (DECISIONS.md, "Let it
       * dry"). */
      level: function () { return hmax; },   // the most water a cell holds (Let it dry's pace)
      moving: function () {
        if (!box) return false;
        if (pen || hmax > 0.02) return true;
        for (var a = 0; a < AP.length; a++) if (pbox[AP[a]]) return true;
        return false;
      },
      size: { w: w, h: h, cols: GW, rows: GH }
    };
  }

  /* A DRAWING'S WATER AS A REPLAY PAINTS IT (every player keeps one beside
   * its ink: the Pad's Play, the link page, the feed's player). Before a
   * player lays point k it asks reach(k): the water worked through every
   * point before k, each at its time on the water's clock (the sum of the
   * forward gaps, as lib/replayline.js clockMap counts the replay), a water
   * line's dabs and its lift after its last point, the paper's moments, and
   * a take's drying: at its Done, where the next take begins, and after the
   * last point (end). With a deadline it answers false when it ran out, and
   * is asked again: the player waits for the water. toward(k, f) moves the
   * water f of the way to point k's time while the replay crosses the gap.
   * A water line is a line whose first point has `pen: 'water'` and its
   * brush in `wc`; a moment is such a one-point line whose `wc` has `do`.
   *
   * LET IT DRY IN EVERY REPLAY (W1, the owner's "All yes", Dec 19): a Let it
   * dry is a 'done' moment the take goes on after (a Done ends its take, and
   * the next take's clock starts again: a seam). Its drying is not done at
   * once: every replay keeps up to a second of the pause after it (the
   * timelines' LET_DRY_MS), and toward() dries the paper over the replay's
   * crossing of that pause, rims and all, by the water's own level: f of the
   * way across, the most water a cell holds has come down f of the way from
   * where it stood to the 0.02 that moves. So where it stands at any point
   * of the pause is the same however the replay got there (played, scrubbed,
   * a file's exact frames), and it shrinks with the speed, as the pause does.
   * Once nothing moves, the damp rest goes a frame's few ms at a time, and
   * whatever is left goes at once before the next point is laid, as a
   * replay finishes any drying before anything new. Steps are steps however
   * they are dealt: the paper ends exactly as it did when it dried at once.
   * Not for a Flip's page ({ page: true }): a page plays as it is.
   *
   *   var tr = SkriblWatercolor.track(strokes, { w, h, paper, ground })
   *
   * The Pad goes on from its own: { wc: its water, from: the points it has
   * already laid } (editor_draw.js, a line added after them: a mirror's
   * copies, a redo).
   *
   * A FLIP'S PAGE ({ page: true }: WATERCOLOR, STEP 2): a page has no takes,
   * so a point earlier than the one before it is no seam and dries nothing:
   * no time passed (a page reopened after a reload, whose clock restarted).
   * A page stays as wet as it was left (the owner's yes, Dec 16). */
  var LINE = 1, MOMENT = 2, LAST = 4, SEAM = 8, DONE = 16, LETDRY = 32;
  function track(strokes, opts) {
    opts = opts || {};
    var n = strokes.length, at = new Float64Array(n), first = new Int32Array(n), flags = new Uint8Array(n);
    var sum = 0, prev = null, line0 = -1, any = false;
    for (var k = 0; k < n; k++) {
      var q = strokes[k] || {}, t = typeof q.t === 'number' && isFinite(q.t) ? q.t : 0;
      if (prev != null && t < prev && !opts.page) flags[k] |= SEAM;
      sum += prev == null ? 0 : Math.max(0, t - prev);
      prev = t; at[k] = sum;
      if (k === 0 || q.start === true) {
        if (line0 >= 0 && k > 0) flags[k - 1] |= LAST;
        line0 = q.pen === 'water' && q.wc && typeof q.wc === 'object' ? k : -1;
        if (line0 >= 0) any = true;
      }
      first[k] = line0;
      if (line0 >= 0) flags[k] |= strokes[line0].wc.do ? (strokes[line0].wc.do === 'done' ? MOMENT | DONE : MOMENT) : LINE;
    }
    if (line0 >= 0 && n) flags[n - 1] |= LAST;
    // A Let it dry: a 'done' moment the take goes on after (W1, above).
    if (!opts.page) for (var j = 0; j + 1 < n; j++) if ((flags[j] & DONE) && !(flags[j + 1] & SEAM)) flags[j] |= LETDRY;
    var wc = opts.wc || (any ? create(opts.w, opts.h, opts) : null), next = Math.max(0, Math.min(n, opts.from | 0)), phase = 0, ended = false;
    // SAVED STATES along the way, so a seek back starts near its target (a
    // scrub, scratch to watch): the water as it stood at a line's first
    // point, its brush lifted, every EVERY steps of its clock; never more
    // than KEEP, thinned to every other one (and spaced twice as far) when
    // full, so they stay spread over the whole drawing.
    var cps = [], every = 300, KEEP = opts.keep != null ? opts.keep : 8, lastCp = -1e9;   // keep: 0 for none (the helper's resting copy)
    // A LET IT DRY UNDER WAY (W1, above): the most water a cell held when it
    // came, and the drying over the pause after it.
    var lap = null;
    function lapTo(f, until) {
      if (!lap) return true;
      if (f < 1) {
        var goal = lap.h0 - (lap.h0 - 0.02) * Math.max(0, f);
        while (wc.busy() && wc.moving() && wc.level() > goal) {
          wc.settle(0, 1);
          if (until && global.performance && global.performance.now() > until) return false;
        }
        if (wc.busy() && wc.moving()) return true;   // as far as this point of the pause: on with the next frame
      }
      if (!wc.settle(until)) return false;            // the damp rest, or all that is left
      lap = null;
      return true;
    }
    function moment(d) {
      if (d.do === 'wet') wc.wet();
      else if (d.do === 'dry') wc.dry();
      else if (d.do === 'tilt') wc.tilt(d.a);
    }
    function reach(k, until) {
      if (!wc) { next = Math.max(next, Math.min(k, n)); return true; }
      if (k > n) k = n;
      while (next < k) {
        if (lap && !lapTo(Infinity, until)) return false;   // a drying under way is done before anything new is laid
        var f = flags[next];
        if (phase === 0 && KEEP > 0 && (next === 0 || (strokes[next] && strokes[next].start === true)) &&
            wc.steps() - lastCp >= every && !(cps.length && cps[cps.length - 1].k >= next)) {
          if (cps.length >= KEEP) { cps = cps.filter(function (c, i) { return i % 2; }); every *= 2; }
          cps.push({ k: next, s: wc.snapshot() }); lastCp = wc.steps();
        }
        if (phase === 0) { if ((f & SEAM) && !wc.settle(until)) return false; phase = 1; }
        if (phase === 1) { if (!wc.to(at[next], until)) return false; phase = 2; }
        if (phase === 2) {
          if (f & LINE) wc.line(strokes, next, strokes[first[next]].wc, at[next], first[next]);
          else if (f & MOMENT) moment(strokes[first[next]].wc);
          if (f & LETDRY) { lap = { h0: wc.level() }; phase = 4; }
          else phase = f & DONE ? 3 : 4;
        }
        if (phase === 3) { if (!wc.settle(until)) return false; }
        if (f & LAST) wc.lift();
        next++; phase = 0;
        // THE DEADLINE BETWEEN POINTS TOO (Dec 20): a point a step or less
        // after the one before is laid in one step, and a step asks its
        // deadline only after it, so a frame behind on its water ran on
        // through a whole line of points (a third of a second, a wet sky at
        // 16x). Past it, it stops here, a point laid: it is asked again.
        if (until && next < k && global.performance && global.performance.now() > until) return false;
      }
      return true;
    }
    function toward(k, f, until) {
      if (!wc || next !== k || phase !== 0 || k >= n || k < 1) return true;
      if (lap) return lapTo(f, until);   // the pause after a Let it dry: its drying, while the clock waits
      return wc.to(at[k - 1] + (at[k] - at[k - 1]) * Math.max(0, Math.min(1, f)), until);
    }
    function end(until) {
      if (!wc) return true;
      if (!reach(n, until)) return false;
      if (!wc.settle(until)) return false;
      ended = true;
      return true;
    }
    function reset() { next = 0; phase = 0; ended = false; lap = null; if (wc) wc.reset(); }
    /* Back to point k (a seek behind where the water stands): the nearest
     * saved state at or before it, else the start. Ahead, reach() goes on. */
    function seek(k) {
      if (!wc || (k >= next && !ended)) return;
      var best = null;
      for (var i = 0; i < cps.length; i++) if (cps[i].k <= k) best = cps[i];
      ended = false; phase = 0; lap = null;
      if (best) { wc.restore(best.s); next = best.k; lastCp = wc.steps(); }
      else { wc.reset(); next = 0; lastCp = -1e9; }
    }
    return {
      has: any, water: wc, reach: reach, toward: toward, end: end, reset: reset, seek: seek,
      flags: flags, first: first,
      saved: function () { return cps.length; },
      at: function () { return next; }, ended: function () { return ended; },
      laid: function () { return true; },   // this thread lays it as it works (a helper's: helper)
      draw: function (ctx) { if (wc) wc.draw(ctx); },
      time: function (k) { return k < n ? at[k] : sum; }
    };
  }
  /* A PAGE'S WATER AS A PICTURE (WATERCOLOR, STEP 2: a Flip's pages, in the
   * editor's onion skin, page underneath and tiles, as it plays and in its
   * files, and in every player): its points worked through, as left (wet
   * where it was left wet) or dried out, and the engine's own image kept, a
   * pixel a cell (cols x rows), which ctx.drawImage(pic, 0, 0, w, h) lays
   * at the page's size as the engine itself lays it. Null for a page with
   * no watercolor. One engine is used again for every picture of the same
   * size and paper, so a long Flip holds one, not one a page. */
  var scratch = null;
  function picture(strokes, opts) {
    if (!has(strokes)) return null;
    var w = opts.w, h = opts.h;
    if (!scratch || scratch.size.w !== w || scratch.size.h !== h) scratch = create(w, h, opts);
    else { scratch.reset(); scratch.paper(opts.paper || ''); }
    scratch.ground(opts.ground || '#ffffff');
    var tr = track(strokes, { wc: scratch, page: opts.page !== false }), g;
    // Whole: a call goes at most so many steps (to, settle), so it is asked again.
    for (g = 0; g < 1e5 && !tr.reach(strokes.length); g++);
    if (opts.dried) for (g = 0; g < 1e5 && !tr.end(); g++);
    var cv = still(scratch, w, h);
    cv.wet = scratch.moving() ? 'moving' : scratch.busy() ? 'damp' : '';   // as it was left
    return cv;
  }
  // The engine's image as it stands, a pixel a cell.
  function still(wc, w, h) {
    var cv = global.document.createElement('canvas');
    cv.width = wc.size.cols; cv.height = wc.size.rows;
    var x = cv.getContext('2d');
    x.setTransform(cv.width / w, 0, 0, cv.height / h, 0, 0);
    wc.draw(x);
    return cv;
  }
  /* A FLIP'S PAGE IN A PLAYER (the link page, the feed's player, Flip's own
   * playing and files): its water under its ink, at the page's w x h in the
   * context's own units. pageWater: the page as it rests, dried, its picture
   * kept while the page is the same. pageDraws: a page that draws itself,
   * its water worked through the n points shown so far (a frame's few ms at
   * a time, so a long way catches up over frames) and dried at its last. */
  var pics = typeof WeakMap !== 'undefined' ? new WeakMap() : null, revs = pics ? new WeakMap() : null;
  /* A page's points as they are, in a number: where each is, its size and
   * its time, so a line moved in place (Flip's Select: a move, a mirror)
   * is a new page to its water, as a new point is; and a water line's
   * paint, so one recoloured (lib/recolor.js painted) is too. */
  function mix(h, q) {
    h = (h * 31 + ((q.x * 100) | 0) + ((q.y * 100) | 0) * 7 + (q.t | 0) * 3 + ((q.size * 100) | 0)) | 0;
    for (var p = q.wc && q.wc.p, i = 0; p && i < p.length; i++) {
      for (var s = String(p[i][0]), j = 0; j < s.length; j++) h = (h * 31 + s.charCodeAt(j)) | 0;
      h = (h * 31 + ((p[i][1] * 100) | 0)) | 0;
    }
    return h;
  }
  function geo(strokes, n) { var h = 0; for (var k = 0; k < n; k++) h = mix(h, strokes[k] || {}); return h; }
  function pageKey(strokes, o) { return o.w + 'x' + o.h + ':' + (o.paper || '') + ':' + o.ground + ':' + strokes.length + ':' + geo(strokes, strokes.length); }
  function lay2(ctx, cv, o) {
    ctx.save(); ctx.imageSmoothingEnabled = true;
    if ('imageSmoothingQuality' in ctx) ctx.imageSmoothingQuality = 'medium';
    ctx.drawImage(cv, 0, 0, o.w, o.h); ctx.restore();
  }
  // only: lay it if it is made (warm), never make it here; false if not laid.
  // made(): how many it has had to make at once, in a frame (verify_flipwater
  // holds a Flip to none while it plays: they are worked out ahead).
  var made = 0;
  function pageWater(ctx, strokes, o, only) {
    if (!pics || !has(strokes)) return true;
    var k = pageKey(strokes, o), e = pics.get(strokes);
    if (!e || e.k !== k) {
      if (only) return false;
      made++;
      warm([strokes], o, 0, {});
      e = pics.get(strokes);
    }
    if (e.pic) lay2(ctx, e.pic, o);
    return true;
  }
  /* ITS PAINT RIGHT BEHIND ITS BRUSH (Dec 21; X3's second open part). A page's
   * whole drawing is shown in eight seconds at the most (lib/holdtiming.js
   * DRAW_MAX), so its water has that long too, however long it was painted:
   * worked through as it plays, a frame's 8 ms at a time, a wet sheet's paint
   * ran seconds behind the brush, and the page turned with most of it missing.
   * To make the page WAIT would change a Flip's pace, which is the animation,
   * and take it off its song. So nothing waits. Every page's water is worked
   * right through before a Flip plays anyway, for its picture at rest; of a
   * page that draws itself (`selves`) the STEPS it passes are kept on the way
   * (walk), one for each thirtieth of a second the page is on the screen: what
   * changed since the last, in cells, not the screen's pixels (125 KB for the
   * whole sheet, most of them far less), then its drying after the last point.
   * The page lays them up to the point its brush has reached. They cost the
   * work next to nothing (a third of a second in eleven, a sheet soaked end to
   * end). RUN_BYTES is the most kept at once, the oldest let go; a page without
   * them goes on as before, worked through as it plays. */
  var RUN_MS = 33, RUN_MOST = 240, RUN_WHOLE = 40, DRY = 6, RUN_BYTES = 96e6;   // DRY: the pace the Pad's own replay dries at (onP)
  var runs = pics ? new WeakMap() : null, selves = pics ? new WeakMap() : null, kept = [], keptBytes = 0, room = RUN_MOST;
  /* Which of a Flip's pages draw themselves, said before they are worked out
   * (ahead, and an editor's own warm()), and so how many steps each may keep:
   * a third of a sheet a step, as they come, within RUN_BYTES for them all. */
  function known(frames, o) {
    var many = 0;
    if (selves) (frames || []).forEach(function (f) {
      if (f && f.strokes && has(f.strokes)) { selves.set(f.strokes, f.draw === true); if (f.draw === true) many++; }
    });
    room = Math.max(24, Math.min(RUN_MOST, Math.floor(3 * RUN_BYTES / Math.max(1, many) / (Math.ceil(o.w / CELL) * Math.ceil(o.h / CELL) * 4))));
  }
  /* The points due at each of a page's steps, as every player counts them
   * (lib/holdtiming.js dueCount), from its first, which is there on the page's
   * first frame; null for a page that does not draw itself. */
  function dueOf(st) {
    var H = global.SkriblHold, f = { strokes: st, draw: true }, i, d, n = 1, out = [1], most;
    if (!H || !H.dueCount || !selves || !selves.get(st)) return null;
    most = Math.min(room, Math.ceil(H.pageMs(f) / RUN_MS));
    for (i = 1; i <= most; i++) if ((d = H.dueCount(f, i / most)) > n) out.push(n = d);
    return out;
  }
  /* A page's water worked right through and dried on `wc`: a function that
   * goes on until `until` and answers whether it is done, handing `out` each
   * step on the way when there are any `due` (here, and on the helper). */
  function walk(strokes, wc, due, out) {
    var tr = track(strokes, { wc: wc, page: true, keep: 0 }), j = 0, at = 0, dry = 0;
    function late(until) { return until && (global.performance ? global.performance.now() : Date.now()) > until; }
    function step(n) {
      var whole = j % RUN_WHOLE === 0, b = wc.patch(whole);   // the whole sheet now and then, to come back to
      if (b) { b.n = n; b.whole = whole; out(b); }
      j++; at = wc.steps();
    }
    return function (until) {
      while (due && j < due.length) {
        if (!tr.reach(due[j], until)) return false;
        step(due[j]);
        if (late(until)) return false;
      }
      while (due && wc.busy()) {
        wc.settle(until, DRY - (wc.steps() - at));
        if (wc.busy() && wc.steps() - at >= DRY) step(strokes.length + ++dry);
        if (late(until)) return false;
      }
      return tr.end(until);
    };
  }
  function newRun(k, wc) { return { k: k, cols: wc.size.cols, rows: wc.size.rows, steps: [], bytes: 0, at: 0, dry: 0, on: false, cv: null }; }
  function addStep(run) { return function (b) { run.steps.push(b); run.bytes += b.px.byteLength; }; }
  function letGo(run) { var i = kept.indexOf(run); if (i >= 0) { kept.splice(i, 1); keptBytes -= run.bytes; } run.steps = null; }
  function keepRun(st, run) {
    if (!run || !run.steps.length) return;
    if (runs.get(st)) letGo(runs.get(st));   // its own, from before it changed
    runs.set(st, run); kept.push(run); keptBytes += run.bytes;
    while (keptBytes > RUN_BYTES && kept.length > 1) letGo(kept[0]);
  }
  /* The steps up to `to` (a count of points; past the last, its drying) on the
   * run's own small picture: on from where it stands, or from the last whole
   * sheet before it when `to` is behind. */
  function layRun(ctx, run, to, o) {
    var S = run.steps, x;
    if (!run.cv) { run.cv = global.document.createElement('canvas'); run.cv.width = run.cols; run.cv.height = run.rows; run.at = 0; }
    x = run.cv.getContext('2d');
    if (run.at > 0 && S[run.at - 1].n > to) {
      x.clearRect(0, 0, run.cols, run.rows);
      for (run.at = 0; run.at < S.length && S[run.at].n <= to; run.at++);
      while (run.at > 0 && !S[run.at - 1].whole) run.at--;
      if (run.at > 0) run.at--;
    }
    for (; run.at < S.length && S[run.at].n <= to; run.at++) {
      var s = S[run.at];
      x.putImageData(new global.ImageData(new Uint8ClampedArray(s.px), s.w, s.h), s.x, s.y);
    }
    if (run.at) lay2(ctx, run.cv, o);
  }
  // exact (a file): worked through to the point, whatever it takes, the same every time.
  function pageDraws(ctx, strokes, n, o, only, exact) {
    if (!revs || !has(strokes)) return true;
    var k = pageKey(strokes, o), r = revs.get(strokes), g, until = exact ? 0 : (global.performance ? global.performance.now() : Date.now()) + 8;
    var run = exact ? null : runs.get(strokes), len = strokes.length;
    selves.set(strokes, true);
    if (run && run.steps && run.k === k) {
      drew = { n: n, kept: true };
      if (n < len) { run.dry = 0; run.on = run.on || n > 0; layRun(ctx, run, n, o); return true; }
      // Its last: it dries, a step a frame (false until it is dry), and
      // rests; whole at once when it was not drawn here (a poster, a seek).
      if (run.on && run.steps[run.steps.length - 1].n > len + run.dry) { layRun(ctx, run, len + ++run.dry, o); return false; }
      run.on = false;
      pageWater(ctx, strokes, o, only);
      return true;
    }
    if (r && r.k !== k) r = null;
    // Whole and not drawn here: the page as it rests (a poster, a seek to its end).
    if (n >= strokes.length && !(r && r.tr && r.tr.at())) { pageWater(ctx, strokes, o, only); return true; }
    if (!r) { r = { k: k, wc: create(o.w, o.h, o), tr: null }; revs.set(strokes, r); }
    if (!r.tr || n < r.tr.at() || (r.tr.ended() && n < strokes.length)) { r.wc.reset(); r.tr = track(strokes, { wc: r.wc, page: true }); }
    // At its last point it dries out, a frame's few ms at a time: false
    // until it is dry (a player at rest there asks again next frame).
    var done = n >= strokes.length ? r.tr.end(until) : (r.tr.reach(n, until), true);
    if (exact) for (g = 0; g < 1e5 && !(n >= strokes.length ? r.tr.end() : r.tr.reach(n)); g++);
    r.tr.draw(ctx);
    drew = { n: n, at: r.tr.at(), kept: false };
    return exact || done;
  }
  var drew = null;   // the last page drawing itself: how far its brush, and how its paint was laid (verify_waterahead)
  /* A FLIP'S PAINT WORKED OUT AHEAD (the link page, the feed's player,
   * Flip's own Play): each page's dried picture, made a frame's few ms at a
   * time, so no page waits on its first showing (one took 160ms here, Dec
   * 16: a Flip's first loop stuttered). warm(pages, o, until, me): the
   * pages' strokes in the order they are wanted; true once every picture is
   * made, and pageWater lays each at once. `me` is the caller's own (a
   * player, an editor), so two Flips worked out at once each go on where
   * they stopped; its engine goes once all are made. */
  function warm(pages, o, until, me) {
    if (!pics) return true;
    me = me || {};
    var k0 = o.w + 'x' + o.h + ':' + (o.paper || '') + ':' + o.ground;
    if (me.k0 !== k0) { me.k0 = k0; me.st = null; me.key = ''; me.go = null; me.wc = null; }
    for (var i = 0; i < pages.length; i++) {
      var st = pages[i];
      if (!has(st)) continue;
      var k = pageKey(st, o), e = pics.get(st);
      if (e && e.k === k) continue;
      if (me.st !== st || me.key !== k || !me.go) {
        if (!me.wc) me.wc = create(o.w, o.h, o);
        else me.wc.reset();
        me.st = st; me.key = k;
        var due = dueOf(st);
        me.run = due ? newRun(k, me.wc) : null;
        me.go = walk(st, me.wc, due, me.run && addStep(me.run));
      }
      while (!me.go(until)) if (until) return false;   // (a call goes at most so many of the water's steps: with no limit, asked again)
      pics.set(st, { k: k, pic: still(me.wc, o.w, o.h) });
      keepRun(st, me.run);
      me.st = me.go = me.run = null;
    }
    me.wc = null;
    return true;
  }
  /* AND ITS LOOP, ONE FOR THE THREE (the link page, the feed's player,
   * Flip's Play): warm() on each animation frame, a frame's few ms each, the
   * pages `first` names before the rest. Null when nothing is left to make
   * (no paint, or all of it made in its first few ms); else a handle, and
   * done() once all are made, unless stop() ended it first. wo() gives the
   * size, paper and ground as they are then; me, the caller's own (warm). */
  //
  // ON A HELPER THREAD (X3, Flip's half of the owner's "Yes to cal's picks",
  // Dec 21): past its first few ms here, where there is a helper (a Worker,
  // this file loaded by a script of its own), every page still to make is
  // made there, in the same order, and kept in the pictures here as each
  // comes, so this thread does none of it; then the frame loop below finds
  // them made (a page whose points or size changed meanwhile is made here,
  // as before). A thread that fails, or none: the frame loop does it all,
  // as before. stop() lets the thread go.
  //
  // AND OF A PAGE THAT DRAWS ITSELF, ITS STEPS (pageDraws, above), asked for with
  // it. Play waits for each page's picture at rest as it did, and for nothing
  // more: a page that has its picture and not its steps (Draw on chosen after it
  // was worked out) is worked out behind the Flip as it plays (`behind`), and
  // has them from its next time round.
  var behind = null;
  function ahead(frames, first, wo, done, me) {
    var list = [], wk = null, h = { on: true, stop: function () { h.on = false; quit(); } }, t = function (ms) { return (global.performance ? global.performance.now() : Date.now()) + ms; };
    (first || []).concat(frames.map(function (f, i) { return i; })).forEach(function (i) { if (frames[i] && frames[i].strokes) list.push(frames[i].strokes); });
    me = me || {};
    function quit() { if (wk) { try { wk.terminate(); } catch (e) { /* gone already */ } wk = null; } }
    function loop() {
      global.requestAnimationFrame(function step() {
        if (!h.on) return;
        if (!warm(list, wo(), t(8), me)) { global.requestAnimationFrame(step); return; }
        h.on = false; done();
      });
    }
    if (behind) behind.stop();
    behind = null;
    var o0 = wo();
    known(frames, o0);
    var all = warm(list, wo(), t(4), me), todo = [], due = [], sent = [], want = 0;   // sent: each page as it was sent, and whether its picture is waited for
    if (SRC && global.document && typeof global.Worker === 'function') {
      list.forEach(function (st) {
        if (todo.indexOf(st) >= 0 || !has(st)) return;
        var e = pics.get(st), key = pageKey(st, o0), r = runs.get(st), bare = !(e && e.k === key);
        var steps = r && r.steps && r.k === key ? null : dueOf(st);
        if (!bare && !steps) return;
        todo.push(st); due.push(steps); sent.push({ k: key, bare: bare }); if (bare) want++;
      });
      if (todo.length) try { wk = new global.Worker(SRC); } catch (e) { wk = null; }
    }
    if (!wk && all) return null;
    if (wk) {
      var n = 0, way = {}, bg = all;   // bg: nothing waits on it any more
      me.st = me.go = me.run = null;   // the page begun here is the helper's now
      wk.onmessage = function (e) {
        var d = e.data || {}, st = todo[d.i];
        if (!st || !(h.on || bg)) return;
        if (d.t === 'way') { addStep(way[d.i] || (way[d.i] = newRun(sent[d.i].k, { size: d })))(d.b); return; }
        if (d.t !== 'page') return;
        var key = sent[d.i].k, was = pics.get(st);
        if (pageKey(st, o0) === key) {   // as it was sent; one changed since is worked out again where it is asked for
          if (!(was && was.k === key)) {
            var cv = global.document.createElement('canvas');
            cv.width = d.cols; cv.height = d.rows;
            cv.getContext('2d').putImageData(new global.ImageData(new Uint8ClampedArray(d.px), d.cols, d.rows), 0, 0);
            pics.set(st, { k: key, pic: cv });
          }
          keepRun(st, way[d.i]);
        }
        if (++n === todo.length) quit();
        if (sent[d.i].bare && !--want && !bg) { bg = true; if (wk) behind = { stop: quit }; loop(); }   // every page can be shown: Play goes
      };
      wk.onerror = function (e) { if (e && e.preventDefault) e.preventDefault(); quit(); if (h.on && !bg) loop(); };
      wk.postMessage({ t: 'pages', pages: todo, due: due, opts: { w: o0.w, h: o0.h, paper: o0.paper, ground: o0.ground } });
      if (bg) { h.on = false; behind = { stop: quit }; return null; }
      return h;
    }
    loop();
    return h;
  }
  /* Whether a drawing's points hold any watercolor (a player asks before it
   * fetches this file: the same test, written there). */
  function has(strokes) {
    for (var k = 0; k < (strokes || []).length; k++) {
      var q = strokes[k];
      if (q && (k === 0 || q.start === true) && q.pen === 'water') return true;
    }
    return false;
  }

  /* ---- A PLAYER'S WATER (app.js, inlineplayer.js): here, not in the
   * players, so a page that shows no watercolor pays nothing for it, as a
   * drawing on Plain pays nothing for lib/grain.js. ---- */
  /* The water's canvas on the canvas's box (lib/grain.js lay's recipe),
   * over the paper and the photo and under the ink, painted; hidden for a
   * drawing with none. `lg` is the drawing's own size. */
  function layer(cv, water, lg) {
    var el = cv.__water;
    if (!water || !cv.parentNode) { if (el) el.style.display = 'none'; return; }
    if (!el || el.parentNode !== cv.parentNode) {
      el = global.document.createElement('canvas');
      el.setAttribute('aria-hidden', 'true');
      el.className = 'water-layer';
      el.style.cssText = 'position:absolute;z-index:0;pointer-events:none';
      el.style.borderRadius = global.getComputedStyle(cv).borderRadius;
      cv.parentNode.insertBefore(el, cv);
      cv.__water = el;
    }
    var b = parseFloat(global.getComputedStyle(cv).borderTopWidth) || 0, dpr = Math.max(1, Math.min(3, global.devicePixelRatio || 1));
    var cw = Math.max(0, cv.offsetWidth - 2 * b), ch = Math.max(0, cv.offsetHeight - 2 * b);
    el.style.left = (cv.offsetLeft + b) + 'px'; el.style.top = (cv.offsetTop + b) + 'px';
    el.style.width = cw + 'px'; el.style.height = ch + 'px'; el.style.display = '';
    var W = Math.max(1, Math.round(cw * dpr)), H = Math.max(1, Math.round(ch * dpr));
    if (el.width !== W || el.height !== H) { el.width = W; el.height = H; }
    paint(cv, water, lg);
  }
  function paint(cv, water, lg) {
    var el = cv.__water;
    if (!water || !el || el.style.display === 'none') return;
    var x = el.getContext('2d');
    x.setTransform(1, 0, 0, 1, 0, 0);
    x.clearRect(0, 0, el.width, el.height);
    x.setTransform(el.width / lg.width, 0, 0, el.height / lg.height, 0, 0);
    water.draw(x);
  }
  /* A replay's water to where it stands (after its ink, each frame): every
   * point drawn worked through, then across the gap to the next as far as
   * the replay's clock has gone, a frame's few ms at most, so a long way
   * catches up over frames; a seek behind starts from a state the track
   * saved. tl: the replay's timeline (its entries' `i`, the drawing's own
   * index), with its water in tl.water; i: the entries drawn; ms: its clock. */
  // exact (a file: the GIF, the videos): where the replay stands, whatever it
  // takes, not a frame's few ms, so the file is the same every time.
  //
  // IT ANSWERS WHETHER THE WATER GOT THERE (X3, the owner's "Yes to cal's
  // picks", Dec 21: the brush waits for the paint): true when it stands where
  // the replay is, false when it ran out of its few ms short of it; a player
  // holds its clock where the water is (hold(), below). A replay on a helper
  // thread (helper(), below) answers from the pictures the helper has sent.
  function follow(tl, i, ms, exact) {
    var w = tl.water;
    if (!w) return true;
    if (w.helper) return w.want(i, ms);
    var g, got = followTo(tl, i, ms, exact ? 0 : (global.performance ? global.performance.now() : Date.now()) + 8);
    if (exact) for (g = 0; g < 1e5 && !got; g++) got = followTo(tl, i, ms, 0);
    w.got = got; w.gotMs = ms;
    return got;
  }
  function followTo(tl, i, ms, until) {
    var w = tl.water, k = i > 0 ? (tl[i - 1].i | 0) + 1 : 0;
    w.played = true;
    w.seek(k);
    var got = w.reach(k, until);
    if (got && i > 0 && i < tl.length) {
      var a = tl[i - 1].playT, b = tl[i].playT, f = b > a ? (ms - a) / (b - a) : 0;
      got = w.toward(tl[i].i | 0, f, until);
    }
    return got;
  }
  /* THE BRUSH WAITS FOR THE PAINT (X3, B): how far a replay's clock may go at
   * `ms` this frame. A helper thread's water: as far as the pictures it has
   * sent (rate: the replay's speed, which spaces them). This thread's: where
   * the last frame asked, while the water had not got there yet. A player
   * whose clock a drawing's song keeps does not ask (the song leads, and the
   * paint catches up). */
  function hold(tl, ms, rate) {
    var w = tl && tl.water;
    if (!w) return ms;
    if (w.helper) return w.room(ms, rate);
    return w.got === false && w.gotMs != null && w.gotMs < ms ? w.gotMs : ms;
  }
  /* A FILE'S HOLD (the Pad's GIF and videos): after the last point the
   * water dries out over the hold, frac of the way (0..1) by its steps,
   * counted once on a copy, so the file is the same every time and ends on
   * the drawing as it rests, as the replay does. */
  function dryOver(tl, frac) {
    var w = tl && tl.water, g;
    if (!w || !w.water) return;
    var wc = w.water;
    if (!w.dryAt) {
      for (g = 0; g < 1e5 && !w.reach(w.flags.length); g++);
      var s0 = wc.snapshot(), a = wc.steps();
      for (g = 0; g < 1e5 && !wc.settle(); g++);
      w.dryAt = { a: a, n: wc.steps() - a };
      wc.restore(s0);
    }
    var goal = w.dryAt.a + Math.ceil(w.dryAt.n * Math.max(0, Math.min(1, frac)));
    for (g = 0; g < 1e5 && wc.steps() < goal && wc.busy(); g++) wc.settle(0, goal - wc.steps());
  }
  /* After its last point: the water dries out a frame's few ms at a time.
   * True when it is dry. */
  function finish(tl) {
    if (tl && tl.water && tl.water.helper) return tl.water.finish();
    return !tl || !tl.water || tl.water.end((global.performance ? global.performance.now() : Date.now()) + 8);
  }

  /* ---- A REPLAY'S WATER ON A HELPER THREAD (X3: the owner's "Yes to cal's
   * picks", Dec 21, to https://claude.ai/artifact/FWCpbqLkBRTpsM4bEsGmGu;
   * DECISIONS.md, "Watercolor at 16x, measured and mocked"). ----
   *
   * A long wet painting's water is more work than a fast replay is long (a
   * 94-second landscape: about 7 s of work on a 2.3 GHz core, against 4 s at
   * 16x), so it is worked out on a thread of its own (a Web Worker: this
   * file, loaded again), from the moment a player has the drawing, not from
   * Play; the screen's thread only lays the pictures it sends. Where the
   * helper is behind, the replay waits for it (hold): the brush never runs
   * ahead of its paint, and nothing new is said on the screen.
   *
   *   var tr = SkriblWatercolor.helper(strokes, { w, h, paper, ground, rate }, timeline)
   *
   * with the replay's timeline (its entries' `i` and `playT`, as follow reads
   * them), and `rate` a function answering the player's speed; null where no
   * helper is to be had (no Worker, no water, this file not loaded by a
   * script of its own), and the player keeps track()'s. Its thread starts at
   * the first ask, at the speed asked then (a link page's at rest comes the
   * frame after it knows the author's pick: its head start, at that speed).
   * It answers where the players ask a track (follow, finish, hold, draw,
   * ended, at; reach and end for the drawing at rest), and:
   *   tr.sleep()   its thread goes (a feed's post settled, the Pad's Play
   *                stopped); asked again, it starts again where it is asked.
   *
   * THE PICTURES: the water worked out along the replay's own clock, a
   * picture (the layer's pixels, a pixel a cell, as draw lays them) at each
   * frame's place at the replay's speed, never more than CAP ahead of the
   * last one laid; where the water has not moved, a word that it stands as
   * before. Past the last point the paper dries out, a picture every few
   * steps, laid one a frame as a replay's end lays them. A seek (a scrub back,
   * Watch again, a loop, a jump ahead) starts it from its nearest saved state;
   * a slower speed too, so the pictures stay a frame apart.
   *
   * IF THE THREAD FAILS (it could not start, or stopped with an error), the
   * water goes on here as before (track(), a frame's few ms), and the replay
   * still waits for it (hold). */
  var CAP = 45;
  function now() { return global.performance ? global.performance.now() : Date.now(); }
  function helper(strokes, opts, tl) {
    if (!SRC || typeof global.Worker !== 'function' || !global.document || !tl || !has(strokes)) return null;
    var o = { w: opts.w, h: opts.h, paper: opts.paper || '', ground: opts.ground || '#ffffff' };
    var cols = Math.max(8, Math.ceil(o.w / CELL)), rows = Math.max(8, Math.ceil(o.h / CELL));
    var cv = global.document.createElement('canvas');
    cv.width = cols; cv.height = rows;
    var cx = cv.getContext('2d'), plan = [], q;
    for (q = 0; q < tl.length; q++) plan.push([tl[q].i | 0, tl[q].playT]);
    var wk = null, fall = null, ftl = null, gen = 0, pics = [], px = null, fresh = false, k = 0, newest = -1, cur = {},
        endIn = false, endShown = false, last = 0, rate = 1, rest = null, restDone = false, restAsked = -2;
    function step() { return Math.max(1, 1000 / 60 * rate); }
    function post(m, t) { if (wk) try { wk.postMessage(m, t || []); } catch (e) { takeOver(); } }
    function start() {
      if (wk || fall) return;
      if (typeof opts.rate === 'function') rate = opts.rate() || 1;
      try { wk = new global.Worker(SRC); } catch (e) { wk = null; takeOver(); return; }
      wk.onmessage = got;
      wk.onerror = function (e) { if (e && e.preventDefault) e.preventDefault(); takeOver(); };
      post({ t: 'init', strokes: strokes, opts: o, plan: plan, rate: rate, cap: CAP, gen: gen, from: last, playing: me.played });
      if (restAsked > -2 && !restDone) post({ t: 'rest', k: restAsked });
    }
    function got(e) {
      var d = e.data || {};
      if (d.t === 'rest') { rest = d.px; restDone = !d.part; if (!me.played) fresh = true; return; }
      if (d.t === 'fail') { takeOver(); return; }
      if (d.t !== 'pic' || d.gen !== gen) return;
      pics.push(d);
      newest = d.ms;
      if (d.end) endIn = true;
    }
    // The thread failed: the water on this one, as before, from where it is asked.
    function takeOver() {
      if (wk) { try { wk.terminate(); } catch (e) { /* gone already */ } wk = null; }
      if (fall) return;
      fall = track(strokes, o);
      fall.played = me.played;
      ftl = tl.slice(); ftl.water = fall;
    }
    function seekTo(ms) {
      gen++; pics = []; newest = -1; endIn = endShown = false;
      if (ms <= 0) { px = null; cx.clearRect(0, 0, cols, rows); }   // from the start: no paint yet
      post({ t: 'seek', gen: gen, ms: ms });
    }
    // The pictures at or before ms are laid, the newest kept; a drying one
    // (past the last point) only when `dry`, and then one a call.
    function lay(ms, dry) {
      var took = 0;
      while (pics.length && pics[0].ms <= ms) {
        var p = pics[0];
        if (p.dry && !dry) break;
        pics.shift(); took++;
        if (p.px) { px = p.px; fresh = true; }
        k = p.k; cur = p;
        if (p.end) endShown = true;
        if (p.dry) break;
      }
      if (took) post({ t: 'used', gen: gen, n: took });
    }
    function want(i, ms) {
      if (!me.played) { me.played = true; cx.clearRect(0, 0, cols, rows); fresh = !!px; if (fall) fall.played = true; post({ t: 'play' }); }
      if (fall) { var g = followTo(ftl, i, ms, now() + 8); fall.got = g; fall.gotMs = ms; return g; }
      start();
      if (fall) return want(i, ms);
      if (ms < last - 0.5 || (ms > newest && ms - last > 8 * step())) seekTo(ms);
      last = ms;
      lay(ms, false);
      return endIn || newest >= ms;
    }
    function room(ms, r) {
      if (r && r !== rate) {
        var slower = r < rate;
        rate = r;
        post({ t: 'rate', r: r });
        if (slower && !fall) seekTo(last);
      }
      if (fall) return fall.got === false && fall.gotMs != null && fall.gotMs < ms ? fall.gotMs : ms;
      start();
      if (endIn) return ms;
      return Math.min(ms, Math.max(newest, last));
    }
    function finish() {
      if (fall) return fall.end(now() + 8);
      start();
      if (fall) return fall.end(now() + 8);
      lay(Infinity, true);
      return endShown;
    }
    function draw(ctx) {
      if (fall) { fall.draw(ctx); return; }
      var src = me.played ? px : rest;
      if (!src) return;
      if (fresh) { cx.putImageData(new global.ImageData(new Uint8ClampedArray(src), cols, rows), 0, 0); fresh = false; }
      ctx.save();
      ctx.imageSmoothingEnabled = true;
      if ('imageSmoothingQuality' in ctx) ctx.imageSmoothingQuality = 'medium';
      ctx.drawImage(cv, 0, 0, o.w, o.h);
      ctx.restore();
    }
    // At rest (a player's poster, its wrap): the drawing as it stands at point
    // kk, or at its end (-1), dried; worked out by the helper on a second
    // copy of the water, after the replay's pictures.
    function restAt(kk, until) {
      if (fall) return kk >= 0 ? fall.reach(kk, until) : fall.end(until);
      if (restAsked !== kk) { restAsked = kk; restDone = false; start(); post({ t: 'rest', k: kk }); }
      return restDone;
    }
    function sleep() {
      if (wk) { try { wk.terminate(); } catch (e) { /* gone already */ } wk = null; }
      gen++; pics = []; newest = -1; endIn = endShown = false; last = 0;
      if (!restDone) restAsked = -2;
    }
    var me = {
      helper: true, has: true, played: false, water: null, size: { w: o.w, h: o.h, cols: cols, rows: rows },
      want: want, room: room, finish: finish, draw: draw, sleep: sleep,
      ended: function () { return fall ? fall.ended() : me.played ? endShown : restDone; },
      // Whether it has a picture to lay yet (a link page's post picture waits for it).
      laid: function () { return !!fall || !!(me.played ? px : rest); },
      at: function () { return fall ? fall.at() : k; },
      // The water of the picture laid, as its engine says it (the level the
      // drying goes by, busy, moving): a replay's water read on this thread.
      level: function () { return fall ? fall.water.level() : cur.lv || 0; },
      busy: function () { return fall ? fall.water.busy() : !!cur.bz; },
      moving: function () { return fall ? fall.water.moving() : !!cur.mv; },
      reach: function (kk, until) { return me.played ? true : restAt(kk, until); },
      end: function (until) { return me.played ? finish() : restAt(-1, until); },
      toward: function () { return true; }, seek: function () {}, reset: function () {},
      saved: function () { return 0; }
    };
    return me;
  }

  /* THE HELPER'S OWN SIDE: this file, loaded as a worker (no document). It
   * keeps two copies of the water, the replay's (P, with its saved states,
   * for a seek back) and the drawing at rest (R, with none), and works on
   * P while fewer than CAP of its pictures are waiting to be laid, on R
   * when asked and P has enough, and on nothing otherwise, a slice of a few
   * ms at a time so a seek or a speed is heard between slices. */
  function worker() {
    var TL = null, R = null, strokes = null, o = null, cap = CAP, rate = 1, gen = 0, next = 0, ahead = 0,
        pDone = true, dry = false, mark = '', rK = -2, rDone = true, rAt = -1e9, playing = false, busy = false, F = null, fo = null, fi = 0, fwc = null, fgo = null, fdue = null;
    function search(ms) {
      var lo = 0, hi = TL.length;
      while (lo < hi) { var m = (lo + hi) >> 1; if (TL[m].playT <= ms) lo = m + 1; else hi = m; }
      return lo;
    }
    function picture(ms, extra) {
      var wc = TL.water.water, m = wc.steps() + ':' + TL.water.at(),
          msg = { t: 'pic', gen: gen, ms: ms, k: TL.water.at(), lv: wc.level(), bz: wc.busy(), mv: wc.moving() };
      for (var key in extra) msg[key] = extra[key];
      if (m === mark && !msg.end) { global.postMessage(msg); return; }
      mark = m;
      var px = wc.pixels().slice();
      msg.px = px.buffer;
      global.postMessage(msg, [px.buffer]);
    }
    // P: on to the next frame's place, within the slice; false if not there yet.
    function onP(until) {
      var total = TL.length ? TL[TL.length - 1].playT : 0;
      if (!dry) {
        var i = search(next);
        if (!followTo(TL, i, next, until)) return false;
        if (i < TL.length) { picture(next); ahead++; next += Math.max(1, 1000 / 60 * rate); return true; }
        dry = true;
      }
      // Past the last point the paper dries out, a picture every few steps.
      var wc = TL.water.water, done = !wc.busy() || wc.settle(until, 6);
      picture(total, done ? { dry: true, end: true } : { dry: true });
      ahead++;
      if (done) pDone = true;
      return true;
    }
    // A Flip's pages (ahead, above): each worked through in its turn, its steps
    // sent on the way when it draws itself, then its pixels, dried.
    function onF(until) {
      if (!fgo) {
        fwc = create(fo.w, fo.h, fo);
        fgo = walk(F[fi], fwc, fdue && fdue[fi], function (b) { global.postMessage({ t: 'way', i: fi, b: b, cols: fwc.size.cols, rows: fwc.size.rows }, [b.px]); });
      }
      if (!fgo(until)) return;
      var px = fwc.pixels().slice();
      global.postMessage({ t: 'page', i: fi, px: px.buffer, cols: fwc.size.cols, rows: fwc.size.rows }, [px.buffer]);
      fi++; fgo = fwc = null;
    }
    // R: the drawing at rest, its picture sent as it comes (a slice every
    // 200 ms of work, `part`) and when it is whole, as a player at rest laid
    // it a frame at a time before the helper (Dec 21: a painting's link page
    // stood blank until all of it was done, after the replay's head start).
    function onR(until) {
      var done = rK >= 0 ? R.reach(rK, until) : R.end(until);
      if (!done && now() - rAt < 200) return;
      rAt = now();
      if (done) rDone = true;
      var px = R.water.pixels().slice();
      global.postMessage({ t: 'rest', px: px.buffer, part: !done }, [px.buffer]);
    }
    function loop() {
      busy = false;
      var t0 = now(), until = t0 + 40;
      while (now() < until) {
        if (R && !rDone && !playing) { onR(until); continue; }   // at rest, what the page shows first
        if (TL && !pDone && ahead < cap) { if (!onP(until)) break; continue; }
        if (R && !rDone) { onR(until); continue; }
        if (F && fi < F.length) { onF(until); continue; }
        return;
      }
      if (!busy) { busy = true; global.setTimeout(loop, 0); }
    }
    global.onmessage = function (e) {
      var d = e.data || {};
      try {
        if (d.t === 'init') {
          strokes = d.strokes; o = d.opts; cap = d.cap || CAP; rate = d.rate || 1; gen = d.gen || 0; next = d.from || 0; playing = !!d.playing;
          TL = d.plan.map(function (p) { return { i: p[0], playT: p[1] }; });
          TL.water = track(strokes, o);
          pDone = !TL.water.water; dry = false; ahead = 0; mark = '';
        } else if (d.t === 'rest') {
          if (!R) R = track(strokes, { w: o.w, h: o.h, paper: o.paper, ground: o.ground, keep: 0 });
          if (rK !== d.k) { rK = d.k; rDone = false; rAt = -1e9; }
        } else if (d.t === 'seek' && TL) {
          gen = d.gen; next = d.ms; ahead = 0; dry = false; mark = ''; pDone = !TL.water.water;
        } else if (d.t === 'used') {
          if (d.gen === gen) ahead = Math.max(0, ahead - d.n);
        } else if (d.t === 'rate') {
          rate = d.r || 1;
        } else if (d.t === 'play') {
          playing = true;
        } else if (d.t === 'pages') {
          F = d.pages; fo = d.opts; fdue = d.due; fi = 0; fgo = fwc = null;
        }
      } catch (err) {
        global.postMessage({ t: 'fail' });
        return;
      }
      if (!busy) { busy = true; global.setTimeout(loop, 0); }
    };
  }
  if (!global.document && typeof global.importScripts === 'function') worker();

  global.SkriblWatercolor = {
    create: create, track: track, has: has, picture: picture, pageWater: pageWater, pageDraws: pageDraws, known: known, warm: warm, ahead: ahead, mix: mix, geo: geo,
    made: function () { return made; }, drew: function () { return drew; }, steps: function () { return [kept.length, keptBytes]; }, PAINTS: PAINTS, PALETTES: PALETTES, WATER: WATER, SETTINGS: SETTINGS, hex: hex,
    CELL: CELL, HZ: HZ, layer: layer, paint: paint, follow: follow, finish: finish, dryOver: dryOver,
    helper: helper, hold: hold
  };
})(typeof window !== 'undefined' ? window : self);
