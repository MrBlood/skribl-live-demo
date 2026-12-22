/* The ground a new drawing starts on: Paper in the light theme, the dark canvas in the dark one, and Paper in both while Watercolor is the brush.
 * The owner, of the mock (both editors, phone and desk): "Do Paper." Shared by the Pad (editor_draft.js, editor_menu.js) and
 * Flip (flip.js); the player never loads it, because a posted Skribl carries
 * its own ground.
 *
 * WHAT THE THEME DECIDES, AND WHAT IT NEVER DOES. A drawing's ground is part
 * of the drawing: saved, posted, exported, what other people see. So the
 * theme only chooses where a NEW drawing starts (the page loading with no
 * draft to restore, and New Skribl). It never repaints a drawing: a restored
 * draft, an opened backup and a loaded post keep theirs, and the swatches
 * still offer every ground in either theme.
 *
 * A BLANK CANVAS FOLLOWS THE THEME. Switch the theme before drawing anything
 * and the empty canvas moves with it, because nothing on it was ever chosen.
 * Not once there is a stroke or a photo on it, and not once the person has
 * picked a ground: follow() moves only a canvas still on the ground start()
 * last GAVE it, and a pick, even of the swatch already lit, takes that back.
 * Comparing with the ground the old theme starts on instead would move a
 * hand-picked one that happens to match: Paper picked in the dark theme went
 * dark again after a trip to light and back. A restored draft was given
 * nothing, so it never follows.
 *
 * WATERCOLOR BRINGS ITS PAPER (the owner, Dec 22: "When I started up, went to
 * draw and couldn't see anything, noticed it was set on watercolor with dark
 * color?", and "Yes" to A). Its paint is see-through, so on the dark canvas a
 * line is all but gone (ultramarine 1.01 to 1), and the brush is remembered
 * from one day to the next. So while Watercolor is the brush in the hand, the
 * ground a new drawing starts on is Paper in the dark theme too, by the very
 * rule above: the page opening on nothing, New Skribl, and a blank canvas
 * still on the ground it was given when the brush is picked, back to the
 * theme's when the brush is put down again. A drawing on its way in keeps the
 * theme's until it brings its own; and what Undo or Redo brings back comes
 * back on the ground it was on (turned(), below). */
