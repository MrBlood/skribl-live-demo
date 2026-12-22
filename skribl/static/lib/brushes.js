/* Brushes — presets expressed entirely through per-point size and colour.
 *
 * NO PAYLOAD FIELD, for the same reason shapes and mirror have none. The player
 * replays {x, y, color, size, t, start, erase} by calling drawLine with the
 * stored colour and width; it has no notion of a brush and must not need one. A
 * brush therefore SHAPES the numbers as the stroke is captured, and the result
 * replays identically on a player that has never heard of this file.
 *
 * That constraint is what makes the preset list honest. Anything a brush wants
 * to do that cannot be said in a width and an rgba() — texture, scatter, dual
 * tone, blend modes — is not available, and pretending otherwise would mean a
 * schema change and new rendering in the player.
 *
 * WHAT EACH PRESET ACTUALLY DOES:
 *
 *   pen       Unchanged: the width you set, the opacity you set. The default,
 *             and byte-identical to the behaviour before this file existed.
 *   marker    Wider and slightly translucent, constant width. Reads as a felt
 *             tip because overlaps stay flat — which is exactly what the
 *             stroke-layer compositor already guarantees for a translucent
 *             stroke, so the two features cooperate rather than fight.
 *   pencil    Thinner, and TAPERED BY SPEED: a fast segment draws lighter and
 *             narrower, a slow one darker and fuller. That is the one property
 *             here that needs the stroke's motion rather than just its
 *             settings, and it is why shape(...) takes a speed.
 *   airbrush  Much wider and much fainter. Builds up by overlapping passes,
 *             which again relies on the stroke layer to keep one pass even.
 *   ink       Like a fountain pen (the owner's "All yes", Dec 14: the Ink
 *             mock's A, named Ink). SWELLS BY SPEED: slowing down thickens the
 *             line and a quick stroke thins it, eased from the width before so
 *             it flows (its own Swell). And it POOLS WHERE THE PEN RESTS:
 *             lib/inkpool.js lays points at the resting nib, each wider and
 *             darker, at its Bleed rate toward its Pool size, each with its own
 *             time -- still only a width and a colour per point, so the player
 *             replays the pool growing, at every speed, without knowing ink.
 *   watercolor  Paint as water on the paper (the owner's "All yes", Dec 16, to
 *             its mock's A: a sixth brush under Ink). The one brush whose look
 *             is not a width and a colour: its line's first point keeps its
 *             paint and settings (`pen: 'water'`, `wc`, below), and a painter
 *             works the water out from them (lib/watercolor.js). Each point
 *             still carries a width and a see-through colour of its paint, so
 *             a player that does not know watercolor draws a soft line there.
 *
 * SPEED IS MEASURED IN PIXELS PER POINT, not per millisecond. Point spacing is
 * what the eye reads as "drawn fast", and it is available on every surface
 * without a clock — both editors capture on Pointer Events (pointermove, with
 * the coalesced points the browser already gathered), at whatever rate the
 * device reports, so a millisecond-based taper would draw
 * differently on a 60Hz and a 120Hz screen for the same gesture.
 */
(function () {
  'use strict';

  var KEY = 'skribl_brush';

  var PRESETS = {
    pen:      { width: 1.0,  alpha: 1.0,  taper: 0 },
    marker:   { width: 1.55, alpha: 0.72, taper: 0 },
    pencil:   { width: 0.62, alpha: 0.9,  taper: 0.55 },
    airbrush: { width: 2.6,  alpha: 0.22, taper: 0.15 },
    ink:      { width: 1.0,  alpha: 1.0,  taper: 0 },
    watercolor: { width: 3.0, alpha: 1.0, taper: 0 }
  };
  var NAMES = ['pen', 'marker', 'pencil', 'airbrush', 'ink', 'watercolor'];
  /* THE PENS A PAPER CHANGES (B: the owner's "Yes to all", Dec 15): a line
   * drawn with one notes it on its first point (`pen`), and every painter
   * lays it on the drawing's paper as the mock did (lib/grain.js pen): Ink
   * feathers on a thirsty paper, a Pencil catches the paper's tooth. The
   * other brushes ignore the paper, as today's pen and the fineliner did in
   * the mock, and note nothing. That note is the one exception to "no
   * payload field" above: what a paper does cannot be said in a width and a
   * colour, and a drawing whose paper is changed afterwards stays true. */
  var PENS = { ink: 1, pencil: 1, watercolor: 'water' };
  var current = 'pen';

  try {
    var saved = localStorage.getItem(KEY);
    if (NAMES.indexOf(saved) !== -1) current = saved;
  } catch (e) {}

  /* INK'S OWN SETTINGS, kept as the brush is: Swell (0-100), Bleed rate
   * (0-100: how fast the pool spreads), Pool size (10-50: up to 1x-5x the
   * line) and Deepen (0-100: how much darker the ink gets as it pools). */
  var INK_KEY = 'skribl_ink';
  var INK_DEFAULTS = { swell: 55, rate: 60, pool: 36, deepen: 45 };
  var INK_RANGE = { swell: [0, 100], rate: [0, 100], pool: [10, 50], deepen: [0, 100] };
  var ink = {};
  (function () {
    var got = null;
    try { got = JSON.parse(localStorage.getItem(INK_KEY) || 'null'); } catch (e) {}
    for (var k in INK_DEFAULTS) {
      var v = got && typeof got[k] === 'number' ? got[k] : INK_DEFAULTS[k];
      ink[k] = Math.max(INK_RANGE[k][0], Math.min(INK_RANGE[k][1], Math.round(v)));
    }
  })();
  function inkSettings() { return { swell: ink.swell, rate: ink.rate, pool: ink.pool, deepen: ink.deepen }; }
  function setInk(k, v) {
    if (!(k in INK_DEFAULTS) || typeof v !== 'number' || isNaN(v)) return inkSettings();
    ink[k] = Math.max(INK_RANGE[k][0], Math.min(INK_RANGE[k][1], Math.round(v)));
    try { localStorage.setItem(INK_KEY, JSON.stringify(ink)); } catch (e) {}
    return inkSettings();
  }
  /* The pool's own clock: it spreads by 1 - e^(-t/tau) of the way to its size,
   * tau from 6 s (rate 0) to 0.4 s (rate 100). Halfway at tau * ln 2, which is
   * what the drawer says. */
  function tau(rate) { return 6 * Math.pow(0.4 / 6, rate / 100); }

  /* WATERCOLOR'S OWN, kept as Ink's are: Water (1-12: how long it stays wet,
   * a dry brush at 3 or less), Bleed, Pigment and Edges (lib/watercolor.js
   * SETTINGS, as a line keeps them: w, b, g, e); and its paint: the tin
   * (a palette), the paint picked (or clear water), and a second paint
   * mixed in at a share you set.
   *
   * CLEAR WATER IS A DIP, NOT WHERE YOU START (the owner, Dec 22: "when i
   * started a new on pad it wasn't showing anything at first"). It lays
   * nothing anybody can see, and the brush is remembered from one day to the
   * next, so a page opened, or a new drawing started, with it in the brush
   * looked broken. There the paint held last (`last`) is in the brush again;
   * the drop is one tap away. fresh() says whether it changed anything. */
  var WC_KEY = 'skribl_watercolor';
  var WC_DEFAULTS = { w: 5, b: 55, g: 65, e: 45 };
  var WC_RANGE = { w: [1, 12], b: [0, 100], g: [10, 100], e: [0, 100] };
  var wc = { pal: 'nine', paint: 'cerulean', mix: '', share: 30, last: 'cerulean' };
  (function () {
    var got = null;
    try { got = JSON.parse(localStorage.getItem(WC_KEY) || 'null'); } catch (e) {}
    for (var k in WC_DEFAULTS) {
      var v = got && typeof got[k] === 'number' ? got[k] : WC_DEFAULTS[k];
      wc[k] = Math.max(WC_RANGE[k][0], Math.min(WC_RANGE[k][1], Math.round(v)));
    }
    if (got && typeof got.pal === 'string') wc.pal = got.pal;
    if (got && typeof got.paint === 'string') wc.paint = got.paint;
    if (got && typeof got.mix === 'string') wc.mix = got.mix;
    if (got && typeof got.share === 'number') wc.share = Math.max(10, Math.min(90, Math.round(got.share)));
    if (wc.paint && wc.paint !== 'water') wc.last = wc.paint;
    else if (got && typeof got.last === 'string' && got.last !== 'water') wc.last = got.last;
  })();
  fresh();
  function fresh() {
    if (wc.paint !== 'water') return false;
    wc.paint = wc.last; wc.mix = '';
    saveWater();
    return true;
  }
  function saveWater() { try { localStorage.setItem(WC_KEY, JSON.stringify(wc)); } catch (e) {} }
  /* The brush as a line keeps it on its first point (`wc`): its paints, as
   * [id, share] pairs (none for clear water), and its four settings. */
  function water() {
    var p = [];
    if (wc.paint && wc.paint !== 'water') {
      if (wc.mix && wc.mix !== wc.paint) p = [[wc.paint, (100 - wc.share) / 100], [wc.mix, wc.share / 100]];
      else p = [[wc.paint, 1]];
    }
    return { p: p, w: wc.w, b: wc.b, g: wc.g, e: wc.e };
  }
  function waterState() { return { pal: wc.pal, paint: wc.paint, mix: wc.mix, share: wc.share, w: wc.w, b: wc.b, g: wc.g, e: wc.e, last: wc.last }; }
  function setWater(k, v) {
    if (k in WC_DEFAULTS) {
      if (typeof v !== 'number' || isNaN(v)) return waterState();
      wc[k] = Math.max(WC_RANGE[k][0], Math.min(WC_RANGE[k][1], Math.round(v)));
    } else if (k === 'share') {
      if (typeof v !== 'number' || isNaN(v)) return waterState();
      wc.share = Math.max(10, Math.min(90, Math.round(v)));
    } else if (k === 'pal' || k === 'paint' || k === 'mix') {
      wc[k] = String(v || '');
      if (k === 'paint' && wc.paint && wc.paint !== 'water') wc.last = wc.paint;
    } else if (k === 'last') {
      if (v && v !== 'water') wc.last = String(v);
    } else return waterState();
    saveWater();
    return waterState();
  }
  /* What the Water slider says: how long the paint stays wet, or a dry brush. */
  /* THE WATER SLIDER SAYS HOW LONG THE PAINT MOVES (the owner's pick, Dec 17,
   * "Your pick", of: how long it moves, when it is dry, or both): a line's
   * paint spreading, bleeding and pooling, which is what you watch, and as
   * long as the drop breathes (lib/wetsign.js). Measured on the engine: the
   * middle of a 30-point line at four brush sizes (5 to 34px), which keep
   * within about 15% of it; into Wet paper it moves about twice as long.
   * It said "wet for about 5 s", the setting's own number, where the paint
   * moved for 2.2 s and lay damp to about 13. 3 or less is a dry brush. */
  var MOVES = [1.8, 2.2, 2.6, 3, 3.3, 3.7, 4.1, 4.5, 4.8];   // Water 4 to 12, in seconds
  function waterSay(w) { return w <= 3 ? 'a dry brush' : 'moves for about ' + MOVES[Math.max(0, Math.min(8, Math.round(w) - 4))] + ' s'; }
  function halfSpread(rate) { return tau(rate) * Math.LN2; }
  var inkW = 0;   // the width Ink laid last, so the next point eases from it
  var inkBase = 0;   // the brush's own width (size, and a stylus's press) at the last point

  function name() { return current; }
  function penNote() { var n = PENS[current]; return n ? (typeof n === 'string' ? n : current) : ''; }
  function preset() { return PRESETS[current] || PRESETS.pen; }

  function setBrush(n) {
    if (NAMES.indexOf(n) === -1) return current;
    current = n;
    try { localStorage.setItem(KEY, current); } catch (e) {}
    return current;
  }

  /* shape(base, speedPx) -> the width to capture for this point.
   *
   * `speedPx` is the distance from the previous captured point. The taper is
   * clamped: a stroke that never drops below half width still reads as a
   * pencil, whereas an unclamped taper vanishes on a fast flick and leaves a
   * gap in the middle of a line, which looks like dropped input rather than
   * expression.
   */
  function shape(base, speedPx) {
    // Ink: slow is wide, fast is thin, eased from the width before (0.35 of the
    // way a point, so the line flows rather than steps). A stroke's first point
    // (no previous point: speedPx null) starts at its slow, full width.
    if (current === 'ink') {
      inkBase = base;
      var sw = ink.swell / 100;
      var fast = speedPx > 0 ? Math.min(1, speedPx / (Math.max(0.5, base) * 1.6)) : 0;
      var target = base * Math.max(0.3, 1 + sw * 0.6 - sw * 1.25 * fast);
      inkW = (speedPx == null || !(inkW > 0)) ? target : inkW + (target - inkW) * 0.35;
      return Math.max(0.5, inkW);
    }
    var p = preset();
    var w = base * p.width;
    if (p.taper > 0 && speedPx > 0) {
      var fast = Math.min(1, speedPx / 28);        // 28px between points ~ a quick flick
      w *= (1 - p.taper * fast);
    }
    return Math.max(0.5, w);
  }

  /* The pool's points are Ink's too: the next point eases back from the pool's
   * width, as a pen lifting off a blot does. */
  function inkFollow(w) { if (w > 0) inkW = w; }
  /* A pool grows from the brush's own width at least: a nib that stops blots by
   * the ink it holds, not by how thin a quick stroke just ran. */
  function inkRest(lastW) { return Math.max(lastW || 0, inkBase || 0); }

  /* alphaFor(strokeOpacity) -> the opacity to capture, combining the user's
   * opacity slider with the brush's own. Multiplied, not replaced: a user who
   * has set 40% opacity and picks the airbrush wants fainter still, not the
   * airbrush's 22% overriding their choice.
   */
  function alphaFor(strokeOpacity) {
    var a = (typeof strokeOpacity === 'number' ? strokeOpacity : 1) * preset().alpha;
    return Math.max(0.02, Math.min(1, a));
  }

  /* colorFor(hex, strokeOpacity) -> '#rrggbb' or 'rgba(...)', matching exactly
   * what penColorFor() already produces, so stored colours stay in the two
   * shapes the rest of the code (parseStrokeAlpha, solidStrokeColor, the nib
   * tint) already parses.
   */
  function colorFor(hex, strokeOpacity) {
    var a = alphaFor(strokeOpacity);
    if (a >= 1) return hex;
    var h = (hex || '#ffffff').replace('#', '');
    var r = parseInt(h.slice(0, 2), 16),
        g = parseInt(h.slice(2, 4), 16),
        b = parseInt(h.slice(4, 6), 16);
    return 'rgba(' + r + ', ' + g + ', ' + b + ', ' + a + ')';
  }

  /* THE PAPER'S ROW UNDER ANOTHER BRUSH (lib/wetsign.js): while the paint is
   * wet the drop opens the drawer on Let it dry whatever the brush, so the
   * paper's own (Wet paper, Dry paper, Let it dry, Wetness, Tilt) show there
   * until the drawer closes. Watercolor's own settings stay its own. */
  var paperOut = false;
  function paperRow() {
    var w = document.getElementById('wcSets');
    if (!w) return;
    var only = current !== 'watercolor' && paperOut;
    w.hidden = current !== 'watercolor' && !only;
    w.classList.toggle('dp-paper-only', only);
  }
  function showPaper(on) { paperOut = !!on; paperRow(); }

  function create(opts) {
    opts = opts || {};
    var seg = opts.seg || null;
    var onChange = typeof opts.onChange === 'function' ? opts.onChange : function () {};
    if (!seg) return null;
    // INK'S SETTINGS sit under the choices and show only while Ink is the brush.
    var sets = document.getElementById('inkSets');
    function say(k) {
      var v = ink[k];
      return k === 'rate' ? halfSpread(v).toFixed(1) + ' s'
        : k === 'pool' ? (v / 10).toFixed(1) + '×' : v + '%';
    }
    // Each slider is the accent up to its knob and the track's own colour
    // past it (--slider-fill, styles.css), as every slider in the drawer is:
    // the owner, Dec 14, "the right side of the slider should not be the same
    // color as the left" (unset, the track was the accent all the way).
    function fill(input) {
      var lo = +input.min, hi = +input.max;
      input.style.setProperty('--slider-fill', (hi > lo ? (+input.value - lo) / (hi - lo) * 100 : 0) + '%');
    }
    if (sets) {
      Object.keys(INK_DEFAULTS).forEach(function (k) {
        var id = 'ink' + k.charAt(0).toUpperCase() + k.slice(1);
        var input = document.getElementById(id), out = document.getElementById(id + 'Val');
        if (!input) return;
        input.value = String(ink[k]);
        fill(input);
        if (out) out.textContent = say(k);
        input.addEventListener('input', function () {
          setInk(k, parseFloat(input.value));
          fill(input);
          if (out) out.textContent = say(k);
        });
      });
    }
    // WATERCOLOR'S SETTINGS, the same way, while it is the brush.
    var wsets = document.getElementById('wcSets');
    if (wsets) {
      Object.keys(WC_DEFAULTS).forEach(function (k) {
        var id = 'wc' + k.toUpperCase();
        var input = document.getElementById(id), out = document.getElementById(id + 'Val');
        if (!input) return;
        var says = function () { return k === 'w' ? waterSay(wc.w) : wc[k] + '%'; };
        input.value = String(wc[k]);
        fill(input);
        if (out) out.textContent = says();
        input.addEventListener('input', function () {
          setWater(k, parseFloat(input.value));
          fill(input);
          if (out) out.textContent = says();
        });
      });
    }
    // A page whose drawer has no choice for the brush kept (Flip, while
    // Watercolor is the Pad's alone) draws with the Pen, and keeps the
    // choice for the page that has it.
    if (!seg.querySelector('[data-brush="' + current + '"]')) current = 'pen';
    function render() {
      var btns = seg.querySelectorAll('[data-brush]');
      for (var i = 0; i < btns.length; i++) {
        var on = btns[i].getAttribute('data-brush') === current;
        btns[i].classList.toggle('active', on);
        btns[i].classList.toggle('on', on);
        btns[i].setAttribute('aria-pressed', String(on));
      }
      if (sets) sets.hidden = current !== 'ink';
      paperRow();
      // The colour row becomes the paints while Watercolor is the brush
      // (lib/paintrow.js; styles.css body.brush-water).
      document.body.classList.toggle('brush-water', current === 'watercolor');
      try { document.dispatchEvent(new CustomEvent('skribl:brush', { detail: current })); } catch (e) {}
    }
    seg.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('[data-brush]') : null;
      if (!b || !seg.contains(b)) return;
      setBrush(b.getAttribute('data-brush'));
      render();
      onChange(current);
    });
    render();
    return { render: render, name: name };
  }

  var api = {
    NAMES: NAMES.slice(), PRESETS: PRESETS,
    name: name, setBrush: setBrush, preset: preset, PENS: PENS, penNote: penNote,
    shape: shape, alphaFor: alphaFor, colorFor: colorFor, create: create,
    ink: inkSettings, setInk: setInk, inkFollow: inkFollow, inkRest: inkRest, tau: tau, halfSpread: halfSpread,
    INK_DEFAULTS: INK_DEFAULTS,
    water: water, waterState: waterState, setWater: setWater, fresh: fresh, waterSay: waterSay, WC_DEFAULTS: WC_DEFAULTS,
    showPaper: showPaper
  };
  if (typeof window !== 'undefined') window.SkriblBrush = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