(function (global) {
  'use strict';

  var DARK = '#0d0f14';    // the canvas default since the first Skribl
  var PAPER = '#f6f2ea';   // the draw drawer's Paper swatch

  function groundFor(theme) { return theme === 'light' ? PAPER : DARK; }
  function themes() { return groundFor(global.SkriblTheme ? global.SkriblTheme.get() : 'dark'); }

  /* Whether Watercolor is the brush in the hand (lib/brushes.js). The letter
   * sheet draws with the pen whichever brush was kept (editor_letters.js). */
  function water() {
    var B = global.SkriblBrush;
    return !global.SKRIBL_LETTERS && !!(B && B.name && B.name() === 'watercolor');
  }
  function groundNow() { return water() ? PAPER : themes(); }

  /* The ground the page opens on. A drawing on its way in brings its own: a
   * draft (noted beside it, lib/chromefit.js), one the address asks for, one a
   * host holds, a post being edited or wrapped again. KEEP IN STEP with
   * _skribl_fit_early.html, which lays Watercolor's Paper before anything
   * paints, so the canvas never comes up dark and turns. */
  function opening() {
    var F = global.SkriblChromeFit, L = global.location || {}, flip = global.document && global.document.getElementById('pad');
    var comes = global.SKRIBL_REWRAP || global.SKRIBL_REEDIT || /[?&]draft=/.test(L.search || '') || /^#skribl=/.test(L.hash || '')
      || (F && F.noted && F.noted(flip ? 'flip' : 'pad'));
    return comes ? themes() : groundNow();
  }

  /* The ground this file last gave the page's canvas, or null if it has
   * given none. One editor to a page, so one value. */
  var given = null, bare = null;   // `bare`: the last it gave a BLANK canvas

  /* The ground for a drawing started now, in the theme the chrome is wearing
   * and with the brush in the hand; and the page's own first one, with no
   * draft to restore. */
  function start() { given = bare = groundNow(); return given; }
  function open() { given = bare = opening(); return given; }
  /* Somebody's own ground is on the canvas (her paper, under a draw-back:
   * lib/drawback.js): never moved. */
  function keep() { given = null; }

  /* A ground the person picks is theirs: a swatch or the custom colour. Both
   * editors build their swatches from the draw drawer's one template
   * (_skribl_draw_drawer.html), so one pair of listeners hears both. */
  if (global.document) {
    global.document.addEventListener('click', function (e) {
      if (e.target && e.target.closest && e.target.closest('.bg-swatch[data-bg]')) given = null;
    }, true);
    global.document.addEventListener('input', function (e) {
      if (e.target && e.target.id === 'customBgInput') given = null;
    }, true);
  }

  /* follow({ ground, blank, set, past }): ground() is the canvas's colour now,
   * blank() whether there is nothing on it, set(hex) paints a new one, past()
   * what Undo, Redo and Undo clear could still bring back. */
  var on = null, was = typeof WeakMap === 'function' ? new WeakMap() : null;
  function follow(o) {
    if (!o) return;
    on = o;
    var T = global.SkriblTheme;
    if (T && T.onChange) T.onChange(function () { look(false); });
    if (global.document) global.document.addEventListener('skribl:brush', function () { look(true); });
  }
  /* Whether the canvas is still on the ground this file gave it: one brought
   * with a drawing laid in (a draft, a backup) is that drawing's. */
  function ours() { return !!given && !!on && String(on.ground() || '').toLowerCase() === given; }
  function look(glides) {
    var want = groundNow();
    if (want === given || !ours() || !on.blank()) return;
    (on.past ? on.past() : []).forEach(keptOn);
    given = bare = want;
    var el = glides && (global.document.querySelector('.canvas-wrap') || global.document.getElementById('pad'));
    var from = el && global.getComputedStyle(el).backgroundColor;
    on.set(want);
    if (el && el.animate && !still()) el.animate([{ backgroundColor: from }, { backgroundColor: want }], { duration: GLIDE, easing: 'ease' });
  }
  /* A brush picked turns the canvas kindly, never in one frame: from the
   * colour it is painted in to the new one, as its edge already glides
   * (styles.css .canvas-wrap). Reduce Motion: at once. */
  var GLIDE = 300;
  function still() {
    try { return global.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; }
  }

  /* WHAT COMES BACK, COMES BACK ON ITS OWN GROUND. A line undone on the dark
   * canvas, then Watercolor picked: the canvas, blank, is Paper; Redo, and the
   * line is on the dark again, as it was drawn. turned(gone, come) is each
   * editor's word once its Undo or its Redo has run: `gone` what it put away,
   * `come` what it brought back (an object each, or none). Nothing moves once
   * a ground has been picked by hand. */
  function keptOn(it) { if (was && given && it && typeof it === 'object' && !was.has(it)) was.set(it, given); }
  function turned(gone, come) {
    if (!ours()) return;
    keptOn(gone);
    var g = on.blank() ? bare : was && come && typeof come === 'object' ? was.get(come) : null;
    if (g && g !== given) { given = g; on.set(g); }
  }

  /* THE THEME'S GROUND FROM THE FIRST FRAME (Dec 20, found filming M1's mock
   * of a first open). The draw drawer's template lights the dark swatch, and
   * an editor gave a new drawing its ground only once its draft code ran,
   * dozens of scripts later: in the light theme the Pad's canvas came up
   * black, and both editors' empty-canvas rows rang Dark, before Paper. So
   * the swatch is lit for the theme here, before lib/paperpick.js first reads
   * it, and each editor starts its ground from first (app.js, flip.js: the
   * player shares app.js but loads no canvasground, so it pays one read).
   * A restored draft still lights its own, as before; this gives nothing, so
   * the theme's follow() is unchanged.
   * AND ITS EDGES (the owner's iPhone, the same morning: "it starts black and
   * fades in paper fast"): the Pad's canvas takes Paper's edges (light-bg,
   * which app.js's markGround() keeps from then on) here, so they never
   * fade in from the dark canvas's when app.js gives it its ground; the
   * stylesheet wears them before any script (styles.css, .light-bg). Flip's
   * canvas has no .canvas-wrap. */
  var first = opening();
  if (global.document) {
    var sw = global.document.querySelectorAll('.bg-swatch[data-bg]');
    for (var i = 0; i < sw.length; i++) {
      sw[i].classList.toggle('active', String(sw[i].getAttribute('data-bg')).toLowerCase() === first);
    }
    var wrap = global.document.querySelector('.canvas-wrap');
    if (wrap && first === PAPER) wrap.classList.add('light-bg');
  }

  global.SkriblCanvasGround = { DARK: DARK, PAPER: PAPER, first: first, groundFor: groundFor, start: start, open: open, keep: keep,
                                follow: follow, turned: turned };
})(window);
